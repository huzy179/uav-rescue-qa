"""Trọn một video lũ đã gán nhãn, từ đầu tới cuối, ở độ phân giải gốc, để chiếu trong buổi bảo vệ (docs/DEMO_BAO_VE.md).

Khác phim tóm tắt (tools/flood_reel.py, mỗi video vài giây, khung nhỏ): ở đây không cắt ghép, mọi khung nguồn đều có,
đúng nhịp khung gốc, khung ra giữ cỡ gốc (tối đa --max-width). Mô hình chạy trên mọi khung (box xanh dương, làm mượt chỉ
để xem như flood_reel). Tới khung đã gán nhãn thì vòng xanh lá (thấy), đỏ (bỏ sót), vàng (báo nhầm) hiện dần, dừng
--hold-s giây; dự đoán trên khung đó lấy từ lần chấm (--run) nên số khớp số đã báo cáo. Màn kết in số đếm của cả video ở
ngưỡng vận hành (số người được thấy, không phải AP50; số chính thức ở docs/results/flood.md).

Video nào: mặc định là các video chứa ba khung của quy tắc chọn khung ghi trước khi khoá (runs/demo/flood_panels/picks.csv,
docs/DEMO_BAO_VE.md): nidarx-flood-1 (khung `tieu_bieu`, `loi`) và thainguyen-6W-QUHCh4ok (khung `nho_nhat`). Không
chọn tay. Video lũ có bản quyền: chỉ chiếu trong buổi bảo vệ (quyết định #12).

Ra <output>/<video>.mp4 (H.264, phát được trong trình duyệt, PowerPoint, trình phát của Windows) và <output>/tong.csv
(số người có nhãn, thấy, báo nhầm của từng video, đúng số in trên màn kết).

Ví dụ:
    .venv/bin/python tools/flood_full.py --output runs/demo/flood_full            # hai video theo quy tắc, cần GPU
    .venv/bin/python tools/flood_full.py --video nidarx-flood-1 --output runs/demo/flood_full
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import cv2
import numpy as np

# Chạy dạng `python tools/flood_full.py` thì thư mục tools/ đứng đầu sys.path, không phải gốc dự án.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.draw import put_text  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from tools.flood_reel import BG, BoxSmoother, Count, Writers, labeled_errors  # noqa: E402
from tools.flood_video import BLUE, GREEN, RED, YELLOW, labeled_frames, load_run, ring  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--video", nargs="*", default=None,
                        help="Mã video; bỏ trống thì lấy các video chứa khung của quy tắc chọn khung (--picks)")
    parser.add_argument("--picks", type=Path, default=Path("runs/demo/flood_panels/picks.csv"),
                        help="picks.csv của tools/demo_panels.py")
    parser.add_argument("--videos", type=Path, default=Path("data/raw/flood/videos"), help="Thư mục video gốc")
    parser.add_argument("--flood", type=Path, default=Path("data/processed/flood"), help="Tập lũ đã chuyển nhãn")
    parser.add_argument("--split", default="test")
    parser.add_argument("--run", type=Path, default=Path("runs/flood/E2c"), help="Lần chấm trên tập lũ (boxes.csv)")
    parser.add_argument("--model", default="runs/train/E2c_s0/weights/best.pt", help="Mô hình chạy trên mọi khung")
    parser.add_argument("--title", default="Đã tinh chỉnh (E2c)", help="Tên mô hình in trên video")
    parser.add_argument("--imgsz", type=int, default=1280, help="Như configs/experiments/E2c_flood.yaml")
    parser.add_argument("--conf", type=float, default=0.25, help="Ngưỡng conf vận hành")
    parser.add_argument("--iou", type=float, default=0.5, help="Ngưỡng IoU khi so với nhãn")
    parser.add_argument("--hold-s", type=float, default=2.5, help="Dừng ở khung đã gán nhãn bao nhiêu giây")
    parser.add_argument("--giu-box", type=int, default=4, help="Chỉ để xem: giữ box thêm bao nhiêu khung khi mô hình lỡ")
    parser.add_argument("--mo-s", type=float, default=0.3, help="Thời gian chuyển cảnh mờ dần")
    parser.add_argument("--max-width", type=int, default=1920, help="Khung ra không rộng hơn cạnh này")
    parser.add_argument("--min-height", type=int, default=720, help="Video nhỏ hơn thì phóng lên cạnh dọc này (chữ đọc được)")
    parser.add_argument("--device", default=None)
    parser.add_argument("--output", type=Path, required=True, help="Thư mục ghi <video>.mp4")
    return parser


def rule_videos(picks: Path) -> tuple[list[str], dict[str, str]]:
    """Các video chứa khung của quy tắc chọn khung, theo thứ tự xuất hiện; kèm ảnh → tên quy tắc."""
    rules: dict[str, str] = {}
    videos: list[str] = []
    with picks.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rules[row["image"]] = row["rule"]
            video = row["image"].rsplit("_", 1)[0]
            if video not in videos:
                videos.append(video)
    return sorted(videos), rules


def out_size(w: int, h: int, max_width: int, min_height: int) -> tuple[int, int]:
    """Cỡ khung ra: giữ tỉ lệ, không rộng hơn max_width, không thấp hơn min_height; cạnh chẵn cho bộ mã hoá."""
    scale = min(max_width / w, 1.0)
    if h * scale < min_height:
        scale = min(min_height / h, max_width / w)
    return round(w * scale / 2) * 2, round(h * scale / 2) * 2


class Draw:
    """Chữ và thanh chữ theo cỡ khung (chuẩn 720 dòng)."""

    def __init__(self, w: int, h: int) -> None:
        self.w, self.h, self.k = w, h, h / 720

    def px(self, v: float) -> int:
        return max(1, round(v * self.k))

    def bar(self, image: np.ndarray, text: str, top: int, size: int, color: tuple[int, int, int]) -> int:
        """Thanh đen có chữ, góc trên ở `top`; trả chiều cao thanh."""
        s = self.px(size)
        height = s + self.px(16)
        cv2.rectangle(image, (0, top), (self.w, top + height), (0, 0, 0), -1)
        put_text(image, text, (self.px(16), top + self.px(8)), s, color)
        return height

    def card(self, lines: list[tuple[str, int, tuple[int, int, int]]]) -> np.ndarray:
        image = np.full((self.h, self.w, 3), BG, np.uint8)
        y = (self.h - sum(self.px(size + 18) for _, size, _ in lines)) // 2
        for text, size, color in lines:
            put_text(image, text, (self.px(80), y), self.px(size), color)
            y += self.px(size + 18)
        return image


def render_video(video: str, rules: dict[str, str], args: argparse.Namespace, detector: object,
                 run: dict[str, tuple[np.ndarray, np.ndarray]]) -> Count:
    labeled = labeled_frames(args.flood / "images" / args.split, video)
    cap = cv2.VideoCapture(str(args.videos / f"{video}.mp4"))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    src_w, src_h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    w, h = out_size(src_w, src_h, args.max_width, args.min_height)
    scale = w / src_w
    d = Draw(w, h)
    out = Writers(args.output, fps, name=video, size=(w, h))
    white, grey = (255, 255, 255), (190, 190, 190)
    why = [f"khung {r} ({name.rsplit('_', 1)[1].split('.')[0].lstrip('0') or '0'})"
           for name, r in rules.items() if name.rsplit("_", 1)[0] == video]
    out.show(d.card([(video, 52, white),
                     (f"Trọn video, {n_frames / fps:.0f} giây, {src_w}×{src_h}, không cắt ghép".replace(".", ","), 28, grey),
                     (f"{len(labeled)} khung đã gán nhãn: dừng {args.hold_s:g} giây, so với nhãn".replace(".", ","), 28, grey),
                     ("Chọn vì chứa " + ", ".join(why) + " của quy tắc chọn khung ghi trước khi khoá" if why
                      else "Video do người chạy chỉ định", 24, grey),
                     (f"Mô hình: {args.title} · conf {args.conf:g}".replace(".", ","), 24, grey),
                     ("Xanh lá: thấy · Đỏ: bỏ sót · Vàng: báo nhầm · Xanh dương: box của mô hình", 24, (120, 230, 255))]),
             4.0, args.mo_s)
    head = f"{video} · {args.title} · không có telemetry"
    smoother, count, fade_next, index = BoxSmoother(args.giu_box), Count(), True, -1
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            index += 1
            canvas = cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
            thick = d.px(2)
            if index in labeled:
                path = labeled[index]
                gts, boxes, err = labeled_errors(args, path, src_w, src_h, run)
                count.add(err, len(gts))
                g, p = gts.reshape(-1, 4) * scale, boxes.reshape(-1, 4) * scale
                for b in p.astype(int):
                    cv2.rectangle(canvas, (b[0], b[1]), (b[2], b[3]), BLUE, thick)
                for _, j in err.tp:
                    ring(canvas, g[j], GREEN, d.px(3))
                for j in err.fn:
                    ring(canvas, g[j], RED, d.px(4))
                for i in err.fp:
                    ring(canvas, p[i], YELLOW, d.px(3))
                tag = f" · khung {rules[path.name]} của quy tắc chọn khung" if path.name in rules else ""
                d.bar(canvas, head + f" · khung {index}", 0, 20, white)
                line = f"KHUNG ĐÃ GÁN NHÃN: thấy {len(err.tp)}/{len(gts)} · bỏ sót {len(err.fn)} · báo nhầm {len(err.fp)}{tag}"
                d.bar(canvas, line, h - d.px(40) - d.px(42), 24, (120, 230, 255))
                d.bar(canvas, f"Cộng dồn video này: thấy {count.tp}/{count.gt} người · báo nhầm {count.fp}", h - d.px(40), 20, grey)
                out.fade_to(canvas, args.mo_s)
                out.write(canvas, args.hold_s)
                fade_next = True
                continue
            dets, _ = detector.detect(frame, index, index / fps)  # type: ignore[attr-defined]
            boxes = smoother.update(np.array([det.box_px for det in dets], float).reshape(-1, 4) * scale)
            for b in boxes.astype(int):
                cv2.rectangle(canvas, (b[0], b[1]), (b[2], b[3]), BLUE, thick)
            d.bar(canvas, head + f" · khung {index}", 0, 20, white)
            if fade_next:
                out.fade_to(canvas, args.mo_s)
                fade_next = False
            out.write(canvas)
        out.show(d.card([(video, 40, grey),
                         (f"Thấy {count.tp}/{count.gt} người có nhãn · báo nhầm {count.fp}", 44, white),
                         (f"Trên {len(labeled)} khung đã gán nhãn, ngưỡng vận hành; không phải AP50 (docs/results/flood.md)", 24, grey),
                         ("Video lũ có bản quyền: chỉ chiếu trong buổi bảo vệ", 24, (90, 90, 230))]), 5.0, args.mo_s)
        out.fade_to(np.zeros((h, w, 3), np.uint8), 2 * args.mo_s)
    finally:
        cap.release()
        out.close()
    print(f"{out.path}: {w}×{h}, {out.n / fps:.0f} giây; thấy {count.tp}/{count.gt}, báo nhầm {count.fp}")
    return count


def main() -> None:
    args = parse_args_with_config(build_parser())
    by_rule, rules = rule_videos(args.picks) if args.picks.exists() else ([], {})
    names = args.video or by_rule
    if not names:
        raise SystemExit(f"Không có video: chỉ định --video hoặc chạy tools/demo_panels.py để có {args.picks}")
    from edge.detector import YoloDetector  # ultralytics chỉ nạp ở đây, khi thật sự chạy

    detector = YoloDetector(args.model, mode="full", imgsz=args.imgsz, conf=args.conf, device=args.device)
    run = load_run(args.run)
    rows = []
    for video in names:
        if not (args.videos / f"{video}.mp4").exists():
            print(f"[bỏ qua] không có {args.videos / video}.mp4")
            continue
        c = render_video(video, rules, args, detector, run)
        rows.append({"video": video, "gt": c.gt, "tp": c.tp, "fp": c.fp})
    # Số in trên màn kết, để tài liệu trích từ file chứ không từ màn hình
    with (args.output / "tong.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["video", "gt", "tp", "fp"])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
