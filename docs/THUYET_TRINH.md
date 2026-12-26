# Lời thuyết trình bảo vệ (tiếng Việt)

Dùng cùng `runs/slides/FloodEye_defence_VI.pptx` (bản tiếng Việt để chuẩn bị). Bản trình chiếu trước hội đồng là `FloodEye_defence_EN.pptx`, cùng thứ tự slide, lời nói tiếng Anh ở `THUYET_TRINH_EN.md`. Tổng 30 slide: 28 slide chính (slide 27 là demo, slide 28 cảm ơn) và 2 slide dự phòng (29, 30). Khoảng 20 phút: slide khoảng 15 phút, demo khoảng 5 phút. Mỗi mục `## Slide N` dưới đây được `runs/slides/build_deck.js` chép vào ghi chú người nói của bản tiếng Việt (sửa ở đây rồi dựng lại slide).

Cách đọc: mỗi slide một thông điệp, chính là tiêu đề. Lời nói đi theo thứ tự trên màn, từ trái sang phải, từ trên xuống; chỉ dẫn trong ngoặc vuông, "[chỉ vào …]" là chỗ đưa tay hay con trỏ. Mỗi slide nói 3–5 câu, câu đầu nhắc lại tiêu đề. Số chép từ quyển (`docs/thesis/`, chương 4, 7) và `docs/DEMO_BAO_VE.md`, dấu phẩy thập phân như tài liệu tiếng Việt. Ba điều không nói: thiết bị biên "theo kịp" hay "thời gian thực"; kết quả mô phỏng như đo thật; thời gian Jetson như số đo.

Mạch: bài toán (slide 2–5), câu hỏi 1, kỹ thuật cho người nhỏ (6–16), câu hỏi 2, tốc độ (17–19), câu hỏi 3, hệ thống (20–24), kết luận (25–26), demo (27). Góc phải mỗi slide có nhãn phần đang nói.

Thiếu giờ: bỏ slide 15 (nói một câu ở slide 16: "sáu cách màu xám không giúp"), rồi slide 22, rồi slide 24; trong demo bỏ màn 10, rồi màn 1. Slide 29–30 là dự phòng: không chiếu, chỉ mở khi được hỏi (trong PowerPoint gõ số slide rồi Enter để nhảy tới).

## Slide 1

[0:20] Em chào thầy cô. Em là Mai Trần Huy. Đề tài của em là phát hiện người kích thước nhỏ từ ảnh UAV vùng ngập lụt, chạy trên thiết bị biên. Em trình bày khoảng mười lăm phút, rồi demo khoảng năm phút.

## Slide 2

[0:45] Vấn đề đầu tiên: trong video lũ, một người chỉ vài pixel.
[Chỉ vào khung bên trái.] Đây là một khung 4K; người ở chỗ vòng đỏ. [Chỉ vào ô phóng to.] Phóng to lên, người đó chỉ còn khoảng 8 nhân 8 pixel.
[Chỉ vào ba dòng dưới.] Bài toán có ba ràng buộc. Trong tập test lũ của em, 88 trên 509 người nhỏ hơn 8 pixel. Máy tính trên UAV yếu. Và đường truyền về trạm có thể mất hàng chục giây.

## Slide 3

[0:35] Từ ba ràng buộc đó, em đặt ba câu hỏi.
[Chỉ lần lượt ba thẻ.] Một: kỹ thuật nào tìm thêm được người nhỏ. Hai: cấu hình nào đủ nhanh trên UAV. Ba: cảnh báo về trạm đúng thế nào, dù GPS sai số và mất mạng.
[Chỉ vào dải dưới.] Luận điểm chung: dữ liệu bay mà UAV đã có sẵn, gồm độ cao, GPS và hướng bay, giúp được cả ba câu.

## Slide 4

[0:45] Đây là cả hệ thống: UAV phát hiện và xác nhận, chỉ gửi cảnh báo.
[Chỉ hàng trên, trái sang phải.] Camera và dữ liệu bay đi vào bộ phát hiện người; vị trí pixel được đổi ra toạ độ mặt đất; người được xác nhận qua nhiều khung; cảnh báo ghi vào hàng đợi trên đĩa. Dưới mỗi khối là slide nói về khối đó.
[Chỉ mũi tên đỏ.] Đường truyền chập chờn nên chỉ gửi cảnh báo, không gửi video.
[Chỉ hàng dưới.] Trạm nhận, gộp thành sự cố, và hiện trên bản đồ điều phối.

## Slide 5

[0:35] Em huấn luyện trên bộ công khai và kiểm tra trên một tập lũ đã khoá.
[Chỉ thẻ trái.] Tập test lũ do em gán nhãn: 188 khung từ 9 video, 509 người, 88 người dưới 8 pixel. Tập này khoá bằng mã băm trước khi chạy mô hình nào, và em không chọn tham số nào trên nó.
[Chỉ ba thẻ phải.] VisDrone và AFO dùng để huấn luyện; SeaDronesSee dùng để đánh giá vì có ảnh 4K kèm độ cao thật.
Ảnh lũ có bản quyền nên chỉ xuất hiện trong phần demo.

## Slide 6

