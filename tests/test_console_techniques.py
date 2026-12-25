"""Test cho console/techniques.py: số trên giao diện phải có trong file nguồn, liên kết phải trỏ tới file có thật."""

from __future__ import annotations

from console.techniques import CHAIN, GROUPS, ROOT, STATUS, TECHNIQUES, TRIED, missing_numbers, numbers_in


def test_moi_so_doc_duoc_trong_file_nguon() -> None:
    assert missing_numbers() == []


def test_tim_so_thap_phan_va_ti_so() -> None:
    assert numbers_in("AP50 0,235 → 0,531, 12/19 người, 32 ô") == ["0,235", "0,531", "12/19"]


def test_lien_ket_va_ma_hop_le() -> None:
    ids = {t["id"] for t in TECHNIQUES}
    assert len(ids) == len(TECHNIQUES)
    assert set(CHAIN) <= ids
    for t in TECHNIQUES:
        assert t["status"] in STATUS and t["group"] in GROUPS
        assert t["stage"] in {"camera", "detect", "georef", "confirm", "send", "ground", "edge", "data"}
        assert set(t["combines"]) <= ids, t["id"]
        assert t["papers"] and t["steps"] and t["numbers"]
        for f in t["files"] + t["docs"] + [n["doc"] for n in t["numbers"]]:
            assert (ROOT / f).is_file(), f


def test_bang_cach_da_thu_khop_bang_7_15() -> None:
    ids = {t["id"] for t in TECHNIQUES}
    assert len(TRIED) == 12 and sum(r["helps"] for r in TRIED) == 4
    for r in TRIED:
        assert r["id"] in ids and (ROOT / r["doc"]).is_file(), r
    thesis = (ROOT / "docs/thesis/ch7_results.md").read_text(encoding="utf-8")
    assert "**Table 7.15.**" in thesis
