"""Kiểm thử tools/enhance_images.py trên ảnh tổng hợp. Không cần mô hình hay dữ liệu."""

from __future__ import annotations

import numpy as np
import pytest

from tools.enhance_images import enhance, gamma_lut

RNG = np.random.default_rng(0)
# Ảnh tối, tương phản thấp: giá trị 40–60.
DARK = RNG.integers(40, 61, size=(64, 96, 3), dtype=np.uint8)


def test_none_thi_nhu_cu() -> None:
    out = enhance(DARK, "none")
    assert out is DARK


def test_gamma_nho_hon_1_lam_sang_vung_toi() -> None:
    lut = gamma_lut(0.6)
    assert lut[0] == 0 and lut[255] == 255
    assert np.all(np.diff(lut.astype(int)) >= 0)
    out = enhance(DARK, "gamma", gamma=0.6)
    assert out.mean() > DARK.mean() + 20
    assert np.array_equal(enhance(DARK, "gamma", gamma=1.0), DARK)


def test_clahe_tang_tuong_phan_giu_kich_thuoc() -> None:
    out = enhance(DARK, "clahe", clip=3.0, grid=8)
    assert out.shape == DARK.shape and out.dtype == np.uint8
    assert out.std() > DARK.std()


def test_clahe_manh_hon_khi_clip_lon_hon() -> None:
    weak = enhance(DARK, "clahe", clip=1.0, grid=8)
    strong = enhance(DARK, "clahe", clip=3.0, grid=8)
    assert strong.std() >= weak.std()


def test_cach_la_bi_tu_choi() -> None:
    with pytest.raises(ValueError):
        enhance(DARK, "sharpen")
