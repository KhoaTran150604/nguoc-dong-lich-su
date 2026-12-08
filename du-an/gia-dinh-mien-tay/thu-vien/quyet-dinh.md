# Lịch sử quyết định – Gia đình miền Tây

> Chuyển nguyên văn từ bộ nhớ (memory) của Claude ngày 03/12/2026 để bộ nhớ chung gọn lại.
> KHÔNG cần đọc mỗi phiên — tra file này khi cần lý do/chi tiết một quyết định cũ. Luật đang áp dụng nằm ở CLAUDE.md / thư viện của dự án.
> `[[tên]]` = tên mục khác (trong file này hoặc file quyet-dinh.md của dự án khác).

## tap04-13-bac-thang-thanh-cong
_"02/12/2026 tập 04 \"13 bậc thang\" Miền Tây đạt 11,9K view sau ~1,5h – người dùng chốt hướng đúng: MỘT tình huống đời thường rõ ràng (đếm ngược không bắt buộc)"_

Tập 04 Gia đình miền Tây "13 bậc thang" (giả bộ học, kich-ban/04-gia-bo-hoc.md) đăng công khai 02/12/2026 21:22 → 11,9K view, 95,7 giờ xem, +18 sub trong ~1,5h; 9,8K từ Shorts feed, 394 từ search. Tập đầu tiên nổ của kênh.

Người dùng chốt: **key là một tình huống rõ ràng** (đời thường, một tình huống, làm rõ bằng cách dựng) – đó là hướng đúng. **Không cần cứ phải có đếm ngược**; đếm ngược chỉ là một cách làm rõ của tập này.

**Why:** bằng chứng thật đầu tiên về hướng thắng của kênh; người dùng không muốn bị khoá vào một mẹo cụ thể.
**How to apply:** chọn chủ đề/kịch bản tập mới thì ưu tiên tình huống đơn, ai nhìn cũng hiểu ngay đang có chuyện gì, dựng cho rõ (hình, SFX, cận) – không ép mọi tập có đồng hồ đếm. Liên quan [[kich-ban-mot-tinh-huong-nen-gemini-ref]], [[hai-diem-mu]], [[quy-trinh-san-xuat-mien-tay]].

## quy-trinh-san-xuat-mien-tay
_"30/11/2026 chốt khung quy trình 6 bước sản xuất Short Gia đình miền Tây (trước khi đóng gói skill, làm Short 3)"_

Phỏng vấn 30/11/2026, người dùng chốt:
- Đóng gói: **1 skill tổng** (6 bước: research+chủ đề+kịch bản → storyboard → dựng → ghép giọng → hoàn thiện → đăng) **+ 1 skill research đối thủ** riêng.
- Đối thủ: tạm thời coi kỹ **Hẻm Chibi**; Claude thử tìm 2–3 kênh khác rồi báo, chưa tự thêm. Đối thủ mới thì người dùng tự đưa.
- Thư viện kiến thức lưu nhóm chủ đề / keyword / thumbnail / cách dựng; mỗi lần học được gì thì đề xuất sửa video hiện tại.
- Chủ đề: ≥10, xếp hạng. **Không copy, không làm lại chuyện kênh khác đã làm**, phải sáng tạo, không bó buộc giống Hẻm Chibi, hợp gia đình miền Tây.
- Điểm dừng chờ duyệt: **chọn chủ đề** và **video thô trước khi ghép giọng** (tránh tốn credit ElevenLabs). Các bước khác Claude tự làm.
- Chấm kịch bản: **một agent khác (không phải agent viết) chấm**, không gửi Gemini. Kiểm luật [[khong-tu-tren-troi-roi-xuong]].
- Giọng: mỗi câu 1 file, có **audio tag ElevenLabs v3** ([cười], [thì thầm]…), xem [[thoai-elevenlabs-dau-gach]].
- Short 50–65s, mục tiêu **1 tập/ngày**; đăng như tập 01–02, chỉ lên lịch, hỏi giờ mỗi lần.

**Why:** chuẩn hoá để ra tập đều đặn, không vẽ lại asset đã chốt, research đồ vật mới trước khi vẽ ([[ve-do-vat-theo-mau]]).
**How to apply:** khi viết skill hoặc làm tập mới của series, theo đúng các điểm duyệt và cách chấm trên.

## kich-ban-mot-tinh-huong-nen-gemini-ref
_"01/12/2026 Miền Tây: kịch bản 1 tình huống đời thường làm sâu, hành động phải thấy rõ; nền chính = prompt Gemini → ref → Claude vẽ lại code"_

1. Kịch bản Short: **một tình huống = một khoảnh khắc liền mạch** (một chỗ, một lúc, KHÔNG nhảy giờ, KHÔNG montage nhiều khách; 1 xung đột 2–3 người leo thang tới cao trào; kéo dài bằng chi tiết chứ không bằng sự kiện – người dùng xác nhận 01/12). Làm sâu, đừng nhồi nhiều sự kiện. Mọi hành động then chốt (đưa tiền, ăn vụng…) phải **cho thấy rõ trên hình** – chuẩn bị → hành động → phản ứng; không bắt khán giả tự suy.
2. Nền chính/phim trường: Claude viết **prompt Gemini** → người dùng tạo ảnh ref → Claude **vẽ lại bằng code** theo ref (thay luật cũ "nền 100% code không Gemini").

