---
name: nhap-nen
description: Nhập ảnh nền Gemini mới vào dự án limited animation văn học VN – xoá logo sao ✦ và nhãn "AI" của Gemini ở góc dưới phải, đặt tên theo mã cảnh, soát trước khi dựng. Dùng mỗi khi người dùng tải nền mới vào ref/landscape/ hoặc nói "dùng nền mới", "nền N…".
---

# Nhập nền Gemini

**Luật cứng: mọi ảnh Gemini lấy vào dựng phim PHẢI xoá logo trước.** Không bao giờ dùng thẳng file trong `ref/landscape/`; chỉ dùng bản sạch trong `ref/landscape-sach/`.

## Người dùng đưa ảnh thế nào
- **Mỗi cảnh 1 ảnh riêng**, 16:9, bản 2K (2752×1536), không chữ/nhãn.
- Tên file bắt đầu bằng mã cảnh: `N1_…`, `N6b_…`, `N10_…` (Gemini tự thêm `_<8 hex>_2K`).
- Tấm ghép nhiều cảnh chỉ dùng làm ảnh mẫu style. Nếu buộc phải cắt thì dùng `chuyen-dong/cat_nen.py`, nhưng chất lượng thấp.

## Chạy
```
python chuyen-dong/xoa_logo.py --soat
```
- Kết quả: `ref/landscape-sach/n<mã>_<tên>.png`, giữ nguyên 2752×1536.
- Tên lấy từ bảng `TEN` trong script, theo `nen/bang-nen-o-hien.md`. Có mã mới thì thêm vào `TEN` trước khi chạy.
- In ra α của sao (thường 0.30–0.53) và cho biết có xoá nhãn AI không.

## Cách xoá (để sửa khi Gemini đổi logo)
- **Sao ✦**: lớp trắng trong mờ cố định ở (0.907W, 0.836H).
  - Trừ ngược: `nền = (thấy − 255·α)/(1 − α)`. Giữ được nét vẽ dưới sao (chân ghế, mép gạch).
  - Mặt nạ hình sao nằm ở `chuyen-dong/logo_gemini_2k.png`, ô 180×180 tại (2406, 1194).
  - α đo riêng cho từng ảnh.
- **Nhãn "AI"** (viên thuốc trắng chữ đen, ~(0.959W, 0.934H), chỉ thỉnh thoảng có):
  - Nhận khi: khung 60–140 × 35–90px, lấp đầy >72%, có chữ tối.
  - Cách xoá: nội suy theo hàng giữa mép trái và mép phải, giữ được nét sàn chạy ngang.

## Soát (bắt buộc)
- Mở `ref/landscape-sach/_soat_logo.png`: mỗi nền có góc dưới phải trước/sau ghép cạnh nhau.
- Đạt khi:
  - không còn thấy sao hay viền sao;
  - không có mảng màu lạ (đỏ, ô vuông);
  - nét đi qua chỗ logo vẫn liền.
- Ảnh nào hỏng thì báo người dùng, rồi xử lý riêng ảnh đó.
- Không tự ý tạo lại nền bằng Gemini.

## Sau khi nhập
- Cập nhật cột trạng thái trong `nen/bang-nen-o-hien.md`.
- Cảnh đang dựng (vd `video/o-hien-hyperframes/xuat_canh_a.py`) trỏ tới file trong `ref/landscape-sach/`.
- Nền mới thường đổi chỗ cửa/cổng, nên đo lại toạ độ vào cảnh (xem luật "Chuyển động hợp cảnh" trong CLAUDE.md dự án).
