# Lời thuyết trình bảo vệ (tiếng Việt)

Dùng cùng `runs/slides/FloodEye_defence_VI.pptx` (bản tiếng Việt để chuẩn bị; 25 slide chính và 12 slide dự phòng sau slide cảm ơn). Bản trình chiếu trước hội đồng là `FloodEye_defence_EN.pptx`, cùng thứ tự slide, lời nói tiếng Anh ở `THUYET_TRINH_EN.md`. Tổng khoảng 20 phút: slide khoảng 15 phút, demo khoảng 5 phút. Mỗi mục `## Slide N` dưới đây được `runs/slides/build_deck.js` chép vào ghi chú người nói của bản tiếng Việt (sửa ở đây rồi dựng lại slide). Chỉ dẫn thao tác trong ngoặc vuông.

Trọng tâm là kỹ thuật: slide 6–15 đi qua từng kỹ thuật tìm người nhỏ (cách làm, chạy ở đâu, một hai số), slide 16–22 các kỹ thuật cho tốc độ và hệ thống. Số chép từ quyển (`docs/thesis/`, chương 4, 7) và `docs/DEMO_BAO_VE.md`, không thêm số mới; ở đây dùng dấu phẩy thập phân như tài liệu tiếng Việt. Thuật ngữ theo `THUAT_NGU.md`. Ba điều không nói: thiết bị biên "theo kịp" hay "thời gian thực"; kết quả mô phỏng như đo thật; thời gian Jetson như số đo.

Thiếu giờ: bỏ slide 14 (nói một câu ở slide 15: "các cách còn lại không giúp: P2, tăng sáng, gộp nhiều khung, nhìn lại ảnh cắt, chọn hay hợp mô hình"), rồi slide 17, rồi slide 22; trong demo bỏ màn 10, rồi màn 1. Slide 26–37 là dự phòng: không chiếu, chỉ mở khi được hỏi (trong PowerPoint gõ số slide rồi Enter để nhảy tới).

## Slide 1

[0:20] Em chào thầy cô và hội đồng. Em là Mai Trần Huy. Đề tài của em là FloodEye: phát hiện người kích thước nhỏ từ ảnh UAV trong vùng ngập lụt, chạy trên thiết bị biên. Phần lớn bài trình bày là các kỹ thuật em đã xây dựng và kiểm chứng; cuối bài có một demo ngắn.

## Slide 2

[0:50] Bài toán khó vì ba ràng buộc.
Thứ nhất, người rất nhỏ. Trong tập test lũ em tự gán nhãn, 88 trên 509 người nhỏ hơn 8 pixel, thêm 205 người từ 8 đến 16 pixel.
Thứ hai, máy tính trên UAV yếu, không xử lý được mọi khung của video 4K.
Thứ ba, đường truyền về mặt đất không ổn định; trong vùng lũ mạng có thể mất hàng chục giây.
Vì vậy FloodEye làm việc ngay trên UAV: phát hiện người, ước lượng vị trí, xác nhận qua nhiều khung, rồi chỉ gửi cảnh báo nhỏ về bản đồ ở trạm mặt đất.

## Slide 3

[0:45] Ba câu hỏi nghiên cứu.
Câu 1, độ chính xác: phát hiện người nhỏ tốt đến đâu, và kỹ thuật nào giúp.
Câu 2, tốc độ: cấu hình nào đủ nhanh trên thiết bị biên mà vẫn giữ recall cao nhất.
Câu 3, hệ thống: báo nhầm, bỏ sót, độ trễ cảnh báo, và cách xác nhận chịu được sai số GPS.
Một luận điểm nối ba câu: UAV vốn biết độ cao, vị trí và hướng bay, và dữ liệu bay đó giúp cả ba.

## Slide 4

[0:35] Hệ thống có hai phía. Trên UAV [chỉ hàng trên]: lấy mẫu khung, phát hiện người, đổi mỗi box ra vị trí mặt đất, xác nhận qua nhiều khung, và ghi mọi cảnh báo xuống đĩa trước khi gửi. Ở trạm mặt đất [chỉ hàng dưới]: nhận cảnh báo, gộp cảnh báo của cùng một người thành sự cố, xếp hạng trên bản đồ. UAV không gửi video, chỉ gửi bản tin nhỏ.

## Slide 5

[0:45] Dữ liệu. Chưa có tập lũ đủ lớn để huấn luyện, nên em huấn luyện trên dữ liệu công khai: VisDrone, ảnh drone đô thị rất nhiều người nhỏ, và AFO, người dưới nước. SeaDronesSee dùng để đánh giá vì là bộ có nhãn duy nhất kèm độ cao thật.
Để đánh giá trên cảnh lũ, em gán nhãn 188 khung từ 9 video lũ, 509 người, và khoá bằng mã băm trước khi chạy mô hình nào. Không tham số nào được chọn trên tập này; khoảng tin cậy lấy bằng bootstrap theo 9 nguồn.

## Slide 6

