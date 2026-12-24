# Dán người nhỏ lên nền lũ không người (V15)

**Kết quả âm: không đạt quy tắc, không dùng. Sơ bộ (một seed).** ROADMAP V15. Quy tắc dưới đây ghi và commit trước khi duyệt xong khung nền và trước khi huấn luyện; phần Kết quả viết sau.

**Câu hỏi:** cho mô hình chính học thêm người nhỏ đặt giữa cảnh lũ thật có làm nó bắt người nhỏ trên nền lũ tốt hơn không, mà không tăng báo nhầm trên cảnh lũ và không mất người nhỏ ở các tập khác?

## Căn cứ

- **Dữ liệu là đòn bẩy lớn nhất** (RQ1f; P2 chỉ +0,012, `E3.md`), nhưng không có tập công khai nào có người nhỏ trên cảnh lũ.
- **Kisantal và cộng sự 2019:** cắt dán vật nhỏ tăng AP vật nhỏ; dán vài lần mỗi ảnh tốt hơn dán nhiều. **Dwibedi và cộng sự 2017** (Cut, Paste and Learn): trộn nhiều cách hoà biên để mô hình không học dấu vết mép dán.
- **Bài học của V19** (`scale_match.md`): ảnh AFO thu nhỏ ghép lưới dạy được người nhỏ trên chính loại ảnh đó nhưng không chuyển sang người nhỏ thật. V15 khác ở chỗ nền là cảnh lũ thật; người vẫn là người thật thu nhỏ, nên có thể gặp cùng giới hạn.

## Dữ liệu (cố định trước)

- **Nền.** 788 khung từ 13 video lũ trên YouTube, không trùng thành phố hay trận lũ của tập test đã khoá (`hard_negatives.md`, mục Dữ liệu); đã chia theo video, seed 0, từ V6: 604 khung train (9 video), 184 khung giữ riêng (4 video).
  - Chọn ngẫu nhiên 250 khung train (seed 0, `tools/copy_paste.py review`, danh sách `data/processed/flood_neg/v15_pick.txt`) và lấy cả 184 khung giữ riêng.
  - Học viên duyệt từng khung (`review_v15.html`): không người, có người, hoặc không rõ. Chỉ khung "không người" được dùng. Box của E2c ở conf 0,25 hiện làm gợi ý. Khi nghi ngờ thì chọn "không rõ".
  - **Kết quả duyệt** (`data/processed/flood_neg/review.csv`): nền train 138 không người, 112 có người; giữ riêng 156 không người, 28 có người. Lượt duyệt đầu (bản gốc giữ ở `review_pass1_raw.csv`) bị bấm đảo hai phím "không người" và "có người"; học viên báo lại và nhãn được đảo ngược toàn bộ. Box của E2c xác nhận việc đảo: khung bản gốc ghi "không người" trung bình 4,05 box mỗi khung (59% khung có box), khung ghi "có người" 0,13 (9%). Sau khi đảo, 26 khung không người còn box E2c ở conf 0,25; học viên soi lại và xác nhận đó là box nhầm của mô hình, giữ nhãn không người. Việc đảo và soi lại làm trước khi dựng ảnh dán và huấn luyện.
