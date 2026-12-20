"""Kiểm thử tools/size_threshold.py: phân loại từng người, nhóm px, xếp ngưỡng. Không cần mô hình hay dữ liệu."""

from __future__ import annotations

import numpy as np

from tools.size_threshold import EDGES, bin_mid, bin_of, classify_people, level

GT = np.array([[100.0, 100.0, 200.0, 300.0]])  # một người 100 × 200 px


def _classify(preds: list[list[float]], confs: list[float] | None = None):
    pb = np.array(preds, dtype=float).reshape(-1, 4)
    pc = np.array(confs if confs is not None else [0.9] * len(pb), dtype=float)
    return classify_people(pb, pc, GT, iou_thr=0.5, iou_loose=0.3, ioa_thr=0.7)


def test_thay_khi_khop_iou() -> None:
    outcomes, extra, n_inside, n_bg = _classify([[102, 102, 198, 298]])
    assert outcomes == ["thay"] and extra.tolist() == [0] and n_bg == 0
    assert n_inside.tolist() == [1]


def test_lech_khi_iou_giua_hai_nguong() -> None:
    outcomes, *_ = _classify([[130, 100, 230, 300]])  # IoU = 14000 / 26000 ≈ 0,54
    assert outcomes == ["thay"]
    outcomes, *_ = _classify([[140, 100, 240, 300]])  # IoU = 12000 / 28000 ≈ 0,43
    assert outcomes == ["lech"]


def test_mot_phan_va_box_thua_khi_chi_thay_dau() -> None:
    # Hai box nhỏ nằm trọn trong người (đầu, áo phao), không box nào đủ IoU: người bị tách thành hai box.
    outcomes, extra, n_inside, n_bg = _classify([[120, 110, 160, 150], [130, 200, 180, 260]])
    assert outcomes == ["mot_phan"]
    assert extra.tolist() == [2] and n_inside.tolist() == [2] and n_bg == 0


def test_box_thua_tren_nguoi_da_duoc_thay() -> None:
    outcomes, extra, n_inside, _ = _classify([[102, 102, 198, 298], [120, 110, 160, 150]], [0.9, 0.5])
    assert outcomes == ["thay"] and extra.tolist() == [1] and n_inside.tolist() == [2]


def test_bo_sot_va_bao_nham_nen() -> None:
    outcomes, extra, _, n_bg = _classify([[500, 500, 540, 560]])
    assert outcomes == ["bo_sot"] and extra.tolist() == [0] and n_bg == 1
    outcomes, _, _, n_bg = _classify([])
    assert outcomes == ["bo_sot"] and n_bg == 0


def test_khong_co_nguoi() -> None:
    outcomes, extra, n_inside, n_bg = classify_people(
        np.array([[0.0, 0.0, 10.0, 10.0]]), np.array([0.9]), np.zeros((0, 4)), 0.5, 0.3, 0.7
    )
    assert outcomes == [] and len(extra) == 0 and len(n_inside) == 0 and n_bg == 1


def test_bin_of_can_duoi_dong_can_tren_mo() -> None:
    idx = bin_of(np.array([0.0, 3.99, 4.0, 8.0, 361.9, 362.0, 5000.0]))
    assert idx.tolist() == [0, 0, 1, 3, len(EDGES) - 3, len(EDGES) - 2, len(EDGES) - 2]


def test_bin_mid() -> None:
    assert bin_mid(16.0) == np.sqrt(16.0 * 23.0)
    assert bin_mid(0.0) == np.sqrt(2.0 * 4.0)
    assert bin_mid(362.0) == 362.0 * 1.2


def test_level() -> None:
    assert level(0.5, 100, 20) == "tot"
    assert level(0.49, 100, 20) == "kem"
    assert level(0.1, 100, 20) == "kem"
    assert level(0.099, 100, 20) == "khong"
    assert level(0.9, 19, 20) == "it_nguoi"
