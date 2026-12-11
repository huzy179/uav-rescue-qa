---
paths:
  - "docs/thesis/**"
  - "docs/luan_van/**"
  - "tools/build_thesis.py"
  - "tools/check_thesis_numbers.py"
  - "tools/thesis_figures.py"
  - "configs/thesis.yaml"
---

# Quyển luận văn

Kế hoạch, cấu trúc tám chương và lịch ở `docs/KE_HOACH_QUYEN.md`; dàn ý và nguồn của từng mục ở `docs/DAN_Y_LUAN_VAN.md`.

## Bản nào là bản chính

- Quyển viết **tiếng Anh** trong `docs/thesis/` (quyết định #21). Từ 4/12 đây là bản chính: sửa nội dung ở đây trước. Nháp tiếng Việt `docs/luan_van/` chỉ sửa theo khi người dùng cần cho slide hay hỏi đáp.
- Thuật ngữ theo cột "Tiếng Anh" của `docs/THUAT_NGU.md`; mã thí nghiệm (E2c, RQ2) luôn kèm tên mô tả, không đứng trơn.

## Số liệu

- Mọi số chép từ `docs/results/` (hoặc CSV trong `runs/` mà file đó trỏ tới), **dấu chấm thập phân**, không làm tròn lại, không tự tính hiệu hay tỉ lệ.
- Sau mỗi lần sửa: `.venv/bin/python tools/check_thesis_numbers.py`; phải báo 0 số cần kiểm tay, 0 dòng còn tiếng Việt, 0 tham chiếu hỏng. Số không tìm được nguồn thì bỏ, không thêm nguồn cho vừa.
- Không viết điều số liệu không cho thấy: không nói thiết bị biên "theo kịp" (chưa cấu hình nào đạt 8 khung/giây); kết quả mô phỏng giữ chữ *simulation*; thời gian Jetson là *estimate*.

## Trình bày theo mẫu trường

Mẫu `Thesis_Template_MSE_FPT University.doc`, đồ án mẫu và hướng dẫn trình bày nằm ở `Downloads\Tài liệu tham khảo` của học viên (không có trong kho). Đã đối chiếu 2/12, 4/12, 10/12; `tools/build_thesis.py` đang làm đúng các điểm sau, sửa script thì giữ nguyên:

- A4, lề trên dưới 2,54 cm, trái 3,0, phải 2,8; Times New Roman 12; giãn dòng 1,5 (mẫu Word ghi 1,5, hướng dẫn ghi đôi, cô chốt 1,5); không lùi đầu dòng; tóm tắt giãn đôi, tối đa 150 từ.
- Thứ tự: hai trang bìa (trang thứ hai có người hướng dẫn), trang tên đề tài kèm tóm tắt, lời cảm ơn, mục lục, danh mục bảng, hình, phụ lục, viết tắt, chương 1–8, tài liệu tham khảo (APA 7), phụ lục, Copyright Acknowledgements.
- Bìa không số trang; phần đầu số La Mã; chương 1–8 số Ả Rập từ 1; tài liệu tham khảo và phụ lục đánh lại từ 1. Số trang ở **góc trên bên phải**. Mỗi chương sang trang mới, đề mục chương hai dòng ("Chapter 1" / tên) **căn giữa**. Tối đa ba cấp số mục (1.1.1).
- Tham chiếu tới bảng, hình, mục ở trang khác phải kèm số trang: script tự thêm "(p. N)"; không gõ tay số trang.
- Tên file nội bộ (`*.md`, `runs/…`, `configs/…`) không được xuất hiện trong chương: script lọc khi dựng, trừ phụ lục B (bảng nguồn).

## Chỗ còn trống

- Đánh dấu bằng `[PENDING …]`, `[FIGURE: …]`, `[CHECK …]`, `[AUTHOR TO WRITE]`; script giữ các dấu này khi dựng để không lọt chỗ trống. Ghi chú nháp đặt trong khối `> **Draft note (remove in the final document).**`, script tự bỏ.
- Liệt kê chỗ còn trống: `grep -rn "\[PENDING\|\[FIGURE\|\[CHECK\|\[AUTHOR\|\[SUPERVISOR" docs/thesis/ configs/thesis.yaml`. Tên người hướng dẫn, lời cảm ơn, câu chữ của đề cương do học viên cung cấp; không tự điền.

## Dựng và kiểm

```bash
PATH=$HOME/.local/bin:$PATH .venv/bin/python tools/build_thesis.py --config configs/thesis.yaml   # runs/thesis/FloodEye_thesis.docx
~/.local/opt/libreoffice/opt/libreoffice26.8/program/soffice --headless --convert-to pdf --outdir <thư mục tạm> runs/thesis/FloodEye_thesis.docx
```

- Script phải báo "0 chỗ không thấy đích" (bản nộp 11/12 đã bỏ hình khung lũ, #12); số khác thì có tham chiếu hỏng.
- Bản để đưa lên Google Docs hay gửi người không dùng Word: `~/.local/opt/libreoffice/opt/libreoffice26.8/program/python tools/fill_docx_fields.py` ghi `runs/thesis/FloodEye_thesis_google.docx`, trong đó mục lục, danh mục và "(p. N)" đã điền sẵn (Google Docs không tự cập nhật trường Word nên bản gốc hiện "(p. )" trống và "Right-click and choose Update Field"). Bản gốc giữ trường để Word tự cập nhật; số trang của bản điền sẵn theo cách dàn trang của LibreOffice.
- Sửa định dạng thì xuất PDF và xem bằng mắt ít nhất trang bìa, trang tóm tắt, trang mở chương, tài liệu tham khảo, phụ lục. Mục lục và danh mục là trường Word: chỉ hiện sau khi mở bằng Word và chọn cập nhật trường; bản PDF của LibreOffice để trống là bình thường.
- `tools/build_thesis.py` là ngoại lệ được sửa sau khoá mã (không đổi số liệu); ghi một dòng nhật ký ROADMAP khi sửa.