**Why:** tập 03 "Bán mở hàng" quá nhiều beat (mở hàng, ống tre, sổ nợ, ăn bánh, trả tiền) nên rối; người dùng thấy ref Gemini cho bố cục tiệm đẹp hơn tự nghĩ.
**How to apply:** khi brainstorm chủ đề, chọn 1 xung đột nhỏ + 3–4 beat. Phim trường mới: viết prompt vào docs/prompt-gemini-phim-truong.md trước. Liên quan [[rule-phim-truong-sitcom]], [[quy-trinh-san-xuat-mien-tay]], [[nen-theo-phong-cach-minh]].

## hai-diem-mu
_"01/12 – hài \"kiếm đồ\": vật nằm ngay trước mặt, lộ suốt, chỉ có hướng nhìn của nhân vật lệch đi (điểm mù), không giấu vật"_

Tình huống "kiếm đồ không ra" (tập 03 khăn quàng): vật phải **ngay trước mặt, lộ liễu suốt phim**, không bị che/giấu; cái hài là **hướng nhìn** của nhân vật luôn lệch (mặt cách vật vài tấc mà mắt ngó chỗ khác).

**Why:** người dùng: "vật thì vẫn ở đó, chỉ là hướng nhìn đi đâu – vậy mới hài". Bản trước cho Thanh chất đồ đè lên cặp (giấu vật) là sai ý.
**How to apply:** kịch bản/storyboard/dựng: giữ vật trong khung, màu tương phản; điều khiển mắt `nhin` + hướng đầu nhân vật tránh vật. Luật #31 trong thu-vien/bai-hoc.md. Liên quan [[kich-ban-mot-tinh-huong-nen-gemini-ref]].

## khong-tu-tren-troi-roi-xuong
_"30/11/2026 – kịch bản cấm tình tiết 'từ trên trời rơi xuống' (giọng ngoài khung gọi vào chỉ điểm); mọi thông tin phải có nguồn hiện trên hình, có lý do"_

Người dùng dặn (30/11/2026, tập 02 Đôi dép cho Má): **tránh kịch bản "từ trên trời rơi xuống"**. Ví dụ bị chê: Má đang trong nhà, tự nhiên có tiếng người ngoài nhà gọi vào chỉ điểm "thằng Thanh không mua bánh mì".

**Why:** tình tiết lộ chuyện mà không có nguyên nhân thì người xem thấy gượng, mất tin.

**How to apply:**
- Mỗi thông tin lộ ra phải đến từ nhân vật **đang có mặt trên hình**, với lý do tự nhiên. Cách đã duyệt: dì Năm đẩy xe rao "Bánh mì đây!", Má ra mua, lúc đưa bánh dì mới hỏi thăm "cháu Thanh tuần nay sao hổng ghé mua?".
- Người mới xuất hiện (dì Năm, hàng xóm…) phải được giới thiệu bằng hình/âm thanh trước khi nói câu quan trọng.
- Liên quan [[sitcom-gia-dinh-mien-tay]], [[ve-do-vat-theo-mau]].

## dung-lien-mach-va-do-sau
_"03/12 góp ý tập 05 Miền Tây – dựng liền mạch (hành động xong mới thoại, 1 chỗ = 1 shot), đầu quay lưng thật, vẽ theo độ sâu không chồng người lên đồ vật"_

Người dùng góp ý sau tập 05 "Mười con khô" (03/12/2026), áp dụng **từ tập sau**, không dựng lại tập 05:
1. **Dựng liền mạch:** không cắt cảnh theo từng câu thoại. Hành động chạy xong mới tới thoại (Má dậm chân → Mực chạy ra khỏi khung hẳn → giữ nhịp → mới nói); sau câu giữ hình 0,4–0,6s. Cùng một chỗ thì một shot liền, cam lia/zoom theo người.
2. **Đầu quay lưng phải là đầu thật** (`tt['sau']` → `toc_sau` trong nhan_vat.py), không úp hình đen lên mặt trước.
3. **Không chồng người lên đồ vật:** vẽ theo độ sâu (y chân, xa trước gần sau), đồ vật có vùng chiếm chỗ, người đứng cạnh/phía trước; đồ cầm tay ngang ngực.

**Why:** tập 05 bị cắt ~20 lần/78s, hành động bị cụt; Má như đứng trong nong, Thanh như đứng trên ghế, kéo như cắm vào nón.
**How to apply:** khi dựng tập mới đọc bai-hoc.md #50–52 và docs/rule-ve-phim-truong.md mục 7. Liên quan [[gop-y-video-hoat-hinh]], [[rule-phim-truong-sitcom]], [[quy-trinh-san-xuat-mien-tay]].

## sitcom-gia-dinh-mien-tay
_"28–29/11/2026 hướng mới – Short sitcom gia đình miền Tây (Má + Bảo lớp 8), nhân vật người ĐỦ TAY CHÂN vẽ 100% bằng code; đã chốt phong cách kiểu C, thân quả lê, đầu đè thân"_