- **Ảnh dán huấn luyện** (`tools/copy_paste.py build`, seed 0): 1.000 ảnh, nền train đã duyệt dùng xoay vòng. Người cắt từ nhãn VisDrone train và AFO train.
- **Ảnh dán kiểm tra** (seed 1): 2 ảnh cho mỗi khung giữ riêng đã duyệt; người cắt từ VisDrone val và AFO val. Nền và người đều chưa có trong ảnh huấn luyện.
- **Đã dựng** (`data/processed/flood_cp/*/stats.json`): huấn luyện 1000 ảnh trên 138 nền (9 video), 3971 người, cạnh ngắn vào mạng p10/p50/p90 7,8 / 15,2 / 22,3 px, kho 49444 người; kiểm tra 312 ảnh trên 156 nền (4 video), 1276 người, 7,8 / 15,1 / 22,0 px, kho 6676 người.
- **Cách dán** (chung cho hai tập):
  - Người: nới box 15% mỗi phía; bỏ người mà vùng nới ra ngoài ảnh hay chạm box người khác.
  - Mỗi ảnh k người, k đều trong [2, 6]. Cạnh ngắn vào mạng 1280 đều trong [6, 24] px. Chỉ lấy người nguồn đủ to để luôn thu nhỏ (INTER_AREA).
  - Mặt nạ elip nội tiếp box người. Mỗi người chọn đều một trong hai cách hoà: làm mờ Gauss (sigma = 0,25 × cạnh ngắn) hoặc hoà Poisson (`cv2.seamlessClone`).
  - Vị trí ngẫu nhiên trong khung, vùng dán không chồng nhau.
  - Ghi rõ: mặt nạ elip và hoà Poisson được thêm sau khi xem ảnh dán thử trên 20 khung chưa duyệt (mặt nạ chữ nhật để lộ ô vuông nền của ảnh nguồn), trước khi duyệt xong và trước khi huấn luyện. Ảnh thử đã xoá.

## Huấn luyện (cố định trước)

- `configs/experiments/E2ccp2_s0.yaml`: tinh chỉnh tiếp E2c theo lịch 2 của V6 (`tools/finetune.py`, AdamW lr0 1e-4, không warmup, 10 epoch, batch 4, RTX 5060). Dữ liệu là VisDrone train + AFO train + 1.000 ảnh dán.
- **Nhánh đối chứng:** `E2cctl2_s0` của V6, cùng lịch, cùng seed, không có ảnh dán.
- Ảnh lũ có bản quyền: huấn luyện trên máy cá nhân, không đưa lên Kaggle hay mạng (như V6).

## Kiểm và quy tắc quyết định (cố định trước)

So cặp nhánh dán với nhánh đối chứng, bootstrap 1.000 lần, IoU 0,5 và 0,3:

1. **Cơ chế:** AP50 nhóm tất cả trên ảnh dán kiểm tra (toàn ảnh 1280, theo video, `--cluster-pattern '^(.+)_t\d+'`) **cao hơn có ý nghĩa**.
2. **Báo nhầm trên cảnh lũ:** số box mỗi khung ở conf 0,25 trên khung giữ riêng đã duyệt không người (`tools/flood_negatives.py compare`, bootstrap theo video) **không cao hơn có ý nghĩa**.
3. SeaDronesSee val, cấu hình cuối (cắt ô 640, thu nhỏ về 10 px theo độ cao): AP50 **không thấp hơn có ý nghĩa**.
4. VisDrone test-dev, AP50 dưới 8 px: **không thấp hơn có ý nghĩa**.
5. AFO test, AP50: **không thấp hơn có ý nghĩa**.

Như mục bổ sung của V19, báo thêm so với E2c trên ảnh dán kiểm tra, SeaDronesSee val (cấu hình cuối) và VisDrone test-dev dưới 8 px. Điều kiện 3 và 4 cũng phải không thấp hơn E2c có ý nghĩa.

**Nhánh dán là ứng viên** nếu đạt cả năm điều kiện và hai điều kiện so với E2c. Ứng viên chưa phải kết quả: muốn nói nó giúp người nhỏ trên cảnh lũ thật thì phải kiểm trên tập lũ v2 (V14); đổi mô hình là quyết định của học viên (ROADMAP mục 6). Không đạt điều kiện 1 thì dừng. Đạt 1 mà hỏng điều kiện khác thì ghi là có cơ chế nhưng có hại kèm theo.

**Không** chạy trên tập lũ đã khoá.

## Giới hạn biết trước

- Một seed; tinh chỉnh tiếp 10 epoch, và lịch 2 đã kéo mAP50 val của nhánh đối chứng xuống dưới E2c (0,77729 so với 0,782, `hard_negatives.md`).
- Nhánh dán khác nhánh đối chứng ở hai chỗ: có người dán, và có thêm nền lũ (tự thân có thể tác dụng như mẫu âm). Không tách được hai phần này.
- Một người duyệt nền; người dán có ô nền của ảnh nguồn trong elip.

