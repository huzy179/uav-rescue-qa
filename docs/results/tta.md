# Tăng cường lúc suy luận (TTA): tăng AP cả người nhỏ, nhưng chậm hơn nhiều

ROADMAP V6, góp ý của cô "sử dụng thêm các kỹ thuật để tăng khả năng detect".

**Bổ sung (V13):** gộp bốn lượt của `flipscale` bằng weighted NMS IoU 0,55 thay NMS 0,7 tăng AP50 trên VisDrone test-dev (+0,0159) và SeaDronesSee-MOT (+0,0221), có ý nghĩa (`box_merge.md`, mục Phần TTA). Số dưới đây là với NMS 0,7, giữ nguyên.

**Câu hỏi:** dự đoán thêm trên ảnh lật ngang và ảnh phóng to rồi gộp lại có tăng phát hiện người nhỏ cho mô hình chính không, và tốn bao nhiêu thời gian? Phần còn lại của V6 (mẫu âm từ khung lũ không người) cần huấn luyện lại và một tập lũ mới để kiểm chứng; chưa làm.

## Cách làm

- **Công cụ.** `tools/run_tta.py` là bản sao gọn của `scripts/run_baseline.py` có thêm `--tta` (mã đã khoá nên không sửa script cũ). `boxes.csv` và `per_image.csv` giữ định dạng cũ.
- **Biến thể, cố định trước khi chạy.** Mô hình chính E2c, toàn ảnh, cỡ vào chính 1280:
  - `none`: một lần dự đoán, là mốc;
  - `flip`: thêm ảnh lật ngang;
  - `scale`: thêm cỡ vào 1600 (phóng to 1,25 lần);
  - `flipscale`: bốn tổ hợp;
  - `ultra`: TTA có sẵn của Ultralytics, gồm lật và **thu nhỏ** 0,83, 0,67.

  Box các lần dự đoán gộp bằng NMS không phân lớp, IoU 0,7 (mặc định của Ultralytics). Conf 0,001, `max_det` 1000.
- **Tập val:** VisDrone val và SeaDronesSee val, toàn ảnh (`configs/experiments/E2ctta-<biến thể>_visdrone.yaml`, `_sds.yaml`).
- **Quy tắc chọn, cố định trước** (như `enhance.md`): biến thể có AP50 dưới 8 px trên VisDrone val tăng nhiều nhất so với `none`, với điều kiện AP50 chung không giảm có ý nghĩa ở cả hai tập val.
- **Tập lũ.** Chạy đúng một lần với biến thể được chọn (`E2ctta-flipscale_flood.yaml`), so với `runs/flood/E2c`. Trước khi chạy đã kiểm `MANIFEST.sha256`.
- **Chấm.** Bootstrap cặp 1.000 lần theo video (`eval/compare_runs.py`), IoU 0,5 và 0,3.
- **So ở cùng precision** (`tools/matched_precision.py`). TTA sinh thêm box, nên ở cùng ngưỡng 0,25 precision giảm. Chọn trên VisDrone val ngưỡng nhỏ nhất (lưới 0,10–0,60) mà precision của `flipscale` không thấp hơn `none` ở 0,25, rồi so recall trên tập lũ và SeaDronesSee ở ngưỡng đó.
- **Thời gian.** `infer_ms` gồm mọi lần dự đoán và bước gộp của một ảnh; tóm tắt bằng `eval/per_image_timing.py`. RTX 5060 (WSL), cùng phiên, chỉ so tương đối.
- **Môi trường.** Các lần chạy val ở commit `f1bec7b` tới `3a301e4`; `tools/run_tta.py` không đổi kể từ `f3f3cde`. Riêng `E2ctta-flipscale` trên VisDrone ghi `dirty: true`, vì lúc đó tài liệu V5 đang sửa chưa commit; mã chạy không đổi. Tập lũ ở commit sau cấu hình `E2ctta-flipscale_flood.yaml`, `dirty: false`.

**Kiểm tra mốc.** `none` trùng hoàn toàn với lần chạy gốc `runs/visdrone/E2c`: hiệu 0,000 ở mọi nhóm (`compare_E2c_E2ctta-none_iou0.5`).

## Kết quả 1: tập val

B − A, B là biến thể, A là `none`; IoU 0,5 (`runs/visdrone/compare_E2ctta-none_E2ctta-<biến thể>_iou0.5`, `runs/sds_det/compare_E2ctta-none_E2ctta-<biến thể>_iou0.5`). In đậm là có ý nghĩa thống kê.

