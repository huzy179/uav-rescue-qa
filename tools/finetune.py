"""Tinh chỉnh tiếp một mô hình đã hội tụ với tốc độ học nhỏ, không warmup (V6 mẫu âm).

`training/train.py` (đã khoá) để Ultralytics tự chọn optimizer: với ~23 nghìn lượt nó chọn AdamW lr 0,002 kèm 3 epoch
warmup. Từ best.pt của E2c, lịch đó kéo mAP50 val từ 0,782 xuống 0,705 ở epoch 3 và sau 10 epoch chỉ về 0,766
(`runs/train/E2cctl_s0/results.csv`, docs/results/hard_negatives.md). Công cụ này giống train.py nhưng đặt optimizer,
lr0 và warmup tường minh; dùng lại write_data_yaml của train.py để data.yaml như cũ.

    .venv/bin/python tools/finetune.py --config configs/experiments/E2cctl2_s0.yaml --device 0
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edge.device import pick_device  # noqa: E402
from eval.report import write_run_config  # noqa: E402
from shared.config import parse_args_with_config  # noqa: E402
from training.train import write_data_yaml  # noqa: E402


def parse_args() -> argparse.Namespace:
    """Đọc tham số dòng lệnh (có thể lấy mặc định từ --config)."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--train", type=Path, nargs="+", required=True, help="Thư mục ảnh hoặc file .txt danh sách ảnh")
    parser.add_argument("--val", type=Path, nargs="+", required=True, help="Thư mục ảnh kiểm định")
    parser.add_argument("--model", required=True, help="Trọng số đã huấn luyện để tinh chỉnh tiếp (best.pt)")
    parser.add_argument("--imgsz", type=int, default=1280)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch", type=int, default=4)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--optimizer", default="AdamW", help="SGD, AdamW…; không dùng auto")
    parser.add_argument("--lr0", type=float, default=1e-4, help="Tốc độ học đầu")
    parser.add_argument("--lrf", type=float, default=0.01, help="Tốc độ học cuối = lr0 × lrf (lịch cos)")
    parser.add_argument("--warmup-epochs", type=float, default=0.0, help="Số epoch warmup (0: không warmup)")
    parser.add_argument("--flipud", type=float, default=0.5)
    parser.add_argument("--close-mosaic", type=int, default=10, help="Tắt mosaic ở N epoch cuối (10 = như cuối E2c)")
    parser.add_argument("--scale", type=float, default=0.5)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--device", default=None)
    parser.add_argument("--output", type=Path, required=True)
    return parse_args_with_config(parser)


def train_kwargs(args: argparse.Namespace, data_yaml: Path, device: Any) -> dict[str, Any]:
    """Tham số cho YOLO.train: như training/train.py, thêm optimizer, lr0, lrf, warmup tường minh."""
    if args.optimizer.lower() == "auto":
        raise ValueError("optimizer=auto bỏ qua lr0; hãy đặt tường minh (SGD, AdamW…)")
    return {
        "data": str(data_yaml), "imgsz": args.imgsz, "epochs": args.epochs, "patience": args.epochs,
        "batch": args.batch, "seed": args.seed, "deterministic": True, "cos_lr": True,
        "optimizer": args.optimizer, "lr0": args.lr0, "lrf": args.lrf, "warmup_epochs": args.warmup_epochs,
        "close_mosaic": args.close_mosaic, "flipud": args.flipud, "scale": args.scale,
        "workers": args.workers, "device": device,
        "project": str(args.output.resolve().parent), "name": args.output.name, "exist_ok": True,
    }


def main() -> None:
    """Tinh chỉnh tiếp rồi ghi run_config.json."""
    args = parse_args()
    from ultralytics import YOLO

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    device = pick_device(args.device)
    data_yaml = write_data_yaml([Path(p) for p in args.train], [Path(p) for p in args.val], output)
    YOLO(args.model).train(**train_kwargs(args, data_yaml, device))
    write_run_config(output, Path(__file__).name, args.model, device, vars(args))
    print(f"Kết quả lưu tại: {output}")


if __name__ == "__main__":
    main()
