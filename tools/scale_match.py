"""Ghép lưới ảnh thu nhỏ cho người dưới nước nhỏ đi khi huấn luyện (việc V19 của ROADMAP, `docs/results/scale_match.md`).

Căn cứ: Scale Match (Yu và cộng sự 2020) và SNIP (Singh và Davis 2018) cho rằng mô hình làm tốt nhất ở dải cỡ vật nó đã
học. Người dưới nước trong AFO train vào mạng 1280 có cạnh ngắn khoảng 15–36 px (phân vị 10–90%), gần như không có
người dưới 8 px, trong khi cảnh lũ cần đúng người nhỏ trong nước. Thu nhỏ từng ảnh không đủ: Ultralytics phóng cạnh dài
mọi ảnh về imgsz khi huấn luyện. Vì vậy ghép k × k ảnh AFO (cùng tỉ lệ 16:9) vào một khung 1920 × 1080: người trong mỗi
ô nhỏ đi đúng k lần so với lúc huấn luyện thường.

Quy tắc (ghi trước khi chạy): mỗi khung ghép lấy k² ảnh khác nhau ngẫu nhiên (seed cố định) từ --images, thu nhỏ bằng
INTER_AREA về đúng ô; nhãn YOLO đổi theo ô; bỏ nhãn có cạnh ngắn vào mạng (--imgsz) dưới --min-px.

Ví dụ:
    .venv/bin/python tools/scale_match.py --images data/processed/afo/images/train \\
        --labels data/processed/afo/labels/train --n2 500 --n3 500 --seed 0 --out data/processed/afo_grid/train
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

CANVAS = (1920, 1080)  # rộng, cao


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--images", type=Path, required=True, help="Thư mục ảnh nguồn (16:9)")
    parser.add_argument("--labels", type=Path, required=True, help="Thư mục nhãn YOLO của ảnh nguồn")
    parser.add_argument("--n2", type=int, default=500, help="Số khung ghép lưới 2 × 2")
    parser.add_argument("--n3", type=int, default=500, help="Số khung ghép lưới 3 × 3")
    parser.add_argument("--seed", type=int, default=0, help="Seed chọn ảnh")
    parser.add_argument("--imgsz", type=int, default=1280, help="Cỡ vào mạng khi huấn luyện, để tính --min-px")
    parser.add_argument("--min-px", type=float, default=2.0, help="Bỏ nhãn có cạnh ngắn vào mạng nhỏ hơn mức này")
    parser.add_argument("--out", type=Path, required=True, help="Thư mục ra, có images/ và labels/")
    return parse_args_with_config(parser)


def read_labels(path: Path) -> np.ndarray:
    """Nhãn YOLO (lớp, cx, cy, w, h chuẩn hoá) thành mảng (n, 5); file thiếu hoặc rỗng thì mảng rỗng."""
    if not path.exists():
        return np.zeros((0, 5))
    rows = [line.split() for line in path.read_text().splitlines() if line.strip()]
    return np.array(rows, dtype=float).reshape(-1, 5)


def cell_labels(labels: np.ndarray, k: int, row: int, col: int, canvas: tuple[int, int], imgsz: int,
                min_px: float) -> np.ndarray:
    """Đổi nhãn chuẩn hoá của một ảnh sang toạ độ chuẩn hoá của khung ghép, ô (row, col) trong lưới k × k.

    Bỏ nhãn có cạnh ngắn vào mạng (cạnh ngắn trên khung ghép × imgsz / cạnh dài khung ghép) nhỏ hơn min_px.
    """
    if len(labels) == 0:
        return labels.reshape(0, 5)
    out = labels.copy()
    out[:, 1] = (col + labels[:, 1]) / k
    out[:, 2] = (row + labels[:, 2]) / k
    out[:, 3] = labels[:, 3] / k
    out[:, 4] = labels[:, 4] / k
    w, h = canvas
    short_in = np.minimum(out[:, 3] * w, out[:, 4] * h) * imgsz / max(w, h)
    return out[short_in >= min_px]


def compose(images: list[np.ndarray], k: int, canvas: tuple[int, int]) -> np.ndarray:
    """Ghép k² ảnh vào một khung, mỗi ảnh thu nhỏ bằng INTER_AREA về đúng ô; ô theo hàng, trái sang phải."""
    w, h = canvas
    cw, ch = w // k, h // k
    out = np.zeros((ch * k, cw * k, 3), dtype=np.uint8)
    for i, im in enumerate(images):
        r, c = divmod(i, k)
        out[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA)
    return out


def plan(names: list[str], n2: int, n3: int, seed: int) -> list[tuple[int, list[str]]]:
    """Danh sách khung ghép (k, ảnh nguồn): mỗi khung k² ảnh khác nhau, chọn bằng random.Random(seed)."""
    rng = random.Random(seed)
    pool = sorted(names)
    return [(k, rng.sample(pool, k * k)) for k, n in ((2, n2), (3, n3)) for _ in range(n)]


def yolo_text(labels: np.ndarray) -> str:
    return "".join(f"{int(r[0])} {r[1]:.6f} {r[2]:.6f} {r[3]:.6f} {r[4]:.6f}\n" for r in labels)


def main() -> None:
    args = parse_args()
    names = sorted(p.name for p in args.images.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
    (args.out / "images").mkdir(parents=True, exist_ok=True)
    (args.out / "labels").mkdir(parents=True, exist_ok=True)
    w, h = CANVAS
    canvas = (w, h)
    manifest = []
    n_people = 0
    for i, (k, sources) in enumerate(plan(names, args.n2, args.n3, args.seed)):
        ims, labs = [], []
        for j, name in enumerate(sources):
            im = cv2.imread(str(args.images / name))
            if im is None:
                raise SystemExit(f"Không đọc được ảnh {name}")
            ims.append(im)
            r, c = divmod(j, k)
            labs.append(cell_labels(read_labels(args.labels / (Path(name).stem + ".txt")), k, r, c,
                                    (w // k * k, h // k * k), args.imgsz, args.min_px))
        stem = f"grid{k}_{i:05d}"
        cv2.imwrite(str(args.out / "images" / f"{stem}.jpg"), compose(ims, k, canvas), [cv2.IMWRITE_JPEG_QUALITY, 95])
        lab = np.concatenate(labs)
        (args.out / "labels" / f"{stem}.txt").write_text(yolo_text(lab))
        n_people += len(lab)
        manifest.append({"image": f"{stem}.jpg", "k": k, "n_persons": len(lab), "sources": " ".join(sources)})
    with open(args.out / "manifest.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["image", "k", "n_persons", "sources"])
        writer.writeheader()
        writer.writerows(manifest)
    write_run_config(args.out, "tools/scale_match.py", None, None, vars(args))
    print(f"{len(manifest)} khung ghép, {n_people} người. Lưu tại: {args.out}")


if __name__ == "__main__":
    main()
