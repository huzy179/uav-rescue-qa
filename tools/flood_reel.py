"""Phim tóm tắt khoảng 80 giây trên cả 10 video lũ đã gán nhãn, để chiếu trong buổi bảo vệ (docs/DEMO_BAO_VE.md).

Mỗi video góp một đoạn: từ --truoc-s giây trước tới --sau-s giây sau **khung đã gán nhãn đầu tiên có ít nhất một người**
(video không có người nào trong nhãn thì lấy khung đã gán nhãn đầu tiên). Quy tắc chỉ đọc nhãn, không đọc kết quả mô
hình, và lấy đủ 10 video theo thứ tự tên file, nên không có chuyện chọn đoạn đẹp. Khung đã gán nhãn dừng --hold-s giây,
vòng xanh lá là người có nhãn được thấy, đỏ là bỏ sót, vàng là báo nhầm, như tools/flood_video.py; dự đoán trên khung
đó lấy từ lần chấm (--run) để khớp số đã báo cáo. Các khung còn lại chạy mô hình (box xanh dương).

Màn kết in hai dòng đếm ở ngưỡng vận hành (conf 0,25, IoU 0,5): trên các khung có trong phim, và trên mọi khung đã gán
nhãn của 10 video. Đây là số người được thấy, không phải AP50; số chính thức ở docs/results/flood.md.

Cho phim xem êm (bản 10/12 bị giật): lấy **mọi khung nguồn, không bỏ khung nào**, phim ra 30 khung/giây, nên video nguồn
24 hay 25 khung/giây phát nhanh hơn khoảng 20–25%; box của mô hình trên các khung thường được làm mượt **chỉ để xem**
(giữ thêm --giu-box khung khi mô hình lỡ một khung, vị trí trung bình trượt), còn khung đã gán nhãn vẽ đúng box của lần
chấm, số đếm không đổi; chuyển cảnh mờ dần thay cho cắt cứng.

Ra <output>/phim_lu.mp4 (H.264, phát trong trình duyệt, PowerPoint, trình phát của Windows), kèm
picks.csv ghi khung đã chọn và số đếm. Video lũ có bản quyền: chỉ chiếu trong buổi bảo vệ (quyết định #12).

Ví dụ:
    .venv/bin/python tools/flood_reel.py --output runs/demo/flood_reel   # cần GPU, khoảng 8 phút
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

# Chạy dạng `python tools/flood_reel.py` thì thư mục tools/ đứng đầu sys.path, không phải gốc dự án.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from console.errors import ImageErrors, match_errors  # noqa: E402
from eval.draw import put_text  # noqa: E402
from eval.metrics import load_yolo_labels  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from tools.flood_video import BLUE, GREEN, RED, YELLOW, labeled_frames, load_run, ring, videos_in  # noqa: E402

W, H = 1280, 720
BG = (24, 20, 16)  # BGR, nền tối như chế độ trình chiếu


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--videos", type=Path, default=Path("data/raw/flood/videos"), help="Thư mục video gốc")
    parser.add_argument("--flood", type=Path, default=Path("data/processed/flood"), help="Tập lũ đã chuyển nhãn")
    parser.add_argument("--split", default="test")
    parser.add_argument("--run", type=Path, default=Path("runs/flood/E2c"), help="Lần chấm trên tập lũ (boxes.csv)")
    parser.add_argument("--model", default="runs/train/E2c_s0/weights/best.pt", help="Mô hình chạy trên các khung còn lại")
    parser.add_argument("--title", default="Đã tinh chỉnh (E2c)", help="Tên mô hình in trên phim")
    parser.add_argument("--imgsz", type=int, default=1280, help="Như configs/experiments/E2c_flood.yaml")
    parser.add_argument("--conf", type=float, default=0.25, help="Ngưỡng conf vận hành")
    parser.add_argument("--iou", type=float, default=0.5, help="Ngưỡng IoU khi so với nhãn")
    parser.add_argument("--truoc-s", type=float, default=3.0, help="Số giây trước khung đã chọn")
    parser.add_argument("--sau-s", type=float, default=1.0, help="Số giây sau khung đã chọn")
    parser.add_argument("--hold-s", type=float, default=2.5, help="Dừng ở khung đã gán nhãn bao nhiêu giây")
    parser.add_argument("--the-s", type=float, default=1.2, help="Thời gian thẻ tên trước mỗi video")
    parser.add_argument("--fps", type=float, default=30.0, help="Số khung mỗi giây của phim ra (mọi khung nguồn đều dùng)")
    parser.add_argument("--giu-box", type=int, default=4, help="Chỉ để xem: giữ box thêm bao nhiêu khung khi mô hình lỡ")
    parser.add_argument("--mo-s", type=float, default=0.3, help="Thời gian chuyển cảnh mờ dần")
    parser.add_argument("--device", default=None)
    parser.add_argument("--output", type=Path, required=True, help="Thư mục ghi phim_lu.mp4, picks.csv")
    return parser


@dataclass
class Count:
    """Đếm ở ngưỡng vận hành: người có nhãn, được thấy, báo nhầm."""

    gt: int = 0
    tp: int = 0
    fp: int = 0

    def add(self, err: ImageErrors, n_gt: int) -> None:
        self.gt, self.tp, self.fp = self.gt + n_gt, self.tp + len(err.tp), self.fp + len(err.fp)


def count_people(label: Path) -> int:
    """Số người trong một file nhãn YOLO (lớp 0); chỉ đếm, không cần cỡ ảnh."""
    return len(load_yolo_labels(label, 1, 1, [0])) if label.exists() else 0


def pick_frame(labeled: dict[int, Path], labels: Path) -> int:
    """Quy tắc chọn: khung đã gán nhãn đầu tiên có ít nhất một người; không có thì khung đã gán nhãn đầu tiên."""
    order = sorted(labeled)
    for index in order:
        if count_people(labels / f"{labeled[index].stem}.txt") > 0:
            return index
    return order[0]


def source_indices(pick: int, src_fps: float, out_fps: float, before_s: float, after_s: float) -> list[int]:
    """Chỉ số khung nguồn cho từng khung ra, đổi nhịp theo thời gian; luôn chứa đúng khung đã chọn."""
    start = max(0, pick - round(before_s * src_fps))
    n_out = round((pick - start) / src_fps * out_fps)
    before = [start + round(k * src_fps / out_fps) for k in range(n_out)]
    after = [pick + round(k * src_fps / out_fps) for k in range(1, round(after_s * out_fps) + 1)]
    return [i for i in before if i < pick] + [pick] + after


def fit(frame: np.ndarray) -> tuple[np.ndarray, float, int, int]:
    """Đặt khung vào nền W×H giữ tỉ lệ (video dọc có viền hai bên); trả nền, tỉ lệ và độ lệch."""
    scale = min(W / frame.shape[1], H / frame.shape[0])
    w, h = round(frame.shape[1] * scale), round(frame.shape[0] * scale)
    canvas = np.full((H, W, 3), BG, np.uint8)
    x0, y0 = (W - w) // 2, (H - h) // 2
    canvas[y0:y0 + h, x0:x0 + w] = cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA)
    return canvas, scale, x0, y0


def to_canvas(boxes: np.ndarray, scale: float, x0: int, y0: int) -> np.ndarray:
    return boxes.reshape(-1, 4) * scale + np.array([x0, y0, x0, y0], float)


def bar(image: np.ndarray, text: str, y: int, size: int = 24, color: tuple[int, int, int] = (255, 255, 255)) -> None:
    cv2.rectangle(image, (0, y), (W, y + size + 16), (0, 0, 0), -1)
    put_text(image, text, (16, y + 8), size, color)


def card(lines: list[tuple[str, int, tuple[int, int, int]]]) -> np.ndarray:
    """Màn chữ: mỗi dòng (chữ, cỡ, màu), căn giữa theo chiều dọc."""
    image = np.full((H, W, 3), BG, np.uint8)
    y = (H - sum(size + 18 for _, size, _ in lines)) // 2
    for text, size, color in lines:
        put_text(image, text, (80, y), size, color)
        y += size + 18
    return image


def tally(c: Count) -> str:
    return f"Cộng dồn các khung có nhãn trong phim: thấy {c.tp}/{c.gt} người · báo nhầm {c.fp}"


def labeled_errors(args: argparse.Namespace, path: Path, w: int, h: int,
                   run: dict[str, tuple[np.ndarray, np.ndarray]]) -> tuple[np.ndarray, np.ndarray, ImageErrors]:
    """So dự đoán của lần chấm với nhãn trên một khung đã gán nhãn, như tools/flood_video.py."""
    gts = load_yolo_labels(args.flood / "labels" / args.split / f"{path.stem}.txt", w, h, [0])
    ign_path = args.flood / "ignore" / args.split / f"{path.stem}.txt"
    ign = load_yolo_labels(ign_path, w, h, [0]) if ign_path.exists() else None
    boxes, confs = run.get(path.name, (np.zeros((0, 4)), np.zeros(0)))
    keep = confs >= args.conf
    return gts, boxes[keep], match_errors(boxes[keep], confs[keep], gts, args.iou, ign)


def whole_set(args: argparse.Namespace, names: list[str], run: dict[str, tuple[np.ndarray, np.ndarray]]) -> Count:
    """Đếm trên mọi khung đã gán nhãn của các video (cỡ ảnh đọc từ file ảnh đã trích)."""
    total = Count()
    for video in names:
        for path in labeled_frames(args.flood / "images" / args.split, video).values():
            h, w = cv2.imread(str(path)).shape[:2]
            gts, _, err = labeled_errors(args, path, w, h, run)
            total.add(err, len(gts))
    return total


def iou(a: np.ndarray, b: np.ndarray) -> float:
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - w * h
    return w * h / union if union > 0 else 0.0


class BoxSmoother:
    """Làm mượt box giữa các khung, chỉ để xem: box khớp khung trước (IoU ≥ 0,3) thì trượt vị trí, box lỡ một khung vẫn
    giữ thêm `keep` khung. Không dùng cho số đếm nào."""

    def __init__(self, keep: int = 4, alpha: float = 0.5) -> None:
        self.keep, self.alpha = keep, alpha
        self.tracks: list[list] = []  # [box, số khung đã lỡ]

    def update(self, boxes: np.ndarray) -> np.ndarray:
        used: set[int] = set()
        for track in self.tracks:
            best, best_iou = -1, 0.3
            for i, b in enumerate(boxes):
                if i not in used and (v := iou(track[0], b)) >= best_iou:
                    best, best_iou = i, v
            if best >= 0:
                used.add(best)
                track[0], track[1] = self.alpha * boxes[best] + (1 - self.alpha) * track[0], 0
            else:
                track[1] += 1
        self.tracks = [t for t in self.tracks if t[1] <= self.keep]
        self.tracks += [[b.astype(float), 0] for i, b in enumerate(boxes) if i not in used]
        return np.array([t[0] for t in self.tracks], float).reshape(-1, 4)


class Writers:
    """Ghi phim H.264 (.mp4) qua ffmpeg đóng gói trong imageio-ffmpeg: phát được trong trình duyệt, PowerPoint, Windows."""

    def __init__(self, folder: Path, fps: float, name: str = "phim_lu", size: tuple[int, int] = (W, H)) -> None:
        import imageio_ffmpeg  # nhóm dev; chỉ cần khi ghi phim

        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder / f"{name}.mp4"
        self.pipe = imageio_ffmpeg.write_frames(
            str(self.path), size, fps=fps, codec="libx264", pix_fmt_in="bgr24", quality=None, macro_block_size=2,
            output_params=["-crf", "20", "-preset", "veryfast", "-movflags", "+faststart"])
        self.pipe.send(None)
        self.fps, self.n = fps, 0
        self.last = np.zeros((size[1], size[0], 3), np.uint8)

    def _put(self, image: np.ndarray) -> None:
        self.pipe.send(np.ascontiguousarray(image).tobytes())
        self.n += 1

    def write(self, image: np.ndarray, seconds: float = 0.0) -> None:
        for _ in range(max(1, round(seconds * self.fps))):
            self._put(image)
        self.last = image

    def show(self, image: np.ndarray, seconds: float, fade_s: float) -> None:
        self.fade_to(image, fade_s)
        self.write(image, seconds)

    def fade_to(self, image: np.ndarray, seconds: float) -> None:
        """Mờ dần từ khung vừa ghi sang `image` (không ghi `image`)."""
        n = round(seconds * self.fps)
        for k in range(1, n):
            self._put(cv2.addWeighted(self.last, 1 - k / n, image, k / n, 0))

    def close(self) -> None:
        self.pipe.close()


def render_clip(video: str, number: int, n_videos: int, args: argparse.Namespace, detector: object,
                run: dict[str, tuple[np.ndarray, np.ndarray]], shown: Count, out: Writers) -> dict[str, object]:
    labeled = labeled_frames(args.flood / "images" / args.split, video)
    pick = pick_frame(labeled, args.flood / "labels" / args.split)
    cap = cv2.VideoCapture(str(args.videos / f"{video}.mp4"))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    wanted = source_indices(pick, src_fps, src_fps, args.truoc_s, args.sau_s)  # mọi khung nguồn, không bỏ khung
    n_people = count_people(args.flood / "labels" / args.split / f"{labeled[pick].stem}.txt")
    title_card = card([(f"{number}/{n_videos}", 30, (160, 160, 160)), (video, 52, (255, 255, 255)),
                    (f"{len(labeled)} khung đã gán nhãn · đoạn quanh khung {pick} ({n_people} người có nhãn)", 26, (200, 200, 200))])
    out.fade_to(title_card, args.mo_s)
    out.write(title_card, args.the_s)
    smoother, fade_next = BoxSmoother(args.giu_box), True
    head = f"{number}/{n_videos} · {video} · {args.title}"
    row: dict[str, object] = {"video": video, "frame": pick, "image": labeled[pick].name}
    index, last = -1, None
    try:
        for target in wanted:
            while index < target:  # đọc tuần tự: tua bằng CAP_PROP_POS_FRAMES lệch khung với mp4
                ok, frame = cap.read()
                if not ok:
                    break
                index += 1
                last = frame
            if last is None or index < target:
                break
            canvas, scale, x0, y0 = fit(last)
            thick = 2
            if target == pick:
                gts, boxes, err = labeled_errors(args, labeled[pick], last.shape[1], last.shape[0], run)
                shown.add(err, len(gts))
                row.update(gt=len(gts), tp=len(err.tp), fn=len(err.fn), fp=len(err.fp))
                g, p = to_canvas(gts, scale, x0, y0), to_canvas(boxes, scale, x0, y0)
                for b in p.astype(int):
                    cv2.rectangle(canvas, (b[0], b[1]), (b[2], b[3]), BLUE, thick)
                for _, j in err.tp:
                    ring(canvas, g[j], GREEN, 3)
                for j in err.fn:
                    ring(canvas, g[j], RED, 4)
                for i in err.fp:
                    ring(canvas, p[i], YELLOW, 3)
                bar(canvas, head, 0)
                bar(canvas, f"KHUNG ĐÃ GÁN NHÃN: thấy {len(err.tp)}/{len(gts)} · bỏ sót {len(err.fn)} · báo nhầm {len(err.fp)}",
                    H - 2 * 40, 24, (120, 230, 255))
                bar(canvas, tally(shown), H - 40, 20, (200, 200, 200))
                out.fade_to(canvas, args.mo_s)  # vòng hiện dần, không bật đột ngột
                out.write(canvas, args.hold_s)
                fade_next = True
                continue
            dets, _ = detector.detect(last, target, target / src_fps)  # type: ignore[attr-defined]
            boxes = smoother.update(to_canvas(np.array([d.box_px for d in dets], float), scale, x0, y0))
            for b in boxes.astype(int):
                cv2.rectangle(canvas, (b[0], b[1]), (b[2], b[3]), BLUE, thick)
            bar(canvas, head, 0)
            bar(canvas, tally(shown), H - 40, 20, (200, 200, 200))
            if fade_next:
                out.fade_to(canvas, args.mo_s)
                fade_next = False
            out.write(canvas)
    finally:
        cap.release()
    print(f"{video}: khung {pick}, {row.get('tp', '?')}/{row.get('gt', '?')} người, báo nhầm {row.get('fp', '?')}")
    return row


def main() -> None:
    args = parse_args_with_config(build_parser())
    names = [v for v in videos_in(args.flood / "images" / args.split) if (args.videos / f"{v}.mp4").exists()]
    if not names:
        raise SystemExit(f"Không có video nào trong {args.videos} khớp tập {args.split}")
    from edge.detector import YoloDetector  # ultralytics chỉ nạp ở đây, khi thật sự chạy

    detector = YoloDetector(args.model, mode="full", imgsz=args.imgsz, conf=args.conf, device=args.device)
    run = load_run(args.run)
    total = whole_set(args, names, run)
    out = Writers(args.output, args.fps)
    white, grey = (255, 255, 255), (190, 190, 190)
    out.show(card([(f"{len(names)} trận lũ thật, quay bằng UAV", 52, white),
                    (f"Mỗi video một đoạn quanh khung đã gán nhãn đầu tiên có người, đủ {len(names)} video", 26, grey),
                    ("Quy tắc chỉ đọc nhãn, không đọc kết quả mô hình: không chọn đoạn đẹp", 26, grey),
                    (f"Mô hình: {args.title} · conf {args.conf:g} · IoU {args.iou:g}".replace(".", ","), 26, grey),
                    ("Xanh lá: thấy · Đỏ: bỏ sót · Vàng: báo nhầm · Xanh dương: box của mô hình", 26, (120, 230, 255))]), 4.0, args.mo_s)
    shown, rows = Count(), []
    try:
        for k, video in enumerate(names, 1):
            rows.append(render_clip(video, k, len(names), args, detector, run, shown, out))
        out.show(card([("Trong phim", 30, grey),
                        (f"Thấy {shown.tp}/{shown.gt} người có nhãn · báo nhầm {shown.fp}", 44, white),
                        (f"Trên mọi khung đã gán nhãn của {len(names)} video", 30, grey),
                        (f"Thấy {total.tp}/{total.gt} người có nhãn · báo nhầm {total.fp}", 44, white),
                        ("Số người được thấy ở ngưỡng vận hành, không phải AP50 (docs/results/flood.md)", 24, grey),
                        ("Video lũ có bản quyền: chỉ chiếu trong buổi bảo vệ", 24, (90, 90, 230))]), 6.0, args.mo_s)
        out.fade_to(np.zeros((H, W, 3), np.uint8), 2 * args.mo_s)
    finally:
        out.close()
    with (args.output / "picks.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["video", "frame", "image", "gt", "tp", "fn", "fp"])
        writer.writeheader()
        writer.writerows(rows)
        writer.writerow({"video": "TONG_PHIM", "gt": shown.gt, "tp": shown.tp, "fp": shown.fp})
        writer.writerow({"video": "TONG_10_VIDEO", "gt": total.gt, "tp": total.tp, "fp": total.fp})
    print(f"{out.path}: {out.n / args.fps:.0f} giây; trong phim thấy {shown.tp}/{shown.gt}, "
          f"mọi khung đã gán nhãn thấy {total.tp}/{total.gt}")


if __name__ == "__main__":
    main()
