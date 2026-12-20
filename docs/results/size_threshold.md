# Ngưỡng cỡ người: nhỏ đến đâu thì còn nhận, tỉ lệ trên khung, người rất to (việc V1)

Trả lời góp ý của cô: thử trên người nhỏ, nhỏ đến bao nhiêu, tỉ lệ người trên toàn khung, ngưỡng nhận tốt, nhận không tốt, không nhận, và người rất to có bị nhận sai không. **Chỉ trên SeaDronesSee** (CC0, có nhãn, không phải lũ); không dùng tập lũ đã khoá. Thu nhỏ ảnh để có người nhỏ là **mô phỏng** bay cao: không tái tạo nhiễu cảm biến, độ nhoè và mức nén của camera thật.

## Cách làm

- `tools/size_threshold.py`, chỉ đọc lại dự đoán đã lưu (không chạy mô hình). Kết quả ở `runs/size_threshold/` (`size_threshold.csv`, `thresholds.csv`, `people.csv`, `fp_background.csv`, `run_config.json`).
- Hai mô hình: mô hình gốc (E1, YOLO26s COCO) và mô hình chính (E2c, tinh chỉnh trên VisDrone + AFO).
- Hai chế độ:
  - **Cắt ô**: SeaDronesSee val thu nhỏ 1, 2, 3, 4, 6 lần, cắt ô 640 chồng 0,2, không lượt toàn ảnh (cùng dự đoán với `e6_sds_pilot.md`). 1 px ảnh = 1 px vào mạng.
  - **Toàn ảnh 1280**: ảnh gốc 3840×2160 (`sds_det.md`). Mạng thấy ảnh thu về cạnh dài 1280, nên px vào mạng = cạnh ngắn người × 1280 / 3840. Ở chế độ này **tỉ lệ cạnh ngắn người trên cạnh dài khung = px vào mạng / 1280**, đúng với mọi camera.
- Một người "được thấy" khi khớp một dự đoán conf ≥ 0,25 ở IoU ≥ 0,5 (so khớp tham lam trên toàn ảnh). Người không được thấy chia ba loại: **lệch** (có dự đoán IoU 0,3 tới dưới 0,5), **một phần** (không đủ IoU 0,3 nhưng có dự đoán nằm gần trọn trong người, diện tích nằm trong ≥ 0,7: mô hình chỉ thấy đầu, tay, áo phao), **bỏ sót hẳn**. Thêm **box thừa trên mỗi người** (dự đoán không khớp mà nằm gần trọn trong một người) và **tỉ lệ người bị tách** (từ hai dự đoán trở lên nằm trong người).
- Ngưỡng đặt trước khi tính, theo quy tắc "ổn định" của `flood_by_video.md`: **tốt** khi recall ≥ 0,5; **kém** khi 0,1 tới dưới 0,5; **không nhận** khi dưới 0,1. Nhóm dưới 20 người không xếp. Khoảng tin cậy 95% lấy mẫu lại theo video (11 video), nên rộng; xếp theo số ước lượng điểm.
- Cách so khớp theo từng người trên toàn ảnh khác cách chấm theo nhóm của `e6_sds_pilot.md` (quy ước COCO trong từng nhóm), nên số người mỗi nhóm và recall lệch chút ít so với file đó; kết luận giống nhau.

## Chế độ cắt ô (1 px ảnh = 1 px vào mạng)

Số đọc từ `runs/size_threshold/size_threshold.csv`. Cột tỉ lệ quy về khung 4K: cạnh ngắn người / 3840.

