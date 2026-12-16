"""Quy tắc cắt vùng của tools/thesis_qualitative.py (không cần ảnh, mô hình hay data/)."""

from __future__ import annotations

import numpy as np

from tools.thesis_qualitative import crop_region


def test_khong_co_box_lay_ca_anh() -> None:
    assert crop_region(np.zeros((0, 4)), 3840, 2160, 0.15, 480, 16 / 9) == (0, 0, 3840, 2160)


def test_vung_bao_moi_box_dung_ti_le_va_nam_trong_anh() -> None:
    boxes = np.array([[1000.0, 900.0, 1020.0, 930.0], [1600.0, 1000.0, 1630.0, 1020.0]])
    x0, y0, x1, y1 = crop_region(boxes, 3840, 2160, 0.15, 480, 16 / 9)
    assert x0 <= 1000 and y0 <= 900 and x1 >= 1630 and y1 >= 1020
    assert 0 <= x0 and 0 <= y0 and x1 <= 3840 and y1 <= 2160
    assert abs((x1 - x0) / (y1 - y0) - 16 / 9) < 0.01


def test_box_sat_mep_bi_day_vao_trong_anh() -> None:
    boxes = np.array([[3830.0, 2150.0, 3840.0, 2160.0]])
    x0, y0, x1, y1 = crop_region(boxes, 3840, 2160, 0.15, 480, 16 / 9)
    assert x1 == 3840 and y1 == 2160 and y1 - y0 == 480


def test_vung_lon_hon_anh_thi_lay_tron_chieu_do() -> None:
    boxes = np.array([[0.0, 0.0, 10.0, 10.0], [1900.0, 1000.0, 1910.0, 1070.0]])
    assert crop_region(boxes, 1920, 1080, 0.15, 480, 16 / 9) == (0, 0, 1920, 1080)
