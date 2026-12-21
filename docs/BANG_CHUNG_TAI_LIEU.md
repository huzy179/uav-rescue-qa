# Bằng chứng từ tài liệu cho các vấn đề luận văn đã đo

Mỗi mục: vấn đề, luận văn đo được gì (số chép từ `docs/results/` và quyển tiếng Anh), tài liệu nói gì, phân tích (khớp hay khác, nói thế nào khi bị hỏi). Thông tin xuất bản đã đối chiếu trên Crossref. **Mọi nguồn đã đọc toàn văn** (bản arXiv hoặc bản của nhà xuất bản); phần "Đọc toàn văn" ở mỗi mục ghi số mục, bảng của bài để tra lại. Riêng `wang2021aitod` (AI-TOD bản ICPR) không có bản mở (Semantic Scholar ghi CLOSED, không có trên arXiv): chỉ dùng phần mô tả AI-TOD trong mục 3 của bài NWD (`xu2022nwd`, cùng nhóm tác giả). Số liệu của các bài chỉ ghi ở tài liệu này, không đưa vào quyển vì khác tập dữ liệu và chỉ số. Khoá BibTeX ở `docs/thesis/references.bib`; quyển dùng các nguồn này ở mục 7.7.

## 1. IoU quá khắt khe với người vài pixel

- **Luận văn đo:** trên VisDrone val, mô hình gốc ở 1280, AP dưới 8 px tăng từ 0,167 (IoU 0,5) lên 0,339 (IoU 0,3); phần lớn "bỏ sót" người nhỏ là box lệch vài pixel. Ở 4–6 px, phần lớn lần trượt của mô hình chính là *trượt sát* (0,377): box đúng chỗ, sai cỡ (`size_threshold.md`).
- **Tài liệu:** Xu và cộng sự (2022, ISPRS JPRS, `xu2022nwd`) nhận xét IoU và các biến thể "rất nhạy với độ lệch vị trí của vật tí hon", làm hỏng việc gán nhãn khi huấn luyện; họ đề xuất khoảng cách Wasserstein chuẩn hoá (NWD) thay IoU. Wang và cộng sự (2021, ICPR, `wang2021aitod`) dựng bộ AI-TOD cho vật tí hon trong ảnh hàng không.
- **Phân tích:** khớp hoàn toàn. Luận văn không đổi cách gán nhãn khi huấn luyện mà chỉ báo thêm IoU 0,3 khi chấm; NWD là hướng cải tiến tự nhiên nếu huấn luyện lại (ghi ở hướng phát triển). Khi bị hỏi "sao chấm ở IoU 0,3": có cơ sở từ tài liệu, không phải nới tay cho đẹp số.


**Đọc toàn văn NWD và AI-TOD-v2 (Xu và cộng sự, ISPRS JPRS 2022, arXiv:2206.13996):**

- *Mục 1, Hình 1–2:* với vật vài pixel, lệch một hai pixel làm IoU tụt mạnh, còn vật thường thì gần như không đổi; đường IoU theo độ lệch dốc hơn khi vật nhỏ hơn, vì box chỉ dịch được theo bước nguyên pixel. Khi hai box không chồng nhau, IoU bằng 0 nên không phân biệt được box "gần" với box "xa". Đây đúng là hiện tượng *trượt sát* luận văn đo ở 4–6 px.
- *Phạm vi dùng:* NWD-RKA thay IoU **khi gán nhãn huấn luyện** cho bộ phát hiện **có anchor** (Faster R-CNN, Cascade R-CNN, DetectoRS, RetinaNet; mục 4.2, 6.3.1); bài không thử bộ không anchor. YOLO26 không dùng anchor nên **không lắp thẳng được**; ghi ở hướng phát triển là "thay độ đo tương tự khi gán nhãn", không hứa con số.
- *Bảng 8:* hạ ngưỡng IoU dương khi huấn luyện cũng tăng AP vật tí hon, nhưng kém NWD-RKA. Bài **không** đề xuất đổi ngưỡng IoU khi chấm; họ vẫn chấm AP theo COCO. Vì vậy việc luận văn báo thêm IoU 0,3 có cơ sở từ hiện tượng bài mô tả, còn đề xuất chấm nới thì dựa vào Cheng và cộng sự (mục 8 dưới đây), không dựa vào bài này.
- *Mục 6.2:* trên AI-TOD-v2, YOLOv3 thuộc nhóm kém nhất và AP của nhóm vật 2–8 px gần 0 với hầu hết bộ phát hiện. Không chép số vì khác tập; chỉ dùng để nói giới hạn dưới 8 px của luận văn không phải trường hợp riêng.
- *Mục 3 (về AI-TOD):* AI-TOD ghép từ các bộ có sẵn (DOTA, xView, VisDrone, Airbus-Ship, DIOR) vốn không làm cho vật tí hon, nên **thiếu nhãn nhiều**; nhóm tác giả gán lại thành AI-TOD-v2 (thêm hơn 50 nghìn vật). Đáng chú ý: khi gán lại, họ **dùng box dự đoán của mô hình làm gợi ý** chỗ bị sót, rồi kiểm tra chéo để chứng minh nhãn mới không bị kéo theo mô hình (Bảng 3). Quy tắc của luận văn **cấm** làm vậy với tập lũ đã khoá; đây là khác biệt có chủ ý (tập lũ chỉ để chấm, không để chỉnh).

