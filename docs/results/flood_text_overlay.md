# Chữ đè trên video Thái Nguyên có gây báo nhầm không (việc V2)

Trả lời góp ý "bỏ chữ ở video Thái Nguyên". Video `thainguyen-6W-QUHCh4ok` (bản tin, 854×480) báo nhầm nhiều nhất tập lũ (mô hình chính 7,621 báo nhầm mỗi khung, `flood_by_video.md`) và có chữ đè trên khung. Giả thuyết cần kiểm tra: chữ đè là nguồn báo nhầm.

**Kết luận: không phải.** Không có báo nhầm nào nằm trên chữ. Báo nhầm của video này dồn vào ba khung, và ít nhất hai trong ba khung đó là người thật bị thiếu nhãn.

## Cách làm

- `tools/flood_text_overlay.py`, chỉ đọc dự đoán đã lưu của tập lũ (`runs/flood/<Mã>/boxes.csv`). Không chạy mô hình, không sửa nhãn hay thành phần tập đã khoá; bảng chính của `flood.md` giữ nguyên. Kết quả ở `runs/flood_text/`.
- Ba loại chữ đè, đo toạ độ trên khung ảnh có lưới **trước khi mở dự đoán**: logo báo (góc trên phải, x 685–825, y 25–68) và dòng nguồn video (góc dưới trái, x 20–235, y 428–455) trên mọi khung; phụ đề hai dòng (x 40–805, y 352–422) trên 8 trong 29 khung, xác định bằng mắt trên bảng ghép 29 khung.
- Báo nhầm: dự đoán conf ≥ 0,25 không khớp người nào ở IoU ≥ 0,5 (so khớp tham lam theo conf). Báo nhầm "nằm trên chữ" khi ít nhất một nửa diện tích box nằm trong một vùng chữ.
- Kết quả phụ: chấm lại toàn tập lũ bằng `eval/eval_by_size.py` như `scripts/eval_flood.sh`, với vùng chữ là vùng bỏ qua (dự đoán trên chữ không bị tính là sai; nhãn người không đổi).

## Kết quả

Báo nhầm trên 29 khung Thái Nguyên (`runs/flood_text/text_false_alarms.csv`):

| Mô hình | Báo nhầm | Trên chữ | Báo nhầm mỗi khung |
|---|---|---|---|
| Mô hình gốc (E1) | 22 | 0 | 0,759 |
| Mô hình chính (E2c) | 221 | 0 | 7,621 |
| Mô hình chính cắt ô (E4tiled) | 234 | 0 | 8,069 |

Không người có nhãn nào nằm trong vùng chữ (`people_in_text.csv`). Chấm lại với vùng chữ là vùng bỏ qua (`rescore.csv`, nhóm tất cả, IoU 0,5): AP50 mô hình gốc 0,2688 → 0,2688; mô hình chính 0,1482 → 0,1483; cắt ô 0,1614 → 0,1614; precision không đổi ở cả ba. Thay đổi rất nhỏ ở AP chỉ đến từ dự đoán conf dưới 0,25.

Báo nhầm theo khung, mô hình chính (`false_alarms_by_frame.csv`):

| Khung | Người có nhãn | Báo nhầm | Phần của cả video |
|---|---|---|---|
| `_003120` | 0 | 152 | 0,688 |
| `_002160` | 69 | 42 | 0,190 |
| `_000144` | 0 | 17 | 0,077 |
| bốn khung khác | | 10 | |
| 22 khung còn lại | | 0 | |

Ba khung đầu chiếm khoảng 95% báo nhầm của video với mô hình chính, và cũng là ba khung đầu với mô hình gốc và mô hình cắt ô.

## Nhận xét

1. **Chữ đè không gây báo nhầm.** Logo, dòng nguồn và phụ đề đều là chữ trắng có viền, mô hình không nhầm thành người. Che chữ không làm đổi số liệu nào của tập lũ, nên không cần kết quả "bỏ chữ" riêng cho bảng chính.
2. **Báo nhầm của Thái Nguyên phần lớn là lỗi nhãn, không phải lỗi mô hình.** Khung `_003120` là đám đông không có nhãn, đã ghi trong `flood.md`. Khung `_000144` (trước đây "chưa xem ảnh", `flood.md`) là một ngã tư khô với nhiều người đi xe máy và đi bộ nhìn thấy rõ: 17 box của mô hình chính nằm trên người thật. Theo LABELING mục "gán" phải gán cả người ngồi trên xe, nên khung này cũng thiếu nhãn. Khung `_002160` có 69 người có nhãn và 42 báo nhầm; chưa xem từng box.
3. **Hệ quả:** con số "7,621 báo nhầm mỗi khung" của Thái Nguyên phóng đại mức báo nhầm thật của mô hình chính. Theo quy tắc khoá, nhãn không sửa; bảng chính giữ nguyên, và phân tích độ nhạy bỏ khung `_003120` đã có ở `flood.md`. Khung `_000144` được tìm ra bằng cách xem nguồn báo nhầm, giống `_003120`; chưa bỏ nó trong phân tích độ nhạy nào.
4. **Nếu "bỏ chữ" là để trình chiếu:** che hoặc làm mờ ba vùng trên video demo là việc trình bày, không đổi số; làm khi cô xác nhận đó là ý của cô.

## Giới hạn

- Vùng chữ đặt bằng tay trên một video; phụ đề xác định bằng mắt trên 29 khung.
- Chỉ xét báo nhầm ở điểm vận hành conf 0,25.
- Kết luận về khung `_000144` và `_003120` dựa trên xem ảnh, không có nhãn thứ hai độc lập.

## Tái lập

Chạy trên CPU (WSL), commit trong `runs/flood_text/run_config.json`.

```bash
.venv/bin/python tools/flood_text_overlay.py --output runs/flood_text
```
