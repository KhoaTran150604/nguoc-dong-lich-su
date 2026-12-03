# Lịch sử quyết định – Văn học VN – limited animation

> Chuyển nguyên văn từ bộ nhớ (memory) của Claude ngày 03/12/2026 để bộ nhớ chung gọn lại.
> KHÔNG cần đọc mỗi phiên — tra file này khi cần lý do/chi tiết một quyết định cũ. Luật đang áp dụng nằm ở CLAUDE.md / thư viện của dự án.
> `[[tên]]` = tên mục khác (trong file này hoặc file quyet-dinh.md của dự án khác).

## limited-animation-van-hoc-vn
_"23/11/2026 chốt phong cách Limited animation kể văn học VN (nền Gemini, nhân vật vẽ code→JSON, bàn tay ảo, 1 người kể)"_

Ngày 23/11/2026 người dùng chốt hướng dự án mới trong `du-an/claude_gemini_limited_animation/`:
phong cách Limited animation, ngách văn học Việt Nam; nền tạo bằng Gemini; nhân vật vẽ mẫu bằng Gemini rồi vẽ lại bằng code (Bộ Bút) đóng vào JSON; chuyển động đơn giản, minh họa bằng một bàn tay ảo; một người kể toàn bộ câu chuyện.

**Why:** người dùng chọn sau thời gian dài cân nhắc; mục tiêu "cứu series" qua 3 trụ cột: giọng đọc → cốt chuyện (nghiên cứu kỹ) → chọn chủ đề hay.

**How to apply:** khi làm việc trong thư mục này, đọc CLAUDE.md của dự án trước. Không tự ý vẽ nhân vật nhiều nhân vật thoại; ưu tiên kịch bản 1 người kể. Hướng stickman/Flow ([[flow-video-van-hoc-stickman]]) đã TẠM DỪNG (24/11/2026). Hai hướng tách riêng; hiện chỉ làm hướng video dài Limited animation.

**27/11/2026 bổ sung:** thêm **khung bình luận chủ kênh** (avatar `chu_kenh_v2`, có tay – người dùng cố ý) chen vào chỗ vô lý/buồn cười, chuẩn cả series; bàn tay ảo vẫn dẫn trong thân truyện. Chi tiết ở CLAUDE.md dự án, mục "★ Khung bình luận chủ kênh".

**★ NHÂN VẬT GỐC (chốt 25/11/2026):** `nv/thanh_nien.py` (anh thanh niên). Mọi nhân vật sau chép spec này, chỉ đổi màu, tóc, biểu cảm và phụ kiện; giữ khung đầu, thân, vị trí nét mặt, nét `rung=(5,0.5)` và `phang=True`. Các mục cũ bên dưới là lịch sử; nếu khác thì theo spec này.
- Mặt: mắt vòng đen tâm trắng, mày cong (`may_cong`), mũi móc nhỏ, miệng mỉm. Tai chữ C nằm gọn trong tóc mai.
- Cổ: khăn caro (`khan_caro`) tách đầu với thân, không vẽ cổ.
- Tóc: đo trên lưới R ảnh mẫu. Người dùng thấy tóc là chỗ "xấu nhất", nên luôn đo, không ước lượng.

