#!/usr/bin/env bash
# Lệnh cho demo bảo vệ. Mỗi lệnh chỉ gọi script hay module đã có; file này không thêm logic nào ảnh hưởng tới số liệu.
# Kịch bản nói và thời gian từng màn: docs/DEMO_BAO_VE.md; lời nói: docs/THUYET_TRINH.md, slide 27.
#
#   ./run.sh kiem-tra        Trước buổi bảo vệ: dựng lại trình chiếu và đối chiếu số, soát video, cổng, chạy test
#   ./run.sh trinh-chieu     DEMO: http://127.0.0.1:8600 (tự mở trình duyệt). Phím → đi theo mạch
#                            0 → 1 → 9 Lũ thật → 10 Thước pixel → 6 Cắt sóng → 5 Chỉ huy → 7 → 8;
#                            màn 2, 3, 4 (số liệu, khi được hỏi) mở bằng phím số
#   ./run.sh lu-tron [video] Khi được hỏi: trọn một video lũ đã gán nhãn, không cắt ghép
#                            (mặc định nidarx-flood-1; video thứ hai: thainguyen-6W-QUHCh4ok)
#   ./run.sh phim-lu         Khi được hỏi "còn các trận lũ khác?": phim 79 giây, một đoạn ngắn của cả 10 video lũ
#   ./run.sh dung            Tắt trình chiếu còn chạy (cổng 8600)
#
# Dựng lại dữ liệu demo (cần GPU, chỉ khi thiếu) gọi thẳng các công cụ trong tools/: xem docs/DEMO_BAO_VE.md.
# Biến môi trường: MO_TRINH_DUYET=0 ./run.sh trinh-chieu   Không tự mở trình duyệt
set -euo pipefail
cd "$(dirname "$0")"

PY=.venv/bin/python
SHOW_DATA=runs/demo/show
REEL=runs/demo/flood_reel
FULL=runs/demo/flood_full
REAL=runs/demo/flood_show
PORTS=(8600)

# ── Tiện ích ──────────────────────────────────────────────────────────────────────────────────────────────────────

# Mở URL bằng trình duyệt của Windows (WSL) hoặc của Linux, sau khi cổng đã sẵn sàng; chạy nền, không chặn lệnh chính.
mo_trinh_duyet() {  # mo_trinh_duyet <url> <cổng>
  [ "${MO_TRINH_DUYET:-1}" = 1 ] || return 0
  local url=$1 port=$2
  (
    for _ in $(seq 1 120); do
      curl -s -o /dev/null "http://127.0.0.1:$port/" && break
      sleep 0.25
    done
    if command -v explorer.exe >/dev/null; then explorer.exe "$url" >/dev/null 2>&1 || true
    elif command -v xdg-open >/dev/null; then xdg-open "$url" >/dev/null 2>&1 || true
    fi
  ) &
}

# Mở một video bằng trình phát mặc định. Trên WSL: chép sang thư mục tạm của Windows trước, vì phát thẳng từ \\wsl$
# phải đọc qua chia sẻ mạng ảo, dễ giật.
mo_video() {  # mo_video <file .mp4>
  [ -s "$1" ] || { echo "Chưa có $1" >&2; exit 1; }
  echo "Video lũ có bản quyền: chỉ chiếu trong buổi bảo vệ."
  if command -v explorer.exe >/dev/null && command -v cmd.exe >/dev/null; then
    local win_tmp
    win_tmp=$(wslpath -u "$(cmd.exe /c 'echo %TEMP%' 2>/dev/null | tr -d '\r')")
    cp -u "$1" "$win_tmp/"
    echo "Mở $win_tmp/$(basename "$1") (đã chép sang ổ Windows)"
    explorer.exe "$(wslpath -w "$win_tmp/$(basename "$1")")" || true
  elif command -v xdg-open >/dev/null; then xdg-open "$1"
  else echo "Mở bằng tay: $1"; fi
}

cong_ban() {  # cong_ban <cổng>: thành công nếu có tiến trình đang nghe
  ss -ltnH "sport = :$1" 2>/dev/null | grep -q .
}

