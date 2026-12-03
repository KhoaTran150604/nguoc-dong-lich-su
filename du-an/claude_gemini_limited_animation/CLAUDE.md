# Dự án: Limited Animation – Ngách văn học Việt Nam

> Trả lời người dùng bằng **tiếng Việt**, thân thiện, ngắn gọn.
> Quy ước chung của master file nằm ở `../../CLAUDE.md`.
> Lịch sử quyết định (giọng Đức Trí/NamMinh, VoiceStudio, Flow, Hyperframes, prompt nền, ké hàng xóm…) chuyển từ memory 03/12: `docs/quyet-dinh.md` — **không đọc mỗi phiên**, tra khi cần.

## Quyết định đã chốt (23/11/2026)

- **Phong cách:** Limited animation (hoạt họa giới hạn), ngách là **văn học Việt Nam**.
- **Nền (background):** tạo bằng **Gemini**.
- **Nhân vật:** vẽ mẫu bằng **Gemini** → **vẽ lại bằng code** (Bộ Bút, skill `bo-ve`) → đóng gói vào file **JSON**.
- **Chuyển động:** đơn giản. Muốn minh họa gì thì dùng **một bàn tay ảo** (hand-drawn/virtual hand) chỉ vào, kéo, đặt chi tiết.
- **Kể chuyện:** **1 người kể lại toàn bộ câu chuyện** (narrator duy nhất, không thoại nhiều nhân vật).

## ★ Nhân vật gốc (chốt 25/11/2026)

- **`scripts/hoathinh/but/nv/thanh_nien.py`** (anh thanh niên) là **chuẩn gốc**. Ảnh: `nhan-vat/thanh-nien.png`, so với mẫu: `nhan-vat/thanh-nien-so-sanh.png`.
- Nhân vật mới: **chép spec này**, chỉ đổi màu / tóc (`toc.chan`, `toc.vom`, `toc.soi`) / biểu cảm / phụ kiện. **Giữ nguyên**:
  - khung đầu `dau_hinh` (tròn, thon về cằm);
  - thân lấy từ `nv/nhu.py` (bia mộ, không tay, không chân);
  - vị trí mắt, mày, mũi, miệng trong `mat_ct`;
  - nét `rung=(5, 0.5)` và `phang=True`.
- Mặt: mắt vòng đen tâm trắng, mày cong, mũi móc nhỏ, miệng cười mỉm, tai chữ C nằm gọn trong tóc mai.
- Tóc: đo trên lưới R từ ảnh mẫu (vòm + chân tóc + sợi mảnh), không ước lượng bằng mắt.
- Phụ kiện cổ (`khan_caro`, ...) dùng để tách đầu với thân. **Không vẽ cổ.**
- Chấm mỗi nhân vật mới bằng agent `cham-anh-mau` (≥85).

## ★ Phong cách vẽ Gemini (chốt 24/11/2026)

