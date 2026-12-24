"""Dán người nhỏ lên nền lũ không người (việc V15 của ROADMAP, `docs/results/copy_paste.md`).

Căn cứ: dữ liệu đúng miền là đòn bẩy lớn nhất của luận văn, mà không có tập công khai nào có người nhỏ trên cảnh lũ.
Kisantal và cộng sự 2019 tăng vật nhỏ bằng cách cắt dán, và thấy dán vài lần mỗi ảnh tốt hơn dán nhiều. Khác V19 (thu
nhỏ cả ảnh AFO rồi ghép lưới), ở đây nền là khung lũ thật, người được dán vào giữa cảnh lũ.

Quy tắc (ghi trước khi chạy, `copy_paste.md`):
- Nền: khung lũ đã được học viên duyệt là không người (`review.csv`, nhãn khong_nguoi). Không dán lên khung chưa duyệt:
  người tí hon thật trong khung sẽ bị dạy thành nền.
- Người: cắt từ nhãn VisDrone và AFO, nới 15% mỗi phía; bỏ người mà vùng nới chạm box người khác (tránh dán kèm
  người không có nhãn). Mỗi ảnh dán k người, k đều trong [--k-min, --k-max]; cạnh ngắn vào mạng (--imgsz) đều trong
  [--px-min, --px-max]; chỉ lấy người nguồn đủ to để luôn thu nhỏ (INTER_AREA), không phóng to.
- Hoà biên: mặt nạ elip nội tiếp box người; mỗi người chọn đều một trong hai cách: làm mờ Gauss (sigma = 0,25 × cạnh
  ngắn sau khi thu nhỏ) hoặc hoà Poisson (cv2.seamlessClone), theo Dwibedi và cộng sự 2017.
- Vị trí ngẫu nhiên trong khung, vùng nới không chồng lên người đã dán.

    .venv/bin/python tools/copy_paste.py review --out data/processed/flood_neg --n-train 250 --seed 0 \\
        --boxes train=runs/flood_neg/E2c_train/boxes.csv heldout=runs/flood_neg/E2c_heldout/boxes.csv
    .venv/bin/python tools/copy_paste.py build --neg data/processed/flood_neg --split train \\
        --people visdrone=data/processed/visdrone:train afo=data/processed/afo:train --n 1000 --seed 0 \\
        --out data/processed/flood_cp/train
    .venv/bin/python tools/copy_paste.py build --neg data/processed/flood_neg --split heldout \\
        --people visdrone=data/processed/visdrone:val afo=data/processed/afo:val --per-bg 2 --seed 1 \\
        --out data/processed/flood_cp/test

Ảnh lũ có bản quyền: chỉ để trong data/ (không lên git), không đưa lên mạng.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from flood_negatives import REVIEW_HTML, read_boxes, read_csv, read_review, video_of  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402

Box = tuple[float, float, float, float]
MARGIN = 0.15
IMG_EXT = (".jpg", ".jpeg", ".png")


@dataclass(frozen=True)
class Person:
    image: Path
    box: Box  # toạ độ pixel ảnh nguồn
    short: float  # cạnh ngắn, pixel nguồn


def pick_backgrounds(manifest: list[dict[str, str]], split: str, n: int | None, seed: int) -> list[str]:
    """n khung ngẫu nhiên (seed cố định) của một split; n None là lấy hết. Thứ tự theo tên trước khi chọn."""
    names = sorted(r["image"] for r in manifest if r["split"] == split)
    return names if n is None or n >= len(names) else sorted(random.Random(seed).sample(names, n))


def expand(box: Box, margin: float = MARGIN) -> Box:
    w, h = box[2] - box[0], box[3] - box[1]
    return (box[0] - margin * w, box[1] - margin * h, box[2] + margin * w, box[3] + margin * h)


def overlaps(a: Box, b: Box) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def clean_people(boxes: list[Box], width: int, height: int) -> list[Box]:
    """Người mà vùng nới nằm trọn trong ảnh và không chạm box người khác."""
    out = []
    for i, b in enumerate(boxes):
        e = expand(b)
        if e[0] < 0 or e[1] < 0 or e[2] > width or e[3] > height:
            continue
        if any(overlaps(e, o) for j, o in enumerate(boxes) if j != i):
            continue
        out.append(b)
    return out


def yolo_to_px(line: str, width: int, height: int) -> Box:
    _, cx, cy, w, h = (float(v) for v in line.split()[:5])
    return ((cx - w / 2) * width, (cy - h / 2) * height, (cx + w / 2) * width, (cy + h / 2) * height)


def person_bank(root: Path, split: str, min_short: float) -> list[Person]:
    """Mọi người sạch (clean_people) có cạnh ngắn ≥ min_short trong root/images/split và root/labels/split."""
    bank = []
    for img in sorted((root / "images" / split).iterdir()):
        if img.suffix.lower() not in IMG_EXT:
            continue
        lab = root / "labels" / split / (img.stem + ".txt")
        if not lab.exists():
            continue
        lines = [ln for ln in lab.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if not lines:
            continue
        size = imagesize(img)
        if size is None:
            h, w = cv2.imread(str(img)).shape[:2]
        else:
            w, h = size
        boxes = [yolo_to_px(ln, w, h) for ln in lines]
        for b in clean_people(boxes, w, h):
            short = min(b[2] - b[0], b[3] - b[1])
            if short >= min_short:
                bank.append(Person(img, b, short))
    return bank


def imagesize(path: Path) -> tuple[int, int] | None:
    """(rộng, cao) đọc từ phần đầu file JPEG/PNG, không giải mã cả ảnh."""
    data = path.read_bytes()[:65536]
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return None


def ellipse_mask(shape: tuple[int, int], person: Box) -> np.ndarray:
    """Mặt nạ elip nội tiếp box người (không có mặt nạ phân đoạn, elip bớt góc nền của box)."""
    mask = np.zeros(shape, np.uint8)
    cx, cy = (person[0] + person[2]) / 2, (person[1] + person[3]) / 2
    axes = (max(int(round((person[2] - person[0]) / 2)), 1), max(int(round((person[3] - person[1]) / 2)), 1))
    cv2.ellipse(mask, (int(round(cx)), int(round(cy))), axes, 0, 0, 360, 255, -1)
    return mask


def paste(canvas: np.ndarray, crop: np.ndarray, person: Box, x: int, y: int, mode: str = "gauss") -> Box:
    """Dán crop (đã thu nhỏ) vào canvas tại (x, y) qua mặt nạ elip; trả box người trên canvas.

    mode "gauss": làm mờ mép mặt nạ (sigma = 0,25 × cạnh ngắn); "poisson": cv2.seamlessClone (hoà theo gradient).
    Dwibedi và cộng sự 2017 trộn nhiều cách hoà để mô hình không học dấu vết mép dán.
    """
    ch, cw = crop.shape[:2]
    mask = ellipse_mask((ch, cw), person)
    if mode == "poisson" and min(ch, cw) >= 5:
        try:
            canvas[:] = cv2.seamlessClone(crop, canvas, mask, (x + cw // 2, y + ch // 2), cv2.NORMAL_CLONE)
            return (x + person[0], y + person[1], x + person[2], y + person[3])
        except cv2.error:
            pass  # vùng quá nhỏ cho seamlessClone: hoà Gauss
    sigma = max(0.25 * min(person[2] - person[0], person[3] - person[1]), 0.5)
    alpha = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), sigma)[..., None]
    region = canvas[y:y + ch, x:x + cw].astype(np.float32)
    canvas[y:y + ch, x:x + cw] = (alpha * crop.astype(np.float32) + (1 - alpha) * region).round().astype(np.uint8)
    return (x + person[0], y + person[1], x + person[2], y + person[3])


def compose(bg: np.ndarray, people: list[Person], targets_px: list[float], rng: random.Random, imgsz: int,
            modes: tuple[str, ...] = ("gauss", "poisson")) -> tuple[np.ndarray, list[Box]]:
    """Dán từng người với cạnh ngắn vào mạng targets_px[i], cách hoà chọn đều trong modes; bỏ người không tìm được chỗ
    sau 30 lần thử."""
    canvas = bg.copy()
    height, width = canvas.shape[:2]
    frame_scale = max(width, height) / imgsz  # px khung cho mỗi px vào mạng
    placed: list[Box] = []
    labels: list[Box] = []
    for person, t in zip(people, targets_px):
        src = cv2.imread(str(person.image))
        e = expand(person.box)
        ex0, ey0, ex1, ey1 = (int(round(v)) for v in e)
        crop = src[ey0:ey1, ex0:ex1]
        s = t * frame_scale / person.short
        cw, ch = max(int(round(crop.shape[1] * s)), 1), max(int(round(crop.shape[0] * s)), 1)
        if cw >= width or ch >= height:
            continue
        crop = cv2.resize(crop, (cw, ch), interpolation=cv2.INTER_AREA)
        pb = ((person.box[0] - ex0) * s, (person.box[1] - ey0) * s, (person.box[2] - ex0) * s, (person.box[3] - ey0) * s)
        for _ in range(30):
            x, y = rng.randint(0, width - cw), rng.randint(0, height - ch)
            area = (x, y, x + cw, y + ch)
            if not any(overlaps(area, p) for p in placed):
                placed.append(area)
                labels.append(paste(canvas, crop, pb, x, y, rng.choice(modes)))
                break
    return canvas, labels


def yolo_lines(boxes: list[Box], width: int, height: int) -> str:
    return "".join(f"0 {(b[0] + b[2]) / 2 / width:.6f} {(b[1] + b[3]) / 2 / height:.6f} {(b[2] - b[0]) / width:.6f} {(b[3] - b[1]) / height:.6f}\n" for b in boxes)


def cmd_review(args: argparse.Namespace) -> None:
    manifest = read_csv(args.out / "manifest.csv")
    picked = pick_backgrounds(manifest, "train", args.n_train, args.seed) + pick_backgrounds(manifest, "heldout", None, args.seed)
    name = "review_v15.html"
    if args.recheck:  # lượt soi lại: chỉ khung đã chọn "không người"
        done = read_review(args.recheck)
        picked = [n for n in picked if done.get(n) == "khong_nguoi"]
        name = "review_v15_recheck.html"
    boxes = {}
    for spec in args.boxes:
        split, path = spec.split("=", 1)
        boxes[split] = read_boxes(Path(path), args.conf)
    by_name = {r["image"]: r for r in manifest}
    items = [{"image": n, "src": f"{by_name[n]['split']}/images/{n}", "video": by_name[n]["video"], "split": by_name[n]["split"],
              "boxes": boxes.get(by_name[n]["split"], {}).get(n, [])} for n in picked]
    html = REVIEW_HTML.replace("__DATA__", json.dumps(items)).replace("__CONF__", str(args.conf)).replace("Duyệt mẫu âm", "Duyệt nền lũ (V15)")
    if args.recheck:
        # Khung có box gợi ý lên trước (dễ giấu người nhất). Khoá lưu riêng, điền sẵn nhãn của lượt đầu, để nhãn cũ còn
        # trong trình duyệt không lẫn vào.
        items.sort(key=lambda it: not it["boxes"])
        pre = {it["image"]: "khong_nguoi" for it in items}
        html = REVIEW_HTML.replace("__DATA__", json.dumps(items)).replace("__CONF__", str(args.conf)).replace("Duyệt mẫu âm", "Soi lại nền lũ (V15)")
        html = html.replace("KEY='flood_neg_review',L=JSON.parse(localStorage.getItem(KEY)||'{}')",
                            "KEY='flood_neg_review_v15_recheck',L=JSON.parse(localStorage.getItem(KEY)||JSON.stringify(" + json.dumps(pre) + "))")
    (args.out / name).write_text(html, encoding="utf-8")
    if not args.recheck:
        (args.out / "v15_pick.txt").write_text("\n".join(picked) + "\n", encoding="utf-8")
    print(f"{len(items)} khung cần duyệt ({dict(Counter(i['split'] for i in items))}) → {args.out / name}")


def cmd_build(args: argparse.Namespace) -> None:
    manifest = read_csv(args.neg / "manifest.csv")
    review = read_review(args.neg / "review.csv")
    picked = set((args.neg / "v15_pick.txt").read_text(encoding="utf-8").split())
    bgs = [r["image"] for r in manifest if r["split"] == args.split and r["image"] in picked and review.get(r["image"]) == "khong_nguoi"]
    if not bgs:
        raise SystemExit("Không có khung nền nào đã duyệt là không người")
    min_frame_px = args.px_min * 1920 / args.imgsz
    bank: list[Person] = []
    for spec in args.people:
        name, rest = spec.split("=", 1)
        root, split = rest.rsplit(":", 1)
        part = person_bank(Path(root), split, min_frame_px)
        print(f"{name}: {len(part)} người nguồn")
        bank += part
    rng = random.Random(args.seed)
    jobs = [(bg, j) for j in range(args.per_bg) for bg in bgs] if args.per_bg else [(bgs[i % len(bgs)], i // len(bgs)) for i in range(args.n)]
    img_dir, lab_dir = args.out / "images", args.out / "labels"
    img_dir.mkdir(parents=True, exist_ok=True)
    lab_dir.mkdir(parents=True, exist_ok=True)
    sizes: list[float] = []
    n_people = 0
    for bg_name, j in jobs:
        bg = cv2.imread(str(args.neg / args.split / "images" / bg_name))
        height, width = bg.shape[:2]
        k = rng.randint(args.k_min, args.k_max)
        targets = [rng.uniform(args.px_min, args.px_max) for _ in range(k)]
        frame_scale = max(width, height) / args.imgsz
        chosen = []
        for t in targets:
            ok = [p for p in rng.sample(bank, min(200, len(bank))) if p.short >= t * frame_scale]
            chosen.append(ok[0] if ok else max(bank, key=lambda p: p.short))
        canvas, labels = compose(bg, chosen, targets, rng, args.imgsz)
        stem = f"{Path(bg_name).stem}_cp{j}"
        cv2.imwrite(str(img_dir / f"{stem}.jpg"), canvas, [cv2.IMWRITE_JPEG_QUALITY, 95])
        (lab_dir / f"{stem}.txt").write_text(yolo_lines(labels, width, height), encoding="utf-8")
        sizes += [min(b[2] - b[0], b[3] - b[1]) / frame_scale for b in labels]
        n_people += len(labels)
    q = np.percentile(sizes, [10, 50, 90]).round(1).tolist() if sizes else []
    stats = {"images": len(jobs), "backgrounds": len(bgs), "videos": len({video_of(b) for b in bgs}), "people": n_people,
             "short_side_net_px_p10_p50_p90": q, "people_bank": len(bank)}
    (args.out / "stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
    write_run_config(args.out, "tools/copy_paste.py", None, None, vars(args))
    print(json.dumps(stats, ensure_ascii=False))


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("review", help="Dựng trang duyệt cho khung nền chọn ngẫu nhiên và khung giữ riêng")
    r.add_argument("--out", type=Path, required=True, help="Thư mục flood_neg (có manifest.csv)")
    r.add_argument("--n-train", type=int, default=250, help="Số khung nền chọn từ split train")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--boxes", nargs="*", default=[], help="split=boxes.csv để vẽ box gợi ý")
    r.add_argument("--conf", type=float, default=0.25, help="Ngưỡng conf của box gợi ý")
    r.add_argument("--recheck", type=Path, default=None, help="review.csv của lượt đầu: dựng trang soi lại chỉ gồm khung không người")
    b = sub.add_parser("build", help="Dựng ảnh dán người nhỏ lên nền đã duyệt")
    b.add_argument("--neg", type=Path, required=True, help="Thư mục flood_neg (manifest.csv, review.csv, v15_pick.txt)")
    b.add_argument("--split", choices=["train", "heldout"], required=True)
    b.add_argument("--people", nargs="+", required=True, help="tên=thư_mục_dữ_liệu:split, như visdrone=data/processed/visdrone:train")
    b.add_argument("--n", type=int, default=1000, help="Số ảnh dán (dùng khi --per-bg 0)")
    b.add_argument("--per-bg", type=int, default=0, help="Số ảnh dán cho mỗi nền; 0 là dùng --n")
    b.add_argument("--k-min", type=int, default=2)
    b.add_argument("--k-max", type=int, default=6)
    b.add_argument("--px-min", type=float, default=6.0, help="Cạnh ngắn vào mạng nhỏ nhất")
    b.add_argument("--px-max", type=float, default=24.0, help="Cạnh ngắn vào mạng lớn nhất")
    b.add_argument("--imgsz", type=int, default=1280)
    b.add_argument("--seed", type=int, default=0)
    b.add_argument("--out", type=Path, required=True)
    return p.parse_args()


def main() -> None:
    args = parse_args()
    {"review": cmd_review, "build": cmd_build}[args.cmd](args)


if __name__ == "__main__":
    main()
