"""Gộp phát hiện qua nhiều khung liền nhau (ROADMAP V5): cứu người bị sót ở từng khung khi xử lý dày khung.

Detector chạy ở nhiều khung mỗi giây (ví dụ 10, `tools/sds_mot_subsample.py` rồi `scripts/run_tiled.py`). Với khung t,
gộp box của k khung đã xử lý trước đó và khung t (chỉ dùng quá khứ, chạy được thời gian thực):

1. xếp mọi box trong cửa sổ theo conf giảm dần; lấy box chưa dùng có conf cao nhất làm hạt nhân;
2. ở mỗi khung khác trong cửa sổ, ghép box chưa dùng có tâm gần hạt nhân nhất nếu khoảng cách tâm ≤ alpha × cạnh dài
   của hạt nhân (mỗi khung nhiều nhất một box);
3. điểm của cụm = tổng conf các box chia cho số khung trong cửa sổ (khung vắng tính 0), như cách tính lại điểm theo
   chuỗi của Seq-NMS; box của cụm lấy ở khung mới nhất có mặt trong cụm.

Box ổn định qua nhiều khung được giữ điểm cao; box chỉ loé một khung bị hạ điểm; người bị sót ở khung t nhưng thấy ở
khung trước được điền lại. Ghép trong không gian ảnh, nên hợp khi ảnh dịch ít giữa hai khung đã xử lý.

Chọn (k, alpha) trên các đoạn --fit theo AP50 (nhóm tất cả), rồi chấm trên các đoạn --test: AP50 và recall vận hành
theo nhóm cỡ. Điểm gộp có thang khác conf gốc, nên recall của bản gộp đọc ở ngưỡng làm precision bằng precision của bản
một khung ở --base-conf (ngưỡng chọn trên --fit, như tools/int8_conf.py). Bootstrap cặp theo đoạn video.

Ví dụ:
    .venv/bin/python tools/temporal_fusion.py --runs runs/sds_mot_fusion/det --data data/processed/sds_mot \\
        --fit-prefix train- --test-prefix val- --output runs/sds_mot_fusion
"""

from __future__ import annotations

import argparse
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

# Chạy dạng `python tools/temporal_fusion.py` thì thư mục tools/ đứng đầu sys.path, không phải gốc dự án.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.metrics import (  # noqa: E402
    ALL_SIZES,
    SIZE_RANGES,
    average_precision,
    match_image,
    merge_matches,
    operating_point,
    paired_bootstrap,
)
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402
from tools.int8_conf import curve, rescale, select_threshold  # noqa: E402

Frame = tuple[np.ndarray, np.ndarray]  # (box xyxy (n, 4), conf (n,))
GRID_CONF = [round(0.01 * k, 2) for k in range(2, 51)]


def fuse_window(window: list[Frame], alpha: float) -> Frame:
    """Gộp các khung của cửa sổ (khung cuối là khung hiện tại) thành box và điểm cho khung hiện tại."""
    n_frames = len(window)
    boxes = np.concatenate([w[0].reshape(-1, 4) for w in window]) if window else np.zeros((0, 4))
    confs = np.concatenate([w[1] for w in window]) if window else np.zeros(0)
    frame_of = np.concatenate([np.full(len(w[1]), j) for j, w in enumerate(window)]) if window else np.zeros(0, int)
    if not len(confs):
        return np.zeros((0, 4)), np.zeros(0)
    centres = (boxes[:, :2] + boxes[:, 2:]) / 2
    sides = np.maximum(boxes[:, 2] - boxes[:, 0], boxes[:, 3] - boxes[:, 1])
    used = np.zeros(len(confs), dtype=bool)
    out_boxes, out_confs = [], []
    for seed in np.argsort(-confs, kind="stable"):
        if used[seed]:
            continue
        used[seed] = True
        members = [seed]
        dist = np.hypot(*(centres - centres[seed]).T)
        for j in range(n_frames):
            if j == frame_of[seed]:
                continue
            cand = np.where((frame_of == j) & ~used & (dist <= alpha * sides[seed]))[0]
            if len(cand):
                best = cand[np.argmin(dist[cand])]
                used[best] = True
                members.append(best)
        latest = max(members, key=lambda m: frame_of[m])
        out_boxes.append(boxes[latest])
        out_confs.append(confs[members].sum() / n_frames)
    return np.array(out_boxes), np.array(out_confs)