- **2D phẳng kiểu sticker vector**, cho **cả nhân vật lẫn nền**. Ảnh mẫu: `phong-cach/mau/nhan-vat-mau.png` (ông già nền xanh).
- Mọi prompt Gemini lấy từ **`phong-cach/prompt-gemini.md`** (khối STYLE dán nguyên văn + dòng nội dung + câu sửa + checklist). Các "prompt gốc" trong `nen/` và `nhan-vat/` **đã hết hiệu lực**.
- Lý do bộ ảnh cũ ra "3D": prompt gọi ánh sáng (morning sun, warm light…) và không đính kèm ảnh mẫu. **Cấm từ chỉ ánh sáng**; giờ trong ngày chỉ đổi màu trời phẳng.
- **Nhân vật: sửa từ nhân vật gốc.** Gốc là `phong-cach/mau/nhan-vat-goc.png` (Nhu ver2, nền giấy). Đính kèm ảnh gốc, chỉ mô tả ngắn điểm khác (tóc, mặt, áo). Prompt gộp cả nhà ở `phong-cach/prompt-nhan-vat-v2.md`, tên ảnh `<ten>_v2.png` trong `ref/character/`. Đã có: `nhu_ver2`, `me_nhu_ver2`. Gemini hay tự thêm chân/tay/nền xanh → đầu prompt luôn có **LUẬT DÁNG NGƯỜI**: không chân, không tay, thân khối chuông liền, nền giấy.
- Tách nền giấy theo **viền đen ngoài cùng** (không tách theo màu): ngưỡng tối → lấp vùng ngoài chạm mép ảnh → giữ khối lớn nhất. Đã thử sạch trên Nhu, Mẹ ver2.
- **Biểu cảm: tự vẽ bằng code, không cần ảnh mẫu.** `chuyen-dong/bieu_cam.py [ma]`: xoá có chọn lọc nét trong `xoa_vung` (giữ nếp nhăn, râu, khuyên tai) → vẽ mắt/mày/miệng mới bằng Bộ Bút, co giãn theo khoảng cách 2 mắt. Mỗi nhân vật đo mặt 1 lần trong `MAT` (kiểu mắt `vong`/`mi`, đuôi mắt, màu mày, môi son, biểu cảm `goc` riêng). Ra `nhan-vat/bieu-cam/<ma>/` (14 biểu cảm, đã tách nền + `bieu_cam.json`), bảng tổng `nhan-vat/bieu-cam/_tong.png`. Chỉ đổi góc đầu/dáng mới cần Gemini. Đã làm đủ 9 nhân vật (`anh_trai_be_v2` dùng bản mặt thường tạo lại trên Flow 27/11). Ảnh Flow có thân chạm mép dưới: `tach_nen.tach_mask` tự chặn mép.
- Tách nền mọi nhân vật: `chuyen-dong/tach_nen.py` → `nhan-vat/tach-nen/`.
- **Bàn tay chỉ trỏ** (ngón trỏ duỗi) vẽ bằng code `chuyen-dong/ve_tay_tro.py` → kiểu `'tro'`: dùng khi chỉ ra cửa / chỉ chỗ cụ thể, đặt giữa vật được chỉ (vd giữa khung cửa).
- **Khóc:** dùng biểu cảm `khoc` (lệ trên má), video tự cho giọt lệ chảy từ khoé mắt xuống; icon `nuoc_mat` không còn vẽ vòng xanh to.
- **Bàn tay ảo:** bàn tay ngắn đến cổ tay, xoè/ngửa, đưa ra **gần nhân vật**, không có cánh tay/ống tay áo dài từ mép khung. Mẫu: `phong-cach/mau/ban-tay-mau.png`. Code `chuyen-dong/ban_tay.py` cắt **thẳng từ ảnh mẫu**: `chi` (ngón duỗi = mũi tên chỉ nhân vật), `do` (ngửa lòng, đỡ đạo cụ); hiện dần/mờ dần ngay cạnh nhân vật.
- **Logo Gemini ✦:** mọi nền phải xoá trước khi dựng – `chuyen-dong/xoa_logo.py` (đắp mảng kề bên ở 2 chỗ cố định) → `ref/landscape-sach/`.

## ★ Quy tắc dựng phim (rút từ research đối thủ Văn Vở, chốt 26/11/2026)

> **Trình tự + lệnh chạy + bài học tập 1:** `docs/quy-trinh-dung-phim.md` (kịch bản → storyboard → giọng → soát lặp → dựng → thumbnail → đăng). Đọc file này trước khi làm tập mới.

Nguồn: kênh @xinchaotoilavanvo (492K sub), ghi chú đầy đủ ở `G:\My Drive\Key Project\ytb-research-skills\research\vanvo_2026-11-26.md`. Công cụ dựng: **Hyperframes** (`video/o-hien-hyperframes/`), mốc thời gian theo giọng thật.

**Chọn đề & định dạng**
- **1 tác phẩm = 1 video trọn vẹn** ("Toàn bộ X trong N phút"). **Không chia phần**, vì phần sau tụt view 50–70%.
- Ưu tiên truyện về **đói, nghèo, bi kịch** (Nam Cao, Ngô Tất Tố, Vũ Trọng Phụng), vì nhóm này thắng lớn. Không làm lạc ngách. Shorts giờ yếu nên chỉ làm phụ.

**Kịch bản & storyboard (chốt 27/11/2026)**
- Kịch bản viết dạng **bảng 2 cột**: lời kể | hình + chuyển động + thời lượng. Nguồn dữ liệu duy nhất: `kich-ban/o_hien_v4.py` → `python chuyen-dong/storyboard.py` sinh ra `kich-ban/o-hien-v4.md` + storyboard.
- Câu trích trong «…» phải **đúng nguyên văn**, đối chiếu bản "Tuyển tập Nam Cao". Không thêm nhân vật/chi tiết truyện không có (vd: nhà Nhu **khá giả**, truyện **không có người bố**).
- **Mở bài = slide ảnh thật** trên nền giấy cũ, bàn tay ảo đặt từng tấm, kể tới đâu hình hiện tới đó. Chỉ dùng tư liệu hết bản quyền (Wikimedia Commons PD/CC0), ghi nguồn trong mô tả video. Lưu ở `ref/tu-lieu/`.

**Hook (20s đầu)**
- Mở bằng **trích nguyên văn** một câu mạnh trong truyện, đặt trên cảnh hoạt hình, rồi mới chào kênh.
- **Cấm** mở bằng tiểu sử tác giả, "dòng chảy văn học…" hay quảng cáo.

