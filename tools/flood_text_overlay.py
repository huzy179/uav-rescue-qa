"""Chữ đè trên video Thái Nguyên có gây báo nhầm không (việc V2 của ROADMAP).

Video `thainguyen-6W-QUHCh4ok` (bản tin, 854×480) có ba loại chữ đè: logo báo ở góc trên phải và dòng nguồn video ở
góc dưới trái trên **mọi** khung, phụ đề hai dòng phía dưới trên **một số** khung. Vùng chữ và danh sách khung có
phụ đề được đặt bằng cách **nhìn khung ảnh**, trước khi mở dự đoán (hằng số `ZONES`, `SUBTITLE_FRAMES` dưới đây).

Không chạy mô hình, không sửa nhãn hay thành phần tập đã khoá; bảng chính của `docs/results/flood.md` giữ nguyên.
Công cụ chỉ đọc dự đoán đã lưu (`runs/flood/<mô hình>/boxes.csv`) và làm hai việc:

1. Trên các khung Thái Nguyên: đếm báo nhầm ở điểm vận hành (dự đoán conf ≥ --conf không khớp người nào ở IoU
   ≥ --iou) và số báo nhầm nằm trong vùng chữ (diện tích dự đoán nằm trong vùng ≥ --ioa), theo từng loại vùng;
   đếm số người có nhãn nằm trong vùng chữ (để biết coi vùng chữ là vùng bỏ qua có che mất người không).
2. Ghi một thư mục vùng bỏ qua mới (vùng bỏ qua gốc của tập lũ, cộng vùng chữ của Thái Nguyên) rồi chấm lại toàn
   tập bằng `eval/eval_by_size.py` như `scripts/eval_flood.sh`, để có **kết quả phụ** khi dự đoán trên chữ không bị
   tính là sai. Vùng bỏ qua chỉ miễn tội cho dự đoán không khớp; nhãn người không đổi.

Ví dụ:
    .venv/bin/python tools/flood_text_overlay.py --output runs/flood_text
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

from eval.metrics import ioa_matrix, iou_matrix, load_yolo_labels  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

VIDEO = "thainguyen-6W-QUHCh4ok"
# Vùng chữ theo pixel của khung 854×480 (x1, y1, x2, y2), đo trên khung ảnh có lưới toạ độ.
ZONES: dict[str, tuple[float, float, float, float]] = {
    "logo": (685.0, 25.0, 825.0, 68.0),
    "nguon": (20.0, 428.0, 235.0, 455.0),
    "phu_de": (40.0, 352.0, 805.0, 422.0),
}
ALWAYS = ["logo", "nguon"]
# Khung có phụ đề, xác định bằng mắt trên bảng ghép 29 khung của video (không nhìn dự đoán).
SUBTITLE_FRAMES = {
    "thainguyen-6W-QUHCh4ok_000528", "thainguyen-6W-QUHCh4ok_000624", "thainguyen-6W-QUHCh4ok_000912",
    "thainguyen-6W-QUHCh4ok_001008", "thainguyen-6W-QUHCh4ok_001488", "thainguyen-6W-QUHCh4ok_001584",
    "thainguyen-6W-QUHCh4ok_001968", "thainguyen-6W-QUHCh4ok_002064",
}
CLUSTER = r"^(?:sanangelo-police|texas-xBvDRr6vy-k)?(.*?)_\d+$"  # như scripts/eval_flood.sh


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=Path("data/processed/flood"), help="Tập lũ đã khoá")
    parser.add_argument("--split", default="test")
    parser.add_argument("--runs", type=Path, default=Path("runs/flood"), help="Thư mục chứa <mô hình>/boxes.csv")
    parser.add_argument("--models", nargs="+", default=["E1", "E2c", "E4tiled"])
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--iou", type=float, default=0.5)
    parser.add_argument("--ioa", type=float, default=0.5, help="Tỉ lệ diện tích dự đoán nằm trong vùng chữ")
    parser.add_argument("--rescore-ious", nargs="+", type=float, default=[0.5, 0.3])
    parser.add_argument("--skip-rescore", action="store_true", help="Chỉ đếm, không chấm lại bằng eval_by_size.py")
    parser.add_argument("--output", type=Path, default=Path("runs/flood_text"))
    return parse_args_with_config(parser)


def zones_for(stem: str) -> dict[str, tuple[float, float, float, float]]:
    """Các vùng chữ của một khung (rỗng nếu không thuộc video Thái Nguyên)."""
    if not stem.startswith(VIDEO + "_"):
        return {}
    names = ALWAYS + (["phu_de"] if stem in SUBTITLE_FRAMES else [])
    return {n: ZONES[n] for n in names}


def to_yolo(box: tuple[float, float, float, float], width: int, height: int) -> str:
    """Một dòng YOLO lớp 0 (cx cy w h chuẩn hoá) cho một vùng pixel."""
    x1, y1, x2, y2 = box
    return f"0 {(x1 + x2) / 2 / width:.6f} {(y1 + y2) / 2 / height:.6f} {(x2 - x1) / width:.6f} {(y2 - y1) / height:.6f}"


def false_alarms_in_zones(
    pred_boxes: np.ndarray, pred_confs: np.ndarray, gt: np.ndarray, zones: dict[str, tuple[float, float, float, float]],
    iou_thr: float, ioa_thr: float,
) -> dict[str, int]:
    """Đếm báo nhầm (không khớp người nào, so khớp tham lam theo conf) và số báo nhầm nằm trong từng vùng chữ.

    Một báo nhầm nằm trong nhiều vùng chỉ tính cho vùng nó nằm nhiều nhất; `trong_chu` là tổng các vùng.
    """
    out = {"bao_nham": 0, "trong_chu": 0, **{n: 0 for n in ZONES}}
    if len(pred_boxes) == 0:
        return out
    hit = np.zeros(len(gt), dtype=bool)
    unmatched = []
    ious = iou_matrix(pred_boxes, gt) if len(gt) else np.zeros((len(pred_boxes), 0))
    for i in np.argsort(-pred_confs):
        cand = np.where((ious[i] >= iou_thr) & ~hit)[0] if len(gt) else np.array([], dtype=int)
        if len(cand):
            hit[cand[np.argmax(ious[i, cand])]] = True
        else:
            unmatched.append(i)
    out["bao_nham"] = len(unmatched)
    if not zones or not unmatched:
        return out
    names = list(zones)
    ioa = ioa_matrix(pred_boxes[unmatched], np.array([zones[n] for n in names], dtype=float))
    for row in ioa:
        if row.max() >= ioa_thr:
            out[names[int(row.argmax())]] += 1
            out["trong_chu"] += 1
    return out


def write_ignore_dir(data: Path, split: str, dst: Path) -> int:
    """Vùng bỏ qua gốc của tập lũ cộng vùng chữ của Thái Nguyên; trả về số vùng chữ đã thêm."""
    dst.mkdir(parents=True, exist_ok=True)
    n_added = 0
    for img in sorted((data / "images" / split).iterdir()):
        src = data / "ignore" / split / f"{img.stem}.txt"
        lines = [ln.rstrip("\n") for ln in src.read_text().splitlines() if ln.strip()] if src.exists() else []
        zones = zones_for(img.stem)
        if zones:
            with Image.open(img) as im:
                w, h = im.size
            lines += [to_yolo(b, w, h) for b in zones.values()]
            n_added += len(zones)
        (dst / f"{img.stem}.txt").write_text("\n".join(lines) + ("\n" if lines else ""))
    return n_added


def count_video(args: argparse.Namespace) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Báo nhầm trong vùng chữ theo mô hình, báo nhầm theo từng khung, và người có nhãn nằm trong vùng chữ."""
    images = sorted(p for p in (args.data / "images" / args.split).iterdir() if p.stem.startswith(VIDEO + "_"))
    gts, people_rows = {}, []
    for img in images:
        with Image.open(img) as im:
            w, h = im.size
        gt = load_yolo_labels(args.data / "labels" / args.split / f"{img.stem}.txt", w, h, [0])
        gts[img.name] = gt
        zones = zones_for(img.stem)
        if len(gt) and zones:
            ioa = ioa_matrix(gt, np.array(list(zones.values()), dtype=float))
            people_rows.append({"image": img.name, "n_people": len(gt),
                                "people_in_text": int((ioa.max(axis=1) >= args.ioa).sum())})
    rows, frame_rows = [], []
    for model in args.models:
        boxes = pd.read_csv(args.runs / model / "boxes.csv")
        boxes = boxes[boxes["conf"] >= args.conf]
        total = {"model": model, "frames": len(images), "bao_nham": 0, "trong_chu": 0, **{n: 0 for n in ZONES}}
        for img in images:
            g = boxes[boxes["image"] == img.name]
            c = false_alarms_in_zones(g[["x1", "y1", "x2", "y2"]].to_numpy(float), g["conf"].to_numpy(float),
                                      gts[img.name], zones_for(img.stem), args.iou, args.ioa)
            for k, v in c.items():
                total[k] += v
            frame_rows.append({"model": model, "image": img.name, "n_people": len(gts[img.name]),
                               "bao_nham": c["bao_nham"], "trong_chu": c["trong_chu"]})
        total["share_in_text"] = round(total["trong_chu"] / total["bao_nham"], 3) if total["bao_nham"] else float("nan")
        total["bao_nham_per_frame"] = round(total["bao_nham"] / len(images), 3)
        total["bao_nham_ngoai_chu_per_frame"] = round((total["bao_nham"] - total["trong_chu"]) / len(images), 3)
        rows.append(total)
    frames = pd.DataFrame(frame_rows)
    frames["share_of_video"] = (frames["bao_nham"] / frames.groupby("model")["bao_nham"].transform("sum")).round(3)
    return pd.DataFrame(rows), frames, pd.DataFrame(people_rows)