[0:35] Đây là bản đồ các kỹ thuật cho người nhỏ. Kỹ thuật có thể tác động ở ba chỗ: vào điểm ảnh trước khi vào mạng, vào mạng và dữ liệu huấn luyện, và vào các box sau khi ra khỏi mạng.
Ba ô đậm là luồng chính. Mười hai ô nhạt là các cách em đã thử dưới dạng tuỳ chọn, mỗi cách có quy tắc quyết định viết ra trước khi chạy. Em đi qua từng kỹ thuật, mỗi slide một kỹ thuật, rồi quay lại bản đồ này ở cuối.

## Slide 7

[0:50] Kỹ thuật thứ nhất: tinh chỉnh trên đúng dữ liệu. Mô hình gốc là YOLO26s huấn luyện sẵn trên COCO.
Thêm VisDrone dạy được người nhỏ: AP50 dưới 8 pixel trên VisDrone val từ 0,167 lên 0,554. Nhưng chỉ ảnh đô thị thì mất người dưới nước, nên em thêm AFO; đó là mô hình chính, 0,568 trên AFO test. Thêm C2A, với người dán cỡ lớn, làm người nhỏ kém đi, nên không dùng.
Trên tập lũ có đánh đổi: recall dưới 8 pixel tăng từ 0,057 lên 0,182, nhưng AP50 giảm, vì mô hình tinh chỉnh cũng báo nhầm nhiều hơn. Điểm cần nhớ: dữ liệu quyết định mô hình học được gì.

## Slide 8

[0:35] Kỹ thuật thứ hai: chia ô theo lô. Thu khung 4K về 640 pixel làm mọi người nhỏ đi 6 lần. Nên khung được cắt thành ô 640 pixel chồng nhau 20%, 32 ô cho 4K, và khác SAHI, mọi ô đi qua mạng trong một lô, hợp với TensorRT. Box bị mép ô cắt được gộp theo giao trên hộp nhỏ hơn.
Trên tập lũ, chia ô tăng recall có ý nghĩa. Nhưng chia ô khung 4K bay thấp ở cỡ gốc lại đưa cho mô hình người cỡ lớn mà nó không được học, precision còn 0,065. Điều đó dẫn tới ý tiếp theo.

## Slide 9

[0:40] Phép đo then chốt: điều quyết định là cỡ người ở đầu vào mạng, không phải trên ảnh.
Trên SeaDronesSee thu nhỏ, mô hình chính phát hiện tốt từ 6 đến 45 pixel ở đầu vào; mô hình gốc ngược lại, 45 đến 256 pixel. Dưới 4 pixel không mô hình nào thấy ai, và trên tập lũ mô hình chính bỏ sót 105 trên 115 người dưới 8 pixel ở đầu vào.
Mỗi mô hình có một cửa sổ cỡ. Ba kỹ thuật tiếp theo dùng cửa sổ này theo ba cách.

## Slide 10

[0:45] Kỹ thuật thứ ba: thu nhỏ khung theo độ cao. Từ độ cao và camera, bề rộng người dự kiến là 0,5 mét nhân f chia h, tính bằng pixel. Em thu khung để người còn khoảng 10 pixel, không bao giờ phóng to, rồi chia ô và phát hiện. Định vị luôn dùng pixel gốc.
Trên SeaDronesSee 4K, AP50 của mô hình chính từ 0,235 khi chia ô ở cỡ gốc lên 0,531, và khung ở khoảng 40 mét chỉ cần 6 ô thay vì 32. Mô hình gốc không được lợi gì: cách này sửa đúng điểm yếu của mô hình tinh chỉnh.
Đổi tỉ lệ theo độ cao đã có công trình trước; phần của em là tính từng khung từ dữ liệu bay, đo theo cỡ người và trên cả luồng.

## Slide 11

[0:40] Kỹ thuật thứ tư, cho khi không biết độ cao, như video lũ: ghép hai mô hình sau khi phát hiện. Với mỗi box em tính cỡ ở đầu vào mạng; dưới 45 pixel giữ box của mô hình chính, từ 45 pixel giữ box của mô hình gốc. Ngưỡng 45 chọn trên SeaDronesSee, chỗ hai mô hình cắt nhau.
Áp một lần lên tập lũ, AP50 từ 0,1482 lên 0,1681, có ý nghĩa, chủ yếu nhờ người lớn. Vẫn thấp hơn mô hình gốc, và cần hai lượt suy luận mỗi khung, nên là tuỳ chọn ở trạm mặt đất.

## Slide 12

[0:45] Kỹ thuật thứ năm: tăng cường lúc suy luận. Khung được dự đoán bốn lần: gốc, lật ngang, phóng to 1600 pixel, và cả hai. Lượt phóng to cho người nhỏ thêm pixel. Bốn bộ box được gộp bằng weighted NMS, tức lấy trung bình các box chồng nhau theo độ tin cậy thay vì giữ một box.
Trên tập lũ, AP50 của mô hình chính từ 0,148 lên 0,177, có ý nghĩa, mức tăng lớn nhất. Weighted NMS tăng thêm 0,0159 trên VisDrone test-dev và 0,0221 trên SeaDronesSee-MOT. Nhưng chậm, 89,47 so với 15,86 mili giây mỗi ảnh, nên thuộc về trạm mặt đất.

## Slide 13

