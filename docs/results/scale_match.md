# Thu nhỏ người dưới nước khi huấn luyện bằng ghép lưới (V19)

**Không đạt quy tắc, không dùng. Sơ bộ (một seed).** ROADMAP V19. Quy tắc ghi và commit trước khi huấn luyện; kết quả ở mục "Kết quả" cuối file.

**Câu hỏi:** cho mô hình chính học thêm người dưới nước ở cỡ nhỏ (khoảng 5–15 px vào mạng) có làm nó bắt người trong nước tốt hơn ở cấu hình cuối (cắt ô, thu nhỏ theo độ cao về 10 px) không, mà không mất người nhỏ trên ảnh phố?

## Căn cứ

- **Scale Match** (Yu và cộng sự 2020, TinyPerson): phân bố cỡ vật lúc huấn luyện nên khớp với dữ liệu đích. **SNIP** (Singh và Davis 2018): mô hình học tốt nhất ở dải cỡ sẽ gặp khi chạy. **Kisantal và cộng sự 2019**: tăng mẫu vật nhỏ bằng tăng cường dữ liệu.
- **Đo trên dữ liệu huấn luyện của mô hình chính** (cạnh ngắn nhãn vào mạng 1280, phân vị 10–90%, 1.500 ảnh đầu mỗi tập; chưa tính tăng cường tỉ lệ):
  - VisDrone train (người đi phố): 4,7–25,4 px; 0,311 dưới 8 px, 0,389 từ 8 đến 16 px.
  - AFO train (người dưới nước): 14,7–35,7 px; 0,002 dưới 8 px, 0,130 từ 8 đến 16 px.
  - Nghĩa là mô hình gần như chưa thấy người nhỏ **trong nước**, đúng trường hợp cảnh lũ.
- Thu nhỏ từng ảnh không đủ: Ultralytics phóng cạnh dài mọi ảnh về imgsz khi huấn luyện (`ultralytics/data/base.py`, `load_image`). Vì vậy phải ghép nhiều ảnh thu nhỏ vào một khung.

## Cách làm (cố định trước)

- **Dữ liệu ghép** (`tools/scale_match.py`): khung 1920 × 1080 ghép k × k ảnh AFO train (cùng tỉ lệ 16:9, không cắt), mỗi ảnh thu nhỏ bằng INTER_AREA. Có 500 khung 2 × 2 và 500 khung 3 × 3, seed 0, mỗi khung k² ảnh khác nhau. Bỏ nhãn có cạnh ngắn vào mạng dưới 2 px.
  - Kết quả: 1.000 khung, 53.473 người, cạnh ngắn vào mạng 5,2–14,7 px (phân vị 10–90%), 0,397 dưới 8 px.
- **Huấn luyện** (`configs/experiments/E2csm2_s0.yaml`): tinh chỉnh tiếp E2c theo lịch 2 của V6 (`tools/finetune.py`, AdamW lr0 1e-4, không warmup, 10 epoch, batch 4, RTX 5060). Dữ liệu là VisDrone train + AFO train + 1.000 khung ghép.
- **Nhánh đối chứng:** `E2cctl2_s0` của V6, cùng lịch, cùng seed, không có khung ghép. Mọi so sánh là nhánh ghép lưới so với nhánh đối chứng.
- **Kiểm** (bootstrap cặp 1.000 lần, IoU 0,5 và 0,3):
  1. **Chính:** SeaDronesSee val, cấu hình cuối (cắt ô 640, thu nhỏ về 10 px theo độ cao), theo video.
  2. VisDrone test-dev toàn ảnh 1280, theo video, có vùng bỏ qua.
  3. AFO test toàn ảnh 1280, theo ảnh.
  4. Phụ, kiểm cơ chế: AFO test ghép lưới (200 khung, seed 1, cùng công cụ); không dùng để quyết định vì cùng cách dựng với dữ liệu huấn luyện.
- **Quy tắc quyết định.** Nhánh ghép lưới là ứng viên thay mô hình chính nếu đủ ba điều kiện:
  - AP50 nhóm tất cả trên SeaDronesSee val (cấu hình cuối) cao hơn nhánh đối chứng có ý nghĩa;
  - AP50 dưới 8 px trên VisDrone test-dev không thấp hơn có ý nghĩa;
  - AP50 trên AFO test không thấp hơn có ý nghĩa.

  Kể cả khi đạt, đổi mô hình của cấu hình cuối là quyết định của học viên (ROADMAP mục 6), và cần kiểm trên tập lũ v2 (V14).
- **Không** chạy trên tập lũ đã khoá.

## Bổ sung trước khi có kết quả

