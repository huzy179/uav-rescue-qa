# Lời thuyết trình bảo vệ (tiếng Việt)

Dùng cùng `runs/slides/FloodEye_defence.pptx` (21 slide chính và 13 slide dự phòng sau slide cảm ơn, chữ trên slide tiếng Anh) và màn trình chiếu demo (`./run.sh trinh-chieu`). Tổng khoảng 21 phút: slide khoảng 15 phút, demo khoảng 6 phút. Mỗi mục `## Slide N` dưới đây được `runs/slides/build_deck.js` chép vào ghi chú người nói của slide đó (sửa ở đây rồi dựng lại slide). Chỉ dẫn thao tác trong ngoặc vuông. Bản tiếng Anh cùng nội dung: `THUYET_TRINH_EN.md`.

Số chép từ quyển (`docs/thesis/`, chương 7, 8) và `docs/DEMO_BAO_VE.md`, không thêm số mới; ở đây dùng dấu phẩy thập phân như tài liệu tiếng Việt, trên slide là dấu chấm. Thuật ngữ theo `THUAT_NGU.md`; tên tiếng Anh trong ngoặc là chữ hội đồng đang thấy trên slide. Ba điều không nói: thiết bị biên "theo kịp" hay "thời gian thực"; kết quả mô phỏng như đo thật; thời gian Jetson như số đo.

Thiếu giờ: bỏ slide 13 (nói một câu: "mười hai cách đã thử, ba cách giúp: ghép hai mô hình và tăng cường lúc suy luận ở trạm, thêm ảnh tìm kiếm cứu nạn thật khi huấn luyện"), rồi slide 10 (nói một câu ở slide 9), rồi trong demo bỏ màn 5, rồi màn 1. Slide 22–34 là dự phòng: không chiếu, chỉ mở khi được hỏi (trong PowerPoint gõ số slide rồi Enter để nhảy tới).

## Slide 1

[0:20] Em chào thầy cô và hội đồng. Em là Mai Trần Huy. Đề tài của em là FloodEye: phát hiện người kích thước nhỏ từ ảnh UAV trong vùng ngập lụt, chạy trên thiết bị biên. Em sẽ trình bày ba câu hỏi nghiên cứu, sau đó demo trực tiếp khoảng sáu phút.

## Slide 2

[1:00] Bài toán này khó vì ba ràng buộc.
Thứ nhất, người rất nhỏ. Trong tập test lũ em tự gán nhãn, 88 trên 509 người nhỏ hơn 8 pixel, và thêm 205 người từ 8 đến 16 pixel.
Thứ hai, máy tính trên UAV yếu. Không thể xử lý mọi khung của video 4K.
Thứ ba, đường truyền về mặt đất không ổn định. Trong vùng lũ, mạng có thể mất hàng chục giây.
Vì vậy FloodEye làm việc ngay trên UAV: phát hiện người, ước lượng toạ độ GPS, xác nhận qua nhiều khung, rồi chỉ gửi cảnh báo nhỏ về bản đồ ở trạm mặt đất. Mọi lựa chọn thiết kế trong luận văn đều xuất phát từ ba ràng buộc này.

## Slide 3

[1:00] Luận văn trả lời ba câu hỏi nghiên cứu.
Câu 1 về độ chính xác: phát hiện người nhỏ tốt đến đâu, và kỹ thuật nào giúp được bao nhiêu.
Câu 2 về tốc độ: cấu hình nào đủ nhanh trên thiết bị biên mà vẫn giữ recall cao nhất.
Câu 3 về hệ thống: bao nhiêu báo nhầm, bao nhiêu bỏ sót, cảnh báo mất bao lâu mới tới trạm, và cách xác nhận nào chịu được sai số GPS.
Một luận điểm xuyên suốt nối ba câu: UAV vốn đã biết độ cao, toạ độ GPS và hướng bay. Dữ liệu bay đó giúp chọn tỉ lệ ảnh, giảm khối lượng tính, và xác nhận người.

## Slide 4

[0:50] Hệ thống có hai phía.
Trên UAV [chỉ hàng trên, trái sang phải]: lấy mẫu khung, mô hình phát hiện người, mỗi box được đổi sang toạ độ GPS nhờ telemetry, các lần thấy được xác nhận qua nhiều khung, và mọi cảnh báo được ghi xuống đĩa trước khi gửi.
Ở trạm mặt đất [chỉ hàng dưới]: nhận cảnh báo, gộp các cảnh báo của cùng một người thành một sự cố, xếp thứ tự ưu tiên, và người điều phối thấy chúng trên bản đồ.
UAV không gửi video, chỉ gửi bản tin nhỏ, vì đường truyền ở giữa không tin cậy.

## Slide 5

[0:50] Ý chính thứ nhất: độ cao bay cho biết cần thu nhỏ khung bao nhiêu.
Từ độ cao và thông số camera, ta biết một người sẽ to khoảng bao nhiêu pixel. Em thu nhỏ khung đến khi người còn khoảng 10 pixel, là cỡ mô hình làm tốt, và không bao giờ phóng to.
Với một khung 4K ở độ cao khoảng 40 mét, số ô cần chạy giảm từ 32 xuống 6.
Ý tưởng này đã có công trình trước. Phần đóng góp của em là đưa nó vào pipeline trên thiết bị biên, và đo cùng lúc độ chính xác theo cỡ người với khối lượng tính.

## Slide 6

[0:50] Ý chính thứ hai: xác nhận người trên mặt đất, không phải trên ảnh.
Bộ theo dõi trên ảnh như ByteTrack cần box của cùng một người chồng lên nhau giữa hai khung. Nhưng khi UAV chỉ xử lý 2 khung mỗi giây thì chúng gần như không chồng: IoU trung vị chỉ 0,46, 0,53 và 0,05 trên ba chuỗi video thật, trong khi ở 30 khung mỗi giây là trên 0,8.
Vì vậy em gom các lần thấy theo toạ độ GPS, trong bán kính 3 mét. Ba lần thấy trong 5 giây thành một cảnh báo. Cách này không cần box chồng nhau trên ảnh.

