"""Chọn mô hình theo độ cao (tools/size_select_altitude.py): cỡ người dự kiến vào mạng, chọn theo ngưỡng, nhãn YOLO."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.size_select_altitude import choose, expected_px_input, select_boxes, yolo_line  # noqa: E402


def test_co_nguoi_vao_mang_ti_le_nghich_do_cao_va_theo_imgsz() -> None:
    p10 = expected_px_input(10.0, 3840, 2160, 1280, 82.0, 0.5)
    assert expected_px_input(20.0, 3840, 2160, 1280, 82.0, 0.5) == pytest.approx(p10 / 2)
    assert expected_px_input(10.0, 3840, 2160, 3840, 82.0, 0.5) == pytest.approx(p10 * 3)
    # tính tay: góc ngang từ góc chéo 82°, f = (W/2)/tan(hfov/2) = (W/2)·hypot(W,H)/(W·tan 41°)
    f = 1920 * math.hypot(3840, 2160) / (3840 * math.tan(math.radians(41)))
    assert p10 == pytest.approx(0.5 * f / 10 * 1280 / 3840)


def test_chon_mo_hinh_theo_nguong_va_lay_box_dung_mo_hinh() -> None:
    meta = pd.DataFrame({"image": ["thap.jpg", "cao.jpg"], "alt_agl_m": [5.0, 100.0], "width": [3840] * 2, "height": [2160] * 2})
    pick = choose(meta, 45.0, 1280, 82.0, 0.5)
    assert pick.to_dict() == {"thap.jpg": "large", "cao.jpg": "small"}
    small = pd.DataFrame({"image": ["thap.jpg", "cao.jpg"], "conf": [0.9, 0.8]})
    large = pd.DataFrame({"image": ["thap.jpg", "cao.jpg"], "conf": [0.7, 0.6]})
    out = select_boxes(small, large, pick).sort_values("image")
    assert out["conf"].tolist() == [0.8, 0.7]


def test_dong_nhan_yolo() -> None:
    assert yolo_line([100, 50, 300, 150], 1000, 500) == "0 0.200000 0.200000 0.200000 0.200000"
