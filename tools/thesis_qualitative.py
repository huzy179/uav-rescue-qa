"""Hình định tính cho quyển tiếng Anh: hai mô hình trên cùng khung của một tập có nhãn công khai (không dùng tập lũ).

Khung chọn bằng đúng ba quy tắc cố định của tools/demo_panels.py (gọi lại load_frames và pick, không sửa mã đã khoá):
nhiều người nhỏ nhất, tiêu biểu, nhiều lỗi nhất. Khác demo_panels ở cách vẽ: chữ tiếng Anh, dấu chấm thập phân, mỗi
khung một hàng (a), (b), (c), và mỗi khung cắt theo quy tắc cố định: hình chữ nhật bao mọi nhãn và mọi box (conf ≥
ngưỡng) của cả hai mô hình, nới lề, nới tới tỉ lệ --aspect, dùng chung cho hai mô hình. Không chọn hay cắt tay.

Ghi PNG ghép (--figure) và picks.csv (--output): số thấy, bỏ sót, báo nhầm ở --iou và ở --iou-loose cho mỗi mô hình.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

# Chạy dạng `python tools/thesis_qualitative.py` thì thư mục tools/ đứng đầu sys.path, không phải gốc dự án.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from console.errors import ImageErrors, short_side  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from tools.demo_panels import Frame, load_frames, load_preds, match, pick  # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GREEN, RED, YELLOW = (40, 220, 80), (255, 40, 40), (255, 210, 0)
ORDER = ("tieu_bieu", "nho_nhat", "loi")
RULE_TEXT = {"tieu_bieu": "typical frame", "nho_nhat": "most people below 16 px", "loi": "most people missed by the main model"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--images", type=Path, required=True, help="Thư mục ảnh")
    parser.add_argument("--labels", type=Path, required=True, help="Thư mục nhãn YOLO")
    parser.add_argument("--ignore", type=Path, default=None, help="Thư mục vùng bỏ qua (nếu có)")
    parser.add_argument("--run-a", type=Path, required=True, help="Kết quả mô hình A (boxes.csv)")
    parser.add_argument("--run-b", type=Path, required=True, help="Kết quả mô hình B (boxes.csv)")
    parser.add_argument("--title-a", default="A", help="Tên hiển thị của A (tiếng Anh)")
    parser.add_argument("--title-b", default="B", help="Tên hiển thị của B (tiếng Anh)")
    parser.add_argument("--conf", type=float, default=0.25, help="Ngưỡng conf vận hành")
    parser.add_argument("--iou", type=float, default=0.5, help="Ngưỡng IoU dùng để vẽ")
    parser.add_argument("--iou-loose", type=float, default=0.3, help="Ngưỡng IoU thứ hai, chỉ ghi vào picks.csv")
    parser.add_argument("--margin", type=float, default=0.15, help="Lề quanh vùng bao, tỉ lệ theo cạnh dài của vùng")
    parser.add_argument("--min-side", type=int, default=480, help="Cạnh ngắn tối thiểu của vùng cắt (px ảnh gốc)")
    parser.add_argument("--aspect", type=float, default=16 / 9, help="Tỉ lệ ngang/dọc của vùng cắt")
    parser.add_argument("--width", type=int, default=800, help="Cạnh ngang mỗi nửa trong hình ghép (px)")
    parser.add_argument("--figure", type=Path, required=True, help="File PNG hình ghép")
    parser.add_argument("--output", type=Path, required=True, help="Thư mục ghi picks.csv")
    return parser


def crop_region(boxes: np.ndarray, width: int, height: int, margin: float, min_side: int,
                aspect: float) -> tuple[int, int, int, int]:
    """Vùng cắt: bao mọi box (x1, y1, x2, y2), nới lề và tới tỉ lệ `aspect`, nằm trọn trong ảnh.

    Không có box thì trả cả ảnh. Vùng lớn hơn ảnh theo một chiều thì lấy trọn chiều đó.
    """
    if len(boxes) == 0:
        return 0, 0, width, height
    x1, y1 = float(boxes[:, 0].min()), float(boxes[:, 1].min())
    x2, y2 = float(boxes[:, 2].max()), float(boxes[:, 3].max())
    pad = margin * max(x2 - x1, y2 - y1)
    w, h = max(x2 - x1 + 2 * pad, min_side * aspect), max(y2 - y1 + 2 * pad, min_side)
    if w / h < aspect:
        w = h * aspect
    else:
        h = w / aspect
    w, h = min(w, width), min(h, height)
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    left = int(round(min(max(cx - w / 2, 0), width - w)))
    top = int(round(min(max(cy - h / 2, 0), height - h)))
    return left, top, left + int(round(w)), top + int(round(h))


def draw_half(image: Image.Image, frame: Frame, err: ImageErrors, preds: np.ndarray, title: str,
              crop: tuple[int, int, int, int], width: int) -> Image.Image:
    """Một nửa: vùng cắt thu về `width`, vòng đánh dấu, dòng tiêu đề tiếng Anh."""
    x0, y0 = crop[0], crop[1]
    src = image.crop(crop)
    scale = width / src.width
    canvas = src.resize((width, round(src.height * scale)), Image.Resampling.LANCZOS).convert("RGB")
    draw = ImageDraw.Draw(canvas)
    radius_min = max(9, width // 90)

    def ring(box: np.ndarray, color: tuple[int, int, int], thick: int) -> None:
        bx = [(box[0] - x0) * scale, (box[1] - y0) * scale, (box[2] - x0) * scale, (box[3] - y0) * scale]
        cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        r = max(radius_min, 0.6 * max(bx[2] - bx[0], bx[3] - bx[1]))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=thick)

    for _, j in err.tp:
        ring(frame.gts[j], GREEN, 3)
    for j in err.fn:
        ring(frame.gts[j], RED, 3)
    for i in err.fp:
        ring(preds[i], YELLOW, 3)
    font = ImageFont.truetype(FONT_BOLD, max(16, width // 32))
    n = len(frame.gts)
    text = (f"{title}\n{len(err.tp)} of {n} found, {len(err.fn)} missed, "
            f"{len(err.fp)} false alarm{'s' if len(err.fp) != 1 else ''}")
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=4)
    draw.rectangle([0, 0, bbox[2] + 20, bbox[3] + 14], fill=(0, 0, 0))
    draw.multiline_text((10, 7), text, font=font, fill=(255, 255, 255), spacing=4)
    return canvas


def render_row(frame: Frame, args: argparse.Namespace, label: str) -> Image.Image:
    with Image.open(frame.path) as img:
        img = img.convert("RGB")
        boxes = np.concatenate([frame.gts.reshape(-1, 4), frame.preds_a.reshape(-1, 4), frame.preds_b.reshape(-1, 4)])
        crop = crop_region(boxes, img.width, img.height, args.margin, args.min_side, args.aspect)
        left = draw_half(img, frame, frame.a, frame.preds_a, args.title_a, crop, args.width)
        right = draw_half(img, frame, frame.b, frame.preds_b, args.title_b, crop, args.width)
    gap, band = 8, max(30, args.width // 22)
    row = Image.new("RGB", (left.width + right.width + gap, left.height + band), (255, 255, 255))
    row.paste(left, (0, band))
    row.paste(right, (left.width + gap, band))
    draw = ImageDraw.Draw(row)
    font = ImageFont.truetype(FONT, band * 2 // 3)
    draw.text((4, band // 8), label, font=font, fill=(0, 0, 0))
    return row


def legend(width: int, height: int) -> Image.Image:
    out = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(out)
    font = ImageFont.truetype(FONT, height * 2 // 3)
    x, y, d = 8, height // 6, height * 3 // 5
    labels = ((GREEN, "found (matched to a label)"), (RED, "missed (label without a matching box)"),
              (YELLOW, "false alarm (box without a matching label)"))
    for color, text in labels:
        draw.ellipse([x, y + 2, x + d, y + 2 + d], outline=color, width=4)
        x += d + 10
        draw.text((x, y - 2), text, font=font, fill=(0, 0, 0))
        x += int(draw.textlength(text, font=font)) + 2 * d
    return out


def main() -> None:
    args = parse_args_with_config(build_parser())
    frames = load_frames(args)
    if not frames:
        raise SystemExit(f"Không có ảnh trong {args.images}")
    preds = {"a": load_preds(args.run_a), "b": load_preds(args.run_b)}
    rows, records = [], []
    for k, rule in enumerate(ORDER):
        frame = pick(frames, rule)
        letter = "abc"[k]
        rows.append(render_row(frame, args, f"({letter}) {RULE_TEXT[rule]}: {Path(frame.name).stem}"))
        rec = {"panel": letter, "rule": rule, "image": frame.name, "n_gt": len(frame.gts),
               "n_gt_lt16": int((short_side(frame.gts) < 16).sum())}
        for tag, err in (("a", frame.a), ("b", frame.b)):
            loose, _ = match(preds[tag], frame.name, frame.gts, frame.ignore, args.conf, args.iou_loose)
            rec |= {f"{tag}_tp": len(err.tp), f"{tag}_fn": len(err.fn), f"{tag}_fp": len(err.fp),
                    f"{tag}_tp_loose": len(loose.tp), f"{tag}_fn_loose": len(loose.fn), f"{tag}_fp_loose": len(loose.fp)}
        records.append(rec)
    width = max(r.width for r in rows)
    leg = legend(width, max(28, args.width // 24))
    out = Image.new("RGB", (width, sum(r.height for r in rows) + 12 * len(rows) + leg.height), (255, 255, 255))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height + 12
    out.paste(leg, (0, y))
    args.figure.parent.mkdir(parents=True, exist_ok=True)
    out.save(args.figure)
    args.output.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(records)
    table.to_csv(args.output / "picks.csv", index=False)
    print(table.to_string(index=False))
    print(f"Đã ghi {args.figure} và {args.output / 'picks.csv'}")


if __name__ == "__main__":
    main()
