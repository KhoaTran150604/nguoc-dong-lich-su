# Bước 5 – Hoàn thiện

## 5a. Mix & xuất
- Chuẩn: **−14 LUFS**, true peak ≤ −1.5 dBTP, 48 kHz, AAC 192k (`docs/am-thanh.md` mục 5; loudnorm 2 lượt nếu đoạn nhiều khoảng lặng).
- Xuất `video/<slug>.mp4` 1080×1920, 24fps, 50–65s (tối đa ~80s nếu chuyện cần). File ≤ vài chục MB.
- Đo lại: `ffmpeg -i video/<slug>.mp4 -af ebur128 -f null -` → I ≈ −14.

## 5b. Tự soát lần cuối (xem như người xem trên điện thoại)
- Tắt tiếng vẫn hiểu chuyện? Đồ vật trung tâm thấy rõ?
- 3 giây đầu có câu hỏi treo không?
- Không còn thẻ chữ giọng tạm, không lệch nhép miệng, không câu thoại bị cắt cụt.
- Kết có giữ hình ~1s, không cắt ngang.

## 5b2. Chấm điểm so với tập trước – `thu-vien/bang-cham-video.md`
- Tạo bảng khung: `ffmpeg -i video/<slug>.mp4 -vf "fps=1/2,scale=170:-1,tile=6x3" -frames:v 2 khung_%d.png`.
- Gọi **một subagent mới** (không phải agent dựng) chấm 10 tiêu chí, đưa nó bảng khung, kịch bản, `bang-cham-video.md` và ảnh khung Hẻm Chibi `thu-vien/doi-thu/anh/`.
- Đạt luật tiến bộ (tổng > tập trước, 2 tiêu chí yếu nhất của tập trước tăng ≥2) → ghi điểm vào bảng rồi đi tiếp. Không đạt → sửa cái yếu nhất, chấm lại (tối đa 2 vòng), rồi báo người dùng.

## 5c. Thumbnail – `video/thumbnail_NN.py` → `thumbnail-NN.jpg` (1080×1920, <2 MB)
- **Mỗi tập một kiểu khác** tập trước (tập 01: cảnh đám giỗ + chữ to; tập 02: sticker viền trắng, nền vàng chấm bi). Ghi kiểu đã dùng vào `thu-vien/kho-asset.md`.
- Nhân vật biểu cảm mạnh + đồ vật trung tâm, chữ ≤5 từ, đọc được ở cỡ nhỏ. Vẽ bằng code, cùng phong cách.
- **Vùng an toàn (02/12, người dùng):** tab Shorts của kênh cắt khung 9:16 còn khoảng 2:3, mất ~150 px trên và dưới. → Chữ tiêu đề phải nằm **từ y ≥ 330** (tập 04 đặt y≈135–550 nên bị che đầu chữ). Mọi chữ/đồ quan trọng nằm trong y 330–1590.
- **Bỏ nhãn chữ phía dưới** (kiểu "KỊP GIẤU KHÔNG?!" của tập 04): bị tiêu đề video che, không đọc được. Chỉ giữ chữ ở phần trên.
- Short thì cover là khung chọn trong video. Có thể đặt khung thumbnail làm frame đầu/cuối nếu cần.

## 5d. Thông tin đăng – `docs/NN-<slug>-dang-youtube.md`
Khuôn: `docs/02-doi-dep-cho-ma-dang-youtube.md`.
- **Tiêu đề:** thời điểm/con số cụ thể + hành động + đồ vật + Má, 10–20 chữ, 1 emoji, đuôi `#shorts`. Không "và cái kết". Không tên/hashtag kênh khác. Đưa 3 phương án A/B/C, khuyến nghị 1.
- **Mô tả:** 2–4 câu giọng miền Tây, treo ở chỗ hấp dẫn, không lộ kết + 1 câu hỏi mời bình luận + câu mời đăng ký + hashtag (`#shorts #giadinhmientay #hoathinhmientay #hoathinhvietnam` + 1–2 cái theo chủ đề).
- **Tags:** 10–15 từ khoá người ta gõ thật.
- Mặc định: Film & Animation · Không dành cho trẻ em · Nội dung AI: **Có** (luật kênh 03/12) · Ngôn ngữ: Vietnamese · Playlist "Gia đình miền Tây" · Related video = tập trước.
