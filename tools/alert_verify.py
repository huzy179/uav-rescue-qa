"""Trạm mặt đất xem lại ảnh cắt của mỗi cảnh báo (việc V17 của ROADMAP, `docs/results/alert_verify.md`).

Trạm chỉ có ảnh cắt 256 × 256 JPEG UAV gửi kèm mỗi cảnh báo (`edge/alerts.py`, `crop_jpeg_base64`). Công cụ dựng lại
đúng ảnh đó từ khung gốc, chạy một mô hình trên nó, và giữ cảnh báo nếu có box người conf ≥ τ khớp với box cảnh báo
(IoU ≥ 0,3 hoặc tâm nằm trong, cùng luật với `eval/track_confirm_eval.py`). Cảnh báo không khớp bị đánh dấu "cần xem
lại". Đúng/nhầm của mỗi cảnh báo và số người được cảnh báo tính bằng chính hàm của `eval/track_confirm_eval.py`.

Đánh giá ngoài pipeline: trạm (`ground/`) đã khoá mã và không được import ultralytics, nên đây là công cụ riêng.

Ví dụ:
    .venv/bin/python tools/alert_verify.py \\
        --runs runs/sds/val-m100-DJI_0001-v21/geo runs/sds/val-m100-DJI_0001-v21/geo_10fps \\
               runs/sds/val-mavic-DJI_0065-v5/geo runs/sds/train-mavic-DJI_0064-v13/geo \\
        --models goc=yolo26s.pt chinh=runs/train/E2c_s0/weights/best.pt --out runs/alert_verify
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import statistics
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from edge.alerts import crop_jpeg_base64  # noqa: E402
from eval.track_confirm_eval import iou, match_track, read_jsonl, score  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

CROP = 256  # cỡ ảnh cắt mặc định của crop_jpeg_base64
Box = tuple[float, float, float, float]
Predictor = Callable[[np.ndarray], list[tuple[Box, float]]]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, nargs="+", required=True, help="Thư mục lần chạy có confirmations.jsonl; tên thư mục cha là tên video")
    parser.add_argument("--mot-root", type=Path, default=Path("data/processed/sds_mot"), help="Gốc dữ liệu SeaDronesSee-MOT đã chuyển (frames/, truth.json)")
    parser.add_argument("--models", nargs="+", required=True, help="Mô hình xem lại, dạng tên=đường_dẫn")
    parser.add_argument("--imgsz", type=int, default=640, help="Cỡ vào mạng khi chạy trên ảnh cắt")
    parser.add_argument("--tau", type=float, default=0.25, help="Ngưỡng conf để giữ cảnh báo (cố định trước)")
    parser.add_argument("--taus", type=float, nargs="+", default=[0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5], help="Các ngưỡng cho bảng mô tả")
    parser.add_argument("--iou", type=float, default=0.3, help="IoU tối thiểu để ghép (như track_confirm_eval)")
    parser.add_argument("--device", default=None, help="Thiết bị cho Ultralytics")
    parser.add_argument("--out", type=Path, required=True, help="Thư mục ghi alerts.csv, summary.csv")
    return parse_args_with_config(parser)


def crop_origin(width: int, height: int, box: Box, size: int = CROP) -> tuple[int, int]:
    """Góc trên trái của ảnh cắt, đúng công thức của crop_jpeg_base64 (tâm box, dời vào trong nếu sát mép)."""
    cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
    x0 = int(min(max(cx - size / 2.0, 0), max(width - size, 0)))
    y0 = int(min(max(cy - size / 2.0, 0), max(height - size, 0)))
    return x0, y0


def station_crop(frame: np.ndarray, box: Box, size: int = CROP) -> tuple[np.ndarray, Box]:
    """Ảnh cắt trạm nhận (giải mã từ đúng chuỗi JPEG UAV gửi) và box cảnh báo trong toạ độ ảnh cắt."""
    data = base64.b64decode(crop_jpeg_base64(frame, box, size))
    crop = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    x0, y0 = crop_origin(frame.shape[1], frame.shape[0], box, size)
    return crop, (box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0)


def matched_conf(dets: list[tuple[Box, float]], alert_box: Box, min_iou: float) -> float:
    """Conf cao nhất trong các box của bộ xem lại khớp với box cảnh báo; 0 nếu không có box nào khớp.

    Khớp: IoU ≥ min_iou hoặc tâm box xem lại nằm trong box cảnh báo.
    """
    best = 0.0
    for box, conf in dets:
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        inside = alert_box[0] <= cx <= alert_box[2] and alert_box[1] <= cy <= alert_box[3]
        if (iou(box, alert_box) >= min_iou or inside) and conf > best:
            best = conf
    return best


def label_alerts(confirmations: list[dict[str, Any]], truth: dict[int, list[dict[str, Any]]], min_iou: float) -> list[int | None]:
    """track_id của người thật khớp với mỗi cảnh báo (None là cảnh báo nhầm), bằng match_track của eval."""
    return [match_track(tuple(c["box_px"]), truth.get(c["frame_id"], []), min_iou) for c in confirmations]


def summarize(
    confirmations: list[dict[str, Any]], tids: list[int | None], keep: list[bool],
    truth: dict[int, list[dict[str, Any]]], processed: list[int], times: dict[int, float], min_iou: float,
) -> dict[str, int]:
    """Đếm cảnh báo nhầm, đúng bị loại và số người được cảnh báo trước/sau khi lọc."""
    before = score(confirmations, truth, processed, times, min_iou, 3)
    after = score([c for c, k in zip(confirmations, keep) if k], truth, processed, times, min_iou, 3)
    false = [k for t, k in zip(tids, keep) if t is None]
    true = [k for t, k in zip(tids, keep) if t is not None]
    return {
        "alerts": len(tids), "false": len(false), "false_removed": sum(not k for k in false),
        "true": len(true), "true_removed": sum(not k for k in true),
        "people_before": before["people_alerted"], "people_after": after["people_alerted"],
    }


def make_predictor(path: str, imgsz: int, device: str | None) -> Predictor:
    """Hàm chạy mô hình Ultralytics trên một ảnh, trả box người (lớp 0) kèm conf."""
    from ultralytics import YOLO

    model = YOLO(path)

    def predict(img: np.ndarray) -> list[tuple[Box, float]]:
        r = model.predict(img, imgsz=imgsz, conf=0.01, classes=[0], device=device, verbose=False)[0]
        return [(tuple(map(float, b)), float(c)) for b, c in zip(r.boxes.xyxy.tolist(), r.boxes.conf.tolist())]

    return predict


def main() -> None:
    """Dựng ảnh cắt cho mọi cảnh báo, chạy từng mô hình, ghi conf khớp và bảng tóm tắt theo τ."""
    args = parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    models = dict(m.split("=", 1) for m in args.models)
    predictors = {name: make_predictor(path, args.imgsz, args.device) for name, path in models.items()}
    rows: list[dict[str, Any]] = []
    data: dict[str, tuple[Any, ...]] = {}
    times_ms: dict[str, list[float]] = {name: [] for name in models}
    for run in args.runs:
        video = run.parent.name
        root = args.mot_root / video
        truth = {int(k): v for k, v in json.loads((root / "truth.json").read_text(encoding="utf-8")).items()}
        timings = read_jsonl(run / "timings.jsonl")
        confs = read_jsonl(run / "confirmations.jsonl")
        tids = label_alerts(confs, truth, args.iou)
        key = f"{video}/{run.name}"
        data[key] = (confs, tids, truth, [r["frame_id"] for r in timings], {r["frame_id"]: r["t"] for r in timings})
        for i, (c, tid) in enumerate(zip(confs, tids)):
            frame = cv2.imread(str(root / "frames" / f"{c['frame_id']:06d}.jpg"))
            if frame is None:
                raise FileNotFoundError(f"Không đọc được khung {c['frame_id']} của {video}")
            crop, box = station_crop(frame, tuple(c["box_px"]))
            row: dict[str, Any] = {"run": key, "idx": i, "t": c["t"], "frame_id": c["frame_id"], "true_alert": tid is not None, "track_id": tid}
            for name, predict in predictors.items():
                if not times_ms[name]:
                    predict(crop)  # chạy nóng, không tính giờ
                t0 = time.perf_counter()
                dets = predict(crop)
                times_ms[name].append((time.perf_counter() - t0) * 1000)
                row[f"conf_{name}"] = round(matched_conf(dets, box, args.iou), 4)
            rows.append(row)
    with (args.out / "alerts.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    summary = []
    for name in models:
        for tau in sorted(set(args.taus) | {args.tau}):
            total: dict[str, int] = {}
            for key, (confs, tids, truth, processed, times) in data.items():
                keep = [r[f"conf_{name}"] >= tau for r in rows if r["run"] == key]
                s = summarize(confs, tids, keep, truth, processed, times, args.iou)
                summary.append({"model": name, "tau": tau, "run": key, **s})
                total = {k: total.get(k, 0) + v for k, v in s.items()}
            summary.append({"model": name, "tau": tau, "run": "tat_ca", **total})
    with (args.out / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    timing = {name: {"median_ms": round(statistics.median(v), 2), "n": len(v)} for name, v in times_ms.items()}
    (args.out / "timing.json").write_text(json.dumps(timing, indent=2, ensure_ascii=False), encoding="utf-8")
    write_run_config(args.out, "tools/alert_verify.py", ",".join(models.values()), args.device, vars(args))
    for s in summary:
        if s["run"] == "tat_ca" and s["tau"] == args.tau:
            print(json.dumps(s, ensure_ascii=False))
    print(json.dumps(timing, ensure_ascii=False))


if __name__ == "__main__":
    main()
