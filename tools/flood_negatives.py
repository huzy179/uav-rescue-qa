"""Mẫu âm từ khung lũ không người (V6, phần còn lại sau TTA).

Video lũ quay bằng drone, khác hẳn 9 nguồn của tập test đã khoá, được chia theo video: một phần làm mẫu âm khi huấn luyện,
phần giữ riêng chỉ để đếm báo nhầm. Chia bằng seed cố định trước khi chạy mô hình nào. Mỗi khung phải được người duyệt là
không có người; khung có người hay không chắc thì bỏ, vì một người tí hon bị dạy thành nền sẽ hại đúng thứ cần tìm.

    .venv/bin/python tools/flood_negatives.py sample --videos data/raw/flood_neg/videos --out data/processed/flood_neg
    .venv/bin/python scripts/run_baseline.py --source data/processed/flood_neg/<split>/images ...   # boxes.csv
    .venv/bin/python tools/flood_negatives.py review --out data/processed/flood_neg --boxes train=<boxes.csv> heldout=<boxes.csv>
    # mở data/processed/flood_neg/review.html, duyệt, bấm "Tải CSV", lưu thành data/processed/flood_neg/review.csv
    .venv/bin/python tools/flood_negatives.py build --out data/processed/flood_neg --boxes <boxes.csv của train>
    .venv/bin/python tools/flood_negatives.py compare --out data/processed/flood_neg --runs A=<boxes.csv> B=<boxes.csv>

Ảnh lũ có bản quyền: chỉ để trong data/ (không lên git), không đưa lên mạng.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import subprocess
from collections import defaultdict
from pathlib import Path
from typing import Iterable

import numpy as np

LABELS = ("khong_nguoi", "co_nguoi", "khong_ro")


def pick_heldout(videos: Iterable[str], n: int, seed: int) -> list[str]:
    """Chọn n video giữ riêng bằng seed cố định (sắp xếp tên trước để không phụ thuộc thứ tự đọc thư mục)."""
    names = sorted(set(videos))
    if not 0 < n < len(names):
        raise ValueError(f"Cần 0 < n < {len(names)} video, nhận n = {n}")
    return sorted(random.Random(seed).sample(names, n))


def frame_times(duration_s: float, every_s: float, skip_s: float) -> list[int]:
    """Các mốc giây lấy khung: từ skip_s, cách nhau every_s, dừng trước duration_s − skip_s."""
    times, t = [], skip_s
    while t < duration_s - skip_s:
        times.append(int(round(t)))
        t += every_s
    return times


def frame_name(video: str, t_s: int) -> str:
    """Tên ảnh của khung ở giây t_s."""
    return f"{video}_t{t_s:05d}.jpg"


def video_of(image: str) -> str:
    """Tên video từ tên ảnh (ngược với frame_name)."""
    m = re.match(r"^(.+)_t\d{5}\.jpg$", image)
    if not m:
        raise ValueError(f"Tên ảnh không đúng dạng <video>_tNNNNN.jpg: {image}")
    return m.group(1)


def ffmpeg_exe() -> str:
    """Đường dẫn ffmpeg đi kèm imageio-ffmpeg (OpenCV không đọc được mọi codec của YouTube như AV1)."""
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def video_duration(path: Path) -> float:
    """Thời lượng video (giây), đọc từ dòng Duration của ffmpeg."""
    out = subprocess.run([ffmpeg_exe(), "-i", str(path)], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", out)
    if not m:
        raise RuntimeError(f"Không đọc được thời lượng của {path}")
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def cmd_sample(args: argparse.Namespace) -> None:
    """Tách khung, chia video thành train / heldout, ghi manifest.csv."""
    videos = sorted(args.videos.glob("*.mp4"))
    held = set(pick_heldout([v.stem for v in videos], args.heldout_n, args.seed))
    rows = []
    for v in videos:
        split = "heldout" if v.stem in held else "train"
        out_dir = args.out / split / "images"
        out_dir.mkdir(parents=True, exist_ok=True)
        for t in frame_times(video_duration(v), args.every_s, args.skip_s):
            name = frame_name(v.stem, t)
            target = out_dir / name
            if not target.exists():
                subprocess.run([ffmpeg_exe(), "-loglevel", "error", "-ss", str(t), "-i", str(v), "-frames:v", "1",
                                "-q:v", "2", str(target)], check=True)
            rows.append({"image": name, "video": v.stem, "split": split, "t_s": t})
        print(f"{v.stem}: {split}, {sum(r['video'] == v.stem for r in rows)} khung")
    write_csv(args.out / "manifest.csv", rows, ["image", "video", "split", "t_s"])
    print(f"Giữ riêng (seed {args.seed}): {', '.join(sorted(held))}. Tổng {len(rows)} khung → {args.out / 'manifest.csv'}")


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    """Ghi CSV UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def read_csv(path: Path) -> list[dict[str, str]]:
    """Đọc CSV thành danh sách dict."""
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_boxes(path: Path, conf: float) -> dict[str, list[list[float]]]:
    """boxes.csv của run_baseline → {ảnh: [[x1, y1, x2, y2, conf], ...]} với conf ≥ ngưỡng."""
    out: dict[str, list[list[float]]] = defaultdict(list)
    for r in read_csv(path):
        if float(r["conf"]) >= conf:
            out[r["image"]].append([float(r[k]) for k in ("x1", "y1", "x2", "y2", "conf")])
    return out


