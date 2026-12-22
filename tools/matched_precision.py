"""So recall vận hành ở cùng precision: chọn ngưỡng riêng cho một cách chạy trên tập val, kiểm chứng trên tập khác.

Một cách chạy sinh nhiều box hơn (ví dụ TTA, `docs/results/tta.md`) thì ở cùng ngưỡng 0,25 vừa tăng recall vừa giảm
precision; so recall ở cùng ngưỡng là không công bằng. Công cụ này chọn trên tập --fit ngưỡng nhỏ nhất (lưới --grid)
mà precision của lần chạy B không thấp hơn precision của mốc A ở --base-conf (nhóm "all", --iou), rồi trên từng tập
--test so B ở ngưỡng đó với A ở --base-conf: recall theo nhóm cỡ và precision chung, bootstrap cặp theo video. Dùng
lại quy tắc và phép đổi thang của `tools/int8_conf.py`.

Ví dụ:
    .venv/bin/python tools/matched_precision.py \\
        --fit runs/visdrone/E2ctta-none runs/visdrone/E2ctta-flipscale data/processed/visdrone/images/val \\
              data/processed/visdrone/labels/val '^(\\d+)_' data/processed/visdrone/ignore/val \\
        --test flood runs/flood/E2c runs/flood/E2ctta-flipscale data/processed/flood/images/test \\
               data/processed/flood/labels/test '<regex>' data/processed/flood/ignore/test \\
        --output runs/tta/matched_precision
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

# Chạy dạng `python tools/matched_precision.py` thì thư mục tools/ đứng đầu sys.path, không phải gốc dự án.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.eval_by_size import evaluate_config, image_clusters, load_ground_truth  # noqa: E402
from eval.metrics import ALL_SIZES, merge_matches, operating_point, paired_bootstrap  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402
from tools.int8_conf import curve, rescale, select_threshold  # noqa: E402

GRID = [round(0.01 * k, 2) for k in range(10, 61)]  # 0,10 … 0,60


def load_pair(a: str, b: str, images: str, labels: str, cluster: str, ignore: str, iou: float, min_conf: float
              ) -> tuple[dict, dict, np.ndarray | None]:
    """Kết quả so khớp của hai lần chạy trên cùng tập ảnh."""
    names = sorted(pd.read_csv(Path(a) / "per_image.csv")["image"])
    if sorted(pd.read_csv(Path(b) / "per_image.csv")["image"]) != names:
        raise SystemExit(f"{a} và {b} không cùng tập ảnh")
    gt = load_ground_truth(names, Path(images), Path(labels), [0], None if ignore == "-" else Path(ignore))
    out = []
    for run in (a, b):
        boxes = pd.read_csv(Path(run) / "boxes.csv")
        out.append(evaluate_config(boxes[boxes["conf"] >= min_conf], gt, iou))
    return out[0], out[1], image_clusters(list(gt), None if cluster == "-" else cluster)


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fit", nargs=6, required=True, metavar=("A", "B", "IMAGES", "LABELS", "CLUSTER", "IGNORE"),
                        help="Tập chọn ngưỡng; CLUSTER, IGNORE là '-' nếu không có")
    parser.add_argument("--test", nargs=7, action="append", default=[],
                        metavar=("NAME", "A", "B", "IMAGES", "LABELS", "CLUSTER", "IGNORE"), help="Tập kiểm chứng")
    parser.add_argument("--base-conf", type=float, default=0.25, help="Ngưỡng vận hành của mốc")
    parser.add_argument("--grid", type=float, nargs="+", default=GRID, help="Các ngưỡng được thử cho B")
    parser.add_argument("--iou", type=float, default=0.5, help="IoU dùng để chọn")
    parser.add_argument("--test-ious", type=float, nargs="+", default=[0.5, 0.3], help="Các IoU khi kiểm chứng")
    parser.add_argument("--bootstrap", type=int, default=1000, help="Số lần bootstrap")
    parser.add_argument("--output", type=Path, required=True, help="Thư mục kết quả")
    return parse_args_with_config(parser)


def main() -> None:
    """Chọn ngưỡng cho B trên --fit, so với A trên từng --test."""
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    min_conf = min(min(args.grid), args.base_conf)
    fa, fb, _ = load_pair(*args.fit, args.iou, min_conf)
    ref_r, ref_p = operating_point(merge_matches(fa[ALL_SIZES]), args.base_conf)
    table = curve(fb[ALL_SIZES], args.grid)
    thr = select_threshold(table, ref_r, ref_p, "precision", args.base_conf)
    table.to_csv(args.output / "fit_curve.csv", index=False)
    (args.output / "threshold.json").write_text(json.dumps(
        {"threshold": thr, "fit_ref_recall": ref_r, "fit_ref_precision": ref_p, "fit": args.fit}, indent=2),
        encoding="utf-8")
    print(f"Ngưỡng cho B chọn trên tập chọn: {thr:g} (mốc ở {args.base_conf:g}: recall {ref_r:.4f}, precision {ref_p:.4f})")
    rows: list[dict[str, Any]] = []
    for name, a, b, images, labels, cluster, ignore in args.test:
        for iou in args.test_ious:
            ra, rb, clusters = load_pair(a, b, images, labels, cluster, ignore, iou, min_conf)
            for size_bin in ra:
                metrics = {"recall": 0} | ({"precision": 1} if size_bin == ALL_SIZES else {})
                for metric, k in metrics.items():
                    d = paired_bootstrap(ra[size_bin], rescale(rb[size_bin], thr, args.base_conf),
                                         lambda m, k=k: operating_point(m, args.base_conf)[k], args.bootstrap,
                                         clusters=clusters)
                    rows.append({"test": name, "iou": iou, "size_bin": size_bin, "metric": metric, "threshold_b": thr,
                                 "A": round(d.a, 4), "B": round(d.b, 4), "diff": round(d.diff, 4),
                                 "diff_lo": round(d.lo, 4), "diff_hi": round(d.hi, 4),
                                 "significant": bool(d.lo > 0 or d.hi < 0)})
    out = pd.DataFrame(rows)
    out.to_csv(args.output / "matched_precision.csv", index=False)
    write_run_config(args.output, Path(__file__).name, None, None, vars(args))
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
