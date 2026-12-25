# Cách gộp box: NMS, weighted NMS, WBF (V13)

**Phần ghép hai mô hình: xong, không bật. Phần TTA: đạt quy tắc, dùng weighted NMS IoU 0,55 thay NMS 0,7 khi chạy TTA ở trạm mặt đất (tuỳ chọn, như TTA).** ROADMAP V13.

**Kết luận (ghép hai mô hình).** Theo quy tắc chọn, cách chọn được là weighted NMS ở IoU 0,5.
- Trên SeaDronesSee-MOT, nó hơn mô hình chính có ý nghĩa: AP50 +0,097.
- Recall ở conf 0,25 tăng mạnh: +0,218 so với mô hình chính, +0,184 so với bản ghép T = 45. Đổi lại precision thấp hơn.
- Nó không hơn bản ghép T = 45 có ý nghĩa về AP50 (+0,067).
- Trên VisDrone test-dev nó kém cả hai một chút nhưng có ý nghĩa: AP50 −0,008 so với mô hình chính, −0,006 so với T = 45.

Quy tắc bật không đạt, nên không bật. Trên ảnh phố đông người, gộp hai mô hình không thêm gì; trên ảnh nước người to, nó đổi precision lấy recall.

**Câu hỏi:** gộp hợp box của mô hình chính (E2c) và mô hình gốc (E1) bằng NMS, weighted NMS hay WBF có hơn bản ghép theo cỡ người của V4 (`size_ensemble.md`, T = 45 px vào mạng) và hơn mô hình chính một mình không?

## Quy tắc ghi trước khi chạy

- **Cách gộp** (`tools/box_merge.py`): hợp box của hai mô hình mỗi ảnh, gộp không phân lớp bằng `nms`, `wnms` hoặc `wbf` (Solovyev và cộng sự 2021; conf cuối nhân min(số box, 2)/2). Giữ tối đa 1.000 box mỗi ảnh.
- **Lưới:** IoU gộp {0,5; 0,55; 0,6; 0,7}, cả ba cách.
- **Chọn** trên VisDrone val và SeaDronesSee val: cặp (cách, IoU) có trung bình AP50 nhóm tất cả của hai tập cao nhất. Báo thêm IoU tốt nhất của từng cách.
- **Kiểm** trên VisDrone test-dev và SeaDronesSee-MOT 2 khung/giây (V12), bootstrap cặp 1.000 lần theo video, IoU 0,5 và 0,3. So với mô hình chính và với bản ghép T = 45.
- **Bật cho trạm mặt đất** nếu cách chọn hơn bản ghép T = 45 có ý nghĩa trên ít nhất một tập kiểm, không kém có ý nghĩa trên tập nào, và AP50 nhóm dưới 8 px trên VisDrone test-dev không giảm có ý nghĩa so với mô hình chính.
- **Không** chạy trên tập lũ đã khoá.

## Phần TTA: quy tắc ghi trước khi chạy

- **Câu hỏi:** gộp các lượt của TTA (lật ngang và cỡ vào 1600, biến thể `flipscale` đã chọn ở `tta.md`) bằng weighted NMS hoặc WBF thay cho NMS IoU 0,7 có hơn không.
- **Dự đoán** (`tools/run_tta.py --save-passes`, `configs/experiments/E2ctta-flipscale-passes_{visdrone,sds,visdrone-testdev,sds-mot}.yaml`): mô hình chính, bốn lượt mỗi ảnh, conf 0,001; `boxes.csv` của chính lần chạy là bản gộp NMS 0,7 (mốc).
- **Lưới và chọn:** như phần ghép hai mô hình: {nms, wnms, wbf} × IoU {0,5; 0,55; 0,6; 0,7}, chọn trên VisDrone val và SeaDronesSee val theo trung bình AP50 nhóm tất cả của hai tập.
- **Kiểm** trên VisDrone test-dev và SeaDronesSee-MOT 2 khung/giây, bootstrap cặp 1.000 lần theo video, IoU 0,5 và 0,3; so với mốc TTA gộp NMS 0,7 và với mô hình chính một lượt.
- **Dùng cho trạm mặt đất** (thay NMS 0,7 trong TTA) nếu cách chọn hơn mốc TTA có ý nghĩa trên ít nhất một tập kiểm, không kém có ý nghĩa trên tập nào, và AP50 dưới 8 px trên VisDrone test-dev không giảm có ý nghĩa so với mốc TTA. Nếu cách chọn chính là NMS 0,7 thì giữ nguyên, không kiểm.
- **Không** chạy trên tập lũ đã khoá.