def read_review(path: Path) -> dict[str, str]:
    """review.csv (image, nhan) → {ảnh: nhãn}; nhãn lạ thì báo lỗi."""
    out = {}
    for r in read_csv(path):
        if r["nhan"] not in LABELS:
            raise ValueError(f"Nhãn lạ '{r['nhan']}' ở {r['image']}; chỉ nhận {', '.join(LABELS)}")
        out[r["image"]] = r["nhan"]
    return out


def review_items(manifest: list[dict[str, str]], boxes: dict[str, dict[str, list[list[float]]]],
                 hard_only: set[str]) -> list[dict]:
    """Danh sách khung cần duyệt. Với split trong hard_only chỉ lấy khung mô hình có báo ít nhất một box (mẫu âm khó)."""
    items = []
    for r in manifest:
        b = boxes.get(r["split"], {}).get(r["image"], [])
        if r["split"] in hard_only and not b:
            continue
        items.append({"image": r["image"], "src": f"{r['split']}/images/{r['image']}", "video": r["video"],
                      "split": r["split"], "boxes": b})
    return items


def cmd_review(args: argparse.Namespace) -> None:
    """Dựng review.html: duyệt từng khung bằng phím, lưu trong trình duyệt, xuất review.csv."""
    manifest = read_csv(args.out / "manifest.csv")
    boxes = {}
    for spec in args.boxes:
        split, path = spec.split("=", 1)
        boxes[split] = read_boxes(Path(path), args.conf)
    items = review_items(manifest, boxes, set(args.hard_only))
    html = REVIEW_HTML.replace("__DATA__", json.dumps(items)).replace("__CONF__", str(args.conf))
    (args.out / "review.html").write_text(html, encoding="utf-8")
    by = defaultdict(int)
    for it in items:
        by[it["split"]] += 1
    print(f"{len(items)} khung cần duyệt ({dict(by)}) → {args.out / 'review.html'}")


def negatives(manifest: list[dict[str, str]], review: dict[str, str], split: str,
              boxes: dict[str, list[list[float]]] | None) -> list[str]:
    """Ảnh của split đã duyệt là không người; nếu có boxes thì chỉ lấy khung mô hình báo nhầm (mẫu âm khó)."""
    out = []
    for r in manifest:
        if r["split"] != split or review.get(r["image"]) != "khong_nguoi":
            continue
        if boxes is not None and not boxes.get(r["image"]):
            continue
        out.append(r["image"])
    return out


def cmd_build(args: argparse.Namespace) -> None:
    """Ghi train_negatives.txt (đường dẫn tuyệt đối, train.py nhận file .txt) và đếm theo video."""
    manifest = read_csv(args.out / "manifest.csv")
    review = read_review(args.out / "review.csv")
    boxes = read_boxes(args.boxes, args.conf) if args.boxes else None
    names = negatives(manifest, review, "train", boxes)
    paths = [str((args.out / "train" / "images" / n).resolve()) for n in names]
    (args.out / "train_negatives.txt").write_text("\n".join(paths) + "\n", encoding="utf-8")
    per = defaultdict(int)
    for n in names:
        per[video_of(n)] += 1
    print(f"{len(names)} mẫu âm từ {len(per)} video: {dict(sorted(per.items()))} → {args.out / 'train_negatives.txt'}")


