# Bảng nền – Ở HIỀN (bản 2, khớp kịch bản bản 3 và style chibi)

> ⚠️ **24/11/2026: prompt trong file này đã hết hiệu lực** (gọi ánh sáng nên ảnh ra kiểu 3D). Dùng `phong-cach/prompt-gemini.md`. File này chỉ còn giá trị để xem danh sách nền và mô tả cảnh.

Nền do Gemini tạo, mỗi cảnh một nền. Tổng: **10 ảnh Gemini** (N1–N10) + **1 nền tùy chọn** (N0). Nền đen mở đầu/kết không cần Gemini, làm bằng code.

## Luật chung cho mọi nền
- Phẳng: màu đều, không gradient, không blur, không glow, không bóng mờ.
- Viền đậm đều quanh các vật chính (cửa, bàn, giường, cổng, hòm).
- Hình khối đơn giản, ít chi tiết nhỏ li ti, để nhân vật đầu to nổi lên.
- Bảng màu ấm, dịu: nâu đất, xanh rêu, vàng rơm, kem nhạt, chàm đậm (điểm nhấn).
- Góc nhìn ngang (side view), tầm mắt ngang người.
- **Chừa khoảng trống bên trái và phải** để nhân vật đi ngang.
- Không người, không nhân vật, không chữ (Gemini hay tự vẽ bảng hiệu/chữ: loại ảnh đó, tạo lại).
- Tỉ lệ 16:9 ngang.

## Prompt gốc (dán đầu mọi prompt nền)
> Flat 2D cartoon illustration, limited animation background, chibi-friendly simple shapes, 1940s Vietnamese rural setting, muted warm palette (earthy brown, moss green, straw yellow, light cream, dark indigo accents), flat colors, no gradient, no blur, no glow, no soft shadows, thick uniform dark outline on main objects, side view at eye level, leave empty open space on the left and right for characters to walk, no people, no characters, no text, wide 16:9 landscape.

---

## Danh sách nền

### N1 – Sân nhà gạch, buổi sáng (cảnh 1)
- **Mô tả:** sân trước nhà gạch đỏ nâu, cửa gỗ hai cánh đóng ở giữa, cổng tre bên trái, tường gạch thấp chạy ngang, chum nước đất nung bên tường, vài chậu cây. Ánh nắng sớm từ góc trên bên trái.
- **Prompt:**
> [gốc] + a small brick house courtyard, a closed wooden double door in the center, a bamboo gate on the left, a low brick yard wall, a clay water jar against the wall, two small potted plants, morning sun low in the upper left corner.

### N2 – Trong nhà, giường tre (cảnh 2)
- **Mô tả:** nhà nghèo, trong phòng có giường tre giữa khung với chiếu rơm, cửa sổ nhỏ có song gỗ, bàn gỗ thấp có đèn dầu đất. Sàn đất nện, vách tre. Ánh sáng dịu, nhỏ.
- **Prompt:**
> [gốc] + interior of a poor rural house, a bamboo bed with a straw mat in the center, a small square window with wooden bars, a low wooden table with a clay oil lamp, a bamboo wall panel, packed earth floor, dim warm light.

### N3 – Sân có thúng (cảnh 3)
- **Mô tả:** cùng sân với N1 (cùng tường gạch, cửa gỗ, cổng tre) để khán giả nhận ra cùng một nhà. Giữa sân đặt một cái thúng tre tròn lớn, vài lá khô rải rác. Không khí: nhộn nhịp nhưng nghèo.
- **Prompt:**
> [gốc] + the same brick house courtyard as the morning courtyard (same wooden double door, same brick yard wall, same bamboo gate on the left), a large round woven bamboo basket on the ground in the center, a few dry leaves scattered on the dirt, empty courtyard, midday light.

### N4 – Vườn rau, hai nửa (cảnh 4)
- **Mô tả:** vườn rau chia đôi rõ ràng theo chiều dọc. **Nửa trái:** luống đất đã nhổ sạch, gọn. **Nửa phải:** luống còn đầy cỏ dại. Hàng rào tre phía sau, mặt trời to ở góc trên bên phải. Đây là hình ảnh chính của cảnh: làm xong phần mình, phần người khác vẫn còn nguyên.
- **Prompt:**
> [gốc] + a vegetable garden split into two halves, the left half has neat cleared soil rows with no weeds, the right half has the same rows overgrown with dense weeds, a bamboo fence behind, a bright sun in the upper right corner.