## Slide 7

[0:50] Để đánh giá trên cảnh lũ thật, em tự xây một tập test: 188 khung từ 9 nguồn video lũ trên mạng, với 509 người có nhãn.
Tập này được khoá bằng mã băm SHA-256 trước khi chạy bất kỳ mô hình nào, và không tham số nào được chọn trên tập này. Kết quả báo kèm khoảng tin cậy 95%, bootstrap theo 9 nguồn.
Hai điểm yếu: chỉ một người gán nhãn, và 9 nguồn nên khoảng tin cậy rộng. Ảnh lũ có bản quyền nên không in trong quyển; thầy cô sẽ thấy chúng trong phần demo.

## Slide 8

[0:50] Em huấn luyện trên dữ liệu công khai, vì chưa có tập lũ đủ lớn để huấn luyện. VisDrone là ảnh drone đô thị, rất nhiều người nhỏ. AFO là người bơi, ván và thuyền nhìn từ drone. C2A là cảnh thảm hoạ có người được dán vào, chỉ dùng cho một biến thể. Mô hình chính là YOLO26s tinh chỉnh trên VisDrone cộng AFO, ảnh vào 1280 pixel.
Bảng bên phải là AP50 của bốn mô hình trên ba loại dữ liệu. Thứ hạng đảo chiều: trên VisDrone, các mô hình đã tinh chỉnh đều trên 0,5, còn mô hình gốc 0,269; nhưng trên SeaDronesSee và tập lũ, mô hình gốc lại đứng đầu.
Nghĩa là một tập đô thị, dù nhiều người nhỏ, không dự đoán được mô hình nào tốt nhất cho cảnh lũ.

## Slide 9

[1:15] Đây là kết quả chính trên tập lũ, và nó không như em dự đoán.
Tinh chỉnh giúp thấy thêm người nhỏ: recall với người dưới 8 pixel tăng từ 0,057 ở mô hình gốc lên 0,182 ở mô hình chính.
Nhưng nó cũng báo nhầm nhiều hơn, nên AP50 không tăng: mô hình gốc vẫn đứng đầu, 0,269 so với 0,148. Có một khung có đám đông thấy rõ mà không có nhãn; bỏ khung đó ra thì vẫn là 0,286 so với 0,233.
Và mô hình đã tinh chỉnh yếu đi với người lớn: trên 32 pixel, recall giảm từ 0,588 xuống 0,287.
Bài học là: chọn mô hình trên ảnh đô thị chưa đủ cho cảnh lũ.

## Slide 10

[0:40] Vậy cái gì giúp người nhỏ? Chủ yếu là dữ liệu huấn luyện.
Ảnh UAV đô thị giúp người nhỏ nhiều nhất. Thêm ảnh thảm hoạ có người cỡ lớn được dán vào thì lại làm hại người nhỏ.
Đổi kiến trúc, như thêm đầu P2 hay cắt ô, giúp rất ít trên ảnh độ phân giải trung bình.
Thu nhỏ theo độ cao bay bù lại điểm yếu với người lớn của mô hình đã tinh chỉnh, trên ảnh 4K có độ cao bay thật.
Còn người cần bao nhiêu pixel thì máy thấy được: em xin trả lời ở slide sau.

## Slide 11

[1:10] Câu hỏi thực tế là: người bao nhiêu pixel thì máy thấy ổn định, và ở độ phân giải nào. Em trả lời trên chính tập lũ đã khoá, chỉ đọc lại dự đoán đã lưu, không chạy lại mô hình, không chọn tham số nào trên tập này.
Điều quan trọng nhất: cái quyết định là số pixel mạng thực sự thấy, không phải số pixel trên ảnh. Khi chạy toàn ảnh ở 1280, video 1080p bị thu nhỏ còn hai phần ba, còn video 480p được phóng to 1,5 lần. [Chỉ bảng.] Cùng 8 đến 16 pixel trên ảnh, video 480p được thấy 0,390, video 1080p chỉ 0,150. Tính theo pixel vào mạng thì hai bên gần bằng nhau, 0,250 và 0,272.
[Chỉ hình.] Theo pixel vào mạng: dưới 8 pixel thì không dùng được, chỉ 0,101 ở 6 đến 8 pixel. Tốt nhất là 11 đến 32 pixel, recall từ 0,319 đến 0,379. Trên SeaDronesSee thu nhỏ có kiểm soát, dải ổn định là 8 đến 45 pixel, recall từ 0,5 trở lên. Đường ảnh lũ cùng dáng nhưng thấp hơn khoảng một phần tư: cùng số pixel, cảnh lũ khó hơn.
Còn vì sao bỏ sót: phần lớn người bị bỏ sót nhỏ hơn 16 pixel. So trong cùng một cỡ, loá nước, nhoè hay vật trôi không làm recall thấp hơn. Chỉ có một video 480p, nên phần so độ phân giải là gợi ý, không phải thí nghiệm có kiểm soát.

## Slide 12

[0:50] Từ ngưỡng đó em ra quy tắc bay, bằng đúng công thức camera của pipeline, với người rộng 0,5 mét.
Muốn người đạt ít nhất 8 pixel khi vào mạng: nếu chạy toàn ảnh ở 1280 thì camera 4K, 1080p hay 720p đều chỉ bay được tới 52,8 mét. Camera tốt bị bỏ phí. Cắt ô giữ nguyên độ phân giải thì camera 4K bay được tới 158,4 mét.
Nhưng cắt ô tốn thêm tính toán, và câu hỏi 2 sẽ cho thấy tốc độ là giới hạn. Đó là lý do pipeline thu nhỏ theo độ cao bay: giữ người trong dải mạng thấy tốt, không tốn ô cho người đã đủ to. Quy tắc này chưa kiểm bằng chuyến bay thật.

## Slide 13

