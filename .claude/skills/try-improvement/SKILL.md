---
name: try-improvement
description: Thử một cải tiến trong docs/CAI_TIEN.md của FloodEye từ đầu tới cuối - cài thành tuỳ chọn mặc định tắt (sau khoá mã chỉ bằng gói hoặc công cụ mới), viết test, đo (mô phỏng và/hoặc dữ liệu có nhãn, không dùng tập lũ), ghi docs/results, cập nhật CAI_TIEN, TECHNICAL, TONG_QUAN, ROADMAP, chương 7 quyển tiếng Anh, và đề xuất bật hay bỏ. Dùng khi người dùng nói "làm mục 3.4 của CAI_TIEN", "thử ngưỡng theo cỡ", "code tính năng tiếp theo", "cải thiện điểm yếu X".
argument-hint: <mục hoặc tên cải tiến trong CAI_TIEN.md>
---

# Thử một cải tiến

Tham số: `$ARGUMENTS`. Không có thì đọc `docs/CAI_TIEN.md`, đề xuất một mục còn "Đề xuất" (ưu tiên không cần GPU, liên quan câu hỏi hội đồng dễ hỏi) và chờ người dùng đồng ý.

Quy ước đo ở `.claude/rules/experiments.md`, ràng buộc kiến trúc ở `.claude/rules/pipeline.md`. Không bao giờ dùng tập test lũ để thử hay chọn tham số.

## 0. Khoá mã (từ 29/11, tại `6cb6b0e`)

Chương 5 của quyển báo số test và dòng mã tại commit khoá, nên mã đã khoá (`edge/`, `ground/`, `shared/`, `sim/`, `eval/`, `scripts/`, `training/`) không sửa. Trước bảo vệ 15/12, mỗi yêu cầu cải tiến rơi vào một trong ba đường, nói rõ với người dùng đi đường nào trước khi làm:

1. **Gói hoặc công cụ mới không chạm mã đã khoá** (như `showcase/`, `tools/flood_reel.py`): làm được, kèm test, ghi một dòng "ngoại lệ khoá mã" trong nhật ký ROADMAP.
2. **Cần sửa mã đã khoá**: không làm; ghi vào `docs/CAI_TIEN.md` là "Đề xuất" kèm bằng chứng và cách đo, và đưa vào mục hướng phát triển (Future Work) của chương 8 nếu đáng kể.
3. **Người dùng vẫn muốn sửa mã đã khoá**: nhắc rằng số test, dòng mã ở chương 5 và phụ lục C sẽ phải cập nhật (`tools/qa_snapshot.py`), hỏi lại một lần rồi mới làm.

Các bước dưới đây áp dụng cho đường 1, và cho đường 3 khi người dùng đã xác nhận.

## 1. Đặt câu hỏi và cách đo trước khi viết mã

- Ghi ra: điểm yếu đo được ở file nào trong `docs/results/`, giả thuyết, chỉ số quyết định, mốc so sánh, tham số nào cố định trước (ngưỡng, bán kính, lưới). Tham số chọn trên tập nào (val), kiểm chứng trên tập nào.
- Có cả mô phỏng và dữ liệu thật (SeaDronesSee v21, v5, v13; VisDrone val/test-dev) thì đo cả hai. Mô phỏng hay bỏ qua đúng hiện tượng quyết định kết quả (ví dụ một người tách thành nhiều cụm khi GPS trôi, `rq3_group.md`); kết quả mô phỏng một mình chưa đủ để bật mặc định.

## 2. Cài đặt

- Thêm thành **tuỳ chọn, mặc định tắt** (cờ dòng lệnh trong `edge/main.py` hoặc script tương ứng, khoá cấu hình Pydantic nếu cần). Không bật thì kết quả cũ phải giống hệt: bộ sinh số ngẫu nhiên mới tách riêng, không chen vào chuỗi cũ.
- Đúng ràng buộc của `.claude/rules/pipeline.md`; chỉ số tính sau từ log bằng script trong `eval/`, không tính trong pipeline.
- Test trong `tests/` không cần mô hình, GPU, `data/` hay `runs/`: một test cho hành vi mới, một test "tắt thì như cũ". Chạy `.venv/bin/pytest`.
- Cần quét mô phỏng: tạo `configs/experiments/rq3_<tên>.yaml` (dòng chú thích đầu file mô tả câu hỏi), thêm chỉ số mới vào `METRICS` của `sim/sweep_rq3.py` nếu có.

