# Dán người nhỏ lên nền lũ không người (V15)

**Đang làm. Sơ bộ (một seed).** ROADMAP V15. Quy tắc dưới đây ghi và commit trước khi duyệt xong khung nền và trước khi huấn luyện.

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