[0:50] Trước khi sang tốc độ, đây là mọi cách em đã thử để thấy thêm người nhỏ, ngoài mô hình chính: mười hai cách, gom trong bảng 7.15. Mỗi cách đều ghi quy tắc quyết định trước khi chạy và chọn tham số trên tập val; tập lũ đã khoá chỉ chạy một lần, và chỉ cho ba cách.
Ba cách giúp, bên trái. Ghép hai mô hình theo cỡ 45 pixel: AP50 tập lũ từ 0,1482 lên 0,1681, có ý nghĩa. Tăng cường lúc suy luận, lật và thêm lượt 1600 pixel: từ 0,148 lên 0,177; gộp bốn lượt bằng weighted NMS còn tăng thêm 0,0159 trên VisDrone test-dev. Cả hai đều chậm, nên chỉ hợp ở trạm mặt đất. Và thêm 1.000 ảnh tìm kiếm cứu nạn thật vào huấn luyện: trên ảnh tìm kiếm cứu nạn để riêng, từ 0,1619 lên 0,3618, mà báo nhầm trên khung lũ không tăng có ý nghĩa; đây là ứng viên vì mới một seed.
Tám cách bên phải không giúp: nhánh P2, tăng sáng, chọn mô hình theo độ cao, gộp nhiều khung, hợp box hai mô hình, trạm xem lại ảnh cắt, và hai cách tạo người nhỏ bằng máy. Cách dán người lên khung lũ còn làm báo nhầm tăng từ 0,083 lên 0,288.
Điều rút ra: vẫn là dữ liệu. Người thật giúp, người tạo bằng máy thì không; và chưa cách nào đưa mô hình chính lên bằng mô hình gốc về AP50 trên ảnh lũ.

## Slide 14

[1:00] Câu hỏi 2: tốc độ.
Em không có Jetson, nên tốc độ được đo trên GPU T4 của Kaggle và chỉ dùng để so sánh tương đối.
TensorRT FP16 nhanh hơn PyTorch từ 1,833 đến 3,028 lần, gần như không mất độ chính xác. INT8 nhanh thêm không đáng kể, và ở cùng ngưỡng thì mất một nửa recall của người nhỏ nhất.
Cấu hình được chọn là FP16 kèm thu nhỏ theo độ cao bay: 11,58 khung mỗi giây ở p95, recall vận hành 0,580, cao nhất trên biên Pareto.
Với Jetson, em chỉ có ước lượng từ mô phỏng thời gian: khoảng 4 khung mỗi giây ở độ cao 30 đến 50 mét, thấp hơn mức 8 khung mỗi giây cần khi bay thấp. Vì vậy em không khẳng định thiết bị biên theo kịp.

## Slide 15

[1:00] Câu hỏi 3: xác nhận, trên một chuỗi video thật có telemetry.
Ở 2 khung mỗi giây, xác nhận theo toạ độ mặt đất cảnh báo được 12 trên 19 người; ByteTrack chỉ được 2.
Nhưng em muốn nói rõ đánh đổi. Ở 10 khung mỗi giây, ByteTrack bắt kịp, 12 so với 13 trên 26 người, và chỉ có 2 cảnh báo nhầm trên 39, trong khi gom theo mặt đất có 44 nhầm trên 78.
Như vậy lợi thế của cách gom theo mặt đất chỉ có khi xử lý ít khung. Cái giá của nó là cảnh báo lặp và cảnh báo nhầm; trạm mặt đất giảm bớt bằng cách gộp cảnh báo thành sự cố. Em đã thử cho trạm chạy lại mô hình gốc trên ảnh cắt của mỗi cảnh báo: loại được 51 trên 60 cảnh báo nhầm, nhưng số người được cảnh báo giảm từ 33 xuống 23, nên không bật.

## Slide 16

[0:45] Khi mất sóng thì sao?
Mọi cảnh báo được ghi vào hàng đợi gửi trên đĩa trước, rồi gửi lại với thời gian chờ tăng gấp đôi sau mỗi lần lỗi. Em thêm thăm dò đường truyền: khi còn cảnh báo chờ và đã 2 giây không gửi được gì, UAV thử gói cũ nhất; nếu gói đó qua được thì gửi ngay cả hàng đợi.
Trong mô phỏng, có thăm dò thì không mất cảnh báo nào, ở mọi kịch bản mất gói và mất sóng. Độ trễ lớn nhất cũng giảm mạnh, ví dụ từ 41,167 xuống 8,333 giây khi mất một nửa số gói.
Độ trễ còn lại chính là thời gian mất sóng. Thầy cô sẽ thấy điều này trực tiếp trong demo.

## Slide 17

[0:40] Ở trạm mặt đất, cảnh báo của cùng một người được gộp thành sự cố: cảnh báo mới trong vòng 5 mét và 300 giây thì nhập vào sự cố gần nhất. Không cảnh báo nào bị bỏ, nên gộp sai chỉ làm bản đồ kém gọn chứ không làm mất người.
Mỗi sự cố có điểm ưu tiên là tổng các phần có giải thích [chỉ cột bên phải]: người điều phối xem ảnh cắt và gắn thẻ dưới nước thì cộng 3, trên mái cộng 0,5; cộng độ tin cậy cao nhất; cộng 0,5 cho mỗi drone thêm cùng thấy; cộng 0,5 cho mỗi sự cố mở khác trong 30 mét, tối đa 4; và chờ càng lâu càng được cộng, tối đa 2 điểm sau 600 giây.
Trọng số cố định, không học, vì không có dữ liệu cứu hộ thật để học; đổi lại, người điều phối thấy được vì sao sự cố này đứng trên sự cố kia. Quanh mỗi sự cố là vùng tìm 95%; đội cứu hộ nhận khoảng cách, hướng, thứ tự nên đi và file GPX cho máy định vị cầm tay.

## Slide 18

