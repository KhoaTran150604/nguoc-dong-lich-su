# Bước 3 – Dựng phim (bản thô)

Khuôn code: `video/doi_dep_cho_ma_v3.py` (import storyboard làm hàm vẽ cảnh, skia → pipe ffmpeg, 1080×1920, 24fps).
Lệnh: `python video/<slug>.py --thu` (2 khung mỗi cảnh → PNG duyệt nhanh) · `python video/<slug>.py --tho` (mp4 thô) · không cờ = bản cuối.
Lưu ý kỹ thuật: surface skia tạo kiểu **RGBA** khi pipe ffmpeg `rgba`, không thì đảo màu.

## Chuyển động – gọi từ thư viện (máy dựng `may-dung/`, chốt 06/12/2026)
- Cảnh có nhân vật di chuyển/làm việc: viết **kịch bản máy** `may-dung/kich-ban/tapNN-<canh>.txt` gọi tên động tác (`thu-vien/dong-tac.md`), chạy `python may-dung/dung.py <file> --kiem` → **0 lỗi ❌** mới render. `--so-do` xem mặt bằng + đường đi.
- Động tác chưa có trong thư viện → quay lại bước 2d, **không** viết tay trong `video/<slug>.py`.
- Mỗi lúc một người diễn: người phản ứng đợi người kia (`ma+0.1 thanh giat`).
- Phim trường mới (phòng khác, ngoài trời) → khai "giấy tờ" một lần trong `may-dung/phim_truong.py` (sàn đi được, đồ cố định, mặt đỡ) rồi mới dùng.

## Chuyển động – phải hợp lý
- **Chuyển động là quan trọng nhất**: nhân vật đi lại, làm việc, tương tác, không đứng yên rồi cắt. Khung không đứng im quá ~3s (chớp mắt, nhún thở, đổi biểu cảm, liếc).
- Nhịp chậm, rõ: easing, đủ khung trung gian, mỗi hành động có đầu–giữa–cuối. Không "đùng đùng".
- Khớp nền: đi trên đường sàn, cùng tốc độ đi (đi xa thì lâu hơn), vào/ra qua cửa thật, không xuyên đồ vật, không ra ngang mép khung nếu có cửa. Nhiều người vào một cửa: người vào trước đi xa nhất.
- Góc 1 ↔ góc 3 phòng khách: **cắt**, không lia. Lia ngang chỉ 1↔2, 2↔3.
- Đồ vật được nhắc trong thoại phải **có trên hình đúng lúc** đó.

## Bộ kỹ thuật dựng (học từ Hẻm Chibi – chi tiết `thu-vien/doi-thu/hem-chibi-cach-dung.md`)
Gom các hàm dùng chung vào `ui/hieu_ung.py` (làm một lần, mọi tập gọi lại):
- **Hook giây 0:** cận vật hoặc sự cố + chữ tượng thanh to (vàng viền đen) + 3–4 vạch rung.
- **Chữ dẫn** vàng viền đen ở 1/6 trên khung: mốc thời gian, câu mở ("6 GIỜ SÁNG").
- **Cỡ cảnh:** ≥10 lần cắt, xen toàn – trung (zoom 1.3–1.5× bằng `nen(..., zoom)`) – cận vật có tay (nền phẳng 1 màu) – POV. Cảnh ngoài trời đừng để 1/3 dưới là mặt đường trống.
- **Icon manga** bật nảy 0.2s ở mỗi nhịp cảm xúc: `!` vàng, `?`, giọt mồ hôi, gân giận, tim, sao.
- **Ánh sáng cel phẳng:** đêm = nền tối + mảng sáng cắt cạnh rõ (dưới đèn, khe cửa hắt sáng báo trước có người tới); kết vui = tông ấm. **Không** gradient/blur/glow.
- **Hành động nhanh:** vệt tốc độ, bóng đuôi 2–3 lớp mờ dần (alpha phẳng).
- **End card 1s** dùng chung: "GIA ĐÌNH MIỀN TÂY" + nút ĐĂNG KÝ.

## Âm thanh – đồng nhất với series (`docs/am-thanh.md`, `thu-vien/kho-asset.md` mục 4)
- **Nhạc:** chỉ dùng thư viện đã dùng (YouTube Audio Library trong `../claude_gemini_limited_animation/voice/sound/`, nhạc tự làm `am-thanh/nhac/`). Vui/láu cá = *Dog Park*; cảm động = *Moonlight Sonata* / *Sad Minuet*; hồi hộp = *Restless Heart*. Nhạc mới thì phải thương mại được, ghi vào kho.
- Nhạc né thoại (vol thấp khi có thoại), chuẩn RMS nhạc −14 dB; câu chốt cảm xúc có thể **tắt nhạc một nhịp**.
- **SFX:** mỗi hành động có tiếng (dép lẹp xẹp, lật giấy, bụng réo, cửa sắt). SFX mới lấy nguồn thương mại được, lưu `am-thanh/sfx/`, ghi vào kho.
- **Bong bóng thoại** (chốt 30/11, từ tập 03): trắng bo tròn, viền đen, đuôi chỉ người nói, hiện trong lúc câu đang nói; **1–2 từ khoá chữ đỏ trên nền vàng nhạt** (kịch bản đánh dấu bằng `**…**`). Không phụ đề đen. Chữ trên hình theo `docs/rule-ve-phim-truong.md` mục 5.

## Bản thô (trước khi có giọng ElevenLabs)
Giọng thật chưa tạo (để không tốn credit trước khi duyệt). Mốc thời gian lấy theo **giọng tạm**:
- Ưu tiên: tạo giọng tạm offline bằng VieNeu (venv `%USERPROFILE%\venvs\vieneu`, `am-thanh/tao_thoai_02.py` làm khuôn) → `am-thanh/thoai-NN-tam/`.
- Không chạy được VieNeu → mỗi câu một khoảng lặng dài `số âm tiết / 3 + 0.4` giây, hiện **thẻ chữ nhỏ** ghi câu thoại ở mép dưới để người dùng đọc theo.
- Code đọc thời lượng từ file thoại có thật; thay giọng thật vào là dòng thời gian tự khớp (như `doi_dep_cho_ma_v3.py`: câu thiếu file thì dùng mốc dự phòng).

## Tự kiểm trước khi đưa
`--thu` → Read PNG: đúng storyboard, không ai lơ lửng, không mất tay, đồ đúng chỗ. Xem vài khung giữa chuyển động (vd t=…s) để bắt lỗi xuyên đồ.

⏸ **DỪNG: gửi người dùng `video/<slug>-tho.mp4` (+ PNG `--thu`). Chờ duyệt chuyển động và nhịp.** Sửa theo góp ý tới khi người dùng OK mới sang bước 4.