## Phần TTA: kết quả

Dự đoán `runs/tta_passes/<tập>` (bốn lượt ở `passes/0..3`; `boxes.csv` là mốc gộp NMS 0,7). Lần chạy test-dev đầu bị lỗi CUDA khi chạy cùng lúc với huấn luyện V16, đã xoá và chạy lại sau. Kiểm tra: gộp NMS 0,7 bằng `tools/box_merge.py` cho AP50 0,4861 so với 0,4862 của mốc trên SeaDronesSee val (hiệu −0,0001, không có ý nghĩa), nên hai đường gộp tương đương.

**Chọn** (`runs/box_merge_tta/selection_both.csv`, trung bình AP50 nhóm tất cả của VisDrone val và SeaDronesSee val):

| Cách | IoU | VisDrone val | SeaDronesSee val | Trung bình |
|---|---|---|---|---|
| **Weighted NMS** | **0,55** | 0,7837 | 0,5162 | **0,64995** |
| Weighted NMS | 0,5 | 0,7819 | 0,5169 | 0,6494 |
| Weighted NMS | 0,6 | 0,7828 | 0,5098 | 0,6463 |
| WBF | 0,5 | 0,7753 | 0,5021 | 0,6387 |
| NMS | 0,55 | 0,781 | 0,4962 | 0,6386 |
| NMS (mốc) | 0,7 | 0,7677 | 0,4861 | 0,6269 |

Mốc NMS 0,7 đứng cuối trong 12 tổ hợp. WBF có recall ở conf 0,25 thấp hẳn (VisDrone val 0,4245–0,653 so với 0,7414–0,754 của NMS), vì hạ conf của box chỉ một lượt thấy.

**Kiểm** (B là weighted NMS 0,55; `runs/box_merge_tta/compare_<tập>_<mốc>_iou<IoU>/compare.csv`):

| Tập | A | Nhóm, IoU | AP50 A | AP50 B | Hiệu AP | Hiệu recall ở 0,25 |
|---|---|---|---|---|---|---|
| VisDrone test-dev | TTA gộp NMS 0,7 | tất cả, 0,5 | 0,5308 | 0,5467 | **+0,0159 (+0,0134 đến +0,021)** | **−0,0074 (−0,0087 đến −0,0053)** |
| VisDrone test-dev | TTA gộp NMS 0,7 | dưới 8 px, 0,5 | 0,2721 | 0,2816 | **+0,0095 (+0,0069 đến +0,0207)** | **−0,0077 (−0,0103 đến −0,0035)** |
| VisDrone test-dev | TTA gộp NMS 0,7 | dưới 8 px, 0,3 | 0,4795 | 0,5222 | **+0,0428 (+0,0356 đến +0,0486)** | **−0,0063 (−0,0075 đến −0,0016)** |
| VisDrone test-dev | mô hình chính một lượt | tất cả, 0,5 | 0,5071 | 0,5467 | **+0,0396 (+0,0338 đến +0,0439)** | **+0,0732 (+0,0674 đến +0,0846)** |
| VisDrone test-dev | mô hình chính một lượt | dưới 8 px, 0,5 | 0,2413 | 0,2816 | **+0,0403 (+0,0361 đến +0,0592)** | **+0,0679 (+0,0616 đến +0,0999)** |
| SeaDronesSee-MOT | TTA gộp NMS 0,7 | tất cả, 0,5 | 0,524 | 0,546 | **+0,0221 (+0,0122 đến +0,0276)** | +0,0042 (−0,0006 đến +0,007) |
| SeaDronesSee-MOT | TTA gộp NMS 0,7 | tất cả, 0,3 | 0,7372 | 0,7586 | **+0,0213 (+0,013 đến +0,0331)** | **+0,0018 (+0,0005 đến +0,0038)** |
| SeaDronesSee-MOT | mô hình chính một lượt | tất cả, 0,5 | 0,4949 | 0,546 | **+0,0511 (+0,0146 đến +0,0588)** | **+0,0909 (+0,054 đến +0,1122)** |

**Đạt quy tắc:** hơn mốc TTA có ý nghĩa trên cả hai tập kiểm, không kém ở đâu về AP50, AP50 dưới 8 px trên test-dev tăng. Recall ở conf 0,25 trên VisDrone giảm nhẹ (−0,0074), vì box gộp có toạ độ trung bình nên một số box qua ngưỡng ít hơn. Thời gian không đổi đáng kể: gộp chạy trên box đã có, phần chậm vẫn là bốn lượt dự đoán (`tta.md`). Vẫn là tuỳ chọn cho trạm mặt đất, không bật trên UAV.

