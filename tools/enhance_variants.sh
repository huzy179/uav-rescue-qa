#!/usr/bin/env bash
# V3: tạo bản sao ảnh đã tăng sáng cho mọi biến thể (tools/enhance_images.py). Đối số: <thư mục ảnh> <tên tập>.
set -euo pipefail
cd "$(dirname "$0")/.."
SRC="$1"; NAME="$2"; PY=.venv/bin/python; T=tools/enhance_images.py; D=data/processed/enhance
$PY $T --src "$SRC" --dst $D/none/$NAME --method none
for c in 1 2 3; do $PY $T --src "$SRC" --dst $D/clahe$c/$NAME --method clahe --clip $c; done
$PY $T --src "$SRC" --dst $D/gamma08/$NAME --method gamma --gamma 0.8
$PY $T --src "$SRC" --dst $D/gamma06/$NAME --method gamma --gamma 0.6
