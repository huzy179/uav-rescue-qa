# Mẫu âm từ khung lũ không người (V6, phần còn lại)

**Đang làm. Phần dưới ghi kế hoạch, cố định trước khi huấn luyện và trước khi xem số báo nhầm của mô hình mới.**

ROADMAP V6, góp ý của cô "sử dụng thêm các kỹ thuật để tăng khả năng detect". Phần TTA xong ở `tta.md`.

**Câu hỏi:** tinh chỉnh tiếp mô hình chính có thêm khung lũ không người làm mẫu âm (ảnh không nhãn, Ultralytics coi là nền) có giảm báo nhầm trên cảnh lũ mới không, và có làm mất người nhỏ không?

**Bằng chứng điểm yếu:** trên tập lũ đã khoá, mô hình chính có precision 0,287 so với 0,615 của mô hình gốc; báo nhầm là lý do AP50 của nó thấp hơn (`flood.md`, CAI_TIEN 1.1).

## Dữ liệu

- **Video mới, không trùng tập test.** 13 video lũ quay bằng drone trên YouTube, tải bằng yt-dlp (cài trong môi trường tạm, không thêm vào `pyproject.toml`), tối đa 1080p. Danh sách và đường dẫn ở `data/raw/flood_neg/sources.csv` (không lên git; ảnh có bản quyền, chỉ dùng nghiên cứu, không đưa lên mạng). Đã loại các video cùng thành phố hoặc cùng trận lũ với 9 nguồn của tập test (Huế, Texas 4/7/2025, San Angelo, bang Washington) và hai ứng viên trong `candidates.csv` trùng đường dẫn với video tập test. Bốn ứng viên khác trong `candidates.csv` đã chuyển sang riêng tư, không tải được. Video Thái Nguyên dùng ở đây (bão Yagi 2024) khác video Thái Nguyên của tập test (bão Matmo); cùng thành phố, khác cảnh.
- **Tách khung.** Mỗi 5 giây, bỏ 2 giây đầu và cuối: 788 khung (`tools/flood_negatives.py sample`, `data/processed/flood_neg/manifest.csv`).
- **Chia theo video, seed 0, trước khi chạy mô hình nào.** Giữ riêng 4 video để đếm báo nhầm: bacgiang-yagi, kentucky-harrods, kullu-2025, tuyenquang (184 khung). Chín video còn lại (604 khung) làm nguồn mẫu âm.
- **Mẫu âm khó.** Mô hình chính (E2c, toàn ảnh 1280) chạy trên mọi khung (`runs/flood_neg/E2c_train`, `E2c_heldout`). Ứng viên mẫu âm là khung train có ít nhất một box ở conf 0,25: 200 khung.
- **Duyệt tay.** Học viên duyệt từng khung (`review.html`): không người, có người, hoặc không rõ / không phải góc drone. Chỉ khung "không người" được dùng. Khung giữ riêng duyệt hết (184 khung), vì báo nhầm chỉ đếm trên khung chắc chắn không có người. Một người tí hon bị dạy thành nền sẽ hại đúng thứ cần tìm, nên khi nghi ngờ thì chọn "không rõ".

## Huấn luyện (máy cá nhân)

- **Ngoại lệ quy ước.** Huấn luyện thật vốn chạy trên Kaggle. Lần này chạy trên RTX 5060 (WSL), vì đưa khung lũ lên Kaggle trái quy tắc không tải ảnh lũ lên mạng (học viên chọn). Không có số tốc độ nào từ lần huấn luyện này được dùng.
- **Hai nhánh cùng lịch, chỉ khác dữ liệu.** Cùng khởi đầu từ `runs/train/E2c_s0/weights/best.pt`, cùng `training/train.py` (không sửa), cùng seed 0, imgsz 1280, cùng số epoch:
  - **đối chứng**: VisDrone train + AFO train (như E2c);
  - **mẫu âm**: thêm `data/processed/flood_neg/train_negatives.txt`.

  Nhánh đối chứng tách tác dụng của mẫu âm khỏi tác dụng của việc huấn luyện thêm. Một seed: kết quả là **sơ bộ**.

## Đo và quy tắc quyết định (cố định trước)

1. **Báo nhầm mỗi khung** trên khung giữ riêng đã duyệt là không người, ở conf 0,25. So cặp mẫu âm − đối chứng, bootstrap 1.000 lần theo video (`tools/flood_negatives.py compare`).
2. **Không mất người nhỏ**: VisDrone test-dev và SeaDronesSee val, toàn ảnh 1280, so cặp mẫu âm − đối chứng bằng `eval/compare_runs.py`, IoU 0,5 và 0,3.
3. **Mẫu âm được coi là có ích** khi (1) giảm có ý nghĩa và AP50 dưới 8 px trên VisDrone test-dev không giảm có ý nghĩa.
4. **Tập lũ đã khoá**: mỗi nhánh chạy đúng một lần sau khi kiểm `MANIFEST.sha256`, chỉ để báo cáo; không chọn gì trên đó.

## Giới hạn đã biết trước

- Một người duyệt; tập giữ riêng chỉ 4 video, nên khoảng tin cậy rộng.
- Một seed, số epoch ngắn hơn E2c.
- Video tải từ YouTube, nhiều đoạn là bản tin có chữ và logo trên khung.
