# Prompt Gemini – phim trường (nền chính) series Gia đình miền Tây

> Luật #30 (01/12): nền chính = **prompt Gemini → người dùng tạo ảnh ref → Claude vẽ lại bằng code** theo ref.
> Ảnh Gemini **chỉ làm mẫu**, không dán vào phim. Lưu ref vào `docs/mau-tapNN/ref-<ten-nen>.png`.

## Khung chung (dán đầu mọi prompt)
- Tỉ lệ ảnh **ngang rộng ~27:16** (nền 3240×1920 = 3 góc máy dọc 9:16 ghép lại: TRÁI · GIỮA · PHẢI).
- Góc nhìn **thẳng chính diện như sân khấu sitcom**, mắt ngang tầm người lớn, phối cảnh nhẹ, sàn chiếm ~1/3 dưới.
- Style **2D hoạt hình phẳng (flat cel-shading)**, viền nâu đậm đều nét, màu phẳng 1 lớp bóng, **không gradient, không blur, không glow, không chữ, không logo, không người**.
- Đồ vật **to, rõ, đúng cỡ** để nhân vật chibi (người lớn ≈ 28% chiều cao khung) đứng vào.

## 1. Tiệm tạp hóa (trong tiệm) – dùng sau khi chốt kịch bản tập mới
```
Wide flat 2D cartoon background, aspect ratio 27:16, straight-on stage view like a sitcom set,
interior of a small family grocery shop (tiệm tạp hóa) in a riverside town in the Mekong Delta, Vietnam, late morning light.
LEFT third: open folding iron gate (cửa sắt kéo) to the street, a clear empty walkway from the door into the shop, a parked Honda Wave scooter and green trees visible outside.
MIDDLE third: tall metal shelves full of colorful everyday goods (instant noodle packs, fish sauce bottles, cooking oil, detergent, rice bags on the floor),
several vertical strings of snack bags and 3-in-1 coffee sachets hanging from the ceiling down to shoulder height, a red cold-drink fridge with glass door.
RIGHT third: a low glass display counter with candy jars, a small calculator, a notebook and a tin biscuit box on top, a plastic stool behind it,
a small red Thần Tài altar on the wall corner, a beaded curtain doorway leading to the back of the house.
White marble-look ceramic floor tiles, light mint-green walls with a darker lower band, a ceiling fan, a fluorescent tube light.
Leave open floor space in front of every section for characters to stand. No people, no text, no logos, no watermark.
Flat cel-shaded cartoon style, thick even dark-brown outlines, flat colors, simple single-tone shadows, no gradients, no blur, no glow.
```
## 2. Phòng Thanh (trên lầu) – tập 03 "Má mà kiếm ra là biết tay Má!"
**Công thức: ẢNH REF (phong cách) + RULE + MÔ TẢ.** Đính kèm ảnh `nen/phong-khach-co-nguoi.png` vào Gemini rồi dán nguyên khối dưới:
```
[STYLE REFERENCE]
Use the attached image ONLY as the style reference: copy exactly its drawing style – flat 2D vector cartoon,
thick even dark-brown outlines, flat fills with one simple darker shade, warm cream / mint-green / wood-brown palette,
white marble-look floor tiles with thin grey veins, clean simple shapes. The people in the reference are only there
to show the scale of furniture relative to the characters – do NOT draw any people.

[RULES]
- Wide landscape image, aspect ratio about 27:16, straight-on front view like a sitcom stage, eye level of an adult, mild perspective, floor fills the bottom third.
- Same scale as the reference: furniture sized so a chibi adult character would be about 28% of the image height.
- Leave open floor space in front of every piece of furniture for characters to stand and walk.
- No people, no animals, no text, no letters, no logos, no watermark.
- No gradients, no blur, no glow, no realistic lighting, no photo textures.

[DESCRIPTION]
The bedroom of a 13-year-old boy on the upper floor of a narrow tube house in a small riverside town in the Mekong Delta, Vietnam, early morning, sunlight through the window.
LEFT third: a small wooden study desk against the wall with a stack of textbooks, a pencil cup and a desk lamp; a blue plastic chair in front of it
with a school backpack hanging on its backrest; a round wall clock above the desk; a football poster (no text) on the wall.
MIDDLE third: a tall two-door wooden wardrobe with both doors wide open, a few shirts hanging inside; next to it a simple wooden single bed
with a flower-pattern sheet, one pillow and a folded blanket, a white mosquito net tied up above the bed.
RIGHT third: a window with metal security bars and a green tree outside; at the far right an open wooden door leading out to the top of a tiled
staircase going down (the first steps and a dark-green metal railing visible through the doorway).
Walls light pale-yellow with a mint-green lower band, white ceramic floor tiles, a fluorescent tube light on the ceiling.
```
> ⚠️ Bản 1 (ngang 27:16) đã BỎ 01/12: phòng ra rộng như hội trường, không hợp phòng ngủ nhà ống. Dùng bản 2 dưới.

