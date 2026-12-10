"""Video lũ cho màn "Lũ thật" của chế độ trình chiếu (showcase/): một video xếp chồng, nửa trên mộc, nửa dưới có lớp mô hình.

Trình duyệt vẽ video lên canvas và trộn hai nửa, nên lớp mô hình hiện dần lên đúng khung đang xem, không lệch nhịp như khi
phát hai video song song. Chữ và số do trang vẽ, đọc từ <video>.json, nên video không có chữ.

Như tools/flood_full.py: mọi khung nguồn, đúng nhịp gốc, mô hình chạy trên mọi khung (box xanh dương, làm mượt chỉ để xem);
trên khung đã gán nhãn, dự đoán lấy từ lần chấm (--run) và vòng xanh lá (thấy), đỏ (bỏ sót), vàng (báo nhầm), nên số khớp
số đã báo và khớp runs/demo/flood_full/tong.csv (showcase.build đối chiếu, lệch thì dừng). Video mặc định là nidarx-flood-1,
video chứa khung `tieu_bieu` và `loi` của quy tắc chọn khung (runs/demo/flood_panels/picks.csv); không chọn tay.
Video lũ có bản quyền: chỉ chiếu trong buổi bảo vệ.

Ra <output>/<video>.mp4 (H.264, rộng w, cao 2h) và <output>/<video>.json (các khung đã gán nhãn và số đếm).

Ví dụ:
    .venv/bin/python tools/flood_show.py --output runs/demo/flood_show     # cần GPU, khoảng 1 phút
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np

# Chạy dạng `python tools/flood_show.py` thì thư mục tools/ đứng đầu sys.path, không phải gốc dự án.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from console.errors import ImageErrors  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from tools.flood_full import out_size, rule_videos  # noqa: E402
from tools.flood_reel import BoxSmoother, Count, Writers, labeled_errors  # noqa: E402
from tools.flood_video import BLUE, GREEN, RED, YELLOW, labeled_frames, load_run, ring  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--video", default="nidarx-flood-1", help="Mã video (mặc định: video chứa khung tieu_bieu và loi)")
    parser.add_argument("--picks", type=Path, default=Path("runs/demo/flood_panels/picks.csv"),
                        help="picks.csv của tools/demo_panels.py")
    parser.add_argument("--videos", type=Path, default=Path("data/raw/flood/videos"), help="Thư mục video gốc")
    parser.add_argument("--flood", type=Path, default=Path("data/processed/flood"), help="Tập lũ đã chuyển nhãn")
    parser.add_argument("--split", default="test")
    parser.add_argument("--run", type=Path, default=Path("runs/flood/E2c"), help="Lần chấm trên tập lũ (boxes.csv)")
    parser.add_argument("--model", default="runs/train/E2c_s0/weights/best.pt", help="Mô hình chạy trên mọi khung")
    parser.add_argument("--imgsz", type=int, default=1280, help="Như configs/experiments/E2c_flood.yaml")
    parser.add_argument("--conf", type=float, default=0.25, help="Ngưỡng conf vận hành")
    parser.add_argument("--iou", type=float, default=0.5, help="Ngưỡng IoU khi so với nhãn")
    parser.add_argument("--giu-box", type=int, default=4, help="Chỉ để xem: giữ box thêm bao nhiêu khung khi mô hình lỡ")
    parser.add_argument("--max-width", type=int, default=1920)
    parser.add_argument("--min-height", type=int, default=720)
    parser.add_argument("--device", default=None)
    parser.add_argument("--output", type=Path, default=Path("runs/demo/flood_show"))
    return parser


def stack(raw: np.ndarray, layer: np.ndarray) -> np.ndarray:
    """Nửa trên mộc, nửa dưới có lớp mô hình."""
    return np.vstack([raw, layer])


def frame_record(index: int, rule: str | None, err: ImageErrors, n_gt: int) -> dict[str, Any]:
    return {"i": index, "rule": rule, "gt": n_gt, "tp": len(err.tp), "fn": len(err.fn), "fp": len(err.fp)}


def summary(video: str, fps: float, w: int, h: int, n: int, frames: list[dict[str, Any]], count: Count) -> dict[str, Any]:
    return {"video": video, "fps": fps, "w": w, "h": h, "n": n, "frames": frames,
            "total": {"gt": count.gt, "tp": count.tp, "fp": count.fp}}


def render(args: argparse.Namespace, rules: dict[str, str], detector: object,
           run: dict[str, tuple[np.ndarray, np.ndarray]]) -> dict[str, Any]:
    labeled = labeled_frames(args.flood / "images" / args.split, args.video)
    cap = cv2.VideoCapture(str(args.videos / f"{args.video}.mp4"))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    src_w, src_h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    w, h = out_size(src_w, src_h, args.max_width, args.min_height)
    scale, k = w / src_w, h / 720
    thick = max(1, round(2 * k))
    out = Writers(args.output, fps, name=args.video, size=(w, 2 * h))
    smoother, count, frames, index = BoxSmoother(args.giu_box), Count(), [], -1
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            index += 1
            raw = cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
            layer = raw.copy()
            if index in labeled:
                path = labeled[index]
                gts, boxes, err = labeled_errors(args, path, src_w, src_h, run)
                count.add(err, len(gts))
                frames.append(frame_record(index, rules.get(path.name), err, len(gts)))
                g, p = gts.reshape(-1, 4) * scale, boxes.reshape(-1, 4) * scale
                for b in p.astype(int):
                    cv2.rectangle(layer, (b[0], b[1]), (b[2], b[3]), BLUE, thick)
                for _, j in err.tp:
                    ring(layer, g[j], GREEN, round(3 * k))
                for j in err.fn:
                    ring(layer, g[j], RED, round(4 * k))
                for i in err.fp:
                    ring(layer, p[i], YELLOW, round(3 * k))
            else:
                dets, _ = detector.detect(frame, index, index / fps)  # type: ignore[attr-defined]
                for b in smoother.update(np.array([d.box_px for d in dets], float).reshape(-1, 4) * scale).astype(int):
                    cv2.rectangle(layer, (b[0], b[1]), (b[2], b[3]), BLUE, thick)
            out.write(stack(raw, layer))
    finally:
        cap.release()
        out.close()
    data = summary(args.video, fps, w, h, index + 1, frames, count)
    (args.output / f"{args.video}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{out.path}: {w}×{2 * h}, {index + 1} khung; {len(frames)} khung đã gán nhãn; thấy {count.tp}/{count.gt}, báo nhầm {count.fp}")
    return data


def main() -> None:
    args = parse_args_with_config(build_parser())
    _, rules = rule_videos(args.picks) if args.picks.exists() else ([], {})
    from edge.detector import YoloDetector  # ultralytics chỉ nạp ở đây, khi thật sự chạy

    detector = YoloDetector(args.model, mode="full", imgsz=args.imgsz, conf=args.conf, device=args.device)
    render(args, rules, detector, load_run(args.run))


if __name__ == "__main__":
    main()
