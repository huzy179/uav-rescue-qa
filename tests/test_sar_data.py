"""Test cho tools/sar_data.py: đọc VOC, đổi sang YOLO, cỡ người vào mạng, metadata WiSARD, chia nhóm, lấy mẫu."""

from __future__ import annotations

import pytest

from tools.sar_data import (
    dedupe,
    eligible,
    heridal_place,
    is_night,
    median_net_px,
    median_value,
    read_yolo,
    round_robin,
    safe_name,
    split_groups,
    to_yolo,
    voc_boxes,
    wisard_meta,
)

VOC = """<annotation><filename>img_01.JPG</filename><size><width>4000</width><height>3000</height></size>
<object><name>person</name><bndbox><xmin>100</xmin><ymin>200</ymin><xmax>160</xmax><ymax>290</ymax></bndbox></object>
<object><name>Human</name><bndbox><xmin>3990</xmin><ymin>10</ymin><xmax>4050</xmax><ymax>40</ymax></bndbox></object>
<object><name>car</name><bndbox><xmin>1</xmin><ymin>1</ymin><xmax>5</xmax><ymax>5</ymax></bndbox></object>
</annotation>"""


def test_doc_voc_chi_lay_nguoi() -> None:
    fname, w, h, boxes = voc_boxes(VOC)
    assert (fname, w, h) == ("img_01.JPG", 4000, 3000)
    assert boxes == [(100, 200, 160, 290), (3990, 10, 4050, 40)]


def test_doi_yolo_cat_vao_khung_va_bo_box_rong() -> None:
    out = to_yolo([(100, 200, 160, 290), (3990, 10, 4050, 40), (4100, 0, 4200, 50)], 4000, 3000)
    assert len(out) == 2
    assert out[0] == pytest.approx((130 / 4000, 245 / 3000, 60 / 4000, 90 / 3000))
    assert out[1] == pytest.approx((3995 / 4000, 25 / 3000, 10 / 4000, 30 / 3000))  # cắt ở mép phải


def test_doc_yolo_bo_dong_hong_va_lop_khac() -> None:
    out = read_yolo("0 0.5 0.5 0.1 0.2\n1 0.5 0.5 0.1 0.1\nhong\n0 0.5 0.5 0 0.1\n")
    assert len(out) == 1 and out[0] == pytest.approx((0.5, 0.5, 0.1, 0.2))


def test_canh_ngan_trung_vi_vao_mang() -> None:
    # ảnh 3840 × 2160 về 1280: hệ số 1/3. Người cạnh ngắn 30, 60, 90 px gốc → 10, 20, 30 px; trung vị 20.
    yolo = [(0.5, 0.5, 30 / 3840, 0.5), (0.5, 0.5, 60 / 3840, 0.5), (0.5, 0.5, 90 / 3840, 0.5)]
    assert median_net_px(yolo, 3840, 2160, 1280) == pytest.approx(20)
    assert median_net_px(yolo[:2], 3840, 2160, 1280) == pytest.approx(15)
    assert median_net_px([], 3840, 2160, 1280) == 0


def test_metadata_wisard_va_ban_dem() -> None:
    meta = wisard_meta("Terrain: Forest, Fields\nTime-of-day: Night\nSeason: Winter\n")
    assert meta["terrain"] == "Forest, Fields" and is_night(meta)
    assert not is_night(wisard_meta("Time-of-day: Day\n"))


def test_chia_nhom_theo_seed_khong_phu_thuoc_thu_tu() -> None:
    groups = [f"g{i}" for i in range(10)]
    held = split_groups(groups, 0.2, seed=0)
    assert len(held) == 2 and held == split_groups(list(reversed(groups)) * 3, 0.2, seed=0)
    assert len(split_groups(["a", "b"], 0.1, seed=0)) == 1  # ít nhất một nhóm


def test_lay_mau_xoay_vong_chia_deu_nhom() -> None:
    rows = [{"image": f"a{i}", "group": "a"} for i in range(10)] + [{"image": f"b{i}", "group": "b"} for i in range(3)]
    got = round_robin(rows, 6, seed=0)
    assert sum(r["group"] == "b" for r in got) == 3 and len(got) == 6
    assert round_robin(rows, 6, seed=0) == got
    assert len(round_robin(rows, 50, seed=0)) == 13


def test_dieu_kien_nguoi_nho_va_bo_trung() -> None:
    assert eligible({"n_persons": "2", "median_net_px": "31.9"}, 32)
    assert not eligible({"n_persons": "2", "median_net_px": "40"}, 32)
    assert not eligible({"n_persons": "0", "median_net_px": "0"}, 32)
    rows = [{"image": "t1", "md5": "x", "split": "test"}, {"image": "t2", "md5": "x", "split": "train"},
            {"image": "t3", "md5": "y", "split": "test"}]
    keep, n_dup = dedupe(rows)
    assert n_dup == 1 and [r["image"] for r in keep] == ["t2", "t3"]


def test_ma_dia_diem_heridal() -> None:
    assert heridal_place("test_BLI_0001") == "BLI" and heridal_place("train_gor_0120") == "GOR"
    assert heridal_place("anh_khac") == "anh_khac"


def test_ten_an_toan_va_trung_vi() -> None:
    assert safe_name("DJI_0582 (3)") == "DJI-0582-3"
    assert median_value([3, 1, 2]) == 2 and median_value([1, 2, 3, 4]) == 2.5 and median_value([]) == 0


def test_doc_yolo_cat_box_lan_mep() -> None:
    (cx, cy, bw, bh), = read_yolo("0 0.99 0.5 0.04 0.1\n0 1.2 0.5 0.1 0.1\n")  # box thứ hai nằm hẳn ngoài khung
    assert (cx, bw) == pytest.approx((0.985, 0.03)) and (cy, bh) == pytest.approx((0.5, 0.1))
