"""Chế độ trình chiếu: cắt sóng không mất cảnh báo, không trùng; phân loại cảnh báo khớp track_confirm_eval."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from eval.track_confirm_eval import score
from showcase.__main__ import Mission
from showcase.build import classify, classify_tracks, median_person, square_crop


def alert(i: int, t: float) -> dict:
    return dict(alert_id=f"uav1-{i}", uav_id="uav1", t=t, lat=0.0, lon=0.0, position_error_m=5.0, altitude_m=40.0, cluster_id=i,
                confidence=0.5, frames_confirmed=3, box_px=[0, 0, 10, 10], model="x")


def test_cat_song_giu_canh_bao_roi_gui_bu_du(tmp_path: Path) -> None:
    m = Mission([alert(i, float(i)) for i in range(1, 21)], 20.0, tmp_path / "o.sqlite")
    for k in range(400):
        now = k * 0.1
        m.link.up = not 5.0 <= now < 15.0
        m.advance(now)
        if abs(now - 14.9) < 1e-6:
            assert m.state()["pending"] > 5 and not m.state()["done"]
    s = m.state()
    assert s["done"] and set(s["received"]) == set(s["created"]) and len(s["received"]) == 20
    assert s["failed"] > 0 and s["max_wait"] > 5
    m.outbox.close()


def test_song_tot_thi_toi_ngay(tmp_path: Path) -> None:
    m = Mission([alert(1, 0.5)], 1.0, tmp_path / "o.sqlite")
    m.advance(0.4)
    assert m.state()["received"] == {}
    m.advance(0.6)
    assert list(m.state()["received"]) == ["uav1-1"] and m.state()["failed"] == 0
    m.outbox.close()


def test_phan_loai_khop_cach_cham_chinh_thuc() -> None:
    truth = {0: [{"box": [0, 0, 10, 10], "track_id": 1}], 1: [{"box": [0, 0, 10, 10], "track_id": 1}]}
    conf = [{"t": 1.0, "frame_id": 1, "box_px": [0, 0, 10, 10]}, {"t": 0.0, "frame_id": 0, "box_px": [0, 0, 10, 10]},
            {"t": 2.0, "frame_id": 1, "box_px": [90, 90, 99, 99]}]
    kinds = classify(conf, truth)
    s = score(conf, truth, [0, 1], {0: 0.0, 1: 1.0}, 0.3, 1)
    assert kinds == ["dung", "lap", "nham"]
    assert (kinds.count("nham"), kinds.count("lap")) == (s["false_alerts"], s["duplicate_alerts"])
    assert [p for _, p in classify_tracks(conf, truth)] == [1, 1, None]


def test_nguoi_mo_man_la_dien_tich_trung_vi() -> None:
    assert median_person([[0, 0, 9, 9], [0, 0, 1, 1], [0, 0, 5, 5]]) == 2
    assert median_person([[0, 0, 1, 1], [0, 0, 1, 1]]) == 0


def test_anh_cat_sat_mep_van_vuong() -> None:
    img = np.zeros((400, 600, 3), np.uint8)
    for box in ([0, 0, 10, 10], [590, 390, 600, 400], [300, 200, 310, 210]):
        assert square_crop(img, box).shape == (180, 180, 3)


def test_man_lu_that_lech_so_thi_dung() -> None:
    import pytest

    from showcase.build import check_flood_show

    show = {"video": "v", "total": {"gt": 5, "tp": 3, "fp": 1},
            "frames": [{"i": 0, "rule": "tieu_bieu", "gt": 3, "tp": 1, "fn": 2, "fp": 1}, {"i": 60, "rule": None, "gt": 2, "tp": 2, "fn": 0, "fp": 0}]}
    totals = [{"video": "v", "gt": "5", "tp": "3", "fp": "1"}]
    picks = [{"rule": "tieu_bieu", "image": "v_000000.jpg", "b_tp": "1", "b_fn": "2", "b_fp": "1"},
             {"rule": "nho_nhat", "image": "khac_000060.jpg", "b_tp": "9", "b_fn": "9", "b_fp": "9"}]
    check_flood_show(show, totals, picks)  # khớp: không dừng
    with pytest.raises(SystemExit):
        check_flood_show(show, [{"video": "v", "gt": "5", "tp": "4", "fp": "1"}], picks)
    with pytest.raises(SystemExit):
        check_flood_show(show, totals, [{**picks[0], "b_tp": "2"}])
