# Ngưỡng conf riêng cho TensorRT INT8: lấy lại phần lớn recall vận hành, không lấy lại hết

Đề xuất ở `docs/CAI_TIEN.md` mục 2. `rq2_t4.md` cho thấy INT8 nén độ tin cậy xuống. Trên VisDrone test-dev, toàn ảnh, ở conf 0,25:

- INT8 mất 0,130 recall vận hành so với PyTorch;
- với người dưới 8 px, recall vận hành giảm từ 0,217 còn 0,108, trong khi recall tối đa gần như giữ (0,477 → 0,461).

**Câu hỏi:** một ngưỡng riêng cho INT8, chọn trên tập val, có lấy lại recall vận hành của PyTorch ở 0,25 mà không thêm báo nhầm không?

## Cách làm

- **Công cụ.** `tools/int8_conf.py` (công cụ mới, không sửa mã đã khoá) đọc lại `boxes.csv` của RQ2 (`runs/rq2/`, dự đoán ở conf 0,001 trên Kaggle T4), không chạy lại mô hình.
  - Recall ở ngưỡng t được tính bằng cách nhân conf với 0,25/t rồi đọc ở 0,25. Phép biến đổi này giữ thứ tự box nên so khớp không đổi, và dùng lại nguyên bootstrap cặp của `eval/metrics.py`.
  - Box dưới 0,05 được bỏ trước khi so khớp. So khớp tham lam theo conf giảm dần, nên việc này không đổi kết quả ở ngưỡng từ 0,05 trở lên. AP thì đổi, nên file này không báo AP.
- **Quy tắc chọn, cố định trước khi chạy.** Lưới 0,05–0,25, bước 0,01; tính trên nhóm "tất cả", IoU 0,5.
  - *Quy tắc precision* (chính): ngưỡng nhỏ nhất mà precision INT8 ≥ precision PyTorch ở 0,25. Tức là bắt nhiều nhất mà không tăng tỉ lệ báo nhầm.
  - *Quy tắc recall* (phụ): ngưỡng lớn nhất mà recall INT8 ≥ recall PyTorch ở 0,25.
- **Tập chọn ngưỡng.**
  1. SeaDronesSee val (`runs/rq2/sds_det`). Đây là tập val duy nhất có dự đoán INT8: RQ2 không chạy INT8 trên VisDrone val, và máy cá nhân không có TensorRT. SeaDronesSee hầu như không có người dưới 16 px.
  2. Vì vậy thêm phép **chọn chéo trên VisDrone test-dev**: chia 61 cụm theo mã video (`^(\d+)_`) thành hai nửa (xen kẽ theo mã video, không ngẫu nhiên), chọn trên nửa này, chấm trên nửa kia. Nửa chấm không dùng để chọn.
- **Kiểm chứng.** Trên VisDrone test-dev, so INT8 ở ngưỡng đã chọn (B) với PyTorch, FP16 và INT8 cùng ở 0,25 (A). Chỉ số: recall vận hành theo nhóm cỡ nhãn, precision chung. Bootstrap cặp 1.000 lần theo video, IoU 0,5 và 0,3.
- **Biến thể.** Toàn ảnh 1280 và cắt ô 640 ở độ phân giải gốc, là hai biến thể RQ2 đã chạy trên VisDrone. Biến thể thu nhỏ theo độ cao chỉ có trên SeaDronesSee.
- **Môi trường.** RTX 5060 (WSL), commit `fe0e231`, `dirty: false`. Kết quả ở `runs/int8_conf/`:
  - `thresholds.json`: ngưỡng chọn và điểm mốc PyTorch;
  - `fit_curve.csv`: recall, precision của INT8 theo ngưỡng trên tập chọn;
  - `int8_conf.csv`: mọi so sánh.

## Ngưỡng được chọn

`thresholds.json`.

| Biến thể | Chọn trên | Quy tắc precision | Quy tắc recall |
|---|---|---|---|
| Toàn ảnh | SeaDronesSee val | 0,15 | 0,21 |
| Toàn ảnh | VisDrone test-dev, nửa 1 (chấm trên nửa 0) | 0,15 | 0,11 |
| Toàn ảnh | VisDrone test-dev, nửa 0 (chấm trên nửa 1) | 0,15 | 0,12 |
| Cắt ô gốc | SeaDronesSee val | 0,25 (không ngưỡng nào đạt, giữ ngưỡng chung) | 0,09 |
| Cắt ô gốc | VisDrone test-dev, nửa 1 | 0,15 | 0,12 |
| Cắt ô gốc | VisDrone test-dev, nửa 0 | 0,15 | 0,12 |

