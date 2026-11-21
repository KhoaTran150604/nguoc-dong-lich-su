# Research kênh tương tự — tham khảo KỸ THUẬT · GIỌNG · CÁCH DỰNG
> Ngày: 21/11/2026. Mục đích: xem các kênh cùng kiểu (animation + nội dung dài + ảnh đẹp + kể chuyện) làm thế nào, **học kỹ thuật – giọng – cách dựng**, KHÔNG copy nội dung/giọng.
> Kênh gốc đang mổ xẻ: **Anh Chàng IT** (19.6K) — xem `phan-tich-ky-thuat-anhchangit.md`.
> ⚠️ YouTube render bằng JS nên không lấy được chính xác sub/lượt xem qua fetch — số dưới đây lấy từ mô tả search, cần mở trực tiếp để xác nhận.

## A. Kênh cùng đề tài Tây Du Ký (sát nhất, soi trước)
| Kênh | Kiểu làm | Đáng học gì |
|---|---|---|
| **Tây Du Ký AI** (`@tâydukýAI`) | Tái hiện 4 thầy trò 100% bằng AI, ghi rõ "AI hỗ trợ tạo" | Pipeline ảnh AI đồng bộ nhân vật; cách ghi nguồn AI minh bạch |
| **Chuyện Bốn Thầy Trò** (`@chuyenbonthaytro`) | Đào **chi tiết ít người biết** của Tây Du + hoạt hình AI | Góc nội dung "giải mã bí mật" → hợp format sitcom/đấu trường của mình |
| **Y Cầm Review** (`@ycamreview`) | Tóm tắt + phân tích, có hoạt hình AI 3D | Format **review/tóm tắt** chạy nhanh hơn sitcom lip-sync nhiều nhân vật |

## B. Kênh kể chuyện cổ tích/thần thoại bằng AI (học giọng + dựng)
| Kênh | Kiểu làm | Đáng học gì |
|---|---|---|
| **Cổ tích AI** (channel UCgWPANr8C6NmMeqT_MBqClA) | **Giọng đọc AI** + hình hoạt hình + âm thanh AI | Khớp nhất về **giọng AI tiếng Việt**; nghe thử để chọn chất giọng |
| **Sử Thi AI** (`@thanthoaiai`) | Thần thoại/cổ tích Việt, **Generative AI** 3D cinematic | Color grading + ánh sáng cinematic (điểm nền mình đang yếu) |
| **Hoạt Hình AI** (`@HoạtHìnhAI-PTH`) | Sử thi 3D truyện cổ dân gian/truyền thuyết Việt | Cách kể sử thi dài, chèn bối cảnh |
| **Chu ChiBiBi** (UC100jyRcYO7H_v2rkXBi_mg) | Hoạt hình **chibi** kể truyền thuyết (tiếng Anh) | Gần phong cách chibi của mình nhất — soi cutout + chuyển cảnh |

## C. Bộ công cụ các kênh AI-animation hay dùng (từ nhiều hướng dẫn VN)
1. **Kịch bản + prompt:** ChatGPT (ý tưởng, lời dẫn, prompt ảnh).
2. **Sinh ảnh nền/nhân vật:** Google AI Studio / Leonardo / Firefly / SDXL — *đòn bẩy lớn nhất, đúng như phân tích Anh Chàng IT*.
3. **Ảnh → chuyển động:** Tom Movie AI, Seedance 2.5, MagicLight (image-to-motion) — thổi hồn cho PNG tĩnh.
4. **Giọng đọc:** **ElevenLabs** (đa giọng, cảm xúc) cho quốc tế; **Vbee** cho giọng Việt tự nhiên. → mình làm giọng *cùng kiểu* từ nguồn hợp lệ hoặc giọng riêng, không clone.
5. **Dựng:** **CapCut PC** — ghép media, **chroma key** tách nhân vật nền xanh, nhạc + SFX. (Bên mình đang tự dựng bằng moviepy/ffmpeg → giữ được, chủ động hơn.)

## D. So với dự án mình — giữ gì / đổi gì
**Giữ (bản sắc):** nhân vật **Bộ Bút** nét riêng; chất **sitcom thầy trò cãi nhau + đấu trường/chấm điểm** (nhiều giọng, vui) thay vì 1 narrator kể suông; engine dựng tự chủ (moviepy/ffmpeg).
**Đổi (bứt tốc, theo thứ tự):**
1. Nền phẳng code → **nền AI** đồng bộ phong cách (ưu tiên 1).
2. Thêm **idle sway + lip-sync nhẹ** để PNG không chết cứng.
3. **Kho overlay tái dùng**: khói biến hình, vòng phép, tia sáng, lửa, mây thoại, sparkle.
4. **Cross-dissolve** + thẻ chương/nhãn địa điểm/số lớn cho sang.
5. Cân nhắc **image-to-motion AI** cho vài cảnh điểm nhấn.

## E. Việc nên làm tiếp
- Mở trực tiếp 3 kênh nhóm A + **Cổ tích AI** → ghi lại: độ dài trung bình, tần suất đăng, lượt xem, chất giọng, kiểu chuyển cảnh.
- Nghe giọng **Cổ tích AI / Vbee** để chốt chất giọng cho mình.
- Chốt pipeline nền AI (thử Firefly có sẵn trong phiên) rồi ghép thử 1 cảnh.
