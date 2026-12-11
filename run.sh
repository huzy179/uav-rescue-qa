#!/usr/bin/env bash
# Mọi lệnh cho buổi bảo vệ 15/12, gom vào một chỗ, tên ngắn và có sẵn tham số mặc định.
# Mỗi lệnh chỉ gọi script hay module đã có; file này không thêm logic nào ảnh hưởng tới số liệu.
# Kịch bản nói và thời gian từng màn: docs/DEMO_BAO_VE.md.
#
# ─── Thứ tự dùng ngày bảo vệ ───────────────────────────────────────────────────────────────────────────────────────
#   ./run.sh kiem-tra        Sáng hôm bảo vệ: soát dữ liệu, video, ô bản đồ, cổng, dựng lại trình chiếu, chạy test
#   ./run.sh trinh-chieu     MẠCH CHÍNH: trình chiếu, http://127.0.0.1:8600 (tự mở trình duyệt). Mũi tên đi theo mạch
#                            0 → 1 → 9 Lũ thật → 10 Thước pixel (phím P) → 6 Cắt sóng → 5 Chỉ huy → 7 → 8;
#                            màn 2, 3, 4 (số liệu) mở bằng phím số
#   ./run.sh lu-tron [video] Trọn một video lũ đã gán nhãn, cỡ gốc, không cắt ghép (mặc định nidarx-flood-1;
#                            thainguyen-6W-QUHCh4ok là video thứ hai): hai video chứa khung của quy tắc chọn khung
#   ./run.sh phim-lu         Phim 79 giây ghép một đoạn ngắn của cả 10 video lũ (khung nhỏ, khó nhìn: chỉ khi được hỏi)
#   ./run.sh dung            Tắt mọi thứ còn chạy trên các cổng demo (8000, 8001, 8501, 8600)
#
# ─── Dự phòng và trả lời câu hỏi ──────────────────────────────────────────────────────────────────────────────────
#   ./run.sh dieu-phoi       Màn hình điều phối, SeaDronesSee v21, Orin Nano Super giả lập, mất sóng giây 20–30
#   ./run.sh quet-vung       Chuyến quét vùng MÔ PHỎNG (Hồ Tây, ảnh tổng hợp), mất sóng giây 60–80
#   ./run.sh drone-bay       Drone di chuyển (SeaDronesSee v9), mất sóng giây 10–15; nhớ nói: 7 người nhưng 28 cảnh báo
#   ./run.sh video-lu        Video lũ nidarx-flood-1 trên màn hình điều phối; vị trí GIẢ LẬP, không phải nơi quay
#   ./run.sh san-thu         Giao diện thử nghiệm (tab Sân thử) cho câu hỏi "nếu… thì sao", http://localhost:8501
#
# ─── Chuẩn bị (cần GPU, chỉ làm khi thiếu dữ liệu) ─────────────────────────────────────────────────────────────────
#   ./run.sh lam-lu-that               Dựng video xếp chồng cho màn 9 Lũ thật (tools/flood_show.py, khoảng 1 phút)
#   ./run.sh lam-thuoc-px              Tính sẵn màn 10 Thước pixel (tools/pixel_ruler.py, khoảng 20 giây)
#   ./run.sh lam-lu-tron [video…]      Dựng lại video lũ trọn vẹn (mặc định hai video theo quy tắc, tools/flood_full.py)
#   ./run.sh lam-phim-lu               Dựng lại phim tóm tắt tập lũ (tools/flood_reel.py)
#   ./run.sh chuan-bi [kịch bản]       Tính sẵn phát hiện cho một kịch bản (mặc định: mọi kịch bản còn thiếu)
#   ./run.sh test                      Chạy toàn bộ test (khoảng 10 giây, không cần GPU)
#
# Tham số nâng cao của màn hình điều phối:
#   ./run.sh dieu-phoi <kịch bản> <thiết bị> [giây mất sóng bắt đầu] [giây kết thúc]
#   vd. ./run.sh dieu-phoi sds_v21_px10 orin_nano_super 20 30
#   Kịch bản: configs/demo/<tên>.yaml. Thiết bị: configs/devices/<tên>.yaml (agx_orin_64gb, orin_nano_super).
#
# Biến môi trường:
#   MO_TRINH_DUYET=0 ./run.sh ...      Không tự mở trình duyệt
set -euo pipefail
cd "$(dirname "$0")"

PY=.venv/bin/python
DEMO=scripts/demo_bao_ve.sh
SHOW_DATA=runs/demo/show
REEL=runs/demo/flood_reel
FULL=runs/demo/flood_full
REAL=runs/demo/flood_show
PORTS=(8000 8001 8501 8600)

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

