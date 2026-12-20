# Ghép hai mô hình theo cỡ người (việc V4)

Ý: mô hình chính (E2c, tinh chỉnh VisDrone + AFO) mạnh với người nhỏ nhưng yếu với người to; mô hình gốc (E1, YOLO26s COCO) ngược lại (`size_threshold.md`). Ghép hai mô hình: lấy box của mô hình chính cho người nhỏ, của mô hình gốc cho người to.

**Kết luận:** trên tập lũ, bản ghép **tốt hơn mô hình chính có ý nghĩa** (AP50 0,1482 → 0,1681; người > 32 px AP50 +0,1048), giữ nguyên phần người nhỏ; nhưng **vẫn thấp hơn mô hình gốc về AP50** (0,2688). Trên VisDrone test-dev, nơi mô hình chính không yếu với người to, bản ghép kém mô hình chính một chút ở người > 32 px. Không cần huấn luyện lại; chi phí là chạy hai mô hình.

## Cách làm

- `tools/size_ensemble.py`, chỉ đọc dự đoán đã lưu ở chế độ toàn ảnh 1280 của hai mô hình. Kết quả ở `runs/size_ensemble/`.
- **Ghép:** ngưỡng T tính bằng px vào mạng của box dự đoán (cạnh ngắn × 1280 / cạnh dài khung). Giữ box mô hình chính dưới T và box mô hình gốc từ T trở lên; bỏ box trùng **giữa hai mô hình** (IoU > 0,5, giữ box conf cao hơn). Không lọc lại trong từng mô hình: T = 0 cho đúng mô hình gốc, T rất lớn cho đúng mô hình chính (có test; trên SeaDronesSee hai đầu cho AP50 0,5353 và 0,4678, trùng `sds_det.md`).
- **Chọn T trên SeaDronesSee val** theo thủ tục cố định: lưới các cận nhóm {0, 8, 11, 16, 23, 32, 45, 64, 91, 128, ∞}, chọn T có AP50 nhóm tất cả cao nhất (`runs/size_ensemble/sds/selection.csv`). Chọn được **T = 45 px vào mạng**, trùng mốc giao nhau của hai mô hình trong `size_threshold.md`.
- **Kiểm chứng** trên hai tập không dùng để chọn: VisDrone test-dev và tập lũ đã khoá (chạy **một lần** với T = 45). So cặp bằng `eval/compare_runs.py` (bootstrap 1.000 lần theo video) ở IoU 0,5 và 0,3, như mọi bảng.

## Chọn T trên SeaDronesSee val

AP50 theo T (`selection.csv`; nhóm cỡ theo cạnh ngắn nhãn trên khung gốc):

| T (px vào mạng) | 0 (gốc) | 8 | 11 | 16 | 23 | 32 | **45** | 64 | 91 | 128 | ∞ (chính) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AP50 tất cả | 0,5353 | 0,5286 | 0,4741 | 0,5000 | 0,5271 | 0,5102 | **0,5551** | 0,5269 | 0,5082 | 0,5008 | 0,4678 |

Đường không đơn điệu và chênh lệch nhỏ; SeaDronesSee chỉ có 11 video. So cặp ở T = 45 (trong mẫu, vì T chọn trên chính tập này): hơn mô hình gốc +0,0198 (−0,0481 đến +0,205) và hơn mô hình chính +0,0873 (−0,0082 đến +0,4772), đều không có ý nghĩa (`compare_sds_*_T45_iou0.5`).

## Tập lũ (chạy một lần, T = 45)

Bản ghép, IoU 0,5 (`runs/size_ensemble/flood/eval_iou0.5/eval_by_size.csv`):

| Nhóm | Số người | AP50 | Recall | Precision |
|---|---|---|---|---|
| Tất cả | 509 | 0,1681 | 0,2593 | 0,2986 |
| < 8 px | 88 | 0,0828 | 0,1818 | 0,1975 |
| 8–16 px | 205 | 0,0823 | 0,2049 | 0,1944 |
| 16–32 px | 136 | 0,2327 | 0,3162 | 0,4135 |
| > 32 px | 80 | 0,5391 | 0,3875 | 0,7561 |

So cặp (B − A, khoảng tin cậy 95%; `runs/size_ensemble/compare_flood_*`):

| So với | IoU | Nhóm | Chỉ số | A | Bản ghép | Hiệu (KTC) | Ý nghĩa |
|---|---|---|---|---|---|---|---|
| Mô hình chính | 0,5 | tất cả | AP50 | 0,1482 | 0,1681 | +0,0199 (0,0038 đến 0,0756) | có |
| Mô hình chính | 0,5 | > 32 | AP50 | 0,4343 | 0,5391 | +0,1048 (0,0108 đến 0,281) | có |
| Mô hình chính | 0,5 | > 32 | recall | 0,2875 | 0,3875 | +0,1 (0,0098 đến 0,2237) | có |
| Mô hình chính | 0,3 | tất cả | AP | 0,2462 | 0,2699 | +0,0237 (0,0041 đến 0,0898) | có |
| Mô hình gốc | 0,5 | tất cả | AP50 | 0,2688 | 0,1681 | −0,1007 (−0,1437 đến −0,0087) | có |
| Mô hình gốc | 0,5 | < 8 | recall | 0,0568 | 0,1818 | +0,125 (0,0426 đến 0,5909) | có |
| Mô hình gốc | 0,5 | 8–16 | recall | 0,0976 | 0,2049 | +0,1073 (0,0139 đến 0,2134) | có |
| Mô hình gốc | 0,5 | > 32 | recall | 0,5875 | 0,3875 | −0,2 (−0,2991 đến −0,0217) | có |

