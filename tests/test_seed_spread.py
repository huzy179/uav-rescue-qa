"""Test cho tools/seed_spread.py: thống kê dao động giữa seed trên ví dụ tính tay."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from tools.seed_spread import parse_set, read_eval, spread


def _eval(tmp_path: Path, name: str, ap_all: float, ap_small: float | None) -> Path:
    d = tmp_path / name
    d.mkdir()
    pd.DataFrame(
        {
            "config": ["full imgsz=1280"] * 2,
            "size_bin": ["all", "<8"],
            "AP": [ap_all, ap_small],
            "recall": [0.5, 0.4],
            "precision": [0.7, 0.6],
        }
    ).to_csv(d / "eval_by_size.csv", index=False)
    return d


def test_ba_seed_trung_binh_do_lech_va_khoang(tmp_path: Path) -> None:
    frames = [read_eval(_eval(tmp_path, f"s{i}", ap, 0.2)) for i, ap in enumerate([0.70, 0.72, 0.74])]
    out = spread("vd", ["0", "1", "2"], frames)
    row = out[(out.size_bin == "all") & (out.metric == "AP")].iloc[0]
    assert row["seed0"] == 0.70 and row["seed2"] == 0.74
    assert row["mean"] == pytest.approx(0.72)
    assert row["sd"] == pytest.approx(0.02)  # độ lệch chuẩn mẫu của 0,70; 0,72; 0,74
    assert row["range"] == pytest.approx(0.04)
    same = out[(out.size_bin == "all") & (out.metric == "recall")].iloc[0]
    assert same["sd"] == 0 and same["range"] == 0


def test_nhom_khong_co_so_thi_de_trong(tmp_path: Path) -> None:
    frames = [read_eval(_eval(tmp_path, "a", 0.5, None)), read_eval(_eval(tmp_path, "b", 0.6, 0.1))]
    out = spread("x", ["0", "1"], frames)
    row = out[(out.size_bin == "<8") & (out.metric == "AP")].iloc[0]
    assert pd.isna(row["mean"]) and pd.isna(row["range"])


def test_so_duong_dan_phai_bang_so_seed() -> None:
    assert parse_set("vd=a,b,c", 3) == ("vd", [Path("a"), Path("b"), Path("c")])
    with pytest.raises(SystemExit):
        parse_set("vd=a,b", 3)
    with pytest.raises(SystemExit):
        parse_set("khong_co_dau_bang", 1)


def test_tu_choi_file_nhieu_cau_hinh(tmp_path: Path) -> None:
    p = tmp_path / "eval_by_size.csv"
    pd.DataFrame({"config": ["a", "b"], "size_bin": ["all", "all"], "AP": [0.1, 0.2], "recall": [0, 0], "precision": [0, 0]}).to_csv(p, index=False)
    with pytest.raises(SystemExit):
        read_eval(p)
