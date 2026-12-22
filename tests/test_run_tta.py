"""Kiểm thử tools/run_tta.py: lật box, gộp bằng NMS. Không cần mô hình hay dữ liệu."""

from __future__ import annotations

import numpy as np

from tools.run_tta import PASSES, merge, unflip


def test_lat_hai_lan_thi_nhu_cu() -> None:
    boxes = np.array([[10.0, 5.0, 30.0, 25.0], [0.0, 0.0, 100.0, 50.0]])
    flipped = unflip(boxes, 100)
    assert np.allclose(flipped[0], [70, 5, 90, 25]) and np.allclose(flipped[1], [0, 0, 100, 50])
    assert np.allclose(unflip(flipped, 100), boxes)


def test_mot_lan_du_doan_thi_nhu_cu() -> None:
    boxes = np.array([[0.0, 0, 10, 10], [50, 50, 60, 60]])
    confs = np.array([0.3, 0.9])
    b, c = merge([boxes], [confs], 0.7, 1000)
    assert c.tolist() == [0.9, 0.3] and np.allclose(b[0], boxes[1])
    assert PASSES["none"] == [(False, False)]


def test_gop_bo_trung_giu_box_khac() -> None:
    a = np.array([[0.0, 0, 10, 10]])
    b_same = np.array([[0.5, 0, 10.5, 10]])
    b_other = np.array([[50.0, 50, 60, 60]])
    boxes, confs = merge([a, np.vstack([b_same, b_other])], [np.array([0.8]), np.array([0.6, 0.4])], 0.7, 1000)
    assert confs.tolist() == [0.8, 0.4]
    boxes, confs = merge([a, b_other], [np.array([0.8]), np.array([0.4])], 0.7, 1)
    assert confs.tolist() == [0.8]


def test_matched_precision_dung_lai_quy_tac_chon_nguong() -> None:
    from tools.matched_precision import GRID, select_threshold

    import pandas as pd

    assert GRID[0] == 0.1 and GRID[-1] == 0.6
    table = pd.DataFrame({"threshold": [0.2, 0.3, 0.4], "recall": [0.8, 0.7, 0.6], "precision": [0.6, 0.7, 0.8]})
    assert select_threshold(table, 0.0, 0.7, "precision", 0.25) == 0.3
