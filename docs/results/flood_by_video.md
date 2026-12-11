# Tập lũ theo từng video, theo pixel và độ phân giải; quy tắc bay; vì sao bỏ sót (12/12/2026)

Theo góp ý của cô (12/12): dữ liệu video còn ít, nên đi sâu vào kỹ thuật. Câu hỏi là video nào bắt được người, tỉ lệ bao nhiêu, người bao nhiêu pixel thì ổn định, bao nhiêu thì không được, và ở độ phân giải nào. Đây là **phép mô tả lại** tập lũ đã khoá. Không chạy lại mô hình, không chọn tham số nào trên tập này: chỉ đọc dự đoán đã lưu (`runs/flood/<Mã>/boxes.csv`) và nhãn đã khoá.

## Môi trường

Chỉ đọc CSV và nhãn, chạy trên CPU (RTX 5060 trên WSL, không dùng GPU cho phần này); Python 3.12.3. `run_config.json` trong `runs/flood/by_video/` và `runs/stats/flight_rule/` ghi commit và tham số. Dự đoán đầu vào là của lần chấm tập lũ, mã ở commit `5600add` (`flood.md`).

## Cách tính

- Công cụ `tools/flood_by_video.py`, kết quả ở `runs/flood/by_video/`: `by_video.csv`, `by_video_size.csv`, `by_resolution.csv`, `recall_by_px.csv`, `misses_by_px.csv`, `per_person.csv`, hình `recall_by_px.png`.
- **Một người được thấy** khi khớp được một dự đoán có conf ≥ 0,25, IoU ≥ 0,5, trong phép so khớp tham lam trên toàn ảnh. Recall tổng của từng mô hình trùng `flood.md`: E1 0,216, E2 0,283, E2c 0,244, E3 0,240, E4tiled 0,295. Báo nhầm mỗi khung của E2c là 1,638, cũng trùng.
- **px ảnh gốc**: cạnh ngắn của box nhãn trên khung gốc.
- **px vào mạng**: px ảnh gốc nhân hệ số ultralytics dùng để đưa khung về 1280 khi chạy toàn ảnh. Hệ số bằng 1280 chia cạnh dài, và ultralytics phóng to khi khung nhỏ hơn: khung 854×480 nhân 1,499; khung 1920×1080 hay 1080×1920 nhân 0,667; khung 1280×720 nhân 1,000. Với E4tiled, mô hình thấy người ở ô 1:1, nên lấy hệ số max(1, r).
- Khoảng tin cậy 95%: bootstrap 1.000 lần theo nguồn, như `flood.md`.

## Theo từng video (conf 0,25, IoU 0,5)

Nguồn: `runs/flood/by_video/by_video.csv`. "Thấy" ghi số người, trong ngoặc là recall.

| Video | Độ phân giải | Hệ số vào mạng | Khung | Người | px gốc trung vị | px vào mạng trung vị | Thấy, E1 | Thấy, E2c | Thấy, E4tiled | Báo nhầm/khung, E1 | Báo nhầm/khung, E2c |
|---|---|---|---|---|---|---|---|---|---|---|---|
| duvall-2HE-TIf4Lk0 | 854×480 | 1,499 | 15 | 0 | – | – | – | – | – | 0,000 | 0,000 |
| hue-BIxBHs0dZ3s | 1920×1080 | 0,667 | 22 | 51 | 14,550 | 9,700 | 17 (0,333) | 24 (0,471) | 30 (0,588) | 0,409 | 1,000 |
| hue-short-Ak83K9FSBTY | 1080×1920 | 0,667 | 23 | 35 | 25,970 | 17,313 | 11 (0,314) | 12 (0,343) | 15 (0,429) | 0,304 | 0,348 |
| mientrung-short-A-i9t2kJMlU | 1080×1920 | 0,667 | 23 | 0 | – | – | – | – | – | 0,000 | 0,174 |
| nidarx-flood-1 | 1920×1080 | 0,667 | 8 | 241 | 14,890 | 9,927 | 44 (0,183) | 48 (0,199) | 63 (0,261) | 2,250 | 2,375 |
| sanangelo-police | 1280×720 | 1,000 | 15 | 5 | 47,640 | 47,640 | 0 (0,000) | 0 (0,000) | 0 (0,000) | 0,200 | 0,733 |
| texas-xBvDRr6vy-k | 1280×720 | 1,000 | 15 | 21 | 34,810 | 34,810 | 10 (0,476) | 8 (0,381) | 9 (0,429) | 0,067 | 1,133 |
| thainguyen-6W-QUHCh4ok | 854×480 | 1,499 | 29 | 98 | 7,935 | 11,893 | 11 (0,112) | 27 (0,276) | 27 (0,276) | 0,759 | 7,621 |
| vn-tuoitre-1 | 1920×1080 | 0,667 | 8 | 5 | 11,550 | 7,700 | 0 (0,000) | 0 (0,000) | 0 (0,000) | 0,000 | 0,250 |
| washington-D4xd0xNP9Gg | 1920×1080 | 0,667 | 30 | 53 | 35,730 | 23,820 | 17 (0,321) | 5 (0,094) | 6 (0,113) | 0,300 | 0,133 |
| **Tổng** | | | 188 | 509 | 14,050 | 11,193 | 110 (0,216) | 124 (0,244) | 150 (0,295) | 0,367 | 1,638 |