**Toàn ảnh, SeaDronesSee val** (`fit_curve.csv`): PyTorch ở 0,25 có recall 0,466, precision 0,641. INT8 ở 0,15 có recall 0,506, precision 0,647, tức trên tập này INT8 ở 0,15 hơn PyTorch ở cả hai chỉ số. INT8 ở 0,25 có recall 0,443, precision 0,715.

**Cắt ô gốc trên SeaDronesSee** cho precision rất thấp (PyTorch 0,065): ảnh 4K cắt 32 ô sinh nhiều box sai. Precision của INT8 không đạt mức đó ở ngưỡng nào dưới 0,25, nên quy tắc precision giữ 0,25. Tập này không hợp để chọn ngưỡng cho cắt ô gốc.

## Kết quả chính: INT8 ở ngưỡng chọn trên SeaDronesSee val, chấm trên VisDrone test-dev, toàn ảnh

B − A, bootstrap cặp 95% theo video (`int8_conf.csv`). In đậm là có ý nghĩa thống kê. Recall là recall vận hành.

| Nhóm, chỉ số | PyTorch @0,25 | INT8 @0,25 | INT8 @0,15 | INT8 @0,15 − PyTorch @0,25 | INT8 @0,15 − INT8 @0,25 |
|---|---|---|---|---|---|
| tất cả, recall | 0,459 | 0,329 | 0,424 | **−0,035 (−0,039 đến −0,031)** | **+0,095 (+0,083 đến +0,117)** |
| tất cả, precision | 0,698 | 0,840 | 0,709 | +0,011 (−0,007 đến +0,017) | **−0,131 (−0,154 đến −0,094)** |
| < 8 px, recall | 0,217 | 0,108 | 0,185 | **−0,033 (−0,048 đến −0,030)** | **+0,077 (+0,065 đến +0,129)** |
| 8–16 px, recall | 0,572 | 0,407 | 0,529 | **−0,043 (−0,050 đến −0,031)** | **+0,123 (+0,111 đến +0,141)** |
| 16–32 px, recall | 0,783 | 0,664 | 0,758 | **−0,025 (−0,033 đến −0,017)** | **+0,094 (+0,077 đến +0,104)** |
| > 32 px, recall | 0,853 | 0,768 | 0,829 | **−0,024 (−0,044 đến −0,011)** | **+0,061 (+0,030 đến +0,076)** |

Ở IoU 0,3, nhóm dưới 8 px: PyTorch @0,25 có recall 0,316, INT8 @0,15 có 0,265. Hiệu **−0,051 (−0,056 đến −0,043)**. Để so: ở 0,25, INT8 − PyTorch là −0,172 (`rq2_t4.md`).

Theo quy tắc recall (0,21, chọn trên SeaDronesSee), INT8 vẫn kém PyTorch 0,081 recall dưới 8 px (−0,128 đến −0,072), và precision cao hơn 0,100. Ngưỡng chọn trên tập người to nên hạ quá ít.

## Chọn chéo trên hai nửa VisDrone test-dev

INT8 ở ngưỡng chọn trên nửa kia, trừ PyTorch @0,25, IoU 0,5 (`int8_conf.csv`, cột `fold`).

| Biến thể, nửa chấm | Ngưỡng | Recall tất cả | Recall < 8 px | Precision |
|---|---|---|---|---|
| Toàn ảnh, nửa 0 | 0,15 (precision) | **−0,037 (−0,043 đến −0,030)** | **−0,042 (−0,068 đến −0,030)** | +0,004 (−0,012 đến +0,017) |
| Toàn ảnh, nửa 1 | 0,15 (precision) | **−0,034 (−0,040 đến −0,026)** | **−0,031 (−0,043 đến −0,029)** | +0,013 (−0,013 đến +0,019) |
| Cắt ô, nửa 0 | 0,15 (precision) | **−0,026 (−0,033 đến −0,022)** | **−0,020 (−0,037 đến −0,011)** | +0,001 (−0,010 đến +0,010) |
| Cắt ô, nửa 1 | 0,15 (precision) | **−0,020 (−0,029 đến −0,017)** | **−0,019 (−0,033 đến −0,017)** | +0,009 (−0,001 đến +0,012) |
| Toàn ảnh, nửa 0 | 0,11 (recall) | **+0,011 (+0,005 đến +0,018)** | +0,018 (−0,007 đến +0,028) | **−0,077 (−0,100 đến −0,059)** |
| Toàn ảnh, nửa 1 | 0,12 (recall) | −0,005 (−0,009 đến +0,008) | −0,008 (−0,011 đến +0,005) | **−0,044 (−0,066 đến −0,029)** |
| Cắt ô, nửa 0 | 0,12 (recall) | +0,003 (−0,004 đến +0,011) | +0,013 (−0,005 đến +0,022) | **−0,038 (−0,051 đến −0,025)** |
| Cắt ô, nửa 1 | 0,12 (recall) | +0,002 (−0,005 đến +0,005) | +0,003 (−0,002 đến +0,008) | **−0,043 (−0,058 đến −0,028)** |

