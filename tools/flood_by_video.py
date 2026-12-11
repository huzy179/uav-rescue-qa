"""Tập test lũ đã khoá: ai được thấy, ở video nào, cỡ bao nhiêu pixel, theo px ảnh gốc và px mạng thực sự thấy.

Chỉ đọc lại dự đoán đã lưu (`runs/flood/<mô hình>/boxes.csv`) và nhãn đã khoá; không chạy mô hình, không chọn
tham số nào trên tập này. Đây là phép mô tả, bổ sung cho bảng theo nhóm cỡ của `docs/results/flood.md`.

Cách tính:

- Một người "được thấy" nếu khớp (IoU ≥ --iou) một dự đoán conf ≥ --conf trong phép so khớp tham lam trên **toàn
  ảnh**, như `eval.metrics.match_image` với dải cỡ (0, ∞). So khớp đi theo conf giảm dần nên kết quả trùng
  recall vận hành của `eval_by_size.py` ở nhóm "tất cả".
- **px ảnh gốc**: cạnh ngắn box nhãn trên khung gốc. **px vào mạng**: px ảnh gốc nhân hệ số letterbox của
  ultralytics khi chạy toàn ảnh ở --imgsz (r = imgsz / cạnh dài, có phóng to: 854×480 → 1,499; 1920×1080 →
  0,667). Mô hình có cắt ô (--tiled-models) thấy người ở cả ô 1:1 lẫn lượt toàn ảnh, nên lấy max(1, r).
- Khoảng tin cậy 95%: bootstrap theo nguồn (--cluster-pattern, như `scripts/eval_flood.sh`), seed 0.

Ví dụ:
    .venv/bin/python tools/flood_by_video.py --models E1 E2c E4tiled --tiled-models E4tiled \\
        --sds-curve runs/e6_sds/eval/recall_by_pixels.csv --output runs/flood/by_video
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.metrics import iou_matrix, load_yolo_labels  # noqa: E402
from eval.splits import group_of  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

# Bốn nhóm của eval_by_size.py và các nhóm mịn của eval/recall_by_pixels.py (giữ cùng cận để so được).
SIZE_BINS = [(0.0, 8.0, "<8"), (8.0, 16.0, "8-16"), (16.0, 32.0, "16-32"), (32.0, float("inf"), ">32")]
FINE_EDGES = [0.0, 4.0, 6.0, 8.0, 11.0, 16.0, 23.0, 32.0, 45.0, 64.0, 91.0, float("inf")]
CLUSTER = r"^(?:sanangelo-police|texas-xBvDRr6vy-k)?(.*?)_\d+$"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=Path("data/processed/flood"), help="Thư mục tập lũ đã khoá")
    parser.add_argument("--split", default="test")
    parser.add_argument("--runs", type=Path, default=Path("runs/flood"), help="Thư mục chứa <mô hình>/boxes.csv")
    parser.add_argument("--models", nargs="+", default=["E1", "E2c", "E4tiled"])
    parser.add_argument("--tiled-models", nargs="*", default=["E4tiled"], help="Mô hình chạy cắt ô 1:1 + toàn ảnh")
    parser.add_argument("--imgsz", type=int, default=1280, help="Cỡ ảnh của lượt toàn ảnh")
    parser.add_argument("--conf", type=float, default=0.25, help="Ngưỡng vận hành")
    parser.add_argument("--iou", type=float, default=0.5)
    parser.add_argument("--cluster-pattern", default=CLUSTER, help="Regex lấy mã nguồn cho bootstrap")
    parser.add_argument("--bootstrap", type=int, default=1000)
    parser.add_argument("--sds-curve", type=Path, help="recall_by_pixels.csv của SeaDronesSee để vẽ chồng")
    parser.add_argument("--output", type=Path, default=Path("runs/flood/by_video"))
    return parse_args_with_config(parser)


def video_of(stem: str) -> str:
    """Tên video của một khung: bỏ phần số khung ở cuối (washington-D4xd0xNP9Gg_000060 → washington-D4xd0xNP9Gg)."""
    return stem.rsplit("_", 1)[0]


def letterbox_scale(width: int, height: int, imgsz: int) -> float:
    """Hệ số ultralytics đổi khung về --imgsz khi chạy toàn ảnh (LetterBox, scaleup bật mặc định)."""
    return imgsz / max(width, height)


def match_hits(preds: pd.DataFrame, gt: np.ndarray, iou_thr: float) -> tuple[np.ndarray, int]:
    """So khớp tham lam theo conf giảm dần; trả về cờ được thấy của từng nhãn và số dự đoán không khớp (báo nhầm)."""
    hit = np.zeros(len(gt), dtype=bool)
    if preds.empty:
        return hit, 0
    boxes = preds[["x1", "y1", "x2", "y2"]].to_numpy(dtype=float)
    order = np.argsort(-preds["conf"].to_numpy(dtype=float))
    ious = iou_matrix(boxes, gt) if len(gt) else np.zeros((len(boxes), 0))
    n_fp = 0
    for i in order:
        cand = np.where((ious[i] >= iou_thr) & ~hit)[0]
        if len(cand):
            hit[cand[np.argmax(ious[i, cand])]] = True
        else:
            n_fp += 1
    return hit, n_fp


def boot_recall(people: pd.DataFrame, col: str, n_boot: int) -> tuple[float, float]:
    """Khoảng tin cậy 95% của recall, lấy mẫu lại theo nguồn (cột 'cluster')."""
    if people.empty or n_boot <= 0:
        return float("nan"), float("nan")
    by = people.groupby("cluster")[col].agg(["sum", "count"])
    clusters = by.index.to_numpy()
    rng = np.random.default_rng(0)
    vals = []
    for _ in range(n_boot):
        pick = rng.choice(len(clusters), len(clusters), replace=True)
        s, c = by["sum"].to_numpy()[pick].sum(), by["count"].to_numpy()[pick].sum()
        if c:
            vals.append(s / c)
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi)


def attach_attributes(people: pd.DataFrame, data: Path) -> pd.DataFrame:
    """Gắn thuộc tính người (ngập một phần, bị che: boxes_test.csv) và thẻ khung (tags_test.csv) vào từng người.

    Ghép box nhãn YOLO với box pixel trong boxes_test.csv cùng ảnh theo IoU lớn nhất; dưới 0,9 thì dừng, vì hai
    file cùng sinh từ một bản xuất CVAT nên phải trùng gần như tuyệt đối.
    """
    boxes = pd.read_csv(data / "boxes_test.csv")
    tags = pd.read_csv(data / "tags_test.csv")
    attrs = np.zeros((len(people), 2), dtype=int)
    for name, idx in people.groupby("image").groups.items():
        ref = boxes[boxes["image"] == name]
        ious = iou_matrix(people.loc[idx, ["x1", "y1", "x2", "y2"]].to_numpy(dtype=float),
                          ref[["x1", "y1", "x2", "y2"]].to_numpy(dtype=float))
        best = ious.argmax(axis=1)
        if (ious.max(axis=1) < 0.9).any():
            raise ValueError(f"{name}: box nhãn không khớp boxes_test.csv (IoU < 0,9)")
        attrs[people.index.get_indexer(idx)] = ref[["partly_submerged", "occluded"]].to_numpy()[best]
    people = people.copy()
    people["partly_submerged"], people["occluded"] = attrs[:, 0], attrs[:, 1]
    return people.merge(tags, on="image", how="left", validate="many_to_one")


ATTRS = ["occluded", "partly_submerged", "glare", "blur", "floating_debris"]


def miss_breakdown(people: pd.DataFrame, models: list[str]) -> pd.DataFrame:
    """Với từng mô hình và nhóm px vào mạng: số người, số bị bỏ sót, tỉ lệ có từng thuộc tính trong nhóm bỏ sót
    và nhóm được thấy, cùng recall khi có và không có thuộc tính."""
    rows = []
    for m in models:
        for lo, hi, label in [*SIZE_BINS, (0.0, float("inf"), "all")]:
            sub = people[(people[f"px_net_{m}"] >= lo) & (people[f"px_net_{m}"] < hi)]
            hit = sub[f"hit_{m}"].astype(bool)
            row = {"model": m, "size_net": label, "people": len(sub), "missed": int((~hit).sum())}
            for a in ATTRS:
                flag = sub[a].astype(bool)
                row[f"{a}_n"] = int(flag.sum())
                row[f"{a}_share_missed"] = flag[~hit].mean() if (~hit).any() else np.nan
                row[f"{a}_share_found"] = flag[hit].mean() if hit.any() else np.nan
                row[f"{a}_recall_with"] = hit[flag].mean() if flag.any() else np.nan
                row[f"{a}_recall_without"] = hit[~flag].mean() if (~flag).any() else np.nan
            rows.append(row)
    return pd.DataFrame(rows)


def bin_label(lo: float, hi: float) -> str:
    return f">={lo:g}" if hi == float("inf") else f"{lo:g}-{hi:g}"


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    write_run_config(args.output, Path(__file__).name, None, None, vars(args))
    images_dir, labels_dir = args.data / "images" / args.split, args.data / "labels" / args.split
    preds = {m: pd.read_csv(args.runs / m / "boxes.csv") for m in args.models}
    preds = {m: df[df["conf"] >= args.conf] for m, df in preds.items()}
    names = pd.read_csv(args.runs / args.models[0] / "per_image.csv")["image"].tolist()

    people, frames = [], []
    for name in names:
        stem = Path(name).stem
        path = next(p for p in images_dir.glob(f"{stem}.*"))
        with Image.open(path) as img:
            width, height = img.size
        gt = load_yolo_labels(labels_dir / f"{stem}.txt", width, height, [0])
        scale = letterbox_scale(width, height, args.imgsz)
        frame = {"image": name, "video": video_of(stem), "n_gt": len(gt)}
        hits = {}
        for m in args.models:
            hits[m], frame[f"fp_{m}"] = match_hits(preds[m][preds[m]["image"] == name], gt, args.iou)
        frames.append(frame)
        short = np.round(np.minimum(gt[:, 2] - gt[:, 0], gt[:, 3] - gt[:, 1]), 2) if len(gt) else []
        for k, side in enumerate(short):
            row = {"image": name, "video": video_of(stem), "cluster": group_of(stem, args.cluster_pattern),
                   "resolution": f"{width}x{height}", "scale": scale, "px_native": side, "px_net": side * scale,
                   "x1": gt[k, 0], "y1": gt[k, 1], "x2": gt[k, 2], "y2": gt[k, 3]}
            for m in args.models:
                row[f"hit_{m}"] = bool(hits[m][k])
                row[f"px_net_{m}"] = side * (max(1.0, scale) if m in args.tiled_models else scale)
            people.append(row)
    people_df, frames_df = pd.DataFrame(people), pd.DataFrame(frames)
    people_df = attach_attributes(people_df, args.data)
    people_df.to_csv(args.output / "per_person.csv", index=False)
    miss_breakdown(people_df, args.models).to_csv(args.output / "misses_by_px.csv", index=False)

    # Theo video.
    rows = []
    for video, group in frames_df.groupby("video", sort=True):
        ppl = people_df[people_df["video"] == video]
        res = ppl["resolution"].iloc[0] if len(ppl) else None
        if res is None:
            stem = Path(group["image"].iloc[0]).stem
            with Image.open(next(images_dir.glob(f"{stem}.*"))) as img:
                res = f"{img.size[0]}x{img.size[1]}"
        w, h = (int(v) for v in res.split("x"))
        row = {"video": video, "resolution": res, "scale": letterbox_scale(w, h, args.imgsz), "frames": len(group),
               "people": len(ppl), "median_px_native": ppl["px_native"].median() if len(ppl) else np.nan,
               "median_px_net": ppl["px_net"].median() if len(ppl) else np.nan}
        for m in args.models:
            row[f"found_{m}"] = int(ppl[f"hit_{m}"].sum()) if len(ppl) else 0
            row[f"recall_{m}"] = ppl[f"hit_{m}"].mean() if len(ppl) else np.nan
            row[f"fp_per_frame_{m}"] = group[f"fp_{m}"].sum() / len(group)
        rows.append(row)
    total = {"video": "TOTAL", "frames": len(frames_df), "people": len(people_df),
             "median_px_native": people_df["px_native"].median(), "median_px_net": people_df["px_net"].median()}
    for m in args.models:
        total[f"found_{m}"] = int(people_df[f"hit_{m}"].sum())
        total[f"recall_{m}"] = people_df[f"hit_{m}"].mean()
        total[f"fp_per_frame_{m}"] = frames_df[f"fp_{m}"].sum() / len(frames_df)
    by_video = pd.concat([pd.DataFrame(rows), pd.DataFrame([total])], ignore_index=True)
    by_video.to_csv(args.output / "by_video.csv", index=False)

    # Theo video × nhóm cỡ (px ảnh gốc và px vào mạng của lượt toàn ảnh).
    rows = []
    for basis in ("px_native", "px_net"):
        for video, ppl in people_df.groupby("video", sort=True):
            for lo, hi, label in SIZE_BINS:
                sub = ppl[(ppl[basis] >= lo) & (ppl[basis] < hi)]
                row = {"basis": basis, "video": video, "resolution": ppl["resolution"].iloc[0], "size": label,
                       "people": len(sub)}
                for m in args.models:
                    row[f"found_{m}"] = int(sub[f"hit_{m}"].sum())
                rows.append(row)
    pd.DataFrame(rows).to_csv(args.output / "by_video_size.csv", index=False)

    # Theo độ phân giải (cạnh ngắn của khung: 480p, 720p, 1080p) × nhóm cỡ, hai thước đo px.
    people_df["res_class"] = people_df["resolution"].map(lambda r: f"{min(int(v) for v in r.split('x'))}p")
    rows = []
    for basis in ("px_native", "px_net"):
        for res, ppl in people_df.groupby("res_class", sort=False):
            for lo, hi, label in [*SIZE_BINS, (0.0, float("inf"), "all")]:
                sub = ppl[(ppl[basis] >= lo) & (ppl[basis] < hi)]
                row = {"basis": basis, "res_class": res, "videos": ppl["video"].nunique(),
                       "scale": round(float(ppl["scale"].iloc[0]), 3), "size": label, "people": len(sub)}
                for m in args.models:
                    row[f"found_{m}"] = int(sub[f"hit_{m}"].sum())
                    row[f"recall_{m}"] = sub[f"hit_{m}"].mean() if len(sub) else np.nan
                rows.append(row)
    by_res = pd.DataFrame(rows).sort_values(["basis", "res_class"], kind="stable")
    by_res.to_csv(args.output / "by_resolution.csv", index=False)

    # Gộp mọi video, nhóm mịn, theo hai thước đo px.
    rows = []
    for m in args.models:
        for basis, col in (("px_native", "px_native"), ("px_net", f"px_net_{m}")):
            for lo, hi in zip(FINE_EDGES, FINE_EDGES[1:]):
                sub = people_df[(people_df[col] >= lo) & (people_df[col] < hi)]
                if sub.empty:
                    continue
                r_lo, r_hi = boot_recall(sub, f"hit_{m}", args.bootstrap)
                rows.append({"model": m, "basis": basis, "size_px": bin_label(lo, hi), "lo": lo, "hi": hi,
                             "people": len(sub), "found": int(sub[f"hit_{m}"].sum()),
                             "recall": sub[f"hit_{m}"].mean(), "recall_lo": r_lo, "recall_hi": r_hi})
    fine = pd.DataFrame(rows)
    fine.to_csv(args.output / "recall_by_px.csv", index=False)

    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(by_video.round(3).to_string(index=False))
        print()
        print(fine.round(3).to_string(index=False))
    plot(fine, args, args.output / "recall_by_px.png")


def plot(fine: pd.DataFrame, args: argparse.Namespace, out_path: Path) -> None:
    """Recall theo px của mô hình chính trên tập lũ, px ảnh gốc và px vào mạng, chồng đường SeaDronesSee nếu có."""
    model = "E2c" if "E2c" in args.models else args.models[0]
    fig, ax = plt.subplots(figsize=(7, 4.2))

    def centers(group: pd.DataFrame) -> np.ndarray:
        lo = group["lo"].clip(lower=2).to_numpy()
        hi = np.where(np.isinf(group["hi"]), lo * 1.41, group["hi"])
        return np.sqrt(lo * hi)

    styles = {"px_native": ("#9aa3ad", "--", "Flood, pixels in the original frame"),
              "px_net": ("#2a78d6", "-", "Flood, pixels the network sees")}
    for basis, (color, ls, label) in styles.items():
        group = fine[(fine["model"] == model) & (fine["basis"] == basis) & (fine["people"] >= 10)]
        x = centers(group)
        if basis == "px_net":
            ax.fill_between(x, group["recall_lo"], group["recall_hi"], color=color, alpha=0.12, linewidth=0)
        ax.plot(x, group["recall"], color=color, linestyle=ls, linewidth=2, marker="o", markersize=5, label=label)
    if args.sds_curve is not None and args.sds_curve.is_file():
        sds = pd.read_csv(args.sds_curve)
        sds = sds[sds["model"] == model]
        ax.plot(centers(sds), sds["recall"], color="#1baf7a", linewidth=2, marker="s", markersize=4,
                label="SeaDronesSee, controlled downscaling")
    ax.set_xscale("log")
    ax.set_xticks([4, 8, 16, 32, 64, 128], labels=["4", "8", "16", "32", "64", "128"])
    ax.set_ylim(0, 1)
    ax.set_xlabel("Person short side (px)")
    ax.set_ylabel(f"Recall at conf {args.conf:g}")
    ax.grid(alpha=0.25, linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