Hướng mới (28/11/2026), học từ kênh Hẻm Chibi (research ở `du-an/claude_gemini_limited_animation/docs/research/hem-chibi.md`): Short 50–65s tình huống đời thường gia đình, POV, đồng cảm.

- Bối cảnh **miền Tây** (người dùng ở miền Tây), thị trấn/ven TP: nhà phố + vườn, ao, ghe, đám giỗ. Gọi "Má".
- Nhân vật chính: **Bảo, con trai lớp 8–9**. Gia đình phác: Má (boss, radar), Ba (sợ vợ, đồng phạm), em Út (mách lẻo), Ngoại (bênh cháu), con chó; phụ: chú Sáu, thằng Cu.
- Kịch bản khung 5 nhịp (hook → kế hoạch → leo thang → lật kèo → câu chốt), giọng miền Tây. Tình huống thử: mò pass wifi ở đám giỗ (kết: pass là tên ông cố).
- **Nhân vật KHÔNG phải limited animation hình chuông** – người dùng muốn **người đủ tay chân, giống người**, Claude vẽ + làm chuyển động + dựng phim toàn bộ bằng code.
- Phong cách chốt 29/11: **kiểu C "tay chân ống mềm"** (rubber hose), **đầu to ~2,9 đầu nhưng thân–chân cân đối**, **thân quả lê**, **đầu đè lên thân (không cổ)**. Bảng màu thử: C5 (màu chiều miền Tây, viền nâu).
- Code thử: `du-an/gia-dinh-mien-tay/thu-phong-cach/` (`ve_thu_c.py`, `ve_than_khop.py`).
- 29/11: persona cả nhà ở `du-an/gia-dinh-mien-tay/persona.md` (Má mặc đồ bộ hoa ở nhà, kẹp càng cua, túi bao tử). Người dùng chọn **bản vẽ 1** (không viền dày/bóng) làm chuẩn: `nhan-vat/nhan_vat.py`; bản 2 có bóng + viền ngoài dày lưu ở `nhan_vat_v2.py`.
- Chuyển động: `ve_nv(..., tt={bc, mo, chop, nghieng, nhun, chan, tay={-1/1:(góc vai, góc khuỷu)}, cam_dt})`; 8 biểu cảm trong `BIEU_CAM`; clip thử `chuyen-dong/thu_chuyen_dong.py` (ffmpeg pipe, 1080x1920, 24fps).
- 29/11 tập 01 "Mò pass wifi ở đám giỗ": nền tái dùng `nen/dam_gio.py` (sân rạp nhà chú Sáu + bàn thờ có modem), màn hình điện thoại cảnh chèn `ui/dien_thoai.py`, NV phụ trong `NV` (sau, cu, bac_hai, co_ba), kịch bản `kich-ban/01-mo-pass-wifi.md`, storyboard `storyboard/sb_01.py` (chờ duyệt trước khi làm video).
- 29/11 người dùng ĐỔI tập 01 thành **"Hội ăn lẹ"** (5 đứa ăn lẹ → vô phòng chú Sáu leo rank → Bảo pick Elsu → quýnh hình cục bụi → thoát trận; KHÔNG câu chốt). Kịch bản `kich-ban/01-hoi-an-le.md`, storyboard `storyboard/sb_02.py`; thêm NV ti/mai/teo, nền `nen/phong_ngu.py`, màn game tự vẽ `ui/game.py` (không chép art Liên Quân). Bản mò pass wifi để dành.

- 29/11 bản full đầu tiên: `video/hoi_an_le.py` (55s, 24fps, 15 cảnh; mở bằng lia ngang thấy nguyên tiệc; Bảo chữa thẹn "lỗi kỹ thuật, ván nháp, tao chấp" giữa ván 2–3). Nhạc: đầu "Hãy vâng lời" (markub), đoạn không thoại Silent Partner – Dog Park (file trong `claude_gemini_limited_animation/voice/sound/`); DEFEAT = tiếng thật cắt từ clip TikTok người dùng đưa. Xe: Wave + Air Blade vẽ theo mẫu. Lưu ý: surface skia phải tạo kiểu RGBA khi pipe ffmpeg rgba, không thì đảo màu.
- 29/11 chốt tập 01 (commit f25d4cd): giọng Bảo = Minh Triết + ffmpeg `atempo=1.12,rubberband pitch +1 nửa cung formant=preserved` (librosa đổi cao độ làm nhoè chữ – đừng dùng); Mai = Thùy Dung +1.5, Tí = Mỹ Duyên; câu hô 1 người = Minh Triết ghép từng vế (`am-thanh/ghep_ho5.py`, mốc dô/uống ở `thoai-01/01_ho.json`). Con nít cầm máy ngang ngang cằm, thấy ỐP LƯNG (không thấy màn hình). Thumbnail `video/thumbnail_01.py`; thông tin đăng `docs/01-hoi-an-le-dang-youtube.md`.
- **Từ tập 02 (29–30/11) con trai lớn tên THANH** (Nguyễn Gia Thanh), thay Bảo. Người dùng nhắc: thoại người ngoài gọi là "thằng Thanh", KHÔNG gọi theo thứ ("thằng Hai/Tư"). Má được gọi "chị Tư". Tập 02 "Đôi dép cho Má" kịch bản `kich-ban/02-doi-dep-cho-ma-v3.md` (30/11: bỏ hook, bỏ sổ nợ, kể theo thời gian).

