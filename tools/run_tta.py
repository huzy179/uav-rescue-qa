"""Tăng cường lúc suy luận (TTA, ROADMAP V6): dự đoán trên ảnh lật và/hoặc phóng to rồi gộp, toàn ảnh.

Mã đã khoá (6cb6b0e), nên đây là bản sao gọn của `scripts/run_baseline.py` có thêm --tta; định dạng `boxes.csv`,
`per_image.csv` giữ nguyên để chấm bằng `eval/eval_by_size.py`, `eval/compare_runs.py`. Cột `imgsz` là cỡ vào chính.

--tta (cố định trước khi chạy):
- ``none``: một lần dự đoán ở --imgsz (mốc, cùng công cụ để so được thời gian);
- ``flip``: ảnh gốc và ảnh lật ngang ở --imgsz;
- ``scale``: ảnh gốc ở --imgsz và ở --imgsz-up (phóng to, cho người nhỏ thêm pixel);
- ``flipscale``: bốn tổ hợp của hai cách trên;
- ``ultra``: TTA có sẵn của Ultralytics (``augment=True``: lật và thu nhỏ 0,83, 0,67).

Box của các lần dự đoán được ghép rồi lọc trùng bằng NMS không phân lớp (--merge-iou, mặc định 0,7 như Ultralytics),
giữ tối đa --max-det box. ``infer_ms`` gồm mọi lần dự đoán và bước gộp của một ảnh.

--save-passes (mặc định tắt, V13): ghi thêm box của từng lượt, chưa gộp, vào ``passes/<k>/boxes.csv`` và
``per_image.csv`` (k theo thứ tự lượt trong PASSES), để gộp lại bằng cách khác với ``tools/box_merge.py``.

Ví dụ:
    .venv/bin/python tools/run_tta.py --source data/processed/visdrone/images/val \\
        --model runs/train/E2c_s0/weights/best.pt --tta flip --output runs/visdrone/E2ctta-flip --device 0
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torchvision

from edge.device import pick_device
from edge.sampler import iter_frames
from eval.report import PERSON_CLASS_ID, box_rows, print_and_save_summary, summarize, write_csvs
from shared.config import parse_args_with_config
from shared.provenance import write_run_config

METHOD = "full"
PASSES = {
    "none": [(False, False)],
    "flip": [(False, False), (True, False)],
    "scale": [(False, False), (False, True)],
    "flipscale": [(False, False), (True, False), (False, True), (True, True)],
    "ultra": [(False, False)],
}


def unflip(boxes: np.ndarray, width: int) -> np.ndarray:
    """Đưa box dự đoán trên ảnh lật ngang về toạ độ ảnh gốc."""
    out = boxes.copy()
    out[:, 0], out[:, 2] = width - boxes[:, 2], width - boxes[:, 0]
    return out


def merge(boxes: list[np.ndarray], confs: list[np.ndarray], iou: float, max_det: int) -> tuple[np.ndarray, np.ndarray]:
    """Ghép box của các lần dự đoán, NMS không phân lớp, giữ tối đa max_det box theo conf giảm dần."""
    b = np.concatenate([x.reshape(-1, 4) for x in boxes]) if boxes else np.zeros((0, 4))
    c = np.concatenate(confs) if confs else np.zeros(0)
    if len(boxes) == 1 or not len(c):
        order = np.argsort(-c, kind="stable")[:max_det]
        return b[order], c[order]
    keep = torchvision.ops.nms(torch.as_tensor(b, dtype=torch.float32), torch.as_tensor(c, dtype=torch.float32), iou)
    keep = keep.numpy()[:max_det]
    return b[keep], c[keep]


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", type=Path, required=True, help="Thư mục ảnh")
    parser.add_argument("--model", required=True, help="Trọng số")
    parser.add_argument("--tta", choices=sorted(PASSES), default="none", help="Cách tăng cường lúc suy luận")
    parser.add_argument("--imgsz", type=int, default=1280, help="Cỡ vào chính")
    parser.add_argument("--imgsz-up", type=int, default=1600, help="Cỡ vào phóng to (scale, flipscale)")
    parser.add_argument("--merge-iou", type=float, default=0.7, help="IoU của NMS khi gộp các lần dự đoán")
    parser.add_argument("--conf", type=float, default=0.001, help="Ngưỡng conf")
    parser.add_argument("--max-det", type=int, default=1000, help="Số box tối đa mỗi ảnh")
    parser.add_argument("--device", default=None, help="Thiết bị")
    parser.add_argument("--max-frames", type=int, default=None, help="Giới hạn số ảnh")
    parser.add_argument("--output", type=Path, required=True, help="Thư mục kết quả")
    parser.add_argument("--save-passes", action="store_true", help="Ghi thêm box từng lượt, chưa gộp")
    return parse_args_with_config(parser)


def main() -> None:
    """Dự đoán từng ảnh theo --tta, ghi boxes.csv, per_image.csv, summary.csv, run_config.json."""
    args = parse_args()
    from ultralytics import YOLO

    device = pick_device(args.device)
    args.output.mkdir(parents=True, exist_ok=True)
    model = YOLO(args.model)
    write_run_config(args.output, Path(__file__).name, args.model, device, vars(args))
    kwargs: dict[str, Any] = dict(conf=args.conf, classes=[PERSON_CLASS_ID], max_det=args.max_det, device=device,
                                  verbose=False, augment=args.tta == "ultra")
    box_records: list[dict[str, Any]] = []
    image_records: list[dict[str, Any]] = []
    n_passes = len(PASSES[args.tta])
    pass_boxes: list[list[dict[str, Any]]] = [[] for _ in range(n_passes)]
    warmed = False
    for name, frame in iter_frames(args.source, max_frames=args.max_frames):
        if not warmed:
            for flip, up in PASSES[args.tta]:
                model.predict(frame[:, ::-1] if flip else frame, imgsz=args.imgsz_up if up else args.imgsz, **kwargs)
            warmed = True
        start = time.perf_counter()
        all_boxes, all_confs = [], []
        for flip, up in PASSES[args.tta]:
            image = np.ascontiguousarray(frame[:, ::-1]) if flip else frame
            result = model.predict(image, imgsz=args.imgsz_up if up else args.imgsz, **kwargs)[0]
            boxes = result.boxes.xyxy.cpu().numpy()
            all_boxes.append(unflip(boxes, frame.shape[1]) if flip else boxes)
            all_confs.append(result.boxes.conf.cpu().numpy())
        boxes, confs = merge(all_boxes, all_confs, args.merge_iou, args.max_det)
        infer_ms = (time.perf_counter() - start) * 1000.0
        if args.save_passes:
            for k in range(n_passes):
                pass_boxes[k].extend(box_rows(name, METHOD, args.imgsz, all_boxes[k], all_confs[k]))
        box_records.extend(box_rows(name, METHOD, args.imgsz, boxes, confs))
        image_records.append({"image": name, "method": METHOD, "imgsz": args.imgsz, "n_persons": len(confs),
                              "infer_ms": round(infer_ms, 2)})
    boxes_df, images_df = write_csvs(args.output, box_records, image_records)
    print_and_save_summary(args.output, summarize(boxes_df, images_df))
    if args.save_passes:
        for k in range(n_passes):
            counts: dict[str, int] = {}
            for r in pass_boxes[k]:
                counts[r["image"]] = counts.get(r["image"], 0) + 1
            (args.output / "passes" / str(k)).mkdir(parents=True, exist_ok=True)
            write_csvs(args.output / "passes" / str(k), pass_boxes[k],
                       [{**r, "n_persons": counts.get(r["image"], 0)} for r in image_records])
    print(f"{args.tta}: {len(image_records)} ảnh. Kết quả lưu tại: {args.output}")


if __name__ == "__main__":
    main()
