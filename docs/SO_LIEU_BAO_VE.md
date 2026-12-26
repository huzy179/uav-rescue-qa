# Số liệu tra nhanh khi bảo vệ

Chép từ quyển (`docs/thesis/`, chương 7) và `docs/DEMO_BAO_VE.md`, không thêm số mới. Cột cuối: bảng (B), hình (H) hay mục trong quyển rút gọn, và slide chứa số đó (S = slide của `FloodEye_defence_EN.pptx` và `_VI.pptx`, cùng thứ tự; dự phòng từ S26). Số không còn trong quyển rút gọn thì ghi nguồn `docs/results/`. Bản in một trang: `runs/thesis/SO_LIEU_BAO_VE.pdf`.

## Tập lũ và câu hỏi 1 (phát hiện)

| Điều hay bị hỏi | Số | Ở đâu |
|---|---|---|
| Tập lũ đã khoá | 188 khung, 509 người, 10 video, 9 nguồn; 88 người < 8 px, 205 người 8–16 px | B6.3, S2, S5 |
| AP50 toàn tập: gốc / chính | 0,269 / 0,148; bỏ khung thiếu nhãn: 0,286 / 0,233 (hiệu −0,053, p 0,050) | B7.1, B7.2, S7, S26, S27 |
| Precision ở conf 0,25: gốc / chính | 0,615 / 0,287 | mục 7.1.1, S7 |
| Recall người < 8 px: gốc → chính | 0,057 → 0,182 (+0,125, có ý nghĩa); ở IoU 0,3 +0,307 | B7.1, S7 |
| Recall người > 32 px: gốc / chính | 0,588 / 0,287 (chính yếu với người to) | B7.1, S26 |
| Cắt ô trên tập lũ | recall 0,295 (+0,051, có ý nghĩa), không tăng AP50, precision thấp nhất 0,209 | B7.1, S8 (precision: `docs/results/flood.md`) |
| Ngưỡng theo px vào mạng (mô hình chính) | dưới 8 px không dùng được (0,101 ở 6–8 px); ảnh lũ tốt nhất 11–32 px (0,319–0,379) | mục 7.5, S9 |
| Dải ổn định có kiểm soát (SeaDronesSee) | 8–45 px recall ≥ 0,5; đỉnh 0,624 ở 16–23 px; dưới 6 px ≤ 0,256 | H7.1, H7.2, S9, S33 |
| Cùng 8–16 px trên ảnh: 480p / 1080p | 0,390 / 0,150; tính theo px vào mạng: 0,250 / 0,272 (chỉ 1 video 480p: gợi ý) | `docs/results/` (quyển rút gọn chỉ giữ ý ở mục 7.5) |
| Hệ số vào mạng khi chạy toàn ảnh 1280 | 1080p × 0,667; 480p × 1,499; 720p × 1,000 | mục 7.5 |
| Theo video (mô hình chính) | tốt nhất Huế 0,471 (cắt ô 0,588); kém nhất Washington 0,094 (gốc 0,321); Thái Nguyên báo nhầm 7,621/khung | mục 7.5 (số từng video: `docs/results/flood.md`) |
| Bỏ sót | 385/509 người; phần lớn dưới 16 px vào mạng; loá, nhoè, vật trôi không làm recall thấp hơn khi cùng cỡ | mục 7.5, 7.1.5 |
| Quy tắc bay, người ≥ 8 px | toàn ảnh 1280: 52,8 m với mọi camera; 4K cắt ô: 158,4 m; người 1,0 m: gấp đôi (316,8 m) | mục 7.5, H7.4, S22 |
| Thu nhỏ theo độ cao (SeaDronesSee 4K) | AP50 cắt ô 0,235 → 0,531 (B7.10); số ô khung 4K ở khoảng 40 m 32 → 6 (B7.7) | B7.4, B7.7, S10 |
| Mười hai kỹ thuật thêm cho người nhỏ | ba cách giúp: ghép hai mô hình 0,1482 → 0,1681; tăng cường lúc suy luận 0,148 → 0,177 (weighted NMS thêm +0,0159 VisDrone test-dev); ảnh tìm kiếm cứu nạn 0,1619 → 0,3618 (ứng viên, một seed); dán người lên khung lũ: báo nhầm 0,083 → 0,288 | B7.5, B7.6, S11–S15, S28 |

