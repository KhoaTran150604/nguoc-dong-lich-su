# Nhật ký phiên 2026-12-05 — VIDEO DÀI 16:9 ghép từ các Short (BÀN GIAO)

> Mục tiêu: gộp các Short "Gia đình miền Tây" thành 1 video dài 16:9 đăng YouTube
> (kênh **Song Tử Kể Chuyện**, playlist Gia đình miền Tây). Người dùng sẽ **chuyển acc khác làm tiếp** → file này gom hết đầu mối.

## TRẠNG THÁI
- ✅ Đã dựng xong **bản nháp 4 tập** (encode veryfast để duyệt): `video-dai/gia-dinh-mien-tay-tong-hop.mp4` (4:31, 1920×1080).
- ⏳ **Đang chờ tập 06 "Mái tôn dột"** xong → gộp thành 5 tập → render **full HD preset cao** → đăng.
- ✅ (cập nhật 05/12 chiều) **Đã ghép 5 tập, bản đăng** (preset slow, crf 18): `video-dai/gia-dinh-mien-tay-tong-hop.mp4` — 5:37, 1920×1080, 24fps, 41 MB. Tập 06 = **Tập 05** (để cuối), cắt outro 1.5s, giọng `chuyen-tap/tap06-ten.mp3` ("Tập năm. Mái tôn dột.", 21 credit). Bước 1–6 mục "CÒN LẠI" đã xong, còn bước 7 (đăng).
- ✅ (06/12) Bỏ tag `[thì thầm]` bị in lên bong bóng thoại "Thôi xong…" trong `video/mai_ton_dot.py` → render lại `mai-ton-dot.mp4` + ghép lại bản dài (5:37). Short 06 trên YouTube vẫn là bản cũ còn tag.
- Chưa commit git (mọi file đã nằm trên Google Drive).

## LUẬT ĐÃ CHỐT (người dùng quyết phiên này)
1. **Đánh số theo view: tập view CAO NHẤT = Tập 01**, và **luôn bắt đầu từ Tập 01**. (KHÔNG theo số Short gốc.)
2. Lineup chỉ lấy Short **> 3k view**, **loại "Đám giỗ nhà ông Sáu"**.
3. Mỗi chuyển tập: **title card** (ảnh Gemini `nen/title_card.png` + ruy băng "TẬP 0X — tên") + **giọng Má (ElevenLabs) đọc "Tập <số>. <tên tập>"** + **nhạc chuyển tập**.
4. **Nhạc chuyển tập = nhạc YouTube Audio Library** (KHÔNG tự tạo). Đang dùng `Silent Partner - Spring In My Step` (thư mục happy).
5. Mỗi tập **cắt bỏ end-card outro** ("SERIES / ĐĂNG KÝ / Tập mới mỗi ngày").
6. Khung chiếu: Short 9:16 sắc nét ở GIỮA, 2 bên nền khu phố NHÒE, số tập góc trái, watermark "Song Tử Kể Chuyện" góc dưới trái.

## THỨ TỰ + SỐ HIỆN TẠI (4 tập, theo view)
| Vị trí | Tên tập | Short gốc | View | File video (bản CHỐT ElevenLabs) | Cắt outro |
|---|---|---|---|---|---|
| **Tập 01** | Mười con khô | Short 05 | 22K | `video/muoi-con-kho.mp4` | 1.6s |
| **Tập 02** | 13 bậc thang | Short 04 | 12K | `video/muoi-ba-bac.mp4` | 1.8s |
| **Tập 03** | Má mà kiếm ra là biết tay Má! | Short 03 | 5.1K | `video/ma-kiem-ra.mp4` | 2.0s |
| **Tập 04** | Đôi dép cho Má | Short 02 | 3.5K | `video/doi-dep-cho-ma-v3.mp4` | 0 (KHÔNG có outro) |

> ⚠️ Dùng đúng file bản CHỐT (ElevenLabs), KHÔNG lấy bản `-tho`/`-tam` (TTS tạm). Đôi dép phải là `-v3`.
> Điểm cắt outro = thời lượng cảnh `'end'` trong script video (cảnh cuối, không thoại nên giữ đúng thời lượng gốc). Tập 02 (v3) không có cảnh end card.

## GIỌNG ElevenLabs
- Voice **Má = "Lam Vy - Giọng nữ cảm xúc chân thật"**, `voice_id = BfchfKCM67ImGdaJ1smU`, model `eleven_v4`.
  (Giọng Thanh nếu cần: `CuHXftmpgrOVi0bH0sr3`.)