## 2. Mỗi mô hình chỉ tốt trong một dải cỡ; ghép hai mô hình theo cỡ

- **Luận văn đo:** cắt ô, mô hình chính tốt ở 6–45 px vào mạng, không nhận dưới 4 px và từ 181 px; mô hình gốc ngược lại, tốt ở 45–256 px. Ghép ở T = 45 px nâng AP50 của mô hình chính trên tập lũ từ 0,1482 lên 0,1681 (có ý nghĩa), vẫn dưới mô hình gốc 0,2688 (`size_threshold.md`, `size_ensemble.md`).
- **Tài liệu:** Singh và Davis (2018, CVPR, `singh2018snip`) cho thấy CNN "không bền với thay đổi cỡ", đề xuất huấn luyện và chạy ở **cùng dải cỡ**, và SNIP chỉ lan truyền ngược gradient của vật có cỡ hợp với từng mức phân giải. Yu và cộng sự (2020, TinyPerson, `yu2020scalematch`, đã có) cùng kết luận về lệch cỡ giữa dữ liệu.
- **Phân tích:** đây là chỗ dựa mạnh nhất cho đóng góp 2. Ý "mỗi mô hình một dải cỡ, đưa người về đúng dải" chính là tinh thần SNIP, nhưng làm ở mức hệ thống (thu nhỏ theo độ cao, ghép hai mô hình đã huấn luyện sẵn) chứ không đổi cách huấn luyện. Nên nói rõ là kế thừa ý tưởng SNIP, phần mới là đo dải cỡ có kiểm soát theo px vào mạng và dùng độ cao bay để chọn cỡ.


**Đọc toàn văn SNIP (Singh & Davis, CVPR 2018, arXiv:1711.08189v2):**

- *Mục 3 (phân loại ImageNet ở nhiều độ phân giải):* ảnh thu nhỏ rồi phóng lại 224 px cho mạng huấn luyện ở 224 px: chênh độ phân giải giữa huấn luyện và chạy càng lớn thì độ chính xác càng giảm (Hình 4a). Mạng chuyên cho ảnh nhỏ (đổi stride, CNN-S) tốt hơn mạng gốc, nhưng **tinh chỉnh mạng đã huấn luyện ở độ phân giải cao trên ảnh nhỏ phóng to (CNN-B-FT) còn tốt hơn mạng chuyên**. Ý nghĩa cho luận văn: thay kiến trúc cho vật nhỏ (đầu P2) không chắc hơn việc tinh chỉnh mô hình có sẵn bằng dữ liệu đúng cỡ; khớp với kết quả đầu P2 không khác mô hình chính trên tập lũ, còn dữ liệu là yếu tố lớn nhất.
- *Mục 5 ("Data Variation or Correct Scale?", Bảng 1, vật < 32 px trên COCO):* (i) huấn luyện ở độ phân giải lớn hơn chỉ lợi chút ít vì **vật vừa và lớn bị phóng "quá to để phân loại đúng"**; (ii) bộ phát hiện chỉ học vật nhỏ (bỏ vật > 80 px, khoảng 30% số vật) **kém hẳn**, vì mất đa dạng về dáng và hình thức; (iii) huấn luyện đa tỉ lệ (MST) cũng bị vật quá nhỏ và quá lớn kéo xuống. Kết luận của bài: phải huấn luyện với vật **ở cỡ phù hợp** mà vẫn giữ nhiều đa dạng nhất có thể.
  - Khớp với luận văn ở cả hai chiều: người quá to vào mạng làm mô hình chính hỏng (từ 181 px không nhận ai, từ 362 px tách người thành nhiều box), và tinh chỉnh trên dữ liệu gần như toàn người nhỏ (VisDrone) làm mất khả năng với người to.
- *Mục 6.1 và 7.1 (cách SNIP chạy):* mỗi độ phân giải có một **dải cỡ hợp lệ** (trên ảnh gốc: [0, 80] px ở 1400×2000, [40, 160] ở 800×1200, [120, ∞) ở 480×800, chồng nhau 40 px). Khi suy luận, **chỉ giữ box nằm trong dải của từng độ phân giải, đổi về toạ độ gốc rồi gộp bằng soft-NMS**; dải suy luận chọn trên tập minival.
  - Đây là tiền lệ gần nhất của **ghép hai mô hình theo cỡ** (giữ box của mô hình chính dưới T, của mô hình gốc từ T, gộp bỏ trùng; T chọn trên SeaDronesSee val, không chọn trên tập lũ). Khác biệt: SNIP dùng **một** mô hình trên **nhiều tỉ lệ ảnh** và phải huấn luyện lại; luận văn dùng **hai** mô hình có sẵn trên **một** tỉ lệ, không huấn luyện lại, và còn dùng **độ cao bay** để đưa người vào dải (thu nhỏ theo độ cao) thay cho chạy cả kim tự tháp ảnh. Vì vậy nên trình bày ghép hai mô hình là **áp dụng ý của SNIP ở mức suy luận**, không phải ý mới.
- *Mục 6.2:* SNIP chỉ cắt các mảnh 1000×1000 phủ vật nhỏ, "không tính toán ở nơi không có vật nhỏ"; *mục 8 (kết luận)* nêu hướng bỏ tính toán ở phần lớn ảnh độ phân giải cao. Cùng ý với cắt ô có chọn lọc (mục 6 dưới đây).
- *Giới hạn khi so sánh:* SNIP đo trên COCO (ảnh thường, vật < 32 px là "nhỏ"), bộ phát hiện hai giai đoạn (R-FCN, Faster R-CNN); không có ảnh hàng không, không có người vài pixel. Không chép số mAP của bài vào quyển vì khác tập dữ liệu và chỉ số.


