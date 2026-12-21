"""Ngưỡng conf riêng cho TensorRT INT8 (docs/CAI_TIEN.md): chọn trên tập val, kiểm chứng trên tập khác.

INT8 nén độ tin cậy xuống (docs/results/rq2_t4.md: trên VisDrone test-dev, số box conf ≥ 0,25 giảm từ 19.423 còn
10.940), nên ở cùng ngưỡng 0,25 recall vận hành của người dưới 8 px giảm một nửa trong khi recall tối đa gần như giữ
nguyên. Câu hỏi: hạ ngưỡng riêng cho INT8 có lấy lại recall vận hành của PyTorch mà không thêm báo nhầm không.

Chọn ngưỡng (--fit, tập val; không bao giờ là tập lũ) theo một quy tắc cố định trước, trên nhóm "all", IoU --iou:
- ``precision``: ngưỡng nhỏ nhất trong lưới mà precision INT8 ≥ precision PyTorch ở --base-conf (bắt nhiều nhất mà
  không thêm tỉ lệ báo nhầm). Quy tắc chính.
- ``recall``: ngưỡng lớn nhất trong lưới mà recall INT8 ≥ recall PyTorch ở --base-conf (vừa đủ nhạy như PyTorch).

Kiểm chứng (--test): recall vận hành theo nhóm cỡ nhãn và precision chung của INT8 ở ngưỡng đã chọn, so cặp với
PyTorch, FP16 và INT8 cùng ở --base-conf (bootstrap cặp theo video). Thêm --crossfit: chia các video của tập test
làm hai nửa (xen kẽ theo mã video), chọn ngưỡng trên nửa này, chấm trên nửa kia, cho trường hợp tập val thiếu người nhỏ.

Recall ở ngưỡng t được tính bằng cách nhân conf với base/t rồi đọc ở base: phép biến đổi đơn điệu giữ nguyên thứ tự,
nên so khớp tham lam không đổi, và dùng lại nguyên eval.metrics.paired_bootstrap. Box dưới min(lưới) bị bỏ trước khi so
khớp: so khớp tham lam theo conf giảm dần nên box conf thấp không đổi kết quả của box conf cao hơn (AP thì đổi, nên
công cụ này không báo AP).

Thư mục RUNS của mỗi tập chứa pt_<biến thể>, fp16_<biến thể>, int8_<biến thể> (bố cục của scripts/run_rq2.py).

Ví dụ:
    .venv/bin/python tools/int8_conf.py \\
        --fit sds_det runs/rq2/sds_det data/processed/sds_det/images/val data/processed/sds_det/labels/val \\
              '^(v\\d+)_' - \\
        --test visdrone-testdev runs/rq2/visdrone-testdev data/processed/visdrone/images/test-dev \\
               data/processed/visdrone/labels/test-dev '^(\\d+)_' data/processed/visdrone/ignore/test-dev \\
        --variants full1280 tiled --crossfit --output runs/int8_conf
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from eval.eval_by_size import evaluate_config, image_clusters, load_ground_truth
from eval.metrics import ALL_SIZES, merge_matches, operating_point, paired_bootstrap
from shared.config import parse_args_with_config
from shared.provenance import write_run_config

Parts = list[tuple[np.ndarray, np.ndarray, int]]
GRID = [round(0.01 * k, 2) for k in range(5, 26)]  # 0,05 … 0,25
PRECISIONS = ("pt", "fp16", "int8")


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    meta = ("NAME", "RUNS", "IMAGES", "LABELS", "CLUSTER", "IGNORE")
    parser.add_argument("--fit", nargs=6, metavar=meta, default=None,
                        help="Tập val để chọn ngưỡng; CLUSTER và IGNORE là '-' nếu không có")
    parser.add_argument("--test", nargs=6, metavar=meta, required=True, help="Tập kiểm chứng")
    parser.add_argument("--variants", nargs="+", default=["full1280", "tiled"], help="Hậu tố biến thể (pt_<hậu tố>…)")
    parser.add_argument("--crossfit", action="store_true", help="Thêm chọn chéo hai nửa video trên tập test")
    parser.add_argument("--base-conf", type=float, default=0.25, help="Ngưỡng vận hành chung (quy ước)")
    parser.add_argument("--grid", type=float, nargs="+", default=GRID, help="Các ngưỡng INT8 được thử")
    parser.add_argument("--iou", type=float, default=0.5, help="IoU dùng để chọn ngưỡng")
    parser.add_argument("--test-ious", type=float, nargs="+", default=[0.5, 0.3], help="Các IoU khi kiểm chứng")
    parser.add_argument("--bootstrap", type=int, default=1000, help="Số lần bootstrap")
    parser.add_argument("--output", type=Path, required=True, help="Thư mục kết quả")
    return parse_args_with_config(parser)


def rescale(parts: Parts, threshold: float, base: float) -> Parts:
    """Nhân conf với base/threshold: recall, precision ở base của kết quả bằng của parts ở threshold."""
    factor = base / threshold
    return [(confs * factor, is_tp, n_gt) for confs, is_tp, n_gt in parts]


def curve(parts: Parts, grid: list[float]) -> pd.DataFrame:
    """Recall, precision và số dự đoán được giữ ở từng ngưỡng của lưới."""
    match = merge_matches(parts)
    rows = []
    for t in sorted(grid):
        recall, precision = operating_point(match, t)
        rows.append({"threshold": t, "recall": recall, "precision": precision, "n_pred": int((match.confs >= t).sum())})
    return pd.DataFrame(rows)


def select_threshold(table: pd.DataFrame, target_recall: float, target_precision: float, rule: str,
                     fallback: float) -> float:
    """Chọn ngưỡng theo quy tắc trên bảng curve(); không ngưỡng nào đạt thì trả fallback (ngưỡng chung)."""
    if rule == "precision":
        ok = table[table["precision"] >= target_precision]
        return float(ok["threshold"].min()) if len(ok) else fallback
    if rule == "recall":
        ok = table[table["recall"] >= target_recall]
        return float(ok["threshold"].max()) if len(ok) else fallback
    raise ValueError(f"Quy tắc không hỗ trợ: {rule}")


def subset(parts: Parts, index: np.ndarray) -> Parts:
    """Lấy các ảnh theo chỉ số."""
    return [parts[i] for i in index]


def halves(clusters: np.ndarray) -> list[np.ndarray]:
    """Hai nửa ảnh theo video: sắp mã video, xen kẽ video vào nửa 0 và 1 (cố định, không ngẫu nhiên)."""
    order = {c: k % 2 for k, c in enumerate(sorted(set(clusters.tolist())))}
    fold = np.array([order[c] for c in clusters])
    return [np.where(fold == k)[0] for k in (0, 1)]


class DataSet:
    """Kết quả so khớp của pt/fp16/int8 một biến thể trên một tập, cho từng IoU, đã bỏ box dưới min_conf."""

    def __init__(self, spec: list[str], variant: str, ious: list[float], min_conf: float) -> None:
        self.name, runs, images, labels, cluster, ignore = spec
        names = sorted(pd.read_csv(Path(runs) / f"pt_{variant}" / "per_image.csv")["image"])
        self.gt = load_ground_truth(names, Path(images), Path(labels), [0], None if ignore == "-" else Path(ignore))
        self.clusters = image_clusters(list(self.gt), None if cluster == "-" else cluster)
        self.matches: dict[tuple[str, float], dict[str, Parts]] = {}
        for precision in PRECISIONS:
            run = Path(runs) / f"{precision}_{variant}"
            if not run.is_dir():
                continue
            if sorted(pd.read_csv(run / "per_image.csv")["image"]) != names:
                raise SystemExit(f"{run} không cùng tập ảnh với pt_{variant}")
            boxes = pd.read_csv(run / "boxes.csv")
            boxes = boxes[boxes["conf"] >= min_conf]
            for iou in ious:
                self.matches[(precision, iou)] = evaluate_config(boxes, self.gt, iou)

    def all_parts(self, precision: str, iou: float, index: np.ndarray | None = None) -> Parts:
        """Kết quả so khớp nhóm "all", có thể chỉ một phần ảnh."""
        parts = self.matches[(precision, iou)][ALL_SIZES]
        return parts if index is None else subset(parts, index)


def fit(data: DataSet, iou: float, base: float, grid: list[float], index: np.ndarray | None = None
        ) -> tuple[dict[str, float], pd.DataFrame, dict[str, float]]:
    """Chọn ngưỡng INT8 theo cả hai quy tắc trên (một phần) tập; trả ngưỡng, đường INT8, điểm mốc PyTorch."""
    pt_recall, pt_precision = operating_point(merge_matches(data.all_parts("pt", iou, index)), base)
    table = curve(data.all_parts("int8", iou, index), grid)
    chosen = {rule: select_threshold(table, pt_recall, pt_precision, rule, base) for rule in ("precision", "recall")}
    return chosen, table, {"pt_recall": pt_recall, "pt_precision": pt_precision}


def compare(data: DataSet, threshold: float, base: float, ious: list[float], n_boot: int,
            index: np.ndarray | None = None) -> list[dict[str, Any]]:
    """INT8 ở threshold (B) so với pt, fp16, int8 ở base (A): recall theo nhóm cỡ, precision nhóm "all"."""
    clusters = data.clusters if index is None or data.clusters is None else data.clusters[index]
    rows = []
    for iou in ious:
        int8 = data.matches[("int8", iou)]
        for ref in PRECISIONS:
            if (ref, iou) not in data.matches:
                continue
            for size_bin, parts_a in data.matches[(ref, iou)].items():
                parts_a = parts_a if index is None else subset(parts_a, index)
                parts_b = rescale(int8[size_bin] if index is None else subset(int8[size_bin], index), threshold, base)
                metrics = {"recall": 0} | ({"precision": 1} if size_bin == ALL_SIZES else {})
                for metric, k in metrics.items():
                    d = paired_bootstrap(parts_a, parts_b, lambda m, k=k: operating_point(m, base)[k], n_boot,
                                         clusters=clusters)
                    rows.append({"iou": iou, "reference": f"{ref}@{base:g}", "size_bin": size_bin, "metric": metric,
                                 "A": round(d.a, 4), "B": round(d.b, 4), "diff": round(d.diff, 4),
                                 "diff_lo": round(d.lo, 4), "diff_hi": round(d.hi, 4), "p_value": round(d.p_value, 4),
                                 "significant": bool(d.lo > 0 or d.hi < 0)})
    return rows


def main() -> None:
    """Chọn ngưỡng trên --fit (và chọn chéo nếu --crossfit), kiểm chứng trên --test, ghi JSON và CSV."""
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    min_conf = min(min(args.grid), args.base_conf)
    ious = sorted(set(args.test_ious) | {args.iou}, reverse=True)
    chosen_all: dict[str, Any] = {}
    curves, results = [], []
    for variant in args.variants:
        test = DataSet(args.test, variant, ious, min_conf)
        plans: list[tuple[str, str, dict[str, float], np.ndarray | None]] = []
        if args.fit:
            fit_data = DataSet(args.fit, variant, [args.iou], min_conf)
            chosen, table, ref = fit(fit_data, args.iou, args.base_conf, args.grid)
            curves.append(table.assign(variant=variant, fit=fit_data.name, fold="all", **ref))
            chosen_all[f"{variant}/{fit_data.name}"] = chosen | ref
            plans.append((fit_data.name, "all", chosen, None))
        if args.crossfit:
            if test.clusters is None:
                raise SystemExit("--crossfit cần CLUSTER của tập test")
            folds = halves(test.clusters)
            for k in (0, 1):
                chosen, table, ref = fit(test, args.iou, args.base_conf, args.grid, folds[1 - k])
                curves.append(table.assign(variant=variant, fit=f"{test.name}_half{1 - k}", fold=f"half{k}", **ref))
                chosen_all[f"{variant}/{test.name}_half{1 - k}"] = chosen | ref
                plans.append((f"{test.name}_half{1 - k}", f"half{k}", chosen, folds[k]))
        for fit_name, fold, chosen, index in plans:
            for rule, threshold in chosen.items():
                print(f"[{variant}] chọn trên {fit_name}, quy tắc {rule}: ngưỡng INT8 {threshold:g}; chấm trên "
                      f"{test.name} ({fold})")
                for row in compare(test, threshold, args.base_conf, args.test_ious, args.bootstrap, index):
                    results.append({"variant": variant, "fit": fit_name, "rule": rule, "int8_conf": threshold,
                                    "test": test.name, "fold": fold} | row)
    pd.concat(curves).to_csv(args.output / "fit_curve.csv", index=False)
    table = pd.DataFrame(results)
    table.to_csv(args.output / "int8_conf.csv", index=False)
    (args.output / "thresholds.json").write_text(json.dumps(chosen_all, ensure_ascii=False, indent=2), encoding="utf-8")
    write_run_config(args.output, Path(__file__).name, None, None, vars(args))
    main_rows = table[(table["iou"] == args.iou) & (table["reference"].str.startswith("pt@"))]
    print(main_rows[["variant", "fit", "rule", "int8_conf", "fold", "size_bin", "metric", "A", "B", "diff", "diff_lo",
                     "diff_hi"]].to_string(index=False))
    print(f"\nKết quả lưu tại: {args.output}")


if __name__ == "__main__":
    main()
