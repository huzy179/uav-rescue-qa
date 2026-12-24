"""Test tools/copy_paste.py (V15): chọn nền cố định, lọc người sạch, dán đúng chỗ và đúng cỡ. Không cần mô hình hay data/."""

from __future__ import annotations

import random
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import copy_paste as cp  # noqa: E402


def test_chon_nen_co_dinh_theo_seed() -> None:
    manifest = [{"image": f"v{i % 3}_t{i:05d}.jpg", "split": "train" if i % 4 else "heldout"} for i in range(40)]
    a = cp.pick_backgrounds(manifest, "train", 10, 0)
    assert a == cp.pick_backgrounds(manifest, "train", 10, 0) and len(a) == 10 and a == sorted(a)
    assert a != cp.pick_backgrounds(manifest, "train", 10, 1)
    assert len(cp.pick_backgrounds(manifest, "heldout", None, 0)) == 10


def test_chi_lay_nguoi_sach() -> None:
    boxes = [(100.0, 100.0, 120.0, 140.0), (122.0, 100.0, 142.0, 140.0), (300.0, 300.0, 320.0, 340.0), (1.0, 1.0, 21.0, 41.0)]
    # hai người đầu sát nhau (vùng nới chạm nhau), người cuối sát mép: chỉ người thứ ba sạch
    assert cp.clean_people(boxes, 640, 480) == [(300.0, 300.0, 320.0, 340.0)]


def test_dan_dung_cho_va_dung_co(tmp_path: Path) -> None:
    src = np.full((200, 200, 3), 30, np.uint8)
    src[80:120, 90:110] = 250  # người sáng, 20 × 40 px
    path = tmp_path / "src.jpg"
    cv2.imwrite(str(path), src)
    person = cp.Person(path, (90.0, 80.0, 110.0, 120.0), 20.0)
    bg = np.zeros((1080, 1920, 3), np.uint8)
    canvas, labels = cp.compose(bg, [person], [10.0], random.Random(0), 1280, ("gauss",))
    assert len(labels) == 1
    x1, y1, x2, y2 = labels[0]
    assert abs(min(x2 - x1, y2 - y1) - 10.0 * 1920 / 1280) < 0.01  # cạnh ngắn vào mạng đúng 10 px
    cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
    assert canvas[cy, cx].mean() > 150  # tâm người sáng
    assert canvas.sum() > 0 and bg.sum() == 0  # không sửa ảnh nền gốc


def test_nhan_yolo_va_kich_thuoc_anh(tmp_path: Path) -> None:
    line = cp.yolo_lines([(960.0, 540.0, 980.0, 580.0)], 1920, 1080)
    assert line.startswith("0 0.505208 0.518519 0.010417 0.037037")
    img = tmp_path / "a.jpg"
    cv2.imwrite(str(img), np.zeros((37, 53, 3), np.uint8))
    assert cp.imagesize(img) == (53, 37)


def test_hoa_poisson_giu_nhan_va_khong_loi(tmp_path: Path) -> None:
    src = np.full((200, 200, 3), 30, np.uint8)
    src[80:120, 90:110] = 250
    path = tmp_path / "src.jpg"
    cv2.imwrite(str(path), src)
    person = cp.Person(path, (90.0, 80.0, 110.0, 120.0), 20.0)
    bg = np.full((1080, 1920, 3), 90, np.uint8)
    for t in (6.0, 24.0):  # cả người rất nhỏ (rơi về hoà Gauss nếu seamlessClone không nhận)
        _, labels = cp.compose(bg, [person], [t], random.Random(1), 1280, ("poisson",))
        x1, y1, x2, y2 = labels[0]
        assert abs(min(x2 - x1, y2 - y1) - t * 1920 / 1280) < 0.01