**Bổ sung từ tổng quan Cheng và cộng sự (2023, mục 2.3.2):** ngoài SNIP, tổng quan liệt kê cả hướng **ghép nhiều bộ phát hiện, mỗi bộ huấn luyện cho một dải cỡ** (SSH cho khuôn mặt; mạng con riêng cho người đi bộ nhỏ), cùng TridentNet (nhiều nhánh, mỗi nhánh một trường tiếp nhận). Ghép hai mô hình theo cỡ của luận văn thuộc đúng nhóm này; điểm khác là hai mô hình có sẵn, không huấn luyện chung, và ngưỡng chọn trên tập khác tập lũ. Tổng quan cũng nhận xét nhóm này gán cỡ cho từng nhánh "theo kinh nghiệm" nên có thể làm bộ phát hiện bối rối ở vùng giáp ranh; luận văn chưa đo riêng người cỡ quanh ngưỡng T, nên đây là điểm cần kiểm tra nếu bị hỏi.

## 3. Tinh chỉnh tăng recall người nhỏ nhưng mất người to

- **Luận văn đo:** trên tập lũ mô hình chính hơn mô hình gốc về recall dưới 8 px (+0,125) và 8–16 px (+0,107) nhưng kém rõ ở trên 32 px (AP50 −0,226, recall −0,300). Từ 181 px mô hình chính không tìm được ai, và từ 362 px tách một người thành 10,706 box thừa (`flood.md`, `size_threshold.md`).
- **Tài liệu:** Li và Hoiem (2018, TPAMI, `li2018lwf`) chỉ ra tinh chỉnh chỉ bằng dữ liệu mới làm mạng mất năng lực cũ, và đề xuất Learning without Forgetting để giữ năng lực đó. Singh và Davis (2018) giải thích cùng hiện tượng theo cỡ.
- **Phân tích:** khớp. VisDrone gần như toàn người nhỏ nên tinh chỉnh "quên" người to của COCO. Ghép hai mô hình là cách bù rẻ (không huấn luyện lại); LwF hoặc trộn thêm ảnh người to đúng dải là hướng sửa tận gốc. Bài học từ C2A (thêm người to dán vào làm người nhỏ kém đi) cho thấy trộn dữ liệu khác dải cỡ không đơn giản, nên chưa chắc trộn thêm là đủ.


**Đọc toàn văn LwF (Li & Hoiem, TPAMI 2018, arXiv:1606.09282):**

- *Phạm vi:* toàn bộ thí nghiệm là **phân loại ảnh** (AlexNet, VGG; ImageNet hoặc Places365 sang VOC, CUB, MIT Scenes); áp dụng cho phát hiện vật được ghi là hướng tương lai (mục 5). Vì vậy chỉ dẫn LwF cho **hiện tượng** "tinh chỉnh làm mất năng lực cũ", không dẫn như bằng chứng LwF chữa được bộ phát hiện.
- *Bảng 1, mục 4.1:* tinh chỉnh làm giảm độ chính xác trên nhiệm vụ cũ; mức giảm lớn hơn khi nhiệm vụ mới **khác xa** nhiệm vụ cũ, và ngay cả huấn luyện chung (có dữ liệu cũ) cũng mất nhiều hơn trong trường hợp đó. Người nhỏ nhìn từ trên cao (VisDrone) khác xa người cỡ thường của COCO, nên việc mô hình chính mất người to là đúng xu hướng bài mô tả.
- *Bảng 2(a):* chỉ **hạ learning rate** của phần chung **không đủ** để giữ năng lực cũ. *Bảng 2(b):* bước khởi động (đóng băng thân, chỉ huấn luyện đầu mới trước) quan trọng với tinh chỉnh thường.
- *Mục 3:* LwF dành cho khi **không còn dữ liệu cũ**; khi còn, **huấn luyện chung** là mức trần. Luận văn **có** COCO, nên hướng sửa tự nhiên là trộn ảnh người to của COCO hoặc thêm một mục tiêu chưng cất từ mô hình gốc, chứ không bắt buộc LwF. Bài học C2A (mục 3 ở trên) cho thấy trộn dữ liệu khác dải cỡ phải cân tỉ lệ.

## 4. Mô hình chọn trên ảnh đô thị không đứng đầu trên ảnh lũ (lệch miền)

- **Luận văn đo:** tập lũ khớp SeaDronesSee chứ không khớp VisDrone về mô hình đứng đầu: mô hình gốc dẫn trên tập lũ (AP50 0,269 so với 0,148), trong khi trên VisDrone kém xa. Mô hình tinh chỉnh có độ chính xác 0,287 so với 0,615 của mô hình gốc (`flood.md`).
- **Tài liệu:** Oza và cộng sự (2024, TPAMI, `oza2024udasurvey`) tổng quan thích nghi miền cho bộ phát hiện: hiệu năng "giảm mạnh" khi chạy trên tập ít nhãn có hình ảnh khác biệt; đó là bài toán thích nghi miền.
- **Phân tích:** khớp về hướng. Kết quả tập lũ là một ví dụ đo được của lệch miền: chọn mô hình trên một miền (đô thị) không dự đoán được miền khác (lũ). Thích nghi miền không giám sát là hướng phát triển hợp lý vì có nhiều video lũ không nhãn; luận văn không làm phần này, và **không được** dùng tập lũ đã khoá để thích nghi.


