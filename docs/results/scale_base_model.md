# Mô hình gốc có thu nhỏ theo độ cao không? (đối chứng của `scale_by_altitude.md`)

**Sơ bộ, trên SeaDronesSee (nước biển, không phải lũ).** Chạy 1/12/2026, sau khoá mã (không sửa mã, chỉ thêm ba file cấu hình).

## Câu hỏi

`scale_by_altitude.md` chỉ chạy thu nhỏ với mô hình tinh chỉnh (E2c). Thiếu đối chứng: nếu mô hình gốc cũng được thu nhỏ thì sao? Thu nhỏ có ích cho mọi mô hình, hay chỉ sửa điểm yếu người to của mô hình tinh chỉnh?

Chốt trước khi xem số: chỉ số quyết định là hiệu AP50 và recall vận hành ở IoU 0,5 giữa hai mô hình **cùng thu nhỏ về 10 px**, bootstrap cặp theo video; kèm IoU 0,3. Cặp "mô hình gốc toàn ảnh so với E2c px10" ở IoU 0,3 được thêm **sau** khi xem các số trên, chỉ là thông tin bổ sung.

## Cách làm

317 ảnh 3840×2160, 1.055 người, 11 video (`sds_det.md`). Cắt ô 640, chồng 0,2, không lượt toàn ảnh, conf 0,001, max_det 1000, thu nhỏ bằng CPU: giống hệt `scale_by_altitude.md`, chỉ đổi trọng số. Cấu hình `configs/experiments/E1tiled_sds.yaml`, `E1tiled_sds_px20.yaml`, `E1tiled_sds_px10.yaml`. Môi trường: ultralytics 8.4.174, torch 2.14.1, RTX 5060, mã tại commit `2e56f37`; mã băm trọng số `yolo26s.pt` `646f8bc3…`, E2c `e8b6439b…` (`run_config.json`).

**Kiểm tra tái lập:** chạy lại E2c px10 trong cùng phiên cho kết quả trùng lần 26/10 ở mọi nhóm kích thước, hiệu 0,0 (`cmp_E2c_tiled_px10__E2c_tiled_px10_3011_iou0.5`, `_iou0.3`).

## Kết quả

Số đọc từ `runs/sds_det/e1alt/eval_<lần chạy>_iou<ngưỡng>/eval_by_size.csv`, mọi kích thước.

| Mô hình | Cách chạy | AP50 (IoU 0,5) | KTC 95% | Recall | Precision | AP (IoU 0,3) | Recall (IoU 0,3) |
|---|---|---|---|---|---|---|---|
| Gốc | toàn ảnh 1280 | 0,535 | 0,362–0,616 | 0,481 | 0,660 | 0,655 | 0,537 |
| Gốc | cắt ô ở độ phân giải gốc | 0,341 | 0,140–0,424 | 0,450 | 0,469 | 0,539 | 0,574 |
| Gốc | thu nhỏ về 20 px | 0,387 | 0,287–0,564 | 0,419 | 0,570 | 0,526 | 0,490 |
| Gốc | thu nhỏ về 10 px | 0,382 | 0,292–0,533 | 0,285 | 0,681 | 0,522 | 0,337 |
| E2c | cắt ô ở độ phân giải gốc | 0,235 | 0,083–0,551 | 0,374 | 0,065 | 0,318 | 0,464 |
| E2c | thu nhỏ về 20 px | 0,523 | 0,337–0,660 | 0,510 | 0,690 | 0,754 | 0,630 |
| E2c | thu nhỏ về 10 px | 0,531 | 0,451–0,684 | 0,579 | 0,656 | 0,815 | 0,740 |

### So cặp (bootstrap theo video)

Số đọc từ `runs/sds_det/e1alt/cmp_<A>__<B>_iou<ngưỡng>/compare.csv`, mọi kích thước. Đậm: khoảng tin cậy không chứa 0.

| B − A | IoU | Hiệu AP | KTC 95% | Hiệu recall | KTC 95% |
|---|---|---|---|---|---|
| E2c px10 − gốc px10 (**quyết định**) | 0,5 | +0,149 | −0,076 đến +0,329 | **+0,294** | +0,030 đến +0,521 |
| | 0,3 | **+0,293** | +0,046 đến +0,483 | **+0,403** | +0,206 đến +0,656 |
| E2c px20 − gốc px20 | 0,5 | +0,136 | −0,192 đến +0,333 | +0,091 | −0,183 đến +0,384 |
| | 0,3 | +0,227 | −0,114 đến +0,474 | +0,140 | −0,159 đến +0,487 |
| E2c cắt ô gốc − gốc cắt ô gốc | 0,5 | −0,107 | −0,285 đến +0,342 | −0,076 | −0,266 đến +0,319 |
| Gốc px10 − gốc cắt ô gốc | 0,5 | +0,041 | −0,114 đến +0,325 | −0,165 | −0,239 đến +0,165 |
| Gốc px20 − gốc cắt ô gốc | 0,5 | +0,046 | −0,060 đến +0,353 | −0,031 | −0,106 đến +0,248 |
| Gốc px10 − gốc toàn ảnh | 0,5 | −0,153 | −0,261 đến +0,026 | −0,195 | −0,271 đến +0,010 |
| E2c px10 − gốc toàn ảnh | 0,5 | −0,005 | −0,115 đến +0,273 | +0,099 | −0,109 đến +0,451 |
| | 0,3 (bổ sung) | +0,161 | −0,000 đến +0,448 | +0,204 | −0,030 đến +0,600 |

