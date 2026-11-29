# Âm thanh – Gia đình miền Tây (bản 1, 29/11/2026)

> Short 9:16, 50–65s, sitcom. **Một vùng miền: giọng Nam** (khán giả Hẻm Chibi phàn nàn khi lẫn Bắc–Nam).
> Trạng thái: ✅ = đã chốt kỹ thuật · 🟡 = đề xuất, **chờ người dùng nghe & duyệt**.

## 1. Giọng thoại – VieNeu-TTS v3 Turbo ✅ engine

- venv: `%USERPROFILE%\venvs\vieneu` (package `vieneu` 3.8.5, chạy CPU/ONNX). Cách gọi xem `du-an/claude_gemini_limited_animation/voice/CHON-GIONG.md`.
- **Giấy phép ✅:** model card chính thức `pnnbao-ump/VieNeu-TTS-v3-Turbo` ghi Apache-2.0 cho **cả trọng số lẫn giọng preset**, và nói rõ âm thanh tạo ra **được dùng thương mại, bật kiếm tiền**. (Bản cũ VieNeu-TTS-0.3B là CC BY-NC – **không dùng bản đó**.) Giữ ghi công trong mô tả nếu muốn: "Giọng: VieNeu-TTS (pnnbao97)".
- Model có gắn **watermark ẩn** (`apply_watermark=True`) – không nghe thấy, cứ để.
- **Thẻ cảm xúc (thử nghiệm):** chèn trong câu `[cười]`, `[thở dài]`, `[hắng giọng]` → hợp sitcom.
- **Không có giọng trẻ em / bà già sẵn.** Cách tạo: đổi cao độ (`librosa.effects.pitch_shift`, n_steps = nửa cung) + đổi tốc độ (`librosa.effects.time_stretch`, rate >1 nhanh hơn).
- **Nhân bản giọng (clone)** từ clip 3–8s: `tts.add_voice("Tên", "clip.wav")`. Chỉ dùng giọng **người đã đồng ý** (vd. người nhà tự thu, trẻ em phải có phụ huynh đồng ý). Đây là cách tốt nhất để có giọng con nít thật – pitch-shift dễ ra giọng "chuột chít".

### Giọng preset có sẵn (25) – lọc giọng **miền Nam**
| Giọng | Giới | Phong cách |
|---|---|---|
| Thùy Dung | Nữ | tin tức |
| Thục Đoan | Nữ | kể chuyện |
| Mỹ Duyên | Nữ | đọc truyện |
| Kim Thanh | Nữ | đọc truyện |
| Đức Trí | Nam | đọc truyện (giọng kể kênh văn học) |
| Thái Sơn | Nam | kể chuyện |
| Minh Triết | Nam | tin tức |
| Adam | Nam | tự nhiên |

Còn lại là Bắc (Adam bựa, Trúc Ly, Thiện Minh, Mai Anh, Hải Đăng, Thiền Tâm Đức, Ngọc Huyền, Minh Đức, Phạm Tuyên, Xuân Vĩnh, Thanh Bình, Ngọc Linh, Đoan Trang, Quỳnh Anh, Quốc Tuấn) và Trung (Quang Sơn, Ngọc Trân) → **không dùng cho series này**.

### Đề xuất giao vai 🟡 (mẫu nghe ở `../am-thanh/nghe-thu/`)
| Nhân vật | Giọng gốc | Chỉnh | File mẫu |
|---|---|---|---|
| Má (40) | Thùy Dung / Thục Đoan / Mỹ Duyên / Kim Thanh | 0 | `ma_*.wav` – chọn 1 |
| Bảo (13) | Adam hoặc Thái Sơn | +3…+4 nửa cung, nhanh 1.08 | `bao_*.wav` |
| Ba (43) | Đức Trí hoặc Minh Triết | 0 / −1 | `ba_*.wav` |
| Bé Út (6) | Kim Thanh hoặc Mỹ Duyên | +5, nhanh 1.05 | `ut_*.wav` |
| Ngoại (72) | Thục Đoan | −2, chậm 0.85 | `ngoai_thuc-doan-2.wav` |
| Chú Sáu | Adam | −1 | `chu-sau_adam-1.wav` |
| Thằng Cu (7) | Thái Sơn | +6, nhanh 1.08 | `cu_thai-son+6.wav` |

Lưu ý: **không để 2 nhân vật cùng giọng gốc trong một cảnh** nếu cao độ chênh ít (vd. Má & Út cùng Kim Thanh thì nghe như một người). Đức Trí đã là giọng kể kênh văn học → nếu muốn tách thương hiệu, Ba nên dùng Minh Triết.
Script tạo mẫu: `am-thanh/thu_giong.py` (chạy bằng python của venv vieneu; danh sách `DS` = giọng, câu, nửa cung, tốc độ).

