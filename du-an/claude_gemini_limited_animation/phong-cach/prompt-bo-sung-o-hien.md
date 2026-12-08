# Prompt Gemini bổ sung – Ở HIỀN v4 (27/11/2026)

Những mục storyboard v4 còn thiếu. Mọi prompt đều dựa trên mẫu đã chốt:
- **Nhân vật:** dựa trên `phong-cach/prompt-nhan-vat-v2.md` (sửa từ nhân vật gốc + LUẬT DÁNG NGƯỜI).
- **Nền:** dựa trên `phong-cach/prompt-gemini.md`, mục B (khối STYLE nền bản 26/11 + dòng SCENE).

**Cách dùng:** mỗi mục mở **một chat Gemini mới**, đính kèm **đúng các ảnh ref ghi trong mục**, dán **nguyên khối** (không cắt bớt luật). Ảnh chưa đạt thì dùng **Câu sửa** ở cuối file, sửa ngay trong chat đó.

---

## 1. Nhu sơ sinh – `nhu_so_sinh_v2` (C2-4, C2-5, C2-7)

**Đính kèm:** `phong-cach/mau/nhan-vat-goc.png` · `ref/character/nhu_ver2.png`
**Lưu:** `ref/character/nhu_so_sinh_v2.png`

```
Dựa trên nhân vật trong 2 ảnh đính kèm (cùng một nhân vật Nhu). Giữ nguyên nét vẽ, độ dày viền, màu phẳng, cách vẽ mắt, má hồng và nền giấy. Vẽ MỘT ảnh duy nhất.

LUẬT DÁNG (bắt buộc):
- KHÔNG có chân, KHÔNG có bàn chân, KHÔNG có cánh tay, KHÔNG có bàn tay.
- KHÔNG có người lớn nào bế, không có giường, không có đồ vật khác.
- Nền giấy cũ giống hệt ảnh gốc, không dùng nền màu xanh hay nền trơn.

nhu_so_sinh_v2:
- Em bé sơ sinh (Nhu lúc mới sinh), quấn kín trong một tấm khăn nâu nhạt, chỉ lộ khuôn mặt tròn.
- Cả khối là một bọc tròn thuôn, nằm ngang, dài bằng một phần ba chiều cao của Nhu.
- Khuôn mặt: mắt nhắm thành hai nét cong, má hồng tròn phẳng, miệng nhỏ, đang ngủ yên.
- Vài sợi tóc đen mỏng lộ ra trên trán.
```

## 2. Nhu lúc nhỏ – `nhu_nho_v2` (C3-1)

**Đính kèm:** `phong-cach/mau/nhan-vat-goc.png` · `ref/character/nhu_ver2.png`
**Lưu:** `ref/character/nhu_nho_v2.png`

```
Dựa trên nhân vật Nhu trong 2 ảnh đính kèm. Giữ nguyên nét vẽ, độ dày viền, dáng người, góc nhìn, cách vẽ mắt, má hồng và nền giấy. Vẽ MỘT ảnh duy nhất, chỉ đổi những điểm được ghi.

LUẬT DÁNG NGƯỜI (bắt buộc):
- KHÔNG có chân, KHÔNG có bàn chân, KHÔNG có giày dép.
- KHÔNG có cánh tay, KHÔNG có bàn tay.
- Thân là MỘT khối liền hình chuông như ảnh gốc: vai tròn, phình nhẹ xuống dưới, đáy cong tròn, khép kín. Quần hay váy chỉ là một mảng màu ở nửa dưới khối thân.
- Đầu đặt thẳng lên thân, không có cổ.
- Nền giấy cũ giống hệt ảnh gốc, không dùng nền màu xanh hay nền trơn.

nhu_nho_v2:
- Chính là Nhu, lúc khoảng 7 tuổi. Cao bằng hai phần ba Nhu lớn, đầu to hơn so với thân.
- Tóc: đen, ngắn ngang vai, mái bằng, không khăn, không búi.
- Khuôn mặt: giữ nét mặt hiền của Nhu, mắt hơi cụp, miệng một nét thẳng, lặng lẽ, không cười.
- Trang phục: áo cánh nâu đỏ cũ giống màu áo Nhu nhưng cộc tay, không thắt dây lưng.
```

## 3. Anh trai lúc bé, mặt thường – `anh_trai_be_v2` (bản mới, C2-1, C2-5)

Ảnh cũ đang khóc, nước mắt đè viền mặt và có tay nên không tách được biểu cảm. Cần **bản mặt thường**; biểu cảm khóc sẽ vẽ bằng code (`bieu_cam.py`).

