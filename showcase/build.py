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
import shutil
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from console.errors import match_errors
from edge.georef import Camera, footprint
from eval.metrics import load_yolo_labels
from eval.track_confirm_eval import match_track, read_jsonl, score
from shared.config import parse_args_with_config
from shared.schema import Telemetry
from tools.demo_panels import load_preds

VIDEO = "val-m100-DJI_0001-v21"
MOVING = "val-mavic-DJI_0069-v9"
# (người được báo, đủ điều kiện, cảnh báo, nhầm, lặp) chép từ docs/results/sds_mot_confirm.md, dùng để đối chiếu
EXPECTED = {"geo": (12, 19, 37, 13, 12), "bytetrack_t01": (2, 19, 2, 0, 0),
            "geo_10fps": (13, 26, 78, 44, 21), "bytetrack_t01_10fps": (12, 26, 39, 2, 25)}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--output", type=Path, default=Path("runs/demo/show"))
    p.add_argument("--flood", type=Path, default=Path("data/processed/flood"))
    p.add_argument("--video-fps", type=float, default=5.0, help="Số khung mỗi giây của video nền")
    p.add_argument("--video-width", type=int, default=1280)
    p.add_argument("--flood-show", type=Path, default=Path("runs/demo/flood_show/nidarx-flood-1.json"),
                   help="Video xếp chồng của màn Lũ thật (tools/flood_show.py)")
    p.add_argument("--flood-total", type=Path, default=Path("runs/demo/flood_full/tong.csv"),
                   help="Số trên màn kết video trọn vẹn (tools/flood_full.py), để đối chiếu")
    p.add_argument("--ruler", type=Path, default=Path("runs/demo/pixel_ruler/ruler.json"),
                   help="Màn Thước pixel (tools/pixel_ruler.py)")
    p.add_argument("--sds-curve", type=Path, default=Path("runs/e6_sds/eval/recall_by_pixels.csv"),
                   help="Recall theo px trên SeaDronesSee (e6_sds_pilot.md)")
    p.add_argument("--flood-curve", type=Path, default=Path("runs/flood/by_video/recall_by_px.csv"),
                   help="Recall theo px vào mạng trên tập lũ (tools/flood_by_video.py, flood_by_video.md)")
    return p


def rounded(boxes: np.ndarray) -> list[list[float]]:
    return [[round(float(v), 1) for v in b] for b in boxes]


def split_errors(boxes: np.ndarray, confs: np.ndarray, gts: np.ndarray, iou: float = 0.5) -> dict[str, Any]:
    """Dự đoán đúng, báo nhầm và nhãn được thấy, theo cùng hàm so khớp của console và demo_panels."""
    err = match_errors(boxes, confs, gts, iou, None)
    return {"tp": rounded(boxes[[i for i, _ in err.tp]]), "fp": rounded(boxes[err.fp]), "missed": list(err.fn)}


