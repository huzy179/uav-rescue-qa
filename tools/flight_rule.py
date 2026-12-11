"""Quy tắc bay: người cỡ bao nhiêu pixel khi vào mạng, theo độ cao, độ phân giải camera và cách chạy mô hình.

Dùng đúng công thức của pipeline (`edge.georef.expected_person_px`: px = cỡ người × f / độ cao, góc nhìn chéo
--fov-deg), rồi nhân hệ số mạng thấy:

- `full1280`: chạy toàn ảnh ở --imgsz, ultralytics đổi cạnh dài về imgsz (r = imgsz / cạnh dài);
- `tiles`: cắt ô 640 giữ nguyên độ phân giải (r = 1).

Ghi hai bảng: px vào mạng ở các độ cao cho trước (`px_by_altitude.csv`) và độ cao tối đa để người còn đạt các
ngưỡng px (`max_altitude.csv`). Ngưỡng là đầu vào, đọc từ kết quả đo (`docs/results/flood_by_video.md`); công cụ
không tự chọn ngưỡng. Cỡ người 0,5 m là giả định của pipeline; 1,0 m gần cỡ box nhãn đo được trên SeaDronesSee
(`docs/results/person_px_check.md`).

Ví dụ:
    .venv/bin/python tools/flight_rule.py --output runs/stats/flight_rule
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from edge.georef import Camera  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

CAMERAS = {"4K": (3840, 2160), "1080p": (1920, 1080), "720p": (1280, 720)}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fov-deg", type=float, default=82.0, help="Góc nhìn chéo của camera (độ), như edge/main.py")
    parser.add_argument("--imgsz", type=int, default=1280, help="Cỡ ảnh khi chạy toàn ảnh")
    parser.add_argument("--person-m", type=float, nargs="+", default=[0.5, 1.0], help="Cỡ người (m)")
    parser.add_argument("--altitudes", type=float, nargs="+", default=[20, 30, 40, 50, 60, 80, 100, 120])
    parser.add_argument("--thresholds", type=float, nargs="+", default=[8, 16], help="Ngưỡng px vào mạng")
    parser.add_argument("--output", type=Path, default=Path("runs/stats/flight_rule"))
    return parse_args_with_config(parser)


def net_scale(mode: str, width: int, height: int, imgsz: int) -> float:
    """Hệ số đổi px ảnh gốc sang px vào mạng."""
    return imgsz / max(width, height) if mode == "full1280" else 1.0


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    write_run_config(args.output, Path(__file__).name, None, None, vars(args))
    px_rows, alt_rows = [], []
    for cam_name, (w, h) in CAMERAS.items():
        f_px = Camera.from_fov(args.fov_deg, "diagonal", w, h).f_px
        for mode in ("full1280", "tiles"):
            r = net_scale(mode, w, h, args.imgsz)
            for person in args.person_m:
                row = {"camera": cam_name, "mode": mode, "scale": r, "person_m": person}
                for alt in args.altitudes:
                    row[f"{alt:g}m"] = person * f_px * r / alt
                px_rows.append(row)
                for thr in args.thresholds:
                    alt_rows.append({"camera": cam_name, "mode": mode, "scale": r, "person_m": person,
                                     "threshold_px": thr, "max_altitude_m": person * f_px * r / thr})
    px = pd.DataFrame(px_rows)
    alt = pd.DataFrame(alt_rows)
    px.to_csv(args.output / "px_by_altitude.csv", index=False)
    alt.to_csv(args.output / "max_altitude.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(px.round(1).to_string(index=False))
        print()
        print(alt.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