[0:30] Câu hỏi 1. Một kỹ thuật có thể giúp người nhỏ ở ba chỗ.
[Chỉ ba cột lần lượt.] Trước mạng: đổi điểm ảnh, như chia ô hay thu nhỏ. Trong mạng: kiến trúc và dữ liệu huấn luyện. Sau mạng: cách gộp hộp và số lần nhìn.
[Chỉ các ô xanh đậm.] Ba ô đậm là luồng chính của hệ thống. Các ô còn lại em đều thử, mỗi cách có quy tắc quyết định viết trước khi đo. Kết quả ở slide 16.

## Slide 7

[0:40] Bắt đầu từ mô hình: đúng dữ liệu thì mô hình học được người nhỏ.
[Chỉ thẻ trái.] Mô hình gốc YOLO26s huấn luyện trên COCO: AP50 dưới 8 pixel trên VisDrone val là 0,167. [Thẻ giữa.] Tinh chỉnh trên VisDrone: lên 0,554. [Thẻ phải.] Thêm AFO, ảnh người dưới nước, ra mô hình chính: AP50 0,568 trên AFO test.
[Chỉ dải dưới.] Thêm C2A, ảnh dán người cỡ lớn, lại làm người nhỏ kém đi, nên em không dùng.

## Slide 8

[0:45] Nhưng trên video lũ có đánh đổi: thấy thêm người nhỏ, mà báo nhầm nhiều hơn.
[Chỉ cặp cột đầu.] Recall dưới 8 pixel tăng từ 0,057 lên 0,182. [Chỉ cặp cột precision.] Nhưng precision giảm từ 0,615 xuống 0,287, nên AP50 mọi cỡ giảm.
[Chỉ ý thứ ba.] Tập lũ giống ảnh biển hơn ảnh đô thị. Bài học: tinh chỉnh kéo mô hình về người nhỏ, nhưng báo nhầm trên ảnh lũ vẫn còn. Số đầy đủ ở slide dự phòng 29.

## Slide 9

[0:40] Vì sao vậy? Mỗi mô hình chỉ thấy tốt trong một cửa sổ cỡ.
[Chỉ trục ngang.] Trục ngang là cỡ người ở đầu vào mạng, không phải trong ảnh gốc. [Chỉ đường đỏ.] Mô hình chính thấy tốt từ 6 đến 45 pixel. [Chỉ đường xanh.] Mô hình gốc thấy tốt từ 45 đến 256 pixel. Dưới 4 pixel thì không ai được thấy.
Vậy việc cần làm là giữ người nằm trong cửa sổ. Ba slide tiếp là ba cách làm điều đó.

## Slide 10

[0:35] Cách thứ nhất: chia ô theo lô, giữ pixel gốc.
[Chỉ lưới.] Thu khung 4K về 640 pixel làm người nhỏ đi sáu lần. Chia thành 32 ô 640 pixel, chồng nhau 20 phần trăm, thì người giữ nguyên cỡ. Cả 32 ô chạy chung một lô, nhanh trên GPU với TensorRT; hộp bị mép ô cắt được nối lại.
[Chỉ hai số.] Recall trên tập lũ tăng 0,051. Nhưng ở khung 4K bay thấp, precision chỉ còn 0,065: người to bị cắt và báo nhầm nhiều. Slide sau sửa điều này.

## Slide 11

[0:50] Cách thứ hai: thu nhỏ theo độ cao, đưa người về khoảng 10 pixel.
[Chỉ hình trái.] Ở 30 mét, người dự kiến khoảng 42 pixel và cần 32 ô. Thu khung nhỏ 4,2 lần thì người còn khoảng 10 pixel và chỉ cần 2 ô.
[Chỉ thẻ công thức.] Cỡ dự kiến tính từ độ cao và tiêu cự; không bao giờ phóng to; định vị vẫn dùng pixel gốc.
[Chỉ số bên phải.] AP50 của mô hình chính trên SeaDronesSee 4K tăng từ 0,235 lên 0,531, số ô từ 32 xuống 6 ở khoảng 40 mét. Mô hình gốc không được lợi, vì cách này sửa đúng điểm yếu của mô hình tinh chỉnh. Ý tưởng đã có trước; phần của em là tính từng khung từ dữ liệu bay và đo theo cỡ, theo tốc độ.

## Slide 12

[0:35] Video lũ không có độ cao thì sao? Ghép hai mô hình theo cỡ hộp.
[Chỉ trục.] Chạy cả hai mô hình; hộp nhỏ hơn 45 pixel lấy từ mô hình chính, hộp lớn hơn lấy từ mô hình gốc. 45 pixel là chỗ hai đường ở slide 9 cắt nhau, chọn trên SeaDronesSee.
[Chỉ số.] AP50 tập lũ tăng từ 0,1482 lên 0,1681, có ý nghĩa, nhưng mô hình gốc một mình vẫn cao hơn, 0,2688. Hai lượt suy luận mỗi khung nên đây là tuỳ chọn cho trạm.

## Slide 13

