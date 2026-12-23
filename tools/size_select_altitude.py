"""Chọn mô hình theo độ cao bay (V12, bản rẻ của ghép hai mô hình V4).

V4 (`size_ensemble.py`) chạy cả hai mô hình rồi lấy box mô hình chính dưới T = 45 px vào mạng, box mô hình gốc từ T trở
lên: gấp đôi suy luận. Bản rẻ: mỗi khung chỉ chạy một mô hình, chọn theo cỡ người **dự kiến** từ độ cao bay (cùng công
thức `edge.georef.expected_person_px` mà thu nhỏ theo độ cao dùng): dưới T dùng mô hình chính, từ T dùng mô hình gốc.
T = 45 lấy nguyên từ V4, không chọn lại.

Dữ liệu có độ cao thật từng khung: SeaDronesSee-MOT (23 đoạn). `prepare` dựng một tập dạng ảnh + nhãn YOLO từ các khung
10 khung/giây đã tách (V5), lấy mỗi `--step` khung một.

    .venv/bin/python tools/size_select_altitude.py prepare --out data/processed/sds_mot_det
    .venv/bin/python scripts/run_baseline.py --source data/processed/sds_mot_det/images ...   # E1 và E2c toàn ảnh 1280
    .venv/bin/python tools/size_select_altitude.py select --small <E2c> --large <E1> --data data/processed/sds_mot_det \
        --output runs/size_select/altitude
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edge.georef import Camera  # noqa: E402
from tools.size_ensemble import write_run  # noqa: E402


def expected_px_input(alt_m: float, width: int, height: int, imgsz: int, fov_deg: float, person_m: float) -> float:
    """Cỡ người dự kiến (px) **vào mạng** ở chế độ toàn ảnh: px trên khung gốc × imgsz / cạnh dài khung."""
    cam = Camera.from_fov(fov_deg, "diagonal", width, height)
    return person_m * cam.f_px / alt_m * imgsz / max(width, height)


def choose(meta: pd.DataFrame, threshold: float, imgsz: int, fov_deg: float, person_m: float) -> pd.Series:
    """Mỗi ảnh: "small" (mô hình chính) nếu cỡ người dự kiến vào mạng < T, ngược lại "large" (mô hình gốc)."""
    px = [expected_px_input(r.alt_agl_m, int(r.width), int(r.height), imgsz, fov_deg, person_m) for r in meta.itertuples()]
    return pd.Series(["small" if p < threshold else "large" for p in px], index=meta["image"].to_numpy(), name="model")


def select_boxes(small: pd.DataFrame, large: pd.DataFrame, pick: pd.Series) -> pd.DataFrame:
    """Box của mô hình được chọn cho từng ảnh."""
    s = small[small["image"].map(pick) == "small"]
    lg = large[large["image"].map(pick) == "large"]
    return pd.concat([s, lg], ignore_index=True)


def yolo_line(box: list[float], w: int, h: int) -> str:
    """Box pixel [x1, y1, x2, y2] → dòng nhãn YOLO lớp 0."""
    x1, y1, x2, y2 = box
    return f"0 {(x1 + x2) / 2 / w:.6f} {(y1 + y2) / 2 / h:.6f} {(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}"


def cmd_prepare(args: argparse.Namespace) -> None:
    """Liên kết ảnh <đoạn>__<khung>.jpg, ghi nhãn YOLO từ truth.json và meta.csv (độ cao, cỡ khung)."""
    import cv2

    img_dir, lab_dir = args.out / "images", args.out / "labels"
    img_dir.mkdir(parents=True, exist_ok=True)
    lab_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for clip in sorted(p for p in args.frames.iterdir() if p.is_dir()):
        alt = pd.read_csv(clip / "altitude.csv").sort_values("image", key=lambda s: s.str[:-4].astype(int))
        truth = json.loads((args.truth / clip.name / "truth.json").read_text())
        w = h = None
        for i, r in enumerate(alt.itertuples()):
            if i % args.step:
                continue
            src = (clip / "frames" / r.image).resolve()
            if w is None:
                h, w = cv2.imread(str(src)).shape[:2]
            name = f"{clip.name}__{Path(r.image).stem}"
            link = img_dir / f"{name}.jpg"
            if not link.exists():
                link.symlink_to(src)
            people = truth.get(str(int(Path(r.image).stem)), [])
            (lab_dir / f"{name}.txt").write_text("".join(yolo_line(p["box"], w, h) + "\n" for p in people))
            rows.append({"image": f"{name}.jpg", "clip": clip.name, "alt_agl_m": r.alt_agl_m, "width": w, "height": h})
    pd.DataFrame(rows).to_csv(args.out / "meta.csv", index=False)
    print(f"{len(rows)} khung từ {len({r['clip'] for r in rows})} đoạn → {args.out}")


def cmd_select(args: argparse.Namespace) -> None:
    """Ghi lần chạy chọn mô hình theo độ cao và bảng tỉ lệ khung dùng mỗi mô hình."""
    meta = pd.read_csv(args.data / "meta.csv")
    pick = choose(meta, args.threshold, args.imgsz, args.fov_deg, args.person_m)
    small = pd.read_csv(args.small / "boxes.csv")
    large = pd.read_csv(args.large / "boxes.csv")
    per = pd.read_csv(args.small / "per_image.csv")
    write_run(select_boxes(small, large, pick), per, args.output)
    meta["model"] = meta["image"].map(pick)
    meta["px_input"] = [expected_px_input(r.alt_agl_m, int(r.width), int(r.height), args.imgsz, args.fov_deg,
                                          args.person_m) for r in meta.itertuples()]
    summary = meta.groupby("clip").agg(alt_median=("alt_agl_m", "median"), px_input_median=("px_input", "median"),
                                       frames=("image", "size"), share_large=("model", lambda s: (s == "large").mean()))
    summary.round(3).to_csv(args.output / "choice_by_clip.csv")
    print(summary.round(3).to_string())
    print(f"Khung dùng mô hình gốc: {(meta['model'] == 'large').mean():.3f} → {args.output}")


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("prepare")
    a.add_argument("--frames", type=Path, default=Path("data/processed/sds_mot_10fps"), help="Khung 10 khung/giây (V5)")
    a.add_argument("--truth", type=Path, default=Path("data/processed/sds_mot"), help="truth.json từng đoạn")
    a.add_argument("--step", type=int, default=5, help="Lấy mỗi N khung của bản 10 khung/giây (5 → 2 khung/giây)")
    a.add_argument("--out", type=Path, required=True)
    b = sub.add_parser("select")
    b.add_argument("--small", type=Path, required=True, help="Lần chạy mô hình chính (toàn ảnh)")
    b.add_argument("--large", type=Path, required=True, help="Lần chạy mô hình gốc (toàn ảnh)")
    b.add_argument("--data", type=Path, required=True, help="Thư mục của prepare (meta.csv)")
    b.add_argument("--threshold", type=float, default=45.0, help="T, px vào mạng (V4)")
    b.add_argument("--imgsz", type=int, default=1280)
    b.add_argument("--fov-deg", type=float, default=82.0, help="Góc nhìn chéo (như configs/edge.yaml)")
    b.add_argument("--person-m", type=float, default=0.5)
    b.add_argument("--output", type=Path, required=True)
    return p.parse_args()


def main() -> None:
    """Chạy lệnh con."""
    args = parse_args()
    {"prepare": cmd_prepare, "select": cmd_select}[args.cmd](args)


if __name__ == "__main__":
    main()