**Đọc toàn văn tổng quan Oza và cộng sự (TPAMI 2024, arXiv:2105.13502):**

- *Mục 3:* chia phương pháp thích nghi miền không giám sát thành sáu nhóm: học đặc trưng đối kháng, tự huấn luyện bằng nhãn giả, dịch ảnh sang miền đích, ngẫu nhiên hoá miền, thầy–trò trung bình, suy luận đồ thị. *Mục 4.4.1:* **không nhóm nào thắng rõ**; đối kháng mạnh nhưng huấn luyện khó ổn định, nhãn giả ổn định nhưng dễ tự củng cố lỗi nên chỉ giữ nhãn tự tin.
- *Mục 5.1:* gần như mọi phương pháp chỉ thử trên Faster R-CNN; việc áp sang YOLO, SSD, FCOS **chưa được kiểm chứng đủ**. Các kịch bản chuẩn (thời tiết xấu, ảnh tổng hợp sang thật, đổi camera) không có ảnh UAV hay người nhỏ. Vì vậy không thể ước lượng trước thích nghi miền giúp mô hình của luận văn được bao nhiêu.
- *Mục 3.2:* có cách tự huấn luyện dùng **video**: theo vết các phát hiện qua khung liền kề để thêm nhãn giả mà bộ phát hiện bỏ sót. Hợp với tình huống luận văn (nhiều video lũ không nhãn), nhưng phải lấy từ **video không thuộc tập lũ đã khoá**.
- *Mục 5.2:* thích nghi lúc chạy và thích nghi liên tục (điều kiện đổi dần) được nêu là hướng mở, kèm ràng buộc tính toán rẻ và tránh quên. Phù hợp thiết bị biên về mặt ý tưởng; luận văn không làm.

## 5. Báo nhầm do thiếu nhãn, không phải do mô hình

- **Luận văn đo:** khung `thainguyen_003120` có đám đông thấy rõ nhưng không có nhãn; mô hình chính đặt 152 trong 432 box tự tin của cả tập vào khung này. Bỏ khung đó, khoảng cách với mô hình gốc thu hẹp còn −0,053; nhãn không sửa vì đã khoá (`flood.md`, `flood_text_overlay.md`).
- **Tài liệu:** Wu và cộng sự (2019, BMVC, `wu2019softsampling`) nghiên cứu phát hiện khi thiếu nhãn: vật không nhãn bị coi là nền và cho tín hiệu huấn luyện sai. Zhang và cộng sự (2020, ICASSP, `zhang2020brl`) giải bài toán tương tự cho bộ phát hiện một giai đoạn. Xu và cộng sự (2022) gán lại AI-TOD vì "thiếu nhãn và sai vị trí" rõ rệt ở vật tí hon.
- **Phân tích:** khớp và giúp trả lời câu hỏi "sao không sửa nhãn": thiếu nhãn ở vật nhỏ là vấn đề đã biết, ngay cả bộ dữ liệu công bố cũng phải gán lại; luận văn giữ nguyên nhãn đã khoá và báo phân tích độ nhạy, đúng thực hành không chọn lại dữ liệu sau khi thấy kết quả. Các bài này nói về **huấn luyện**; với **chấm điểm**, thiếu nhãn làm AP bị đánh giá thấp, đó là suy luận của luận văn, không phải kết quả của các bài.


**Đọc toàn văn Soft Sampling (Wu và cộng sự, BMVC 2019, arXiv:1806.06986) và BRL (Zhang và cộng sự, ICASSP 2020, arXiv:2002.05274):**

- *Soft Sampling, mục 4:* bỏ bớt nhãn huấn luyện, Faster R-CNN giảm ít hơn dự kiến; mô hình vẫn **xếp hạng** đúng (AP gần như giữ) nhưng **hạ điểm tin cậy tuyệt đối** của vật thật, nên tác giả khuyên **chỉnh ngưỡng conf** khi dùng mô hình học trên dữ liệu thiếu nhãn. Bài cũng nêu COCO chỉ gán khoảng 83% số vật. Liên hệ: VisDrone thiếu nhãn người tí hon ở vùng xa; điểm tin cậy của mô hình chính với người nhỏ bị nén là hợp với cơ chế này (suy luận, luận văn không tách được nguyên nhân). Ngưỡng conf của luận văn chọn trên tập khác tập lũ, đúng tinh thần bài.
- *Soft Sampling, mục 5:* chỉ lấy mẫu âm gần vật (bỏ hẳn phần nền xa) **kém hơn** giữ cả nền nhưng giảm trọng số; nền thật là cần thiết.
- *BRL, mục 3 và 5.1:* bộ phát hiện **một giai đoạn** (RetinaNet, và theo lập luận của bài là cả YOLO, SSD) **chịu thiếu nhãn kém hơn** bộ hai giai đoạn, vì mọi anchor góp gradient chứ không lấy mẫu cân bằng; focal loss còn khuếch đại lỗi vì vật không nhãn là mẫu "khó". YOLO26 là bộ một giai đoạn nên nhạy với thiếu nhãn trong dữ liệu huấn luyện.
- *Phạm vi:* cả hai bài nói về **huấn luyện** trên PASCAL VOC, COCO, OpenImages (bỏ nhãn nhân tạo). Không bài nào xét **chấm điểm** trên tập thiếu nhãn; ý "khung lũ không nhãn làm AP bị đánh giá thấp" vẫn là suy luận của luận văn.
- *Về tập chuẩn:* Cheng và cộng sự (mục 4.2.1) đánh dấu **vùng bỏ qua** khi người gán không chắc dù phóng to tối đa. Là cách làm đúng cho tập lũ nếu gán lại từ đầu; tập hiện tại đã khoá nên chỉ ghi ở hạn chế.