[0:35] Cách giúp nhiều nhất trên tập lũ: tăng cường lúc suy luận, nhìn bốn lần rồi gộp.
[Chỉ bốn lượt.] Ảnh gốc, lật ngang, phóng to 1600 pixel, và lật cùng phóng to. Lượt phóng to cho người nhỏ thêm pixel.
[Chỉ thẻ cam.] Các hộp chồng nhau được lấy trung bình theo độ tin cậy bằng weighted NMS, thay vì giữ một hộp.
[Chỉ ba số.] AP50 tập lũ từ 0,148 lên 0,177, có ý nghĩa; weighted NMS thêm 0,0159 trên VisDrone. Nhưng 89,47 so với 15,86 mili giây mỗi ảnh: quá chậm cho UAV, nên đề xuất cho trạm.

## Slide 14

[0:40] Thêm người nhỏ khi huấn luyện: người tạo ra thất bại, người thật thì giúp.
[Thẻ trái.] Ghép ảnh người bơi thu nhỏ: −0,0165 trên SeaDronesSee, không có ý nghĩa. [Thẻ giữa.] Dán người nhỏ lên khung lũ trống: báo nhầm từ 0,083 lên 0,288 hộp mỗi khung trống. [Thẻ phải.] Thêm 1.000 ảnh cứu nạn thật từ HERIDAL và WiSARD: AP50 trên chuyến bay để riêng từ 0,1619 lên 0,3618.
Mỗi cách so với nhánh đối chứng huấn luyện y hệt. Cách cuối là ứng viên, vì mới một seed. Người tạo ra dạy mô hình cách tạo, không dạy người.

## Slide 15

[0:35] Sáu ý tưởng còn lại không giúp, mỗi cái một lý do.
[Đi theo hàng.] Đầu P2 tăng rất ít so với dữ liệu tốt hơn. Tăng sáng làm mất người nhỏ, mà người bị sót không nằm ở vùng tối. Chọn mô hình theo độ cao gần như luôn chọn mô hình chính. Hợp mọi hộp tăng recall nhưng precision giảm mạnh. Gộp nhiều khung không giúp, vì người bị sót thường vẫn bị sót ở khung sau. Nhìn lại ảnh cắt bỏ được báo nhầm, nhưng bỏ cả người thật.
Số của từng cách ở slide dự phòng 30.

## Slide 16

[0:25] Tóm lại câu hỏi 1: mười hai cách đã thử, ba cách giúp.
[Chỉ ô xanh lá.] Ghép hai mô hình theo cỡ, tăng cường lúc suy luận kèm weighted NMS: tuỳ chọn cho trạm. [Chỉ ô cam.] Ảnh cứu nạn thật: ứng viên. [Chỉ ô xám.] Còn lại không giúp. Luồng chính vẫn là tinh chỉnh, chia ô và thu nhỏ theo độ cao.

## Slide 17

[0:45] Câu hỏi 2, tốc độ. Cấu hình chọn là FP16 cùng thu nhỏ: đủ nhanh và recall cao nhất.
[Chỉ ba nhóm cột.] Đây là số khung mỗi giây ở p95 của cả luồng, trên Tesla T4 với khung 4K, cho ảnh nguyên, chia ô, và thu nhỏ. Chia ô 32 ô thì chậm nhất.
[Chỉ số trên phải.] TensorRT FP16 nhanh hơn PyTorch 1,833 đến 3,028 lần, gần như không mất độ chính xác. INT8 nhanh hơn chút nữa, nhưng recall dưới 8 pixel giảm từ 0,217 còn 0,108 ở cùng ngưỡng.
[Chỉ thẻ xanh.] Nên em chọn FP16 cùng thu nhỏ: 11,58 khung mỗi giây, recall 0,580. Em không có Jetson; T4 chỉ cho thứ hạng tương đối.

## Slide 18

[0:35] Trên thiết bị yếu, thiếu tốc độ đúng lúc bay thấp.
[Chỉ cột.] Mô phỏng 60 giây ở 30 mét, yêu cầu 480 khung. T4 và AGX Orin xử lý đủ; Orin NX và Orin Nano Super chỉ được 240, tức 4 trên 8 khung mỗi giây. Tỉ lệ bỏ sót ở 30 mét trên các thiết bị này là 0,067.
[Chỉ dòng dưới.] Chặng chậm nhất là thu nhỏ khung 4K trên CPU, 46,28 mili giây, lâu hơn cả suy luận.
Đây là mô phỏng với hồ sơ Jetson ước lượng; chưa cấu hình nào đạt 8 khung mỗi giây trên chúng khi bay thấp.

## Slide 19

[0:35] Vậy UAV xử lý khung ở chỗ cần: tốc độ theo độ cao.
[Chỉ các bước.] Bay thấp thì người đi qua khung nhanh, được thấy ít lần, mà cảnh báo cần 3 lần thấy. Nên tốc độ được tính lại từ độ cao và vận tốc sau mỗi khung.
[Chỉ cặp cột 30 mét.] Ở 30 mét, cố định 2 khung mỗi giây bỏ sót 0,567; thích nghi chỉ 0,033. [Chỉ số dưới.] Ở 120 mét, chỉ cần 71,7 thay vì 120 khung trong 60 giây, vẫn không bỏ sót. Mô phỏng coi các khung độc lập nên lạc quan.

## Slide 20

