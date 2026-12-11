"""Màn "Thước pixel" của trình chiếu: cùng một người SeaDronesSee, thu nhỏ dần từ 64 xuống 4 px, mô hình chạy thật ở
từng mức (cần GPU; chạy trước buổi bảo vệ, trình chiếu chỉ phát lại).

Chọn người theo quy tắc chỉ đọc nhãn, đặt ngày 12/12/2026 (sau khi đã có đường recall của `e6_sds_pilot.md`, trước
khi chạy công cụ này): trong tập val SeaDronesSee (`data/processed/sds_det`), người có cạnh ngắn gần --start-px nhất;
hoà thì tên ảnh, rồi thứ tự trong file nhãn. Không xem kết quả mô hình khi chọn.

Mỗi mức: thu nhỏ **cả khung** bằng INTER_AREA (như `tools/rescale_dataset.py`) để người có cạnh ngắn bằng mức đó,
chạy bộ cắt ô của pipeline đúng giao thức `e6_sds_pilot.md` (ô 640, chồng 0,2, không lượt toàn ảnh, imgsz 640: mạng
thấy 1 pixel ảnh = 1 pixel), so khớp tham lam ở IoU --iou với dự đoán conf ≥ --conf. Thu nhỏ k lần tương đương bay
cao gấp k lần với cùng camera (không mô phỏng nhiễu, nhoè của camera thật), nên ghi kèm độ cao tương đương.

Ghi `<output>/ruler.json` và ảnh cắt `crop_<mức>.png` (ô vuông 7 lần cỡ người quanh người, chưa phóng to; trang
trình chiếu phóng to không làm mượt để thấy từng pixel).

Ví dụ:
    .venv/bin/python tools/pixel_ruler.py --output runs/demo/pixel_ruler
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.metrics import load_yolo_labels  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402
from tools.flood_by_video import match_hits  # noqa: E402

MODELS = {"E1": "yolo26s.pt", "E2c": "runs/train/E2c_s0/weights/best.pt"}
LEVELS = [64, 48, 32, 24, 16, 12, 8, 6, 4]
CROP_MULT = 7


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=Path("data/processed/sds_det"))
    parser.add_argument("--split", default="val")
    parser.add_argument("--start-px", type=float, default=64.0, help="Chọn người có cạnh ngắn gần số này nhất")
    parser.add_argument("--levels", type=float, nargs="+", default=LEVELS, help="Cạnh ngắn người ở từng mức (px)")
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--iou", type=float, default=0.5)
    parser.add_argument("--device", default="0")
    parser.add_argument("--output", type=Path, default=Path("runs/demo/pixel_ruler"))
    return parse_args_with_config(parser)


def short_side(boxes: np.ndarray) -> np.ndarray:
    return np.round(np.minimum(boxes[:, 2] - boxes[:, 0], boxes[:, 3] - boxes[:, 1]), 2)


def pick_person(sizes: list[tuple[str, int, float]], start_px: float) -> tuple[str, int, float]:
    """Quy tắc chọn: cạnh ngắn gần start_px nhất; hoà thì tên ảnh, rồi thứ tự nhãn. sizes: (ảnh, chỉ số, cạnh ngắn)."""
    if not sizes:
        raise ValueError("Không có người nào để chọn")
    return min(sizes, key=lambda s: (abs(s[2] - start_px), s[0], s[1]))


def crop_window(box: np.ndarray, side_px: float, width: int, height: int) -> tuple[int, int, int]:
    """Ô vuông CROP_MULT lần cỡ người, tâm ở tâm người: (x0, y0, cạnh); có thể ra ngoài khung (phần đó tô đen)."""
    size = max(8, int(round(CROP_MULT * side_px)))
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return int(round(cx - size / 2)), int(round(cy - size / 2)), size


def cut(frame: np.ndarray, x0: int, y0: int, size: int) -> np.ndarray:
    """Cắt ô vuông, phần ngoài khung để đen."""
    out = np.zeros((size, size, 3), dtype=frame.dtype)
    h, w = frame.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(w, x0 + size), min(h, y0 + size)
    if xa < xb and ya < yb:
        out[ya - y0 : yb - y0, xa - x0 : xb - x0] = frame[ya:yb, xa:xb]
    return out


def in_crop(boxes: np.ndarray, x0: int, y0: int, size: int) -> list[list[float]]:
    """Box có phần nằm trong ô, quy về toạ độ ô."""
    keep = (boxes[:, 2] > x0) & (boxes[:, 0] < x0 + size) & (boxes[:, 3] > y0) & (boxes[:, 1] < y0 + size)
    return [[round(float(v), 2) for v in b] for b in boxes[keep] - [x0, y0, x0, y0]]


def main() -> None:
    args = parse_args()
    from edge.detector import YoloDetector

    args.output.mkdir(parents=True, exist_ok=True)
    images_dir, labels_dir = args.data / "images" / args.split, args.data / "labels" / args.split
    sizes, shapes = [], {}  # shapes: (rộng, cao) theo tên ảnh
    for path in sorted(images_dir.glob("*.jpg")):
        w, h = cv2.imread(str(path)).shape[1::-1]
        shapes[path.stem] = (w, h)
        gt = load_yolo_labels(labels_dir / f"{path.stem}.txt", w, h, [0])
        sizes += [(path.name, i, float(s)) for i, s in enumerate(short_side(gt))]
    name, index, side = pick_person(sizes, args.start_px)
    meta = pd.read_csv(args.data / f"meta_{args.split}.csv").set_index("image")
    altitude = float(meta.loc[name, "alt_agl_m"])
    frame = cv2.imread(str(images_dir / name))
    height, width = frame.shape[:2]
    gt_all = load_yolo_labels(labels_dir / f"{Path(name).stem}.txt", width, height, [0])
    print(f"Người được chọn: {name} #{index}, cạnh ngắn {side:g} px, độ cao {altitude:.1f} m, {len(gt_all)} người trong khung")

    detectors = {m: YoloDetector(p, mode="tiled", imgsz=640, tile=640, overlap=0.2, conf=0.001, max_det=1000,
                                 device=args.device, full_pass=False) for m, p in MODELS.items()}
    levels = []
    for target in args.levels:
        k = side / target
        size = (max(1, round(width / k)), max(1, round(height / k)))
        small = cv2.resize(frame, size, interpolation=cv2.INTER_AREA if k > 1 else cv2.INTER_LINEAR)
        sx, sy = size[0] / width, size[1] / height
        gt = gt_all * [sx, sy, sx, sy]
        x0, y0, crop = crop_window(gt[index], target, *size)
        tag = f"{target:g}".replace(".", "_")
        cv2.imwrite(str(args.output / f"crop_{tag}.png"), cut(small, x0, y0, crop))
        level: dict[str, Any] = {"target_px": target, "factor": round(k, 4), "frame": list(size),
                                 "person_px": round(float(short_side(gt[index : index + 1])[0]), 2),
                                 "altitude_m": round(altitude * k, 1), "crop": f"crop_{tag}.png", "crop_size": crop,
                                 "person": in_crop(gt[index : index + 1], x0, y0, crop)[0],
                                 "others": in_crop(np.delete(gt, index, axis=0), x0, y0, crop), "models": {}}
        for m, det in detectors.items():
            dets, _ = det.detect(small, 0, 0.0, 1.0)
            preds = pd.DataFrame([[*d.box_px, d.conf] for d in dets if d.conf >= args.conf],
                                 columns=["x1", "y1", "x2", "y2", "conf"])
            hit, n_fp = match_hits(preds, gt, args.iou)
            boxes = preds[["x1", "y1", "x2", "y2"]].to_numpy(dtype=float).reshape(-1, 4)
            ious = [0.0] * len(boxes)
            if len(boxes):
                from eval.metrics import iou_matrix

                ious = iou_matrix(boxes, gt[index : index + 1])[:, 0].tolist()
            best = int(np.argmax(ious)) if len(boxes) else -1
            level["models"][m] = {
                "found": bool(hit[index]),
                "conf": round(float(preds["conf"].iloc[best]), 3) if hit[index] and best >= 0 else None,
                "frame_found": int(hit.sum()), "frame_people": len(gt), "frame_false": int(n_fp),
                "boxes": in_crop(boxes, x0, y0, crop),
            }
        levels.append(level)
        print(f"  {target:>4g} px (×{k:.2f}, ≈{altitude * k:.0f} m): "
              + ", ".join(f"{m} {'thấy' if v['found'] else 'không'} ({v['frame_found']}/{v['frame_people']})"
                          for m, v in level["models"].items()))
    out = {"image": name, "index": index, "start_px": side, "altitude_m": round(altitude, 1),
           "frame": [width, height], "conf": args.conf, "iou": args.iou,
           "rule": f"cạnh ngắn gần {args.start_px:g} px nhất trong tập val SeaDronesSee, chỉ đọc nhãn (đặt 12/12/2026)",
           "levels": levels}
    (args.output / "ruler.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    write_run_config(args.output, Path(__file__).name, ", ".join(MODELS.values()), args.device, vars(args))


if __name__ == "__main__":
    main()
