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

## 6. Đo so với kênh mẫu Hẻm Chibi (29/11, video OODS1bNpiWs "11 giờ đêm bị vợ đuổi…", 57s)
Đo bằng faster-whisper (small) + pyin, cùng cách cho cả 2 bản (script tạm `do_mau.py`: chép lời, tốc độ âm tiết/giây, cao độ, độ lên xuống).
| Chỉ số | Hẻm Chibi | Hội ăn lẹ |
|---|---|---|
| Whisper chép đúng | gần như đúng hết | sai nhiều: "mắc nghẹn"→"mất nhẹm", "Quýnh nó đi tụi bây"→"Quên hỡi đi cụi bay", "Á bớ người ta…"→"À, đúng người ta…", 4 đứa đồng thanh "En su hả" không nhận ra |
| Tốc độ | 2.3–4.2 âm tiết/s (TB ~3.2) | Bảo 4.0–4.9 (quá nhanh, do atempo 1.12) |
| Số câu / nhịp | 10 câu/57s, mỗi câu 3–5s, có nghỉ 1–3s giữa câu | 14+ câu/55s, câu ngắn 1–2s, sát nhau |
| Độ lên xuống giọng | ~14–36 nửa cung (diễn cường điệu) | Bảo 8–15 |
| Dải cao độ các vai | rải 111→369 Hz, mỗi vai một tầng rõ | tụi nhỏ dồn 243–288 Hz |
| Độ lớn | −14 LUFS | −14.8 LUFS (không phải lỗi) |
→ Đích: nói chậm ~3 âm tiết/s, câu dài hơn + có khoảng nghỉ, không đồng thanh nhiều người, mỗi vai một tầng cao độ cách nhau, diễn cường điệu hơn.

## 7. Thử Gemini TTS (29/11) – nghe "người" hơn VieNeu rõ rệt
- Script: `am-thanh/thu_gemini_tts.py <mã> "<câu>" "<mô tả>" <voice> <model>` → `thu-gemini/`. Key lấy như `scripts/hoathinh/gemini_nv.py`.
- **Chốt Bảo = giọng Achird**, model `gemini-2.5-flash-preview-tts`, mô tả "Giọng SÀI GÒN – MIỀN NAM rõ ràng (KHÔNG Bắc, KHÔNG Trung/Huế/Quảng): dấu hỏi và dấu ngã đọc giống nhau, 'v' đọc gần 'd'…". Thiếu dòng này → ra giọng hơi miền Trung.
- 3.1 Flash và giọng Fenrir: cao quá. Pro: gói free không có (429). Free ≈ 8 lượt thành công/ngày, quota tính lại 0h giờ Mỹ (~15h VN).
- Nói thường thì Achird trầm như thanh niên (135 Hz). Có thể nâng +2…+4 nửa cung bằng rubberband formant=preserved (bản thử `so-sanh-achird-goc-2-3-4.mp3`).
- **Clone Achird vào VieNeu** (`thu_clone_achird.py`, offline, không tốn lượt): giữ được âm sắc, câu thường ổn; nhưng câu la hét bị phẳng (lên xuống 9–11 nửa cung, Gemini 17) và từ tiếng Anh (rank, gank) bị đọc sai → câu diễn mạnh vẫn nên gọi Gemini.

## 8. [ĐÃ THAY bằng mục 9 – giờ là dự phòng] Giọng nhân vật chính "Thanh" (29/11) – clone giọng người dùng thu
- Nhân vật chính **đổi tên Bảo → Thanh** (từ tập sau; tập 01 đã đăng vẫn là Bảo).
- Giọng mẫu: `am-thanh/nhan_vat_chinh/giong-thanh-mau.wav` (7.7s, người dùng tự thu, ồn nền −67 dB). File gốc điện thoại: `New Recording 87.m4a`.
- Đã lưu vĩnh viễn trong VieNeu: `t.infer(cau, voice='Thanh', temperature=0.8)`. File lưu nằm trong venv (`site-packages/vieneu/assets/voices_v3_turbo.json`) → **cài lại vieneu là mất**, khi đó enroll lại:
  `t.add_voice('Thanh', 'giong-thanh-mau.wav', save=True)`.
- Người dùng chấp nhận: lâu lâu sai vài chữ / âm tiết kỳ. Cách giảm: tạo nhiều bản mỗi câu + chọn bằng Whisper (`chon_thoai.py`), temperature 0.8 (1.0 sai nhiều hơn), làm chậm ~10% (clone nói nhanh 4–6 âm tiết/s, mẫu 3.4), viết từ tiếng Anh theo cách đọc.
- Clone đọc phẳng hơn mẫu (lên xuống 7–9 nửa cung, mẫu 9–21) → câu la/năn nỉ: thu thêm mẫu cảm xúc hoặc dùng Gemini.
- Script thử: `am-thanh/thu_clone.py`, `nhan_vat_chinh/clone-thuong/tao.py`.

