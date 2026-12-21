# Gộp phát hiện qua nhiều khung liền nhau: kết quả âm

ROADMAP V5, góp ý của cô "thử giảm tốc video". Cách hiểu dùng ở đây: xử lý dày khung hơn rồi gộp kết quả các khung liền nhau. Cách hiểu còn lại, phát chậm khi demo, không phải thí nghiệm (#22).

**Câu hỏi:** chạy detector ở 10 khung/giây rồi gộp phát hiện của vài khung trước vào khung hiện tại có cứu được người bị sót ở từng khung không?

## Cách làm

- **Dữ liệu.** SeaDronesSee-MOT, bản lấy mẫu (`sds_mot_confirm.md`): 23 đoạn có nhãn từng khung và `track_id`. `tools/sds_mot_subsample.py` lấy một khung mỗi 3 khung (10 khung/giây) và lấy độ cao từ telemetry cùng chỉ số khung.
- **Detector.** Mô hình chính E2c ở cấu hình cuối: cắt ô 640, thu nhỏ về 10 px theo độ cao, conf 0,001 (`configs/experiments/E2c_sds_mot_10fps.yaml`). Chạy một lần mỗi đoạn, kết quả ở `runs/sds_mot_fusion/det/<đoạn>/`.
- **Cách gộp** (`tools/temporal_fusion.py`). Chỉ dùng khung quá khứ, để chạy được thời gian thực. Với khung t, lấy k khung đã xử lý trước và khung t:
  1. xếp box theo conf giảm dần;
  2. mỗi box chưa dùng làm hạt nhân, ở mỗi khung khác ghép box chưa dùng có tâm gần nhất nếu khoảng cách tâm ≤ alpha × cạnh dài hạt nhân;
  3. điểm của cụm = tổng conf chia số khung trong cửa sổ (cách tính lại điểm theo chuỗi kiểu Seq-NMS); box lấy ở khung mới nhất.

  Box ổn định giữ điểm cao, box loé một khung bị hạ điểm, người sót ở khung t mà thấy ở khung trước được điền lại. Bỏ box dưới 0,05 trước khi gộp.
- **Chọn tham số trên 12 đoạn train** theo AP50 nhóm tất cả, lưới cố định trước: k ∈ {1, 2, 4}, alpha ∈ {0,5; 1}. Điểm gộp có thang khác conf gốc, nên recall của bản gộp đọc ở ngưỡng làm precision bằng precision của bản một khung ở 0,25. Ngưỡng này cũng chọn trên train, lưới 0,02–0,50 (cùng quy tắc với `int8_conf.md`).
- **Chấm trên 11 đoạn val** (1.597 khung đã xử lý): AP50 và recall vận hành theo nhóm cỡ, bootstrap cặp 1.000 lần theo đoạn, IoU 0,5 và 0,3.
- **Chẩn đoán** (`tools/miss_persistence.py`). Mỗi lần một người (track) có mặt ở khung t mà bị sót ở conf 0,25, IoU 0,5: người đó có được khớp ở 1 hoặc 2 khung đã xử lý ngay trước không? Đây là trần của phần gộp có thể điền.
- **Môi trường.** RTX 5060 (WSL). Detector chạy ở commit `f3f3cde` (mỗi đoạn ghi commit lúc chạy, cả 23 đoạn `dirty: false`); gộp và chấm ở `7a7c74a`. Kết quả: `runs/sds_mot_fusion/fit_grid.csv`, `chosen.json`, `temporal_fusion.csv`, `miss_persistence.csv`.

## Chọn tham số trên các đoạn train

`fit_grid.csv`. Bản một khung: AP50 0,587, ở 0,25 recall 0,655, precision 0,720 (`chosen.json`).

| k | alpha | AP50 | Ngưỡng gộp | Recall | Precision |
|---|---|---|---|---|---|
| 1 | 0,5 | 0,593 | 0,26 | 0,655 | 0,724 |
| 1 | 1 | 0,589 | 0,25 | 0,660 | 0,725 |
| 2 | 0,5 | 0,593 | 0,25 | 0,640 | 0,725 |
| 2 | 1 | 0,590 | 0,24 | 0,659 | 0,722 |
| 4 | 0,5 | 0,581 | 0,29 | 0,601 | 0,732 |
| 4 | 1 | 0,591 | 0,26 | 0,644 | 0,723 |

Chọn k = 2, alpha = 0,5, ngưỡng gộp 0,25. Ngay trên tập chọn, AP50 cao nhất chỉ là 0,593, so với 0,587 của bản một khung.

## Kết quả trên các đoạn val

Gộp − một khung, bootstrap cặp theo đoạn (`temporal_fusion.csv`). In đậm là có ý nghĩa thống kê. Recall của bản một khung ở 0,25, của bản gộp ở 0,25 trên thang điểm gộp.

| IoU | Nhóm | Chỉ số | Một khung | Gộp | Hiệu (KTC 95%) |
|---|---|---|---|---|---|
| 0,5 | tất cả | AP50 | 0,509 | 0,535 | +0,026 (−0,022 đến +0,054) |
| 0,5 | tất cả | recall | 0,575 | 0,545 | **−0,030 (−0,069 đến −0,013)** |
| 0,5 | tất cả | precision | 0,675 | 0,691 | +0,016 (−0,009 đến +0,040) |
| 0,5 | 16–32 px | recall | 0,563 | 0,526 | −0,037 (−0,116 đến +0,000) |
| 0,5 | > 32 px | recall | 0,577 | 0,548 | **−0,029 (−0,073 đến −0,011)** |
| 0,3 | tất cả | recall | 0,734 | 0,687 | **−0,048 (−0,114 đến −0,010)** |

Các đoạn val gần như chỉ có người to (4.883 trong 5.298 lượt người trên 32 px, 12 lượt 8–16 px, không lượt nào dưới 8 px), nên câu hỏi cho người nhỏ không trả lời được trên dữ liệu này.

## Chẩn đoán: người bị sót thường bị sót liên tục

`miss_persistence.csv`, các đoạn val.

| Nhìn lại | Lượt người có mặt | Lượt bị sót | Tỉ lệ sót | Lượt sót mà thấy ở khung trước | Tỉ lệ trong số lượt sót |
|---|---|---|---|---|---|
| 1 khung (0,1 s) | 5.296 | 2.251 | 0,425 | 364 | 0,162 |
| 2 khung (0,2 s) | 5.296 | 2.251 | 0,425 | 593 | 0,263 |

Đoạn nhiều người nhất (v21, 2.533 lượt) sót 0,529, và chỉ 0,126 lượt sót được thấy ở khung trước.

## Nhận xét

1. **Gộp nhiều khung không tăng recall.** AP50 tăng 0,026 nhưng không có ý nghĩa. Ở cùng precision với bản một khung, recall giảm 0,030 có ý nghĩa: hạ điểm box loé một khung cũng hạ điểm người thật bị phát hiện chập chờn.
2. **Lý do: người bị sót thường bị sót liên tục.** Chỉ 0,162 lượt sót có người đó được thấy ở khung trước (0,263 nếu nhìn lại hai khung). Đó là trần của phần gộp có thể điền, và phần điền còn phải trả giá bằng điểm của box khác. Người bị sót phần lớn là do luôn khó thấy trong đoạn đó, không phải do nhiễu ngẫu nhiên từng khung. Vì sao khó thấy (quá nhỏ sau khi thu nhỏ, chìm, ngược sáng) chưa tách riêng.
3. **Khớp với kết quả xác nhận nhiều khung** (`sds_mot_confirm.md`). Khối xác nhận `geo` đã dùng thông tin nhiều khung ở bước báo cảnh. Gộp thêm ở bước phát hiện không cứu được người mà mọi khung đều sót.
4. **Quyết định:** không thêm vào pipeline. Muốn cứu người bị sót liên tục phải đổi điều kiện nhìn: bay thấp hơn hoặc thu nhỏ ít hơn (`size_threshold.md`, `flight_band.md`), hoặc dùng mô hình khác cho người to (`size_ensemble.md`). Gộp nhiều khung chỉ đáng thử lại với cửa sổ dài và bù chuyển động theo telemetry, cho trường hợp người bị che tạm thời.

## Giới hạn

- **Người nhỏ quá ít.** Các đoạn val gần như chỉ có người trên 32 px, nên kết quả không nói gì về người dưới 8 px.
- **Train và val cùng nguồn.** Các đoạn train và val cắt từ cùng các video gốc (khác đoạn). Ở đây chỉ chọn tham số gộp, không huấn luyện, nhưng tập chọn và tập chấm giống nhau về cảnh.
- **Ghép trong không gian ảnh.** Chưa bù chuyển động camera. Phần lớn đoạn có drone gần như đứng yên (`sds_mot_confirm.md`), nên đây không phải lý do chính.
- **Chỗ nhảy khung.** Vài đoạn có 1–4 chỗ nhảy khung trong bản lấy mẫu; cửa sổ gộp không ngắt ở đó.
- **Không đo tập lũ.** Tập lũ không có khung liền nhau có nhãn.
- **Chỉ một cách gộp.** Chưa thử đặc trưng nhiều khung trong mạng (ví dụ cộng dồn bản đồ đặc trưng); cách đó cần huấn luyện lại.

## Tái lập

```bash
.venv/bin/python tools/sds_mot_subsample.py --src data/processed/sds_mot --dst data/processed/sds_mot_10fps --step 3
for c in data/processed/sds_mot_10fps/*/; do n=$(basename $c); .venv/bin/python scripts/run_tiled.py \
  --config configs/experiments/E2c_sds_mot_10fps.yaml --source $c/frames --altitude-csv $c/altitude.csv \
  --output runs/sds_mot_fusion/det/$n --device 0; done
.venv/bin/python tools/temporal_fusion.py --runs runs/sds_mot_fusion/det --data data/processed/sds_mot --output runs/sds_mot_fusion
.venv/bin/python tools/miss_persistence.py --runs runs/sds_mot_fusion/det --data data/processed/sds_mot --prefix val- \
  --output runs/sds_mot_fusion/miss_persistence.csv
```