## Nhận xét

1. **Ngưỡng 0,15 cho INT8 ổn định.** Quy tắc precision chọn đúng 0,15 ở năm trong sáu lần chọn: SeaDronesSee val toàn ảnh, và cả bốn lần chọn trên nửa VisDrone. Lần còn lại là cắt ô gốc trên SeaDronesSee, nơi precision quá thấp để so.
2. **Ngưỡng riêng lấy lại phần lớn recall vận hành, không thêm báo nhầm.** Toàn ảnh, chọn trên SeaDronesSee val, chấm trên VisDrone test-dev:
   - hiệu recall dưới 8 px so với PyTorch còn −0,033, thay vì −0,109 ở cùng ngưỡng 0,25 (`rq2_t4.md`);
   - ở IoU 0,3 còn −0,051, thay vì −0,172;
   - precision không khác có ý nghĩa.
3. **Không ngưỡng nào cho INT8 bằng PyTorch ở cả recall lẫn precision.** Hạ tới 0,11–0,12 thì recall bằng PyTorch (không khác có ý nghĩa, trừ một nửa recall chung còn cao hơn 0,011), nhưng precision giảm 0,038–0,077. Phần còn mất là mất thật của lượng tử hoá: đường precision–recall của INT8 thấp hơn, khớp với AP50 −0,021 ở `rq2_t4.md`. Đổi ngưỡng chỉ dời điểm vận hành trên đường đó.
4. **Không đổi cấu hình đã chọn.** FP16 với thu nhỏ theo độ cao vẫn là cấu hình chọn: FP16 gần như không mất gì, và INT8 chỉ nhanh hơn FP16 ít trên T4 (toàn ảnh 44,58 so với 39,90 FPS theo p95; thu nhỏ 10 px 11,98 so với 11,58). Nếu thiết bị buộc phải dùng INT8, dùng ngưỡng 0,15 ở điểm vận hành chuẩn, thay cho 0,25.

## Giới hạn

- **Chưa có VisDrone val cho INT8.** Muốn chọn ngưỡng trên VisDrone val phải chạy lại engine INT8 trên Kaggle T4. Phép chọn chéo dùng hai nửa của test-dev nên chỉ là kiểm tra phụ: nửa chấm không dùng để chọn, nhưng hai nửa cùng nguồn.
- **SeaDronesSee val hầu như không có người dưới 16 px.** Ngưỡng chọn trên đó trùng với ngưỡng chọn trong VisDrone theo quy tắc precision, nhưng lệch theo quy tắc recall (0,21 so với 0,11–0,12).
- **Pipeline trên UAV không vận hành ở 0,25.** Pipeline dùng conf 0,1 kèm xác nhận nhiều khung (`configs/edge.yaml`). Ngưỡng INT8 tương ứng cho điểm đó, và ảnh hưởng tới xác nhận, chưa đo.
- **Phạm vi hẹp.** Một mô hình (E2c), một lần hiệu chỉnh INT8 (ô 640 cắt từ val của VisDrone và AFO). Chưa thử hiệu chỉnh với nhiều ảnh hơn hay có ảnh nước. Không dùng tập lũ.
- **Không có thời gian mới.** Đổi ngưỡng không đổi tốc độ suy luận, nên không có số thời gian mới.

## Tái lập

```bash
.venv/bin/python tools/int8_conf.py \
  --fit sds_det runs/rq2/sds_det data/processed/sds_det/images/val data/processed/sds_det/labels/val '^(v\d+)_' - \
  --test visdrone-testdev runs/rq2/visdrone-testdev data/processed/visdrone/images/test-dev \
         data/processed/visdrone/labels/test-dev '^(\d+)_' data/processed/visdrone/ignore/test-dev \
  --variants full1280 tiled --crossfit --output runs/int8_conf
```
