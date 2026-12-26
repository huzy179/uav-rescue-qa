# Kế hoạch hoàn thành quyển luận văn (từ 21/11/2026)

Cô chốt ngày 21/11 (ROADMAP mục 6, quyết định #21): **quyển viết tiếng Anh, giãn dòng 1,5**, theo mẫu `Thesis_Template_MSE_FPT University.doc` và hướng dẫn trình bày của FSB (Times New Roman 12, lề trên dưới 2,54 cm, trái 3,0 cm, phải 2,8 cm, không lùi đầu dòng, tối đa ba cấp số mục, trích dẫn tác giả–năm, tóm tắt tối đa 150 từ). Chương trình là Thạc sĩ Kỹ thuật phần mềm (môn GRA591): quyển chiếm 50% điểm, trình bày và hỏi đáp 40%, thành tích nghiên cứu 10%. Đề cương môn chấm cả yêu cầu, thiết kế, cài đặt và đảm bảo chất lượng phần mềm, nên quyển thêm hai chương về hệ thống so với dàn ý sáu chương cũ.

Nháp tiếng Việt trong `docs/luan_van/` là nguồn nội dung; bản tiếng Anh viết trong `docs/thesis/`. Số liệu không đổi khi dịch: mọi số vẫn đọc từ `docs/results/` và `runs/`, chỉ đổi dấu thập phân sang dấu chấm (0.497) theo chuẩn tiếng Anh.

## 1. Cấu trúc quyển tiếng Anh

| Phần | Nội dung | Nguồn | Trạng thái |
|---|---|---|---|
| Trang bìa (hai trang), Abstract (≤ 150 từ), Acknowledgments | Theo mẫu Word | Viết mới | **Tóm tắt xong 25/11** (`front_matter.md`, 147 từ); trang bìa khi dựng Word; lời cảm ơn học viên viết |
| Table of Contents, List of Tables, List of Figures, List of Appendices, List of Abbreviations | Sinh khi dựng Word; bảng viết tắt từ `THUAT_NGU.md` | Tự động + `THUAT_NGU.md` | Bảng viết tắt xong 25/11 (`front_matter.md`); các mục lục chờ dựng Word |
| Ch. 1 Introduction | Bối cảnh, ba ràng buộc, câu hỏi nghiên cứu, đóng góp, phạm vi, bố cục | `chuong1.md` | **Xong 21/11** (`ch1_introduction.md`; 11/12 thêm Hình 1.1 bài toán) |
| Ch. 2 Background and Related Work | Phát hiện vật nhỏ, ảnh UAV cho cứu nạn, theo dõi, thiết bị biên, khoảng trống | `chuong2.md`, `tai_lieu_tham_khao.md` | **Xong 21/11** (`ch2_background.md`, `references.bib`); Hình 2.1 (sơ đồ) thêm 4/12 |
| **Ch. 3 System Requirements and Architecture** (mới) | Bên liên quan và kịch bản sử dụng; yêu cầu chức năng theo vai trò (drone, trạm mặt đất, điều phối viên, đội cứu hộ); yêu cầu phi chức năng (tốc độ, chịu mất sóng, chạy không mạng, tái lập, chạy trên thiết bị biên); kiến trúc hai phía và luồng dữ liệu; quyết định thiết kế | `chuong3.md` mục 3.1, `TECHNICAL.md` mục 7–12, `ROADMAP.md` mục 2–3 | **Xong 21/11** (`ch3_requirements_architecture.md`); Hình 3.1, 3.2 vẽ 26/11; **11/12: thêm thiết kế chi tiết** (mục 3.5: use case, bản tin, lưu trữ, API, tuần tự, trạng thái, triển khai) |
| Ch. 4 Methods | Hình học camera, phát hiện và cắt ô, thu nhỏ theo độ cao, tần số theo độ cao, xác nhận theo mặt đất, gửi cảnh báo, công cụ giả lập | `chuong3.md` mục 3.2–3.8 | **Xong 21/11** (`ch4_methods.md`); Hình 4.1–4.3 (sơ đồ) thêm 4/12 |
| **Ch. 5 Implementation and Quality Assurance** (mới) | Công nghệ và cấu trúc mã; giao diện từng khối và bản giả; ràng buộc kiến trúc; kiểm thử tự động (số test, phạm vi, ví dụ tính tay); tái lập (`run_config.json`, ghim phiên bản, khoá tập test bằng mã băm); triển khai (Docker, nhóm cài đặt edge/ground); màn hình điều phối và công cụ cho đội cứu hộ | `.claude/rules/pipeline.md`, `tests/`, `pyproject.toml`, `TECHNICAL.md` mục 10–12, `DEMO_BAO_VE.md` | **Xong 21/11** (`ch5_implementation_qa.md`); cập nhật số test lúc khoá mã; Hình 5.1 chèn 26/11 |
| Ch. 6 Data and Experimental Setup | Dữ liệu, tập lũ tự gán nhãn, cách đo, thí nghiệm, môi trường | `chuong4.md` | **Xong 21/11** (`ch6_data_setup.md`); Bảng 6.4 và độ nhất quán gán nhãn điền 24/11; Hình 6.1, 6.2 (sơ đồ) thêm 4/12 |
| Ch. 7 Results and Discussion | Ba câu hỏi nghiên cứu, luận điểm xuyên suốt, phân tích lỗi, minh hoạ hệ thống | `chuong5.md`, `runs/flood/bang.md` | **Xong 24/11** (`ch7_results.md`, bảng đánh số liên tục 7.1–7.26; 10/12 thêm mục 7.8 đối chiếu 23 yêu cầu của chương 3 với bằng chứng, Bảng 7.25, 7.26: 17 đạt, 3 có chức năng nhưng chưa thử với người dùng, 2 đạt một phần, 1 chưa kiểm chứng được vì không có Jetson); hình chèn 26/11; 5/12 thêm Hình 7.2 (recall theo cỡ người trên tập lũ) nên các hình sau lùi một số; 11/12 thêm Hình 7.4–7.7 (độ cao, loại cảnh báo, 12 cảnh báo đầu trên v21, độ trễ): bản nộp 11/12 bỏ hình khung lũ (#12), hai ảnh trạm mặt đất là 7.8, 7.9. V9: thêm mục 7.1.7 (Bảng 7.14–7.17) và Bảng 7.33 (dải bay), bảng đánh số lại thành 7.1–7.35; Bảng B.1 dựng lại theo chú thích bảng |
| Ch. 8 Conclusion and Future Work | Trả lời câu hỏi, đóng góp, giới hạn, hướng phát triển | `chuong6.md` | **Xong 24/11** (`ch8_conclusion.md`); đóng góp viết theo đề xuất #19, bỏ dấu chờ trong bản nộp 11/12 |
| References | Tác giả–năm (APA) | `tai_lieu_tham_khao.md` → `docs/thesis/references.bib` | Chuyển |
| Appendices | A. Hướng dẫn gán nhãn tóm tắt; B. Lệnh tái lập từng bảng; C. Danh sách test, gộp theo thành phần (phụ lục D, E bỏ ở V20) | `LABELING.md`, `docs/results/`, `tests/` | **A, B, C xong** (C là danh sách test, trước đây đánh D)** (`appendix_a_labeling.md`, `appendix_b_reproduction.md`, `appendix_d_tests.md`; D lấy số từ `tools/qa_snapshot.py`, cập nhật lúc khoá mã); C chưa viết, cắt đầu tiên khi trễ |

**Rút gọn (V10).** Thân bài rút từ khoảng 46 nghìn xuống khoảng 27 nghìn từ (80 trang khi dựng bằng LibreOffice, cả quyển 131 trang). Không xoá nội dung đo được: bảng, hình phụ sang **Phụ lục D** (`appendix_d_results.md`), thiết kế chi tiết của chương 3 cùng bảng mã và test của chương 5 sang **Phụ lục E** (`appendix_e_design.md`). Chương 3 còn 3.1–3.5 (3.5 là quyết định thiết kế), chương 5 còn 5.1–5.7, mục con 4.4 còn ba (4.4.1 thu nhỏ theo độ cao, 4.4.2 ghép hai mô hình, 4.4.3 dải bay), 4.7, 4.8, 6.1 và 7.5 không còn mục con. Ba hình mới ở chương 7: dải cỡ người (7.3), ghép hai mô hình (7.4), dải bay (7.9).

**Rút gọn lần hai (V20).** Cả quyển từ 141 xuống 75 trang (bản LibreOffice), khoảng 18,6 nghìn từ. Bỏ phụ lục D (bảng phụ, lặp chương 7) và E (thiết kế chi tiết, lặp chương 3); chương 4 thêm mục 4.4 (cách làm của các kỹ thuật thử thêm); chương 7 bỏ bảng tóm tắt theo câu hỏi con, bảng mười hai kỹ thuật thành Bảng 7.5 ở mục 7.1.4. Không thêm số mới; số nào bỏ khỏi quyển vẫn còn ở `docs/results/`.

## 2. Lịch

Mốc cứng: khoá tập lũ 25/11 (**đã khoá 24/11**, `docs/results/flood.md`), khoá mã 28/11, bản thảo gửi cô 4/12, bản hoàn chỉnh 11/12, bảo vệ 15/12.

| Ngày | Claude | Học viên |
|---|---|---|
| 21–24/11 | Dựng `docs/thesis/`; dịch Ch. 1, 2, 4, 6; viết Ch. 3, 5; chuyển tài liệu tham khảo sang `.bib`; script kiểm số (mục 3) | Gán nhãn 8 video còn lại, bổ sung thuộc tính và thẻ cho 01, 02; gán lại 20 khung (LABELING mục 7); hỏi cô các câu ở mục 4 |
| 24/11 | ~~Chuyển nhãn, kiểm tra rò rỉ, khoá, chấm (`scripts/eval_flood.sh`), ảnh demo; `docs/results/flood.md`~~ (xong 24/11, sớm một ngày) | ~~Xuất 10 task; xác nhận khoá~~ (xong) |
| 26–27/11 | Điền kết quả lũ vào nháp tiếng Việt và Ch. 7; dịch Ch. 7, 8; viết Abstract | Đọc Ch. 1–3 tiếng Anh, sửa chỗ sai ý |
| 28/11 | **Khoá mã.** Dựng lại file Word (script có từ 25/11) sau khi khoá; hình và bảng | Chạy notebook Kaggle đo lại thu nhỏ trên GPU nếu còn giờ (có thể bỏ) |
| 29/11–3/12 | Sửa theo góp ý của học viên; danh mục bảng, hình, viết tắt; kiểm số toàn quyển | Đọc toàn quyển; viết Acknowledgments; xin văn bản áp dụng nếu có (mục 5) |
| 4/12 | | **Gửi bản thảo cho cô** |
| 5–11/12 | Sửa theo góp ý của cô; slide; cập nhật kịch bản demo theo ngôn ngữ trình bày | Diễn tập demo có bấm giờ, quay video dự phòng; nộp bản hoàn chỉnh 11/12 |
| 12–14/12 | Câu hỏi hội đồng dễ hỏi (DEMO_BAO_VE mục FAQ) bằng ngôn ngữ trình bày | Diễn tập hai lần |

Trễ thì cắt theo thứ tự: phụ lục C, D → minh hoạ hệ thống trong Ch. 7 → đo lại trên Kaggle → gán lại 20 khung (ghi giới hạn). Không cắt Ch. 3, Ch. 5 (phần chấm của chương trình kỹ thuật phần mềm) và không cắt tập lũ.

## 3. Cách làm và kiểm tra

- **Viết:** Markdown trong `docs/thesis/` (mỗi chương một file, `ch1_introduction.md`…). Thuật ngữ tiếng Anh theo cột "Tiếng Anh" của `THUAT_NGU.md`; mã thí nghiệm luôn kèm tên mô tả.
- **Dựng Word (có từ 25/11):** `.venv/bin/python tools/build_thesis.py --config configs/thesis.yaml` → `runs/thesis/FloodEye_thesis.docx`. Pandoc 3.6.4 (bản chạy độc lập trong `~/.local/bin`, học viên đồng ý cài 25/11). Mẫu của trường là file `.doc` mà máy không có LibreOffice để chuyển, nên script tự dựng file tham chiếu theo quy định đọc được từ mẫu: A4, lề 2,54/2,54/3,0/2,8 cm, Times New Roman 12, giãn dòng 1,5, không lùi đầu dòng, cách 12 pt trước đoạn, tóm tắt giãn dòng đôi, chương sang trang mới. Thứ tự theo mẫu: hai trang bìa, trang tên đề tài kèm tóm tắt, lời cảm ơn, mục lục, danh mục bảng, danh mục hình, bảng viết tắt, chương 1–8, tài liệu tham khảo (APA 7, `apa.csl`), phụ lục. Bìa không số trang, phần đầu số La Mã, từ chương 1 số Ả Rập. Số trang ở góc trên bên phải, đề mục chương căn giữa, bìa trải đều trang (đối chiếu lại với mẫu Word và đồ án mẫu 10/12). Bỏ ghi chú bản nháp, giữ các dấu [PENDING], [FIGURE]. Mục lục và danh mục bảng là trường Word: mở file, Word hỏi cập nhật trường thì chọn Yes. Thông tin trang bìa ở `configs/thesis.yaml` (tên đề tài tiếng Anh là bản dịch tạm, tên cô hướng dẫn còn trống). Chưa kiểm bằng mắt trong Word: mở và đối chiếu với mẫu trước khi gửi cô.
- **Xem trước bố cục (2/12):** LibreOffice cài trong `~/.local/opt/libreoffice/opt/libreoffice26.8/program/soffice` (gói chính thức, giải nén không cần root) để xuất PDF và xem trang; Word vẫn là trình mở cuối cùng (bấm Yes khi Word hỏi cập nhật trường).
- **Kiểm số:** `tools/check_thesis_numbers.py` (có từ 21/11) so mọi số thập phân trong `docs/thesis/` với nguồn đã đo (đổi dấu phẩy sang chấm); số không tìm thấy được liệt kê để kiểm tay. Kiểm mọi file trong `docs/thesis/` (chương, phần mở đầu, phụ lục), bỏ qua số bảng, số hình, số mục. Chạy trước mỗi lần gửi.
- **Kiểm thuật ngữ:** cùng script báo chữ tiếng Việt còn sót; mã thí nghiệm đứng trơn kiểm bằng mắt.
- Sửa nội dung thì sửa cả nháp tiếng Việt lẫn bản tiếng Anh cho tới 4/12; sau 4/12 bản tiếng Anh là bản chính.

## 4. Cần hỏi cô

1. Cấu trúc tám chương ở mục 1 (thêm Ch. 3 yêu cầu và kiến trúc, Ch. 5 cài đặt và đảm bảo chất lượng) có được không?
2. Trình bày và slide bằng tiếng Anh hay tiếng Việt? (Ảnh demo và chữ trên video đang tiếng Việt.)
3. Có cần tóm tắt tiếng Việt kèm theo không; có giới hạn số trang không?
4. Có được dùng văn bản xác nhận của một đơn vị cứu hộ làm minh chứng áp dụng không (mục 5)?

## 5. Điểm thành tích nghiên cứu (10%)

Bài báo cần thư chấp nhận trước 15/12: không khả thi. Còn một đường: văn bản của một đơn vị (đội cứu hộ, cứu nạn, phòng chống thiên tai) đồng ý dùng thử hoặc triển khai kết quả, tối đa 0,5 điểm. Chỉ theo nếu học viên có quan hệ sẵn; không có thì bỏ, điểm quyển tối đa vẫn là 9.
