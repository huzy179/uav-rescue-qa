# Số liệu tra nhanh khi bảo vệ (15/12/2026)

Chép từ quyển (`docs/thesis/`, chương 7) và `docs/DEMO_BAO_VE.md`, không thêm số mới. Cột cuối: bảng trong quyển và slide chứa số đó (S = slide, dự phòng từ S21). Bản in một trang: `runs/thesis/SO_LIEU_BAO_VE.pdf`.

## Tập lũ và câu hỏi 1 (phát hiện)

| Điều hay bị hỏi | Số | Ở đâu |
|---|---|---|
| Tập lũ đã khoá 24/11 | 188 khung, 509 người, 10 video, 9 nguồn; 88 người < 8 px, 205 người 8–16 px | B6.4, S7 |
| AP50 toàn tập: gốc / chính | 0,269 / 0,148; bỏ khung thiếu nhãn: 0,286 / 0,233 (hiệu −0,053, p 0,050) | B7.3, B7.4, S9 |
| Precision ở conf 0,25: gốc / chính | 0,615 / 0,287 | B7.4, S9 |
| Recall người < 8 px: gốc → chính | 0,057 → 0,182 (+0,125, có ý nghĩa); ở IoU 0,3 +0,307 | B7.3, S9 |
| Recall người > 32 px: gốc / chính | 0,588 / 0,287 (chính yếu với người to) | B7.3, S9 |
| Cắt ô trên tập lũ | recall 0,295 (+0,051, có ý nghĩa), không tăng AP50, precision thấp nhất 0,209 | B7.3 |
| Ngưỡng theo px vào mạng (mô hình chính) | dưới 8 px không dùng được (0,101 ở 6–8 px); ảnh lũ tốt nhất 11–32 px (0,319–0,379) | B7.26, H7.8, S11 |
| Dải ổn định có kiểm soát (SeaDronesSee) | 8–45 px recall ≥ 0,5; đỉnh 0,624 ở 16–23 px; dưới 6 px ≤ 0,256 | B7.2, S10 |
| Cùng 8–16 px trên ảnh: 480p / 1080p | 0,390 / 0,150; tính theo px vào mạng: 0,250 / 0,272 (chỉ 1 video 480p: gợi ý) | B7.26, S11 |
| Hệ số vào mạng khi chạy toàn ảnh 1280 | 1080p × 0,667; 480p × 1,499; 720p × 1,000 | B7.25 |
| Theo video (mô hình chính) | tốt nhất Huế 0,471 (cắt ô 0,588); kém nhất Washington 0,094 (gốc 0,321); Thái Nguyên báo nhầm 7,621/khung | B7.25, S22 |
| Bỏ sót | 385/509 người; phần lớn dưới 16 px vào mạng; loá, nhoè, vật trôi không làm recall thấp hơn khi cùng cỡ | 7.5.3 |
| Quy tắc bay, người ≥ 8 px | toàn ảnh 1280: 52,8 m với mọi camera; 4K cắt ô: 158,4 m; người 1,0 m: gấp đôi (316,8 m) | B7.27, S12 |
| Thu nhỏ theo độ cao (SeaDronesSee 4K) | AP50 cắt ô 0,235 → 0,531 (B7.10); số ô khung 4K ở khoảng 40 m 32 → 6 (B7.13) | B7.10, B7.13, S5 |

## Câu hỏi 2 (tốc độ, đo trên T4, chỉ so tương đối)

| Điều hay bị hỏi | Số | Ở đâu |
|---|---|---|
| TensorRT FP16 so với PyTorch | nhanh hơn 1,833–3,028 lần, gần như không mất độ chính xác | B7.13, S13 |
| Cấu hình chọn (FP16 + thu nhỏ về 10 px) | 11,58 khung/s ở p95, recall vận hành 0,580, AP50 0,534 | B7.15, S13, S23 |
| INT8 | nhanh thêm ít, mất một nửa recall người < 8 px ở cùng ngưỡng | 7.2.1 |
| Chỗ chậm nhất | thu nhỏ khung 4K trên CPU 46,28 ms > suy luận 6 ô 30,56 ms | B7.13 |
| Jetson (ước lượng, mô phỏng, không phải số đo) | Orin NX, Nano Super chỉ xử lý 4 trên 8 khung/s ở 30–50 m, bỏ sót 0,067 ở 30 m; ở 100 m không bỏ sót; chưa cấu hình nào đạt 8 khung/s khi bay thấp (màn 3 demo: Nano Super 2,52 khung/s khung gốc, 3,76 khi thu nhỏ) | B7.16, S24 |

## Câu hỏi 3 (xác nhận, định vị, đường truyền)

| Điều hay bị hỏi | Số | Ở đâu |
|---|---|---|
| 2 khung/s, video thật v21 | gom theo mặt đất 12/19 người, ByteTrack 2/19 | B7.19, S14 |
| 10 khung/s | 13 so với 12 trên 26 người; báo nhầm 44/78 so với 2/39 | B7.19, S14 |
| 37 cảnh báo ở v21 (2 khung/s) | 12 người, 13 nhầm, 12 lặp; 12 cảnh báo đầu: 7 người, 1 lặp, 4 nhầm (đều trên thuyền) | B7.19, H7.6, S26 |
| Thăm dò đường truyền (mô phỏng) | không mất cảnh báo nào; độ trễ lớn nhất khi mất 0,5 gói 41,167 → 8,333 s | B7.22, S15, S25 |
| Vùng tìm 95% | bán kính 2,448 σ; vòng 1σ chỉ chứa 0,278 số người khi GPS σ 3 m | 4.2.3, B7.21, S30 |
| Gộp sự cố ở trạm | trong 5 m và 300 s; không bỏ cảnh báo nào | 4.7.3, S16 |
| Bỏ sót theo độ cao (mô phỏng) | chính: 0 bỏ sót từ 80 m; gốc: 0,967 ở 160 m | B7.17, H7.4, S27 |

## Hệ thống và demo

| Điều hay bị hỏi | Số | Ở đâu |
|---|---|---|
| 23 yêu cầu | 17 đạt; 3 chức năng chưa thử với cứu hộ; 2 đạt một phần; 1 chưa kiểm chứng (tốc độ biên) | B7.28, B7.29, S17 |
| Test | 312 test, 46 file lúc khoá mã (`6cb6b0e`); không cần mô hình, GPU, dữ liệu | 5.5 |
| Màn 1 (khung `nho_nhat`) | 69 người: gốc thấy 11; tinh chỉnh 27, nhưng 42 box không khớp nhãn | Demo |
| Màn 9 (nidarx) | khung 300: 21 người, thấy 5; khung 600: 67 người, thấy 19 (48 người dưới 16 px); cả video 48/241, nhầm 19 | Demo |
| Màn 10 (Thước pixel) | một người SeaDronesSee 64 → 4 px; gốc mất từ 16 px; **chỉ là một người**, chỉ vào đường cong | Demo |

**Không nói:** thiết bị biên "theo kịp" hay "thời gian thực"; mô phỏng như đo thật; Jetson như số đo; "AI hơn người"; một người ở màn 10 là bằng chứng.