**Why:** biểu cảm phải đọc rõ trên điện thoại (đầu to), dáng vẫn ra người; khác Hẻm Chibi (bé Bin, hẻm Sài Gòn).
**How to apply:** nhân vật mới của series này dựng theo khung trên; liên quan [[chien-luoc-ke-hang-xom]], [[nhan-vat-khong-co]].
- 30/11 (tối) tập 02 bản 3: dì Năm sửa mặt khác Má (da ngăm, mặt tròn, mắt hột nhãn, tóc muối tiêu rẽ giữa, nốt ruồi, bông tai). Video `video/doi_dep_cho_ma_v3.py` → `doi-dep-cho-ma-v3.mp4` (~78s). Thoại ElevenLabs flow `QtzvIaCXq1MAz3EZfweS`, đã đủ 19 câu (dì Năm = Phương Loan, Út = Thảo, chờ người dùng nghe duyệt). 30/11 tối CHỐT video tập 02 (80,5s): nhạc buồn = Moonlight Sonata (voice/sound, chuẩn RMS −14 dB), BỎ bong bóng thoại (HIEN_BONG=False), Má vòng ra TRƯỚC xe bánh mì (không xuyên xe), Thanh đi học ra ô cửa thông tiệm (góc 1, khuất sau khung) chứ không đi ngang mép khung. Thumbnail kiểu STICKER (`video/thumbnail_02.py`, viền trắng cắt dáng bằng EDT, nền vàng chấm bi). ĐÃ ĐĂNG CÔNG KHAI 30/11 https://youtube.com/shorts/s-Q38Fa_fLc, playlist mới "Gia đình miền Tây", related = Đám giỗ nhà ông Sáu; thông tin ở `docs/02-doi-dep-cho-ma-dang-youtube.md`. Tập sau: thêm vào playlist này, related = tập trước.

## rule-phim-truong-sitcom
_"29/11/2026 chốt rule phim trường series Gia đình miền Tây theo Hẻm Chibi – người nhỏ 28%, đồ to đúng cỡ, nền vẽ 100% code (không Gemini)"_

29/11/2026: người dùng chê tập 01 Hội ăn lẹ "chưa đủ chi tiết, sai kích cỡ người/đồ vật". Research Hẻm Chibi rồi chốt rule ở `du-an/gia-dinh-mien-tay/docs/rule-ve-phim-truong.md`, số liệu trong code `nen/thuoc.py`.

- Người lớn chiếm 28% khung trong nhà và 20% ngoài trời ("same same Hẻm Chibi là được"). Chân nhân vật ở y=69%. Đáy khung từ 76% trở xuống để trống cho nút YouTube. Đồ vật tính theo HN (tủ lạnh 1,35 HN, cửa 1,6 HN).
- Giữ nhân vật kiểu C riêng của kênh, không đổi theo Bin.
- Ánh sáng chỉ dùng mảng phẳng (bóng, mảng nắng, phủ màu theo giờ), vẫn cấm blur/glow. Bong bóng thoại nhỏ, chữ khóa tô đỏ, bỏ nhãn tiêu đề to.
- **Nền do Claude vẽ bằng code, KHÔNG dùng Gemini/Flow** cho series này. Lúc đầu người dùng chọn phương án C, sau đổi ý để đồng bộ nét. Riêng series này điều này thay cho [[nen-theo-phong-cach-minh]] và [[flow-nen-tay-du]].
- Phim trường: 3240×1920, 3 góc máy 9:16. Trong nhà, trái là phía tiệm, phải là nhà sau.
- Phim trường 1 phòng khách: `nen/phong_khach.py`, có bản ngày và bản đêm. Danh sách 7 phim trường nằm trong file rule.
- Người dùng sửa: phòng khách miền Tây chỉ có bàn ghế gỗ và tivi để tiếp khách. Tối dắt xe máy vô đậu, có nhà giăng võng. **Tủ lạnh để trong bếp, không để phòng khách.** Góc 1 đã đổi thành "hiên trong": ngày giăng võng, đêm đậu xe (`lop={'vong'}` hoặc `{'xe'}`). Lần sửa 2: bỏ Thần Tài khỏi chỗ để dép/nón. **Xe và võng đặt DỌC theo hướng dắt vô** (xe vẽ nhìn từ đầu xe bằng `xe_truoc`). Nón bảo hiểm và võng inox lưới xanh vẽ theo ảnh mẫu người dùng gửi. Kệ tạp hoá xếp 4 tầng theo loại, mỗi món một nhóm 3 cái, mô phỏng màu bao bì các hãng quen. Chi tiết ở mục "Luật đặt đồ" trong file rule. Lần sửa 3: võng dọc nhìn méo (2D gần nhìn thẳng) nên đổi lại giăng **ngang song song tường**; vật dài luôn đặt song song tường, chỉ vật ngắn hoặc nhìn chính diện mới đặt dọc. Sau đó người dùng bảo **bỏ hẳn võng ở góc 1 (vướng)**. Kệ giày 3 ngăn có giày Nike/Adidas/Biti's, **logo vẽ to, đậm**. Mọi chi tiết phải có nét viền. Góc 1 thêm "kho tạm" của tiệm (thùng mì, két nước; bỏ bình gas và bao gạo vì không ai để ở phòng khách). **Không đặt ghế hay đồ ngay lối đi.** Dép tổ ong vẽ theo ảnh mẫu (vàng kem, đế xuồng, hở mũi, hở gót). Đồ quen thì xin hoặc tìm ảnh mẫu thật rồi mới vẽ. **Góc 1 và góc 3 là cặp góc quay ngược nhau** (vô cửa là thấy bàn ghế + tivi): chuyển giữa hai góc này thì cắt cảnh, không lia.