[0:40] Câu hỏi 3, hệ thống. Từ pixel ra vị trí mặt đất, kèm vùng tìm kiếm 95%.
[Chỉ hình trái.] Độ lệch pixel nhân độ cao chia tiêu cự ra mét, xoay theo hướng bay ra bắc và đông.
[Chỉ vòng tròn.] Với GPS sai số 3 mét, chỉ 0,278 số người nằm trong vòng 1σ, nên em không báo một điểm. Em báo vùng 95%: 1,000 số người nằm trong vùng đó.
[Chỉ số dưới.] La bàn lệch làm một người tách nhầm; tự hiệu chỉnh giảm từ 5,333 xuống 0,333. Mô phỏng ở 50 mét, giả định mặt nước phẳng.

## Slide 21

[0:40] Xác nhận người trên mặt đất, không phải trong ảnh.
[Chỉ thẻ trái.] Ở 2 khung mỗi giây, cùng một người dời khoảng 254 pixel giữa hai khung, mà hộp chỉ khoảng 25 pixel: hai hộp không chồng nhau, nên bộ bám trong ảnh mất dấu.
[Chỉ thẻ giữa.] Em đổi ra mặt đất: 3 lần thấy trong 3 mét và 5 giây thì thành một cảnh báo.
[Chỉ số.] Ở 2 khung mỗi giây, cách này cảnh báo được 12 trên 19 người, ByteTrack 2. Nhưng ở 10 khung mỗi giây ByteTrack sạch hơn: 44 so với 2 cảnh báo nhầm. Lựa chọn tuỳ UAV xử lý được bao nhiêu khung.

## Slide 22

[0:30] Hàng đợi gửi kèm dò đường truyền: không mất cảnh báo.
[Chỉ các bước.] Mọi cảnh báo ghi xuống đĩa trước khi gửi. Toạ độ đi trước, ảnh cắt đi sau. Im lặng 2 giây thì thử gửi tin cũ nhất; qua được thì gửi hết.
[Chỉ biểu đồ.] Khi mất mạng 20 đến 35 giây, độ trễ lớn nhất giảm từ 48,0 xuống 17,333 giây. Và không cảnh báo nào mất, ở mọi kịch bản. Đây là mô phỏng.

## Slide 23

[0:30] Ở trạm, cảnh báo được gộp thành sự cố có xếp hạng.
[Chỉ ảnh.] Đây là màn điều phối trong một chuyến bay giả lập, mất mạng từ giây 60 đến 90.
[Chỉ số.] Trên SeaDronesSee v21, 37 cảnh báo gộp thành 19 sự cố, không bỏ cái nào. [Chỉ danh sách.] Ưu tiên có giải thích từng phần: người trực gắn nhãn dưới nước được cộng 3, rồi độ tin cậy, số UAV cùng thấy, và thời gian chờ tới cộng 2. Trọng số cố định, vì chưa có dữ liệu cứu nạn thật để học.

## Slide 24

[0:30] Cuối cùng, cửa sổ cỡ cho ra một dải bay an toàn.
[Chỉ các thanh.] Cận dưới là chướng ngại cộng biên 10 mét; cận trên là trần 120 mét. Qua đường điện phân phối thì bay 24 đến 120 mét; qua cột 500 kV thì 76 đến 120 mét.
[Chỉ dải dưới.] Nếu chạy ảnh nguyên 1280 pixel, với mọi camera trần chỉ 52,8 mét: camera 4K chỉ có ích khi chia ô. Đây là phép tính, chưa bay thử.

## Slide 25

[0:35] Trả lời ba câu hỏi.
[Câu 1.] Dữ liệu và cỡ ở đầu vào mạng quan trọng nhất. Mười hai kỹ thuật thêm, ba cách giúp; dưới 8 pixel chưa cách nào tin cậy.
[Câu 2.] TensorRT FP16 cùng thu nhỏ theo độ cao. Tốc độ Jetson là ước lượng; thiết bị yếu thiếu khi bay thấp.
[Câu 3.] Gom trên mặt đất khi ít khung, báo vùng tìm 95%, và hàng đợi không mất cảnh báo.

## Slide 26

[0:35] Đóng góp và giới hạn.
[Thẻ trái.] Ba đóng góp: tập test lũ đã khoá và cách đánh giá theo cỡ người; phát hiện theo cỡ với mười hai kỹ thuật thử bằng quy tắc cố định; và xác nhận trên mặt đất khi ít khung. Kèm một hệ thống trọn vẹn có bộ mô phỏng.
[Thẻ phải.] Giới hạn là có thật: tập lũ nhỏ, một người gán nhãn, video lũ không có độ cao; chưa bay thật, không có Jetson; phần lớn câu 3 từ mô phỏng.
[Dải dưới.] Tiếp theo: Jetson thật, video lũ có dữ liệu bay, ảnh cứu nạn đủ ba seed, và trạm nhìn lại có tăng cường. Bây giờ em xin demo.

## Slide 27

[Chuyển sang màn trình chiếu `http://127.0.0.1:8600`, phím F toàn màn hình. Mạch: màn 0, 1, 9, 10, 6, 5, 8 (màn 7 Giới hạn mở bằng phím 7 nếu còn giờ, vì slide 26 đã nói giới hạn); phím → sang màn tiếp, phím cách là hành động chính. Thao tác chi tiết ở `docs/DEMO_BAO_VE.md`.]

[Màn 0, khoảng 0:35. Im vài giây, rồi phím cách.] Đây là một người. Chỉ 7,9 nhân 14,1 pixel trên ảnh UAV. Người này có diện tích nhãn trung vị trong khung, em không chọn tay. [Phím cách: máy quay lùi ra.]

