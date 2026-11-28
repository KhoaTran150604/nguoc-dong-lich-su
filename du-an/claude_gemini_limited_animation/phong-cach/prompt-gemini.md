# Phong cách vẽ – bộ prompt Gemini (chốt 24/11/2026)

Mục tiêu: **2D phẳng kiểu sticker vector**, giống ảnh mẫu ông già nền xanh. Áp dụng cho **cả nhân vật lẫn nền**, để hai thứ đặt cạnh nhau không lệch chất.

## Vì sao bộ ảnh cũ trông "3D"

1. **Prompt cũ gọi ánh sáng**: "morning sun", "dim warm light", "afternoon light", "light entering…". Gemini hiểu thành nắng, bóng đổ, chuyển sáng tối, nên vật nào cũng ra khối 3D.
2. **Chỉ ghi "no gradient" là không đủ.** Gemini vẫn tự thêm bóng mềm, vệt bóng trên tóc/vải, hạt giấy (texture), từng viên gạch một.
3. **Không đính kèm ảnh mẫu**, nên Gemini dùng nét mặc định của nó (bán 3D, mượt).

Cách khắc phục: **luôn đính kèm ảnh mẫu**, kèm một **khối STYLE cố định** dán nguyên văn, không dùng từ chỉ ánh sáng, và có **câu "LÀM PHẲNG"** để sửa khi ảnh ra vẫn còn bóng.

## Ảnh mẫu (luôn đính kèm vào Gemini)

| File | Dùng cho |
|---|---|
| `phong-cach/mau/nhan-vat-mau.png` | Mẫu nét **nhân vật** (ông già nền xanh). Đính kèm khi tạo mọi nhân vật **và** khi tạo nền đầu tiên. |
| `phong-cach/mau/ban-tay-mau.png` | Mẫu **bàn tay ảo**: bàn tay ngắn đến cổ tay, xoè/ngửa, đưa ra gần nhân vật, không có ống tay áo dài. Sẽ vẽ lại bằng code. |
| `phong-cach/mau/nen-mau.png` | Mẫu **nền** (nhà mặt tiền + sân, chốt 26/11/2026). Đính kèm file này cho **mọi** nền từ nay. |

## Bảng màu (đo từ ảnh mẫu)

- **Viền:** đen `#050404`, một độ dày.
- **Nhân vật:** da `#F9D0B1` · má hồng phẳng · nâu đỏ `#6C3436` · đen than `#2F2633` · kem `#F3DAC7` · tóc xám `#757077`.
- **Nền** (nhạt và ít bão hoà hơn nhân vật, để nhân vật nổi lên): trời kem `#F3E6C8` · ngói/gạch `#B5553A` · vách vữa `#E8D3A8` · gỗ `#7A5236` · gỗ sẫm `#4A3128` · lá `#6E8B4A` / `#4C6B3A` · đất sân `#C99A62` · tre rơm `#D9B66A`.

## Quy trình trên Gemini web

1. Mở **chat mới** cho mỗi nhân vật hoặc mỗi nền, để không bị lây nét từ ảnh trước.
2. **Đính kèm ảnh mẫu** theo bảng trên.
3. Dán **khối STYLE** (nguyên văn), rồi dán **dòng nội dung** của nhân vật/nền đó ngay bên dưới.
4. Nếu ảnh ra còn bóng/sáng tối/mặt kiểu anime: dán câu sửa ở mục **Câu sửa** bên dưới (sửa ngay trên ảnh vừa ra, không tạo lại từ đầu).
5. Ảnh đạt thì chấm nhanh theo **Checklist**, rồi lưu vào `ref/character/` hoặc `ref/landscape/` với đúng tên mã.

---

## A. NHÂN VẬT

> ✅ **Cách đang dùng (24/11/2026): sửa từ nhân vật gốc.** Đính kèm `phong-cach/mau/nhan-vat-goc.png` (Nhu ver2, nền giấy), mô tả ngắn những điểm khác (tóc, mặt, áo). Prompt gộp cả nhà: **`phong-cach/prompt-nhan-vat-v2.md`**. Khối STYLE bên dưới chỉ dùng khi cần tạo nhân vật từ đầu.

### Khối STYLE nhân vật (dán nguyên văn)

```
Match the drawing style of the attached reference image exactly: same line weight, same flat colors, same simple icon-style face, same chibi proportions.

Flat 2D vector sticker illustration. Thick uniform black outline (#050404) around every shape, the same line weight everywhere. Flat solid color fills only: no gradients, no soft shading, no shadow shapes, no highlights or shine on hair, skin or fabric, no rim light, no blur, no glow, no texture, no paper grain.

FACE: eyes are two solid black ovals with one small white dot each, no eyelashes, no eyelid lines, no eyeliner. Thick simple curved eyebrows of uniform width. Tiny nose as one short line. Mouth as one simple curved line. Cheeks are two flat solid pink circles with hard edges. Skin is one single flat color with no contour or shadow anywhere.

BODY: big head sitting directly on the shoulders, no neck. Simple rounded body block, arms resting close to the sides.

BACKGROUND: one solid flat pure green color (#00FF00) filling the whole image, no floor, no shadow under the feet, no vignette. One character only, full body, centered, front view. No text, no watermark, no border.
```