[0:30] Em đã đối chiếu 23 yêu cầu ở chương 3 với bằng chứng.
17 yêu cầu đạt. 3 chức năng cho người điều phối đã có nhưng chưa thử với lực lượng cứu hộ. 2 yêu cầu đạt một phần: chạy được trên Jetson, và độ chính xác với người nhỏ nhất. Còn 1 yêu cầu, tốc độ trên thiết bị biên, chưa kiểm chứng được vì không có Jetson.

## Slide 19

[0:50] Tóm lại các đóng góp: một tập test lũ đã khoá, đánh giá theo cỡ người; thu nhỏ theo độ cao bay trong pipeline thiết bị biên, đo cùng lúc độ chính xác và khối lượng tính; và phép đo so sánh xác nhận theo toạ độ mặt đất với theo dõi trên ảnh khi xử lý ít khung. Kèm theo là một hệ thống trọn vẹn từ video tới bản đồ, cùng các bộ mô phỏng.
Các giới hạn là có thật: tập lũ nhỏ và một người gán nhãn, chưa bay thật và chưa có Jetson, và phần lớn câu hỏi 3 dựa trên mô phỏng.
Hướng tiếp theo: đo trên Jetson thật, mở rộng tập lũ có telemetry, giảm báo nhầm trên ảnh lũ, huấn luyện với ảnh tìm kiếm cứu nạn đủ ba seed rồi kiểm trên tập lũ mới, và cho trạm mặt đất nhìn lại khung có cảnh báo bằng tăng cường lúc suy luận.
Bây giờ em xin demo hệ thống.

## Slide 20

[Chuyển sang màn trình chiếu `http://127.0.0.1:8600`, phím F toàn màn hình. Mạch: màn 0, 1, 9, 10, 6, 5, 8 (màn 7 Giới hạn mở bằng phím 7 nếu còn giờ, vì slide 19 đã nói giới hạn); phím → sang màn tiếp, phím cách là hành động chính. Thao tác chi tiết ở `docs/DEMO_BAO_VE.md`.]

[Màn 0, khoảng 0:35. Im vài giây, rồi phím cách.] Đây là một người. Chỉ 7,9 nhân 14,1 pixel trên ảnh UAV. Người này có diện tích nhãn trung vị trong khung, em không chọn tay. [Phím cách: máy quay lùi ra.]

[Màn 1, khoảng 1:00. Phím cách, mời một thầy cô bấm 20 giây.] Thầy cô thử bấm vào mọi người mà thầy cô tìm thấy. [Hết giờ, bấm Mô hình gốc, rồi Đã tinh chỉnh.] Khung này có 69 người có nhãn. Mô hình gốc thấy 11. Mô hình đã tinh chỉnh thấy 27, nhưng 42 box của nó không khớp nhãn nào. Nhãn do một người gán, và có người thấy rõ mà chưa có nhãn.

[Màn 9, khoảng 1:00. Phím cách: video chạy, tự dừng ở khung 300.] Đây là video lũ thật, 21 giây, không cắt ghép, không có telemetry. Thầy cô thấy bao nhiêu người? [Phím cách: lớp mô hình hiện.] Có 21 người; máy thấy 5. [Phím cách: chạy tiếp, dừng ở khung 600.] Khung này có 67 người; máy thấy 19, bỏ sót 48. Trong 67 người này, 48 người dưới 16 pixel. [Phím cách: màn kết.] Trên các khung đã gán nhãn của video: thấy 48 trên 241 người, báo nhầm 19, ở ngưỡng vận hành. Đây không phải AP50.

[Màn 10 Thước pixel, khoảng 0:50. Phím cách: người thu nhỏ dần, mỗi mức gần 2 giây; phím cách lần nữa để dừng.] Đây là cùng một người trong ảnh SeaDronesSee, chọn theo nhãn chứ không theo kết quả. Em thu nhỏ cả khung, giống như bay cao dần; góc phải ghi khung đã thu nhỏ bao nhiêu lần. Mô hình chạy thật ở từng mức. [Ở 16 px.] Mô hình gốc mất người này từ 16 pixel; mô hình chính vẫn thấy. [Tới 4 px.] Ở 4 pixel người này vẫn được thấy, nhưng đó chỉ là một người. Đường cong bên phải là số đo trên nhiều người: ở cỡ 4 đến 6 pixel, trên SeaDronesSee chỉ khoảng một phần tư được thấy, trên ảnh lũ còn ít hơn nhiều. Đó là lý do em nói dưới 8 pixel thì không dùng được.

[Màn 6, khoảng 1:15. Khi bản đồ có vài điểm, phím cách cắt sóng; chờ vài cảnh báo kẹt; phím cách nối lại.] Bây giờ em cắt sóng. Cảnh báo dồn lại trong hàng đợi trên UAV. [Nối lại.] Các điểm vàng là cảnh báo được gửi bù. Không cảnh báo nào mất. Lưu ý 37 cảnh báo không phải 37 người: 12 người, 13 cảnh báo nhầm, 12 cảnh báo lặp. Đường truyền ở đây là công tắc giả lập, nhưng hàng đợi là mã thật chạy trên UAV.

[Màn 5, khoảng 0:50. Mời một thầy cô khác chọn ảnh cần cử thuyền, 20 giây.] Bây giờ thầy cô là chỉ huy cứu hộ. Thầy cô sẽ cử thuyền tới cảnh báo nào? Đây là 12 cảnh báo đầu tiên theo thời gian, không chọn: 7 người, 1 cảnh báo lặp, 4 cảnh báo nhầm. Đó là lý do mỗi cảnh báo kèm một ảnh cắt nhỏ. Luận văn chưa đo người điều phối phân loại đúng được bao nhiêu.

[Màn 7, ngoài mạch, chỉ khi còn giờ: phím 7. Đọc từng dòng.] Trước khi thầy cô hỏi, đây là những giới hạn của đề tài. [Đọc các dòng trên màn.]

[Màn 8, khoảng 0:30. Để chạy 12 giây, im lặng ở câu cuối.] Mô hình gốc bỏ sót người mà ta thấy lúc mở đầu; sau tinh chỉnh thì mô hình thấy. Nhưng 42 người trong ảnh này vẫn chưa được thấy. Đó là việc tiếp theo.

