# Rule vẽ phim trường – Gia đình miền Tây (chốt 29/11/2026)

Học từ kênh Hẻm Chibi (so sánh: `so-sanh-hem-chibi.png`, `so-sanh-phong-khach.png`).
Ý chính: dựng như **sân khấu** – góc máy rộng cố định, **người nhỏ, đồ đạc to đúng cỡ**, nền nhiều chi tiết nhỏ.
Số liệu nằm trong code: `nen/thuoc.py` (mọi phim trường mới phải import từ đây).

## 1. Cách làm
- **Claude vẽ 100% bằng code** (skia), cùng nét và bảng màu với nhân vật. **Từ 01/12: nền chính lấy ảnh ref Gemini** (prompt ở `docs/prompt-gemini-phim-truong.md`, người dùng tạo ảnh) rồi Claude **vẽ lại bằng code theo ref** – không dán ảnh Gemini vào phim.
- Mỗi phim trường là **1 tấm 3240×1920**, gồm **3 góc máy 9:16** (mỗi góc rộng 1080). Lia ngang được.
- Vẽ một lần, dùng lại nhiều tập. Đồ vật theo từng tập (xe máy đậu trong nhà, võng, mâm cúng) làm thành **lớp bật/tắt**.

## 2. Tỉ lệ khung 9:16 (cao 1920)
| Vạch | Vị trí | Ý nghĩa |
|---|---|---|
| Vùng thoại | y < 380 (20%) | Trần, đèn, bông gió. Ít chi tiết, chừa chỗ cho bong bóng thoại |
| Chân tường | y = 1010 (53%) | Nơi tường gặp sàn |
| Chân nhân vật | y = 1330 (69%), lệch ±60 | Mọi người đứng trên một đường này |
| Vùng nút YouTube | y > 1460 (76%) | Chỉ có sàn. Không đặt gì quan trọng |

- **Trong nhà:** người lớn 28% khung (540 px, `SCALE_TRONG=0.73`), Bảo khoảng 25%, Út khoảng 18%.
- **Ngoài trời:** người lớn khoảng 20% (`SCALE_NGOAI=0.53`).
- Chỉ phóng to khi cận cảnh phản ứng hoặc câu chốt, tối đa khoảng 1 lần mỗi 10 giây.
- Một khung chỉ 2–3 người. Khi đông thì xếp một hàng ngang, không đè lên nhau.

## 3. Cỡ đồ vật (bội số của HN = chiều cao người lớn trên hình = 540 px)
| Đồ vật | Cỡ | | Đồ vật | Cỡ |
|---|---|---|---|---|
| Cửa đi (cao) | 1,60 | | Tựa ghế salon | 0,68–0,80 |
| Tủ lạnh | 1,35 | | Mặt ghế | 0,40 |
| Quạt đứng | 1,05 | | Bàn trà | 0,36 |
| Tủ thờ | 0,95 | | Bậc thang | 0,15 |
| Xe máy (tới tay lái) | 0,95 | | Kệ tivi | 0,42 |
| Tivi (bề ngang) | 0,80 | | Cây mít | 3,5 |

## 4. Nét, màu, ánh sáng
- Nét nền **mảnh hơn và nhạt hơn** nét nhân vật: nền LN 3,5 / 2,2, màu `#5A4433`; nhân vật dùng nâu đậm `#3B2A22`.
- Màu dịu, hơi đục. Tường sơn 2 màu (trên kem, chân tường xanh ngọc). Sàn nhà Bảo: **gạch men trắng vân đá 40×40** (nhà ống xây khoảng năm 2000), lát phối cảnh thật bằng `nen/gach.py` (`san_gach(c, 'men_trang')`). **Không dùng hoa 4 cánh** vì giống y Hẻm Chibi. Còn 5 mẫu khác trong `docs/mau-gach.png` (gạch tàu, bông sao 8 cánh, bông vòng tròn, bàn cờ, đá mài) để dùng cho phim trường khác, ví dụ gạch tàu cho sân sau hay nhà Ngoại.
- Hai khối gỗ đứng chồng trước sau thì **phải khác màu** (tủ thờ nâu đỏ, salon vàng mật), để hai khối không dính.
- Ánh sáng chỉ dùng **mảng phẳng**: bóng chân bầu dục, bóng dưới đồ vật, mảng nắng hình thang, phủ màu theo giờ (`phu_gio`: trưa/chiều/đêm). **Cấm blur, glow, gradient.**