def fuse_clip(frames: list[Frame], k: int, alpha: float) -> list[Frame]:
    """Gộp cả đoạn: khung t dùng các khung max(0, t − k) … t."""
    return [fuse_window(frames[max(0, t - k): t + 1], alpha) for t in range(len(frames))]


def match_clip(frames: list[Frame], truth: list[np.ndarray], iou: float) -> dict[str, list]:
    """Kết quả so khớp từng khung theo nhóm cỡ (như eval.eval_by_size.evaluate_config)."""
    return {label: [match_image(b, c, g, rng, iou) for (b, c), g in zip(frames, truth)]
            for label, rng in SIZE_RANGES.items()}


def load_clip(run: Path, clip_dir: Path, min_conf: float) -> tuple[list[Frame], list[np.ndarray]]:
    """Box dự đoán (conf ≥ min_conf) và box nhãn của từng khung đã xử lý, theo thứ tự khung."""
    names = sorted(pd.read_csv(run / "per_image.csv")["image"], key=lambda n: int(Path(n).stem))
    boxes = pd.read_csv(run / "boxes.csv")
    boxes = boxes[boxes["conf"] >= min_conf]
    groups = {n: g for n, g in boxes.groupby("image")}
    truth = json.loads((clip_dir / "truth.json").read_text())
    frames, gts = [], []
    for name in names:
        g = groups.get(name)
        frames.append((g[["x1", "y1", "x2", "y2"]].to_numpy(float) if g is not None else np.zeros((0, 4)),
                       g["conf"].to_numpy(float) if g is not None else np.zeros(0)))
        people = truth.get(str(int(Path(name).stem)), [])
        gts.append(np.array([p["box"] for p in people], dtype=float).reshape(-1, 4))
    return frames, gts


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, required=True, help="Thư mục chứa <đoạn>/boxes.csv của detector")
    parser.add_argument("--data", type=Path, required=True, help="Thư mục sds_mot (truth.json từng đoạn)")
    parser.add_argument("--fit-prefix", default="train-", help="Tiền tố tên đoạn để chọn tham số")
    parser.add_argument("--test-prefix", default="val-", help="Tiền tố tên đoạn để kiểm chứng")
    parser.add_argument("--k", type=int, nargs="+", default=[1, 2, 4], help="Số khung quá khứ trong cửa sổ")
    parser.add_argument("--alpha", type=float, nargs="+", default=[0.5, 1.0], help="Khoảng tâm tối đa / cạnh dài box")
    parser.add_argument("--min-conf", type=float, default=0.05, help="Bỏ box dưới ngưỡng này trước khi gộp")
    parser.add_argument("--base-conf", type=float, default=0.25, help="Ngưỡng vận hành của bản một khung")
    parser.add_argument("--iou", type=float, nargs="+", default=[0.5, 0.3], help="IoU khi chấm (cái đầu dùng để chọn)")
    parser.add_argument("--bootstrap", type=int, default=1000, help="Số lần bootstrap")
    parser.add_argument("--output", type=Path, required=True, help="Thư mục kết quả")
    return parse_args_with_config(parser)