[Quay về PowerPoint, sang slide 21.]

## Slide 21

[0:20] Em xin cảm ơn thầy cô. Tóm lại mỗi câu hỏi một ý: dữ liệu huấn luyện quan trọng nhất, tinh chỉnh giúp thấy người nhỏ nhưng báo nhầm nhiều hơn trên cảnh lũ; FP16 kèm thu nhỏ theo độ cao bay là cấu hình tốt nhất, còn tốc độ trên Jetson mới là ước lượng; và khi xử lý ít khung, xác nhận theo toạ độ mặt đất thấy được nhiều người hơn, còn hàng đợi gửi kèm thăm dò đường truyền không làm mất cảnh báo nào. Em xin lắng nghe câu hỏi của hội đồng.
[Để slide này trong lúc hỏi đáp; câu hỏi dễ gặp ở `docs/DEMO_BAO_VE.md`.]

## Slide 22

[Dự phòng. Mở khi được hỏi số cụ thể trên tập lũ.] Đọc hai dòng mô hình gốc và mô hình chính. Nhấn mạnh: khoảng tin cậy rộng vì chỉ có 9 nguồn; tinh chỉnh tăng recall ở nhóm dưới 16 pixel, còn AP50 thì mô hình gốc cao nhất ở mọi cách tính.

## Slide 23

[Dự phòng. Mở khi được hỏi video nào bắt được người.] Mô hình chính thấy nhiều nhất ở video Huế, 0,471; cắt ô lên 0,588. Thấp nhất ở Washington, 0,094: video có người to nhất, và ở đây mô hình gốc thấy nhiều hơn hẳn, 0,321. Video Thái Nguyên 480p có người nhỏ nhất và báo nhầm nhiều nhất, phần lớn do khung đám đông thiếu nhãn. Một video có 241 trên 509 người, và bốn video có từ 5 người trở xuống, nên số từng video chỉ để minh hoạ.

## Slide 24

[Dự phòng. Mở khi được hỏi vì sao chọn FP16 mà không chọn INT8.] INT8 nhanh nhất khi chạy toàn ảnh nhưng recall vận hành thấp hơn. Cấu hình được chọn là FP16 thu nhỏ về 10 pixel: 11,58 khung mỗi giây ở p95, recall vận hành 0,580, AP50 0,534, cao nhất trên biên Pareto. Cắt ô ở độ phân giải gốc vừa chậm vừa kém hơn.

## Slide 25

[Dự phòng. Mở khi được hỏi thiết bị yếu có dùng được không.] Đây là mô phỏng, cấu hình Jetson là ước lượng, không phải số đo. Ở 30 mét, Orin NX và Orin Nano Super chỉ xử lý được 240 khung trong 60 giây, tỉ lệ bỏ sót 0,067. Ở 100 mét, Nano Super xử lý 160 khung mà vẫn không bỏ sót ai. Tức là thiết bị yếu thiếu đúng lúc bay thấp; chỗ chậm nhất là thu nhỏ khung 4K trên CPU.

## Slide 26

[Dự phòng. Mở khi được hỏi chi tiết mất mạng.] Không thăm dò, kịch bản mất một nửa số gói kèm mất sóng từ giây 20 đến 35 có tỉ lệ cảnh báo mất trung bình 0,033; có thăm dò thì 0 ở mọi dòng. Độ trễ trung vị đôi khi tăng nhẹ khi thăm dò, nhưng độ trễ lớn nhất luôn giảm.

## Slide 27

[Dự phòng. Mở khi được hỏi cảnh báo thật trông thế nào.] Đây là 12 cảnh báo đầu tiên theo thời gian trên chuỗi v21, không chọn: 7 lần đầu thấy một người, 1 cảnh báo lặp, 4 cảnh báo nhầm, và cả 4 cảnh báo nhầm đều là box nằm trên thuyền.

## Slide 28

[Dự phòng. Mở khi được hỏi nên bay cao bao nhiêu.] Trong mô phỏng, mô hình chính không bỏ sót ai từ 80 mét trở lên; bay thấp là điểm yếu, vì người ra khỏi khung nhanh hơn nên được thấy ít lần hơn. Mô hình gốc thì bỏ sót nhiều ở mọi độ cao, nặng nhất khi bay cao (0,967 ở 160 mét), vì người quá nhỏ với nó.

## Slide 29

[Dự phòng. Mở khi được hỏi mất ack thì sao.] Mỗi cảnh báo gồm hai gói cùng mã: gói toạ độ gửi trước, ảnh cắt chỉ gửi sau khi toạ độ được ack. Mất sóng thì gói nằm trong hàng đợi trên đĩa. Mất ack thì UAV gửi lại, trạm thấy mã đã có thì bỏ qua, nên mỗi cảnh báo được ghi đúng một lần.

## Slide 30

[Dự phòng. Mở khi được hỏi triển khai.] Trên UAV là pipeline Python với YOLO26 và hàng đợi SQLite; ở mặt đất là một máy tính thường chạy trạm bằng FastAPI và SQLite, bản đồ Leaflet đóng gói sẵn nên chạy không cần internet. Hai phía chỉ dùng chung lược đồ bản tin; trạm không cần GPU, không cài PyTorch.

## Slide 31

[Dự phòng. Mở khi được hỏi vị trí tính thế nào.] Từ toạ độ pixel, độ cao, góc nhìn của camera và hướng bay, em chiếu xuống mặt nước coi là phẳng. Sai số GPS, độ cao và hướng được lan truyền thành sai số vị trí; vùng tìm 95% có bán kính 2,448 lần sai số 1σ. Giả định: camera nhìn thẳng xuống, mặt nước phẳng, ống kính không méo.

## Slide 32

