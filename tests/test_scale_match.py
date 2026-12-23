"""Test cho tools/scale_match.py: đổi nhãn theo ô lưới, bỏ nhãn quá nhỏ, ghép ảnh, chọn ảnh theo seed."""

from __future__ import annotations

import numpy as np
import pytest

from tools.scale_match import cell_labels, compose, plan


def test_nhan_doi_theo_o_luoi() -> None:
    lab = np.array([[0, 0.5, 0.5, 0.2, 0.4]])
    out = cell_labels(lab, 2, 1, 0, (1920, 1080), 1280, 0.0)  # hàng 1, cột 0 của lưới 2 × 2
    assert out[0] == pytest.approx([0, 0.25, 0.75, 0.1, 0.2])


def test_bo_nhan_qua_nho_vao_mang() -> None:
    # w = 0,003 khung gốc → 0,001 trên khung ghép 3 × 3 → 1,92 px trên khung 1920 → 1,28 px vào mạng 1280
    lab = np.array([[0, 0.5, 0.5, 0.003, 0.01], [0, 0.5, 0.5, 0.03, 0.05]])
    out = cell_labels(lab, 3, 0, 0, (1920, 1080), 1280, 2.0)
    assert len(out) == 1 and out[0, 3] == pytest.approx(0.01)


def test_ghep_dat_anh_dung_o() -> None:
    ims = [np.full((90, 160, 3), v, dtype=np.uint8) for v in (10, 20, 30, 40)]
    out = compose(ims, 2, (320, 180))
    assert out.shape == (180, 320, 3)
    assert out[0, 0, 0] == 10 and out[0, 319, 0] == 20 and out[179, 0, 0] == 30 and out[179, 319, 0] == 40


def test_chon_anh_theo_seed_khong_trung_trong_mot_khung() -> None:
    names = [f"{i}.jpg" for i in range(20)]
    p = plan(names, 3, 2, seed=0)
    assert p == plan(list(reversed(names)), 3, 2, seed=0)
    assert [k for k, _ in p] == [2, 2, 2, 3, 3]
    assert all(len(set(s)) == k * k for k, s in p)