**Chuẩn nhân vật văn học VN (khác Tây Du):**
- Người dùng chốt ngày 23/11/2026, lấy mẫu từ hoạt hình Chí Phèo.
- Đầu TO đặt GIỮA thân, không lệch như Ngộ Không: spec dùng `R=155`, `K.than_lech_x=0`.
- Thân bia mộ của Bộ Bút, KHÔNG tay, KHÔNG chân (`ao_cuc chan=False, tay=False`).
- Mặt nhìn thẳng chi tiết bằng bộ phận `mat_vn`: lòng trắng + ngươi, mí, mày dày, mũi móc, nếp, râu chấm.
- Đầu to để dễ diễn biểu cảm. Mẫu đầu tiên: `nv/nhu.py`.
- Ngày 24/11, theo ảnh mẫu người dùng gửi:
  - Đầu dạng "bánh bao" (`K.dau_hinh`).
  - Mắt kiểu NÉT (`mat_vn` kieu='net'): mí trên dày cắt con ngươi đen, mí dưới mảnh. Không dùng mắt to tròng trắng.
  - Da hồng nhạt.
  - Người già có `tui` (túi mắt), `ria` (ria mép), `nep` (nếp nhăn), `seo` (sẹo #).
  - Bản thử nằm ở `nv/thu_ong_gia.py`.
- Cũng ngày 24/11, người dùng gửi bảng biểu cảm ông nông dân, yêu cầu "vẽ bám sát". Từ đó mặt chuẩn là `mat_ct` trong `bo_phan_vn.py`:
  - Mắt bầu dục trắng viền đậm + ngươi đen.
  - Mày ngắn dày.
  - 10 preset `BIEU_CAM`: hien, cuoi, ngac, gian, buon, met, boi_roi, hung_khoi, so, ngu.
  - Đã có thêm `khan_tran` và `ao_gile` (kèm khăn vai).
  - Mẫu: `nv/thu_nong_dan.py`, `nv/nhu.py`.
- **TỈ LỆ CHUẨN** (người dùng chốt 24/11, đo từ mẫu Chí Phèo; thay cho đầu bánh bao):
  - Đầu TRÒN, đặt thẳng trên tâm thân.
  - Thân: vai 1.22R, đáy 1.52R, cao 2.2R, mép trên = tâm đầu + 1.0R.
  - Da `#FEE5DD`.
  - Mặt 3/4 quay phải: mắt nhỏ ở (−0.04, 0.06) và (0.58, 0.06), tai trái lộ, búi tóc sau gáy bên trái.
  - Không vẽ mũi, má hồng nhạt. Spec mẫu: `nv/nhu.py`.
- **THÂN CHUẨN MỚI** (người dùng sửa 24/11):
  - Vai nhỏ 1.05R, bo tròn 0.40. Mép trên giấu dưới cằm (`than_tren_y` 0.85) nên thân dính liền đầu.
  - Đáy 1.40R, bo tròn 0.36 (không vuông).
  - Đáy thân ở tâm đầu + 3.0R, lệch trái 0.05R.
- **THÂN GIẢI MÃ TỪ GỐC** (cũng 24/11, thay số ở mục trên):
  - Rộng 1.10R → 1.52R, cạnh phình lồi (`than_phinh` 0.07), cao 2.20R.
  - Không lệch: thân thẳng giữa đầu.
  - Quần từ 1.55 tính từ mép trên thân.
  - Đã chồng ảnh với gốc, khớp.
- **Đầu không tròn tuyệt đối:** `dau_hinh` dạng vuông-tròn, má dưới đầy, cằm chữ U.
- **Tóc phồng:** dùng `toc.vom`, đường bao vòm tự do, có chỏm nhọn.
- Mẫu: `nv/thanh_nien.py`.
- **NÉT VẼ** (24/11, theo góp ý Gemini mà người dùng gửi):
  - Nét rung tay `rung=(9, 0.8)` và màu phẳng `phang=True`: không bóng, không vệt sáng, không má hồng.
  - Mắt tròn trắng viền đậm + ngươi chấm (`nguoi=0.42`).
  - Mái tóc RĂNG CƯA: điểm chân tóc có góc nhọn, không rẽ ngôi.
  - Đây là ngoại lệ của luật "nét mượt" bên Tây Du, chỉ áp dụng cho dự án văn học VN.

## quy-trinh-dung-phim-van-hoc
_"28/11/2026 – tập 1 \"Ở hiền\" đã đăng; trình tự dựng phim limited animation + lệnh + bài học ghi ở docs/quy-trinh-dung-phim.md"_

Tập 1 "Ở hiền" (Nam Cao) đăng 12:00 28/11/2026 – https://youtu.be/zyDp2yTg6Fk. Người dùng yêu cầu lưu cách dựng phim của phiên này để làm tập sau.

**Why:** tập sau làm lại đúng trình tự, khỏi lặp lỗi (đọc lặp đuôi, mây thoại xấu, sai danh mục).

**How to apply:** trước khi làm tập mới trong `du-an/claude_gemini_limited_animation/`, đọc `docs/quy-trinh-dung-phim.md`: kịch bản dữ liệu → storyboard duyệt → giọng VieNeu → `quet_lap.py` soát lặp → `dung.py` (báo thanh tiến độ) → thumbnail 2 phương án → đăng. Liên quan [[giong-duc-tri-vieneu]], [[dang-youtube-trinh-duyet-app]], [[limited-animation-van-hoc-vn]].

## giong-duc-tri-vieneu
_"28/11/2026 chốt giọng kể chính dự án limited animation văn học VN = Đức Trí (VieNeu-TTS v3 Turbo, chạy CPU), thay NamMinh/Edge TTS"_

Giọng kể chính (narrator) của dự án limited animation văn học VN: **Đức Trí** — giọng preset của **VieNeu-TTS v3 Turbo** (package `vieneu`, Apache-2.0, chạy CPU qua ONNX Runtime, không cần torch/GPU). Chốt 28/11/2026, thay cho [[giong-ke-namminh-edge]] (Edge TTS NamMinh).

**Why:** Người dùng muốn giọng nam, kể chuyện, nhiều năng lượng hơn — Edge TTS không đủ lựa chọn giọng nam. Đã nghe thử lại toàn bộ 14 giọng nam của VieNeu-TTS v3 Turbo (5 giọng gắn nhãn "kể chuyện/đọc truyện": Thiện Minh, Thiền Tâm Đức, Thái Sơn, Thanh Bình, Đức Trí; 9 giọng còn lại "tự nhiên/tin tức") và chọn Đức Trí.

**How to apply:**
- Cài: `pip install vieneu`. Dùng: `Vieneu().infer(text, voice="Đức Trí")` rồi `tts.save(audio, path)`. Chi tiết + mẫu đã duyệt: `voice/CHON-GIONG.md` (dự án `du-an/claude_gemini_limited_animation`).
- Output 48kHz, model tải về cache lần đầu (cần mạng), chạy local các lần sau.
- `infer()` không có tham số tốc độ đọc trực tiếp; muốn chậm/nhanh hơn thì hậu xử lý bằng `librosa.effects.time_stretch(y, rate=...)` (rate <1 = chậm hơn, giữ nguyên cao độ) — đã thử `rate=0.88` cho cảm giác chậm hơn ~12%, chưa chốt số cuối.
- Pipeline video "Ở hiền" (28/11): `video/o-hien-v4/giong.py` ENGINE='vieneu', chạy bằng `%USERPROFILE%\venvs\vieneu\Scripts\python.exe` (vieneu + librosa chỉ có ở venv này); `dung.py` chạy python thường, chỉ đọc đệm `work/giong-vieneu/`. Kể chuyện tốc độ gốc. Khung bình luận chủ kênh: giọng **Thiện Minh**, tốc độ thường (28/11 người dùng đổi, bỏ "Đức Trí nhanh 10%": "ko cần nhanh, nói bình thường thôi"); preset viết đúng là "Thiện Minh" (dấu nặng). Đọc đúng số (1941, 16 tháng 10 năm 1943), ~2s/câu.
- Mỗi khung phải đọc **liền nguyên đoạn** — bản NamMinh từng nghe "kì kì" vì code ghép từng câu rời khi Edge chặn tạm.
- Liên quan [[limited-animation-van-hoc-vn]].

## giong-ke-namminh-edge
_"[ĐÃ THAY] 26/11/2026 từng chốt NamMinh (Edge TTS) làm giọng kể chính; 28/11/2026 đổi sang Đức Trí (VieNeu-TTS) — xem [[giong-duc-tri-vieneu]]"_

**[ĐÃ THAY — 28/11/2026]** Giọng kể hiện tại của dự án là **Đức Trí (VieNeu-TTS v3 Turbo)**, xem [[giong-duc-tri-vieneu]]. Phần dưới là quyết định cũ, giữ lại để biết lý do đổi.

Giọng kể chính (narrator) từng chốt ngày 26/11/2026: **Edge TTS `vi-VN-NamMinhNeural`** (giọng nam duy nhất của Microsoft cho tiếng Việt).

**Why:** Người dùng chưa ưng giọng ZeroTTS (`huuduc`, đang dùng trong `video/o-hien-40s/loi_ke.py`). Đã nghe thử và không chọn: 14 giọng nam VieNeu-TTS (`voice/nghe-thu-vieneu/`), 7 giọng nam Gemini TTS (`voice/nghe-thu-khac/gemini_*.wav`). VietTTS không cài được trên Windows/Py3.12; V-TTS (valtec) model đã bị gỡ khỏi HF. Người dùng nhận xét NamMinh nghe trẻ trung, năng lượng, tông cao (Microsoft gắn style "Friendly, Positive").

**How to apply:**
- Lệnh: `edge-tts --voice vi-VN-NamMinhNeural --rate=... --pitch=... --text ... --write-media out.mp3` (edge-tts cài trong venv `%USERPROFILE%\venvs\vieneu`).
- **Dùng bản gốc: `--rate=-10%`, KHÔNG hạ tông** (người dùng chốt; đã thử và bỏ 2 bản hạ tông `--pitch=-10Hz/-20Hz`). Mẫu chuẩn: `voice/nghe-thu-khac/edge_namminh_30s.mp3`.
- Lời kể "Ở hiền" đủ 10 câu ở `--rate=-10%` dài ~40,6s.
- Edge TTS là dịch vụ không chính thức; khi kênh kiếm tiền nên chuyển sang Azure Speech chính thức (cùng giọng NamMinh, free 500k ký tự/tháng).
- "Hiện tại" = có thể đổi sau; liên quan [[limited-animation-van-hoc-vn]].

## giong-doc-voicestudio
_"26/11/2026 – VoiceStudio (debpalash/VoiceStudio): bộ máy giọng nào dùng thương mại được + có tiếng Việt, cho giọng kể kênh YouTube"_

Người dùng tìm công cụ giọng kể cho dự án limited animation (giọng = trụ cột số 1). Đã xem VoiceStudio – app giọng nói chạy local, ~20 bộ máy giọng.

- Giọng mặc định **OmniVoice = CC-BY-NC → cấm dùng cho kênh bật kiếm tiền**. Breeze-TTS-2, Drama-3 (Fish Audio) cũng cấm thương mại. Dịch NLLB + Sortformer cũng NC.
- Dùng được thương mại + có tiếng Việt (theo trang gốc, 26/11/2026): **VoxCPM2** (Apache-2.0, ghi rõ "free for commercial use", 30 ngôn ngữ, clone + thiết kế giọng) và **MOSS-TTS-v1.5** (Apache-2.0, 31 ngôn ngữ, clone). CosyVoice 3 Apache-2.0 nhưng **không có tiếng Việt**.
- VoiceStudio tự nó chưa "duyệt" giấy phép bộ nào; phải tự kiểm ở trang gốc.
- Máy nhà Windows: không có GPU NVIDIA (Intel Graphics), 15 GB RAM → chạy CPU, chậm 10–50 lần; đoạn >~1.200 ký tự dễ quá giờ.

- 01/12/2026: đã cài VoxCPM2 (venv `%USERPROFILE%\tools\voxcpm-venv`, model 4,6 GB trong cache HF, script `voice/thu_voxcpm.py`). Trên CPU máy nhà >7 phút chưa xong 1 câu ~15s → người dùng bảo dừng vì quá lâu. Muốn thử lại thì chạy trên Colab GPU, đừng chạy CPU.

**Why:** người dùng hỏi có lách giấy phép được không — đã giải thích không nên vì giọng là nhận diện kênh lâu dài.
**How to apply:** khi chọn/thử giọng kể, chỉ đề xuất VoxCPM2 hoặc MOSS-TTS-v1.5 (hoặc bộ khác đã kiểm giấy phép); nhớ hạn chế CPU của máy. Liên quan [[limited-animation-van-hoc-vn]].

## quy-trinh-prompt-nen-gemini
_"Cách viết prompt Gemini vẽ nền cho dự án limited animation — luôn dán đủ 3 phần: ảnh mẫu + khối STYLE chữ + dòng mô tả cảnh"_

Khi cần viết prompt Gemini để vẽ ảnh nền (hoặc bất kỳ ảnh nào cần đúng phong cách), prompt luôn phải đủ **3 phần cùng lúc: ảnh mẫu style + khối STYLE viết bằng chữ (dán nguyên văn) + dòng mô tả nội dung cảnh (SCENE)**. Không được bỏ bớt phần nào.

- **Chưa có ảnh mẫu:** tự mô tả style bằng chữ (dù chi tiết cỡ nào) hầu như không ra đúng ý — thử nhiều vòng sửa câu chữ vẫn lệch (xem [[limited-animation-van-hoc-vn]]).
- **26/11/2026 — sửa lại hiểu lầm trước đây:** từng nghĩ có ảnh mẫu đạt rồi thì "khỏi cần nhắc lại style bằng chữ, chỉ cần 1 dòng mô tả nội dung" — **sai**, người dùng chỉnh thẳng: "rule này là rule xuyên suốt", bắt buộc khối STYLE chữ phải đi kèm ảnh mẫu **mọi lần**, không được chỉ đính ảnh rồi bỏ qua chữ. Phong cách hiện tại (nét cố ý hơi run/lệch tay có kiểm soát + rải nét vỡ rời rạc trên mảng lớn, không phải vector mượt) tinh tế, dễ trôi nếu thiếu chữ nhắc lại.
- Khối STYLE nền đang dùng (bản 26/11/2026, đã test đạt trên Gemini) nằm ở `du-an/claude_gemini_limited_animation/phong-cach/prompt-gemini.md` mục B, ảnh mẫu là `phong-cach/mau/nen-mau.png`.

**Cách áp dụng:** khi viết prompt vẽ nền/cảnh mới cho dự án này, luôn dán đủ ảnh mẫu + khối STYLE (copy nguyên văn từ file trên, không tóm tắt lại) + dòng SCENE mô tả riêng cảnh đó.

## code-ve-tot-khi-co-mau
_"01/12/2026 người dùng nhận xét: Claude vẽ code đẹp, có chất riêng KHI có ảnh mẫu; tự nghĩ từ số 0 thì yếu"_

Thử vẽ lại nền N1 "Ở hiền" (sân nhà gạch) bằng code theo ảnh Gemini (`du-an/claude_gemini_limited_animation/nen/thu-code/`) → người dùng khen "vẽ đẹp, có khi còn ra chất riêng"; điểm yếu là khi chưa có hình mẫu thì vẽ không ra.

**Why:** code giỏi dựng lại bố cục/tỉ lệ/màu từ ảnh có sẵn, kém ở việc tự nghĩ bố cục và hình hữu cơ (lá chuối, rơm).
**How to apply:** vẽ nền/nhân vật/đồ vật bằng code thì LUÔN có ảnh mẫu trước (Gemini/Flow/ảnh thật) để đo bố cục rồi mới viết code; không tự bịa từ chữ. Cùng tinh thần [[tu-ve-khong-vector-hoa]], [[nen-theo-phong-cach-minh]], [[ve-do-vat-theo-mau]].

## flow-agent-tao-anh
_"27/11/2026 – Claude tự tạo ảnh Gemini hàng loạt bằng Flow Agent trong khung trình duyệt app (project \"Nam Cao - Ở Hiền\"), cách gắn ref và lấy ảnh về"_

Người dùng muốn Claude **tự tạo ảnh** (nhân vật/nền) trên Google Flow, không phải đưa prompt cho họ làm.

- Project chung: https://flow.google.com/project/572adbee-1f58-4bc0-b9ba-8ef196c9b8a7 (đã chứa sẵn ảnh ref: nhân vật nền giấy, nền N1–N10…). Mở trong **khung trình duyệt của app** (Claude_Browser), người dùng đã đăng nhập sẵn.
- **Bật Flow Agent** (ô "Describe your goal"), chỉ hiện khi khung rộng → `resize_window` 1280 trước. Gửi 1 yêu cầu gộp nhiều ảnh (đánh số, đặt mã tên) → agent tạo hàng loạt.
- **Gắn ref:** nút (+) "Add ingredients" → ô "Search assets" → chọn → "Add to prompt". Tìm theo tên hoặc nhìn ảnh. "Woman illustration on aged paper" = Vợ hai nền giấy, dùng làm mẫu nét chuẩn.
- Pane **không** tải file lên được (không chọn file, không fetch localhost, không dán clipboard) và **không** lưu download.
- **Lấy ảnh về:** fetch src ảnh (`flow.google.com/asb/...=s0` = bản gốc) trong trang → form POST multipart tới máy chủ nhỏ trên 127.0.0.1 (script nhận ảnh) → lưu thẳng vào `ref/flow-moi/`. Người dùng gợi ý lần sau thử "copy ảnh".
- Quota: Nano Banana Pro ít lượt; Nano Banana 2.1 (mặc định project) đủ dùng, ảnh ra 1344×756.
- Ảnh nhân vật Flow hay **chạm mép dưới** → khi tách nền phải chặn mép dưới bằng nét đen trước khi dùng `tach_mask`.

Liên quan: [[limited-animation-van-hoc-vn]], [[quy-trinh-prompt-nen-gemini]].

## flow-video-van-hoc-stickman
_"Hướng mới - làm video kể văn học VN bằng Google Flow, phong cách stickman, character-first"_

Từ 22-23/11/2026: thử nghiệm làm video kể tác phẩm **văn học Việt Nam** (bắt đầu với **Lão Hạc**) bằng **Google Flow** (Veo 3.1 + Nano Banana 2.1), khung **16:9** cho video dài. Người dùng thấy phong cách minh hoạ bán tả thực "hơi AI, khó tiếp cận" → **chốt phong cách stickman tối giản** (dễ thương, gần gũi nhất). Quy trình chuẩn: tạo Character trước ([[flow-nhan-vat-3-thanh-phan]]) rồi dựng scene, Flow tự giữ nhất quán.

**Why:** định hướng nội dung mới, tách khỏi 2 dự án cũ (Tây Du Ký chibi, sử Việt).
**How to apply:** khi làm trong Flow, mặc định **stickman + character-first**; sinh ảnh free, sinh video Veo tốn credit (~10/clip x1). Giọng Veo cho tiếng Việt còn yếu → cân nhắc lồng tiếng Việt ở bước edit, feature voice hợp thoại ngắn/tiếng Anh.

**Cập nhật 24/11/2026:** hướng stickman TẠM DỪNG. Hiện chỉ làm hướng video dài Limited animation ([[limited-animation-van-hoc-vn]]).

## flow-nhan-vat-3-thanh-phan
_"Trong Google Flow, mỗi nhân vật phải tạo đủ 3 phần (Portrait, Create Body, giọng) rồi mới làm nhân vật khác"_

Khi tạo nhân vật (Create character) trong Google Flow, luôn làm đủ 3 thành phần theo thứ tự rồi mới sang nhân vật kế tiếp: 1) **Portrait**, 2) **Create Body** (gõ mô tả ở ô "Describe body and outfit"), 3) **Select a voice**.

