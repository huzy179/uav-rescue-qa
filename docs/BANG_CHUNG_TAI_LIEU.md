# Bằng chứng từ tài liệu cho các vấn đề luận văn đã đo

Mỗi mục: vấn đề, luận văn đo được gì (số chép từ `docs/results/` và quyển tiếng Anh), tài liệu nói gì, phân tích (khớp hay khác, nói thế nào khi bị hỏi). Nội dung bài báo lấy từ **tóm tắt** (arXiv) và thông tin xuất bản đã đối chiếu trên Crossref; riêng **SNIP và FraMOT đã đọc toàn văn** (mục 2 và 7, có ghi số mục, bảng của bài). Các bài còn lại chưa đọc toàn văn, nên không trích số liệu trong bài ngoài số ghi ngay trong tóm tắt. Khoá BibTeX ở `docs/thesis/references.bib`; quyển dùng các nguồn này ở mục 7.7.

## 1. IoU quá khắt khe với người vài pixel

- **Luận văn đo:** trên VisDrone val, mô hình gốc ở 1280, AP dưới 8 px tăng từ 0,167 (IoU 0,5) lên 0,339 (IoU 0,3); phần lớn "bỏ sót" người nhỏ là box lệch vài pixel. Ở 4–6 px, phần lớn lần trượt của mô hình chính là *trượt sát* (0,377): box đúng chỗ, sai cỡ (`size_threshold.md`).
- **Tài liệu:** Xu và cộng sự (2022, ISPRS JPRS, `xu2022nwd`) nhận xét IoU và các biến thể "rất nhạy với độ lệch vị trí của vật tí hon", làm hỏng việc gán nhãn khi huấn luyện; họ đề xuất khoảng cách Wasserstein chuẩn hoá (NWD) thay IoU. Wang và cộng sự (2021, ICPR, `wang2021aitod`) dựng bộ AI-TOD cho vật tí hon trong ảnh hàng không.
- **Phân tích:** khớp hoàn toàn. Luận văn không đổi cách gán nhãn khi huấn luyện mà chỉ báo thêm IoU 0,3 khi chấm; NWD là hướng cải tiến tự nhiên nếu huấn luyện lại (ghi ở hướng phát triển). Khi bị hỏi "sao chấm ở IoU 0,3": có cơ sở từ tài liệu, không phải nới tay cho đẹp số.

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

## 3. Tinh chỉnh tăng recall người nhỏ nhưng mất người to

- **Luận văn đo:** trên tập lũ mô hình chính hơn mô hình gốc về recall dưới 8 px (+0,125) và 8–16 px (+0,107) nhưng kém rõ ở trên 32 px (AP50 −0,226, recall −0,300). Từ 181 px mô hình chính không tìm được ai, và từ 362 px tách một người thành 10,706 box thừa (`flood.md`, `size_threshold.md`).
- **Tài liệu:** Li và Hoiem (2018, TPAMI, `li2018lwf`) chỉ ra tinh chỉnh chỉ bằng dữ liệu mới làm mạng mất năng lực cũ, và đề xuất Learning without Forgetting để giữ năng lực đó. Singh và Davis (2018) giải thích cùng hiện tượng theo cỡ.
- **Phân tích:** khớp. VisDrone gần như toàn người nhỏ nên tinh chỉnh "quên" người to của COCO. Ghép hai mô hình là cách bù rẻ (không huấn luyện lại); LwF hoặc trộn thêm ảnh người to đúng dải là hướng sửa tận gốc. Bài học từ C2A (thêm người to dán vào làm người nhỏ kém đi) cho thấy trộn dữ liệu khác dải cỡ không đơn giản, nên chưa chắc trộn thêm là đủ.

## 4. Mô hình chọn trên ảnh đô thị không đứng đầu trên ảnh lũ (lệch miền)

