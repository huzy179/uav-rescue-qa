"""Recall vận hành theo độ sáng vùng người (ROADMAP V3): người ở vùng tối có bị bỏ sót nhiều hơn, tăng sáng có cứu không.

Độ sáng của một người là trung bình kênh L (Lab, 0–255) trong box nhãn, đọc trên **ảnh gốc** (--images), để mọi lần
chạy (kể cả lần chạy trên ảnh đã tăng sáng) được chia nhóm giống nhau. Nhóm cố định trước: tối < 64, vừa 64–128,
sáng ≥ 128 (--edges). Recall vận hành: so khớp tham lam theo conf giảm dần các box có conf ≥ --conf, IoU ≥ --iou.
Hiệu so với lần chạy mốc (--runs đầu tiên) bằng bootstrap cặp theo ảnh hoặc theo video (--cluster-pattern).

Ví dụ:
    .venv/bin/python tools/recall_by_brightness.py --runs runs/visdrone/E2cen-none runs/visdrone/E2cen-gamma08 \\
        --images data/processed/visdrone/images/val --labels data/processed/visdrone/labels/val \\
        --cluster-pattern '^(\\d+)_' --output runs/visdrone/brightness_enhance
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from eval.eval_by_size import image_clusters, load_ground_truth
from eval.metrics import _draw_counts, iou_matrix
from shared.config import parse_args_with_config
from shared.provenance import write_run_config

EDGES = [0.0, 64.0, 128.0, 256.0]


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, nargs="+", required=True, help="Thư mục có boxes.csv; lần đầu là mốc")
    parser.add_argument("--images", type=Path, required=True, help="Thư mục ảnh gốc (để đo độ sáng)")
    parser.add_argument("--labels", type=Path, required=True, help="Thư mục nhãn YOLO")
    parser.add_argument("--edges", type=float, nargs="+", default=EDGES, help="Biên các nhóm độ sáng L")
    parser.add_argument("--conf", type=float, default=0.25, help="Ngưỡng conf vận hành")
    parser.add_argument("--iou", type=float, default=0.5, help="Ngưỡng IoU")
    parser.add_argument("--bootstrap", type=int, default=1000, help="Số lần bootstrap")
    parser.add_argument("--cluster-pattern", default=None, help="Regex mã video để bootstrap theo video")
    parser.add_argument("--output", type=Path, required=True, help="Thư mục kết quả")
    return parse_args_with_config(parser)


def box_brightness(image_bgr: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    """Trung bình kênh L (Lab) trong từng box xyxy; box rỗng sau khi cắt mép cho NaN."""
    lum = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2LAB)[:, :, 0]
    h, w = lum.shape
    out = np.full(len(boxes), np.nan)
    for k, (x1, y1, x2, y2) in enumerate(boxes):
        xa, ya = max(0, int(np.floor(x1))), max(0, int(np.floor(y1)))
        xb, yb = min(w, int(np.ceil(x2))), min(h, int(np.ceil(y2)))
        if xb > xa and yb > ya:
            out[k] = float(lum[ya:yb, xa:xb].mean())
    return out


def matched_gt(pred_boxes: np.ndarray, pred_confs: np.ndarray, gt_boxes: np.ndarray, conf: float,
               iou_thr: float) -> np.ndarray:
    """Nhãn nào được một box conf ≥ ngưỡng khớp (tham lam theo conf giảm dần, mỗi nhãn một box)."""
    hit = np.zeros(len(gt_boxes), dtype=bool)
    keep = pred_confs >= conf
    if not len(gt_boxes) or not keep.any():
        return hit
    boxes, confs = pred_boxes[keep], pred_confs[keep]
    ious = iou_matrix(boxes, gt_boxes)
    for i in np.argsort(-confs, kind="stable"):
        cand = np.where((ious[i] >= iou_thr) & ~hit)[0]
        if len(cand):
            hit[cand[np.argmax(ious[i, cand])]] = True
    return hit


def bin_counts(hits: list[np.ndarray], bins: list[np.ndarray], n_bins: int) -> tuple[np.ndarray, np.ndarray]:
    """Số nhãn được khớp và tổng số nhãn của từng ảnh, theo nhóm: hai mảng (số ảnh, n_bins)."""
    tp = np.zeros((len(hits), n_bins))
    gt = np.zeros((len(hits), n_bins))
    for i, (h, b) in enumerate(zip(hits, bins)):
        valid = b >= 0
        np.add.at(tp[i], b[valid], h[valid])
        np.add.at(gt[i], b[valid], 1)
    return tp, gt


def main() -> None:
    """Đo độ sáng từng người, recall vận hành từng nhóm của mỗi lần chạy, hiệu so với mốc."""
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    names = sorted(pd.read_csv(args.runs[0] / "per_image.csv")["image"])
    gt = load_ground_truth(names, args.images, args.labels, [0], None)
    by_stem = {p.stem: p for p in args.images.iterdir()}
    n_bins = len(args.edges) - 1
    labels = [f"{args.edges[k]:g}-{args.edges[k + 1]:g}" for k in range(n_bins)]
    bins = []
    for name in gt:
        boxes = gt[name][0]
        lum = box_brightness(cv2.imread(str(by_stem[Path(name).stem])), boxes) if len(boxes) else np.zeros(0)
        b = np.digitize(lum, args.edges[1:-1])
        b[np.isnan(lum)] = -1
        bins.append(b)
    clusters = image_clusters(list(gt), args.cluster_pattern)
    counts = {}
    for run in args.runs:
        boxes = pd.read_csv(run / "boxes.csv")
        groups = {n: g for n, g in boxes.groupby("image")}
        hits = []
        for name in gt:
            g = groups.get(name)
            pb = g[["x1", "y1", "x2", "y2"]].to_numpy(float) if g is not None else np.zeros((0, 4))
            pc = g["conf"].to_numpy(float) if g is not None else np.zeros(0)
            hits.append(matched_gt(pb, pc, gt[name][0], args.conf, args.iou))
        counts[run] = bin_counts(hits, bins, n_bins)
    ref = args.runs[0]
    rng = np.random.default_rng(0)
    draws = np.array([_draw_counts(rng, len(gt), clusters) for _ in range(args.bootstrap)])
    rows = []
    tp_ref, gt_all = counts[ref]
    for run in args.runs:
        tp, _ = counts[run]
        for k, label in enumerate(labels):
            n = gt_all[:, k].sum()
            recall = tp[:, k].sum() / n if n else np.nan
            boot = (draws @ tp[:, k]) / np.maximum(draws @ gt_all[:, k], 1)
            diff = recall - (tp_ref[:, k].sum() / n if n else np.nan)
            boot_diff = boot - (draws @ tp_ref[:, k]) / np.maximum(draws @ gt_all[:, k], 1)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            dlo, dhi = np.percentile(boot_diff, [2.5, 97.5])
            rows.append({"run": str(run), "brightness": label, "n_gt": int(n), "recall": round(recall, 4),
                         "recall_lo": round(lo, 4), "recall_hi": round(hi, 4), "diff_vs_ref": round(diff, 4),
                         "diff_lo": round(dlo, 4), "diff_hi": round(dhi, 4),
                         "significant": bool(run != ref and (dlo > 0 or dhi < 0))})
    table = pd.DataFrame(rows)
    table.to_csv(args.output / "recall_by_brightness.csv", index=False)
    write_run_config(args.output, Path(__file__).name, None, None, vars(args))
    print(f"Mốc: {ref}; recall ở conf ≥ {args.conf:g}, IoU ≥ {args.iou:g}; nhóm theo L trung bình trong box nhãn.")
    print(table.to_string(index=False))
    print(f"\nKết quả lưu tại: {args.output}")


if __name__ == "__main__":
    main()
