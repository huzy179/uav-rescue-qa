# Chọn mô hình theo độ cao bay (V12): không khác mô hình chính, không tốn thêm suy luận

ROADMAP V12, bản rẻ của ghép hai mô hình (V4, `size_ensemble.md`).

**Câu hỏi:** chỉ chạy một mô hình mỗi khung, chọn theo cỡ người dự kiến từ độ cao bay, có lấy lại được phần lợi của ghép hai mô hình mà không phải chạy gấp đôi không?

**Kết luận.** Trên SeaDronesSee-MOT có độ cao thật, chọn theo độ cao không khác mô hình chính có ý nghĩa (AP50 −0,006), cũng không khác bản ghép hai mô hình (AP50 −0,036). Nó hơn mô hình gốc có ý nghĩa (AP50 +0,101). Bản ghép cũng không hơn mô hình chính có ý nghĩa trên tập này (+0,030). Không bật.

Có ba lý do làm phép thử yếu:
- chỉ 15% số khung bay đủ thấp để chọn mô hình gốc;
- 14 video gốc;
- tập này gần như không có người nhỏ.

## Cách làm

- **Quy tắc** (`tools/size_select_altitude.py select`): tính cỡ người dự kiến vào mạng ở chế độ toàn ảnh 1280. Công thức là `edge.georef.expected_person_px` (người 0,5 m, góc nhìn chéo 82° như `configs/edge.yaml`) nhân 1280 / cạnh dài khung.
  - Dưới T thì dùng box của mô hình chính (E2c).
  - Từ T trở lên thì dùng box của mô hình gốc (E1).
  - **T = 45 px lấy nguyên từ V4** (chọn trên SeaDronesSee val, khác tập này), không chọn lại.
- **Dữ liệu.** SeaDronesSee-MOT, 23 đoạn (cả train và val, vì không chọn gì trên đây), lấy 2 khung/giây từ bản 10 khung/giây của V5 (`tools/size_select_altitude.py prepare`, `data/processed/sds_mot_det`).
  - Có 1.680 khung 4K và 5.952 người có nhãn, trong đó 5.429 người trên 32 px, 515 người 16–32 px, 8 người 8–16 px.
  - Độ cao lấy từ telemetry từng khung.
- **Chạy.** E1 và E2c toàn ảnh 1280, conf 0,001 (`configs/experiments/E1_sds-mot-2fps.yaml`, `E2c_sds-mot-2fps.yaml`). Bản ghép V4 ở T = 45 chạy bằng `tools/size_ensemble.py` trên cùng dự đoán.
- **Chấm.** Bootstrap cặp 1.000 lần theo video gốc (mã `vNN`; phần train và val của cùng một video là một cụm, 14 cụm), IoU 0,5 và 0,3 (`runs/size_select/compare_*`).

## Kết quả

Khung chọn mô hình gốc: 0,150 (`runs/size_select/altitude/choice_by_clip.csv`). Chỉ các đoạn bay 8,7–9,3 m có cỡ người dự kiến vào mạng quanh 45 px; mọi đoạn từ 10 m trở lên đều dùng mô hình chính.

B − A, nhóm tất cả, IoU 0,5 (`compare.csv`). In đậm là có ý nghĩa.

| A | B | AP50 A | AP50 B | Hiệu AP50 | Hiệu recall ở 0,25 |
|---|---|---|---|---|---|
| Mô hình chính | Chọn theo độ cao | 0,495 | 0,489 | −0,006 (−0,036 đến +0,085) | +0,042 (0,000 đến +0,158) |
| Mô hình gốc | Chọn theo độ cao | 0,388 | 0,489 | **+0,101 (+0,004 đến +0,213)** | +0,064 (−0,094 đến +0,245) |
| Ghép hai mô hình | Chọn theo độ cao | 0,525 | 0,489 | −0,036 (−0,120 đến +0,018) | +0,007 (0,000 đến +0,018) |
| Mô hình chính | Ghép hai mô hình | 0,495 | 0,525 | +0,030 (−0,013 đến +0,151) | +0,035 (−0,009 đến +0,154) |

Ở IoU 0,3, chọn theo độ cao so với ghép hai mô hình: recall +0,015 (+0,004 đến +0,037) có ý nghĩa, AP −0,041 không có ý nghĩa. Mọi so sánh còn lại giống IoU 0,5.

## Nhận xét

1. **Đúng chỗ, nhưng ít chỗ.** Quy tắc chỉ đổi sang mô hình gốc khi bay rất thấp (dưới khoảng 10 m với camera 4K và chạy toàn ảnh). Đó là nơi người to và mô hình chính yếu. Bay tìm kiếm thường cao hơn nhiều (dải bay V7: từ 24 m trở lên), nên trong thực tế quy tắc gần như luôn chọn mô hình chính.
2. **Không thay được ghép hai mô hình trên tập lũ.** Tập lũ không có độ cao, và người lũ to là do từng khung cận cảnh, không đoán được từ độ cao chung.
3. **Pipeline cuối đã giải chuyện người to theo cách khác.** Thu nhỏ theo độ cao đưa người về khoảng 10 px vào mạng (`scale_by_altitude.md`), nên mô hình chính không gặp người to. Chọn mô hình chỉ có ích ở chế độ toàn ảnh không thu nhỏ.

## Giới hạn

- 14 video, phần lớn người trên 32 px trên khung 4K; gần như không có người nhỏ để kiểm "không mất người nhỏ".
- Chỉ 252 khung chọn mô hình gốc, từ 2 video bay thấp (v0, v18).

## Tái lập

```bash
.venv/bin/python tools/size_select_altitude.py prepare --out data/processed/sds_mot_det
for m in E1 E2c; do .venv/bin/python scripts/run_baseline.py --config configs/experiments/${m}_sds-mot-2fps.yaml --device 0; done
.venv/bin/python tools/size_select_altitude.py select --small runs/sds_mot_det/E2c --large runs/sds_mot_det/E1 \
  --data data/processed/sds_mot_det --output runs/size_select/altitude
D=data/processed/sds_mot_det
.venv/bin/python tools/size_ensemble.py --small runs/sds_mot_det/E2c --large runs/sds_mot_det/E1 \
  --images $D/images --labels $D/labels --thresholds 45 --output runs/size_select/ensemble
.venv/bin/python eval/compare_runs.py --a runs/sds_mot_det/E2c --b runs/size_select/altitude --images $D/images \
  --labels $D/labels --iou 0.5 --cluster-pattern '^.*-(v\d+)__' --output runs/size_select/compare_E2c_altitude_iou0.5
```
