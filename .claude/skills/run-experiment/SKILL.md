---
name: run-experiment
description: Chạy trọn một thí nghiệm của FloodEye (E0–E6) trên một tập dữ liệu - tạo file cấu hình nếu chưa có, chạy dự đoán, đánh giá theo nhóm kích thước ở IoU 0,5 và 0,3, rồi cập nhật bảng trong docs/results. Dùng khi người dùng nói "chạy E1 trên sds", "chạy lại E4", "đánh giá E2c".
argument-hint: <mã thí nghiệm> <tập dữ liệu>, ví dụ "E1 visdrone"
---

# Chạy một thí nghiệm

Tham số: `$ARGUMENTS` (mã thí nghiệm và tên tập dữ liệu). Thiếu một trong hai thì hỏi lại.

Mọi lệnh chạy từ thư mục gốc dự án bằng `.venv/bin/python`. Quy ước đo nằm trong `.claude/rules/experiments.md`; không đổi chúng ở đây.

**Giai đoạn hiện tại:** mã đã khoá tại `6cb6b0e`, mọi thí nghiệm E0–E6 và tập lũ đã chấm xong. Chỉ chạy lại khi quyển hoặc câu hỏi hội đồng cần một con số chưa có; không sửa mã trong `edge/`, `eval/`, `scripts/`, `sim/` để chạy (cần biến thể thì chỉ thêm file cấu hình mới). Trước khi chạy, nói với người dùng con số mới sẽ vào bảng nào của chương 7.

## 1. Cấu hình

Tìm `configs/experiments/<Mã>_<tập>.yaml`.

- Có rồi và `runs/<tập>/<Mã>/` đã có kết quả: hỏi người dùng muốn chạy lại hay chỉ đánh giá lại.
- Chưa có: tạo từ file gần nhất của cùng mã hoặc cùng tập, đổi `source` và `output`, viết dòng chú thích đầu file mô tả cấu hình. Danh sách mã ở mục 4 của `docs/ROADMAP.md`; việc mới (V1–V9) ở mục 1.

## 2. Kiểm tra đầu vào

- `data/processed/<tập>/images/<split>` và `labels/<split>` phải tồn tại. Thiếu thì dừng và đưa lệnh chuẩn bị dữ liệu trong `README.md`; không tự tải dữ liệu.
- File trọng số trong cấu hình phải tồn tại. Thí nghiệm cần fine-tune (E2 trở đi) dùng trọng số tải về từ Kaggle; thiếu thì dừng và nói rõ, không huấn luyện trên máy cá nhân.
- Tập `flood`: không làm theo skill này. Tập đã khoá trước khi chạy mô hình và mỗi cấu hình cuối chỉ chạy một lần (`.claude/rules/experiments.md`); E1 và E2c đã chấm. Chỉ khi có cấu hình cuối chưa chấm mới dùng `scripts/eval_flood.sh <thư mục file xuất CVAT> <Mã>`, rồi làm tiếp từ bước 5. Ảnh và video cho slide, demo theo `.claude/rules/demo.md`; không chọn tay khung khác.

## 3. Dự đoán

- Cấu hình có `slice_size`: `scripts/run_sahi.py --config <file>`.
- Cấu hình có `tile`: `scripts/run_tiled.py --config <file>` (thu nhỏ theo độ cao cần thêm `--altitude-csv` và `--target-person-px`).
- Còn lại: `scripts/run_baseline.py --config <file>`.

Lần chạy trên cả tập mất vài phút tới vài chục phút: chạy nền và báo khi xong.

## 4. Đánh giá

Chạy ở cả hai ngưỡng, kèm mọi thí nghiệm đã có của cùng tập để ra một bảng so sánh:

```bash
D=data/processed/<tập>
for iou in 0.5 0.3; do
  .venv/bin/python eval/eval_by_size.py --runs runs/<tập>/E* \
      --images $D/images/<split> --labels $D/labels/<split> --iou $iou \
      --output runs/<tập>/eval_iou$iou
done
```

Thêm `--ignore $D/ignore/<split>` nếu thư mục đó tồn tại, và `--cluster-pattern` nếu nhiều ảnh cùng một video (`sds_det`: `'^(v\d+)_'`). Hai lần chạy cùng `method` và `imgsz` (ví dụ hai mô hình cùng chạy toàn ảnh 1280) không gộp được vào một lệnh: chấm từng lần chạy riêng, `--output runs/<tập>/eval_<Mã>_iou$iou`.

So với mốc gần nhất (thường là thí nghiệm trước của cùng tập) bằng bootstrap cặp, cũng ở cả hai ngưỡng:

```bash
.venv/bin/python eval/compare_runs.py --a runs/<tập>/<Mốc> --b runs/<tập>/<Mã> --images $D/images/<split> \
    --labels $D/labels/<split> --iou $iou --output runs/<tập>/compare_<Mốc>_<Mã>_iou$iou
```

## 5. Ghi kết quả

Cập nhật file của tập trong `docs/results/` (tạo mới theo bố cục `visdrone_baseline.md` nếu chưa có):

- chép số từ `eval_by_size.csv` và `compare.csv`, ba chữ số thập phân, dấu phẩy; hiệu số lấy từ `compare.csv`, không tự trừ;
- lấy phiên bản thư viện, mã băm trọng số, thiết bị từ `run_config.json`;
- lấy ms/ảnh từ `per_image.csv`, ghi rõ đo trên máy nào;
- thêm lệnh vừa chạy vào mục "Tái lập";
- chép `eval_by_size.png` sang `docs/results/` nếu bảng có thay đổi.

Không sửa số của thí nghiệm không được chạy lại. Số mới đưa vào luận văn thì sửa `docs/thesis/ch7_results.md` (tiếng Anh, dấu chấm; đây là bản chính, nháp tiếng Việt `docs/luan_van/chuong5.md` sửa theo nếu còn dùng), theo `.claude/rules/thesis.md`: chạy `tools/check_thesis_numbers.py`, dựng lại Word bằng `tools/build_thesis.py`. Thí nghiệm đổi trạng thái thì cập nhật cùng lúc bảng trạng thái ở TONG_QUAN mục 8 và ROADMAP (mục 1.3 với việc mới, mục 4 với E0–E6).

## 6. Báo lại

Đưa bảng của thí nghiệm vừa chạy cạnh mốc so sánh gần nhất, và một hai nhận xét. Nêu rõ nếu kết quả trái với dự đoán trong ROADMAP hoặc với thí nghiệm trước, vì đó thường là dấu hiệu lỗi cấu hình hoặc lỗi nhãn chứ chưa chắc là phát hiện mới.

## Không thuộc skill này

- Đo tốc độ (câu hỏi 2): chạy trên Kaggle bằng `notebooks/kaggle_rq2.ipynb` (ghim TensorRT 10, xem TECHNICAL 14.5), tải `runs/rq2/` về rồi `scripts/after_rq2.py`; ghi vào `docs/results/rq2_t4.md`.
- Mô phỏng câu hỏi 3: `sim/sweep_rq3.py` với một `configs/experiments/rq3_*.yaml`; mọi số là **mô phỏng**, ghi nhãn đó trong `docs/results/`.
- Thử một cải tiến của `docs/CAI_TIEN.md`: dùng `/try-improvement`.
