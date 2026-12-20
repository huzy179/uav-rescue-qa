"""Kiểm thử tools/flood_text_overlay.py: vùng chữ theo khung, định dạng YOLO, đếm báo nhầm trong vùng chữ."""

from __future__ import annotations

import numpy as np

from tools.flood_text_overlay import ZONES, false_alarms_in_zones, to_yolo, zones_for


def test_zones_for() -> None:
    assert zones_for("washington-D4xd0xNP9Gg_000060") == {}
    assert set(zones_for("thainguyen-6W-QUHCh4ok_000048")) == {"logo", "nguon"}
    assert set(zones_for("thainguyen-6W-QUHCh4ok_000624")) == {"logo", "nguon", "phu_de"}


def test_to_yolo() -> None:
    assert to_yolo((0.0, 0.0, 427.0, 240.0), 854, 480) == "0 0.250000 0.250000 0.500000 0.500000"


def test_false_alarms_in_zones() -> None:
    gt = np.array([[100.0, 100.0, 110.0, 120.0]])
    zones = {"logo": ZONES["logo"], "nguon": ZONES["nguon"]}
    preds = np.array([
        [100.0, 100.0, 110.0, 120.0],  # khớp người
        [700.0, 30.0, 720.0, 60.0],    # nằm trong logo
        [30.0, 430.0, 50.0, 450.0],    # nằm trong dòng nguồn
        [300.0, 300.0, 310.0, 320.0],  # báo nhầm ngoài chữ
    ])
    out = false_alarms_in_zones(preds, np.array([0.9, 0.8, 0.7, 0.6]), gt, zones, 0.5, 0.5)
    assert out["bao_nham"] == 3 and out["trong_chu"] == 2
    assert out["logo"] == 1 and out["nguon"] == 1 and out["phu_de"] == 0


def test_false_alarms_without_people_or_zones() -> None:
    preds = np.array([[700.0, 30.0, 720.0, 60.0]])
    out = false_alarms_in_zones(preds, np.array([0.9]), np.zeros((0, 4)), {}, 0.5, 0.5)
    assert out["bao_nham"] == 1 and out["trong_chu"] == 0
    out = false_alarms_in_zones(np.zeros((0, 4)), np.zeros(0), np.zeros((0, 4)), {}, 0.5, 0.5)
    assert out["bao_nham"] == 0