## 2. Hiệu ứng âm thanh (SFX)
| Nguồn | Giấy phép | Ghi công | Ghi chú |
|---|---|---|---|
| **Pixabay Sound Effects** | Pixabay Content License – dùng thương mại, mạng xã hội OK | không bắt buộc | ✅ nguồn chính. Không được bán lại file gốc. |
| **YouTube Audio Library** (Studio → Thư viện âm thanh → Hiệu ứng) | an toàn bản quyền, kiếm tiền được | không | ✅ có sẵn hài, chuông, đám đông |
| **Kenney.nl** (UI/Interface sounds) | CC0 | không | tiếng "ting", click, lỗi – hợp màn hình điện thoại |
| **Freesound.org** | **từng file khác nhau** | CC0: không; CC BY: phải ghi | ⚠️ chỉ lấy **CC0 / CC BY**, tránh **CC BY-NC** |
| ZapSplat, BBC SFX | điều khoản mâu thuẫn / cấm đăng MXH | – | ❌ không dùng |
| **Tự tạo bằng ffmpeg/numpy** | của mình | – | "ting", "bíp sai pass", boing đơn giản (xem dưới) |

Danh sách cần cho Short "Mò pass wifi ở đám giỗ": boing, ting (đúng), buzzer "è è" (sai pass), gõ phím điện thoại, rung điện thoại, tiếng đám đông/chén bát đám giỗ (nền, rất nhỏ), loa karaoke bolero xa xa (nên dùng nhạc không lời, **không hát bài có bản quyền**), dế/ếch đêm miền Tây, gà gáy, chó sủa (con Mực), "whoosh" khi chuyển cảnh.
→ Tải về để ở `du-an/gia-dinh-mien-tay/am-thanh/sfx/` kèm file `NGUON.md` ghi link + giấy phép từng file.

Tự tạo nhanh (ví dụ):
```
ffmpeg -f lavfi -i "sine=f=1760:d=0.15" -af "afade=t=out:st=0.03:d=0.12" ting.wav
ffmpeg -f lavfi -i "sine=f=180:d=0.35" -af "volume=0.6,tremolo=f=30:d=0.9" sai-pass.wav
```

## 3. Nhạc nền 🟡
- **Có nên?** Có, nhưng **rất nhỏ** và **tắt hẳn** ở khoảnh khắc punchline (im lặng 0.3–0.5s trước câu chốt + SFX mới buồn cười).
- Nguồn: YouTube Audio Library (lọc "Không yêu cầu ghi nhận tác giả", thể loại Comedy/Children) hoặc Pixabay Music. Không dùng Creator Music (không áp dụng cho Shorts). Không dùng nhạc trong app Shorts nếu định tái dùng cho video dài.
- Âm lượng: nhạc thấp hơn thoại **khoảng 18–22 dB**, tự "né" khi có thoại (sidechain, lệnh dưới).

### Nhạc "remix Việt" (hỏi 29/11)
- ⚠️ **Remix bài Việt có tác giả (bolero, V-pop, nhạc chế) = vẫn dính bản quyền** (VCPMC quản lý, bảo hộ đến 50 năm sau khi tác giả mất) → dễ bị Content ID claim, mất tiền kiếm được.
- **Dân ca cổ** (lý, hò, vọng cổ điệu cũ) thì giai điệu thường là tài sản chung, nhưng **bản thu âm** của người khác vẫn có quyền → phải **tự làm bản hoà âm** (code/MIDI/AI) mới an toàn. Cẩn thận bài "mang âm hưởng dân ca" nhưng có nhạc sĩ đứng tên.
- Nguồn hợp lệ có "chất Việt/miền Tây": tìm trên Pixabay Music với từ khoá *vietnam, asian, zither, folk, bamboo flute*; PremiumBeat mục World/Vietnamese (trả phí ~49 USD/bài); AI tạo nhạc (Suno/Udio) **chỉ bản trả phí** mới cho dùng thương mại; hoặc tự tổng hợp nhạc bằng code.
- Thư viện nhạc ngay trong app Shorts có thể có bài Việt được cấp phép, nhưng chỉ dùng được khi gắn nhạc lúc đăng Short trên app, không tải file về để trộn vào video.

- **Epidemic Sound** (hỏi 29/11): mục "Reference track" chỉ tìm bài **của Epidemic** nghe giống bài mình dán (vd. "Chiếc khăn gió ấm"), bản thân bài tham chiếu vẫn có bản quyền, **không được dùng**. Bài Epidemic chỉ dùng hợp lệ khi **đang có gói trả phí (Creator ~10 USD/tháng) hoặc dùng thử 30 ngày** và đã **liên kết kênh** trước khi đăng; tài khoản Free chỉ để nghe/tìm. Shorts dùng nhạc Epidemic vẫn có thể bị Content ID claim kiểu "Shorts Policy" (không phải gậy, không mất kiếm tiền).