def rescore(args: argparse.Namespace, ignore_dir: Path) -> pd.DataFrame:
    """Chấm lại toàn tập với vùng chữ là vùng bỏ qua (cùng lệnh như scripts/eval_flood.sh), ghép với bảng gốc."""
    rows = []
    for model in args.models:
        for iou in args.rescore_ious:
            out = args.output / f"eval_{model}_iou{iou:g}"
            subprocess.run(
                [sys.executable, "eval/eval_by_size.py", "--runs", str(args.runs / model),
                 "--images", str(args.data / "images" / args.split), "--labels", str(args.data / "labels" / args.split),
                 "--ignore", str(ignore_dir), "--iou", f"{iou:g}", "--cluster-pattern", CLUSTER, "--output", str(out)],
                check=True, stdout=subprocess.DEVNULL,
            )
            new = pd.read_csv(out / "eval_by_size.csv")
            old = pd.read_csv(args.runs / f"eval_{model}_iou{iou:g}" / "eval_by_size.csv")
            for (_, a), (_, b) in zip(old.iterrows(), new.iterrows()):
                rows.append({"model": model, "iou": iou, "config": b["config"], "size_bin": b["size_bin"],
                             "AP_goc": a["AP"], "AP_bo_chu": b["AP"], "precision_goc": a["precision"],
                             "precision_bo_chu": b["precision"], "recall_goc": a["recall"], "recall_bo_chu": b["recall"]})
    return pd.DataFrame(rows)


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    counts, frames, people = count_video(args)
    counts.to_csv(args.output / "text_false_alarms.csv", index=False)
    frames.sort_values(["model", "bao_nham"], ascending=[True, False]).to_csv(
        args.output / "false_alarms_by_frame.csv", index=False)
    people.to_csv(args.output / "people_in_text.csv", index=False)
    ignore_dir = args.output / "ignore" / args.split
    n_zones = write_ignore_dir(args.data, args.split, ignore_dir)
    print(counts.to_string(index=False))
    print(f"Người có nhãn trong vùng chữ: {int(people['people_in_text'].sum()) if len(people) else 0}"
          f" / {int(people['n_people'].sum()) if len(people) else 0}; vùng chữ thêm vào vùng bỏ qua: {n_zones}")
    if not args.skip_rescore:
        table = rescore(args, ignore_dir)
        table.to_csv(args.output / "rescore.csv", index=False)
        print(table[table["size_bin"] == "all"].to_string(index=False))
    write_run_config(args.output, "tools/flood_text_overlay.py", None, None, vars(args))


if __name__ == "__main__":
    main()