- **Luận văn đo:** tập lũ khớp SeaDronesSee chứ không khớp VisDrone về mô hình đứng đầu: mô hình gốc dẫn trên tập lũ (AP50 0,269 so với 0,148), trong khi trên VisDrone kém xa. Mô hình tinh chỉnh có độ chính xác 0,287 so với 0,615 của mô hình gốc (`flood.md`).
- **Tài liệu:** Oza và cộng sự (2024, TPAMI, `oza2024udasurvey`) tổng quan thích nghi miền cho bộ phát hiện: hiệu năng "giảm mạnh" khi chạy trên tập ít nhãn có hình ảnh khác biệt; đó là bài toán thích nghi miền.
- **Phân tích:** khớp về hướng. Kết quả tập lũ là một ví dụ đo được của lệch miền: chọn mô hình trên một miền (đô thị) không dự đoán được miền khác (lũ). Thích nghi miền không giám sát là hướng phát triển hợp lý vì có nhiều video lũ không nhãn; luận văn không làm phần này, và **không được** dùng tập lũ đã khoá để thích nghi.

## 5. Báo nhầm do thiếu nhãn, không phải do mô hình

- **Luận văn đo:** khung `thainguyen_003120` có đám đông thấy rõ nhưng không có nhãn; mô hình chính đặt 152 trong 432 box tự tin của cả tập vào khung này. Bỏ khung đó, khoảng cách với mô hình gốc thu hẹp còn −0,053; nhãn không sửa vì đã khoá (`flood.md`, `flood_text_overlay.md`).
- **Tài liệu:** Wu và cộng sự (2019, BMVC, `wu2019softsampling`) nghiên cứu phát hiện khi thiếu nhãn: vật không nhãn bị coi là nền và cho tín hiệu huấn luyện sai. Zhang và cộng sự (2020, ICASSP, `zhang2020brl`) giải bài toán tương tự cho bộ phát hiện một giai đoạn. Xu và cộng sự (2022) gán lại AI-TOD vì "thiếu nhãn và sai vị trí" rõ rệt ở vật tí hon.
- **Phân tích:** khớp và giúp trả lời câu hỏi "sao không sửa nhãn": thiếu nhãn ở vật nhỏ là vấn đề đã biết, ngay cả bộ dữ liệu công bố cũng phải gán lại; luận văn giữ nguyên nhãn đã khoá và báo phân tích độ nhạy, đúng thực hành không chọn lại dữ liệu sau khi thấy kết quả. Các bài này nói về **huấn luyện**; với **chấm điểm**, thiếu nhãn làm AP bị đánh giá thấp, đó là suy luận của luận văn, không phải kết quả của các bài.

## 6. Cắt ô sinh nhiều báo nhầm và tốn tính toán

- **Luận văn đo:** cắt ô trên tập lũ tăng recall (+0,051, có ý nghĩa) nhưng không tăng AP50, và có độ chính xác thấp nhất (0,209). Thu nhỏ theo độ cao giảm ô của một khung 4K ở khoảng 40 m từ 32 xuống 6 (`flood.md`, `rq2_t4.md`).
- **Tài liệu:** Yang và cộng sự (2019, ICCV, `yang2019clusdet`) nêu hai khó khăn của ảnh hàng không: vật nhỏ khó tách khỏi nền, và vật phân bố thưa, không đều nên phát hiện trên mọi vùng "rất kém hiệu quả"; ClusDet chỉ chạy trên vùng có cụm vật và ước lượng cỡ cho từng vùng, giảm hẳn số mảnh cần chạy.
- **Phân tích:** khớp. Cắt ô đều toàn khung tốn tính toán cho vùng nước trống, và mỗi ô thêm cơ hội báo nhầm. ClusDet và thu nhỏ theo độ cao cùng ý "chuẩn hoá cỡ rồi mới phát hiện", khác ở chỗ luận văn lấy cỡ từ telemetry chứ không học từ ảnh. Chỉ chạy ô có khả năng chứa người là hướng giảm tải tiếp theo.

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

## Chưa tìm được bằng chứng

- **INT8 làm mất recall người nhỏ ở cùng ngưỡng tin cậy** (luận văn: AP gần như không đổi nhưng recall vận hành dưới 8 px mất một nửa, `rq2_t4.md`): Jacob và cộng sự (2018, CVPR) là nền tảng của lượng tử hoá nguyên, nhưng tóm tắt không nói về vật nhỏ hay độ tin cậy. Chưa có nguồn nói riêng điều này; giữ là phát hiện của luận văn.
- **Độ cao nhà và cây đo thực tế ở vùng lũ:** vẫn dùng ngưỡng quy định (`flight_band.md`).

## Nguồn (đã đối chiếu Crossref, tóm tắt từ arXiv)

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
