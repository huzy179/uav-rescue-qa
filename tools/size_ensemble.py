"""Ghép hai mô hình theo cỡ người (việc V4 của ROADMAP): mô hình chính cho người nhỏ, mô hình gốc cho người to.

Chỉ đọc dự đoán đã lưu của hai mô hình trên cùng tập ảnh (chế độ toàn ảnh, `boxes.csv`), không chạy mô hình.

Cách ghép, với ngưỡng T tính bằng **px vào mạng** (cạnh ngắn box × imgsz / cạnh dài khung, như letterbox của
ultralytics; `docs/results/size_threshold.md`):

1. Giữ box của mô hình người nhỏ (--small, mô hình chính) có px vào mạng < T, và box của mô hình người to
   (--large, mô hình gốc) có px vào mạng ≥ T.
2. Bỏ box trùng **giữa hai mô hình**: một box bị bỏ nếu chồng (IoU > --nms-iou) với một box conf cao hơn của mô
   hình kia. Không lọc lại trong từng mô hình, nên T = 0 cho đúng dự đoán của --large và T rất lớn cho đúng dự đoán
   của --small (kiểm tra được bằng test).

Hai chế độ:

- `--select`: thử mọi T trong --thresholds trên một tập có nhãn, chấm bằng `eval/eval_by_size.py`, chọn T cho AP50
  nhóm "all" cao nhất (bằng nhau thì lấy T nhỏ hơn). Dùng trên SeaDronesSee val, **không** dùng trên tập lũ.
- không có `--select`: ghép với một T duy nhất (--thresholds một giá trị) và ghi `boxes.csv`, `per_image.csv` để chấm
  bằng `eval_by_size.py` và so cặp bằng `compare_runs.py` như mọi lần chạy khác.

Ví dụ:
    .venv/bin/python tools/size_ensemble.py --small runs/sds_det/E2c --large runs/sds_det/E1 \\
        --images data/processed/sds_det/images/val --labels data/processed/sds_det/labels/val \\
        --cluster-pattern '^(v\\d+)_' --thresholds 8 11 16 23 32 45 64 91 128 --select --output runs/size_ensemble/sds
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.metrics import iou_matrix  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--small", type=Path, required=True, help="Lần chạy của mô hình người nhỏ (mô hình chính)")
    parser.add_argument("--large", type=Path, required=True, help="Lần chạy của mô hình người to (mô hình gốc)")
    parser.add_argument("--images", type=Path, required=True, help="Thư mục ảnh (để lấy cỡ khung)")
    parser.add_argument("--labels", type=Path, help="Thư mục nhãn YOLO (cần cho --select)")
    parser.add_argument("--ignore", type=Path, help="Thư mục vùng bỏ qua (nếu tập có)")
    parser.add_argument("--cluster-pattern", help="Regex mã video cho bootstrap của eval_by_size.py")
    parser.add_argument("--imgsz", type=int, default=1280, help="Cỡ ảnh của chế độ toàn ảnh của cả hai lần chạy")
    parser.add_argument("--thresholds", nargs="+", type=float, required=True, help="Ngưỡng T, px vào mạng")
    parser.add_argument("--nms-iou", type=float, default=0.5, help="IoU để coi box hai mô hình là trùng")
    parser.add_argument("--select", action="store_true", help="Chấm mọi T và chọn T có AP50 cao nhất")
    parser.add_argument("--output", type=Path, required=True)
    return parse_args_with_config(parser)


def frame_sizes(images: Path) -> dict[str, tuple[int, int]]:
    out = {}
    for p in sorted(images.iterdir()):
        if p.suffix.lower() in IMAGE_EXTS:
            with Image.open(p) as im:
                out[p.name] = im.size
    return out


def px_in(boxes: pd.DataFrame, sizes: dict[str, tuple[int, int]], imgsz: int) -> np.ndarray:
    """Cạnh ngắn box vào mạng: cạnh ngắn trên khung gốc × imgsz / cạnh dài khung."""
    short = np.minimum(boxes["x2"] - boxes["x1"], boxes["y2"] - boxes["y1"]).to_numpy(float)
    scale = np.array([imgsz / max(sizes[name]) for name in boxes["image"]], dtype=float)
    return short * scale


def cross_suppress(boxes: np.ndarray, confs: np.ndarray, source: np.ndarray, iou_thr: float) -> np.ndarray:
    """Cờ giữ của từng box: bỏ box nếu chồng (IoU > iou_thr) với một box conf cao hơn **của nguồn kia** đã được giữ.

    Box cùng nguồn không bao giờ loại nhau.
    """
    keep = np.ones(len(boxes), dtype=bool)
    if len(boxes) == 0 or len(np.unique(source)) < 2:
        return keep
    ious = iou_matrix(boxes, boxes)
    for i in np.argsort(-confs, kind="stable"):
        if not keep[i]:
            continue
        rival = (source != source[i]) & keep & (ious[i] > iou_thr) & (confs < confs[i])
        keep[rival] = False
    return keep


def ensemble(small: pd.DataFrame, large: pd.DataFrame, sizes: dict[str, tuple[int, int]], imgsz: int,
             threshold: float, nms_iou: float) -> pd.DataFrame:
    """Ghép dự đoán của hai mô hình theo px vào mạng, rồi bỏ box trùng giữa hai mô hình."""
    s = small[px_in(small, sizes, imgsz) < threshold].assign(_src=0)
    lg = large[px_in(large, sizes, imgsz) >= threshold].assign(_src=1)
    both = pd.concat([s, lg], ignore_index=True)
    parts = []
    for _, g in both.groupby("image", sort=False):
        keep = cross_suppress(g[["x1", "y1", "x2", "y2"]].to_numpy(float), g["conf"].to_numpy(float),
                              g["_src"].to_numpy(), nms_iou)
        parts.append(g[keep])
    out = pd.concat(parts, ignore_index=True) if parts else both.iloc[0:0]
    return out.drop(columns="_src")


def write_run(boxes: pd.DataFrame, per_image: pd.DataFrame, out: Path) -> None:
    """Ghi boxes.csv và per_image.csv (số người đếm lại; thời gian giữ của mô hình người nhỏ, không có nghĩa đo)."""
    out.mkdir(parents=True, exist_ok=True)
    boxes.to_csv(out / "boxes.csv", index=False)
    counts = boxes.groupby("image").size()
    per = per_image.copy()
    per["n_persons"] = per["image"].map(counts).fillna(0).astype(int)
    per.to_csv(out / "per_image.csv", index=False)


def evaluate(run: Path, args: argparse.Namespace, iou: float = 0.5) -> pd.DataFrame:
    """Chấm một lần chạy bằng eval/eval_by_size.py, trả về bảng của nó."""
    out = run / f"eval_iou{iou:g}"
    cmd = [sys.executable, "eval/eval_by_size.py", "--runs", str(run), "--images", str(args.images),
           "--labels", str(args.labels), "--iou", f"{iou:g}", "--output", str(out)]
    if args.ignore is not None:
        cmd += ["--ignore", str(args.ignore)]
    if args.cluster_pattern:
        cmd += ["--cluster-pattern", args.cluster_pattern]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    return pd.read_csv(out / "eval_by_size.csv")


def main() -> None:
    args = parse_args()
    if args.select and args.labels is None:
        raise SystemExit("--select cần --labels")
    if not args.select and len(args.thresholds) != 1:
        raise SystemExit("Không có --select thì --thresholds chỉ một giá trị")
    args.output.mkdir(parents=True, exist_ok=True)
    sizes = frame_sizes(args.images)
    small = pd.read_csv(args.small / "boxes.csv")
    large = pd.read_csv(args.large / "boxes.csv")
    per_image = pd.read_csv(args.small / "per_image.csv")
    rows = []
    for t in args.thresholds:
        run = args.output / f"T{t:g}" if args.select else args.output
        write_run(ensemble(small, large, sizes, args.imgsz, t, args.nms_iou), per_image, run)
        if args.select:
            table = evaluate(run, args)
            row = {"threshold": t}
            for _, r in table.iterrows():
                row[f"AP_{r['size_bin']}"] = r["AP"]
                row[f"recall_{r['size_bin']}"] = r["recall"]
            rows.append(row)
    if args.select:
        sel = pd.DataFrame(rows)
        best = sel.loc[sel["AP_all"].idxmax(), "threshold"]  # idxmax lấy chỉ số đầu: T nhỏ hơn khi bằng nhau
        sel["chosen"] = sel["threshold"] == best
        sel.to_csv(args.output / "selection.csv", index=False)
        print(sel.to_string(index=False))
        print(f"T chọn: {best:g} px vào mạng")
    write_run_config(args.output, "tools/size_ensemble.py", None, None, vars(args))


if __name__ == "__main__":
    main()
