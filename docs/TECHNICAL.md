# Tài liệu kỹ thuật FloodEye

Tài liệu này giải thích **cách hệ thống hoạt động và vì sao được thiết kế như vậy**: cơ sở lý thuyết, phần mã đã có, và thiết kế chi tiết của các phần sẽ làm. Mục đích là để bạn hiểu từng quyết định đủ sâu để tự sửa mã, trả lời hội đồng và viết các chương phương pháp, thực nghiệm của luận văn.

Quy ước trạng thái ở đầu mỗi mục: **[Đã có]** là mã đã chạy và đã kiểm thử; **[Thiết kế]** là đặc tả cho phần sẽ làm, có thể chỉnh khi triển khai. Kế hoạch hiện tại xem [ROADMAP.md](ROADMAP.md); kết quả đã đo xem [results/](results/).

## Mục lục

1. [Bức tranh tổng thể](#1-bức-tranh-tổng-thể)
2. [Hình học camera: từ độ cao bay đến số pixel trên người](#2-hình-học-camera)
3. [Vì sao người nhỏ khó phát hiện: YOLO26 từ bên trong](#3-yolo26-từ-bên-trong)
4. [Cắt ô (SAHI) và chi phí tính toán](#4-cắt-ô-sahi)
5. [Đo độ chính xác: IoU, AP, recall theo nhóm kích thước](#5-đo-độ-chính-xác)
6. [Mã hiện có, từng module](#6-mã-hiện-có)
7. [Pipeline trên UAV (`edge/`)](#7-pipeline-trên-uav)
8. [Định vị: từ pixel ra toạ độ GPS (`georef`)](#8-định-vị-georef)
9. [Xác nhận qua nhiều khung (`confirm`)](#9-xác-nhận-confirm)
10. [Cảnh báo, hàng đợi và gửi bù (`alerts`)](#10-cảnh-báo-alerts)
11. [Giả lập mạng và đồng hồ mô phỏng (`sim/`)](#11-giả-lập-sim)
12. [Trạm mặt đất (`ground/`)](#12-trạm-mặt-đất)
13. [Huấn luyện (`training/`)](#13-huấn-luyện)
14. [Triển khai trên Jetson và đo tốc độ (RQ2)](#14-jetson-và-rq2)
15. [Phương pháp thí nghiệm và thống kê](#15-phương-pháp-thí-nghiệm)
16. [Tái lập, quy ước và đóng gói](#16-tái-lập-và-đóng-gói)
17. [Giới hạn kỹ thuật đã biết](#17-giới-hạn)
18. [Thuật ngữ](#18-thuật-ngữ)

---

## 1. Bức tranh tổng thể

### 1.1. Bài toán trong một câu

Từ video 4K quay thẳng xuống của UAV bay ở 30–100 m, tìm những người chỉ chiếm 5–40 pixel, xác nhận họ là thật qua nhiều khung, tính toạ độ GPS, và gửi về trạm mặt đất một gói tin nhỏ qua đường truyền chập chờn, tất cả chạy trên một máy tính nhúng công suất dưới 25 W.

### 1.2. Luồng dữ liệu

```
                    ┌──────────────────────────── UAV (edge/) ─────────────────────────────┐
 video 4K, 30 FPS   │                                                                       │
 ──────────────────►│ sampler ──► detector ──► georef ──► confirm ──► alerts (outbox SQLite)│
 telemetry          │   2 FPS      YOLO26       pixel→GPS   N khung     toạ độ trước,       │
 (GPS, độ cao,      │              ảnh lớn/                              ảnh cắt sau        │
  hướng bay)  ─────►│ telemetry ──┘ cắt ô      ▲                                    │         │
                    │                           └── telemetry                        │         │
                    └────────────────────────────────────────────────────────────────┼─────────┘
                                                                                     │ 4G/5G (giả lập: sim/netem)
                                                                                     ▼
                    ┌─────────────────────────── Trạm mặt đất (ground/) ───────────────────────┐
                    │ FastAPI ──► SQLite (alerts, crops, incidents) ──► bản đồ Leaflet          │
                    │ bỏ trùng theo alert_id, gộp nhiều drone theo khoảng cách, xếp ưu tiên    │
                    └──────────────────────────────────────────────────────────────────────────┘
```

### 1.3. Ba ràng buộc chi phối mọi thiết kế

| Ràng buộc | Hệ quả thiết kế |
|---|---|
| Người rất nhỏ (mục 2) | Không được thu ảnh về 640; phải dùng ảnh lớn hoặc cắt ô; nhánh phát hiện P2 đã thử ở E3, lợi rất ít (mục 3.4) |
| Thiết bị biên yếu (mục 14) | Chỉ xử lý khoảng 2 FPS; TensorRT FP16/INT8; cắt ô chạy theo lô |
| Mạng chập chờn (mục 10–11) | Chỉ gửi gói cảnh báo; outbox lưu và gửi bù; toạ độ trước, ảnh sau |

### 1.4. Hai gói, một hợp đồng

`edge/` (chạy trên UAV) và `ground/` (trạm mặt đất) **không import lẫn nhau**. Chúng chỉ chia sẻ `shared/schema.py`: định nghĩa Pydantic của gói cảnh báo. Lợi ích:
- `edge/` cài lên Jetson không kéo theo FastAPI; `ground/` cài trên laptop không kéo theo torch (khoảng 2 GB).
- Thay đổi giao thức chỉ ở một chỗ, có `schema_version` để hai phía biết đang nói cùng một phiên bản.

---

## 2. Hình học camera

**[Đã có]** trong `scripts/gsd_calc.py`. Phần này là cơ sở cho mục 4 của đề cương và cho kết luận "chỉ cần khoảng 2 FPS".

### 2.1. Mô hình camera lỗ kim

Camera nhìn thẳng xuống (nadir) ở độ cao `h` so với mặt nước. Một điểm trên mặt đất cách điểm ngay dưới camera một khoảng `X` (mét) chiếu lên ảnh tại vị trí cách tâm ảnh `u` pixel:

```
u = f · X / h        ⇔        X = u · h / f
```

`f` là tiêu cự **tính bằng pixel**, suy ra từ góc nhìn ngang (HFOV) và bề rộng ảnh `W` (pixel):

```
f = (W / 2) / tan(HFOV / 2)
```

Từ đó:
- **Bề rộng vùng chụp:** `W_m = 2 · h · tan(HFOV / 2)`
- **GSD** (Ground Sampling Distance, số mét mặt đất ứng với 1 pixel): `GSD = W_m / W = h / f`
- **Kích thước vật trên ảnh:** `s_px = s_m / GSD`

### 2.2. Góc chéo và góc ngang

Hãng camera thường ghi **góc chéo** (DFOV), đo theo đường chéo cảm biến. Với ảnh `W × H` pixel:

```
tan(HFOV / 2) = tan(DFOV / 2) · W / √(W² + H²)
tan(VFOV / 2) = tan(DFOV / 2) · H / √(W² + H²)
```

Matrice 4T ghi 82° và tiêu cự tương đương 24 mm. Trên khổ full-frame (36 × 24 mm, đường chéo 43,3 mm), 24 mm ứng với DFOV = 2·atan(21,6/24) ≈ 84°, HFOV = 2·atan(18/24) ≈ 74°. Vì vậy 82° gần như chắc chắn là góc chéo. Với video 16:9 (giả định không cắt khung thêm):

| Đại lượng | Giá trị |
|---|---|
| HFOV | 74,3° |
| VFOV | 46,2° |
| `f` cho video 3840 px | 1920 / tan(37,15°) ≈ 2.534 px |

Thực tế khi quay 4K, camera có thể cắt bớt cảm biến 4:3, làm góc ngang còn 70–74°. Thông số chính xác cần lấy từ metadata video thật hoặc tài liệu hãng.

### 2.3. Bảng tham chiếu (82° góc chéo, video 3840×2160)

```bash
python scripts/gsd_calc.py     # mặc định đúng cấu hình này
```

| Độ cao | Bề ngang vùng chụp | GSD | Người (0,5 m) | Đầu (0,2 m) | Người ở imgsz 640 | Người ở imgsz 1280 |
|---|---|---|---|---|---|---|
| 30 m | 45,5 m | 1,18 cm | 42 px | 17 px | 7,0 px | 14,1 px |
| 50 m | 75,8 m | 1,97 cm | 25 px | 10 px | 4,2 px | 8,4 px |
| 80 m | 121,2 m | 3,16 cm | 16 px | 6 px | 2,6 px | 5,3 px |
| 100 m | 151,5 m | 3,95 cm | 13 px | 5 px | 2,1 px | 4,2 px |

Cột "ở imgsz N" là kích thước sau khi ảnh 3840 px bị thu nhỏ theo tỉ lệ `N / 3840` để đưa vào mô hình (mục 3.3).

**Kiểm tra trên dữ liệu thật:** box người bơi trong nhãn SeaDronesSee lớn hơn cột "Người (0,5 m)" khoảng 1,8–2,6 lần ở khung camera nhìn thẳng, ở cả Mavic lẫn M100 (`tools/person_px_check.py`, `results/person_px_check.md`): chủ yếu do cỡ box (thân, tay, bọt nước), góc nhìn riêng từng camera không tách được. Mô phỏng có `--person-m` để đặt cỡ box người thật khác giả định 0,5 m của pipeline.

### 2.4. Thời gian người nằm trong khung và số lần nhìn thấy

UAV bay với vận tốc `v` theo chiều dọc ảnh. Chiều dọc vùng chụp là `L_v = 2h · tan(VFOV/2)`. Một điểm trên mặt đất đi từ mép trên xuống mép dưới ảnh trong thời gian:

```
T_dwell = L_v / v
```

Ở tần số xử lý `F` khung/giây, điểm đó được nhìn thấy tối đa:

```
K_max = ⌊T_dwell · F⌋ = ⌊2h · tan(VFOV/2) · F / v⌋
```

| Độ cao | `L_v` | `T_dwell` @10 m/s | `K_max` @2 FPS, 10 m/s | `K_max` @2 FPS, 5 m/s |
|---|---|---|---|---|
| 30 m | 25,6 m | 2,6 s | 5 | 10 |
| 50 m | 42,6 m | 4,3 s | 8 | 17 |
| 80 m | 68,2 m | 6,8 s | 13 | 27 |
| 100 m | 85,2 m | 8,5 s | 17 | 34 |

**Hệ quả cho RQ3:** số khung xác nhận `N` phải nhỏ hơn `K_max`, và nhỏ hơn đáng kể vì mô hình không phát hiện được người ở mọi khung (recall mỗi khung < 1). Nếu recall mỗi khung là `r` và các khung độc lập, xác suất thấy người ở ít nhất `N` trong `K` khung là phân phối nhị thức:

```
P(xác nhận) = Σ_{k=N..K} C(K,k) · r^k · (1−r)^(K−k)
```

Ví dụ ở 50 m, 10 m/s (`K = 8`), `r = 0,5`: `N = 3` cho P ≈ 0,86; `N = 5` cho P ≈ 0,36. Công thức này cho phép dự đoán trước kết quả RQ3 từ recall đo ở RQ1, rồi kiểm chứng bằng mô phỏng. Đây là một điểm nên đưa vào luận văn: nó nối RQ1 với RQ3.

### 2.5. Dịch chuyển giữa hai khung

Giữa hai khung cách nhau `Δt = 1/F`, mặt đất dịch `v · Δt` mét, tức `v · Δt / GSD` pixel. Ở 50 m, 10 m/s, 2 FPS: 5 m / 0,0197 m ≈ **254 px**, trong khi người chỉ khoảng 25 px. Đây là lý do ByteTrack gãy (mục 9).

### 2.6. Tốc độ quét

Diện tích quét mỗi giờ (không chồng dải): `A = W_m · v · 3600`. Ở 50 m, 10 m/s: 75,8 × 10 × 3600 ≈ 2,7 km²/giờ. Bay cao hơn quét nhanh hơn tuyến tính theo `h`, nhưng người nhỏ đi tỉ lệ nghịch với `h`. Đường cong recall theo số pixel (E6) cộng với công thức này cho ra khuyến nghị độ cao: **độ cao lớn nhất mà recall vẫn trên ngưỡng chấp nhận**.

---

## 3. YOLO26 từ bên trong

### 3.1. Cấu trúc

YOLO26 là bộ phát hiện một giai đoạn (one-stage), gồm ba phần. Đọc trực tiếp từ `ultralytics/cfg/models/26/yolo26.yaml`:

| Phần | Vai trò | Chi tiết |
|---|---|---|
| Backbone | Trích đặc trưng, giảm dần độ phân giải | Chuỗi Conv stride 2: P1/2, P2/4, P3/8, P4/16, P5/32; khối C3k2, SPPF, C2PSA (attention) |
| Neck | Trộn đặc trưng nhiều tầng | Kiểu FPN + PAN: upsample P5 ghép với P4, P3; rồi downsample ngược lại |
| Head | Dự đoán box và lớp | `Detect` trên P3 (stride 8), P4 (16), P5 (32) |

Hai thay đổi đáng chú ý so với YOLO11, thấy trực tiếp trong file cấu hình:
- `end2end: True`: ngoài đầu dự đoán một-nhiều (cần NMS), YOLO26 có thêm đầu **một-một** cho kết quả cuối không cần NMS. Ultralytics 8.4.174 **mặc định vẫn dùng đầu một-nhiều kèm NMS chạy ngoài** khi dự đoán và khi xuất (tham số `nms=None`); đầu một-một chỉ dùng khi đặt `nms=False` (docs.ultralytics.com/guides/end2end-detection; kiểm tra trên mã đã cài: `end2end False` khi nạp `best.pt`). **Mọi kết quả của đề tài dùng mặc định này**, cả PyTorch lẫn TensorRT. **[Đã có, tuỳ chọn]** `--nms-free` (`scripts/run_baseline.py`, `run_tiled.py`, `YoloDetector(nms_free=True)`): cùng trọng số E2c, đầu một-một làm recall ở conf 0,25 giảm có ý nghĩa trên VisDrone (dưới 8 px, val −0,056), AP50 gần như giữ, không nhanh hơn trên PyTorch (`results/nms_free.md`); không dùng.
- `reg_max: 1`: bỏ DFL (Distribution Focal Loss); box được hồi quy trực tiếp. Đầu ra đơn giản hơn, dễ lượng tử hoá hơn.

Theo tài liệu của Ultralytics, YOLO26 còn có ProgLoss và STAL (gán nhãn có lưu ý vật thể nhỏ), được giới thiệu là cải thiện vật thể nhỏ. Đây là tuyên bố của nhà phát triển; thí nghiệm so với YOLO11s (E5) để kiểm chứng nó đã bị cắt vì không đủ thời gian, nên luận văn không khẳng định điều này.

Kích thước bản `s`: 10,0 triệu tham số, 22,8 GFLOPs ở ảnh 640. GFLOPs tăng theo bình phương cạnh ảnh: ở 1280 khoảng 91 GFLOPs.

### 3.2. Vì sao người nhỏ bị mất

Tầng phát hiện mịn nhất là P3, **stride 8**: mỗi ô trên bản đồ đặc trưng ứng với một vùng 8×8 pixel của ảnh đầu vào. Một người 4 pixel chỉ chiếm một nửa ô, đặc trưng của họ bị trộn với nền ngay từ mấy lớp Conv đầu. Có ba cơ chế cùng gây hại:

1. **Mất thông tin do lấy mẫu xuống.** Sau 3 lần stride 2, chi tiết nhỏ hơn 8 px gần như không còn biểu diễn riêng.
2. **Gán nhãn khi huấn luyện.** Bộ gán nhãn chọn các ô "dương" cho mỗi box; box rất nhỏ có rất ít ô ứng viên, nên tín hiệu học yếu. STAL được thiết kế để giảm vấn đề này.
3. **IoU khắc nghiệt với box nhỏ** (mục 5.2): box dự đoán đúng chỗ nhưng lệch 2 px vẫn bị tính là sai.

**[Đã có, không dùng]** Tăng sáng cả khung trước khi phát hiện (`tools/enhance_images.py`: CLAHE kênh L hoặc gamma, ghi bản sao tập ảnh để chạy lại nguyên script đã khoá; `tools/recall_by_brightness.py`: recall vận hành theo độ sáng vùng người; `docs/results/enhance.md`). Biến đổi độ sáng điểm ảnh không thêm thông tin mà mất ở lớp lấy mẫu xuống: CLAHE còn khuếch đại nhiễu và vân nước, nên recall người nhỏ giảm; gamma nhẹ gần như không đổi gì. Không đưa vào pipeline.

### 3.3. imgsz và letterbox

Khi gọi `model.predict(img, imgsz=N)`, ultralytics thu ảnh sao cho **cạnh dài bằng N**, giữ tỉ lệ, rồi đệm viền xám cho chia hết cho stride lớn nhất (letterbox; với ảnh đơn và mô hình `.pt` dùng chế độ "rect", đệm tối thiểu). Box dự đoán được quy đổi ngược về toạ độ ảnh gốc. Vì vậy:

```
kích thước người khi vào mô hình = kích thước gốc × N / max(W, H)
```

Video 3840 px với imgsz 1280 bị thu 3 lần: người 25 px còn 8,4 px, khoảng một ô P3. Với imgsz 640: 4,2 px, nửa ô. Đây là cơ chế đằng sau con số AP tăng gấp đôi từ E0 lên E1.

Thu ảnh lớn hơn (1920, 3840) giữ được người nhưng chi phí tăng theo bình phương: 3840 tốn khoảng 36 lần so với 640.

**[Đã có, tuỳ chọn]** Tăng cường lúc suy luận (`tools/run_tta.py`, `docs/results/tta.md`): dự đoán thêm ở cỡ vào 1600 (người to thêm 1,25 lần trong mạng) và trên ảnh lật ngang, gộp bằng NMS. Theo công thức trên, phóng to là phần giúp người nhỏ; TTA có sẵn của Ultralytics lại thu nhỏ (0,83, 0,67) nên làm hại người nhỏ. Bốn lần dự đoán mỗi ảnh nên chỉ hợp ở trạm mặt đất, không bật trên UAV.

### 3.4. Đầu dò P2

`yolo26-p2.yaml` có sẵn trong ultralytics: thêm tầng phát hiện ở **stride 4**. Người 8 px giờ chiếm 2×2 ô thay vì một ô. Cái giá:
- Bản đồ đặc trưng P2 có số ô gấp 4 lần P3, nên phần neck và head tốn thêm tính toán và bộ nhớ đáng kể.
- Phải huấn luyện lại; không dùng được trọng số COCO cho phần đầu mới (backbone vẫn tận dụng được).

E3 đo xem mức tăng recall có đáng với chi phí đó không, và RQ2 đo chi phí đó trên thiết bị biên.

**[Đã có] Kết quả E3** (`results/E3.md`): AP50 nhóm dưới 8 px chỉ tăng +0,012 (VisDrone val) và +0,013 (test-dev), mất ở IoU 0,3, nên P2 làm box nhỏ khít hơn chứ không tìm thêm người; người trên 32 px giảm, recall ở conf 0,25 giảm. Không đáng chi phí; mô hình chính giữ E2c.

### 3.5. Ngưỡng tin cậy

Mỗi box có điểm `conf` từ 0 đến 1. Kết quả VisDrone cho thấy một điều quan trọng: ở conf 0,25, mô hình COCO chỉ bắt 30% người 8–16 px, nhưng nếu giữ mọi box thì bắt được tới 75%. Mô hình **có thấy** người nhỏ, nhưng không tự tin. Hai hệ quả:
- Fine-tune (E2) chủ yếu là dạy mô hình tự tin hơn với người nhỏ nhìn từ trên cao.
- Trong cứu hộ, ngưỡng nên chọn theo **recall mục tiêu**, rồi để bước xác nhận nhiều khung (mục 9) lọc báo nhầm, thay vì dùng 0,25 mặc định.

---

## 4. Cắt ô (SAHI)

**[Đã có]** qua thư viện SAHI trong `scripts/run_sahi.py` (mốc đối chiếu) và bộ cắt ô riêng trong `edge/detector.py` (mục 4.5).

### 4.1. Nguyên lý

Thay vì thu nhỏ cả ảnh 3840 px về 640, cắt ảnh thành các ô 640×640 **giữ nguyên độ phân giải**, chạy mô hình trên từng ô, rồi ghép kết quả. Người 25 px vẫn là 25 px khi vào mô hình.

### 4.2. Số ô

Với ô cạnh `s`, độ chồng `o`, bước nhảy `step = s · (1 − o)`. Số ô theo một chiều dài `L`:

```
n = ⌈(L − s) / step⌉ + 1
```

Ảnh 3840×2160, `s = 640`, `o = 0,2` (bước 512): `n_x = ⌈3200/512⌉ + 1 = 8`, `n_y = ⌈1520/512⌉ + 1 = 4`, tổng **32 ô** (đã kiểm tra bằng `sahi.slicing.get_slice_bboxes`). Ảnh VisDrone 1360×765 chỉ cần 6 ô.

SAHI mặc định (`perform_standard_pred=True`) chạy thêm **một lượt toàn ảnh** ở imgsz của mô hình, để bắt người lớn bị cắt đôi giữa các ô. Tổng: 33 lần suy luận cho mỗi khung 4K.

### 4.3. Ghép kết quả

Box từ các ô được dời về toạ độ ảnh gốc, rồi gộp các box trùng. Tham số mặc định của SAHI 0.12.8:

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| `postprocess_type` | `GREEDYNMM` | Gộp tham lam: box điểm cao "nuốt" box trùng, hợp nhất toạ độ thay vì chỉ xoá |
| `postprocess_match_metric` | `IOS` | Intersection over Smaller: giao chia diện tích box nhỏ hơn. Bắt được trường hợp một box bị cắt nằm gọn trong box đầy đủ |
| `postprocess_match_threshold` | 0,5 | |

Vì sao IOS chứ không phải IoU: người nằm ở mép ô bị cắt thành box nửa người. Box nửa người và box đầy đủ (từ ô bên cạnh) có IoU chỉ khoảng 0,5, nhưng IOS gần 1.

### 4.4. Vì sao SAHI không thắng trên VisDrone

Kết quả E4: AP50 0,460, thấp hơn E1 (imgsz 1280) là 0,497, lại chậm gấp 4 lần. 75% ảnh VisDrone val rộng 1360 px, nên imgsz 1280 đã gần như giữ nguyên độ phân giải gốc: cắt ô không thêm chi tiết, chỉ thêm box bị cắt ở mép ô làm giảm precision (0,78 so với 0,83). Với video 4K tình hình đảo ngược: imgsz 1280 thu nhỏ 3 lần, còn cắt ô giữ nguyên. **E4 phải được đánh giá lại trên dữ liệu độ phân giải cao.**

### 4.5. Bộ cắt ô riêng trong `edge/detector.py` [Đã có]

Đã cài đủ 6 bước (gộp bằng NMS tham lam theo IOS, ngưỡng 0,5, viết bằng numpy; lượt toàn ảnh bật bằng `full_pass`). Đã đối chiếu với SAHI trên VisDrone val bằng bootstrap cặp (mục 15.3): AP50 thấp hơn 0,008 (khoảng tin cậy −0,011 đến −0,003), chủ yếu ở người trên 32 px; ở người dưới 8 px thì cao hơn; ở IoU 0,3 cao hơn 0,016. Box tìm đúng chỗ nhưng kém khít hơn. Xem [results/visdrone_tiled_vs_sahi.md](results/visdrone_tiled_vs_sahi.md). Hợp nhất toạ độ kiểu NMM đã thử và bỏ (AP50 tụt dưới 0,05).

SAHI gọi mô hình từng ô một và gắn với cách nạp mô hình của nó. Bộ cắt ô riêng:

1. Tính danh sách ô như mục 4.2; ô cuối mỗi hàng, cột được kéo sát mép ảnh để không có ô thừa ra ngoài.
2. Cắt bằng slicing numpy (không sao chép dữ liệu ảnh), đưa **cả lô ô** vào một lần gọi `model.predict(list_of_tiles, imgsz=s)`. Trên GPU và TensorRT, chạy theo lô tận dụng song song tốt hơn nhiều so với 32 lần gọi riêng.
3. Cộng offset của từng ô vào box.
4. Gộp: NMS không phân lớp theo IoU (hoặc gộp kiểu IOS như SAHI). Có thể dùng `torchvision.ops.nms` trên edge; trên Jetson không có torchvision thì dùng `cv2.dnn.NMSBoxes`.
5. Tuỳ chọn: lượt toàn ảnh ở độ phân giải thấp cho người lớn.
6. Trả về `list[Detection]` cùng thời gian từng phần (cắt, suy luận, gộp) cho RQ2.

Trong từng ô, ultralytics chạy NMS của nó (mặc định, xem mục 3.1); giữa các ô vẫn cần gộp riêng theo IOS vì cùng một người xuất hiện ở vùng chồng của hai ô.

**Thu nhỏ theo độ cao [Đã có, sơ bộ]:** `--target-person-px` thu nhỏ khung trước khi cắt ô để người dự kiến (0,5 m × f_px / độ cao, mục 2.3) còn khoảng số px này; không phóng to. Lý do: mô hình fine-tune (E2c) mạnh ở người 10–30 px, yếu với người to vì dữ liệu huấn luyện hầu như không có (`results/e6_sds_pilot.md`). Trên SDS 4K, cắt ô ở độ phân giải gốc cho AP50 0,235; thu nhỏ theo độ cao cho 0,531, ngang mô hình gốc trên nước (`results/scale_by_altitude.md`). Cũng giảm số ô phải chạy.

Tối ưu tiềm năng (nếu RQ2 cần): chỉ chạy ô có nước hoặc có khả năng có người (lọc bằng mô hình phân vùng nước rẻ, hoặc bằng lượt toàn ảnh độ phân giải thấp với ngưỡng rất thấp), ô không thay đổi so với khung trước thì bỏ qua.

---


**[Đã có, tuỳ chọn] Dùng lại ô không đổi khi drone đứng yên** (`edge/tile_cache.py`, `--skip-static-tiles`): khi telemetry cho thấy drone gần như đứng yên, ô gần như không đổi so với lần chạy gần nhất (ảnh xám 32 × 32) dùng lại box cũ, tối đa 4 lần liên tiếp; `timings.jsonl` ghi thêm `n_tiles_run`, và giả lập thiết bị dùng số này. Trên bốn đoạn SDS đứng yên: số ô còn 0,518–0,852 nhưng recall giảm tới 0,238, vì người bơi cử động mà ảnh thu nhỏ không thấy (`results/tile_skip.md`); không dùng.
## 5. Đo độ chính xác

**[Đã có]** trong `eval/metrics.py` và `eval/eval_by_size.py`; đã đối chiếu với `yolo val` của ultralytics (lệch dưới 1%).

### 5.1. IoU

```
IoU(A, B) = diện tích(A ∩ B) / diện tích(A ∪ B)
```

Một dự đoán được coi là đúng (TP) nếu IoU với một nhãn chưa được ghép đạt ngưỡng (thường 0,5).

### 5.2. IoU khắc nghiệt với box nhỏ

Dự đoán lệch 2 px theo cả hai chiều so với nhãn:

| Kích thước box | Giao | Hợp | IoU |
|---|---|---|---|
| 8×8 | 6×6 = 36 | 128 − 36 = 92 | **0,39** (bị tính là sai) |
| 16×16 | 14×14 = 196 | 512 − 196 = 316 | 0,62 |
| 32×32 | 30×30 = 900 | 2048 − 900 = 1148 | 0,78 |

Cùng một sai lệch 2 px, người 8 px bị tính là bỏ sót, người 32 px thì không. Mà chính người gán nhãn cũng khó đặt box chính xác tới 1–2 px cho người 8 px. Vì vậy đề cương báo cáo thêm IoU 0,3 cho nhóm dưới 8 px. Kết quả VisDrone xác nhận: hạ IoU xuống 0,3 làm AP nhóm dưới 8 px tăng gấp đôi (0,167 → 0,339 với E1). Hướng nghiên cứu liên quan: NWD (Normalized Wasserstein Distance) thay IoU bằng khoảng cách giữa hai phân phối Gauss.

### 5.3. Ghép dự đoán với nhãn

`match_image` trong `eval/metrics.py`, cho một ảnh:
1. Sắp dự đoán theo conf giảm dần.
2. Với mỗi dự đoán, tìm các nhãn chưa bị lấy có IoU ≥ ngưỡng; chọn nhãn tốt nhất; đánh dấu đã lấy.
3. Không khớp nhãn nào thì là FP.

Đây là cách ghép tham lam chuẩn của COCO và Pascal VOC.

### 5.4. Đường precision-recall và AP

Gộp mọi dự đoán của mọi ảnh, sắp theo conf giảm dần. Hạ dần ngưỡng conf, tại mỗi bước:

```
precision = TP / (TP + FP)        recall = TP / số nhãn
```

**AP** là diện tích dưới đường precision-recall, tính theo kiểu COCO:
1. Lấy "bao lồi" precision: tại mỗi mức recall, precision bằng giá trị lớn nhất ở mọi mức recall lớn hơn hoặc bằng (làm đường cong đơn điệu giảm).
2. Lấy mẫu tại 101 mức recall 0; 0,01; …; 1; mức nào chưa đạt được thì precision bằng 0.
3. AP là trung bình 101 giá trị.

AP50 là AP ở IoU 0,5; AP50:95 là trung bình AP ở 10 ngưỡng IoU từ 0,5 đến 0,95 (đánh giá cả độ chính xác định vị).

Vì sao tính AP với conf 0,001: AP cần cả đường cong, tức cần cả những dự đoán điểm thấp. Cắt ở 0,25 sẽ chặt đuôi đường cong và làm AP thấp giả tạo. Ngược lại, **recall vận hành** báo ở conf 0,25 (ngưỡng triển khai thật). `recall_max` là recall khi giữ mọi dự đoán: trần mà việc hạ ngưỡng có thể đạt.

### 5.5. Theo nhóm kích thước

Nhóm theo **cạnh ngắn của nhãn** trên ảnh gốc: <8, 8–16, 16–32, >32 px. Dùng cạnh ngắn thay vì diện tích vì nhìn từ trên xuống, người có dạng elip dẹt; cạnh ngắn phản ánh "độ mảnh" quyết định khả năng phát hiện.

Cách tính theo nhóm theo quy ước của COCO (hàm `match_image` với `size_range`):
- Nhãn trong nhóm là đối tượng cần tìm; nhãn ngoài nhóm được **bỏ qua**.
- Dự đoán khớp nhãn bị bỏ qua: không tính.
- Dự đoán không khớp gì: chỉ tính là FP nếu **chính nó** nằm trong nhóm.

Nếu không làm vậy, một dự đoán đúng cho người 40 px sẽ bị tính là FP khi đánh giá nhóm dưới 8 px.

**Lỗi biên đã sửa.** Nhãn YOLO lưu toạ độ chuẩn hoá 6 chữ số. Box VisDrone rộng đúng 8 px (rất phổ biến, vì VisDrone ghi kích thước bằng số nguyên) khi đọc lại thành 7,99999 px và rơi sang nhóm "<8". Lỗi này làm nhóm dưới 8 px bị đếm thừa khoảng 30%. Sửa bằng cách làm tròn cạnh ngắn tới 0,01 px trước khi chia nhóm (`_short_side`), có kiểm thử riêng.

### 5.6. Vùng bỏ qua

VisDrone đánh dấu một số vùng là "ignored" (đám đông quá dày, vùng mờ không gán nhãn được). Dự đoán rơi vào đó có thể là người thật nhưng không có nhãn. Nếu tính là FP, precision bị đánh giá thấp oan. `match_image` nhận thêm `ignore_regions`: dự đoán không khớp nhãn nào mà có ít nhất 50% diện tích nằm trong một vùng bỏ qua (IoA, Intersection over Area của dự đoán) thì không tính. Ultralytics bỏ hẳn các vùng này khi chuyển nhãn, nên AP của nó thấp hơn một chút (0,490 so với 0,497).

### 5.7. Recall theo loại nhiễu [Đã có, chờ tập lũ có nhãn]

`tools/convert_cvat.py` ghi `boxes_<split>.csv` (thuộc tính từng người) và `tags_<split>.csv` (thẻ từng ảnh); `eval/recall_by_tag.py` tính recall ở conf 0,25 trên từng tập con (mỗi thẻ ảnh, mỗi thuộc tính người, cùng tập con "không thẻ" và "không thuộc tính" để so) và báo nhầm mỗi ảnh trên từng tập con ảnh, kèm khoảng tin cậy bootstrap theo ảnh hoặc theo video.

Tập test lũ được gắn thẻ nhiễu (lóa nước, rác trôi, ngập một phần, che khuất, thời tiết, nhòe). Hai mức gắn thẻ:
- **Theo ảnh** (lóa, thời tiết, nhòe): tính recall trên tập con các ảnh có thẻ.
- **Theo box** (ngập một phần, che khuất): thêm một cột thẻ cho từng nhãn, tính recall trên tập con các nhãn có thẻ.

Báo động giả do rác trôi đo bằng số FP trên ảnh có thẻ "vật nổi". Mỗi tập con nhỏ nên phải báo khoảng tin cậy (mục 15.3).

---

## 6. Mã hiện có

### 6.1. Bản đồ module [Đã có]

Xếp theo đường đi của dữ liệu. Mũi tên là "đưa kết quả cho".

**Trên UAV (`edge/`), một khung đi qua:**

```
sampler ──(frame_id, t, ảnh)──► detector ──Detection──► georef ──Detection có lat/lon──► confirm ──Confirmation──► alerts ──HTTP──► ground
    ▲                                                     ▲                                                           │
    └── video/thư mục khung          telemetry.at(t) ─────┘                                              outbox SQLite, gửi lại khi mất mạng
```

| File | Vai trò | Kỹ thuật chính (mục) |
|---|---|---|
| `edge/sampler.py` | Đọc video/thư mục ảnh; `iter_timed_frames` lấy mẫu ở F FPS, `t` tính từ chỉ số khung | Đồng hồ mô phỏng (11.2) |
| `edge/telemetry.py` | `SampledTelemetry` từ CSV hoặc `.SRT` DJI, nội suy theo `t`; `python -m edge.telemetry file.SRT` để kiểm tra file | Nội suy góc theo đường ngắn nhất (7.3) |
| `edge/detector.py` | `YoloDetector` toàn ảnh hoặc cắt ô theo lô, gộp NMS theo IOS, thu nhỏ khung theo hệ số `scale` (`person_scale`); `ReplayDetector` đọc lại `detections.jsonl`; `ByteTracker` bọc tracker của ultralytics. Nơi duy nhất import ultralytics | Cắt ô, thu nhỏ theo độ cao (4.5), ByteTrack (9.2) |
| `edge/georef.py` | `pixel_to_gps`, `gps_to_pixel` (hàm ngược), `Camera.from_fov`, `frame_motion` (chuyển động mặt đất giữa hai khung), `expected_person_px` (cỡ người dự kiến theo độ cao) | Chiếu nadir (8), bù chuyển động (9.3) |
| `edge/confirm.py` | `GeoConfirmer` (gom theo vị trí mặt đất), `TrackConfirmer` (theo track ByteTrack, có hoặc không bù chuyển động camera), `AlertMemory` (`--suppress-s`, mặc định tắt) | Xác nhận N khung (9), bộ nhớ vị trí (9.7) |
| `edge/alerts.py` | `Outbox` SQLite, `HttpTransport`, `FakeTransport`, cắt ảnh JPEG | Outbox, gửi lại lùi theo hàm mũ (10) |
| `edge/main.py` | Nối các khối, ghi log JSONL; không chứa logic | (7.5) |
| `edge/device.py` | Chọn thiết bị: CUDA → MPS → CPU | |
| `edge/device_sim.py` | `DeviceProfile` (hồ sơ `configs/devices/*.yaml`), `BusyDevice` (bận tới t + độ trễ, bỏ khung tới trong lúc bận), `inference_counts` (số ô của một khung) | Giả lập thời gian thiết bị biên (14.6) |
| `edge/pacing.py` | `RealtimePacer`: ngủ cho đồng hồ thật bắt kịp thời gian mô phỏng (`--realtime`, chỉ cho demo) | (14.6) |

**Trạm mặt đất (`ground/`):** `app.py` (FastAPI: nhận cảnh báo, bỏ trùng theo `alert_id`, lưu SQLite, gắn cảnh báo vào sự cố, người vận hành gắn thẻ và đóng sự cố), `incidents.py` (luật gộp cảnh báo thành sự cố, hàm thuần, 12.3), `priority.py` (điểm ưu tiên kèm lý do, hàm thuần, 12.4), `map.html` (bản đồ Leaflet, sự cố tô màu theo ưu tiên). Chỉ import `shared/`.

**Giả lập (`sim/`):** `flight.py` (`StraightFlight`, telemetry giả lập), `scenario.py` (người, nhãn theo thời gian, nhiễu GPS, detector giả với recall cố định hoặc theo cỡ người `RecallCurve`), `make_rq3.py` (sinh trọn một kịch bản RQ3), `sweep_rq3.py` (quét lưới tham số × seed, tổng hợp), `netem.py` (`NetemTransport`, mạng mất gói và mất sóng, có seed).

**Dùng chung (`shared/`):** `schema.py` (`Telemetry`, `Detection`, `Confirmation`, `Alert`, `AlertCrop`), `config.py` (`--config file.yaml`), `provenance.py` (`run_config.json` có commit git và máy chạy).

**Đánh giá (`eval/`), chạy sau, đọc kết quả đã lưu:**

| File | Vai trò |
|---|---|
| `eval/eval_by_size.py` | AP, recall, precision theo nhóm kích thước, khoảng tin cậy bootstrap (theo ảnh hoặc theo video), biểu đồ PR |
| `eval/compare_runs.py` | So sánh hai lần chạy bằng bootstrap cặp (15.3) |
| `eval/metrics.py` | IoU, IoA, ghép, AP, điểm vận hành, `bootstrap_ci`, `paired_bootstrap` (5, 15.3) |
| `eval/splits.py` | Nhóm theo video, chia tập, dHash tìm ảnh gần trùng (15.6) |
| `eval/track_confirm_eval.py` | Chấm khối xác nhận trên video thật có nhãn theo track: người được cảnh báo, cảnh báo nhầm, lặp, thời gian (9.6) |
| `eval/incident_merge_eval.py` | Phát lại xác nhận qua luật gộp sự cố của trạm mặt đất với nhiều bán kính: sự cố lẫn nhiều người, người bị tách (12.3) |
| `eval/recall_by_tag.py` | Recall và báo nhầm theo thẻ ảnh và thuộc tính người của tập lũ (5.7) |
| `eval/recall_by_pixels.py` | E6: gộp người của mọi mức thu nhỏ, recall theo cạnh ngắn sau thu nhỏ (13.6) |
| `eval/rq2_tradeoff.py` | RQ2: ghép độ chính xác và thời gian các biến thể thành bảng và hình recall theo FPS (14.5) |
| `eval/rq2_report.py` | RQ2: bảng tốc độ (số lần nhanh hơn PyTorch) và hiệu độ chính xác theo cặp, dạng CSV và Markdown (14.5) |
| `eval/frame_recall_mot.py` | Recall, precision từng khung của lần chạy pipeline trên SDS-MOT so với nhãn, số ô thật sự chạy, hiệu số bootstrap theo khối thời gian (`results/tile_skip.md`) |
| `eval/conf_by_size.py` | Ngưỡng tin cậy theo cỡ box: chọn trên một tập, kiểm chứng bằng bootstrap cặp trên tập khác (kết quả âm, `conf_by_size.md`) |
| `eval/frames.py` | Chọn khung từ video để gán nhãn: lấy mẫu theo thời gian, bỏ khung gần trùng bằng dHash, rải đều |
| `eval/rq3_metrics.py` | Chỉ số RQ3 từ log pipeline và nhãn theo thời gian (15.4) |
| `eval/timing_summary.py` | Thời gian từng chặng, p50/p95, FPS đạt được (14) |
| `eval/flood_tables.py` | Ghép kết quả tập lũ thành bảng Markdown cho luận văn: thống kê tập (Bảng 4.4), theo cỡ, so cặp, theo loại nhiễu (`scripts/eval_flood.sh` gọi) |
| `eval/per_image_timing.py` | Trung vị, trung bình, p95 của `tile_ms` và `infer_ms` trong `per_image.csv` của nhiều lần chạy (14.6, `results/gpu_resize.md`) |
| `eval/report.py`, `eval/draw.py` | Ghi CSV, tóm tắt, histogram; vẽ box |

**Script thí nghiệm (`scripts/`):** `run_baseline.py` (toàn ảnh), `run_sahi.py` (SAHI), `run_tiled.py` (bộ cắt ô riêng, cùng định dạng đầu ra; thu nhỏ theo độ cao bằng `--altitude-csv --target-person-px`), `eval_flood.sh` (cả chuỗi chấm tập lũ từ file xuất CVAT), `run_rq2.py` (RQ2 trọn một lệnh, 14.5), `after_rq2.py` (xử lý trên máy sau khi tải kết quả RQ2 về: so cặp, hiệu chỉnh hồ sơ thiết bị, bảng kết quả; 14.5), `demo_multi.sh` (demo hai drone), `demo_bao_ve.sh` (demo bảo vệ: phát lại theo thời gian thực với thiết bị giả lập, so hai thiết bị, `kiem-tra` soát mọi thứ demo cần; `docs/DEMO_BAO_VE.md`), `ghep_video.py` (ghép hai video cạnh nhau), `gsd_calc.py` (mục 2). Tốc độ đo bằng `run_rq2.py` trên cả pipeline (`benchmark_speed.py` đo riêng mô hình, đã bỏ).

**Công cụ dữ liệu (`tools/`):** `convert_visdrone.py` (VisDrone → YOLO một lớp, kèm vùng bỏ qua), `extract_frames.py` (trích khung từ video lũ theo LABELING mục 1; logic ở `eval/frames.py`), `convert_cvat.py` (nhãn tập lũ từ CVAT → YOLO, vùng bỏ qua, CSV thuộc tính và thẻ), `convert_yolo_subset.py` (bộ YOLO nhiều lớp như C2A, AFO → một lớp person, chọn lớp theo tên), `split_by_video.py` (chia tập theo video), `check_visdrone.py` (đối chiếu nhãn VisDrone đã chuyển với nhãn gốc, 6.7), `prepare_afo.py` (dựng lại bố cục AFO từ bản Kaggle cho `convert_yolo_subset.py`), `convert_seadronessee_mot.py` (SeaDronesSee-MOT thành chuỗi khung, telemetry từ metadata drone, nhãn theo track), `make_sds_det.py` (tập phát hiện người dưới nước từ SeaDronesSee, 1 khung mỗi 15), `check_leakage.py` (rò rỉ giữa các tập), `label_size_stats.py` (kích thước người khi huấn luyện, 13.4), `rescale_dataset.py` (thu nhỏ ảnh nhiều mức cho E6, 13.6), `make_tiles.py` (cắt ô có nhãn, 13.2), `shift_telemetry.py` (dời telemetry giả lập drone thứ hai), `fit_device_profile.py` (hiệu chỉnh hồ sơ thiết bị từ `timings.jsonl` của RQ2, 14.6), `check_thesis_numbers.py` (mọi số thập phân trong quyển tiếng Anh `docs/thesis/` phải có trong nguồn đã đo, báo chữ tiếng Việt còn sót, bỏ qua số bảng và số mục; `KE_HOACH_QUYEN.md` mục 3), `qa_snapshot.py` (số test, số dòng mã, commit cho chương 5 và phụ lục D, chạy lúc khoá mã), `build_thesis.py` (dựng quyển tiếng Anh thành file Word theo mẫu của trường bằng pandoc; `configs/thesis.yaml`), `thesis_figures.py` (vẽ lại hình số liệu cho quyển bằng nhãn tiếng Anh từ CSV trong `runs/`; `--diagrams` dựng PNG từ sơ đồ SVG trong `docs/thesis/figures/src/`), `relabel_agreement.py` (độ nhất quán của người gán: so 20 khung gán lại với nhãn gốc, LABELING mục 7), `bench_resize.py` (thời gian đổi cỡ một khung 4K: cv2 theo số luồng và torch trên GPU, 14.6), `demo_panels.py` (ảnh so sánh hai mô hình trên cùng khung cho slide, chọn khung theo ba quy tắc cố định; `docs/DEMO_BAO_VE.md`), `flood_video.py` (video kiểm tra trên cả 10 video lũ: box của mô hình mọi khung, khung đã gán nhãn dừng lại và so với nhãn bằng dự đoán của lần chấm).

**Huấn luyện (`training/`):** `train.py`, notebook Kaggle mỏng (13).

**Giao diện thử nghiệm (`console/`, `python -m console`):** `errors.py` (so khớp từng ảnh ở một ngưỡng conf như `eval/metrics.match_image`, kể cả ưu tiên nhãn trong nhóm kích thước, nên recall, precision khớp `eval_by_size.csv`; dùng lại `_short_side` làm tròn 0,01 px, nếu không người rộng đúng 8 px rơi nhầm sang nhóm dưới 8 px), `runs.py` (chạy `edge/main.py --save-frames` thành tiến trình con, chỉ với nguồn liệt kê trong `configs/console.yaml`), `report.py` (báo cáo phân tích lỗi: bảng theo nhóm kích thước và ảnh cắt các ca bỏ sót to nhất mỗi nhóm, báo nhầm conf cao nhất, chọn tự động để không "chọn ảnh đẹp"; ghi `report.md` và `report.html` vào `runs/console/reports/`), `app.py` (FastAPI), `index.html` (tab Chạy thử so hai lần chạy cạnh nhau). Bật kèm trạm mặt đất. Tập lũ chỉ hiện khi có `MANIFEST.sha256`; video tập lũ không nằm trong danh sách nguồn chạy thử, để không xem dự đoán khi đang gán nhãn.

**Kiểm thử (`tests/`):** chạy không cần mô hình, GPU hay `data/`; mỗi khối thuần có test (georef đi–về, outbox khi mất mạng, AP tính tay, bootstrap…).

### 6.2. Định dạng dữ liệu trao đổi

**`boxes.csv`**: mỗi dòng một box, toạ độ pixel trên **ảnh gốc**:

```
image, method, imgsz, conf, width_px, height_px, x1, y1, x2, y2
```

`method` là `full`, `sahi` hoặc `tiled`; với SAHI và `tiled`, `imgsz` là kích thước ô. Thiết kế này cho phép nối CSV của nhiều lần chạy rồi so sánh bằng pandas.

**`per_image.csv`**: `image, method, imgsz, n_persons, infer_ms`. `eval_by_size.py` dùng file này để biết **ảnh nào đã được xử lý**: ảnh không có dự đoán vẫn phải tính vào mẫu số của recall.

**`run_config.json`** (`shared/provenance.py`): lệnh chạy, toàn bộ tham số, phiên bản Python, ultralytics, torch, sahi, opencv, numpy, tên và **mã băm SHA-256 của file trọng số**, thiết bị, hệ điều hành, kiến trúc máy (`machine`: `arm64` là Mac, `aarch64` là Jetson), **commit git** và cờ `dirty` (còn sửa chưa commit). Lần chạy cho số liệu chính thức phải có `dirty: false`, nếu không thì không biết chính xác mã nào sinh ra số. Mã băm quan trọng vì `yolo26s.pt` có thể được Ultralytics cập nhật mà giữ nguyên tên.

### 6.3. Đo thời gian

`infer_ms` đo bằng `time.perf_counter()` quanh một lần gọi `predict`: gồm tiền xử lý (letterbox, chuẩn hoá), suy luận và hậu xử lý; không gồm đọc ảnh từ đĩa. Lần gọi đầu ở mỗi imgsz bị bỏ (làm nóng): lần đầu chậm bất thường do khởi tạo kernel và cấp phát bộ nhớ. Trên MPS, ảnh có kích thước mới cũng gây chậm ở lần đầu, nên ảnh đầu tiên của mỗi độ phân giải có thể có thời gian cao bất thường.

### 6.4. Cấu hình

`shared/config.py` dùng hai lượt parse: lượt đầu chỉ đọc `--config`, nạp YAML, đặt làm giá trị mặc định cho parser; lượt hai parse đầy đủ, nên tham số gõ trên dòng lệnh luôn thắng. Khoá không có trong parser bị báo lỗi ngay. Mỗi thí nghiệm có một file trong `configs/experiments/` (ví dụ `E1_visdrone.yaml`).

### 6.5. Chuyển nhãn VisDrone

Mỗi dòng nhãn gốc: `trái, trên, rộng, cao, score, category, truncation, occlusion`. Quy tắc:
- `category` 1 (pedestrian) và 2 (people) → lớp 0 `person`. VisDrone tách người đi bộ và người đứng/ngồi; với bài toán này cả hai là người.
- `category` 0 (vùng bỏ qua) và mọi box có `score` = 0 → `ignore/`.
- Người đi xe đạp, xe máy (VisDrone gán vào lớp phương tiện) bị bỏ, khớp với định nghĩa "người" của đề tài; cần ghi rõ trong luận văn.
- Ảnh được tạo hard link thay vì sao chép, không tốn thêm dung lượng.

### 6.6. Đóng gói

`pyproject.toml` định nghĩa gói `floodeye` gồm `shared`, `edge`, `ground`, `sim`, `eval`, với ba nhóm phụ thuộc. `pip install -e ".[dev]"` cài ở chế độ editable: sửa mã có hiệu lực ngay, và script chạy được từ bất kỳ thư mục nào mà không cần chỉnh `sys.path`. Phiên bản thư viện được ghim chính xác để tái lập.

### 6.7. Kiểm tra dữ liệu VisDrone sau khi chuyển [Đã có]

Một lần fine-tune tốn nhiều giờ trong hạn mức GPU hằng tuần; phát hiện lỗi nhãn sau khi chạy thì mất cả lần đó. Vì vậy, trước E2, nhãn đã chuyển được đối chiếu lại với nhãn gốc bằng `tools/check_visdrone.py`:

```bash
python tools/check_visdrone.py      # ghi runs/data/visdrone_check.json; mã thoát 1 nếu có lỗi
```

Script kiểm tra:
1. Số ảnh gốc, số ảnh đã chuyển và số file nhãn bằng nhau; mọi ảnh mở được.
2. **Từng ảnh**: số box YOLO bằng số box `pedestrian` + `people` có `score` = 1 trong nhãn gốc.
3. Mỗi dòng nhãn có đúng 5 cột, lớp 0, box nằm trong ảnh (cho phép sai số làm tròn dưới 10⁻⁵).
4. Box trùng hệt nhau, box có cạnh dưới 2 px, số người nhiều nhất trong một ảnh.

Rò rỉ giữa train và val là việc của `tools/check_leakage.py` (mục 15.6).

Kết quả (đọc từ `runs/data/visdrone_check.json`; `convert_visdrone.py` không đổi từ commit `e25b81d` tới commit `6b7064e` mà E2 dùng):

| | train | val |
|---|---|---|
| Ảnh | 6.471 | 548 |
| `pedestrian` / `people` trong nhãn gốc | 79.337 / 27.059 | 8.844 / 5.125 |
| Box `person` sau chuyển | 106.396 | 13.969 |
| Ảnh không có người | 787 | 17 |
| Nhiều người nhất trong một ảnh | 888 | 175 |
| Box trùng hệt nhau | 2 | 0 |
| Box có cạnh dưới 2 px | 40 | 16 |
| Vùng bỏ qua (lớp 0) | 8.813 | 1.378 |
| Người theo cạnh ngắn: <8 / 8–16 / 16–32 / >32 px | 22.952 / 43.596 / 31.001 / 8.847 | 3.306 / 6.364 / 3.793 / 506 |

Kết luận: **nhãn đã chuyển khớp nhãn gốc ở từng ảnh, không có lỗi.** Các điểm nhỏ đã được giải thích:
- **Box "tràn" khỏi ảnh** tối đa 5,0·10⁻⁷ chiều ảnh (dưới 0,001 px), do làm tròn toạ độ 6 chữ số; nhãn gốc không có box nào tràn.
- **2 box trùng** có sẵn trong nhãn gốc; ultralytics tự bỏ khi nạp dữ liệu (dòng `duplicate labels removed` trong log huấn luyện).
- **787 ảnh train không có người** (chỉ có xe): giữ lại, vì chúng là ví dụ âm giúp giảm báo nhầm.
- **Vùng bỏ qua**: 1.378 là số box lớp 0 của val; con số 1.410 trong `docs/results/visdrone_baseline.md` gồm thêm các box `score` = 0 của lớp khác, cũng được đưa vào `ignore/` (mục 6.5).
- **888 người trong một ảnh train** là lý do ultralytics in cảnh báo `max_det` khi huấn luyện (mục 13.5).
- Kiểm tra bằng mắt hai ảnh train ngẫu nhiên có vẽ nhãn: box khớp người; người đi xe máy không có nhãn, đúng quy tắc ở mục 6.5.

---

## 7. Pipeline trên UAV

**[Đã có]** `schema` (`Telemetry`, `Detection`, `Confirmation`, `Alert`, `AlertCrop`), `sampler.iter_timed_frames`, `SampledTelemetry` (CSV và SRT), `YoloDetector`, `ReplayDetector` (đọc lại `detections.jsonl`) và `main.py` đủ các chặng tới gửi cảnh báo. Khác thiết kế: `Alert` mang `t` (giây theo đồng hồ chuyến bay) thay cho `time: datetime`, vì pipeline không đọc đồng hồ máy; `alert_id` và `uav_id` chỉ nhận chữ, số, `_`, `.`, `-`.

### 7.1. Kiểu dữ liệu chính (`shared/schema.py`)

```python
class Telemetry(BaseModel):
    t: float                 # giây, theo đồng hồ của chuyến bay
    lat: float; lon: float   # độ, WGS84
    alt_agl_m: float         # độ cao so với mặt đất/mặt nước, KHÔNG phải so với mực nước biển
    yaw_deg: float           # hướng của đỉnh ảnh, 0 = Bắc, theo chiều kim đồng hồ
    pitch_deg: float = -90   # -90 = nhìn thẳng xuống
    roll_deg: float = 0

class Detection(BaseModel):
    frame_id: int; t: float
    box_px: tuple[float, float, float, float]   # x1, y1, x2, y2 trên ảnh gốc
    conf: float
    lat: float | None = None; lon: float | None = None   # điền bởi georef

class Alert(BaseModel):
    schema_version: int = 1
    alert_id: str            # "<uav_id>-<số thứ tự>", duy nhất, dùng để bỏ trùng
    uav_id: str; time: datetime
    lat: float; lon: float; position_error_m: float
    altitude_m: float; cluster_id: int
    confidence: float; frames_confirmed: int
    box_px: tuple[int, int, int, int]; model: str
```

Ảnh cắt là một thông điệp riêng `AlertCrop(alert_id, jpeg_base64)` (mục 10).

### 7.2. `sampler.py`

Video DJI thường 30 FPS. Để xử lý `F` FPS, lấy một khung sau mỗi `stride = round(fps_video / F)` khung. Mỗi khung mang `frame_id` và `t = chỉ số khung / fps_video`. Thời gian này là khoá để tra telemetry, nên phải lấy từ chỉ số khung chứ không phải đồng hồ máy.

Khi chạy thật trên UAV, sampler đọc luồng camera và bỏ khung nếu pipeline chưa xử lý xong khung trước (luôn xử lý khung mới nhất, không xếp hàng). Khi phát lại video cho thí nghiệm, không bỏ khung nào để kết quả tái lập được.

### 7.3. `telemetry.py`

Một giao diện, nhiều nguồn:

| Nguồn | Mô tả | Trạng thái |
|---|---|---|
| `SampledTelemetry.from_csv` | File CSV `t, lat, lon, alt_agl_m, yaw_deg, …` | Đã có |
| `SyntheticFlight` (`sim/flight.py`) | Sinh đường bay: thẳng hoặc zig-zag (lawnmower) theo độ cao, vận tốc, khoảng cách dải; có thể cộng nhiễu | Làm trước |
| `SampledTelemetry.from_srt` | File phụ đề `.SRT` đi kèm video DJI | Đã có, theo định dạng Mavic 3/Mini/M30 và Phantom 4; chưa thử với file thật. Kiểm tra file mới bằng `python -m edge.telemetry file.SRT`. Cần xác minh `gb_yaw` là hướng tuyệt đối (so với Bắc) hay so với thân máy bay trên dòng máy dùng thật |
| `MavlinkTelemetry` | Bộ điều khiển bay PX4/ArduPilot | Hướng phát triển |

Truy vấn `at(t)` nội suy tuyến tính giữa hai mẫu gần nhất; riêng góc hướng nội suy theo đường ngắn nhất trên vòng tròn (từ 359° sang 1° là +2°, không phải −358°).

File SRT của DJI là phụ đề, mỗi khung (hoặc mỗi nhóm khung) có một khối chữ chứa vĩ độ, kinh độ, độ cao tương đối và tuyệt đối, đôi khi cả góc gimbal. **Định dạng khác nhau giữa các dòng máy**, nên bộ đọc dùng biểu thức chính quy linh hoạt và phải được kiểm thử với file thật. Lưu ý dùng độ cao tương đối (so với điểm cất cánh) làm `alt_agl_m`, và hiệu chỉnh nếu mặt nước thấp hoặc cao hơn điểm cất cánh.

### 7.4. `detector.py`

```python
class YoloDetector:
    def __init__(self, model_path: str, mode: Literal["full", "tiled"], imgsz: int,
                 tile: int = 640, overlap: float = 0.2, conf: float = 0.1, device: str | None = None): ...
    def detect(self, frame: np.ndarray, frame_id: int, t: float,
               scale: float = 1.0) -> tuple[list[Detection], dict[str, float]]: ...
```

- `model_path` nhận `.pt`, `.onnx`, `.engine`. Ultralytics tự chọn backend theo đuôi file. `.engine` có kích thước đầu vào và batch cố định lúc xuất, nên cấu hình phải khớp với lúc xuất.
- `mode="full"`: một lần `predict` ở `imgsz`.
- `mode="tiled"`: bộ cắt ô ở mục 4.5.
- `scale > 1`: thu nhỏ khung `scale` lần trước khi phát hiện, box quy lại toạ độ ảnh gốc; `main.py` tính `scale = person_scale(expected_person_px(tel, cam), target_person_px)` cho từng khung (mục 4.5).
- Trả về thêm dict thời gian từng phần cho RQ2.
- Ultralytics chỉ được import trong file này; các module khác làm việc với `Detection`.

### 7.5. `main.py` [Đã có]

Vòng lặp chính, nối các khối qua giao diện (`Detector`, `TelemetrySource`, `Transport` đều là `Protocol`, có bản giả để kiểm thử):

```python
for frame_id, t, frame in iter_timed_frames(source, fps):      # t = frame_id / fps_video
    tel = telemetry.at(t)                                       # CSV, SRT hoặc StraightFlight
    dets, timings = detector.detect(frame, frame_id, t)         # YOLO hoặc ReplayDetector
    dets = [locate(d, tel, cam) for d in dets]                  # điền lat/lon
    for c in confirmer.update(dets, t):                         # cụm vừa đủ N lần thấy
        outbox.enqueue(make_alert(c, ...), crop_jpeg(frame, c.box_px), t)
    outbox.pump(t)                                              # gửi những gì đến hạn
    ghi detections.jsonl, confirmations.jsonl, alerts.jsonl, alerts_sent.jsonl, timings.jsonl
sau khung cuối: pump thêm mỗi giây, tối đa --drain-s giây, để gửi bù phần còn lại
```

Mọi khối nhận thời gian `t` từ ngoài vào, không tự gọi đồng hồ (mục 11.2). Thời gian xử lý thật đo bằng `perf_counter` và chỉ ghi vào `timings.jsonl`.

Ba chế độ chạy thường dùng:

| Mục đích | Lệnh (thêm `--config configs/edge.yaml --source video.mp4`) | Ghi chú |
|---|---|---|
| Demo đủ hai phía | `--ground-url http://localhost:8000 --save-video` | Không có `--telemetry` thì video có dòng "TELEMETRY GIẢ LẬP" |
| Thử mạng chập chờn | `--net-loss 0.2 --net-outage 30 90 --seed 1` | `NetemTransport` bọc ngoài transport |
| Tần số theo độ cao | `--min-views 6 --fps 8 --fps-min 0.5` | Mỗi khung xử lý tính lại hạn khung kế: `views_fps` = min_views × vận tốc / chiều dài vùng chụp (mục 2.4), kẹp trong [`--fps-min`, `--fps`]; vận tốc từ telemetry một giây trước. Bay thấp xử lý dày hơn, bay cao thưa hơn; cửa sổ đếm của khối xác nhận dãn bằng thời gian một người nằm trong khung (không dãn thì bay cao lại bỏ sót nhiều hơn). Ghi `fps_target` vào `timings.jsonl`. Mô phỏng: `results/rq3_adaptive.md` |
| Quét tham số RQ3 không cần GPU | `--replay runs/.../detections.jsonl --confirm bytetrack_cmc --n-confirm 5` | Phát hiện đọc lại từ lần chạy trước; georef, confirm, alerts chạy lại |

## 8. Định vị (georef)

**[Đã có]** mục 8.1–8.2 trong `edge/georef.py`, kiểm thử trong `tests/test_georef.py`. Hàm thuần, không trạng thái, kiểm thử được bằng tay.

### 8.1. Pixel → mặt đất, camera nhìn thẳng xuống

Ký hiệu: ảnh `W × H`, tâm `(c_x, c_y) = (W/2, H/2)`, tiêu cự pixel `f` (mục 2.1), độ cao `h`, hướng `ψ` (hướng của đỉnh ảnh, đo từ Bắc theo chiều kim đồng hồ). Điểm ảnh `(u, v)` (u sang phải, v xuống dưới) lấy ở **tâm đáy box**: với người đứng, đó là chân; với người nhìn từ trên xuống, tâm box và tâm đáy gần như trùng nhau.

Bước 1, toạ độ trong hệ của UAV (mét): tiến về phía đỉnh ảnh, phải theo chiều u:

```
forward = −(v − c_y) · h / f
right   =  (u − c_x) · h / f
```

Bước 2, xoay theo hướng bay sang hệ Bắc–Đông:

```
north = forward · cos ψ − right · sin ψ
east  = forward · sin ψ + right · cos ψ
```

Kiểm tra: ψ = 0 thì north = forward, east = right; ψ = 90° (đỉnh ảnh hướng Đông) thì east = forward, north = −right (bên phải là phía Nam). Đúng.

Bước 3, cộng vào toạ độ UAV (xấp xỉ mặt phẳng cục bộ, sai số không đáng kể trong vài km):

```
lat = lat_uav + north / R ·(180/π)
lon = lon_uav + east / (R · cos(lat_uav)) ·(180/π)        R = 6.378.137 m
```

### 8.2. Hàm ngược: GPS → pixel

Làm ngược ba bước trên. Hàm ngược có hai công dụng:
- **Kiểm thử:** pixel → GPS → pixel phải ra đúng điểm cũ (sai số dưới 0,01 px).
- **Giả lập:** đặt "người thật" tại toạ độ cố định trên mặt nước; với mỗi khung của chuyến bay giả lập, hàm ngược cho biết người đó ở pixel nào (hoặc nằm ngoài khung). Đó là nhãn theo thời gian cho RQ3 (mục 15.5), và là cách bù chuyển động camera cho `bytetrack_cmc` (mục 9.3).

### 8.3. Khi camera nghiêng [Đã có, tuỳ chọn]

Đề tài giả định nhìn thẳng xuống, nhưng cần định lượng sai số khi giả định sai. Tổng quát: tia từ tâm camera qua pixel `(u, v)` có hướng `d_cam = ((u − c_x)/f, (v − c_y)/f, 1)` trong hệ camera. Xoay bằng ma trận `R = R_yaw · R_pitch · R_roll` sang hệ thế giới, rồi giao với mặt phẳng `z = 0`:

```
P = C + λ · R · d_cam,     λ = −C_z / (R · d_cam)_z
```

Với camera nadir, R chỉ còn phép xoay quanh trục đứng và công thức thu về mục 8.1.

**[Đã có, tuỳ chọn]** `edge/georef.py`: `pixel_to_gps`, `gps_to_pixel`, `footprint`, `position_error_m` dùng `tel.pitch_deg` (−90° là nhìn thẳng xuống). Camera nghiêng về phía trước góc α = 90° + pitch; với x = (u − c_x)/f, y = (v − c_y)/f, điểm mặt nước ở phía trước h·(s − y·c)/(c + y·s), bên phải h·x/(c + y·s) (c = cos α, s = sin α); hàm ngược giải trực tiếp, test đi một vòng ở pitch −90°, −75°, −60°, −45° và ví dụ tính tay (`tests/test_georef.py`). Pixel trên chân trời báo lỗi; vùng camera nhìn cắt ở 10 lần độ cao phía trước. Bỏ qua roll. **Mặc định tắt**: `edge/main.py` và `tools/make_truth_layer.py` bọc telemetry bằng `NadirTelemetry` (ép pitch −90°) trừ khi có `--use-pitch`, nên mọi kết quả khi tắt cờ này không đổi. Kiểm chứng trên track SeaDronesSee (`results/georef_pitch.md`): tốt hơn rõ khi drone di chuyển với camera nghiêng vừa phải, kém hơn khi camera gần chân trời hoặc drone đứng yên; tính chung chưa tốt hơn, nên chưa bật mặc định (hướng kiểm tra tiếp: `CAI_TIEN.md` mục 3.6).

### 8.4. Lan truyền sai số

Điểm cách nadir một khoảng `d` trên mặt đất:

| Nguồn sai số | Sai số vị trí | Ví dụ ở 50 m, mép ảnh (d ≈ 38 m) |
|---|---|---|
| GPS của UAV, σ_GPS | σ_GPS (cộng trực tiếp) | 2–5 m với GPS thường; dưới 0,1 m với RTK |
| Độ cao, δh | d · δh / h | δh = 2 m → 1,5 m |
| Hướng bay, δψ (radian) | d · δψ | δψ = 2° → 1,3 m |
| Nghiêng camera, δθ | ≈ h · tan δθ (ở tâm), lớn hơn ở mép | δθ = 1° → 0,9 m |
| Box lệch 2 px | 2 · GSD | 0,04 m (không đáng kể) |

Tổng gần đúng (các nguồn độc lập): căn bậc hai của tổng bình phương. Với GPS thường, **GPS chiếm phần lớn sai số**. Con số này quyết định bán kính gom của `confirm` (mục 9.4) và được ghi vào trường `position_error_m` của cảnh báo.

**[Đã có]** `edge.georef.position_error_m(u, v, tel, cam, ErrorModel)`: đúng bảng trên, với nghiêng camera tính đủ ở mép là `h·(1 + d²/h²)·δθ` (đạo hàm của `h·tanθ` tại `θ = atan(d/h)`). `edge/main.py` tính cho điểm tâm đáy box của mỗi cảnh báo, thay cho hằng số 5 m trước đây; độ lệch chuẩn từng nguồn đặt bằng `--gps-sigma-m` (3), `--alt-sigma-m` (2), `--yaw-sigma-deg` (2), `--tilt-sigma-deg` (1) (giá trị mặc định là giả định cho GPS thường, chưa hiệu chỉnh trên drone thật); `--position-error-m` vẫn ép một hằng số. Ở 50 m, video 4K, góc nhìn 82° chéo, với các giá trị mặc định: 3,12 m ở tâm ảnh, 4,08 m ở góc (tính bằng chính hàm này), nên GPS vẫn trội.

**Bán kính hiển thị: 1σ hay 95%.** `position_error_m` là 1σ. Sai số mặt đất có hai chiều; nếu mỗi trục là Gauss σ thì khoảng cách tới vị trí đúng theo phân bố Rayleigh, P(r ≤ kσ) = 1 − exp(−k²/2): vòng 1σ chỉ chứa khoảng 39%, vòng chứa 95% có bán kính √(−2 ln 0,05)·σ ≈ 2,448σ (`shared.schema.R95_FACTOR`). Mô phỏng khớp điều này: khi GPS σ 3 m đúng như giả định, 0,278 số người nằm trong vòng 1σ, vòng 95% chứa 1,000 (`results/rq3_geoerr.md`). Vì vậy bản đồ trạm vẽ **vùng tìm 95%** quanh mỗi sự cố. Khi GPS thật kém hơn giả định (σ 5 m), vùng 95% chỉ còn chứa 0,763–0,833: `--gps-sigma-m` phải đặt theo GPS của drone thật.

Một tinh tế: GPS thường lệch **chậm** (sai số tương quan theo thời gian), nên giữa hai khung liên tiếp, vị trí của cùng một người gần như lệch cùng chiều. Điều này có lợi cho `confirm` kiểu `geo`: bán kính gom có thể nhỏ hơn sai số tuyệt đối. Mô phỏng nên dùng nhiễu GPS dạng quá trình ngẫu nhiên tương quan (ví dụ Gauss–Markov bậc 1), không phải nhiễu trắng độc lập mỗi khung.

**[Đã có] Bán kính theo độ chính xác GPS bộ thu báo** (`--gps-sigma-from-telemetry`). Bộ thu GPS tự báo độ chính xác ngang theo thời gian (số vệ tinh, nhiễu đa đường). Telemetry có thêm trường tuỳ chọn `gps_acc_m` (quy về σ mỗi trục, m; đọc từ cột cùng tên của CSV); khi bật cờ, `position_error_m` dùng giá trị của khung đó thay `--gps-sigma-m`, nên vùng tìm 95% co giãn theo GPS lúc phát hiện. Mô phỏng (`sim/make_rq3.py --gps-sigma-profile --gps-acc-report --gps-acc-scale`): bộ thu báo đúng thì vùng 95% chứa mọi người kể cả khi GPS kém đi giữa chuyến; bộ thu báo lạc quan thì vùng hẹp quá (`results/rq3_gpsacc.md`). Gói trạng thái gửi `gps_acc_m` để thẻ drone hiện độ chính xác đang báo.

**[Đã có] Tự hiệu chỉnh lệch la bàn** (`--yaw-calib`, `edge/telemetry.YawCalibrated`). La bàn lệch cố định δψ xoay mọi điểm chiếu quanh điểm ngay dưới drone; khi drone bay qua, cùng một người bị đặt ở các chỗ khác nhau, xa nhau cỡ d·δψ (d là khoảng cách tới tâm ảnh), nên ở độ cao lớn bị tách thành nhiều cảnh báo (`results/rq3_geoerr.md`). Khi quét, mũi máy nhìn theo hướng bay, nên hướng di chuyển tính từ GPS là một phép đo độc lập của hướng thật. Mỗi 0,5 s, lấy hướng di chuyển giữa hai điểm GPS cách nhau 2 s; nếu vận tốc ≥ 3 m/s và cả hướng di chuyển lẫn yaw đổi không quá 5° so với đoạn 2 s trước (bay thẳng), ghi mẫu yaw − hướng di chuyển. Lệch ước lượng là trung vị 120 mẫu gần nhất, chỉ trừ khi đủ 10 mẫu, độ tản ≤ 10° (yaw thật khác hướng bay thì các mẫu tản rộng) và |lệch| ≤ 30°. Với GPS σ ở 20 m quãng đường, mỗi mẫu sai khoảng σ/20 rad; nhiễu GPS tương quan chậm nên trung vị qua nhiều đoạn vẫn khử được. Chỉ dùng telemetry đến thời điểm hiện tại; lệch đang trừ gửi về trạm trong gói trạng thái (`UavState.yaw_bias_deg`) và hiện ở thẻ drone. Mô phỏng: lệch 5° ở 100 m, tách nhầm từ 5,333 xuống 0,333 mỗi kịch bản (`results/rq3_yawcalib.md`). Không dùng khi drone bay ngang hoặc gió đẩy lệch hướng bay so với mũi máy.

---

## 9. Xác nhận (confirm)

**[Đã có]** cả ba chiến lược trong `edge/confirm.py`, chọn bằng `--confirm geo|bytetrack|bytetrack_cmc`. Mục tiêu: chỉ cảnh báo khi một người được thấy ở ít nhất `N` khung, để lọc báo nhầm ngẫu nhiên (sóng nước, rác), và mỗi người chỉ sinh **một** cảnh báo.

### 9.1. Giao diện chung

```python
class Confirmer(Protocol):
    def update(self, dets: list[Detection], t: float) -> list[Confirmation]: ...
```

`update` trả về những cụm **vừa đủ điều kiện** ở khung này (mỗi cụm chỉ trả về một lần).

Để so sánh công bằng trong RQ3, ba chiến lược **chỉ khác nhau ở cách ghép** một phát hiện mới vào cụm/track nào. Phần còn lại dùng chung một hàm (`_newly_confirmed`): đếm số lần thấy trong cửa sổ `T_win`, đủ `N` thì xác nhận, toạ độ cảnh báo là trung bình có trọng số conf của các lần thấy.

| Chiến lược | Ghép bằng | Lớp | Cần gì |
|---|---|---|---|
| `geo` | Khoảng cách mặt đất ≤ `r`, một-một | `GeoConfirmer` | lat/lon từ georef |
| `bytetrack` | IoU của box trên ảnh, Kalman, hai vòng | `TrackConfirmer(ByteTracker())` | Chỉ box |
| `bytetrack_cmc` | Như trên, sau khi dời track theo chuyển động camera | `TrackConfirmer(ByteTracker(), motion=…)` | Box + telemetry hai khung |

### 9.2. `bytetrack`: mốc so sánh

ByteTrack: mỗi track có bộ lọc Kalman (vận tốc không đổi) dự đoán vị trí box ở khung sau; ghép box mới với dự đoán bằng IoU và thuật toán Hungary; hai vòng ghép (box điểm cao trước, box điểm thấp sau để cứu track bị che). Dùng `ultralytics.trackers.byte_tracker.BYTETracker` như thư viện độc lập.

**Cài đặt** (`edge/detector.py`, lớp `ByteTracker`): bọc `BYTETracker` ở `detector.py` để ultralytics vẫn chỉ được import ở một file (quyết định #8); `confirm.py` dùng qua giao diện `Tracker` nên test được bằng tracker giả. Hai điểm đã chỉnh so với dùng thẳng:
- Đầu ra mặc định của `BYTETracker` bỏ **lần thấy đầu tiên** của track mới (track chưa "kích hoạt" cho tới khi được ghép ở khung sau). Giữ nguyên thì `bytetrack` cần `N + 1` khung trong khi `geo` cần `N`, so sánh sai. Bộ bọc trả mọi track được thấy ở khung hiện tại.
- Tham số giữ như `bytetrack.yaml` của ultralytics: chỉ phát hiện conf ≥ 0,25 mới **tạo** track; phát hiện 0,1–0,25 chỉ nối dài track có sẵn. `geo` thì nhận mọi phát hiện ≥ conf của detector (0,1). Đây là khác biệt do thiết kế của ByteTrack; khi chạy RQ3 cần quyết giữ nguyên (đúng bài báo gốc) hay hạ ngưỡng tạo track về bằng conf detector (cùng đầu vào với `geo`).

Vì sao gãy ở đây: giữa hai khung, box dịch khoảng 254 px (mục 2.5) trong khi box chỉ 25 px, nên IoU giữa dự đoán và box mới bằng 0. Kalman không cứu được vì chuyển động do **camera** gây ra, không phải do người; ở khung đầu tiên của track, Kalman chưa biết vận tốc.

**Đã kiểm chứng** bằng `tests/test_confirm.py::test_bytetrack_breaks_at_2fps_and_camera_motion_compensation_fixes_it` (ByteTrack thật, không cần mô hình): một người đứng yên, UAV bay 10 m/s ở 50 m, 2 FPS, camera 4K 74,3°, 6 khung. `bytetrack` không xác nhận được (mỗi khung một track mới); `bytetrack_cmc` và `geo` cùng xác nhận ở khung thứ 3. Đây là ví dụ dựng tay để minh hoạ cơ chế; số liệu RQ3 phải lấy từ chạy thật.

### 9.3. `bytetrack_cmc`: bù chuyển động camera

Trước khi ghép, dời mọi track của khung trước theo chuyển động camera. Với camera nadir, chuyển động mặt đất trên ảnh giữa hai khung là phép tịnh tiến cộng xoay (do thay đổi hướng) cộng co giãn (do thay đổi độ cao). Hai cách tính:
- **Từ telemetry [Đã có]** (`georef.frame_motion`): lấy 4 góc ảnh, `pixel → GPS` bằng telemetry khung trước, rồi `GPS → pixel` bằng telemetry khung này, khớp một phép affine 2×3. Chính xác nếu telemetry chính xác; không tốn tính toán. Ví dụ: bay 5 m về phía đỉnh ảnh ở 50 m với tiêu cự 1920 px, mặt đất dịch xuống đúng 192 px (có test).
- **Từ ảnh (nếu còn thời gian):** ước lượng phép biến đổi giữa hai khung bằng điểm đặc trưng (ORB + RANSAC) hoặc `cv2.findTransformECC`. Không cần telemetry, nhưng mặt nước ít đặc trưng và có phản chiếu nên dễ sai.

Sau khi bù, box của cùng một người ở hai khung gần trùng nhau và ByteTrack hoạt động bình thường.

Áp phép bù vào trạng thái Kalman: trạng thái của `BYTETracker` là `(x, y, a, h, vx, vy, va, vh)` với `a` là tỉ lệ khung. `multi_gmc` có sẵn trong ultralytics xoay cả cặp `(a, h)` như thể là toạ độ, sai với dạng trạng thái này (chính ultralytics ghi chú như vậy). `_warp_tracks` chỉ dời và xoay `(x, y)`, xoay `(vx, vy)`, để nguyên `(a, h)`. Co giãn do đổi độ cao giữa hai khung chỉ vài phần trăm nên bỏ qua với `h`.

Giới hạn: bù bằng telemetry kế thừa mọi sai số của telemetry (mục 8.4). Lệch hướng 2° ở mép ảnh 4K làm điểm lệch khoảng 1920 × tan 2° ≈ 67 px, lớn hơn box người 25 px, nên `bytetrack_cmc` nhạy với sai số hướng hơn `geo` (bán kính gom tính bằng mét). RQ3 đo đúng điều này qua biến nhiễu telemetry.

### 9.4. `geo`: gom theo vị trí mặt đất [Đã có]

Cài trong `edge/confirm.py` (`GeoConfirmer`). Khác thiết kế: bước 2 ghép tham lam theo khoảng cách tăng dần thay cho thuật toán Hungary, vì chưa có scipy.

Thuật toán trực tuyến:

```
Mỗi cụm: tâm (lat, lon), danh sách lần thấy (t, conf), trạng thái {đang theo dõi, đã cảnh báo}.

Với mỗi khung tại thời điểm t:
  1. Ma trận khoảng cách mặt đất giữa phát hiện mới và tâm các cụm còn sống.
  2. Ghép một-một bằng thuật toán Hungary, chỉ chấp nhận cặp có khoảng cách ≤ r.
     (Một-một để hai người đứng cạnh nhau trong cùng khung không bị nhập vào một cụm.)
  3. Phát hiện được ghép: thêm lần thấy, cập nhật tâm (trung bình có trọng số theo conf).
     Phát hiện không ghép: tạo cụm mới.
  4. Cụm có ≥ N lần thấy trong cửa sổ T_win giây và chưa cảnh báo: trả về Confirmation.
  5. Cụm không được thấy quá T_exp giây: xoá.
```

Tham số và cách chọn:

| Tham số | Ý nghĩa | Gợi ý ban đầu |
|---|---|---|
| `r` | Bán kính gom | 2–3 lần sai số định vị tương đối giữa hai khung; quét 1, 2, 3, 5, 8 m trong RQ3 |
| `N` | Số lần thấy để xác nhận | 1, 3, 5, 10 (RQ3); bị chặn bởi `K_max` ở mục 2.4 |
| `T_win` | Cửa sổ đếm | Bằng `T_dwell` ở độ cao đang bay |
| `T_exp` | Thời gian xoá cụm | Lớn hơn `T_dwell` một chút |

Rủi ro: hai người cách nhau dưới `r` (một gia đình trên mái nhà) bị gộp thành một cảnh báo. RQ3 đo cả **gộp nhầm** và **tách nhầm** theo `r`. Trong cứu hộ, gộp nhầm ít nguy hiểm hơn bỏ sót, vì đội cứu hộ tới nơi vẫn thấy cả nhóm, nhưng sẽ làm sai số đếm người; trạm mặt đất có thể hiển thị "có thể nhiều người" khi cụm có nhiều box gần nhau trong cùng khung. **[Đã có]** `group_size`: khi xác nhận, đếm số phát hiện của khung đó trong 5 m quanh cụm (`with_group_sizes`, `GROUP_RADIUS_M` bằng bán kính gộp sự cố của trạm); cảnh báo mang trường này, sự cố giữ số lớn nhất, bản đồ hiện "nhóm khoảng N người". Không cộng qua các sự cố (đếm thừa khi một nhóm nằm trong vài sự cố); `CAI_TIEN.md` mục 3.5. **[Đã có, tuỳ chọn]** `--group-count clusters` (`with_cluster_group_sizes`): lấy số lớn hơn giữa đếm theo khung và số cụm còn sống trong 5 m có ít nhất 2 lần thấy trong cửa sổ xác nhận, vì mỗi người của nhóm là một cụm riêng (ghép một-một) nên người bị bỏ sót ở đúng khung xác nhận vẫn được đếm. Mô phỏng nhóm 4 người, recall 0,7: cảnh báo đúng số người 0,303 → 0,524; nhưng trên SDS v21 kém hơn (0,792 → 0,583) vì một người bị tách thành nhiều cụm khi vị trí trôi theo GPS, nên mặc định vẫn đếm theo khung (`rq3_group.md`, chấm bằng `eval/group_count_eval.py`). `--group-count frames` (`with_window_group_sizes`, số người thấy cùng lúc ở ít nhất hai khung trong cửa sổ) tránh được đếm thừa do tách cụm (v21 thừa 1/24) nhưng cũng không hơn đếm theo khung xác nhận (0,750 so với 0,792).

### 9.5. Lựa chọn conf cho từng tầng

Vì xác nhận nhiều khung lọc được báo nhầm ngẫu nhiên, `detector` có thể dùng ngưỡng conf **thấp hơn** (ví dụ 0,1) để tăng recall mỗi khung. Đây là đánh đổi chính của RQ3: ngưỡng thấp + `N` lớn hay ngưỡng cao + `N` nhỏ. Công thức nhị thức ở mục 2.4 giúp dự đoán trước.

---

### 9.6. Kiểm chứng trên video thật (sơ bộ)

SeaDronesSee-MOT có video drone 4K với người bơi gán `track_id` qua các khung và metadata GPS, độ cao, góc gimbal, hướng từng khung, nên chạy được cả ba chiến lược trên dữ liệu thật (`tools/convert_seadronessee_mot.py`, chấm bằng `eval/track_confirm_eval.py`). Trên ba đoạn camera gần nhìn thẳng xuống, ở 2 khung/giây: geo xác nhận 12/19 người ở đoạn lớn nhất, ByteTrack 2/19. IoU giữa box nhãn thật của cùng người ở hai khung xử lý liên tiếp chỉ có trung vị 0,05–0,53 dù drone gần đứng yên (0,84–0,94 ở 30 khung/giây); ở 10 khung/giây ByteTrack hoạt động lại. Cái giá của geo trên dữ liệu thật: cảnh báo lặp khi GPS trôi và cảnh báo nhầm do vật cố định, tăng mạnh ở FPS cao, nên N và cửa sổ phải chọn theo FPS. Chi tiết: `docs/results/sds_mot_confirm.md`.

**[Đã có, không dùng]** Gộp phát hiện qua nhiều khung trước khi xác nhận (`tools/temporal_fusion.py`, `docs/results/temporal_fusion.md`): ở 10 khung/giây, gộp box của k khung quá khứ theo khoảng cách tâm, điểm bằng trung bình trên cửa sổ. Không tăng recall, vì người bị sót thường bị sót liên tục (`tools/miss_persistence.py`: chỉ 0,162 lượt sót có người đó được thấy ở khung trước). Thông tin nhiều khung vẫn dùng ở khâu xác nhận (`geo`, mục 9.4), nơi nó giúp lọc báo nhầm chứ không cứu người bị sót.

### 9.7. Bộ nhớ vị trí đã cảnh báo (`--suppress-s`) [Đã có, mặc định tắt]

`AlertMemory` trong `edge/confirm.py` nhớ vị trí GPS các cảnh báo đã gửi trong `suppress_s` giây; cụm hoặc track mới đủ N lần thấy mà nằm trong `radius_m` quanh một cảnh báo cũ thì không gửi nữa. Dùng chung cho cả ba chiến lược. Nó chữa cảnh báo lặp (mục 9.6) nhưng chặn luôn người thật thứ hai đứng trong bán kính đó; trên đoạn SDS đông người nhất geo giảm từ 12 xuống 10 người được báo. Vì bỏ sót đắt hơn cảnh báo thừa, mặc định `suppress_s = 0`. Chi tiết: `docs/results/alert_memory.md`.

## 10. Cảnh báo (alerts)

**[Đã có]** trong `edge/alerts.py` (`Outbox`, `FakeTransport`, `HttpTransport`), kiểm thử trong `tests/test_alerts.py`. Cơ chế "lưu và gửi bù, toạ độ trước, ảnh sau" của đề cương. Ảnh cắt chỉ được gửi sau khi gói toạ độ cùng `alert_id` đã được ack; lượt gửi dừng ở lần thất bại đầu tiên. Chưa có giới hạn băng thông.

### 10.1. Mẫu outbox

Mọi thông điệp được ghi vào SQLite **trước khi** gửi. Mất điện hay mất mạng giữa chừng không làm mất cảnh báo.

```sql
CREATE TABLE outbox (
  msg_id      TEXT PRIMARY KEY,     -- "<alert_id>:coords" hoặc "<alert_id>:crop"
  alert_id    TEXT NOT NULL,
  kind        TEXT NOT NULL,        -- 'coords' | 'crop'
  priority    INTEGER NOT NULL,     -- coords = 0 (cao), crop = 1
  payload     BLOB NOT NULL,        -- JSON
  status      TEXT NOT NULL,        -- 'pending' | 'acked'
  attempts    INTEGER NOT NULL DEFAULT 0,
  next_try_t  REAL NOT NULL,        -- thời điểm được thử lại (đồng hồ mô phỏng)
  created_t   REAL NOT NULL,
  acked_t     REAL
);
```

Bật chế độ WAL của SQLite để ghi nhanh và an toàn khi có sự cố.

### 10.2. Vòng gửi

```
pump(now):
  lấy các dòng status='pending' và next_try_t ≤ now, sắp theo (priority, created_t)
  với mỗi dòng:
     gửi qua Transport
     thành công (nhận ack) → status='acked', acked_t=now
     thất bại → attempts += 1; next_try_t = now + min(cap, base · 2^attempts) · (1 + jitter)
```

- **Lùi theo hàm mũ có nhiễu** (exponential backoff with jitter): tránh dội liên tục khi mất sóng, và tránh nhiều drone cùng thử lại một lúc khi sóng có lại.
- **Toạ độ trước:** `priority` bảo đảm mọi gói toạ độ đang chờ được gửi trước bất kỳ ảnh cắt nào. Khi sóng yếu, trạm vẫn có vị trí người ngay.
- **Giới hạn băng thông:** có thể đặt ngân sách byte mỗi giây; ảnh cắt chỉ gửi khi còn ngân sách.
- **Thăm dò đường truyền** **[Đã có]** (`--link-probe-s`, `Outbox(probe_s=…)`, mặc định tắt): thời gian chờ tăng dần có trần 30 s nên một gói hỏng ngay trước khi sóng có lại có thể nằm chờ thêm gần 30 s. Khi không có gói nào đến hạn và đã `probe_s` giây không gửi gì, thử gửi gói toạ độ cũ nhất; một gói bất kỳ được ack thì mọi gói đang chờ đến hạn ngay. Lần thăm dò hỏng không đẩy lùi thêm thời gian chờ. Mô phỏng (`results/rq3_network.md`): không mất cảnh báo nào, độ trễ lớn nhất khi mất một nửa gói từ 41,167 s còn 8,333 s; đã chốt (quyết định #17): bật trong `configs/edge.yaml` và cấu hình demo; dòng lệnh vẫn mặc định tắt. Các quét RQ3 khác đọc `configs/edge.yaml` nhưng không giả lập mạng, nên mọi lần gửi đều được ack và thăm dò không bao giờ chạy: kết quả không đổi.

### 10.3. Bảo đảm giao nhận

Cơ chế trên cho bảo đảm **ít nhất một lần** (at-least-once): một thông điệp có thể đến trạm hai lần (ack bị mất trên đường về nên edge gửi lại). Trạm mặt đất biến nó thành **đúng một lần về mặt hiệu ứng** bằng cách bỏ qua `msg_id` đã có (khoá chính). Đây là cách chuẩn trong hệ thống phân tán khi không có mạng tin cậy.

### 10.4. Kích thước gói

| Thành phần | Ước tính |
|---|---|
| Gói toạ độ (JSON) | 300–500 byte |
| Ảnh cắt 256×256 JPEG chất lượng 80 | khoảng 10–25 KB; base64 làm tăng 4/3 |
| Luồng video 4K nén | hàng chục Mbps |

Con số thật đo trong RQ3. Ảnh cắt có thể gửi dạng nhị phân (multipart) thay vì base64 để bớt 25%.

### 10.5. Transport

```python
class Transport(Protocol):
    def send(self, msg: OutboxMessage, now: float) -> bool: ...   # True nếu nhận được ack
```

- `HttpTransport`: `POST` tới `ground/`; HTTP 200 kèm `msg_id` là ack. Đơn giản, dễ demo.
- MQTT (QoS 1) là lựa chọn tự nhiên cho IoT, nhưng thêm một broker cần chạy; chỉ làm nếu cô yêu cầu.
- `FakeTransport` cho kiểm thử; `NetemTransport` (mục 11) bọc bên ngoài cả hai.

### 10.6. Trạng thái drone và video xem trực tiếp [Đã có]

`edge/status.py`. Ngoài cảnh báo, drone gửi **gói trạng thái** `UavState` (`shared/schema.py`, khoảng 500 byte) mỗi `--state-every-s` giây: vị trí, độ cao, hướng, tốc độ, bốn góc vùng camera đang nhìn trên mặt đất (`edge.georef.footprint`), số khung/giây đạt được, số gói đang chờ trong outbox, số cảnh báo đã tạo, thiết bị giả lập, telemetry thật hay giả lập, hết chuyến chưa. Gói trạng thái **không qua outbox**: gói cũ vô giá trị nên hỏng thì bỏ, không gửi lại. Nó đi qua cùng khoảng mất sóng (`NetemTransport` riêng, seed khác), nên khi mất sóng trạm thật sự không nghe thấy drone; seed riêng giữ nguyên chuỗi sự kiện mạng của cảnh báo, kết quả RQ3d không đổi. Mặc định tắt. Gói hỏng không gửi lại, nhưng **điểm đường bay** của nó (thời điểm, vị trí, vùng camera nhìn) được giữ trên drone và gửi bù kèm gói kế tiếp (trường `trail`, tối đa 600 điểm), nên vùng đã quét trên bản đồ không bị thủng ở đoạn mất sóng; trước khi có `trail`, chạy thử với mất sóng 20 s để lại một mảng trống dài khoảng 160 m giữa đường bay, dễ khiến người vận hành cử người tìm lại chỗ đã quét. Trạm (`POST /api/uav/state`, `GET /api/uavs`) giữ gói mới nhất của mỗi drone trong bộ nhớ, bỏ gói tới muộn, cộng dồn đường bay và các vùng camera đã nhìn (**vùng đã quét**), và tính số giây đã im lặng theo đồng hồ của trạm.

`--live-port` phát khung đã vẽ dạng MJPEG trên một cổng cục bộ để trang điều phối nhúng video. **Chỉ để trình bày**: drone thật không gửi video về (mục 10.4); trang ghi rõ điều này.

---

## 11. Giả lập (sim/)

### 11.1. `netem.py`: mạng chập chờn [Đã có một phần]

Đã có mất gói Bernoulli, khoảng mất sóng và mất theo cụm. Chưa có độ trễ, băng thông.

**[Đã có] Mất theo cụm** (`GilbertElliott`, `--net-burst BAD_S GOOD_S`, `--net-burst-loss`): khác bảng dưới ở một điểm, trạng thái đổi theo **thời gian** mô phỏng chứ không theo số lần gửi, vì lượt gửi không đều (theo khung đã xử lý, rồi mỗi giây khi gửi bù). Thời gian ở mỗi trạng thái theo phân phối mũ với trung bình BAD_S, GOOD_S; bắt đầu ở trạng thái tốt; trạng thái xấu mất mỗi lần gửi với xác suất `--net-burst-loss` (mặc định 1), cộng thêm mất rải rác `--net-loss`. Bộ sinh số của cụm tách riêng, nên không bật thì chuỗi sự kiện giống hệt trước. Video demo hiện banner "SONG YEU" trong cụm xấu. Kết quả: `docs/results/rq3_burst.md`.

`NetemTransport(inner, …)` bọc một Transport và quyết định mỗi lần gửi có thành công không, trễ bao lâu:

| Hiện tượng | Mô hình |
|---|---|
| Mất gói rải rác | Bernoulli với xác suất `p_loss` |
| Mất gói theo cụm | Mô hình Gilbert–Elliott: hai trạng thái Tốt/Xấu, xác suất chuyển trạng thái mỗi lần gửi; trạng thái Xấu có tỉ lệ mất cao. Thực tế hơn Bernoulli vì sóng yếu thường kéo dài |
| Mất sóng hoàn toàn | Danh sách khoảng thời gian `[(t_start, t_end), …]` mọi lần gửi đều thất bại |
| Độ trễ | Phân phối đều hoặc log-normal trong `[d_min, d_max]` |
| Băng thông | Thời gian gửi cộng thêm `kích thước / băng thông` |

Mọi ngẫu nhiên lấy từ một `random.Random(seed)` riêng, nên cùng seed thì cùng chuỗi sự kiện mạng.

### 11.2. Đồng hồ mô phỏng

Toàn bộ pipeline nhận thời gian từ khung hình (`t = frame_id / fps`), không gọi `time.time()`. Netem tính "lúc nào thông điệp tới nơi" theo đồng hồ này. Hệ quả:
- **Tái lập:** cùng video, cùng cấu hình, cùng seed thì cùng kết quả từng byte.
- **Nhanh hơn thời gian thực:** RQ3 quét lưới N × chiến lược × độ cao × vận tốc × kịch bản mạng. Nếu phát video theo thời gian thực sẽ mất hàng ngày; theo đồng hồ mô phỏng, chạy với `FakeDetector` đọc lại kết quả phát hiện đã lưu, chỉ mất vài phút.

Mẹo quan trọng: **tách phát hiện khỏi phần còn lại**. Chạy detector một lần cho mỗi video (tốn GPU), lưu `detections.jsonl`; mọi thí nghiệm RQ3 sau đó đọc lại file này thay vì chạy lại mô hình.

Thời gian xử lý thật (cho RQ2 và cho demo) đo riêng bằng `perf_counter`, ghi vào `timings.jsonl`. Khi demo trực tiếp, có chế độ "thời gian thực" chờ đúng nhịp khung.

### 11.3. `flight.py`, `scenario.py`: chuyến bay và kịch bản giả lập [Đã có một phần]

**[Đã có]** `sim/flight.py` (`StraightFlight`), `sim/scenario.py`, `sim/make_rq3.py`, `sim/sweep_rq3.py`: bay thẳng; người đứng yên hoặc trôi; nhiễu GPS Gauss–Markov; lệch hướng cố định (`--yaw-bias-deg`); camera nghiêng về phía trước (`--tilt-deg`, xấp xỉ bằng dời tâm vùng chụp h·tanθ, bỏ méo phối cảnh); phát hiện giả theo recall cố định hoặc theo cỡ người (`RecallCurve`, đọc `recall_by_pixels.csv` của E6, `--recall-curve --recall-model`; cỡ người tính từ độ cao như mục 2.3) và báo nhầm Poisson; kết quả quét độ cao ở `results/rq3_altitude.md`. Tuỳ chọn `--target-person-px` (recall lấy ở cỡ người sau khi pipeline thu nhỏ khung, `RecallCurve.scaled`, hệ số tính từ độ cao đo được), sai số độ cao cố định (`--alt-bias-m`), độ cao đổi giữa chuyến (`--alt-profile 't:alt,...'`, `AltitudeProfile`; `results/rq3_altprofile.md`), bay quét luống cày (`ZigzagFlight`, `--pattern zigzag --leg-m --spacing-m`; mặc định hai đường kề chồng 20% bề ngang vùng chụp, người rải đều trên vùng quét; quay đầu tức thời), và `frames_processed` trong chỉ số để so chi phí. **[Đã có] Ảnh tổng hợp cho demo** (`--render`, `sim/render.py`): thay khung đen bằng ảnh vùng ngập nhìn từ trên (nước phù sa có vân và vệt dòng chảy, mái nhà có bóng, cây, rác trôi; khoảng 40% người đứng trên mái, còn lại dưới nước có gợn sóng). Mặt đất dựng một lần thành ảnh 0,1 m/pixel bao trọn đường bay; mỗi khung lấy vùng camera nhìn theo telemetry thật bằng một phép affine cùng công thức với `pixel_to_gps`, rồi vẽ người cỡ 0,5 m đúng box của detector giả. Không đổi telemetry, phát hiện hay nhãn (mặt đất dùng seed riêng); phát hiện vẫn là detector giả theo recall, ảnh chỉ để trình bày, không dùng để đo detector. **[Thiết kế]** nhiễu độ cao thay đổi theo thời gian; mất gói theo cụm, độ trễ mạng.

**Luồng một kịch bản RQ3 hoàn toàn giả lập:**

```
sim/make_rq3.py ──► ground_truth.json   (người thật, ai ở khung nào: theo đường bay THẬT)
                ├─► telemetry.csv       (đường bay thật + nhiễu GPS: thứ UAV THẤY)
                ├─► detections.jsonl    (detector giả: recall, báo nhầm)
                └─► frames.mp4          (khung đen đúng kích thước camera, để pipeline chạy y nguyên)
edge/main.py --telemetry telemetry.csv --replay detections.jsonl --confirm ... ──► alerts.jsonl, alerts_sent.jsonl
eval/rq3_metrics.py --run ... --truth ground_truth.json ──► rq3_eval/rq3_metrics.json
```

**Quét lưới** (`sim/sweep_rq3.py`): một file YAML (`configs/experiments/rq3_*.yaml`) khai báo tham số mặc định, các trục của lưới và danh sách seed; đọc bằng Pydantic và đối chiếu tên khoá với tham số của `make_rq3` và `edge/main` trước khi chạy. Mỗi lần chạy có thư mục riêng chứa đúng file cấu hình đã dùng; kịch bản dùng chung giữa các tổ hợp pipeline nên các chiến lược so trên cùng người, cùng nhiễu; lần chạy đã có kết quả được bỏ qua. Kết quả: `results.csv` (từng lần chạy) và `summary.csv` (trung bình, độ lệch chuẩn qua các seed). Một lần chạy kịch bản 60 s mất khoảng 1 giây trên Mac, nên lưới vài trăm tổ hợp × 3 seed chạy trong vài phút với `--jobs 4`.

Ba lớp tách riêng (sự thật, cảm biến, detector) vì mỗi lớp là một nguồn sai số riêng của RQ3. Pipeline không biết mình đang chạy trên dữ liệu giả: cùng mã `edge/` sẽ chạy trên video thật.

**Nhiễu GPS Gauss–Markov** (`GaussMarkovGps`): `e(t+dt) = e(t)·exp(−dt/τ) + σ·√(1 − exp(−2dt/τ))·N(0,1)` cho mỗi trục. Độ lệch chuẩn dài hạn là σ, nhưng giữa hai khung cách `dt` chỉ thay đổi khoảng `σ·√(1 − exp(−2dt/τ))`. Với σ = 3 m, τ = 30 s, dt = 0,5 s, thay đổi giữa hai khung khoảng 0,55 m.

- Đường bay thẳng hoặc zig-zag, tham số: điểm bắt đầu, độ cao, vận tốc, hướng, khoảng cách dải, tần số mẫu telemetry.
- Nhiễu: GPS Gauss–Markov (mục 8.4), nhiễu độ cao, nhiễu hướng, nghiêng camera cố định.
- Kịch bản người: danh sách toạ độ người (đứng yên hoặc trôi chậm theo dòng nước) và kích thước. Dùng hàm ngược `gps_to_pixel` để sinh nhãn theo thời gian: ở khung nào, pixel nào, ai đang trong tầm nhìn.

Hai cách dùng:
1. **Chỉ telemetry:** gắn telemetry giả lập vào video thật không có telemetry (video lũ). Nhãn người lấy từ nhãn có sẵn.
2. **Hoàn toàn giả lập cho RQ3:** sinh chuỗi phát hiện giả theo recall và tỉ lệ báo nhầm đo được ở RQ1 (ví dụ mỗi người thật được phát hiện với xác suất `r(kích thước)`, cộng báo nhầm theo phân phối Poisson). Cho phép quét rất nhiều kịch bản và đối chiếu với công thức nhị thức. Phải ghi rõ là mô phỏng.

### 11.4. Sân thử mô phỏng trên giao diện [Đã có]

Tab "Sân thử" của `python -m console` (`console/sandbox.py`, `console/sandbox_run.py`, `console/sandbox.js`): chỉnh độ cao, tốc độ, đường bay, thời gian bay, số người, mô hình (recall theo cỡ người của E1 hoặc E2c), thu nhỏ theo độ cao, số khung xử lý mỗi giây, thiết bị giả lập, nhiễu GPS (có thể kém đi từ giữa chuyến), vùng tìm theo độ chính xác GPS bộ thu báo, lệch la bàn, tự hiệu chỉnh la bàn, mất gói, khoảng mất sóng, thăm dò đường truyền, ảnh tổng hợp, tốc độ phát; mười ba câu hỏi "nếu… thì sao" hay gặp ở buổi bảo vệ là các bộ thay đổi dựng sẵn so với mặc định. Một lần chạy là một tiến trình con: sinh kịch bản (`sim/make_rq3.py`, ảnh 1080p, 8 khung/giây, đặt trên mặt Hồ Tây), lớp đáp án, xoá trạm mặt đất (`POST /api/reset?confirm=true`) và nạp đáp án, chạy `edge/main.py` gửi về trạm (xem trực tiếp ở màn hình điều phối, có video khi vẽ ảnh và phát theo thời gian thực), chấm bằng `eval/rq3_metrics.py`. Mọi thứ ghi vào `runs/sandbox/<mã>/` kèm đúng các lệnh (`commands.txt`); bảng so sánh chỉ hiện tham số khác nhau giữa các lần và chỉ số đọc từ `rq3_metrics.json`. Mỗi lần một seed: để thấy xu hướng khi trả lời câu hỏi tại chỗ, không thay bảng nhiều seed trong `docs/results/`. Tham số giới hạn bằng Pydantic, thiết bị chỉ chọn trong `configs/devices/`; mỗi lúc chạy một lần (dùng chung cổng video và trạm).

---

## 12. Trạm mặt đất

**[Đã có]** `ground/app.py` và `ground/map.html`: API mục 12.1, bảng `alerts`, `crops`, `incidents` và `GET /api/incidents`; bản đồ hiện sự cố thay cho từng cảnh báo, màu theo ưu tiên (12.4). Tối giản: FastAPI + SQLite + một trang Leaflet.

### 12.1. API

| Phương thức | Đường dẫn | Việc |
|---|---|---|
| `POST` | `/api/alerts` | Nhận gói toạ độ; trả `{"ack": msg_id}`; trùng `msg_id` vẫn trả ack nhưng không ghi lại |
| `POST` | `/api/alerts/{alert_id}/crop` | Nhận ảnh cắt |
| `GET` | `/api/alerts?since=…` | Danh sách cảnh báo (cho bản đồ) |
| `GET` | `/api/alerts/{alert_id}/crop` | Ảnh cắt |
| `GET` | `/api/stream` | Server-Sent Events: đẩy cảnh báo mới tới trình duyệt ngay khi tới. **[Đã có]** máy chủ kiểm SQLite mỗi 0,5 s, gửi sự kiện `update` khi có cảnh báo, ảnh cắt hay sự cố đổi; bản đồ làm mới khi nhận, mất kết nối thì quay về hỏi lại mỗi 2 giây |
| `GET` | `/` | Trang bản đồ |

### 12.2. Lưu trữ

```sql
alerts(alert_id PK, uav_id, time, lat, lon, position_error_m, confidence,
       frames_confirmed, model, received_at, incident_id)
crops(alert_id PK, jpeg BLOB, received_at)
incidents(incident_id PK, lat, lon, first_seen, last_seen, n_alerts, n_uavs, priority)
```

### 12.3. Gộp nhiều drone

Hai drone có thể cảnh báo cùng một người. Khi một cảnh báo mới tới: tìm `incident` có khoảng cách ≤ `r_merge` (gắn với tổng `position_error_m` của hai cảnh báo) và thời gian gần; có thì gắn vào, không thì tạo mới. Bản đồ hiển thị incident, không hiển thị từng cảnh báo.

**Cập nhật:** cảnh báo từ một drone **chưa có** trong sự cố dùng bán kính `max(radius_m, cross_uav_error_weight × căn(e1² + e2²))` (mặc định hệ số 1): GPS của hai drone độc lập nên sai số tuyệt đối mới là thứ quyết định; cảnh báo cùng drone giữ bán kính cố định vì GPS của một drone trôi chậm, lệch cùng chiều. Demo: `scripts/demo_multi.sh` (drone thứ hai phát lại cùng đoạn video với GPS dời thêm vài mét, `tools/shift_telemetry.py`).

**[Đã có]** `ground/incidents.py`: cảnh báo mới gắn vào sự cố gần nhất (bất kể trạng thái: sự cố đã đóng vẫn nhận cảnh báo mới và vẫn đóng, xem CAI_TIEN mục 4) trong bán kính `radius_m` (mặc định 5 m) và cửa sổ `window_s` (300 s theo đồng hồ chuyến bay); vị trí sự cố là trung bình các cảnh báo. Gộp trong cùng giao dịch SQLite (`BEGIN IMMEDIATE`). Bán kính theo tổng `position_error_m` có sẵn (`error_weight`) nhưng tắt, vì sai số gửi từ biên còn là hằng số 5 m: bán kính 10 m gộp nhầm cả nhóm người bơi trên SDS. Số đo: `docs/results/alert_memory.md`. Cũng chữa cảnh báo lặp của geo khi GPS trôi (mục 9.6) mà không bỏ cảnh báo nào, khác `--suppress-s` (mục 9.7).

### 12.4. Xếp ưu tiên (luật đơn giản, giải thích được)

Điểm ưu tiên là tổng có trọng số: người dưới nước (vị trí nằm trên mặt nước theo bản đồ hoặc theo thẻ của mô hình) cao hơn người trên mái nhà; nhóm đông (nhiều box gần nhau) cao hơn; độ tin cậy cao hơn; chờ lâu chưa được xử lý cao hơn. Trọng số ghi trong cấu hình và được giải thích trong luận văn. Phân biệt "dưới nước" và "trên mái" cần thêm thông tin; phương án đơn giản nhất là người vận hành gắn thẻ khi xem ảnh cắt.

**[Đã có]** `ground/priority.py` (hàm thuần, `PriorityRule`): điểm = thẻ của người vận hành (dưới nước 3, trên mái 0,5) + độ tin cậy cao nhất (×1) + 0,5 cho mỗi drone thêm cùng thấy + 0,5 cho mỗi sự cố mở khác trong 30 m (tối đa 4) + chờ lâu (tới 2 điểm ở 10 phút, theo đồng hồ chuyến bay: lấy `t` lớn nhất đã nhận). Mỗi phần kèm một dòng lý do hiện trên bản đồ. Sự cố đã cứu hoặc báo nhầm xếp cuối, không điểm. `PATCH /api/incidents/{id}` nhận `status` (open, resolved, false_alarm) và `tag` (water, roof). Trọng số là lựa chọn thiết kế, không học từ dữ liệu: không có dữ liệu cứu hộ thật để học. Cảnh báo mới rơi vào sự cố đã đóng vẫn được gắn vào đó mà không mở lại (người đã cứu, hay phao đã đánh dấu báo nhầm, không làm phiền lại); người vận hành mở lại được.

### 12.5. Bản đồ

**[Đã có] Màn hình điều phối** (`ground/map.html`, nền tối cho máy chiếu): thanh trên có trạng thái chuyến bay (chờ drone, đang bay, mất liên lạc, hết chuyến) và bốn ô số lớn (số drone, sự cố đang mở, cảnh báo đã nhận, thời gian bay); cột trái là video trên drone (khi mở với `?video=<url MJPEG>`), thẻ mỗi drone (ô số độ cao, tốc độ, khung/giây, GPS; thiết bị, telemetry thật hay giả lập; cảnh báo tạo trên drone so với đã tới trạm, thanh xanh/cam cho phần còn kẹt trên drone) và công cụ đội cứu hộ; giữa là bản đồ với drone (mũi tên theo hướng bay), vùng camera đang nhìn, **vùng đã quét** (hợp các vùng đã nhìn, tô bằng luật nonzero nên chỗ chồng không đậm dần), đường bay, sự cố và vùng tìm 95%, chú giải nổi ở góc dưới (thu gọn được); banner đỏ khi không nhận trạng thái quá 3 giây ("mất liên lạc… cảnh báo vẫn lưu trên drone"); nút bám theo drone; phải là danh sách sự cố kèm ảnh cắt nhỏ, nhãn mức ưu tiên bằng chữ (cao, vừa, thấp kèm điểm; cùng ngưỡng 3 và 1,5 với màu đỏ, cam, vàng), giây phát hiện, bán kính vùng tìm, lý do ưu tiên tách thành từng mẩu; sự cố mới nháy sáng. Khi mọi drone hết chuyến, bản đồ thu về toàn bộ vùng đã quét. **Trình bày**: cùng bảng màu với giao diện thử nghiệm (nền xanh than, nhấn bạc hà), bố cục theo hệ thiết kế tài liệu Mintlify trong bộ sưu tập awesome-design-md, quy tắc truy cập theo ui-ux-pro-max: chữ tương phản ít nhất 4,5:1, màu trạng thái luôn kèm chữ, số đều cột, viền khi dùng bàn phím, tắt hiệu ứng khi máy đặt giảm chuyển động; phông hệ thống (Segoe UI trên Windows) để chạy không cần mạng. Mục cũ: 

Leaflet hiển thị incident theo màu ưu tiên, kèm vòng nét đứt là vùng tìm 95% (mục 8.4), bấm để xem ảnh cắt và lịch sử; bảng bên cạnh hiện FPS, băng thông, số cảnh báo đang chờ của mỗi drone. Ô bản đồ (ảnh vệ tinh và bản đồ đường của Esri; máy chủ ô của OpenStreetMap không trả lời từ mạng của dự án, CARTO đòi khoá API) đi qua `/tiles/<lớp>/<z>/<x>/<y>` của chính trạm. **[Đã có]** Ô đã xem được giữ trên đĩa (`FLOODEYE_TILE_CACHE`, mặc định `runs/ground/tiles`), nên vùng đã xem khi diễn tập vẫn hiện khi mất mạng; ô chưa xem thì hiện nền lưới, điểm sự cố vẫn đọc được. Leaflet 1.9.4 đóng gói trong `ground/static/leaflet/` (giấy phép BSD-2), trang bản đồ không tải gì từ internet. Không tải trước cả vùng: điều khoản của Esri hạn chế tải hàng loạt để dùng ngoại tuyến; triển khai thật cần nguồn ô có giấy phép dùng ngoại tuyến (ví dụ tự dựng từ OpenStreetMap).

### 12.6. Đối chiếu đáp án trên bản đồ (demo) [Đã có]

Khi có nhãn, trạm nạp một **lớp đáp án** (`POST /api/truth`; `tools/make_truth_layer.py` sinh từ `ground_truth.json` của chuyến bay mô phỏng hoặc từ nhãn SeaDronesSee chiếu xuống mặt đất bằng telemetry của drone; `scripts/demo_bao_ve.sh` tự sinh và tự nạp). Nút "Đối chiếu đáp án" trên bản đồ hiện người thật mà drone đã bay qua, ở hai mức:

- **được cảnh báo riêng** (chấm xanh đặc): như `eval/rq3_metrics.py`, mỗi sự cố gán cho người gần nhất (vị trí lúc sự cố được thấy lần đầu) nếu cách ≤ 10 m; trả lời "hệ thống có tách được từng người không";
- **nằm trong vùng tìm** (vòng xanh): người cách một sự cố không quá bán kính vùng tìm 95% của sự cố đó; trả lời "đội cứu hộ tới đúng vùng trên bản đồ có gặp người không";
- **bỏ sót** (chấm đỏ): không thuộc mức nào khi người đã rời khung quá 10 s hoặc chuyến bay đã hết; trắng rỗng là đang trong tầm, chưa xác nhận;
- sự cố không có người nào trong 10 m là **báo nhầm** (viền đỏ nét đứt, nhãn trong danh sách).

Chỉ tính người có mặt trong khung ít nhất 1 s (`--min-span-s`): người lướt qua mép khung hay track đứt vài khung thì không hệ thống nào xác nhận được (cần thấy 3 lần), như điều kiện "đủ điều kiện" của `eval/track_confirm_eval.py`. Với nhãn SeaDronesSee, vị trí người lấy qua cùng telemetry với pipeline nên có cùng sai số GPS: lớp này cho biết ai được cảnh báo, không đo sai số định vị. Đây là **minh hoạ trực tiếp** cho buổi trình bày; số chính thức tính từ log bằng `eval/` và nằm trong `docs/results/` (cách đếm khác: theo cảnh báo trong không gian ảnh, khung xử lý khác).

### 12.7. Công cụ cho đội đi cứu [Đã có]

Thẻ "Đội cứu hộ" trên màn hình điều phối (`ground/map.html`). Người vận hành đặt **vị trí thuyền** (bấm nút rồi bấm bản đồ, kéo để dời; giữ trong trình duyệt, hoặc `?boat=lat,lon` trên đường dẫn). Mỗi sự cố đang mở hiện khoảng cách, hướng (tám hướng la bàn) và thời gian ước tính từ thuyền, theo đường thẳng với tốc độ thuyền nhập tay (mặc định 3 m/s). **Gợi ý thứ tự đi cứu**: theo ba mức ưu tiên cùng ngưỡng với màu trên bản đồ (đỏ ≥ 3, cam ≥ 1,5, vàng), trong mỗi mức đi tới sự cố gần nhất kế tiếp (láng giềng gần nhất); vẽ đường đánh số, tổng quãng đường và thời gian. Đơn giản và giải thích được, không phải lời giải tối ưu, không biết đường thuỷ hay vật cản. Popup sự cố có **chép toạ độ** (gửi qua tin nhắn), **đường từ thuyền** (khoảng cách và góc phương vị) và link **Google Maps** để mở trên điện thoại (link người dùng tự bấm; trang vẫn không tải gì từ internet, test `test_map_page_works_without_internet` giữ danh sách cho phép). `GET /api/incidents.gpx`: sự cố đang mở dạng GPX 1.1 (tên `FE-<số>`, mô tả gồm ưu tiên, lý do, bán kính vùng tìm 95%), nạp vào máy định vị cầm tay hay điện thoại khi không có màn hình trạm.

---

## 13. Huấn luyện

**[Đã có]** `training/train.py`, notebook Kaggle và `tools/make_tiles.py` (13.2; hiện dùng để hiệu chỉnh INT8, chưa dùng để huấn luyện).

### 13.1. Dữ liệu huấn luyện

Mọi bộ được chuyển về YOLO một lớp (như `tools/convert_visdrone.py`). Ultralytics nhận nhiều thư mục trong một `data.yaml`:

```yaml
# E2c (configs/experiments/E2c_s0.yaml): train.py dựng data.yaml từ hai khoá train, val của file cấu hình
train: [data/processed/visdrone/images/train, data/processed/afo/images/train]
val:   [data/processed/visdrone/images/val, data/processed/afo/images/val]
names: {0: person}
```

**C2A** (tải từ Google Drive của tác giả, `data/raw/c2a/`; trên Kaggle gắn dataset `c2a-dataset`): 10.215 ảnh (train 6.129, val 2.043, test 2.043), bốn loại cảnh (lũ, cháy, nhà sập, tai nạn giao thông, mỗi loại khoảng một phần tư), một lớp người, khoảng 34 người mỗi ảnh. Người là hình ghép lên ảnh thảm hoạ thật, nên chỉ dùng để **huấn luyện**, không dùng để kết luận về cảnh lũ. Chuyển bằng `tools/convert_yolo_subset.py --class-names human --keep human` (`data/processed/c2a/stats.json`). Ảnh nhỏ (cạnh dài trung vị khoảng 430 px), xem mục 13.4 về hệ quả. GitHub của C2A không ghi giấy phép; bản Kaggle (`rgbnihal/c2a-dataset`, phiên bản 2, tải lại) ghi MIT (quyết định #12 của ROADMAP). Nền ảnh lấy từ bộ AIDER (ảnh thảm hoạ trên Internet): khi có tập test lũ phải chạy `tools/check_leakage.py` giữa tập test và C2A train.

Chia theo video hoặc địa điểm (FinlandProper là khung trích từ video: các khung liền nhau gần như giống hệt, chia ngẫu nhiên sẽ làm rò rỉ val vào train và cho kết quả đẹp giả). Công cụ: `tools/split_by_video.py` và `tools/check_leakage.py` (mục 15.6).

### 13.2. Hai cách đưa người nhỏ vào mô hình khi huấn luyện

| Cách | Làm gì | Ưu, nhược |
|---|---|---|
| Ảnh lớn | Huấn luyện toàn ảnh ở imgsz 1280 | Đơn giản; tốn bộ nhớ GPU gấp 4 lần so với 640, batch nhỏ |
| Mảnh cắt | `tools/make_tiles.py` cắt ảnh gốc thành mảnh 640 có chồng lấn, giữ nguyên độ phân giải; huấn luyện ở 640 | Người giữ nguyên kích thước, batch lớn; phải dùng cắt ô khi suy luận cho khớp |

Quy tắc khi cắt mảnh: box bị cắt còn dưới 50% diện tích thì bỏ (hoặc đưa vào vùng bỏ qua); giữ một tỉ lệ mảnh không có người để mô hình học nền (sóng, rác, mái nhà). `tools/make_tiles.py` cắt theo cùng lưới với bộ cắt ô của `edge/detector.py`, bỏ người còn dưới `--min-visible` (mặc định 0,5) diện tích trong ô, cắt box theo mép ô; `--max-per-image` lấy ngẫu nhiên có seed, ưu tiên ô có người.

### 13.3. `training/train.py` và siêu tham số [Đã có]

```bash
python training/train.py --config configs/experiments/E2_s0.yaml
# ≈ yolo detect train model=yolo26s.pt imgsz=1280 epochs=100 patience=20 batch=8 seed=0 \
#       deterministic=True cos_lr=True close_mosaic=10 flipud=0.5 scale=0.5
```

| Tham số | Giá trị | Nguồn | Ghi chú |
|---|---|---|---|
| `model` | `yolo26s.pt` | cấu hình | Trọng số COCO; ultralytics thay đầu 80 lớp bằng đầu 1 lớp và chuyển trọng số lớp `person` sang |
| `imgsz` | 1280 | cấu hình | Theo kết quả E1: 640 làm mất người nhỏ (mục 3.3, 13.4) |
| `epochs`, `patience` | 100, 20 | cấu hình | Dừng sớm sau 20 epoch không cải thiện; E2 lượt 1 ghi đè `epochs` từ notebook (mục 13.5) |
| `batch` | 8 | cấu hình | Vừa bộ nhớ một T4 ở 1280 |
| `seed` | 0 | cấu hình | Ba seed cho cấu hình cuối (mục 15.2) |
| `deterministic`, `cos_lr` | bật | cố định trong mã | Lặp lại được; tốc độ học giảm theo cosin |
| `flipud` | 0,5 | mặc định của script | Ảnh nhìn từ trên xuống không có chiều đứng, nên lật dọc là hợp lệ |
| `close_mosaic` | 10 | mặc định của script | Mosaic (ghép 4 ảnh, có lợi cho vật thể nhỏ) tắt ở 10 epoch cuối để mô hình quen với ảnh nguyên |
| `scale` | 0,5 | mặc định của script | Bằng mặc định của ultralytics; ghi ra để có trong `run_config.json` (mục 13.4) |
| `workers` | 8 | mặc định của script | Ultralytics tự giảm theo số CPU (mục 13.5) |
| `optimizer` | `auto` | mặc định của ultralytics | Ultralytics tự chọn bộ tối ưu và tốc độ học theo độ dài lần chạy; giá trị thật in ở đầu log |

Những việc script làm thêm so với gọi `yolo train` trực tiếp:
- **`data.yaml` sinh tự động** trong thư mục kết quả, với đường dẫn tuyệt đối (thư mục ảnh hoặc file `.txt` danh sách ảnh), nên cùng một file cấu hình chạy được trên Mac lẫn Kaggle. Đường dẫn không tồn tại thì báo lỗi ngay.
- **Chặn `--resume` sai.** Checkpoint của lần chạy đã xong không còn trạng thái optimizer; khi đó ultralytics không báo lỗi mà lặng lẽ huấn luyện bộ mẫu `coco8`. Script kiểm tra trước và dừng kèm thông báo.
- **Ghi `run_config.json`** cạnh trọng số, có commit git và máy chạy (`shared/provenance.py`).

Chưa làm: xoay 90°/180° (ultralytics không có sẵn phép xoay góc vuông; `degrees` là xoay ngẫu nhiên liên tục, làm box phình ra). E3 dùng `model=yolo26s-p2.yaml` với `--transfer-from yolo26s.pt` (`configs/experiments/E3_s0.yaml`). Nạp mặc định của ultralytics (`YOLO(yaml).load(pt)`) ghép theo tên lớp kèm số thứ tự; P2 chèn 6 lớp vào head nên nhánh xuống P3→P4→P5 và Detect lệch số, chỉ nạp được 62% số tham số. `train.py` ánh xạ lại (`remap_to_p2`: lớp 17–22 → 23–28, Detect 23 → 29 với đầu thứ j thành j+1) và chỉ nhận tham số cùng hình dạng: nạp 92,5% số tham số; phần còn lại là nhánh và đầu P2 mới cùng các lớp đầu Detect đổi độ rộng. YOLO26s-P2: 26,6 GFLOPs ở 640 (bản thường 22,7).

### 13.4. Thang kích thước khi huấn luyện và augmentation `scale`

**Vấn đề hay bị bỏ qua:** mô hình học tốt nhất ở những kích thước người nó đã thấy khi huấn luyện. Phân bố kích thước người **khi vào mô hình** lúc huấn luyện nên phủ phân bố lúc triển khai. Ý tưởng này là "scale match" trong bài TinyPerson (Yu và cộng sự, WACV 2020).

Ultralytics biến đổi kích thước hai lần:
1. `load_image`: đưa cạnh dài ảnh về `imgsz` (ảnh VisDrone 1360 px ở imgsz 1280 nhân 0,94).
2. `RandomPerspective`: nhân hệ số ngẫu nhiên `s` trong `[1 − scale, 1 + scale]`; mặc định `scale = 0.5`, tức `s` từ 0,5 đến 1,5.

Sau đó box có cạnh dưới 2 px bị **xoá nhãn** (`box_candidates`, `wh_thr = 2`) nhưng người vẫn còn trong ảnh, nên mô hình học rằng chỗ đó là nền. Đây là nhãn sai do augmentation sinh ra.

Đo bằng `tools/label_size_stats.py` trên nhãn VisDrone val (thay cho train, cùng bộ dữ liệu; `runs/stats/visdrone_val_*/size_stats.csv`):

| imgsz | Hệ số s | Mất nhãn (<2 px) | 2–4 px | 4–8 px | 8–16 px | 16–32 px | >32 px |
|---|---|---|---|---|---|---|---|
| 1280 | 0,5 | 3,2% | 23,7% | 44,4% | 25,0% | 3,5% | 0,2% |
| 1280 | 1,0 | 0,1% | 3,1% | 23,7% | 44,4% | 25,0% | 3,7% |
| 1280 | 1,5 | 0,0% | 0,2% | 7,1% | 39,9% | 37,6% | 15,1% |
| 640 | 0,5 | **26,9%** | 44,4% | 25,0% | 3,5% | 0,2% | 0,0% |
| 640 | 1,0 | 3,2% | 23,7% | 44,4% | 25,0% | 3,5% | 0,2% |

Cùng phép đo trên C2A val (`runs/stats/c2a_val_1280/size_stats.csv`): ảnh C2A nhỏ nên ở imgsz 1280 bị **phóng to** khoảng 3 lần (ultralytics phóng cả ảnh nhỏ lên `imgsz`). Ở s = 1: 0,5% mất nhãn, 21,1% ở 8–16 px, 27,8% ở 16–32 px, 38,3% trên 32 px. Ngược với VisDrone (đa số 4–16 px), C2A nghiêng về người lớn; gộp hai bộ phủ khoảng 13–42 px của lúc triển khai. Cái giá: ảnh phóng to bị nhoè do nội suy, khác với ảnh 4K thật.

Lúc triển khai (cắt ô ở độ phân giải gốc, video 4K, camera 82° chéo, `runs/gsd/m4t_diag82/gsd_table.csv`): người 42,2 px ở 30 m xuống 12,7 px ở 100 m; đầu người (thân đã ngập) 16,9 px xuống 5,1 px.

Kết luận:
- **Dự kiến ban đầu: E2 lượt 2 (`E2b_s0.yaml`) = VisDrone + C2A ở 1280**, hai bộ bù nhau về kích thước người (trên). Thực tế lượt 2 chuyển thành **E2c = VisDrone + AFO** vì E2 kém mô hình gốc với người dưới nước (`results/afo_E1_E2.md`); E2b chưa chạy. E6 thử sau đó cho thấy E2c yếu với người to (`results/e6_sds_pilot.md`), nên thêm C2A vẫn là một hướng đáng thử.
- **E2 ở imgsz 1280 giữ `scale = 0.5`**: khoảng s từ 0,5 tới 1,5 phủ được từ đầu người 5 px tới người 42 px; mất nhãn chỉ đáng kể ở đầu dưới của khoảng s.
- **Không huấn luyện ở imgsz 640 với `scale` mặc định**: tới 26,9% nhãn bị xoá ở s = 0,5. Nếu cần 640 (để batch lớn) thì dùng mảnh cắt (13.2), không thu cả ảnh.
- `train.py` có `--scale` để giá trị này được ghi vào `run_config.json`; muốn thử giá trị khác thì tạo file cấu hình mới, không sửa E2_s0.

### 13.5. Kaggle [Đã có]

Notebook `notebooks/kaggle_train.ipynb` là lớp vỏ mỏng: mọi logic nằm trong mã có phiên bản. Các ô:

| Ô | Việc |
|---|---|
| Tham số | `COMMIT` (mã commit đầy đủ của mã huấn luyện), `CONFIG`, `MODE` (`smoke` hoặc `train`), `EPOCHS` |
| Lấy mã | Clone kho nếu chưa có, checkout `COMMIT`, cài `.[dev]`. Chạy lại không lỗi |
| Kiểm tra | In phiên bản torch, opencv, ultralytics, số GPU; dừng nếu không có GPU |
| Dữ liệu | Tải VisDrone train và val (bỏ qua nếu đã có), chạy `tools/convert_visdrone.py` |
| Huấn luyện | Gọi `training/train.py`, in thời gian chạy |
| Dọn dẹp | Xoá `data/` để Output chỉ còn mã và `runs/train/` |

**Quy trình:**
1. **Chạy thử** (`MODE = "smoke"`, Run All trong phiên tương tác): 1 epoch trên 1/4 dữ liệu, bật mosaic, ghi vào `runs/train/smoke`. Ở chế độ này `EPOCHS` bị bỏ qua. Xong thì **Stop session**: phiên tương tác vẫn trừ hạn mức khi ngồi không.
2. **Chạy thật** (`MODE = "train"`, **Save Version → Save & Run All**): chạy nền, tiếp tục khi đóng trình duyệt. Một lần chạy nền bị cắt ở 12 giờ; hạn mức GPU hiển thị ở khung Session options (30 giờ mỗi tuần với tài khoản hiện tại).
3. Tải `runs/train/<mã>/` trong Output về cùng chỗ trên máy, hoặc lưu thành Kaggle Dataset có phiên bản.

`COMMIT` trỏ tới mã huấn luyện, không phải tới chính notebook: notebook được import từ `main`, còn mã được checkout ở commit đã ghim. Chỉ đổi `COMMIT` khi `training/train.py`, `tools/convert_visdrone.py`, phụ thuộc hoặc cấu hình thí nghiệm thay đổi.

**Hành vi của ultralytics 8.4.174 cần biết** (đọc trực tiếp từ mã nguồn của thư viện):
- **Số tiến trình đọc dữ liệu** = `min(số CPU // số GPU thấy được, workers, …)` (`ultralytics/data/build.py`). Kaggle "GPU T4 x2" có 4 CPU và 2 GPU, nên chỉ còn 2 tiến trình dù chỉ huấn luyện trên một GPU. Notebook đặt `CUDA_VISIBLE_DEVICES=0` để ultralytics chỉ thấy một GPU và dùng đủ 4 tiến trình; log phải có `Using 4 dataloader workers`.
- **Khi tràn bộ nhớ GPU** (`ultralytics/engine/trainer.py`): chỉ trong **epoch đầu**, với một GPU, ultralytics tự giảm batch một nửa (tối đa 3 lần) rồi chạy tiếp; từ epoch thứ hai trở đi thì dừng hẳn. Giảm batch âm thầm làm sai cấu hình thí nghiệm, nên thấy dòng `Reducing to batch=` thì phải dừng lại. Riêng bộ gán nhãn (`TaskAlignedAssigner`, `ultralytics/utils/tal.py`) có cách xử lý riêng khi tràn bộ nhớ: gán từng ảnh một, giữ nguyên batch. Nhờ vậy ảnh rất đông người (888 người, mục 6.7) làm chậm chứ không làm hỏng lần chạy.
- **Vì sao chạy thử phải bật mosaic:** khi số epoch không lớn hơn `close_mosaic`, ultralytics tắt mosaic ngay từ đầu (dòng `Closing dataloader mosaic`), nên chạy thử 1 epoch mặc định không giống điều kiện thật. Chế độ `smoke` truyền `--close-mosaic 0`.
- **`max_det` khi kiểm định** (`ultralytics/models/yolo/detect/val.py`): nếu để mặc định 300 mà dữ liệu có ảnh nhiều đối tượng hơn, ultralytics tự nâng lên bằng số đối tượng nhiều nhất và in cảnh báo. Việc này chỉ ảnh hưởng mAP trong `results.csv`. Số báo cáo luôn tính lại bằng `eval/eval_by_size.py` với `max_det` 1000 (mục 5).

**Thông báo trong log bỏ qua được:**

| Thông báo | Vì sao vô hại |
|---|---|
| `ERROR: pip's dependency resolver …` khi cài gói | Gói Kaggle cài sẵn mà dự án không dùng (`bigframes`, `google-colab`, `cudf`, …) xung đột với bản `pandas`, `matplotlib` được ghim; ô kiểm tra xác nhận các gói thật sự cần |
| `Exception in thread … plot_images … ValueError: y1 must be greater than or equal to y0` | Luồng phụ vẽ ảnh xem trước `val_batch*_pred.jpg` gặp box dự đoán lộn ngược của mô hình mới học; luồng chính vẫn kiểm định, lưu trọng số bình thường. Nhiều nhất là thiếu một ảnh xem trước |
| `ray … get_trial_id … UserWarning` | Thư viện `ray` cài sẵn trên Kaggle, không liên quan |
| `New https://pypi.org/project/ultralytics/… available` | Phiên bản được ghim có chủ đích |

Kết quả E2 lượt 1 ở `docs/results/visdrone_E2.md` (val và test-dev, so cặp với E1).

**Chia một lần huấn luyện thành nhiều phiên** (E3: khoảng 17 phút/epoch, 55 epoch vượt 12 giờ). `train.py --stop-after-epochs K` dừng gọn sau K epoch nhưng giữ lịch tốc độ học của `--epochs`; sau mỗi lần lưu, `weights/last_resume.pt` được chép từ `last.pt` khi nó còn trạng thái optimizer (ultralytics xoá trạng thái này ở bước đánh giá cuối). Phiên sau: tải `last_resume.pt` thành một Kaggle Dataset, Add Input, `MODE = "resume"`: notebook chép nó thành `weights/last.pt` (kèm `results.csv`) và gọi `train.py --resume`, `train.py` dựng lại `data.yaml` trước khi chạy tiếp. Đã chạy thử trên máy: dừng sau 1/3 epoch rồi chạy tiếp epoch 2–3, `results.csv` liền mạch. Đã dùng thật cho E3: phiên 1 epoch 1–32, phiên 2 epoch 33–55 (`results/E3.md`).

**Hai điểm phải nhớ khi viết kết quả E2:**
- **mAP in trong log lần chạy thử không phải kết quả.** Nó chỉ sau một phần epoch, và do ultralytics tính. Số của E2 tính bằng `eval_by_size.py` sau khi tải trọng số về.
- **`best.pt` được chọn theo mAP trên VisDrone val**, nên VisDrone val không còn là tập kiểm tra độc lập cho E2. So E2 với E0/E1 trên chính tập này sẽ hơi thiên vị E2. Cách khắc phục: chạy cả ba mô hình trên VisDrone test-dev (có nhãn công khai; chỉ cần dự đoán). Quyết định #11 ở ROADMAP.

### 13.6. E6: recall theo số pixel trên người

**[Đã có, chạy thử trên SDS]** `tools/rescale_dataset.py`: chia cạnh ảnh theo các hệ số `--factors` (bản thử dùng 1, 2, 3, 4, 6) bằng `cv2.INTER_AREA` (nội suy theo diện tích, mô phỏng đúng việc cảm biến có ít điểm ảnh hơn, tránh răng cưa), ghi JPEG theo `--jpeg-quality`; nhãn YOLO chuẩn hoá giữ nguyên. Mỗi mức chạy bộ cắt ô ô 640, không lượt toàn ảnh, để 1 pixel ảnh là 1 pixel vào mạng. `eval/recall_by_pixels.py` gộp người của mọi mức, nhóm theo cạnh ngắn sau thu nhỏ, bootstrap theo video. Kết quả và hệ quả (E2c yếu với người to, dẫn tới thu nhỏ theo độ cao ở mục 4.5): `results/e6_sds_pilot.md`. **[Thiết kế]** làm mờ Gauss nhẹ ở mỗi mức để gần camera thật. Giới hạn: không tái tạo được nhiễu cảm biến và đặc tính ống kính.

---

## 14. Jetson và RQ2

**Không có Jetson**: RQ2 đo trên Kaggle T4 theo mục 14.4; mục 14.1 (TensorRT) vẫn áp dụng, mục 14.2 (chế độ công suất, điện năng trên Jetson) chỉ còn là phần thảo luận. **[Đã có mã, chưa chạy trên T4]** phần TensorRT: `edge.detector.export_model`, `scripts/run_rq2.py`, `notebooks/kaggle_rq2.ipynb` (mục 14.5). **[Đã có]** đo từng chặng: `edge/main.py` ghi `timings.jsonl` (cắt ô, suy luận, gộp, georef, confirm, mỗi khung), `eval/timing_summary.py` tổng hợp trung bình, p50, p95 từng chặng và FPS đạt được theo p95, kèm máy chạy lấy từ `run_config.json` (cảnh báo khi là Mac).

### 14.1. TensorRT

TensorRT biên dịch mô hình thành "engine" tối ưu cho đúng GPU đó: gộp lớp, chọn kernel nhanh nhất, giảm độ chính xác số.

```bash
yolo export model=best.pt format=engine half=True imgsz=640 batch=32 device=0          # FP16, lô 32 ô
yolo export model=best.pt format=engine int8=True data=calib.yaml imgsz=640 device=0   # INT8
```

Những điều phải biết:
- **Engine không mang sang máy khác được.** Engine xây trên T4 của Kaggle không chạy trên Jetson; phải xuất lại ngay trên Jetson (hoặc cùng phiên bản TensorRT và cùng kiến trúc GPU).
- Kích thước ảnh và batch được cố định lúc xuất. Chế độ cắt ô cần engine có batch bằng số ô (32 cho 4K, ô 640, chồng 0,2), hoặc engine batch động.
- **INT8** cần dữ liệu hiệu chỉnh (vài trăm ảnh đại diện, lấy từ tập train, không lấy từ tập test) để đo dải giá trị kích hoạt. INT8 thường làm hại vật thể nhỏ nhiều nhất (tín hiệu yếu bị lượng tử hoá thô), nên phải đo lại recall theo nhóm kích thước sau khi lượng tử hoá.

**[Đã có, tuỳ chọn]** Ngưỡng conf riêng cho INT8 (`tools/int8_conf.py`, `docs/results/int8_conf.md`). Công cụ đọc lại `boxes.csv` của RQ2 và chọn ngưỡng trên tập val theo quy tắc cố định: ngưỡng nhỏ nhất mà precision INT8 không thấp hơn PyTorch ở 0,25. Recall ở ngưỡng t tính bằng cách nhân conf với 0,25/t rồi dùng lại bootstrap cặp của `eval/metrics.py`. Kết quả: ngưỡng 0,15, lấy lại phần lớn recall vận hành mà không tăng báo nhầm. Ngưỡng là tham số `conf` sẵn có, không cần đổi mã pipeline; cấu hình chọn vẫn là FP16 nên mặc định không đổi.
- Engine xuất với mặc định `nms=None`: đầu một-nhiều, NMS chạy ngoài engine như lần chạy `.pt`, nên AP của engine và của `.pt` so được trực tiếp (lần chạy thử trên T4: AP50 VisDrone test-dev bằng nhau ở PyTorch và FP16). `export_model` vẫn truyền `max_det = 1000` cho khớp quy ước đo. Xuất với `nms=False` (đầu một-một, giới hạn `max_det` nằm trong engine) là một biến thể tốc độ chưa đo.
- Ultralytics 8.4.174 thay `half`, `int8` bằng `quantize` (16, 8). Ultralytics tự cài `tensorrt` và `onnx` khi xuất lần đầu (chưa ghim trong `pyproject.toml`); `run_config.json` ghi phiên bản `tensorrt`, `onnx` và tên GPU.

### 14.2. Đo đúng cách trên Jetson

- **Chế độ công suất:** `sudo nvpmodel -m <mode>` chọn mức (7 W, 15 W, 25 W tuỳ phiên bản JetPack); `sudo jetson_clocks` khoá xung nhịp tối đa để số đo ổn định. Ghi rõ chế độ trong mỗi bảng.
- **Làm nóng và thời lượng:** bỏ vài chục lần đầu; đo ít nhất 60 giây liên tục để thấy hiện tượng giảm xung do nóng (thermal throttling).
- **Báo cáo phân vị:** p50 và p95 độ trễ, không chỉ trung bình; hệ thống thời gian thực bị giới hạn bởi trường hợp chậm.
- **Điện năng:** `tegrastats` in công suất các đường nguồn (dòng tổng thường tên `VDD_IN`). Năng lượng mỗi khung = công suất trung bình × thời gian mỗi khung.
- **Đo từng chặng:** đọc khung, cắt ô, suy luận, gộp, georef, confirm, ghi outbox. Thường suy luận chiếm phần lớn, nhưng với cắt ô, bước cắt và gộp trên CPU yếu của Jetson có thể đáng kể.

### 14.3. Đường cong recall theo FPS

Mỗi cấu hình (mô hình × imgsz hoặc cắt ô × FP16/INT8 × chế độ công suất) là một điểm (FPS, recall nhóm dưới 16 px). Vẽ tất cả, đánh dấu đường ngưỡng 2 FPS, và tô **biên Pareto** (những cấu hình không bị cấu hình nào khác vượt cả về FPS lẫn recall). Khuyến nghị cấu hình theo độ cao bay lấy từ biên này.

### 14.4. Khi không có Jetson

Đo trên T4 bằng TensorRT, báo cáo **thứ hạng tương đối** giữa các cấu hình (cấu hình nào nhanh hơn bao nhiêu lần), không quy đổi thẳng ra FPS trên Jetson. Có thể tham khảo số liệu công bố (ví dụ bài đo YOLO trên Orin Nano Super mà đề cương đã dẫn) để ước lượng bậc độ lớn, ghi rõ là ước lượng. Cách làm cụ thể: giả lập thời gian thiết bị ở mục 14.6.

---

### 14.5. Chạy RQ2 [Đã có]

`scripts/run_rq2.py --config configs/experiments/rq2_t4.yaml` làm trọn bốn bước; bước nào đã có kết quả thì bỏ qua:

1. **Xuất** (`edge.detector.export_model`): engine cắt ô xuất ở imgsz bằng cạnh ô, batch động tới `max_tiles` (32 = số ô của khung 4K), vì số ô đổi khi thu nhỏ theo độ cao; engine toàn ảnh ở imgsz 1280, batch 1. Trọng số được chép vào thư mục kết quả trước khi xuất (ultralytics ghi engine cạnh trọng số, mà `/kaggle/input` chỉ đọc). INT8 hiệu chỉnh cùng kiểu đầu vào với lúc chạy: engine cắt ô dùng ô 640 cắt từ ảnh val gốc (`tools/make_tiles.py`); engine toàn ảnh dùng chính ảnh val. Ảnh val là của VisDrone và AFO (tập chọn `best.pt` của E2c), không phải tập test.
2. **Độ chính xác**: `run_tiled.py` hoặc `run_baseline.py` với engine ở conf 0,001 trên từng tập, rồi `eval_by_size.py` ở IoU 0,5 và 0,3. Biến thể thu nhỏ theo độ cao chỉ chạy trên tập có độ cao từng ảnh (`sds_det`).
3. **Thời gian**: `edge/main.py` trên đoạn SDS-MOT v21 (4K, telemetry thật, 2 khung/giây) để có đủ các chặng; `timing_summary.py`.
4. **Ghép**: `eval/rq2_tradeoff.py` ghi `rq2.csv` (AP50, recall, recall người dưới 8 px ở IoU 0,3, thời gian p50/p95, FPS theo p95) và `rq2_<tập>.png` (recall theo FPS, đường dọc ở 2 FPS).

Chạy thử trên RTX 5060 (máy cá nhân, chỉ các biến thể PyTorch, 12 khung) để kiểm tra luồng: AP50 trên SDS trùng các lần chạy trước (`scale_by_altitude.md`). Lần thử cho thấy bước thu nhỏ khung 4K bằng `cv2.INTER_AREA` tốn đáng kể trên CPU so với suy luận; số đo chính thức chờ T4. `runs/rq2/speed/<biến thể>/timings.jsonl` của lần chạy T4 cũng là đầu vào hiệu chỉnh hồ sơ thiết bị (14.6).

Chạy thử trên Kaggle T4 với hai biến thể (`pt_tiled`, `fp16_tiled`) đi hết bốn bước, kể cả xuất TensorRT. Lần chạy đủ đầu tiên dừng ở bước xuất INT8: Kaggle cài TensorRT 11 mới nhất, với bản này ultralytics lượng tử hoá INT8 dạng Q/DQ qua ModelOpt và TensorRT báo không có cách cài cho lớp Conv INT8 trên T4. Sửa: notebook ghim TensorRT 10.16 (hiệu chỉnh INT8 cổ điển), ô kiểm tra dừng nếu không phải bản 10; `run_rq2.py` không dừng cả lần chạy khi một engine xuất lỗi mà ghi vào `models/run_config.json` và bỏ các biến thể dùng engine đó. Sau đó chạy thử chỉ bước xuất cho hai engine INT8 với TensorRT 10.16 thành công; lần chạy đủ xong (commit `d675085`, cả bốn engine xuất được); kết quả `docs/results/rq2_t4.md`. Biến thể có thêm khoá `gpu_resize` (mặc định tắt, `run_rq2.py` luôn truyền `--gpu-resize` hoặc `--no-gpu-resize`), vì `configs/edge.yaml` bật đổi cỡ trên GPU; `rq2_t4_gpuresize.yaml` đo lại cv2 và GPU cùng phiên trên T4 (chờ chạy).

**Sau khi tải về** (`scripts/after_rq2.py`, máy cá nhân, không cần GPU):

1. So cặp bằng bootstrap theo video (`eval/compare_runs.py`, IoU 0,5 và 0,3) mọi cặp của `eval.rq2_report.comparison_pairs`: mỗi biến thể TensorRT với PyTorch cùng cách chạy (nén mất bao nhiêu, RQ2a), cắt ô thu nhỏ về 10 px với cắt ô không thu nhỏ (RQ2c), cắt ô với toàn ảnh. Kết quả ở `runs/rq2/compare/<tập>/<B>__vs__<A>_iou<iou>/`.
2. Hiệu chỉnh bốn hồ sơ `configs/devices/*.yaml` bằng `tools/fit_device_profile.py` từ `fp16_tiled`, `fp16_full1280` và `fp16_tiled_px10` (thời gian thu nhỏ khung), với các tỉ lệ thiết bị/T4 ở 14.6.
3. `eval/rq2_report.py`: `report/speed.csv` (số ô, suy luận và tổng theo p50, p95, FPS theo p95, số lần nhanh hơn PyTorch cùng cách chạy, tính trong script chứ không chia tay) `report/accuracy_diff.csv`, `report/pareto.csv` (biên Pareto recall vận hành theo FPS mỗi tập) và `report/conf.csv` (phân bố độ tin cậy, để thấy INT8 nén độ tin cậy), kèm bảng Markdown để chép vào `docs/results/rq2_t4.md`. Đã sửa lỗi bảng Markdown: biến thể được so với hai mốc (ví dụ `fp16_tiled` với `pt_tiled` và với `fp16_full1280`) bị lấy số của cặp sau cho cả hai dòng; CSV không bị ảnh hưởng.

RQ2c bằng mô phỏng (`rq2_t4.md` kết quả 4): `configs/experiments/rq3_device.yaml` quét độ cao 30, 50, 100 m × tần số xin 2, 4, 8 khung/giây × bốn hồ sơ đã hiệu chỉnh, thu nhỏ về 10 px; đo bỏ sót, số khung xử lý được và độ trễ cảnh báo.

### 14.6. Giả lập thời gian thiết bị biên [Đã có]

Không có Jetson nên không đo được; cũng không có công cụ nào giả lập được tốc độ Jetson (QEMU không có GPU; nn-Meter cần đo trên chính thiết bị trước). Cách làm ở đây: pipeline chạy thật trên máy này, nhưng **đồng hồ mô phỏng** coi mỗi khung tốn thời gian của thiết bị đích (`edge/device_sim.py`, `--device-profile`):

```
độ_trễ_ms = overhead_ms + số_ô × tile_ms + số_lượt_toàn_ảnh × full_ms + megapixel_khung_gốc × resize_ms_per_mpx
```

Số hạng cuối chỉ cộng khi khung bị thu nhỏ theo độ cao (`scale ≠ 1`); thêm vào vì trên T4 đổi cỡ khung 4K bằng `cv2.INTER_AREA` mất 46,28 ms, nhiều hơn suy luận FP16 của 6 ô. Hồ sơ cũ không có khoá này đọc như 0.

**[Đã có] Đổi cỡ trên GPU** (`gpu_resize`, bật trong `configs/edge.yaml` và demo, quyết định #20, `results/gpu_resize.md`; máy không có GPU thì torch chạy trên CPU): `resize_torch` chép khung uint8 lên GPU rồi nội suy song tuyến có khử răng cưa; box vẫn quy về ảnh gốc như cũ. Chặng chậm vì Ultralytics gọi `cv2.setNumThreads(0)` khi import, nên `cv2.resize` trong pipeline chỉ chạy một luồng. Trên RTX 5060, SeaDronesSee val: chặng chuẩn bị khung 21,34 → 5,39 ms (trung vị), độ chính xác không khác có ý nghĩa. Hồ sơ thiết bị vẫn theo số đo T4 với `cv2.resize` (chưa đo `--gpu-resize` trên T4). Đo riêng: `tools/bench_resize.py`; tóm tắt thời gian `eval/per_image_timing.py`.

- Số ô tính từ kích thước khung, hệ số thu nhỏ và cách cắt ô của detector (`inference_counts`), nên chế độ phát lại (`--replay`, không chạy mô hình) cũng dùng được. Khung 1080p có 8 ô; 4K có 32 ô; thu nhỏ theo độ cao làm giảm số ô, nên **thu nhỏ theo độ cao cũng là cách để thiết bị yếu theo kịp**.
- Thiết bị bận từ t tới t + độ trễ; khung tới trong lúc bận bị bỏ, như trên máy thật. Xác nhận vẫn tính theo thời điểm chụp t (telemetry của khung đó), nhưng cảnh báo vào hàng đợi gửi lúc xử lý xong, nên độ trễ cảnh báo gồm cả thời gian xử lý. Không có `--device-profile` thì như cũ (xử lý coi là tức thời), các kết quả RQ3 đã có không đổi.
- `timings.jsonl` ghi thêm `sim_n_tiles`, `sim_latency_ms`, `t_done`; `run_config.json` ghi cả nội dung hồ sơ. `eval/rq3_metrics.py` tính `sim_latency_ms_median`, nên quét mô phỏng có cột độ trễ giả lập.

**Hồ sơ thiết bị** (`configs/devices/*.yaml`, đọc bằng Pydantic): T4, Orin Nano Super, Orin NX 16GB, AGX Orin 64GB. Bản đầu (`calibrated: false`, đã thay) lấy từ bảng của Ultralytics: YOLO26s 640 trên T4 TensorRT10 2,5 ms; tỉ lệ thiết bị/T4 từ cùng một bảng YOLO26 TensorRT FP16 (Orin Nano Super 4,57, Orin NX 4,13, AGX Orin 2,62, T4 1,7 ms), tức 2,688, 2,429, 1,541. Ba giả định, ghi trong từng file: bảng Jetson nhiều khả năng là YOLO26n nhưng tỉ lệ được áp cho bản s; trang không ghi độ chính xác số của cột T4; `overhead_ms = 0` vì chưa đo, nên độ trễ đang thấp hơn thật.

**Hiệu chỉnh** (bản hiện tại): `tools/fit_device_profile.py` lấy trung vị thời gian suy luận mỗi ô, mỗi lượt toàn ảnh và phần không phải suy luận từ `runs/rq2/speed/<biến thể>/timings.jsonl`, và thời gian thu nhỏ mỗi megapixel từ chênh lệch chặng `tile_ms` giữa `fp16_tiled_px10` và `fp16_tiled` (`--resized`, `--resized-mpx`); nhân tỉ lệ trên (phần CPU, gồm thu nhỏ khung, nhân `--cpu-ratio`, mặc định bằng tỉ lệ suy luận: giả định chưa kiểm chứng), ghi hồ sơ với `calibrated: true`. Chỉ phần T4 là số đo; bảng hệ số ở `rq2_t4.md`. Trên chính T4, hồ sơ cho khung 4K thu nhỏ về 6 ô thấp hơn số đo một chút vì suy luận mỗi ô khi chạy ít ô chậm hơn khi chạy 32 ô.

**Không mô phỏng được:** giảm xung khi nóng, chế độ công suất thấp (hồ sơ giả định MAXN), tranh chấp bộ nhớ dùng chung giữa CPU và GPU, thời gian đọc và giải mã khung từ camera. Số sinh ra từ đây là **ước lượng**, báo ở bảng riêng, không ghi như số đo trên thiết bị biên (CLAUDE.md).

**Dùng cho:** (1) chương 5, nối RQ2 với RQ3: với độ trễ ước lượng của từng thiết bị, pipeline đạt bao nhiêu khung/giây, bỏ bao nhiêu khung, recall và độ trễ cảnh báo ra sao (`sim/sweep_rq3.py` nhận `pipeline.device_profile` như mọi tham số khác); (2) demo bảo vệ (`scripts/demo_bao_ve.sh`, README).

## 15. Phương pháp thí nghiệm

### 15.1. Ba tập đánh giá

| Tập | Vai trò | Lưu ý |
|---|---|---|
| VisDrone val, test-dev | Mốc so sánh với các nghiên cứu khác | Đô thị, không có nước; ảnh độ phân giải thấp. Val chọn `best.pt` nên test-dev là tập độc lập (quyết định #11) |
| AFO test | Người dưới nước | Cùng nguồn với AFO train (E2c): báo thêm bản bỏ ảnh chung địa điểm (`test-noshared`, `results/afo_E1_E2.md`) |
| SeaDronesSee (`sds_det`) | Người bơi trên biển, ảnh 4K, **độc lập** với dữ liệu huấn luyện | 11 video: bootstrap theo video (`--cluster-pattern '^(v\d+)_'`); có độ cao từng ảnh (`meta_val.csv`) |
| Tập test lũ | **Tập chính** cho kết luận về cảnh lũ | Khoá bằng mã băm trước khi chạy bất kỳ mô hình nào trên nó; không dùng để chọn tham số; bootstrap theo video |

FinlandProper (dự kiến ban đầu là tập thứ hai) tạm bỏ vì 162 GB và máy chủ không cho tải từng phần.

Mọi lựa chọn (ngưỡng conf, epoch, siêu tham số) làm trên val. Tập test lũ chỉ chạy một lần cho mỗi cấu hình cuối cùng.

Hệ quả cho VisDrone: từ E2 trở đi, `best.pt` được chọn theo VisDrone val, nên tập này thành tập kiểm định chứ không còn là tập kiểm tra. So sánh trên VisDrone giữa mô hình đã và chưa fine-tune nên làm trên VisDrone test-dev (mục 13.5).

### 15.2. Lặp và seed

Huấn luyện có ngẫu nhiên (khởi tạo, thứ tự dữ liệu, tăng cường). Mỗi cấu hình huấn luyện chạy ít nhất 3 seed, báo trung bình ± độ lệch chuẩn. Chênh lệch giữa hai cấu hình nhỏ hơn độ lệch chuẩn thì không kết luận được cấu hình nào tốt hơn.

### 15.3. Khoảng tin cậy bootstrap

Tập test lũ nhỏ (200–300 ảnh), nên một con số recall có độ bất định lớn. Bootstrap theo **ảnh**: lấy mẫu có hoàn lại 300 ảnh từ 300 ảnh, tính lại recall, lặp 1.000 lần, lấy phân vị 2,5% và 97,5% làm khoảng tin cậy 95%. Lấy mẫu theo ảnh chứ không theo box, vì các box trong cùng ảnh không độc lập (cùng điều kiện ánh sáng, độ cao). **[Đã có]** trong `eval/metrics.py` (`bootstrap_ci`), cột `_lo`, `_hi` của `eval_by_size.csv`.

**So sánh hai cấu hình: bootstrap cặp.** **[Đã có]** `eval/metrics.py` (`paired_bootstrap`) và `eval/compare_runs.py`.

Sai lầm hay gặp: thấy hai khoảng tin cậy riêng chồng nhau rồi kết luận "không khác nhau". Hai khoảng riêng mang cả độ bất định **chung** của tập ảnh: ảnh khó thì khó cho cả hai cấu hình, nên AP của hai cấu hình lên xuống cùng nhau giữa các mẫu bootstrap. Phần dao động chung này không liên quan tới câu hỏi "cấu hình nào tốt hơn".

Bootstrap cặp loại phần chung đó:

```
lặp 1000 lần:
    rút có hoàn lại n ảnh từ n ảnh        (cùng một bộ cho cả A và B)
    hiệu = chỉ_số(B trên bộ đó) − chỉ_số(A trên bộ đó)
khoảng tin cậy 95% của hiệu = phân vị 2,5% và 97,5% của 1000 hiệu
p (hai phía) = 2 × tỉ lệ hiệu trái dấu với hiệu quan sát
```

Khoảng tin cậy của hiệu không chứa 0 thì chênh lệch có ý nghĩa ở mức 5%. Ví dụ thật trên VisDrone val (E4 SAHI và bộ cắt ô riêng): hai khoảng tin cậy AP50 riêng là 0,444–0,477 và 0,437–0,470, chồng nhau gần hết; nhưng khoảng tin cậy của hiệu là −0,011 đến −0,003, tức bộ cắt ô riêng kém hơn một chút và ổn định ([results/visdrone_tiled_vs_sahi.md](results/visdrone_tiled_vs_sahi.md)).

Ba lưu ý:
- "Có ý nghĩa thống kê" khác "đáng kể trong thực tế": hiệu 0,008 AP có ý nghĩa thống kê trên 548 ảnh nhưng có thể không đáng để đổi lấy tốc độ. Luận văn nên báo cả hiệu số lẫn khoảng tin cậy, không chỉ báo "có ý nghĩa".
- So nhiều cặp cùng lúc (5 nhóm kích thước × 2 chỉ số × nhiều cấu hình) thì vài cặp sẽ "có ý nghĩa" do ngẫu nhiên. Kết luận chính nên dựa trên nhóm "tất cả" và nhóm người nhỏ đã định trước, không chọn sau khi thấy kết quả.
- Bootstrap cặp xử lý độ bất định do **chọn ảnh**; độ bất định do **seed huấn luyện** (mục 15.2) là nguồn khác và phải báo riêng.

**Ảnh không độc lập: cluster bootstrap.** **[Đã có]** tuỳ chọn `--cluster-pattern` của `eval_by_size.py` và `compare_runs.py`.

Bootstrap theo ảnh giả định các ảnh độc lập. Nhưng VisDrone val có 548 ảnh mà chỉ từ **76 video** (`runs/leakage/visdrone_val`); ảnh cùng video cùng cảnh, cùng ánh sáng, cùng độ cao, nên lỗi của mô hình trên chúng đi cùng nhau. Coi 548 ảnh là 548 mẫu độc lập làm khoảng tin cậy **hẹp giả**. Cluster bootstrap rút có hoàn lại theo **video**: video được rút k lần thì mọi ảnh của nó vào mẫu k lần.

Ví dụ thật, AP50 của E4 (SAHI) trên VisDrone val: theo ảnh 0,444–0,477, theo video 0,428–0,489, rộng gần gấp đôi (`runs/visdrone/E4/eval_iou0.5`, `runs/visdrone/E4/eval_iou0.5_cluster`; chạy lại trên RTX 5060). Hiệu số trong bootstrap cặp thì gần như không đổi (−0,011 đến −0,003 theo video, `runs/visdrone/compare_E4_E4tiled_iou0.5_cluster`), vì phần tương quan theo video triệt tiêu khi lấy hiệu.

Tập test lũ lấy tối đa 30 khung mỗi video (docs/LABELING.md), nên cùng vấn đề. **Mặc định hiện vẫn là theo ảnh** để các bảng cũ còn so sánh được; chuyển sang theo video cho tập test lũ là thay đổi quy ước đo, cần chốt trước khi chạy bảng chính.

### 15.4. Định nghĩa chỉ số RQ3

**[Đã có]** `eval/rq3_metrics.py` (hàm thuần `compute_metrics`, có ví dụ tính tay trong `tests/test_rq3.py`). Kết quả ghi vào `<run>/rq3_eval/`, không ghi đè `run_config.json` của pipeline.

Cho một video với nhãn theo thời gian (mỗi người thật có khoảng thời gian xuất hiện `[t_in, t_out]` và toạ độ):

| Chỉ số | Định nghĩa |
|---|---|
| Báo động giả mỗi phút | Số cảnh báo không ứng với người thật nào (khoảng cách tới người thật gần nhất > `r_eval`) / thời lượng video (phút) |
| Thời gian tới cảnh báo | Với mỗi người được cảnh báo: thời điểm cảnh báo đầu tiên − `t_in` |
| Tỉ lệ bỏ sót hoàn toàn | Số người thật không có cảnh báo nào trong `[t_in, t_out + Δ]` / tổng số người |
| Gộp nhầm | Số cảnh báo ứng với từ hai người thật trở lên |
| Tách nhầm | Số người thật nhận từ hai cảnh báo trở lên |
| Độ trễ giao | Thời điểm trạm nhận gói toạ độ − thời điểm tạo cảnh báo |
| Tỉ lệ mất | Cảnh báo không bao giờ tới trạm (khi kết thúc mô phỏng) / tổng cảnh báo |
| KB mỗi cảnh báo | Tổng byte gửi (gồm cả gửi lại) / số cảnh báo |

Cách ghép cảnh báo với người thật: tại thời điểm cảnh báo, tính khoảng cách mặt đất tới vị trí lúc đó của mọi người thật (người trôi thì lấy vị trí đã trôi); cảnh báo thuộc về người gần nhất trong `r_eval`.

Giới hạn của định nghĩa, cần ghi trong luận văn:
- **Hai người đứng gần nhau hơn `r_eval`** thì mọi cảnh báo về họ đều bị tính là gộp nhầm, kể cả khi hệ thống cảnh báo đúng từng người. Chọn `r_eval` nhỏ hơn khoảng cách thường gặp giữa các nhóm người, và báo kết quả ở vài giá trị `r_eval`.
- **Sai số vị trí có một phần cố định**: `georef.locate` lấy tâm đáy box (chân người đứng), còn mô phỏng đặt người ở tâm box, nên dù không nhiễu vẫn lệch nửa bề ngang người (0,25 m). Với người nhìn từ trên xuống, phần lệch này nhỏ so với sai số GPS.

**Chạy thử theo nhiễu GPS (chưa phải kết quả RQ3)**: `configs/experiments/rq3_gps.yaml`, kịch bản 60 s, 10 người, recall 0,7, 0,5 báo nhầm mỗi khung, N = 3, 3 seed (`runs/rq3/gps/summary.csv`). Tỉ lệ bỏ sót, trung bình ± độ lệch chuẩn qua 3 seed:

| σ GPS | `geo` | `bytetrack` | `bytetrack_cmc` |
|---|---|---|---|
| 0 m | 0,000 ± 0,000 | 1,000 ± 0,000 | 0,000 ± 0,000 |
| 0,25 m | 0,000 ± 0,000 | 1,000 ± 0,000 | 0,033 ± 0,058 |
| 0,5 m | 0,000 ± 0,000 | 1,000 ± 0,000 | 0,200 ± 0,000 |
| 1 m | 0,000 ± 0,000 | 1,000 ± 0,000 | 0,767 ± 0,153 |
| 3 m | 0,033 ± 0,058 | 1,000 ± 0,000 | 1,000 ± 0,000 |

Đọc bảng:
- `bytetrack` không xác nhận được ai ở mọi mức nhiễu: gãy vì chuyển động camera (mục 9.2), không vì GPS.
- `bytetrack_cmc` tốt như `geo` khi GPS gần như không nhiễu, rồi tụt nhanh từ σ = 0,5 m. Một lần khoanh vùng thăm dò ban đầu (σ = 0,5 m, seed 0; thư mục kết quả không giữ lại, nên không dẫn số) gợi ý bỏ sót chỉ xuất hiện khi có **đồng thời** detector bỏ sót khung và sai số GPS thay đổi theo thời gian, và `fuse_score` (IoU nhân conf) làm ngưỡng ghép chặt hơn với box nhỏ nhưng chỉ là một phần nguyên nhân. **Quét τ của GPS đã xác định nguyên nhân chính là độ chênh GPS giữa hai khung** (cùng σ = 0,5 m ở 50 m: τ = 5 s bỏ sót 0,900, τ = 300 s 0,033; `results/rq3_cmc_cause.md`); chuỗi chi tiết qua Kalman và `fuse_score` chưa tách riêng. Kết luận thực nghiệm (cần GPS ổn định ngắn hạn, cỡ RTK) đứng.
- `geo` gần như không bị ảnh hưởng tới σ = 3 m vì gom theo bán kính 3 m trên mặt đất và nhiễu GPS tương quan theo thời gian (mục 8.4); đổi lại sai số vị trí của cảnh báo tăng theo σ (trung vị 0,25 m ở σ = 0 lên 3,96 m ở σ = 3 m).
- Không có báo động giả nào: báo nhầm ngẫu nhiên không lặp lại ở cùng một chỗ 3 lần.
- Gộp nhầm khoảng 1 lần mỗi lượt chạy ở mọi chiến lược, kể cả khi không nhiễu: 10 người rải ngẫu nhiên trên dải rộng 50 m nên đôi khi hai người cách nhau dưới `r_eval` = 10 m, rơi vào giới hạn của định nghĩa ở trên. Bảng chính thức cần kịch bản đặt người cách nhau có kiểm soát, hoặc báo ở nhiều `r_eval`.

Giới hạn: bảng trên dùng recall cố định 0,7 (sau đó có thêm recall theo cỡ người, `results/rq3_altitude.md`), mới có đường bay thẳng, 3 seed. Kết quả các lưới đã chạy ở `results/rq3_*.md`.

### 15.5. Nhãn theo thời gian cho RQ3

Hai nguồn:
1. **[Đã có]** SeaDronesSee-MOT: video thật có `track_id` và metadata GPS, độ cao, hướng từng khung (`tools/convert_seadronessee_mot.py`, mục 9.6). Drone gần như đứng yên ở các đoạn dùng được, nên chưa thay được mô phỏng cho trường hợp bay nhanh.
2. Mô phỏng (mục 11.3): người đặt tại toạ độ cố định, nhãn suy ra bằng `gps_to_pixel`. **[Đã có]** `sim/make_rq3.py`.

Nếu tự gán nhãn vài đoạn video lũ cho RQ3, gán ở 2 FPS và gán thêm định danh người (cùng một người giữ cùng một số qua các khung); CVAT hỗ trợ chế độ gán nhãn theo track.

---

### 15.6. Rò rỉ dữ liệu giữa các tập [Đã có]

Rò rỉ là khi tập đánh giá chứa ảnh giống ảnh huấn luyện; kết quả đẹp giả mà không ai thấy. Ba dạng hay gặp trong đề tài này:

| Dạng | Ví dụ | Cách chặn |
|---|---|---|
| Khung liền nhau bị chia vào hai tập | FinlandProper chia ngẫu nhiên theo khung | `tools/split_by_video.py`: gom ảnh theo mã video (regex trên tên file), gán **cả video** vào một tập; cùng seed thì cùng kết quả |
| Cùng cảnh, khác tên | Một video lũ tải về hai lần từ hai nguồn, hoặc cắt lại | `tools/check_leakage.py`: so dHash mọi cặp ảnh đánh giá–huấn luyện |
| Chọn tham số trên tập test | Chỉnh ngưỡng conf cho tới khi recall trên test đẹp | Quy trình: mọi lựa chọn làm trên val (15.1) |

**dHash** (difference hash): thu ảnh xám về 9×8 điểm, so từng điểm với điểm bên phải, được 64 bit. Hai ảnh gần giống nhau (khác kích thước, nén, độ sáng) có hash khác nhau vài bit; hai cảnh khác nhau khác khoảng 32 bit. Ngưỡng mặc định 5 bit. dHash không bắt được ảnh bị cắt mạnh hay xoay; đủ cho trường hợp tải lại cùng một video.

**dHash báo nhầm với ảnh mặt nước.** Nước ít chi tiết, nên hai cảnh khác hẳn nhau vẫn có thể lệch dưới 5 bit: trên AFO, cặp gần trùng đầu tiên giữa test và train là hai cảnh khác nhau (`docs/results/afo_E1_E2.md`). Với ảnh mặt nước, mọi cặp dHash phải được xem lại bằng mắt trước khi kết luận rò rỉ; điều này áp dụng cho tập test lũ.

Chạy `check_leakage.py` với một tập (không có `--train`) thì tìm ảnh gần trùng **bên trong** tập đó: trên VisDrone val tìm được 4 cặp liên quan 7 ảnh (`runs/leakage/visdrone_val/near_duplicates.csv`), không đáng kể. Với tập test lũ, phải chạy trước khi khoá (cùng với `train` của mọi bộ đã dùng để huấn luyện), và lưu kết quả cạnh `MANIFEST.sha256`.

## 16. Tái lập và đóng gói

### 16.1. Quy ước

- Mỗi lần chạy ghi `run_config.json` (mục 6.2). Bảng trong luận văn ghi rõ file cấu hình và commit git sinh ra nó.
- Dữ liệu thô trong `data/raw/` không bao giờ bị sửa; mọi thứ trong `data/processed/` sinh ra bằng script trong `tools/`.
- Tập test lũ có `MANIFEST.sha256`; script đánh giá kiểm tra mã băm trước khi chạy.
- `docs/results/` chứa bảng và biểu đồ đã chốt (đưa lên git); `runs/` chứa đầu ra thô (không đưa lên git).

### 16.2. Kiểm thử

`pytest` chạy trong vài giây, không cần mô hình hay GPU:
- **Đã có:** AP bằng ví dụ tính tay; nhóm kích thước; vùng bỏ qua; lỗi biên làm tròn.
- **Đã có thêm:** georef đi và về, `frame_motion`; nội suy góc hướng, đọc SRT; confirm với chuỗi phát hiện định sẵn và ByteTrack thật trên cảnh dựng tay; outbox khi mất mạng rồi có lại (không mất, không trùng); netem với seed cố định; API trạm mặt đất; bootstrap cặp và theo video; chia tập, dHash; chỉ số RQ3 bằng ví dụ tính tay; chuyển nhãn CVAT; tổng hợp thời gian.

**[Đã có]** GitHub Actions (`.github/workflows/tests.yml`) chạy `pytest` mỗi lần push, trên Ubuntu với torch bản CPU.

### 16.3. Docker

| Ảnh | Nội dung | Trạng thái |
|---|---|---|
| `docker/dev.Dockerfile` | Python 3.13 slim, torch CPU, `.[dev]` | Đã có |
| `docker/ground.Dockerfile` | Python slim + `.[ground]`, không torch | Đã có (dịch vụ `ground` trong `compose.yaml`) |
| `docker/edge.Dockerfile` | torch CPU + `.[edge]`, phát lại video | Thiết kế |
| `docker/edge-jetson.Dockerfile` | Dựa trên ảnh Ultralytics cho JetPack | Thiết kế, cần thiết bị để thử |

`compose.yaml` cho demo: một dịch vụ `ground` và 2–3 dịch vụ `edge`, mỗi dịch vụ phát lại một video với telemetry riêng, cùng gửi về `ground`. Một lệnh `docker compose up` dựng toàn bộ kịch bản nhiều drone. Cài torch bản CPU từ `download.pytorch.org` để ảnh không kéo bản CUDA nặng vài GB. Container trên macOS không dùng được GPU Apple Silicon, nên ảnh `edge` chỉ dùng để demo luồng hệ thống, không dùng để đo tốc độ.

---

## 17. Giới hạn

| Giới hạn | Ảnh hưởng | Cách xử lý trong luận văn |
|---|---|---|
| Không bay thật; telemetry giả lập | Sai số định vị và RQ3 dựa trên mô hình | Phân tích độ nhạy theo nhiễu (mục 8.4); ghi rõ |
| Giả định nadir và mặt nước phẳng | Sai lệch khi camera nghiêng hoặc gió làm rung | Định lượng sai số theo góc nghiêng |
| Thông số camera lấy từ tài liệu | Bảng GSD có thể lệch 5–10% | Tính từ metadata thật khi có |
| VisDrone không có nước | Không kết luận được về cảnh lũ | Chỉ dùng làm mốc |
| Tập test lũ nhỏ, ảnh từ nguồn công khai | Độ bất định lớn; không phân phối lại được ảnh | Bootstrap; chỉ công bố nhãn và nguồn |
| E6 bằng thu nhỏ ảnh | Không tái tạo nhiễu cảm biến | Gọi là mô phỏng |
| Không có Jetson | RQ2 chỉ là thứ hạng tương đối | Phương án B của đề cương; đo trên T4 (mục 14.4) |
| Bản đồ dùng ô Esri | Ô chưa xem khi có mạng thì không hiện lúc mất mạng; điều khoản Esri hạn chế tải trước cả vùng | Giữ ô đã xem (mục 12.5); triển khai thật cần nguồn ô có giấy phép dùng ngoại tuyến |

---

## 18. Thuật ngữ

Xem [THUAT_NGU.md](THUAT_NGU.md): bảng chuẩn duy nhất của dự án (thuật ngữ ngành, khái niệm do dự án đặt tên tiếng Việt, ký hiệu nội bộ) và quy tắc dùng trong tài liệu và luận văn.
