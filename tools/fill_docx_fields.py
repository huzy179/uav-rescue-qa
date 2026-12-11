"""Điền sẵn mục lục, danh mục bảng, hình và số trang "(p. N)" vào file Word của quyển, để mở ở nơi không tự cập nhật trường.

File do `tools/build_thesis.py` dựng chứa các trường Word (TOC, PAGEREF) chưa tính: Word tính khi mở, còn Google Docs
và nhiều trình xem khác thì không, nên thấy câu "Right-click and choose Update Field" và "(p. )" bỏ trống. Công cụ này
mở file bằng LibreOffice chạy ngầm, cập nhật mọi mục lục và trường hai lượt (mục lục dài ra làm dịch trang), rồi lưu
thành file docx mới; file gốc không đổi. Số trang là cách dàn trang của LibreOffice, có thể lệch Word hay Google Docs
một vài trang.

Phải chạy bằng Python đi kèm LibreOffice (có mô-đun uno), không phải .venv:
    ~/.local/opt/libreoffice/opt/libreoffice26.8/program/python tools/fill_docx_fields.py \\
        --input runs/thesis/FloodEye_thesis.docx --output runs/thesis/FloodEye_thesis_google.docx
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

try:
    import uno
    from com.sun.star.beans import PropertyValue
except ImportError:  # chạy nhầm bằng .venv
    sys.exit("Cần chạy bằng Python của LibreOffice (…/libreoffice/program/python), vì cần mô-đun uno")


def prop(name: str, value: object) -> PropertyValue:
    p = PropertyValue()
    p.Name, p.Value = name, value
    return p


def connect(port: int, tries: int = 60) -> object:
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    for _ in range(tries):
        try:
            return resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext")
        except Exception:
            time.sleep(1)
    raise SystemExit(f"Không kết nối được LibreOffice ở cổng {port} sau {tries} giây")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, default=Path("runs/thesis/FloodEye_thesis.docx"))
    parser.add_argument("--output", type=Path, default=Path("runs/thesis/FloodEye_thesis_google.docx"))
    parser.add_argument("--soffice", type=Path, default=Path(sys.executable).with_name("soffice"),
                        help="soffice cùng thư mục với Python này (mặc định)")
    parser.add_argument("--port", type=int, default=2083)
    args = parser.parse_args()
    src, dst = args.input.resolve(), args.output.resolve()
    if not src.exists():
        raise SystemExit(f"Không thấy {src}; dựng quyển trước bằng tools/build_thesis.py")
    if src == dst:
        raise SystemExit("--output phải khác --input: file gốc giữ nguyên trường để Word tự cập nhật")
    proc = subprocess.Popen([str(args.soffice), "--headless", "--norestore", "--nologo",
                             f"--accept=socket,host=127.0.0.1,port={args.port};urp;"])
    try:
        ctx = connect(args.port)
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(str(src)), "_blank", 0, (prop("Hidden", True),))
        try:
            for _ in range(2):
                indexes = doc.getDocumentIndexes()
                for i in range(indexes.getCount()):
                    indexes.getByIndex(i).update()
                doc.getTextFields().refresh()
                doc.refresh()
            n_indexes = doc.getDocumentIndexes().getCount()
            doc.storeToURL(uno.systemPathToFileUrl(str(dst)), (prop("FilterName", "MS Word 2007 XML"),))
        finally:
            doc.close(True)
        desktop.terminate()
    finally:
        proc.wait(timeout=120)
    print(f"Đã cập nhật {n_indexes} mục lục/danh mục và các trường số trang, ghi {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