**Why:** 20/11/2026 người dùng chốt đây là quy trình chuẩn để nhân vật nhất quán + có giọng khi dựng scene (character-first), tránh lưu nhân vật dở dang chỉ có Portrait.
**How to apply:** mỗi lần Create character, đừng lưu khi mới có Portrait; tạo Body bằng mô tả và gán giọng trước, hoàn tất 1 nhân vật mới tạo con khác. (Nhân vật là con vật như chó thì giọng có thể bỏ.)

Liên quan: [[flow-video-van-hoc-stickman]]

## hyperframes-dung-phim
_"26/11/2026 thử Hyperframes (HeyGen, HTML→MP4) dựng cảnh A \"Ở hiền\"; máy công ty không có quyền admin, Node portable ở %USERPROFILE%\\tools"_

26/11/2026 thử Hyperframes để gỡ khâu dựng phim (người dùng đang kẹt ở dựng): cảnh A "Ở hiền" ở `video/o-hien-hyperframes/` (xuat_canh_a.py → canh-a/data.js + index.html, render canh-a.mp4). Người dùng thích ý tưởng "cùng dựng chung" qua Studio (họ chỉnh/tua, Claude sửa theo lời nhắn). Chưa muốn chuyển nhân vật thành phần tử HTML tĩnh để kéo trong Studio, chưa quyết chuyển cả clip 40s.

