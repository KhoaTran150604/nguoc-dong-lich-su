# Dự án: Limited Animation – Ngách văn học Việt Nam

> Trả lời người dùng bằng **tiếng Việt**, thân thiện, ngắn gọn.
> Quy ước chung của master file nằm ở `../../CLAUDE.md`.

## Quyết định đã chốt (23/11/2026)

- **Phong cách:** Limited animation (hoạt họa giới hạn), ngách là **văn học Việt Nam**.
- **Nền (background):** tạo bằng **Gemini**.
- **Nhân vật:** vẽ mẫu bằng **Gemini** → **vẽ lại bằng code** (Bộ Bút, skill `bo-ve`) → đóng gói vào file **JSON**.
- **Chuyển động:** đơn giản. Muốn minh họa gì thì dùng **một bàn tay ảo** (hand-drawn/virtual hand) chỉ vào, kéo, đặt chi tiết.
- **Kể chuyện:** **1 người kể lại toàn bộ câu chuyện** (narrator duy nhất, không thoại nhiều nhân vật).

## ★ Nhân vật gốc (chốt 25/11/2026)

- **`scripts/hoathinh/but/nv/thanh_nien.py`** (anh thanh niên) là **chuẩn gốc**. Ảnh: `nhan-vat/thanh-nien.png`, so với mẫu: `nhan-vat/thanh-nien-so-sanh.png`.
- Nhân vật mới: **chép spec này**, chỉ đổi màu / tóc (`toc.chan`, `toc.vom`, `toc.soi`) / biểu cảm / phụ kiện. **Giữ nguyên**:
  - khung đầu `dau_hinh` (tròn, thon về cằm);
  - thân lấy từ `nv/nhu.py` (bia mộ, không tay, không chân);
  - vị trí mắt, mày, mũi, miệng trong `mat_ct`;
  - nét `rung=(5, 0.5)` và `phang=True`.
- Mặt: mắt vòng đen tâm trắng, mày cong, mũi móc nhỏ, miệng cười mỉm, tai chữ C nằm gọn trong tóc mai.
- Tóc: đo trên lưới R từ ảnh mẫu (vòm + chân tóc + sợi mảnh), không ước lượng bằng mắt.
- Phụ kiện cổ (`khan_caro`, ...) dùng để tách đầu với thân. **Không vẽ cổ.**
- Chấm mỗi nhân vật mới bằng agent `cham-anh-mau` (≥85).

## ★ Phong cách vẽ Gemini (chốt 24/11/2026)

- **2D phẳng kiểu sticker vector**, cho **cả nhân vật lẫn nền**. Ảnh mẫu: `phong-cach/mau/nhan-vat-mau.png` (ông già nền xanh).
- Mọi prompt Gemini lấy từ **`phong-cach/prompt-gemini.md`** (khối STYLE dán nguyên văn + dòng nội dung + câu sửa + checklist). Các "prompt gốc" trong `nen/` và `nhan-vat/` **đã hết hiệu lực**.
- Lý do bộ ảnh cũ ra "3D": prompt gọi ánh sáng (morning sun, warm light…) và không đính kèm ảnh mẫu. **Cấm từ chỉ ánh sáng**; giờ trong ngày chỉ đổi màu trời phẳng.
- **Nhân vật: sửa từ nhân vật gốc.** Gốc là `phong-cach/mau/nhan-vat-goc.png` (Nhu ver2, nền giấy). Đính kèm ảnh gốc, chỉ mô tả ngắn điểm khác (tóc, mặt, áo). Prompt gộp cả nhà ở `phong-cach/prompt-nhan-vat-v2.md`, tên ảnh `<ten>_v2.png` trong `ref/character/`. Đã có: `nhu_ver2`, `me_nhu_ver2`. Gemini hay tự thêm chân/tay/nền xanh → đầu prompt luôn có **LUẬT DÁNG NGƯỜI**: không chân, không tay, thân khối chuông liền, nền giấy.
- Tách nền giấy theo **viền đen ngoài cùng** (không tách theo màu): ngưỡng tối → lấp vùng ngoài chạm mép ảnh → giữ khối lớn nhất. Đã thử sạch trên Nhu, Mẹ ver2.
- **Biểu cảm: tự vẽ bằng code, không cần ảnh mẫu.** `chuyen-dong/bieu_cam.py [ma]`: xoá có chọn lọc nét trong `xoa_vung` (giữ nếp nhăn, râu, khuyên tai) → vẽ mắt/mày/miệng mới bằng Bộ Bút, co giãn theo khoảng cách 2 mắt. Mỗi nhân vật đo mặt 1 lần trong `MAT` (kiểu mắt `vong`/`mi`, đuôi mắt, màu mày, môi son, biểu cảm `goc` riêng). Ra `nhan-vat/bieu-cam/<ma>/` (14 biểu cảm, đã tách nền + `bieu_cam.json`), bảng tổng `nhan-vat/bieu-cam/_tong.png`. Chỉ đổi góc đầu/dáng mới cần Gemini. Đã làm 8 nhân vật; **còn `anh_trai_be_v2`** (ảnh gốc đang khóc, nước mắt đè viền mặt + có tay → chờ tạo lại bản mặt thường, không tay).
- Tách nền mọi nhân vật: `chuyen-dong/tach_nen.py` → `nhan-vat/tach-nen/`.
- **Bàn tay ảo:** bàn tay ngắn đến cổ tay, xoè/ngửa, đưa ra **gần nhân vật**, không có cánh tay/ống tay áo dài từ mép khung. Mẫu: `phong-cach/mau/ban-tay-mau.png`.

## Cách cứu series (3 trụ cột, theo thứ tự)

1. **Giọng đọc (Voice)** – giọng kể ổn định, là thứ nhận diện kênh.
2. **Cốt chuyện** – phải nghiên cứu kỹ chủ đề trước khi viết (nguồn, bối cảnh, tác giả, tác phẩm).
3. **Chọn chủ đề tốt, kể hay** – ưu tiên tác phẩm có kịch tính/hình ảnh rõ, kể được trong một mạch.

## Việc tiếp theo (chưa làm)

- [ ] Chốt 1 tác phẩm văn học làm tập 1 (kiểm tra nguồn, bản quyền/tác giả đã mất hay chưa).
- [ ] Viết kịch bản kể 1 người, lưu vào `kich-ban/`.
- [ ] Thử giọng đọc (voice) – chọn 1 giọng, ghi thông số vào `voice/`.
- [ ] Thử 1 nền bằng Gemini + 1 nhân vật vẽ bằng code → JSON (`nhan-vat/`).
- [ ] Thử 1 cảnh có bàn tay ảo để kiểm tra nhịp chuyển động.

## Phạm vi làm việc

- Hiện chỉ làm **hướng video dài** (Limited animation) trong thư mục này.
- Hướng **stickman + Google Flow** (memory `flow-video-van-hoc-stickman`) **tạm dừng**, không làm tiếp. Hai hướng tách riêng, không trộn file, kịch bản hay nhân vật.