[Màn 1, khoảng 1:00. Phím cách, mời một thầy cô bấm 20 giây.] Thầy cô thử bấm vào mọi người mà thầy cô tìm thấy. [Hết giờ, bấm Mô hình gốc, rồi Đã tinh chỉnh.] Khung này có 69 người có nhãn. Mô hình gốc thấy 11. Mô hình đã tinh chỉnh thấy 27, nhưng 42 box của nó không khớp nhãn nào. Nhãn do một người gán, và có người thấy rõ mà chưa có nhãn.

[Màn 9, khoảng 1:00. Phím cách: video chạy, tự dừng ở khung 300.] Đây là video lũ thật, 21 giây, không cắt ghép, không có telemetry. Thầy cô thấy bao nhiêu người? [Phím cách: lớp mô hình hiện.] Có 21 người; máy thấy 5. [Phím cách: chạy tiếp, dừng ở khung 600.] Khung này có 67 người; máy thấy 19, bỏ sót 48. Trong 67 người này, 48 người dưới 16 pixel. [Phím cách: màn kết.] Trên các khung đã gán nhãn của video: thấy 48 trên 241 người, báo nhầm 19, ở ngưỡng vận hành. Đây không phải AP50.

[Màn 10 Thước pixel, khoảng 0:50. Phím cách: người thu nhỏ dần, mỗi mức gần 2 giây; phím cách lần nữa để dừng.] Đây là cùng một người trong ảnh SeaDronesSee, chọn theo nhãn chứ không theo kết quả. Em thu nhỏ cả khung, giống như bay cao dần; góc phải ghi khung đã thu nhỏ bao nhiêu lần. Mô hình chạy thật ở từng mức. [Ở 16 px.] Mô hình gốc mất người này từ 16 pixel; mô hình chính vẫn thấy. [Tới 4 px.] Ở 4 pixel người này vẫn được thấy, nhưng đó chỉ là một người. Đường cong bên phải là số đo trên nhiều người: ở cỡ 4 đến 6 pixel, trên SeaDronesSee chỉ khoảng một phần tư được thấy, trên ảnh lũ còn ít hơn nhiều. Đó là lý do em nói dưới 8 pixel thì không dùng được.

[Màn 6, khoảng 1:15. Khi bản đồ có vài điểm, phím cách cắt sóng; chờ vài cảnh báo kẹt; phím cách nối lại.] Bây giờ em cắt sóng. Cảnh báo dồn lại trong hàng đợi trên UAV. [Nối lại.] Các điểm vàng là cảnh báo được gửi bù. Không cảnh báo nào mất. Lưu ý 37 cảnh báo không phải 37 người: 12 người, 13 cảnh báo nhầm, 12 cảnh báo lặp. Đường truyền ở đây là công tắc giả lập, nhưng hàng đợi là mã thật chạy trên UAV.

[Màn 5, khoảng 0:50. Mời một thầy cô khác chọn ảnh cần cử thuyền, 20 giây.] Bây giờ thầy cô là chỉ huy cứu hộ. Thầy cô sẽ cử thuyền tới cảnh báo nào? Đây là 12 cảnh báo đầu tiên theo thời gian, không chọn: 7 người, 1 cảnh báo lặp, 4 cảnh báo nhầm. Đó là lý do mỗi cảnh báo kèm một ảnh cắt nhỏ. Luận văn chưa đo người điều phối phân loại đúng được bao nhiêu.

[Màn 7, ngoài mạch, chỉ khi còn giờ: phím 7. Đọc từng dòng.] Trước khi thầy cô hỏi, đây là những giới hạn của đề tài. [Đọc các dòng trên màn.]

[Màn 8, khoảng 0:30. Để chạy 12 giây, im lặng ở câu cuối.] Mô hình gốc bỏ sót người mà ta thấy lúc mở đầu; sau tinh chỉnh thì mô hình thấy. Nhưng 42 người trong ảnh này vẫn chưa được thấy. Đó là việc tiếp theo.

[Quay về PowerPoint, sang slide 28.]

## Slide 28

[0:15] Em xin cảm ơn thầy cô. Mỗi câu hỏi một ý: dữ liệu và cỡ ở đầu vào mạng quan trọng nhất, mười hai kỹ thuật thêm thì ba cách giúp; FP16 cùng thu nhỏ theo độ cao, tốc độ Jetson mới là ước lượng; và gom trên mặt đất khi ít khung, cùng hàng đợi không mất cảnh báo. Em xin lắng nghe câu hỏi của hội đồng.
[Để slide này trong lúc hỏi đáp; câu hỏi dễ gặp ở `docs/DEMO_BAO_VE.md`.]

## Slide 29

[Dự phòng. Mở khi được hỏi số cụ thể trên tập lũ.] Đọc hai dòng mô hình gốc và mô hình chính. Nhấn mạnh: khoảng tin cậy rộng vì chỉ có 9 nguồn; tinh chỉnh tăng recall ở nhóm dưới 16 pixel, còn AP50 thì mô hình gốc cao nhất.

## Slide 30

