"""Kiểm tra các bước dựng quyển Word (tools/build_thesis.py) không cần pandoc: ghép Markdown và sửa XML."""

from __future__ import annotations

import pytest

from tools.build_thesis import (APPENDICES, BREAK_MARK, add_page_references, appendix_list, captions_to_pandoc, enable_update_fields, two_line_chapter_headings, split_figure_captions, patch_styles,
                                restyle_list_items, sections, split_sections, strip_draft_notes,
                                strip_file_refs)


def test_bo_ghi_chu_ban_nhap_giu_trich_dan_khac() -> None:
    text = "# Ch\n\n> **Draft note.** remove\n> second line\n\nBody.\n\n> A real quote.\n"
    assert strip_draft_notes(text) == "# Ch\n\n\nBody.\n\n> A real quote.\n"


def test_chu_thich_bang_chi_khi_dung_truoc_bang() -> None:
    text = "**Table 7.1.** Caption.\n\n| a |\n|---|\n\n**Table A.2.** Also.\n| b |\n\n**Table 7.2.** No table.\n\nText.\n"
    out = captions_to_pandoc(text).splitlines()
    assert out[0] == ": **Table 7.1.** Caption."
    assert out[5] == ": **Table A.2.** Also."
    assert out[8] == "**Table 7.2.** No table."


def test_chu_thich_bang_tach_tieu_de_va_giai_thich_duoi_bang() -> None:
    text = "**Table 7.3.** Recall by size. Values at IoU 0.5; (a) see text.\n\n| a |\n|---|\n| 1 |\nAfter.\n"
    assert captions_to_pandoc(text) == (": **Table 7.3.** Recall by size.\n\n| a |\n|---|\n| 1 |\n\n"
                                        '::: {custom-style="Table Note"}\nValues at IoU 0.5; (a) see text.\n:::\n\nAfter.\n')


def test_tach_muc_cap_hai() -> None:
    text = "# Front\n\n> note\n\n## Abstract\n\nShort.\n\n## List of Abbreviations\n\n| a |\n"
    assert sections(text) == {"Abstract": "Short.\n", "List of Abbreviations": "| a |\n"}


DOC = ('<w:document><w:body><w:p><w:r><w:t>cover</w:t></w:r></w:p>'
       f'<w:p><w:r><w:t>{BREAK_MARK.format("cover")}</w:t></w:r></w:p><w:p><w:r><w:t>abstract</w:t></w:r></w:p>'
       f'<w:p><w:r><w:t>{BREAK_MARK.format("front")}</w:t></w:r></w:p><w:p><w:r><w:t>chapter</w:t></w:r></w:p>'
       f'<w:p><w:r><w:t>{BREAK_MARK.format("body")}</w:t></w:r></w:p><w:p><w:r><w:t>references</w:t></w:r></w:p>'
       '<w:sectPr><w:headerReference r:id="rId9" w:type="default"/><w:pgSz w:w="11906" w:h="16838"/>'
       '<w:pgMar w:top="1440"/><w:pgNumType w:fmt="decimal" w:start="1"/></w:sectPr></w:body></w:document>')


def test_chia_bon_phan_trang_tai_lieu_tham_khao_danh_lai_tu_1() -> None:
    out = split_sections(DOC)
    assert "FLOODEYE" not in out
    cover, front, body, back = out.split("<w:sectPr>")[1:]
    assert "headerReference" not in cover and "<w:titlePg/>" in cover and "pgSz" in cover
    assert 'w:fmt="lowerRoman"' in front and "headerReference" in front
    assert 'w:fmt="decimal" w:start="1"' in body and 'w:fmt="decimal" w:start="1"' in back
    assert out.index("abstract") < out.index('w:fmt="lowerRoman"') < out.index("chapter") < out.index("references")
    assert out.index("chapter") < out.rindex('w:fmt="decimal"', 0, out.index("references")) < out.index("references")


def test_thieu_dau_ngat_phan_thi_bao_loi() -> None:
    with pytest.raises(ValueError):
        split_sections(DOC.replace(BREAK_MARK.format("front"), "x"))


def test_update_fields_dung_thu_tu() -> None:
    settings = '<w:settings x="1"><w:zoom/><w:savePreviewPicture/><w:rsids></w:rsids><w:themeFontLang/></w:settings>'
    out = enable_update_fields(settings)
    assert out.index("<w:savePreviewPicture/>") < out.index("w:updateFields") < out.index("<w:rsids>")
    assert enable_update_fields(out) == out


def test_sua_kieu_chu_giu_cap_de_muc() -> None:
    styles = ('<w:styles><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>'
              '<w:pPr><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:sz w:val="40"/></w:rPr></w:style></w:styles>')
    out = patch_styles(styles)
    heading = out[out.index('w:styleId="Heading1"'):out.index("</w:style>")]
    assert "<w:pageBreakBefore/>" in heading and '<w:outlineLvl w:val="0"/>' in heading and 'w:val="40"' not in heading
    assert 'w:styleId="Compact"' in out and 'w:styleId="FrontHeading"' in out


