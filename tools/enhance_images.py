"""Tăng sáng, tăng tương phản cả khung trước khi phát hiện (ROADMAP V3, docs/CAI_TIEN.md): tạo bản sao tập ảnh.

Góp ý của cô: "tăng sáng các vùng không detect được". Khi bay thật không biết trước vùng nào bỏ sót, nên ở đây xử lý
**cả khung**, cùng một cách cho mọi ảnh. Mã pipeline đã khoá (6cb6b0e), nên thay vì thêm bước vào pipeline, công cụ
này ghi một bản sao của thư mục ảnh (cùng tên file) để chạy lại nguyên các script cũ (`scripts/run_baseline.py`,
`scripts/run_tiled.py`) với `--source` trỏ vào bản sao; nhãn, vùng bỏ qua, độ cao giữ nguyên.

Cách xử lý (--method):
- ``none``: chỉ đọc và ghi lại JPEG ở cùng --quality, làm mốc so sánh công bằng (ghi lại JPEG cũng đổi ảnh chút ít).
- ``clahe``: CLAHE (Zuiderveld 1994) trên kênh L của không gian Lab, giữ màu; --clip là ngưỡng cắt, --grid là số ô.
- ``gamma``: ánh xạ I_ra = 255 · (I_vào / 255) ** --gamma; gamma < 1 làm sáng vùng tối nhiều hơn vùng sáng.

Ví dụ:
    .venv/bin/python tools/enhance_images.py --src data/processed/visdrone/images/val \\
        --dst data/processed/enhance/clahe2/visdrone_val --method clahe --clip 2
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np

from edge.sampler import IMAGE_EXTS
from shared.config import parse_args_with_config
from shared.provenance import write_run_config


def clahe_lab(image: np.ndarray, clip: float, grid: int) -> np.ndarray:
    """CLAHE trên kênh L (ảnh BGR uint8), giữ nguyên hai kênh màu a, b."""
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    lab[:, :, 0] = cv2.createCLAHE(clipLimit=clip, tileGridSize=(grid, grid)).apply(lab[:, :, 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def gamma_lut(gamma: float) -> np.ndarray:
    """Bảng tra 256 giá trị của phép gamma."""
    return np.clip(np.round(255.0 * (np.arange(256) / 255.0) ** gamma), 0, 255).astype(np.uint8)


def enhance(image: np.ndarray, method: str, clip: float = 2.0, grid: int = 8, gamma: float = 1.0) -> np.ndarray:
    """Áp một cách xử lý lên ảnh BGR uint8; ``none`` trả nguyên ảnh."""
    if method == "none":
        return image
    if method == "clahe":
        return clahe_lab(image, clip, grid)
    if method == "gamma":
        return cv2.LUT(image, gamma_lut(gamma))
    raise ValueError(f"Cách xử lý không hỗ trợ: {method}")


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--src", type=Path, required=True, help="Thư mục ảnh gốc")
    parser.add_argument("--dst", type=Path, required=True, help="Thư mục ghi bản sao (cùng tên file)")
    parser.add_argument("--method", choices=["none", "clahe", "gamma"], required=True, help="Cách xử lý")
    parser.add_argument("--clip", type=float, default=2.0, help="Ngưỡng cắt của CLAHE")
    parser.add_argument("--grid", type=int, default=8, help="Số ô mỗi chiều của CLAHE")
    parser.add_argument("--gamma", type=float, default=1.0, help="Số mũ gamma (< 1 làm sáng)")
    parser.add_argument("--quality", type=int, default=95, help="Chất lượng JPEG khi ghi")
    return parse_args_with_config(parser)


def main() -> None:
    """Xử lý mọi ảnh của --src, ghi vào --dst cùng tên."""
    args = parse_args()
    args.dst.mkdir(parents=True, exist_ok=True)
    paths = sorted(p for p in args.src.iterdir() if p.suffix.lower() in IMAGE_EXTS)
    if not paths:
        raise SystemExit(f"Không có ảnh trong {args.src}")
    for path in paths:
        image = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if image is None:
            raise SystemExit(f"Không đọc được {path}")
        out = enhance(image, args.method, args.clip, args.grid, args.gamma)
        params = [cv2.IMWRITE_JPEG_QUALITY, args.quality] if path.suffix.lower() in {".jpg", ".jpeg"} else []
        if not cv2.imwrite(str(args.dst / path.name), out, params):
            raise SystemExit(f"Không ghi được {args.dst / path.name}")
    write_run_config(args.dst, Path(__file__).name, None, None, vars(args))
    print(f"Đã ghi {len(paths)} ảnh ({args.method}) vào {args.dst}")


if __name__ == "__main__":
    main()
