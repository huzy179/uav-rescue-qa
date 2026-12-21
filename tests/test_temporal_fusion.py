"""Kiểm thử tools/temporal_fusion.py và tools/sds_mot_subsample.py. Không cần mô hình hay dữ liệu."""

from __future__ import annotations

import numpy as np

from tools.sds_mot_subsample import pick_frames
from tools.temporal_fusion import fuse_clip, fuse_window

A = np.array([[100.0, 100.0, 110.0, 120.0]])  # một người 10 × 20 px


def _f(boxes: list[list[float]], confs: list[float]):
    return np.array(boxes, dtype=float).reshape(-1, 4), np.array(confs, dtype=float)


def test_mot_khung_thi_nhu_cu() -> None:
    frame = _f([[0, 0, 10, 10], [50, 50, 60, 60]], [0.9, 0.3])
    boxes, confs = fuse_window([frame], alpha=1.0)
    assert np.allclose(boxes, frame[0]) and np.allclose(confs, frame[1])
    out = fuse_clip([frame, frame], k=0, alpha=1.0)
    assert all(np.allclose(c, frame[1]) for _, c in out)


def test_on_dinh_giu_diem_loe_bi_ha() -> None:
    steady = [_f(A + 2 * j, [0.6]) for j in range(3)]
    boxes, confs = fuse_window(steady, alpha=1.0)
    assert len(confs) == 1 and np.isclose(confs[0], 0.6)
    assert np.allclose(boxes[0], A + 4)  # box của khung mới nhất
    flash = [_f([], []), _f([], []), _f(A, [0.6])]
    _, confs = fuse_window(flash, alpha=1.0)
    assert np.isclose(confs[0], 0.2)


def test_dien_nguoi_bi_sot_o_khung_hien_tai() -> None:
    window = [_f(A, [0.5]), _f(A + 1, [0.7]), _f([], [])]
    boxes, confs = fuse_window(window, alpha=1.0)
    assert len(confs) == 1 and np.isclose(confs[0], 0.4)
    assert np.allclose(boxes[0], A + 1)


def test_xa_qua_alpha_thi_khong_ghep_moi_khung_mot_box() -> None:
    far = A + np.array([30.0, 0, 30, 0])
    boxes, confs = fuse_window([_f(far, [0.5]), _f(A, [0.6])], alpha=1.0)
    assert len(confs) == 2
    two = _f(np.vstack([A, A + 1]), [0.6, 0.5])
    _, confs = fuse_window([two, _f(A, [0.4])], alpha=1.0)
    assert sorted(np.round(confs, 3).tolist()) == [0.25, 0.5]


def test_lay_mau_thua_theo_so_khung() -> None:
    names = ["000010.jpg", "000002.jpg", "000000.jpg", "000001.jpg", "000003.jpg"]
    assert pick_frames(names, 3) == ["000000.jpg", "000003.jpg"]


def test_dem_nguoi_bi_sot_co_thay_o_khung_truoc() -> None:
    from tools.miss_persistence import persistence

    hits = [{1: True, 2: False}, {1: False, 2: False}, {1: False}]
    # có mặt 5 lần; sót 4 lần; nhìn lại 1 khung: chỉ lần sót của 1 ở khung 1 được thấy trước đó.
    assert persistence(hits, 1) == (5, 4, 1)
    assert persistence(hits, 2) == (5, 4, 2)