**Đính kèm:** `phong-cach/mau/nhan-vat-goc.png` · `ref/character/anh_trai_be_v2_898c52b1_2K.jpg`
**Lưu:** `ref/character/anh_trai_be_v2.png` (đè bản cũ sau khi đạt)

```
Dựa trên em bé trong ảnh thứ hai, vẽ lại theo đúng nét của ảnh gốc thứ nhất. Giữ nguyên tóc, màu áo, kích thước và nền giấy. Vẽ MỘT ảnh duy nhất.

LUẬT DÁNG NGƯỜI (bắt buộc):
- KHÔNG có chân, KHÔNG có bàn chân, KHÔNG có giày dép.
- KHÔNG có cánh tay, KHÔNG có bàn tay.
- Thân là MỘT khối liền hình chuông như ảnh gốc: vai tròn, phình nhẹ xuống dưới, đáy cong tròn, khép kín.
- Đầu đặt thẳng lên thân, không có cổ.
- Nền giấy cũ giống hệt ảnh gốc, không dùng nền màu xanh hay nền trơn.

anh_trai_be_v2:
- Con trai khoảng 2 tuổi, người tròn, cao bằng nửa Nhu.
- Tóc: đen, ngắn, lởm chởm.
- Khuôn mặt: BÌNH THƯỜNG, KHÔNG khóc, KHÔNG nước mắt. Mắt mở tròn, lông mày thẳng, miệng một nét ngắn. Má hồng tròn phẳng.
- Trang phục: áo cộc nâu, không khăn.
```

## 4. Người ở (đầy tớ) – `nguoi_o_v2` (C2-5)

**Đính kèm:** `phong-cach/mau/nhan-vat-goc.png`
**Lưu:** `ref/character/nguoi_o_v2.png`

```
Dựa trên nhân vật trong ảnh đính kèm. Giữ nguyên nét vẽ, độ dày viền, dáng người, kích thước đầu, góc nhìn, cách vẽ mắt và nền giấy. Vẽ MỘT ảnh duy nhất, chỉ đổi những điểm được ghi.

LUẬT DÁNG NGƯỜI (bắt buộc):
- KHÔNG có chân, KHÔNG có bàn chân, KHÔNG có giày dép.
- KHÔNG có cánh tay, KHÔNG có bàn tay.
- Thân là MỘT khối liền hình chuông như ảnh gốc: vai tròn, phình nhẹ xuống dưới, đáy cong tròn, khép kín. Quần hay váy chỉ là một mảng màu ở nửa dưới khối thân.
- Đầu đặt thẳng lên thân, không có cổ.
- Nền giấy cũ giống hệt ảnh gốc, không dùng nền màu xanh hay nền trơn.

nguoi_o_v2:
- Con gái ở đợ, khoảng 15 tuổi, cao bằng Nhu, dáng gầy.
- Tóc: đen, vấn khăn mỏ quạ màu nâu đất, vài sợi tóc rủ ra.
- Khuôn mặt: chất phác, mắt tròn, miệng mím, má hồng nhạt.
- Trang phục: áo cánh nâu đất cũ, có một miếng vá vuông màu sẫm hơn ở vai, quần đen.
```

## 5. Nhượng có chồng, áo đẹp – `nhuong_co_chong_v2` (C6-1, tuỳ chọn)

**Đính kèm:** `phong-cach/mau/nhan-vat-goc.png` · `ref/character/nhuong_v2_8e15c50e_2K.png`
**Lưu:** `ref/character/nhuong_co_chong_v2.png`

```
Dựa trên nhân vật trong ảnh thứ hai, giữ đúng nét của ảnh gốc thứ nhất. Giữ nguyên khuôn mặt, tóc búi cao, dáng người và nền giấy. Vẽ MỘT ảnh duy nhất, chỉ đổi những điểm được ghi.

LUẬT DÁNG NGƯỜI (bắt buộc):
- KHÔNG có chân, KHÔNG có bàn chân, KHÔNG có giày dép.
- KHÔNG có cánh tay, KHÔNG có bàn tay.
- Thân là MỘT khối liền hình chuông như ảnh gốc: vai tròn, phình nhẹ xuống dưới, đáy cong tròn, khép kín.
- Đầu đặt thẳng lên thân, không có cổ.
- Nền giấy cũ giống hệt ảnh gốc, không dùng nền màu xanh hay nền trơn.

nhuong_co_chong_v2:
- Vẫn là Nhượng, khoảng 18 tuổi, đã khá giả.
- Khuôn mặt: cười tự mãn, lông mày nhướng.
- Phụ kiện: đôi khuyên tai VÀNG tròn, một dây xà tích bạc vắt ngang thắt lưng.
- Trang phục: áo cánh lụa hồng đào, sạch và đẹp, quần lĩnh đen bóng (màu phẳng, không vẽ bóng).
```