## 6. Cắt ô sinh nhiều báo nhầm và tốn tính toán

- **Luận văn đo:** cắt ô trên tập lũ tăng recall (+0,051, có ý nghĩa) nhưng không tăng AP50, và có độ chính xác thấp nhất (0,209). Thu nhỏ theo độ cao giảm ô của một khung 4K ở khoảng 40 m từ 32 xuống 6 (`flood.md`, `rq2_t4.md`).
- **Tài liệu:** Yang và cộng sự (2019, ICCV, `yang2019clusdet`) nêu hai khó khăn của ảnh hàng không: vật nhỏ khó tách khỏi nền, và vật phân bố thưa, không đều nên phát hiện trên mọi vùng "rất kém hiệu quả"; ClusDet chỉ chạy trên vùng có cụm vật và ước lượng cỡ cho từng vùng, giảm hẳn số mảnh cần chạy.
- **Phân tích:** khớp. Cắt ô đều toàn khung tốn tính toán cho vùng nước trống, và mỗi ô thêm cơ hội báo nhầm. ClusDet và thu nhỏ theo độ cao cùng ý "chuẩn hoá cỡ rồi mới phát hiện", khác ở chỗ luận văn lấy cỡ từ telemetry chứ không học từ ảnh. Chỉ chạy ô có khả năng chứa người là hướng giảm tải tiếp theo.


**Đọc toàn văn ClusDet (Yang và cộng sự, ICCV 2019, arXiv:1904.08008):**

- *Hình 1:* chia ảnh VisDrone thành ô đều thì hơn 73% ô thưa, trong đó 23% ô không có vật nào: phần lớn tính toán đổ vào chỗ trống.
- *Mục 4.5, Bảng 1 (cắt ô đều, EIP, trên VisDrone):* số ảnh phải chạy **tăng 6 lần**; AP vật nhỏ tăng nhưng **AP vật to giảm**, vì "cắt vật to thành mảnh, sinh nhiều báo nhầm". *Mục 4.6:* chạy đa tỉ lệ cùng cắt ô thì ô bị phóng quá to, sinh báo nhầm "trên nền hoặc trên một phần của vật"; trên UAVDT cắt ô còn **làm giảm** AP.
  - Khớp trực tiếp với luận văn: cắt ô trên tập lũ tăng recall nhưng không tăng AP50 và có độ chính xác thấp nhất; mô hình chính tách một người to thành nhiều box thừa từ 362 px.
- *Mục 3.3 (ScaleNet, chia và đệm):* ước lượng cỡ vật trong từng vùng rồi phóng hoặc thu vùng cho vật rơi vào dải cỡ như COCO trước khi phát hiện, lấy ý từ SNIP. **Thu nhỏ theo độ cao là cùng ý, nhưng lấy cỡ từ telemetry thay vì học từ ảnh**: không cần huấn luyện thêm mạng, đổi lại phụ thuộc độ cao và góc camera đúng.
- *Mục 3.4:* gộp kết quả trên vùng với kết quả trên toàn ảnh bằng NMS.
- *Giới hạn khi áp dụng:* ClusDet định nghĩa cụm là vùng có **ít nhất ba vật**, và chỉ chọn vài cụm mỗi ảnh (TopN 3 trên VisDrone). Người bị nạn trong lũ có thể ở **rải rác, đứng một mình**; chỉ phát hiện ở cụm có nguy cơ bỏ sót đúng người cần cứu nhất. Nếu làm "chỉ chạy ô có khả năng chứa người" thì phải giữ ô có một người, không chỉ cụm đông.
- **Bổ sung từ Cheng và cộng sự (mục 2.3.6, "focus-and-detect"):** tổng quan xếp ClusDet và các cách cắt ô cho thiết bị biên (EdgeDuet) vào một nhóm, nêu câu hỏi chung "tập trung vào đâu" và nhược điểm: cần nhãn thêm hoặc mạng phụ. Luận văn trả lời câu "cỡ nào" bằng telemetry, còn câu "ở đâu" vẫn chạy mọi ô (thử dùng lại kết quả ô khi drone đứng yên cho kết quả âm, `tile_skip.md`).

## 7. Theo vết trong ảnh hỏng khi xử lý ít khung mỗi giây

