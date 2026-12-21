"""Kiểm thử tools/int8_conf.py: đổi ngưỡng bằng nhân conf, chọn ngưỡng, chia hai nửa video. Không cần mô hình hay dữ liệu."""

from __future__ import annotations

import numpy as np
import pandas as pd

from eval.metrics import merge_matches, operating_point
from tools.int8_conf import curve, halves, rescale, select_threshold

# Hai ảnh: 3 nhãn; dự đoán conf 0,30 (đúng), 0,20 (đúng), 0,12 (sai), 0,08 (đúng).
PARTS = [
    (np.array([0.30, 0.12]), np.array([True, False]), 2),
    (np.array([0.20, 0.08]), np.array([True, True]), 1),
]


def test_nhan_conf_bang_doc_o_nguong_moi() -> None:
    for t in (0.05, 0.1, 0.15, 0.2, 0.25):
        moved = operating_point(merge_matches(rescale(PARTS, t, 0.25)), 0.25)
        direct = operating_point(merge_matches(PARTS), t)
        assert np.allclose(moved, direct, equal_nan=True)


def test_nguong_chung_thi_nhu_cu() -> None:
    same = rescale(PARTS, 0.25, 0.25)
    for (c0, tp0, n0), (c1, tp1, n1) in zip(PARTS, same):
        assert np.array_equal(c0, c1) and np.array_equal(tp0, tp1) and n0 == n1


def test_curve_va_chon_theo_precision() -> None:
    table = curve(PARTS, [0.05, 0.1, 0.15, 0.25])
    # 0,25: 1/1 giữ, recall 1/3; 0,15: 2/2, recall 2/3; 0,1: 2/3; 0,05: 3/4, recall 1.
    assert table["n_pred"].tolist() == [4, 3, 2, 1]
    assert np.allclose(table["recall"], [1.0, 2 / 3, 2 / 3, 1 / 3])
    assert select_threshold(table, 1 / 3, 1.0, "precision", 0.25) == 0.15
    assert select_threshold(table, 1 / 3, 0.7, "precision", 0.25) == 0.05


def test_chon_theo_recall_va_khong_dat_thi_giu_nguong_chung() -> None:
    table = curve(PARTS, [0.05, 0.1, 0.15, 0.25])
    assert select_threshold(table, 2 / 3, 0.0, "recall", 0.25) == 0.15
    assert select_threshold(table, 1.0, 0.0, "recall", 0.25) == 0.05
    empty = pd.DataFrame({"threshold": [0.2], "recall": [0.1], "precision": [0.1]})
    assert select_threshold(empty, 0.5, 0.5, "precision", 0.25) == 0.25
    assert select_threshold(empty, 0.5, 0.5, "recall", 0.25) == 0.25


def test_hai_nua_theo_video_khong_chung_video() -> None:
    clusters = np.array(["a", "a", "b", "c", "c", "d"])
    h0, h1 = halves(clusters)
    assert set(clusters[h0]).isdisjoint(clusters[h1])
    assert sorted(h0.tolist() + h1.tolist()) == list(range(6))
    assert set(clusters[h0]) == {"a", "c"}