kich_ban_thieu() {  # in tên các kịch bản demo chưa có phát hiện tính sẵn
  local c n
  for c in configs/demo/*.yaml; do
    n=$(basename "$c" .yaml)
    [[ "$n" == *_scenario ]] && continue
    [ -s "runs/edge/demo_cache/$n/detections.jsonl" ] || echo "$n"
  done
}

dieu_phoi() {  # dieu_phoi <kịch bản> <thiết bị> [mất sóng từ] [mất sóng đến]
  can_cong_trong 8000 8001
  mo_trinh_duyet "http://localhost:8000/?video=http://localhost:8001/" 8000
  echo "Trình duyệt sẽ tự mở màn hình điều phối. Bấm F11 để toàn màn hình, rồi quay lại đây bấm Enter để cất cánh."
  exec "$DEMO" chay "$@"
}

# ── Lệnh ──────────────────────────────────────────────────────────────────────────────────────────────────────────

CMD="${1:-giup}"
[ $# -gt 0 ] && shift

case "$CMD" in
  kiem-tra)
    loi=0
    echo "═══ 1/3 Dữ liệu demo (scripts/demo_bao_ve.sh kiem-tra)"
    "$DEMO" kiem-tra || loi=1
    echo
    echo "═══ 2/3 Trình chiếu: dựng lại và đối chiếu mọi số với nguồn"
    if $PY -m showcase.build; then echo "  OK     dữ liệu trình chiếu ($SHOW_DATA)"; else echo "  THIẾU  dữ liệu trình chiếu"; loi=1; fi
    for v in nidarx-flood-1 thainguyen-6W-QUHCh4ok; do
      if [ -s "$FULL/$v.mp4" ]; then echo "  OK     video lũ trọn vẹn $v"; else echo "  (chưa) video lũ trọn vẹn $v: ./run.sh lam-lu-tron"; fi
    done
    if [ -s "$REAL/nidarx-flood-1.mp4" ]; then echo "  OK     video màn 9 Lũ thật ($REAL)"; else echo "  THIẾU  video màn 9 Lũ thật: ./run.sh lam-lu-that"; loi=1; fi
    if [ -s "$FULL/tong.csv" ]; then echo "  OK     số trên màn kết video trọn vẹn ($FULL/tong.csv)"; else echo "  (chưa) $FULL/tong.csv: ./run.sh lam-lu-tron"; fi
    if [ -s "$REEL/phim_lu.mp4" ]; then echo "  OK     phim tóm tắt tập lũ ($REEL)"; else echo "  (chưa) phim tóm tắt tập lũ: ./run.sh lam-phim-lu"; fi
    if [ -s runs/demo/pixel_ruler/ruler.json ]; then echo "  OK     màn 10 Thước pixel (runs/demo/pixel_ruler)"; else echo "  THIẾU  màn 10 Thước pixel: ./run.sh lam-thuoc-px"; loi=1; fi
    if cong_ban 8600; then echo "  THIẾU  cổng 8600 trống (./run.sh dung)"; loi=1; else echo "  OK     cổng 8600 trống"; fi
    echo
    echo "═══ 3/3 Test"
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

  dieu-phoi) dieu_phoi "${1:-sds_v21_goc}" "${2:-orin_nano_super}" "${3:-20}" "${4:-30}" ;;
  quet-vung) dieu_phoi hotay_quet orin_nano_super 60 80 ;;
  drone-bay) dieu_phoi sds_v9_dichuyen orin_nano_super 10 15 ;;
  video-lu)  dieu_phoi lu_nidarx-flood-1 orin_nano_super ;;

  phim-lu) mo_video "$REEL/phim_lu.mp4" ;;

  lu-tron) mo_video "$FULL/${1:-nidarx-flood-1}.mp4" ;;

  lam-lu-tron) exec $PY tools/flood_full.py --output "$FULL" ${1:+--video "$@"} ;;

  lam-thuoc-px) $PY tools/pixel_ruler.py --output runs/demo/pixel_ruler "$@" && $PY -m showcase.build ;;
  lam-lu-that) $PY tools/flood_show.py --output "$REAL" "$@" && $PY -m showcase.build ;;

  lam-phim-lu) exec $PY tools/flood_reel.py --output "$REEL" "$@" ;;

  san-thu)
    can_cong_trong 8000 8501
    mo_trinh_duyet "http://localhost:8501" 8501
    exec $PY -m console
    ;;

  dung)
    tat=0
    for p in "${PORTS[@]}"; do
      if cong_ban "$p"; then fuser -k "$p/tcp" >/dev/null 2>&1 && echo "Đã tắt tiến trình trên cổng $p"; tat=1; fi
    done
    [ $tat = 1 ] || echo "Không có gì đang chạy trên ${PORTS[*]}."
    ;;

  chuan-bi)
    if [ $# -gt 0 ]; then ds=("$@"); else mapfile -t ds < <(kich_ban_thieu); fi
    [ ${#ds[@]} -gt 0 ] || { echo "Mọi kịch bản đã có phát hiện tính sẵn."; exit 0; }
    for n in "${ds[@]}"; do echo "═══ chuẩn bị $n"; "$DEMO" chuan-bi "$n"; done
    ;;

  test) exec .venv/bin/pytest -q "$@" ;;

  giup|help|-h|--help)
    sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'
    ;;

  *)
    echo "Không có lệnh '$CMD'. Xem: ./run.sh giup" >&2
    exit 1
    ;;
esac
