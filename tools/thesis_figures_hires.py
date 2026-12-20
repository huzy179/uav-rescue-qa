"""Vẽ lại các hình số liệu của `tools/thesis_figures.py` ở độ phân giải in (mặc định 300 dpi).

`tools/thesis_figures.py` thuộc mã đã khoá và lưu hình ở 200–250 dpi; in ở cỡ trang (khoảng 15 cm) chỉ được khoảng
210–270 dpi. Công cụ này không sửa script đó: nó nâng dpi tối thiểu của mọi lệnh `savefig` rồi gọi đúng `main()` của
script, nên số liệu, nhãn và bố cục giữ nguyên. Mọi tham số dòng lệnh khác được chuyển nguyên cho script gốc.

Ví dụ:
    .venv/bin/python tools/thesis_figures_hires.py
    .venv/bin/python tools/thesis_figures_hires.py --dpi 300 --output /tmp/hinh
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from collections.abc import Callable
from typing import Any

import matplotlib

matplotlib.use("Agg")
from matplotlib.figure import Figure  # noqa: E402


def with_min_dpi(savefig: Callable[..., Any], min_dpi: float) -> Callable[..., Any]:
    """Bọc `Figure.savefig`: dpi nhỏ hơn `min_dpi` (hoặc không ghi) được nâng lên `min_dpi`; dpi lớn hơn giữ nguyên."""

    def wrapped(self: Figure, *args: Any, **kwargs: Any) -> Any:
        dpi = kwargs.get("dpi")
        if not isinstance(dpi, (int, float)) or dpi < min_dpi:
            kwargs["dpi"] = min_dpi
        return savefig(self, *args, **kwargs)

    return wrapped


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     add_help=False)
    parser.add_argument("--dpi", type=float, default=300.0, help="Độ phân giải tối thiểu khi lưu hình")
    args, rest = parser.parse_known_args(argv)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import thesis_figures  # cùng thư mục tools/, như khi chạy `python tools/thesis_figures.py`

    original = Figure.savefig
    Figure.savefig = with_min_dpi(original, args.dpi)  # type: ignore[method-assign]
    old_argv = sys.argv
    sys.argv = [old_argv[0], *rest]
    try:
        return thesis_figures.main()
    finally:
        Figure.savefig = original  # type: ignore[method-assign]
        sys.argv = old_argv


if __name__ == "__main__":
    raise SystemExit(main())
