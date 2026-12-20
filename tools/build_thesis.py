"""Dựng quyển tiếng Anh (`docs/thesis/*.md`) thành một file Word theo mẫu MSE của FPT University.

Các bước:
1. Dựng file tham chiếu (reference.docx) từ file mặc định của pandoc: khổ A4, lề trên dưới 2,54 cm, trái 3,0 cm,
   phải 2,8 cm; Times New Roman 12, giãn dòng 1,5, không lùi đầu dòng, cách 12 pt trước đoạn; chương sang trang mới;
   chân trang có số trang. Bảng và mã lệnh dùng chữ nhỏ hơn, giãn dòng đơn để vừa trang.
2. Ghép Markdown theo thứ tự của mẫu: hai trang bìa, trang tên đề tài và tóm tắt, lời cảm ơn, mục lục, danh mục
   bảng, danh mục hình, bảng viết tắt, chương 1–8, tài liệu tham khảo, phụ lục. Bỏ ghi chú bản nháp (đoạn trích dẫn
   mở đầu bằng "Draft note"); dòng "**Table N.M.** …" đứng trước một bảng thành chú thích bảng, để danh mục bảng
   tự sinh được; chú thích hình chỉ giữ câu đầu làm tiêu đề cho danh mục hình, phần giải thích thành đoạn "Figure
   Note" ngay dưới. Các dấu [PENDING …], [FIGURE] vẫn giữ để người đọc bản nháp thấy.
3. Chạy pandoc với trích dẫn APA (citeproc, `references.bib`, `apa.csl`).
4. Chia bốn phần trang: bìa không số trang, phần đầu số La Mã (i, ii…), chương 1–8 số Ả Rập từ 1, tài liệu tham khảo
   và phụ lục đánh lại từ 1 (hướng dẫn trình bày của FSB); số trang ở góc phải chân trang.
5. Tham chiếu chéo kèm số trang (hướng dẫn trình bày: nhắc mục, bảng, hình ở trang khác phải kèm số trang): mỗi chú
   thích bảng, hình và đề mục được gắn bookmark; lần nhắc đầu tiên trong mỗi đoạn tới "Table 7.10", "Figure 7.1",
   "Section 7.1.4" được thêm "(p. N)" bằng trường PAGEREF. Tham chiếu vào phụ lục (Appendix B, Section A.5) không thêm,
   vì phụ lục đánh số trang lại từ 1 nên "p. 3" dễ đọc nhầm thành trang của chương. Bật cập nhật trường khi mở để Word điền
   mục lục, các danh mục và số trang (Word hỏi một lần khi mở file). Đề mục chương hai dòng như mẫu ("Chapter 1", xuống
   dòng, tên chương).

Tên file kết quả nội bộ (`flood.md`…) trong ngoặc ở các chương bị bỏ khi dựng: người đọc quyển không có các file
này; nguồn của từng bảng nằm ở phụ lục B. Bản Markdown trong `docs/thesis/` vẫn giữ để kiểm số.

Ví dụ:
    .venv/bin/python tools/build_thesis.py --config configs/thesis.yaml
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from shared.config import parse_args_with_config

THESIS = Path("docs/thesis")
CHAPTERS = ["ch1_introduction.md", "ch2_background.md", "ch3_requirements_architecture.md", "ch4_methods.md",
            "ch5_implementation_qa.md", "ch6_data_setup.md", "ch7_results.md", "ch8_conclusion.md"]
APPENDICES = ["appendix_a_labeling.md", "appendix_b_reproduction.md", "appendix_c_tests.md", "appendix_d_results.md",
              "appendix_e_design.md"]
# Mục tuỳ chọn cuối quyển theo mẫu, sau phụ lục
COPYRIGHT = "copyright_acknowledgements.md"
BREAK_MARK = "FLOODEYE-SECTION-BREAK-{}"
# Tên file hoặc thư mục nội bộ trong dấu `…`: đuôi file thường gặp, hoặc đường dẫn bắt đầu bằng một thư mục của kho
FILE_REF = re.compile(r"`(?:[\w./<>-]+\.(?:md|csv|py|yaml|yml|json|jsonl|xml|txt|sh|ipynb|png)|(?:runs|configs|scripts|tools|docs|notebooks|training|data)/[^`\s]+)`")
TABLE_CAPTION = re.compile(r"^\*\*Table [A-Z\d]+\.\d+\.\*\*")
# Dòng hình: ![**Figure N.M.** Tiêu đề. Giải thích…](đường dẫn){thuộc tính}
FIGURE_LINE = re.compile(r"^!\[(\*\*Figure [A-Z\d]+\.\d+\.\*\* )(.*)\]\(([^()\s]+)\)(\{[^}]*\})?\s*$")

# Lề theo hướng dẫn trình bày (twip: 1 cm = 567 twip); khổ A4.
PAGE = '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1587" w:bottom="1440" w:left="1701" ' \
       'w:header="709" w:footer="709" w:gutter="0"/>'


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--title", required=True, help="Tên đề tài tiếng Anh (trang bìa)")
    parser.add_argument("--author", required=True)
    parser.add_argument("--supervisor", required=True)
    parser.add_argument("--year", required=True, help="Năm bảo vệ (trang bìa)")
    parser.add_argument("--degree", default="Master of Software Engineering")
    parser.add_argument("--output", type=Path, default=Path("runs/thesis/FloodEye_thesis.docx"))
    parser.add_argument("--pandoc", default=None, help="Đường dẫn pandoc (mặc định tìm trong PATH rồi ~/.local/bin)")
    parser.add_argument("--keep-draft-notes", action="store_true", help="Giữ ghi chú bản nháp trong file Word")
    parser.add_argument("--keep-markdown", action="store_true", help="Ghi thêm bản Markdown đã ghép cạnh file Word")
    return parser


# ---------- Ghép Markdown ----------

def strip_draft_notes(text: str) -> str:
    """Bỏ các đoạn trích dẫn (dòng bắt đầu bằng ">") có chữ "Draft note"; đoạn trích dẫn khác giữ nguyên."""
    out, block = [], []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith(">"):
            block.append(line)
            continue
        if block:
            if "Draft note" not in "\n".join(block):
                out.extend(block)
            block = []
        out.append(line)
    return "\n".join(out[:-1]).lstrip("\n") + "\n"


def captions_to_pandoc(text: str) -> str:
    """Dòng "**Table N.M.** …" mà dòng không trống kế tiếp là bảng thì thành chú thích bảng của pandoc (": …").

    Chú thích chỉ giữ câu đầu (tiêu đề ngắn, vào danh mục bảng); phần còn lại thành đoạn "Table Note" ngay dưới bảng.
    """
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        nxt = next((later for later in lines[i + 1:] if later.strip()), "")
        if not (TABLE_CAPTION.match(line) and nxt.lstrip().startswith("|")):
            out.append(line)
            i += 1
            continue
        label = TABLE_CAPTION.match(line).group(0)
        title, sep, note = line[len(label):].strip().partition(". ")
        out.append(f": {label} {title}{'.' if sep else ''}")
        i += 1
        while not lines[i].lstrip().startswith("|"):  # dòng trống giữa chú thích và bảng
            out.append(lines[i])
            i += 1
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            out.append(lines[i])
            i += 1
        note = re.sub(r"^(\(?[A-Za-z0-9]{1,2})([.)])(\s)", r"\1\\\2\3", note.strip())
        if note:
            out += ["", '::: {custom-style="Table Note"}', note, ":::", ""]
    return "\n".join(out) + "\n"


def split_figure_captions(text: str) -> str:
    """Chú thích hình chỉ giữ câu đầu (tiêu đề ngắn, vào danh mục hình); phần còn lại thành đoạn kiểu "Figure Note".

    Câu đầu kết thúc ở dấu chấm đầu tiên theo sau là khoảng trắng (số thập phân như 0.6 không bị cắt).
    """
    out = []
    for line in text.splitlines():
        m = FIGURE_LINE.match(line)
        if m:
            label, caption, src, attrs = m.group(1), m.group(2), m.group(3), m.group(4) or ""
            title, sep, note = caption.partition(". ")
            line = f"![{label}{title}{'.' if sep else ''}]({src}){attrs}"
            # "(a) …" ở đầu đoạn thì pandoc hiểu là danh sách đánh số: thoát dấu ngoặc đóng
            note = re.sub(r"^(\(?[A-Za-z0-9]{1,2})([.)])(\s)", r"\1\\\2\3", note.strip())
            if note:
                line += f'\n\n::: {{custom-style="Figure Note"}}\n{note}\n:::'
        out.append(line)
    return "\n".join(out) + "\n"


def strip_file_refs(text: str) -> str:
    """Bỏ tên file nội bộ (`x.md`) khỏi phần trong ngoặc; ngoặc chỉ còn tên file thì bỏ cả ngoặc. Dòng trích dẫn giữ."""
    def clean(m: re.Match[str]) -> str:
        inner = FILE_REF.sub("", m.group(2))
        inner = re.sub(r"^[\s,;]+|[\s,;]+$", "", re.sub(r"\s*([,;])(?:\s*[,;])+", r"\1", inner))
        inner = re.sub(r";\s*;|,\s*,", ";", inner)
        return f"{m.group(1)}({inner})" if inner else ""
    out = []
    for line in text.splitlines():
        if not line.lstrip().startswith(">") and FILE_REF.search(line):
            line = re.sub(r"(\s?)\(((?:[^()]|\([^()]*\))*)\)", lambda m: clean(m) if FILE_REF.search(m.group(2)) else m.group(0), line)
            if FILE_REF.search(line):
                raise ValueError(f"Tên file nội bộ ngoài ngoặc, sửa tay trong chương: {line[:120]}")
        out.append(line)
    return "\n".join(out) + "\n"


def sections(text: str) -> dict[str, str]:
    """Tách một file theo tiêu đề cấp 2 ("## Abstract") → {tên mục: nội dung không kèm tiêu đề}."""
    found: dict[str, str] = {}
    for part in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
        name, _, body = part.partition("\n")
        found[name.strip()] = body.strip() + "\n"
    return found


def raw(xml: str) -> str:
    return f"\n```{{=openxml}}\n{xml}\n```\n"


def styled(style: str, text: str) -> str:
    return f'\n::: {{custom-style="{style}"}}\n{text}\n:::\n'


def page_break() -> str:
    return raw('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')


def field_block(title: str, instruction: str, style: str = "Front Heading") -> str:
    """Tiêu đề phần đầu cùng một trường TOC rỗng; Word điền khi cập nhật trường."""
    return styled(style, title) + raw(
        '<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
        f'<w:r><w:instrText xml:space="preserve">{instruction}</w:instrText></w:r>'
        '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        '<w:r><w:t>Right-click and choose Update Field.</w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')


def appendix_list(thesis_dir: Path) -> str:
    """Danh mục phụ lục tự dựng (tên lấy từ dòng đầu mỗi phụ lục, số trang bằng PAGEREF tới bookmark của đề mục).
    Trường TOC giới hạn bằng bookmark (\\b) không được mọi trình đọc hỗ trợ: LibreOffice liệt kê cả các chương."""
    rows = []
    for name in APPENDICES:
        title = (thesis_dir / name).read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        letter = re.match(r"Appendix ([A-Z])\.", title)
        if letter is None:
            raise ValueError(f"Dòng đầu của {name} phải là '# Appendix X. …'")
        title = title.replace("&", "&amp;").replace("<", "&lt;")
        rows.append('<w:p><w:pPr><w:pStyle w:val="AppendixList"/></w:pPr>'
                    f'<w:r><w:t xml:space="preserve">{title}</w:t></w:r><w:r><w:tab/></w:r>'
                    '<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
                    f'<w:r><w:instrText xml:space="preserve"> PAGEREF {target_name("Appendix", letter.group(1))} \\h </w:instrText></w:r>'
                    '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>?</w:t></w:r>'
                    '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')
    return "".join(rows)


def xml_escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cover_line(text: str, before: int = 0, style: str = "Cover", bold: bool = False) -> str:
    """Một dòng trang bìa (XML thô, nên "1. …" không bị pandoc biến thành danh sách); `before` là khoảng cách phía trên
    (twip), để các khối trải đều trang như mẫu."""
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return (f'<w:p><w:pPr><w:pStyle w:val="{style.replace(" ", "")}"/><w:spacing w:before="{before}"/></w:pPr>'
            f'<w:r>{rpr}<w:t xml:space="preserve">{xml_escape(text)}</w:t></w:r></w:p>')


def cover(args: argparse.Namespace, with_supervisor: bool) -> str:
    """Trang bìa theo mẫu Thesis_Template_MSE và đồ án mẫu: hai dòng bộ và trường in đậm, các khối còn lại chữ thường,
    trải từ đầu tới cuối trang (tên đề tài khoảng 1/4 trang, bản quyền ở đáy). Trang thứ hai thêm người hướng dẫn nên
    khoảng cách nhỏ hơn để vẫn vừa một trang."""
    gap = [1400, 1400, 1300, 1100, 900, 1500] if with_supervisor else [2000, 1700, 1500, 1500, 0, 1900]
    lines = [cover_line("MINISTRY OF EDUCATION AND TRAINING", bold=True), cover_line("FPT UNIVERSITY", bold=True),
             cover_line(args.title, gap[0], "Cover Title"), cover_line("by", gap[1]), cover_line(args.author, gap[2]),
             cover_line("A thesis submitted in conformity with the requirements", gap[3]),
             cover_line(f"for the degree of {args.degree}")]
    if with_supervisor:
        lines += [cover_line("Supervisor:", gap[4]), cover_line(f"1. {args.supervisor}")]
    lines.append(cover_line(f"© Copyright by {args.author} {args.year}", gap[5]))
    return raw("".join(lines))


def assemble(args: argparse.Namespace, thesis_dir: Path = THESIS) -> str:
    def load(name: str) -> str:
        text = (thesis_dir / name).read_text(encoding="utf-8")
        text = text if args.keep_draft_notes else strip_draft_notes(text)
        if name != "appendix_b_reproduction.md":  # phụ lục B là bảng nguồn, giữ tên file
            text = strip_file_refs(text)
        return captions_to_pandoc(split_figure_captions(text))

    front = sections(load("front_matter.md"))
    parts = [cover(args, with_supervisor=False), page_break(), cover(args, with_supervisor=True),
             raw(f'<w:p><w:r><w:t>{BREAK_MARK.format("cover")}</w:t></w:r></w:p>')]
    parts.append(styled("Cover Title", args.title) + styled("Cover", f"{args.author}") +
                 styled("Cover", f"Degree {args.degree}") + styled("Cover", "FPT University") + styled("Cover", args.year))
    parts.append(styled("Abstract Title", "Abstract") + styled("Abstract Text", front["Abstract"]))
    parts.append(styled("Front Heading", "Acknowledgments") + "\n" + front["Acknowledgments"])
    parts.append(field_block("Table of Contents", 'TOC \\o "1-3" \\h \\z \\u \\t "Abstract Title,1,Front Heading,1"',
                             style="TOC Title"))
    parts.append(field_block("List of Tables", 'TOC \\h \\z \\t "Table Caption,1"'))
    parts.append(field_block("List of Figures", 'TOC \\h \\z \\t "Image Caption,1"'))
    parts.append(styled("Front Heading", "List of Appendices") + raw(appendix_list(thesis_dir)))
    parts.append(styled("Front Heading", "List of Abbreviations") + "\n" + front["List of Abbreviations"])
    parts.append(raw(f'<w:p><w:r><w:t>{BREAK_MARK.format("front")}</w:t></w:r></w:p>'))
    parts += [load(name) for name in CHAPTERS]
    parts.append(raw(f'<w:p><w:r><w:t>{BREAK_MARK.format("body")}</w:t></w:r></w:p>'))
    parts.append("\n# References\n\n::: {#refs}\n:::\n")
    parts += [load(name) for name in APPENDICES]
    parts.append(load(COPYRIGHT))
    return "\n".join(parts)


# ---------- File tham chiếu ----------

STYLE_PATCHES = {
    # styleId: (pPr thêm vào, rPr thêm vào)
    "Normal": ('<w:spacing w:before="240" w:after="0" w:line="360" w:lineRule="auto"/><w:jc w:val="both"/>',
               '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" '
               'w:cs="Times New Roman"/><w:sz w:val="24"/><w:szCs w:val="24"/>'),
    "BodyText": ('<w:spacing w:before="240" w:after="0" w:line="360" w:lineRule="auto"/>', ""),
    "FirstParagraph": ('<w:spacing w:before="240" w:after="0" w:line="360" w:lineRule="auto"/>', ""),
    "Compact": ('<w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/>',
                '<w:sz w:val="20"/><w:szCs w:val="20"/>'),
    # Khối mã căn trái: căn đều làm giãn từng dòng kết thúc bằng ngắt dòng
    "SourceCode": ('<w:spacing w:before="120" w:after="120" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/>', ""),
    "VerbatimChar": ("", '<w:sz w:val="20"/><w:szCs w:val="20"/>'),
    # Căn giữa như mẫu và đồ án mẫu ("Chapter 1" / tên chương); không căn đều vì ngắt dòng làm giãn dòng đầu
    "Heading1": ('<w:keepNext/><w:pageBreakBefore/><w:spacing w:before="0" w:after="240"/><w:jc w:val="center"/>'
                 '<w:outlineLvl w:val="0"/>',
                 '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
                 '<w:b/><w:color w:val="000000"/><w:sz w:val="32"/><w:szCs w:val="32"/>'),
    "Heading2": ('<w:keepNext/><w:spacing w:before="360" w:after="120"/><w:outlineLvl w:val="1"/>',
                 '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
                 '<w:b/><w:color w:val="000000"/><w:sz w:val="28"/><w:szCs w:val="28"/>'),
    "Heading3": ('<w:keepNext/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="2"/>',
                 '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
                 '<w:b/><w:i w:val="0"/><w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/>'),
    "TableCaption": ('<w:keepNext/><w:spacing w:before="240" w:after="120" w:line="240" w:lineRule="auto"/>'
                     '<w:jc w:val="left"/>', '<w:i w:val="0"/><w:sz w:val="22"/><w:szCs w:val="22"/>'),
    # Tiêu đề hình sát đoạn giải thích "Figure Note" ngay dưới, và không tách trang khỏi nó
    "ImageCaption": ('<w:keepNext/><w:spacing w:before="0" w:after="0" w:line="360" w:lineRule="auto"/><w:jc w:val="both"/>',
                     '<w:i/>'),
    "Bibliography": ('<w:spacing w:before="120" w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="567" '
                     'w:hanging="567"/><w:jc w:val="left"/>', ""),
}

NEW_STYLES = [
    # (styleId, tên, pPr, rPr)
    ("Cover", "Cover", '<w:spacing w:before="0" w:after="0" w:line="360" w:lineRule="auto"/><w:jc w:val="center"/>',
     '<w:sz w:val="26"/><w:szCs w:val="26"/>'),
    ("CoverTitle", "Cover Title", '<w:spacing w:before="240" w:after="240"/><w:jc w:val="center"/>',
     '<w:sz w:val="36"/><w:szCs w:val="36"/>'),
    ("FrontHeading", "Front Heading", '<w:keepNext/><w:pageBreakBefore/><w:spacing w:before="0" w:after="240"/>'
     '<w:jc w:val="center"/>', '<w:b/><w:sz w:val="32"/><w:szCs w:val="32"/>'),
    # Tiêu đề của chính mục lục: như "Front Heading" nhưng không vào mục lục
    ("TOCTitle", "TOC Title", '<w:keepNext/><w:pageBreakBefore/><w:spacing w:before="0" w:after="240"/>'
     '<w:jc w:val="center"/>', '<w:b/><w:sz w:val="32"/><w:szCs w:val="32"/>'),
    ("AbstractTitle", "Abstract Title", '<w:keepNext/><w:spacing w:before="480" w:after="240"/><w:jc w:val="center"/>',
     '<w:b/><w:sz w:val="32"/><w:szCs w:val="32"/>'),
    # Dòng danh sách: pandoc gán "Compact" cho danh sách liền, trùng kiểu ô bảng (chữ 10); đổi sang kiểu này khi hậu xử lý
    ("ListItem", "List Item", '<w:spacing w:before="60" w:after="0" w:line="360" w:lineRule="auto"/><w:jc w:val="both"/>', ""),
    ("AppendixList", "Appendix List", '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8618"/></w:tabs>'
     '<w:spacing w:before="120" w:after="0" w:line="360" w:lineRule="auto"/><w:jc w:val="left"/>', ""),
    # Phần giải thích dưới chú thích hình (tiêu đề ngắn ở "Image Caption" mới vào danh mục hình)
    ("FigureNote", "Figure Note", '<w:spacing w:before="0" w:after="120" w:line="360" w:lineRule="auto"/><w:jc w:val="both"/>',
     '<w:i/>'),
    # Phần giải thích dưới bảng (tiêu đề ngắn ở "Table Caption" mới vào danh mục bảng)
    ("TableNote", "Table Note", '<w:spacing w:before="60" w:after="120" w:line="240" w:lineRule="auto"/><w:jc w:val="both"/>',
     '<w:sz w:val="22"/><w:szCs w:val="22"/>'),
    ("AbstractText", "Abstract Text", '<w:spacing w:before="240" w:after="0" w:line="480" w:lineRule="auto"/>', ""),
]


def patch_styles(xml: str) -> str:
    """Sửa kiểu chữ trong styles.xml của file tham chiếu mặc định của pandoc."""
    for style_id, (ppr, rpr) in STYLE_PATCHES.items():
        m = re.search(rf'<w:style [^>]*w:styleId="{style_id}"[^>]*>.*?</w:style>', xml, flags=re.DOTALL)
        if m is None:
            body = f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{style_id}"><w:name w:val="{style_id}"/>' \
                   f'<w:basedOn w:val="Normal"/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>'
            xml = xml.replace("</w:styles>", body + "</w:styles>")
            continue
        style = m.group(0)
        style = re.sub(r"<w:pPr>.*?</w:pPr>|<w:pPr/>", "", style, flags=re.DOTALL)
        style = re.sub(r"<w:rPr>.*?</w:rPr>|<w:rPr/>", "", style, flags=re.DOTALL)
        style = style.replace("</w:style>", f"<w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>")
        xml = xml.replace(m.group(0), style)
    for style_id, name, ppr, rpr in NEW_STYLES:
        xml = xml.replace("</w:styles>", f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{style_id}">'
                          f'<w:name w:val="{name}"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr>{ppr}</w:pPr>'
                          f'<w:rPr>{rpr}</w:rPr></w:style></w:styles>')
    return xml


# Số trang ở đầu trang, bên phải, như mẫu Word và đồ án mẫu (hướng dẫn trình bày chỉ ghi "bên phải của trang")
HEADER = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
          '<w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
          '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>'
          '<w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:hdr>')
HEADER_REL = ('<Relationship Id="rIdFloodEyeHeader" '
              'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>')
HEADER_TYPE = ('<Override PartName="/word/header1.xml" '
               'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>')
BODY_SECT = (f'<w:sectPr><w:headerReference w:type="default" r:id="rIdFloodEyeHeader"/>{PAGE}'
             '<w:pgNumType w:fmt="decimal" w:start="1"/><w:cols w:space="720"/></w:sectPr>')


def rewrite_zip(src: Path, dst: Path, edits: dict[str, str]) -> None:
    """Chép một file docx (zip), thay hoặc thêm các phần trong edits."""
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename not in edits:
                zout.writestr(item, zin.read(item.filename))
        for name, text in edits.items():
            zout.writestr(name, text)


def make_reference(pandoc: str, dst: Path) -> None:
    default = dst.with_name("pandoc_default.docx")
    subprocess.run([pandoc, "-o", str(default), "--print-default-data-file", "reference.docx"], check=True)
    with zipfile.ZipFile(default) as z:
        styles = z.read("word/styles.xml").decode("utf-8")
        document = z.read("word/document.xml").decode("utf-8")
        rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
        types = z.read("[Content_Types].xml").decode("utf-8")
    document = re.sub(r"<w:sectPr\b.*?</w:sectPr>", BODY_SECT, document, flags=re.DOTALL)
    if 'xmlns:r=' not in document:
        document = document.replace("<w:document ", '<w:document xmlns:r="http://schemas.openxmlformats.org/'
                                    'officeDocument/2006/relationships" ', 1)
    rewrite_zip(default, dst, {
        "word/styles.xml": patch_styles(styles),
        "word/document.xml": document,
        "word/header1.xml": HEADER,
        "word/_rels/document.xml.rels": rels.replace("</Relationships>", HEADER_REL + "</Relationships>"),
        "[Content_Types].xml": types.replace("</Types>", HEADER_TYPE + "</Types>"),
    })
    default.unlink()


# ---------- Hậu xử lý file Word ----------

def split_sections(document: str) -> str:
    """Thay ba đoạn đánh dấu bằng ngắt phần: bìa không số trang, phần đầu số La Mã, chương 1–8 số từ 1; phần cuối
    (tài liệu tham khảo, phụ lục) giữ sectPr cuối, cũng bắt đầu lại từ 1."""
    last = re.findall(r"<w:sectPr\b.*?</w:sectPr>", document, flags=re.DOTALL)
    if not last:
        raise ValueError("Không thấy sectPr cuối trong document.xml (file tham chiếu sai?)")
    body = last[-1]
    page = "".join(re.findall(r"<w:pgSz[^>]*/>|<w:pgMar[^>]*/>", body))
    front = re.sub(r"<w:pgNumType[^>]*/>", '<w:pgNumType w:fmt="lowerRoman" w:start="1"/>', body)
    sections_xml = {"cover": f'<w:sectPr>{page}<w:titlePg/></w:sectPr>', "front": front, "body": body}
    for name, sect in sections_xml.items():
        mark = re.compile(rf"<w:p>(?:(?!</w:p>).)*?{BREAK_MARK.format(name)}.*?</w:p>", flags=re.DOTALL)
        if not mark.search(document):
            raise ValueError(f"Không thấy đoạn đánh dấu {BREAK_MARK.format(name)}")
        document = mark.sub(f"<w:p><w:pPr>{sect}</w:pPr></w:p>", document, count=1)
    return document


# ---------- Tham chiếu chéo kèm số trang ----------

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", flags=re.DOTALL)
RUN = re.compile(r'<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?<w:t(?: xml:space="preserve")?>([^<]*)</w:t></w:r>', flags=re.DOTALL)
REFERENCE = re.compile(r"\b(Tables?|Figures?|Sections?|Appendix)\s+([A-Z](?:\.\d+)+|\d+(?:\.\d+)+|[A-Z])\b")
TARGET_KIND = {"Table": "Tab", "Figure": "Fig", "Section": "Sec", "Appendix": "App"}
NO_PAGE_REF_STYLES = re.compile(r'w:pStyle w:val="(?:Heading\d|TableCaption|ImageCaption|Caption|Bibliography|Cover\w*|'
                                r'Abstract\w*|FrontHeading|AppendixList|SourceCode|TOC\w*)"')


def text_of(paragraph: str) -> str:
    return "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", paragraph))


def target_name(kind: str, number: str) -> str:
    return f"_FE_{TARGET_KIND[kind.rstrip('s')]}{number.replace('.', '_')}"


def add_bookmarks(document: str) -> tuple[str, set[str]]:
    """Bookmark cho chú thích "Table 7.10." / "Figure 7.1." và đề mục "7.1.4 …" / "Appendix B. …"."""
    names: set[str] = set()
    counter = iter(range(980000, 989999))

    def mark(m: re.Match[str]) -> str:
        p = m.group(0)
        style = re.search(r'w:pStyle w:val="([^"]+)"', p)
        text = text_of(p).strip()
        name = None
        if style and style.group(1) in ("TableCaption", "ImageCaption", "Caption"):
            c = re.match(r"(Table|Figure) ([A-Z]?\d*(?:\.\d+)+)\.", text)
            name = c and target_name(c.group(1), c.group(2))
        elif style and style.group(1).startswith("Heading"):
            c = re.match(r"(?:Appendix ([A-Z])\.|((?:[A-Z]|\d+)(?:\.\d+)+)\s)", text)
            name = c and (target_name("Appendix", c.group(1)) if c.group(1) else target_name("Section", c.group(2)))
        if not name or name in names:
            return p
        names.add(name)
        i = next(counter)
        at = p.index("</w:pPr>") + len("</w:pPr>") if "</w:pPr>" in p else p.index(">") + 1
        return p[:at] + f'<w:bookmarkStart w:id="{i}" w:name="{name}"/><w:bookmarkEnd w:id="{i}"/>' + p[at:]

    return PARA.sub(mark, document), names


def page_ref_runs(rpr: str, name: str, inside_parentheses: bool) -> str:
    def t(text: str) -> str:
        return f'<w:r>{rpr}<w:t xml:space="preserve">{text}</w:t></w:r>'
    field = ('<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
             f'<w:r><w:instrText xml:space="preserve"> PAGEREF {name} \\h </w:instrText></w:r>'
             f'<w:r><w:fldChar w:fldCharType="separate"/></w:r>{t("?")}<w:r><w:fldChar w:fldCharType="end"/></w:r>')
    return t(", p. ") + field if inside_parentheses else t(" (p. ") + field + t(")")


def restyle_list_items(document: str) -> str:
    """Dòng danh sách liền (kiểu Compact có numPr) đổi sang kiểu List Item, cỡ chữ như thân bài; ô bảng giữ Compact."""
    return PARA.sub(lambda m: re.sub(r'<w:pStyle w:val="Compact"\s*/>', '<w:pStyle w:val="ListItem"/>', m.group(0))
                    if "<w:numPr>" in m.group(0) else m.group(0), document)


def add_page_references(document: str) -> tuple[str, int, int]:
    """Thêm số trang sau lần nhắc đầu tiên của mỗi bảng, hình, mục, phụ lục trong một đoạn văn. Trả về số chỗ đã thêm
    và số chỗ không tìm thấy đích (ví dụ tham chiếu tới một bảng chưa có)."""
    document, names = add_bookmarks(document)
    added = missing = 0

    def paragraph(m: re.Match[str]) -> str:
        nonlocal added, missing
        p = m.group(0)
        # "Compact" là cả ô bảng lẫn dòng danh sách liền; dòng danh sách có numPr thì vẫn thêm số trang
        if NO_PAGE_REF_STYLES.search(p) or 'w:val="Compact"' in p:
            return p
        seen: set[str] = set()
        before = ""

        def run(r: re.Match[str]) -> str:
            nonlocal added, missing, before
            rpr, text = r.group(1) or "", r.group(2)
            pieces, last = [], 0
            for ref in REFERENCE.finditer(text):
                name = target_name(ref.group(1), ref.group(2))
                if name in seen or re.match(r"[A-Z]", ref.group(2)):  # phụ lục đánh số trang lại từ 1: số trang dễ nhầm
                    continue
                if name not in names:
                    missing += 1
                    continue
                seen.add(name)
                upto = before + text[:ref.end()]
                pieces.append(f'<w:r>{rpr}<w:t xml:space="preserve">{text[last:ref.end()]}</w:t></w:r>')
                pieces.append(page_ref_runs(rpr, name, upto.count("(") > upto.count(")")))
                last = ref.end()
                added += 1
            before += text
            if not pieces:
                return r.group(0)
            return "".join(pieces) + (f'<w:r>{rpr}<w:t xml:space="preserve">{text[last:]}</w:t></w:r>' if text[last:] else "")

        return RUN.sub(run, p)

    return PARA.sub(paragraph, document), added, missing


# Phần tử đứng sau updateFields trong CT_Settings; Word báo file hỏng nếu sai thứ tự.
AFTER_UPDATE_FIELDS = re.compile(r"<(?:w:hdrShapeDefaults|w:footnotePr|w:endnotePr|w:compat|w:docVars|w:rsids|m:mathPr|"
                                 r"w:attachedSchema|w:themeFontLang|w:clrSchemeMapping|w:doNotIncludeSubdocsInStats|"
                                 r"w:doNotAutoCompressPictures|w:forceUpgrade|w:captions|w:readModeInkLockDown|"
                                 r"w:smartTagType|sl:schemaLibrary|w:shapeDefaults|w:doNotEmbedSmartTags|"
                                 r"w:decimalSymbol|w:listSeparator)\b")


def enable_update_fields(settings: str) -> str:
    """Thêm updateFields đúng chỗ trong thứ tự của CT_Settings để Word điền mục lục khi mở file."""
    if "w:updateFields" in settings:
        return settings
    tag = '<w:updateFields w:val="true"/>'
    m = AFTER_UPDATE_FIELDS.search(settings)
    if m:
        return settings[:m.start()] + tag + settings[m.start():]
    return settings.replace("</w:settings>", tag + "</w:settings>")


CHAPTER_HEADING = re.compile(r'(<w:pStyle w:val="Heading1" ?/>(?:(?!</w:p>).)*?<w:t xml:space="preserve">)Chapter (\d+)\. ', re.DOTALL)


def two_line_chapter_headings(document: str) -> str:
    """Đề mục chương theo mẫu: "Chapter 1" một dòng, tên chương dòng dưới (ngắt dòng trong cùng đoạn Heading 1)."""
    return CHAPTER_HEADING.sub(r'\1Chapter \2</w:t><w:br/><w:t xml:space="preserve">', document)


def postprocess(docx: Path) -> None:
    tmp = docx.with_suffix(".tmp.docx")
    with zipfile.ZipFile(docx) as z:
        document = z.read("word/document.xml").decode("utf-8")
        settings = z.read("word/settings.xml").decode("utf-8")
    document, added, missing = add_page_references(restyle_list_items(split_sections(document)))
    document = two_line_chapter_headings(document)
    print(f"Tham chiếu chéo: thêm số trang ở {added} chỗ, {missing} chỗ không thấy đích")
    rewrite_zip(docx, tmp, {"word/document.xml": document,
                            "word/settings.xml": enable_update_fields(settings)})
    tmp.replace(docx)


def find_pandoc(explicit: str | None) -> str:
    candidates = [explicit] if explicit else [shutil.which("pandoc"), str(Path.home() / ".local/bin/pandoc")]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise SystemExit("Không tìm thấy pandoc (cài vào ~/.local/bin hoặc truyền --pandoc)")


def main() -> int:
    args = parse_args_with_config(build_parser())
    pandoc = find_pandoc(args.pandoc)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    markdown = assemble(args)
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        reference = tmp / "reference.docx"
        make_reference(pandoc, reference)
        source = tmp / "thesis.md"
        source.write_text(markdown, encoding="utf-8")
        if args.keep_markdown:
            shutil.copy(source, args.output.with_suffix(".md"))
        subprocess.run([pandoc, str(source), "-f", "markdown", "-o", str(args.output), "--reference-doc", str(reference),
                        "--citeproc", "--bibliography", str(THESIS / "references.bib"), "--csl", str(THESIS / "apa.csl"),
                        "--resource-path", str(THESIS)], check=True)
    postprocess(args.output)
    print(f"Đã dựng {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