## 9. ✅ CHỐT LẠI giọng "Thanh" (29/11, tối) – ElevenLabs "Nam - Southern (Mekong Delta)" (thay mục 8)
- Người dùng nghe so 3 giọng nam (Nam Bến Tre, Cường – Southern Cinematic, clone VieNeu) → **chọn Nam Bến Tre** cho nhân vật chính Thanh.
- ElevenLabs (qua MCP `elevenlabs`): `voice_id = CuHXftmpgrOVi0bH0sr3`, giọng thư viện cộng đồng, nam trẻ, miền Tây Bến Tre. Model `eleven_v4` (hỗ trợ thẻ diễn như `[laughs]`, `[shouting]`).
- Câu thử: "Trời đất ơi, Má ơi! Bữa nay đám giỗ nhà ông Sáu…" (~8s, 111 credit) – flow `wUNFJtykAax17ZfdolxW`.
- Chi phí: ~1 credit/ký tự. Gói hiện tại **Free 10.000 credit/tháng** (~10 phút thoại).
- ⚠️ **Gói Free không cho dùng thương mại** (phải ghi nguồn, không bật kiếm tiền). Đăng lên kênh có kiếm tiền → cần gói **Starter** trở lên trước khi xuất bản.
- Clone VieNeu `voice='Thanh'` (mục 8) giữ làm dự phòng offline.
- ✅ **Giọng Má CHỐT (29/11): ElevenLabs "Lam Vy - Giọng nữ cảm xúc chân thật"** – `voice_id = BfchfKCM67ImGdaJ1smU`, nữ trung niên miền Nam, ấm, diễn cảm. Model `eleven_v4`. Câu thử: "Cái thằng này! Ăn thì lẹ…" (94 credit) – flow `SbQ2g0Od9ceLt0ZvfNGA`.
- File mẫu đã lưu: `am-thanh/elevenlabs/thanh-nam-bentre-mau.mp3`, `am-thanh/elevenlabs/ma-lam-vy-mau.mp3` (128 kbps, 44.1 kHz, mono).
- **Quy trình thoại:** người dùng đưa thoại cách nhau bởi `|` (vd `Thanh: ... | Má: ...`). Mỗi câu tạo 1 bản trên ElevenLabs bằng giọng của vai đó, rồi tự tải về `am-thanh/elevenlabs/<tập>/NN-<vai>.mp3` (link tải hết hạn sau ~3 tiếng), rồi ghép vào video (lip-sync `mo_mieng.py`, mix −14 LUFS).
  - Đã nghe và loại: Nhi Mekong Delta (`Xq6JCnPKC1WM8ONUXMCJ`, quá trẻ), Phương Loan (`EMReIZ5lTnliUU7kH10X`).

## ❓ Câu hỏi còn mở
1. Người dùng nghe mẫu `am-thanh/nghe-thu/` và chọn: giọng Má (1 trong 4), Bảo (Adam/Thái Sơn), Ba (Đức Trí/Minh Triết), Út.
2. Giọng con nít bằng pitch-shift có chấp nhận được không, hay thu giọng người thật (có đồng ý) rồi clone?
3. Có dùng nhạc nền không, hay chỉ SFX + tiếng không khí?
4. Ai tải SFX về `am-thanh/sfx/` (Pixabay cần bấm tải tay trên web).
5. Có cần câu chốt kiểu "tiếng cười khán giả" (laugh track) không – sitcom VN ít dùng.

## 10. Tập 02 bản 3 (30/11) – thoại ElevenLabs đủ vai
- Flow ElevenLabs: `QtzvIaCXq1MAz3EZfweS`. File gốc `am-thanh/elevenlabs/tap02/NN_<vai>.mp3` → cắt lặng + tăng tốc (Má `atempo=1.12`, còn lại 1.08) ở `am-thanh/thoai-02v3/*.wav`.
- Giao vai: Thanh = Nam Bến Tre (`CuHXftmpgrOVi0bH0sr3`) · Má = Lam Vy (`BfchfKCM67ImGdaJ1smU`) · **dì Năm bánh mì = Phương Loan** (`EMReIZ5lTnliUU7kH10X`, nữ trung niên, khác hẳn Má) · **bé Út = Thảo – Sweet Southern Girl** (`cn9QbYLDiF52pxTcyPCR`). Chờ người dùng nghe duyệt dì Năm + Út.
- Gói Free giới hạn số lượt tạo mỗi phút: tạo khoảng 15 câu liền thì bị chặn, phải chờ 1 phút rồi tạo tiếp.
- Dựng: `video/doi_dep_cho_ma_v3.py` (câu thiếu file tự bỏ qua; thêm file vào là render lại).
