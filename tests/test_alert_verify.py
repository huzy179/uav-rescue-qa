"""Test tools/alert_verify.py (V17): ảnh cắt trùng ảnh trạm nhận, luật khớp, đếm trước/sau khi lọc. Không cần mô hình."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import alert_verify as av  # noqa: E402


def gradient_frame(w: int = 800, h: int = 600) -> np.ndarray:
    x = np.linspace(0, 255, w, dtype=np.float32)[None, :]
    y = np.linspace(0, 255, h, dtype=np.float32)[:, None]
    return np.dstack([np.broadcast_to(x, (h, w)), np.broadcast_to(y, (h, w)), np.full((h, w), 128, np.float32)]).astype(np.uint8)


def test_anh_cat_trung_vung_khung_goc_va_box_doi_dung() -> None:
    frame = gradient_frame()
    for box in [(400.0, 300.0, 420.0, 340.0), (5.0, 5.0, 25.0, 30.0), (780.0, 580.0, 798.0, 598.0)]:
        crop, local = av.station_crop(frame, box)
        x0, y0 = av.crop_origin(800, 600, box)
        assert crop.shape == (256, 256, 3)
        exact = np.abs(crop.astype(int) - frame[y0:y0 + 256, x0:x0 + 256].astype(int)).mean()
        dx = 20 if x0 + 276 <= 800 else -20
        shifted = np.abs(crop.astype(int) - frame[y0:y0 + 256, x0 + dx:x0 + dx + 256].astype(int)).mean()
        assert exact < 2 < shifted  # đúng vùng (chỉ sai số JPEG), lệch 20 px thì khác rõ
        assert local == (box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0)
    assert av.crop_origin(800, 600, (5.0, 5.0, 25.0, 30.0)) == (0, 0)
    assert av.crop_origin(800, 600, (780.0, 580.0, 798.0, 598.0)) == (544, 344)


def test_conf_khop_theo_iou_hoac_tam() -> None:
    alert = (100.0, 100.0, 140.0, 180.0)
    dets = [
        ((300.0, 300.0, 340.0, 380.0), 0.9),  # xa: không khớp
        ((110.0, 120.0, 130.0, 150.0), 0.4),  # tâm nằm trong, IoU thấp
        ((98.0, 102.0, 142.0, 178.0), 0.3),  # IoU cao
    ]
    assert av.matched_conf(dets, alert, 0.3) == 0.4
    assert av.matched_conf(dets[:1], alert, 0.3) == 0.0


def test_dem_truoc_sau_khi_loc() -> None:
    truth = {f: [{"track_id": 1, "box": [100, 100, 140, 180]}] for f in range(0, 10)}
    confs = [
        {"t": 1.0, "frame_id": 3, "box_px": [102, 104, 138, 176]},  # đúng, người 1
        {"t": 1.5, "frame_id": 4, "box_px": [500, 500, 530, 560]},  # nhầm
        {"t": 2.0, "frame_id": 5, "box_px": [101, 101, 139, 179]},  # đúng, lặp người 1
    ]
    tids = av.label_alerts(confs, truth, 0.3)
    assert tids == [1, None, 1]
    times = {f: f / 2 for f in range(10)}
    keep_all = av.summarize(confs, tids, [True, True, True], truth, list(range(10)), times, 0.3)
    assert keep_all == {"alerts": 3, "false": 1, "false_removed": 0, "true": 2, "true_removed": 0, "people_before": 1, "people_after": 1}
    # Loại cảnh báo nhầm và cảnh báo đúng đầu tiên: người 1 vẫn được cảnh báo nhờ cảnh báo lặp.
    s = av.summarize(confs, tids, [False, False, True], truth, list(range(10)), times, 0.3)
    assert (s["false_removed"], s["true_removed"], s["people_after"]) == (1, 1, 1)
    s = av.summarize(confs, tids, [False, True, False], truth, list(range(10)), times, 0.3)
    assert s["people_after"] == 0
