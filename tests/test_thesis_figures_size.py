"""Kiểm tra tools/thesis_figures_size.py và tools/thesis_figures_hires.py trên dữ liệu tự tạo (không cần runs/)."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import pytest
from PIL import Image

from tools.thesis_figures_hires import with_min_dpi
from tools.thesis_figures_size import (band_rows, bin_centre, bin_edges, obstacle_labels, obstacle_lines, plot_flight_band,
                                       plot_size_ensemble, plot_size_levels, selection_points)


def test_canh_nhom() -> None:
    assert bin_edges("4-6") == (4.0, 6.0)
    lo, hi = bin_edges(">=362")
    assert lo == 362.0 and math.isclose(hi, 362 * math.sqrt(2))
    assert bin_edges("≥362")[0] == 362.0
    # Cận dưới 0 lấy 2 như tools/thesis_figures.py
    assert math.isclose(bin_centre("0-4"), math.sqrt(2 * 4))


def test_diem_chon_nguong_dat_vo_cung_cuoi() -> None:
    selection = pd.DataFrame({"threshold": [45.0, 0.0, 100000.0, 8.0], "AP_all": [0.55, 0.53, 0.47, 0.52]})
    positions, values, labels, inf_pos = selection_points(selection)
    assert labels == ["0", "8", "45", "∞"]
    assert values == [0.53, 0.52, 0.55, 0.47]
    assert positions[-1] == inf_pos == 3.0


def _band_table() -> pd.DataFrame:
    rows = []
    for mode, low, high in [("full1280", 9.4, 52.8), ("tiles_scaled", None, 211.2)]:
        for obstacle, height, band_lo in [("không vật cản", 0.0, low or 0.0), ("cột", 14.0, 24.0), ("tháp", 66.0, 76.0)]:
            rows.append({"camera": "4K", "run_mode": mode, "model": "E2c", "person_m": 0.5,
                         "h_not_too_big_m": low, "h_big_enough_m": high, "obstacle": obstacle,
                         "obstacle_m": height, "band_lo_m": band_lo})
    rows.append({**rows[0], "model": "E1"})
    return pd.DataFrame(rows)


def test_dai_bay_mot_dong_moi_cach_chay() -> None:
    table = band_rows(_band_table())
    assert list(table["run_mode"]) == ["full1280", "tiles_scaled"]
    full = table.iloc[0]
    assert full["h_low"] == 9.4 and full["h_high"] == 52.8
    # Thu nhỏ theo độ cao không có cận "người quá to": cận dưới 0
    assert table.iloc[1]["h_low"] == 0.0
    assert obstacle_lines(table) == [(14.0, 24.0), (66.0, 76.0)]


def test_nhan_vat_can_theo_ten() -> None:
    table = _band_table().replace({"cột": "Nhà dân nhiều tầng"})
    assert obstacle_labels(table) == {14.0: "houses", 66.0: "obstacle"}


def test_cac_hinh_ghi_duoc(tmp_path: Path) -> None:
    levels = pd.DataFrame([
        {"mode": "tiled", "model": model, "px_bin": b, "recall": r, "ci_lo": 0.0, "ci_hi": min(r + 0.1, 1.0), "level": lv}
        for model in ("E1", "E2c")
        for b, r, lv in [("0-4", 0.0, "khong"), ("4-6", 0.3, "kem"), ("6-8", 0.6, "tot"), (">=362", 0.0, "khong")]
    ])
    plot_size_levels(levels, 45.0, tmp_path / "a.png")
    plot_size_ensemble(pd.DataFrame({"threshold": [0.0, 45.0, 100000.0], "AP_all": [0.53, 0.55, 0.47]}), 45.0,
                       tmp_path / "b.png")
    plot_flight_band(_band_table(), 120.0, tmp_path / "c.png")
    for name in ("a.png", "b.png", "c.png"):
        with Image.open(tmp_path / name) as image:
            assert image.size[0] >= 1800  # 300 dpi trên hình rộng 6,6 inch


@pytest.mark.parametrize(("given", "expected"), [(200, 300), (None, 300), (400, 400)])
def test_nang_dpi_toi_thieu(given: float | None, expected: float) -> None:
    seen: dict[str, Any] = {}

    def fake_savefig(self: Any, *args: Any, **kwargs: Any) -> None:
        seen.update(kwargs)

    wrapped = with_min_dpi(fake_savefig, 300)
    fig = plt.figure()
    kwargs = {} if given is None else {"dpi": given}
    wrapped(fig, "x.png", **kwargs)
    plt.close(fig)
    assert seen["dpi"] == expected
