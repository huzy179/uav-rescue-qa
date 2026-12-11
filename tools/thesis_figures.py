"""Vẽ lại các hình số liệu cho quyển tiếng Anh từ đúng CSV trong `runs/` (nhãn tiếng Anh, in đen trắng vẫn phân biệt).

Hình trong `docs/results/` và `runs/` ghi nhãn tiếng Việt và mã nội bộ (E1, E2c, pt_tiled_px10); quyển cần tên mô tả
tiếng Anh. Script không tính số mới: chỉ đọc CSV và vẽ.

- Hình 7.1 `fig7_1_recall_by_pixels.png`: recall vận hành theo cạnh ngắn người trên SeaDronesSee thu nhỏ
  (`runs/e6_sds/eval/recall_by_pixels.csv`, `eval/recall_by_pixels.py`; cùng cách đặt điểm trên trục log).
- Hình 7.2 `fig7_2_flood_recall.png`: recall vận hành theo nhóm cỡ người trên tập test lũ đã khoá, năm mô hình, khoảng
  tin cậy 95% bootstrap theo nguồn (`runs/flood/eval_<mã>_iou0.5/eval_by_size.csv`, `eval/eval_by_size.py`).
- Hình 7.3 `fig7_3_pareto.png`: recall vận hành theo tốc độ trên T4, SeaDronesSee val, biên Pareto
  (`runs/rq2/report/pareto.csv`, `scripts/after_rq2.py`).
- Hình 7.4 `fig7_4_altitude.png`: tỉ lệ bỏ sót theo độ cao, mô phỏng (`runs/rq3/altitude/summary.csv`, Bảng 7.17).
- Hình 7.5 `fig7_5_confirmation.png`: cảnh báo đúng, trùng, nhầm trên chuỗi SeaDronesSee v21, gom theo mặt đất và
  ByteTrack ở 2 và 10 khung/giây (`runs/sds/val-m100-DJI_0001-v21/*/track_eval.json`, Bảng 7.19).
- Hình 7.6 `fig7_6_alerts.png`: 12 cảnh báo đầu tiên theo thời gian của lần gom theo mặt đất trên chuỗi v21, ảnh cắt
  từ video SeaDronesSee-MOT (Apache 2.0), viền màu theo loại đúng, trùng, nhầm; không chọn tay.
- Hình 7.7 `fig7_7_latency.png`: độ trễ lớn nhất của cảnh báo, có và không thăm dò, mô phỏng
  (`runs/rq3/network/summary.csv`, Bảng 7.22).
- Hình 7.8 `fig7_8_network_px.png`: recall của mô hình chính trên tập lũ theo px ảnh gốc và px vào mạng, chồng đường
  SeaDronesSee thu nhỏ (`runs/flood/by_video/recall_by_px.csv` của `tools/flood_by_video.py`, nhóm từ 10 người).
- Các sơ đồ (Hình 2.1, 3.1, 3.2, 4.1–4.3, 6.1, 6.2): vẽ tay bằng SVG trong `docs/thesis/figures/src/`; `--diagrams` dựng PNG bằng Chrome không giao
  diện (bản cài kèm Playwright, hoặc `--chrome`). PNG được commit nên dựng file Word không cần Chrome.

Ví dụ:
    .venv/bin/python tools/thesis_figures.py
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from shared.config import parse_args_with_config  # noqa: E402

MODEL_NAMES = {"E1": "Base model (YOLO26s)", "E2c": "Main model (fine-tuned)"}
PRECISION_NAMES = {"pt": "PyTorch", "fp16": "TensorRT FP16", "int8": "TensorRT INT8"}
MARKERS = {"pt": "o", "fp16": "^", "int8": "D"}
SETTING_COLORS = {"full": "#1f6fb2", "tiled": "#888888", "tiled_px10": "#d4572a"}
SETTING_NAMES = {"full": "full image, 1280 px", "tiled": "tiles at original resolution",
                 "tiled_px10": "tiles after altitude-based downscaling"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--recall-by-pixels", type=Path, default=Path("runs/e6_sds/eval/recall_by_pixels.csv"))
    parser.add_argument("--pareto", type=Path, default=Path("runs/rq2/report/pareto.csv"))
    parser.add_argument("--pareto-dataset", default="sds_det")
    parser.add_argument("--flood", type=Path, default=Path("runs/flood"), help="Thư mục kết quả tập test lũ")
    parser.add_argument("--altitude", type=Path, default=Path("runs/rq3/altitude/summary.csv"), help="Hình 7.4")
    parser.add_argument("--confirm-runs", type=Path, default=Path("runs/sds/val-m100-DJI_0001-v21"), help="Hình 7.5, 7.6")
    parser.add_argument("--gallery-video", type=Path, default=Path("data/processed/sds_mot/val-m100-DJI_0001-v21"),
                        help="Khung ảnh và truth.json của chuỗi v21 (Hình 7.6)")
    parser.add_argument("--network", type=Path, default=Path("runs/rq3/network/summary.csv"), help="Hình 7.7")
    parser.add_argument("--flood-by-px", type=Path, default=Path("runs/flood/by_video/recall_by_px.csv"), help="Hình 7.8")
    parser.add_argument("--output", type=Path, default=Path("docs/thesis/figures"))
    parser.add_argument("--diagrams", action="store_true", help="Chỉ dựng PNG cho các sơ đồ SVG trong <output>/src")
    parser.add_argument("--chrome", default=None, help="Chrome không giao diện (mặc định tìm bản của Playwright)")
    return parser


def svg_size(svg: Path) -> tuple[int, int]:
    """Cỡ khung vẽ từ thuộc tính width, height của thẻ <svg>."""
    head = svg.read_text(encoding="utf-8")[:400]
    w = re.search(r'width="(\d+)"', head)
    h = re.search(r'height="(\d+)"', head)
    if not (w and h):
        raise ValueError(f"{svg}: thẻ <svg> thiếu width hoặc height")
    return int(w.group(1)), int(h.group(1))


def find_chrome(explicit: str | None) -> str:
    candidates = [explicit] if explicit else sorted(
        str(p) for p in Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/"
                                         "chrome-headless-shell")) + [shutil.which("chromium") or "", shutil.which("google-chrome") or ""]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise SystemExit("Không tìm thấy Chrome không giao diện (cài Playwright hoặc truyền --chrome)")


def render_diagrams(src_dir: Path, out_dir: Path, chrome: str, scale: float = 1.5) -> list[Path]:
    """Chụp mỗi file SVG thành PNG cùng tên ở out_dir, phóng scale lần cho rõ khi in."""
    written = []
    for svg in sorted(src_dir.glob("*.svg")):
        w, h = svg_size(svg)
        png = out_dir / f"{svg.stem}.png"
        subprocess.run([chrome, "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                        f"--force-device-scale-factor={scale}", f"--screenshot={png.resolve()}", svg.resolve().as_uri()],
                       check=True, capture_output=True, timeout=60)
        written.append(png)
    return written


def style(ax: plt.Axes) -> None:
    ax.grid(alpha=0.25, linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)


def group_centres(group: pd.DataFrame) -> np.ndarray:
    """Tâm nhóm trên trục log, như eval/recall_by_pixels.plot: nhóm cuối không có cận trên thì lấy thêm một bậc √2."""
    lo = group["lo"].clip(lower=2).to_numpy(dtype=float)
    hi = np.where(np.isinf(group["hi"].to_numpy(dtype=float)), lo * 1.41, group["hi"].to_numpy(dtype=float))
    return np.sqrt(lo * hi)


def plot_recall_by_pixels(table: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.3, 3.8))
    for (model, group), color, marker, line in zip(table.groupby("model", sort=False), ["#1f6fb2", "#d4572a"], ["o", "s"],
                                                   ["-", "--"]):
        x = group_centres(group)
        ax.fill_between(x, group["recall_lo"], group["recall_hi"], color=color, alpha=0.13, linewidth=0)
        ax.plot(x, group["recall"], color=color, linestyle=line, linewidth=2, marker=marker, markersize=5,
                label=MODEL_NAMES.get(model, model))
    ax.set_xscale("log")
    ax.set_xticks([4, 8, 16, 32, 64, 128], labels=["4", "8", "16", "32", "64", "128"])
    ax.set_ylim(0, 1)
    ax.set_xlabel("Short side of the person after downscaling (px, log scale)")
    ax.set_ylabel("Operating recall (confidence 0.25)")
    style(ax)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_network_px(flood: pd.DataFrame, sds: pd.DataFrame, path: Path, min_people: int = 10) -> None:
    """Hình 7.8: mô hình chính trên tập lũ theo px ảnh gốc và px vào mạng, cùng đường SeaDronesSee thu nhỏ (1:1)."""
    fig, ax = plt.subplots(figsize=(6.3, 3.8))
    main = flood[(flood["model"] == "E2c") & (flood["people"] >= min_people)]
    styles = [("px_native", "#8a8f96", "--", "^", "Flood, pixels in the original frame"),
              ("px_net", "#1f6fb2", "-", "o", "Flood, pixels the network sees")]
    for basis, color, line, marker, label in styles:
        group = main[main["basis"] == basis]
        x = group_centres(group)
        if basis == "px_net":
            ax.fill_between(x, group["recall_lo"], group["recall_hi"], color=color, alpha=0.13, linewidth=0)
        ax.plot(x, group["recall"], color=color, linestyle=line, linewidth=2, marker=marker, markersize=5, label=label)
    ref = sds[sds["model"] == "E2c"]
    ax.plot(group_centres(ref), ref["recall"], color="#2a8a4a", linestyle=":", linewidth=2, marker="s", markersize=4,
            label="SeaDronesSee, controlled downscaling (1:1)")
    ax.set_xscale("log")
    ax.set_xticks([4, 8, 16, 32, 64, 128], labels=["4", "8", "16", "32", "64", "128"])
    ax.set_ylim(0, 1)
    ax.set_xlabel("Short side of the person (px, log scale)")
    ax.set_ylabel("Operating recall (confidence 0.25)")
    style(ax)
    ax.legend(frameon=False, loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def setting_of(variant: str) -> str:
    return "tiled_px10" if variant.endswith("_px10") else ("tiled" if "_tiled" in variant else "full")


def plot_pareto(table: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.3, 4.0))
    for row in table.itertuples():
        precision, setting = row.variant.split("_")[0], setting_of(row.variant)
        ax.scatter(row.fps_at_p95, row.recall, marker=MARKERS[precision], s=55, color=SETTING_COLORS[setting],
                   edgecolors="black" if row.on_front else "none", linewidths=1.2, zorder=3)
    front = table[table["on_front"]].sort_values("fps_at_p95")
    ax.plot(front["fps_at_p95"], front["recall"], color="black", linewidth=0.8, linestyle=":", zorder=2)
    ax.axvline(8, color="grey", linestyle="--", linewidth=1)
    ax.text(8.4, ax.get_ylim()[1], "8 frames/s needed (Section 7.3.1)", color="grey", fontsize=7.5, va="top")
    handles = [plt.Line2D([], [], marker=MARKERS[p], linestyle="none", color="black", markerfacecolor="white",
                          label=PRECISION_NAMES[p]) for p in MARKERS]
    handles += [plt.Line2D([], [], marker="s", linestyle="none", color=c, label=SETTING_NAMES[s])
                for s, c in SETTING_COLORS.items()]
    handles.append(plt.Line2D([], [], color="black", linestyle=":", label="Pareto front (outlined points)"))
    ax.legend(handles=handles, frameon=False, fontsize=7.5, loc="lower right")
    ax.set_xlabel("Whole-pipeline frames per second at p95, Tesla T4 (relative comparison only)")
    ax.set_ylabel("Operating recall (conf. 0.25, IoU 0.5)")
    style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


# Năm mô hình của Bảng 7.3, đúng thứ tự bảng; màu và ký hiệu cố định theo mô hình
FLOOD_MODELS = [("E1", "Base model", "#257de0", "o"), ("E2", "Fine-tuned on VisDrone", "#f47230", "s"),
                ("E2c", "Main model", "#00b894", "D"), ("E3", "Main model with P2 head", "#6a4ce2", "^"),
                ("E4tiled", "Main model with tiling", "#f2a600", "v")]
SIZE_BINS = [("all", "All"), ("<8", "< 8 px"), ("8-16", "8–16 px"), ("16-32", "16–32 px"), (">32", "> 32 px")]


def flood_recall_table(flood_dir: Path) -> pd.DataFrame:
    """Recall vận hành và khoảng tin cậy theo nhóm cỡ của từng mô hình, đọc từ eval_by_size.csv ở IoU 0,5."""
    rows = []
    for code, _, _, _ in FLOOD_MODELS:
        table = pd.read_csv(flood_dir / f"eval_{code}_iou0.5" / "eval_by_size.csv")
        if table["config"].nunique() != 1:
            raise ValueError(f"{code}: eval_by_size.csv có nhiều cấu hình, không biết chọn cấu hình nào")
        for size_bin, _ in SIZE_BINS:
            row = table[table["size_bin"] == size_bin]
            if len(row) != 1:
                raise ValueError(f"{code}: thiếu nhóm cỡ {size_bin}")
            rows.append({"model": code, "size_bin": size_bin, **row[["recall", "recall_lo", "recall_hi", "n_gt"]].iloc[0]})
    return pd.DataFrame(rows)


def plot_flood_recall(table: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.3, 3.6))
    width = 0.15
    for k, (code, name, color, marker) in enumerate(FLOOD_MODELS):
        rows = table[table["model"] == code].set_index("size_bin").loc[[b for b, _ in SIZE_BINS]]
        x = np.arange(len(SIZE_BINS)) + (k - 2) * width
        ax.errorbar(x, rows["recall"], yerr=[rows["recall"] - rows["recall_lo"], rows["recall_hi"] - rows["recall"]],
                    fmt=marker, color=color, markersize=6, markeredgecolor="black", markeredgewidth=0.6,
                    elinewidth=1.2, capsize=0, label=name, zorder=3)
    people = table[table["model"] == FLOOD_MODELS[0][0]].set_index("size_bin")["n_gt"]
    ax.set_xticks(np.arange(len(SIZE_BINS)), labels=[f"{label}\n({int(people[b])} people)" for b, label in SIZE_BINS])
    ax.set_ylim(0, 1)
    ax.set_ylabel("Operating recall (conf. 0.25, IoU 0.5)")
    ax.set_xlabel("Short side of the person")
    style(ax)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


SIM_NOTE = "Simulation"


def plot_altitude(table: pd.DataFrame, path: Path) -> None:
    """Hình 7.4: tỉ lệ bỏ sót theo độ cao, mô phỏng, 2 khung/giây, thanh sai số ±1 độ lệch chuẩn giữa các seed (Bảng 7.17)."""
    if table["pipeline.confirm"].nunique() != 1 or table["n_seeds"].nunique() != 1:
        raise ValueError("summary.csv có nhiều cách xác nhận hoặc số seed khác nhau, không biết vẽ dòng nào")
    seeds = int(table["n_seeds"].iloc[0])
    fig, ax = plt.subplots(figsize=(6.3, 3.6))
    for code, name, color, marker, line in (("E1", "Base model", "#257de0", "o", "--"),
                                            ("E2c", "Main model (fine-tuned)", "#00b894", "D", "-")):
        rows = table[table["scenario.recall_model"] == code].sort_values("scenario.alt_m")
        mean, sd = rows["missed_rate_mean"], rows["missed_rate_std"]
        # Tỉ lệ nằm trong [0, 1]: cắt thanh ±1 SD ở hai biên cho khỏi vẽ tỉ lệ âm
        err = [mean - (mean - sd).clip(lower=0), (mean + sd).clip(upper=1) - mean]
        ax.errorbar(rows["scenario.alt_m"], mean, yerr=err, color=color,
                    linestyle=line, linewidth=2, marker=marker, markersize=6, markeredgecolor="black",
                    markeredgewidth=0.6, capsize=3, label=name, zorder=3)
    ax.set_xticks(sorted(table["scenario.alt_m"].unique()))
    ax.set_ylim(-0.03, 1.08)
    ax.set_xlabel("Flight altitude (m)")
    ax.set_ylabel("Miss rate (people never alerted)")
    ax.text(0.01, 0.99, f"{SIM_NOTE}: 2 frames/s, {seeds} seeds; bars ±1 SD, cut at 0 and 1", transform=ax.transAxes,
            va="top", fontsize=7.5, color="#555")
    style(ax)
    ax.legend(frameon=False, fontsize=8, loc="center right")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


# Hình 7.5: bốn lần chạy trên chuỗi v21 của Bảng 7.19 và đoạn 10 khung/giây ngay dưới bảng
CONFIRM_RUNS = [("geo", "Ground grouping", "2 frames/s"), ("bytetrack_t01", "ByteTrack", "2 frames/s"),
                ("geo_10fps", "Ground grouping", "10 frames/s"), ("bytetrack_t01_10fps", "ByteTrack", "10 frames/s")]


def confirm_table(root: Path) -> pd.DataFrame:
    """Số người được báo, cảnh báo trùng và nhầm của từng lần chạy, đọc nguyên từ track_eval.json."""
    import json

    rows = []
    for run, method, rate in CONFIRM_RUNS:
        j = json.loads((root / run / "track_eval.json").read_text(encoding="utf-8"))
        if j["people_alerted"] + j["duplicate_alerts"] + j["false_alerts"] != j["alerts"]:
            raise ValueError(f"{run}: người được báo + trùng + nhầm khác tổng số cảnh báo")
        rows.append({"run": run, "method": method, "rate": rate, **{k: j[k] for k in (
            "people_eligible", "people_alerted", "alerts", "false_alerts", "duplicate_alerts")}})
    return pd.DataFrame(rows)


def plot_confirmation(table: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.3, 3.3))
    labels = [f"{r.method}\n{r.rate}" for r in table.itertuples()]
    y = np.arange(len(table))[::-1].astype(float)
    y[2:] -= 0.5  # tách hai nhóm nhịp khung
    left = np.zeros(len(table))
    for col, name, color, hatch in (("people_alerted", "first alert of a person", "#00b894", ""),
                                    ("duplicate_alerts", "duplicate alert", "#f2a600", "//"),
                                    ("false_alerts", "false alert", "#d4572a", "xx")):
        ax.barh(y, table[col], left=left, height=0.62, color=color, hatch=hatch, edgecolor="black", linewidth=0.6,
                label=name, zorder=3)
        left += table[col].to_numpy()
    for yy, r in zip(y, table.itertuples()):
        ax.text(r.alerts + 1, yy, f"{r.alerts} alerts; {r.people_alerted} of {r.people_eligible} people",
                va="center", fontsize=8)
    ax.set_yticks(y, labels=labels, fontsize=8.5)
    ax.set_xlim(0, table["alerts"].max() * 1.55)
    ax.set_xlabel("Alerts on sequence v21 (main model, N = 3)")
    style(ax)
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def outage_label(value: object) -> str:
    """"[[20, 35]]" → "outage 20–35 s"; trống → "no outage"."""
    if not isinstance(value, str) or not value.strip():
        return "no outage"
    start, end = (int(v) for v in re.findall(r"\d+", value)[:2])
    return f"outage {start}–{end} s"


def plot_latency(table: pd.DataFrame, path: Path) -> None:
    """Hình 7.7: độ trễ lớn nhất tới trạm, có và không thăm dò đường truyền (Bảng 7.22, đủ ba mức mất gói)."""
    if table["n_seeds"].nunique() != 1:
        raise ValueError("summary.csv có số seed khác nhau giữa các dòng")
    seeds = int(table["n_seeds"].iloc[0])
    table = table.assign(outage=table["pipeline.net_outage"].map(outage_label),
                         probe=table["pipeline.link_probe_s"].notna())
    order = [(loss, out) for loss in sorted(table["pipeline.net_loss"].unique())
             for out in ("no outage", "outage 20–35 s", "outage 15–45 s")]
    fig, ax = plt.subplots(figsize=(6.3, 3.7))
    x = np.arange(len(order), dtype=float)
    x += np.repeat(np.arange(len(order) // 3), 3) * 0.6  # khoảng trống giữa các mức mất gói
    width = 0.38
    for k, (probe, name, color, hatch) in enumerate(((False, "without probing", "#888888", "//"),
                                                     (True, "with probing every 2 s", "#1f6fb2", ""))):
        rows = [table[(table["pipeline.net_loss"] == loss) & (table["outage"] == out) & (table["probe"] == probe)]
                for loss, out in order]
        if any(len(r) != 1 for r in rows):
            raise ValueError("summary.csv thiếu hoặc thừa dòng cho một tổ hợp mất gói, mất sóng, thăm dò")
        mean = [float(r["delivery_delay_s_max_mean"].iloc[0]) for r in rows]
        sd = [float(r["delivery_delay_s_max_std"].iloc[0]) for r in rows]
        low = [min(m, d) for m, d in zip(mean, sd)]  # độ trễ không âm: cắt thanh ±1 SD ở 0
        ax.bar(x + (k - 0.5) * width, mean, width, yerr=[low, sd], capsize=2, color=color, hatch=hatch, edgecolor="black",
               linewidth=0.6, error_kw={"elinewidth": 0.8}, label=name, zorder=3)
    ax.set_xticks(x, labels=[out.replace("outage ", "").replace("no outage", "none") for _, out in order], fontsize=7.5)
    for g, loss in enumerate(sorted(table["pipeline.net_loss"].unique())):
        ax.text(x[3 * g + 1], -0.13, f"packet loss {loss:g}", transform=ax.get_xaxis_transform(), ha="center",
                fontsize=8.5, fontweight="bold")
    ax.set_ylabel("Maximum alert latency (s)")
    ax.text(0.01, 0.99, f"{SIM_NOTE}: 60 s flight, {seeds} seeds; bars ±1 SD, cut at 0. Ticks: link outage",
            transform=ax.transAxes, va="top", fontsize=7.5, color="#555")
    ax.set_ylim(0, max(table["delivery_delay_s_max_mean"] + table["delivery_delay_s_max_std"]) * 1.12)
    style(ax)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0.0, 0.93))
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


KIND_STYLE = {"dung": ("first alert of a person", "#00a383"), "lap": ("duplicate of an earlier alert", "#e09a00"),
              "nham": ("false alert", "#d4572a")}


def plot_alert_gallery(run: Path, video: Path, path: Path, n: int = 12) -> None:
    """Hình 7.6: n cảnh báo đầu tiên theo thời gian trên video thật (SeaDronesSee-MOT v21, Apache 2.0), không chọn tay.

    Ảnh cắt và cách phân loại (đúng, lặp, nhầm) dùng lại showcase.build: cùng luật với eval/track_confirm_eval.score,
    nên tổng trên mọi cảnh báo khớp Bảng 7.19 (kiểm ở dưới, lệch thì dừng).
    """
    import json

    import cv2

    # Chạy dạng `python tools/thesis_figures.py` thì tools/ đứng đầu sys.path; gói showcase nằm ở gốc dự án.
    root = str(Path(__file__).resolve().parents[1])
    if root not in sys.path:
        sys.path.insert(0, root)
    from eval.track_confirm_eval import read_jsonl
    from showcase.build import classify_tracks, square_crop

    truth = {int(k): v for k, v in json.loads((video / "truth.json").read_text(encoding="utf-8")).items()}
    eval_json = json.loads((run / "track_eval.json").read_text(encoding="utf-8"))
    conf = sorted(read_jsonl(run / "confirmations.jsonl"), key=lambda c: c["t"])
    kinds = classify_tracks(conf, truth)
    counts = {k: sum(1 for x, _ in kinds if x == k) for k in KIND_STYLE}
    if (counts["dung"], counts["lap"], counts["nham"]) != (eval_json["people_alerted"], eval_json["duplicate_alerts"],
                                                           eval_json["false_alerts"]):
        raise ValueError(f"Phân loại {counts} khác track_eval.json")
    frames = sorted((video / "frames").glob("*.jpg"))
    first: dict[int, int] = {}
    fig, axes = plt.subplots(2, n // 2, figsize=(6.3, 3.05))
    for i, (ax, c, (kind, person)) in enumerate(zip(axes.flat, conf, kinds), start=1):
        img = cv2.imread(str(frames[c["frame_id"]]))
        x1, y1, x2, y2 = (int(v) for v in c["box_px"])
        cv2.rectangle(img, (x1 - 6, y1 - 6), (x2 + 6, y2 + 6), (71, 194, 255), 2)
        crop = cv2.cvtColor(square_crop(img, [x1, y1, x2, y2]), cv2.COLOR_BGR2RGB)
        name, color = KIND_STYLE[kind]
        ax.imshow(crop)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(color)
            spine.set_linewidth(3)
        if person is not None and kind == "dung":
            first[person] = i
        label = {"dung": "first", "lap": f"dup. of {first.get(person, '?')}", "nham": "false"}[kind]
        ax.set_title(f"{i} · {c['t']:.1f} s", fontsize=7, pad=2)
        ax.set_xlabel(label, fontsize=7, color=color, fontweight="bold", labelpad=2)
    handles = [plt.Line2D([], [], color=color, linewidth=4, label=name) for name, color in KIND_STYLE.values()]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.07, 1, 1), w_pad=0.4, h_pad=1.4)
    fig.savefig(path, dpi=250)
    plt.close(fig)


def main() -> int:
    args = parse_args_with_config(build_parser())
    args.output.mkdir(parents=True, exist_ok=True)
    if args.diagrams:
        for png in render_diagrams(args.output / "src", args.output, find_chrome(args.chrome)):
            print(f"Đã dựng {png}")
        return 0
    pixels = pd.read_csv(args.recall_by_pixels)
    plot_recall_by_pixels(pixels, args.output / "fig7_1_recall_by_pixels.png")
    pareto = pd.read_csv(args.pareto)
    pareto = pareto[pareto["dataset"] == args.pareto_dataset]
    if pareto.empty:
        raise SystemExit(f"Không có dòng nào của tập {args.pareto_dataset} trong {args.pareto}")
    plot_pareto(pareto, args.output / "fig7_3_pareto.png")
    plot_flood_recall(flood_recall_table(args.flood), args.output / "fig7_2_flood_recall.png")
    plot_altitude(pd.read_csv(args.altitude), args.output / "fig7_4_altitude.png")
    plot_confirmation(confirm_table(args.confirm_runs), args.output / "fig7_5_confirmation.png")
    plot_alert_gallery(args.confirm_runs / "geo", args.gallery_video, args.output / "fig7_6_alerts.png")
    plot_latency(pd.read_csv(args.network), args.output / "fig7_7_latency.png")
    plot_network_px(pd.read_csv(args.flood_by_px), pixels, args.output / "fig7_8_network_px.png")
    print(f"Đã vẽ hình vào {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