def main() -> None:
    """Chọn (k, alpha) và ngưỡng trên --fit, chấm trên --test, ghi CSV."""
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    clips = sorted(p.name for p in args.runs.iterdir() if (p / "boxes.csv").is_file())
    data = {c: load_clip(args.runs / c, args.data / c, args.min_conf) for c in clips}
    fit = [c for c in clips if c.startswith(args.fit_prefix)]
    test = [c for c in clips if c.startswith(args.test_prefix)]
    iou0 = args.iou[0]

    def parts_of(names: list[str], k: int | None, alpha: float, iou: float) -> tuple[dict[str, list], np.ndarray]:
        merged: dict[str, list] = {label: [] for label in SIZE_RANGES}
        clusters = []
        for c in names:
            frames, gts = data[c]
            fused = frames if k is None else fuse_clip(frames, k, alpha)
            for label, parts in match_clip(fused, gts, iou).items():
                merged[label].extend(parts)
            clusters.extend([c] * len(frames))
        return merged, np.array(clusters)

    base_fit, _ = parts_of(fit, None, 0.0, iou0)
    base_ap = average_precision(merge_matches(base_fit[ALL_SIZES]))
    base_r, base_p = operating_point(merge_matches(base_fit[ALL_SIZES]), args.base_conf)
    grid = []
    for k, alpha in product(args.k, args.alpha):
        fused_fit, _ = parts_of(fit, k, alpha, iou0)
        table = curve(fused_fit[ALL_SIZES], GRID_CONF)
        thr = select_threshold(table, base_r, base_p, "precision", args.base_conf)
        r, p = operating_point(merge_matches(fused_fit[ALL_SIZES]), thr)
        grid.append({"k": k, "alpha": alpha, "ap50": average_precision(merge_matches(fused_fit[ALL_SIZES])),
                     "threshold": thr, "recall": r, "precision": p})
        print(f"[chọn] k={k} alpha={alpha}: AP50 {grid[-1]['ap50']:.4f} (một khung {base_ap:.4f}); ngưỡng {thr:g}: "
              f"recall {r:.4f} (một khung {base_r:.4f}), precision {p:.4f} (một khung {base_p:.4f})")
    grid_df = pd.DataFrame(grid)
    grid_df.to_csv(args.output / "fit_grid.csv", index=False)
    best = grid_df.sort_values(["ap50", "k"], ascending=[False, True]).iloc[0]
    k, alpha, thr = int(best["k"]), float(best["alpha"]), float(best["threshold"])
    chosen = {"k": k, "alpha": alpha, "threshold": thr, "fit_clips": fit, "test_clips": test,
              "fit_base": {"ap50": base_ap, "recall": base_r, "precision": base_p}}
    (args.output / "chosen.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Chọn k={k}, alpha={alpha}, ngưỡng gộp {thr:g}")

    rows = []
    for iou in args.iou:
        base, clusters = parts_of(test, None, 0.0, iou)
        fused, _ = parts_of(test, k, alpha, iou)
        for label in SIZE_RANGES:
            metrics = {"AP50": (average_precision, base[label], fused[label]),
                       "recall": (lambda m: operating_point(m, args.base_conf)[0], base[label],
                                  rescale(fused[label], thr, args.base_conf))}
            if label == ALL_SIZES:
                metrics["precision"] = (lambda m: operating_point(m, args.base_conf)[1], base[label],
                                        rescale(fused[label], thr, args.base_conf))
            for name, (metric, pa, pb) in metrics.items():
                d = paired_bootstrap(pa, pb, metric, args.bootstrap, clusters=clusters)
                rows.append({"iou": iou, "size_bin": label, "metric": name, "single": round(d.a, 4),
                             "fused": round(d.b, 4), "diff": round(d.diff, 4), "diff_lo": round(d.lo, 4),
                             "diff_hi": round(d.hi, 4), "significant": bool(d.lo > 0 or d.hi < 0),
                             "n_gt": int(sum(p[2] for p in pa))})
    table = pd.DataFrame(rows)
    table.to_csv(args.output / "temporal_fusion.csv", index=False)
    write_run_config(args.output, Path(__file__).name, None, None, vars(args))
    print(table.to_string(index=False))
    print(f"\nKết quả lưu tại: {args.output}")


if __name__ == "__main__":
    main()
