"""Lấy mẫu thưa khung SeaDronesSee-MOT để chạy detector như khi xử lý dày khung (ROADMAP V5).

Mỗi đoạn `data/processed/sds_mot/<đoạn>/frames` (30 khung/giây) được lấy một khung mỗi --step khung (step 3 = 10
khung/giây), ghi thành liên kết mềm trong `<dst>/<đoạn>/frames`, kèm `altitude.csv` (image, alt_agl_m lấy từ dòng
telemetry cùng chỉ số khung) để `scripts/run_tiled.py --altitude-csv` thu nhỏ theo độ cao như cấu hình cuối.

Ví dụ:
    .venv/bin/python tools/sds_mot_subsample.py --src data/processed/sds_mot --dst data/processed/sds_mot_10fps --step 3
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import pandas as pd

from shared.config import parse_args_with_config


def pick_frames(names: list[str], step: int) -> list[str]:
    """Các tên khung (sắp theo số) giữ lại khi lấy một khung mỗi step khung, bắt đầu từ khung đầu."""
    ordered = sorted(names, key=lambda n: int(Path(n).stem))
    return ordered[::step]


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--src", type=Path, required=True, help="Thư mục sds_mot đã chuyển")
    parser.add_argument("--dst", type=Path, required=True, help="Thư mục ghi")
    parser.add_argument("--step", type=int, default=3, help="Lấy một khung mỗi bao nhiêu khung")
    return parse_args_with_config(parser)


def main() -> None:
    """Tạo liên kết mềm và altitude.csv cho mọi đoạn."""
    args = parse_args()
    for clip in sorted(p for p in args.src.iterdir() if (p / "frames").is_dir()):
        out = args.dst / clip.name / "frames"
        out.mkdir(parents=True, exist_ok=True)
        tel = pd.read_csv(clip / "telemetry.csv")
        names = pick_frames([p.name for p in (clip / "frames").iterdir() if p.suffix == ".jpg"], args.step)
        rows = []
        for name in names:
            link = out / name
            if not link.exists():
                os.symlink((clip / "frames" / name).resolve(), link)
            rows.append({"image": name, "alt_agl_m": float(tel["alt_agl_m"].iloc[int(Path(name).stem)])})
        pd.DataFrame(rows).to_csv(args.dst / clip.name / "altitude.csv", index=False)
        print(f"{clip.name}: {len(names)} khung")


if __name__ == "__main__":
    main()