Nhóm < 32 px của bản ghép trùng hẳn mô hình chính (hiệu 0,0, p 1,0): người lũ nhỏ hơn 45 px vào mạng gần như đều lấy từ mô hình chính.

## VisDrone test-dev (T = 45)

So cặp ở IoU 0,5 (`compare_vd_*_T45_iou0.5`): với mô hình chính, tất cả −0,0013 (−0,0031 đến −0,0005), người > 32 px −0,0218 (−0,0402 đến −0,0127), đều có ý nghĩa; nhóm < 16 px không đổi. Với mô hình gốc, bản ghép hơn rõ ở mọi nhóm (tất cả 0,2686 → 0,5058).

## Nhận xét

1. **Ghép theo cỡ sửa được một phần điểm yếu người to của mô hình chính trên ảnh lũ**, có ý nghĩa thống kê, mà không mất gì ở người nhỏ. Đây là cải tiến đầu tiên làm AP50 của mô hình chính trên tập lũ tăng có ý nghĩa.
2. **Chưa bằng mô hình gốc về AP50.** Hai lý do đọc được từ bảng: (a) người lũ > 32 px trên khung gốc phần lớn vẫn dưới 45 px vào mạng (khung 1080p nhân 0,667) nên vẫn lấy từ mô hình chính: recall > 32 px của bản ghép 0,3875 so với 0,5875 của mô hình gốc; (b) báo nhầm của mô hình chính ở người nhỏ giữ nguyên (precision tất cả 0,2986 so với 0,6145 của mô hình gốc, `flood.md`), một phần là người thật bị thiếu nhãn (`flood_text_overlay.md`).
3. **Ngưỡng chọn trên biển không tối ưu cho phố đô thị**: trên VisDrone mô hình chính đã học người to của chính tập này, nên thay bằng mô hình gốc ở người to làm kém đi chút ít. Ghép có lợi khi mô hình chính gặp người to **ngoài miền đã học** (biển, lũ).
4. **Chi phí:** chạy hai mô hình, gấp đôi suy luận nếu chạy song song trên mọi khung (chưa đo). Bản rẻ hơn: chọn một mô hình cho cả khung theo cỡ người dự kiến từ độ cao bay. Cách này không dùng được trên tập lũ vì không có độ cao.

## Giới hạn

- T chọn trên một tập (biển, 11 video), đường AP50 theo T không đơn điệu.
- Hai mô hình có thang conf khác nhau; ghép không hiệu chỉnh conf, nên AP (xếp theo conf) có thể chưa tối ưu.
- Một seed mỗi mô hình. Tập lũ đã dùng cho nhiều phân tích trước; chỉ T là chọn trước, cách ghép đặt trước khi chạy tập lũ.

## Tái lập

Chạy trên CPU (WSL), commit trong `runs/size_ensemble/*/run_config.json`. Dự đoán đầu vào: `runs/sds_det/{E1,E2c}`, `runs/visdrone-testdev/{E1,E2c}`, `runs/flood/{E1,E2c}`.

```bash
# Chọn T trên SeaDronesSee val
.venv/bin/python tools/size_ensemble.py --small runs/sds_det/E2c --large runs/sds_det/E1 \
    --images data/processed/sds_det/images/val --labels data/processed/sds_det/labels/val \
    --cluster-pattern '^(v\d+)_' --thresholds 0 8 11 16 23 32 45 64 91 128 100000 --select --output runs/size_ensemble/sds
# Áp T = 45 (VisDrone test-dev; tập lũ thay đường dẫn, vùng bỏ qua và CLUSTER của scripts/eval_flood.sh)
V=data/processed/visdrone; O=runs/size_ensemble/visdrone-testdev
.venv/bin/python tools/size_ensemble.py --small runs/visdrone-testdev/E2c --large runs/visdrone-testdev/E1 \
    --images $V/images/test-dev --thresholds 45 --output $O
for iou in 0.5 0.3; do
  .venv/bin/python eval/eval_by_size.py --runs $O --images $V/images/test-dev --labels $V/labels/test-dev \
      --ignore $V/ignore/test-dev --iou $iou --cluster-pattern '^(\d+)_' --output $O/eval_iou$iou
  for base in E2c E1; do
    .venv/bin/python eval/compare_runs.py --a runs/visdrone-testdev/$base --b $O --images $V/images/test-dev \
        --labels $V/labels/test-dev --ignore $V/ignore/test-dev --iou $iou --cluster-pattern '^(\d+)_' \
        --output runs/size_ensemble/compare_vd_${base}_T45_iou$iou
  done
done
```