## 2b. Phòng Thanh – bản 2 DỌC 9:16, phòng nhỏ chật (01/12)
Phòng ngủ nhà ống chỉ ~3 m × 3,5 m → vẽ **một khung dọc**, phối cảnh 1 điểm tụ (thấy tường sau + 2 tường hông), đồ sát nhau, sàn trống ít ở giữa.
Bố cục: **TRÁI** giường đơn dọc tường trái (đầu giường ở tường sau) + mùng vén · **SAU** cửa sổ song sắt, bàn học kê dưới cửa sổ, ghế nhựa treo cặp, đồng hồ, poster · **PHẢI** gần tường sau là cửa phòng mở ra đầu cầu thang (lan can xanh, đi xuống), gần máy là tủ áo 2 cánh mở (bị mép khung cắt bớt).
Đính kèm `nen/phong-khach-co-nguoi.png` làm ref style, dán:
```
[STYLE REFERENCE]
Use the attached image ONLY as the style reference: copy exactly its drawing style – flat 2D vector cartoon,
thick even dark-brown outlines, flat fills with one simple darker shade, warm cream / mint-green / wood-brown palette,
white marble-look floor tiles with thin grey veins, clean simple shapes. The people in the reference are only there
to show the scale of furniture relative to the characters – do NOT draw any people.

[RULES]
- VERTICAL portrait image, aspect ratio 9:16.
- One-point perspective looking straight into a SMALL room from the doorway side: we see the back wall in the middle
  and both side walls angled toward the viewer. Camera at adult eye level.
- The room is small and cozy-cramped, about 3 m wide and 3.5 m deep: furniture close together, only a small open
  floor area in the middle-bottom of the image (enough for two characters to stand).
- Same scale as the reference: furniture sized so a chibi adult character would be about 28% of the image height.
- No people, no animals, no text, no letters, no logos, no watermark.
- No gradients, no blur, no glow, no realistic lighting, no photo textures.

[DESCRIPTION]
The small bedroom of a 13-year-old boy on the upper floor of a narrow tube house in a riverside town in the Mekong Delta, Vietnam,
early morning, soft sunlight through the window. Lived-in and a bit messy.
LEFT WALL: a simple wooden single bed running along the left wall, headboard against the back wall, foot of the bed toward the viewer;
thick mattress with a flower-pattern sheet, a puffy pillow at the head, a thick folded blanket at the foot;
a white mosquito net neatly rolled up and tied with strings to hooks on the wall above the bed.
BACK WALL: a window with metal security bars and a green tree outside, in the middle of the back wall;
under the window a small wooden study desk with a stack of textbooks, a pencil cup and a desk lamp;
a blue plastic chair pulled out in front of the desk with a blue school backpack hanging on its backrest;
a round wall clock and a football poster (no text) on the back wall beside the window.
RIGHT WALL: near the back corner, an open wooden door leading out to the top of a tiled staircase going DOWN
(dark-green metal railing and the first steps visible through the doorway);
closer to the viewer on the right wall, a tall two-door wooden wardrobe with both doors open and shirts hanging inside,
partly cut off by the right edge of the image.
Walls light pale-yellow with a mint-green lower band, white ceramic floor tiles, a fluorescent tube light on the ceiling.
```