- **Luận văn đo:** ở 2 khung/giây, IoU trung vị giữa box của cùng một người ở hai khung xử lý liền nhau là 0,46, 0,53 và 0,05 trên ba đoạn, so với 0,93, 0,94 và 0,84 ở 30 khung/giây. ByteTrack tạo vết mới gần như mỗi khung (v21: 314 lần khớp, 299 mã khác nhau) và chỉ cảnh báo 2 trong 19 người, nhóm theo mặt đất được 12 (`sds_mot_confirm.md`).
- **Tài liệu:** Feng và cộng sự (2024, IJCV, `feng2024framot`) thấy độ chính xác của **mọi** bộ theo vết tiên tiến "giảm mạnh khi tần số khung đầu vào thay đổi", và lập bài toán theo vết không phụ thuộc tần số khung. Wang và cộng sự (2025, `wang2025middtd`, đã có) dùng toạ độ thế giới ở 30 khung/giây.
- **Phân tích:** khớp và củng cố đóng góp 3: luận văn không phát hiện ra hiện tượng này lần đầu, nhưng đo nó ở đúng chế độ của thiết bị biên trên UAV (2 khung/giây, có telemetry) và cho thấy toạ độ mặt đất tránh được vấn đề mà không cần huấn luyện lại bộ theo vết. Feng và cộng sự giải bằng học (mô-đun liên kết biết tần số khung); luận văn giải bằng hình học.


**Đọc toàn văn FraMOT (Feng và cộng sự, IJCV 2024, arXiv:2209.11404):**

- *Cách đo (mục 5.1):* lấy MOT17 và MOT20 (camera cố định hoặc cầm tay, người đi bộ), lấy mẫu lại từ 25 khung/giây xuống 12,5; 6,25; 3,125; 1,5625; 1; 0,722 và 0,5 khung/giây. Mức 2 khung/giây của luận văn nằm giữa hai mức 3,125 và 1,5625 của bài.
- *ByteTrack (Hình 1, Hình 6, mục 5.3):* mạnh nhất ở tần số khung bình thường nhưng **tụt mạnh khi tần số thấp "do chuyển động kém tin cậy"**. Phụ lục A: ở tần số thấp, box của cùng một người ở hai khung liền nhau **không còn chồng lên nhau nhiều**, trong khi ở tần số bình thường khoảng cách lớn như vậy thường nghĩa là hai người khác nhau. Hình 9: số ứng viên phải so khi ghép tăng mạnh theo hệ số lấy mẫu, nhất là ở cảnh đông (MOT20).
  - Khớp trực tiếp với đo của luận văn: ở 2 khung/giây, IoU trung vị giữa box cùng một người ở hai khung xử lý là 0,46, 0,53 và 0,05 (so với 0,93, 0,94, 0,84 ở 30 khung/giây), và ByteTrack tạo mã mới gần như mỗi khung (v21, ngưỡng 0,1: 314 lần ghép, 299 ID khác nhau; `sds_mot_confirm.md`). Cả cảnh đông v21 cũng là nơi ByteTrack kém nhất, giống nhận xét về MOT20.
- *Mục 5.4.3:* bài thử thêm trường hợp **mất khung ngẫu nhiên do mạng không ổn định** (khoảng cách trung bình 628 ms). Gần với thiết bị biên bỏ khung khi quá tải (luận văn đo ở mô phỏng thiết bị).
- *Mục 2.1 (bối cảnh công nghiệp):* nhiều ứng dụng chủ động chạy tần số khung thấp để đổi lấy thông lượng. Đây là đúng tình huống của UAV có máy tính yếu; luận văn có thể dẫn để biện minh vì sao 2 khung/giây là chế độ thực tế chứ không phải cấu hình kém.
- *Cách giải khác nhau:* FraMOT **học** một mô-đun liên kết biết tần số khung (FAAM), dựa nhiều hơn vào **đặc trưng hình thức** khi tần số thấp (mục 1: ở tần số thấp hình thức quan trọng hơn chuyển động), và huấn luyện theo chu kỳ (PTS). Luận văn **không học**: chiếu box xuống mặt đất bằng telemetry rồi nhóm theo vị trí, nên chuyển động của UAV không còn làm lệch liên kết.
  - Điểm mạnh của cách luận văn: không cần dữ liệu theo vết để huấn luyện, chạy với người vài pixel. Còn việc đặc trưng hình thức của người vài pixel quá nghèo để nhận lại người là **suy luận của luận văn, bài không đo**.
  - Điểm yếu: phụ thuộc chất lượng GPS và telemetry (một người bị tách thành nhiều cụm khi GPS trôi, mục 7.3.2 của quyển).
- *Giới hạn khi so sánh:* bài dùng người đi bộ cỡ lớn, camera mặt đất, độ đo HOTA/MOTA; luận văn dùng UAV, người nhỏ, và đo số người được cảnh báo. Không chép số HOTA/MOTA của bài vào quyển.

## 8. Cái khó nằm ở cỡ nhỏ, không riêng gì người

- **Luận văn đo:** không mô hình nào nhận ổn định dưới 8 px vào mạng; recall cao nhất trong nhóm dưới 8 px trên tập lũ là 0,216 (`flood.md`).
- **Tài liệu:** Cheng và cộng sự (2023, TPAMI, `cheng2023sodsurvey`) tổng quan phát hiện vật nhỏ, cho rằng nó vẫn "đầy khó khăn" do hình ảnh nghèo nàn và biểu diễn nhiễu của vật nhỏ, và thiếu bộ dữ liệu lớn; họ dựng SODA-D và SODA-A (ảnh hàng không). Hai tổng quan cứu nạn (`zhang_sarsurvey`, `martinez2025maritime`, đã có) nói tương tự cho người.
- **Phân tích:** giới hạn dưới 8 px là đặc điểm chung của bài toán, không phải lỗi riêng của hệ thống; vì vậy giải pháp thực tế là điều khiển cỡ người vào mạng (bay thấp hơn, cắt ô, thu nhỏ theo độ cao) thay vì kỳ vọng mô hình tự nhìn thấy người 3–4 px.