## 5. Chữ trên hình
- Bong bóng thoại trắng nhỏ ở vùng thoại, chữ khóa tô đỏ (`bong_bong` trong `phong_khach.py`).
- Không dán nhãn tiêu đề to giữa cảnh. Chỉ giữ một dòng hook ở 0–2 giây đầu.
- Logo hay poster trong nền không được to quá 1/3 bề ngang tường.

## 6. Danh sách phim trường
| # | Phim trường | Trạng thái | Tình huống chính |
|---|---|---|---|
| 1 | **Phòng khách** (hiên trong · gian thờ · sinh hoạt) | ✅ CHỐT cả 3 góc 29/11 `nen/phong_khach.py` | Má xử án, khách tới, dò wifi, Ba về khuya dắt xe |
| 2 | Tiệm tạp hoá mặt tiền (quầy, sổ nợ, tủ mát, **bàn thờ Thần Tài – Ông Địa** sát đất, cửa sắt kéo, nhìn ra đường) | chưa | Bảo phụ tiệm, ăn vụng bánh, khách mua thiếu |
| 3 | Bếp + nhà sau (**tủ lạnh dán nam châm**, bếp ga, chạn, lu nước, bàn ăn, cửa ra sân) | chưa | Ăn cơm, nấu mì lén, mở tủ lạnh, rửa chén |

**Đồ đặt theo đúng phòng (người dùng sửa 29/11):** phòng khách chỉ có bàn ghế gỗ và tivi để tiếp khách. Tối dắt xe máy vô đậu ở hiên trong, có nhà giăng võng. **Tủ lạnh để trong bếp**, không để phòng khách. Món nào chưa chắc đặt ở phòng nào thì hỏi người dùng trước khi vẽ.

**Luật đặt đồ (người dùng sửa 29/11, lần 2):**
- **Hướng đồ vật theo đường đi vào.** Xe máy dắt thẳng từ cửa vô thì **đậu dọc**: đầu xe hướng ra máy quay, nên vẽ xe nhìn từ đằng trước (`xe_truoc`). Không vẽ xe nằm ngang song song tường. Riêng **đồ dài như võng thì đặt song song tường**: vẽ 2D gần như nhìn thẳng, nên vật dài mà xiên vào chiều sâu sẽ nhìn méo, "sao sao" (người dùng duyệt 29/11). Chỉ vật ngắn hoặc nhìn được chính diện (xe nhìn đầu xe) mới đặt dọc.
- **Không đặt bàn thờ (Thần Tài) ở chỗ để dép, để nón.** Bàn thờ Thần Tài thuộc phim trường tiệm tạp hoá.
- Đồ quen thuộc vẽ theo **ảnh mẫu thật**:
  - Nón bảo hiểm nửa đầu: lưỡi trai đen, lỗ thông gió tròn, đinh tán.
  - Võng xếp: khung inox xám, lưới xanh lá.
- Kệ tạp hoá **xếp theo loại, mỗi món một nhóm 2–3 cái giống nhau đứng cạnh nhau**:
  1. Dầu ăn, nước tương, nước mắm
  2. Bột ngọt, bột nêm
  3. Nước ngọt theo thứ tự coca → pepsi → sting → 7up
  4. Snack