[0:50] Thứ sáu: thêm người nhỏ vào dữ liệu huấn luyện. Ba cách, mỗi cách so với một nhánh đối chứng huấn luyện y hệt.
Người bơi nhỏ hơn bằng cách ghép ảnh AFO thu nhỏ: mô hình học được ảnh ghép nhưng không học được người thật. Dán người nhỏ lên khung lũ không người: báo nhầm trên khung lũ thật không người tăng từ 0,083 lên 0,288 box mỗi khung. Không dùng.
Ảnh tìm kiếm cứu nạn thật từ HERIDAL và WiSARD: AP50 trên chuyến bay cứu nạn để riêng từ 0,1619 lên 0,3618, và báo nhầm trên ảnh lũ không tăng có ý nghĩa. Đây là ứng viên, vì mới một seed và chưa có tập lũ mới để kiểm.
Bài học: người tạo bằng máy dạy mô hình dấu vết của cách tạo; người thật thì chuyển được.

## Slide 14

[0:50] Sáu ý tưởng không giúp, và vì sao.
Đầu P2 tăng rất ít dưới 8 pixel so với dữ liệu. Tăng sáng làm hại người nhỏ, và người bị sót trên ảnh lũ không nằm ở vùng tối. Chọn một mô hình theo độ cao gần như luôn chọn mô hình chính. Hợp mọi box của hai mô hình đổi precision lấy recall và không hơn ghép theo cỡ. Gộp nhiều khung không được vì bỏ sót kéo dài: chỉ 0,162 số người bị sót được thấy ở khung trước. Và nhìn lại ảnh cắt cảnh báo bỏ được báo nhầm nhưng cũng bỏ 26 trên 68 cảnh báo đúng.

## Slide 15

[0:25] Quay lại bản đồ, giờ tô màu theo kết quả. Mười hai cách đã thử, ba cách giúp, màu xanh và cam: ghép hai mô hình, tăng cường lúc suy luận với weighted NMS, và ảnh cứu nạn thật. Thông điệp: đổi mạng hay đổi điểm ảnh không tìm thêm được người nhỏ; dữ liệu, cỡ ở đầu vào, và nhìn thêm ở cỡ lớn hơn thì có.

## Slide 16

[0:40] Câu hỏi 2, tốc độ. Không có Jetson, em đo trên T4 của Kaggle, chỉ để so thứ hạng.
TensorRT FP16 nhanh hơn PyTorch từ 1,833 đến 3,028 lần, gần như không mất gì. INT8 nén độ tin cậy, nên ở cùng ngưỡng recall dưới 8 pixel giảm một nửa; không dùng. FP16 cùng thu nhỏ theo độ cao có recall cao nhất trên biên Pareto, 11,58 khung mỗi giây ở p95.
Với Jetson em chỉ có ước lượng: Orin NX và Orin Nano Super xử lý khoảng 4 trên 8 khung mỗi giây cần khi bay thấp. Em không khẳng định thiết bị biên theo kịp.

## Slide 17

[0:35] Thứ bảy: tốc độ xử lý theo độ cao. Một người ở trong khung trong thời gian bằng chiều dài vùng chụp chia tốc độ bay, nên ở F khung mỗi giây người đó được thấy K lần, và cảnh báo cần 3 lần.
Nên tốc độ được tính lại sau mỗi khung. Trong mô phỏng ở 30 mét, tỉ lệ bỏ sót từ 0,567 khi cố định 2 khung mỗi giây xuống 0,033, còn ở 120 mét UAV chạy 71,7 khung mỗi phút thay vì 120 mà không bỏ sót ai. Đây là mô phỏng và lạc quan.

## Slide 18

[0:30] Câu hỏi 3. Thứ tám: từ pixel ra vị trí mặt đất. Độ lệch pixel nhân GSD cho số mét phía trước và bên phải, xoay theo hướng bay thành bắc và đông. Sai số GPS chiếm phần lớn, nên trạm vẽ vùng tìm kiếm 95%, bán kính 2,448 sigma, không phải vòng 1 sigma: ở GPS sigma 3 mét vòng 1 sigma chỉ chứa 0,278 số người, vùng 95% chứa tất cả. Lệch la bàn được hiệu chỉnh từ hướng đi của GPS.

## Slide 19

[0:40] Thứ chín: xác nhận người trên mặt đất, không phải trong ảnh. Ở 2 khung mỗi giây, box của cùng một người gần như không chồng nhau, IoU trung vị 0,46 so với 0,93 ở 30 khung mỗi giây, nên bộ bám ảnh như ByteTrack mở track mới ở mỗi khung.
Em gom phát hiện theo vị trí mặt đất trong 3 mét; ba lần thấy trong 5 giây thành một cảnh báo. Trên chuỗi thật v21, cách này cảnh báo được 12 trên 19 người, ByteTrack được 2. Ở 10 khung mỗi giây ByteTrack lại ít báo nhầm hơn, nên lựa chọn tuỳ tốc độ xử lý.

## Slide 20

[0:30] Thứ mười: hàng đợi gửi. Mỗi cảnh báo được ghi vào SQLite trước khi gửi, toạ độ đi trước, ảnh cắt đi sau khi được xác nhận. Chỉ chờ lùi dần thì có thể chờ tới 30 giây sau khi mạng trở lại, nên em thêm dò đường truyền: im lặng 2 giây thì thử tin cũ nhất, qua được thì gửi hết. Trong mô phỏng không mất cảnh báo nào, và độ trễ lớn nhất khi mất một nửa số gói giảm từ 41,167 xuống 8,333 giây.