[Dự phòng. Mở khi được hỏi có kết hợp hai mô hình không, hay có thử WBF không.] Mô hình chính giỏi người nhỏ, mô hình gốc giỏi người to, nên em thử ba cách kết hợp.
Thứ nhất, ghép theo cỡ: box dưới 45 pixel vào mạng lấy từ mô hình chính, từ 45 pixel lấy từ mô hình gốc. Trên tập lũ AP50 tăng từ 0,1482 lên 0,1681, có ý nghĩa, nhưng vẫn dưới mô hình gốc, và phải chạy hai mô hình, nên chỉ hợp ở trạm.
Thứ hai, bản rẻ: mỗi khung chỉ chạy một mô hình, chọn theo cỡ người dự kiến từ độ cao bay. Trên SeaDronesSee-MOT không khác mô hình chính, vì chỉ 0,150 số khung bay đủ thấp để chọn mô hình gốc.
Thứ ba, gộp hết box của hai mô hình bằng weighted NMS, có so với WBF. Recall tăng mạnh nhưng precision giảm, và không hơn ghép theo cỡ có ý nghĩa. WBF kém nhất trên VisDrone đông người, vì nó hạ điểm của người chỉ một mô hình thấy, mà người nhỏ thường chỉ mô hình chính thấy.

## Slide 33

[Dự phòng. Mở khi được hỏi có huấn luyện thêm cho người nhỏ không, có dán người vào ảnh lũ không, hay có dùng dữ liệu tìm kiếm cứu nạn công khai không.] Em thử ba cách thêm người nhỏ vào dữ liệu huấn luyện. Cả ba đều tinh chỉnh tiếp từ mô hình chính 10 epoch, so với cùng một nhánh đối chứng, quy tắc quyết định ghi trước khi huấn luyện, không chạy trên tập lũ đã khoá.
Thứ nhất, người dưới nước nhỏ hơn, theo Scale Match và SNIP: ghép lưới ảnh AFO thu nhỏ để người dưới nước vào mạng còn 5,2 đến 14,7 pixel. Mô hình học được trên ảnh ghép, AP50 dưới 8 pixel từ 0,0489 lên 0,3636, nhưng không chuyển sang người thật: SeaDronesSee −0,0165 so với nhánh đối chứng, không có ý nghĩa. Không dùng.
Thứ hai, dán người cắt từ VisDrone và AFO, 6 đến 24 pixel, lên 138 khung lũ thật không người. Trên ảnh dán kiểm tra AP50 từ 0,1236 lên 0,5926, nhưng có thể chỉ là học dấu vết dán. Trên 156 khung lũ thật không người, báo nhầm tăng từ 0,083 lên 0,288 box mỗi khung, có ý nghĩa; VisDrone dưới 8 pixel giảm 0,0142 so với mô hình chính, có ý nghĩa. Không dùng.
Thứ ba, người thật: 1.000 ảnh tìm kiếm cứu nạn công khai, 500 HERIDAL và 500 WiSARD, chỉ lấy ảnh có người nhỏ. Trên các chuyến bay để riêng, AP50 từ 0,1619 lên 0,3618, có ý nghĩa, và mọi điều kiện khác đều đạt: báo nhầm trên khung lũ không người 0,083 lên 0,167, chưa có ý nghĩa; SeaDronesSee và VisDrone dưới 8 pixel không kém. Đây là ứng viên, chưa thay mô hình chính: mới một seed, mức tăng đo chủ yếu trên loại ảnh đã thêm, và chưa có tập lũ mới để kiểm.
Bài học: người tạo bằng máy làm mô hình học dấu vết của cách tạo; người thật thì không.

## Slide 34

[Dự phòng. Mở khi được hỏi chi tiết về tăng sáng, gộp nhiều khung hay tăng cường lúc suy luận.] Đây là chi tiết ba trong các cách đã thử. Mỗi cách đều chọn biến thể trên tập val của VisDrone và SeaDronesSee, rồi chạy tập lũ đúng một lần.
Thứ nhất, tăng sáng cả khung, theo góp ý tăng sáng vùng không phát hiện được. CLAHE càng mạnh càng hại: recall người dưới 8 pixel trên VisDrone val giảm tới 0,085. Gamma 0,8 không đổi gì có ý nghĩa trên tập lũ. Và trên ảnh lũ, người ở vùng tối không bị sót nhiều hơn: 0,237 so với 0,213. Nên em không dùng.
Thứ hai, gộp kết quả của vài khung liền trước, chạy ở 10 khung mỗi giây trên SeaDronesSee-MOT. Không giúp, vì người bị sót thường bị sót liên tục: chỉ 0,162 số lần bỏ sót là người đó đã được thấy ở khung xử lý trước. Đây là kết quả sơ bộ, và các chuỗi này hầu như không có người dưới 16 pixel.
Thứ ba, tăng cường lúc suy luận: lật ngang và chạy thêm một lượt ở 1600 pixel rồi gộp box. Cách này có giúp: AP50 của mô hình chính trên tập lũ tăng từ 0,148 lên 0,177, có ý nghĩa. Nhưng mỗi khung phải chạy bốn lần, 89,47 so với 15,86 mili giây trên máy phát triển, và ở cùng precision thì recall trên tập lũ chỉ tăng 0,026, không có ý nghĩa. Gộp bốn lượt bằng weighted NMS 0,55 thay cho NMS mặc định còn tăng thêm AP50: VisDrone test-dev 0,0159, SeaDronesSee-MOT 0,0221, có ý nghĩa; tập lũ không chạy lại. Trên UAV đã không cấu hình nào đạt 8 khung mỗi giây, nên em đề xuất dùng nó ở trạm mặt đất, nhìn lại những khung đã có cảnh báo; phần này chưa làm.

## Hỏi đáp dự kiến

Trả lời ngắn trước, rồi mở slide dự phòng nếu cần. Bảng câu hỏi gốc và nguồn ở `docs/DEMO_BAO_VE.md` (mục "Câu hỏi dễ gặp").

