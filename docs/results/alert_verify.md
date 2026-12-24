# Trạm mặt đất xem lại ảnh cắt của cảnh báo (V17)

**Đang làm. Sơ bộ.** ROADMAP V17. Quy tắc dưới đây ghi và commit trước khi chạy mô hình nào trên ảnh cắt.

**Câu hỏi:** trạm mặt đất chạy lại một mô hình trên ảnh cắt nó đã nhận cho mỗi cảnh báo. Làm vậy có loại được phần lớn cảnh báo nhầm mà không làm mất người đã được cảnh báo không?

## Căn cứ

- **Cảnh báo nhầm nhiều.** Trên SeaDronesSee-MOT với chiến lược gom theo mặt đất (`sds_mot_confirm.md`): v21 ở 2 khung/giây có 13/37 cảnh báo nhầm, ở 10 khung/giây 44/78; v5 có 3/9; v13 có 0/4.
- **UAV không đủ sức xem kỹ, trạm thì đủ.** TTA và chạy hai mô hình đều quá chậm cho UAV (`tta.md`, `size_ensemble.md`). Trạm mặt đất có thời gian, nhưng chỉ có ảnh cắt.
- **Ảnh cắt phóng to người.** Trạm nhận ảnh 256 × 256 JPEG chất lượng 80 quanh tâm box (`edge/alerts.py`, `crop_jpeg_base64`). Chạy ở cỡ vào 640 thì người được phóng 2,5 lần. Người ở v21 có cạnh ngắn trung vị 80 px, vào mạng khoảng 200 px: đúng dải mô hình gốc mạnh (≥ 45 px, `size_threshold.md`).

## Cách làm (cố định trước)

- **Cảnh báo.** Dùng lại xác nhận đã có của chiến lược `geo` (`confirmations.jsonl`), không chạy lại pipeline:
  - `runs/sds/val-m100-DJI_0001-v21/geo` (2 khung/giây) và `geo_10fps` (10 khung/giây);
  - `runs/sds/val-mavic-DJI_0065-v5/geo`;
  - `runs/sds/train-mavic-DJI_0064-v13/geo`.

  Tổng 128 cảnh báo, 60 nhầm.
- **Nhãn đúng/nhầm của cảnh báo.** Đúng như `eval/track_confirm_eval.py` (hàm `match_track`, dùng lại, không viết lại): khớp với người thật cùng khung khi IoU ≥ 0,3 hoặc tâm box cảnh báo nằm trong box người.
- **Ảnh cắt.** Dựng lại đúng ảnh trạm nhận: gọi `crop_jpeg_base64` của `edge/alerts.py` trên khung gốc 4K (`data/processed/sds_mot/<video>/frames/<frame_id>.jpg`), giải mã JPEG.
- **Bộ xem lại.** Chạy mô hình trên ảnh cắt ở imgsz 640, conf 0,01, chỉ lớp người. Giữ cảnh báo nếu có box người conf ≥ τ khớp với box cảnh báo (đổi sang toạ độ ảnh cắt), theo cùng luật IoU ≥ 0,3 hoặc tâm nằm trong. Không khớp thì cảnh báo bị đánh dấu "cần xem lại".
  - **Chính:** mô hình gốc YOLO26s COCO (`yolo26s.pt`, như E1). Lý do: precision cao hơn (0,615 so với 0,287 trên tập lũ, `flood.md`) và mạnh với người to, mà người trong ảnh cắt đã được phóng to.
  - **Phụ:** mô hình chính E2c (`runs/train/E2c_s0/weights/best.pt`), cùng cách.
- **Ngưỡng τ = 0,25, cố định trước**, bằng ngưỡng vận hành của luận văn. ROADMAP định chọn τ trên các đoạn train, nhưng đoạn train duy nhất (v13) không có cảnh báo nhầm nào nên không chọn được. Bảng theo τ khác chỉ để mô tả, không dùng để quyết định.
- **Chỉ số** (mỗi lần chạy và gộp bốn lần chạy):
  - cảnh báo nhầm bị loại / tổng cảnh báo nhầm;
  - cảnh báo đúng bị loại / tổng cảnh báo đúng;
  - số người được cảnh báo trước và sau khi lọc (tính lại bằng `score` của `eval/track_confirm_eval.py`);
  - thời gian xem lại mỗi ảnh cắt trên máy phát triển (trung vị, chỉ so tương đối).
- **Quy tắc quyết định.** Bộ xem lại chính đáng thành tuỳ chọn của trạm nếu, gộp bốn lần chạy, nó loại ít nhất một nửa cảnh báo nhầm (≥ 30/60) **và** số người được cảnh báo không giảm ở lần chạy nào. Kể cả khi đạt: trạm chỉ đánh dấu "cần xem lại", không xoá cảnh báo, và bật hay không là quyết định của học viên (ROADMAP mục 6).
- **Không** dùng tập lũ đã khoá. Trạm đã khoá mã: đây là công cụ đánh giá ngoài pipeline (`tools/alert_verify.py`), không sửa `ground/`.

## Giới hạn biết trước

- Ba đoạn video, drone gần như đứng yên; 128 cảnh báo không độc lập (nhiều cảnh báo lặp của cùng một người hay cùng một vật).
- Mô hình chính đã thấy SeaDronesSee? Không: E2c huấn luyện trên VisDrone và AFO. Mô hình gốc huấn luyện trên COCO.