## Slide 21

[0:30] Ở trạm mặt đất, cảnh báo trong 5 mét và 300 giây nhập vào một sự cố, không cảnh báo nào bị bỏ: trên v21, 37 cảnh báo thành 19 sự cố. Mỗi sự cố có điểm ưu tiên là tổng các phần có giải thích: nhãn của người trực, độ tin cậy, số UAV, sự cố lân cận và thời gian chờ. Trọng số cố định, không học, vì không có dữ liệu cứu nạn thật để học.

## Slide 22

[0:30] Cuối cùng, cửa sổ cỡ người cho ra một dải bay. Với 4K, chia ô và thu nhỏ, người rộng 0,5 mét tìm được từ 24 đến 120 mét trên đường điện phân phối, và từ 76 mét khi gần đường dây 500 kV. Chạy ảnh nguyên ở 1280 thì trần là 52,8 mét với mọi camera: camera 4K vô ích nếu không chia ô. Đây là phép tính, chưa bay thử.

## Slide 23

[0:40] Tóm lại. Đóng góp: tập test lũ đã khoá và cách đánh giá theo cỡ người; phát hiện theo cỡ, gồm thu nhỏ theo độ cao, ghép mô hình theo dải cỡ đo được và dải bay, cùng mười hai kỹ thuật thử bằng quy tắc cố định, ba cách giúp; và xác nhận trên mặt đất ở tốc độ xử lý thấp. Kèm một hệ thống trọn vẹn có các bộ mô phỏng.
Giới hạn là có thật: tập lũ nhỏ và một người gán nhãn, chưa bay thật và không có Jetson, phần lớn câu hỏi 3 dựa trên mô phỏng.
Tiếp theo: đo trên Jetson thật, thu video lũ có dữ liệu bay, huấn luyện với ảnh cứu nạn đủ ba seed, và cho trạm nhìn lại có tăng cường. Bây giờ em xin demo.

## Slide 24

[Chuyển sang màn trình chiếu `http://127.0.0.1:8600`, phím F toàn màn hình. Mạch: màn 0, 1, 9, 10, 6, 5, 8 (màn 7 Giới hạn mở bằng phím 7 nếu còn giờ, vì slide 23 đã nói giới hạn); phím → sang màn tiếp, phím cách là hành động chính. Thao tác chi tiết ở `docs/DEMO_BAO_VE.md`.]

[Màn 0, khoảng 0:35. Im vài giây, rồi phím cách.] Đây là một người. Chỉ 7,9 nhân 14,1 pixel trên ảnh UAV. Người này có diện tích nhãn trung vị trong khung, em không chọn tay. [Phím cách: máy quay lùi ra.]

[Màn 1, khoảng 1:00. Phím cách, mời một thầy cô bấm 20 giây.] Thầy cô thử bấm vào mọi người mà thầy cô tìm thấy. [Hết giờ, bấm Mô hình gốc, rồi Đã tinh chỉnh.] Khung này có 69 người có nhãn. Mô hình gốc thấy 11. Mô hình đã tinh chỉnh thấy 27, nhưng 42 box của nó không khớp nhãn nào. Nhãn do một người gán, và có người thấy rõ mà chưa có nhãn.

[Màn 9, khoảng 1:00. Phím cách: video chạy, tự dừng ở khung 300.] Đây là video lũ thật, 21 giây, không cắt ghép, không có telemetry. Thầy cô thấy bao nhiêu người? [Phím cách: lớp mô hình hiện.] Có 21 người; máy thấy 5. [Phím cách: chạy tiếp, dừng ở khung 600.] Khung này có 67 người; máy thấy 19, bỏ sót 48. Trong 67 người này, 48 người dưới 16 pixel. [Phím cách: màn kết.] Trên các khung đã gán nhãn của video: thấy 48 trên 241 người, báo nhầm 19, ở ngưỡng vận hành. Đây không phải AP50.

[Màn 10 Thước pixel, khoảng 0:50. Phím cách: người thu nhỏ dần, mỗi mức gần 2 giây; phím cách lần nữa để dừng.] Đây là cùng một người trong ảnh SeaDronesSee, chọn theo nhãn chứ không theo kết quả. Em thu nhỏ cả khung, giống như bay cao dần; góc phải ghi khung đã thu nhỏ bao nhiêu lần. Mô hình chạy thật ở từng mức. [Ở 16 px.] Mô hình gốc mất người này từ 16 pixel; mô hình chính vẫn thấy. [Tới 4 px.] Ở 4 pixel người này vẫn được thấy, nhưng đó chỉ là một người. Đường cong bên phải là số đo trên nhiều người: ở cỡ 4 đến 6 pixel, trên SeaDronesSee chỉ khoảng một phần tư được thấy, trên ảnh lũ còn ít hơn nhiều. Đó là lý do em nói dưới 8 pixel thì không dùng được.

