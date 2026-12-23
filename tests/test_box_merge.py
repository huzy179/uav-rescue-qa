"""Test cho tools/box_merge.py: NMS, weighted NMS, WBF trên ví dụ tính tay."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from tools.box_merge import merge_image, merge_nms, merge_runs, merge_wbf


def test_nms_giu_box_conf_cao_va_box_khong_chong() -> None:
    boxes = np.array([[0, 0, 10, 10], [1, 0, 11, 10], [50, 50, 60, 60]], dtype=float)
    confs = np.array([0.6, 0.9, 0.3])
    b, c = merge_nms(boxes, confs, 0.5)
    assert c.tolist() == [0.9, 0.3]
    assert b[0].tolist() == [1, 0, 11, 10]


def test_wnms_lay_trung_binh_theo_conf() -> None:
    boxes = np.array([[0, 0, 10, 10], [2, 0, 12, 10]], dtype=float)
    confs = np.array([0.75, 0.25])
    b, c = merge_nms(boxes, confs, 0.5, weighted=True)
    assert c.tolist() == [0.75]
    assert b[0] == pytest.approx([0.5, 0, 10.5, 10])  # 0,75·0 + 0,25·2 = 0,5


def test_wbf_hai_nguon_cung_thay_va_mot_nguon_bi_ha_conf() -> None:
    boxes = np.array([[0, 0, 10, 10], [2, 0, 12, 10], [50, 50, 60, 60]], dtype=float)
    confs = np.array([0.8, 0.4, 0.6])
    b, c = merge_wbf(boxes, confs, 0.55, n_sources=2)
    # cụm 1: trung bình conf 0,6 × min(2, 2)/2; cụm 2: 0,6 × 1/2
    assert c == pytest.approx([0.6, 0.3])
    assert b[0] == pytest.approx([0.8 * 0 / 1.2 + 0.4 * 2 / 1.2, 0, 10 + 0.4 * 2 / 1.2, 10])


def test_mot_nguon_khong_chong_thi_nhu_cu_va_cat_max_det() -> None:
    boxes = np.array([[0, 0, 10, 10], [20, 0, 30, 10], [40, 0, 50, 10]], dtype=float)
    confs = np.array([0.2, 0.9, 0.5])
    for method in ("nms", "wnms", "wbf"):
        b, c = merge_image(boxes, confs, method, 0.5, n_sources=1, max_det=2)
        assert c.tolist() == [0.9, 0.5]
        assert b.tolist() == [[20, 0, 30, 10], [40, 0, 50, 10]]


def test_merge_runs_theo_tung_anh() -> None:
    def run(rows: list[tuple[str, float, float]]) -> pd.DataFrame:
        return pd.DataFrame([{"image": im, "method": "full", "imgsz": 1280, "conf": cf, "width_px": 10,
                              "height_px": 10, "x1": x, "y1": 0, "x2": x + 10, "y2": 10} for im, cf, x in rows])

    out = merge_runs([run([("a.jpg", 0.8, 0), ("b.jpg", 0.5, 0)]), run([("a.jpg", 0.4, 0)])], "wbf", 0.55, 1000)
    assert sorted(out["image"]) == ["a.jpg", "b.jpg"]
    assert out.set_index("image")["conf"].to_dict() == pytest.approx({"a.jpg": 0.6, "b.jpg": 0.25})
