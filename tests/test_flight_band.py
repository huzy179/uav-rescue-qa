"""Kiểm thử tools/flight_band.py: dải px nhận tốt, độ cao theo px, cận dải bay. Không cần dữ liệu."""

from __future__ import annotations

import math

import pandas as pd

from tools.flight_band import altitude_for_px, band, good_range


def _table() -> pd.DataFrame:
    rows = [("tiled", "E2c", "4-6", 4.0, "kem"), ("tiled", "E2c", "6-8", 6.0, "tot"),
            ("tiled", "E2c", "32-45", 32.0, "tot"), ("tiled", "E2c", "45-64", 45.0, "kem"),
            ("tiled", "E1", "181-256", 181.0, "tot"), ("tiled", "E1", ">=362", 362.0, "tot")]
    return pd.DataFrame(rows, columns=["mode", "model", "px_bin", "px_lo", "level"])


def test_good_range() -> None:
    assert good_range(_table(), "tiled", "E2c") == (6.0, 45.0)
    lo, hi = good_range(_table(), "tiled", "E1")
    assert lo == 181.0 and math.isinf(hi)
    lo, hi = good_range(_table(), "full", "E2c")
    assert math.isnan(lo) and math.isnan(hi)


def test_altitude_for_px() -> None:
    # Người 0,5 m, f 1000 px, cắt ô (r = 1): 10 px ở 50 m.
    assert altitude_for_px(0.5, 1000.0, 1.0, 10.0) == 50.0
    assert math.isclose(altitude_for_px(0.5, 1000.0, 1 / 3, 10.0), 50.0 / 3)
    assert math.isinf(altitude_for_px(0.5, 1000.0, 1.0, 0.0))


def test_band() -> None:
    # Vật cản 14 m + 10 m an toàn = 24 m; người quá to dưới 28 m; đủ to tới 211 m; trần 120 m.
    assert band(14.0, 10.0, 28.2, 211.2, 120.0) == (28.2, 120.0, True)
    assert band(66.0, 10.0, 9.4, 52.8, 120.0) == (76.0, 52.8, False)