Ghi sau khi nhánh đối chứng huấn luyện xong, trước khi nhánh ghép lưới xong và trước khi chạy dự đoán của nhánh nào. Nhánh đối chứng `E2cctl2_s0` có mAP50 val cuối 0,77729, dưới mô hình chính E2c (0,782): lịch 2 không đạt quy tắc của V6 (`hard_negatives.md`). So với nhánh đối chứng vẫn là phép so có kiểm soát (cùng lịch, cùng seed), nhưng một nhánh hơn nhánh đối chứng vẫn có thể kém E2c. Vì vậy:
- báo thêm so cặp nhánh ghép lưới với E2c trên SeaDronesSee val (cấu hình cuối), VisDrone test-dev và AFO test;
- nhánh ghép lưới chỉ là ứng viên thay mô hình chính nếu, ngoài ba điều kiện trên, AP50 trên SeaDronesSee val (cấu hình cuối) và AP50 dưới 8 px trên VisDrone test-dev **không thấp hơn E2c có ý nghĩa**;
- nếu nhánh ghép lưới hơn nhánh đối chứng mà không đạt điều kiện so với E2c, kết luận là ghép lưới có tác dụng nhưng phải đưa vào một lần huấn luyện đầy đủ (Kaggle) mới dùng được.

## Kết quả

Huấn luyện xong cả hai nhánh: mAP50 val cuối (VisDrone + AFO val, không có khung ghép) của nhánh ghép lưới 0,77729 (`runs/train/E2csm2_s0/results.csv`), của nhánh đối chứng 0,77729 (`runs/train/E2cctl2_s0/results.csv`). Dự đoán chạy ở commit `f099fe7`, không có thay đổi chưa commit. Bootstrap cặp 1.000 lần, A là mốc, B là nhánh được so; diff = B − A kèm khoảng tin cậy 95% (`runs/scale_match/compare_*/compare.csv`).

### Nhánh ghép lưới so với nhánh đối chứng, IoU 0,5

| Tập (kiểm) | Nhóm | AP50 đối chứng | AP50 ghép lưới | Hiệu (KTC 95%) | Ý nghĩa |
|---|---|---|---|---|---|
| SeaDronesSee val, cấu hình cuối (1, chính) | tất cả | 0,5071 | 0,4907 | −0,0165 (−0,0325 đến 0,0309) | không |
| SeaDronesSee val, toàn ảnh 1280 | tất cả | 0,423 | 0,4205 | −0,0025 (−0,0595 đến 0,0464) | không |
| VisDrone test-dev (2) | tất cả | 0,5021 | 0,5051 | 0,0029 (0,0013 đến 0,0051) | có |
| VisDrone test-dev (2) | <8 px | 0,2374 | 0,2413 | 0,0039 (0,0009 đến 0,009) | có |
| AFO test (3) | tất cả | 0,6433 | 0,627 | −0,0162 (−0,0254 đến −0,0076) | có |
| AFO test (3) | 16–32 px | 0,2405 | 0,3078 | 0,0673 (0,0338 đến 0,1076) | có |
| AFO test (3) | >32 px | 0,6677 | 0,6424 | −0,0253 (−0,0335 đến −0,0154) | có |
| AFO test ghép lưới (4, kiểm cơ chế) | tất cả | 0,5067 | 0,5288 | 0,0221 (0,0092 đến 0,0346) | có |
| AFO test ghép lưới (4) | <8 px | 0,0489 | 0,3636 | 0,3147 (0,249 đến 0,3713) | có |
| AFO test ghép lưới (4) | 8–16 px | 0,4313 | 0,4705 | 0,0392 (0,024 đến 0,0544) | có |
| AFO test ghép lưới (4) | >32 px | 0,7839 | 0,7395 | −0,0444 (−0,0769 đến −0,0218) | có |

Ở IoU 0,3: SeaDronesSee val cấu hình cuối −0,016 (−0,0373 đến 0,0051, không có ý nghĩa); VisDrone test-dev dưới 8 px 0,0033 (có ý nghĩa); AFO test 0,0001 (không có ý nghĩa); AFO ghép lưới dưới 8 px 0,3387 (có ý nghĩa).

Recall ở conf 0,25, IoU 0,5, SeaDronesSee val cấu hình cuối: 0,563 (đối chứng) và 0,5327 (ghép lưới), hiệu −0,0303, có ý nghĩa.

### So với mô hình chính E2c, IoU 0,5 (bổ sung ghi trước khi có kết quả)

| Tập | Nhóm | AP50 E2c | AP50 đối chứng | AP50 ghép lưới | Ghép lưới − E2c (KTC 95%) | Ý nghĩa |
|---|---|---|---|---|---|---|
| SeaDronesSee val, cấu hình cuối | tất cả | 0,5307 | 0,5071 | 0,4907 | −0,04 (−0,0653 đến 0,0158) | không |
| VisDrone test-dev | <8 px | 0,2413 | 0,2374 | 0,2413 | 0,0 (−0,0103 đến 0,0038) | không |
| AFO test | tất cả | 0,5676 | 0,6433 | 0,627 | 0,0595 (0,0491 đến 0,0691) | có |

