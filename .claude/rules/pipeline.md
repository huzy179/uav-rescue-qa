---
paths:
  - "edge/**"
  - "ground/**"
  - "sim/**"
  - "shared/**"
---

# Pipeline UAV và trạm mặt đất

Thiết kế chi tiết ở mục 3 của `docs/ROADMAP.md` và mục 7 trở đi của `docs/TECHNICAL.md`.

**Mã đã khoá từ 29/11 tại `6cb6b0e`** (chương 5 và phụ lục C của quyển báo số test, dòng mã tại commit này). Không sửa các thư mục ở đây trước bảo vệ 15/12; lỗi tìm thấy thì ghi vào `docs/CAI_TIEN.md` hoặc phần giới hạn của quyển, và hỏi người dùng nếu lỗi làm sai một con số đã báo. Tính năng mới cho demo đi bằng gói hoặc công cụ riêng (`showcase/`, `tools/`), import từ đây chứ không sửa ở đây (`/try-improvement` mục 0).

Các ràng buộc dưới đây không được phá:

- **Ultralytics chỉ được import trong `edge/detector.py`.** Mọi khối khác nhận `Detection` từ `shared/schema.py`, nhờ đó test chạy bằng `FakeDetector` mà không cần mô hình.
- **Không gọi `time.time()` hay `datetime.now()` trong pipeline.** Thời gian lấy từ dấu thời gian của khung hình (`frame_time`); bộ giả lập mạng cũng chạy theo đồng hồ này với seed cố định, để một lần chạy RQ3 cho cùng kết quả khi chạy lại. Thời gian xử lý thật đo riêng bằng `perf_counter` và chỉ ghi vào log.
- **Mỗi khối là một `Protocol` có bản giả** (`Detector`, `TelemetrySource`, `Transport`). `edge/main.py` chỉ nối các khối, không chứa logic.
- **`Detector.detect` luôn trả box ở toạ độ ảnh gốc**, kể cả khi thu nhỏ khung (`scale > 1`) hay cắt ô; georef và confirm không biết khung đã bị thu nhỏ.
- **Mỗi chặng ghi log JSONL; chỉ số tính sau từ log** bằng script trong `eval/`. Không tính chỉ số ngay trong pipeline.
- **`georef` là hàm thuần và có hàm ngược.** Thêm hay sửa phép chiếu thì phải có test đi một vòng pixel → GPS → pixel.
- **Cảnh báo gửi qua outbox SQLite**: `coords` trước, `crop` sau, cùng `alert_id`. Trạm mặt đất bỏ qua `alert_id` đã có, nên gửi lại không sinh cảnh báo trùng.
- **Luật gộp sự cố ở `ground/incidents.py` là hàm thuần**, `ground/app.py` chỉ đọc ghi SQLite; gộp trong một giao dịch `BEGIN IMMEDIATE`. Đổi luật thì chấm lại bằng `eval/incident_merge_eval.py`.
- **`ground/` không được import torch, ultralytics hay opencv.** `shared/` chỉ dùng pydantic và PyYAML, vì cả hai phía đều cài nó.
- **Đổi cỡ khung nằm trong `Detector.detect`** (`edge/detector.py`): `cv2.resize` khi tắt `gpu_resize`, `resize_torch` khi bật. Mặc định trong mã là tắt để mọi kết quả cũ tái lập được; `configs/edge.yaml` và `configs/demo/` bật (quyết định #20). `import ultralytics` ép OpenCV chạy một luồng, nên thêm bước xử lý ảnh bằng cv2 trên khung 4K trong cùng tiến trình thì đo thời gian ngay trong pipeline, không suy từ bench riêng.
- **Cấu hình mới đọc bằng Pydantic**, để sai tên khoá hay sai kiểu bị báo ngay lúc khởi động.
