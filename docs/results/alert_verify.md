# Trạm mặt đất xem lại ảnh cắt của cảnh báo (V17)

**Không đạt quy tắc, không bật. Sơ bộ.** ROADMAP V17. Quy tắc ghi và commit trước khi chạy mô hình nào trên ảnh cắt (commit `487b6ab`); kết quả ở mục "Kết quả".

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


## Kết quả

Chạy ở commit `a883a8c`, không có thay đổi chưa commit, RTX 5060 (WSL). Số từ `runs/alert_verify/summary.csv`; conf khớp của từng cảnh báo ở `alerts.csv`. Trước khi lọc, nhãn đúng/nhầm cho đúng số của `sds_mot_confirm.md`: 128 cảnh báo, 60 nhầm, 33 người được cảnh báo.

### Bộ xem lại chính: mô hình gốc, τ = 0,25

| Lần chạy | Cảnh báo | Nhầm bị loại / nhầm | Đúng bị loại / đúng | Người được cảnh báo trước → sau |
|---|---|---|---|---|
| v21, 2 khung/giây | 37 | 11/13 | 7/24 | 12 → 12 |
| v21, 10 khung/giây | 78 | 37/44 | 10/34 | 13 → 10 |
| v5, 2 khung/giây | 9 | 3/3 | 5/6 | 6 → 1 |
| v13, 2 khung/giây | 4 | 0/0 | 4/4 | 2 → 0 |
| **Gộp** | **128** | **51/60** | **26/68** | **33 → 23** |

### Bộ xem lại phụ: mô hình chính, τ = 0,25

| Lần chạy | Nhầm bị loại / nhầm | Đúng bị loại / đúng | Người trước → sau |
|---|---|---|---|
| v21, 2 khung/giây | 10/13 | 24/24 | 12 → 0 |
| v21, 10 khung/giây | 36/44 | 32/34 | 13 → 2 |
| v5, 2 khung/giây | 3/3 | 5/6 | 6 → 1 |
| v13, 2 khung/giây | 0/0 | 4/4 | 2 → 0 |
| **Gộp** | **49/60** | **65/68** | **33 → 3** |

### Theo τ (gộp bốn lần chạy, chỉ để mô tả)

| τ | Mô hình gốc: nhầm bị loại | đúng bị loại | người sau | Mô hình chính: nhầm bị loại | đúng bị loại | người sau |
|---|---|---|---|---|---|---|
| 0,1 | 42 | 21 | 26 | 34 | 61 | 7 |
| 0,15 | 45 | 22 | 25 | 40 | 63 | 5 |
| 0,2 | 48 | 24 | 24 | 45 | 64 | 4 |
| 0,25 | 51 | 26 | 23 | 49 | 65 | 3 |
| 0,3 | 54 | 29 | 23 | 52 | 66 | 2 |
| 0,4 | 56 | 34 | 20 | 53 | 67 | 1 |
| 0,5 | 57 | 43 | 14 | 56 | 68 | 0 |

Không ngưỡng nào giữ được cả 33 người.

Thời gian xem lại một ảnh cắt trên máy phát triển (trung vị, `timing.json`): mô hình gốc 12,23 ms, mô hình chính 11,5 ms. Chỉ so tương đối.

### Áp quy tắc

- Loại ít nhất 30/60 cảnh báo nhầm: đạt (51/60).
- Số người được cảnh báo không giảm ở lần chạy nào: **không đạt** (v21 ở 10 khung/giây 13 → 10, v5 6 → 1, v13 2 → 0).

**Kết luận: không bật.** Trạm xem lại ảnh cắt bằng một mô hình có sẵn loại được phần lớn cảnh báo nhầm, nhưng cũng làm mất người thật. Với bài toán cứu hộ, mất người tệ hơn giữ cảnh báo nhầm.

## Nhận xét

- **Mất người tuỳ cỡ người.** Cạnh ngắn trung vị của box cảnh báo đúng trên khung 4K (`true_alert_sizes.json`, tính sau khi có kết quả): v21 (40 m) 91,5 px ở 2 khung/giây và 89,3 px ở 10 khung/giây; v5 (122–140 m) 36,0 px; v13 (91 m) 36,1 px. Ở v21, mô hình gốc giữ đủ 12 người và loại 11/13 cảnh báo nhầm ở 2 khung/giây. Ở hai đoạn bay cao, nó bỏ gần hết cảnh báo đúng.
- **Mô hình chính hỏng khi người bị phóng to.** Ảnh cắt 256 chạy ở 640 phóng người 2,5 lần; người ở v21 đã có cạnh ngắn trung vị 91,5 px trước khi phóng, tức vào mạng ở dải mô hình chính yếu (`size_threshold.md`, kém từ 45 px trở lên). Nó loại 65/68 cảnh báo đúng.
- **Ý chưa kiểm (đặt ra sau khi xem kết quả, không được dùng làm kết luận):** chỉ xem lại khi người dự kiến đủ to theo độ cao bay, như cách chọn mô hình của V12; hoặc chạy mô hình chính ở cỡ ảnh cắt gốc (imgsz 256) để không phóng to. Cả hai cần dữ liệu mới để kiểm, vì đã được gợi ra từ chính bốn lần chạy này.

## Giới hạn

- Ba đoạn video, drone gần như đứng yên; 128 cảnh báo không độc lập (nhiều cảnh báo lặp của cùng một người hay cùng một vật). Không có khoảng tin cậy.
- Hai đoạn bay cao chỉ có 6 và 4 cảnh báo đúng.
- Bộ xem lại dùng mô hình có sẵn, không huấn luyện riêng cho ảnh cắt.

## Tái lập

```bash
.venv/bin/python tools/alert_verify.py \
    --runs runs/sds/val-m100-DJI_0001-v21/geo runs/sds/val-m100-DJI_0001-v21/geo_10fps \
           runs/sds/val-mavic-DJI_0065-v5/geo runs/sds/train-mavic-DJI_0064-v13/geo \
    --models goc=yolo26s.pt chinh=runs/train/E2c_s0/weights/best.pt --device 0 --out runs/alert_verify
```