| px vào mạng | % cạnh khung 4K | Số người | Mô hình gốc | Mức | Mô hình chính | Mức |
|---|---|---|---|---|---|---|
| 0–4 | 0,000–0,104 | 28 | 0,000 (0,000–0,000) | không | 0,000 (0,000–0,000) | không |
| 4–6 | 0,104–0,156 | 159 | 0,006 (0,000–0,010) | không | 0,258 (0,000–0,307) | kém |
| 6–8 | 0,156–0,208 | 272 | 0,048 (0,000–0,063) | không | 0,511 (0,236–0,631) | tốt |
| 8–11 | 0,208–0,286 | 502 | 0,127 (0,011–0,202) | kém | 0,528 (0,246–0,798) | tốt |
| 11–16 | 0,286–0,417 | 760 | 0,211 (0,042–0,382) | kém | 0,593 (0,464–0,809) | tốt |
| 16–23 | 0,417–0,599 | 872 | 0,200 (0,099–0,379) | kém | 0,617 (0,464–0,734) | tốt |
| 23–32 | 0,599–0,833 | 644 | 0,259 (0,185–0,624) | kém | 0,543 (0,304–0,696) | tốt |
| 32–45 | 0,833–1,172 | 703 | 0,361 (0,291–0,557) | kém | 0,516 (0,198–0,608) | tốt |
| 45–64 | 1,172–1,667 | 484 | 0,519 (0,379–0,635) | tốt | 0,386 (0,061–0,510) | kém |
| 64–91 | 1,667–2,370 | 354 | 0,528 (0,300–0,621) | tốt | 0,251 (0,018–0,356) | kém |
| 91–128 | 2,370–3,333 | 261 | 0,716 (0,561–0,811) | tốt | 0,207 (0,000–0,327) | kém |
| 128–181 | 3,333–4,714 | 95 | 0,663 (0,571–0,700) | tốt | 0,126 (0,000–0,367) | kém |
| 181–256 | 4,714–6,667 | 79 | 0,506 (0,492–0,562) | tốt | 0,000 (0,000–0,000) | không |
| 256–362 | 6,667–9,427 | 28 | 0,464 (0,464–0,464) | kém | 0,000 (0,000–0,000) | không |
| ≥ 362 | ≥ 9,427 | 34 | 0,382 (0,382–0,382) | kém | 0,000 (0,000–0,000) | không |

## Chế độ toàn ảnh 1280 (tỉ lệ trên khung)

Ảnh gốc SeaDronesSee ít người nhỏ, nên các nhóm dưới 8 px có quá ít người để xếp. Cột diện tích là trung vị diện tích box người chia diện tích khung.

| px vào mạng | % cạnh dài khung | Diện tích (% khung, trung vị) | Số người | Mô hình gốc | Mức | Mô hình chính | Mức |
|---|---|---|---|---|---|---|---|
| 8–11 | 0,625–0,859 | 0,0196 | 77 | 0,208 (0,000–0,314) | kém | 0,623 (0,000–0,792) | tốt |
| 11–16 | 0,859–1,250 | 0,0303 | 251 | 0,323 (0,136–0,535) | kém | 0,721 (0,435–0,908) | tốt |
| 16–23 | 1,250–1,797 | 0,0548 | 224 | 0,393 (0,250–0,494) | kém | 0,339 (0,194–0,747) | kém |
| 23–32 | 1,797–2,500 | 0,1167 | 192 | 0,536 (0,158–0,559) | tốt | 0,479 (0,182–0,562) | kém |
| 32–45 | 2,500–3,516 | 0,187 | 155 | 0,761 (0,758–1,000) | tốt | 0,523 (0,000–0,544) | tốt |
| 45–64 | 3,516–5,000 | 0,3988 | 43 | 0,814 (0,792–1,000) | tốt | 0,279 (0,000–0,800) | kém |
| 64–91 | 5,000–7,109 | 0,7302 | 45 | 0,667 (0,606–0,833) | tốt | 0,000 (0,000–0,000) | không |
| 91–128 | 7,109–10,000 | 2,1708 | 22 | 0,591 (0,591–0,591) | tốt | 0,000 (0,000–0,000) | không |

Mô hình chính ở 16–32 px tụt xuống "kém" rồi lên lại ở 32–45 px; khoảng tin cậy rất rộng (16–23 px: 0,194–0,747) vì ở chế độ này mỗi nhóm chỉ đến từ vài video. Coi đây là nhiễu theo video, không phải một ngưỡng.

## Người rất to (chế độ cắt ô)

| px vào mạng | Mô hình | Recall | Lệch | Một phần | Bỏ sót hẳn | Box thừa / người | Người bị tách |
|---|---|---|---|---|---|---|---|
| 91–128 | gốc | 0,716 | 0,161 | 0,054 | 0,069 | 0,226 | 0,023 |
| 91–128 | chính | 0,207 | 0,023 | 0,080 | 0,690 | 0,107 | 0,004 |
| 181–256 | gốc | 0,506 | 0,228 | 0,215 | 0,051 | 0,506 | 0,076 |
| 181–256 | chính | 0,000 | 0,013 | 0,076 | 0,911 | 0,101 | 0,013 |
| 256–362 | gốc | 0,464 | 0,179 | 0,250 | 0,107 | 0,500 | 0,071 |
| 256–362 | chính | 0,000 | 0,000 | 0,071 | 0,929 | 1,464 | 0,071 |
| ≥ 362 | gốc | 0,382 | 0,176 | 0,382 | 0,059 | 0,853 | 0,206 |
| ≥ 362 | chính | 0,000 | 0,000 | 0,529 | 0,471 | 10,706 | 0,412 |

