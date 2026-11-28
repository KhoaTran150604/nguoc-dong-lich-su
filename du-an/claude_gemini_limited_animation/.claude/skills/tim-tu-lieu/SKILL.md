---
name: tim-tu-lieu
description: Tự tìm và tải ảnh tư liệu thật hết bản quyền (chân dung tác giả, bìa sách/báo cũ, ảnh xưa Léon Busy…) từ Wikimedia Commons cho phần mở bài slide ảnh thật, kiểm giấy phép, lưu ref/tu-lieu/ và ghi nguồn vào NGUON.md. Dùng khi storyboard/kịch bản có mục "Ảnh: …" còn thiếu, hoặc người dùng nói "tìm ảnh", "lấy ảnh tư liệu", "ảnh tác giả", "bìa sách".
---

# Tìm tư liệu ảnh thật (Claude tự làm, KHÔNG nhờ người dùng đi lấy)

Luật kênh: mở bài = slide ảnh thật, **chỉ dùng tư liệu hết bản quyền** (PD / CC0; CC BY / BY-SA thì phải ghi tác giả), ghi nguồn trong mô tả video.

## Quy trình
1. **Liệt kê ảnh còn thiếu:** đọc `kich-ban/<truyện>.py`, lấy các `anh=[(nhãn, 'ref/tu-lieu/<file>', …)]` mà file chưa có (storyboard khung xám/viền cam). Ảnh ghi "(Gemini)" thì không tìm ở đây.
2. **Tìm:** `python chuyen-dong/tim_tu_lieu.py tim "<từ khoá>"`. Mỗi dòng có ✓/✗ giấy phép, kích thước, tác giả, năm.
   - Gõ **không dấu** nếu có dấu ra rác (vd `Tieu thuyet thu bay`). Thử cả tên tiếng Anh/Pháp.
   - Tác giả VN: `<tên>` → thường có `Portrait of …`. Sách cũ: thường là **PDF quét**, bìa = `--trang 1`.
   - Ảnh làng quê Bắc Kỳ xưa: `Léon Busy village|rizière|Tonkin` (autochrome 1914–1921, CC0, Archives de la Planète).
   - Báo/tạp chí trước 1945: PD tại VN.
3. **Tải:** `python chuyen-dong/tim_tu_lieu.py tai "File:<tên>" <ten_file>.jpg [--rong 1920] [--trang 1] --noi-dung "…"`.
   Script **từ chối** giấy phép không hợp lệ và tự ghi `ref/tu-lieu/NGUON.md`. Ảnh lớn (>2000px) dùng `--rong 1920` cho nhẹ.
4. **Soát bằng mắt:** ghép bảng nhỏ (PIL) rồi Read để xem đúng người/đúng bìa chưa. Ứng viên dự phòng để trong `ref/tu-lieu/_ung-vien/`.
5. **Sinh lại storyboard:** `python chuyen-dong/storyboard.py` rồi `python chuyen-dong/storyboard_html.py`.
6. Báo người dùng: ảnh đã lấy, giấy phép, dòng ghi nguồn cho mô tả YouTube (trong NGUON.md).

## Lưu ý
- Không lấy ảnh từ báo điện tử/blog (có bản quyền), kể cả khi "trông cũ".
- Không thấy trên Commons → thử Gallica (BnF), Internet Archive (ghi rõ "Public Domain Mark"); vẫn không có thì báo người dùng, đề xuất thay bằng thẻ chữ, đừng dùng ảnh không rõ nguồn.
- API Commons cần User-Agent chung chung (script đã đặt), không ghi email/tên người dùng.
