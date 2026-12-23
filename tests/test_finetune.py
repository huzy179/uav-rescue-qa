"""Tinh chỉnh tiếp với lr nhỏ (tools/finetune.py): tham số truyền cho YOLO.train, không cần mô hình."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.finetune import train_kwargs  # noqa: E402


def _args(**kw: object) -> argparse.Namespace:
    base = dict(imgsz=1280, epochs=10, batch=4, seed=0, optimizer="AdamW", lr0=1e-4, lrf=0.01, warmup_epochs=0.0,
                close_mosaic=10, flipud=0.5, scale=0.5, workers=8, output=Path("runs/train/X_s0"))
    base.update(kw)
    return argparse.Namespace(**base)


def test_optimizer_lr_warmup_duoc_dat_tuong_minh() -> None:
    k = train_kwargs(_args(), Path("d.yaml"), "0")
    assert (k["optimizer"], k["lr0"], k["lrf"], k["warmup_epochs"]) == ("AdamW", 1e-4, 0.01, 0.0)
    # giữ như training/train.py
    assert k["cos_lr"] is True and k["deterministic"] is True and k["close_mosaic"] == 10
    assert k["name"] == "X_s0" and k["project"].endswith("runs/train")
    # không dừng sớm giữa chừng: patience bằng số epoch
    assert k["patience"] == 10


def test_khong_nhan_optimizer_auto() -> None:
    with pytest.raises(ValueError):
        train_kwargs(_args(optimizer="auto"), Path("d.yaml"), "0")