**Đọc toàn văn tổng quan Cheng và cộng sự (TPAMI 2023, arXiv:2207.14096):**

- *Mục 2.2:* bốn khó khăn riêng của vật nhỏ: mất thông tin khi giảm mẫu trong mạng, đặc trưng nhiễu do lẫn nền, **chịu lệch box kém** (lệch vài pixel làm IoU tụt mạnh, Hình 1), và thiếu mẫu dương khi gán nhãn. Ba trong bốn điều luận văn đo được trực tiếp: giới hạn dưới 8 px, báo nhầm trên nền nước, trượt sát ở 4–6 px.
- *Mục 2.3.1:* tăng dữ liệu bằng **cắt dán vật nhỏ** "cải thiện không ổn định và khó chuyển giao". C2A là ảnh thảm hoạ **ghép người**; việc thêm C2A làm người nhỏ kém đi (`E2e.md`) hợp với nhận xét này.
- *Mục 2.3.4:* siêu phân giải bằng GAN "dễ tạo vân giả và nhiễu ảnh", làm hại phát hiện, và làm việc huấn luyện đầu cuối phức tạp hơn. Luận văn chỉ thử phóng to bằng nội suy (kết quả âm, `upscale_small.md`), chưa thử mạng siêu phân giải (Bảng 2.2); nhận xét này là lý do hợp lý để chưa ưu tiên hướng đó, không phải bằng chứng nó không giúp.
- *Mục 5.3.3 và 6:* mạng sâu hơn (ResNet-101 so với ResNet-50) gần như không giúp vật nhỏ, có khi còn kém.
- *Mục 6 (hướng tương lai, "độ đo phù hợp"):* chấm nhiều ngưỡng IoU 0,5–0,95 là **quá khắt khe** với vật cực nhỏ; trong một số bối cảnh, ưu tiên là **nhận ra vật và biết vị trí gần đúng**, có thể mượn cách đo của đếm đám đông. Đây là chỗ dựa trực tiếp cho việc luận văn báo thêm IoU 0,3 và đo câu hỏi 3 bằng **số người được cảnh báo** cùng vùng tìm kiếm, thay vì chỉ AP.
- *Giới hạn:* SODA-D là ảnh lái xe, SODA-A là ảnh vệ tinh Google Earth với box xoay; không có ảnh UAV nghiêng hay người dưới nước. Không chép số AP.

## 9. INT8 nén độ tin cậy, mất recall người nhỏ ở cùng ngưỡng

- **Luận văn đo:** TensorRT INT8 so với PyTorch trên VisDrone, toàn ảnh: AP50 chỉ giảm 0,021, nhưng recall ở conf 0,25 giảm 0,130, ở người dưới 8 px mất một nửa (0,217 → 0,108). Recall tối đa gần như giữ (0,477 → 0,461); phân vị 99 của conf từ 0,639 xuống 0,492. INT8 hiệu chỉnh trên ô cắt từ ảnh val VisDrone và AFO, không có ảnh nước riêng; chưa thử ngưỡng riêng cho INT8 (`rq2_t4.md`).
- **Tài liệu (đã đọc toàn văn cả ba):**
  - **Ngo và cộng sự (2026, *Drones* 10(2):146, `ngo2026drowning`, có bình duyệt; cứu nạn trên biển bằng UAV ở Quảng Ninh, YOLOv8s, TensorRT INT8 trên Jetson AGX Xavier).** Mục 3.1, Hình 7–8: chuyển sang INT8, mAP@0,5 gần như giữ, nhưng **ngưỡng conf tối ưu F1 tụt** (khoảng 0,31 ở FP32 xuống khoảng 0,236 ở INT8); họ **chọn ngưỡng riêng cho từng bản** trên tập val rồi đóng băng. Mục 3.2: ở ngưỡng cao, bản INT8 tụt F1 dốc hơn, "lệch hiệu chỉnh nhỏ thường gặp của lượng tử hoá sau huấn luyện". Mục 2.4: hiệu chỉnh INT8 bằng tập **khớp điều kiện triển khai** (độ cao, trạng thái biển, góc nắng) "để giảm lệch lượng tử hoá với mục tiêu tí hon", và đặt yêu cầu mAP và AP vật nhỏ không lệch quá 1–2 điểm, nếu không thì mở rộng tập hiệu chỉnh hoặc quay về FP16. *Lưu ý:* bài không chia kết quả theo cỡ, và có chỗ tự mâu thuẫn (mục 3.2 ghi đỉnh F1 ở conf 0,35–0,45). Chỉ dùng cho ý "INT8 dời phân bố độ tin cậy, phải chọn lại ngưỡng".
  - **Tài liệu AMD Vitis AI, mục lượng tử hoá (`amd_vitisai_quant`, tài liệu của hãng):** "một vấn đề thường gặp" với YOLO ONNX là độ chính xác giảm mạnh sau INT8, biểu hiện là **bỏ sót và độ tin cậy thấp hơn**; nguyên nhân nêu là phần hậu xử lý ghép độ tin cậy (0–1) và toạ độ box (hàng trăm pixel) vào một tensor, nên một thang INT8 chung làm mất độ chính xác của độ tin cậy; cách sửa là để phần hậu xử lý ở số thực. Luận văn chưa kiểm tra engine TensorRT của mình có ghép như vậy không, nên đây là **cơ chế khả dĩ**, không phải nguyên nhân đã chứng minh.
  - **Johannsen (2026, khoá luận cử nhân, Đại học Leiden, `johannsen2026int8`; chưa bình duyệt).** YOLOv11n trên XS-VID (vật trung bình 10,6 px), lượng tử hoá sau huấn luyện bằng ONNX Runtime (không phải TensorRT), hiệu chỉnh MinMax 500 khung. Bảng 2, mục 5.4: AP chung giảm khoảng một phần mười, còn AP vật dưới 12 px giảm khoảng một phần ba; mục 2.5 giải thích bằng lượng tử hoá kích hoạt theo cả tensor: vài giá trị lớn của nền làm thang rộng ra, tín hiệu yếu của vật nhỏ chỉ còn vài mức. Mục 4.7 và 6.1: ngưỡng ByteTrack chọn cho FP32 có thể bất lợi cho INT8 vì INT8 có thể cho độ tin cậy thấp hơn (họ **không đo** điều này). *Lưu ý:* khoá luận cử nhân, có lỗi phương pháp tự nhận (AMP khác nhau giữa các cấu hình, QAT kém hơn PTQ, chưa đo được tốc độ INT8); chỉ dùng làm bằng chứng phụ, ghi rõ là khoá luận.
