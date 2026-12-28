# Tờ nhắc thuyết trình (một trang)

In ra cầm khi tập và khi trình bày bộ slide tiếng Anh (`FloodEye_defence_EN.pptx`). Mỗi dòng một slide: phút bắt đầu (cộng dồn theo giờ ghi trong `THUYET_TRINH_EN.md`, demo tính 5 phút), ý chính, câu mở bằng tiếng Anh, và số đọc to; câu in nghiêng là câu chuyển sang phần sau. Số viết như trên slide tiếng Anh (dấu chấm thập phân), khác quy ước dấu phẩy của tài liệu tiếng Việt. Lời đầy đủ: `THUYET_TRINH_EN.md`, bản Việt `THUYET_TRINH.md`. Dự phòng: slide 29 (Bảng 7.1), slide 30 (Bảng 7.5). Thiếu giờ: bỏ 15, rồi 22, rồi 24.

| Slide | Phút | Ý chính | Câu mở | Số đọc to |
|---|---|---|---|---|
| 1 | 0:00 | Mở đầu | Good morning. My name is Mai Tran Huy. |  |
| 2 | 0:20 | Người chỉ vài pixel | Let me start with a single frame. | 88 of 509 below 8 px |
| 3 | 1:00 | Ba câu hỏi, một luận điểm | Those three constraints lead to three questions. |  |
| 4 | 1:30 | Cả hệ thống | Here is the whole system. | alerts only, never video |
| 5 | 2:10 | Dữ liệu, tập lũ đã khoá | A word on data. → *Now, the first question.* | 188 frames, 509 people |
| 6 | 2:40 | Ba chỗ tác động | Question one: how to see more small people. |  |
| 7 | 3:10 | Tinh chỉnh | The first step is data. | 0.167 → 0.554 |
| 8 | 3:45 | Đánh đổi trên ảnh lũ | On flood video, there is a price. | recall 0.057 → 0.182; precision 0.615 → 0.287 |
| 9 | 4:25 | Cửa sổ cỡ | Each model sees well only within a size window. | 6–45 px / 45 px up / below 4 px |
| 10 | 5:00 | Chia ô | The first way is tiling. | +0.051; precision 0.065 |
| 11 | 5:30 | Thu nhỏ theo độ cao | Use altitude to shrink the frame just enough. | 42 → 10 px; AP50 0.235 → 0.531 (seed tốt nhất; 3 seed TB 0.4631) |
| 12 | 6:10 | Ghép hai mô hình | But flood videos have no altitude. | 0.1482 → 0.1681 |
| 13 | 6:40 | Tăng cường lúc suy luận | What helps most is looking several times. | 0.148 → 0.177; 89.47 vs 15.86 ms |
| 14 | 7:10 | Thêm người nhỏ khi huấn luyện | I also tried adding small people to training. | 0.083 → 0.288; 0.1619 → 0.3618 |
| 15 | 7:45 | Sáu cách không giúp | The six remaining ideas did not help. |  |
| 16 | 8:15 | 12 thử, 3 giúp | Twelve tried, three help. → *We can see people; the next question is whether it is fast enough.* |  |
| 17 | 8:40 | Tốc độ trên T4 | Question two, speed. | 1.833–3.028×; 0.217 → 0.108; 11.58 frames/s |
| 18 | 9:20 | Thiết bị yếu (ước lượng) | What about weaker devices? | 4 of 8 frames/s |
| 19 | 9:55 | Tốc độ theo độ cao | Use frames where they matter. → *Detection is fast enough; the last question is getting alerts to the ground correctly.* | 0.567 → 0.033; 71.7 vs 120 |
| 20 | 10:30 | Pixel ra mặt đất, vùng 95% | Question three, the system. | 0.278 inside 1σ; all inside 95% |
| 21 | 11:05 | Xác nhận trên mặt đất | I confirm on the ground, not in the image. | 12 vs 2 of 19 |
| 22 | 11:45 | Hàng đợi gửi | Sending alerts over a patchy link. | 48.0 → 17.333 s; 0 lost |
| 23 | 12:15 | Trạm gộp sự cố | Alerts are merged into incidents. | 37 → 19 |
| 24 | 12:45 | Dải bay | The size window also gives flight rules. → *Let me sum up.* | 24–120 m; 76–120 m; 52.8 m |
| 25 | 13:15 | Trả lời ba câu | Answers to the three questions. |  |
| 26 | 13:45 | Đóng góp, giới hạn | The main contributions are three. → *Now, the demonstration.* |  |
| 27 | 14:20 | Demo: màn 0, 1, 9, 10, 6, 5, 8; hỏi trước; mời bấm ở màn 1, 6, 5 | Phím F. *The slides were mostly numbers; for these five minutes, I would like you to try it yourselves.* | khoảng 5 phút |
| 28 | 19:20 | Cảm ơn | Thank you. I welcome your questions. |  |

Hết slide 26 ở phút 14:20; hết demo ở phút 19:20. Ba điều không nói: thiết bị biên "keeps up" hay "real time"; mô phỏng như đo thật; tốc độ Jetson như số đo.