def false_alarms(images: list[str], boxes: dict[str, list[list[float]]]) -> np.ndarray:
    """Số box mỗi khung (trên khung không người, mọi box là báo nhầm)."""
    return np.array([len(boxes.get(i, [])) for i in images], dtype=float)


def bootstrap_by_video(images: list[str], values: dict[str, np.ndarray], n: int, seed: int) -> dict[str, tuple[float, float, float]]:
    """Trung bình mỗi khung và khoảng tin cậy 95% bootstrap theo video, cho từng dãy giá trị (cùng một lần lấy mẫu)."""
    videos = sorted({video_of(i) for i in images})
    idx = {v: np.array([k for k, i in enumerate(images) if video_of(i) == v]) for v in videos}
    rng = np.random.default_rng(seed)
    draws = {k: [] for k in values}
    for _ in range(n):
        pick = np.concatenate([idx[v] for v in rng.choice(videos, size=len(videos), replace=True)])
        for k, arr in values.items():
            draws[k].append(arr[pick].mean())
    return {k: (float(arr.mean()), float(np.percentile(draws[k], 2.5)), float(np.percentile(draws[k], 97.5)))
            for k, arr in values.items()}


def cmd_compare(args: argparse.Namespace) -> None:
    """Báo nhầm mỗi khung trên các khung giữ riêng đã duyệt là không người; so cặp A − B, bootstrap theo video."""
    manifest = read_csv(args.out / "manifest.csv")
    review = read_review(args.out / "review.csv")
    images = [r["image"] for r in manifest if r["split"] == "heldout" and review.get(r["image"]) == "khong_nguoi"]
    runs = {}
    for spec in args.runs:
        name, path = spec.split("=", 1)
        runs[name] = false_alarms(images, read_boxes(Path(path), args.conf))
    names = list(runs)
    values = dict(runs)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            values[f"{a} - {b}"] = runs[a] - runs[b]
    stats = bootstrap_by_video(images, values, args.n_boot, args.seed)
    rows = [{"so_sanh": k, "bao_nham_moi_khung": round(m, 3), "ci_low": round(lo, 3), "ci_high": round(hi, 3),
             "co_y_nghia": "" if k in runs else ("có" if lo > 0 or hi < 0 else "không")} for k, (m, lo, hi) in stats.items()]
    write_csv(args.output, rows, ["so_sanh", "bao_nham_moi_khung", "ci_low", "ci_high", "co_y_nghia"])
    n_vid = len({video_of(i) for i in images})
    print(f"{len(images)} khung không người từ {n_vid} video giữ riêng, conf {args.conf}")
    for r in rows:
        print(f"  {r['so_sanh']}: {r['bao_nham_moi_khung']} ({r['ci_low']}–{r['ci_high']}) {r['co_y_nghia']}")
    print(f"→ {args.output}")


