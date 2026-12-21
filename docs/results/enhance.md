# Tăng sáng, tăng tương phản cả khung trước khi phát hiện: kết quả âm

ROADMAP V3, góp ý của cô "tăng sáng các vùng không detect được". Khi bay thật không biết trước vùng nào bị bỏ sót, nên ở đây xử lý **cả khung**, cùng một cách cho mọi ảnh. Cách hiểu thứ hai, chỉ tăng sáng vùng bỏ sót, cần nhãn nên không dùng được khi bay (#23).

Hai câu hỏi:

1. Tăng sáng hay tăng tương phản có giúp mô hình chính bắt thêm người nhỏ không?
2. Người ở vùng tối có thật sự bị bỏ sót nhiều hơn không?

## Cách làm

- **Công cụ.** Mã đã khoá nên không thêm bước vào pipeline. `tools/enhance_images.py` ghi một bản sao thư mục ảnh (cùng tên file), rồi chạy lại nguyên `scripts/run_baseline.py` và `scripts/run_tiled.py` trên bản sao đó. Nhãn, vùng bỏ qua, độ cao giữ nguyên. `tools/enhance_variants.sh` tạo các biến thể.
- **Biến thể, cố định trước khi chạy:**
  - CLAHE [Zuiderveld 1994] trên kênh L của Lab (giữ màu), lưới 8 × 8, ngưỡng cắt 1, 2, 3;
  - gamma 0,8 và 0,6 (làm sáng vùng tối nhiều hơn vùng sáng).
- **Mốc.** Ghi lại JPEG cũng đổi ảnh chút ít, nên mốc là `none`: chỉ đọc rồi ghi lại JPEG ở cùng chất lượng 95.
- **Mô hình.** Mô hình chính E2c (`runs/train/E2c_s0/weights/best.pt`), conf 0,001, `max_det` 1000.
- **Tập val** để chọn biến thể:
  - VisDrone val, toàn ảnh 1280 (`configs/experiments/E2cen-<biến thể>_visdrone.yaml`);
  - SeaDronesSee val, cấu hình cuối: cắt ô 640, thu nhỏ về 10 px theo độ cao (`E2cen-<biến thể>_sds_tiled_px10.yaml`).
- **Quy tắc chọn, cố định trước.** Chọn biến thể có AP50 dưới 8 px trên VisDrone val cao nhất so với mốc, với điều kiện AP50 chung không giảm có ý nghĩa ở cả hai tập val.
- **Tập lũ.** Chạy đúng một lần, với biến thể được chọn và với mốc (`E2cen-gamma08_flood.yaml`, `E2cen-none_flood.yaml`). Trước khi chạy đã kiểm `MANIFEST.sha256`.
- **Chấm.** Bootstrap cặp 1.000 lần theo video (`eval/compare_runs.py`), IoU 0,5 và 0,3. Theo thẻ ảnh của tập lũ: `eval/recall_by_tag.py`.
- **Recall theo độ sáng** (`tools/recall_by_brightness.py`). Độ sáng của một người là trung bình kênh L trong box nhãn, đo trên **ảnh gốc**, để mọi lần chạy chia nhóm giống nhau. Ba nhóm cố định trước: tối < 64, vừa 64–128, sáng ≥ 128. Recall vận hành ở conf 0,25, IoU 0,5, hiệu so với mốc bằng bootstrap cặp theo video.
- **Môi trường.** RTX 5060 (WSL).
  - VisDrone và SeaDronesSee chạy ở commit `4368969`;
  - tập lũ ở `1084651`;
  - phân tích độ sáng ở `53bcaca`.

  Tất cả `dirty: false`.

## Kết quả 1: mốc ghi lại JPEG gần như không đổi gì

Mốc `none` so với lần chạy gốc (`compare_E2c_E2cen-none_*`). In đậm là có ý nghĩa thống kê.

- **VisDrone val:** AP50 chung **−0,002 (−0,004 đến −0,001)**; recall dưới 8 px −0,002 (−0,006 đến +0,002).
- **SeaDronesSee val:** AP50 +0,002 (−0,002 đến +0,004).
- **Tập lũ:** AP50 +0,004 (−0,006 đến +0,009).

Mọi so sánh dưới đây lấy `none` làm mốc.

## Kết quả 2: tập val

B − A, B là biến thể, A là mốc `none`; IoU 0,5; recall vận hành ở conf 0,25 (`runs/visdrone/compare_E2cen-none_E2cen-<biến thể>_iou0.5`, `runs/sds_det/compare_E2cen-none_E2cen-<biến thể>_tiled_px10_iou0.5`).

| Biến thể | VisDrone AP50 tất cả | VisDrone AP50 < 8 px | VisDrone recall < 8 px | SeaDronesSee AP50 tất cả | SeaDronesSee recall tất cả |
|---|---|---|---|---|---|
| CLAHE 1 | **−0,007 (−0,011 đến −0,003)** | **−0,008 (−0,015 đến −0,001)** | **−0,028 (−0,042 đến −0,019)** | −0,034 (−0,078 đến +0,025) | +0,006 (−0,067 đến +0,055) |
| CLAHE 2 | **−0,023 (−0,030 đến −0,017)** | **−0,033 (−0,044 đến −0,022)** | **−0,061 (−0,079 đến −0,048)** | **−0,100 (−0,152 đến −0,020)** | −0,056 (−0,233 đến +0,055) |
| CLAHE 3 | **−0,037 (−0,045 đến −0,029)** | **−0,055 (−0,069 đến −0,043)** | **−0,085 (−0,109 đến −0,069)** | **−0,123 (−0,160 đến −0,019)** | −0,092 (−0,337 đến +0,059) |
| Gamma 0,8 | −0,002 (−0,004 đến +0,001) | −0,004 (−0,010 đến +0,002) | **+0,009 (+0,002 đến +0,016)** | +0,019 (−0,026 đến +0,045) | −0,007 (−0,030 đến +0,003) |
| Gamma 0,6 | **−0,009 (−0,014 đến −0,004)** | **−0,016 (−0,023 đến −0,008)** | +0,006 (−0,005 đến +0,018) | +0,007 (−0,050 đến +0,041) | **−0,026 (−0,057 đến −0,012)** |

Ở IoU 0,3, nhóm dưới 8 px trên VisDrone:
- gamma 0,8: AP50 **−0,007 (−0,012 đến −0,003)**, recall **+0,009 (+0,001 đến +0,017)**;
- CLAHE 2: AP50 **−0,011 (−0,023 đến −0,001)**, recall **−0,055 (−0,072 đến −0,041)**.

Theo quy tắc chọn, chỉ **gamma 0,8** đạt điều kiện: AP50 chung không giảm có ý nghĩa ở cả hai tập. Nhưng AP50 dưới 8 px của nó vẫn âm, tức không biến thể nào tăng AP người nhỏ. SeaDronesSee hầu như không có người dưới 16 px, nên chỉ báo nhóm tất cả.

## Kết quả 3: tập lũ, chạy một lần

Gamma 0,8 so với mốc `none`, E2c toàn ảnh 1280 (`runs/flood/compare_E2cen-none_E2cen-gamma08_iou*`).

| Nhóm, chỉ số | Mốc | Gamma 0,8 | Hiệu (KTC 95%) |
|---|---|---|---|
| tất cả, AP50 | 0,152 | 0,159 | +0,007 (−0,017 đến +0,016) |
| tất cả, recall | 0,253 | 0,252 | −0,002 (−0,040 đến +0,012) |
| < 8 px, AP50 | 0,090 | 0,088 | −0,002 (−0,068 đến +0,004) |
| 8–16 px, recall | 0,220 | 0,200 | −0,020 (−0,032 đến +0,000) |
| > 32 px, AP50 | 0,419 | 0,437 | +0,018 (−0,008 đến +0,052) |

Ở IoU 0,3, nhóm dưới 8 px: AP50 **−0,034 (−0,080 đến −0,003)**, recall +0,023 (+0,000 đến +0,034).

Theo thẻ ảnh (`runs/flood/eval_tags_enhance/recall_by_tag.csv`), recall của mốc → gamma 0,8: loá 0,342 → 0,315, mờ 0,318 → 0,300, rác trôi 0,343 → 0,319. Không nhóm nào tăng.

## Kết quả 4: người ở vùng tối có bị bỏ sót nhiều hơn không

Recall vận hành theo độ sáng vùng người (`runs/visdrone/brightness_enhance/recall_by_brightness.csv`, `runs/flood/brightness_enhance/recall_by_brightness.csv`).

| Tập | Nhóm độ sáng (L) | Số người | Recall mốc | Gamma 0,8 − mốc | Gamma 0,6 − mốc | CLAHE 2 − mốc |
|---|---|---|---|---|---|---|
| VisDrone val | tối < 64 | 1.552 | 0,573 | −0,005 (−0,019 đến +0,011) | **−0,033 (−0,059 đến −0,006)** | **−0,053 (−0,088 đến −0,018)** |
| | vừa 64–128 | 8.346 | 0,693 | −0,000 (−0,005 đến +0,004) | **−0,007 (−0,014 đến −0,001)** | **−0,047 (−0,058 đến −0,038)** |
| | sáng ≥ 128 | 4.071 | 0,638 | −0,004 (−0,009 đến +0,000) | **−0,016 (−0,027 đến −0,008)** | **−0,033 (−0,046 đến −0,024)** |
| Tập lũ | tối < 64 | 152 | 0,237 | +0,020 (−0,044 đến +0,033) | | |
| | vừa 64–128 | 239 | 0,213 | +0,004 (−0,007 đến +0,021) | | |
| | sáng ≥ 128 | 118 | 0,356 | −0,042 (−0,083 đến +0,000) | | |

## Nhận xét

1. **Tăng tương phản cục bộ (CLAHE) làm hại, càng mạnh càng hại.** Trên VisDrone val, recall dưới 8 px giảm 0,028, 0,061, 0,085 với ngưỡng cắt 1, 2, 3. Giải thích hợp lý (chưa kiểm tra riêng): mô hình học trên ảnh chưa xử lý, còn CLAHE khuếch đại nhiễu và vân nước, làm người vài pixel lẫn vào nền.
2. **Làm sáng nhẹ (gamma 0,8) gần như không đổi gì.** Nó qua quy tắc chọn trên val nhưng không tăng AP người nhỏ. Trên tập lũ, không chỉ số nào khác có ý nghĩa ở IoU 0,5, còn ở IoU 0,3 AP dưới 8 px giảm 0,034.
3. **Người ở vùng tối khó hơn thật trên VisDrone, nhưng tăng sáng không cứu được.** Nhóm tối có recall 0,573, so với 0,693 ở nhóm vừa. Mọi cách tăng sáng đều không tăng recall nhóm tối; gamma 0,6 và CLAHE 2 còn làm giảm. Phần thông tin bị mất ở vùng tối không lấy lại được bằng biến đổi độ sáng điểm ảnh.
4. **Trên tập lũ, độ tối không phải nguyên nhân chính của bỏ sót.** Người ở vùng tối có recall 0,237, không thấp hơn nhóm vừa (0,213). Bỏ sót ở tập lũ đến từ cỡ người nhỏ, lệch miền ảnh và nhãn thiếu (`flood.md`, `size_threshold.md`), không phải từ ánh sáng.
5. **Quyết định:** không thêm tăng sáng vào pipeline. Ghi vào chương 2 (bảng 2.2) và chương 7 là đã thử, kết quả âm. Nếu muốn mô hình chịu được ảnh tối, hướng hợp lý hơn là tăng cường dữ liệu độ sáng khi huấn luyện, hoặc mô-đun tăng sáng học cùng detector (IA-YOLO, Liu và cộng sự 2022). Cả hai cần huấn luyện lại; chưa làm.

## Giới hạn

- **Một mô hình, sáu biến thể.** Chưa thử tăng sáng chỉ trong ô ảnh, chưa thử thích nghi theo độ sáng từng khung (chỉ xử lý khung tối).
- **Ít người tối trên tập lũ.** Tập lũ có 152 người ở nhóm tối, khoảng tin cậy rộng.
- **Cách đo độ sáng thô.** Độ sáng đo bằng trung bình L trong box nhãn: người nhỏ thì box chứa nhiều nền, nên chỉ số phản ánh vùng quanh người hơn là bản thân người.
- **Chưa đo thời gian.** Không đo thời gian xử lý thêm, vì không đưa vào pipeline.

## Tái lập

```bash
tools/enhance_variants.sh data/processed/visdrone/images/val visdrone_val
tools/enhance_variants.sh data/processed/sds_det/images/val sds_val
for v in none clahe1 clahe2 clahe3 gamma08 gamma06; do
  .venv/bin/python scripts/run_baseline.py --config configs/experiments/E2cen-${v}_visdrone.yaml --device 0
  .venv/bin/python scripts/run_tiled.py --config configs/experiments/E2cen-${v}_sds_tiled_px10.yaml --device 0
done
I=data/processed/visdrone
.venv/bin/python eval/compare_runs.py --a runs/visdrone/E2cen-none --b runs/visdrone/E2cen-gamma08 \
  --images $I/images/val --labels $I/labels/val --ignore $I/ignore/val --iou 0.5 --cluster-pattern '^(\d+)_' \
  --output runs/visdrone/compare_E2cen-none_E2cen-gamma08_iou0.5
# Tập lũ, một lần (ảnh: tools/enhance_images.py --method none / --method gamma --gamma 0.8 vào data/processed/enhance/<v>/flood_test)
.venv/bin/python scripts/run_baseline.py --config configs/experiments/E2cen-gamma08_flood.yaml --device 0
.venv/bin/python tools/recall_by_brightness.py --runs runs/visdrone/E2cen-none runs/visdrone/E2cen-gamma08 \
  runs/visdrone/E2cen-gamma06 runs/visdrone/E2cen-clahe2 --images $I/images/val --labels $I/labels/val \
  --cluster-pattern '^(\d+)_' --output runs/visdrone/brightness_enhance
```
