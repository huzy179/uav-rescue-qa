"""Phim tóm tắt tập lũ (tools/flood_reel.py): phần không cần mô hình hay dữ liệu."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from console.errors import match_errors
from tools.flood_reel import H, W, Count, fit, pick_frame, source_indices, to_canvas


def _labels(tmp_path: Path, people: dict[int, int]) -> dict[int, Path]:
    labeled = {}
    for index, n in people.items():
        stem = f"vid_{index:06d}"
        (tmp_path / f"{stem}.txt").write_text("".join("0 0.5 0.5 0.1 0.1\n" for _ in range(n)))
        labeled[index] = tmp_path / f"{stem}.jpg"
    return labeled


def test_chon_khung_co_nguoi_dau_tien(tmp_path: Path) -> None:
    labeled = _labels(tmp_path, {300: 2, 60: 0, 120: 1})
    assert pick_frame(labeled, tmp_path) == 120  # khung 60 sớm hơn nhưng không có người


def test_khong_ai_thi_lay_khung_dau(tmp_path: Path) -> None:
    labeled = _labels(tmp_path, {90: 0, 30: 0})
    assert pick_frame(labeled, tmp_path) == 30


def test_doi_nhip_giu_dung_khung_chon() -> None:
    idx = source_indices(pick=90, src_fps=30, out_fps=25, before_s=3, after_s=1)
    assert idx.count(90) == 1
    assert idx[0] == 0 and idx == sorted(idx)
    assert len(idx) == 75 + 1 + 25  # 3 giây trước, khung chọn, 1 giây sau, ở 25 khung/giây


def test_khung_dau_video_khong_am() -> None:
    idx = source_indices(pick=0, src_fps=25, out_fps=25, before_s=3, after_s=1)
    assert idx[0] == 0 and len(idx) == 1 + 25


def test_video_doc_vao_giua_nen() -> None:
    canvas, scale, x0, y0 = fit(np.zeros((1920, 1080, 3), np.uint8))
    assert canvas.shape == (H, W, 3) and y0 == 0 and x0 > 0
    box = to_canvas(np.array([[0, 0, 1080, 1920]], float), scale, x0, y0)[0]
    assert box[0] == x0 and abs(box[2] - (W - x0)) <= 1 and abs(box[3] - H) <= 1


def test_dem_cong_don() -> None:
    gts = np.array([[10, 10, 20, 20], [50, 50, 60, 60]], float)
    preds = np.array([[10, 10, 20, 20], [100, 100, 110, 110]], float)
    c = Count()
    c.add(match_errors(preds, np.array([0.9, 0.8]), gts, 0.5), len(gts))
    c.add(match_errors(np.zeros((0, 4)), np.zeros(0), gts, 0.5), len(gts))
    assert (c.tp, c.gt, c.fp) == (1, 4, 1)


def test_box_lo_mot_khung_van_giu_roi_tat() -> None:
    from tools.flood_reel import BoxSmoother

    s = BoxSmoother(keep=2)
    box = np.array([[10, 10, 30, 30]], float)
    assert len(s.update(box)) == 1
    empty = np.zeros((0, 4))
    assert len(s.update(empty)) == 1 and len(s.update(empty)) == 1  # lỡ 2 khung: vẫn vẽ
    assert len(s.update(empty)) == 0  # lỡ khung thứ 3: tắt


def test_box_truot_khong_nhay() -> None:
    from tools.flood_reel import BoxSmoother

    s = BoxSmoother(alpha=0.5)
    s.update(np.array([[0, 0, 20, 20]], float))
    out = s.update(np.array([[4, 0, 24, 20]], float))
    assert len(out) == 1 and out[0][0] == 2  # nửa đường, không nhân đôi box


def test_mo_dan_ghi_khung_trung_gian(tmp_path: Path) -> None:
    from tools.flood_reel import Writers

    w = Writers(tmp_path, 30)
    w.write(np.zeros((H, W, 3), np.uint8))
    w.show(np.full((H, W, 3), 200, np.uint8), 1.0, 0.3)
    w.close()
    assert w.n == 1 + 8 + 30  # 1 khung đen, 8 khung mờ dần, 1 giây giữ
