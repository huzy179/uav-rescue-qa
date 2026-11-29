# Chương 6. Kết luận

> **Ghi chú bản nháp (xoá khi đưa vào quyển).** Khung 8/11/2026 theo `docs/DAN_Y_LUAN_VAN.md` mục chương 6. Chương này **không đưa số mới**: mỗi câu trả lời tóm từ chương 5, số (nếu có) chép từ bảng của chương 5 kèm số bảng. Chỗ **[CHỜ KHOÁ]** điền sau khi chấm tập ảnh lũ (11–13/11), **[CHỜ #19]** theo quyết định về cách viết đóng góp. Viết lại toàn chương sau khi chương 5 đủ.

## 6.1. Trả lời các câu hỏi nghiên cứu

**Câu hỏi 1: phát hiện người nhỏ trong ảnh UAV vùng lũ chính xác tới mức nào, kỹ thuật nào giúp được bao nhiêu.**

Dữ liệu huấn luyện quyết định nhiều nhất. Tinh chỉnh trên ảnh UAV đô thị (VisDrone) nâng mạnh khả năng thấy người nhỏ; thêm ảnh người dưới nước (AFO) giữ được người bơi mà không mất nhiều ở người nhỏ; trộn thẳng ảnh thảm hoạ ghép người cỡ to (C2A) làm mất người nhỏ (chương 5, mục 5.1.2). Trên ảnh độ phân giải vừa, thay đổi kiến trúc (tầng P2) và cắt ô giúp rất ít so với dữ liệu (mục 5.1.3). Mô hình tinh chỉnh cho người nhỏ lại yếu với người to; trên ảnh 4K có độ cao bay thật, thu nhỏ khung theo độ cao bù được điểm yếu này (mục 5.1.4). Dưới khoảng 6–8 px, không mô hình nào trong luận văn thấy người một cách đáng tin; đây là giới hạn dưới của khâu phát hiện, và cách chữa còn lại là bay thấp hơn, kèm theo tần số xử lý cao hơn vì người ở trong khung ngắn hơn (mục 5.3.1). Trên tập ảnh lũ tự gán nhãn, kết quả trái dự đoán: tinh chỉnh tăng recall người dưới 16 px có ý nghĩa nhưng không tăng AP50, vì báo nhầm nhiều hơn; mô hình gốc giữ AP50 cao nhất (0,269 so với 0,148 của mô hình chính; 0,286 so với 0,233 khi bỏ một khung thiếu nhãn) và mạnh hơn rõ với người to. Thứ hạng trên ảnh lũ giống tập người dưới biển hơn tập đô thị, nên chọn mô hình theo ảnh đô thị là không đủ. Ảnh hưởng riêng của loá, nhoè, vật trôi không đo được trên 188 khung (mục 5.1.1, 5.1.5, 5.1.6).

**Câu hỏi 2: cấu hình nào đạt tần số xử lý cần thiết mà giữ recall cao nhất.**

Trên GPU T4 với TensorRT, nén FP16 nhanh hơn PyTorch 1,833–3,028 lần mà gần như không mất độ chính xác; nén INT8 nhanh thêm ít và nén độ tin cậy xuống, nên với cùng ngưỡng mất một nửa recall vận hành ở người dưới 8 px dù AP gần như giữ (Bảng 5.8a, 5.8b). Cấu hình được chọn là FP16 với thu nhỏ theo độ cao: nằm trên biên Pareto với recall cao nhất, vượt trần 8 khung mỗi giây của câu hỏi 3 trên T4 (Bảng 5.8c). Thu nhỏ theo độ cao vừa tăng độ chính xác vừa giảm số ô từ 32 xuống 6 trên khung 4K; chỗ tốn thời gian nhất sau đó là thu nhỏ khung trên CPU chứ không phải suy luận. Theo ước lượng bằng giả lập thời gian thiết bị, Jetson Orin NX và Orin Nano Super chỉ xử lý được 4 khung mỗi giây khi bay 30–50 m, đúng lúc cần tần số cao nhất (Bảng 5.8d); ở độ cao lớn, 2 khung mỗi giây đã đủ cho mọi thiết bị.

**Câu hỏi 3: hệ thống báo nhầm, bỏ sót bao nhiêu, cảnh báo tới trạm sau bao lâu; cách xác nhận nào chịu được sai số GPS và chuyển động camera.**

Khi chỉ xử lý vài khung mỗi giây, gom phát hiện theo toạ độ mặt đất bền hơn theo dõi trên ảnh, cả trên ba đoạn video thật có telemetry lẫn trong mô phỏng có nhiễu GPS; bù chuyển động camera bằng telemetry chỉ cứu được theo dõi trên ảnh khi GPS rất ổn định giữa hai khung (mục 5.3.2). Không có một tần số đủ cho mọi độ cao; tính tần số từ độ cao và vận tốc giảm bỏ sót khi bay thấp và giảm tính toán khi bay cao (mục 5.3.1). Vùng tìm 95% chứa người thật khi GPS không tệ hơn giả định; lấy độ chính xác GPS do bộ thu báo giữ được điều đó khi GPS kém đi giữa chuyến, và tự hiệu chỉnh lệch la bàn giảm tách nhầm khi bay cao (mục 5.3.3, mô phỏng). Hàng đợi gửi kèm thăm dò đường truyền không làm mất cảnh báo nào trong mọi kịch bản mất gói, mất sóng, kể cả mất theo cụm; phần trễ còn lại là chính độ dài khoảng mất sóng (mục 5.3.4, mô phỏng). Gộp ở trạm giảm cảnh báo lặp mà không bỏ cảnh báo nào (mục 5.3.5). Phần lớn kết quả câu hỏi 3 là mô phỏng; phần trên video thật dựa vào ba đoạn SeaDronesSee.

**Luận điểm xuyên suốt.** Dữ liệu bay sẵn có của UAV giúp ở cả ba khâu: chọn cỡ ảnh khi phát hiện, giảm khối lượng tính trên thiết bị biên (số ô từ 32 xuống 6 trên khung 4K), và xác nhận người khi chỉ xử lý vài khung mỗi giây (mục 5.4). Cũng chính sự phụ thuộc này là điểm yếu: telemetry kém hoặc không có, như tập ảnh lũ, thì các lợi ích đó giảm hoặc mất.

## 6.2. Đóng góp

[CHỜ #19: viết theo cách trình bày cô duyệt; bản hiện tại theo chương 1, mục 1.4.]

1. Tập đánh giá ảnh lũ từ UAV tự gán nhãn và cách đánh giá theo cỡ người, khoảng tin cậy theo video. 188 khung từ 9 nguồn, 509 người (88 dưới 8 px, 205 từ 8 đến 16 px), khoá bằng mã băm trước khi chạy mô hình.
2. Thu nhỏ khung theo độ cao bay trong pipeline thiết bị biên, đo cùng lúc độ chính xác theo cỡ người và khối lượng tính (hướng đã có công trình trước, chương 2, mục 2.2).
3. Phân tích và đo xác nhận theo toạ độ mặt đất so với theo dõi trên ảnh khi xử lý ít khung, cho bài toán cứu nạn.

Kèm theo: hệ thống hoàn chỉnh từ video tới bản đồ, các công cụ giả lập chuyến bay, mạng và thời gian thiết bị, mã nguồn mở có kiểm thử.

## 6.3. Giới hạn

- **Dữ liệu lũ nhỏ.** Tập ảnh lũ có 188 khung từ 9 nguồn, khoảng tin cậy theo nguồn nên rộng; video lũ công khai không có độ cao bay, nên thu nhỏ theo độ cao không đánh giá được trên cảnh lũ.
- **Nhãn tập lũ do một người gán, có lỗi đã biết.** Một khung có đám đông nhìn rõ nhưng không có nhãn, phát hiện sau khi khoá; không sửa, báo kèm phân tích độ nhạy bỏ khung đó (mục 5.1.1). Không làm lần gán lại theo kế hoạch; chỉ có hai lần gán cùng ngày trên 37 khung, 58 trên 72 người khớp, thẻ loá và vật trôi khớp kém. Không có vùng bỏ qua nào; một nguồn chiếm gần một nửa số người.
- **Không bay thật, không có thiết bị biên.** Tốc độ đo trên GPU T4 và chỉ so tương đối; thiết bị yếu là ước lượng từ giả lập. Khâu xác nhận, định vị, gửi phần lớn đánh giá bằng mô phỏng; phần trên video thật gồm ba đoạn biển, drone gần như đứng yên hoặc camera nghiêng.
- **Mô phỏng có thể bỏ qua đúng hiện tượng quyết định kết quả.** Ví dụ ở mục 5.3.5: cách đếm người theo nhóm tốt hơn trong mô phỏng nhưng kém hơn trên video thật, vì mô phỏng không có hiện tượng một người tách thành nhiều cụm khi GPS trôi.
- **Một seed** cho phần lớn thí nghiệm huấn luyện; không có đối chứng đời mô hình (thí nghiệm YOLO11 bị cắt).
- **Giả định hình học:** camera nhìn thẳng xuống, mặt nước phẳng, ống kính không méo; phép chiếu theo góc gimbal đã có nhưng chưa ổn định hơn trên video thật.
- **Giấy phép dữ liệu:** video lũ có bản quyền nên chỉ công bố nhãn và nguồn; giấy phép của AFO cần kiểm tra lại trước khi phát hành mô hình.

## 6.4. Hướng phát triển

- Đo trên thiết bị Jetson thật, gồm điện năng và giảm xung khi nóng; hiệu chỉnh lại giả lập thời gian thiết bị bằng số đo đó.
- Mở rộng tập ảnh lũ, nhất là video có telemetry để đánh giá thu nhỏ theo độ cao trên cảnh lũ.
- Giảm báo nhầm của mô hình tinh chỉnh trên ảnh lũ (nguyên nhân chính khiến AP50 không tăng dù recall người nhỏ tăng): chọn ngưỡng tin cậy cho cảnh lũ trên một tập lũ riêng có nhãn, hoặc thêm ảnh lũ không có người vào dữ liệu huấn luyện làm mẫu âm.
- Đo đổi cỡ khung trên GPU trên chính thiết bị biên (đã cài và thử sơ bộ trên máy cá nhân, mục 5.2.1), hoặc giải mã video ở độ phân giải thấp hơn khi bay thấp, vì đây là khâu chậm nhất của cấu hình được chọn và là chỗ thiết bị yếu thiếu sức (mục 5.2).
- Nếu cần INT8: chọn ngưỡng tin cậy riêng cho mô hình nén trên tập val và hiệu chỉnh INT8 với ảnh có nước.
- Ảnh nhiệt kết hợp ảnh màu cho ban đêm và người bị che khuất.
- Nhiều UAV phối hợp, chia vùng quét; xếp ưu tiên sự cố theo mức nguy cấp.
- Các mục "Đề xuất" còn lại của `docs/CAI_TIEN.md` (ví dụ đọc độ chính xác GPS từ log bay thật). Hai hướng giảm tính toán đã thử và bỏ: đầu ra không cần NMS của YOLO26 (mất recall, không nhanh hơn trên PyTorch) và dùng lại kết quả ô không đổi khi UAV đứng yên (mất recall vì người bơi vẫn cử động).