can_cong_trong() {  # dừng sớm với lời nhắc rõ ràng, thay vì để lệnh con báo lỗi bind khó đọc
  local p
  for p in "$@"; do
    if cong_ban "$p"; then
      echo "Cổng $p đang bận (lần chạy trước chưa tắt?). Chạy: ./run.sh dung" >&2
      exit 1
    fi
  done
}

# ── Lệnh ──────────────────────────────────────────────────────────────────────────────────────────────────────────

CMD="${1:-giup}"
[ $# -gt 0 ] && shift

case "$CMD" in
  kiem-tra)
    loi=0
    echo "═══ 1/2 Trình chiếu: dựng lại và đối chiếu mọi số với nguồn"
    if $PY -m showcase.build; then echo "  OK     dữ liệu trình chiếu ($SHOW_DATA)"; else echo "  THIẾU  dữ liệu trình chiếu"; loi=1; fi
    if [ -s "$REAL/nidarx-flood-1.mp4" ]; then echo "  OK     video màn 9 Lũ thật ($REAL)"; else echo "  THIẾU  video màn 9 Lũ thật (tools/flood_show.py)"; loi=1; fi
    if [ -s runs/demo/pixel_ruler/ruler.json ]; then echo "  OK     màn 10 Thước pixel (runs/demo/pixel_ruler)"; else echo "  THIẾU  màn 10 Thước pixel (tools/pixel_ruler.py)"; loi=1; fi
    for v in nidarx-flood-1 thainguyen-6W-QUHCh4ok; do
      if [ -s "$FULL/$v.mp4" ]; then echo "  OK     video lũ trọn vẹn $v"; else echo "  (chưa) video lũ trọn vẹn $v (tools/flood_full.py)"; fi
    done
    if [ -s "$REEL/phim_lu.mp4" ]; then echo "  OK     phim tóm tắt tập lũ ($REEL)"; else echo "  (chưa) phim tóm tắt tập lũ (tools/flood_reel.py)"; fi
    if cong_ban 8600; then echo "  THIẾU  cổng 8600 trống (./run.sh dung)"; loi=1; else echo "  OK     cổng 8600 trống"; fi
    echo
    echo "═══ 2/2 Test"
    .venv/bin/pytest -q || loi=1
    echo
    if [ $loi = 0 ]; then echo "TẤT CẢ ĐỦ. Lệnh trình bày: ./run.sh trinh-chieu"; else echo "CÒN THIẾU, xem các dòng THIẾU ở trên."; fi
    exit $loi
    ;;

  trinh-chieu)
    can_cong_trong 8600
    # Dựng chỉ khi chưa có dữ liệu (mất khoảng 9 giây); kiem-tra luôn dựng lại và đối chiếu số.
    [ -s "$SHOW_DATA/data.json" ] || $PY -m showcase.build
    mo_trinh_duyet "http://127.0.0.1:8600" 8600
    echo "Mở trang khoảng một phút trước khi bắt đầu để video tải hết."
    echo "Phím: → tiếp · ← lùi · 0–9 nhảy màn · P Thước pixel · cách = hành động · F toàn màn hình · M tắt tiếng"
    exec $PY -m showcase --data "$SHOW_DATA"
    ;;

  phim-lu) mo_video "$REEL/phim_lu.mp4" ;;

  lu-tron) mo_video "$FULL/${1:-nidarx-flood-1}.mp4" ;;

  dung)
    tat=0
    for p in "${PORTS[@]}"; do
      if cong_ban "$p"; then fuser -k "$p/tcp" >/dev/null 2>&1 && echo "Đã tắt tiến trình trên cổng $p"; tat=1; fi
    done
    [ $tat = 1 ] || echo "Không có gì đang chạy trên ${PORTS[*]}."
    ;;

  giup|help|-h|--help)
    sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'
    ;;

  *)
    echo "Không có lệnh '$CMD'. Xem: ./run.sh giup" >&2
    exit 1
    ;;
esac
