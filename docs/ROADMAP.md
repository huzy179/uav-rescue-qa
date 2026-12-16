# Lộ trình thực hiện FloodEye (theo đề cương chi tiết bản final)

Đề tài: Nghiên cứu phát hiện người kích thước nhỏ từ ảnh UAV trong vùng ngập lụt, hướng tới xử lý trên thiết bị biên.

Mốc cố định: nộp đề cương **16/10** · khung code **30/10** · khoá tập test lũ **đã khoá 24/11** (đề xuất 25/11, lùi từ 4/11 và 11/11, quyết định #10) · khoá mã **28/11** · bản thảo **4/12** · bắt đầu RQ2 **9/11** · bảo vệ **15/12/2026**.
Ngân sách thời gian: khoảng 150 giờ (Phụ lục B của đề cương); từ 21/10 dành 15–20 giờ mỗi tuần.

Kế hoạch điều chỉnh ngày 21/10/2026 (mục 1). Lịch gốc theo đề cương xem lịch sử git của file này.

Tài liệu này chuyển đề cương thành việc cần làm theo tuần (mục 1), cách tổ chức và viết mã (mục 2–3), kế hoạch thí nghiệm (mục 4), những điểm kỹ thuật cần để ý (mục 5) và các quyết định còn treo (mục 6).

---

## 1. Lịch theo tuần

### 1.1. Trạng thái và nhật ký

**Trạng thái 10/12** (chi tiết từng khâu: TONG_QUAN mục 8; mỗi kết quả một file trong `docs/results/`):

| Mảng | Trạng thái |
|---|---|
| Dữ liệu | **Tập test lũ đã khoá 24/11 01:23**: 188 khung, 10 video (9 nguồn), 509 người, 109 khung không có người, 0 vùng bỏ qua; không rò rỉ (`flood.md`). Sau khoá phát hiện khung `thainguyen_003120` có đám đông nhưng không có nhãn: giữ khoá, báo thêm phân tích độ nhạy bỏ khung đó. Không gán lại 20 khung; thay bằng phép đo hai lần gán cùng ngày (Texas, Huế, 37 khung) |
| Câu hỏi 1 (phát hiện) | Xong trên VisDrone, AFO, SeaDronesSee: mô hình chính E2c; P2, thêm C2A, ngưỡng theo cỡ, phóng to người nhỏ, lượt toàn ảnh đều âm. **Tập lũ xong 24/11** (`flood.md`): tinh chỉnh không nâng AP50 trên ảnh lũ (E2c 0,148 so với E1 0,269 trên tập khoá; bỏ khung thiếu nhãn 0,233 so với 0,286), nhưng tăng recall người < 8 px và 8–16 px có ý nghĩa; E1 mạnh hơn rõ ở người > 32 px; P2 không khác; cắt ô tăng recall, không tăng AP50 |
| Câu hỏi 2 (tốc độ) | **Xong 8/11** (`rq2_t4.md`); đổi cỡ khung trên GPU bật 10/11 (#20, sơ bộ). Notebook đo lại trên T4 đã chuẩn bị (`rq2_t4_gpuresize.yaml`), chưa chạy, có thể bỏ |
| Câu hỏi 3 (xác nhận, gửi) | Mô phỏng đủ lưới và ba đoạn SeaDronesSee thật |
| Viết | **Quyển viết tiếng Anh, giãn dòng 1,5 (#21)**, tám chương (`KE_HOACH_QUYEN.md`). Bản tiếng Anh `docs/thesis/`: chương 1–6 xong 21/11 (chương 3, 5 viết mới), chương 7, 8 xong 24/11; số kiểm bằng `tools/check_thesis_numbers.py`. Nháp tiếng Việt `docs/luan_van/` là nguồn nội dung. **10/12:** khớp mẫu trường, thêm mục 7.8 đối chiếu yêu cầu; nộp bản hoàn chỉnh 11/12, còn chờ học viên điền tên người hướng dẫn, lời cảm ơn, câu hỏi nghiên cứu đúng chữ đề cương, #12, #19 |
| Thiết bị | Không có Jetson (#2): đo trên T4, thiết bị yếu chỉ ước lượng bằng giả lập |
| Demo | Kịch bản theo ba câu hỏi (`DEMO_BAO_VE.md`), video thiết bị có chữ tiếng Việt có dấu (13/11); ảnh tập lũ đã dựng 24/11 theo ba quy tắc (`runs/demo/flood_panels`); ngôn ngữ trình bày chờ cô. **10/12:** mạch trình chiếu mới có màn Lũ thật (video lũ trọn vẹn, lật lớp mô hình), các lệnh gom ở `./run.sh`; còn diễn tập, quay video dự phòng, thử máy chiếu |

Từ 10/12: nộp quyển 11/12, rồi slide, diễn tập demo; bảo vệ 15/12. Mã đã khoá (`6cb6b0e`), chỉ thêm công cụ và sửa `showcase/`, `tools/build_thesis.py`.

**Nhật ký 7/11** (mỗi mục một file kết quả; trạng thái mỗi cải tiến ở `CAI_TIEN.md`):
- Viết: nháp chương 1 (mở đầu), chương 3 (phương pháp), chương 4, chương 5.
- **E2e (thêm C2A) xong, âm**: kém E2c ở người nhỏ (VisDrone val −0,029 AP50, < 8 px −0,053), SeaDronesSee +0,041 không có ý nghĩa; giữ E2c, #14 khép lại (`E2e.md`).
- Câu hỏi 2: chạy thử hai biến thể trên T4 xong; lần chạy đủ đầu lỗi xuất INT8 (TensorRT 11 trên T4), đã ghim TensorRT 10 và để `run_rq2.py` bỏ qua engine lỗi; chuẩn bị `after_rq2.py`, `rq2_report.py`, `rq3_device.yaml`.
- 8/11: đầu một-một không NMS của YOLO26 (`nms_free.md`): mất recall vận hành trên VisDrone, không nhanh hơn trên PyTorch; giữ mặc định có NMS. Dùng lại ô không đổi khi drone đứng yên (`tile_skip.md`): bớt ô nhưng recall giảm tới 0,238 vì người bơi cử động; không dùng.
- 8/11: **câu hỏi 2 xong** (`rq2_t4.md`): FP16 nhanh hơn PyTorch 1,833–3,028 lần gần như không mất độ chính xác; INT8 mất một nửa recall vận hành < 8 px ở conf 0,25 vì nén độ tin cậy; biên Pareto chọn FP16 + thu nhỏ theo độ cao; thu nhỏ khung 4K trên CPU (46,28 ms) chậm hơn suy luận 6 ô. Hồ sơ thiết bị thêm số hạng thu nhỏ khung; mô phỏng thiết bị yếu: Orin NX, Orin Nano Super chỉ đạt 4 khung/giây ở 30–50 m. Sửa lỗi bảng so cặp của `rq2_report.py` (cặp cùng B bị đè), thêm biên Pareto và phân bố độ tin cậy.
- 10/11: **demo bảo vệ viết lại** theo ba câu hỏi (`DEMO_BAO_VE.md`): ảnh so sánh trên tập lũ dựng bằng `tools/demo_panels.py` theo ba quy tắc chọn khung ghi trước khi khoá; lệnh soát `scripts/demo_bao_ve.sh kiem-tra`; video thiết bị dựng lại theo hồ sơ đã hiệu chỉnh: không cấu hình nào theo kịp 8 khung/giây (AGX Orin khung gốc 3,76, Nano khung gốc 2,52, Nano thu nhỏ 3,76), bản 4/11 nói theo kịp là sai và đã bỏ.
- 10/11: **đổi cỡ khung trên GPU** (`--gpu-resize`, `gpu_resize.md`, sơ bộ trên RTX 5060): SeaDronesSee val chặng chuẩn bị khung 21,34 → 5,39 ms (trung vị), độ chính xác không khác có ý nghĩa; nguyên nhân gốc là Ultralytics ép OpenCV chạy một luồng. Bật mặc định (#20).
- 29/11: chương 7 (và nháp chương 5) tách recall mỗi khung với bỏ sót sau xác nhận, sửa "giới hạn dưới" thành "giới hạn trên" của độ cao bay, câu 4–6 px, giải thích lệch Bảng 7.17/7.18; đóng góp 3 viết hẹp (ý tưởng không mới, phần thêm là phép đo; vẫn chờ #19); chương 1 bỏ ý máy yếu theo kịp.
- 30/11: **chế độ trình chiếu** (`showcase/`, `python -m showcase`): hội đồng tự tìm người trong ảnh lũ, kéo so hai mô hình, 2 và 10 khung/giây, cắt sóng trực tiếp qua `edge.alerts.Outbox`, màn giới hạn. Ngoại lệ sau khoá mã: chỉ thêm gói mới và test, không sửa mã đã khoá tại `6cb6b0e`; số test ở chương 5 vẫn là số tại commit khoá.
- 30/11 (tiếp): trình chiếu thành chín màn: mở từ vài chục pixel rồi lùi ra cả vùng lũ (người có diện tích nhãn trung vị, không chọn tay), hai nhịp khung trên video thật, trò chỉ huy cứu hộ (12 cảnh báo đầu tiên), cảnh báo bay lên bản đồ khi nối sóng, kết màn quay lại người mở đầu. Vẫn chỉ sửa `showcase/` và test của nó.
- 1/12: **đối chứng mô hình gốc có thu nhỏ theo độ cao** (`scale_base_model.md`, không sửa mã): mô hình gốc không có lợi có ý nghĩa; cùng thu nhỏ 10 px, E2c hơn có ý nghĩa về recall (+0,294), AP50 chưa có ý nghĩa (+0,149); E2c px10 vẫn ngang mô hình gốc toàn ảnh. Sửa chương 7, 8, phụ lục B; đầu vào cho quyết định #19.
- 2/12: **quyển theo đúng mẫu FSB** (ngoại lệ khoá mã: chỉ `tools/build_thesis.py`, công cụ dựng Word, và docstring `qa_snapshot.py`; không đổi số liệu): số trang bên phải; tài liệu tham khảo và phụ lục đánh lại từ 1; thêm List of Appendices; dòng "Degree" và người hướng dẫn "1." như mẫu; tham chiếu bảng, hình, mục kèm số trang (trường PAGEREF; trỏ vào phụ lục thì không, vì phụ lục đánh số lại từ 1); bỏ tên file nội bộ khỏi các chương khi dựng (phụ lục B giữ). Phụ lục D đổi thành C, bỏ phụ lục bảng phụ. Soát bằng LibreOffice 26.8.3 (cài trong `~/.local/opt/libreoffice`, không cần quyền root): xuất PDF 126 trang, mục lục và số trang điền đủ; sửa thêm danh mục phụ lục (trường TOC giới hạn bookmark bị LibreOffice bỏ qua, nay tự dựng), dòng danh sách cỡ chữ thân bài, khối mã căn trái chữ 10, Bảng D.1 thành C.1. Tài liệu tham khảo đối chiếu Crossref: sửa trang TinyPerson, SeaDronesSee, đủ AFO, C2A đã in LNCS, thêm DOI; thêm tám tài liệu (COCO, PAN, Kalman, MOTChallenge, bootstrap, bootstrap theo cụm, outbox, Jetson). Chương 7 thêm mục 7.7 so với công trình trước; bỏ câu trỏ sai phụ lục ví dụ tính tay ở chương 4.
- 3/12: **ghi rõ nguồn trong quyển** (không đổi số liệu, không đổi mã): tập dữ liệu, công cụ và chuẩn được trích ở lần nhắc đầu trong từng chương; khoảng 30 chỗ trỏ chương chung chung đổi thành số mục; thêm 19 tài liệu đã đối chiếu nguồn gốc (HydroVigilance và SeaDronesSee-MOT trên Kaggle, thông số DJI Matrice 4 cho góc 82°, NVIDIA Jetson Orin, CVAT, dHash, SHA-256, PyTorch, OpenCV, pandas, Matplotlib, Pydantic, FastAPI, pytest, Leaflet, SQLite, MQTT, GPX, JSON Lines). Quyển có 50 tài liệu tham khảo; tham chiếu kèm số trang 213 chỗ. Chi tiết ở `docs/luan_van/tai_lieu_tham_khao.md`.
- 4/12: **so quyển với bộ tài liệu mẫu của trường** (đồ án mẫu, hướng dẫn trình bày, mẫu Word, đề cương GRA591) và làm ba mục ưu tiên: (1) bỏ mọi tên file nội bộ khỏi các chương và phụ lục A khi dựng (bộ lọc của `tools/build_thesis.py` mở rộng từ `.md` sang các đuôi khác và đường dẫn `runs/…`, `configs/…`; ngoại lệ khoá mã như mục 2/12; phụ lục B, C giữ); (2) chương 5 thêm **mục 5.9 quy trình và quản lý dự án** (mốc kế hoạch và thực tế, Bảng 5.4; ngân sách GPU; rủi ro và thứ tự cắt; nhật ký quyết định; quản lý cấu hình, hai khoá), chỉ dùng mốc và sự kiện có trong ROADMAP và git; (3) thêm **Copyright Acknowledgements** sau phụ lục theo mẫu (khung lũ không phát hành lại, nguồn ảnh vệ tinh Esri trong ba ảnh chụp trạm mặt đất, giấy phép từng tập dữ liệu, AGPL-3.0 của Ultralytics, BSD-2 của Leaflet; giấy phép AFO còn **[LICENCE TO VERIFY]**). Còn lại so với đề cương môn, chờ hỏi cô: đánh giá với người dùng, tổng quan sản phẩm hiện có, gắn NFR với ISO/IEC 25010, đạo đức và quyền riêng tư. Cùng ngày **thêm sáu sơ đồ** (SVG trong `docs/thesis/figures/src/`, dựng PNG bằng `tools/thesis_figures.py --diagrams`, không sửa mã): Hình 2.1 vì sao người nhỏ bị bỏ sót, 4.1 hình học camera, 4.2 cắt ô và thu nhỏ theo độ cao, 4.3 xác nhận theo mặt đất so với theo dõi trong ảnh, 6.1 dữ liệu và đánh giá theo từng câu hỏi, 6.2 các bước dựng và khoá tập test lũ; mọi số trong hình lấy từ chính văn bản các chương (không có số đo mới). 5/12: **danh mục hình chỉ còn tiêu đề ngắn**: khi dựng, câu đầu của chú thích hình là tiêu đề (vào danh mục), phần giải thích thành đoạn kiểu "Figure Note" ngay dưới (`tools/build_thesis.py`, ngoại lệ khoá mã như trên); chú thích Hình 3.2, 5.1, 7.1, 7.2, 7.4, 7.5 viết lại để câu đầu ngắn, nội dung không đổi. Cùng ngày làm các mục ưu tiên còn lại không cần chờ cô: Bảng 3.3 thêm cột đặc tính ISO/IEC 25010 (tên đặc tính bản 2023 còn **[CHECK AGAINST STANDARD]**); chương 6 thêm **mục 6.6 Ethical Considerations** (ảnh người thật, dữ liệu cá nhân khi vận hành, hậu quả của bỏ sót và báo nhầm); mục 8.3 thêm hai giới hạn (chưa đánh giá với người dùng; liên kết chưa xác thực, chưa mã hoá, trạm chưa kiểm soát truy cập); chương 1, 2 thêm tóm tắt cuối chương; danh mục bảng chỉ còn tiêu đề ngắn (phần giải thích thành đoạn "Table Note" dưới bảng, 12 chú thích bảng viết lại câu đầu); mục lục liệt kê cả phần đầu quyển. Chưa làm: tiêu đề chương hai dòng theo mẫu (ngắt dòng trong tiêu đề làm hỏng mục lục và bookmark), tổng quan sản phẩm hiện có (cần tra nguồn). Sau đó cùng ngày làm luôn **mục 2.6 Existing Products** (mục khoảng trống nghiên cứu thành 2.7) với Bảng 2.1: SARUAV (đọc qua tóm tắt Crossref, MDPI chặn trang), Loc8 (bài DroneDJ), DJI Matrice 4 (thông cáo), DJI FlightHub 2 (blog DJI), ATAK-CIV (kho GitHub); chỉ ghi điều nguồn nói, ô không có nguồn ghi "Not stated". Sửa luôn lỗi cũ: dấu [PENDING #19] ở mục khoảng trống có khoá trích dẫn nên pandoc in thành một trích dẫn, mất cả câu. Tiếp cùng ngày: **Hình 7.2 mới** (recall vận hành theo cỡ người trên tập lũ đã khoá, năm mô hình, khoảng tin cậy theo nguồn; vẽ từ `runs/flood/eval_*_iou0.5/eval_by_size.csv` bằng `tools/thesis_figures.py`, số trùng Bảng 7.3), các hình sau lùi một số: **khung lũ chờ #12 nay là Hình 7.4**, ảnh trạm mặt đất 7.5, 7.6. Khoá mã thêm ngoại lệ `tools/thesis_figures.py` và test của nó (công cụ dựng quyển, không thuộc pipeline). Đề mục chương hai dòng theo mẫu ("Chapter N", xuống dòng, tên chương; căn trái). Trích Blackman (1986) cho bước xác nhận vết, bỏ dấu [CITATION TO VERIFY]. Dọn các dấu nháp đã xong ([UPDATE AFTER LOCK], [UPDATE AT CODE FREEZE], [FIGURE]).
- 6/12: **kiểm hai nguồn còn treo**: (1) giấy phép AFO đúng là CC BY-NC-SA 3.0 trên cả ba trang của chính tác giả (Kaggle, Hugging Face, kho benchmark trên GitHub; trường siêu dữ liệu Kaggle ghi bản IGO, cùng điều khoản); tác giả ghi mô hình huấn luyện trên AFO thừa hưởng giới hạn phi thương mại, nên Copyright Acknowledgements và mục 8.3 ghi rõ điều này, bỏ dấu [LICENCE TO VERIFY]; (2) tên chín đặc tính ISO/IEC 25010:2023 ở Bảng 3.3 khớp bản tóm tắt chuẩn trên iso25000.com, bỏ dấu [CHECK AGAINST STANDARD] (chưa đọc văn bản chuẩn). Toàn văn SARUAV chưa đọc được (tải PDF bị chặn).
- 10/12: **đối chiếu lại quyển với mẫu Word và đồ án mẫu** (ngoại lệ khoá mã: chỉ `tools/build_thesis.py`): số trang chuyển lên góc trên bên phải (mẫu và đồ án mẫu đều để trên; hướng dẫn chỉ ghi "bên phải"); đề mục chương căn giữa; hai trang bìa trải đều cả trang, chữ thường, chỉ hai dòng bộ và trường in đậm; dòng "1. <người hướng dẫn>" dựng bằng XML thô để pandoc không biến thành danh sách. Còn chờ học viên: tên cô hướng dẫn (`configs/thesis.yaml`), lời cảm ơn, câu hỏi nghiên cứu đúng chữ đề cương (chương 1), quyết định #12 (Hình 7.4, cũng là tham chiếu chéo duy nhất chưa có đích) và #19 (mục 2.7, 8.2). Demo: phim tóm tắt 10 video lũ và hai video lũ trọn vẹn theo quy tắc chọn khung (`tools/flood_reel.py`, `tools/flood_full.py`, `./run.sh`), H.264 qua `imageio-ffmpeg` (nhóm dev, học viên đồng ý 10/12).
- 10/12 (tiếp): **soát quyển theo đề cương môn GRA591** (chấm yêu cầu, thiết kế, cài đặt, đảm bảo chất lượng và "giải quyết đúng vấn đề của khách hàng"): thêm mục 7.8 đối chiếu từng yêu cầu FR1–FR14, NFR1–NFR9 với bằng chứng (không thêm số đo), đoạn giới thiệu đầu chương 1 và chương 8 như các chương khác, mục 1.6 và chương 3 trỏ tới 7.8; phụ lục B ghi nguồn của Bảng 7.25, 7.26. Xoá skill `friday-report`; rule mới `thesis.md`, `demo.md`; hai skill còn lại theo giai đoạn khoá mã.
- 10/12 (tiếp): **demo bảo vệ theo mạch mới** (học viên duyệt kế hoạch trong DEMO_BAO_VE): màn 9 "Lũ thật" trong trình chiếu (video nidarx-flood-1 chạy mộc, dừng ở khung `tieu_bieu` để hỏi, rồi lật lớp mô hình; `tools/flood_show.py`, `./run.sh lam-lu-that`, số đối chiếu với `runs/demo/flood_full/tong.csv` và `picks.csv`); phím mũi tên đi theo mạch 0 → 1 → 9 → 6 → 5 → 7 → 8, màn 2–4 chuyển sang hỏi đáp; `tools/flood_full.py` ghi thêm `tong.csv`. Chỉ thêm công cụ và sửa `showcase/` (ngoại lệ khoá mã).
- 11/12: **quyển: thiết kế chi tiết ở chương 3** (mục 3.5 mới; quyết định thiết kế thành 3.6): sơ đồ use case (Hình 3.1) và luồng sự kiện UC1, UC2; bảng bản tin, bảng lưu trữ, bảng API trạm (Bảng 3.5–3.7; Bảng 3.5 cũ thành 3.8); sơ đồ tuần tự gửi cảnh báo khi mất sóng và mất ack, sơ đồ trạng thái outbox và sự cố, sơ đồ triển khai (Hình 3.4–3.6; Hình 3.1, 3.2 cũ thành 3.2, 3.3). Mọi chi tiết đọc từ mã ở commit khoá. Phát hiện khi viết: luật gộp không xét trạng thái, sự cố đã đóng vẫn nhận cảnh báo mới; sửa câu "còn mở" ở quyển 4.7.3, 7.3, TECHNICAL, THUAT_TOAN; thêm giới hạn ở 8.3 và một dòng CAI_TIEN mục 4 (không sửa mã). Quyển 140 trang.
- 11/12: **quyển: thêm hình**. Hình 1.1 (bài toán: ba bước trên UAV và ba ràng buộc, SVG). Chương 7 thêm bốn hình do `tools/thesis_figures.py` vẽ từ `runs/`: 7.4 bỏ sót theo độ cao (mô phỏng), 7.5 cảnh báo đúng/trùng/nhầm trên chuỗi v21, 7.6 mười hai cảnh báo đầu tiên của lần gom theo mặt đất trên v21 (ảnh cắt SeaDronesSee-MOT, Apache 2.0, không chọn tay, phân loại khớp `track_eval.json`), 7.7 độ trễ lớn nhất có và không thăm dò (mô phỏng). Khung lũ chờ #12 thành Hình 7.8, hai ảnh trạm thành 7.9, 7.10; trang bản quyền ghi ảnh SeaDronesSee-MOT. Hình 7.1–7.3 vẽ lại giống hệt. Quyển 145 trang.
- 11/12: **quyển: bản nộp**. Lời cảm ơn viết nháp (không tên người, học viên tự sửa); bỏ hình khung lũ (#12, không in ảnh có bản quyền, câu thay thế ở 7.5) nên hai ảnh trạm thành Hình 7.8, 7.9; bỏ dấu PENDING #19 (giữ cách viết theo đề xuất 10/11). Còn chờ học viên: tên người hướng dẫn (`configs/thesis.yaml`), câu chữ ba câu hỏi theo đề cương (ch1 mục 1.3, dấu CHECK). Dựng: 0 chỗ không thấy đích.
- 11/12: **slide bảo vệ** (tiếng Anh, 16 slide, khoảng 14 phút + 6 phút demo; mạch: vấn đề, ba câu hỏi, kiến trúc, hai ý chính, tập lũ, kết quả RQ1–RQ3, yêu cầu, đóng góp và giới hạn, demo, kết). Ra `runs/slides/FloodEye_defence.pptx`, dựng bằng `runs/slides/build_deck.js` (pptxgenjs, cài ngoài dự án). Số chép từ quyển chương 7, 8; hình dùng lại `docs/thesis/figures/`; không có ảnh lũ (màn 1 của demo đã chiếu). Ghi chú người nói kèm thời gian ở từng slide. Còn chờ tên người hướng dẫn ở slide 1.
- 11/12: **lời thuyết trình** `docs/THUYET_TRINH.md` (tiếng Việt, slide vẫn tiếng Anh; bản tiếng Anh dự phòng `THUYET_TRINH_EN.md`; từng slide kèm thời gian, phần demo theo mạch màn 0, 1, 9, 6, 5, 7, 8; chỉ dẫn thao tác tiếng Việt); `build_deck.js` chép từng mục vào ghi chú người nói, lệch số mục thì dừng.
- 11/12: **bổ sung chi tiết** theo yêu cầu học viên. Quyển: 4.3.1 cấu hình huấn luyện (`configs/experiments/E2c_s0.yaml`, `runs/train/E2c_s0/args.yaml`), 4.7.4 đủ trọng số điểm ưu tiên (`ground/priority.py`), 6.3.4 cách đo p50/p95 và tập hiệu chỉnh INT8 (`rq2_t4.md`); quyển 145 trang. Slide: thêm "bốn mô hình trên ba loại dữ liệu" (Bảng 7.12) và "trạm mặt đất: sự cố, ưu tiên", 9 slide dự phòng sau slide cảm ơn (Bảng 7.3, 7.15, 7.16, 7.22 đọc thẳng từ quyển, Hình 7.6, 7.4, 3.4, 3.6, 4.1); 18 slide chính. Lời thuyết trình: lời cho hai slide mới, ghi chú slide dự phòng, mục hỏi đáp dự kiến 16 câu.
- 12/12: **theo góp ý của cô** (dữ liệu video ít nên tập trung kỹ thuật; video nào bắt được người, tỉ lệ, bao nhiêu px thì ổn định ở độ phân giải nào; demo wow hơn). `tools/flood_by_video.py` đọc lại dự đoán đã lưu của tập lũ (không chạy lại mô hình, không chọn tham số): theo video, theo px vào mạng (hệ số letterbox: 1080p nhân 0,667, 480p nhân 1,499), theo độ phân giải, theo lý do bỏ sót; `tools/flight_rule.py` quy tắc bay; kết quả `docs/results/flood_by_video.md`. Kết luận: thước đo đúng là px mạng thấy; dưới 8 px không dùng được, ảnh lũ tốt nhất 11–32 px; chạy toàn ảnh 1280 thì camera 4K, 1080p, 720p như nhau. Quyển: mục 7.5 viết lại (7.5.1–7.5.5), Bảng 7.25–7.27 và Hình 7.8 mới; bảng yêu cầu thành 7.28, 7.29, hai ảnh trạm thành Hình 7.9, 7.10. Slide: hai slide chính mới (px vào mạng, quy tắc bay) và một dự phòng (Bảng 7.25), 20 + 10 slide. Demo: màn 10 Thước pixel (`tools/pixel_ruler.py`, `./run.sh lam-thuoc-px`, phím P), mạch 0, 1, 9, 10, 6, 5, 8. Lời thuyết trình cập nhật, thêm ba câu hỏi đáp.
- 12/12: **bốn việc sau góp ý**: kết luận chương 8 và tóm tắt (vẫn 150 từ) nêu kết quả px vào mạng; màn 10 ghi hệ số thu nhỏ thay cho độ cao tương đương (khung camera nghiêng, mức 4 px vượt xa độ cao bay thực tế); `CAI_TIEN.md` mục 1.6 hai mô hình bổ sung theo cỡ người (đề xuất, sau bảo vệ); slide 12 thêm dòng người 1,0 m. Quyển 149 trang.
- 16/12: **quyển, bản sau bảo vệ**: chương 7 thêm Bảng 7.1 tổng hợp kết quả theo câu hỏi con (số chép nguyên từ các bảng của chương), các bảng cũ 7.1–7.29 lùi thành 7.2–7.30 (tham chiếu trong chương 4, 7, 8, phần đầu, phụ lục B đã đổi theo; `SO_LIEU_BAO_VE.md` và slide giữ số của bản nộp 11/12). Thêm Hình 7.9 định tính trên SeaDronesSee val (CC0): mô hình gốc toàn ảnh và mô hình chính thu nhỏ về 10 px, ba khung theo đúng ba quy tắc của `tools/demo_panels.py`, công cụ mới `tools/thesis_qualitative.py` (chữ tiếng Anh, cắt vùng theo quy tắc cố định), số đếm ở `runs/thesis/qual_sds/picks.csv`; hai hình điều phối lùi thành 7.10, 7.11. Khung v09_003075: nhãn trông lệch trái người bơi, không khớp kể cả IoU 0,3; chưa đối chiếu nhãn gốc. Bìa điền người hướng dẫn Nguyen Bich Thuy (`configs/thesis.yaml`); bỏ dấu đối chiếu đề cương ở 1.3 theo quyết định của học viên, giữ câu chữ ba câu hỏi đang dùng (chưa so từng chữ với đề cương, file đề cương không có trong kho). Bản Word không còn dấu chờ nào.
- 11/12: **bản Word cho Google Docs**: đưa lên Google Docs thì 282 chỗ "(p. )" trống và 3 danh mục chỉ có "Right-click and choose Update Field" (Google Docs không tính trường Word). Thêm `tools/fill_docx_fields.py` (chạy bằng Python của LibreOffice): cập nhật mục lục, danh mục và trường số trang rồi lưu `runs/thesis/FloodEye_thesis_google.docx`; đã kiểm 282/282 tham chiếu có số, bố cục giữ nguyên khi xuất PDF.
- 29/11: đọc trọn chương 7 cạnh file kết quả: số trong bảng đúng, sửa khoảng ba mươi câu diễn giải mạnh hơn bằng chứng (nặng nhất: ở 10 khung/giây ByteTrack ngang geo mà 2 báo nhầm so với 44). Nháp tiếng Việt chương 5 chỉ có ghi chú, chưa sửa theo.
- 29/11: **khoá mã** (trễ một ngày) tại `6cb6b0e`: 312 test trong 46 file; chương 5, phụ lục B, D cập nhật theo `runs/qa`. Đính chính MIDDTD (6–9 FPS), hai bài tổng quan, trang MathWorks, phụ lục A.
- 26/11: soát toàn quyển: `check_thesis_numbers.py` báo thêm tham chiếu hỏng (bảng, hình, mục, chương, phụ lục; hiện 0); lướt danh sách tham chiếu kèm tiêu đề mục, bảng (không đọc lại từng mục được trỏ tới). Sửa chương 7 (và nháp chương 5): đổi cỡ khung trên GPU **đã cài** nhưng chỉ đo trên máy cá nhân, không phải "chưa làm"; tiêu đề mục 7.2 bỏ "Keeping Up" (đọc như khẳng định thiết bị theo kịp). Chương 6: ghi rõ chỉ một seed.
- 26/11: **hình cho quyển** (`docs/thesis/figures/`): hai sơ đồ chương 3 vẽ bằng SVG (sơ đồ gói theo quan hệ import đo từ mã), Hình 7.1 và biên Pareto (Hình 7.2) vẽ lại nhãn tiếng Anh từ CSV (`tools/thesis_figures.py`), ba ảnh màn hình điều phối (Hình 5.1, 7.4, 7.5) chụp từ chuyến bay mô phỏng `hotay_quet` có mất sóng. Hình 7.3 (ba khung lũ) chờ #12 vì ảnh lũ có bản quyền. **Trích dẫn**: bão Yagi (Văn phòng Điều phối viên Liên Hợp Quốc, số của Cục Quản lý đê điều và Phòng, chống thiên tai), số liệu SAHI, TensorRT 10.16.1, luật M trên N, hai bài tổng quan; câu về MIDDTD viết lại chỉ theo tóm tắt (trang MDPI chặn, học viên cần đọc toàn văn). Demo: nhãn "Vị trí giả lập" chung cho chuyến bay mô phỏng và video lũ, chuyển xuống góc dưới cho khỏi đè thông báo mất sóng; kiểm tra cổng của `chay` đặt `SO_REUSEADDR` như uvicorn (trước đó báo bận nhầm khi cổng còn TIME_WAIT).
- 25/11: **dựng file Word** (`tools/build_thesis.py`, `configs/thesis.yaml`, pandoc 3.6.4): bìa, tóm tắt, mục lục, danh mục bảng tự sinh, trích dẫn APA, đánh số trang La Mã rồi Ả Rập. Chưa kiểm bằng mắt trong Word.
- 25/11: quyển tiếng Anh thêm phần mở đầu (`front_matter.md`: tóm tắt 147 từ, bảng viết tắt; lời cảm ơn để học viên viết) và phụ lục A (hướng dẫn gán nhãn), B (lệnh tái lập từng bảng), D (danh sách test); phụ lục C (bảng phụ) để cắt đầu tiên. `tools/qa_snapshot.py` chụp số liệu kiểm thử và cỡ mã cho lúc khoá mã; `check_thesis_numbers.py` kiểm cả phần mở đầu, phụ lục và bỏ qua số bảng, số mục (31 số cần kiểm tay còn 0). Demo: trạm không chết luồng cập nhật khi file dữ liệu bị xoá; `chay` dừng nếu cổng còn bận.
- 24/11: **khoá tập lũ** (188 khung, 509 người, `MANIFEST.sha256` 566 file) và chấm E1, E2, E2c, E3, E4tiled (`flood.md`): kết quả trái dự đoán, tinh chỉnh không nâng AP50 trên ảnh lũ, chỉ tăng recall người nhỏ. Khung thainguyen_003120 thiếu nhãn (đám đông), phát hiện sau khoá: giữ khoá, thêm phân tích độ nhạy. Ảnh demo theo ba quy tắc; `relabel_agreement.py` sửa để chạy dạng script.
- 24/11: quyển tiếng Anh chương 7 (kết quả) và chương 8 (kết luận) xong. **Giao diện demo làm lại**: màn hình điều phối (thanh trạng thái chuyến bay, ô số lớn, nhãn ưu tiên bằng chữ, chú giải nổi trên bản đồ) và ba tab Xem lỗi, Chạy thử, Sân thử cùng bảng màu tối với tab Hiểu dự án (quy tắc ui-ux-pro-max, bố cục Mintlify trong awesome-design-md); tab Hiểu dự án thêm kết quả tập lũ đã khoá và số đo T4 (TECHNICAL 12.5).
- 22/11: cập nhật tài liệu theo quyển tiếng Anh (ROADMAP trạng thái và lịch, TONG_QUAN mục 8, LABELING mục 9, DAN_Y, README, TECHNICAL, CLAUDE.md, rule, skill); khoá tập lũ đề xuất 25/11.
- 21/11: bản tiếng Anh chương 1–6 trong `docs/thesis/` (chương 3 yêu cầu và kiến trúc, chương 5 cài đặt và đảm bảo chất lượng viết mới), `references.bib`, `tools/check_thesis_numbers.py`.
- 21/11: cô chốt quyển viết **tiếng Anh**, giãn dòng 1,5 (#21); kế hoạch quyển và lịch tới bảo vệ ở `docs/KE_HOACH_QUYEN.md`; khoá tập lũ đề xuất 25/11.
- 21/11: chuẩn bị ngày khoá: `scripts/eval_flood.sh` thêm so cặp (E1–E2, E2–E2c, E1–E2c, E2c–E3, E2c–E4tiled, E2c–E2e nếu chạy) và `eval/flood_tables.py` ghép mọi bảng tập lũ cho luận văn; `tools/relabel_agreement.py` đo độ nhất quán khi gán lại 20 khung. Chạy thử trên nhãn 2 task (chỉ thống kê nhãn, không chạy mô hình).
- 13/11: chữ có dấu trên video demo (dựng lại video, số khung/giây không đổi); `--gpu-resize` tắt được bằng `--no-gpu-resize` và mỗi biến thể câu hỏi 2 ghi rõ `gpu_resize` (trước đó `configs/edge.yaml` bật nên chạy lại `rq2_t4.yaml` sẽ không còn đo cv2); notebook đo lại trên T4 (`rq2_t4_gpuresize.yaml`), chờ chạy.
- 12/11: cập nhật README, LABELING mục 8 (bước 5: ảnh so sánh sau khi chấm), bảng file trong TECHNICAL, CLAUDE.md, quy tắc `.claude/rules/` (đo thời gian, đổi cỡ khung, ảnh trình bày) và ba skill theo các thay đổi 10/11.
- 8/11: cỡ người dự kiến so với nhãn (`person_px_check.md`): box người bơi lớn hơn giả định 0,5 m khoảng 1,8–2,6 lần; mô phỏng với người 1,0 m cho thu nhỏ theo độ cao giúp rõ hơn (30 m bỏ sót 0,867 → 0,400).
- Cải tiến âm, giữ làm tuỳ chọn: phóng to người nhỏ (`upscale_small.md`), lượt toàn ảnh sau thu nhỏ (`full_pass.md`), đồng bộ và làm mượt gimbal (`georef_sync.md`), ngưỡng theo cỡ (`conf_by_size.md`), đếm người theo cụm hoặc theo khung trong cửa sổ (`rq3_group.md`, #18).
- Cải tiến có lợi, tuỳ chọn (mô phỏng): định vị theo góc gimbal (`georef_pitch.md`, chưa tốt hơn tính chung), tự hiệu chỉnh la bàn (`rq3_yawcalib.md`), bán kính theo độ chính xác GPS bộ thu báo (`rq3_gpsacc.md`), mất gói theo cụm trong giả lập mạng (`rq3_burst.md`).
- Sân thử trong `python -m console` (13 câu hỏi dựng sẵn); số người ước tính mỗi sự cố (`group_size`).
- Dọn dẹp: cắt E5 (YOLO11s), bỏ cấu hình E2b, E2d, `benchmark_speed.py`, `live_demo.py`; chạy lại E0, E4, cắt ô tự viết và `rq3_gps.yaml` trên máy này vì thư mục kết quả cũ không còn; skill `/try-improvement`.

**Nhật ký 21/10–6/11** (tóm tắt; chi tiết trong lịch sử git của file này):
- 21–23/10: E0, E1, E4 trên VisDrone; E2 (VisDrone) và E2c (+ AFO) xong, E2c thành mô hình chính (`visdrone_E2.md`, `E2c.md`, `afo_E1_E2.md`).
- 26–28/10: E3 (P2) xong, âm (`E3.md`); E6 thử trên SeaDronesSee dẫn tới thu nhỏ theo độ cao (`e6_sds_pilot.md`, `scale_by_altitude.md`, #13); mô phỏng câu hỏi 3 theo độ cao, cơ chế `bytetrack_cmc` bỏ sót (`rq3_altitude.md`, `rq3_cmc_cause.md`); gộp sự cố ở trạm (`alert_memory.md`); `scripts/eval_flood.sh`.
- 2–4/11: luồng câu hỏi 2 trên Kaggle (`run_rq2.py`); tần số theo độ cao (`rq3_adaptive.md`, `rq3_altprofile.md`); sai số vị trí từ vị trí trong ảnh; demo hai drone; giao diện `python -m console`; giả lập thời gian thiết bị biên, demo bảo vệ một lệnh (`demo_bao_ve.sh`).
- 4/11: chốt #7, #10 (lùi khoá tới 11/11), #13, #14, #15; gộp hai nguồn San Angelo, tập còn 188 khung, không trùng với tập train.
- 5–6/11: bảng thuật ngữ chuẩn, tab "Hiểu dự án"; sai số vị trí và vùng tìm 95% (`rq3_geoerr.md`); thăm dò đường truyền (`rq3_network.md`, #17 bật); màn hình điều phối, lớp đáp án, công cụ cho đội đi cứu; E2e phiên 1 và 2.

### 1.2. Phân bổ giờ mỗi tuần (15–20 giờ)

| Tuần | Gán nhãn và dữ liệu | Thí nghiệm | Viết | Code |
|---|---|---|---|---|
| 21–30/10 | 8–10 giờ | 3–4 giờ | 2–3 giờ | ≤ 2 giờ |
| 31/10–13/11 | 3–4 giờ (khoá, rà) | 8–10 giờ | 3–4 giờ | ≤ 2 giờ |
| 14/11–4/12 | 0 | 5–7 giờ | 8–10 giờ | ≤ 2 giờ, đóng băng 28/11 |
| 5–11/12 | 0 | 0 | 15–20 giờ | 0 |

Số khung gán được mỗi giờ là **ước lượng** (khoảng 15–20 khung mỗi giờ, kể cả phóng to người nhỏ và rà lại); đo lại sau 50 khung đầu và chỉnh bảng dưới.

### 1.3. Lịch theo tuần

Cột "Gán nhãn" là số khung tập test lũ đã gán, cộng dồn.

| Tuần | Dữ liệu | Thí nghiệm | Code (chỉ khi cần) | Viết | Gán nhãn | Báo cáo thứ Sáu |
|---|---|---|---|---|---|---|
| 21–23/10 | Gom video lũ, ghi `sources.csv`; dựng dự án CVAT theo LABELING.md; gán thử | E2 lượt 1 xong → `eval_by_size` trên VisDrone val, `compare_runs` với E1 | Push, xem CI chạy | Chương 2 | 30–50 | 23/10: bảng VisDrone (E0, E1, E4, cắt ô riêng); E2 nếu kịp; demo pipeline + trạm mặt đất (telemetry giả lập); RQ3 chạy thử; hỏi cô quyết định #1, #7, #10 |
| 24–30/10 | Gán nhãn; tải FinlandProper, chia theo video, `check_leakage` (thực tế: FinlandProper tạm bỏ) | E2 lượt 2 (VisDrone + FinlandProper) trên Kaggle (thực tế: E2c = VisDrone + AFO, xong 23/10; E3 xong 28/10) | Bộ chuyển nhãn FinlandProper; yaml đầu P2 cho E3 | Chương 3 | 150 | 30/10: E2 lượt 1 đầy đủ; tiến độ gán nhãn |
| 31/10–6/11 | Gán nốt, rà theo LABELING mục 7, `check_leakage` với mọi tập train, **khoá** (`MANIFEST.sha256`) | ~~E3 (P2) trên Kaggle~~ (xong 28/10); E2e (E2c + C2A) trên Kaggle; RQ2 trên T4 nếu kịp | | Chương 4 | 188; khoá lùi tới 11/11 (#10) | 6/11: tiến độ gán nhãn, lý do lùi khoá |
| 7–13/11 | **Khoá 11/11**: rà, `check_leakage` (kể cả C2A), `MANIFEST.sha256` | E0–E2c, E3, E4 (cắt ô, không thu nhỏ: tập lũ không có độ cao bay, quyết định #13) trên tập lũ; ~~E5 (YOLO11s)~~ (cắt 7/11); E6 nếu cô duyệt; recall theo loại nhiễu; **RQ2 trên T4 bắt đầu sớm 7/11** (chạy thử hai biến thể xong; lần chạy đủ đầu lỗi xuất INT8 với TensorRT 11, đã ghim TensorRT 10 và chạy lại) | ~~Script recall theo thẻ nhiễu~~, ~~`rescale_dataset.py`~~, ~~notebook RQ2 trên Kaggle~~, ~~xử lý sau RQ2 (`scripts/after_rq2.py`)~~ (đã có); 7/11 làm thêm các mục `CAI_TIEN.md` không cần GPU (xem các khối cập nhật 7/11) | Chương 5 (RQ1) | | 13/11: bảng RQ1 đầy đủ |
| 14–20/11 | Gán nhãn (thực tế 22/11: 2/10 video) | 3 seed cho cấu hình cuối (nếu đủ giờ GPU, không thì ghi giới hạn); ~~**RQ3** quét đủ lưới (mô phỏng)~~ (phần lớn xong 6–7/11) + ~~điều tra cơ chế `bytetrack_cmc` bỏ sót~~ (xong 26/10); RQ2 xong (dự kiến sớm hơn, ngay khi Kaggle chạy xong: `after_rq2.py`, `rq3_device.yaml`) | ~~Recall theo kích thước trong mô phỏng~~ (đã có, `RecallCurve`); thay đường recall E6 thử bằng đường đo trên tập lũ nếu có | | | 20/11: kết quả RQ2, RQ3 |
| 21–27/11 | Gán nốt, gán lại 20 khung, **khoá 25/11** (đề xuất), chấm ngay (`scripts/eval_flood.sh`, `demo_panels.py`) | Phân tích lỗi trên tập lũ; ~~hiệu chỉnh hồ sơ thiết bị~~ (xong 8/11); ~~đổi cỡ khung trên GPU~~ (xong 10/11, #20); đo lại trên T4 nếu còn giờ (có thể bỏ) | ~~So cặp và bảng tập lũ tự động, kiểm số quyển~~ (xong 21/11) | Quyển tiếng Anh (#21): ~~chương 1–6~~ (xong 21/11), chương 7, 8, tóm tắt (`KE_HOACH_QUYEN.md`) | | 27/11: kết quả tập lũ, tiến độ quyển |
| 28/11–4/12 | | | **Đóng băng mã 28/11**; dựng file Word (pandoc, cần học viên đồng ý cài) | Bản thảo tiếng Anh đầy đủ, kiểm số | | 4/12: bản thảo |
| 5–11/12 | | | Công cụ demo mới (video lũ trọn vẹn, phim tóm tắt, màn Lũ thật; thực tế 10/12) | Sửa theo góp ý; khớp mẫu trường, mục 7.8 (thực tế 10/12) | | 11/12: bản hoàn chỉnh |
| 12–15/12 | | | | Slide; video demo dự phòng; diễn tập có bấm giờ; thử máy chiếu | | 15/12: bảo vệ |

### 1.4. Ngân sách GPU Kaggle

Mỗi lần huấn luyện ở 1280 khoảng 8–10 giờ T4 (E2 lượt 1, 60 epoch: khoảng 8 giờ). Hạn mức khoảng 30 giờ mỗi tuần (cần kiểm tra trên tài khoản).

| Tuần | Lần chạy | Giờ GPU ước lượng |
|---|---|---|
| 21–23/10 | E2 lượt 1 | 8 |
| 24–30/10 | E2 lượt 2 (thêm FinlandProper); thực tế: E3 | 10 |
| 31/10–6/11 | ~~E3 (P2)~~ đã chạy trước (hai phiên); giờ trống: E2e (E2c + C2A, quyết định #14), phiên 1. Tập train gấp khoảng 1,66 lần E2c nên một phiên 12 giờ không đủ 55 epoch; phần còn lại chạy tiếp (`resume`) tuần sau | 10 |
| 7–13/11 | ~~E2e phiên 2~~ (xong 7/11); ~~E5 (YOLO11s)~~ (cắt 7/11); ~~xuất TensorRT, đo RQ2~~ (xong 8/11) | 6 + 2 |
| 14–20/11 | 2 seed thêm cho cấu hình cuối | 20 |

Không tuần nào vượt hạn mức nếu không chạy lại. Lần chạy hỏng thì đẩy seed sang Colab (như đề cương).

### 1.5. Khi trễ

Thứ tự cắt của đề cương giữ nguyên: phần mở rộng (nhiều drone, xếp ưu tiên) → độ đẹp trạm mặt đất → E3 → `sim/netem`. Đã cắt: mọi việc cần Jetson (`docker/edge-jetson.Dockerfile`, đo điện năng thật).

Riêng tập test lũ, nếu tới 4/11 chưa đủ 200 khung đã rà: **giữ khoá với số khung đang có nếu từ 150 trở lên** (khoảng tin cậy rộng hơn, ghi vào giới hạn), hoặc lùi khoá tối đa tới 11/11. Lùi quá 11/11 thì RQ1 trên tập lũ không kịp báo cáo 13/11. Chọn cách nào là quyết định #10, hỏi cô ngày 23/10. **Chốt 4/11: lùi khoá tới 11/11** (chưa gán khung nào nên không thể khoá với 150).

Không cắt tập test lũ và phần đánh giá.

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
| `docker/edge-jetson.Dockerfile` | Dựa trên ảnh Ultralytics cho JetPack | **Đã cắt** (21/10: không có Jetson) |
| `compose.yaml` | `ground` + 2–3 dịch vụ `edge`, mỗi dịch vụ phát lại một video | Demo nhiều drone (mục 9 của đề cương) bằng một lệnh `docker compose up` |

Trạng thái 31/10: đã có `docker/ground.Dockerfile` và `docker/dev.Dockerfile` (chạy các script đánh giá); `compose.yaml` có hai dịch vụ `dev`, `ground`. `docker/edge.Dockerfile` và demo nhiều drone bằng compose **chưa viết**; demo hiện chạy bằng `scripts/demo.sh` trên máy. Đây là phần mở rộng, cắt trước theo mục 1.5.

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

Chọn bằng cấu hình, so sánh cả ba trong RQ3; lý do xem mục 5.2. Cả ba trả về cùng kiểu `Confirmation(cluster_id, frames_seen, …)`. Với `bytetrack_cmc`, cách bù bằng telemetry làm trước vì có sẵn từ `georef`; cách ước lượng từ ảnh chỉ làm nếu còn thời gian.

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

## 4. Thí nghiệm

Câu hỏi con của RQ1–RQ3 (RQ1a…RQ3e), trả lời bằng thí nghiệm nào, trạng thái: TONG_QUAN mục 1.3 (đề xuất 6/11, quyết định #16).

### RQ1

| Mã | Cấu hình | Cần thêm |
|---|---|---|
| E0 | YOLO26s COCO, 640 | Đã có |
| E1 | 1280 | Đã có |
| E2 | Fine-tune (VisDrone; FinlandProper tạm bỏ) | Xong: E2 (VisDrone), **E2c (+ AFO), mô hình chính**; E2b (+ C2A) và E2d (+ HydroVigilance) không chạy, cấu hình xoá 7/11; E2e (E2c + C2A) xong 7/11, kết quả âm: kém E2c ở người nhỏ, không hơn có ý nghĩa ở người to (#14, `E2e.md`) |
| E3 | E2c + đầu P2 | Xong 28/10, không đáng chi phí (`docs/results/E3.md`) |
| E4 | E2c + cắt ô | Xong trên VisDrone và SDS; thêm biến thể thu nhỏ theo độ cao (`--target-person-px`), chỉ đánh giá trên SDS (#13); trên tập lũ chỉ cắt ô, xong 24/11 (`flood.md`) |
| E5 | E2c với YOLO11s | **Cắt 7/11** (việc đầu tiên trong thứ tự cắt, mục 1.5; tiết kiệm khoảng 10 giờ GPU); cấu hình đã xoá, lấy lại từ lịch sử git nếu cô yêu cầu |
| E6 | Recall theo số pixel trên người (thu nhỏ nhiều mức); 48 MP và 4K là hai điểm trên đường cong | Đã có `tools/rescale_dataset.py`, `eval/recall_by_pixels.py`; chạy thử trên SDS (`e6_sds_pilot.md`); xem mục 5.3 |

Đánh giá trên: VisDrone val và test-dev, AFO test, SeaDronesSee (người dưới nước, độc lập với dữ liệu huấn luyện), tập test lũ (TECHNICAL 15.1). FinlandProper dự kiến ban đầu đã tạm bỏ (162 GB). Theo mục 8.5 của đề cương:
- AP ở conf 0,001, recall vận hành ở conf 0,25;
- `max_det=1000`;
- IoU 0,3 cho nhóm dưới 8 px;
- 3 seed cho thí nghiệm có huấn luyện.

### RQ2

Cấu hình tốt nhất của RQ1 × {FP16, INT8} × chế độ công suất. Đo theo từng chặng (cắt ô, suy luận, gộp, `georef`, `confirm`). Đầu ra là đường recall theo FPS, đánh dấu ngưỡng 2 FPS. **Đo trên Kaggle T4** (chốt 21/10: không có Jetson); bỏ trục chế độ công suất; báo thứ hạng tương đối giữa các cấu hình, không quy đổi ra FPS trên Jetson (TECHNICAL mục 14.4). Thực hiện: `notebooks/kaggle_rq2.ipynb` (ghim TensorRT 10.16; INT8 với TensorRT 11 không build được trên T4) → tải `runs/rq2/` → `scripts/after_rq2.py` (so cặp, hiệu chỉnh hồ sơ thiết bị) → `rq3_device.yaml` (thiết bị yếu, mô phỏng) → `docs/results/rq2_t4.md`, chương 5 mục 5.2. **Xong 8/11.**

### RQ3

| Biến | Giá trị |
|---|---|
| N | 1, 3, 5, 10 |
| Chiến lược xác nhận | `bytetrack`, `bytetrack_cmc`, `geo` |
| Bán kính gom của `geo` | 1, 2, 3, 5, 8 m |
| Nhiễu telemetry | GPS σ = 0, 2, 5 m; lệch góc camera 0, 1, 3° |
| FPS | 1, 2, 4 |
| Độ cao × vận tốc | 30/50/80/100 m × 5/10 m/s |
| Mạng | tốt; mất gói 10–30%; mất sóng 30–120 s |

Nhãn theo thời gian lấy từ `sim/flight.py` (mục 3.5); kiểm chứng trên video thật bằng SeaDronesSee-MOT (có `track_id` và metadata bay, `docs/results/sds_mot_confirm.md`).

Chỉ số thêm cho phần xác nhận: số lần **gộp nhầm** (hai người thành một cảnh báo) và **tách nhầm** (một người thành nhiều cảnh báo), theo bán kính gom và mức nhiễu telemetry. Bán kính gom của `geo` phải gắn với sai số định vị: GPS lệch vài mét; camera lệch 1° ở 50 m làm điểm chiếu lệch khoảng 0,9 m (50 × tan 1°). Đây cũng là chỗ định lượng giới hạn của giả định "camera nhìn thẳng xuống".

---

## 5. Những điểm kỹ thuật cần để ý

### 5.1. Bảng GSD vẫn coi 82° là góc ngang

Bảng ở mục 4.2 của đề cương vẫn tính với 82° là góc ngang. Theo hiểu biết của tôi, FOV 82° của Matrice 4T là góc chéo; tiêu cự tương đương 24 mm cũng ứng với góc ngang chỉ khoảng 74°. Nếu đúng vậy:
- người ở 50 m là khoảng 25 px, không phải 22 px;
- thời gian người nằm trong khung ở 50 m, bay 10 m/s, là khoảng 4,3 s, không phải 5 s.

Thêm hai lập luận củng cố: tiêu cự tương đương 24 mm trên khổ full-frame cho góc chéo khoảng 84° và góc ngang khoảng 74°; DJI ghi Matrice 4E (cùng 24 mm) là 84°, tức hãng dùng góc chéo cho cả dòng sản phẩm. Từ góc chéo 82°, góc ngang khi quay 4K khoảng 70–74° tuỳ cách camera cắt khung, nên người ở 50 m khoảng 25–28 px.

Kết luận của đề cương không đổi, và hơi có lợi hơn: người lớn hơn, vùng phủ hẹp hơn, thời gian người nằm trong khung ngắn hơn khoảng 15%. Đề cương đã nộp thì giữ nguyên. Trong luận văn ghi thành mục "Điều chỉnh cho luận văn":
- tính góc ngang từ tiêu cự tương đương và chế độ cắt khung của video, ghi rõ giả định (`gsd_calc.py --fov-type diagonal`; mặc định của script sẽ đổi thành 82°, góc chéo);
- với từng bộ dữ liệu, tính GSD từ metadata thật (độ cao, thông số camera) nếu có, thay vì dùng một con số chung.

### 5.2. ByteTrack ở 2 FPS

UAV bay 10 m/s, xử lý 2 FPS: mặt đất dịch khoảng 5 m giữa hai khung. Ở 50 m (GSD khoảng 2 cm/px), quãng đó là khoảng 200–250 px, trong khi box người chỉ khoảng 25 px. Độ chồng lấn giữa hai khung bằng 0, nên ByteTrack không ghép được. Bộ lọc Kalman cũng không cứu được, vì chuyển động ở đây do camera di chuyển chứ không phải do người.

Vì vậy mã có ba chiến lược (mục 3.6). So sánh `bytetrack` → `bytetrack_cmc` → `geo` là một kết quả đáng viết trong RQ3: chỉ ra vì sao cách tracking thông dụng gãy trên UAV ở tần số khung thấp, và cách khắc phục.

### 5.3. E6: đổi thành khảo sát recall theo số pixel trên người

Chưa thấy bộ dữ liệu công khai nào có ảnh 48 MP từ UAV kèm nhãn người (FinlandProper là 1920×1024). Thay vì so trực tiếp "48 MP với 4K", E6 được đặt lại như sau:

1. Lấy ảnh độ phân giải cao nhất có nhãn.
2. Thu nhỏ theo nhiều mức (1×, 1/1,5, 1/2,1, 1/3, 1/4) bằng `tools/rescale_dataset.py`; nhãn được co theo cùng tỉ lệ.
3. Chạy cùng mô hình, vẽ đường **recall theo kích thước người tính bằng pixel**.
4. 48 MP và 4K chỉ là hai điểm trên đường cong (chênh khoảng 2,1 lần mỗi chiều). Ghép với bảng GSD, cùng đường cong đó trả lời câu "bay cao tối đa bao nhiêu", nên E6 nối thẳng vào khuyến nghị độ cao bay.

Giới hạn phải ghi rõ: thu nhỏ ảnh không tái tạo được nhiễu cảm biến, độ nhòe và mức nén của camera thật. Có thể thêm làm mờ và nén JPEG ở mỗi mức để gần thực tế hơn, nhưng vẫn gọi là mô phỏng. Hỏi cô hôm thứ Sáu.

Đã chạy thử 26/10 trên SeaDronesSee 4K (thu nhỏ 1, 2, 3, 4, 6 lần; `docs/results/e6_sds_pilot.md`). Phát hiện phụ quan trọng hơn dự kiến: mô hình fine-tune yếu với người **to**, dẫn tới thu nhỏ khung theo độ cao (quyết định #13).

### 5.4. Vùng bỏ qua của VisDrone

Đề cương ghi "phát hiện trong vùng ignored bị tính là báo nhầm". Có thể làm tốt hơn với ít công: giữ các vùng đó thành một file riêng khi chuyển nhãn, và để `eval/` bỏ qua phát hiện rơi vào vùng đó. Mã so khớp hiện tại đã có khái niệm nhãn bị bỏ qua, chỉ cần mở rộng thêm.

### 5.5. Hạn mức Kaggle

Mỗi lần fine-tune ở 1280 trên T4 có thể mất nhiều giờ. Ba seed × nhiều cấu hình sẽ chạm hạn mức tuần. Nên:
- thử nhanh bằng YOLO26n hoặc ít epoch;
- chỉ chạy đủ 3 seed cho cấu hình cuối;
- luân phiên với Colab như đề cương đã ghi.

---

## 6. Quyết định còn treo

| # | Câu hỏi | Ai quyết | Hạn |
|---|---|---|---|
| 1 | Đồng ý đặt lại E6 thành khảo sát recall theo số pixel trên người (mục 5.3)? | Cô | 23/10 |
| 2 | ~~Lab có hỗ trợ mua Jetson không?~~ → chốt 21/10: không có; RQ2 trên Kaggle T4 | Cô | Xong |
| 3 | Có bắt buộc bài báo trước khi bảo vệ không? | Cô, khoa | 16/10 |
| 4 | Hạn nộp quyển? | Khoa | 16/10 |
| 5 | Có video DJI kèm `.SRT` nào để thử `telemetry` với dữ liệu thật không? | Học viên | 23/10 |
| 6 | ~~Tài khoản Kaggle đã xác minh số điện thoại chưa?~~ → xong (E2 chạy được với Internet) | Học viên | Xong |
| 7 | ~~Khoảng tin cậy trên tập test lũ lấy mẫu theo video (cluster bootstrap) thay vì theo ảnh?~~ → chốt 4/11: **theo video** (TECHNICAL 15.3); báo cô 6/11 | Học viên, hỏi cô | Xong |
| 8 | ~~Đặt bộ bọc ByteTrack ở đâu~~ → đã chốt 21/10: bọc trong `detector.py` | Học viên | Xong |
| 9 | RQ3: ByteTrack giữ ngưỡng tạo track 0,25 như bài gốc, hay hạ về bằng conf detector để cùng đầu vào với `geo`? (TECHNICAL 9.2) **Đề xuất 4/11 (chờ học viên chốt):** hạ về bằng conf detector (0,1) cho bảng chính, để hai chiến lược cùng đầu vào; báo 0,25 làm phân tích độ nhạy. Trên SDS v21, v5, v13 hai ngưỡng cho cùng số người được cảnh báo (`sds_mot_confirm.md`), nên chọn cách công bằng không làm đổi kết luận | Học viên | Trước RQ3 (14/11) |
| 10 | ~~Tới 4/11 chưa đủ 200 khung đã rà: khoá với số đang có (tối thiểu 150) hay lùi khoá tới 11/11?~~ → chốt 4/11: **lùi khoá tới 11/11** (mục 1.5); báo cô 6/11 | Cô | Xong |
| 11 | So E2 với E0/E1 trên VisDrone test-dev thay vì val? E2 chọn `best.pt` theo val nên val thiên vị E2 (TECHNICAL 13.5). Đã chạy cả hai tập cho E1, E2: mức tăng giữ nguyên trên test-dev (`docs/results/visdrone_E2.md`); cần cô chọn tập nào là bảng chính | Học viên, hỏi cô | 23/10 |
| 12 | Dùng video lũ có bản quyền (YouTube, báo chí) cho tập test, chỉ công bố nhãn và nguồn, không phát hành lại ảnh: có được chấp nhận? C2A không ghi giấy phép trên GitHub (bản Kaggle ghi MIT, `flood_truoc_khoa.md`): dùng để huấn luyện có ổn? **11/12, bản nộp: không in khung lũ trong quyển (bỏ hình khung lũ ở mục 7.5, thay bằng một câu), chỉ chiếu lúc bảo vệ; vẫn chờ cô xác nhận.** | Cô | 23/10 |
| 13 | ~~Đưa "thu nhỏ khung theo độ cao" thành một đóng góp, đánh giá trên tập lũ cạnh E4?~~ → chốt 4/11: **chỉ đánh giá trên SDS** (có độ cao từ metadata) và trong mô phỏng RQ3. 188 khung lũ lấy từ video YouTube, không có độ cao bay; suy độ cao từ nhãn là dùng nhãn test để đặt tham số. Tập lũ chạy E4 cắt ô không thu nhỏ; ghi giới hạn | Học viên | Xong |
| 14 | ~~Tuần 31/10–6/11 dư khoảng 10 giờ GPU vì E3 xong sớm: seed thứ hai của E2c, E2d, hay E2c + C2A?~~ → chốt 4/11: **E2e = E2c + C2A** (`E2e_s0.yaml`), vì E2c yếu với người to (`e6_sds_pilot.md`) | Học viên | Xong |
| 15 | ~~4/10 video lũ dưới 1080p: tải lại hay giữ?~~ → chốt 4/11: **giữ** (74 khung sau khi gộp San Angelo; bỏ thì còn 114, dưới mức 150), ngoại lệ ghi ở LABELING mục 6 và phần giới hạn của luận văn | Học viên | Xong |
| 17 | ~~Bật thăm dò đường truyền (`--link-probe-s 2`) mặc định trong `configs/edge.yaml` và cấu hình demo?~~ → chốt 6/11: **bật** (`configs/edge.yaml`, `configs/demo/*.yaml`). Mô phỏng: không mất cảnh báo nào, độ trễ lớn nhất giảm ở mọi mức mất gói và mất sóng, dữ liệu gửi gần như không đổi (`rq3_network.md`). Đổi mặc định không làm thay đổi bảng RQ3 cũ (các bảng đó không giả lập mạng). | Học viên | Xong |
| 18 | ~~Bật đếm số người theo cụm (`group_count: clusters`) mặc định?~~ → chốt 7/11: **không bật**. Mô phỏng tốt hơn (nhóm 4 người, recall 0,7: đúng số người 0,303 → 0,524) nhưng video thật SDS v21 kém hơn (0,792 → 0,583, đếm thừa 8/24) vì một người bị tách thành nhiều cụm; cách thứ ba (đếm theo khung trong cửa sổ) hết đếm thừa nhưng vẫn kém (0,750) (`rq3_group.md`). Giữ cả hai làm tuỳ chọn | Học viên | Xong |
| 19 | **Thu nhỏ theo độ cao bay còn là đóng góp không?** Tra 7/11 thấy hai công trình làm đúng ý này: Messmer và cộng sự (ICPR 2022, đổi cỡ ảnh UAV theo độ cao) và Ahmed, Pizarro (OCEANS 2025, thu nhỏ theo độ cao + số ô động, trên chính SeaDronesSee). Đề xuất: **không gọi là phương pháp mới**; giữ thành đóng góp hẹp "đưa vào pipeline thiết bị biên theo telemetry, đo cùng lúc độ chính xác theo nhóm cỡ và khối lượng tính", hoặc chuyển xuống phần hiện thực hoá; trích hai bài ở chương 2, 3. **10/11 đã đọc hai bài (bản arXiv):** AltTiling trùng gần hết (cùng SeaDronesSee, người khoảng 9 px so với 10 px của mình, ô 640 chồng 20%, không phóng to), nên **khẳng định đề xuất: không gọi là phương pháp mới**. Phần khác còn lại: hệ số liên tục theo telemetry từng khung (họ làm tròn sáu mức), độ cao thật trên val gốc (Messmer suy độ cao từ nhãn), nhóm cỡ người với bootstrap cặp theo video (cả hai bài một lần chạy, không khoảng tin cậy), TensorRT + Pareto + tách chặng đổi cỡ khung, và nối với tần số xử lý, xác nhận. Đã viết vào chương 2 mục 2.2 và chương 3 mục 3.4. Kèm theo: đóng góp xác nhận theo mặt đất cũng nên viết hẹp (ghép theo toạ độ thế giới đã có cho theo dõi xe từ drone, MIDDTD 2025; phần mới là đo ở tần số xử lý thấp cho cứu nạn, so với ghép trên ảnh) **11/12, bản nộp: giữ cách viết theo đề xuất 10/11 (đóng góp hẹp, không gọi là phương pháp mới), bỏ các dấu PENDING #19 ở chương 1, 2, 4, 8; vẫn chờ cô xác nhận.** | Cô | Báo cáo 13/11 |
| 20 | ~~Bật đổi cỡ khung trên GPU (`--gpu-resize`) trong cấu hình cuối và cấu hình demo?~~ → chốt 10/11: **bật** (`configs/edge.yaml`, `configs/demo/sds_v21_px10.yaml`). SeaDronesSee val trên RTX 5060: chặng chuẩn bị khung 21,34 → 5,39 ms (trung vị), tổng 50,60 → 43,55 ms, AP50 −0,021 (KTC −0,038 đến +0,017) và recall −0,012 không có ý nghĩa (`gpu_resize.md`). Đề xuất: **bật** cho thu nhỏ theo độ cao; không đổi bảng cũ (bảng cũ ghi rõ cv2). Chưa đo trên T4; giả lập thời gian thiết bị vẫn dùng hệ số thu nhỏ đo với cv2 (thận trọng, không đổi bảng RQ2c) | Học viên | Xong |
| 21 | ~~Ngôn ngữ và giãn dòng của quyển?~~ → cô chốt 21/11: **tiếng Anh, giãn dòng 1,5**, theo mẫu MSE của FPT University; quyển thêm Ch. 3 (yêu cầu, kiến trúc) và Ch. 5 (cài đặt, đảm bảo chất lượng) vì chương trình là kỹ thuật phần mềm. Kế hoạch: `docs/KE_HOACH_QUYEN.md` | Cô | Xong |
| 16 | Trình bày câu hỏi nghiên cứu: giữ ba câu của đề cương, thêm câu hỏi con đo được cho mỗi câu, và luận điểm xuyên suốt "dữ liệu bay giúp cả ba khâu" (báo cáo 6/11). Đã viết vào TONG_QUAN mục 1.3–1.4 dưới dạng đề xuất; cô không đồng ý thì trả về bản cũ trong lịch sử git | Cô | Buổi gặp 6/11 |
