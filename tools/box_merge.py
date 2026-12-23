"""Gộp box của nhiều lần dự đoán (việc V13 của ROADMAP): NMS, weighted NMS, WBF.

Chỉ đọc dự đoán đã lưu (`boxes.csv` của các lần chạy toàn ảnh trên cùng tập ảnh), không chạy mô hình. Dùng cho
ghép hai mô hình (mô hình chính và mô hình gốc) và cho các lượt của TTA khi lượt nào cũng lưu box riêng.

Ba cách gộp, đều không phân lớp, trên hợp các box của mọi nguồn trong một ảnh:

- ``nms``: NMS tham lam, box conf cao nhất giữ lại, bỏ box chồng IoU > --iou với nó. Toạ độ và conf giữ nguyên.
- ``wnms`` (weighted NMS): cụm như NMS, nhưng toạ độ box giữ lại là trung bình có trọng số conf của cả cụm;
  conf là conf lớn nhất của cụm.
- ``wbf`` (weighted boxes fusion, Solovyev và cộng sự 2021): duyệt box theo conf giảm dần, gắn vào cụm có box gộp
  chồng IoU > --iou, không có thì mở cụm mới; box gộp là trung bình có trọng số conf; conf cuối là trung bình conf
  của cụm nhân min(số box, số nguồn) / số nguồn, nên box chỉ một nguồn thấy bị hạ conf.

Sau khi gộp giữ tối đa --max-det box mỗi ảnh theo conf giảm dần (cùng quy ước max_det 1000).

Hai chế độ:

- `--select`: thử mọi cách trong --methods và mọi IoU trong --ious trên một tập có nhãn, chấm bằng
  `eval/eval_by_size.py`, ghi `selection.csv`. Dùng trên tập val, **không** dùng trên tập lũ.
- không có `--select`: gộp với một cách, một IoU, ghi `boxes.csv`, `per_image.csv` để chấm và so cặp như mọi lần chạy.

Ví dụ:
    .venv/bin/python tools/box_merge.py --runs runs/sds_det/E2c runs/sds_det/E1 \\
        --images data/processed/sds_det/images/val --labels data/processed/sds_det/labels/val \\
        --cluster-pattern '^(v\\d+)_' --methods nms wnms wbf --ious 0.5 0.6 0.7 --select --output runs/box_merge/sds
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.metrics import iou_matrix  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402
from tools.size_ensemble import evaluate, write_run  # noqa: E402

METHODS = ("nms", "wnms", "wbf")
COLUMNS = ["image", "method", "imgsz", "conf", "width_px", "height_px", "x1", "y1", "x2", "y2"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, nargs="+", required=True, help="Các lần chạy cần gộp (nguồn)")
    parser.add_argument("--images", type=Path, required=True, help="Thư mục ảnh (cho eval_by_size.py)")
    parser.add_argument("--labels", type=Path, help="Thư mục nhãn YOLO (cần cho --select)")
    parser.add_argument("--ignore", type=Path, help="Thư mục vùng bỏ qua (nếu tập có)")
    parser.add_argument("--cluster-pattern", help="Regex mã video cho bootstrap của eval_by_size.py")
    parser.add_argument("--methods", nargs="+", choices=METHODS, default=["wbf"], help="Cách gộp")
    parser.add_argument("--ious", nargs="+", type=float, default=[0.55], help="Ngưỡng IoU để coi hai box là một")
    parser.add_argument("--max-det", type=int, default=1000, help="Số box tối đa mỗi ảnh sau khi gộp")
    parser.add_argument("--select", action="store_true", help="Chấm mọi cách và IoU, ghi selection.csv")
    parser.add_argument("--output", type=Path, required=True)
    return parse_args_with_config(parser)


def _weighted(boxes: np.ndarray, confs: np.ndarray) -> np.ndarray:
    return (boxes * confs[:, None]).sum(axis=0) / max(confs.sum(), 1e-12)


def merge_nms(boxes: np.ndarray, confs: np.ndarray, iou: float, weighted: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """NMS tham lam (weighted=False) hoặc weighted NMS (toạ độ trung bình theo conf của cụm, conf lớn nhất)."""
    if len(boxes) == 0:
        return boxes.reshape(0, 4), confs
    order = np.argsort(-confs, kind="stable")
    b, c = boxes[order], confs[order]
    ious = iou_matrix(b, b)
    alive = np.ones(len(b), dtype=bool)
    out_b, out_c = [], []
    for i in range(len(b)):
        if not alive[i]:
            continue
        members = alive & (ious[i] > iou)
        members[i] = True
        out_b.append(_weighted(b[members], c[members]) if weighted else b[i])
        out_c.append(c[i])
        alive &= ~members
    return np.array(out_b, dtype=float).reshape(-1, 4), np.array(out_c, dtype=float)


def merge_wbf(boxes: np.ndarray, confs: np.ndarray, iou: float, n_sources: int) -> tuple[np.ndarray, np.ndarray]:
    """Weighted boxes fusion (Solovyev và cộng sự 2021), không phân lớp, một trọng số cho mọi nguồn."""
    if len(boxes) == 0:
        return boxes.reshape(0, 4), confs
    order = np.argsort(-confs, kind="stable")
    fused: list[np.ndarray] = []
    members: list[list[int]] = []
    fused_arr = np.zeros((0, 4))
    for i in order:
        if len(fused):
            ious = iou_matrix(boxes[i:i + 1], fused_arr)[0]
            j = int(np.argmax(ious))
            if ious[j] > iou:
                members[j].append(i)
                idx = np.array(members[j])
                fused[j] = _weighted(boxes[idx], confs[idx])
                fused_arr[j] = fused[j]
                continue
        members.append([i])
        fused.append(boxes[i].astype(float))
        fused_arr = np.vstack([fused_arr, boxes[i][None, :]])
    out_c = np.array([confs[m].mean() * min(len(m), n_sources) / n_sources for m in members], dtype=float)
    return np.array(fused, dtype=float).reshape(-1, 4), out_c


def merge_image(boxes: np.ndarray, confs: np.ndarray, method: str, iou: float, n_sources: int,
                max_det: int) -> tuple[np.ndarray, np.ndarray]:
    """Gộp box một ảnh theo method, giữ tối đa max_det box theo conf giảm dần."""
    if method == "nms":
        b, c = merge_nms(boxes, confs, iou)
    elif method == "wnms":
        b, c = merge_nms(boxes, confs, iou, weighted=True)
    elif method == "wbf":
        b, c = merge_wbf(boxes, confs, iou, n_sources)
    else:
        raise ValueError(f"Cách gộp không biết: {method}")
    order = np.argsort(-c, kind="stable")[:max_det]
    return b[order], c[order]


def merge_runs(sources: list[pd.DataFrame], method: str, iou: float, max_det: int) -> pd.DataFrame:
    """Gộp box của mọi nguồn theo từng ảnh; cột method, imgsz lấy của nguồn đầu."""
    both = pd.concat(sources, ignore_index=True)
    if both.empty:
        return both.reindex(columns=COLUMNS)
    method_col, imgsz = sources[0]["method"].iloc[0], sources[0]["imgsz"].iloc[0]
    parts = []
    for name, g in both.groupby("image", sort=False):
        b, c = merge_image(g[["x1", "y1", "x2", "y2"]].to_numpy(float), g["conf"].to_numpy(float), method, iou,
                           len(sources), max_det)
        parts.append(pd.DataFrame({"image": name, "method": method_col, "imgsz": imgsz, "conf": np.round(c, 4),
                                   "width_px": np.round(b[:, 2] - b[:, 0], 2),
                                   "height_px": np.round(b[:, 3] - b[:, 1], 2),
                                   "x1": np.round(b[:, 0], 2), "y1": np.round(b[:, 1], 2),
                                   "x2": np.round(b[:, 2], 2), "y2": np.round(b[:, 3], 2)}))
    return pd.concat(parts, ignore_index=True)[COLUMNS]


def main() -> None:
    args = parse_args()
    if args.select and args.labels is None:
        raise SystemExit("--select cần --labels")
    if not args.select and (len(args.methods) != 1 or len(args.ious) != 1):
        raise SystemExit("Không có --select thì --methods và --ious chỉ một giá trị")
    args.output.mkdir(parents=True, exist_ok=True)
    sources = [pd.read_csv(r / "boxes.csv") for r in args.runs]
    per_image = pd.read_csv(args.runs[0] / "per_image.csv")
    rows = []
    for method in args.methods:
        for iou in args.ious:
            run = args.output / f"{method}_iou{iou:g}" if args.select else args.output
            write_run(merge_runs(sources, method, iou, args.max_det), per_image, run)
            if args.select:
                table = evaluate(run, args)
                row: dict[str, float | str] = {"method": method, "iou": iou}
                for _, r in table.iterrows():
                    row[f"AP_{r['size_bin']}"] = r["AP"]
                    row[f"recall_{r['size_bin']}"] = r["recall"]
                rows.append(row)
                print(f"{method} IoU {iou:g}: AP50 tất cả {row.get('AP_all')}")
    if args.select:
        pd.DataFrame(rows).to_csv(args.output / "selection.csv", index=False)
    write_run_config(args.output, "tools/box_merge.py", None, None, vars(args))


if __name__ == "__main__":
    main()
