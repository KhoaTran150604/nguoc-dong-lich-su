# Bảng nhân vật – Ở HIỀN

> ⚠️ **24/11/2026: prompt trong file này đã hết hiệu lực.** Dùng `phong-cach/prompt-gemini.md` (đính kèm ảnh mẫu + khối STYLE + nền xanh lá). File này chỉ còn giá trị để xem tính cách và trang phục nhân vật.

Quy trình: bạn tạo ảnh mẫu bằng Gemini theo prompt dưới → mình vẽ lại bằng code (Bộ Bút) → lưu thành JSON.
Mỗi nhân vật cần: 1 ảnh đứng thẳng (toàn thân, nhìn thẳng) + 1 ảnh nghiêng (cho đi ngang).

## Luật chung cho mọi nhân vật
- Đầu đặt thẳng lên thân, **không có cổ**.
- Phẳng: không gradient, không bóng mờ, không glow.
- Viền đậm đều quanh nhân vật.
- Nền trắng trơn khi tạo ảnh mẫu.

---

## 1. Nhu (nhân vật chính)
- Tuổi: 17 đến 30 (vẽ một dáng, dùng cho cả đoạn đời).
- Ngoại hình: gầy, nhỏ nhắn, áo nâu sẫm, quần đen, tóc búi thấp.
- Thần thái: cúi đầu nhẹ, mắt hiền, ít cử động.
- Prompt Gemini:
  > Flat 2D illustration, a small thin Vietnamese young woman, 1940s rural clothes, dark brown tunic and black trousers, hair in a low bun, gentle quiet face, head directly on shoulders with no neck visible, full body front view, neutral standing pose, plain white background, thick uniform dark outline, flat colors, no gradient, no shading, no text.

## 2. Mẹ Nhu
- Tuổi: khoảng 50, lưng hơi còng vì buôn bán.
- Ngoại hình: khăn vấn đầu màu nâu, áo bà ba nâu, gánh/thúng nhỏ.
- Thần thái: nghiêm, nói nhanh, hay thở dài.
- Prompt Gemini:
  > Flat 2D illustration, an older Vietnamese mother about 50 years old, brown headscarf, brown loose shirt and trousers, slightly stooped, carrying a small basket, stern tired face, head directly on shoulders with no neck visible, full body front view, neutral standing pose, plain white background, thick uniform dark outline, flat colors, no gradient, no shading, no text.

## 3. Anh trai
- Tuổi: 2 tuổi khi bé (cảnh 2), sau đó là thanh niên (cảnh 8). **Nên tạo 2 phiên bản.**
- Phiên bản bé: tròn, đầu to, quần áo ngắn, miệng mở.
- Phiên bản lớn: cao, vai rộng, mặt gắt, hay chỉ tay.
- Prompt bé:
  > Flat 2D illustration, a chubby Vietnamese toddler about 2 years old, short shirt, bare legs, mouth open crying, head directly on shoulders, full body front view, plain white background, thick uniform dark outline, flat colors, no gradient, no text.
- Prompt lớn:
  > Flat 2D illustration, a stern young Vietnamese man in his twenties, brown shirt and dark trousers, broad shoulders, frowning face, pointing gesture, head directly on shoulders with no neck visible, full body front view, plain white background, thick uniform dark outline, flat colors, no gradient, no text.

## 4. Nhượng (em gái)
- Tuổi: thiếu nữ, sau đó là người đã lấy chồng.
- Ngoại hình: áo đẹp hơn Nhu (màu sáng, có khuyên tai), tóc uốn hoặc búi cao.
- Thần thái: nhanh, sắc, đảo mắt.
- Prompt Gemini:
  > Flat 2D illustration, a sharp-featured young Vietnamese woman, bright light blue tunic, small earrings, hair in a high bun, confident sly expression, hands on hips, head directly on shoulders with no neck visible, full body front view, plain white background, thick uniform dark outline, flat colors, no gradient, no text.

## 5. Chồng (người đàn ông nghèo sa sút)
- Tuổi: khoảng 35 đến 40.
- Ngoại hình: áo dài cũ, lôi thôi, tay không, mặt tươi nhưng lười.
- Prompt Gemini:
  > Flat 2D illustration, a middle-aged Vietnamese man about 35 years old, worn faded long gown, untidy hair, lazy smug face, empty hands, head directly on shoulders with no neck visible, full body front view, plain white background, thick uniform dark outline, flat colors, no gradient, no text.

## 6. Vợ hai
- Tuổi: trẻ hơn Nhu khoảng 10 năm.
- Ngoại hình: áo màu đỏ hoặc hồng, tóc búi đẹp, son đỏ.
- Thần thái: duyên và sắc sảo, cười nhếch môi.
- Prompt Gemini:
  > Flat 2D illustration, a young Vietnamese woman, bright red silk tunic, elegant hair bun, red lipstick, sly confident smile, head directly on shoulders with no neck visible, full body front view, plain white background, thick uniform dark outline, flat colors, no gradient, no text.

## 7. Em nhỏ (2 đứa, dùng chung khuôn)
- Tuổi: 4 đến 6 tuổi, dùng cho cảnh 3 và cảnh 5.
- Prompt Gemini:
  > Flat 2D illustration, a small Vietnamese child about 5 years old, short brown shirt and shorts, barefoot, grabbing motion, head directly on shoulders, full body front view, plain white background, thick uniform dark outline, flat colors, no gradient, no text.

---

## Tổng hợp cần tạo
| Nhân vật | Ảnh đứng | Ảnh nghiêng | Ghi chú |
|---|---|---|---|
| Nhu | 1 | 1 | Cả đoạn |
| Mẹ | 1 | 1 | |
| Anh (bé) | 1 | – | Cảnh 2–3 |
| Anh (lớn) | 1 | 1 | Cảnh 8 |
| Nhượng | 1 | 1 | |
| Chồng | 1 | 1 | |
| Vợ hai | 1 | 1 | |
| Em nhỏ | 1 | – | Dùng 2 bản sao |

**Lưu ý:** bạn có thể tạo ảnh nghiêng bằng cách nhắc Gemini "side view, facing right" trong cùng prompt. Ảnh nào không đạt, cứ gửi lại mình, mình sẽ vẽ theo bản đẹp nhất.
