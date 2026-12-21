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


def test_do_sang_trong_box_va_cat_mep() -> None:
    from tools.recall_by_brightness import box_brightness

    img = np.zeros((20, 20, 3), dtype=np.uint8)
    img[:, 10:] = 255
    lum = box_brightness(img, np.array([[0, 0, 10, 10], [10, 0, 20, 10], [25, 25, 30, 30]], dtype=float))
    assert lum[0] == 0 and lum[1] == 255 and np.isnan(lum[2])


def test_khop_tham_lam_moi_nhan_mot_box_va_bo_conf_thap() -> None:
    from tools.recall_by_brightness import bin_counts, matched_gt

    gt = np.array([[0, 0, 10, 10], [50, 50, 60, 60]], dtype=float)
    preds = np.array([[0, 0, 10, 10], [1, 1, 10, 10], [50, 50, 60, 60]], dtype=float)
    hit = matched_gt(preds, np.array([0.9, 0.8, 0.1]), gt, 0.25, 0.5)
    assert hit.tolist() == [True, False]
    tp, n = bin_counts([hit], [np.array([0, 2])], 3)
    assert tp.tolist() == [[1, 0, 0]] and n.tolist() == [[1, 0, 1]]
