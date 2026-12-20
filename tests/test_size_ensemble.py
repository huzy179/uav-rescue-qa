"""Kiểm thử tools/size_ensemble.py: px vào mạng, bỏ box trùng giữa hai mô hình, hai đầu của ngưỡng."""

from __future__ import annotations

import numpy as np
import pandas as pd

from tools.size_ensemble import cross_suppress, ensemble, px_in

SIZES = {"a.jpg": (3840, 2160)}  # cạnh dài 3840, imgsz 1280: hệ số 1/3


def _boxes(rows: list[tuple[float, float, float, float, float]]) -> pd.DataFrame:
    return pd.DataFrame([{"image": "a.jpg", "method": "full", "imgsz": 1280, "conf": c,
                          "width_px": x2 - x1, "height_px": y2 - y1, "x1": x1, "y1": y1, "x2": x2, "y2": y2}
                         for x1, y1, x2, y2, c in rows])


def test_px_in() -> None:
    b = _boxes([(0, 0, 60, 90, 0.9)])  # cạnh ngắn 60 px trên khung 4K → 20 px vào mạng
    assert np.allclose(px_in(b, SIZES, 1280), [20.0])


def test_cross_suppress_chi_bo_giua_hai_nguon() -> None:
    boxes = np.array([[0, 0, 10, 10], [1, 1, 11, 11], [0, 0, 10, 10]], dtype=float)
    confs = np.array([0.9, 0.8, 0.7])
    # Box 0 và 1 cùng nguồn 0: không loại nhau; box 2 (nguồn 1) trùng box 0 conf cao hơn: bị bỏ.
    keep = cross_suppress(boxes, confs, np.array([0, 0, 1]), 0.5)
    assert keep.tolist() == [True, True, False]
    # Cùng một nguồn: giữ hết.
    assert cross_suppress(boxes, confs, np.array([0, 0, 0]), 0.5).all()


def test_box_bi_bo_khong_loai_tiep() -> None:
    # Nguồn 1 (conf 0,9) loại box nguồn 0 (0,8); box nguồn 0 đó đã bị bỏ nên không loại được box nguồn 1 (0,7).
    boxes = np.array([[0, 0, 10, 10], [0, 0, 10, 10], [0, 0, 10, 10]], dtype=float)
    keep = cross_suppress(boxes, np.array([0.9, 0.8, 0.7]), np.array([1, 0, 1]), 0.5)
    assert keep.tolist() == [True, False, True]


def test_ensemble_theo_nguong() -> None:
    small = _boxes([(0, 0, 30, 30, 0.6), (100, 100, 400, 400, 0.5)])   # 10 px và 100 px vào mạng
    large = _boxes([(0, 0, 30, 30, 0.4), (100, 100, 400, 400, 0.95)])
    out = ensemble(small, large, SIZES, 1280, 45.0, 0.5)
    # Người nhỏ lấy từ mô hình nhỏ, người to từ mô hình to.
    assert sorted(out["conf"].tolist()) == [0.6, 0.95]


def test_hai_dau_cua_nguong_trung_mot_mo_hinh() -> None:
    small = _boxes([(0, 0, 30, 30, 0.6), (5, 5, 35, 35, 0.3)])
    large = _boxes([(0, 0, 30, 30, 0.4), (200, 200, 260, 290, 0.7)])
    assert sorted(ensemble(small, large, SIZES, 1280, 0.0, 0.5)["conf"]) == sorted(large["conf"])
    assert sorted(ensemble(small, large, SIZES, 1280, 1e9, 0.5)["conf"]) == sorted(small["conf"])