## 6. Minh hoạ Lão Hạc + chó Vàng – `lao_hac` (mở bài M3, M4)

**Đính kèm:** `phong-cach/mau/nhan-vat-goc.png` · `phong-cach/mau/nhan-vat-mau.png`
**Lưu:** `ref/tu-lieu/lao_hac.png`

```
Dựa trên nét vẽ của 2 ảnh đính kèm. Giữ nguyên độ dày viền, màu phẳng, cách vẽ mắt, má hồng và nền giấy. Vẽ MỘT ảnh duy nhất có 2 nhân vật đứng cạnh nhau: ông lão bên trái, con chó bên phải.

LUẬT DÁNG NGƯỜI cho ông lão (bắt buộc):
- KHÔNG có chân, KHÔNG có bàn chân, KHÔNG có cánh tay, KHÔNG có bàn tay.
- Thân là MỘT khối liền hình chuông như ảnh gốc, đáy cong tròn, khép kín. Đầu đặt thẳng lên thân, không có cổ.
- Nền giấy cũ giống hệt ảnh gốc, không dùng nền màu xanh hay nền trơn. Không chữ.

lao_hac:
- Ông lão nông dân nghèo khoảng 65 tuổi, gầy, dáng hơi còng.
- Tóc: bạc, thưa, búi tó nhỏ sau gáy. Râu bạc lưa thưa ở cằm.
- Khuôn mặt: nhiều nếp nhăn ở trán và khoé mắt, mắt buồn, miệng mếu nhẹ.
- Trang phục: áo cánh nâu bạc màu, rách một miếng ở vai, không khăn.

cau_vang:
- Con chó ta lông vàng, ngồi sát bên ông lão, đầu ngẩng nhìn ông.
- Vẽ đơn giản như sticker: thân một khối tròn, tai cụp nhỏ, đuôi cong, mắt hai chấm đen tròn có chấm trắng.
- Cao ngang nửa thân ông lão.
```

## 7. Nền chợ quê – `n11_cho_que` (C5-3)

**Đính kèm:** `phong-cach/mau/nen-mau.png` · `ref/landscape-sach/n1_san_nha.png` (để cùng bảng màu với nhà Nhu)
**Lưu:** `ref/landscape/n11_cho_que.png` → chạy skill `nhap-nen` để xoá logo → `ref/landscape-sach/n11_cho_que.png`

Dán **khối STYLE nền (bản 26/11/2026)** trong `phong-cach/prompt-gemini.md` mục B **nguyên văn**, rồi dán ngay dưới:

```
SCENE: a small open-air village market in rural northern Vietnam, 1940s. A few low thatched-roof stalls on bamboo poles across the back, round woven bamboo baskets and flat trays of green vegetables on the ground, a pair of empty carrying baskets with a bamboo shoulder pole leaning on a stall, a large old banyan tree on the right, packed dirt ground. The front center of the ground is left EMPTY for a character to sit. Pale cream sky.
```

(Khối STYLE đã có câu "No people, no animals, no text" nên chợ sẽ vắng. Nhu và các bàn tay giằng co sẽ được ghép sau.)

---

## Câu sửa nhanh

- Có chân/tay, sai dáng: `Giữ nguyên khuôn mặt, tóc và màu áo. Vẽ lại thân thành một khối liền hình chuông như ảnh gốc: không chân, không bàn chân, không tay, đáy cong tròn. Nền giấy cũ giống ảnh gốc.`
- Lệch nét/còn bóng: `Vẽ lại đúng nét của ảnh gốc: viền đen dày đều, màu phẳng, không bóng, không chuyển màu.`
- Sai chiều cao: `Giữ nguyên nhân vật, chỉnh chiều cao bằng [một phần ba / nửa / hai phần ba / bằng] Nhu.`
- Nền có người/chữ: `Keep everything the same but remove all people, animals, text and signs.`

Ảnh đạt → bỏ vào đúng thư mục, báo mình để tách nền (`chuyen-dong/tach_nen.py`) và làm biểu cảm (`chuyen-dong/bieu_cam.py`).
