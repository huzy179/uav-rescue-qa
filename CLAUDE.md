# FloodEye

Đồ án: phát hiện người kích thước nhỏ từ ảnh UAV trong vùng ngập lụt, hướng tới thiết bị biên (không có Jetson: RQ2 đo trên Kaggle T4, báo thứ hạng tương đối). Mô hình nền YOLO26 (`ultralytics`). Một người làm.

Đọc trước khi làm việc lớn:

- [docs/ROADMAP.md](docs/ROADMAP.md): kế hoạch hiện tại. Trọng tâm là phát hiện người nhỏ trong ảnh lũ, theo góp ý của cô; việc V1–V9 và quy tắc đo ở mục 1. Còn có cấu trúc mã và cách viết mã (mục 2–3), thí nghiệm đã xong (mục 4), quyết định (mục 6).
- [docs/TONG_QUAN.md](docs/TONG_QUAN.md): toàn bộ dự án theo từng bước và lý do; mục 8 là bảng trạng thái hiện tại.
- [docs/THUAT_TOAN.md](docs/THUAT_TOAN.md): thuật toán trên UAV từng bước, kèm ví dụ tính tay.
- [docs/TECHNICAL.md](docs/TECHNICAL.md): giải thích kỹ thuật. Mỗi mục gắn nhãn `[Đã có]` hoặc `[Thiết kế]`; khi cài xong một phần thì đổi nhãn của mục đó.
- [docs/THUAT_NGU.md](docs/THUAT_NGU.md): thuật ngữ và ký hiệu chuẩn; tài liệu mới dùng đúng tên trong đó.
- [docs/DAN_Y_LUAN_VAN.md](docs/DAN_Y_LUAN_VAN.md): dàn ý sáu chương, mỗi mục dùng kết quả nào, đã có hay còn chờ.
- [docs/KE_HOACH_QUYEN.md](docs/KE_HOACH_QUYEN.md): quyển tiếng Anh (quyết định #21), cấu trúc tám chương, lịch tới bảo vệ. Bản tiếng Anh ở `docs/thesis/`; nháp tiếng Việt ở `docs/luan_van/`.
- [docs/DEMO_BAO_VE.md](docs/DEMO_BAO_VE.md): kịch bản demo bảo vệ, chuẩn bị, câu hỏi dễ gặp.
- [docs/CAI_TIEN.md](docs/CAI_TIEN.md): điểm yếu đã đo và cách cải thiện (bằng chứng, cách sửa, chi phí, kiểm chứng, trạng thái); cải thiện mới thì thêm một dòng ở đây.
- [README.md](README.md): cài đặt, dữ liệu, lệnh chạy, định dạng file kết quả.
- [docs/LABELING.md](docs/LABELING.md): gán nhãn và khoá tập test lũ. [docs/results/](docs/results/): mỗi kết quả đã đo một file.

## Lệnh

```bash
.venv/bin/pytest                      # nhanh, không cần mô hình hay dữ liệu
.venv/bin/python scripts/run_baseline.py --config configs/experiments/E0_visdrone.yaml
.venv/bin/python scripts/run_tiled.py --config configs/experiments/E4tiled_visdrone.yaml   # cấu hình có khoá tile:
.venv/bin/python eval/eval_by_size.py --help
scripts/eval_flood.sh <thư mục file xuất CVAT>   # cả chuỗi trên tập test lũ, chỉ sau khi khoá
.venv/bin/python -m sim.sweep_rq3 --config configs/experiments/rq3_<tên>.yaml --jobs 12   # quét mô phỏng câu hỏi 3
.venv/bin/python scripts/after_rq2.py --rq2 runs/rq2   # sau khi tải kết quả đo tốc độ từ Kaggle về
.venv/bin/python -m console                      # giao diện thử nghiệm, http://localhost:8501
./run.sh                                         # mọi lệnh demo bảo vệ (kiem-tra, trinh-chieu, lu-tron, phim-lu, dung)
scripts/demo_bao_ve.sh kiem-tra                  # soát mọi thứ demo bảo vệ cần (docs/DEMO_BAO_VE.md)
.venv/bin/python tools/check_thesis_numbers.py   # mọi số thập phân trong quyển tiếng Anh (docs/thesis/) phải có trong nguồn đã đo
.venv/bin/python tools/build_thesis.py --config configs/thesis.yaml   # dựng quyển thành Word (runs/thesis/), cần pandoc
```

Luôn dùng `.venv/bin/python`, chạy từ thư mục gốc của dự án. Skill: `/run-experiment` (chạy và chấm một thí nghiệm E0–E6), `/try-improvement` (thử một mục của `CAI_TIEN.md` từ đầu tới khi ghi kết quả). Rule theo thư mục ở `.claude/rules/`: `pipeline.md`, `experiments.md`, `thesis.md` (quyển tiếng Anh, mẫu trường), `demo.md` (demo bảo vệ). Mã đã khoá tại commit `6cb6b0e`: chỉ thêm gói hoặc công cụ mới, không sửa mã đã khoá.

## Quy ước

- Docstring, chú thích, thông báo lỗi và tài liệu viết bằng tiếng Việt. Số thập phân trong tài liệu dùng dấu phẩy (0,497). Riêng quyển luận văn trong `docs/thesis/` viết tiếng Anh, dấu chấm thập phân (0.497), cùng số với `docs/results/`.
- Module có mã (không tính `__init__.py` rỗng) mở đầu bằng `from __future__ import annotations` và có type hint.
- Script dòng lệnh dùng `argparse` cùng `shared.config.parse_args_with_config`: khoá YAML trùng tên tham số, tham số gõ tay được ưu tiên.
- Phụ thuộc ghim đúng phiên bản trong `pyproject.toml`, chia theo nhóm `edge`, `ground`, `dev`. Nhóm `edge` phải cài được trên Jetson; nhóm `ground` không có torch. Hỏi trước khi thêm thư viện mới.
- `tests/` không được cần mô hình, GPU hay thư mục `data/`.
- Một trạng thái đổi (thí nghiệm xong, quyết định chốt) thì cập nhật cùng lúc TONG_QUAN mục 8, ROADMAP và file trong `docs/results/`.

## Không được làm

- Không đưa `data/`, `runs/`, trọng số (`*.pt`, `*.onnx`, `*.engine`) lên git.
- Không ghi số liệu vào tài liệu nếu số đó không đọc được từ một file trong `runs/`. Không làm tròn hay ước lượng thay cho số đo.
- Không sửa nhãn hay thành phần tập test lũ sau khi đã khoá (đã khoá bằng mã băm trước khi chạy mô hình nào; `MANIFEST.sha256`).
- Không dùng mô hình gán nhãn trước cho tập test lũ, và không chọn tham số (conf, `--target-person-px`, N…) trên tập đó.
- Không coi thời gian đo trên máy cá nhân (Mac MPS, RTX 5060 trên WSL) là số liệu cho thiết bị biên; chỉ dùng để so sánh tương đối.
- Không chọn tay khung tập lũ để trình bày: ảnh cho slide và demo lấy theo ba quy tắc cố định của `tools/demo_panels.py` (`docs/DEMO_BAO_VE.md`).
- Không nói trong tài liệu hay demo rằng thiết bị biên "theo kịp" khi số giả lập không cho thấy vậy (hiện chưa cấu hình nào đạt 8 khung/giây).