| Biến thể | VisDrone AP50 tất cả | VisDrone AP50 < 8 px | VisDrone AP50 > 32 px | SeaDronesSee AP50 tất cả |
|---|---|---|---|---|
| flip | **+0,007 (+0,004 đến +0,010)** | **+0,009 (+0,001 đến +0,016)** | −0,001 (−0,010 đến +0,009) | +0,006 (−0,004 đến +0,019) |
| scale | **+0,020 (+0,016 đến +0,025)** | **+0,039 (+0,028 đến +0,048)** | −0,011 (−0,018 đến +0,001) | **+0,021 (+0,004 đến +0,041)** |
| flipscale | **+0,021 (+0,016 đến +0,026)** | **+0,040 (+0,030 đến +0,050)** | −0,010 (−0,019 đến +0,003) | **+0,018 (+0,005 đến +0,035)** |
| ultra | **−0,021 (−0,025 đến −0,017)** | **−0,040 (−0,047 đến −0,031)** | +0,001 (−0,009 đến +0,012) | +0,006 (−0,048 đến +0,046) |

Recall dưới 8 px trên VisDrone ở conf 0,25: `flipscale` +0,132 (+0,110 đến +0,152), `scale` +0,082 (+0,068 đến +0,095). Ở IoU 0,3, nhóm dưới 8 px: `flipscale` AP50 **+0,010 (+0,000 đến +0,019)**, `scale` **+0,016 (+0,008 đến +0,023)**.

Precision chung ở conf 0,25 trên VisDrone val (`runs/visdrone/eval_E2ctta-<biến thể>_iou0.5/eval_by_size.csv`): `none` 0,796, `scale` 0,741, `flipscale` 0,673.

Theo quy tắc chọn: **flipscale**, AP50 dưới 8 px tăng nhiều nhất, AP50 chung tăng ở cả hai tập. `scale` gần như ngang.

## Kết quả 2: tập lũ, chạy một lần

`flipscale` so với mô hình chính không TTA (`runs/flood/compare_E2c_E2ctta-flipscale_iou*`).

| Nhóm, chỉ số | Không TTA | flipscale | Hiệu (KTC 95%) |
|---|---|---|---|
| tất cả, AP50 | 0,148 | 0,177 | **+0,028 (+0,002 đến +0,052)** |
| tất cả, recall @0,25 | 0,244 | 0,330 | **+0,086 (+0,050 đến +0,129)** |
| < 8 px, AP50 | 0,083 | 0,098 | +0,015 (−0,068 đến +0,047) |
| 8–16 px, AP50 | 0,082 | 0,107 | +0,024 (−0,003 đến +0,070) |
| 16–32 px, AP50 | 0,233 | 0,271 | +0,038 (−0,005 đến +0,072) |
| > 32 px, AP50 | 0,434 | 0,417 | −0,017 (−0,083 đến +0,097) |

Precision chung ở 0,25: 0,287 → 0,257 (`eval_by_size.csv`). Ở IoU 0,3: AP50 chung +0,016 (−0,014 đến +0,041); recall 8–16 px **+0,093 (+0,062 đến +0,184)**.

Để so: ghép hai mô hình theo cỡ người cho AP50 0,1681 trên tập lũ, mô hình gốc 0,2688 (`size_ensemble.md`).

## Kết quả 3: ở cùng precision

Ngưỡng cho `flipscale` chọn trên VisDrone val: 0,36 (`runs/tta/matched_precision/threshold.json`). `flipscale` @0,36 − không TTA @0,25 (`matched_precision.csv`).

| Tập | Recall tất cả | Precision |
|---|---|---|
| Tập lũ, IoU 0,5 | +0,026 (−0,013 đến +0,050) | +0,033 (−0,002 đến +0,075) |
| SeaDronesSee val, IoU 0,5 | **+0,032 (+0,009 đến +0,040)** | +0,017 (−0,036 đến +0,047) |

## Kết quả 4: thời gian

`runs/tta/timing_visdrone.csv`, VisDrone val, 548 ảnh, RTX 5060, PyTorch; chỉ so tương đối.

| Biến thể | Số lần dự đoán | Trung vị (ms/ảnh) | p95 (ms/ảnh) |
|---|---|---|---|
| none | 1 | 15,86 | 21,89 |
| flip | 2 | 36,49 | 48,73 |
| scale | 2 | 41,15 | 51,18 |
| flipscale | 4 | 89,47 | 106,63 |
| ultra | 3 (trong một lần gọi) | 35,91 | 51,23 |

## Nhận xét

