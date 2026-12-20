"""Ngưỡng cỡ người có kiểm soát trên SeaDronesSee (việc V1 của ROADMAP): nhỏ đến bao nhiêu thì còn nhận, tỉ lệ
người trên khung, người rất to có bị nhận sai không.

Chỉ đọc lại dự đoán đã lưu, không chạy mô hình, không dùng tập lũ. Hai chế độ:

- **cắt ô** (`runs/e6_sds/x<f>/<mô hình>`): ảnh SeaDronesSee val thu nhỏ f lần (`tools/rescale_dataset.py`),
  cắt ô 640 chồng 0,2, không lượt toàn ảnh: 1 px ảnh = 1 px vào mạng, nên px vào mạng là cạnh ngắn người trên
  ảnh đã thu nhỏ.
- **toàn ảnh** (`runs/sds_det/<mô hình>`): ảnh gốc 3840×2160 chạy toàn ảnh ở --imgsz. Ultralytics đưa cạnh dài
  về --imgsz (letterbox), nên px vào mạng = cạnh ngắn người × imgsz / cạnh dài khung, và **tỉ lệ người trên khung**
  (cạnh ngắn người chia cạnh dài khung) = px vào mạng / imgsz. Ở chế độ này, tỉ lệ khung quyết định người có được
  thấy hay không, bất kể camera bao nhiêu điểm ảnh.

Mỗi người được phân loại ở điểm vận hành (dự đoán conf ≥ --conf):

- `thay`: khớp một dự đoán ở IoU ≥ --iou (so khớp tham lam theo conf giảm dần, như eval.metrics.match_image);
- `lech`: không khớp, nhưng có dự đoán IoU từ --iou-loose tới dưới --iou (thấy mà khung lệch);
- `mot_phan`: không khớp, IoU lớn nhất dưới --iou-loose, nhưng có dự đoán nằm gần trọn trong người
  (diện tích dự đoán nằm trong box người ≥ --ioa) — mô hình chỉ thấy một phần người (đầu, tay, áo phao);
- `bo_sot`: còn lại.

Thêm hai đếm cho câu hỏi "người rất to có nhận sai không": `box_thua` là số dự đoán **không khớp** nằm gần trọn
trong một người (mỗi dự đoán gán cho người chứa nó nhiều nhất), và cờ `tach` khi một người chứa từ hai dự đoán trở
lên (một người thành nhiều box).

Ngưỡng nhận, đặt **trước** khi tính (quy tắc "ổn định" giống `docs/results/flood_by_video.md`): `tot` khi recall
≥ 0,5; `kem` khi 0,1 ≤ recall < 0,5; `khong` khi recall < 0,1. Khoảng tin cậy 95% lấy mẫu lại theo video.

Ví dụ:
    .venv/bin/python tools/size_threshold.py --output runs/size_threshold
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.metrics import ioa_matrix, iou_matrix, load_yolo_labels  # noqa: E402
from eval.splits import group_of  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

# Cận nhóm của eval/recall_by_pixels.py, nối thêm các nhóm người to (người gốc SeaDronesSee tới khoảng 900 px).
EDGES = [0.0, 4.0, 6.0, 8.0, 11.0, 16.0, 23.0, 32.0, 45.0, 64.0, 91.0, 128.0, 181.0, 256.0, 362.0, float("inf")]
OUTCOMES = ["thay", "lech", "mot_phan", "bo_sot"]
GOOD, POOR = 0.5, 0.1
MODEL_LABEL = {"E1": "mô hình gốc", "E2c": "mô hình chính"}
MODE_LABEL = {"tiled": "cắt ô", "full": "toàn ảnh"}


@dataclass(frozen=True)
class Source:
    """Một bộ dự đoán đã lưu: chế độ, mô hình, mức thu nhỏ, thư mục ảnh và nhãn, file boxes.csv."""

    mode: str
    model: str
    factor: float
    images: Path
    labels: Path
    boxes: Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rescale-data", type=Path, default=Path("data/processed/sds_rescale"),
                        help="Thư mục của tools/rescale_dataset.py (x<f>/images|labels/<split>)")
    parser.add_argument("--full-data", type=Path, default=Path("data/processed/sds_det"),
                        help="Tập SeaDronesSee gốc (images|labels/<split>)")
    parser.add_argument("--split", default="val")
    parser.add_argument("--tiled-runs", type=Path, default=Path("runs/e6_sds"), help="<runs>/x<f>/<mô hình>/boxes.csv")
    parser.add_argument("--full-runs", type=Path, default=Path("runs/sds_det"), help="<runs>/<mô hình>/boxes.csv")
    parser.add_argument("--models", nargs="+", default=["E1", "E2c"])
    parser.add_argument("--factors", nargs="+", type=float, default=[1, 2, 3, 4, 6])
    parser.add_argument("--imgsz", type=int, default=1280, help="Cỡ ảnh của chế độ toàn ảnh")
    parser.add_argument("--ref-width", type=int, default=3840,
                        help="Cạnh dài khung để quy px của chế độ cắt ô ra tỉ lệ khung (4K)")
    parser.add_argument("--conf", type=float, default=0.25, help="Ngưỡng vận hành")
    parser.add_argument("--iou", type=float, default=0.5)
    parser.add_argument("--iou-loose", type=float, default=0.3, help="Cận dưới của loại 'lệch'")
    parser.add_argument("--ioa", type=float, default=0.7, help="Tỉ lệ diện tích dự đoán nằm trong người để coi là 'một phần'")
    parser.add_argument("--gt-classes", nargs="+", type=int, default=[0])
    parser.add_argument("--cluster-pattern", default=r"^(v\d+)_", help="Regex lấy mã video cho bootstrap")
    parser.add_argument("--bootstrap", type=int, default=1000)
    parser.add_argument("--min-people", type=int, default=20, help="Nhóm ít người hơn thì không xếp ngưỡng")
    parser.add_argument("--output", type=Path, default=Path("runs/size_threshold"))
    return parse_args_with_config(parser)


def bin_label(lo: float, hi: float) -> str:
    return f">={lo:g}" if hi == float("inf") else f"{lo:g}-{hi:g}"


def bin_of(values: np.ndarray, edges: list[float] = EDGES) -> np.ndarray:
    """Chỉ số nhóm của từng giá trị (cận dưới đóng, cận trên mở)."""
    return np.clip(np.searchsorted(edges, values, side="right") - 1, 0, len(edges) - 2)


def bin_mid(lo: float, edges: list[float] = EDGES) -> float:
    """Điểm vẽ của một nhóm: trung bình nhân hai cận (nhóm cuối mở thì lấy 1,2 lần cận dưới)."""
    hi = edges[edges.index(lo) + 1]
    return lo * 1.2 if hi == float("inf") else float(np.sqrt(max(lo, 2.0) * hi))


def level(recall: float, n: int, min_people: int) -> str:
    """Xếp một nhóm: tốt, kém, không nhận; nhóm quá ít người thì không xếp."""
    if n < min_people or np.isnan(recall):
        return "it_nguoi"
    return "tot" if recall >= GOOD else ("kem" if recall >= POOR else "khong")


def classify_people(
    pred_boxes: np.ndarray, pred_confs: np.ndarray, gt: np.ndarray, iou_thr: float, iou_loose: float, ioa_thr: float
) -> tuple[list[str], np.ndarray, np.ndarray, int]:
    """Phân loại từng người của một ảnh (dự đoán đã lọc theo ngưỡng vận hành).

    Trả về (loại của từng người, số box thừa trên từng người, số dự đoán nằm trong từng người, số báo nhầm
    không nằm trên người nào).
    """
    n_gt = len(gt)
    if n_gt == 0:
        return [], np.zeros(0, dtype=int), np.zeros(0, dtype=int), len(pred_boxes)
    if len(pred_boxes) == 0:
        return ["bo_sot"] * n_gt, np.zeros(n_gt, dtype=int), np.zeros(n_gt, dtype=int), 0
    ious = iou_matrix(pred_boxes, gt)
    inside = ioa_matrix(pred_boxes, gt) >= ioa_thr  # dự đoán i nằm gần trọn trong người j
    hit = np.zeros(n_gt, dtype=bool)
    matched = np.zeros(len(pred_boxes), dtype=bool)
    for i in np.argsort(-pred_confs):
        cand = np.where((ious[i] >= iou_thr) & ~hit)[0]
        if len(cand):
            hit[cand[np.argmax(ious[i, cand])]] = True
            matched[i] = True
    extra = np.zeros(n_gt, dtype=int)
    n_fp_bg = 0
    ioa = ioa_matrix(pred_boxes, gt)
    for i in np.where(~matched)[0]:
        if inside[i].any():
            extra[int(np.argmax(ioa[i]))] += 1
        else:
            n_fp_bg += 1
    n_inside = inside.sum(axis=0).astype(int)
    best_iou = ious.max(axis=0)
    outcomes = []
    for j in range(n_gt):
        if hit[j]:
            outcomes.append("thay")
        elif best_iou[j] >= iou_loose:
            outcomes.append("lech")
        elif n_inside[j] > 0:
            outcomes.append("mot_phan")
        else:
            outcomes.append("bo_sot")
    return outcomes, extra, n_inside, n_fp_bg


def sources(args: argparse.Namespace) -> list[Source]:
    out = []
    for model in args.models:
        for f in args.factors:
            d = args.rescale_data / f"x{f:g}"
            out.append(Source("tiled", model, f, d / "images" / args.split, d / "labels" / args.split,
                              args.tiled_runs / f"x{f:g}" / model / "boxes.csv"))
        out.append(Source("full", model, 1.0, args.full_data / "images" / args.split,
                          args.full_data / "labels" / args.split, args.full_runs / model / "boxes.csv"))
    return out


def people_of(src: Source, args: argparse.Namespace) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bảng từng người của một bộ dự đoán, và bảng báo nhầm nền theo ảnh."""
    boxes = pd.read_csv(src.boxes)
    boxes = boxes[boxes["conf"] >= args.conf]
    by_image = {k: g for k, g in boxes.groupby("image")}
    rows, fp_rows = [], []
    for img_path in sorted(src.images.iterdir()):
        with Image.open(img_path) as im:
            w, h = im.size
        gt = load_yolo_labels(src.labels / f"{img_path.stem}.txt", w, h, args.gt_classes)
        g = by_image.get(img_path.name)
        pb = g[["x1", "y1", "x2", "y2"]].to_numpy(float) if g is not None else np.zeros((0, 4))
        pc = g["conf"].to_numpy(float) if g is not None else np.zeros(0)
        outcomes, extra, n_inside, n_fp_bg = classify_people(pb, pc, gt, args.iou, args.iou_loose, args.ioa)
        scale = args.imgsz / max(w, h) if src.mode == "full" else 1.0
        fp_rows.append({"mode": src.mode, "model": src.model, "factor": src.factor, "image": img_path.name,
                        "fp_background": n_fp_bg})
        for j, box in enumerate(gt):
            short = float(min(box[2] - box[0], box[3] - box[1]))
            rows.append({
                "mode": src.mode, "model": src.model, "factor": src.factor, "image": img_path.name,
                "cluster": group_of(img_path.stem, args.cluster_pattern),
                "short_px": short, "px_in": short * scale, "frame_ratio": short / max(w, h),
                "area_pct": 100 * float((box[2] - box[0]) * (box[3] - box[1])) / (w * h),
                "outcome": outcomes[j], "hit": outcomes[j] == "thay",
                "extra_boxes": int(extra[j]), "split": bool(n_inside[j] >= 2),
            })
    return pd.DataFrame(rows), pd.DataFrame(fp_rows)