[Dự phòng. Mở khi được hỏi "còn kỹ thuật nào khác" hay số của một kỹ thuật.] Mỗi dòng một kỹ thuật, chạy ở đâu, một số và quyết định. Ba dòng không phải "Không dùng": ghép hai mô hình, tăng cường lúc suy luận kèm weighted NMS (tuỳ chọn cho trạm), và ảnh cứu nạn thật (ứng viên, một seed).

## Hỏi đáp dự kiến

Trả lời ngắn trước, rồi mở slide dự phòng nếu cần. Bảng câu hỏi gốc và nguồn ở `docs/DEMO_BAO_VE.md` (mục "Câu hỏi dễ gặp").

**Không có Jetson thì sao gọi là thiết bị biên?**
Em đo trên GPU T4 và chỉ dùng để so thứ hạng giữa các cấu hình. Thời gian trên Jetson là ước lượng từ mô phỏng thời gian, có ghi rõ giả định và đặt ở bảng riêng. Em không khẳng định thiết bị biên theo kịp; đo trên Jetson thật là việc đầu tiên trong hướng phát triển. [Slide 18]

**Người bao nhiêu pixel thì máy thấy ổn định?**
Tính theo pixel mạng thực sự thấy: dưới 8 pixel thì không dùng được; trên ảnh lũ tốt nhất ở 11 đến 32 pixel, recall 0,319 đến 0,379; trên SeaDronesSee thu nhỏ có kiểm soát, recall từ 0,5 trở lên trong dải 8 đến 45 pixel. Quy tắc "ổn định" là recall điểm từ 0,5 trở lên liền mạch; em đặt sau khi đã thấy đường cong SeaDronesSee, trước khi tính phần tập lũ, và có ghi điều đó. [Slide 9, màn 10]

**Vì sao không phóng to khung khi người quá nhỏ?**
Em đã thử: phóng to khung về 8 pixel khi người dự kiến nhỏ hơn, trên SeaDronesSee thu nhỏ. Không cải thiện có ý nghĩa ở mức nào, mà số ô tăng theo bình phương hệ số phóng to. Nên cách chữa người quá nhỏ là bay thấp hơn hoặc cắt ô giữ độ phân giải, không phải phóng to.

**Camera 4K có giúp không?**
Chỉ khi mạng được thấy độ phân giải đó. Chạy toàn ảnh ở 1280 thì 4K, 1080p, 720p cho người cùng một cỡ khi vào mạng; muốn người từ 8 pixel thì đều chỉ bay tới 52,8 mét. Cắt ô giữ 1:1 thì 4K tới 158,4 mét, nhưng chậm hơn. [Slide 24]

**Thu nhỏ theo độ cao có phải ý tưởng mới không?**
Không. Messmer và cộng sự năm 2022, Ahmed và Pizarro năm 2025 đã làm. Phần của luận văn là đưa nó vào pipeline thiết bị biên theo telemetry từng khung, đo độ chính xác theo cỡ người có khoảng tin cậy, đo cùng lúc khối lượng tính, và nối nó với nhịp xử lý và xác nhận.

**188 khung có đủ để kết luận không?**
188 khung có 509 người. Vì chỉ có 9 nguồn, khoảng tin cậy bootstrap theo nguồn rộng, và một nguồn chiếm 241 người. Em ghi đây là giới hạn. Kết luận chính (tinh chỉnh tăng recall người nhỏ nhưng không tăng AP50) đứng vững cả khi bỏ khung chưa gán nhãn.

**Vì sao mô hình đã tinh chỉnh lại kém mô hình gốc trên ảnh lũ?**
Chỉ kém về AP50. Tinh chỉnh tăng recall người dưới 16 pixel, nhưng precision giảm (0,287 so với 0,615), báo nhầm dồn ở video 480p và ở đám đông. Mô hình gốc thận trọng hơn và mạnh hơn rõ với người lớn. Hướng sửa: chọn ngưỡng riêng cho cảnh lũ trên một tập lũ khác, hoặc thêm ảnh lũ không có người làm mẫu âm. Mẫu âm đã thử một lần và dừng trước khi huấn luyện nhánh mẫu âm: riêng việc tinh chỉnh tiếp đã kéo mAP50 val từ 0,782 xuống 0,77729, nên cần huấn luyện lại từ đầu.

**Không có người nhỏ trên cảnh lũ để học, sao không dán người vào ảnh lũ?**
Em đã thử. Em dán người cắt từ VisDrone và AFO, 6 đến 24 pixel, lên 138 khung lũ thật đã duyệt không người, rồi tinh chỉnh tiếp, quy tắc ghi trước khi huấn luyện. Trên ảnh dán kiểm tra, AP50 từ 0,1236 lên 0,5926, nhưng ảnh kiểm tra dùng cùng cách dán nên có thể mô hình chỉ học dấu vết dán. Trên 156 khung lũ thật không người, báo nhầm tăng từ 0,083 lên 0,288 box mỗi khung, có ý nghĩa. Không đạt quy tắc, không dùng. [Slide 14]