- Hàng hoá mô phỏng **màu và dáng bao bì thật** (Neptune/Simply, Chinsu, Maggi, Nam Ngư, Ajinomoto, Knorr, Aji-ngon, Coca, Pepsi, Sting, 7Up, Oishi, Poca, Lay's). Không vẽ chữ hay logo thật.
| 4 | Phòng Bảo trên lầu (giường, bàn học, góc chơi game, cửa sổ) | chưa | Thức khuya, giả bệnh, học bài |
| 5 | Sân sau (cây mít, ao cá, chuồng gà, dây phơi, võng) | chưa | Con ngỗng nhà Ngoại, hái mít, trốn Má |
| 6 | Đầu xóm / đường trước nhà (tiệm sửa xe chú Sáu, cột điện) – ngoài trời 20% | có bản cũ `dam_gio.py` (tỉ lệ cũ) | Đi học, hàng xóm, chạy trốn |
| 7 | Trường THCS (cổng trường, lớp 8A) | chưa | Họp phụ huynh, kiểm tra |

**Góc máy ngược (người dùng chốt 29/11):** góc 1 (hiên trong, nhìn về phía cửa tiệm) và góc 3 (tivi, cầu thang) là **cặp góc quay ngược nhau**: bước vô từ cửa ở góc 1 là thấy ngay bàn ghế gỗ và tivi ở góc 3. Vì vậy góc 1 không cần bàn ghế, tivi. Chuyển giữa góc 1 và góc 3 thì **cắt cảnh, không lia liền**, dù trên tấm nền chúng nằm cạnh nhau. Lia ngang chỉ dùng giữa 1↔2 hoặc 2↔3.

**Lối ra vào trong nhà:** máy quay nhìn vào tường hông nhà ống, nên **bên trái là phía tiệm/đường, bên phải là nhà sau/cầu thang**. Mọi phim trường trong nhà giữ đúng hướng này.

**Góc 1 bản 5 (29/11):** đã **bỏ võng** (vướng). Còn lại cửa tiệm với kệ 4 tầng, nón bảo hiểm, áo mưa, kệ giày 3 ngăn, lịch, đồng hồ, chổi lông gà. Thêm **"kho tạm" của tiệm** để lấp chỗ trống (chồng thùng mì, két nước ngọt). **Không để bình gas, bao gạo ở phòng khách**: hai món này thuộc bếp hoặc tiệm. **Không đặt ghế hay đồ chắn ngay lối đi**: không ai để ghế giữa đường. Chỗ trống thì lấp bằng đồ ngắn, đúng nếp của gia đình đó, không dùng vật dài. Ban đêm có thêm 2 xe đậu dọc.
- Logo trên đồ vật nhỏ phải **to và đậm** mới thấy trên điện thoại: móc Nike, 3 sọc Adidas, chữ biti's.
- Mọi chi tiết (kể cả quai dép) đều phải có nét viền, không để nét trơ.
- Đồ vật quen phải **nhìn ra ngay là món gì**. Ví dụ dép tổ ong vẽ theo ảnh mẫu: màu vàng kem, đế xuồng, quai bản to đục lỗ hình thoi, hở mũi, hở gót (`dep_to_ong`).

## 7. Đặt người và đồ vật trong cảnh (chốt 03/12/2026, sau góp ý tập 05)
- **Vẽ theo độ sâu:** mọi thứ trên mặt đất (người, nong, ghế, xe, con vật) xếp theo **y chân**: xa (y nhỏ) vẽ trước, gần (y lớn) vẽ sau. Không bao giờ "vẽ hết đồ rồi vẽ người đè lên".
- **Vùng chiếm chỗ:** mỗi đồ vật đặt trên đất có một hình chữ nhật chiếm chỗ (bề ngang × bề sâu). Chân người không được nằm trong vùng đó → đứng **bên cạnh** hoặc **phía trước**. Chạy thử (`--thu`) phải báo lỗi nếu chồng.
- **Kiểm tra mắt:** người đứng sau đồ vật thì đồ phải che chân/người; chân người không được rơi trúng mặt ghế/mặt bàn (nhìn như đứng lên trên).
- **Đồ cầm tay** đặt theo toạ độ bàn tay, giơ ngang ngực/trước mặt; không giơ ngang vành nón (nhìn như cắm vào nón).
- **Quay lưng:** dùng `tt['sau']=True` (đầu vẽ thật bằng `toc_sau`), không úp hình đè lên mặt.
