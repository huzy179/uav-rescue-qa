# Thêm dữ liệu tìm kiếm cứu nạn công khai (V16)

**Đang làm. Sơ bộ (một seed).** ROADMAP V16. Quy tắc dưới đây ghi và commit trước khi huấn luyện, trước khi chạy mô hình nào trên dữ liệu mới.

**Câu hỏi:** thêm ảnh drone thật của các bộ dữ liệu tìm kiếm cứu nạn (người nhỏ giữa rừng, núi, đồng trống) vào dữ liệu học của mô hình chính có làm nó bắt người nhỏ ngoài đô thị tốt hơn không, mà không tăng báo nhầm trên cảnh lũ và không mất người nhỏ ở các tập khác?

## Căn cứ

- **Dữ liệu là đòn bẩy lớn nhất** (RQ1f; P2 chỉ +0,012, `E3.md`). Mô hình chính học VisDrone (đô thị) và AFO (người dưới nước); cảnh lũ là đồng ruộng, cây, bùn nước, mái nhà.
- **Người tạo bằng máy không chuyển sang người thật:** V19 thu nhỏ ảnh (`scale_match.md`) và V15 dán người (`copy_paste.md`) đều không đạt. V16 dùng người thật trong cảnh thiên nhiên thật.
- **Thêm dữ liệu khác dải cỡ có thể hại người nhỏ:** thêm toàn bộ C2A (người to) làm kém người nhỏ (`E2e.md`). Vì vậy lấy mẫu có kiểm soát theo cỡ người.

## Dữ liệu (cố định trước)

- **HERIDAL** (Božić-Štulić, Marušić, Gotovac, IJCV 2019), bản Zenodo 5662351 do Pyrrö và cộng sự (2021) đóng gói lại (Pascal VOC, CC BY 3.0; md5 c2b625ae986898a870b9d8a907aefe45). Bản đóng gói này có ảnh test trùng ảnh train; bỏ trùng theo md5 nội dung (giữ bản train), rồi giữ riêng đúng phần test còn lại. Mỗi mã địa điểm trong tên ảnh (BLI, BRA, GOR…) là một nhóm.
  - **Đã chuyển** (`data/processed/heridal/manifest.csv`): 1582 ảnh 4000 × 3000, 3091 người, 15 địa điểm; 65 ảnh trùng nội dung đã bỏ; 3 file nhãn không có ảnh (test_GRO_0005, test_SB_0004, train_BRK_2034) bị bỏ. Phần train 1546 ảnh (985 có người, 2892 người), cạnh ngắn trung vị vào mạng p10/p50/p90 11,7 / 16,5 / 22,9 px, 983 ảnh đạt điều kiện lấy mẫu. Phần test còn 36 ảnh, 199 người. Đã xem khung vẽ trên 5 người ngẫu nhiên (seed 5): khớp người, kể cả người nằm dưới bóng cây.
- **WiSARD** (Broyles, Hayner, Leung, IROS 2022), WiSARDv1, chỉ ảnh màu (ảnh nhiệt 640 × 512 bị bỏ). Nhãn YOLO của tác giả. Bỏ thư mục có metadata `Time-of-day: Night` (camera thường gần như không thấy ban đêm). Mỗi thư mục chuyến bay là một nhóm; ảnh lấy từ video nên ảnh liền nhau gần giống nhau. Giữ riêng 20% số nhóm (seed 0).
  - **Đã chuyển** (`data/processed/wisard/manifest.csv`, `groups.csv`): WiSARDv1.zip (43526830098 byte) có 39 thư mục ảnh màu (`_VIS`); 6 thư mục không có file nhãn, 5748 ảnh không nhãn bị bỏ; 16 ảnh trùng bị bỏ. Còn 20488 ảnh, 45809 người, 33 chuyến bay; cỡ 1920 × 1080 (10252), 3840 × 2160 (4609), 2720 × 1530 (3169), 2704 × 1520 (1914), 4096 × 2160 (544). 17367 ảnh có người, cạnh ngắn trung vị vào mạng p10/p50/p90 12,3 / 27,3 / 54,0 px; 11003 ảnh đạt điều kiện lấy mẫu. Đã xem khung vẽ trên 6 người ngẫu nhiên (seed 5): khớp người.
  - **Sửa trước khi chạy mô hình:** WiSARDv1 không kèm file `.yaml` metadata như bài báo mô tả, nên không lọc ban đêm theo metadata được. Thay bằng độ sáng: mỗi chuyến bay lấy tối đa 20 ảnh cách đều, trung vị mức xám; chuyến bay nào thấp nhất cũng 87,7 (thang 0–255), nên không bỏ chuyến nào (`--min-brightness 0`). Nhóm là thư mục cấp đầu.
  - **Sửa trước khi chạy mô hình (2):** lần huấn luyện đầu bị dừng sau khoảng 3 phút, trước epoch đầu tiên, vì Ultralytics bỏ 4 ảnh WiSARD có box lấn mép (toạ độ chuẩn hoá > 1); công cụ mới cắt box vào khung cho HERIDAL. Đã cắt box WiSARD vào [0, 1] như quy tắc ghi; 819 box nằm hẳn ngoài ảnh (tâm ngoài khung, box bám vết nội suy sau khi người ra khỏi hình; 404 ở SkookumCreek_0008, 400 ở SkookumCreek_0007) bị bỏ. Chuyển và lấy mẫu lại với cùng seed; số dưới đây là sau khi sửa.