def boot_ci(df: pd.DataFrame, col: str, n_boot: int) -> tuple[float, float]:
    """Khoảng tin cậy 95% của trung bình cột `col`, lấy mẫu lại theo video."""
    if df.empty or n_boot <= 0:
        return float("nan"), float("nan")
    by = df.groupby("cluster")[col].agg(["sum", "count"])
    s, c = by["sum"].to_numpy(float), by["count"].to_numpy(float)
    rng = np.random.default_rng(0)
    vals = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(s), len(s))
        if c[pick].sum():
            vals.append(s[pick].sum() / c[pick].sum())
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi)


def summarize(people: pd.DataFrame, args: argparse.Namespace) -> pd.DataFrame:
    """Recall, khoảng tin cậy, cơ cấu loại và box thừa theo chế độ, mô hình, nhóm px vào mạng."""
    people = people.assign(bin=bin_of(people["px_in"].to_numpy()))
    rows = []
    for (mode, model, b), g in people.groupby(["mode", "model", "bin"]):
        lo_e, hi_e = EDGES[b], EDGES[b + 1]
        recall = float(g["hit"].mean())
        ci = boot_ci(g, "hit", args.bootstrap)
        row = {
            "mode": mode, "model": model, "px_bin": bin_label(lo_e, hi_e), "px_lo": lo_e, "n": len(g),
            "recall": round(recall, 3), "ci_lo": round(ci[0], 3), "ci_hi": round(ci[1], 3),
            "level": level(recall, len(g), args.min_people),
        }
        for o in OUTCOMES:
            row[f"share_{o}"] = round(float((g["outcome"] == o).mean()), 3)
        row["extra_per_person"] = round(float(g["extra_boxes"].mean()), 3)
        row["split_share"] = round(float(g["split"].mean()), 3)
        # Tỉ lệ cạnh ngắn người / cạnh dài khung ứng với cận nhóm. Toàn ảnh: px vào mạng / imgsz, đúng với mọi
        # camera. Cắt ô 1:1: px vào mạng / cạnh dài khung, quy về khung 4K (--ref-width) để có con số cụ thể.
        ref = args.imgsz if mode == "full" else args.ref_width
        row["ratio_lo_pct"] = round(100 * lo_e / ref, 3)
        row["ratio_hi_pct"] = round(100 * hi_e / ref, 3) if hi_e != float("inf") else float("inf")
        # Diện tích người / diện tích khung (trung vị), chỉ có nghĩa ở chế độ toàn ảnh trên khung gốc.
        row["area_pct_median"] = round(float(g["area_pct"].median()), 4) if mode == "full" else float("nan")
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["mode", "model", "px_lo"]).reset_index(drop=True)