Video nào cũng có nhiều người bị bỏ sót.
- **Mô hình chính thấy nhiều nhất ở hue-BIxBHs0dZ3s** (0,471; cắt ô 0,588).
- **Thấp nhất ở washington** (0,094). Video này có người to nhất, trung vị 35,730 px, và ở đây mô hình gốc thấy nhiều hơn hẳn (0,321): đây là điểm yếu với người to đã thấy trên SeaDronesSee.
- **thainguyen**, video 480p có người nhỏ nhất (7,935 px), báo nhầm nhiều nhất (7,621 mỗi khung). Phần lớn số báo nhầm đến từ khung đám đông thiếu nhãn ghi ở `flood.md`.
- **nidarx-flood-1** chiếm 241 trên 509 người, nên kéo số chung.
- Bốn video có từ 5 người trở xuống, hoặc không có người nào. Số của các video đó chỉ để minh hoạ.

## Theo cỡ người: px ảnh gốc hay px vào mạng

Nguồn: `runs/flood/by_video/recall_by_px.csv`, mô hình chính E2c, gộp mọi video.

| Cạnh ngắn (px) | Theo px ảnh gốc: thấy/người | Recall (KTC 95%) | Theo px vào mạng: thấy/người | Recall (KTC 95%) |
|---|---|---|---|---|
| 0–4 | 0/2 | 0,000 | 2/8 | 0,250 (0,000–1,000) |
| 4–6 | 2/21 | 0,095 (0,000–0,500) | 1/38 | 0,026 (0,000–0,300) |
| 6–8 | 14/65 | 0,215 (0,034–0,667) | 7/69 | 0,101 (0,047–0,250) |
| 8–11 | 13/81 | 0,160 (0,053–0,319) | 30/133 | 0,226 (0,158–0,273) |
| 11–16 | 29/124 | 0,234 (0,156–0,373) | 37/116 | 0,319 (0,220–0,571) |
| 16–23 | 26/77 | 0,338 (0,091–0,667) | 26/72 | 0,361 (0,252–0,489) |
| 23–32 | 17/59 | 0,288 (0,160–0,571) | 11/29 | 0,379 (0,261–0,875) |
| 32–45 | 14/39 | 0,359 (0,211–0,500) | 7/26 | 0,269 (0,086–0,700) |
| 45–64 | 7/30 | 0,233 (0,081–0,520) | 3/16 | 0,188 (0,000–1,000) |
| 64–91 | 2/10 | 0,200 | 0/2 | 0,000 |

Mô hình gốc (E1), theo px vào mạng: 6–8 px 0,058; 8–11 px 0,090; 11–16 px 0,216; 16–23 px 0,333; 23–32 px 0,690; 32–45 px 0,654.

![Recall theo px, tập lũ và SeaDronesSee](../../runs/flood/by_video/recall_by_px.png)

**Cùng cỡ trên ảnh gốc nhưng khác độ phân giải** (`by_resolution.csv`, E2c):

| Nhóm | 1080p (5 video, hệ số 0,667) | 480p (thainguyen, hệ số 1,499) |
|---|---|---|
| 8–16 px trên ảnh gốc | 24/160 = 0,150 | 16/41 = 0,390 |
| 8–16 px khi vào mạng | 46/169 = 0,272 | 19/76 = 0,250 |

