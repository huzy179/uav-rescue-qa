"""Dao động giữa các seed huấn luyện (V18): gom eval_by_size.csv của cùng một cấu hình chấm, mỗi seed một file.

Mỗi tập (--sets) là một danh sách thư mục kết quả `eval_by_size.py` (hoặc đường dẫn thẳng tới
`eval_by_size.csv`), theo đúng thứ tự --seeds. Với mỗi nhóm cỡ và mỗi chỉ số (AP, recall, precision), ghi giá
trị từng seed, trung bình, độ lệch chuẩn mẫu (ddof = 1), nhỏ nhất, lớn nhất và khoảng (lớn nhất − nhỏ nhất).
Script chỉ đọc lại số đã đo, không chạy mô hình.

Ví dụ:
    .venv/bin/python tools/seed_spread.py --seeds 0 1 2 \\
        --sets vdval=runs/visdrone/eval_E2c_iou0.5,runs/visdrone/eval_E2cs1_iou0.5,runs/visdrone/eval_E2cs2_iou0.5 \\
        --output runs/seeds/spread_iou0.5.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

METRICS = ("AP", "recall", "precision")


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh (có thể lấy mặc định từ --config)."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seeds", nargs="+", required=True, help="Nhãn seed, cùng thứ tự với đường dẫn trong mỗi tập")
    parser.add_argument("--sets", nargs="+", required=True, help="tên=đường_dẫn_seed_a,đường_dẫn_seed_b,...")
    parser.add_argument("--output", type=Path, required=True, help="File CSV kết quả")
    return parse_args_with_config(parser)


def parse_set(spec: str, n_seeds: int) -> tuple[str, list[Path]]:
    """Tách "tên=a,b,c" thành tên và danh sách đường dẫn; số đường dẫn phải bằng số seed."""
    if "=" not in spec:
        raise SystemExit(f"Tập phải có dạng tên=đường_dẫn,...: {spec}")
    name, paths = spec.split("=", 1)
    items = [Path(p) for p in paths.split(",") if p]
    if len(items) != n_seeds:
        raise SystemExit(f"Tập {name}: {len(items)} đường dẫn nhưng {n_seeds} seed")
    return name, items


def read_eval(path: Path) -> pd.DataFrame:
    """Đọc eval_by_size.csv (nhận cả thư mục chứa nó); chỉ được có một cấu hình."""
    csv_path = path / "eval_by_size.csv" if path.is_dir() else path
    if not csv_path.exists():
        raise SystemExit(f"Không có {csv_path}")
    df = pd.read_csv(csv_path)
    if df["config"].nunique() != 1:
        raise SystemExit(f"{csv_path} có nhiều cấu hình, cần đúng một")
    return df.set_index("size_bin")


def spread(set_name: str, seeds: list[str], frames: list[pd.DataFrame]) -> pd.DataFrame:
    """Một dòng cho mỗi (nhóm cỡ, chỉ số): giá trị từng seed và thống kê dao động."""
    bins = [b for b in frames[0].index if all(b in f.index for f in frames)]
    rows = []
    for size_bin in bins:
        for metric in METRICS:
            values = [f.at[size_bin, metric] for f in frames]
            row: dict[str, object] = {"set": set_name, "size_bin": size_bin, "metric": metric}
            row.update({f"seed{s}": v for s, v in zip(seeds, values)})
            arr = np.array(values, dtype=float)
            if np.isnan(arr).any():
                row.update(mean=np.nan, sd=np.nan, min=np.nan, max=np.nan, range=np.nan)
            else:
                row.update(
                    mean=round(float(arr.mean()), 4),
                    sd=round(float(arr.std(ddof=1)), 4) if len(arr) > 1 else np.nan,
                    min=round(float(arr.min()), 4),
                    max=round(float(arr.max()), 4),
                    range=round(float(arr.max() - arr.min()), 4),
                )
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    """Gom các tập, ghi CSV và in bảng gọn."""
    args = parse_args()
    parts = []
    for spec in args.sets:
        name, paths = parse_set(spec, len(args.seeds))
        parts.append(spread(name, args.seeds, [read_eval(p) for p in paths]))
    out = pd.concat(parts, ignore_index=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.output, index=False)
    write_run_config(args.output.parent, "seed_spread.py", None, None, vars(args))
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
