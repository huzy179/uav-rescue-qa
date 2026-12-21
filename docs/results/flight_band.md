# Dải bay theo vật cản (việc V7)

Trả lời góp ý "đề xuất tầm bay để vượt các vật cản hay gặp". Dải bay là khoảng độ cao vừa vượt vật cản, vừa giữ người trong dải mô hình nhận tốt, vừa dưới trần quy định. Đây là **phép tính** từ kết quả đo (`size_threshold.md`) và công thức của pipeline, chưa kiểm bằng chuyến bay thật.

## Cách tính

- `tools/flight_band.py --config configs/flight_band.yaml`, kết quả ở `runs/flight_band/flight_band.csv`.
- **Dải nhận tốt theo px vào mạng** đọc từ `runs/size_threshold/size_threshold.csv` (SeaDronesSee, quy tắc recall ≥ 0,5): cận dưới nhóm "tốt" nhỏ nhất, cận trên nhóm "tốt" lớn nhất. Mô hình chính: cắt ô 6–45 px, toàn ảnh 8–45 px (toàn ảnh có nhóm 16–32 px chỉ "kém", nhiễu theo video, xem `size_threshold.md`). Mô hình gốc: cắt ô 45–256 px, toàn ảnh 23–128 px.
- px vào mạng ở độ cao h = cỡ người × f / h × r, góc nhìn chéo 82°, r = 1280 / cạnh dài khi chạy toàn ảnh, r = 1 khi cắt ô (cùng công thức với `tools/flight_rule.py`; ngưỡng 8 px toàn ảnh cho đúng 52,8 m như `flood_by_video.md`).
- **Cận dưới dải bay** = max(vật cản cao nhất + khoảng an toàn, độ cao mà người không quá to); **cận trên** = min(độ cao mà người còn đủ to, trần). Cắt ô có thu nhỏ theo độ cao đưa người to về cỡ đích, nên không có cận "quá to".
- **Đầu vào có nguồn** (`configs/flight_band.yaml`, `runs/flight_band/obstacles.csv`):
  - cột điện bê tông ly tâm lưới phân phối: 14 m (TCVN 5846:1994: cột đúc liền dưới 14 m, cột từ 14 m là loại nối; đây là chiều dài cột, phần trên mặt đất thấp hơn);
  - cột truyền tải 500 kV mạch kép: 66 m (cận trên của 46–66 m, tài liệu của CPUC, California; số của Mỹ, chỉ tham khảo);
  - trần 120 m: giới hạn chung của EASA nhóm "open"; ở Hà Nội bay dưới 120 m phải được Bộ Tư lệnh Thủ đô cấp phép. Chưa xác nhận trần quốc gia trong Nghị định 288/2025/NĐ-CP.
  - nhà dân nhiều tầng: 25 m. TCVN 13967:2024 (Nhà ở riêng lẻ, Bộ KH&CN công bố) mục 1.3 lấy ngưỡng "chiều cao dưới 7 tầng (hoặc có chiều cao PCCC dưới 25 m)" cho phần yêu cầu phòng cháy của nhà ở riêng lẻ; lấy cận trên này, không phải chiều cao điển hình. Chiều cao tầng nhà liền kề 3,9 m, 3,6 m, 3,3 m chỉ có ở phụ lục quy định kiến trúc tỉnh Lai Châu (tham khảo);
  - cây cao ven đường, trong làng: 15 m. Quyết định 30/2015/QĐ-UBND tỉnh Bến Tre, Điều 2 khoản 6–8: tiểu mộc cao trưởng thành 2–10 m, trung mộc 10–15 m, đại mộc trên 15 m (không có cận trên); lấy cận trên của trung mộc, cây đại mộc có thể cao hơn. Quyết định đã được sửa bởi 11/2022/QĐ-UBND, chưa đọc bản sửa. Thông tư 20/2005/TT-BXD chia ba loại theo chiều cao trưởng thành nhưng để địa phương định số.
- **Khoảng an toàn 10 m trên vật cản là giả định**, chưa có quy định làm nguồn.

## Dải bay của mô hình chính

Người 0,5 m là giả định của pipeline; box nhãn SeaDronesSee lớn hơn khoảng 1,8–2,6 lần (`person_px_check.md`), nên cột người 1,0 m gần với cỡ box đo được hơn. Số đọc từ `flight_band.csv`.

