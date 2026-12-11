"""Phân tích theo video và cỡ pixel (flood_by_video), quy tắc bay (flight_rule), màn Thước pixel (pixel_ruler, showcase)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tools.flight_rule import net_scale
from tools.flood_by_video import boot_recall, letterbox_scale, match_hits, miss_breakdown, video_of
from tools.pixel_ruler import crop_window, cut, in_crop, pick_person


def test_he_so_letterbox_phong_to_480p_thu_nho_1080p() -> None:
    assert letterbox_scale(854, 480, 1280) == pytest.approx(1.4988, abs=1e-4)
    assert letterbox_scale(1920, 1080, 1280) == pytest.approx(2 / 3)
    assert letterbox_scale(1080, 1920, 1280) == pytest.approx(2 / 3)
    assert letterbox_scale(1280, 720, 1280) == 1.0


def test_ten_video_bo_so_khung() -> None:
    assert video_of("washington-D4xd0xNP9Gg_000060") == "washington-D4xd0xNP9Gg"
    assert video_of("nidarx-flood-1_000300") == "nidarx-flood-1"


def test_so_khop_tham_lam_theo_conf() -> None:
    gt = np.array([[0, 0, 10, 10], [20, 0, 30, 10]], dtype=float)
    preds = pd.DataFrame([[0, 0, 10, 10, 0.9], [1, 0, 11, 10, 0.8], [50, 50, 60, 60, 0.7]],
                         columns=["x1", "y1", "x2", "y2", "conf"])
    hit, n_fp = match_hits(preds, gt, 0.5)
    # Dự đoán thứ hai trùng người đã khớp nên thành báo nhầm, như eval.metrics.match_image.
    assert hit.tolist() == [True, False] and n_fp == 2
    hit, n_fp = match_hits(preds.iloc[0:0], gt, 0.5)
    assert hit.tolist() == [False, False] and n_fp == 0


def test_bootstrap_theo_nguon_bao_diem_uoc_luong() -> None:
    people = pd.DataFrame({"cluster": ["a"] * 4 + ["b"] * 4, "hit": [1, 1, 1, 1, 0, 0, 0, 0]})
    lo, hi = boot_recall(people, "hit", 200)
    assert 0.0 <= lo <= 0.5 <= hi <= 1.0


def test_phan_tich_bo_sot_theo_thuoc_tinh() -> None:
    people = pd.DataFrame({"px_net_M": [5, 5, 12, 12], "hit_M": [False, False, True, False],
                           "occluded": [1, 0, 1, 0], "partly_submerged": 0, "glare": 0, "blur": 0,
                           "floating_debris": 0})
    out = miss_breakdown(people, ["M"]).set_index("size_net")
    assert out.loc["<8", "missed"] == 2 and out.loc["8-16", "occluded_recall_with"] == 1.0
    assert out.loc["all", "occluded_share_missed"] == pytest.approx(1 / 3)


def test_quy_tac_bay_toan_anh_bo_phi_do_phan_giai() -> None:
    assert net_scale("full1280", 3840, 2160, 1280) == pytest.approx(1 / 3)
    assert net_scale("tiles", 3840, 2160, 1280) == 1.0


def test_chon_nguoi_gan_nhat_hoa_theo_ten() -> None:
    sizes = [("b.jpg", 0, 60.0), ("a.jpg", 2, 68.0), ("a.jpg", 1, 68.0), ("c.jpg", 0, 30.0)]
    assert pick_person(sizes, 64) == ("a.jpg", 1, 68.0)
    with pytest.raises(ValueError):
        pick_person([], 64)


def test_cat_o_ngoai_khung_to_den_va_quy_toa_do() -> None:
    frame = np.full((20, 20, 3), 200, np.uint8)
    x0, y0, size = crop_window(np.array([0.0, 0.0, 4.0, 4.0]), 4.0, 20, 20)
    assert size == 28 and (x0, y0) == (-12, -12)
    out = cut(frame, x0, y0, size)
    assert out.shape == (28, 28, 3) and out[0, 0, 0] == 0 and out[27, 27, 0] == 200
    boxes = np.array([[0.0, 0.0, 4.0, 4.0], [100.0, 100.0, 104.0, 104.0]])
    assert in_crop(boxes, x0, y0, size) == [[12.0, 12.0, 16.0, 16.0]]


def test_showcase_doc_duong_cong_va_kiem_thuoc(tmp_path: Path) -> None:
    from showcase.build import check_ruler, read_curve

    csv = tmp_path / "c.csv"
    csv.write_text("model,basis,lo,hi,people,recall\nE2c,px_net,4,6,38,0.1\nE2c,px_net,64,inf,5,0.2\n"
                   "E2c,px_native,4,6,9,0.3\n", encoding="utf-8")
    assert read_curve(csv, ["E2c"], basis="px_net", min_people=10) == {"E2c": [[4.0, 6.0, 38, 0.1]]}
    good = {"levels": [{"target_px": 8, "person_px": 8.0,
                        "models": {"E2c": {"found": True, "conf": 0.7, "frame_found": 2, "frame_people": 6}}}]}
    check_ruler(json.loads(json.dumps(good)))
    good["levels"][0]["models"]["E2c"]["conf"] = None
    with pytest.raises(SystemExit):
        check_ruler(good)