[Màn 6, khoảng 1:15. Khi bản đồ có vài điểm, phím cách cắt sóng; chờ vài cảnh báo kẹt; phím cách nối lại.] Bây giờ em cắt sóng. Cảnh báo dồn lại trong hàng đợi trên UAV. [Nối lại.] Các điểm vàng là cảnh báo được gửi bù. Không cảnh báo nào mất. Lưu ý 37 cảnh báo không phải 37 người: 12 người, 13 cảnh báo nhầm, 12 cảnh báo lặp. Đường truyền ở đây là công tắc giả lập, nhưng hàng đợi là mã thật chạy trên UAV.

[Màn 5, khoảng 0:50. Mời một thầy cô khác chọn ảnh cần cử thuyền, 20 giây.] Bây giờ thầy cô là chỉ huy cứu hộ. Thầy cô sẽ cử thuyền tới cảnh báo nào? Đây là 12 cảnh báo đầu tiên theo thời gian, không chọn: 7 người, 1 cảnh báo lặp, 4 cảnh báo nhầm. Đó là lý do mỗi cảnh báo kèm một ảnh cắt nhỏ. Luận văn chưa đo người điều phối phân loại đúng được bao nhiêu.

[Màn 7, ngoài mạch, chỉ khi còn giờ: phím 7. Đọc từng dòng.] Trước khi thầy cô hỏi, đây là những giới hạn của đề tài. [Đọc các dòng trên màn.]

[Màn 8, khoảng 0:30. Để chạy 12 giây, im lặng ở câu cuối.] Mô hình gốc bỏ sót người mà ta thấy lúc mở đầu; sau tinh chỉnh thì mô hình thấy. Nhưng 42 người trong ảnh này vẫn chưa được thấy. Đó là việc tiếp theo.

[Quay về PowerPoint, sang slide 25.]

## Slide 25

[0:15] Em xin cảm ơn thầy cô. Mỗi câu hỏi một ý: dữ liệu và cỡ ở đầu vào mạng quan trọng nhất, mười hai kỹ thuật thêm thì ba cách giúp; FP16 cùng thu nhỏ theo độ cao, tốc độ Jetson mới là ước lượng; và nhóm trên mặt đất ở tốc độ thấp, cùng hàng đợi không mất cảnh báo. Em xin lắng nghe câu hỏi của hội đồng.
[Để slide này trong lúc hỏi đáp; câu hỏi dễ gặp ở `docs/DEMO_BAO_VE.md`.]

## Slide 26

[Dự phòng. Mở khi được hỏi số cụ thể trên tập lũ.] Đọc hai dòng mô hình gốc và mô hình chính. Nhấn mạnh: khoảng tin cậy rộng vì chỉ có 9 nguồn; tinh chỉnh tăng recall ở nhóm dưới 16 pixel, còn AP50 thì mô hình gốc cao nhất ở mọi cách tính.

## Slide 27

[Dự phòng. Mở khi được hỏi vì sao chọn mô hình trên tập lũ khác với VisDrone.] Trên VisDrone các mô hình tinh chỉnh đều trên 0,5, mô hình gốc 0,269; trên SeaDronesSee và tập lũ mô hình gốc đứng đầu. Tập lũ giống SeaDronesSee chứ không giống VisDrone: bộ đô thị đo người nhỏ trên phố, không đo báo nhầm trên nước, mái nhà và đám đông. Bỏ khung đám đông thiếu nhãn thì khoảng cách hẹp lại nhưng thứ tự giữ nguyên.

## Slide 28

[Dự phòng. Mở khi được hỏi chi tiết ghép hai mô hình.] So với mô hình chính, ghép tăng 0,0199 trên toàn bộ, có ý nghĩa, và 0,1048 trên 32 pixel; so với mô hình gốc vẫn thấp hơn 0,1007. Dưới 8 pixel recall của ghép bằng mô hình chính, cao hơn hẳn mô hình gốc. Trên VisDrone test-dev ghép hơi kém ở trên 32 pixel, vì ở đó mô hình chính đã học người lớn của cùng bộ dữ liệu.

## Slide 29

[Dự phòng. Mở khi được hỏi vì sao chọn FP16 mà không chọn INT8.] INT8 nhanh nhất khi chạy toàn ảnh nhưng recall vận hành thấp hơn. Cấu hình được chọn là FP16 thu nhỏ về 10 pixel: 11,58 khung mỗi giây ở p95, recall vận hành 0,580, AP50 0,534, cao nhất trên biên Pareto. Cắt ô ở độ phân giải gốc vừa chậm vừa kém hơn.

## Slide 30

[Dự phòng. Mở khi được hỏi thiết bị yếu có dùng được không.] Đây là mô phỏng, cấu hình Jetson là ước lượng, không phải số đo. Ở 30 mét, Orin NX và Orin Nano Super chỉ xử lý được 240 khung trong 60 giây, tỉ lệ bỏ sót 0,067. Ở 100 mét, Nano Super xử lý 160 khung mà vẫn không bỏ sót ai. Tức là thiết bị yếu thiếu đúng lúc bay thấp; chỗ chậm nhất là thu nhỏ khung 4K trên CPU.

## Slide 31