### Nhạc hiệu tự làm v1 🟡 (29/11, chờ nghe duyệt)
- `am-thanh/nhac/nhac-hieu-v1.mp3` (62s, −15 LUFS; bản gốc `.wav`). Script: `am-thanh/nhac/lam_nhac.py` (numpy, ~7s).
- Giai điệu **tự sáng tác**, ngũ cung Sol, 112 BPM. Nhạc cụ giả lập: đàn tranh (gảy + nhấn + rung), sáo trúc (luyến), bass, trống, **song lang** phách 2–4, mõ. Bố cục: tranh vuốt lên → A (tranh) → B (sáo + tranh rải) → A' (tranh + sáo bè) → vuốt xuống kết.
- Sửa: đổi tempo `BPM`, giai điệu ở list `A`/`B` (nốt MIDI, số móc đơn), âm lượng từng nhạc cụ ở dòng `trai/phai`.

## 4. Khớp miệng (lip-sync) ✅
- Script: `du-an/gia-dinh-mien-tay/am-thanh/mo_mieng.py` → đo độ lớn giọng theo khung hình, làm mượt (mở nhanh, khép chậm), lượng tử về 4 mức 0 / 0.35 / 0.7 / 1.0 (miệng "giật" kiểu hoạt hình).
```
python mo_mieng.py thoai_ma_01.wav --fps 30 > mo_ma_01.json
```
- Trong dựng phim: `tt['mo'] = mo[khung]` (nếu `mo==0` thì `tt['mo']=None` để về miệng biểu cảm) → `ve_nv(..., tt=tt)`. Tham số nằm ở `nhan-vat/nhan_vat.py` (dòng ~500: `tt['mo']` → `mieng='noi'`).
- **Mỗi nhân vật một file thoại riêng** → mỗi người một dãy `mo`; ai không nói thì miệng đóng.
- Nâng cấp sau (nếu cần khớp âm vị): Rhubarb Lip Sync (MIT, có bản Windows, chế độ `--recognizer phonetic` cho tiếng không phải Anh) ra 6–9 hình miệng A–X; hiện nhân vật chỉ có `mo` nên chưa cần.

## 5. Trộn âm (mix) bằng ffmpeg ✅
Chuẩn: **−14 LUFS**, true peak **≤ −1.5 dBTP**, 48 kHz, AAC 192k (YouTube tự hạ về −14 nếu to hơn).

Bước 1 – chuẩn hoá từng câu thoại về cùng độ lớn (mẫu pitch-shift nhỏ hơn ~6 dB):
```
ffmpeg -i in.wav -af loudnorm=I=-16:TP=-2 -ar 48000 cau_ok.wav
```
Bước 2 – đặt thoại/SFX theo thời gian (adelay tính bằng ms), nhạc né thoại, chuẩn hoá cuối (đã chạy thử OK):
```
ffmpeg -i thoai1.wav -i thoai2.wav -i ting.wav -i nhac.mp3 -filter_complex ^
"[0]adelay=500|500[a0];[1]adelay=4000|4000[a1];[a0][a1]amix=inputs=2:normalize=0[thoai];[thoai]asplit[t1][t2];[2]adelay=3500|3500,volume=-6dB[sfx];[3]volume=-20dB[nh];[nh][t2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[nhduck];[t1][sfx][nhduck]amix=inputs=3:normalize=0[mix]" ^
-map "[mix]" -ar 48000 mix_tho.wav
```
Bước 3 – **loudnorm 2 lượt** (1 lượt cho đoạn ngắn nhiều khoảng lặng chỉ ra ~−17 LUFS): chạy `-af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -` lấy `measured_*`, rồi chạy lại với `measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:offset=..:linear=true`.
Bước 4 – ghép vào video: `ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out.mp4`.
→ Thực tế nên viết script Python đọc timeline JSON (ai nói câu nào lúc mấy giây) rồi sinh lệnh trên.

## ❓ Câu hỏi còn mở
1. Người dùng nghe mẫu `am-thanh/nghe-thu/` và chọn: giọng Má (1 trong 4), Bảo (Adam/Thái Sơn), Ba (Đức Trí/Minh Triết), Út.
2. Giọng con nít bằng pitch-shift có chấp nhận được không, hay thu giọng người thật (có đồng ý) rồi clone?
3. Có dùng nhạc nền không, hay chỉ SFX + tiếng không khí?
4. Ai tải SFX về `am-thanh/sfx/` (Pixabay cần bấm tải tay trên web).
5. Có cần câu chốt kiểu "tiếng cười khán giả" (laugh track) không – sitcom VN ít dùng.