## Chọn trên hai tập val

AP50 nhóm tất cả (`runs/box_merge/{sds,visdrone}/selection.csv`, trung bình ở `runs/box_merge/selection_both.csv`). Mốc trên cùng tập: SeaDronesSee val mô hình chính 0,4678, mô hình gốc 0,5353, ghép T = 45 0,5551 (`runs/size_ensemble/sds/selection.csv`); VisDrone val mô hình chính 0,7471 (`runs/visdrone/eval_E2c_iou0.5`).

| Cách | IoU | SeaDronesSee val | VisDrone val | VisDrone val dưới 8 px |
|---|---|---|---|---|
| NMS | 0,5 | 0,6193 | 0,7420 | 0,5452 |
| NMS | 0,55 | 0,6229 | 0,7424 | 0,5446 |
| NMS | 0,6 | 0,6180 | 0,7409 | 0,5440 |
| NMS | 0,7 | 0,6047 | 0,7265 | 0,5350 |
| **Weighted NMS** | **0,5** | **0,6456** | **0,7433** | 0,5386 |
| Weighted NMS | 0,55 | 0,6349 | 0,7428 | 0,5382 |
| Weighted NMS | 0,6 | 0,6278 | 0,7419 | 0,5427 |
| Weighted NMS | 0,7 | 0,6037 | 0,7261 | 0,5332 |
| WBF | 0,5 | 0,6199 | 0,7246 | 0,5020 |
| WBF | 0,55 | 0,6104 | 0,7277 | 0,5070 |
| WBF | 0,6 | 0,6086 | 0,7308 | 0,5173 |
| WBF | 0,7 | 0,6346 | 0,7285 | 0,5271 |

Trên SeaDronesSee val mọi cách gộp hợp box đều cao hơn ghép T = 45. Số này là trong mẫu (chọn trên chính tập này). Trên VisDrone val không cách nào hơn mô hình chính. WBF thấp nhất trên VisDrone, nhất là người dưới 8 px, đúng như nghiên cứu 2026 về suy luận cắt ô nói: WBF hại ở cảnh đông người.

## Kiểm trên hai tập không dùng để chọn (weighted NMS, IoU 0,5)

B − A, bootstrap cặp 1.000 lần theo video (`runs/box_merge/compare_*/compare.csv`). In đậm là có ý nghĩa.

| Tập | A | Nhóm, IoU | AP50 A | AP50 B | Hiệu AP | Hiệu recall ở 0,25 |
|---|---|---|---|---|---|---|
| VisDrone test-dev | mô hình chính | tất cả, 0,5 | 0,5071 | 0,4997 | **−0,0075 (−0,0146 đến −0,0036)** | −0,0037 (−0,0058 đến +0,0006) |
| VisDrone test-dev | mô hình chính | dưới 8 px, 0,5 | 0,2413 | 0,2376 | −0,0037 (−0,0133 đến +0,0039) | **−0,0073 (−0,0145 đến −0,0055)** |
| VisDrone test-dev | mô hình chính | dưới 8 px, 0,3 | 0,4583 | 0,4757 | **+0,0174 (+0,0147 đến +0,0283)** | −0,0041 (−0,005 đến +0,0005) |
| VisDrone test-dev | ghép T = 45 | tất cả, 0,5 | 0,5058 | 0,4997 | **−0,0061 (−0,0128 đến −0,0013)** | −0,0026 (−0,0049 đến +0,0026) |
| SeaDronesSee-MOT | mô hình chính | tất cả, 0,5 | 0,4949 | 0,5922 | **+0,0973 (+0,0332 đến +0,1665)** | **+0,2182 (+0,1273 đến +0,3774)** |
| SeaDronesSee-MOT | mô hình chính | tất cả, 0,3 | 0,7288 | 0,7511 | +0,0223 (−0,029 đến +0,1411) | **+0,1907 (+0,0717 đến +0,4463)** |
| SeaDronesSee-MOT | ghép T = 45 | tất cả, 0,5 | 0,5252 | 0,5922 | +0,067 (−0,052 đến +0,136) | **+0,1835 (+0,1152 đến +0,2351)** |
| SeaDronesSee-MOT | ghép T = 45 | tất cả, 0,3 | 0,7684 | 0,7511 | −0,0172 (−0,1107 đến +0,0493) | **+0,1478 (+0,0691 đến +0,2529)** |