def median_person(gts: list[list[float]]) -> int:
    """Người mở màn và kết màn: nhãn có diện tích trung vị (số chẵn thì lấy nhãn nhỏ hơn, hoà thì chỉ số nhỏ). Không chọn tay."""
    order = sorted(range(len(gts)), key=lambda i: ((gts[i][2] - gts[i][0]) * (gts[i][3] - gts[i][1]), i))
    return order[(len(order) - 1) // 2]


def square_crop(img: np.ndarray, box: list[int], half: int = 90) -> np.ndarray:
    """Ảnh vuông quanh box, đẩy vào trong khi sát mép để không bị méo."""
    h, w = img.shape[:2]
    x1, y1, x2, y2 = box
    half = min(int(max(half, x2 - x1, y2 - y1)), h // 2, w // 2)
    cx, cy = min(max((x1 + x2) // 2, half), w - half), min(max((y1 + y2) // 2, half), h - half)
    return img[cy - half:cy + half, cx - half:cx + half]


def classify(confirmations: list[dict[str, Any]], truth: dict[int, list[dict[str, Any]]], iou: float = 0.3) -> list[str]:
    """Nhãn "dung", "lap" hay "nham" cho từng cảnh báo theo thứ tự thời gian, cùng luật với track_confirm_eval.score."""
    return [k for k, _ in classify_tracks(confirmations, truth, iou)]


def classify_tracks(confirmations: list[dict[str, Any]], truth: dict[int, list[dict[str, Any]]],
                    iou: float = 0.3) -> list[tuple[str, int | None]]:
    """Như `classify`, kèm mã người trong nhãn (None nếu báo nhầm)."""
    seen: set[int] = set()
    kinds = []
    for c in sorted(confirmations, key=lambda c: c["t"]):
        tid = match_track(tuple(c["box_px"]), truth.get(c["frame_id"], []), iou)
        kinds.append(("nham" if tid is None else "lap" if tid in seen else "dung", tid))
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


def check_flood_show(show: dict[str, Any], totals: list[dict[str, str]], picks: list[dict[str, str]]) -> None:
    """Số của màn Lũ thật phải khớp màn kết video trọn vẹn (tong.csv) và khung của quy tắc (picks.csv); lệch thì dừng."""
    frames = show["frames"]
    got = tuple(sum(f[k] for f in frames) for k in ("gt", "tp", "fp"))
    if got != tuple(show["total"][k] for k in ("gt", "tp", "fp")):
        raise SystemExit(f"{show['video']}: cộng các khung ra {got}, khác tổng trong file {show['total']}")
    row = next((r for r in totals if r["video"] == show["video"]), None)
    if row is None or got != tuple(int(row[k]) for k in ("gt", "tp", "fp")):
        raise SystemExit(f"{show['video']}: tính ra {got}, tong.csv ghi {row}")
    by_rule = {f["rule"]: f for f in frames if f["rule"]}
    for r in picks:
        if r["image"].rsplit("_", 1)[0] != show["video"]:
            continue
        f = by_rule.get(r["rule"])
        want = tuple(int(r[f"b_{k}"]) for k in ("tp", "fn", "fp"))
        if f is None or (f["tp"], f["fn"], f["fp"]) != want:
            raise SystemExit(f"{show['video']} khung {r['rule']}: {f}, picks.csv ghi {want}")


def flood_show(args: argparse.Namespace) -> dict[str, Any] | None:
    """Màn Lũ thật: đối chiếu số rồi chép video vào thư mục trình chiếu. Chưa dựng thì bỏ màn (trang báo cách dựng)."""
    video = args.flood_show.with_suffix(".mp4")
    if not (args.flood_show.exists() and video.exists()):
        print(f"[chưa có] {video}: .venv/bin/python tools/flood_show.py --output runs/demo/flood_show (cần GPU); màn Lũ thật sẽ trống")
        return None
    show = json.loads(args.flood_show.read_text(encoding="utf-8"))
    with args.flood_total.open(encoding="utf-8") as f:
        totals = list(csv.DictReader(f))
    with open("runs/demo/flood_panels/picks.csv", encoding="utf-8") as f:
        picks = list(csv.DictReader(f))
    check_flood_show(show, totals, picks)
    target = args.output / "lu_that.mp4"
    if not target.exists() or target.stat().st_mtime < video.stat().st_mtime:
        shutil.copyfile(video, target)
    return show


def read_curve(path: Path, models: list[str], basis: str | None = None, min_people: int = 0) -> dict[str, list]:
    """Đường recall theo nhóm px, chép nguyên từ CSV (không làm tròn): {mô hình: [[cận dưới, cận trên, số người, recall]]}."""
    with path.open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["model"] in models and (basis is None or r.get("basis") == basis)]
    out: dict[str, list] = {m: [] for m in models}
    for r in rows:
        n = int(r.get("n_gt") or r.get("people"))
        if n >= min_people:
            out[r["model"]].append([float(r["lo"]), float(r["hi"]) if r["hi"] != "inf" else None, n, float(r["recall"])])
    return out


def check_ruler(ruler: dict[str, Any]) -> None:
    """Số của màn Thước pixel phải tự nhất quán: người được chọn đúng cỡ từng mức, thấy thì có conf."""
    for level in ruler["levels"]:
        if abs(level["person_px"] - level["target_px"]) > 0.1:
            raise SystemExit(f"Thước pixel: mức {level['target_px']} px nhưng người {level['person_px']} px")
        for m, v in level["models"].items():
            if v["found"] != (v["conf"] is not None) or v["frame_found"] > v["frame_people"]:
                raise SystemExit(f"Thước pixel: số của {m} ở mức {level['target_px']} px không nhất quán")


def pixel_ruler(args: argparse.Namespace) -> dict[str, Any] | None:
    """Màn Thước pixel: ảnh cắt từng mức, kết quả mô hình, và hai đường recall đo được để đặt người này vào chỗ."""
    if not args.ruler.exists():
        print(f"[chưa có] {args.ruler}: .venv/bin/python tools/pixel_ruler.py --output runs/demo/pixel_ruler (cần GPU); màn Thước pixel sẽ trống")
        return None
    ruler = json.loads(args.ruler.read_text(encoding="utf-8"))
    check_ruler(ruler)
    for level in ruler["levels"]:
        shutil.copyfile(args.ruler.parent / level["crop"], args.output / f"px_{level['crop']}")
    ruler["sds"] = read_curve(args.sds_curve, ["E1", "E2c"])
    # Tập lũ: chỉ nhóm có từ 10 người, như hình của flood_by_video.md.
    ruler["flood"] = read_curve(args.flood_curve, ["E2c"], basis="px_net", min_people=10)["E2c"]
    return ruler


def ground_track(telemetry: Path, w: int, h: int) -> list[dict[str, Any]]:
    """Vị trí drone và vùng camera nhìn thấy, mỗi giây một dòng, tính bằng edge.georef (góc chéo 82 độ như cấu hình demo)."""
    cam = Camera.from_fov(82.0, "diagonal", w, h)
    out, last = [], -1.0
    for r in csv.DictReader(telemetry.open(encoding="utf-8")):
        t = float(r["t"])
        if t - last >= 1.0:
            tel = Telemetry(t=t, **{k: float(v) for k, v in r.items() if k != "t"})
            out.append({"t": t, "lat": tel.lat, "lon": tel.lon, "view": footprint(tel, cam)})
            last = t
    return out


def blink_frames(args: argparse.Namespace) -> dict[str, Any]:
    """8 giây đầu của đoạn drone di chuyển (v9), 15 khung/giây: nền của màn nhịp khung."""
    files = sorted((Path("data/processed/sds_mot") / MOVING / "frames").glob("*.jpg"))[:240:2]
    (args.output / "n").mkdir(exist_ok=True)
    for i, f in enumerate(files):
        img = cv2.imread(str(f))
        cv2.imwrite(str(args.output / f"n/{i:03d}.jpg"), cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA),
                    [cv2.IMWRITE_JPEG_QUALITY, 75])
    return {"n": len(files), "fps": 15}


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
        runs[name] = {"summary": got, "alerts": [{"t": round(c["t"], 3), "box": rounded(np.array([c["box_px"]]))[0], "kind": k, "person": tid}
                                                 for c, (k, tid) in zip(ordered, classify_tracks(conf, truth))]}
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
        x1, y1, x2, y2 = (int(v) for v in a["box_px"])
        cv2.rectangle(img, (x1 - 6, y1 - 6), (x2 + 6, y2 + 6), (71, 194, 255), 2)  # khung vàng: chỗ máy báo
        crop = square_crop(img, a["box_px"])
        cv2.imwrite(str(args.output / f"c/{a['alert_id']}.jpg"), cv2.resize(crop, (320, 320)), [cv2.IMWRITE_JPEG_QUALITY, 90])
        mission.append({k: a[k] for k in ("alert_id", "uav_id", "t", "lat", "lon", "position_error_m", "altitude_m", "cluster_id",
                                          "confidence", "frames_confirmed", "box_px", "model")})
    for a, b in zip(mission, runs["geo"]["alerts"], strict=True):
        if a["t"] != b["t"] or max(abs(p - q) for p, q in zip(a["box_px"], b["box"])) > 1:  # alerts.jsonl cắt phần lẻ
            raise SystemExit(f"{a['alert_id']}: alerts.jsonl và confirmations.jsonl không cùng thứ tự")
        a["kind"], a["person"] = b["kind"], b["person"]
    return {"w": w, "h": h, "track": ground_track(root / "telemetry.csv", w, h), "fps": args.video_fps, "n": n, "duration": n / args.video_fps, "runs": runs, "mission": mission}


def main() -> None:
    args = parse_args_with_config(build_parser())
    args.output.mkdir(parents=True, exist_ok=True)
    data = {"flood": flood_frames(args), "sea": sea_runs(args), "blink": blink_frames(args), "real": flood_show(args),
            "ruler": pixel_ruler(args)}
    first = data["flood"][0]
    data["hero"] = median_person(first["gts"])
    (args.output / "data.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"Xong: {len(data['flood'])} khung lũ, màn Lũ thật {'có' if data['real'] else 'chưa có'}, {data['sea']['n']} khung video, {len(data['sea']['mission'])} cảnh báo; mọi số khớp nguồn")


if __name__ == "__main__":
    main()
