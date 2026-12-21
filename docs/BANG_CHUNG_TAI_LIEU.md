# Bằng chứng từ tài liệu cho các vấn đề luận văn đã đo

Mỗi mục: vấn đề, luận văn đo được gì (số chép từ `docs/results/` và quyển tiếng Anh), tài liệu nói gì, phân tích (khớp hay khác, nói thế nào khi bị hỏi). Nội dung bài báo chỉ lấy từ **tóm tắt** (arXiv) và thông tin xuất bản đã đối chiếu trên Crossref; chưa đọc toàn văn, nên không trích số liệu trong bài ngoài số ghi ngay trong tóm tắt. Khoá BibTeX ở `docs/thesis/references.bib`; quyển dùng các nguồn này ở mục 7.7.

## 1. IoU quá khắt khe với người vài pixel

- **Luận văn đo:** trên VisDrone val, mô hình gốc ở 1280, AP dưới 8 px tăng từ 0,167 (IoU 0,5) lên 0,339 (IoU 0,3); phần lớn "bỏ sót" người nhỏ là box lệch vài pixel. Ở 4–6 px, phần lớn lần trượt của mô hình chính là *trượt sát* (0,377): box đúng chỗ, sai cỡ (`size_threshold.md`).
- **Tài liệu:** Xu và cộng sự (2022, ISPRS JPRS, `xu2022nwd`) nhận xét IoU và các biến thể "rất nhạy với độ lệch vị trí của vật tí hon", làm hỏng việc gán nhãn khi huấn luyện; họ đề xuất khoảng cách Wasserstein chuẩn hoá (NWD) thay IoU. Wang và cộng sự (2021, ICPR, `wang2021aitod`) dựng bộ AI-TOD cho vật tí hon trong ảnh hàng không.
- **Phân tích:** khớp hoàn toàn. Luận văn không đổi cách gán nhãn khi huấn luyện mà chỉ báo thêm IoU 0,3 khi chấm; NWD là hướng cải tiến tự nhiên nếu huấn luyện lại (ghi ở hướng phát triển). Khi bị hỏi "sao chấm ở IoU 0,3": có cơ sở từ tài liệu, không phải nới tay cho đẹp số.

## 2. Mỗi mô hình chỉ tốt trong một dải cỡ; ghép hai mô hình theo cỡ

- **Luận văn đo:** cắt ô, mô hình chính tốt ở 6–45 px vào mạng, không nhận dưới 4 px và từ 181 px; mô hình gốc ngược lại, tốt ở 45–256 px. Ghép ở T = 45 px nâng AP50 của mô hình chính trên tập lũ từ 0,1482 lên 0,1681 (có ý nghĩa), vẫn dưới mô hình gốc 0,2688 (`size_threshold.md`, `size_ensemble.md`).
- **Tài liệu:** Singh và Davis (2018, CVPR, `singh2018snip`) cho thấy CNN "không bền với thay đổi cỡ", đề xuất huấn luyện và chạy ở **cùng dải cỡ**, và SNIP chỉ lan truyền ngược gradient của vật có cỡ hợp với từng mức phân giải. Yu và cộng sự (2020, TinyPerson, `yu2020scalematch`, đã có) cùng kết luận về lệch cỡ giữa dữ liệu.
- **Phân tích:** đây là chỗ dựa mạnh nhất cho đóng góp 2. Ý "mỗi mô hình một dải cỡ, đưa người về đúng dải" chính là tinh thần SNIP, nhưng làm ở mức hệ thống (thu nhỏ theo độ cao, ghép hai mô hình đã huấn luyện sẵn) chứ không đổi cách huấn luyện. Nên nói rõ là kế thừa ý tưởng SNIP, phần mới là đo dải cỡ có kiểm soát theo px vào mạng và dùng độ cao bay để chọn cỡ.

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