### Dòng nội dung từng nhân vật (dán sau khối STYLE)

- **Nhu:** `CHARACTER: a small thin Vietnamese young woman, rural northern Vietnam in the 1940s. Dark brown headband tied in a knot at the back of the head, dark hair in a low bun. Gentle quiet face with a soft closed smile. Sleeveless maroon top (#6C3436) with a brown cloth sash tied at the waist, long black skirt (#2F2633).`
- **Mẹ:** `CHARACTER: a tired Vietnamese mother about 50 years old, rural 1940s. Brown cloth headscarf wrapped around the head, dark hair. Stern, weary face with a slightly turned-down mouth. Loose brown blouse and black trousers, slightly stooped posture.`
- **Bố (ông già):** dùng lại chính ảnh mẫu. `Redraw the attached character exactly as he is. Only change the background to one solid flat pure green color (#00FF00), with no shadow under the feet.`
- **Anh trai (bé, 2 tuổi):** `CHARACTER: a chubby Vietnamese toddler about 2 years old. Short dark hair, mouth wide open crying, two simple tear drops. Short brown shirt, bare legs.`
- **Anh trai (lớn):** `CHARACTER: a stern young Vietnamese man in his twenties, rural 1940s. Short dark hair, frowning face with thick angled eyebrows. Plain brown shirt and black trousers, broad shoulders.`
- **Nhượng (em gái):** `CHARACTER: a sharp, confident Vietnamese young woman, rural 1940s. Dark hair in a high bun, small earrings. Sly half smile, eyebrows slightly raised. Light blue tunic (#8EC3E6) and black trousers.`
- **Em nhỏ:** `CHARACTER: a small Vietnamese child about 5 years old. Short dark hair, cheerful face. Short brown shirt and brown shorts, barefoot.`
- **Chồng:** `CHARACTER: a lazy Vietnamese man about 35 years old, a fallen gentleman of the 1940s. Untidy dark hair, light stubble drawn as a few dots, smug half-closed eyes. Worn faded grey-brown long tunic, empty hands.`
- **Vợ hai:** `CHARACTER: a pretty, cunning Vietnamese young woman about 25 years old, 1940s. Elegant dark hair bun with a red ribbon, red lips, sly smile. Bright red tunic (#C8302E) and black trousers.`

**Ảnh nghiêng (để đi ngang):** sau khi ảnh đứng đạt, gõ tiếp ngay trong chat đó:
`Now draw the same character in side view, facing right, same size, same style, same green background.`

---

## B. NỀN

> ⚠️ **26/11/2026: khối STYLE bên dưới (bản 24/11, "hoàn toàn phẳng không texture") đã hết hiệu lực, thay bằng bản mới ngay sau đây** — đã test thật trên Gemini (ảnh phòng ngủ), người dùng xác nhận đạt phong cách và **chốt dùng xuyên suốt mọi ảnh nền từ nay**. Khác biệt chính: bản mới **cố ý cho nét hơi run/lệch tay + rải vài nét vỡ rời rạc** trên các mảng lớn (sàn, tường, vân gỗ), thay vì tuyệt đối mượt như bản cũ. Luôn dán **đủ cả 3 phần: ảnh mẫu `nen-mau.png` + khối STYLE này + dòng SCENE** — đừng chỉ đính ảnh mẫu rồi bỏ qua khối STYLE, phong cách "lệch tay có kiểm soát" này tinh tế, dễ trôi nếu thiếu chữ nhắc lại mỗi lần.

### Khối STYLE nền (bản 26/11/2026, dán nguyên văn)

```
Match the drawing style of the attached reference image exactly: same flat muted color palette, same hand-inked outline quality.

Flat 2D illustration, drawn by hand with ink, NOT a smooth vector cartoon and NOT clean digital animation style. The main outline around every large shape (walls, roofs, furniture, windows, door frames) must stay closed and continuous, but intentionally slightly shaky and uneven — a little wobble in the line, never a perfectly straight or perfectly smooth curve, like a real pen in a real hand.

On top of that, scatter small separate broken ink marks — short dashes, tiny cracks, little flecks — across large flat areas (floor, walls, fabric, wood grain, dirt). These small marks are irregular and disconnected on purpose, never a repeating pattern, never a smooth texture fill.

Flat solid color fills only: no gradient, no soft shading, no glow, no blur. A ledge, eave, shelf or wall corner may have ONE flat darker tone on its underside as a simple hard-edged graphic shadow — everywhere else is one flat color per shape.

Muted, slightly desaturated warm palette: warm taupe/greige, dark reddish-brown wood and roof, pale cream, dusty mustard and terracotta accents, soft sage green, pale sky blue. No bright saturated colors, no pure white, no pure black except the outline.

No people, no animals, no text, no logos, no watermark. Wide 16:9 landscape, straight-on eye-level view, static composition.
```

