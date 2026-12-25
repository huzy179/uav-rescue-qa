"""Nội dung hai mục "Kỹ thuật và paper" và "Cần nhớ" của tab Hiểu dự án.

Mỗi kỹ thuật ghi: paper gốc, paper làm gì, luận văn đổi gì, cải thiện gì so với paper, kết hợp với kỹ thuật nào, các bước
thuật toán, số liệu, điều cần nhớ. Mọi số thập phân (0,531) và tỉ số (12/19) trong một dòng số liệu hay một dòng cần nhớ
phải đọc được trong file nguồn ghi cạnh nó: `tests/test_console_techniques.py` kiểm điều này, nên sửa số ở
`docs/results/` mà quên sửa ở đây thì test báo.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

STATUS = {
    "dang_dung": "Đang dùng trong cấu hình cuối",
    "tuy_chon": "Có, tuỳ chọn hoặc chỉ ở trạm",
    "ung_vien": "Đạt quy tắc, ứng viên (chưa thay mô hình chính)",
    "dang_do": "Đang đo",
    "da_bo": "Đã thử, bỏ",
}
GROUPS = {
    "huan_luyen": "Huấn luyện mô hình",
    "phat_hien": "Phát hiện trên UAV",
    "tram": "Kiểm lại ở trạm mặt đất",
    "he_thong": "Định vị, xác nhận, truyền",
    "bien": "Thiết bị biên",
}

# Chuỗi của cấu hình cuối, theo đường đi của dữ liệu; mỗi mắt xích trỏ tới một kỹ thuật bên dưới.
CHAIN = ["tan_so", "thu_nho", "cat_o", "tinh_chinh", "tensorrt", "dinh_vi", "xac_nhan", "truyen"]

TECHNIQUES: list[dict[str, Any]] = [
    {
        "id": "tinh_chinh", "stage": "detect", "name": "Tinh chỉnh trên dữ liệu đúng miền", "group": "huan_luyen", "status": "dang_dung",
        "papers": [
            {"cite": "Zhu và cộng sự 2022, VisDrone", "idea": "Bộ ảnh drone đô thị có nhãn người, nhiều người rất nhỏ."},
            {"cite": "Gąsienica-Józkowy và cộng sự 2021, AFO", "idea": "Ảnh drone người bơi, ván, thuyền trên hồ và biển."},
            {"cite": "Ultralytics 2026, YOLO26", "idea": "Mô hình nền học trên COCO (ảnh chụp ngang, người to)."},
        ],
        "ours": "Tinh chỉnh YOLO26s một lớp person trên VisDrone + AFO ở cỡ vào 1280. Lượt đầu chỉ VisDrone làm hỏng người dưới nước, nên lượt hai thêm AFO (mô hình chính E2c).",
        "gain": "Paper chỉ cung cấp dữ liệu. Phần của luận văn là chọn hỗn hợp dữ liệu và đo theo nhóm cỡ người: thấy thêm dữ liệu người to (C2A) làm hại người nhỏ, tức hỗn hợp phải giữ tỉ lệ người nhỏ.",
        "combines": ["thu_nho", "cat_o", "ghep_hai"],
        "steps": [
            "Gộp VisDrone train (6.471 ảnh) và AFO train (2.787 ảnh), chỉ giữ lớp người.",
            "Tinh chỉnh từ trọng số COCO, imgsz 1280, 55 epoch trên T4 Kaggle; chọn best.pt theo val gộp.",
            "Đánh giá theo bốn nhóm cạnh ngắn (<8, 8–16, 16–32, >32 px), bootstrap theo video.",
        ],
        "numbers": [
            {"text": "VisDrone val, người dưới 8 px: AP50 0,167 → 0,554 khi tinh chỉnh", "doc": "docs/results/visdrone_E2.md"},
            {"text": "AFO test (người dưới nước): chỉ VisDrone 0,103, thêm AFO 0,568", "doc": "docs/results/E2c.md"},
            {"text": "Thêm C2A (người cỡ lớn): VisDrone val dưới 8 px từ 0,546 xuống 0,492, kết quả âm", "doc": "docs/results/E2e.md"},
            {"text": "Tập lũ đã khoá: mô hình chính 0,148 so với mô hình gốc 0,269; precision 0,287 so với 0,615", "doc": "docs/results/flood.md"},
        ],
        "remember": "Dữ liệu đúng miền là đòn bẩy lớn nhất (+0,388 AP50 người dưới 8 px trên VisDrone val), nhưng trên ảnh lũ mô hình chính báo nhầm nhiều hơn mô hình gốc.",
        "remember_doc": "docs/results/visdrone_E2.md",
        "files": ["training/train.py", "configs/experiments/E2c_s0.yaml"],
        "docs": ["docs/results/E2c.md", "docs/results/visdrone_E2.md", "docs/results/flood.md"],
    },
    {
        "id": "cat_o", "stage": "detect", "name": "Cắt ô chạy theo lô", "group": "phat_hien", "status": "dang_dung",
        "papers": [{"cite": "Akyon và cộng sự 2022, SAHI (ICIP)", "idea": "Cắt ảnh lớn thành ô chồng nhau, phát hiện ở độ phân giải gốc rồi gộp box; báo AP tăng 6,8% (FCOS) tới 14,5% khi có tinh chỉnh."}],
        "ours": "Bộ cắt ô riêng: ô 640, chồng 0,2, mọi ô của một khung chạy trong **một lô** để TensorRT tận dụng GPU (SAHI chạy từng ô một). Gộp box giữa các ô.",
        "gain": "Cùng ý tưởng, đổi cách chạy cho thiết bị biên. So với SAHI trên VisDrone: nhỉnh hơn ở người dưới 8 px, kém hơn với người to.",
        "combines": ["thu_nho", "tensorrt"],
        "steps": [
            "Tính lưới ô 640 px chồng 20% phủ khung (sau khi đã thu nhỏ theo độ cao).",
            "Xếp mọi ô thành một lô, chạy mô hình một lần.",
            "Đưa box về toạ độ khung gốc, gộp box trùng ở mép ô.",
        ],
        "numbers": [
            {"text": "VisDrone val, người dưới 8 px: bộ cắt ô 0,153, SAHI 0,149", "doc": "docs/results/visdrone_tiled_vs_sahi.md"},
        ],
        "remember": "Cắt ô là ý tưởng của SAHI; phần của luận văn là chạy cả khung trong một lô và kết hợp với thu nhỏ theo độ cao.",
        "remember_doc": "",
        "files": ["edge/detector.py", "scripts/run_tiled.py"],
        "docs": ["docs/results/visdrone_tiled_vs_sahi.md"],
    },
    {
        "id": "thu_nho", "stage": "detect", "name": "Thu nhỏ khung theo độ cao bay", "group": "phat_hien", "status": "dang_dung",
        "papers": [
            {"cite": "Messmer, Kiefer, Zell 2022 (ICPR)", "idea": "Đổi cỡ ảnh theo độ cao để giữ GSD cố định; EfficientDet-D0, không cắt ô, không báo riêng vật rất nhỏ."},
            {"cite": "Ahmed, Pizarro 2025 (OCEANS)", "idea": "Tính độ phân giải đích từ độ cao để người chiếm khoảng 80 px², làm tròn về 6 mức rồi cắt ô SAHI; một lần chạy, không khoảng tin cậy."},
            {"cite": "Yu và cộng sự 2020, Scale Match", "idea": "Mô hình làm tốt nhất ở dải cỡ vật nó đã học."},
        ],
        "ours": "Hệ số s = max(1, px_dự_kiến / 10), px_dự_kiến = 0,5 m × f_px / độ cao, đọc độ cao từ telemetry **từng khung**, không bao giờ phóng to, làm trước khi cắt ô. Đích 10 px chọn theo dải mô hình chính làm tốt (đo ở V1).",
        "gain": "Không mới về ý tưởng (đã ghi rõ). Thêm: đưa vào pipeline thiết bị biên theo telemetry từng khung; đo cả độ chính xác theo nhóm cỡ lẫn số ô và thời gian; khoảng tin cậy theo video.",
        "combines": ["cat_o", "tinh_chinh", "tensorrt", "tan_so"],
        "steps": [
            "Đọc độ cao h của khung từ telemetry.",
            "Tính px dự kiến của người 0,5 m: 0,5 × f_px / h.",
            "s = max(1, px dự kiến / 10); thu nhỏ khung đi s lần.",
            "Cắt ô và phát hiện; nhân toạ độ box với s để về khung gốc.",
        ],
        "numbers": [
            {"text": "SeaDronesSee 4K, mô hình chính cắt ô: AP50 0,235 → 0,531", "doc": "docs/results/scale_by_altitude.md"},
            {"text": "Trên T4: số ô một khung 4K từ 32 xuống 6; FP16 trung vị 120,57 → 77,34 ms", "doc": "docs/results/rq2_t4.md"},
            {"text": "Mô hình chính nhận tốt 6–45 px vào mạng, kém từ 45 tới 181 px", "doc": "docs/results/size_threshold.md"},
        ],
        "remember": "Một phép tính từ độ cao vừa sửa điểm yếu người to (AP50 0,235 → 0,531) vừa giảm số ô 32 → 6.",
        "remember_doc": "docs/results/scale_by_altitude.md",
        "files": ["edge/detector.py", "edge/georef.py"],
        "docs": ["docs/results/scale_by_altitude.md", "docs/results/size_threshold.md", "docs/results/rq2_t4.md"],
    },
    {
        "id": "tan_so", "stage": "camera", "name": "Tần số xử lý theo độ cao", "group": "phat_hien", "status": "dang_dung",
        "papers": [{"cite": "Luật xác nhận M trên N của theo dõi radar (Blackman 1986)", "idea": "Cần đủ số lần thấy để tin một mục tiêu."}],
        "ours": "Tần số = số lần nhìn mong muốn × vận tốc / chiều dài vùng chụp, kẹp trong [0,5; 8] khung/giây: bay thấp xử lý dày, bay cao xử lý thưa.",
        "gain": "Đổi khung từ chỗ thừa (bay cao) sang chỗ thiếu (bay thấp) thay vì một tần số chung. Mới đo bằng mô phỏng.",
        "combines": ["xac_nhan", "thu_nho"],
        "steps": [
            "Tính chiều dài vùng chụp từ độ cao và góc nhìn.",
            "fps = min_views × vận tốc / chiều dài, kẹp [0,5; trần].",
            "Dãn cửa sổ đếm của bước xác nhận bằng thời gian một người nằm trong khung.",
        ],
        "numbers": [
            {"text": "Mô phỏng, 30 m: bỏ sót 0,033 so với 0,567 của 2 khung/giây cố định", "doc": "docs/results/rq3_adaptive.md"},
        ],
        "remember": "Kết quả mô phỏng, chưa có dữ liệu bay thật.",
        "remember_doc": "",
        "files": ["edge/sampler.py"],
        "docs": ["docs/results/rq3_adaptive.md"],
    },
    {
        "id": "tensorrt", "stage": "edge", "name": "Nén TensorRT FP16", "group": "bien", "status": "dang_dung",
        "papers": [{"cite": "NVIDIA 2026, TensorRT", "idea": "Biên dịch mô hình, hạ độ chính xác số (FP16, INT8) để chạy nhanh."}],
        "ours": "Xuất FP16 và INT8, đo trên T4 (không có Jetson); hiệu chỉnh hồ sơ thiết bị từ số đo để ước lượng Jetson. INT8 có thêm ngưỡng conf riêng (V11).",
        "gain": "Đo riêng theo nhóm cỡ người: INT8 nén độ tin cậy nên mất một nửa recall người dưới 8 px ở ngưỡng 0,25, điều thường không thấy khi chỉ báo AP.",
        "combines": ["cat_o", "thu_nho"],
        "steps": [
            "Xuất engine FP16 và INT8 trên T4.",
            "Đo thời gian từng chặng (thu nhỏ, cắt ô, suy luận), báo trung vị và p95.",
            "Chấm độ chính xác theo nhóm cỡ ở ngưỡng vận hành 0,25.",
        ],
        "numbers": [
            {"text": "FP16 nhanh hơn PyTorch 1,833–3,028 lần, độ chính xác gần như không đổi", "doc": "docs/results/rq2_t4.md"},
            {"text": "INT8: recall người dưới 8 px ở 0,25 giảm 0,217 → 0,108", "doc": "docs/results/rq2_t4.md"},
            {"text": "Ngưỡng riêng INT8 0,15: hiệu recall dưới 8 px so với PyTorch còn −0,033 thay vì −0,109", "doc": "docs/results/int8_conf.md"},
        ],
        "remember": "Chọn FP16. Thời gian Jetson chỉ là ước lượng, chưa cấu hình nào đạt 8 khung/giây.",
        "remember_doc": "",
        "files": ["scripts/run_rq2.py", "edge/device_sim.py", "tools/int8_conf.py"],
        "docs": ["docs/results/rq2_t4.md", "docs/results/int8_conf.md"],
    },
    {
        "id": "dinh_vi", "stage": "georef", "name": "Chiếu pixel lên mặt đất", "group": "he_thong", "status": "dang_dung",
        "papers": [{"cite": "Hartley, Zisserman 2004, mô hình camera lỗ kim", "idea": "Từ vị trí, độ cao, hướng camera suy ra điểm trên mặt đất."}],
        "ours": "Camera coi như nhìn thẳng xuống, mặt nước phẳng; gửi kèm mỗi cảnh báo một vùng tìm 95% (không phải vòng 1σ).",
        "gain": "Sai số hai chiều nên vòng 1σ chỉ chứa khoảng 39%; luận văn vẽ vùng 95% (2,448 lần σ).",
        "combines": ["xac_nhan"],
        "steps": [
            "Tâm box (pixel) → tia camera theo f_px.",
            "Xoay theo hướng bay, cắt mặt phẳng nước ở độ cao h.",
            "Cộng vị trí GPS của UAV; sai số theo GPS, độ cao, góc.",
        ],
        "numbers": [
            {"text": "Mô phỏng GPS σ 3 m: vòng 1σ chứa 0,278 số người, vùng 95% (2,448 lần) chứa 1,000", "doc": "docs/results/rq3_geoerr.md"},
        ],
        "remember": "Bản đồ vẽ vùng tìm 95%, không vẽ vòng 1σ.",
        "remember_doc": "",
        "files": ["edge/georef.py"],
        "docs": ["docs/results/rq3_geoerr.md"],
    },
    {
        "id": "xac_nhan", "stage": "confirm", "name": "Xác nhận bằng gom theo toạ độ mặt đất", "group": "he_thong", "status": "dang_dung",
        "papers": [
            {"cite": "Zhang và cộng sự 2022, ByteTrack (ECCV)", "idea": "Ghép box giữa hai khung theo độ chồng lấn trên ảnh (mốc so sánh)."},
            {"cite": "Aharon và cộng sự 2022, BoT-SORT", "idea": "Bù chuyển động camera ước lượng từ ảnh."},
            {"cite": "Blackman 1986, luật M trên N", "idea": "Xác nhận mục tiêu khi thấy đủ M lần trong N lần quét."},
        ],
        "ours": "Gom các lần thấy theo **toạ độ mặt đất** (đã chiếu ở bước định vị) thay vì theo ảnh; cảnh báo khi một người được thấy 3 lần trong 5 giây.",
        "gain": "ByteTrack giả định box hai khung chồng nhau, gãy khi chỉ xử lý 2 khung/giây. Gom theo mặt đất không cần chồng lấn trên ảnh; BoT-SORT bù chuyển động từ ảnh, luận văn dùng telemetry.",
        "combines": ["dinh_vi", "tan_so", "truyen"],
        "steps": [
            "Mỗi phát hiện → toạ độ mặt đất + bán kính sai số.",
            "Ghép vào cụm gần nhất trong bán kính; không có thì mở cụm mới.",
            "Cụm có ≥ 3 lần thấy trong 5 s → gửi cảnh báo.",
        ],
        "numbers": [
            {"text": "Video thật SeaDronesSee, 2 khung/giây: gom theo mặt đất xác nhận 12/19 người, ByteTrack 2/19", "doc": "docs/results/sds_mot_confirm.md"},
        ],
        "remember": "Đề xuất chính của hệ thống: 12/19 so với 2/19 ở 2 khung/giây. Còn nhiều cảnh báo nhầm ở 10 khung/giây.",
        "remember_doc": "docs/results/sds_mot_confirm.md",
        "files": ["edge/confirm.py"],
        "docs": ["docs/results/sds_mot_confirm.md", "docs/results/rq3_cmc_cause.md"],
    },
    {
        "id": "truyen", "stage": "send", "name": "Hàng đợi cảnh báo và thăm dò đường truyền", "group": "he_thong", "status": "dang_dung",
        "papers": [{"cite": "Mẫu outbox (Richardson)", "idea": "Ghi tin vào hàng đợi bền trước khi gửi, gửi lại tới khi được xác nhận."}],
        "ours": "Gửi toạ độ trước, ảnh cắt sau; cứ 2 s thử một gói nhỏ, đường truyền sống lại thì xả cả hàng đợi; trạm bỏ bản trùng theo mã.",
        "gain": "Gửi lại có chờ tăng dần làm cảnh báo nằm chờ tới 30 s sau khi có sóng; thăm dò cắt độ trễ đó.",
        "combines": ["xac_nhan"],
        "steps": [
            "Ghi cảnh báo vào SQLite trên UAV trước khi gửi.",
            "Gửi; lỗi thì chờ tăng dần.",
            "Thăm dò mỗi 2 s; thành công thì gửi ngay cả hàng đợi.",
        ],
        "numbers": [
            {"text": "Mô phỏng mất một nửa số gói: độ trễ lớn nhất 41,167 s → 8,333 s", "doc": "docs/results/rq3_network.md"},
        ],
        "remember": "Không mất cảnh báo nào trong mô phỏng mất gói và mất sóng.",
        "remember_doc": "",
        "files": ["edge/alerts.py", "sim/netem.py"],
        "docs": ["docs/results/rq3_network.md"],
    },
    {
        "id": "ghep_hai", "stage": "detect", "name": "Ghép hai mô hình theo cỡ người", "group": "tram", "status": "tuy_chon",
        "papers": [{"cite": "Singh, Davis 2018, SNIP", "idea": "Mỗi mô hình chỉ chịu trách nhiệm dải cỡ vật nó học tốt."}],
        "ours": "Box dưới 45 px vào mạng lấy từ mô hình chính, từ 45 px lấy từ mô hình gốc; bỏ box trùng giữa hai mô hình. Ngưỡng 45 chọn trên SeaDronesSee val, trùng mốc giao nhau đo ở V1.",
        "gain": "SNIP chọn dải cỡ khi huấn luyện; luận văn ghép hai mô hình có sẵn lúc suy luận, không huấn luyện lại. Đây là thay đổi đầu tiên tăng AP50 của mô hình chính trên tập lũ có ý nghĩa.",
        "combines": ["tinh_chinh", "gop_box", "chon_do_cao"],
        "steps": [
            "Chạy cả hai mô hình trên khung.",
            "Tính px vào mạng của từng box; giữ box mô hình chính < 45, mô hình gốc ≥ 45.",
            "Bỏ box chồng IoU > 0,5 với box conf cao hơn của mô hình kia.",
        ],
        "numbers": [
            {"text": "Tập lũ, chạy một lần: AP50 0,1482 → 0,1681, có ý nghĩa; người > 32 px +0,1048; vẫn dưới mô hình gốc 0,2688", "doc": "docs/results/size_ensemble.md"},
            {"text": "VisDrone test-dev: kém mô hình chính ở người > 32 px (−0,0218)", "doc": "docs/results/size_ensemble.md"},
        ],
        "remember": "Giúp khi người to nằm ngoài miền huấn luyện (lũ), không giúp trên VisDrone; tốn gấp đôi suy luận nên chỉ hợp ở trạm.",
        "remember_doc": "",
        "files": ["tools/size_ensemble.py"],
        "docs": ["docs/results/size_ensemble.md", "docs/results/size_threshold.md"],
    },
    {
        "id": "tta", "stage": "detect", "name": "Tăng cường lúc suy luận (lật + thêm lượt 1600)", "group": "tram", "status": "tuy_chon",
        "papers": [{"cite": "Ultralytics, augment=True", "idea": "Lật ngang và thu nhỏ 0,83, 0,67 rồi gộp."}],
        "ours": "Bốn biến thể cố định trước, chọn trên VisDrone val và SeaDronesSee val: lật ngang và thêm một lượt **phóng to** 1600 px. Bốn lượt gộp bằng NMS 0,7; sau đó (V13) chọn weighted NMS 0,55 thay thế, kiểm trên VisDrone test-dev và SeaDronesSee-MOT.",
        "gain": "TTA có sẵn thu nhỏ ảnh nên hại người nhỏ (−0,040 dưới 8 px); luận văn đổi sang phóng to, cho người nhỏ thêm pixel.",
        "combines": ["gop_box", "ghep_hai"],
        "steps": [
            "Dự đoán ảnh gốc 1280, ảnh lật, ảnh 1600, ảnh lật 1600.",
            "Đưa box ảnh lật về toạ độ gốc.",
            "Gộp bằng NMS không phân lớp, IoU 0,7 (bản đã chạy trên tập lũ).",
            "Bản tốt hơn (V13): gộp bằng weighted NMS IoU 0,55, toạ độ là trung bình có trọng số conf.",
        ],
        "numbers": [
            {"text": "VisDrone val, dưới 8 px: +0,040 AP50", "doc": "docs/results/tta.md"},
            {"text": "Tập lũ, chạy một lần: AP50 0,148 → 0,177; ở cùng precision recall chỉ +0,026", "doc": "docs/results/tta.md"},
            {"text": "Chậm: 89,47 so với 15,86 ms mỗi ảnh", "doc": "docs/results/tta.md"},
            {"text": "Gộp bốn lượt bằng weighted NMS 0,55 thay NMS 0,7: VisDrone test-dev +0,0159, SeaDronesSee-MOT +0,0221, có ý nghĩa; tập lũ không chạy lại", "doc": "docs/results/box_merge.md"},
        ],
        "remember": "Tăng AP50 tập lũ nhiều nhất trong các cách không huấn luyện lại, nhưng quá chậm cho UAV; đề xuất dùng ở trạm cho khung đã có cảnh báo, gộp bốn lượt bằng weighted NMS 0,55.",
        "remember_doc": "",
        "files": ["tools/run_tta.py"],
        "docs": ["docs/results/tta.md", "docs/results/box_merge.md"],
    },
    {
        "id": "gop_box", "stage": "detect", "name": "Cách gộp box: weighted NMS, WBF (V13)", "group": "tram", "status": "tuy_chon",
        "papers": [
            {"cite": "Solovyev và cộng sự 2021, WBF", "idea": "Trung bình có trọng số các box trùng thay vì giữ một box; hạ conf box chỉ một mô hình thấy."},
            {"cite": "Nghiên cứu 2026 về suy luận cắt ô (arXiv 2611.12657)", "idea": "Với YOLO bước gộp quyết định nhiều nhất; WBF hại ở cảnh đông người."},
        ],
        "ours": "So NMS, weighted NMS, WBF ở 4 mức IoU, chọn trên hai tập val, cho hai việc: hợp box hai mô hình (chọn weighted NMS 0,5, không bật) và gộp bốn lượt của TTA (chọn weighted NMS 0,55, đạt, dùng thay NMS 0,7).",
        "gain": "Kiểm lại WBF trên người nhỏ: đúng như bài 2026, WBF kém nhất trên VisDrone vì hạ conf người chỉ mô hình chính thấy.",
        "combines": ["ghep_hai", "tta"],
        "steps": [
            "Hợp box hai mô hình mỗi ảnh.",
            "Weighted NMS: cụm như NMS, toạ độ = trung bình có trọng số conf, conf = max.",
            "Giữ tối đa 1.000 box mỗi ảnh.",
        ],
        "numbers": [
            {"text": "SeaDronesSee-MOT: hơn mô hình chính +0,0973 có ý nghĩa (recall +0,2182, precision giảm), không hơn ghép 45 px có ý nghĩa (+0,067)", "doc": "docs/results/box_merge.md"},
            {"text": "VisDrone test-dev: kém ghép 45 px −0,0061 có ý nghĩa", "doc": "docs/results/box_merge.md"},
            {"text": "Gộp lượt TTA bằng weighted NMS 0,55 thay NMS 0,7: VisDrone test-dev +0,0159, dưới 8 px +0,0095, SeaDronesSee-MOT +0,0221, đều có ý nghĩa", "doc": "docs/results/box_merge.md"},
        ],
        "remember": "Hợp box hai mô hình không bật; gộp lượt TTA bằng weighted NMS 0,55 đạt (+0,0159 VisDrone test-dev, +0,0221 SeaDronesSee-MOT).",
        "remember_doc": "",
        "files": ["tools/box_merge.py"],
        "docs": ["docs/results/box_merge.md"],
    },
    {
        "id": "chon_do_cao", "stage": "detect", "name": "Chọn mô hình theo độ cao (V12)", "group": "tram", "status": "da_bo",
        "papers": [{"cite": "Singh, Davis 2018, SNIP; Messmer và cộng sự 2022", "idea": "Dải cỡ và độ cao quyết định mô hình nào hợp."}],
        "ours": "Một mô hình mỗi khung: cỡ người dự kiến từ độ cao ≥ 45 px thì dùng mô hình gốc, dưới thì mô hình chính.",
        "gain": "Bản rẻ của ghép hai mô hình (không tốn thêm suy luận). Trên SeaDronesSee-MOT không khác mô hình chính.",
        "combines": ["ghep_hai", "thu_nho"],
        "steps": ["Tính px dự kiến từ độ cao.", "≥ 45 px: mô hình gốc; còn lại: mô hình chính."],
        "numbers": [
            {"text": "AP50 không khác mô hình chính (−0,006), không khác ghép hai mô hình (−0,036); chỉ 0,150 số khung chọn mô hình gốc", "doc": "docs/results/size_select_altitude.md"},
        ],
        "remember": "Bay tìm kiếm thường đủ cao để quy tắc gần như luôn chọn mô hình chính.",
        "remember_doc": "",
        "files": ["tools/size_select_altitude.py"],
        "docs": ["docs/results/size_select_altitude.md"],
    },
    {
        "id": "mau_am", "stage": "detect", "name": "Mẫu âm từ khung lũ không người (V6)", "group": "huan_luyen", "status": "da_bo",
        "papers": [{"cite": "Khai thác mẫu âm, cách làm phổ biến trong phát hiện vật", "idea": "Thêm ảnh nền không có vật để giảm báo nhầm."}],
        "ours": "Khung từ 13 video lũ mới, học viên duyệt là không người, thêm vào dữ liệu; tinh chỉnh tiếp với lr nhỏ (lịch 2) so với nhánh đối chứng cùng lịch. Bốn video giữ riêng để đếm báo nhầm.",
        "gain": "Nhắm thẳng điểm yếu đo được trên tập lũ (precision 0,287). Lịch 1 (lr tự chọn kèm warmup) kéo mô hình xuống nên đổi sang lịch 2.",
        "combines": ["tinh_chinh", "khop_co"],
        "steps": [
            "Lấy 1 khung/giây, chia video train và giữ riêng.",
            "Duyệt tay: không người, có người, không rõ.",
            "Tinh chỉnh tiếp 10 epoch, AdamW lr 1e-4, không warmup.",
        ],
        "numbers": [
            {"text": "Lịch 1 kéo mAP50 val từ 0,782 xuống 0,766, bỏ", "doc": "docs/results/hard_negatives.md"},
            {"text": "Lịch 2 (lr 1e-4, không warmup): nhánh đối chứng cuối 0,77729, vẫn dưới 0,782, nên dừng theo quy tắc ghi trước", "doc": "docs/results/hard_negatives.md"},
        ],
        "remember": "Kết quả âm về cách tinh chỉnh tiếp: 10 epoch từ mô hình đã hội tụ không giữ được mAP50 val; mẫu âm phải đưa vào lần huấn luyện đầy đủ.",
        "remember_doc": "",
        "files": ["tools/flood_negatives.py", "tools/finetune.py"],
        "docs": ["docs/results/hard_negatives.md"],
    },
    {
        "id": "khop_co", "stage": "detect", "name": "Thu nhỏ người dưới nước khi huấn luyện (V19)", "group": "huan_luyen", "status": "da_bo",
        "papers": [
            {"cite": "Yu và cộng sự 2020, Scale Match", "idea": "Đổi phân bố cỡ vật của dữ liệu học cho khớp dữ liệu đích."},
            {"cite": "Singh, Davis 2018, SNIP", "idea": "Huấn luyện đúng dải cỡ sẽ gặp khi chạy."},
            {"cite": "Kisantal và cộng sự 2019", "idea": "Tăng mẫu vật nhỏ bằng tăng cường dữ liệu."},
        ],
        "ours": "Ghép lưới 2 × 2 và 3 × 3 ảnh AFO thu nhỏ vào khung 1920 × 1080, để người dưới nước vào mạng còn 5,2–14,7 px; tinh chỉnh tiếp theo lịch 2, so với nhánh đối chứng cùng lịch, cùng seed.",
        "gain": "Scale Match đổi cỡ toàn bộ dữ liệu học trước; luận văn chỉ bù đúng chỗ thiếu (người nhỏ trong nước), và phải ghép lưới vì Ultralytics phóng mọi ảnh về 1280.",
        "combines": ["tinh_chinh", "thu_nho", "mau_am"],
        "steps": [
            "Chọn k² ảnh AFO khác nhau (seed cố định).",
            "Thu nhỏ mỗi ảnh về một ô bằng INTER_AREA, ghép thành khung.",
            "Đổi nhãn theo ô, bỏ nhãn dưới 2 px vào mạng.",
            "Tinh chỉnh tiếp, kiểm trên SeaDronesSee val ở cấu hình cuối.",
        ],
        "numbers": [
            {"text": "AFO train trước khi ghép: người vào mạng 14,7–35,7 px; sau khi ghép: 5,2–14,7 px", "doc": "docs/results/scale_match.md"},
            {"text": "Kiểm cơ chế, AFO test ghép lưới: AP50 dưới 8 px 0,0489 → 0,3636", "doc": "docs/results/scale_match.md"},
            {"text": "Kiểm chính, SeaDronesSee val cấu hình cuối: AP50 0,5071 → 0,4907 (−0,0165, không có ý nghĩa)", "doc": "docs/results/scale_match.md"},
            {"text": "AFO test: AP50 0,6433 → 0,627 (−0,0162, thấp hơn có ý nghĩa); VisDrone test-dev dưới 8 px +0,0039", "doc": "docs/results/scale_match.md"},
        ],
        "remember": "Không đạt quy tắc ghi trước: học được người nhỏ trên ảnh ghép (0,0489 → 0,3636) nhưng không chuyển sang người nhỏ thật (SeaDronesSee −0,0165, không có ý nghĩa).",
        "remember_doc": "docs/results/scale_match.md",
        "files": ["tools/scale_match.py"],
        "docs": ["docs/results/scale_match.md"],
    },
    {
        "id": "p2", "stage": "detect", "name": "Đầu phát hiện P2 (stride 4)", "group": "huan_luyen", "status": "da_bo",
        "papers": [{"cite": "Lin và cộng sự 2017, FPN", "idea": "Phát hiện ở nhiều tầng; tầng mịn cho vật nhỏ."}],
        "ours": "Thêm đầu P2 vào YOLO26s, huấn luyện như mô hình chính.",
        "gain": "Không đáng: thêm rất ít cho người dưới 8 px mà kém người to và chậm hơn.",
        "combines": [],
        "steps": ["Thêm đầu stride 4.", "Huấn luyện cùng dữ liệu.", "So theo nhóm cỡ."],
        "numbers": [{"text": "Người dưới 8 px: chỉ +0,012 AP50", "doc": "docs/results/E3.md"}],
        "remember": "Đổi kiến trúc không phải đòn bẩy; dữ liệu và cỡ người vào mạng mới là đòn bẩy.",
        "remember_doc": "",
        "files": ["configs/experiments/E3_s0.yaml"],
        "docs": ["docs/results/E3.md"],
    },
    {
        "id": "tang_sang", "stage": "detect", "name": "Tăng sáng, tăng tương phản (V3)", "group": "phat_hien", "status": "da_bo",
        "papers": [
            {"cite": "Zuiderveld 1994, CLAHE", "idea": "Cân bằng histogram thích nghi từng vùng."},
            {"cite": "Liu và cộng sự 2022, IA-YOLO", "idea": "Tăng cường ảnh học được cho điều kiện xấu."},
        ],
        "ours": "CLAHE và gamma cho cả khung, chọn tham số trên VisDrone val và SeaDronesSee val.",
        "gain": "Không thêm pixel cho người nhỏ; CLAHE còn làm giảm recall.",
        "combines": [],
        "steps": ["Tăng sáng cả khung.", "Phát hiện như thường.", "So recall theo nhóm cỡ và độ sáng."],
        "numbers": [{"text": "CLAHE làm giảm recall dưới 8 px trên VisDrone val 0,028–0,085", "doc": "docs/results/enhance.md"}],
        "remember": "Người ở vùng tối khó hơn, nhưng tăng sáng không cứu được.",
        "remember_doc": "",
        "files": ["tools/enhance_images.py"],
        "docs": ["docs/results/enhance.md"],
    },
    {
        "id": "gop_khung", "stage": "confirm", "name": "Gộp phát hiện qua nhiều khung (V5)", "group": "he_thong", "status": "da_bo",
        "papers": [{"cite": "Wang và cộng sự 2025, MIDD-TD; ByteTrack", "idea": "Dùng nhiều khung để cứu phát hiện yếu."}],
        "ours": "Gộp box của k khung quá khứ theo khoảng cách tâm, điểm trung bình trên cửa sổ; k = 2 chọn trên đoạn train.",
        "gain": "Không tăng recall: người bị sót thường bị sót liên tục.",
        "combines": [],
        "steps": ["Giữ box k khung trước.", "Ghép theo khoảng cách tâm.", "Điểm = trung bình trên cửa sổ."],
        "numbers": [{"text": "Chỉ 0,162 lượt sót có người đó được thấy ở khung trước; recall ở cùng precision giảm 0,030", "doc": "docs/results/temporal_fusion.md"}],
        "remember": "Bỏ sót có tính dai dẳng, nên gộp thời gian không thay được mô hình tốt hơn.",
        "remember_doc": "",
        "files": ["tools/temporal_fusion.py"],
        "docs": ["docs/results/temporal_fusion.md"],
    },
    {
        "id": "du_lieu_sar", "stage": "detect", "name": "Thêm dữ liệu tìm kiếm cứu nạn (V16)", "group": "huan_luyen", "status": "ung_vien",
        "papers": [
            {"cite": "Božić-Štulić và cộng sự 2019, HERIDAL (IJCV)", "idea": "Ảnh drone vùng rừng núi Địa Trung Hải, người nhỏ, cho tìm người mất tích."},
            {"cite": "Broyles và cộng sự 2022, WiSARD (IROS)", "idea": "Ảnh màu và ảnh nhiệt từ drone ở vùng hoang dã, nhiều địa hình, mùa, độ cao 20–120 m."},
        ],
        "ours": "Lấy mẫu có kiểm soát 1.000 ảnh (500 mỗi bộ): chỉ ảnh có cạnh ngắn trung vị của người vào mạng tới 32 px, chia đều theo chuyến bay; bỏ ảnh trùng, ảnh nhiệt, box nằm ngoài ảnh. Tinh chỉnh tiếp so với nhánh đối chứng cùng lịch.",
        "gain": "Khác V15 và V19 (người tạo bằng máy): người thật trong cảnh thiên nhiên thật; lấy mẫu theo cỡ để tránh lỗi của C2A (người to làm hại người nhỏ).",
        "combines": ["tinh_chinh", "dan_nguoi", "khop_co"],
        "steps": [
            "Đổi nhãn HERIDAL (VOC) và WiSARD (YOLO) sang YOLO, cắt box vào khung.",
            "Giữ riêng phần test HERIDAL và 20% chuyến bay WiSARD.",
            "Lấy mẫu người nhỏ, chia đều theo chuyến bay; tinh chỉnh tiếp 10 epoch.",
        ],
        "numbers": [
            {"text": "Ảnh tìm kiếm cứu nạn giữ riêng: AP50 0,1619 → 0,3618 (có ý nghĩa)", "doc": "docs/results/sar_data.md"},
            {"text": "Báo nhầm trên 156 khung lũ không người: 0,083 → 0,167 box mỗi khung (không có ý nghĩa, khoảng tin cậy chạm 0)", "doc": "docs/results/sar_data.md"},
            {"text": "SeaDronesSee val +0,0405, VisDrone test-dev dưới 8 px +0,0005 (không kém); AFO test +0,0178", "doc": "docs/results/sar_data.md"},
        ],
        "remember": "Cải tiến dữ liệu duy nhất đạt quy tắc ghi trước; là ứng viên, cần ba seed và tập lũ mới mới thay được mô hình chính.",
        "remember_doc": "docs/results/sar_data.md",
        "files": ["tools/sar_data.py"],
        "docs": ["docs/results/sar_data.md"],
    },
    {
        "id": "dan_nguoi", "stage": "detect", "name": "Dán người nhỏ lên nền lũ (V15)", "group": "huan_luyen", "status": "da_bo",
        "papers": [
            {"cite": "Kisantal và cộng sự 2019", "idea": "Cắt dán vật nhỏ tăng AP vật nhỏ; dán vài lần mỗi ảnh tốt hơn dán nhiều."},
            {"cite": "Dwibedi và cộng sự 2017, Cut, Paste and Learn", "idea": "Trộn nhiều cách hoà biên để mô hình không học dấu vết dán."},
        ],
        "ours": "Cắt người VisDrone và AFO train, dán 2–6 người mỗi ảnh ở 6–24 px vào mạng lên khung lũ thật đã duyệt không người (mặt nạ elip, hoà Gauss hoặc Poisson); 1.000 ảnh, tinh chỉnh tiếp so với nhánh đối chứng cùng lịch.",
        "gain": "Không có tập công khai nào có người nhỏ trên cảnh lũ; dán lên nền lũ thật thay vì thu nhỏ ảnh như V19. Kiểm thêm báo nhầm trên khung lũ giữ riêng không người.",
        "combines": ["tinh_chinh", "mau_am", "khop_co"],
        "steps": [
            "Học viên duyệt khung lũ: chỉ giữ khung không người.",
            "Cắt người nguồn, thu nhỏ về 6–24 px vào mạng, dán không chồng nhau.",
            "Tinh chỉnh tiếp 10 epoch; kiểm trên ảnh dán kiểm tra, khung lũ không người, SeaDronesSee, VisDrone, AFO.",
        ],
        "numbers": [
            {"text": "Ảnh dán kiểm tra: AP50 0,1236 → 0,5926 (cùng cách dán, có thể chỉ học dấu vết dán)", "doc": "docs/results/copy_paste.md"},
            {"text": "Báo nhầm trên 156 khung lũ không người: 0,083 → 0,288 box mỗi khung (cao hơn có ý nghĩa)", "doc": "docs/results/copy_paste.md"},
            {"text": "VisDrone test-dev dưới 8 px: −0,0142 so với E2c (thấp hơn có ý nghĩa)", "doc": "docs/results/copy_paste.md"},
        ],
        "remember": "Không đạt quy tắc ghi trước: tăng mạnh trên ảnh dán nhưng báo nhầm trên cảnh lũ thật tăng từ 0,083 lên 0,288 box mỗi khung.",
        "remember_doc": "docs/results/copy_paste.md",
        "files": ["tools/copy_paste.py"],
        "docs": ["docs/results/copy_paste.md"],
    },
    {
        "id": "xem_lai", "stage": "ground", "name": "Trạm xem lại ảnh cắt của cảnh báo (V17)", "group": "tram", "status": "da_bo",
        "papers": [{"cite": "Cascade, kiểm tra hai tầng (Viola, Jones 2001)", "idea": "Tầng sau chậm hơn nhưng kỹ hơn, chỉ xem lại những gì tầng đầu báo."}],
        "ours": "Dựng lại đúng ảnh cắt 256 × 256 trạm nhận kèm mỗi cảnh báo, chạy mô hình có sẵn ở imgsz 640; không có box người conf ≥ 0,25 khớp box cảnh báo thì đánh dấu \"cần xem lại\". Ngưỡng cố định trước, đánh giá ngoài pipeline.",
        "gain": "Tầng sau chỉ có ảnh cắt và là mô hình có sẵn, không huấn luyện cho ảnh cắt; mô hình gốc loại phần lớn cảnh báo nhầm nhưng mất người ở đoạn bay cao.",
        "combines": ["xac_nhan", "ghep_hai"],
        "steps": [
            "Dựng ảnh cắt bằng chính hàm UAV dùng để gửi (tâm box, dời vào trong nếu sát mép, JPEG 80).",
            "Đổi box cảnh báo sang toạ độ ảnh cắt.",
            "Chạy mô hình trên ảnh cắt, lấy conf cao nhất của box người khớp box cảnh báo (IoU ≥ 0,3 hoặc tâm nằm trong).",
            "Giữ cảnh báo nếu conf ≥ τ; đếm lại số người được cảnh báo bằng hàm chấm có sẵn.",
        ],
        "numbers": [
            {"text": "Mô hình gốc: loại 51/60 cảnh báo nhầm, 26/68 cảnh báo đúng; số người được cảnh báo 33 → 23", "doc": "docs/results/alert_verify.md"},
            {"text": "v21 ở 2 khung/giây: loại 11/13 cảnh báo nhầm, giữ đủ 12 người", "doc": "docs/results/alert_verify.md"},
            {"text": "Mô hình chính trên ảnh cắt phóng to: loại 65/68 cảnh báo đúng", "doc": "docs/results/alert_verify.md"},
        ],
        "remember": "Lọc ở trạm loại 51/60 cảnh báo nhầm nhưng làm mất người (33 → 23); với cứu hộ, mất người tệ hơn, nên không bật.",
        "remember_doc": "docs/results/alert_verify.md",
        "files": ["tools/alert_verify.py"],
        "docs": ["docs/results/alert_verify.md", "docs/results/sds_mot_confirm.md"],
    },
]

REMEMBER: list[dict[str, Any]] = [
    {"group": "Luận điểm", "items": [
        {"text": "Luận văn không đề xuất kiến trúc mới. Nó dựng chuỗi phát hiện nhận biết cỡ người (thu nhỏ theo độ cao trước khi cắt ô, mỗi mô hình cho một dải cỡ) và hệ thống quanh nó.", "doc": ""},
        {"text": "Đòn bẩy lớn nhất là dữ liệu đúng miền và đưa người vào mạng đúng cỡ mô hình học tốt, không phải đổi mạng (P2 chỉ +0,012).", "doc": "docs/results/E3.md"},
        {"text": "Xác nhận theo toạ độ mặt đất là đề xuất chính của hệ thống: 12/19 so với 2/19 của ByteTrack ở 2 khung/giây.", "doc": "docs/results/sds_mot_confirm.md"},
    ]},
    {"group": "Số phải thuộc", "items": [
        {"text": "Tinh chỉnh: VisDrone val người dưới 8 px 0,167 → 0,554.", "doc": "docs/results/visdrone_E2.md"},
        {"text": "Thêm AFO: AFO test 0,103 → 0,568.", "doc": "docs/results/E2c.md"},
        {"text": "Thu nhỏ theo độ cao: SeaDronesSee 4K 0,235 → 0,531.", "doc": "docs/results/scale_by_altitude.md"},
        {"text": "Tập lũ đã khoá: 188 khung, 509 người; mô hình chính 0,148, mô hình gốc 0,269.", "doc": "docs/results/flood.md"},
        {"text": "Ghép hai mô hình trên tập lũ: AP50 0,1482 → 0,1681.", "doc": "docs/results/size_ensemble.md"},
        {"text": "TTA (lật + lượt 1600) trên tập lũ: AP50 0,148 → 0,177, nhưng chậm 89,47 so với 15,86 ms.", "doc": "docs/results/tta.md"},
        {"text": "Gộp bốn lượt TTA bằng weighted NMS 0,55: VisDrone test-dev +0,0159, SeaDronesSee-MOT +0,0221.", "doc": "docs/results/box_merge.md"},
        {"text": "Thêm 1.000 ảnh tìm kiếm cứu nạn (V16): ảnh giữ riêng AP50 0,1619 → 0,3618; ứng viên, một seed.", "doc": "docs/results/sar_data.md"},
        {"text": "TensorRT FP16 nhanh hơn PyTorch 1,833–3,028 lần trên T4.", "doc": "docs/results/rq2_t4.md"},
    ]},
    {"group": "Giới hạn phải tự nói trước", "items": [
        {"text": "Trên ảnh lũ mô hình chính báo nhầm nhiều: precision 0,287 so với 0,615 của mô hình gốc.", "doc": "docs/results/flood.md"},
        {"text": "Không có Jetson: tốc độ đo trên T4, số Jetson là ước lượng; chưa cấu hình nào đạt 8 khung/giây.", "doc": ""},
        {"text": "Tập lũ nhỏ (9 nguồn) và đã dùng cho nhiều cấu hình sau khi khoá; mỗi cấu hình chạy một lần, tham số chọn trên tập khác.", "doc": ""},
        {"text": "Thu nhỏ theo độ cao không mới về ý tưởng (Messmer 2022, Ahmed 2025); phần của luận văn là đưa vào pipeline biên theo telemetry và đo theo cỡ.", "doc": ""},
        {"text": "Tần số theo độ cao, mạng, vùng tìm 95% là kết quả mô phỏng.", "doc": ""},
    ]},
    {"group": "Quy tắc đo (hội đồng hay hỏi)", "items": [
        {"text": "Tập lũ khoá bằng mã băm trước khi chạy mô hình nào; không sửa nhãn sau khi thấy điểm.", "doc": ""},
        {"text": "Mọi so sánh dùng bootstrap cặp 1.000 lần lấy mẫu theo video, ở IoU 0,5 và 0,3.", "doc": ""},
        {"text": "AP tính ở conf 0,001; recall và precision vận hành ở conf 0,25; nhóm cỡ theo cạnh ngắn <8, 8–16, 16–32, >32 px.", "doc": ""},
        {"text": "Thí nghiệm mới ghi quy tắc quyết định và commit trước khi chạy; kết quả âm ghi như kết quả dương.", "doc": ""},
    ]},
]

# Bảng 7.15 của quyển: mọi kỹ thuật đã thử cho người nhỏ ngoài mô hình chính. "helps" là ba cách giúp.
TRIED: list[dict[str, Any]] = [
    {"id": "p2", "where": "UAV", "result": "+0,012 AP50 dưới 8 px, rất nhỏ so với mức tăng nhờ dữ liệu", "decision": "Không dùng", "helps": False, "doc": "docs/results/E3.md"},
    {"id": "tang_sang", "where": "UAV", "result": "CLAHE: recall dưới 8 px giảm tới 0,085; gamma 0,8 không đổi gì có ý nghĩa trên tập lũ", "decision": "Không dùng", "helps": False, "doc": "docs/results/enhance.md"},
    {"id": "ghep_hai", "where": "Trạm", "result": "Tập lũ 0,1482 → 0,1681, có ý nghĩa; mô hình gốc 0,2688", "decision": "Tuỳ chọn", "helps": True, "doc": "docs/results/size_ensemble.md"},
    {"id": "tta", "where": "Trạm", "result": "Tập lũ 0,148 → 0,177, có ý nghĩa; 89,47 so với 15,86 ms mỗi ảnh", "decision": "Tuỳ chọn", "helps": True, "doc": "docs/results/tta.md"},
    {"id": "gop_box", "where": "Trạm", "label": "Gộp bốn lượt TTA bằng weighted NMS 0,55", "result": "VisDrone test-dev +0,0159, SeaDronesSee-MOT +0,0221, có ý nghĩa", "decision": "Dùng kèm TTA", "helps": True, "doc": "docs/results/box_merge.md"},
    {"id": "chon_do_cao", "where": "UAV", "result": "−0,006 so với mô hình chính, không có ý nghĩa", "decision": "Không dùng", "helps": False, "doc": "docs/results/size_select_altitude.md"},
    {"id": "gop_box", "where": "Trạm", "label": "Hợp box hai mô hình (weighted NMS, WBF)", "result": "+0,067 so với ghép theo cỡ, không có ý nghĩa; VisDrone test-dev −0,0061, có ý nghĩa", "decision": "Không dùng", "helps": False, "doc": "docs/results/box_merge.md"},
    {"id": "gop_khung", "where": "UAV", "result": "Recall ở cùng precision −0,030; chỉ 0,162 lần sót đã được thấy ở khung trước", "decision": "Không dùng", "helps": False, "doc": "docs/results/temporal_fusion.md"},
    {"id": "khop_co", "where": "Huấn luyện", "result": "−0,0165 so với nhánh đối chứng, không có ý nghĩa", "decision": "Không dùng", "helps": False, "doc": "docs/results/scale_match.md"},
    {"id": "dan_nguoi", "where": "Huấn luyện", "result": "Báo nhầm trên khung lũ không người 0,083 → 0,288 box mỗi khung, có ý nghĩa", "decision": "Không dùng", "helps": False, "doc": "docs/results/copy_paste.md"},
    {"id": "du_lieu_sar", "where": "Huấn luyện", "result": "Ảnh tìm kiếm cứu nạn giữ riêng 0,1619 → 0,3618, có ý nghĩa; báo nhầm trên khung lũ không tăng có ý nghĩa", "decision": "Ứng viên (một seed)", "helps": True, "doc": "docs/results/sar_data.md"},
    {"id": "xem_lai", "where": "Trạm", "result": "Loại 51/60 cảnh báo nhầm nhưng mất 26/68 cảnh báo đúng", "decision": "Không dùng", "helps": False, "doc": "docs/results/alert_verify.md"},
]

NUM_RE = re.compile(r"\d+,\d+|\d+/\d+")


def numbers_in(text: str) -> list[str]:
    """Số thập phân dấu phẩy (0,531) và tỉ số (12/19) trong một câu."""
    return NUM_RE.findall(text)


def missing_numbers() -> list[tuple[str, str, str]]:
    """(file, số, câu) cho mọi số không đọc được trong file nguồn ghi cạnh nó; rỗng là khớp hết."""
    out = []
    pairs = [(n["text"], n["doc"]) for t in TECHNIQUES for n in t["numbers"]]
    pairs += [(t["remember"], t["remember_doc"]) for t in TECHNIQUES if t["remember_doc"]]
    pairs += [(i["text"], i["doc"]) for g in REMEMBER for i in g["items"] if i["doc"]]
    pairs += [(r["result"], r["doc"]) for r in TRIED]
    for text, doc in pairs:
        source = (ROOT / doc).read_text(encoding="utf-8")
        out += [(doc, n, text) for n in numbers_in(text) if n not in source]
    # Câu "cải thiện gì so với paper" đọc trong mọi file nguồn của kỹ thuật đó.
    for t in TECHNIQUES:
        docs = set(t["docs"]) | {n["doc"] for n in t["numbers"]}
        source = "\n".join((ROOT / d).read_text(encoding="utf-8") for d in docs)
        out += [(" ".join(sorted(docs)), n, t["gain"]) for n in numbers_in(t["gain"]) if n not in source]
    return out


def techniques() -> dict[str, Any]:
    """Dữ liệu cho giao diện."""
    return {"techniques": TECHNIQUES, "status": STATUS, "groups": GROUPS, "chain": CHAIN, "remember": REMEMBER, "tried": TRIED}