## Kết quả

Huấn luyện `runs/train/E2ccp2_s0` (`dirty: false`): mAP50 val chung (VisDrone val + AFO val) epoch cuối 0,77689; nhánh đối chứng 0,77729. Mọi số so cặp đọc từ `runs/copy_paste/compare_<tên>_iou<IoU>/compare.csv` (A là mốc, B là nhánh dán), báo nhầm từ `runs/copy_paste/flood_neg_heldout.csv`.

### Năm điều kiện (so với nhánh đối chứng `E2cctl2`)

| Điều kiện | Tập | A | B | Hiệu | KTC 95% | Có ý nghĩa | Đạt |
|---|---|---|---|---|---|---|---|
| 1. Cơ chế | Ảnh dán kiểm tra, AP50 tất cả | 0,1236 | 0,5926 | +0,469 | +0,3552 đến +0,5104 | có | đạt |
| 2. Báo nhầm | 156 khung lũ giữ riêng không người, box mỗi khung ở conf 0,25 | 0,083 | 0,288 | +0,205 | +0,103 đến +0,462 | có (cao hơn) | **không đạt** |
| 3. SeaDronesSee val, cấu hình cuối | AP50 tất cả | 0,5071 | 0,5941 | +0,0869 | −0,0239 đến +0,1391 | không | đạt |
| 4. VisDrone test-dev | AP50 dưới 8 px | 0,2374 | 0,2271 | −0,0103 | −0,0131 đến +0,0018 | không | đạt |
| 5. AFO test | AP50 tất cả | 0,6433 | 0,6616 | +0,0183 | +0,0102 đến +0,0242 | có (cao hơn) | đạt |

Báo nhầm: `flood_negatives.py compare` ghi hiệu theo chiều mốc − nhánh dán (−0,205, −0,462 đến −0,103); bảng trên đổi dấu cho cùng chiều với các dòng khác. Số box ở conf 0,25 trên 156 khung: nhánh đối chứng 13 (bacgiang-yagi 1, kentucky-harrods 5, tuyenquang 7), nhánh dán 45 (bacgiang-yagi 15, kentucky-harrods 11, kullu-2025 4, tuyenquang 15). E2c 0,103 box mỗi khung; E2c − nhánh đối chứng +0,019 (−0,017 đến +0,145), không có ý nghĩa.

### So với E2c (bổ sung đã đăng ký)

| Tập | E2c | Nhánh dán | Hiệu | KTC 95% | Có ý nghĩa | Đạt |
|---|---|---|---|---|---|---|
| Ảnh dán kiểm tra, AP50 tất cả | 0,1675 | 0,5926 | +0,4251 | +0,3538 đến +0,4436 | có | |
| SeaDronesSee val, cấu hình cuối, AP50 | 0,5307 | 0,5941 | +0,0634 | −0,0647 đến +0,1244 | không | đạt |
| VisDrone test-dev, AP50 dưới 8 px | 0,2413 | 0,2271 | −0,0142 | −0,0176 đến −0,0078 | có (thấp hơn) | **không đạt** |

Nhánh đối chứng so với E2c trên ảnh dán kiểm tra: AP50 0,1675 → 0,1236, −0,0439 (−0,067 đến −0,0014), thấp hơn có ý nghĩa.

### Ảnh dán kiểm tra theo nhóm cỡ (IoU 0,5, nhãn tính trên ảnh gốc)

| Nhóm | Nhánh đối chứng | Nhánh dán | Hiệu | KTC 95% |
|---|---|---|---|---|
| dưới 8 px | 0,0 | 0,0013 | +0,0012 | +0,0008 đến +0,0091 |
| 8–16 px | 0,0354 | 0,2683 | +0,2329 | +0,1566 đến +0,2811 |
| 16–32 px | 0,1891 | 0,6943 | +0,5052 | +0,3823 đến +0,5381 |
| trên 32 px | 0,2805 | 0,7957 | +0,5152 | +0,428 đến +0,6259 |

