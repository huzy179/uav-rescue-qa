"""Dải bay theo vật cản (việc V7 của ROADMAP): bay thấp nhất và cao nhất bao nhiêu để vừa vượt vật cản, vừa giữ
người trong dải mô hình nhận tốt.

Với mỗi camera, cách chạy, mô hình và cỡ người:

- **dải nhận tốt theo px vào mạng** [px_min, px_max] đọc từ kết quả đo `size_threshold.csv` (việc V1): cận dưới
  của nhóm "tot" nhỏ nhất và cận trên của nhóm "tot" lớn nhất của đúng chế độ (`full` cho toàn ảnh, `tiled` cho
  cắt ô 1:1) và đúng mô hình. Công cụ không tự chọn ngưỡng.
- px vào mạng ở độ cao h: px = cỡ người × f / h × r (công thức của pipeline, `edge.georef`, góc nhìn chéo; r là hệ
  số vào mạng: imgsz / cạnh dài khi chạy toàn ảnh, 1 khi cắt ô), nên người đủ to khi h ≤ cỡ × f × r / px_min và
  không quá to khi h ≥ cỡ × f × r / px_max.
- Cắt ô **có thu nhỏ theo độ cao** (`--target-person-px`) đưa người to về cỡ đích, nên không có cận "quá to"; chỉ
  còn cận "đủ to" của cắt ô 1:1 (thu nhỏ không bao giờ phóng to).
- **Cận dưới của dải bay** = max(vật cản cao nhất + khoảng an toàn, độ cao để người không quá to); **cận trên** =
  min(độ cao để người đủ to, trần độ cao). Cận dưới lớn hơn cận trên thì cấu hình đó không có dải bay.

Độ cao vật cản, khoảng an toàn và trần là đầu vào có ghi nguồn (`configs/flight_band.yaml`); dòng vật cản chưa có
nguồn (cao_m trống) bị bỏ qua.

Ví dụ:
    .venv/bin/python tools/flight_band.py --config configs/flight_band.yaml
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from edge.georef import Camera  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

CAMERAS = {"4K": (3840, 2160), "1080p": (1920, 1080)}
MODEL_LABEL = {"E1": "mô hình gốc", "E2c": "mô hình chính"}
# Cách chạy → (chế độ đo trong size_threshold.csv, có cận "quá to" không)
RUN_MODES = {"full1280": ("full", True), "tiles": ("tiled", True), "tiles_scaled": ("tiled", False)}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--size-threshold", type=Path, default=Path("runs/size_threshold/size_threshold.csv"))
    parser.add_argument("--fov-deg", type=float, default=82.0)
    parser.add_argument("--imgsz", type=int, default=1280)
    parser.add_argument("--person-m", type=float, nargs="+", default=[0.5, 1.0])
    parser.add_argument("--margin-m", type=float, default=10.0, help="Khoảng an toàn trên vật cản (giả định)")
    parser.add_argument("--ceiling-m", type=float, default=120.0)
    parser.add_argument("--ceiling-source", default="")
    parser.add_argument("--obstacles", type=yaml.safe_load, default=[], help="Danh sách {ten, cao_m, nguon}")
    parser.add_argument("--output", type=Path, default=Path("runs/flight_band"))
    return parse_args_with_config(parser)


def good_range(table: pd.DataFrame, mode: str, model: str) -> tuple[float, float]:
    """Dải px vào mạng nhận tốt: cận dưới nhóm 'tot' nhỏ nhất, cận trên nhóm 'tot' lớn nhất."""
    g = table[(table["mode"] == mode) & (table["model"] == model) & (table["level"] == "tot")]
    if g.empty:
        return float("nan"), float("nan")
    lo = float(g["px_lo"].min())
    hi_bin = g.loc[g["px_lo"].idxmax(), "px_bin"]
    hi = float("inf") if str(hi_bin).startswith(">=") else float(str(hi_bin).split("-")[1])
    return lo, hi


def altitude_for_px(person_m: float, f_px: float, r: float, px: float) -> float:
    """Độ cao mà người cỡ person_m có đúng px px vào mạng (px = cỡ × f / h × r)."""
    return person_m * f_px * r / px if px > 0 else float("inf")


def band(obstacle_m: float, margin_m: float, h_not_too_big: float, h_big_enough: float, ceiling_m: float
         ) -> tuple[float, float, bool]:
    """Cận dưới, cận trên của dải bay và cờ có dải hay không."""
    lo = max(obstacle_m + margin_m, h_not_too_big)
    hi = min(h_big_enough, ceiling_m)
    return lo, hi, lo <= hi


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    table = pd.read_csv(args.size_threshold)
    obstacles = [o for o in args.obstacles if o.get("cao_m") is not None]
    for o in args.obstacles:
        if o.get("cao_m") is None:
            print(f"Bỏ qua vật cản chưa có nguồn: {o['ten']}")
    tallest = max(obstacles, key=lambda o: o["cao_m"]) if obstacles else {"ten": "không", "cao_m": 0.0}
    rows = []
    for cam, (w, h) in CAMERAS.items():
        f_px = Camera.from_fov(args.fov_deg, "diagonal", w, h).f_px
        for run_mode, (meas_mode, has_big) in RUN_MODES.items():
            r = args.imgsz / max(w, h) if run_mode == "full1280" else 1.0
            for model in ("E2c", "E1"):
                px_min, px_max = good_range(table, meas_mode, model)
                for person in args.person_m:
                    h_enough = altitude_for_px(person, f_px, r, px_min)
                    h_not_big = altitude_for_px(person, f_px, r, px_max) if has_big else 0.0
                    row = {"camera": cam, "run_mode": run_mode, "model": model, "person_m": person,
                           "px_min": px_min, "px_max": px_max if has_big else float("inf"),
                           "h_not_too_big_m": round(h_not_big, 1), "h_big_enough_m": round(h_enough, 1)}
                    for o in [{"ten": "không vật cản", "cao_m": 0.0}, *obstacles]:
                        lo, hi, ok = band(o["cao_m"], args.margin_m if o["cao_m"] > 0 else 0.0, h_not_big,
                                          h_enough, args.ceiling_m)
                        rows.append({**row, "obstacle": o["ten"], "obstacle_m": o["cao_m"],
                                     "band_lo_m": round(lo, 1), "band_hi_m": round(hi, 1), "feasible": ok})
    out = pd.DataFrame(rows)
    out.to_csv(args.output / "flight_band.csv", index=False)
    pd.DataFrame(args.obstacles).to_csv(args.output / "obstacles.csv", index=False)
    write_run_config(args.output, "tools/flight_band.py", None, None,
                     {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(args).items()})
    pd.set_option("display.width", 220)
    show = out[out["obstacle"].isin(["không vật cản", tallest["ten"]]) & (out["person_m"] == 0.5)]
    print(show[["camera", "run_mode", "model", "px_min", "px_max", "h_not_too_big_m", "h_big_enough_m",
                "obstacle", "band_lo_m", "band_hi_m", "feasible"]].to_string(index=False))


if __name__ == "__main__":
    main()