### N5 – Nhà trong, hòm gỗ (cảnh 5)
- **Mô tả:** phòng khách nhà giàu vừa phải, ở giữa là cái hòm gỗ to, màu nâu sẫm, có khóa sắt và nắp. Treo một đèn dầu nhỏ trên tường tre. Tủ gỗ có vài hũ. Cửa sổ có chấn song tre. Đây là nơi "chìa khóa" đổi tay.
- **Prompt:**
> [gốc] + interior room of a rural house, a large dark wooden chest with iron latch and lock in the center, a small hanging oil lamp on the bamboo wall, a wooden cabinet with a few clay jars, a window with bamboo shutters.

### N6 – Cổng và sân, cây đa (cảnh 6)
- **Mô tả:** cùng sân với N1 nhưng cổng tre **mở** bên trái. Lối đất dẫn từ cổng vào sân. Dưới gốc cây lớn có một chiếc ghế dài gỗ đơn sơ. Buổi chiều, nắng nhạt. Dùng cho cảnh Nhu đứng một mình và người đàn ông đi từ cổng vào.
- **Prompt:**
> [gốc] + the same brick house courtyard (same wooden double door, same brick yard wall), the bamboo gate on the left is wide open, a dirt path leading from the gate into the yard, a large old tree on the right with a simple wooden bench under it, afternoon light.

### N7 – Nhà chồng, bàn sổ và giường (cảnh 7)
- **Mô tả:** nhà chồng khá giả (tiền của mẹ Nhu bỏ ra). Bàn gỗ dài chất đầy sổ sách, có nghiên mực và bút lông. Phía sau có giường gỗ chạm, màn treo. Một đèn dầu nhỏ đang cháy trên bàn (dùng cho cảnh ban đêm). Tranh treo nhỏ trên tường.
- **Prompt:**
> [gốc] + interior of a well-off house, a long wooden table covered with account ledgers, an inkwell and a brush, a carved wooden bed behind a hanging curtain, a small oil lamp burning on the table, a simple hanging scroll on the wall.

### N8 – Gian nhà mẹ đẻ (cảnh 8)
- **Mô tả:** gian nhà cũ của mẹ Nhu, nhà đơn sơ. Cửa gỗ phía sau hé mở. Bàn thờ gia tiên đơn giản có bát hương và nhang, **không có ảnh chân dung**. Ghế gỗ thấp, sàn gỗ cũ, ánh sáng yếu từ cửa sổ nhỏ.
- **Prompt:**
> [gốc] + the old family house interior, a wooden door at the back slightly open, a simple ancestor altar with an incense burner and incense sticks (no portraits), low wooden benches, an old wooden floor, dim light from a small window.

### N9 – Trong nhà chồng, cửa hẹp (cảnh 9, đoạn kết giữa)
- **Mô tả:** **bản sửa:** là **bên trong** nhà chồng (kịch bản ghi "Nhu đứng một mình trong nhà"), không phải cổng ngoài. Một cánh cửa gỗ cao ở giữa, khép hờ, để lộ một vệt sáng hẹp. Phần còn lại của phòng tối, màu đậm phẳng. Cảnh cửa khép dần, ánh sáng thu thành vệt mỏng.
- **Prompt:**
> [gốc] + interior hallway of a house, a tall wooden door in the center half closed with a narrow vertical strip of light coming through the gap, the rest of the room in dark flat brown, wooden floor.

### N10 – Cửa sổ nhà chồng, buổi chiều (kết bài)
- **Mô tả:** cùng nhà chồng với N7 nhưng nhìn về cửa sổ lớn. Chấn song gỗ mở, ánh chiều vàng rơm đổ vào thành **mảng màu phẳng** trên sàn (không phải hiệu ứng sáng mờ). Một chiếc ghế gỗ thấp cạnh cửa sổ. Dùng cho cảnh Nhu ngồi một mình ở kết.
- **Prompt:**
> [gốc] + interior room of a house, a large wooden window with open bamboo shutters, late afternoon straw-yellow light entering as flat solid color shapes on the wooden floor (no glow), a low wooden stool beside the window, a plain wall.

---

## Nền tùy chọn (N0 – bên lề mở đầu)
Dùng cho đoạn [BÊN LỀ] Hà Nội 1943 ở cảnh 1. Nếu không làm, dùng N1 và để phần bên lề là thẻ chữ/giọng kể.
- **Mô tả:** phố Hà Nội thời Pháp thuộc: nhà hai tầng mặt tiền kiểu Pháp, mái ngói, một sạp báo với chồng báo xếp, vài chiếc xe đạp dựa tường. Không người.
- **Prompt:**
> [gốc] + a 1940s Hanoi street, two-story French colonial building facades with tile roofs, a newspaper stall with stacked newspapers, a bicycle leaning against the wall, no people.

