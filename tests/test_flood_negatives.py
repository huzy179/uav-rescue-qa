"""Mẫu âm từ khung lũ không người (tools/flood_negatives.py): chia video, tên khung, lọc mẫu âm, đếm báo nhầm."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.flood_negatives import (  # noqa: E402
    bootstrap_by_video,
    false_alarms,
    frame_name,
    frame_times,
    negatives,
    pick_heldout,
    read_boxes,
    read_review,
    review_items,
    video_of,
)


def test_chon_video_giu_rieng_co_dinh_theo_seed_khong_phu_thuoc_thu_tu() -> None:
    names = [f"v{i}" for i in range(10)]
    a = pick_heldout(names, 3, seed=0)
    assert a == pick_heldout(list(reversed(names)), 3, seed=0)
    assert len(a) == 3 and set(a) <= set(names)
    with pytest.raises(ValueError):
        pick_heldout(names, 10, seed=0)


def test_moc_giay_bo_dau_cuoi() -> None:
    assert frame_times(20.0, 5.0, 2.0) == [2, 7, 12, 17]
    assert frame_times(3.0, 5.0, 2.0) == []


def test_ten_khung_va_doc_nguoc_video() -> None:
    n = frame_name("kentucky-2025", 37)
    assert n == "kentucky-2025_t00037.jpg"
    assert video_of(n) == "kentucky-2025"
    with pytest.raises(ValueError):
        video_of("abc.jpg")


def _csv(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def test_doc_box_theo_nguong_va_nhan_duyet(tmp_path: Path) -> None:
    b = _csv(tmp_path / "boxes.csv", "image,method,imgsz,conf,width_px,height_px,x1,y1,x2,y2\n"
             "a_t00002.jpg,full,1280,0.30,1,1,0,0,1,1\na_t00002.jpg,full,1280,0.10,1,1,0,0,1,1\n")
    assert len(read_boxes(b, 0.25)["a_t00002.jpg"]) == 1
    r = _csv(tmp_path / "review.csv", "image,nhan\na_t00002.jpg,khong_nguoi\n")
    assert read_review(r) == {"a_t00002.jpg": "khong_nguoi"}
    bad = _csv(tmp_path / "bad.csv", "image,nhan\na_t00002.jpg,nguoi\n")
    with pytest.raises(ValueError):
        read_review(bad)


MANIFEST = [
    {"image": "a_t00002.jpg", "video": "a", "split": "train", "t_s": "2"},
    {"image": "a_t00007.jpg", "video": "a", "split": "train", "t_s": "7"},
    {"image": "a_t00012.jpg", "video": "a", "split": "train", "t_s": "12"},
    {"image": "h_t00002.jpg", "video": "h", "split": "heldout", "t_s": "2"},
]


def test_trang_duyet_chi_lay_khung_co_box_o_split_mau_am_kho() -> None:
    boxes = {"train": {"a_t00007.jpg": [[0, 0, 1, 1, 0.5]]}, "heldout": {}}
    items = review_items(MANIFEST, boxes, hard_only={"train"})
    assert [it["image"] for it in items] == ["a_t00007.jpg", "h_t00002.jpg"]
    assert items[0]["src"] == "train/images/a_t00007.jpg"


def test_mau_am_chi_gom_khung_da_duyet_khong_nguoi_va_co_box() -> None:
    review = {"a_t00002.jpg": "khong_nguoi", "a_t00007.jpg": "khong_nguoi", "a_t00012.jpg": "co_nguoi",
              "h_t00002.jpg": "khong_nguoi"}
    assert negatives(MANIFEST, review, "train", None) == ["a_t00002.jpg", "a_t00007.jpg"]
    hard = {"a_t00007.jpg": [[0, 0, 1, 1, 0.5]], "a_t00012.jpg": [[0, 0, 1, 1, 0.5]]}
    assert negatives(MANIFEST, review, "train", hard) == ["a_t00007.jpg"]
    assert negatives(MANIFEST, review, "heldout", None) == ["h_t00002.jpg"]


def test_bao_nham_moi_khung_va_bootstrap_theo_video() -> None:
    images = ["a_t00002.jpg", "a_t00007.jpg", "b_t00002.jpg", "b_t00007.jpg"]
    boxes = {"a_t00002.jpg": [[0, 0, 1, 1, 0.9]] * 2, "b_t00007.jpg": [[0, 0, 1, 1, 0.9]]}
    fa = false_alarms(images, boxes)
    assert fa.tolist() == [2, 0, 0, 1]
    stats = bootstrap_by_video(images, {"A": fa, "A - A": fa - fa}, n=200, seed=0)
    mean, lo, hi = stats["A"]
    assert mean == pytest.approx(0.75)
    # chỉ hai video: trung bình mỗi lần lấy mẫu là 0,5 (cả hai lần là a), 0,75 hoặc 1,0 (cả hai là b)
    assert 0.5 <= lo <= mean <= hi <= 1.0
    assert stats["A - A"] == (0.0, 0.0, 0.0)
    assert isinstance(stats["A"][0], float) and not np.isnan(stats["A"][1])