- Nhãn dùng nguyên như tác giả công bố, không gán lại; chỉ đổi định dạng (`tools/sar_data.py convert-heridal`, `convert-wisard`), cắt box vào khung, bỏ box rỗng.
- **Lấy mẫu phần học** (`tools/sar_data.py split-sample --n 1000 --max-median-px 32 --seed 0`):
  - Chỉ ảnh không thuộc phần giữ riêng, có ít nhất một người, và cạnh ngắn trung vị của người vào mạng (cạnh dài ảnh về 1280, như Ultralytics khi huấn luyện) không quá 32 px.
  - Mỗi nguồn 500 ảnh. Trong một nguồn chia đều theo nhóm: xáo trong nhóm bằng seed, rồi lần lượt lấy một ảnh của từng nhóm.
  - Nếu một nguồn không đủ ảnh đạt điều kiện thì lấy hết, không bù bằng nguồn kia; ghi số thực tế.
- **Nếu không tải được WiSARD:** chỉ dùng HERIDAL, `--n 1000` (lấy hết nếu không đủ), phần giữ riêng chỉ là HERIDAL test. Ghi rõ trong Kết quả.
- **Phần giữ riêng** (kiểm cơ chế): mọi ảnh giữ riêng có ít nhất một người, toàn ảnh 1280.
- **Đã chia và lấy mẫu** (`data/processed/sar_mix/{train,heldout}/manifest.csv`):
  - Học: HERIDAL 500 ảnh, 1441 người, 13 địa điểm, cạnh ngắn trung vị vào mạng p10/p50/p90 11,2 / 15,7 / 22,7 px; WiSARD 500 ảnh, 1241 người, 25 chuyến bay, 11,3 / 22,0 / 30,5 px.
  - Giữ riêng: HERIDAL 36 ảnh, 199 người, 6 địa điểm; WiSARD 2515 ảnh, 6770 người, 7 chuyến bay (200321_Baker_Phantom_VIS, 200426_SkookumCreek_Mavic_Mini_VIS_0008, 200505_Bellingham_Mavic_Mini_VIS_0016, 200528_Everson_Mavic_Mini_VIS_0029, 210327_Airfield_FLIR_VIS_3, 210417_MtErie_Enterprise_VIS_0003, 210417_MtErie_Enterprise_VIS_0005), 20,5 / 30,0 / 52,2 px. Phần giữ riêng không lọc theo cỡ nên người to hơn phần học.

## Huấn luyện (cố định trước)

- `configs/experiments/E2csar2_s0.yaml`: tinh chỉnh tiếp E2c theo lịch 2 của V6 (`tools/finetune.py`, AdamW lr0 1e-4, không warmup, 10 epoch, batch 4, RTX 5060). Dữ liệu là VisDrone train + AFO train + 1.000 ảnh tìm kiếm cứu nạn; val như E2c.
- **Nhánh đối chứng:** `E2cctl2_s0` của V6, cùng lịch, cùng seed, không có ảnh thêm (dùng chung với V15, V19).

## Kiểm và quy tắc quyết định (cố định trước)

So cặp nhánh thêm dữ liệu với nhánh đối chứng, bootstrap 1.000 lần, IoU 0,5 và 0,3:

1. **Cơ chế:** AP50 nhóm tất cả trên ảnh tìm kiếm cứu nạn giữ riêng (toàn ảnh 1280; `--cluster-pattern '^(wisard_[^_]+|heridal_[a-z]+_[A-Za-z]+)_'`: WiSARD theo chuyến bay, HERIDAL theo địa điểm) **cao hơn có ý nghĩa**.
2. **Báo nhầm trên cảnh lũ:** số box mỗi khung ở conf 0,25 trên 156 khung lũ giữ riêng đã duyệt không người (`tools/flood_negatives.py compare`, như V15) **không cao hơn có ý nghĩa**.
3. SeaDronesSee val, cấu hình cuối (cắt ô 640, thu nhỏ về 10 px theo độ cao): AP50 **không thấp hơn có ý nghĩa**.
4. VisDrone test-dev, AP50 dưới 8 px: **không thấp hơn có ý nghĩa**.
5. AFO test, AP50: **không thấp hơn có ý nghĩa**.

Như V15 và V19, báo thêm so với E2c trên ảnh giữ riêng, SeaDronesSee val (cấu hình cuối) và VisDrone test-dev dưới 8 px; điều kiện 3 và 4 cũng phải không thấp hơn E2c có ý nghĩa.

**Nhánh thêm dữ liệu là ứng viên** nếu đạt cả năm điều kiện và hai điều kiện so với E2c. Ứng viên chưa phải kết quả trên cảnh lũ: muốn nói nó giúp người nhỏ trong lũ thì cần tập lũ mới (V14) và huấn luyện đủ ba seed.

**Không** chạy trên tập lũ đã khoá.

## Giới hạn biết trước

- Một seed; tinh chỉnh tiếp 10 epoch, và lịch 2 đã kéo mAP50 val của nhánh đối chứng xuống dưới E2c (0,77729 so với 0,782, `hard_negatives.md`).
- Nhãn của tác giả có thể sót người; không sửa.
- Phần test của HERIDAL chỉ còn 36 ảnh và cùng địa điểm với phần train ở đa số mã (chia của tác giả); chỉ 4 mã (BLI, CAB, GRO, MOB) chỉ có ở test.
- Ảnh WiSARD có người là tình nguyện viên đứng, đi, nằm trên cạn; không có người trong nước.