Cũng ngày 29/11: **góc 1 chốt**. Góc 3 đổi theo kiểu **tivi ở bức tường thứ 4**: nhân vật kiểu C chỉ ngồi quay mặt ra máy, nên salon kê sát tường quay ra máy, tivi nằm phía máy quay (cần thấy tivi thì cắt cảnh chèn qua vai), tường sau salon là tủ kính. Sàn chốt **gạch men trắng vân đá** (`nen/gach.py`, `san_gach(c,'men_trang')`). Không dùng hoa 4 cánh vì giống y Hẻm Chibi. Còn 5 mẫu khác ở `docs/mau-gach.png`. Người dùng muốn làm hết tầng 1 trước: phòng khách → bếp → phòng ngủ.

**Why:** tập đầu người to, đồ nhỏ, nền trống nên nhìn "chưa đủ". Gemini vẽ nền thì lệch nét so với nhân vật code.
**How to apply:** phim trường mới import `thuoc.py`, render bằng `xuat_thu()` (3 góc có người + vạch chuẩn) và so với Hẻm Chibi trước khi đưa người dùng duyệt. Trước khi vẽ phải mô tả phương án (phong cách, vật liệu, đồ đạc theo gia đình) cho người dùng duyệt. Liên quan [[sitcom-gia-dinh-mien-tay]], [[chuan-hoat-hinh-sitcom]].

## phim-truong-trong-tiem-cam-theo
_01/12 góp ý storyboard tập 03 Miền Tây – tiệm phải có lối đi vào, nói chuyện trong tiệm; nhạc nền nhịp chạy suốt; cam đi theo người_

Người dùng xem storyboard tập 03 (01/12/2026): cảnh trước tiệm rối, quầy chắn trước cửa, khó hiểu.
- Không để tủ/quầy chắn mặt tiền; chừa **lối đi vào**, khách vào lối đó, đứng **trong tiệm** nói chuyện → vẽ phim trường trong tiệm.
- **Nhạc nền có nhịp chạy suốt** (kiểu Hẻm Chibi), có thoại thì hạ nhỏ chứ không tắt, không để tụt không khí.
- **Cam đi theo người** (lia trên nền rộng, đẩy vào), không đứng yên.
**Why:** video đứng một chỗ + chỉ có thoại làm tụt không khí, người xem khó theo.
**How to apply:** mọi tập Miền Tây từ tập 03; ghi trong thu-vien/bai-hoc.md #26–28. Liên quan [[rule-phim-truong-sitcom]], [[quy-trinh-san-xuat-mien-tay]].

## ve-do-vat-theo-mau
_"30/11/2026 – trước khi vẽ đồ vật phải research ảnh mẫu thật; chuyển động nhân vật phải khớp nền (hướng đi, bậc thang, độ sâu)"_

Người dùng dặn (30/11/2026, tập 02 Gia đình miền Tây): **vẽ đồ vật nào cũng research lấy ảnh mẫu trước** (ví dụ bánh mì), rồi mới vẽ bằng code; và **chuyển động nhân vật phải hợp lý so với background**.

**Why:** đồ vẽ theo trí nhớ ra sai dáng (bánh mì cũ giống cái bánh cuộn; dép chợ thật ra không có hộp). Nhân vật đứng lơ lửng, đi sai hướng cửa là lộ ngay.

**How to apply:**
- Tìm ảnh trên Bing Images (lấy link ảnh nhỏ bằng JS trong trình duyệt app), ghép bảng mẫu vào `docs/mau-<tập>/` kèm `ghi-chu-mau.md` ghi đặc điểm rút ra. Sau đó mới sửa/vẽ đạo cụ, rồi render bảng đạo cụ để so với mẫu.
- Storyboard: trái = ra tiệm/đường, phải = cầu thang (góc 3); leo thang thì chân đặt đúng mặt bậc, vẽ lại lan can đè lên người; đứng sát tường sau thì thu nhỏ theo phối cảnh sàn; có mũi tên hướng đi. Mẫu: `storyboard/sb_04.py`.
- Liên quan [[sitcom-gia-dinh-mien-tay]], [[rule-phim-truong-sitcom]].

## thumbnail-sticker-mien-tay
_"02/12/2026 – Gia đình miền Tây: người dùng muốn thumbnail kiểu sticker như tập 02, không vẽ màn hình điện thoại; tập 04 đăng công khai ngay"_