[Dự phòng. Mở khi được hỏi sai số vị trí hay mất mạng.] Bảng trên: chỉ nhiễu GPS ở 50 mét, vùng 95% chứa mọi người tới sigma 3 mét và 0,833 ở sigma 5 mét. Bảng dưới: Không thăm dò, kịch bản mất một nửa số gói kèm mất sóng từ giây 20 đến 35 có tỉ lệ cảnh báo mất trung bình 0,033; có thăm dò thì 0 ở mọi dòng. Độ trễ trung vị đôi khi tăng nhẹ khi thăm dò, nhưng độ trễ lớn nhất luôn giảm.

## Slide 32

[Dự phòng. Mở khi được hỏi yêu cầu.] Em đối chiếu 23 yêu cầu ở chương 3 với bằng chứng. 17 yêu cầu đạt, một trong đó chỉ bằng mô phỏng. 3 chức năng cho người trực đã có nhưng chưa thử với lực lượng cứu nạn. 2 yêu cầu đạt một phần: chạy trên Jetson, và độ chính xác với người nhỏ nhất. 1 yêu cầu, thông lượng trên thiết bị biên, chưa kiểm chứng được vì không có Jetson.

## Slide 33

[Dự phòng. Mở khi được hỏi người bao nhiêu pixel thì thấy.] Khung SeaDronesSee 4K được thu nhỏ 1 đến 6 lần và chia ô một-một, nên số pixel trên người là biến duy nhất. Dưới 4 pixel không mô hình nào thấy; ở 4 đến 6 pixel mô hình chính thấy 0,256, mô hình gốc gần như không ai; mô hình chính cần khoảng 6 đến 8 pixel để recall gần 0,5, và từ 45 pixel thì kém hơn mô hình gốc.

## Slide 34

[Dự phòng. Mở khi được hỏi cảnh báo thật trông thế nào.] Đây là 12 cảnh báo đầu tiên theo thời gian trên chuỗi v21, không chọn: 7 lần đầu thấy một người, 1 cảnh báo lặp, 4 cảnh báo nhầm, và cả 4 cảnh báo nhầm đều là box nằm trên thuyền.

## Slide 35

[Dự phòng. Mở khi được hỏi nên bay cao bao nhiêu.] Trong mô phỏng, mô hình chính không bỏ sót ai từ 80 mét trở lên; bay thấp là điểm yếu, vì người ra khỏi khung nhanh hơn nên được thấy ít lần hơn. Mô hình gốc thì bỏ sót nhiều ở mọi độ cao, nặng nhất khi bay cao (0,967 ở 160 mét), vì người quá nhỏ với nó.

## Slide 36

[Dự phòng. Mở khi được hỏi mất ack thì sao.] Mỗi cảnh báo gồm hai gói cùng mã: gói toạ độ gửi trước, ảnh cắt chỉ gửi sau khi toạ độ được ack. Mất sóng thì gói nằm trong hàng đợi trên đĩa. Mất ack thì UAV gửi lại, trạm thấy mã đã có thì bỏ qua, nên mỗi cảnh báo được ghi đúng một lần.

## Slide 37

[Dự phòng. Mở khi được hỏi triển khai.] Trên UAV là pipeline Python với YOLO26 và hàng đợi SQLite; ở mặt đất là một máy tính thường chạy trạm bằng FastAPI và SQLite, bản đồ Leaflet đóng gói sẵn nên chạy không cần internet. Hai phía chỉ dùng chung lược đồ bản tin; trạm không cần GPU, không cài PyTorch.

## Hỏi đáp dự kiến

Trả lời ngắn trước, rồi mở slide dự phòng nếu cần. Bảng câu hỏi gốc và nguồn ở `docs/DEMO_BAO_VE.md` (mục "Câu hỏi dễ gặp").

**Không có Jetson thì sao gọi là thiết bị biên?**
Em đo trên GPU T4 và chỉ dùng để so thứ hạng giữa các cấu hình. Thời gian trên Jetson là ước lượng từ mô phỏng thời gian, có ghi rõ giả định và đặt ở bảng riêng. Em không khẳng định thiết bị biên theo kịp; đo trên Jetson thật là việc đầu tiên trong hướng phát triển. [Slide 16, dự phòng 30]

**Người bao nhiêu pixel thì máy thấy ổn định?**
Tính theo pixel mạng thực sự thấy: dưới 8 pixel thì không dùng được; trên ảnh lũ tốt nhất ở 11 đến 32 pixel, recall 0,319 đến 0,379; trên SeaDronesSee thu nhỏ có kiểm soát, recall từ 0,5 trở lên trong dải 8 đến 45 pixel. Quy tắc "ổn định" là recall điểm từ 0,5 trở lên liền mạch; em đặt sau khi đã thấy đường cong SeaDronesSee, trước khi tính phần tập lũ, và có ghi điều đó. [Slide 9, dự phòng 33, màn 10]

**Vì sao không phóng to khung khi người quá nhỏ?**
Em đã thử: phóng to khung về 8 pixel khi người dự kiến nhỏ hơn, trên SeaDronesSee thu nhỏ. Không cải thiện có ý nghĩa ở mức nào, mà số ô tăng theo bình phương hệ số phóng to. Nên cách chữa người quá nhỏ là bay thấp hơn hoặc cắt ô giữ độ phân giải, không phải phóng to.