**Không có Jetson thì sao gọi là thiết bị biên?**
Em đo trên GPU T4 và chỉ dùng để so thứ hạng giữa các cấu hình. Thời gian trên Jetson là ước lượng từ mô phỏng thời gian, có ghi rõ giả định và đặt ở bảng riêng. Em không khẳng định thiết bị biên theo kịp; đo trên Jetson thật là việc đầu tiên trong hướng phát triển. [Slide 25]

**Người bao nhiêu pixel thì máy thấy ổn định?**
Tính theo pixel mạng thực sự thấy: dưới 8 pixel thì không dùng được; trên ảnh lũ tốt nhất ở 11 đến 32 pixel, recall 0,319 đến 0,379; trên SeaDronesSee thu nhỏ có kiểm soát, recall từ 0,5 trở lên trong dải 8 đến 45 pixel. Quy tắc "ổn định" là recall điểm từ 0,5 trở lên liền mạch; em đặt sau khi đã thấy đường cong SeaDronesSee, trước khi tính phần tập lũ, và có ghi điều đó. [Slide 11, màn 10]

**Vì sao không phóng to khung khi người quá nhỏ?**
Em đã thử: phóng to khung về 8 pixel khi người dự kiến nhỏ hơn, trên SeaDronesSee thu nhỏ. Không cải thiện có ý nghĩa ở mức nào, mà số ô tăng theo bình phương hệ số phóng to. Nên cách chữa người quá nhỏ là bay thấp hơn hoặc cắt ô giữ độ phân giải, không phải phóng to.

**Camera 4K có giúp không?**
Chỉ khi mạng được thấy độ phân giải đó. Chạy toàn ảnh ở 1280 thì 4K, 1080p, 720p cho người cùng một cỡ khi vào mạng; muốn người từ 8 pixel thì đều chỉ bay tới 52,8 mét. Cắt ô giữ 1:1 thì 4K tới 158,4 mét, nhưng chậm hơn. [Slide 12]

**Thu nhỏ theo độ cao có phải ý tưởng mới không?**
Không. Messmer và cộng sự năm 2022, Ahmed và Pizarro năm 2025 đã làm. Phần của luận văn là đưa nó vào pipeline thiết bị biên theo telemetry từng khung, đo độ chính xác theo cỡ người có khoảng tin cậy, đo cùng lúc khối lượng tính, và nối nó với nhịp xử lý và xác nhận.

**188 khung có đủ để kết luận không?**
188 khung có 509 người. Vì chỉ có 9 nguồn, khoảng tin cậy bootstrap theo nguồn rộng, và một nguồn chiếm 241 người. Em ghi đây là giới hạn. Kết luận chính (tinh chỉnh tăng recall người nhỏ nhưng không tăng AP50) đứng vững cả khi bỏ khung chưa gán nhãn.

**Vì sao mô hình đã tinh chỉnh lại kém mô hình gốc trên ảnh lũ?**
Chỉ kém về AP50. Tinh chỉnh tăng recall người dưới 16 pixel, nhưng precision giảm (0,287 so với 0,615), báo nhầm dồn ở video 480p và ở đám đông. Mô hình gốc thận trọng hơn và mạnh hơn rõ với người lớn. Hướng sửa: chọn ngưỡng riêng cho cảnh lũ trên một tập lũ khác, hoặc thêm ảnh lũ không có người làm mẫu âm. Mẫu âm đã thử một lần và dừng trước khi huấn luyện nhánh mẫu âm: riêng việc tinh chỉnh tiếp đã kéo mAP50 val từ 0,782 xuống 0,77729, nên cần huấn luyện lại từ đầu.

**Không có người nhỏ trên cảnh lũ để học, sao không dán người vào ảnh lũ?**
Em đã thử. Em dán người cắt từ VisDrone và AFO, 6 đến 24 pixel, lên 138 khung lũ thật đã duyệt không người, rồi tinh chỉnh tiếp, quy tắc ghi trước khi huấn luyện. Trên ảnh dán kiểm tra, AP50 từ 0,1236 lên 0,5926, nhưng ảnh kiểm tra dùng cùng cách dán nên có thể mô hình chỉ học dấu vết dán. Trên 156 khung lũ thật không người, báo nhầm tăng từ 0,083 lên 0,288 box mỗi khung, có ý nghĩa. Không đạt quy tắc, không dùng. [Slide 33]

**Có dùng dữ liệu tìm kiếm cứu nạn công khai không?**
Có, sau cùng. Em thêm 1.000 ảnh người thật từ HERIDAL và WiSARD, chỉ lấy ảnh người nhỏ, chia đều theo chuyến bay, rồi tinh chỉnh tiếp; quy tắc ghi trước khi huấn luyện. Đây là cải tiến dữ liệu duy nhất đạt quy tắc: trên ảnh tìm kiếm cứu nạn để riêng, AP50 từ 0,1619 lên 0,3618, có ý nghĩa; không mất người nhỏ ở VisDrone, không kém ở SeaDronesSee. Báo nhầm trên khung lũ không người tăng từ 0,083 lên 0,167, chưa có ý nghĩa. Em coi đây là ứng viên: một seed, và chưa có tập lũ mới để kiểm trên cảnh lũ. [Slide 33]

**Khung có đám đông chưa gán nhãn, sao không sửa?**
Tập đã khoá trước khi chạy mô hình. Sửa nhãn sau khi xem kết quả là chỉnh dữ liệu theo mô hình. Em giữ số của tập đã khoá làm số chính và báo thêm số khi bỏ khung đó; kết luận không đổi.

**Ảnh trong demo có phải chọn khung đẹp không?**
Không. Ba quy tắc chọn khung được ghi trước khi khoá tập: khung nhiều người nhỏ nhất, khung tiêu biểu, và khung mô hình sai nhiều nhất. Có một khung mô hình làm sai rõ.