## Nhận xét

1. **Thước đo đúng là số px mạng thực sự thấy, không phải số px trên ảnh gốc.**
   - Theo px vào mạng, recall của mô hình chính tăng đều từ 4–6 px (0,026) đến 23–32 px (0,379). Theo px ảnh gốc, đường cong lên xuống (0,215 ở 6–8 px rồi 0,160 ở 8–11 px).
   - Cùng 8–16 px trên ảnh gốc, video 480p được thấy 0,390, còn video 1080p chỉ 0,150. Lý do: khi chạy toàn ảnh, khung 480p được phóng to 1,5 lần, còn khung 1080p bị thu nhỏ còn hai phần ba.
   - Đổi sang px vào mạng thì hai độ phân giải gần bằng nhau (0,250 và 0,272).
   - Giới hạn: chỉ có một video 480p, và cảnh khác nhau giữa các video, nên đây là bằng chứng gợi ý, không phải thí nghiệm có kiểm soát. Thí nghiệm có kiểm soát là SeaDronesSee thu nhỏ (`e6_sds_pilot.md`), nơi cùng người được thu nhỏ dần, và đường cong ở đó có cùng dáng.
2. **Bao nhiêu px là được, bao nhiêu là không** (mô hình chính, px vào mạng):
   - **Dưới 8 px: không dùng được.** Trên ảnh lũ, recall ở 6–8 px là 0,101 và ở 4–6 px là 0,026. Trên SeaDronesSee, dưới 6 px recall không quá 0,256.
   - **11–32 px: tốt nhất trên ảnh lũ**, từ 0,319 đến 0,379. Trên ảnh lũ không nhóm nào đạt 0,5.
   - **Dải ổn định đo có kiểm soát** trên SeaDronesSee là 8–45 px: recall điểm từ 0,5 trở lên liền mạch, cao nhất 0,624 ở 16–23 px. Riêng nhóm 6–8 px đạt 0,494. Quy tắc "ổn định" này đặt ngày 12/12, sau khi đã thấy đường cong SeaDronesSee và trước khi tính phần tập lũ ở đây. Khoảng tin cậy theo video còn rộng.
   - **Trên 45 px, mô hình chính tụt** (SeaDronesSee 0,390 ở 45–64 px; ảnh lũ 0,188), còn mô hình gốc mạnh hơn hẳn (ảnh lũ 0,690 ở 23–32 px). Hai mô hình bổ sung nhau theo cỡ người. Đây là hướng cải thiện đã ghi ở `CAI_TIEN.md`.
   - **Đường ảnh lũ thấp hơn đường SeaDronesSee khoảng một phần tư ở mọi cỡ.** Cùng số pixel, nhưng cảnh lũ khó hơn: nước đục, mái nhà, vật trôi, đám đông.
3. **Độ phân giải camera chỉ có ích khi mạng được thấy nó.**
   - Chạy toàn ảnh ở 1280 thì khung 1080p mất một phần ba số px.
   - Cắt ô 640 giữ 1:1 nên giữ nguyên cỡ người. Trên video 1080p, nhóm 8–16 px ảnh gốc được thấy 34/160 (0,212) khi cắt ô, so với 24/160 (0,150) khi chạy toàn ảnh.
   - Hệ quả cho thiết kế ở mục quy tắc bay dưới đây.

## Vì sao bỏ sót (`misses_by_px.csv`)

Mô hình chính bỏ sót 385 trên 509 người. Theo px vào mạng, 105 người dưới 8 px (bỏ sót 105 trên 115) và 182 người ở 8–16 px (bỏ sót 182 trên 249). Tức là phần lớn người bị bỏ sót nhỏ hơn 16 px.