**Camera 4K có giúp không?**
Chỉ khi mạng được thấy độ phân giải đó. Chạy toàn ảnh ở 1280 thì 4K, 1080p, 720p cho người cùng một cỡ khi vào mạng; muốn người từ 8 pixel thì đều chỉ bay tới 52,8 mét. Cắt ô giữ 1:1 thì 4K tới 158,4 mét, nhưng chậm hơn. [Slide 22]

**Thu nhỏ theo độ cao có phải ý tưởng mới không?**
Không. Messmer và cộng sự năm 2022, Ahmed và Pizarro năm 2025 đã làm. Phần của luận văn là đưa nó vào pipeline thiết bị biên theo telemetry từng khung, đo độ chính xác theo cỡ người có khoảng tin cậy, đo cùng lúc khối lượng tính, và nối nó với nhịp xử lý và xác nhận.

**188 khung có đủ để kết luận không?**
188 khung có 509 người. Vì chỉ có 9 nguồn, khoảng tin cậy bootstrap theo nguồn rộng, và một nguồn chiếm 241 người. Em ghi đây là giới hạn. Kết luận chính (tinh chỉnh tăng recall người nhỏ nhưng không tăng AP50) đứng vững cả khi bỏ khung chưa gán nhãn.

**Vì sao mô hình đã tinh chỉnh lại kém mô hình gốc trên ảnh lũ?**
Chỉ kém về AP50. Tinh chỉnh tăng recall người dưới 16 pixel, nhưng precision giảm (0,287 so với 0,615), báo nhầm dồn ở video 480p và ở đám đông. Mô hình gốc thận trọng hơn và mạnh hơn rõ với người lớn. Hướng sửa: chọn ngưỡng riêng cho cảnh lũ trên một tập lũ khác, hoặc thêm ảnh lũ không có người làm mẫu âm. Mẫu âm đã thử một lần và dừng trước khi huấn luyện nhánh mẫu âm: riêng việc tinh chỉnh tiếp đã kéo mAP50 val từ 0,782 xuống 0,77729, nên cần huấn luyện lại từ đầu.

**Không có người nhỏ trên cảnh lũ để học, sao không dán người vào ảnh lũ?**
Em đã thử. Em dán người cắt từ VisDrone và AFO, 6 đến 24 pixel, lên 138 khung lũ thật đã duyệt không người, rồi tinh chỉnh tiếp, quy tắc ghi trước khi huấn luyện. Trên ảnh dán kiểm tra, AP50 từ 0,1236 lên 0,5926, nhưng ảnh kiểm tra dùng cùng cách dán nên có thể mô hình chỉ học dấu vết dán. Trên 156 khung lũ thật không người, báo nhầm tăng từ 0,083 lên 0,288 box mỗi khung, có ý nghĩa. Không đạt quy tắc, không dùng. [Slide 13]

**Có dùng dữ liệu tìm kiếm cứu nạn công khai không?**
Có, sau cùng. Em thêm 1.000 ảnh người thật từ HERIDAL và WiSARD, chỉ lấy ảnh người nhỏ, chia đều theo chuyến bay, rồi tinh chỉnh tiếp; quy tắc ghi trước khi huấn luyện. Đây là cải tiến dữ liệu duy nhất đạt quy tắc: trên ảnh tìm kiếm cứu nạn để riêng, AP50 từ 0,1619 lên 0,3618, có ý nghĩa; không mất người nhỏ ở VisDrone, không kém ở SeaDronesSee. Báo nhầm trên khung lũ không người tăng từ 0,083 lên 0,167, chưa có ý nghĩa. Em coi đây là ứng viên: một seed, và chưa có tập lũ mới để kiểm trên cảnh lũ. [Slide 13]

**Khung có đám đông chưa gán nhãn, sao không sửa?**
Tập đã khoá trước khi chạy mô hình. Sửa nhãn sau khi xem kết quả là chỉnh dữ liệu theo mô hình. Em giữ số của tập đã khoá làm số chính và báo thêm số khi bỏ khung đó; kết luận không đổi.

**Ảnh trong demo có phải chọn khung đẹp không?**
Không. Ba quy tắc chọn khung được ghi trước khi khoá tập: khung nhiều người nhỏ nhất, khung tiêu biểu, và khung mô hình sai nhiều nhất. Có một khung mô hình làm sai rõ.

**Cô góp ý tăng sáng vùng không phát hiện được, em đã thử chưa?**
Đã thử, kết quả âm. CLAHE ở ba mức và gamma 0,8, 0,6, chọn trên tập val. CLAHE càng mạnh càng mất người nhỏ: recall dưới 8 pixel trên VisDrone val giảm 0,028, 0,061, 0,085. Gamma 0,8 không đổi gì có ý nghĩa trên tập lũ ở IoU 0,5. Trên VisDrone, người ở vùng tối khó hơn thật (0,573 so với 0,693) nhưng không cách tăng sáng nào giúp họ; trên ảnh lũ, vùng tối không phải nơi bị sót nhiều (0,237 so với 0,213). Hướng đúng hơn là tăng cường độ sáng lúc huấn luyện hoặc mô-đun tăng sáng học cùng bộ phát hiện như IA-YOLO, cần huấn luyện lại. [Slide 14]

