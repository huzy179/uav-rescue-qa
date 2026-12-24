# Thu nhỏ người dưới nước khi huấn luyện bằng ghép lưới (V19)

**Đang làm.** ROADMAP V19. Quy tắc dưới đây ghi và commit trước khi huấn luyện.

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