1. **Phóng to là phần có ích chính.** `scale` (thêm cỡ vào 1600) tăng AP50 dưới 8 px trên VisDrone val 0,039. Thêm lật ngang (`flipscale`) chỉ nhích thêm AP nhưng tăng recall ở 0,25 nhiều hơn. Lật một mình giúp ít (+0,009).
2. **TTA có sẵn của Ultralytics làm hại người nhỏ** (AP50 dưới 8 px −0,040), vì nó **thu nhỏ** ảnh. Đúng với điều luận văn đã đo: người nhỏ cần thêm pixel, không phải bớt (`size_threshold.md`).
3. **Trên tập lũ, TTA tăng AP50 có ý nghĩa** (0,148 → 0,177), hơn cả ghép hai mô hình (0,168), nhưng vẫn dưới mô hình gốc (0,269). Phần lớn đến từ người 8–32 px; người dưới 8 px có tăng nhưng không có ý nghĩa.
4. **Một phần recall tăng ở ngưỡng 0,25 là do thêm box.** Precision giảm (VisDrone val 0,796 → 0,673). Ở cùng precision, recall trên tập lũ chỉ tăng 0,026 và không có ý nghĩa; trên SeaDronesSee tăng 0,032 có ý nghĩa.
5. **Giá rất cao cho thiết bị biên.** `flipscale` mất trung vị 89,47 ms mỗi ảnh so với 15,86 ms không TTA, `scale` mất 41,15 ms. Pipeline trên UAV chưa cấu hình nào đạt 8 khung/giây (`rq2_t4.md`), nên **không bật trên UAV**. TTA hợp hơn ở trạm mặt đất, để xem lại khung đã có cảnh báo hay khung nghi ngờ, nơi không bị giới hạn thời gian như trên UAV.
6. **Quyết định:** đã làm, tuỳ chọn (công cụ `tools/run_tta.py`); không đổi cấu hình UAV. Đưa vào trạm mặt đất là đề xuất, chưa cài.

## Giới hạn

- **Chỉ toàn ảnh.** Một mô hình, chỉ toàn ảnh 1280; chưa thử TTA trong chế độ cắt ô, thu nhỏ theo độ cao (cấu hình cuối trên UAV), vì cần sửa bộ cắt ô đã khoá.
- **Một cách gộp.** Gộp bằng NMS; chưa thử gộp có trọng số (WBF), thường hợp với TTA hơn.
- **Tập lũ chỉ chạy `flipscale`.** `scale` rẻ hơn một nửa mà gần ngang trên val, nhưng không chạy trên tập lũ vì không được chọn theo quy tắc.
- **Thời gian chỉ tương đối.** Đo trên RTX 5060 với PyTorch, chỉ để so; chưa đo trên TensorRT.
- **Mẫu âm chưa làm.** Mẫu âm từ khung lũ không người (phần còn lại của V6) chưa làm: cần huấn luyện lại và một tập lũ mới để kiểm chứng, không được chọn trên tập đã khoá.

## Tái lập

```bash
for v in none flip scale flipscale ultra; do for s in visdrone sds; do
  .venv/bin/python tools/run_tta.py --config configs/experiments/E2ctta-${v}_$s.yaml --device 0
done; done
I=data/processed/visdrone
.venv/bin/python eval/compare_runs.py --a runs/visdrone/E2ctta-none --b runs/visdrone/E2ctta-flipscale \
  --images $I/images/val --labels $I/labels/val --ignore $I/ignore/val --iou 0.5 --cluster-pattern '^(\d+)_' \
  --output runs/visdrone/compare_E2ctta-none_E2ctta-flipscale_iou0.5
.venv/bin/python tools/run_tta.py --config configs/experiments/E2ctta-flipscale_flood.yaml --device 0   # một lần
.venv/bin/python eval/per_image_timing.py --runs runs/visdrone/E2ctta-{none,flip,scale,flipscale,ultra} \
  --output runs/tta/timing_visdrone.csv
.venv/bin/python tools/matched_precision.py --fit runs/visdrone/E2ctta-none runs/visdrone/E2ctta-flipscale \
  $I/images/val $I/labels/val '^(\d+)_' $I/ignore/val \
  --test flood runs/flood/E2c runs/flood/E2ctta-flipscale data/processed/flood/images/test \
  data/processed/flood/labels/test '^(?:sanangelo-police|texas-xBvDRr6vy-k)?(.*?)_\d+$' data/processed/flood/ignore/test \
  --test sds runs/sds_det/E2ctta-none runs/sds_det/E2ctta-flipscale data/processed/sds_det/images/val \
  data/processed/sds_det/labels/val '^(v\d+)_' - --output runs/tta/matched_precision
```