**Why:** máy không có quyền admin → winget cài Node thất bại; dùng Node zip portable `%USERPROFILE%\tools\node-v22.23.5-win-x64` (không có trong PATH, phải thêm tay). Mở index.html trực tiếp sẽ đen — phải xem qua `npx hyperframes@0.9.99 preview` (Studio, localhost:3002).

**How to apply:** mọi cài đặt phần mềm dùng bản portable/user-scope. Liên quan [[limited-animation-van-hoc-vn]], [[giong-ke-namminh-edge]].

## chien-luoc-ke-hang-xom
_"28/11/2026 chốt chiến lược kênh văn học: kênh nhỏ phải \"ké\" video hàng xóm (Suggested + Search) – research hàng xóm trước, rồi khai thác góc khác của tác phẩm"_

28/11/2026 người dùng chốt chiến lược chọn chủ đề cho kênh văn học (limited animation):

1. **Research hàng xóm**: tìm video cùng tác phẩm/tác giả đang còn được xem đều (≥ vài chục nghìn view, 1–2 năm gần đây), soi thumbnail/tiêu đề, gom từ khoá học sinh gõ (gợi ý YouTube).
2. **Khai thác góc khác** của tác phẩm nổi tiếng (nhân vật phụ, chi tiết bị bỏ qua, "vì sao…") → cùng truyện để được ké, khác góc để được bấm. Tiêu đề phải trả lời "cái này khác gì cái tôi vừa xem?".
3. Đóng gói thumbnail/tiêu đề nổi bật khi đứng cạnh hàng xóm; đo CTR (mốc ~4–5%) + giữ chân.

**Why:** số liệu Studio: "Ở hiền" (truyện ít người biết) chỉ 13 impressions, không có Suggested/Browse; "Cọc Bạch Đằng" (chủ đề đông) 940 impressions, 16 view từ Suggested nhưng CTR 1.6% nên YouTube ngừng đẩy sau ~2 ngày. Kênh nhỏ phải ké chủ đề; kênh lớn mới tự là chủ đề (Browse).

**How to apply:** trước khi chọn truyện cho tập mới, làm bước research trước; truyện ngách (như Ở hiền) để sau, hoặc bắc cầu tiêu đề sang truyện nổi tiếng cùng tác giả. Liên quan [[quy-trinh-dung-phim-van-hoc]], [[limited-animation-van-hoc-vn]].