## 3. BỐI CẢNH TO – Tầng trệt nhà Thanh, mặt cắt dọc (tập 06 "Mái tôn dột", luật #54)
Bối cảnh 4320×2160 (**tỉ lệ 2:1**). Khung 9:16 sẽ trượt trên đó nên ảnh phải **đầy đủ cả trần lẫn sàn**, đồ đặt đúng vị trí theo bảng trong `kich-ban/06-mai-ton-dot.md`. Ref lưu: `docs/mau-tap06/ref-tang-tret.png` (ngày) và `ref-tang-tret-toi.png` (tối).
Đính kèm `nen/phong-khach-co-nguoi.png` làm ref style, dán:
```
[STYLE REFERENCE]
Use the attached image ONLY as the style reference: copy exactly its drawing style – flat 2D vector cartoon,
thick even dark-brown outlines, flat fills with one simple darker shade, warm cream / mint-green / wood-brown palette,
white marble-look floor tiles with thin grey veins, clean simple shapes. The people in the reference are only there
to show the scale of furniture relative to the characters – do NOT draw any people.

[RULES]
- Very wide landscape image, aspect ratio exactly 2:1.
- Straight-on side view of the WHOLE ground floor of a long narrow tube house, like a cutaway dollhouse / sitcom stage:
  we look at the long side wall; the house runs from LEFT (street front) to RIGHT (back kitchen). Mild perspective, adult eye level.
- Show the FULL height: floor at the bottom (~13% of the image height is floor), walls, and the ceiling area at the top:
  NO flat ceiling – we see the underside of a corrugated metal roof (tôn) with dark wooden rafters and purlins, top ~25% of the image.
- Scale: an adult chibi character would be about 25% of the image height. Doors about 40% of the image height.
- Leave open floor space in front of everything for characters to walk the whole length of the house.
- No people, no animals, no text, no letters, no logos, no watermark.
- No gradients, no blur, no glow, no realistic lighting, no photo textures.

[DESCRIPTION]
Ground floor of a modest family tube house in a riverside town in the Mekong Delta, Vietnam, late afternoon, grey rainy sky outside.
The corrugated metal roof is old: rusty orange-brown streaks and patches on the metal sheets; three round dark water-stain spots
on the roof underside above the middle of the living room.
From LEFT to RIGHT:
1) (left 20%) The back end of the family grocery shop: a folding iron gate (cửa sắt kéo) pulled half down with a padlock hasp,
   the wet street and rain visible through the gap; a red Honda Wave scooter parked inside; a low shop counter;
   on the wall near the gate a metal hook holding a RED open-face motorbike helmet.
2) (next 45%) The living room: a carved wooden sofa set with cushions against the back wall; a round wall clock above it;
   a low wooden TV cabinet with an old black flat TV on top (right side of the living room); a potted plant;
   a red plastic stool beside the TV cabinet; colorful patterned cement tiles (gạch bông) on the floor.
3) (next 12%) The foot of a tiled staircase going UP to the right with a dark-green metal railing;
   under the stairs three aluminium basins (thau nhôm) stacked together.
4) (right 23%) A small simple kitchen: a wooden counter with an electric rice cooker and its inner pot full of washed rice beside it;
   under the counter a plastic washing basin full of pots and pans soaking in water; a big glazed clay water jar (lu sành)
   with a coconut-shell ladle (gáo dừa) on its lid; a mop leaning in the corner; a back door.
Walls light pale-yellow with a mint-green lower band, a fluorescent tube light on the wall.
```
> ✅ **Bản gộp 1 prompt ra 2 ảnh (ngày + tối) cho agent Google Flow:** `docs/mau-tap06/prompt-boi-canh-tang-tret.md` – dùng file này.
> Ảnh Gemini chỉ làm mẫu; Claude vẽ lại bằng code, đặt đồ theo **toạ độ trong kịch bản** (ưu tiên toạ độ nếu ảnh lệch).

**Ghi chú khi vẽ lại bằng code:** giữ bố cục 3 phần theo ref; kích thước theo `nen/thuoc.py`; sàn dùng `gach.san_gach(c,'men_trang')` (đã chốt); dây snack đáy ≤ tầm với Thanh (y ≈ 850); quầy KHÔNG chắn lối đi (luật #26).