**Giảm tốc video, xử lý dày hơn và gộp nhiều khung thì sao?**
Em đã chạy mô hình chính ở 10 khung mỗi giây trên cả 23 chuỗi SeaDronesSee-MOT, gộp box của 2 khung xử lý trước theo khoảng cách tâm, chỉ dùng khung quá khứ để vẫn chạy được thời gian thực. Chọn trên 12 chuỗi train, kiểm trên 11 chuỗi val: AP50 tăng 0,026 không có ý nghĩa, còn ở cùng precision thì recall giảm 0,030. Lý do: người bị sót thường bị sót liên tục, chỉ 0,162 số lần sót là đã được thấy ở khung trước. Sơ bộ, vì các chuỗi này hầu như không có người dưới 16 pixel. Thông tin nhiều khung nên đưa vào trong mạng, cần huấn luyện lại. [Slide 14]

**Còn kỹ thuật nào khác giúp phát hiện người nhỏ?**
Em đã thử mười hai cách ngoài mô hình chính, gom trong bảng 7.5; ba cách giúp: ghép hai mô hình theo cỡ, tăng cường lúc suy luận, và thêm ảnh tìm kiếm cứu nạn thật khi huấn luyện. Cách cho AP50 tập lũ cao nhất là tăng cường lúc suy luận: lật ngang và thêm một lượt ở 1600 pixel. Trên VisDrone val, AP50 dưới 8 pixel tăng 0,040; trên tập lũ AP50 tăng từ 0,148 lên 0,177, có ý nghĩa, cao hơn ghép hai mô hình nhưng vẫn dưới mô hình gốc. Một phần recall tăng là do thêm box: ở cùng precision recall tập lũ chỉ tăng 0,026, không có ý nghĩa. Và chậm: 89,47 so với 15,86 mili giây mỗi ảnh trên máy phát triển. Gộp bốn lượt bằng weighted NMS 0,55 thay NMS mặc định còn tăng thêm: VisDrone test-dev 0,0159, SeaDronesSee-MOT 0,0221, có ý nghĩa. Nên không bật trên UAV, mà đề xuất cho trạm mặt đất. [Slide 12, slide 15]

**Có thử WBF hay gộp box kiểu khác không?**
Có. Em gộp hợp box của hai mô hình bằng NMS, weighted NMS và WBF, chọn trên tập val của VisDrone và SeaDronesSee, chọn được weighted NMS ở IoU 0,5. Trên SeaDronesSee-MOT nó hơn mô hình chính 0,0973 có ý nghĩa, nhưng do đổi precision lấy recall (precision 0,6435 xuống 0,4954), và không hơn ghép theo cỡ có ý nghĩa; trên VisDrone test-dev còn kém ghép theo cỡ 0,0061. WBF kém nhất ở cảnh đông, đúng như nghiên cứu 2026 về suy luận cắt ô. Em không bật. Còn khi gộp bốn lượt của tăng cường lúc suy luận, cũng chọn trên hai tập val, weighted NMS 0,55 hơn NMS 0,7 có ý nghĩa trên cả VisDrone test-dev (+0,0159) và SeaDronesSee-MOT (+0,0221), nên dùng kèm khi chạy ở trạm. [Slide 14, slide 12]

**Sao không chọn mô hình theo độ cao cho rẻ?**
Em đã thử: mỗi khung một mô hình, chọn theo cỡ người dự kiến từ độ cao, ngưỡng 45 pixel lấy nguyên từ lần ghép theo cỡ. Trên SeaDronesSee-MOT không khác mô hình chính (−0,006). Bay tìm kiếm thường đủ cao nên quy tắc gần như luôn chọn mô hình chính; người to trên UAV đã được xử lý bằng thu nhỏ theo độ cao. [Slide 14]

**Vì sao pipeline dùng ngưỡng 0,1 mà chấm điểm ở 0,25?**
Ngưỡng thấp để giảm bỏ sót; báo nhầm thêm ra được lọc bởi xác nhận nhiều khung, vì báo nhầm hiếm khi lặp lại ở cùng một vị trí mặt đất qua nhiều khung. Ngưỡng 0,25 là ngưỡng chung để so recall vận hành giữa các mô hình. Em đã thử ngưỡng riêng theo cỡ box, không giúp.

**Vì sao bootstrap theo video, không theo ảnh?**
Các khung cùng một video chung cảnh và độ cao, nên lỗi của mô hình trên chúng tương quan. Coi chúng độc lập thì khoảng tin cậy hẹp giả. Vì vậy với SeaDronesSee và tập lũ, em lấy mẫu lại theo video, tức theo nguồn.

**Vì sao không dùng ByteTrack?**
Ở 2 khung mỗi giây, box của cùng một người ở hai khung liền nhau gần như không chồng nhau, nên ByteTrack tạo track mới gần như mỗi khung. Gom theo vị trí mặt đất thì xác nhận được 12 trên 19 người, ByteTrack 2. Nhưng ở 10 khung mỗi giây ByteTrack lại tốt hơn vì ít báo nhầm, nên lựa chọn phụ thuộc nhịp xử lý. [Slide 19]

**Sao có nhiều cảnh báo lặp?**
GPS của drone trôi làm một người tách thành nhiều cụm trên mặt đất. Trạm gộp các cảnh báo gần nhau thành một sự cố, không bỏ cảnh báo nào. [Slide 21]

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