SeaDronesSee-MOT không có người dưới 8 px. Precision ở conf 0,25, nhóm tất cả, IoU 0,5 (`eval_by_size.csv`):
- SeaDronesSee-MOT: mô hình chính 0,6435, ghép T = 45 0,6391, weighted NMS 0,4954 (`runs/box_merge/eval_ref_*`, `runs/box_merge/sds-mot/eval_iou0.5`).
- VisDrone test-dev: mô hình chính 0,6978, ghép T = 45 0,6973, weighted NMS 0,7098.

## Nhận xét

1. **Hợp box của hai mô hình đổi precision lấy recall ở người to.** Ghép T = 45 chỉ lấy người to từ mô hình gốc. Gộp hợp box giữ cả box của mô hình gốc ở cỡ nhỏ, nên bắt thêm người mà mô hình chính bỏ sót, kèm nhiều báo động giả hơn. Với cảnh báo cứu nạn có bước xác nhận theo thời gian ở trạm (RQ3), recall cao hơn có giá trị. Nhưng quy tắc ghi trước dùng AP50, và AP50 không hơn T = 45 có ý nghĩa.
2. **Ảnh phố đông người không hưởng lợi.** Trên VisDrone mô hình gốc kém xa mô hình chính (val 0,497 so với 0,747), nên thêm box của nó chủ yếu thêm nhiễu; AP50 giảm nhỏ nhưng có ý nghĩa.
3. **Weighted NMS hơn NMS thường, WBF kém nhất ở cảnh đông.** Trên SeaDronesSee val weighted NMS cao hơn NMS thường ở mọi IoU trừ 0,7. Ở IoU 0,3, nhóm dưới 8 px trên test-dev tăng +0,017 có ý nghĩa, có lẽ vì box gộp lệch ít hơn với người rất nhỏ (chưa kiểm riêng). WBF hạ conf box chỉ một mô hình thấy. Có lẽ vì người nhỏ phần lớn chỉ mô hình chính thấy (mô hình gốc val dưới 8 px 0,167), WBF làm hại đúng nhóm luận văn quan tâm.
4. **Chi phí:** phải chạy hai mô hình mỗi khung như V4. Không hợp với thiết bị biên; nếu dùng thì chỉ ở trạm mặt đất cho khung đã có cảnh báo.

## Giới hạn

- Một seed mỗi mô hình. SeaDronesSee val 11 video, SeaDronesSee-MOT 14 video gốc, khoảng tin cậy rộng.
- Hai mô hình có thang conf khác nhau, chưa hiệu chỉnh trước khi gộp.
- Phần TTA (gộp các lượt lật và phóng to bằng weighted NMS hoặc WBF thay NMS 0,7) chưa chạy: cần GPU, đang dùng cho huấn luyện V6. `tools/run_tta.py --save-passes` đã có để lưu box từng lượt.

## Tái lập

CPU (WSL). Dự đoán đầu vào: `runs/{sds_det,visdrone,visdrone-testdev,sds_mot_det}/{E1,E2c}`; ghép T = 45 ở `runs/size_ensemble/visdrone-testdev` và `runs/size_select/ensemble`.

```bash
.venv/bin/python tools/box_merge.py --runs runs/sds_det/E2c runs/sds_det/E1 \
  --images data/processed/sds_det/images/val --labels data/processed/sds_det/labels/val \
  --cluster-pattern '^(v\d+)_' --methods nms wnms wbf --ious 0.5 0.55 0.6 0.7 --select --output runs/box_merge/sds
V=data/processed/visdrone
.venv/bin/python tools/box_merge.py --runs runs/visdrone/E2c runs/visdrone/E1 --images $V/images/val \
  --labels $V/labels/val --ignore $V/ignore/val --cluster-pattern '^(\d+)_' \
  --methods nms wnms wbf --ious 0.5 0.55 0.6 0.7 --select --output runs/box_merge/visdrone
# Kiểm: weighted NMS 0,5 trên test-dev và SeaDronesSee-MOT, rồi eval_by_size.py và compare_runs.py
.venv/bin/python tools/box_merge.py --runs runs/visdrone-testdev/E2c runs/visdrone-testdev/E1 \
  --images $V/images/test-dev --methods wnms --ious 0.5 --output runs/box_merge/visdrone-testdev
.venv/bin/python tools/box_merge.py --runs runs/sds_mot_det/E2c runs/sds_mot_det/E1 \
  --images data/processed/sds_mot_det/images --methods wnms --ious 0.5 --output runs/box_merge/sds-mot
# so cặp: compare_runs.py --a <E2c hoặc ghép T45> --b <runs/box_merge/...> ở IoU 0,5 và 0,3,
# cluster '^(\d+)_' cho VisDrone (kèm --ignore), '^.*-(v\d+)__' cho SeaDronesSee-MOT
```