Thumbnail Short "Gia đình miền Tây" dùng **kiểu sticker như tập 02** (viền trắng cắt dáng, nền vàng chấm bi, nhãn đỏ/xanh), là ngoại lệ của luật "mỗi tập một kiểu" ([[thumbnail-moi-nhan-vat-khac-nhau]]). Không vẽ màn hình điện thoại trong thumbnail.

**Why:** 02/12 người dùng xem bản cận mặt + điện thoại game của tập 04 rồi bảo "hình sticker như video short 2" và "bỏ cái màn hình điện thoại đi".

**How to apply:** Thumbnail tập mới → import `sticker/chu/nen` từ `video/thumbnail_02.py`, đổi nhân vật/chữ/đồ theo tập. Tập 03 và 04 người dùng đều bảo đăng **công khai ngay** chứ không lên lịch, nên vẫn hỏi mỗi tập nhưng để "Công khai ngay" làm lựa chọn đầu. Đăng bằng Claude in Chrome được (file <10 MB thì file_upload thẳng).

**Bố cục (02/12, người dùng xem tab Shorts của kênh):** chữ tiêu đề trên đặt cao quá bị che → hạ xuống y ≥ 330 (khung 1080×1920, tab Shorts cắt ~150 px trên/dưới). Bỏ nhãn chữ phía dưới vì không thấy rõ. Đã ghi vào skill san-xuat-mien-tay/buoc-5-hoan-thien.md mục 5c.

## am-thanh-gia-dinh-mien-tay
_"29/11/2026 – âm thanh series Short Gia đình miền Tây: giọng VieNeu miền Nam theo nhân vật, SFX/nhạc nguồn thương mại, lip-sync mo, lệnh mix ffmpeg"_

Mọi quyết định âm thanh của series Gia đình miền Tây ghi ở `du-an/gia-dinh-mien-tay/docs/am-thanh.md` — đọc file đó trước khi làm giọng/tiếng.

Tóm tắt: chỉ dùng giọng **miền Nam** của VieNeu-TTS v3 Turbo (Apache-2.0, model card xác nhận dùng thương mại được; tránh bản 0.3B CC BY-NC). Nữ Nam: Thùy Dung, Thục Đoan, Mỹ Duyên, Kim Thanh; nam Nam: Đức Trí, Thái Sơn, Minh Triết, Adam. Trẻ em/bà già = pitch-shift + time-stretch (mẫu ở `am-thanh/nghe-thu/`), chờ người dùng chọn. SFX: Pixabay, YouTube Audio Library, Kenney CC0, Freesound chỉ CC0/CC BY. Lip-sync: `am-thanh/mo_mieng.py` → dãy `mo` theo khung. Mix: −14 LUFS, TP −1.5, nhạc −20 dB + sidechain, loudnorm 2 lượt.

**Why:** khán giả Hẻm Chibi chê giọng lẫn Bắc–Nam; OmniVoice cấm thương mại (xem [[giong-doc-voicestudio]], [[giong-duc-tri-vieneu]]).
**How to apply:** dùng bảng giao vai + lệnh trong am-thanh.md; cập nhật file đó khi người dùng chốt giọng. Liên quan [[sitcom-gia-dinh-mien-tay]].

## giong-gemini-tts-achird
_"29/11/2026 – Gia đình miền Tây: nhân vật chính Thanh CHỐT giọng ElevenLabs 'Nam - Southern (Mekong Delta)' Bến Tre (voice_id CuHXftmpgrOVi0bH0sr3); clone VieNeu 'Thanh' thành dự phòng"_

29/11/2026 (tối): người dùng nghe so giọng trên ElevenLabs (qua MCP `elevenlabs`) và **chốt giọng nhân vật chính Thanh = ElevenLabs "Nam - Southern (Mekong Delta)"**, giọng nam trẻ miền Tây Bến Tre, `voice_id = CuHXftmpgrOVi0bH0sr3`, model `eleven_v4`. Giọng này thay cho clone VieNeu `voice='Thanh'` (giọng người dùng tự thu, chốt sáng cùng ngày). Giọng Cường (Southern Cinematic) đã nghe và không chọn. Cũng ngày này, nhân vật chính đổi tên Bảo → Thanh (tập 01 đã đăng vẫn là Bảo).

Tài khoản ElevenLabs đang ở **gói Free: 10.000 credit/tháng, khoảng 1 credit/ký tự, không được dùng thương mại**.

**Why:** người dùng muốn một giọng miền Tây đặc trưng cho kênh. Clone VieNeu đọc phẳng và hay sai chữ.
**How to apply:** thoại của Thanh tạo bằng `creative_generate_speech` (voice_id trên, `generations_count` 1 cho đỡ tốn credit). 29/11 người dùng quyết định cứ dùng gói Free vì kênh chưa bật kiếm tiền. Khi đăng video thì ghi nguồn "Voice: ElevenLabs" trong mô tả. Khi kênh sắp bật kiếm tiền phải nhắc người dùng nâng lên gói Starter. Clone VieNeu `voice='Thanh'` giữ làm dự phòng offline. Gemini Achird dùng cho câu diễn mạnh nếu cần. **Giọng Má CHỐT = ElevenLabs "Lam Vy"** (`BfchfKCM67ImGdaJ1smU`, nữ trung niên miền Nam). Đã loại Nhi (quá trẻ) và Phương Loan. Chi tiết ở `du-an/gia-dinh-mien-tay/docs/am-thanh.md` mục 8–9. Liên quan: [[am-thanh-gia-dinh-mien-tay]], [[sitcom-gia-dinh-mien-tay]].

