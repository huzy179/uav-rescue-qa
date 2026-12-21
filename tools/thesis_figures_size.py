"""Vẽ ba hình cho phần phát hiện nhận biết cỡ người của quyển tiếng Anh, từ đúng CSV trong `runs/` (nhãn tiếng Anh).

Script không tính số mới: chỉ đọc CSV và vẽ. Cùng kiểu hình với `tools/thesis_figures.py` (màu mô hình gốc xanh,
mô hình chính cam; in đen trắng vẫn phân biệt nhờ ký hiệu và nét), lưu 300 dpi.

- `fig7_size_levels.png`: recall vận hành theo px vào mạng, chế độ cắt ô, hai mô hình, khoảng tin cậy 95% theo video,
  nền tô theo mức của mô hình chính (tốt / kém / không nhận), mốc 45 px (`runs/size_threshold/size_threshold.csv`,
  `tools/size_threshold.py`; Bảng 7.14 của quyển).
- `fig7_size_ensemble.png`: cách ghép hai mô hình theo cỡ box (dải trên) và AP50 trên SeaDronesSee val theo ngưỡng T
  (`runs/size_ensemble/sds/selection.csv`, `tools/size_ensemble.py`).
- `fig7_flight_band.png`: dải bay của mô hình chính theo camera và cách chạy, người 0,5 m, với vật cản và trần
  (`runs/flight_band/flight_band.csv`, `tools/flight_band.py`).

Ví dụ:
    .venv/bin/python tools/thesis_figures_size.py
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from shared.config import parse_args_with_config  # noqa: E402

DPI = 300
BASE_COLOR = "#1f6fb2"
MAIN_COLOR = "#d4572a"
MODEL_NAMES = {"E1": "Base model (YOLO26s)", "E2c": "Main model (fine-tuned)"}
LEVEL_COLORS = {"tot": "#7fbf7f", "kem": "#f2c45a", "khong": "#d9534f"}
LEVEL_NAMES = {"tot": "good (recall ≥ 0.5)", "kem": "poor (0.1–0.5)", "khong": "not detected (< 0.1)"}
RUN_MODE_NAMES = {"full1280": "full image at 1280", "tiles": "tiles at 1:1", "tiles_scaled": "tiles, downscaled by altitude"}
NO_OBSTACLE = "không vật cản"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--size-threshold", type=Path, default=Path("runs/size_threshold/size_threshold.csv"))
    parser.add_argument("--selection", type=Path, default=Path("runs/size_ensemble/sds/selection.csv"))
    parser.add_argument("--flight-band", type=Path, default=Path("runs/flight_band/flight_band.csv"))
    parser.add_argument("--chosen-threshold", type=float, default=45.0, help="Ngưỡng T đã chọn (px vào mạng)")
    parser.add_argument("--ceiling", type=float, default=120.0, help="Trần độ cao (m), như configs/flight_band.yaml")
    parser.add_argument("--output", type=Path, default=Path("docs/thesis/figures"))
    return parser


def style(ax: plt.Axes) -> None:
    ax.grid(alpha=0.25, linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)


def bin_edges(px_bin: str) -> tuple[float, float]:
    """'4-6' → (4, 6); '>=362', '≥362' hoặc '362+' → (362, 362·√2): nhóm cuối không có cận trên thì lấy thêm một bậc √2."""
    text = px_bin.replace(">=", "").replace("≥", "").replace(" ", "")
    if text.endswith("+") or "-" not in text:
        lo = float(text.rstrip("+"))
        return lo, lo * math.sqrt(2)
    lo, hi = text.split("-")
    return float(lo), float(hi)


def bin_centre(px_bin: str) -> float:
    """Tâm nhóm trên trục log; cận dưới 0 lấy 2 như `tools/thesis_figures.py`."""
    lo, hi = bin_edges(px_bin)
    return math.sqrt(max(lo, 2.0) * hi)


def tiled_rows(table: pd.DataFrame, model: str) -> pd.DataFrame:
    rows = table[(table["mode"] == "tiled") & (table["model"] == model)].copy()
    rows["x"] = [bin_centre(b) for b in rows["px_bin"]]
    return rows.sort_values("x")


def plot_size_levels(table: pd.DataFrame, threshold: float, path: Path) -> None:
    fig, (ax, strip) = plt.subplots(2, 1, figsize=(6.6, 4.3), sharex=True, gridspec_kw={"height_ratios": [6, 1]})
    for model, color, marker, line in [("E1", BASE_COLOR, "o", "-"), ("E2c", MAIN_COLOR, "s", "--")]:
        rows = tiled_rows(table, model)
        ax.fill_between(rows["x"], rows["ci_lo"], rows["ci_hi"], color=color, alpha=0.13, linewidth=0)
        ax.plot(rows["x"], rows["recall"], color=color, linestyle=line, linewidth=2, marker=marker, markersize=4.5,
                label=MODEL_NAMES[model])
    ax.axvline(threshold, color="#444444", linewidth=1, linestyle=":")
    ax.text(threshold * 1.05, 0.93, f"{threshold:g} px", fontsize=8, color="#444444")
    for y in (0.5, 0.1):
        ax.axhline(y, color="#777777", linewidth=0.7, alpha=0.7)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Operating recall (confidence 0.25)")
    style(ax)
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    # Dải mức của mô hình chính
    for model, y0, label in [("E2c", 0.0, "Main"), ("E1", 1.0, "Base")]:
        for _, row in tiled_rows(table, model).iterrows():
            lo, hi = bin_edges(row["px_bin"])
            color = LEVEL_COLORS.get(row["level"], "#ffffff")
            strip.add_patch(plt.Rectangle((max(lo, 2.0), y0), hi - max(lo, 2.0), 1, color=color, linewidth=0))
    strip.set_ylim(0, 2)
    strip.set_yticks([0.5, 1.5], labels=["Main", "Base"], fontsize=8)
    strip.axvline(threshold, color="#444444", linewidth=1, linestyle=":")
    strip.spines[["top", "right"]].set_visible(False)
    strip.set_xscale("log")
    ticks = [4, 8, 16, 32, 64, 128, 256]
    strip.set_xticks(ticks, labels=[str(t) for t in ticks])
    strip.minorticks_off()
    strip.set_xlim(2, 600)
    strip.set_xlabel("Short side of the person at the network input (px, log scale; tiling)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=LEVEL_COLORS[k]) for k in ("tot", "kem", "khong")]
    fig.legend(handles, [LEVEL_NAMES[k] for k in ("tot", "kem", "khong")], loc="lower center", ncol=3,
               frameon=False, fontsize=8, bbox_to_anchor=(0.55, 0.0))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=DPI)
    plt.close(fig)


def selection_points(selection: pd.DataFrame) -> tuple[list[float], list[float], list[str], float]:
    """Điểm AP50 theo T; T vô cùng (ngưỡng lớn hơn mọi box) đặt sau điểm hữu hạn cuối một khoảng cố định."""
    finite = selection[selection["threshold"] < 10_000].sort_values("threshold")
    infinite = selection[selection["threshold"] >= 10_000]
    positions = list(range(len(finite)))
    labels = [f"{t:g}" for t in finite["threshold"]]
    values = finite["AP_all"].astype(float).tolist()
    inf_pos = float(len(finite))
    if not infinite.empty:
        positions.append(inf_pos)
        labels.append("∞")
        values.append(float(infinite["AP_all"].iloc[0]))
    return [float(p) for p in positions], values, labels, inf_pos


def plot_size_ensemble(selection: pd.DataFrame, threshold: float, path: Path) -> None:
    fig, (top, ax) = plt.subplots(2, 1, figsize=(6.6, 4.4), gridspec_kw={"height_ratios": [1, 3.2]})
    top.set_xlim(2, 600)
    top.set_xscale("log")
    top.axvspan(2, threshold, color=MAIN_COLOR, alpha=0.25, linewidth=0)
    top.axvspan(threshold, 600, color=BASE_COLOR, alpha=0.25, linewidth=0)
    top.text(math.sqrt(2 * threshold), 0.5, "boxes of the main model", ha="center", va="center", fontsize=8.5)
    top.text(math.sqrt(threshold * 600), 0.5, "boxes of the base model", ha="center", va="center", fontsize=8.5)
    top.axvline(threshold, color="#444444", linewidth=1.2)
    top.set_yticks([])
    ticks = [4, 8, 16, threshold, 128, 256]
    top.set_xticks(ticks, labels=[f"{t:g}" for t in ticks])
    top.set_xlabel("Short side of a predicted box at the network input (px); duplicates across models removed at IoU 0.5",
                   fontsize=8)
    top.spines[["top", "right", "left"]].set_visible(False)
    top.minorticks_off()

    positions, values, labels, _ = selection_points(selection)
    ax.plot(positions, values, color="#333333", marker="o", markersize=4.5, linewidth=1.6)
    ends = {0: ("T = 0: base model only", BASE_COLOR), len(values) - 1: ("T = ∞: main model only", MAIN_COLOR)}
    for idx, (text, color) in ends.items():
        ax.plot(positions[idx], values[idx], marker="o", markersize=7, color=color, zorder=3)
        ax.annotate(text, (positions[idx], values[idx]), textcoords="offset points",
                    xytext=(8, 8) if idx == 0 else (-10, -16), ha="left" if idx == 0 else "right",
                    fontsize=8, color=color)
    if f"{threshold:g}" in labels:
        idx = labels.index(f"{threshold:g}")
        ax.plot(positions[idx], values[idx], marker="*", markersize=13, color="#222222", zorder=3)
        ax.annotate(f"chosen T = {threshold:g} px", (positions[idx], values[idx]), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=8)
    ax.set_xticks(positions, labels=labels)
    ax.set_xlabel("Threshold T (px at the network input), chosen on SeaDronesSee val")
    ax.set_ylabel("AP50, all sizes")
    low, high = min(values), max(values)
    ax.set_ylim(low - 0.03, high + 0.03)
    style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)


def band_rows(table: pd.DataFrame, model: str = "E2c", person_m: float = 0.5) -> pd.DataFrame:
    """Một dòng cho mỗi (camera, cách chạy): độ cao người còn đủ to / không quá to, và cận dưới theo từng vật cản."""
    rows = table[(table["model"] == model) & (table["person_m"] == person_m)]
    out = []
    for (camera, mode), group in rows.groupby(["camera", "run_mode"], sort=False):
        free = group[group["obstacle"] == NO_OBSTACLE].iloc[0]
        obstacles = group[group["obstacle"] != NO_OBSTACLE]
        out.append({
            "camera": camera, "run_mode": mode,
            "h_low": float(free["h_not_too_big_m"]) if pd.notna(free["h_not_too_big_m"]) else 0.0,
            "h_high": float(free["h_big_enough_m"]),
            "obstacles": [(float(r.obstacle_m), float(r.band_lo_m)) for r in obstacles.itertuples()],
        })
    order = {"4K": 0, "1080p": 1}
    mode_order = {"full1280": 0, "tiles": 1, "tiles_scaled": 2}
    return pd.DataFrame(out).sort_values(by=["camera", "run_mode"], key=lambda s: s.map(order if s.name == "camera"
                                                                                         else mode_order))


def obstacle_lines(rows: pd.DataFrame) -> list[tuple[float, float]]:
    """(chiều cao vật cản, cận dưới do vật cản và khoảng an toàn): cận dưới nhỏ nhất trên mọi cách chạy, vì cận lớn
    hơn ở vài dòng là do mô hình (người quá to), không phải do vật cản."""
    lows: dict[float, float] = {}
    for obstacles in rows["obstacles"]:
        for height, low in obstacles:
            lows[height] = min(low, lows.get(height, low))
    return sorted(lows.items())


# Tên vật cản trong runs/flight_band/flight_band.csv (tiếng Việt) và nhãn trên hình (tiếng Anh, quyển viết tiếng Anh)
OBSTACLE_LABELS = {"Cột điện bê tông ly tâm lưới phân phối": "distribution poles",
                   "Cột truyền tải 500 kV mạch kép": "500 kV towers",
                   "Nhà dân nhiều tầng": "houses", "Cây cao ven đường, trong làng": "trees"}


def obstacle_labels(table: pd.DataFrame) -> dict[float, str]:
    """Nhãn tiếng Anh theo chiều cao vật cản; vật cản lạ thì ghi "obstacle"."""
    rows = table[table["obstacle"] != NO_OBSTACLE].drop_duplicates("obstacle_m")
    return {float(r.obstacle_m): OBSTACLE_LABELS.get(r.obstacle, "obstacle") for r in rows.itertuples()}


def plot_flight_band(table: pd.DataFrame, ceiling: float, path: Path) -> None:
    rows = band_rows(table).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(6.6, 4.3))
    xmax = 230.0
    for y, row in rows.iterrows():
        ax.barh(y, row["h_high"] - row["h_low"], left=row["h_low"], height=0.55, color=MAIN_COLOR, alpha=0.35,
                edgecolor=MAIN_COLOR)
        ax.text(min(row["h_high"], xmax) + 2, y, f"{row['h_high']:g} m", va="center", ha="left", fontsize=7.5,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5, "alpha": 0.85})
    ax.axvspan(ceiling, xmax + 30, color="#bbbbbb", alpha=0.35, linewidth=0)
    ax.axvline(ceiling, color="#333333", linewidth=1.2)
    ax.text(ceiling + 4, len(rows) - 1.5, f"above the ceiling\nof {ceiling:g} m", fontsize=8, va="center", color="#333333")
    names = obstacle_labels(table)
    lines = obstacle_lines(rows)
    top = -0.75 - 0.45 * len(lines)
    for i, (height, low) in enumerate(lines):
        ax.axvline(height, color=BASE_COLOR, linewidth=1)
        ax.axvline(low, color=BASE_COLOR, linewidth=1, linestyle="--")
        ax.text(low + 1.5, top + 0.4 + 0.45 * i, f"{names.get(height, 'obstacle')} {height:g} m + margin = {low:g} m",
                fontsize=7, color=BASE_COLOR, va="center",
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5, "alpha": 0.85})
    ax.set_yticks(range(len(rows)), labels=[f"{r.camera}, {RUN_MODE_NAMES.get(r.run_mode, r.run_mode)}"
                                            for r in rows.itertuples()], fontsize=8.5)
    ax.set_xlim(0, xmax + 30)
    ax.set_ylim(len(rows) - 0.5, top)
    ax.set_xlabel("Flight altitude (m)")
    style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)


def main() -> int:
    args = parse_args_with_config(build_parser())
    args.output.mkdir(parents=True, exist_ok=True)
    written = []
    if args.size_threshold.exists():
        path = args.output / "fig7_size_levels.png"
        plot_size_levels(pd.read_csv(args.size_threshold), args.chosen_threshold, path)
        written.append(path)
    if args.selection.exists():
        path = args.output / "fig7_size_ensemble.png"
        plot_size_ensemble(pd.read_csv(args.selection), args.chosen_threshold, path)
        written.append(path)
    if args.flight_band.exists():
        path = args.output / "fig7_flight_band.png"
        plot_flight_band(pd.read_csv(args.flight_band), args.ceiling, path)
        written.append(path)
    if not written:
        print("Không thấy CSV nào để vẽ", file=sys.stderr)
        return 1
    for path in written:
        print(f"Đã ghi {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
