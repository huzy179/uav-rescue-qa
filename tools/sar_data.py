"""Dữ liệu tìm kiếm cứu nạn công khai cho mô hình chính (việc V16 của ROADMAP, `docs/results/sar_data.md`).

Hai nguồn, cả hai có nhãn sẵn của tác giả (không gán lại):
- HERIDAL (Božić-Štulić và cộng sự 2019), bản Zenodo 5662351 dạng Pascal VOC, giấy phép CC BY 3.0. Bản này có ảnh test
  trùng ảnh train, nên bỏ trùng theo mã băm nội dung trước khi chia.
- WiSARD (Broyles và cộng sự 2022), nhãn YOLO, mỗi chuyến bay một thư mục kèm file .yaml metadata. Chỉ lấy ảnh màu:
  ảnh nhiệt 640 × 512 bị bỏ; ảnh ban đêm (Time-of-day: Night) bị bỏ vì camera thường gần như không thấy.

Ba lệnh:
    convert-heridal  đọc VOC, ghi nhãn YOLO và manifest.csv (một dòng một ảnh: nguồn, nhóm, cỡ, số người, cạnh ngắn
                     trung vị vào mạng)
    convert-wisard   như trên cho WiSARD; nhóm là thư mục chuyến bay
    split-sample     chia nhóm giữ riêng (theo nhóm, seed cố định) rồi lấy mẫu có kiểm soát cho phần học

Quy tắc lấy mẫu (ghi trước khi huấn luyện, `sar_data.md`): chỉ lấy ảnh có ít nhất một người và cạnh ngắn trung vị của
người vào mạng (cạnh dài ảnh về --imgsz) không quá --max-median-px, để giữ tỉ lệ người nhỏ như dữ liệu của mô hình chính
(thêm C2A, nhiều người to, làm hại người nhỏ: `E2e.md`). Mỗi nguồn một nửa; trong một nguồn chia đều theo nhóm (xoay
vòng giữa các nhóm), vì ảnh WiSARD lấy từ video nên ảnh liền nhau gần giống nhau.

Ảnh không chép lại: thư mục ra chứa liên kết tượng trưng tới ảnh đã chuyển, cùng labels/ và manifest.csv.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import random
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared.config import parse_args_with_config  # noqa: E402
from shared.provenance import write_run_config  # noqa: E402
from tools.copy_paste import imagesize  # noqa: E402

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
THERMAL_SIZE = (640, 512)
FIELDS = ["image", "source", "group", "split", "width", "height", "n_persons", "median_net_px", "md5"]
PERSON_NAMES = {"person", "human", "people", "pedestrian", "0"}


# ---------- hàm thuần (có test) ----------

def voc_boxes(xml_text: str) -> tuple[str, int, int, list[tuple[float, float, float, float]]]:
    """Đọc một file Pascal VOC: (tên file ảnh, rộng, cao, các box người x1, y1, x2, y2 theo px).

    Lấy mọi đối tượng có tên thuộc PERSON_NAMES (không phân biệt hoa thường); rộng, cao lấy từ <size>, 0 nếu thiếu.
    """
    root = ET.fromstring(xml_text)
    fname = (root.findtext("filename") or "").strip()
    size = root.find("size")
    w = int(float(size.findtext("width", "0"))) if size is not None else 0
    h = int(float(size.findtext("height", "0"))) if size is not None else 0
    boxes = []
    for obj in root.iter("object"):
        if (obj.findtext("name") or "").strip().lower() not in PERSON_NAMES:
            continue
        bb = obj.find("bndbox")
        if bb is None:
            continue
        boxes.append(tuple(float(bb.findtext(k, "0")) for k in ("xmin", "ymin", "xmax", "ymax")))
    return fname, w, h, boxes


def to_yolo(boxes: list[tuple[float, float, float, float]], w: int, h: int) -> list[tuple[float, float, float, float]]:
    """Box px (x1, y1, x2, y2) thành YOLO chuẩn hoá (cx, cy, bw, bh); cắt vào khung ảnh, bỏ box rỗng sau khi cắt."""
    out = []
    for x1, y1, x2, y2 in boxes:
        x1, x2 = sorted((min(max(x1, 0.0), w), min(max(x2, 0.0), w)))
        y1, y2 = sorted((min(max(y1, 0.0), h), min(max(y2, 0.0), h)))
        if x2 - x1 < 1 or y2 - y1 < 1:
            continue
        out.append(((x1 + x2) / 2 / w, (y1 + y2) / 2 / h, (x2 - x1) / w, (y2 - y1) / h))
    return out


def read_yolo(text: str) -> list[tuple[float, float, float, float]]:
    """Nhãn YOLO lớp 0 (người); bỏ dòng hỏng, lớp khác và box có cạnh không dương; cắt box vào khung [0, 1]."""
    out = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) != 5:
            continue
        try:
            c, cx, cy, bw, bh = (float(p) for p in parts)
        except ValueError:
            continue
        if int(c) != 0 or bw <= 0 or bh <= 0:
            continue
        x1, x2 = max(cx - bw / 2, 0.0), min(cx + bw / 2, 1.0)
        y1, y2 = max(cy - bh / 2, 0.0), min(cy + bh / 2, 1.0)
        if x2 <= x1 or y2 <= y1:
            continue
        out.append(((x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1))
    return out


def median_net_px(yolo: list[tuple[float, float, float, float]], w: int, h: int, imgsz: int) -> float:
    """Cạnh ngắn trung vị của người khi cạnh dài ảnh về imgsz (như Ultralytics lúc huấn luyện); 0 nếu không có người."""
    if not yolo:
        return 0.0
    k = imgsz / max(w, h)
    short = sorted(min(bw * w, bh * h) * k for _, _, bw, bh in yolo)
    n = len(short)
    return short[n // 2] if n % 2 else (short[n // 2 - 1] + short[n // 2]) / 2


def heridal_place(stem: str) -> str:
    """Mã địa điểm trong tên ảnh HERIDAL ('test_BLI_0001' → 'BLI'); không khớp thì trả nguyên tên."""
    m = re.match(r"^(?:train|test|val)_([A-Za-z]+)_", stem)
    return m.group(1).upper() if m else stem


def wisard_meta(yaml_text: str) -> dict[str, str]:
    """Đọc các dòng 'Khoá: giá trị' của file metadata WiSARD (không cần thư viện yaml); khoá viết thường."""
    out = {}
    for line in yaml_text.splitlines():
        m = re.match(r"\s*([A-Za-z][A-Za-z \-_]*?)\s*:\s*(.+?)\s*$", line)
        if m:
            out[m.group(1).strip().lower()] = m.group(2).strip().strip("'\"")
    return out


def safe_name(text: str) -> str:
    """Tên an toàn cho file: mọi chuỗi ký tự không phải chữ, số thành một dấu gạch ngang."""
    return re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-")


def median_value(values: list[float]) -> float:
    v = sorted(values)
    n = len(v)
    if n == 0:
        return 0.0
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def is_night(meta: dict[str, str]) -> bool:
    return "night" in meta.get("time-of-day", meta.get("time of day", "")).lower()


def split_groups(groups: list[str], frac: float, seed: int) -> set[str]:
    """Chọn nhóm giữ riêng: xếp tên, xáo bằng random.Random(seed), lấy round(frac × số nhóm), ít nhất 1 nếu frac > 0."""
    pool = sorted(set(groups))
    random.Random(seed).shuffle(pool)
    k = round(frac * len(pool))
    if frac > 0:
        k = max(1, k)
    return set(pool[:k])


def round_robin(rows: list[dict], n: int, seed: int) -> list[dict]:
    """Lấy n dòng chia đều theo nhóm: trong mỗi nhóm xáo bằng seed, rồi lần lượt lấy một ảnh của từng nhóm."""
    rng = random.Random(seed)
    by_group: dict[str, list[dict]] = defaultdict(list)
    for r in sorted(rows, key=lambda r: r["image"]):
        by_group[r["group"]].append(r)
    queues = []
    for g in sorted(by_group):
        items = by_group[g][:]
        rng.shuffle(items)
        queues.append(items)
    out: list[dict] = []
    while len(out) < n and any(queues):
        for q in queues:
            if q and len(out) < n:
                out.append(q.pop())
    return out


def eligible(row: dict, max_median_px: float) -> bool:
    return int(row["n_persons"]) > 0 and float(row["median_net_px"]) <= max_median_px


# ---------- đọc, ghi ----------

def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def yolo_lines(yolo: list[tuple[float, float, float, float]]) -> str:
    return "".join(f"0 {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}\n" for cx, cy, bw, bh in yolo)


def image_size(path: Path) -> tuple[int, int]:
    """(rộng, cao) từ phần đầu file (tools/copy_paste.imagesize); không đọc được thì giải mã cả ảnh."""
    size = imagesize(path)
    if size:
        return size
    im = cv2.imread(str(path))
    if im is None:
        raise SystemExit(f"Không đọc được ảnh: {path}")
    return im.shape[1], im.shape[0]


def link(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    dst.symlink_to(src.resolve())


def write_manifest(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def read_manifest(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def dedupe(rows: list[dict]) -> tuple[list[dict], int]:
    """Bỏ ảnh trùng nội dung; giữ bản thuộc split 'train' nếu có, không thì bản đầu theo tên."""
    by_md5: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_md5[r["md5"]].append(r)
    keep = []
    for items in by_md5.values():
        items.sort(key=lambda r: (r["split"] != "train", r["image"]))
        keep.append(items[0])
    keep.sort(key=lambda r: r["image"])
    return keep, len(rows) - len(keep)


# ---------- lệnh ----------

def cmd_convert_heridal(args: argparse.Namespace) -> None:
    images = {p.name: p for p in args.src.rglob("*") if p.suffix.lower() in IMAGE_EXTS}
    rows = []
    for xml in sorted(args.src.rglob("*.xml")):
        fname, w, h, boxes = voc_boxes(xml.read_text(errors="replace"))
        img = images.get(fname) or images.get(xml.stem + ".jpg") or images.get(xml.stem + ".JPG")
        if img is None:
            print(f"[cảnh báo] Không thấy ảnh cho {xml}")
            continue
        if not w or not h:
            w, h = image_size(img)
        split = "test" if "test" in str(img.relative_to(args.src)).lower() else "train"
        yolo = to_yolo(boxes, w, h)
        rows.append({"image": f"heridal_{img.stem}.jpg", "source": "heridal", "group": heridal_place(img.stem), "split": split,
                     "width": w, "height": h, "n_persons": len(yolo),
                     "median_net_px": round(median_net_px(yolo, w, h, args.imgsz), 3), "md5": md5_file(img),
                     "_src": img, "_yolo": yolo})
    rows, n_dup = dedupe(rows)
    finish_convert(args, rows, f"{n_dup} ảnh trùng nội dung đã bỏ")


def cmd_convert_wisard(args: argparse.Namespace) -> None:
    rows, n_thermal, n_night, n_nolabel = [], 0, 0, 0
    night_dirs = set()
    for meta_file in args.src.rglob("*.yaml"):
        if is_night(wisard_meta(meta_file.read_text(errors="replace"))):
            night_dirs.add(meta_file.parent.resolve())
    for img in sorted(p for p in args.src.rglob("*") if p.suffix.lower() in IMAGE_EXTS):
        lab = img.with_suffix(".txt")
        if not lab.exists():
            alt = Path(str(img.parent).replace("images", "labels")) / (img.stem + ".txt")
            lab = alt if alt.exists() else lab
        if not lab.exists():
            n_nolabel += 1
            continue
        if any(d == img.parent.resolve() or d in img.parent.resolve().parents for d in night_dirs):
            n_night += 1
            continue
        w, h = image_size(img)
        if (w, h) == THERMAL_SIZE:
            n_thermal += 1
            continue
        group = str(img.parent.relative_to(args.src)).split("/")[0]
        yolo = read_yolo(lab.read_text(errors="replace"))
        rows.append({"image": f"wisard_{safe_name(group)}_{safe_name(img.stem)}.jpg", "source": "wisard", "group": group, "split": "",
                     "width": w, "height": h, "n_persons": len(yolo),
                     "median_net_px": round(median_net_px(yolo, w, h, args.imgsz), 3), "md5": md5_file(img),
                     "_src": img, "_yolo": yolo})
    rows, n_dup = dedupe(rows)
    # WiSARDv1 không kèm file .yaml metadata: thay bằng độ sáng. Mỗi nhóm lấy tối đa 20 ảnh cách đều theo tên,
    # độ sáng là trung bình mức xám (ảnh đọc giảm 8 lần); nhóm có trung vị dưới --min-brightness bị bỏ cả nhóm.
    by_group: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_group[r["group"]].append(r)
    dark, report = set(), []
    for g, items in sorted(by_group.items()):
        items.sort(key=lambda r: r["image"])
        step = max(1, len(items) // 20)
        vals = []
        for r in items[::step][:20]:
            im = cv2.imread(str(r["_src"]), cv2.IMREAD_REDUCED_GRAYSCALE_8)
            if im is not None:
                vals.append(float(im.mean()))
        b = median_value(vals)
        report.append({"group": g, "n_images": len(items), "n_persons": sum(int(r["n_persons"]) for r in items),
                       "median_brightness": round(b, 1), "dropped": b < args.min_brightness})
        if b < args.min_brightness:
            dark.add(g)
    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / "groups.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(report[0]) if report else ["group"])
        w.writeheader()
        w.writerows(report)
    n_dark = sum(1 for r in rows if r["group"] in dark)
    rows = [r for r in rows if r["group"] not in dark]
    finish_convert(args, rows, f"bỏ {n_thermal} ảnh nhiệt, {n_night} ảnh ban đêm theo metadata, {len(dark)} nhóm tối "
                               f"({n_dark} ảnh), {n_nolabel} ảnh không nhãn, {n_dup} ảnh trùng")


def finish_convert(args: argparse.Namespace, rows: list[dict], note: str) -> None:
    (args.out / "labels").mkdir(parents=True, exist_ok=True)
    for r in rows:
        link(r.pop("_src"), args.out / "images" / r["image"])
        (args.out / "labels" / (Path(r["image"]).stem + ".txt")).write_text(yolo_lines(r.pop("_yolo")))
    write_manifest(args.out / "manifest.csv", rows)
    write_run_config(args.out, "tools/sar_data.py", None, None, vars(args))
    n_people = sum(int(r["n_persons"]) for r in rows)
    print(f"{len(rows)} ảnh, {n_people} người, {len({r['group'] for r in rows})} nhóm; {note}. Lưu tại: {args.out}")


def cmd_split_sample(args: argparse.Namespace) -> None:
    sources = {}
    for spec in args.data:
        name, d = spec.split("=", 1)
        sources[name] = Path(d)
    train_rows, held_rows = [], []
    for name, d in sources.items():
        rows = read_manifest(d / "manifest.csv")
        if name == "heridal" and args.heridal_test_split:
            is_held = [r["split"] == "test" for r in rows]  # phần test của tác giả, đã bỏ trùng với train
        else:
            held = split_groups([r["group"] for r in rows], args.heldout_frac, args.seed)
            is_held = [r["group"] in held for r in rows]
        for r, h in zip(rows, is_held):
            r["_dir"] = d
            (held_rows if h else train_rows).append(r)
    per_source = args.n // len(sources)
    picked = []
    for i, name in enumerate(sources):
        pool = [r for r in train_rows if r["source"] == name and eligible(r, args.max_median_px)]
        n = per_source + (args.n - per_source * len(sources) if i == len(sources) - 1 else 0)
        got = round_robin(pool, n, args.seed)
        if len(got) < n:
            print(f"[cảnh báo] {name}: chỉ có {len(got)}/{n} ảnh đạt điều kiện")
        picked += got
    held_pick = [r for r in held_rows if int(r["n_persons"]) > 0]
    for sub, rows in (("train", picked), ("heldout", held_pick)):
        out = args.out / sub
        if out.exists():
            shutil.rmtree(out)
        (out / "labels").mkdir(parents=True)
        for r in rows:
            d = r.pop("_dir")
            link(d / "images" / r["image"], out / "images" / r["image"])
            shutil.copy(d / "labels" / (Path(r["image"]).stem + ".txt"), out / "labels")
        write_manifest(out / "manifest.csv", rows)
    write_run_config(args.out, "tools/sar_data.py", None, None, vars(args))
    for sub, rows in (("train", picked), ("heldout", held_pick)):
        by = defaultdict(lambda: [0, 0])
        for r in rows:
            by[r["source"]][0] += 1
            by[r["source"]][1] += int(r["n_persons"])
        print(sub, {k: {"anh": v[0], "nguoi": v[1]} for k, v in sorted(by.items())})


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("convert-heridal", "convert-wisard"):
        p = sub.add_parser(name)
        p.add_argument("--src", type=Path, required=True, help="Thư mục đã giải nén")
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--imgsz", type=int, default=1280)
        if name == "convert-wisard":
            p.add_argument("--min-brightness", type=float, default=0.0,
                           help="Bỏ nhóm có trung vị mức xám (0–255) dưới mức này; 0 là không bỏ")
    p = sub.add_parser("split-sample")
    p.add_argument("--data", nargs="+", required=True, help="tên=thư_mục đã chuyển, như heridal=data/processed/heridal")
    p.add_argument("--n", type=int, default=1000)
    p.add_argument("--max-median-px", type=float, default=32.0)
    p.add_argument("--heldout-frac", type=float, default=0.2, help="Tỉ lệ nhóm giữ riêng (nguồn không có split sẵn)")
    p.add_argument("--heridal-test-split", action="store_true", help="HERIDAL giữ riêng đúng phần test (đã bỏ trùng)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", type=Path, required=True)
    return parse_args_with_config(parser)


def main() -> None:
    args = parse_args()
    {"convert-heridal": cmd_convert_heridal, "convert-wisard": cmd_convert_wisard,
     "split-sample": cmd_split_sample}[args.cmd](args)


if __name__ == "__main__":
    main()