## thoai-elevenlabs-dau-gach
_"29/11/2026 – quy trình thoại ElevenLabs: người dùng đưa thoại cách nhau bởi dấu | → tạo từng câu, tự tải hết file về am-thanh rồi ghép vào video"_

Người dùng dặn (29/11/2026): khi đưa thoại **cách nhau bởi dấu `|`**, mỗi đoạn là một câu thoại riêng. Claude tạo từng câu trên ElevenLabs bằng giọng đã chốt cho vai đó, **tự tải hết file âm thanh về**, rồi **ghép vào video**. Không cần hỏi lại bước tải.

**Why:** người dùng muốn từ thoại ra thẳng video, không phải tự tải từng file trên web.
**How to apply:**
- Câu có ghi tên vai (vd `Má: ...`) thì dùng giọng của vai đó. Thiếu tên vai thì hỏi 1 lần.
- Mỗi câu gọi `creative_generate_speech` với `generations_count` 1, cùng một `flow_id`.
- Lấy link qua `creative_get_generations` rồi curl về `du-an/gia-dinh-mien-tay/am-thanh/elevenlabs/<tập>/NN-<vai>.mp3`. Link tải hết hạn sau khoảng 3 tiếng.
- Ghép vào video theo `docs/am-thanh.md` (lip-sync `mo_mieng.py`, mix −14 LUFS).
- Giọng đã chốt nằm ở [[giong-gemini-tts-achird]]. Liên quan: [[am-thanh-gia-dinh-mien-tay]].

## nhac-nen-1-2-bai-goc
_"01/12/2026 luật nhạc nền Short: mỗi video 1–2 bài gốc cùng chủ đề, không cắt vụn nhiều bài; không bao giờ im; SFX kèm mọi hành động"_

Nhạc nền mỗi video: chọn **1–2 bài làm gốc** trong một chủ đề (vd Năng động + Hồi hộp), KHÔNG lấy hết các bài rồi mỗi đoạn chèn một ít.
Video **không bao giờ im**: không có tình huống → nhạc nhẹ (hạ volume/đoạn êm), có tình huống → nhạc mạnh lên.
Mọi hành động phải có **SFX kèm** (uống nước → "ực ực", lấy bánh → sột soạt…).

**Why:** người dùng nghe bản thô tập 03 thấy nhạc nhảy bài liên tục, rời rạc; nhạc nền "chưa được".
**How to apply:** khi dựng NEN_NHAC chỉ dùng 1–2 file, điều tiết bằng volume/đoạn của chính bài đó; rà từng hành động để gắn SFX. Liên quan [[phim-truong-trong-tiem-cam-theo]], [[am-thanh-gia-dinh-mien-tay]].

## kich-ban-cham-nhieu-agent
_"Kịch bản là phần \"ăn tiền\" → nhiều agent chấm điểm + Gemini chấm chéo, đạt ≥85 mới chốt"_

Với video Tây Du, người dùng coi **kịch bản là phần ăn tiền**: phải cho **nhiều agent trao đổi + chấm điểm độc lập** (hội đồng nhiều trục: lore/chính xác, sức hút-giữ chân, nhịp-khả thi sản xuất), sửa theo góp ý rồi **chấm lại tới khi đạt**. Sau đó **dùng Gemini API chấm chéo** (giám khảo ngoài).

**Mốc:** ban đầu nói >90, sau **chốt ≥85 là đạt** (21/11/2026).

**Why:** muốn kịch bản chắc trước khi tốn công làm hình/animation; muốn điểm khách quan từ cả agent nội bộ lẫn Gemini.

**How to apply:** viết v1 → spawn 3+ subagent chấm /100 từng trục → gom góp ý sửa v2 → gửi lại chính các agent đó chấm lại (SendMessage, rẻ hơn) → chạy script Python gọi Gemini chấm chéo (key ở `G:\My Drive\env\api_key.txt`, dòng PowerShell chứa key sau `-Value`; model `gemini-2.5-flash`, tắt thinking + maxOutputTokens cao, ghi output ra file UTF-8 vì console Windows cp1252). Cuối cùng gom hết (kịch bản + điểm + đối soát asset) ra **1 artifact** để người dùng duyệt, **chưa render video**. Xem [[nhan-vat-chibi-tay-du]], [[gop-y-video-hoat-hinh]].

**Cập nhật 29/11/2026 (Gia đình miền Tây tập 02 bản 3):** người dùng nói "ko cần agent" và tự chốt kịch bản khi Gemini chấm 92. Kịch bản sửa theo góp ý của người dùng thì chỉ cần Gemini chấm, không gọi hội đồng agent, trừ khi người dùng yêu cầu.

## video-dai-ghep-short
_"05/12/2026 – video dài 16:9 ghép từ các Short: đánh số theo view (cao nhất = Tập 01, luôn bắt đầu Tập 01), mỗi chuyển tập có title card + giọng Má đọc tên tập + nhạc YouTube Audio Library"_