## 3. Đo

- Mô phỏng: `.venv/bin/python -m sim.sweep_rq3 --config configs/experiments/rq3_<tên>.yaml --jobs 12` (chạy nền nếu lâu). Ít nhất 3 seed; hiện tượng dao động mạnh (mất theo cụm) thì 5.
- Dữ liệu có nhãn: dùng lại `boxes.csv` hoặc `detections.jsonl` đã có khi được (phát lại bằng `--replay`), so cặp bằng `eval/compare_runs.py` hoặc bootstrap cặp trong script `eval/` mới.
- Cải tiến về tốc độ: ghi thời gian chặng bị đổi vào log hoặc `per_image.csv` (như `tile_ms`), chạy bản bật và bản tắt cùng phiên trên cùng máy, tóm tắt bằng `eval/per_image_timing.py`, và vẫn kiểm chứng độ chính xác bằng bootstrap cặp. Đo riêng một phép tính ngoài pipeline thì phải đối chiếu với số trong pipeline (`import ultralytics` ép OpenCV một luồng, `gpu_resize.md`).
- Đọc `run_config.json`: nếu `dirty: true` (mã chưa commit lúc chạy) thì ghi rõ trong file kết quả và commit ngay sau.

## 4. Ghi kết quả

- `docs/results/<tên>.md` theo bố cục `visdrone_baseline.md`: câu hỏi, cách làm, bảng, nhận xét, giới hạn, tái lập. Nhãn **Mô phỏng** hoặc **Sơ bộ** ngay đầu file nếu đúng. Số chép từ CSV, không tự trừ hay chia; tỉ lệ cần thì để script tính.
- Kết quả âm ghi như kết quả dương, tiêu đề nói rõ "kết quả âm".
- Cập nhật cùng lúc:
  - `docs/CAI_TIEN.md`: mục đó thành "Đã làm, tuỳ chọn", "Đã làm" hoặc "Đã thử, bỏ", kèm số chính và file; thêm dòng "Đề xuất" tiếp theo nếu có.
  - `docs/TECHNICAL.md`: đoạn **[Đã có]** hoặc **[Đã có, tuỳ chọn]** ở mục liên quan, bảng file nếu có script mới.
  - `docs/TONG_QUAN.md` mục 8, `docs/ROADMAP.md` (một dòng trong "Nhật ký <ngày>" ở mục 1.1, và bảng trạng thái nếu đổi), `docs/DAN_Y_LUAN_VAN.md` (cột kết quả), và đoạn tiếng Anh ở câu hỏi con tương ứng trong `docs/thesis/ch7_results.md` (giữ nhãn mô phỏng; từ 4/12 đây là bản chính, `docs/luan_van/chuong5.md` sửa theo nếu còn dùng), theo `.claude/rules/thesis.md`: chạy `tools/check_thesis_numbers.py`, dựng lại Word.
  - Thuật ngữ mới thì thêm vào `docs/THUAT_NGU.md`.
  - File kết quả cũ mà kết luận đổi thì thêm một dòng trỏ sang file mới, không sửa số cũ.
- Tính năng nhìn thấy được trong demo thì thêm vào sân thử (`console/sandbox.py`, `sandbox.js`, câu hỏi dựng sẵn) và sửa số câu hỏi dựng sẵn ở README, TECHNICAL 11.4. Đổi cấu hình demo (`configs/demo/`) hay số thiết bị giả lập thì sửa `docs/DEMO_BAO_VE.md`, dựng lại video liên quan và chạy `./run.sh kiem-tra` (`.claude/rules/demo.md`).

## 5. Đề xuất bật hay bỏ

- Đổi mặc định của cấu hình cuối (`configs/edge.yaml`, `configs/demo/`) là một quyết định: thêm một dòng vào mục 6 của ROADMAP với số liệu và đề xuất, hỏi người dùng trước khi đổi.
- Commit theo từng bước (mã + test, rồi kết quả + tài liệu), message tiếng Việt; push khi người dùng đã cho phép trong phiên.
- Báo lại người dùng: một bảng số chính, kết luận, quyết định cần họ chốt.