**Có dùng dữ liệu tìm kiếm cứu nạn công khai không?**
Có, sau cùng. Em thêm 1.000 ảnh người thật từ HERIDAL và WiSARD, chỉ lấy ảnh người nhỏ, chia đều theo chuyến bay, rồi tinh chỉnh tiếp; quy tắc ghi trước khi huấn luyện. Đây là cải tiến dữ liệu duy nhất đạt quy tắc: trên ảnh tìm kiếm cứu nạn để riêng, AP50 từ 0,1619 lên 0,3618, có ý nghĩa; không mất người nhỏ ở VisDrone, không kém ở SeaDronesSee. Báo nhầm trên khung lũ không người tăng từ 0,083 lên 0,167, chưa có ý nghĩa. Em coi đây là ứng viên: một seed, và chưa có tập lũ mới để kiểm trên cảnh lũ. [Slide 14]

**Khung có đám đông chưa gán nhãn, sao không sửa?**
Tập đã khoá trước khi chạy mô hình. Sửa nhãn sau khi xem kết quả là chỉnh dữ liệu theo mô hình. Em giữ số của tập đã khoá làm số chính và báo thêm số khi bỏ khung đó; kết luận không đổi.

**Ảnh trong demo có phải chọn khung đẹp không?**
Không. Ba quy tắc chọn khung được ghi trước khi khoá tập: khung nhiều người nhỏ nhất, khung tiêu biểu, và khung mô hình sai nhiều nhất. Có một khung mô hình làm sai rõ.

**Cô góp ý tăng sáng vùng không phát hiện được, em đã thử chưa?**
Đã thử, kết quả âm. CLAHE ở ba mức và gamma 0,8, 0,6, chọn trên tập val. CLAHE càng mạnh càng mất người nhỏ: recall dưới 8 pixel trên VisDrone val giảm 0,028, 0,061, 0,085. Gamma 0,8 không đổi gì có ý nghĩa trên tập lũ ở IoU 0,5. Trên VisDrone, người ở vùng tối khó hơn thật (0,573 so với 0,693) nhưng không cách tăng sáng nào giúp họ; trên ảnh lũ, vùng tối không phải nơi bị sót nhiều (0,237 so với 0,213). Hướng đúng hơn là tăng cường độ sáng lúc huấn luyện hoặc mô-đun tăng sáng học cùng bộ phát hiện như IA-YOLO, cần huấn luyện lại. [Slide 15]

**Giảm tốc video, xử lý dày hơn và gộp nhiều khung thì sao?**
Em đã chạy mô hình chính ở 10 khung mỗi giây trên cả 23 chuỗi SeaDronesSee-MOT, gộp box của 2 khung xử lý trước theo khoảng cách tâm, chỉ dùng khung quá khứ để vẫn chạy được thời gian thực. Chọn trên 12 chuỗi train, kiểm trên 11 chuỗi val: AP50 tăng 0,026 không có ý nghĩa, còn ở cùng precision thì recall giảm 0,030. Lý do: người bị sót thường bị sót liên tục, chỉ 0,162 số lần sót là đã được thấy ở khung trước. Sơ bộ, vì các chuỗi này hầu như không có người dưới 16 pixel. Thông tin nhiều khung nên đưa vào trong mạng, cần huấn luyện lại. [Slide 15]

**Còn kỹ thuật nào khác giúp phát hiện người nhỏ?**
Em đã thử mười hai cách ngoài mô hình chính, gom trong bảng 7.5; ba cách giúp: ghép hai mô hình theo cỡ, tăng cường lúc suy luận, và thêm ảnh tìm kiếm cứu nạn thật khi huấn luyện. Cách cho AP50 tập lũ cao nhất là tăng cường lúc suy luận: lật ngang và thêm một lượt ở 1600 pixel. Trên VisDrone val, AP50 dưới 8 pixel tăng 0,040; trên tập lũ AP50 tăng từ 0,148 lên 0,177, có ý nghĩa, cao hơn ghép hai mô hình nhưng vẫn dưới mô hình gốc. Một phần recall tăng là do thêm box: ở cùng precision recall tập lũ chỉ tăng 0,026, không có ý nghĩa. Và chậm: 89,47 so với 15,86 mili giây mỗi ảnh trên máy phát triển. Gộp bốn lượt bằng weighted NMS 0,55 thay NMS mặc định còn tăng thêm: VisDrone test-dev 0,0159, SeaDronesSee-MOT 0,0221, có ý nghĩa. Nên không bật trên UAV, mà đề xuất cho trạm mặt đất. [Slide 13, dự phòng 30]

**Có thử WBF hay gộp box kiểu khác không?**
Có. Em gộp hợp box của hai mô hình bằng NMS, weighted NMS và WBF, chọn trên tập val của VisDrone và SeaDronesSee, chọn được weighted NMS ở IoU 0,5. Trên SeaDronesSee-MOT nó hơn mô hình chính 0,0973 có ý nghĩa, nhưng do đổi precision lấy recall (precision 0,6435 xuống 0,4954), và không hơn ghép theo cỡ có ý nghĩa; trên VisDrone test-dev còn kém ghép theo cỡ 0,0061. WBF kém nhất ở cảnh đông, đúng như nghiên cứu 2026 về suy luận cắt ô. Em không bật. Còn khi gộp bốn lượt của tăng cường lúc suy luận, cũng chọn trên hai tập val, weighted NMS 0,55 hơn NMS 0,7 có ý nghĩa trên cả VisDrone test-dev (+0,0159) và SeaDronesSee-MOT (+0,0221), nên dùng kèm khi chạy ở trạm. [Slide 12, slide 13, slide 15]