REVIEW_HTML = """<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Duyệt mẫu âm</title><style>
body{margin:0;background:#111;color:#eee;font:15px system-ui}#bar{position:sticky;top:0;background:#222;padding:8px 12px;z-index:2;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
#wrap{position:relative;margin:0 auto}#wrap.fit{max-width:100vw}#wrap.fit img{width:100%}#wrap img{display:block}
.b{position:absolute;border:2px solid #ff4d4d;box-sizing:border-box;pointer-events:none}
.k{display:inline-block;padding:2px 8px;border-radius:4px;background:#333;margin-right:4px}.khong_nguoi{color:#5f5}.co_nguoi{color:#f66}.khong_ro{color:#fc4}
button{font:inherit;padding:4px 10px}</style></head><body>
<div id="bar"><b id="pos"></b><span id="meta"></span><span id="lab"></span>
<span><span class="k">1</span>không người <span class="k">2</span>có người <span class="k">3</span>không rõ / không phải góc drone
<span class="k">←→</span>đi <span class="k">Z</span>phóng 1:1 <span class="k">B</span>ẩn box <span class="k">U</span>tới khung chưa duyệt</span>
<span id="done"></span><button id="dl">Tải CSV</button></div>
<div id="wrap" class="fit"><img id="img"></div>
<script>
const D=__DATA__,KEY='flood_neg_review',L=JSON.parse(localStorage.getItem(KEY)||'{}');let i=0,showB=true;
const img=document.getElementById('img'),wrap=document.getElementById('wrap');
function boxes(){wrap.querySelectorAll('.b').forEach(e=>e.remove());if(!showB)return;const s=img.clientWidth/img.naturalWidth;
for(const[x1,y1,x2,y2]of D[i].boxes){const e=document.createElement('div');e.className='b';const p=6;
Object.assign(e.style,{left:(x1*s-p)+'px',top:(y1*s-p)+'px',width:((x2-x1)*s+2*p)+'px',height:((y2-y1)*s+2*p)+'px'});wrap.appendChild(e)}}
function show(){const d=D[i];img.src=d.src;document.getElementById('pos').textContent=(i+1)+' / '+D.length;
document.getElementById('meta').textContent=d.video+' · '+d.split+' · '+d.boxes.length+' box (conf ≥ __CONF__)';
const l=L[d.image]||'';const e=document.getElementById('lab');e.textContent=l?l.replace('_',' '):'chưa duyệt';e.className=l;
document.getElementById('done').textContent='đã duyệt '+D.filter(x=>L[x.image]).length+' / '+D.length}
img.onload=boxes;window.onresize=boxes;
function set(v){L[D[i].image]=v;localStorage.setItem(KEY,JSON.stringify(L));if(i<D.length-1)i++;show()}
document.onkeydown=e=>{const k=e.key.toLowerCase();if(k==='1')set('khong_nguoi');else if(k==='2')set('co_nguoi');else if(k==='3')set('khong_ro');
else if(k==='arrowright'&&i<D.length-1){i++;show()}else if(k==='arrowleft'&&i>0){i--;show()}
else if(k==='z'){wrap.classList.toggle('fit');boxes()}else if(k==='b'){showB=!showB;boxes()}
else if(k==='u'){const j=D.findIndex(x=>!L[x.image]);if(j>=0){i=j;show()}}else return;e.preventDefault()};
document.getElementById('dl').onclick=()=>{const rows=['image,nhan'].concat(D.filter(x=>L[x.image]).map(x=>x.image+','+L[x.image]));
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.join('\\n')+'\\n'],{type:'text/csv'}));a.download='review.csv';a.click()};
show();
</script></body></html>
"""


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample", help="Tách khung và chia video train / heldout")
    s.add_argument("--videos", type=Path, required=True, help="Thư mục video .mp4")
    s.add_argument("--out", type=Path, required=True, help="Thư mục ra (data/processed/flood_neg)")
    s.add_argument("--every-s", type=float, default=5.0, help="Khoảng cách giữa hai khung (giây)")
    s.add_argument("--skip-s", type=float, default=2.0, help="Bỏ bấy nhiêu giây ở đầu và cuối video")
    s.add_argument("--heldout-n", type=int, default=4, help="Số video giữ riêng để đếm báo nhầm")
    s.add_argument("--seed", type=int, default=0, help="Seed chọn video giữ riêng")
    r = sub.add_parser("review", help="Dựng trang duyệt review.html")
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--boxes", nargs="*", default=[], help="split=đường dẫn boxes.csv, để vẽ box mô hình báo")
    r.add_argument("--hard-only", nargs="*", default=["train"], help="Split chỉ duyệt khung có box (mẫu âm khó)")
    r.add_argument("--conf", type=float, default=0.25, help="Ngưỡng box được vẽ")
    b = sub.add_parser("build", help="Ghi train_negatives.txt từ review.csv")
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--boxes", type=Path, default=None, help="boxes.csv của split train: chỉ lấy khung có box (mẫu âm khó)")
    b.add_argument("--conf", type=float, default=0.25)
    c = sub.add_parser("compare", help="So báo nhầm mỗi khung trên khung giữ riêng không người")
    c.add_argument("--out", type=Path, required=True)
    c.add_argument("--runs", nargs="+", required=True, help="tên=đường dẫn boxes.csv của split heldout")
    c.add_argument("--conf", type=float, default=0.25)
    c.add_argument("--n-boot", type=int, default=1000)
    c.add_argument("--seed", type=int, default=0)
    c.add_argument("--output", type=Path, required=True, help="CSV kết quả")
    return p.parse_args()


def main() -> None:
    """Chạy lệnh con."""
    args = parse_args()
    {"sample": cmd_sample, "review": cmd_review, "build": cmd_build, "compare": cmd_compare}[args.cmd](args)


if __name__ == "__main__":
    main()