---

## Tình trạng nền (cập nhật 24/11/2026, bộ style phẳng mới)

Ảnh nằm trong `ref/landscape/`, cỡ 2752×1536. Mọi ảnh còn logo Gemini ✦ ở góc phải dưới: khi dựng video thì che bằng code (bảng `NEN` trong `build.py`).

| Mã | Dùng cho | Ghi chú | File | Tình trạng |
|---|---|---|---|---|
| N1 | Cảnh 1 | Sân nhà | `san_nha_a7776232_2K.png` | ✅ Đạt. Mặt đất và chum hơi loang kiểu màu nước, chấp nhận được. **Là ảnh gốc để sửa ra N3, N6** |
| N2 | Cảnh 2 | Trong nhà giường tre | — | ⏳ Chưa có |
| N3 | Cảnh 3 | Sân có thúng (cùng sân N1) | — | ⏳ Chưa có. Đính kèm `san_nha` rồi sửa |
| N4 | Cảnh 4 | Vườn chia hai nửa | — | ⏳ Chưa có |
| N5 | Cảnh 5 | Hòm gỗ | — | ⏳ Chưa có |
| N6 | Cảnh 6 | Cổng mở, cây đa | — | ⏳ Chưa có. Đính kèm `san_nha` rồi sửa (cổng trong `san_nha` đã hé sẵn) |
| N7 | Cảnh 7 | Nhà chồng, bàn sổ, giường | — | ⏳ Chưa có |
| N8 | Cảnh 8 | Gian nhà mẹ đẻ | `gian_tho_16864367_2K.jpg` | ✅ Đạt, phẳng sạch nhất bộ. Bàn thờ không ảnh, cửa ở bên trái. Câu đối trên tranh treo là chữ, để nhỏ nên tạm chấp nhận |
| N9 | Cảnh 9 | Trong nhà chồng, cửa hẹp (đã sửa từ "cửa ngoài") | — | ⏳ Chưa có |
| N10 | Kết bài | Cửa sổ nhà chồng, chiều | — | ⏳ Chưa có |
| N0 | Bên lề cảnh 1 | Tùy chọn | — | ⏳ Chưa có |

### Nền thêm (người dùng tạo 24/11, ngoài danh sách N1–N10)

| Mã | Nền | File | Tình trạng | Có thể dùng cho |
|---|---|---|---|---|
| N11 | Hiên nhà gỗ, chiếu, đôi dép | `hien_nha_a992499c_2K.jpg` | ✅ Dùng được, vân gỗ nhẹ | Chuyển cảnh trong nhà Nhu, Nhu ngồi hiên |
| N12 | Ngõ tre, cổng làng | `ngo_lang_v2_95248f16_2K.jpg` | ✅ Dùng được, cỏ và đất hơi có vân | Cảnh 8 "cửa ngõ" (Nhu rời nhà mẹ đẻ), về nhà chồng |
| N13 | Cánh đồng lúa, bờ ruộng | `canh_dong_805de6ba_2K.jpg` | ✅ Dùng được. Phối cảnh nhìn sâu (không ngang), hợp làm cảnh mở/đệm | Mở đầu "làng quê miền Bắc", cảnh đệm thời gian |
| N14 | Nhà bếp, kiềng nồi, chum | `nha_bep_1e29c893_2K.jpg` | ❌ **Sửa lại**: tường loang khói đen chuyển màu. Dán câu sửa "Còn bóng/sáng tối/texture" trong `phong-cach/prompt-gemini.md` | Nhu làm việc nhà (cảnh 2–4) |

**Video 40s** (`video/o-hien-40s/`) cần N6, N3, N10, đều chưa có bản mới.

**Tổng: 10 ảnh bắt buộc + 1 tùy chọn.** Đã đạt 2/10 (N1, N8), thêm 3 nền phụ đạt (N11–N13), 1 nền phụ cần sửa (N14).

Có thể giảm còn 9 nếu bỏ N3 và vẽ thúng bằng code đặt lên N1. Không nên bỏ N10 vì kết phải khác về ánh sáng.

**Cảnh 6 có "phòng khách" về sau trong kịch bản.** Bản này giữ cảnh cầu hôn ở sân (N6), để không thêm nền. Nếu muốn cảnh trong nhà, thêm một nền N6b là phòng khách nhà Nhu.

**Lưu ý khi tạo:** mỗi nền tạo ra nhiều bản, chọn bản đúng bố cục (có khoảng trống hai bên, không người, không chữ). Gửi ảnh đẹp nhất của từng mã, ghi rõ mã (N1…N10).
