# Kế hoạch FloodEye

Đề tài: Nghiên cứu phát hiện người kích thước nhỏ từ ảnh UAV trong vùng ngập lụt, hướng tới xử lý trên thiết bị biên.

**Trọng tâm (theo góp ý của cô): phát hiện người nhỏ trong ảnh lũ (small object detection, people in flood).** Phần hệ thống (định vị, xác nhận, gửi cảnh báo, trạm mặt đất) đã xong và giữ làm phần ứng dụng; không mở thêm việc lớn ở phần đó.

Tài liệu gồm: việc cần làm theo thứ tự (mục 1), cấu trúc mã và cách viết mã cho gói mới (mục 2–3), thí nghiệm đã xong (mục 4), ghi chú kỹ thuật còn hiệu lực (mục 5), quyết định (mục 6). Kế hoạch cũ theo tuần xem lịch sử git của file này.

---

## 1. Việc cần làm

### 1.1. Góp ý của cô và việc tương ứng

| Góp ý | Cách hiểu | Việc |
|---|---|---|
| Thử nghiệm trên object nhỏ: nhỏ đến bao nhiêu, tỷ lệ object trên khung, ngưỡng nhận tốt / nhận không tốt / không nhận; người rất to có nhận sai không | Phép đo có kiểm soát, ra ngưỡng rõ ràng theo px và theo tỉ lệ khung | V1 |
| Bỏ chữ ở video Thái Nguyên | Chữ, logo đè trên video; có thể là nguồn báo nhầm (video này báo nhầm nhiều nhất) | V2 |
| Tăng sáng các vùng không detect được | Tiền xử lý tăng sáng, tăng tương phản cục bộ | V3 (cách hiểu chờ cô, #23) |
| Sử dụng thêm các kỹ thuật để tăng khả năng detect | Không dừng ở tinh chỉnh và cắt ô | V3, V4, V5, V6 |
| Thử giảm tốc video | (a) phát chậm khi demo, hoặc (b) xử lý dày khung hơn, gộp nhiều khung | V5 (cách hiểu chờ cô, #22) |
| Đề xuất tầm bay để vượt các vật cản hay gặp | Dải độ cao: cận dưới theo vật cản, cận trên theo ngưỡng px | V7 |
| Review các xu hướng, ưu nhược điểm, đang theo hướng nào, kế thừa gì, có chạy lại code có sẵn không | Một mục tổng quan trong quyển | V8 |
| Đề xuất cái gì mới có thể cải tiến | Đóng góp riêng của học viên | Chuỗi phát hiện nhận biết cỡ người (mục 1.2) |
| Viết lại quyển và thực nghiệm theo những gì đã cải tiến | Quyển xoay quanh phát hiện người nhỏ | V9 |

### 1.2. Ý mới: chuỗi phát hiện nhận biết cỡ người

Gom các việc thành một phương pháp: (1) ước lượng cỡ người từ độ cao bay, hoặc từ độ phân giải khi không có độ cao; (2) đưa người về dải mô hình làm tốt bằng thu nhỏ hoặc cắt ô; (3) chọn hoặc ghép mô hình theo cỡ người (mô hình chính cho người nhỏ, mô hình gốc cho người to); (4) tiền xử lý tăng sáng nếu đo được là có lợi; (5) gộp qua nhiều khung để cứu người bị bỏ sót ở từng khung.

Bước (2) đã có công trình trước (#19). Phần mới: dải cỡ **đo được** (V1) làm căn cứ cho cả chuỗi; bước (3) và (5) bù đúng hai điểm yếu đã đo (yếu với người to, recall từng khung thấp).

### 1.3. Danh sách việc

| Việc | Mục tiêu | Cách làm | Dữ liệu | Đầu ra | Trạng thái |
|---|---|---|---|---|---|
| **V1. Ngưỡng cỡ người có kiểm soát** | Ngưỡng nhận tốt / không tốt / không nhận theo px vào mạng và theo tỉ lệ cạnh người trên cạnh khung; người rất to có bị bỏ sót hay tách thành nhiều box không | Thu nhỏ khung SeaDronesSee nhiều mức (đã có cho người nhỏ) và phóng to (người 64–256 px); recall theo nhóm px có khoảng tin cậy theo video; với người to đếm box thừa trên một người (một người nhiều box) và box nhầm; cả mô hình gốc và mô hình chính | SeaDronesSee val (có nhãn, CC0); không dùng tập lũ | `docs/results/size_threshold.md`, hình đường recall theo px và theo tỉ lệ khung | **Xong** (chỉ đọc dự đoán đã lưu, không cần phóng to: người gốc tới khoảng 900 px). Mô hình chính cắt ô: tốt 6–45 px, không nhận dưới 4 px và từ 181 px; người rất to bị tách thành nhiều box |
| **V2. Chữ đè trên video Thái Nguyên** | Chữ, logo có gây báo nhầm không | Đánh dấu vùng chữ cố định của video (đặt từ khung ảnh, không nhìn dự đoán); đếm báo nhầm rơi vào vùng chữ từ dự đoán đã lưu; kết quả phụ khi bỏ dự đoán trong vùng chữ. Không sửa nhãn, không sửa tập đã khoá; bảng chính giữ nguyên | Dự đoán đã lưu của tập lũ (`runs/flood/<Mã>/boxes.csv`) | `docs/results/flood_text_overlay.md`; nếu cần cho demo thì che chữ trên video demo | **Xong**: không báo nhầm nào nằm trên chữ; ba khung chiếm khoảng 95% báo nhầm của video với mô hình chính, ít nhất hai là người thật thiếu nhãn (`_003120`, `_000144`). Che chữ trên video demo chờ cô xác nhận ý |
| **V3. Tăng sáng, tăng tương phản** | Có tăng recall người nhỏ, nhất là vùng tối, nước đục, loá không | CLAHE hoặc gamma, thành tuỳ chọn mặc định tắt; chọn tham số trên SeaDronesSee hoặc VisDrone; chạy tập lũ đúng một lần | SeaDronesSee, VisDrone; tập lũ một lần | `docs/results/enhance.md` | **Đã thử, bỏ** (làm theo cách hiểu tăng sáng cả khung, cách duy nhất dùng được khi bay): CLAHE làm giảm recall dưới 8 px trên VisDrone val (0,028–0,085), gamma 0,8 qua quy tắc chọn nhưng trên tập lũ (một lần) không chỉ số nào khác có ý nghĩa ở IoU 0,5; người ở vùng tối khó hơn trên VisDrone nhưng tăng sáng không cứu được. Ngoại lệ khoá mã: công cụ mới `tools/enhance_images.py`, `tools/enhance_variants.sh`, `tools/recall_by_brightness.py` kèm test; cấu hình `E2cen-*` |
| **V4. Ghép hai mô hình theo cỡ người** | Bù điểm yếu người to của mô hình chính | Giữ box mỗi mô hình trong dải cỡ nó mạnh (ranh giới chọn trên SeaDronesSee), gộp bằng NMS; bản rẻ: chọn mô hình theo cỡ người dự kiến từ độ cao | SeaDronesSee; tập lũ một lần | `docs/results/size_ensemble.md` | **Xong**: T = 45 px vào mạng; tập lũ hơn mô hình chính có ý nghĩa (AP50 0,1482 → 0,1681), vẫn thấp hơn mô hình gốc (0,2688); VisDrone test-dev kém mô hình chính một chút ở người to |
| **V5. Gộp nhiều khung** | Cứu người bị bỏ sót ở từng khung khi xử lý dày khung | Gộp phát hiện qua các khung liền kề (theo ảnh khi drone gần như đứng yên, theo mặt đất khi có telemetry); đo recall từng khung trước và sau | SeaDronesSee-MOT (có track và telemetry) | `docs/results/temporal_fusion.md` | **Đã thử, bỏ** (sơ bộ; làm theo cách hiểu xử lý dày khung rồi gộp): 10 khung/giây, gộp k = 2 khung quá khứ chọn trên đoạn train; đoạn val: AP50 +0,026 không có ý nghĩa, recall ở cùng precision giảm 0,030 có ý nghĩa; chỉ 0,162 lượt sót có người đó được thấy ở khung trước. Ngoại lệ khoá mã: công cụ mới `tools/sds_mot_subsample.py`, `tools/temporal_fusion.py`, `tools/miss_persistence.py` kèm test |
| **V6. Kỹ thuật khác** | Tăng khả năng phát hiện | TTA (lật, đổi tỉ lệ); mẫu âm từ khung lũ không người để giảm báo nhầm (cần GPU và tập lũ mới để kiểm chứng) | Tuỳ kỹ thuật | Mỗi kỹ thuật một file kết quả | **Xong phần TTA** (`tta.md`): lật và thêm lần dự đoán 1600, chọn trên VisDrone val và SeaDronesSee val; VisDrone val AP50 dưới 8 px +0,040; tập lũ (một lần) AP50 0,148 → 0,177 có ý nghĩa; ở cùng precision recall tập lũ +0,026 không có ý nghĩa; chậm (89,47 so với 15,86 ms mỗi ảnh) nên không bật trên UAV, đề xuất dùng ở trạm mặt đất. Mẫu âm dừng, kết quả âm về cách tinh chỉnh tiếp (`hard_negatives.md`): cả hai lịch kéo mAP50 val nhánh đối chứng xuống dưới 0,782 (lịch 1 0,766, lịch 2 0,77729), nên nhánh mẫu âm không huấn luyện; hướng còn lại là thêm mẫu âm khi huấn luyện đầy đủ, hoặc lọc ở trạm (V17). Ngoại lệ khoá mã: công cụ mới `tools/run_tta.py`, `tools/matched_precision.py` kèm test |
| **V7. Dải bay theo vật cản** | Khuyến nghị độ cao bay an toàn mà vẫn thấy người | Cận dưới: độ cao vật cản hay gặp (cây, cột điện, đường dây, nhà nhiều tầng), có trích nguồn; cận trên: ngưỡng px của V1 ghép với quy tắc bay đã có (`flood_by_video.md`) | Tài liệu tham khảo, kết quả V1 | `docs/results/flight_band.md` | **Xong** (phép tính, chưa bay thật): cấu hình hệ thống (4K, cắt ô, thu nhỏ theo độ cao) bay 24–120 m khi có lưới điện phân phối, 25–120 m khi có cây, 35–120 m khi có nhà dân, 76–120 m khi có đường dây 500 kV; chạy toàn ảnh không vượt được đường dây 500 kV. Nhà 25 m, cây 15 m lấy theo ngưỡng quy định (TCVN 13967:2024, QĐ 30/2015 Bến Tre); khoảng an toàn 10 m còn là giả định |
| **V8. Tổng quan các hướng** | Trả lời câu hỏi review của cô | Bảng các hướng (tăng cỡ ảnh, cắt ô, sửa kiến trúc, siêu phân giải, chọn thang theo độ cao, dữ liệu chuyên ngành, dùng nhiều khung, nén cho thiết bị biên): ưu, nhược, luận văn theo hướng nào, kế thừa gì, tự làm gì | Chương 2 hiện có | Mục mới ở chương 2 quyển tiếng Anh | Xong: mục 2.7 chương 2 (bảng 2.2, chín hướng kèm tăng sáng; Research Gap thành 2.8). Nguồn siêu phân giải (Bai và cộng sự 2018, Shermeyer và Van Etten 2019) và tăng sáng (Zuiderveld 1994, Liu và cộng sự 2022) đã thêm, kiểm trên Crossref; đoạn ghép hai mô hình trỏ chương 7 chờ V9 Bằng chứng từ tài liệu cho tám vấn đề đã đo (mười bài, đối chiếu Crossref): `docs/BANG_CHUNG_TAI_LIEU.md`, đưa vào mục 7.7 quyển |
| **V9. Viết lại quyển** | Quyển xoay quanh phát hiện người nhỏ | Chương 1 (trọng tâm, đóng góp), 4 (phương pháp), 6 (thiết lập), 7 (kết quả), 8 (kết luận); slide và demo theo sau | Kết quả V1–V7 | `docs/thesis/` | **Xong phần quyển tiếng Anh** cho V1, V2, V4, V7, V8: chương 1 (trọng tâm, câu hỏi con RQ1g, RQ1h, đóng góp 2 thành chuỗi phát hiện nhận biết cỡ người), 4 (mục 4.4 Size-Aware Detection, thêm 4.4.5 ghép hai mô hình, 4.4.6 dải bay), 6 (phân tích theo cỡ), 7 (mục 7.1.7, bảng 7.14–7.17; chữ đè ở 7.1.5; dải bay bảng 7.33; đánh số lại bảng), 8, tóm tắt, phụ lục B (B.1 dựng lại, thêm B.10). Còn: V3, V5 khi có (#22, #23); nguồn TCVN 5846:1994 (đã bị TCVN 5847:2016 thay), CPUC, Quy định (EU) 2019/947 đã thêm vào chương 7; trần 120 m chưa thấy trong Nghị định 288/2025/NĐ-CP (chỉ đọc được bản trích); nháp tiếng Việt, slide và demo theo sau |
| **V10. Rút gọn quyển, thêm hình** | Quyển dài quá (167 trang, phần chính khoảng 46 nghìn từ); thân bài khoảng 70–80 trang | Viết gọn chương 1–8, không bỏ số nào mới; bảng và hình phụ chuyển sang phụ lục D (bảng, hình bổ sung) và E (thiết kế chi tiết, chuyển từ chương 3, kèm bảng mã và test của chương 5), không xoá; ba hình mới (dải cỡ người, ghép hai mô hình, dải bay, `tools/thesis_figures_size.py`); vẽ lại biểu đồ ở 300 dpi (`tools/thesis_figures_hires.py`) | Quyển hiện có | `docs/thesis/` | **Xong**: thân bài 80 trang (chương 1 tới 8, bản LibreOffice), cả quyển 131 trang; bảng, hình, mục đánh số lại, Bảng B.1 dựng lại. Nhật ký mã: `tools/build_thesis.py` thêm hai phụ lục D, E vào danh sách phụ lục (ngoại lệ được phép, không đổi số liệu); test danh mục phụ lục sửa theo số phụ lục. Ảnh trạm mặt đất giao diện tiếng Việt, chữ nhỏ khó đọc khi in: giữ một ảnh ở 7.6, hai ảnh còn lại sang phụ lục D |
| **V20. Rút quyển còn khoảng một nửa, đặt kỹ thuật làm trọng tâm** | Quyển vẫn dài (141 trang) và nhiều phần lặp: bảng tóm tắt 7.1 lặp phần tóm tắt và chương 8, phụ lục D lặp chương 7, phụ lục E lặp chương 3; cách làm của các kỹ thuật thử thêm chỉ nằm rải trong chương 7 | Viết lại gọn chương 1–8, không thêm số mới; mục 4.4 mới mô tả cách làm của mười hai kỹ thuật; chương 7 xếp lại, bảng mười hai kỹ thuật thành Bảng 7.5 (trước là 7.15) ở mục 7.1.4; bỏ phụ lục D, E và các hình phụ; phụ lục B, C gọn lại; độ rộng cột bảng đặt theo nội dung để bảng bớt cao | Quyển hiện có | `docs/thesis/` | **Xong**: cả quyển 75 trang (bản LibreOffice), khoảng 18,6 nghìn từ; kiểm số 0/0/0, 0 tham chiếu hỏng. Nhật ký mã: `tools/build_thesis.py` bỏ hai phụ lục D, E khỏi danh sách (ngoại lệ được phép, không đổi số liệu). Trang bản quyền thêm HERIDAL (CC BY 3.0) và WiSARD (giấy phép còn `[CHECK licence]`) |
| **V21. Slide bảo vệ hai thứ tiếng, kỹ thuật làm trọng tâm** | Slide cũ nặng số liệu, ít kỹ thuật; cần bản tiếng Việt để chuẩn bị | Dựng lại từ một script hai bản cùng nội dung (Anh để trình chiếu, Việt để chuẩn bị): 25 slide chính, mỗi kỹ thuật một slide (cách làm, chạy ở đâu, một hai số), bản đồ kỹ thuật ở đầu và cuối phần câu hỏi 1; 12 slide dự phòng đọc bảng thẳng từ chương 7 | Quyển rút gọn (V20) | `runs/slides/` (không lên git), `docs/THUYET_TRINH*.md`, `docs/DEMO_BAO_VE.md`, `docs/SO_LIEU_BAO_VE.md` | **Xong**: `FloodEye_defence_EN.pptx` và `_VI.pptx`, 37 slide mỗi bản; lời nói hai thứ tiếng viết lại theo thứ tự mới (37 mục); số slide và số bảng trong tài liệu demo và tờ số liệu đổi theo |
| **V22. Slide bảo vệ 30 trang, dễ thuyết trình** | Bộ 37 slide khó thuyết trình: chữ nhiều, hình trong quyển là tiếng Anh nên bản Việt vẫn có chữ Anh | Viết lại script: 28 slide chính và 2 dự phòng (Bảng 7.1, 7.5); mỗi slide một thông điệp (tiêu đề là câu kết luận), một hình lớn, tối đa ba ý hoặc hai số; nhãn phần ở góc phải; mọi sơ đồ và biểu đồ vẽ bằng hình và biểu đồ PowerPoint nên bản Việt có chữ Việt trong hình (chỉ còn ảnh chụp màn điều phối, vốn tiếng Việt); lời nói đi theo thứ tự trên màn với chỉ dẫn [chỉ vào …] | V21 | `runs/slides/` (không lên git), `docs/THUYET_TRINH*.md`, `docs/DEMO_BAO_VE.md`, `docs/SO_LIEU_BAO_VE.md` | **Xong**: `FloodEye_defence_EN.pptx` và `_VI.pptx`, 30 slide mỗi bản; lời nói hai thứ tiếng 30 mục, hỏi đáp trỏ số slide mới; số slide trong tài liệu demo và tờ số liệu đổi theo. Sau đó: bản Việt gắn ngôn ngữ vi-VN và nhãn số biểu đồ dấu phẩy; lời nói rút còn 14 phút 35 giây, mỗi slide đọc một hai số chính, câu chuyển ở cuối slide 5, 16, 19, 24; tờ nhắc một trang `THUYET_TRINH_NHAC.md` |
| **V11. Ngưỡng conf riêng cho INT8** | INT8 nén độ tin cậy, mất một nửa recall vận hành < 8 px ở 0,25 (`rq2_t4.md`); hạ ngưỡng có lấy lại được không | Chọn ngưỡng trên SeaDronesSee val theo quy tắc precision (không thấp hơn PyTorch ở 0,25), kiểm chứng trên VisDrone test-dev; chọn chéo hai nửa video của test-dev làm kiểm tra phụ; dùng lại `boxes.csv` của RQ2, không chạy lại mô hình | SeaDronesSee val, VisDrone test-dev; không dùng tập lũ | `docs/results/int8_conf.md` | **Xong**: ngưỡng 0,15 (cùng giá trị ở năm trong sáu lần chọn); hiệu recall dưới 8 px so với PyTorch còn −0,033 thay vì −0,109, precision không khác có ý nghĩa; không lấy lại hết. Cấu hình chọn vẫn FP16, không đổi mặc định. Ngoại lệ khoá mã: công cụ mới `tools/int8_conf.py` và `tests/test_int8_conf.py`, không sửa mã đã khoá |

### 1.4. Quy tắc đo cho giai đoạn này

- Tập test lũ đã khoá và đã chấm: không sửa nhãn, không chọn tham số trên đó. Kỹ thuật mới chọn tham số trên SeaDronesSee hoặc VisDrone, rồi chạy tập lũ **đúng một lần**, báo là kết quả bổ sung; bảng chính của tập lũ giữ nguyên.
- Mã đã khoá tại `6cb6b0e`: kỹ thuật mới là gói hoặc công cụ mới, tuỳ chọn mặc định tắt, có test không cần mô hình hay dữ liệu.
- Mỗi kết quả một file trong `docs/results/`; cập nhật cùng lúc mục 1.3 ở đây, TONG_QUAN mục 8 và `CAI_TIEN.md`.
- So sánh bằng bootstrap cặp theo video, như mọi bảng trước.

### 1.5. Khi không đủ thời gian

Cắt theo thứ tự: V6 → V5 → V3 → V7. Giữ V1, V2, V4, V8, V9.

### 1.6. Kế hoạch tiếp theo (rà soát sau V1–V11)

**Rà soát.** Điểm yếu lớn nhất còn lại theo thứ tự:
1. Báo nhầm của mô hình tinh chỉnh trên cảnh lũ: precision 0,287 so với 0,615 (`flood.md`).
2. Tập lũ nhỏ (188 khung, 9 nguồn). Nó cũng đã được dùng cho khá nhiều cấu hình sau khi khoá: tăng sáng, TTA, ghép hai mô hình (hai nhánh mẫu âm của V6 cuối cùng không chạy). Mỗi cấu hình chạy một lần, nhưng càng nhiều cấu hình thì càng dễ bị nói là chọn ngầm trên tập test.
3. Người dưới 8 px vẫn gần như không thấy.
4. Cảnh báo nhầm ở trạm: ở 10 khung/giây, gom theo mặt đất có 44 cảnh báo nhầm trên 78 (`sds_mot_confirm.md`).

Các kỹ thuật tiền xử lý và hậu xử lý rẻ đã thử gần hết; phần lớn cho kết quả âm. Kết luận chính "dữ liệu quan trọng nhất" chỉ ra hướng còn lại: dữ liệu đúng miền (cảnh lũ, người nhỏ) và cách đánh giá chắc hơn.

**Quy tắc thêm.** Không chạy thêm cấu hình nào trên tập lũ đã khoá. Kỹ thuật mới kiểm chứng trên VisDrone test-dev, SeaDronesSee và tập lũ v2 (V14). Quyển ghi rõ tập lũ đã khoá được dùng cho bao nhiêu cấu hình.

| Việc | Căn cứ | Cách làm | Chi phí | Đầu ra |
|---|---|---|---|---|
| **V12. Chọn mô hình theo độ cao** (bản rẻ của V4, CAI_TIEN 1.6) | Ghép hai mô hình tăng AP50 tập lũ nhưng chạy gấp đôi suy luận | Theo cỡ người dự kiến từ độ cao: dưới ngưỡng thì dùng mô hình chính, trên ngưỡng thì dùng mô hình gốc. Ngưỡng 45 px lấy từ V4, không chọn lại. Đo lại trên dự đoán đã lưu của SeaDronesSee 4K có độ cao; so với mô hình chính và với ghép hai mô hình | CPU, nửa ngày; không thêm suy luận trên UAV | `size_select_altitude.md` |
| **V13. Cách gộp box** | Gộp bằng NMS bỏ thông tin của các box trùng. WBF lấy trung bình có trọng số (Solovyev và cộng sự 2021); nhưng một nghiên cứu 2026 về suy luận cắt ô (arXiv 2611.12657) thấy với YOLO bước gộp quyết định nhiều nhất, và WBF hại ở cảnh đông người | Thay NMS bằng weighted NMS hoặc WBF cho ghép hai mô hình và TTA, trên box đã lưu (TTA cần lưu box từng lượt). Chọn trên VisDrone val và SeaDronesSee val, kiểm trên VisDrone test-dev. **Không** chạy tập lũ đã khoá | CPU và vài phút GPU, một ngày | `box_merge.md` |
| **V14. Tập lũ v2** | Khoảng tin cậy rộng vì chỉ 9 nguồn; tập đã khoá đã dùng nhiều lần | Video lũ mới, chưa mô hình nào chạy, chưa ai xem box. Không dùng 4 video giữ riêng của V6, vì học viên đã thấy box mô hình khi duyệt. Gán nhãn theo `LABELING.md`, khoá bằng mã băm trước khi chạy mô hình. Dùng để kiểm chứng V6, V15, V16 | Học viên gán nhãn, vài giờ cho khoảng 150–200 khung | `LABELING.md` mục mới, `flood_v2.md` |
| **V15. Dán người nhỏ lên nền lũ** | Dữ liệu là đòn bẩy lớn nhất; thiếu người nhỏ trong cảnh lũ. Dán ít lần mỗi ảnh tốt hơn dán nhiều (Kisantal và cộng sự 2019); copy-paste cho người trong ảnh UAV tìm kiếm cứu nạn (VTSaR) | Nền là khung lũ đã duyệt không người (V6). Người cắt từ VisDrone và AFO train, dán ở cỡ 6–24 px, hoà biên nhẹ. Tinh chỉnh theo lịch 2 của V6, dùng chung nhánh đối chứng `E2cctl2_s0` | RTX 5060, khoảng 1–2 giờ; công cụ mới | `copy_paste.md` |
| **V16. Thêm dữ liệu tìm kiếm cứu nạn công khai** | Dữ liệu quan trọng nhất (RQ1f); thêm C2A làm hại người nhỏ vì người cỡ lớn chiếm ưu thế (`E2e.md`) | HERIDAL, SARD, phần ảnh màu của WiSARD, TinyPerson; **kiểm giấy phép trước**. Lấy mẫu có kiểm soát để giữ tỉ lệ người nhỏ như E2c. Kiểm như V15 | Kaggle (dữ liệu công khai), khoảng 10 giờ | `sar_data.md` |
| **V17. Trạm mặt đất xem lại ảnh cắt** | Cảnh báo nhầm nhiều (44/78 ở 10 khung/giây); TTA quá chậm cho UAV nhưng hợp với trạm (`tta.md`) | Công cụ mới, đánh giá ngoài pipeline (trạm đã khoá): chạy lại mô hình chính kèm TTA, hoặc mô hình gốc, trên ảnh cắt của mỗi cảnh báo, rồi lọc cảnh báo không còn người. Đếm cảnh báo nhầm bị loại và cảnh báo đúng bị mất trên v21, so với nhãn cảnh báo đã có (`sds_mot_confirm.md`). Ngưỡng chọn trên các đoạn train | GPU vài phút, một ngày | `alert_verify.md` |
| **V19. Thu nhỏ người dưới nước khi huấn luyện** (Scale Match, SNIP, Kisantal 2019) | Người dưới nước trong AFO train vào mạng 14,7–35,7 px, gần như không có người dưới 8 px; cảnh lũ cần người nhỏ trong nước | Ghép lưới 2 × 2 và 3 × 3 ảnh AFO thu nhỏ (`tools/scale_match.py`), tinh chỉnh theo lịch 2 của V6, so với nhánh đối chứng `E2cctl2_s0`. Kiểm chính trên SeaDronesSee val ở cấu hình cuối; VisDrone test-dev dưới 8 px và AFO test không được giảm. **Không** chạy tập lũ đã khoá | RTX 5060, khoảng 2 giờ | `scale_match.md` |
| **V18. Thêm hai seed cho mô hình chính** (CAI_TIEN 1.5) | Hiệu nhỏ có thể nằm trong dao động giữa các seed | Kaggle, VisDrone + AFO như E2c | Kaggle, khoảng 2 × 9 giờ | **Xong** (`seeds.md`) |

**Trạng thái.**
- **V18: xong** (`seeds.md`): seed 1, 2 của E2c (55 epoch, cùng dữ liệu). VisDrone ổn định (khoảng giữa ba seed AP50 val 0,0027, test-dev 0,0041, dưới 8 px 0,0027 / 0,0076). SeaDronesSee dao động lớn ở IoU 0,5: cấu hình cuối 0,5307 / 0,4331 / 0,4255 (trung bình 0,4631), seed 0 cao nhất; thu nhỏ theo độ cao hơn cắt ô gốc cùng hướng ở ba seed nhưng có ý nghĩa chỉ ở seed 0. Ở IoU 0,3 ba seed như nhau (0,8151 / 0,8362 / 0,8217) và thu nhỏ hơn cắt ô gốc có ý nghĩa ở cả ba: dao động là độ khít box, không phải số người tìm thấy. Ngoại lệ khoá mã: `tools/seed_spread.py` kèm test, cấu hình `E2cs1_*`, `E2cs2_*`; không chạy tập lũ đã khoá. Quyển: Bảng 7.4 thêm hai dòng trung bình ba seed, đoạn ba seed sau bảng, 7.1.2, 7.4, tóm tắt chương 7, chương 6 và 8 (giới hạn); slide 11 thêm trung bình ba seed, lời thuyết trình và hỏi đáp thêm câu về seed.
- **V12: đã thử, không bật** (`size_select_altitude.md`). SeaDronesSee-MOT: AP50 không khác mô hình chính (−0,006), hơn mô hình gốc +0,101 có ý nghĩa; chỉ 0,150 số khung chọn mô hình gốc. Ngoại lệ khoá mã: công cụ mới `tools/size_select_altitude.py` kèm test.
- **V17: không đạt quy tắc, không bật** (`alert_verify.md`): mô hình gốc trên ảnh cắt 256 (imgsz 640, τ = 0,25 cố định trước) loại 51/60 cảnh báo nhầm trên SeaDronesSee-MOT nhưng cũng loại 26/68 cảnh báo đúng, số người được cảnh báo 33 → 23 (mất ở v21 10 khung/giây, v5, v13; giữ đủ 12 người ở v21 2 khung/giây); mô hình chính trên ảnh cắt phóng to loại 65/68 cảnh báo đúng. Sơ bộ. Ngoại lệ khoá mã: `tools/alert_verify.py` kèm test, đánh giá ngoài pipeline, không sửa `ground/`.
- **V19: không đạt quy tắc, không dùng** (`scale_match.md`): ghép lưới AFO thu nhỏ dạy được người dưới nước nhỏ trên chính ảnh ghép (AFO test ghép lưới, AP50 dưới 8 px 0,0489 → 0,3636) nhưng không chuyển sang người nhỏ thật: SeaDronesSee val ở cấu hình cuối −0,0165 so với nhánh đối chứng, không có ý nghĩa (kiểm chính không đạt); AFO test −0,0162, thấp hơn có ý nghĩa; VisDrone test-dev dưới 8 px +0,0039, có ý nghĩa. Một seed, sơ bộ; không đưa vào lần huấn luyện đầy đủ. Ngoại lệ khoá mã: `tools/scale_match.py` kèm test, cấu hình mới; không chạy tập lũ.
- **V16: đạt quy tắc, ứng viên, chưa thay mô hình chính** (`sar_data.md`): 1.000 ảnh tìm kiếm cứu nạn thật (HERIDAL 500, WiSARD ảnh màu 500; người nhỏ, chia đều theo chuyến bay) thêm vào, tinh chỉnh tiếp so với nhánh đối chứng cùng lịch. Ảnh tìm kiếm cứu nạn giữ riêng AP50 0,1619 → 0,3618 (có ý nghĩa); báo nhầm trên 156 khung lũ không người 0,083 → 0,167, không có ý nghĩa (khoảng tin cậy chạm 0); SeaDronesSee val +0,0405, VisDrone test-dev dưới 8 px +0,0005, đều không có ý nghĩa; AFO test +0,0178 có ý nghĩa; so với E2c không kém có ý nghĩa ở SeaDronesSee và VisDrone dưới 8 px. Một seed, sơ bộ; muốn thay mô hình chính cần ba seed và tập lũ mới. Ngoại lệ khoá mã: `tools/sar_data.py` kèm test, cấu hình mới; không chạy tập lũ đã khoá.
- **V13 phần TTA: đạt quy tắc** (`box_merge.md`): gộp bốn lượt của TTA bằng weighted NMS IoU 0,55 (chọn trên hai tập val) thay NMS 0,7: VisDrone test-dev +0,0159, dưới 8 px +0,0095, SeaDronesSee-MOT +0,0221, đều có ý nghĩa. Dùng khi chạy TTA ở trạm mặt đất (tuỳ chọn).
- **V15: không đạt quy tắc, không dùng** (`copy_paste.md`): 1.000 ảnh dán người VisDrone/AFO train (6–24 px vào mạng) lên 138 khung lũ đã duyệt không người, tinh chỉnh tiếp so với nhánh đối chứng cùng lịch. Ảnh dán kiểm tra AP50 0,1236 → 0,5926 (có ý nghĩa, nhưng cùng cách dán nên có thể chỉ học dấu vết dán) mà báo nhầm trên 156 khung lũ giữ riêng không người tăng 0,083 → 0,288 box mỗi khung (có ý nghĩa, trượt điều kiện 2); VisDrone test-dev dưới 8 px −0,0142 so với E2c (có ý nghĩa, trượt). SeaDronesSee val +0,0869 không có ý nghĩa, AFO test +0,0183 có ý nghĩa. Một seed, sơ bộ. Lượt duyệt nền đầu bị bấm đảo nhãn, đã đảo lại trước khi dựng ảnh. Ngoại lệ khoá mã: `tools/copy_paste.py` kèm test, cấu hình mới; không chạy tập lũ đã khoá.
- **V13 phần ghép hai mô hình: đã thử, không bật** (`box_merge.md`). Weighted NMS IoU 0,5 chọn trên hai tập val. SeaDronesSee-MOT: hơn mô hình chính +0,0973 có ý nghĩa nhưng không hơn ghép T = 45 có ý nghĩa; VisDrone test-dev: kém ghép T = 45 −0,0061 có ý nghĩa. Phần TTA chờ GPU. Ngoại lệ khoá mã: công cụ mới `tools/box_merge.py` kèm test, tuỳ chọn `--save-passes` (mặc định tắt) trong `tools/run_tta.py`.

**Thứ tự đề xuất.**
1. ~~Làm xong V6 mẫu âm~~: dừng, lịch tinh chỉnh tiếp không giữ được mAP50 val (`hard_negatives.md`).
2. V12 và V13: rẻ, không đụng tập lũ.
3. ~~V17~~: không đạt, xem lại ảnh cắt bằng mô hình có sẵn làm mất người (`alert_verify.md`).
4. ~~V14~~: không làm trước khi nộp, không đủ thời gian gán nhãn (quyết định #24); ghi vào hướng phát triển.
5. ~~V15~~: không đạt, dán người làm tăng báo nhầm trên cảnh lũ không người (`copy_paste.md`).
6. ~~V16~~: đạt, ứng viên (`sar_data.md`). ~~Phần TTA của V13~~: đạt (`box_merge.md`). ~~V18~~: xong (`seeds.md`).

**Không làm, chỉ ghi vào hướng phát triển.**
- **Đổi cách gán nhãn huấn luyện cho vật nhỏ** (NWD, RFLA, SimD, RFAssigner): phải sửa bộ gán nhãn bên trong Ultralytics; mức tăng đã báo đều đo trên AI-TOD với detector khác, chưa có bằng chứng độc lập trên YOLO mới.
- **Tìm vùng rồi phóng to** (CZDet, ESOD): phải sửa kiến trúc hoặc huấn luyện thêm lớp vùng; trên UAV, thu nhỏ theo độ cao đã giải phần lớn bài toán chọn tỉ lệ.
- **Tự gán nhãn giả trên video lũ không nhãn** (RoyChowdhury và cộng sự 2019): nhãn giả nhiễu đúng ở người nhỏ, mà người nhỏ là thứ cần học.
- **Ảnh nhiệt**: không có dữ liệu lũ ảnh nhiệt.
- **Sửa mã đã khoá** (số luồng OpenCV, sự cố đã đóng vẫn nhận cảnh báo): để sau bảo vệ.

---

## 2. Cấu trúc mã

Giữ cấu trúc ở Phụ lục A của đề cương, thêm `tools/` và `tests/`, đóng gói bằng `pyproject.toml`:

```
flood-tiny-person/
├── pyproject.toml          # một gói, ba nhóm phụ thuộc: [edge], [ground], [dev]
├── configs/
│   ├── edge.yaml
│   └── experiments/        # E0.yaml … E6.yaml, rq2_*.yaml, rq3_*.yaml
├── shared/
│   ├── schema.py           # Detection, Alert, AlertCrop (Pydantic)
│   └── config.py           # đọc YAML thành đối tượng Pydantic
├── edge/
│   ├── sampler.py
│   ├── telemetry.py
│   ├── detector.py
│   ├── georef.py
│   ├── confirm.py
│   ├── alerts.py
│   └── main.py
├── ground/                 # FastAPI + SQLite + Leaflet; gộp cảnh báo, xếp ưu tiên
├── sim/
│   ├── netem.py            # bộ giả lập mạng
│   └── flight.py           # sinh telemetry giả lập: đường bay, độ cao, vận tốc
├── eval/                   # AP/recall theo kích thước và nhiễu; benchmark; chỉ số RQ3
├── training/               # train.py + notebook Kaggle mỏng; yaml đầu P2
├── tools/                  # chuyển nhãn, thống kê kích thước, trích khung, khoá tập test
├── tests/                  # pytest, chạy không cần mô hình
└── scripts/                # run_baseline, run_sahi, gsd_calc (đã có)
```

### Docker

Giữ Docker để đóng gói demo, tách theo vai trò:

| File | Nội dung | Dùng khi |
|---|---|---|
| `docker/ground.Dockerfile` | Python slim + FastAPI, không có torch (nhẹ) | Demo trạm mặt đất |
| `docker/edge.Dockerfile` | torch CPU + ultralytics + `edge/` | Giả lập UAV trên laptop |
| `docker/edge-jetson.Dockerfile` | Dựa trên ảnh Ultralytics cho JetPack | **Đã cắt** (không có Jetson) |
| `compose.yaml` | `ground` + 2–3 dịch vụ `edge`, mỗi dịch vụ phát lại một video | Demo nhiều drone (mục 9 của đề cương) bằng một lệnh `docker compose up` |

Đã có `docker/ground.Dockerfile` và `docker/dev.Dockerfile` (chạy các script đánh giá); `compose.yaml` có hai dịch vụ `dev`, `ground`. `docker/edge.Dockerfile` và demo nhiều drone bằng compose **chưa viết**; demo hiện chạy bằng `scripts/demo.sh` trên máy. Đây là phần mở rộng, không làm tiếp.

### Cài đặt không dùng Docker

Cài theo vai trò: `pip install -e ".[edge]"` trên Jetson, `pip install -e ".[ground]"` cho trạm mặt đất, `pip install -e ".[dev]"` trên Mac. Cách này thay cho ba file `requirements-*.txt` và bỏ được đoạn `sys.path.insert` ở đầu các script.

### Mã hiện có đi về đâu (đã chuyển xong, `src/` không còn)

| Hiện tại | Chuyển thành |
|---|---|
| `src/uavdet/sources.py` | `edge/sampler.py` |
| `src/uavdet/device.py` | `edge/detector.py` |
| `src/uavdet/report.py`, `metrics.py`, `draw.py` | `eval/` |
| `src/uavdet/cli.py` | `shared/config.py` |
| `scripts/*.py`, `eval/eval_by_size.py` | giữ lệnh chạy, đổi chỗ import |

---

## 3. Gợi ý cách viết mã

Mười điểm dưới đây nhằm ba mục đích: mã chạy được trên cả Mac lẫn Jetson; thí nghiệm RQ3 tái lập được; và kiểm tra được từng khối mà không phải chạy cả mô hình.

### 3.1. Mỗi khối là một giao diện, có bản giả để kiểm thử

```python
class Detector(Protocol):
    def detect(self, frame: np.ndarray) -> list[Detection]: ...

class TelemetrySource(Protocol):
    def at(self, t: float) -> Telemetry: ...

class Transport(Protocol):
    def send(self, message: bytes) -> bool: ...
```

`main.py` chỉ nối các khối lại. Kiểm thử dùng `FakeDetector` (trả box định sẵn) và `FakeTransport` (ghi lại thông điệp), nên cả pipeline chạy trong vài giây trên máy bất kỳ. Ultralytics chỉ được import trong `detector.py`.

### 3.2. Dùng đồng hồ mô phỏng, không dùng đồng hồ thật

Toàn bộ pipeline lấy thời gian từ dấu thời gian của khung hình (`frame_time`), không gọi `time.time()`. Bộ giả lập mạng cũng chạy theo đồng hồ này, với seed cố định.

Nhờ vậy:
- một lần chạy RQ3 cho cùng kết quả mỗi lần chạy lại;
- chạy nhanh hơn thời gian thực được: quét hết lưới N × FPS × độ cao × vận tốc × kịch bản mạng trong vài phút.

Thời gian xử lý thật (cho RQ2) vẫn đo riêng bằng `perf_counter`, ghi vào log, không ảnh hưởng tới đồng hồ mô phỏng.

### 3.3. Mỗi chặng ghi log JSONL; chỉ số tính sau từ log

Mỗi lần chạy sinh một thư mục gồm `detections.jsonl`, `confirmations.jsonl`, `alerts_sent.jsonl`, `alerts_received.jsonl`, `timings.jsonl` và `run_config.json`. Script trong `eval/` đọc log và nhãn để tính báo động giả mỗi phút, thời gian tới cảnh báo, tỉ lệ bỏ sót, tỉ lệ mất cảnh báo.

Lợi ích: đổi cách tính chỉ số không phải chạy lại mô hình; log cũng chính là dữ liệu để vẽ biểu đồ cho luận văn.

### 3.4. `detector.py` tự cắt ô và chạy theo lô

Tự cắt ô rồi đưa cả lô vào một lần gọi `model.predict`, sau đó gộp kết quả bằng NMS giữa các ô. Cùng một mã chạy được `.pt`, `.onnx` và `.engine`; trên TensorRT, chạy theo lô nhanh hơn rõ so với từng ô.

SAHI giữ trong `scripts/run_sahi.py` làm mốc cho E4, để đối chiếu kết quả của bộ cắt ô tự viết. Mỗi lần gọi trả về cả thời gian từng phần (cắt ô, suy luận, gộp) để RQ2 có số liệu từng chặng.

### 3.5. `georef.py` là hàm thuần, có cả hàm ngược

Viết `pixel_to_gps(px, py, telemetry, camera)` và hàm ngược `gps_to_pixel(...)`. Hai lợi ích:
- kiểm thử: đi một vòng pixel → GPS → pixel phải ra đúng điểm ban đầu, và so với vài trường hợp tính tay;
- giả lập: `sim/flight.py` dùng hàm ngược để đặt "người thật" tại toạ độ cố định trên mặt nước, rồi biết họ xuất hiện ở pixel nào trong từng khung. Đây là cách tạo nhãn theo thời gian cho RQ3 và đo sai số định vị khi cộng nhiễu vào GPS, độ cao, hướng bay.

### 3.6. `confirm.py` có ba chiến lược, cùng một giao diện

| Chiến lược | Cách làm | Dự đoán |
|---|---|---|
| `bytetrack` | Đúng như đề cương. Dùng bộ ByteTrack có sẵn trong ultralytics như một thư viện độc lập, vì vòng `model.track()` không đi được với bộ cắt ô tự viết | Gãy ở 2 FPS; giữ làm mốc so sánh |
| `bytetrack_cmc` | Trước khi ghép, dịch box của khung trước theo chuyển động camera: tính từ telemetry (vận tốc, hướng, độ cao, qua `gps_to_pixel`), hoặc ước lượng phép biến đổi ảnh giữa hai khung | Hoạt động nếu telemetry đủ chính xác |
| `geo` | Đổi sang toạ độ mặt đất bằng `georef`, gom các phát hiện trong bán kính r qua N khung | Đơn giản, không phụ thuộc tốc độ khung; rủi ro gộp nhầm hai người đứng gần nhau |

Chọn bằng cấu hình, so sánh cả ba trong RQ3; lý do xem mục 5. Cả ba trả về cùng kiểu `Confirmation(cluster_id, frames_seen, …)`. Với `bytetrack_cmc`, cách bù bằng telemetry làm trước vì có sẵn từ `georef`; cách ước lượng từ ảnh chỉ làm nếu còn thời gian.

### 3.7. `alerts.py` dùng mẫu outbox

Bảng SQLite `outbox(alert_id, kind, payload, status, attempts, created_at)`:
- Mỗi cảnh báo sinh hai thông điệp: `coords` (vài trăm byte) và `crop` (ảnh cắt), cùng `alert_id`; `coords` luôn được gửi trước.
- Gửi, chờ xác nhận; không được xác nhận thì thử lại theo thời gian chờ tăng dần.
- Trạm mặt đất bỏ qua `alert_id` đã có. Nhờ vậy gửi lại bao nhiêu lần cũng không sinh cảnh báo trùng.

Đây đúng là cơ chế "lưu và gửi bù, toạ độ trước, ảnh sau" của đề cương, và cho RQ3 số liệu rõ ràng: số lần thử, độ trễ giao, tỉ lệ mất.

### 3.8. `sim/netem.py` là một lớp bọc quanh `Transport`

`NetemTransport(inner, loss=0.2, delay_ms=(200, 800), outages=[(60, 150)], seed=0)` bọc lấy transport thật (HTTP tới `ground/`) hoặc transport giả. Chạy được trên Mac, không cần `tc` của Linux. Kịch bản mạng ghi trong `configs/experiments/rq3_*.yaml`.

### 3.9. Cấu hình bằng Pydantic, mỗi thí nghiệm một file

`shared/config.py` đọc YAML thành đối tượng Pydantic, nên sai tên khoá hay sai kiểu bị báo lỗi ngay lúc khởi động, không phải giữa lần chạy. Mỗi thí nghiệm E0–E6 và RQ2, RQ3 có một file trong `configs/experiments/`. Bảng kết quả trong luận văn ghi rõ file cấu hình nào sinh ra nó.

### 3.10. Notebook Kaggle chỉ là lớp vỏ

Notebook chỉ làm ba việc: clone kho mã ở một commit cố định, cài gói, gọi `python training/train.py --config configs/experiments/E2.yaml`. Mọi logic nằm trong `training/train.py`, có thể chạy thử vài epoch trên Mac. Kết quả (trọng số, `results.csv`, `run_config.json`) lưu thành Kaggle Dataset có phiên bản.

### Kiểm thử tối thiểu

`tests/` gồm: vòng `georef` đi và về; `confirm` với chuỗi phát hiện định sẵn; outbox khi mất mạng rồi có lại; schema của gói cảnh báo; các phép tính AP/recall (đã có ví dụ tính tay). GitHub Actions chạy `pytest` mỗi lần push (đã có, `.github/workflows/tests.yml`); không cần GPU vì không đụng tới mô hình.

---


---

## 4. Thí nghiệm đã xong

Mỗi kết quả một file trong `docs/results/`; tóm tắt ở TONG_QUAN mục 8. Câu hỏi con của RQ1–RQ3 và thí nghiệm trả lời: TONG_QUAN mục 1.3.

| Mã | Nội dung | Kết quả |
|---|---|---|
| E0, E1 | YOLO26s COCO ở 640 và 1280 | `visdrone_baseline.md` |
| E2, E2c | Tinh chỉnh trên VisDrone; thêm AFO (**mô hình chính**) | `visdrone_E2.md`, `E2c.md` |
| E2e | E2c + C2A | Âm, `E2e.md` |
| E3 | E2c + đầu P2 | Không đáng chi phí, `E3.md` |
| E4 | Cắt ô; thu nhỏ theo độ cao (chỉ SeaDronesSee, #13) | `visdrone_tiled_vs_sahi.md`, `scale_by_altitude.md` |
| E5 | YOLO11s | Đã cắt |
| E6 | Recall theo số pixel trên người | `e6_sds_pilot.md`; mở rộng ở V1 |
| Tập lũ | Bảng chính và phân tích theo video, px vào mạng | `flood.md`, `flood_by_video.md` |
| RQ2 | TensorRT trên Kaggle T4 | `rq2_t4.md` |
| RQ3 | Xác nhận, định vị, đường truyền (mô phỏng và SeaDronesSee-MOT) | `sds_mot_confirm.md`, `rq3_*.md` |

Quy ước đo chung: AP ở conf 0,001, recall vận hành ở conf 0,25, `max_det=1000`, IoU 0,5 và 0,3 cho người nhỏ; bootstrap 1.000 lần.

---

## 5. Ghi chú kỹ thuật còn hiệu lực

- **Góc nhìn 82° của Matrice 4T là góc chéo.** Góc ngang khi quay 4K khoảng 70–74°; người 0,5 m ở 50 m khoảng 25–28 px. Tính bằng `gsd_calc.py --fov-type diagonal`.
- **ByteTrack ở tần số xử lý thấp.** Bay 10 m/s, xử lý 2 khung/giây thì mặt đất dịch khoảng 5 m giữa hai khung, khoảng 200–250 px ở 50 m, trong khi box người khoảng 25 px: hai box không chồng nhau. Lý do có ba chiến lược xác nhận (`bytetrack`, `bytetrack_cmc`, `geo`).
- **Thu nhỏ ảnh để mô phỏng bay cao** không tái tạo nhiễu cảm biến, độ nhoè và mức nén của camera thật; luôn gọi là mô phỏng (áp cho V1).
- **Vùng bỏ qua của VisDrone**: phát hiện rơi vào vùng bỏ qua không tính là báo nhầm (`eval/`).

---

## 6. Quyết định

Số quyết định được các tài liệu khác dẫn tới, giữ nguyên số.

| # | Nội dung | Kết luận |
|---|---|---|
| 1 | Đặt lại E6 thành khảo sát recall theo số pixel trên người | Đã làm (`e6_sds_pilot.md`) |
| 2 | Có Jetson không | Không; RQ2 đo trên Kaggle T4, Jetson là ước lượng |
| 3 | Bắt buộc bài báo trước khi bảo vệ không | Chờ cô, khoa |
| 4 | Hạn nộp quyển | Chờ khoa |
| 5 | Video DJI kèm `.SRT` để thử telemetry thật | Chưa có; dùng telemetry SeaDronesSee |
| 6 | Tài khoản Kaggle | Xong |
| 7 | Khoảng tin cậy trên tập lũ | Lấy mẫu theo video (TECHNICAL 15.3) |
| 8 | Bộ bọc ByteTrack | Trong `detector.py` |
| 9 | Ngưỡng tạo track của ByteTrack | Đề xuất hạ về conf detector (0,1) cho bảng chính, 0,25 làm phân tích độ nhạy; trên SDS v21, v5, v13 hai ngưỡng cho cùng số người được cảnh báo (`sds_mot_confirm.md`) |
| 10 | Khoá tập lũ khi chưa đủ khung | Lùi khoá đến khi đủ; đã khoá với 188 khung |
| 11 | Bảng chính VisDrone: val hay test-dev | Đã chạy cả hai, mức tăng giữ nguyên trên test-dev (`visdrone_E2.md`); chờ cô chọn |
| 12 | Video lũ có bản quyền; giấy phép C2A | Chỉ công bố nhãn và nguồn, không in khung lũ trong quyển, chỉ chiếu khi bảo vệ; chờ cô xác nhận |
| 13 | Thu nhỏ theo độ cao trên tập lũ | Không: video lũ không có độ cao bay; chỉ đánh giá trên SeaDronesSee và mô phỏng |
| 14 | Dùng giờ GPU dư | E2e = E2c + C2A |
| 15 | Video lũ dưới 1080p | Giữ (ngoại lệ ghi ở LABELING mục 6 và phần giới hạn) |
| 16 | Trình bày câu hỏi nghiên cứu | Giữ ba câu của đề cương, thêm câu hỏi con và luận điểm xuyên suốt (TONG_QUAN 1.3–1.4); chờ cô |
| 17 | Thăm dò đường truyền mặc định | Bật (`rq3_network.md`) |
| 18 | Đếm người theo cụm mặc định | Không bật (`rq3_group.md`) |
| 19 | Thu nhỏ theo độ cao có là đóng góp | Không gọi là phương pháp mới (Messmer 2022, Ahmed và Pizarro 2025); viết hẹp: theo telemetry từng khung, đo theo nhóm cỡ có khoảng tin cậy, kèm khối lượng tính. Xác nhận theo mặt đất cũng viết hẹp (MIDDTD 2025). Chờ cô xác nhận |
| 20 | Đổi cỡ khung trên GPU | Bật (`gpu_resize.md`) |
| 21 | Ngôn ngữ, giãn dòng của quyển | Tiếng Anh, giãn dòng 1,5, mẫu MSE FPT University (`KE_HOACH_QUYEN.md`) |
| 22 | "Thử giảm tốc video" nghĩa là gì: phát chậm khi demo, hay xử lý dày khung và gộp nhiều khung | Đã làm theo cách hiểu xử lý dày khung rồi gộp (`temporal_fusion.md`, kết quả âm); phát chậm khi demo không phải thí nghiệm. Vẫn báo cô |
| 23 | "Tăng sáng các vùng không detect được": tăng sáng cả khung, hay chỉ vùng bỏ sót (cách sau cần nhãn, không dùng được khi bay thật) | Đã làm theo cách hiểu tăng sáng cả khung (`enhance.md`, kết quả âm); cách hiểu chỉ vùng bỏ sót cần nhãn nên không dùng được khi bay. Vẫn báo cô |
| 24 | Gán nhãn một tập lũ mới (video khác) làm tập phát triển để chọn tham số và kiểm chứng cải tiến trên cảnh lũ | **Không làm trước khi nộp** (học viên chốt: không đủ thời gian gán nhãn). V14 chuyển sang hướng phát triển (chương 8: "Extend the flood set"); cải tiến chỉ kiểm trên VisDrone, SeaDronesSee, AFO và khung lũ không người |