def thresholds(table: pd.DataFrame) -> pd.DataFrame:
    """Dải px vào mạng mà mỗi mô hình, mỗi chế độ nhận tốt: từ nhóm 'tot' nhỏ nhất tới nhóm 'tot' lớn nhất,
    kèm các nhóm 'kem' và 'khong' ở hai đầu."""
    rows = []
    for (mode, model), g in table.groupby(["mode", "model"]):
        good = g[g["level"] == "tot"]
        rows.append({
            "mode": mode, "model": model,
            "good_from_px": good["px_lo"].min() if len(good) else float("nan"),
            "good_bins": " ".join(good["px_bin"]),
            "poor_bins": " ".join(g.loc[g["level"] == "kem", "px_bin"]),
            "none_bins": " ".join(g.loc[g["level"] == "khong", "px_bin"]),
        })
    return pd.DataFrame(rows)


def plot(table: pd.DataFrame, imgsz: int, out_path: Path) -> None:
    """Recall theo px vào mạng, hai chế độ, hai mô hình; dải tốt, kém, không nhận tô nền; trục trên là tỉ lệ khung
    của chế độ toàn ảnh."""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.axhspan(GOOD, 1.0, color="#e8f5e9", zorder=0)
    ax.axhspan(POOR, GOOD, color="#fff8e1", zorder=0)
    ax.axhspan(0, POOR, color="#ffebee", zorder=0)
    colors = {"E1": "#1f77b4", "E2c": "#d62728"}
    for (mode, model), g in table.groupby(["mode", "model"]):
        g = g[g["n"] >= 20]
        mid = [bin_mid(x) for x in g["px_lo"]]
        ax.plot(mid, g["recall"], marker="o", linestyle="-" if mode == "tiled" else "--", color=colors.get(model),
                label=f"{MODEL_LABEL.get(model, model)}, {MODE_LABEL[mode]}")
        ax.fill_between(mid, g["ci_lo"], g["ci_hi"], color=colors.get(model), alpha=0.08)
    ax.set_xscale("log")
    ax.set_xlabel("Cạnh ngắn người vào mạng (px)")
    ax.set_ylabel("Recall (conf 0,25, IoU 0,5)")
    ax.set_ylim(0, 1)
    top = ax.secondary_xaxis("top", functions=(lambda x: 100 * x / imgsz, lambda r: r * imgsz / 100))
    top.set_xlabel(f"Chế độ toàn ảnh {imgsz}: cạnh ngắn người / cạnh dài khung (%)")
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    parts, fps = [], []
    for src in sources(args):
        if not src.boxes.exists():
            raise FileNotFoundError(f"Thiếu dự đoán đã lưu: {src.boxes}")
        p, f = people_of(src, args)
        parts.append(p)
        fps.append(f)
    people = pd.concat(parts, ignore_index=True)
    table = summarize(people, args)
    people.to_csv(args.output / "people.csv", index=False)
    pd.concat(fps, ignore_index=True).groupby(["mode", "model"])["fp_background"].sum().reset_index().to_csv(
        args.output / "fp_background.csv", index=False)
    table.to_csv(args.output / "size_threshold.csv", index=False)
    thr = thresholds(table)
    thr.to_csv(args.output / "thresholds.csv", index=False)
    plot(table, args.imgsz, args.output / "recall_by_px_in.png")
    write_run_config(args.output, "tools/size_threshold.py", None, None, vars(args))
    pd.set_option("display.width", 220)
    print(table[["mode", "model", "px_bin", "n", "recall", "ci_lo", "ci_hi", "level", "share_lech",
                 "share_mot_phan", "share_bo_sot", "extra_per_person", "split_share"]].to_string(index=False))
    print(thr.to_string(index=False))


if __name__ == "__main__":
    main()