**Nhịp hình**
- Phần giới thiệu: đổi cảnh mỗi **4–6s** (thẻ chữ, ảnh tác giả, bìa sách).
- Thân truyện: giữ **1 nền 15–30s**, nhưng cứ **1–3s phải có một thay đổi nhỏ**: đổi biểu cảm, nhân vật vào/ra, icon, đạo cụ, zoom nhẹ. Không để khung đứng im quá 3s.

**Chuyển động hợp cảnh (chốt 27/11/2026)**
- Chuyển động phải **khớp với cảnh và nhân vật**, không trượt vô cớ. Vào từ cửa/cổng thì xuất phát **đúng chỗ cửa** trên nền, đi trên mặt đất (chân bám đường sàn).
- **Nhiều người đi vào qua một cửa:** người vào **đầu tiên đi XA nhất** (đứng ở chỗ xa cửa nhất), người vào **cuối cùng đứng GẦN cửa nhất**.
  - Như vậy không ai đi xuyên qua người khác, và hàng người dàn ra mượt.
  - Thứ tự vào cảnh và chỗ đứng phải tính cùng nhau.
- Đi xa hơn thì mất nhiều thời gian hơn: giữ cùng một tốc độ đi, không để người đi xa và người đi gần tới nơi cùng lúc.

**Bộ hiệu ứng (đã có trong `canh-a/index.html`)**
- **Thẻ giấy đánh máy** (nền giấy cũ, chữ Courier, gõ từng chữ) cho tên truyện, tác giả, năm, địa danh.
- **Icon manga** gắn theo nhân vật: `!` đỏ (bất ngờ), giọt mồ hôi (ngượng/lo), ✨ (khen/đẹp), 💢 (giận), `???` (khó hiểu).
- **Bóng nghĩ chỉ có hình, không chữ**. Riêng **lời thoại ở đoạn cao trào** dùng **mây thoại có chữ kiểu E** (mây phồng màu giấy cũ, viền đen, chữ đánh máy Courier, 2 chấm tròn dẫn về đầu người nói; chốt 28/11/2026): khai báo `thoai=[(vai, 'lời', mốc)]` trong khung, câu đã vào mây thì không lặp thẻ chữ. Hình phải **đúng nghĩa câu kể**: ví dụ "nhà chẳng giàu có gì" là đồng tiền + dấu X đỏ đóng dấu. Không chọn đồ vật lạc nghĩa.
- **Đạo cụ bật ra** đúng lúc lời kể nhắc tới.
- **Bàn tay ảo** là "người dẫn" **trong thân truyện**: chỉ vào nhân vật được giới thiệu, đỡ/chuyển đạo cụ.

**★ Khung bình luận chủ kênh (chốt 27/11/2026, chuẩn cả series)**
- Avatar chủ kênh **chỉ** xuất hiện để bình luận chen ngang ở chi tiết **vô lý / buồn cười** trong truyện, xong thì kể tiếp. Không thay bàn tay ảo.
- Ảnh: `ref/character/chu_kenh_v2.png` (gốc 2K, có tay – **cố ý**), tách nền `nhan-vat/tach-nen/chu_kenh_v2.png`. Prompt ở `phong-cach/prompt-nhan-vat-v2.md` mục "Avatar chủ kênh".
- Khung: **cắt thẳng** sang khung riêng (hard cut, không SFX), câu chuyện tạm dừng. **Nền be trơn**, **không nhãn chữ**. Avatar **nửa người, có tay**, **đứng giữa khung**, **không đạo cụ/vật chứng** (người dùng bỏ 27/11 – chỉ cần chủ kênh).
- Cử động: nhép miệng theo giọng + đổi 1 biểu cảm giữa chừng (`bieu_cam.py`) + icon manga.
- Giọng: **Thiện Minh** (VieNeu, nam miền Bắc), **tốc độ thường**, khác giọng kể Đức Trí để người xem nhận ra chủ kênh (chốt 28/11/2026, bỏ cách cũ "Đức Trí nhanh 10%"). Đặt ở `giong.py` (`VIENEU_GIONG_BL`).
- **Lời bình phải "chợ", đời** (người dùng sửa 27/11): nói như tám chuyện ngoài đời, **xưng "tôi"**, gọi "nhỏ Nhu", "nhỏ Nhượng"; dùng tiếng lóng, khẩu ngữ ("mắc cười", "chơi gì chơi kỳ", "binh", "có cái nịt", "ủa alo", "hết nước chấm", "xong, end"). Kiểu mẫu: *"Gặp tôi chắc có cái nịt các bạn. Tới đây tôi không nhường là xong, end!"*. Không viết văn vẻ, không giọng người kể chuyện.
- Mỗi đoạn ~10–15s, đổi biểu cảm theo từng nhịp câu (2–3 lần). Cà khịa **tình huống / kẻ bắt nạt**, **không chế giễu nhân vật khổ**. Không đưa ký hiệu đọc không được (`:))`) vào lời.
- Tần suất linh hoạt, không ép số lượng; lần đầu nên rơi vào ~2–3 phút đầu. **Không chèn vào đoạn bi kịch** cuối truyện.
- Lời bình Claude viết nháp → người dùng duyệt rồi mới dựng. "Ở hiền": thử sau C3-4, C4-5, C6-6 (không chèn từ C7).