- Mẫu câu: `"Tập <số chữ>. <tên tập>."` Đã tạo & tải về `video-dai/chuyen-tap/`:
  - `tap05-ten.mp3` = "Tập một. Mười con khô."      (con khô = Tập 01)
  - `tap04-ten.mp3` = "Tập hai. Mười ba bậc thang." (13 bậc = Tập 02)
  - `tap03-ten.mp3` = "Tập ba. Má mà kiếm ra là biết tay Má."
  - `tap02-ten.mp3` = "Tập bốn. Đôi dép cho Má."
- **GOTCHA:** tên file đặt theo **số Short gốc** (tap02..05), nhưng **nội dung đọc = số trong bản dài**. Đổi thứ tự là phải tạo lại câu cho đúng số.
- Credit đã tiêu phiên này: **~183 credit** (gói Free). Mỗi câu ~22–37 credit.

## NHẠC
- `am-thanh/nhac/audio-library/happy/Silent Partner - Spring In My Step.mp3` (YT Audio Library, miễn phí bản quyền, 0 credit).
- Thư mục `audio-library/` còn nhiều bản khác (happy/chill/dramatic) nếu muốn đổi.

## CODE (đã nằm trong dự án, chạy lại được)
- `video-dai/khung_16_9.py` — render title card + nền. Lệnh: `python khung_16_9.py --tap <Short> --so <số bản dài>`.
  - Sinh `title-noi-tap0N.png` (title card), `nen-tap0N.png` (nền khung chiếu), đặt tên theo `--tap`.
  - `--so` quyết định số in trên ruy băng/badge. Vd con khô: `--tap 5 --so 1`.
  - Dict `TAP` tên tập: hiện có 2,3,4,5. **Thêm tập 06 phải thêm `6: 'Mái tôn dột'` vào dict.**
  - Hằng khung: W,H=1920,1080; PW=608; PX0=656 (panel 9:16 ở giữa).
- `video-dai/ghep_full.py` — ghép full. Sửa list `EP` (thứ tự phát) rồi `python ghep_full.py` → `gia-dinh-mien-tay-tong-hop.mp4`.
  - `EP` = [(Short, file.mp4, giây cắt outro), ...] theo đúng thứ tự phát.
  - Title card tự giãn đủ dài để không cụt giọng (card = 0.52 + độ_dài_giọng + 0.7, tối thiểu 3.9s).
  - Segment trung gian ở `chuyen-tap/_seg/`. Hiện encode `veryfast` → **đổi `-preset` sang `slow` + crf 18 cho bản đăng**.

## CÒN LẠI KHI TẬP 06 XONG
1. Lấy file video bản chốt (ElevenLabs) của tập 06 trong `video/` (vd `mai-ton-dot.mp4` — xác nhận bản ElevenLabs, không phải `-tho`).
2. Đọc điểm cắt outro: tìm cảnh `'end'`/`a_end` trong `video/mai_ton_dot.py` hoặc storyboard `sb_tap06.py` → lấy thời lượng cảnh cuối.
3. Thêm `6: 'Mái tôn dột'` vào dict `TAP` trong `khung_16_9.py`; render: `python khung_16_9.py --tap 6 --so 5`.
4. Tạo giọng Má: `"Tập năm. Mái tôn dột."` → tải về `chuyen-tap/tap06-ten.mp3`.
5. Thêm dòng `(6, 'mai-ton-dot.mp4', <outro>)` vào CUỐI list `EP` (tập 06 để cuối vì chưa có view — ĐÃ chốt hướng này, chờ người dùng xác nhận lần cuối).
6. Đổi `-preset veryfast` → `slow`, `-crf 20` → `18` trong `ghep_full.py`; chạy lại.
7. Đăng: dùng skill `dang-youtube`. Nhãn AI = **Có** (luật kênh). Không "Công khai ngay" trừ khi người dùng bảo. Title/thumbnail nên nói rõ **tuyển tập / xem liền nhiều tập**.

## CHIẾN LƯỢC (đã bàn)
- Video >3 phút = đã tính là "video dài". ≥8 phút mới bật mid-roll. Chỉ video dài tính vào 4000 giờ xem.
- 4 tập = 4:31 hơi ngắn; gộp thêm tập 06 (và dần ~8–10 tập) để đạt ~8–15 phút.
- Đăng bản gộp để **thử nghiệm format** (không phải A/B thuần — Test&Compare của YT chỉ test thumbnail).
- Short cũ khán giả đã xem → **đừng lấy view làm thước đo**; nhìn **retention + AVD**, nhất là có xem qua các mốc chuyển tập không.
