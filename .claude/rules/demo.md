---
paths:
  - "showcase/**"
  - "console/**"
  - "run.sh"
  - "scripts/demo*.sh"
  - "configs/demo/**"
  - "tools/demo_panels.py"
  - "tools/flood_video.py"
  - "tools/flood_reel.py"
  - "tools/flood_full.py"
  - "tools/flood_show.py"
  - "docs/DEMO_BAO_VE.md"
---

# Demo bảo vệ

Kịch bản, thời gian từng màn, lời nói và câu hỏi dễ gặp ở `docs/DEMO_BAO_VE.md`. `./run.sh` chỉ giữ lệnh dùng lúc trình bày (kiem-tra, trinh-chieu, lu-tron, phim-lu, dung; gõ không tham số để xem); lệnh dựng dữ liệu demo (cần GPU) gọi thẳng công cụ trong `tools/`, ghi trong `DEMO_BAO_VE.md`. Sản phẩm mới dùng lúc trình bày thì để `./run.sh kiem-tra` soát được.

## Chọn ảnh và video: không chọn tay

- Ảnh tập lũ: `tools/demo_panels.py` theo ba quy tắc `nho_nhat`, `tieu_bieu`, `loi`, ghi trước khi khoá. Không đổi quy tắc sau khi đã xem kết quả; khung chỉ định thêm (`--image`) phải ghi lý do trong tài liệu.
- Video lũ trọn vẹn (`tools/flood_full.py`): mặc định là các video chứa khung của ba quy tắc trên (`runs/demo/flood_panels/picks.csv`). Màn 9 "Lũ thật" của trình chiếu (`tools/flood_show.py`) dùng nidarx-flood-1, video chứa khung `tieu_bieu` và `loi`. Màn 10 Thước pixel (`tools/pixel_ruler.py`) dùng một người SeaDronesSee val chọn theo nhãn (cạnh ngắn gần 64 px nhất), không phải ảnh lũ; số trên màn đặt cạnh đường recall đo được để không lấy một người làm bằng chứng. Phim tóm tắt (`tools/flood_reel.py`): đủ 10 video, đoạn quanh khung đã gán nhãn đầu tiên có người. Quy tắc mới chỉ được đọc nhãn, không đọc kết quả mô hình, và phải ghi trong `DEMO_BAO_VE.md` cùng ngày đặt ra (nói rõ nếu đặt sau khi đã có kết quả).
- Trên khung đã gán nhãn, dự đoán lấy từ lần chấm (`runs/flood/<Mã>/boxes.csv`) để số trên video khớp số đã báo. Làm mượt box hay mờ dần chỉ được dùng cho khung thường, chỉ để xem, không đổi số đếm; số trên màn kết phải khớp `runs/demo/flood_video.log` và `docs/results/flood.md`.

## Nói đúng điều đã đo

- Không nói thiết bị biên "theo kịp" hay "thời gian thực": thời gian Jetson là ước lượng, chưa cấu hình nào đạt 8 khung/giây.
- Ghi rõ trên màn hình cái nào là mô phỏng (chuyến quét Hồ Tây), cái nào là vị trí giả lập (video lũ không có telemetry), cái nào là dữ liệu thật.
- Số người được thấy ở ngưỡng vận hành không phải AP50; số chính thức ở `docs/results/flood.md`.
- Mọi con số trên màn hình đọc được từ `runs/` hoặc `docs/results/`; `python -m showcase.build` tự đối chiếu và dừng nếu lệch.

## Bản quyền và kỹ thuật

- Ảnh và video lũ lấy từ YouTube và báo chí: chỉ chiếu trong buổi bảo vệ, không đưa lên mạng, không đưa vào artifact hay kho công khai; trình chiếu chỉ nghe trên 127.0.0.1.
- Video cho slide ghi H.264 qua `imageio-ffmpeg` (nhóm `dev`), để phát được trong trình duyệt, PowerPoint, Windows; không dùng `mp4v` hay VP9 của OpenCV (VP9 1080p chỉ khoảng 1 khung/giây khi ghi). Dùng mọi khung nguồn, không đổi nhịp bằng bỏ khung (gây giật).
- Mọi phần demo chạy không cần mạng và không cần GPU lúc trình bày (phát lại phát hiện đã tính sẵn); việc cần GPU nằm ở các lệnh `lam-…`, `chuan-bi`.
- Gói `showcase/` và các công cụ `tools/` trên là ngoại lệ khoá mã: chỉ thêm, import từ mã đã khoá chứ không sửa nó; có test không cần mô hình hay dữ liệu.