def test_bo_ten_file_noi_bo_trong_ngoac() -> None:
    assert strip_file_refs("a (`flood.md`).\n") == "a.\n"
    assert strip_file_refs("b (Table 7.3; `flood.md`) x\n") == "b (Table 7.3) x\n"
    assert strip_file_refs("c (0.03, `rq3_x.md`, **simulation**)\n") == "c (0.03, **simulation**)\n"
    assert strip_file_refs("> **Draft note.** `docs/x.md`\n") == "> **Draft note.** `docs/x.md`\n"
    assert strip_file_refs("d (`tools/demo_panels.py`; Section 5.6)\n") == "d (Section 5.6)\n"
    assert strip_file_refs("e (`runs/qa/pytest.txt`).\n") == "e.\n"
    assert strip_file_refs("f (`configs/devices/`, `rq2_t4.md`)\n") == "f\n"
    assert strip_file_refs("g `edge` (`--config`)\n") == "g `edge` (`--config`)\n"
    with pytest.raises(ValueError):
        strip_file_refs("see `flood.md` for details\n")


def para(style: str, text: str) -> str:
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'


def test_tham_chieu_cheo_kem_so_trang() -> None:
    doc = ("<w:body>" + para("Heading3", "7.1.4 Altitude") + para("Heading2", "A.5 Decisions") + para("TableCaption", "Table 7.10. Downscaling") +
           para("BodyText", "As Table 7.10 shows, and Table 7.10 again (Chapter 7, Section 7.1.4). Table 9.9 is missing. Section A.5.") +
           para("Compact", "Table 7.10") +
           para("ListItem", "Section 7.1.4 in a list") +
           "</w:body>")
    out, added, missing = add_page_references(doc)
    assert (added, missing) == (3, 1)
    assert 'w:name="_FE_SecA_5"' in out and "PAGEREF _FE_SecA_5" not in out
    assert out.count('w:name="_FE_Tab7_10"') == 1 and out.count('w:name="_FE_Sec7_1_4"') == 1
    body = out[out.index('w:val="BodyText"'):out.index('w:val="Compact"')]
    assert body.count("PAGEREF _FE_Tab7_10") == 1 and "PAGEREF _FE_Sec7_1_4" in body
    assert body.index("Table 7.10") < body.index(" (p. ") < body.index("PAGEREF _FE_Tab7_10")
    assert ", p. " in body[body.index("Section 7.1.4"):]  # trong ngoặc thì không mở ngoặc lồng
    cell, item = out.split('w:val="Compact"')[1].split('w:val="ListItem"')
    assert "PAGEREF" not in cell and "PAGEREF _FE_Sec7_1_4" in item


def test_dong_danh_sach_doi_kieu_o_bang_giu() -> None:
    item = para("Compact", "x").replace("</w:pPr>", "<w:numPr></w:numPr></w:pPr>").replace('"Compact"/>', '"Compact" />')
    out = restyle_list_items("<w:body>" + item + para("Compact", "cell") + "</w:body>")
    assert out.count('w:val="ListItem"') == 1 and out.count('w:val="Compact"') == 1


def test_danh_muc_phu_luc_tu_dung(tmp_path) -> None:
    for i, name in enumerate(APPENDICES):
        (tmp_path / name).write_text(f"# Appendix {'ABCDEFGH'[i]}. Title {i}\n\nBody\n", encoding="utf-8")
    out = appendix_list(tmp_path)
    assert out.count("AppendixList") == len(APPENDICES) and "PAGEREF _FE_AppC" in out and "Appendix B. Title 1" in out
    (tmp_path / APPENDICES[0]).write_text("# Labelling\n", encoding="utf-8")
    with pytest.raises(ValueError):
        appendix_list(tmp_path)


def test_split_figure_captions_keeps_first_sentence_as_title() -> None:
    line = "![**Figure 4.2.** Batched tiling. (a) IoU 0.6 at 3 m. (b) More.](figures/f.png){width=100%}\n"
    assert split_figure_captions(line) == ('![**Figure 4.2.** Batched tiling.](figures/f.png){width=100%}\n\n'
                                           '::: {custom-style="Figure Note"}\n(a\\) IoU 0.6 at 3 m. (b) More.\n:::\n')
    short = "![**Figure 3.1.** Two-sided architecture.](f.png)\n"
    assert split_figure_captions(short) == short
    assert split_figure_captions("Text. More text.\n") == "Text. More text.\n"


def test_de_muc_chuong_hai_dong() -> None:
    h1 = '<w:p><w:pPr><w:pStyle w:val="Heading1" /></w:pPr><w:r><w:t xml:space="preserve">Chapter 7. Results</w:t></w:r></w:p>'
    assert two_line_chapter_headings(h1) == ('<w:p><w:pPr><w:pStyle w:val="Heading1" /></w:pPr><w:r><w:t xml:space="preserve">'
                                             'Chapter 7</w:t><w:br/><w:t xml:space="preserve">Results</w:t></w:r></w:p>')
    other = h1.replace("Chapter 7. Results", "Appendix B. Reproducing")
    assert two_line_chapter_headings(other) == other
    body = h1.replace("Heading1", "BodyText")
    assert two_line_chapter_headings(body) == body