| Camera | Cách chạy | Người | Người quá to dưới | Người đủ to tới | Không vật cản | Cột điện phân phối (14 m) | Cây (15 m) | Nhà dân (25 m) | Cột 500 kV (66 m) |
|---|---|---|---|---|---|---|---|---|---|
| 4K | Toàn ảnh 1280 | 0,5 m | 9,4 m | 52,8 m | 9,4–52,8 m | 24,0–52,8 m | 25,0–52,8 m | 35,0–52,8 m | **không có dải** |
| 4K | Toàn ảnh 1280 | 1,0 m | 18,8 m | 105,6 m | 18,8–105,6 m | 24,0–105,6 m | 25,0–105,6 m | 35,0–105,6 m | 76,0–105,6 m |
| 4K | Cắt ô 1:1 | 0,5 m | 28,2 m | 211,2 m | 28,2–120,0 m | 28,2–120,0 m | 28,2–120,0 m | 35,0–120,0 m | 76,0–120,0 m |
| 4K | Cắt ô 1:1 | 1,0 m | 56,3 m | 422,4 m | 56,3–120,0 m | 56,3–120,0 m | 56,3–120,0 m | 56,3–120,0 m | 76,0–120,0 m |
| 4K | Cắt ô, thu nhỏ theo độ cao | 0,5 m | — | 211,2 m | 0,0–120,0 m | 24,0–120,0 m | 25,0–120,0 m | 35,0–120,0 m | 76,0–120,0 m |
| 1080p | Toàn ảnh 1280 | 0,5 m | 9,4 m | 52,8 m | 9,4–52,8 m | 24,0–52,8 m | 25,0–52,8 m | 35,0–52,8 m | **không có dải** |
| 1080p | Cắt ô 1:1 | 0,5 m | 14,1 m | 105,6 m | 14,1–105,6 m | 24,0–105,6 m | 25,0–105,6 m | 35,0–105,6 m | 76,0–105,6 m |
| 1080p | Cắt ô, thu nhỏ theo độ cao | 0,5 m | — | 105,6 m | 0,0–105,6 m | 24,0–105,6 m | 25,0–105,6 m | 35,0–105,6 m | 76,0–105,6 m |

Mô hình gốc có dải hẹp và thấp hơn hẳn (người cần ≥ 23 px vào mạng khi chạy toàn ảnh): 4K toàn ảnh, người 0,5 m, chỉ tới 18,4 m; cắt ô tới 28,2 m. Không cấu hình nào của mô hình gốc có dải bay qua cột 500 kV, và với người 0,5 m cũng không qua được cột điện phân phối khi chạy toàn ảnh (`flight_band.csv`).

## Nhận xét

1. **Đề xuất cho cấu hình của hệ thống (4K, cắt ô, thu nhỏ theo độ cao, mô hình chính): bay 24–120 m ở vùng có lưới điện phân phối, 25–120 m khi có cây, 35–120 m khi có nhà dân, 76–120 m khi có đường dây 500 kV**, với người 0,5 m và khoảng an toàn giả định 10 m. Trong dải này người luôn đủ to (tới 211,2 m) và không bao giờ quá to (thu nhỏ theo độ cao). Cận trên do trần 120 m quyết định, không phải do mô hình.
2. **Chạy toàn ảnh làm dải bay hẹp nhất:** người 0,5 m chỉ đủ to tới 52,8 m với mọi camera, nên **không vượt được đường dây 500 kV** (cận dưới 76,0 m). Đây là thêm một lý do để cắt ô trên ảnh độ phân giải cao.
3. **Cắt ô không thu nhỏ có một cận dưới do mô hình:** trên 4K, dưới 28,2 m người 0,5 m vượt 45 px, mô hình chính nhận kém (`size_threshold.md`). Bay thấp không phải lúc nào cũng tốt hơn; thu nhỏ theo độ cao gỡ được ràng buộc này.
4. **Camera 1080p cắt ô** cho dải hẹp hơn 4K (người đủ to tới 105,6 m thay vì 211,2 m), nhưng vẫn qua được đường dây 500 kV với trần 120 m.
5. **Mô hình gốc không hợp để bay cao:** cần người to nên dải bay của nó nằm dưới vật cản thường gặp. Điều này khớp với việc ghép hai mô hình (`size_ensemble.md`): mô hình gốc chỉ giúp khi bay thấp, người to.

## Giới hạn

- Nhà dân 25 m là ngưỡng áp dụng điều khoản phòng cháy của TCVN 13967:2024, không phải chiều cao đo được; nhà cao tầng (chung cư) không tính. Cây 15 m là cận trên của trung mộc theo quy định một tỉnh; cây đại mộc có thể cao hơn.
- Chiều dài cột điện không phải chiều cao trên mặt đất; cột 500 kV là số của Mỹ.
- Khoảng an toàn 10 m là giả định; trần 120 m chưa xác nhận là quy định quốc gia của Việt Nam.
- Dải nhận tốt đo trên SeaDronesSee (biển); trên ảnh lũ dải tốt nhất của mô hình chính là 11–32 px (`flood_by_video.md`), hẹp hơn.
- Giả định camera nhìn thẳng xuống, mặt nước phẳng, góc nhìn 82°; người cỡ 0,5 m hoặc 1,0 m.
- Chưa tính thời gian người nằm trong khung và số khung xử lý được: bay thấp thì vùng quét hẹp và người qua khung nhanh hơn (`rq3_altitude.md`, `rq3_adaptive.md`).

## Tái lập

Chạy trên CPU (WSL), commit trong `runs/flight_band/run_config.json`.

```bash
.venv/bin/python tools/flight_band.py --config configs/flight_band.yaml
```

Nguồn đầu vào: TCVN 5846:1994 (thuvienphapluat.vn); CPUC, Transmission Structures Fact Sheet (ia.cpuc.ca.gov); EASA, FAQ nhóm "open" và Drones Class 0: height limit of 120 m (easa.europa.eu); Báo Văn hoá, "Hà Nội: Hoạt động của UAV có độ cao dưới 120m phải được Bộ Tư lệnh Thủ đô cấp phép".