**Sao không chọn mô hình theo độ cao cho rẻ?**
Em đã thử: mỗi khung một mô hình, chọn theo cỡ người dự kiến từ độ cao, ngưỡng 45 pixel lấy nguyên từ lần ghép theo cỡ. Trên SeaDronesSee-MOT không khác mô hình chính (−0,006). Bay tìm kiếm thường đủ cao nên quy tắc gần như luôn chọn mô hình chính; người to trên UAV đã được xử lý bằng thu nhỏ theo độ cao. [Slide 15]

**Vì sao pipeline dùng ngưỡng 0,1 mà chấm điểm ở 0,25?**
Ngưỡng thấp để giảm bỏ sót; báo nhầm thêm ra được lọc bởi xác nhận nhiều khung, vì báo nhầm hiếm khi lặp lại ở cùng một vị trí mặt đất qua nhiều khung. Ngưỡng 0,25 là ngưỡng chung để so recall vận hành giữa các mô hình. Em đã thử ngưỡng riêng theo cỡ box, không giúp.

**Vì sao bootstrap theo video, không theo ảnh?**
Các khung cùng một video chung cảnh và độ cao, nên lỗi của mô hình trên chúng tương quan. Coi chúng độc lập thì khoảng tin cậy hẹp giả. Vì vậy với SeaDronesSee và tập lũ, em lấy mẫu lại theo video, tức theo nguồn.

**Vì sao không dùng ByteTrack?**
Ở 2 khung mỗi giây, box của cùng một người ở hai khung liền nhau gần như không chồng nhau, nên ByteTrack tạo track mới gần như mỗi khung. Gom theo vị trí mặt đất thì xác nhận được 12 trên 19 người, ByteTrack 2. Nhưng ở 10 khung mỗi giây ByteTrack lại tốt hơn vì ít báo nhầm, nên lựa chọn phụ thuộc nhịp xử lý. [Slide 21]

**Sao có nhiều cảnh báo lặp?**
GPS của drone trôi làm một người tách thành nhiều cụm trên mặt đất. Trạm gộp các cảnh báo gần nhau thành một sự cố, không bỏ cảnh báo nào. [Slide 23]

**Kết quả mô phỏng có đáng tin không?**
Mô phỏng chạy đúng mã thật của pipeline; chỉ thay video và bộ phát hiện. Bộ phát hiện giả lập theo recall đã đo theo cỡ người, cộng báo nhầm ngẫu nhiên. Nhưng em cũng ghi một ví dụ mô phỏng sai: đếm người theo nhóm tốt hơn trong mô phỏng mà kém trên video thật, vì mô phỏng không tách một người thành nhiều cụm khi GPS trôi. Vì vậy em luôn ghi rõ chữ "mô phỏng".

**Nhiều UAV cùng bay thì sao?**
Trạm đã nhận cảnh báo từ nhiều UAV: hai cảnh báo từ hai UAV khác nhau dùng bán kính gộp rộng hơn, vì GPS của hai máy độc lập; mỗi UAV thêm cùng thấy được cộng 0,5 điểm ưu tiên. Điều phối nhiều UAV và chia vùng tìm là hướng phát triển, chưa làm.

**Khác gì các sản phẩm đang có?**
SARUAV phân tích ảnh sau khi tải lên, Loc8 quét ảnh hoặc video trên laptop, FlightHub 2 dựa vào truyền video về mặt đất. FloodEye phát hiện, định vị và xác nhận ngay trên UAV, chỉ gửi cảnh báo nhỏ, vì vùng lũ có thể không có đường truyền tốt. Nhưng đây là nguyên mẫu nghiên cứu, chưa dùng trong cứu hộ thật như SARUAV.

**Đảm bảo chất lượng phần mềm thế nào?**
Mỗi khối là một interface có bản giả, nên test chạy không cần mô hình, GPU hay dữ liệu. Lúc khoá mã có 312 test trong 46 file, đều qua, chạy tự động trên GitHub Actions. Mỗi chặng ghi log JSONL, chỉ số tính sau từ log; mỗi lần chạy ghi cấu hình, commit và mã băm mô hình để tái lập.

**Quyền riêng tư và bảo mật?**
Đây là giới hạn em đã ghi: đường truyền UAV và trạm chưa xác thực, chưa mã hoá; trạm chưa có phân quyền và chưa có thời hạn lưu ảnh cắt người. Ảnh lũ có bản quyền nên chỉ công bố nhãn và nguồn, không phát hành lại ảnh. Mô hình chính kế thừa giới hạn phi thương mại của AFO.

**Nếu có thêm thời gian, em làm gì trước?**
Đo trên Jetson thật, cả điện năng và nhiệt; mở rộng tập lũ bằng video có telemetry để đánh giá thu nhỏ theo độ cao trên cảnh lũ; giảm báo nhầm của mô hình đã tinh chỉnh trên ảnh lũ; huấn luyện với ảnh tìm kiếm cứu nạn đủ ba seed rồi kiểm trên tập lũ mới, vì đó là cách thêm dữ liệu duy nhất đạt quy tắc; và cho trạm mặt đất nhìn lại khung có cảnh báo bằng tăng cường lúc suy luận.