Báo nhầm ngoài người (dự đoán conf ≥ 0,25 không nằm trên người nào), cộng trên năm mức thu nhỏ, chế độ cắt ô: mô hình gốc 812, mô hình chính 6.435 (`fp_background.csv`).

## Nhận xét

1. **Ngưỡng của mô hình chính khi cắt ô (1 px ảnh = 1 px mạng): nhận tốt 6–45 px, nhận kém 4–6 px và 45–181 px, không nhận dưới 4 px và từ 181 px.** Quy về khung 4K: nhận tốt khi cạnh ngắn người chiếm khoảng 0,156–1,172% cạnh khung.
2. **Mô hình gốc ngược lại:** không nhận dưới 8 px, kém 8–45 px, tốt 45–256 px. Hai mô hình bổ sung nhau đúng ở ranh giới khoảng 45 px; đây là căn cứ cho việc ghép hai mô hình theo cỡ người (V4).
3. **Tỉ lệ trên khung chỉ có ý nghĩa ở chế độ toàn ảnh**, vì khi đó mạng thấy mọi camera ở cùng cạnh 1280. Mô hình chính nhận tốt khi cạnh ngắn người từ khoảng 0,625% cạnh dài khung (8 px vào mạng), và không nhận từ 5% (64 px vào mạng); mô hình gốc nhận tốt từ 1,797% (23 px). Khi cắt ô, điều quyết định là px vào mạng, không phải tỉ lệ khung: cùng tỉ lệ, camera nhiều điểm ảnh hơn cho người nhiều px hơn.
4. **Người rất to có bị nhận sai không: có, nặng với mô hình chính.** Từ 181 px mô hình chính không thấy ai; phần lớn là bỏ sót hẳn (0,911 ở 181–256 px), không phải lệch khung. Từ 362 px mô hình chính chia người thành nhiều mảnh: trung bình 10,706 box thừa trên một người, 0,412 số người bị tách thành từ hai box. Mỗi mảnh là một báo nhầm nằm trên người thật. Mô hình gốc cũng giảm từ 256 px khi cắt ô, chủ yếu do "một phần" (0,382 ở ≥ 362 px): ô 640 không chứa trọn người quá to. Ở chế độ toàn ảnh mô hình gốc không giảm, nhưng số người to ở đó quá ít để xếp.
5. **Ở người nhỏ, phần lớn bỏ sót của mô hình chính là lệch khung chứ không phải không thấy**: ở 4–6 px, 0,377 số người có dự đoán IoU 0,3–0,5; ở 6–11 px khoảng 0,29. Khớp với tập lũ, nơi recall người dưới 8 px tăng mạnh khi chấm ở IoU 0,3 (`flood.md`). Ở người nhỏ, khung đúng chỗ nhưng lệch cỡ; với cứu hộ, thấy đúng chỗ đã là đủ.
6. **Hệ quả cho cách chạy:** đưa người về khoảng 6–45 px vào mạng trước khi chạy mô hình chính. Thu nhỏ theo độ cao về 10 px (`scale_by_altitude.md`) nằm đúng dải này. Khi không có độ cao bay (video lũ), người to vẫn là điểm mù của mô hình chính.

## Giới hạn

- Một tập (biển, nhìn từ nhiều góc), 11 video; khoảng tin cậy rộng, nhất là ở chế độ toàn ảnh.
- Người nhỏ có được bằng cách thu nhỏ ảnh, không phải bay cao thật.
- Ngưỡng 0,5 và 0,1 là quy ước mô tả, đặt trước khi tính, không tối ưu cho tập nào.
- Một seed cho mỗi mô hình.

## Môi trường và tái lập

- Chỉ đọc lại dự đoán đã lưu, chạy trên CPU (WSL), commit trong `runs/size_threshold/run_config.json`. Dự đoán cắt ô: `runs/e6_sds/x<f>/{E1,E2c}` (cấu hình và lệnh ở `e6_sds_pilot.md`); dự đoán toàn ảnh: `runs/sds_det/{E1,E2c}` (`configs/experiments/E1_sds.yaml`, `E2c_sds.yaml`, `sds_det.md`).
- Hình: `size_threshold_recall.png` (chép từ `runs/size_threshold/recall_by_px_in.png`).

```bash
.venv/bin/python tools/size_threshold.py --output runs/size_threshold
```

![Recall theo px vào mạng](size_threshold_recall.png)