### Dòng nội dung từng nền (dán sau khối STYLE)

- **N1 Sân nhà:** `SCENE: the front courtyard of a small one-storey brick house with a terracotta tile roof. A closed wooden double door in the center, a bamboo gate on the left, a low brick yard wall, a clay water jar against the wall, two small potted plants, a few banana trees behind the wall. Pale cream sky.`
- **N2 Trong nhà, giường tre:** `SCENE: inside a poor rural house. A bamboo bed with a straw mat in the center, a small square window with wooden bars, a low wooden table with a small clay oil lamp, woven bamboo wall panels, packed earth floor.`
- **N3 Sân có thúng:** đính kèm **N1 đã đạt** và gõ `Edit the attached courtyard: keep everything the same, and add one large round woven bamboo basket on the ground in the center and a few dry leaves on the dirt.`
- **N4 Vườn rau hai nửa:** `SCENE: a vegetable garden split into two halves. The left half has neat cleared soil rows with no weeds. The right half has the same rows overgrown with dense weeds. A bamboo fence behind, a few trees. Pale yellow sky.`
- **N5 Hòm gỗ:** `SCENE: inside a rural house. A large dark wooden chest with an iron latch and lock in the center, a small oil lamp hanging on the bamboo wall, a wooden cabinet with a few clay jars, a window with bamboo shutters.`
- **N6 Cổng mở, cây lớn:** đính kèm **N1 đã đạt** và gõ `Edit the attached courtyard: keep the house the same, open the bamboo gate on the left wide, add a dirt path from the gate into the yard, and a large old tree on the right with a simple wooden bench under it. Pale orange sky.`
- **N7 Nhà chồng, bàn sổ:** `SCENE: inside a well-off 1940s Vietnamese house. A long wooden table with stacked account ledgers, an inkstone and a brush, a carved wooden bed behind a hanging curtain, a simple hanging scroll on the wall.`
- **N8 Gian nhà mẹ đẻ:** `SCENE: an old simple family house interior. A wooden door at the back slightly open, a simple ancestor altar with an incense burner and incense sticks (no portraits), low wooden benches, an old wooden floor, a small window.`
- **N9 Cửa khép hờ:** `SCENE: an interior hallway with dark brown walls. A tall wooden door in the center, half closed, with a narrow flat pale-yellow strip in the gap between door and frame. Wooden floor.`
- **N10 Cửa sổ chiều:** `SCENE: an interior room with a plain wall and a large wooden window with open bamboo shutters, a view of banana leaves outside. On the wooden floor under the window, one flat pale-yellow four-sided shape shows where the window light falls (a flat shape with hard edges, not a glow). A low wooden stool beside the window.`

> **Mẹo giữ cùng một nhà:** N3 và N6 phải **sửa từ ảnh N1 đã đạt**, không tạo mới. Như vậy cửa, tường, cổng mới khớp nhau.

---

## C. Câu sửa (dán ngay vào chat khi ảnh chưa đạt)

- **Còn bóng/sáng tối/texture:**
  `Redraw this exact image with the same composition, but completely flat: remove every shadow, gradient, highlight, light effect and texture. Each area must be one single solid color with a uniform black outline.`
- **Mặt còn kiểu anime (mi, mí, mày mảnh, má loang):**
  `Keep everything the same but redraw the face as a simple icon: two solid black oval eyes with one small white dot each, no eyelashes, no eyelid lines, thick simple eyebrows, one short nose line, one simple curved mouth line, flat solid pink circle cheeks with hard edges.`
- **Nền nhân vật không sạch / có bóng dưới chân:**
  `Keep the character exactly the same. Replace the whole background with one solid flat pure green color (#00FF00) and remove the shadow under the feet.`
- **Nền có người/chữ/biển hiệu:**
  `Keep everything the same but remove all people, animals, text and signs.`

## D. Checklist chấm nhanh (đạt cả 6 thì lưu)

1. Mọi mảng là **một màu đặc**, phóng to không thấy chuyển màu.
2. **Không có bóng đổ**, không vệt nắng loang, không góc tối mờ.
3. **Viền đen đều**; nền mảnh hơn nhân vật một chút.
4. (Nhân vật) Mặt **kiểu icon**: chấm mắt, không mi, má tròn phẳng. **Không cổ.**
5. (Nhân vật) Nền **xanh lá đặc**, không bóng dưới chân. (Nền) **Không người, không chữ**, sàn dưới **trống**.
6. Đặt cạnh `nhan-vat-mau.png` thì nhìn **như cùng một người vẽ**.
