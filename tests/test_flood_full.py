"""Video lũ trọn vẹn (tools/flood_full.py): phần không cần mô hình hay dữ liệu."""

from __future__ import annotations

from pathlib import Path

from tools.flood_full import out_size, rule_videos


def test_video_theo_quy_tac_chon_khung(tmp_path: Path) -> None:
    picks = tmp_path / "picks.csv"
    picks.write_text("rule,image\nnho_nhat,thai-abc_002160.jpg\ntieu_bieu,nidarx-flood-1_000300.jpg\n"
                     "loi,nidarx-flood-1_000600.jpg\n", encoding="utf-8")
    videos, rules = rule_videos(picks)
    assert videos == ["nidarx-flood-1", "thai-abc"]  # mỗi video một lần, tên có gạch dưới-số không bị cắt sai
    assert rules["nidarx-flood-1_000600.jpg"] == "loi"


def test_co_khung_ra() -> None:
    assert out_size(1920, 1080, 1920, 720) == (1920, 1080)  # giữ cỡ gốc
    assert out_size(3840, 2160, 1920, 720) == (1920, 1080)  # 4K thu về 1080p
    assert out_size(854, 480, 1920, 720) == (1280, 720)  # 480p phóng lên để chữ đọc được
    w, h = out_size(1080, 1920, 1920, 720)
    assert h == 1920 and w % 2 == 0  # video dọc đã đủ cao, không đổi