## Câu hỏi 2 (tốc độ, đo trên T4, chỉ so tương đối)

| Điều hay bị hỏi | Số | Ở đâu |
|---|---|---|
| TensorRT FP16 so với PyTorch | nhanh hơn 1,833–3,028 lần, gần như không mất độ chính xác | mục 7.2, S16 |
| Cấu hình chọn (FP16 + thu nhỏ về 10 px) | 11,58 khung/s ở p95, recall vận hành 0,580, AP50 0,534 | B7.7, H7.3, S16, S29 |
| INT8 | nhanh thêm ít, mất một nửa recall người < 8 px ở cùng ngưỡng | mục 7.2, S16 |
| Chỗ chậm nhất | thu nhỏ khung 4K trên CPU 46,28 ms > suy luận 6 ô 30,56 ms | B7.7, S16 |
| Jetson (ước lượng, mô phỏng, không phải số đo) | Orin NX, Nano Super chỉ xử lý 4 trên 8 khung/s ở 30–50 m, bỏ sót 0,067 ở 30 m; ở 100 m không bỏ sót; chưa cấu hình nào đạt 8 khung/s khi bay thấp (màn 3 demo: Nano Super 2,52 khung/s khung gốc, 3,76 khi thu nhỏ) | B7.8, S16, S30 |

## Câu hỏi 3 (xác nhận, định vị, đường truyền)

| Điều hay bị hỏi | Số | Ở đâu |
|---|---|---|
| 2 khung/s, video thật v21 | gom theo mặt đất 12/19 người, ByteTrack 2/19 | B7.10, S19 |
| 10 khung/s | 13 so với 12 trên 26 người; báo nhầm 44/78 so với 2/39 | B7.10, S19 |
| 37 cảnh báo ở v21 (2 khung/s) | 12 người, 13 nhầm, 12 lặp; 12 cảnh báo đầu: 7 người, 1 lặp, 4 nhầm (đều trên thuyền) | B7.10, S21, S34 |
| Thăm dò đường truyền (mô phỏng) | không mất cảnh báo nào; độ trễ lớn nhất khi mất 0,5 gói 41,167 → 8,333 s | B7.12, S20, S31 |
| Vùng tìm 95% | bán kính 2,448 σ; vòng 1σ chỉ chứa 0,278 số người khi GPS σ 3 m | mục 4.1, B7.11, S18, S31 |
| Gộp sự cố ở trạm | trong 5 m và 300 s; không bỏ cảnh báo nào; v21: 37 cảnh báo → 19 sự cố | mục 4.7, 7.3.4, S21 |
| Bỏ sót theo độ cao (mô phỏng) | chính: 0 bỏ sót từ 80 m; gốc: 0,967 ở 160 m | mục 7.3.1 (B7.9), S17, S35 |

## Hệ thống và demo

| Điều hay bị hỏi | Số | Ở đâu |
|---|---|---|
| 23 yêu cầu | 17 đạt; 3 chức năng chưa thử với cứu hộ; 2 đạt một phần; 1 chưa kiểm chứng (tốc độ biên) | B7.13, S32 |
| Test | 312 test, 46 file lúc khoá mã (`6cb6b0e`); không cần mô hình, GPU, dữ liệu | mục 5.3 |
| Màn 1 (khung `nho_nhat`) | 69 người: gốc thấy 11; tinh chỉnh 27, nhưng 42 box không khớp nhãn | Demo |
| Màn 9 (nidarx) | khung 300: 21 người, thấy 5; khung 600: 67 người, thấy 19 (48 người dưới 16 px); cả video 48/241, nhầm 19 | Demo |
| Màn 10 (Thước pixel) | một người SeaDronesSee 64 → 4 px; gốc mất từ 16 px; **chỉ là một người**, chỉ vào đường cong | Demo |

**Không nói:** thiết bị biên "theo kịp" hay "thời gian thực"; mô phỏng như đo thật; Jetson như số đo; "AI hơn người"; một người ở màn 10 là bằng chứng.