**Cô góp ý tăng sáng vùng không phát hiện được, em đã thử chưa?**
Đã thử, kết quả âm. CLAHE ở ba mức và gamma 0,8, 0,6, chọn trên tập val. CLAHE càng mạnh càng mất người nhỏ: recall dưới 8 pixel trên VisDrone val giảm 0,028, 0,061, 0,085. Gamma 0,8 không đổi gì có ý nghĩa trên tập lũ ở IoU 0,5. Trên VisDrone, người ở vùng tối khó hơn thật (0,573 so với 0,693) nhưng không cách tăng sáng nào giúp họ; trên ảnh lũ, vùng tối không phải nơi bị sót nhiều (0,237 so với 0,213). Hướng đúng hơn là tăng cường độ sáng lúc huấn luyện hoặc mô-đun tăng sáng học cùng bộ phát hiện như IA-YOLO, cần huấn luyện lại. [Slide 13, chi tiết slide 34]

**Giảm tốc video, xử lý dày hơn và gộp nhiều khung thì sao?**
Em đã chạy mô hình chính ở 10 khung mỗi giây trên cả 23 chuỗi SeaDronesSee-MOT, gộp box của 2 khung xử lý trước theo khoảng cách tâm, chỉ dùng khung quá khứ để vẫn chạy được thời gian thực. Chọn trên 12 chuỗi train, kiểm trên 11 chuỗi val: AP50 tăng 0,026 không có ý nghĩa, còn ở cùng precision thì recall giảm 0,030. Lý do: người bị sót thường bị sót liên tục, chỉ 0,162 số lần sót là đã được thấy ở khung trước. Sơ bộ, vì các chuỗi này hầu như không có người dưới 16 pixel. Thông tin nhiều khung nên đưa vào trong mạng, cần huấn luyện lại. [Slide 13, chi tiết slide 34]

**Còn kỹ thuật nào khác giúp phát hiện người nhỏ?**
Em đã thử mười hai cách ngoài mô hình chính, gom trong bảng 7.15; ba cách giúp: ghép hai mô hình theo cỡ, tăng cường lúc suy luận, và thêm ảnh tìm kiếm cứu nạn thật khi huấn luyện. Cách cho AP50 tập lũ cao nhất là tăng cường lúc suy luận: lật ngang và thêm một lượt ở 1600 pixel. Trên VisDrone val, AP50 dưới 8 pixel tăng 0,040; trên tập lũ AP50 tăng từ 0,148 lên 0,177, có ý nghĩa, cao hơn ghép hai mô hình nhưng vẫn dưới mô hình gốc. Một phần recall tăng là do thêm box: ở cùng precision recall tập lũ chỉ tăng 0,026, không có ý nghĩa. Và chậm: 89,47 so với 15,86 mili giây mỗi ảnh trên máy phát triển. Gộp bốn lượt bằng weighted NMS 0,55 thay NMS mặc định còn tăng thêm: VisDrone test-dev 0,0159, SeaDronesSee-MOT 0,0221, có ý nghĩa. Nên không bật trên UAV, mà đề xuất cho trạm mặt đất. [Slide 13, chi tiết slide 34]

**Có thử WBF hay gộp box kiểu khác không?**
Có. Em gộp hợp box của hai mô hình bằng NMS, weighted NMS và WBF, chọn trên tập val của VisDrone và SeaDronesSee, chọn được weighted NMS ở IoU 0,5. Trên SeaDronesSee-MOT nó hơn mô hình chính 0,0973 có ý nghĩa, nhưng do đổi precision lấy recall (precision 0,6435 xuống 0,4954), và không hơn ghép theo cỡ có ý nghĩa; trên VisDrone test-dev còn kém ghép theo cỡ 0,0061. WBF kém nhất ở cảnh đông, đúng như nghiên cứu 2026 về suy luận cắt ô. Em không bật. Còn khi gộp bốn lượt của tăng cường lúc suy luận, cũng chọn trên hai tập val, weighted NMS 0,55 hơn NMS 0,7 có ý nghĩa trên cả VisDrone test-dev (+0,0159) và SeaDronesSee-MOT (+0,0221), nên dùng kèm khi chạy ở trạm. [Slide 32, slide 13]

**Sao không chọn mô hình theo độ cao cho rẻ?**
Em đã thử: mỗi khung một mô hình, chọn theo cỡ người dự kiến từ độ cao, ngưỡng 45 pixel lấy nguyên từ lần ghép theo cỡ. Trên SeaDronesSee-MOT không khác mô hình chính (−0,006). Bay tìm kiếm thường đủ cao nên quy tắc gần như luôn chọn mô hình chính; người to trên UAV đã được xử lý bằng thu nhỏ theo độ cao. [Slide 32]

**Vì sao pipeline dùng ngưỡng 0,1 mà chấm điểm ở 0,25?**
Ngưỡng thấp để giảm bỏ sót; báo nhầm thêm ra được lọc bởi xác nhận nhiều khung, vì báo nhầm hiếm khi lặp lại ở cùng một vị trí mặt đất qua nhiều khung. Ngưỡng 0,25 là ngưỡng chung để so recall vận hành giữa các mô hình. Em đã thử ngưỡng riêng theo cỡ box, không giúp.

**Vì sao bootstrap theo video, không theo ảnh?**
Các khung cùng một video chung cảnh và độ cao, nên lỗi của mô hình trên chúng tương quan. Coi chúng độc lập thì khoảng tin cậy hẹp giả. Vì vậy với SeaDronesSee và tập lũ, em lấy mẫu lại theo video, tức theo nguồn.

**Vì sao không dùng ByteTrack?**
Ở 2 khung mỗi giây, box của cùng một người ở hai khung liền nhau gần như không chồng nhau, nên ByteTrack tạo track mới gần như mỗi khung. Gom theo vị trí mặt đất thì xác nhận được 12 trên 19 người, ByteTrack 2. Nhưng ở 10 khung mỗi giây ByteTrack lại tốt hơn vì ít báo nhầm, nên lựa chọn phụ thuộc nhịp xử lý. [Slide 15]

**Sao có nhiều cảnh báo lặp?**
GPS của drone trôi làm một người tách thành nhiều cụm trên mặt đất. Trạm gộp các cảnh báo gần nhau thành một sự cố, không bỏ cảnh báo nào. [Slide 17]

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