Ở IoU 0,3: AP50 tất cả +0,5174 (+0,4032 đến +0,5584), dưới 8 px +0,0925 (+0,0914 đến +0,1119), đều có ý nghĩa.

## Nhận xét

1. **Không đạt quy tắc, không dùng:** trượt điều kiện 2 (báo nhầm trên cảnh lũ không người tăng từ 0,083 lên 0,288 box mỗi khung, có ý nghĩa) và điều kiện VisDrone dưới 8 px so với E2c (−0,0142, có ý nghĩa).
2. **Mức tăng lớn trên ảnh dán không phải bằng chứng mô hình thấy người nhỏ thật tốt hơn.** Ảnh dán kiểm tra sinh bằng cùng cách dán (mặt nạ elip, hoà Gauss hoặc Poisson) với ảnh huấn luyện, chỉ khác nền và người. Mô hình có thể đã học dấu vết của phép dán. Dưới 8 px gần như không đổi (AP50 0,0013). Đây là lý do quy tắc coi điều kiện 1 chỉ là kiểm cơ chế.
3. **Báo nhầm tăng trên đúng loại cảnh cần dùng.** Mô hình học rằng cảnh lũ thường có vật nhỏ đáng là người, nên báo thêm trên khung lũ thật không người; ở cả bốn video giữ riêng, số box đều tăng. Như V19 (`scale_match.md`), người nhỏ tạo ra khác người nhỏ thật, nhưng ở đây giá phải trả nằm ngay trên cảnh lũ.
4. SeaDronesSee val tăng (+0,0869 so với nhánh đối chứng, +0,0634 so với E2c) nhưng không có ý nghĩa; AFO test tăng có ý nghĩa (+0,0183). Không đủ bù hai điều kiện trượt.

## Giới hạn

- Một seed; 4 video giữ riêng nên bootstrap theo video trên ảnh dán kiểm tra và khung không người chỉ có 4 cụm.
- Nhãn nền do một người duyệt; lượt đầu bị bấm đảo và đã đảo lại (mục Dữ liệu).
- Không tách được tác dụng của người dán và của nền lũ thêm vào.

## Tái lập

```bash
N=data/processed/flood_neg
.venv/bin/python tools/copy_paste.py build --neg $N --split train --people visdrone=data/processed/visdrone:train afo=data/processed/afo:train --n 1000 --seed 0 --out data/processed/flood_cp/train
.venv/bin/python tools/copy_paste.py build --neg $N --split heldout --people visdrone=data/processed/visdrone:val afo=data/processed/afo:val --per-bg 2 --seed 1 --out data/processed/flood_cp/test
.venv/bin/python tools/finetune.py --config configs/experiments/E2ccp2_s0.yaml --device 0
.venv/bin/python scripts/run_tiled.py --config configs/experiments/E2ccp2_sds_tiled_px10.yaml
.venv/bin/python scripts/run_baseline.py --config configs/experiments/E2ccp2_flood-cp.yaml   # tương tự _floodneg-heldout, _afo, _visdrone-testdev; E2c_flood-cp, E2cctl2_flood-cp
.venv/bin/python eval/compare_runs.py --a runs/flood-cp/E2cctl2 --b runs/flood-cp/E2ccp2 \
  --images data/processed/flood_cp/test/images --labels data/processed/flood_cp/test/labels --iou 0.5 \
  --cluster-pattern '^(.+)_t\d+' --output runs/copy_paste/compare_cp_iou0.5
.venv/bin/python tools/flood_negatives.py compare --out $N \
  --runs E2c=runs/flood_neg/E2c_heldout/boxes.csv E2cctl2=runs/flood_neg/E2cctl2_heldout/boxes.csv E2ccp2=runs/flood_neg/E2ccp2_heldout/boxes.csv \
  --output runs/copy_paste/flood_neg_heldout.csv
```

Các so sánh khác cùng dạng (`compare_sds_px10`, `compare_vd`, `compare_afo`, `_E2c`), cụm theo video như `scale_match.md`; thư mục kết quả ở `runs/copy_paste/`.