Đối chứng so với E2c: SeaDronesSee val cấu hình cuối −0,0235 (không có ý nghĩa); VisDrone test-dev dưới 8 px −0,0039 (có ý nghĩa).

### Áp quy tắc

- Điều kiện 1 (chính), AP50 SeaDronesSee val cấu hình cuối cao hơn nhánh đối chứng có ý nghĩa: **không đạt** (−0,0165, không có ý nghĩa).
- Điều kiện 2, AP50 dưới 8 px VisDrone test-dev không thấp hơn có ý nghĩa: đạt (0,0039, cao hơn có ý nghĩa).
- Điều kiện 3, AP50 AFO test không thấp hơn có ý nghĩa: **không đạt** (−0,0162, thấp hơn có ý nghĩa).
- Điều kiện so với E2c: SeaDronesSee val (−0,04) và VisDrone dưới 8 px (0,0) không thấp hơn có ý nghĩa; không cần xét vì điều kiện 1 đã hỏng.

**Kết luận: nhánh ghép lưới không phải ứng viên thay mô hình chính; không đưa vào lần huấn luyện đầy đủ.** Trường hợp "có tác dụng nhưng cần huấn luyện đầy đủ" của mục bổ sung chỉ áp dụng khi nhánh ghép lưới hơn nhánh đối chứng, ở đây không hơn.

## Nhận xét

- **Cơ chế có tác dụng trên chính loại ảnh đã dựng.** Trên AFO test ghép lưới, AP50 dưới 8 px tăng từ 0,0489 lên 0,3636: mô hình học được người dưới nước nhỏ khi ảnh nhỏ được dựng cùng cách với dữ liệu huấn luyện. Đây chỉ là kiểm cơ chế (điều 4), không dùng để quyết định.
- **Không chuyển sang người nhỏ thật.** Trên SeaDronesSee val ở cấu hình cuối, người được thu nhỏ về khoảng 10 px theo độ cao, đúng dải đã dạy, mà AP50 không tăng (−0,0165, không có ý nghĩa) và recall ở conf 0,25 giảm có ý nghĩa (−0,0303). Ảnh ghép là ảnh AFO thu nhỏ bằng INTER_AREA ghép sát nhau, khác người nhỏ thật về nhiễu, độ mờ và nền; mô hình có thể học đặc trưng của ảnh ghép hơn là của người nhỏ.
- **Đổi người to lấy người nhỏ trên AFO.** Trên AFO test toàn ảnh, nhóm 16–32 px tăng (0,0673) nhưng nhóm trên 32 px giảm (−0,0253), nhóm này chiếm phần lớn nên AP50 chung giảm.
- **Nhánh đối chứng và nhánh ghép lưới đều hơn E2c trên AFO test** (0,5676 so với 0,6433 và 0,627): việc tinh chỉnh tiếp lịch 2 giúp AFO, không phải ghép lưới.

## Giới hạn

- Một seed mỗi nhánh; huấn luyện tiếp 10 epoch từ E2c chứ không huấn luyện từ đầu, và lịch 2 đã kéo mAP50 val của chính nhánh đối chứng xuống dưới E2c (`hard_negatives.md`).
- Chỉ một cách dựng (lưới 2 × 2 và 3 × 3, 1.000 khung, INTER_AREA). Không thử tỉ lệ khung ghép khác, dán người nhỏ vào nền khác (copy-paste) hay mô phỏng mờ của ảnh nhỏ thật.
- SeaDronesSee val không có người dưới 8 px theo nhãn gốc; nhóm cỡ trong bảng theo nhãn gốc, không theo cỡ sau khi thu nhỏ.
- Không chạy trên tập lũ đã khoá.

## Tái lập

```bash
.venv/bin/python tools/scale_match.py --help                       # dựng data/processed/afo_grid (train seed 0, test seed 1)
.venv/bin/python tools/finetune.py --config configs/experiments/E2csm2_s0.yaml
.venv/bin/python scripts/run_tiled.py --config configs/experiments/E2csm2_sds_tiled_px10.yaml
.venv/bin/python scripts/run_baseline.py --config configs/experiments/E2csm2_visdrone-testdev.yaml   # tương tự _sds, _afo, _afo-grid
.venv/bin/python eval/compare_runs.py --a runs/sds_det/E2cctl2_tiled_px10 --b runs/sds_det/E2csm2_tiled_px10 \
  --images data/processed/sds_det/images/val --labels data/processed/sds_det/labels/val --iou 0.5 \
  --cluster-pattern '^(v\d+)_' --output runs/scale_match/compare_sds_px10_iou0.5
```

Mọi lệnh so sánh khác cùng dạng; thư mục kết quả ở `runs/scale_match/`.