- **Phân tích:** ba nguồn cùng hướng với luận văn: INT8 làm **dời độ tin cậy xuống** trong khi thứ tự giữa các box (AP) gần như giữ, nên ngưỡng chọn cho mô hình số thực cắt mất phát hiện; vật nhỏ, tín hiệu yếu, chịu nặng hơn. Phần **mới** của luận văn là đo đúng chỉ số vận hành (recall ở ngưỡng cố định) theo cỡ người vào mạng, và thấy AP che mất hiện tượng. Hai việc nên làm nếu dùng INT8, đều có tiền lệ ở Ngo và cộng sự: chọn ngưỡng riêng cho INT8 trên tập val, và hiệu chỉnh bằng ảnh có nước đúng độ cao bay (luận văn hiệu chỉnh trên tập không có ảnh nước riêng, đã ghi ở hạn chế). Việc thứ nhất đã làm (`int8_conf.md`): ngưỡng 0,15 chọn trên SeaDronesSee val đưa hiệu recall dưới 8 px so với PyTorch từ −0,109 về −0,033, precision không khác có ý nghĩa, nhưng không lấy lại hết, đúng như dự đoán từ AP giảm. Việc thứ hai chưa làm.
- **Không dùng:** một bản arXiv năm 2026 về theo dõi người trên Raspberry Pi (arXiv:2607.16282) cho thấy cách hiệu chỉnh mặc định có thể làm mất một nửa độ chính xác; chưa bình duyệt, dữ liệu thực lấy từ kênh video quân sự, không cần thiết cho luận điểm.

## Chưa tìm được bằng chứng

- **Độ cao nhà và cây đo thực tế ở vùng lũ:** vẫn dùng ngưỡng quy định (`flight_band.md`).

## Nguồn (đã đối chiếu Crossref; đọc toàn văn, trừ `wang2021aitod`)

| Khoá | Bài | DOI |
|---|---|---|
| `singh2018snip` | Singh & Davis, An Analysis of Scale Invariance in Object Detection – SNIP, CVPR 2018 | 10.1109/CVPR.2018.00377 |
| `xu2022nwd` | Xu et al., Detecting tiny objects in aerial images: A normalized Wasserstein distance and a new benchmark, ISPRS JPRS 190, 2022 | 10.1016/j.isprsjprs.2022.06.002 |
| `wang2021aitod` | Wang et al., Tiny Object Detection in Aerial Images, ICPR 2020 (2021) | 10.1109/ICPR48806.2021.9413340 |
| `li2018lwf` | Li & Hoiem, Learning without Forgetting, TPAMI 40(12), 2018 | 10.1109/TPAMI.2017.2773081 |
| `oza2024udasurvey` | Oza et al., Unsupervised Domain Adaptation of Object Detectors: A Survey, TPAMI 46(6), 2024 | 10.1109/TPAMI.2022.3217046 |
| `wu2019softsampling` | Wu et al., Soft Sampling for Robust Object Detection, BMVC 2019 | arXiv:1806.06986 |
| `zhang2020brl` | Zhang et al., Solving Missing-Annotation Object Detection with Background Recalibration Loss, ICASSP 2020 | 10.1109/ICASSP40776.2020.9053738 |
| `yang2019clusdet` | Yang et al., Clustered Object Detection in Aerial Images, ICCV 2019 | 10.1109/ICCV.2019.00840 |
| `feng2024framot` | Feng et al., Towards Frame Rate Agnostic Multi-object Tracking, IJCV 132(5), 2024 | 10.1007/s11263-023-01943-2 |
| `cheng2023sodsurvey` | Cheng et al., Towards Large-Scale Small Object Detection: Survey and Benchmarks, TPAMI 2023 | 10.1109/TPAMI.2023.3290594 |
| `ngo2026drowning` | Ngo et al., UAV-Based Visual Detection and Tracking of Drowning Victims in Maritime Rescue Operations, Drones 10(2):146, 2026 | 10.3390/drones10020146 |
| `amd_vitisai_quant` | AMD, Vitis AI documentation, Model Quantization | (trang web) |
| `johannsen2026int8` | Johannsen, Efficient Small-Object Video Detection via Quantization-Aware Training, khoá luận cử nhân, Leiden University, 2026 | (không có DOI) |
