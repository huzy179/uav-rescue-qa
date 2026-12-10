"""Video màn Lũ thật: xếp chồng đúng thứ tự, số đếm từng khung cộng đúng tổng."""

from __future__ import annotations

import numpy as np

from console.errors import ImageErrors
from tools.flood_reel import Count
from tools.flood_show import frame_record, stack, summary


def test_xep_chong_tren_moc_duoi_co_lop() -> None:
    raw, layer = np.zeros((4, 6, 3), np.uint8), np.full((4, 6, 3), 255, np.uint8)
    out = stack(raw, layer)
    assert out.shape == (8, 6, 3) and out[:4].max() == 0 and out[4:].min() == 255


def test_so_tung_khung_cong_ra_tong() -> None:
    errs = [(ImageErrors(tp=[(0, 0)], fp=[1], fn=[1, 2]), 3, "tieu_bieu"), (ImageErrors(tp=[(0, 1), (1, 0)]), 2, None)]
    count, frames = Count(), []
    for i, (err, n_gt, rule) in enumerate(errs):
        count.add(err, n_gt)
        frames.append(frame_record(i * 60, rule, err, n_gt))
    data = summary("v", 30.0, 640, 360, 120, frames, count)
    assert frames[0] == {"i": 0, "rule": "tieu_bieu", "gt": 3, "tp": 1, "fn": 2, "fp": 1}
    assert data["total"] == {"gt": 5, "tp": 3, "fp": 1}
    assert tuple(sum(f[k] for f in frames) for k in ("gt", "tp", "fp")) == (5, 3, 1)