| Mô hình chính, theo nhóm px vào mạng | Bị che: recall có / không | Ngập một phần: có / không | Loá nước | Nhoè | Vật trôi |
|---|---|---|---|---|---|
| < 8 px | 0,400 / 0,057 (10 người) | 0,077 / 0,088 (13) | 0,179 / 0,057 (28) | 0,185 / 0,057 (27) | 0,206 / 0,037 (34) |
| 8–16 px | 0,294 / 0,267 (17) | 0,346 / 0,260 (26) | 0,301 / 0,243 (113) | 0,308 / 0,235 (117) | 0,311 / 0,228 (122) |
| 16–32 px | 0,346 / 0,373 (26) | 0,353 / 0,369 (17) | 0,500 / 0,279 (40) | 0,424 / 0,286 (59) | 0,469 / 0,269 (49) |
| > 32 px | 0,067 / 0,310 (15) | 0,071 / 0,300 (14) | 0,000 / 0,244 (3) | 0,100 / 0,333 (20) | 0,125 / 0,250 (8) |

- **Cỡ người là yếu tố chính.** Khi so trong cùng một nhóm cỡ, khung có loá nước, nhoè hay vật trôi không có recall thấp hơn. Thẻ gắn theo khung, nên loá đi kèm từng video và không tách được khỏi cảnh.
- **Ngoại lệ là người to bị che hoặc ngập một phần.** Mô hình chính chỉ thấy 1/15 người bị che và 1/14 người ngập một phần ở nhóm trên 32 px. Mô hình gốc thấy 0,533 và 0,429 ở hai nhóm đó. Phần lớn những người này ở video washington.
- Số người mỗi ô ít, nên các tỉ lệ trên là chỉ báo, không phải kết luận thống kê.

## Quy tắc bay (`tools/flight_rule.py`, `runs/stats/flight_rule/`)

Công thức là công thức pipeline đang dùng: px = cỡ người × f / độ cao, với góc nhìn chéo 82°, rồi nhân hệ số vào mạng. Ngưỡng 8 px lấy từ nhận xét 2, mức dưới cùng còn dùng được. Ngưỡng 16 px là đầu dải tốt nhất trên ảnh lũ.

| Camera | Cách chạy | Hệ số vào mạng | Độ cao tối đa, người ≥ 8 px | Người ≥ 16 px |
|---|---|---|---|---|
| 4K (3840×2160) | Toàn ảnh 1280 | 0,333 | 52,8 m | 26,4 m |
| 4K | Cắt ô 640, 1:1 | 1,000 | 158,4 m | 79,2 m |
| 1080p | Toàn ảnh 1280 | 0,667 | 52,8 m | 26,4 m |
| 1080p | Cắt ô 640, 1:1 | 1,000 | 79,2 m | 39,6 m |
| 720p | Toàn ảnh hoặc cắt ô | 1,000 | 52,8 m | 26,4 m |

Bảng trên dùng người 0,5 m, giả định của pipeline. Box nhãn SeaDronesSee lớn hơn khoảng hai lần (`person_px_check.md`). Với người 1,0 m, mọi độ cao gấp đôi; ví dụ 4K cắt ô, ngưỡng 8 px, là 316,8 m (`max_altitude.csv`).

- **Chạy toàn ảnh ở 1280 thì 4K, 1080p, 720p cho người cùng một cỡ khi vào mạng.** Camera tốt hơn bị bỏ phí.
- Chỉ cắt ô mới đổi độ phân giải thành độ cao bay. Đổi lại số ô tăng theo diện tích khung, nên chậm hơn: câu hỏi 2 cho thấy chưa cấu hình nào đạt 8 khung mỗi giây (`rq2_t4.md`).
- Đây là lý do pipeline thu nhỏ khung theo độ cao về một cỡ người đích (`scale_by_altitude.md`): giữ người ở dải mạng thấy tốt, và không tốn ô cho người đã đủ to.

## Giới hạn

- Mô tả lại một tập đã khoá: 188 khung, 509 người. Nhiều ô có ít người, và một video chiếm gần một nửa số người.
- Chỉ có một video 480p. So sánh giữa các độ phân giải lẫn với khác biệt cảnh.
- px vào mạng tính theo hệ số letterbox, không đo trực tiếp.
- Quy tắc bay dựa trên giả định góc nhìn 82° và người 0,5 m. Chưa kiểm bằng chuyến bay thật (`person_px_check.md`).

## Lệnh

```bash
.venv/bin/python tools/flood_by_video.py --models E1 E2 E2c E3 E4tiled --tiled-models E4tiled \
    --sds-curve runs/e6_sds/eval/recall_by_pixels.csv --output runs/flood/by_video
.venv/bin/python tools/flight_rule.py --output runs/stats/flight_rule
```