**Thumbnail (chốt 28/11/2026)**
- Theo style kênh **Bảnh Tỏn** (research: `phong-cach/thumbnail-banh-ton.md`):
  - nhân vật chibi to ở tiền cảnh, có viền trắng sticker;
  - cảm xúc mạnh (khóc lệ xanh dài);
  - đạo cụ biểu tượng ở giữa;
  - **chỉ tên truyện** chữ đỏ to mép trên (Segoe UI Black) + dải giấy câu hỏi;
  - nền cảnh truyện mờ, sương trắng nửa dưới.
- Code: `video/o-hien-v4/thumbnail.py`. "Ở hiền" chốt **phương án B** (Nhu khóc + cái cân HIỀN/LÀNH?, "Hiền quá hoá hỏng?") → `video/o-hien-v4/o-hien-v5-thumbnail.png`.

**Âm thanh & giọng**
- **Chỉ 1 giọng kể** xuyên suốt (ngoài khung chủ kênh): **Đức Trí** (VieNeu-TTS, chốt 28/11/2026, thay NamMinh – xem `voice/CHON-GIONG.md`). Tạo giọng bằng python của venv `%USERPROFILE%\venvs\vieneu`: `video/o-hien-v4/giong.py`; mỗi khung đọc liền nguyên đoạn, không ghép từng câu. **KHÔNG nhạc nền** (chốt 27/11/2026, người dùng bỏ hẳn).
- Lời kể gần gũi, có chút dí dỏm. Kết video: mời like + comment truyện muốn xem tiếp.

**Nền cho dựng**
- **Mỗi nền là 1 ảnh Gemini riêng, 16:9, không chữ/nhãn**, đặt tên theo mã cảnh (`n1_san_nha.png`). Tấm ghép chỉ dùng làm ảnh mẫu style.
- **Nhập nền: dùng skill `nhap-nen`.** Mọi ảnh Gemini phải xoá logo ✦ / nhãn "AI" ở góc dưới phải trước khi dùng: `python chuyen-dong/xoa_logo.py --soat` → `ref/landscape-sach/n<mã>_<tên>.png`. Đã có đủ N1–N10 + N6b bản 2K sạch (27/11).

## Cách cứu series (3 trụ cột, theo thứ tự)

1. **Giọng đọc (Voice)** – giọng kể ổn định, là thứ nhận diện kênh.
2. **Cốt chuyện** – phải nghiên cứu kỹ chủ đề trước khi viết (nguồn, bối cảnh, tác giả, tác phẩm).
3. **Chọn chủ đề tốt, kể hay** – ưu tiên tác phẩm có kịch tính/hình ảnh rõ, kể được trong một mạch.

## Việc tiếp theo (chưa làm)

- [x] Tập 1 **"Ở hiền" (Nam Cao)** – đăng 12:00 28/11/2026: https://youtu.be/zyDp2yTg6Fk (playlist "Văn học Việt Nam", danh mục Film & Animation).
- [ ] Chọn tác phẩm tập 2 (đói/nghèo/bi kịch, tác giả đã mất), làm theo `docs/quy-trinh-dung-phim.md`.
- [x] Thử giọng đọc (voice) – đã chốt **Đức Trí** (VieNeu-TTS v3 Turbo, chạy CPU), xem `voice/CHON-GIONG.md`.
- [ ] Thử 1 nền bằng Gemini + 1 nhân vật vẽ bằng code → JSON (`nhan-vat/`).
- [ ] Thử 1 cảnh có bàn tay ảo để kiểm tra nhịp chuyển động.

## Phạm vi làm việc

- Hiện chỉ làm **hướng video dài** (Limited animation) trong thư mục này.
- Hướng **stickman + Google Flow** (memory `flow-video-van-hoc-stickman`) **tạm dừng**, không làm tiếp. Hai hướng tách riêng, không trộn file, kịch bản hay nhân vật.
