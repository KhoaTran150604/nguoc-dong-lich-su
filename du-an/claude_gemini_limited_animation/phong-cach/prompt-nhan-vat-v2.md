# Prompt nhân vật ver2 – Ở HIỀN (chốt 24/11/2026)

**Cách làm:** đính kèm ảnh gốc `phong-cach/mau/nhan-vat-goc.png` (Nhu ver2) vào Gemini, rồi dán nguyên khối dưới đây. Nhân vật nào ra chưa đạt thì dán riêng mục của nhân vật đó để tạo lại.
Lưu ảnh vào `ref/character/` đúng tên ở đầu mỗi mục (vd `anh_trai_nhu_v2.png`).

```
Dựa trên nhân vật trong ảnh đính kèm. Giữ nguyên nét vẽ, độ dày viền, dáng người, kích thước đầu, góc nhìn, cách vẽ mắt và nền giấy. Mỗi nhân vật dưới đây vẽ thành MỘT ảnh riêng, chỉ đổi những điểm được ghi.

LUẬT DÁNG NGƯỜI (bắt buộc, mọi nhân vật):
- KHÔNG có chân, KHÔNG có bàn chân, KHÔNG có giày dép.
- KHÔNG có cánh tay, KHÔNG có bàn tay.
- Thân là MỘT khối liền hình chuông như ảnh gốc: vai tròn, phình nhẹ xuống dưới, đáy cong tròn, khép kín. Quần hay váy chỉ là một mảng màu ở nửa dưới khối thân.
- Đầu đặt thẳng lên thân, không có cổ.
- Nền giấy cũ giống hệt ảnh gốc, không dùng nền màu xanh hay nền trơn.

nhu_ver2: (đã có)

me_nhu_ver2: (đã có)

bo_nhu_v2:
- Đàn ông, khoảng 60 tuổi.
- Tóc: bạc, ngắn, cắt sát.
- Khuôn mặt: vài nếp nhăn ở trán và khoé mắt, râu bạc lún phún ở cằm, ánh mắt hiền.
- Trang phục: khăn nâu đỏ quấn ngang trán, áo cánh nâu bạc màu, khăn mặt trắng vắt qua hai vai.

anh_trai_be_v2:
- Là con trai, khoảng 2 tuổi, người tròn, cao bằng nửa Nhu.
- Tóc: đen, ngắn, lởm chởm.
- Khuôn mặt: miệng há to đang khóc, hai giọt nước mắt, lông mày chau.
- Trang phục: áo cộc nâu, không khăn.

anh_trai_nhu_v2:
- Là con trai, khoảng 20 tuổi, cao hơn Nhu một chút, vai rộng.
- Tóc: đen, ngắn, gọn.
- Khuôn mặt: lông mày dày chau xuống, mắt gắt.
- Trang phục: áo cánh nâu sẫm cài khuy giữa, không khăn.

nhuong_v2:
- Là con gái, em gái của Nhu, khoảng 16 tuổi, cao bằng Nhu.
- Tóc: đen, búi cao trên đỉnh đầu.
- Khuôn mặt: lông mày nhướng, mắt liếc sang một bên, đeo khuyên tai nhỏ.
- Trang phục: áo cánh xanh nhạt, sáng và sạch hơn áo Nhu, không khăn.

em_nho_v2:
- Là con trai, khoảng 5 tuổi, cao bằng hai phần ba Nhu.
- Tóc: cạo trọc, chừa một chỏm tóc nhỏ trên trán.
- Khuôn mặt: mắt tròn to, miệng há như đang đòi ăn.
- Trang phục: áo cộc nâu nhạt, không khăn.

chong_nhu_v2:
- Đàn ông, khoảng 35 tuổi.
- Tóc: đen, rối, hơi dài.
- Khuôn mặt: mắt lim dim, lông mày xếch, râu lún phún.
- Trang phục: áo dài the đen cũ, bạc màu, sờn gấu, không khăn.

vo_hai_v2:
- Là con gái, khoảng 25 tuổi, dáng thon.
- Tóc: đen, búi gọn, buộc dây đỏ.
- Khuôn mặt: môi đỏ, mắt liếc sắc, đeo khuyên tai.
- Trang phục: áo cánh đỏ tươi, không khăn.
```

## Bổ sung (thiếu so với kịch bản, 24/11)

```
nhu_so_sinh_v2:
- Em bé sơ sinh (Nhu lúc mới sinh), quấn trong tấm khăn nâu nhạt, chỉ lộ khuôn mặt.
- Cả khối nhỏ, tròn, dài bằng một phần ba Nhu, nằm ngang.
- Khuôn mặt: mắt nhắm thành hai nét cong, má hồng, ngủ yên.
- Không có chân, không có tay.

nhuong_co_chong_v2:
- Giữ nguyên khuôn mặt và tóc của nhuong_v2.
- Trang phục: áo dài lụa hồng đào, sạch và đẹp, đeo thêm vòng cổ bạc mảnh.
- Khuôn mặt: cười tự mãn.
```

## Câu sửa nhanh (dán vào chat khi một ảnh chưa đạt)

- Lệch nét: `Vẽ lại đúng nét của ảnh gốc: viền đen dày đều, màu phẳng, không bóng, không chuyển màu.`
- Thừa chi tiết: `Giữ nguyên nhân vật, bỏ [chi tiết thừa].`
- Có chân/tay, sai dáng hoặc sai nền: `Giữ nguyên khuôn mặt, tóc và màu áo. Vẽ lại thân thành một khối liền hình chuông như ảnh gốc: không chân, không bàn chân, không tay, đáy cong tròn. Nền giấy cũ giống ảnh gốc.`
- Sai chiều cao: `Giữ nguyên nhân vật, chỉnh chiều cao bằng [nửa / hai phần ba / bằng] Nhu.`

## Ghi chú tách nền

Nền giấy có vân, nên không tách theo màu như nền xanh được. Khi dựng, mình sẽ tách theo **viền đen ngoài cùng** của nhân vật, và xoá logo Gemini cùng nhãn "AI" ở góc phải dưới.
