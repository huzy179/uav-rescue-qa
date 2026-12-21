"""Người bị sót ở một khung có được thấy ở khung đã xử lý ngay trước không (ROADMAP V5, chẩn đoán gộp nhiều khung).

Gộp nhiều khung chỉ cứu được người bị sót ở khung t nếu khung trước có box của người đó. Công cụ này đếm, trên các đoạn
SeaDronesSee-MOT (truth.json có track_id): mỗi lần một người (track) có mặt ở khung t mà không được box nào conf ≥ --conf
khớp (IoU ≥ --iou), người đó có được khớp ở ít nhất một trong --lags khung đã xử lý trước không.

Ví dụ:
    .venv/bin/python tools/miss_persistence.py --runs runs/sds_mot_fusion/det --data data/processed/sds_mot \\
        --prefix val- --output runs/sds_mot_fusion/miss_persistence.csv
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Chạy dạng `python tools/miss_persistence.py` thì thư mục tools/ đứng đầu sys.path, không phải gốc dự án.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared.config import parse_args_with_config  # noqa: E402
from tools.recall_by_brightness import matched_gt  # noqa: E402


def persistence(hits: list[dict[int, bool]], lags: int) -> tuple[int, int, int]:
    """(số lần có mặt, số lần bị sót, số lần bị sót mà được thấy ở một trong `lags` khung trước khi người đó có mặt)."""
    present = missed = rescued = 0
    for t, frame in enumerate(hits):
        for track, hit in frame.items():
            present += 1
            if hit:
                continue
            missed += 1
            if any(hits[s].get(track, False) for s in range(max(0, t - lags), t)):
                rescued += 1
    return present, missed, rescued


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, required=True, help="Thư mục chứa <đoạn>/boxes.csv")
    parser.add_argument("--data", type=Path, required=True, help="Thư mục sds_mot (truth.json)")
    parser.add_argument("--prefix", default="val-", help="Tiền tố tên đoạn")
    parser.add_argument("--lags", type=int, nargs="+", default=[1, 2], help="Số khung đã xử lý nhìn lại")
    parser.add_argument("--conf", type=float, default=0.25, help="Ngưỡng conf")
    parser.add_argument("--iou", type=float, default=0.5, help="Ngưỡng IoU")
    parser.add_argument("--output", type=Path, required=True, help="File CSV kết quả")
    return parse_args_with_config(parser)


def main() -> None:
    """Đếm theo từng đoạn và cộng dồn."""
    args = parse_args()
    rows = []
    for clip in sorted(p for p in args.runs.iterdir() if (p / "boxes.csv").is_file() and p.name.startswith(args.prefix)):
        names = sorted(pd.read_csv(clip / "per_image.csv")["image"], key=lambda n: int(Path(n).stem))
        boxes = pd.read_csv(clip / "boxes.csv")
        groups = {n: g for n, g in boxes.groupby("image")}
        truth = json.loads((args.data / clip.name / "truth.json").read_text())
        hits = []
        for name in names:
            people = truth.get(str(int(Path(name).stem)), [])
            gt = np.array([p["box"] for p in people], dtype=float).reshape(-1, 4)
            g = groups.get(name)
            pb = g[["x1", "y1", "x2", "y2"]].to_numpy(float) if g is not None else np.zeros((0, 4))
            pc = g["conf"].to_numpy(float) if g is not None else np.zeros(0)
            hit = matched_gt(pb, pc, gt, args.conf, args.iou)
            hits.append({p["track_id"]: bool(h) for p, h in zip(people, hit)})
        for lag in args.lags:
            present, missed, rescued = persistence(hits, lag)
            rows.append({"clip": clip.name, "lags": lag, "present": present, "missed": missed, "seen_before": rescued})
    table = pd.DataFrame(rows)
    total = table.groupby("lags")[["present", "missed", "seen_before"]].sum().reset_index().assign(clip="tất cả")
    table = pd.concat([table, total], ignore_index=True)
    table["missed_rate"] = (table["missed"] / table["present"]).round(4)
    table["seen_before_rate"] = (table["seen_before"] / table["missed"]).round(4)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
