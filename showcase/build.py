"""Dựng dữ liệu cho chế độ trình chiếu (`python -m showcase`) từ kết quả đã có, không chạy mô hình.

Ghi `runs/demo/show/`: data.json, ảnh lũ của ba khung chọn theo quy tắc cố định (`picks.csv`), khung video SeaDronesSee v21 và
ảnh cắt của từng cảnh báo. Mỗi số hiện trên màn hình được tính lại từ log rồi đối chiếu với nguồn đã báo cáo; lệch thì dừng.
Ảnh lũ có bản quyền: chỉ chiếu trong buổi bảo vệ, thư mục này nằm trong runs/ nên không lên git.

Ví dụ:
    .venv/bin/python -m showcase.build
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from console.errors import match_errors
from eval.metrics import load_yolo_labels
from eval.track_confirm_eval import match_track, read_jsonl, score
from shared.config import parse_args_with_config
from tools.demo_panels import load_preds

VIDEO = "val-m100-DJI_0001-v21"
# (người được báo, đủ điều kiện, cảnh báo, nhầm, lặp) chép từ docs/results/sds_mot_confirm.md, dùng để đối chiếu
EXPECTED = {"geo": (12, 19, 37, 13, 12), "bytetrack_t01": (2, 19, 2, 0, 0),
            "geo_10fps": (13, 26, 78, 44, 21), "bytetrack_t01_10fps": (12, 26, 39, 2, 25)}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--output", type=Path, default=Path("runs/demo/show"))
    p.add_argument("--flood", type=Path, default=Path("data/processed/flood"))
    p.add_argument("--video-fps", type=float, default=5.0, help="Số khung mỗi giây của video nền")
    p.add_argument("--video-width", type=int, default=1280)
    return p


def rounded(boxes: np.ndarray) -> list[list[float]]:
    return [[round(float(v), 1) for v in b] for b in boxes]


def split_errors(boxes: np.ndarray, confs: np.ndarray, gts: np.ndarray, iou: float = 0.5) -> dict[str, Any]:
    """Dự đoán đúng, báo nhầm và nhãn được thấy, theo cùng hàm so khớp của console và demo_panels."""
    err = match_errors(boxes, confs, gts, iou, None)
    return {"tp": rounded(boxes[[i for i, _ in err.tp]]), "fp": rounded(boxes[err.fp]), "missed": list(err.fn)}


def classify(confirmations: list[dict[str, Any]], truth: dict[int, list[dict[str, Any]]], iou: float = 0.3) -> list[str]:
    """Nhãn "dung", "lap" hay "nham" cho từng cảnh báo theo thứ tự thời gian, cùng luật với track_confirm_eval.score."""
    seen: set[int] = set()
    kinds = []
    for c in sorted(confirmations, key=lambda c: c["t"]):
        tid = match_track(tuple(c["box_px"]), truth.get(c["frame_id"], []), iou)
        kinds.append("nham" if tid is None else "lap" if tid in seen else "dung")
        if tid is not None:
            seen.add(tid)
    return kinds


def flood_frames(args: argparse.Namespace) -> list[dict[str, Any]]:
    preds = {"goc": load_preds(Path("runs/flood/E1")), "tinh": load_preds(Path("runs/flood/E2c"))}
    frames = []
    for row in csv.DictReader(open("runs/demo/flood_panels/picks.csv", encoding="utf-8")):
        name = row["image"]
        img = cv2.imread(str(args.flood / "images/test" / name))
        h, w = img.shape[:2]
        gts = load_yolo_labels(args.flood / "labels/test" / f"{Path(name).stem}.txt", w, h, [0])
        out = {"rule": row["rule"], "name": name, "w": w, "h": h, "gts": rounded(gts), "models": {}}
        for key, prefix in (("goc", "a"), ("tinh", "b")):
            boxes, confs = preds[key].get(name, (np.zeros((0, 4)), np.zeros(0)))
            keep = confs >= 0.25
            m = split_errors(boxes[keep], confs[keep], gts)
            got = (len(m["tp"]), len(m["missed"]), len(m["fp"]))
            want = tuple(int(row[f"{prefix}_{k}"]) for k in ("tp", "fn", "fp"))
            if got != want:
                raise SystemExit(f"{name} ({key}): tính ra {got}, picks.csv ghi {want}")
            out["models"][key] = m
        cv2.imwrite(str(args.output / f"lu_{row['rule']}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 93])
        frames.append(out)
    return frames


def sea_runs(args: argparse.Namespace) -> dict[str, Any]:
    root = Path("data/processed/sds_mot") / VIDEO
    truth = {int(k): v for k, v in json.loads((root / "truth.json").read_text()).items()}
    runs: dict[str, Any] = {}
    for name, want in EXPECTED.items():
        run = Path("runs/sds") / VIDEO / name
        conf, timings = read_jsonl(run / "confirmations.jsonl"), read_jsonl(run / "timings.jsonl")
        s = score(conf, truth, [r["frame_id"] for r in timings], {r["frame_id"]: r["t"] for r in timings}, 0.3, 3)
        got = (s["people_alerted"], s["people_eligible"], s["alerts"], s["false_alerts"], s["duplicate_alerts"])
        if got != want:
            raise SystemExit(f"{name}: tính ra {got}, docs/results/sds_mot_confirm.md ghi {want}")
        ordered = sorted(conf, key=lambda c: c["t"])
        runs[name] = {"summary": got, "alerts": [{"t": round(c["t"], 3), "box": rounded(np.array([c["box_px"]]))[0], "kind": k}
                                                 for c, k in zip(ordered, classify(conf, truth))]}
    files = sorted((root / "frames").glob("*.jpg"))
    step = 30.0 / args.video_fps
    n = int(len(files) / step)
    (args.output / "v").mkdir(exist_ok=True)
    for i in range(n):
        img = cv2.imread(str(files[int(i * step)]))
        h, w = img.shape[:2]
        small = cv2.resize(img, (args.video_width, round(h * args.video_width / w)), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(args.output / f"v/{i:04d}.jpg"), small, [cv2.IMWRITE_JPEG_QUALITY, 72])
    mission = []
    (args.output / "c").mkdir(exist_ok=True)
    confs = {c["t"]: c for c in read_jsonl(Path("runs/sds") / VIDEO / "geo/confirmations.jsonl")}
    for a in read_jsonl(Path("runs/sds") / VIDEO / "geo/alerts.jsonl"):
        frame = confs[a["t"]]["frame_id"]
        img = cv2.imread(str(files[frame]))
        x1, y1, x2, y2 = a["box_px"]
        half = int(max(90, (x2 - x1), (y2 - y1)))
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        crop = img[max(cy - half, 0):cy + half, max(cx - half, 0):cx + half]
        cv2.imwrite(str(args.output / f"c/{a['alert_id']}.jpg"), cv2.resize(crop, (240, 240)))
        mission.append({k: a[k] for k in ("alert_id", "uav_id", "t", "lat", "lon", "position_error_m", "altitude_m", "cluster_id",
                                          "confidence", "frames_confirmed", "box_px", "model")})
    return {"w": w, "h": h, "fps": args.video_fps, "n": n, "duration": n / args.video_fps, "runs": runs, "mission": mission}


def main() -> None:
    args = parse_args_with_config(build_parser())
    args.output.mkdir(parents=True, exist_ok=True)
    data = {"flood": flood_frames(args), "sea": sea_runs(args)}
    (args.output / "data.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"Xong: {len(data['flood'])} khung lũ, {data['sea']['n']} khung video, {len(data['sea']['mission'])} cảnh báo; mọi số khớp nguồn")


if __name__ == "__main__":
    main()
