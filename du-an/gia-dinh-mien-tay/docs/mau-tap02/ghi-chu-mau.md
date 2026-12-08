# Ảnh mẫu đạo cụ – Tập 02 Đôi dép cho Má (30/11/2026)

Ảnh mẫu tải từ tìm kiếm ảnh Bing (chỉ để tham khảo dáng, màu; vẽ lại bằng code, không chép hình):
`mau-banhmi.jpg`, `mau-depkep.jpg`, `mau-bich_keo.jpg`, `mau-thung_tien_lich_giay.jpg` (link gốc trong `urls.json`).

| Đồ vật | Đặc điểm rút từ mẫu | Vẽ thế nào |
|---|---|---|
| **Ổ bánh mì thịt** (mẫu 1, 4, 8, 11) | Ổ dài gấp ~3 lần bề ngang, hai đầu thon nhọn, vỏ vàng nâu, giữa sẫm hơn. Xẻ dọc một bên, lộ nhân: dưa leo xanh, ngò, chả/thịt hồng, đồ chua cam. **Tờ giấy trắng quấn băng ngang giữa ổ**, hai đầu bánh lòi ra | `banh_mi`: ổ thon 2 đầu + vệt xẻ lộ nhân + băng giấy trắng quấn giữa có vài chữ đỏ in mờ |
| **Dép kẹp Thái Lan** (mẫu 8) | Đế bằng, mũi tròn, eo nhẹ ở giữa; đế 2 lớp (mặt trên màu, mép đáy trắng). Quai chữ V tròn bản nhỏ, **3 chốt**: 1 giữa kẽ ngón, 2 hai bên hông | `dep_kep`: thêm eo + mép đáy trắng + chốt hai bên |
| **Đôi dép mới** | Dép chợ **không có hộp**: hai chiếc úp vào nhau, cột dây nhựa, gắn mác giấy giá | `doi_dep_moi`: 2 chiếc đứng cạnh, dây nhựa + mác "70k". Kịch bản đổi "hộp dép" → "đôi dép còn mác" |
| **Bịch ni lông đen** (mẫu 1–4) | Túi xốp quai xé hình áo ba lỗ, mặt nhăn nhiều nếp | `bich_den`: thân phồng có nếp nhăn, 2 quai cột nút |
| **Kẹo** (mẫu 5) | Kẹo dừa gói giấy sáp trắng, **xoắn hai đầu**, in chữ đỏ | `keo`: giấy trắng xoắn, vạch đỏ |
| **Tờ 20 ngàn** (mẫu 5–6) | Polymer xanh dương nhạt, ô cửa sổ trong suốt bầu dục, số 20000 to góc phải | `tien_20k`: xanh nhạt hơn, thêm cửa sổ trong |
| **Lịch bloc** (mẫu 8) | Tờ trắng, số ngày đỏ to, ô thứ màu đỏ | dùng `lich_bloc` có sẵn trong `phong_khach.py` |
| **Thùng giấy** | Carton nâu kraft, băng keo dán nắp, chữ in một màu | `thung_giay` (mới) |
| **Tờ giấy xé từ tập** | Vở kẻ ngang (Campus, cấp 2), lề đỏ, **một mép răng cưa vì xé**, xếp tư còn nếp gấp chữ thập | `to_giay` (mới): bản xếp và bản mở |

## Bổ sung (30/11, lần 2) – cảnh xe bánh mì trước tiệm
| Đồ vật | Đặc điểm rút từ mẫu (`mau-xe_banh_mi.jpg`, `mau-nguoi_ban.jpg`, `mau-mat_tien.jpg`) | Vẽ thế nào |
|---|---|---|
| **Xe đẩy bánh mì** | Thân tủ hộp sơn màu (đỏ/cam/vàng) cao ngang hông, trên là **tủ kính khung inox** 2 tầng chứa ổ bánh mì xếp hàng, chả lụa, hũ đồ chua; **mái bạt sọc** (đỏ–vàng) trên cùng; **bảng chữ "BÁNH MÌ"** trên đầu tủ kính; **2 bánh căm lớn** một đầu, chân/bánh nhỏ đầu kia; tay đẩy inox | `xe_banh_mi` trong `ui/tap02.py`, nhìn ngang hông (vật dài đặt song song mặt tiền) |
| **Người bán dạo** | Phụ nữ trung niên, nón lá hoặc nón vải, áo bà ba / áo thun, tạp dề, đứng ở đầu tay đẩy | NV mới **dì Năm** (`di_nam`) + nón lá vẽ đè |
| **Mặt tiền tiệm tạp hoá** | Nhà ống: **cửa sắt kéo xếp** (lưới thoi) gom 2 bên, **bảng hiệu xanh** chữ trắng, **mái bạt sọc xanh trắng**, kệ hàng bên trong, tủ mát nước ngọt, hàng bày ra trước cửa (két nước, snack treo), bậc thềm, vỉa hè gạch, đường nhựa, cột điện | `nen/truoc_tiem.py` |