## Nhận xét

1. **Cùng thu nhỏ về 10 px, E2c có recall cao hơn mô hình gốc có ý nghĩa** (+0,294 ở IoU 0,5; +0,403 ở IoU 0,3), AP ở IoU 0,3 cũng vậy (+0,293). **AP50 ở IoU 0,5 cao hơn nhưng chưa có ý nghĩa** (+0,149, khoảng tin cậy chứa 0). Một trong hai chỉ số quyết định đạt, một chưa.
2. **Không thấy thu nhỏ giúp mô hình gốc.** AP50 so với cắt ô gốc +0,041 (10 px) và +0,046 (20 px), đều không có ý nghĩa, recall giảm về số. Với E2c mức tăng là +0,296 và có ý nghĩa (`scale_by_altitude.md`). Không kiểm định trực tiếp hiệu của hai mức tăng, nên chỉ nói được là bằng chứng có ở E2c và không có ở mô hình gốc. Điều này khớp cách giải thích: thu nhỏ sửa điểm yếu người to của mô hình tinh chỉnh.
3. **Cách chạy tốt nhất của mô hình gốc là toàn ảnh 1280, và E2c px10 vẫn không phân biệt được với nó** (AP50 −0,005; recall +0,099, không có ý nghĩa). Kết luận này của `scale_by_altitude.md` giữ nguyên: thu nhỏ đưa mô hình tinh chỉnh về ngang mô hình gốc trên nước biển, **không** cho thấy hệ thống hơn mô hình gốc chạy toàn ảnh. Ở IoU 0,3 hiệu AP +0,161 nhưng cận dưới khoảng tin cậy không trên 0.
4. Mô hình gốc px10 có precision cao nhất nhóm cắt ô của nó (0,681) nhưng recall thấp nhất (0,285): nó dè dặt hơn khi người nhỏ, cùng hiện tượng đã thấy ở `flood.md`.

## Giới hạn

- **Mục tiêu 10 và 20 px được chọn cho E2c, trên chính tập này.** Đối chứng vì vậy thiên về E2c; mô hình gốc có thể có mục tiêu tốt hơn (ví dụ lớn hơn 20 px), chưa thử.
- 11 video, khoảng tin cậy rất rộng; 976 trên 1.055 người lớn hơn 32 px. Không nói được gì về người dưới 8 px (tập không có).
- Recall ở cùng ngưỡng 0,25 so hai mô hình có thang độ tin cậy khác nhau; AP không phụ thuộc ngưỡng nên thận trọng hơn.
- Một seed của E2c. Không đo trên tập lũ (không có độ cao bay).

## Tái lập

```bash
for c in E1tiled_sds E1tiled_sds_px20 E1tiled_sds_px10; do .venv/bin/python scripts/run_tiled.py --config configs/experiments/$c.yaml; done
.venv/bin/python scripts/run_tiled.py --config configs/experiments/E1tiled_sds_px10.yaml \
    --model runs/train/E2c_s0/weights/best.pt --output runs/sds_det/E2c_tiled_px10_3011   # kiểm tra tái lập
D=data/processed/sds_det
for i in 0.5 0.3; do
  for r in E1 E1_tiled E1_tiled_px20 E1_tiled_px10 E2c_tiled E2c_tiled_px20 E2c_tiled_px10 E2c_tiled_px10_3011; do
    .venv/bin/python eval/eval_by_size.py --runs runs/sds_det/$r --images $D/images/val --labels $D/labels/val --iou $i \
        --cluster-pattern '^(v\d+)_' --output runs/sds_det/e1alt/eval_${r}_iou$i
  done
  for p in E1_tiled_px10:E2c_tiled_px10 E1_tiled_px20:E2c_tiled_px20 E1_tiled:E2c_tiled E1_tiled:E1_tiled_px10 \
           E1_tiled:E1_tiled_px20 E1:E1_tiled_px10 E1:E2c_tiled_px10 E1_tiled_px20:E1_tiled_px10 \
           E2c_tiled_px10:E2c_tiled_px10_3011; do
    a=${p%%:*}; b=${p##*:}
    .venv/bin/python eval/compare_runs.py --a runs/sds_det/$a --b runs/sds_det/$b --images $D/images/val --labels $D/labels/val \
        --iou $i --cluster-pattern '^(v\d+)_' --output runs/sds_det/e1alt/cmp_${a}__${b}_iou$i
  done
done
```