Người dùng chốt cách làm video dài 16:9 gộp các Short (05/12/2026):
- **Đánh số theo view: tập view CAO NHẤT = Tập 01**, và **luôn mở màn bằng Tập 01** (hook mạnh nhất lên đầu). KHÔNG theo số Short gốc.
- Lineup chỉ lấy Short **> 3k view**, **loại "Đám giỗ nhà ông Sáu"**. Tập mới chưa có view (vd tập 06) để **cuối**.
- Mỗi điểm chuyển tập: **title card** (ảnh Gemini `nen/title_card.png` + ruy băng "TẬP 0X — tên") + **giọng Má ElevenLabs** (`BfchfKCM67ImGdaJ1smU`, mẫu "Tập <số>. <tên>") + **nhạc chuyển tập lấy từ YouTube Audio Library** (`Silent Partner - Spring In My Step`, thư mục `am-thanh/nhac/audio-library/happy/`) — **KHÔNG tự tạo nhạc**.
- Mỗi tập **cắt bỏ end-card outro** ("SERIES/ĐĂNG KÝ") = thời lượng cảnh `'end'` trong script video.
- Khung chiếu: Short 9:16 sắc nét ở giữa (PW=608, PX0=656), 2 bên nền khu phố nhòe, số tập góc trái, watermark kênh góc dưới trái.

**Why:** đẩy tập mạnh lên đầu để giữ chân; video dài để cày 4000 giờ xem (Short cũ khán giả đã xem → nhìn retention, không nhìn view); nhạc phải nguồn miễn phí bản quyền của YouTube.
**How to apply:** code ở `video-dai/khung_16_9.py` (render title/nền, `--tap <Short> --so <số bản dài>`) + `video-dai/ghep_full.py` (sửa list `EP` rồi chạy). Bản đăng đổi `-preset` sang `slow`, `-crf 18`. Nhật ký chi tiết: `docs/nhat-ky/2026-12-05-video-dai-ghep-short.md`. Liên quan [[chien-luoc-ke-hang-xom]], [[tap04-13-bac-thang-thanh-cong]], [[giong-gemini-tts-achird]].

## di-ngang-goc-3-4
_"06/12/2026 – nhân vật đi ngang phải XOAY ¾ về hướng đi (không đi chính diện kiểu cua bò); tay vung ngược chân"_

Người dùng thấy đi ngang mà mặt nhìn thẳng máy (bước–khép) "như cua". Đã thử 4 kiểu (¾ · nghiêng hẳn · đi chéo về máy · cắt cảnh) – `may-dung/thu_di.py`, `ra/thu-4-kieu-di.mp4` – người dùng **chốt ¾**.
- Đi ngang (máy dựng `di`): người xoay ¾ về hướng đi, hai chân bước qua nhau, chân trụ đứng yên (pha bước tính theo quãng đi), **tay vung ngược chân, trễ 1 nhịp, vung tới thì khuỷu gập**, người hơi đổ tới trước.
- Vẽ ¾: `may-dung/xoay.py` (dùng chung số đo/mặt/tóc của `nhan_vat.py`). Hiện mới làm kỹ cho **Thanh (`bao`)**; nhân vật khác cần soi lại tóc ¾ khi dùng.
- Nghiêng hẳn chỉ dùng cho cảnh đi xa/chạy; cắt cảnh dùng cho quãng đi dài.

**Why:** đi chính diện mà dịch ngang nhìn giả; ¾ vẫn thấy 2 mắt + biểu cảm mà bước chân tự nhiên.
**How to apply:** kịch bản máy gọi `di` như cũ – máy tự chọn ¾ khi đi ngang là chính.

## thu-vien-dong-tac-9-mot-luc-mot-nguoi
_"06/12/2026 – chốt 9 động tác máy dựng; MỖI LÚC CHỈ MỘT NGƯỜI DIỄN"_

Người dùng duyệt `may-dung/ra/duyet-dong-tac.mp4` + `duyet-dong-tac-2.mp4` và chốt thư viện: **đứng thở · đi (¾ khi đi ngang) · lên/xuống ghế · đặt đồ · ngồi/đứng dậy · chỉ tay · chống nạnh · giật mình**. Động tác viết 1 lần dùng cho mọi nhân vật (máy lấy số đo từng người); riêng hình xoay ¾ làm 1 lần cho mỗi nhân vật (đã có Thanh, Má).
- Lỗi người dùng bắt ở ô ghép: Má chỉ và Thanh giật mình **chạy cùng lúc** → rối. Luật: **một lúc một người diễn**, người phản ứng đợi người kia xong. Kịch bản máy có cú pháp `ma+0.1 thanh giat` (đợi Má xong + 0,1s); máy báo ⚠️ "diễn CÙNG LÚC" nếu 2 người chồng giờ.

**Why:** khán giả chỉ nhìn được một chỗ; diễn đè nhau thì mất cú phản ứng.
**How to apply:** viết kịch bản máy theo nhịp hỏi–đáp: người A làm xong → `A+0.1` người B phản ứng. Gặp ⚠️ cùng lúc thì dời, trừ khi cố ý (vd cả nhà cùng giật mình).
