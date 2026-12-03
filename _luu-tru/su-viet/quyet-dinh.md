# Lịch sử quyết định – Sử Việt / Gâu Nghệ (lưu trữ)

> Chuyển nguyên văn từ bộ nhớ (memory) của Claude ngày 03/12/2026 để bộ nhớ chung gọn lại.
> KHÔNG cần đọc mỗi phiên — tra file này khi cần lý do/chi tiết một quyết định cũ. Luật đang áp dụng nằm ở CLAUDE.md / thư viện của dự án.
> `[[tên]]` = tên mục khác (trong file này hoặc file quyet-dinh.md của dự án khác).

## linh-vat-meo-nghe
_"18/11/2026 linh vật kênh: chó Border Collie \"Gâu Nghệ\" (trước đó Mèo Nghệ), thay hẳn Văn – Võ; cách đặt tên + vẽ linh vật"_

**Cập nhật cuối 18/11: đổi sang chó Border Collie "Gâu Nghệ"** (cách điệu, đen-trắng hoặc vàng nghệ-trắng; chờ chọn mẫu). Trước đó: Linh vật kênh = **Mèo Nghệ**: mèo cam (đực), đi đứng như người, mặt lém lỉnh, thông minh. Thay hẳn Anh Văn – Em Võ.

**Kênh (18/11/2026):** series Gâu Nghệ lên NGAY trên kênh hiện tại (Song Tử Kể Sử, một Gmail), làm playlist riêng; đổi tên/avatar kênh theo Gâu Nghệ SAU (YouTube giới hạn đổi tên trong 14 ngày) – chỉ đổi khi series đã chạy ổn. Dàn phụ thử: Mít, Mướp, Sào, Đậu (`scripts/hoathinh/to_doi.py`).

**Hướng mới (18/11/2026 tối):** kênh KHÔNG bó vào kể sử – thành series xoay quanh **cuộc đời Gâu Nghệ**. Gâu Nghệ là con vật DUY NHẤT, mọi nhân vật khác là **con người** (để Gâu nổi bật) → dàn mèo trong to_doi.py chỉ là bản thử. Các dạng người dùng nêu: giải đáp thắc mắc, "các kiểu người khi…" (vd đi đánh cầu lông), video dài có cốt truyện (vd "hành trình vô địch cầu lông trường"), du hí các nước, hỏi ngược / góc khuất (truyền thuyết có thật không). Nội dung dữ kiện (sử, truyền thuyết, quốc gia) vẫn theo luật nguồn mục 5 CLAUDE.md; nội dung hài hư cấu thì không cần.

**Chốt 18/11/2026:** Gâu Nghệ là **học sinh cấp 3**. Chiến lược: **chủ đề trước, nhân vật sau** – người dùng lo "Gâu chưa nổi tiếng, kể đời Gâu ai nghe?" → tiêu đề/móc luôn là chủ đề người xem đã quan tâm (các kiểu người, đời học sinh, thắc mắc, góc khuất truyền thuyết), Gâu là "người dẫn"; truyện dài về đời Gâu (vô địch cầu lông trường) để sau khi đã có người theo dõi.

**Why:** người dùng muốn một linh vật dễ thương, dễ nhớ, không trùng. Đã loại: Khỉ Gió (nghe kỳ), Cơm Nguội (kênh sử hoạt hình 92K trùng), Mèo Cam Đoan / Mèo Cam Tò Mò (nhóm "Mèo Cam…" quá đông), Gâu Ký (quá chung), Bố Đời Cô Ly (khó gõ tìm).

**How to apply:** tên phải gõ tìm dễ (một cách viết), không trùng kênh YouTube (tra mục Kênh trước khi đề xuất), ưu tiên chơi chữ 2 nghĩa kiểu "Thỏ Bảy Màu". Trả lời ngắn — người dùng than "lâu quá" khi trả lời dài. Vẽ nhân vật theo [[chuan-hoat-hinh-sitcom]]; nhân vật CÁCH ĐIỆU (không cần giống con vật thật, kiểu Thỏ Bảy Màu); thân+tay+chân vẽ thành MỘT khối liền viền (`blob` trong scripts/hoathinh/meo_nghe_cach_dieu.py) – người dùng rất ghét tay lệch khỏi người.

## chuan-hoat-hinh-sitcom
_"Chuẩn hoạt hình kênh Song Tử Kể Sử chốt 18/11/2026 – sitcom nền chi tiết, nhân vật nhỏ, ánh sáng chiều dịu"_

Người dùng lấy kênh sitcom hoạt hình Thỏ Bảy Màu làm **chuẩn phong cách** (không phải nhân vật). Demo 21s Văn – Võ bến sông được duyệt "đẹp, ưng" ngày 18/11/2026: nhân vật nhỏ đơn giản, nền vẽ thật chi tiết, có bóng đổ/ánh sáng, màu **chiều dịu** (bản đầu bị chê "sáng quá").

**Why:** người dùng thấy độ chi tiết + ánh sáng của kênh tham khảo là điểm đẹp nhất; màu rực bị chê.
**How to apply:** cảnh mới dùng `scripts/hoathinh/sitcom_20s.py` + `ben_song.py` làm mẫu, preset `diu`. Khi người dùng nhờ vẽ chính nhân vật kênh khác → từ chối nhẹ, vẽ Văn – Võ theo cùng ngôn ngữ hình (người dùng đã đồng ý cách này). Người dùng muốn tham gia sản xuất: thích được xem ảnh khung/bảng so sánh trước khi dựng, và muốn góp ý thẳng lên video (xem [[trang-duyet-video]]).

## phong-cach-ve-sitcom-vn
_"Người dùng muốn nét vẽ giống sitcom hoạt hình VN (kiểu Thỏ Bảy Màu): màu phẳng, viền đều, nền là cảnh thật có viền – không gradient/blur/glow"_

Vẽ nhân vật + nền theo lối sitcom hoạt hình VN (người dùng lấy Thỏ Bảy Màu làm chuẩn, 18/11/2026): nét viền đều một độ dày, màu nâu-đen; màu phẳng hơi ngả (trời kem/vàng nhạt, xanh rêu nhạt); bóng = 1 mảng tối phẳng mép cứng; nền là một KHUNG CẢNH THẬT (bến sông, nhà, cây) cũng có viền và nhiều chi tiết nhỏ; xa thì nhạt màu/nhạt nét chứ không làm mờ.

**Why:** người dùng chê nền gradient + làm mờ + mặt trời phát sáng là "nhìn rất giả", và nói kiểu vẽ bị "khác khác" so với chuẩn.

**How to apply:** khi vẽ Gâu Nghệ hay cảnh hoạt hình, dùng `st['flat']=True` trong `scripts/hoathinh/gau_nghe_van.py` và cách vẽ nền ở `gau_nghe_avatar_tbm.py`. Chỉ học phong cách, không vẽ lại nhân vật kênh khác. Liên quan [[chuan-hoat-hinh-sitcom]], [[linh-vat-meo-nghe]].

Học thêm từ khung hình trên kênh tham khảo (18/11): nét viền đen đậm, đều; nhân vật nhỏ trong khung, nền chiếm phần lớn; mây bồng trắng một viền liền, đáy có bóng xanh nhạt; thành phố xa nhạt màu; bóng nhân vật là mảng xám mềm ở phía dưới; cảnh đêm phủ tông xanh. Mẫu đã làm: `scripts/hoathinh/gau_nghe_avatar_cafe.py` (Gâu Nghệ uống cà phê trên sân thượng).

Sổ tay đầy đủ (nét/màu/ánh sáng/bố cục/checklist): `docs/plan/hoc-phong-cach-sitcom-vn.md`; skill `hoat-hinh-2d` đã trỏ tới.

## gop-y-video-hoat-hinh
_"19/11/2026 góp ý video cầu lông #1 – nhịp chậm rõ, tình huống dài cụ thể, nhân vật người phải đẹp như Gâu, làm nhân vật → chuyển động → chấm từng bước"_

Người dùng xem video "Các kiểu người khi đi đánh cầu lông" (bản 69/100) và góp ý:
- **Nhịp quá "đùng đùng"**: mỗi tình huống phải dài hơn, rõ ràng, có diễn biến cụ thể (vd kiểu 1: đối thủ trả cầu ngon ăn → nhảy đập → đánh hụt → Gâu thất vọng). Hiệu ứng chậm lại, mượt hơn (nhiều khung trung gian, easing), không giật cục kiểu "tự nhiên ăn trái cầu".
- **Hình phải đọc được ngay**: đồ vật vẽ rõ chi tiết (đôi giày phải nhìn ra giày), cầu bay có quỹ đạo rõ, đủ khung.
- **Nhân vật người xấu, chỉ Gâu đẹp** → vẽ người kỹ ngang Gâu; tuyệt đối không mất tay/thiếu tay (Tùng bị "thiếu tay").
- Hài phải có logic: "trọng tài" phải thấy pha cầu rồi mới phán; "nghỉ giải lao" = vào 2 tiếng nghỉ 1t30, đánh 1 nghỉ 3; thêm kiểu "chuyên gia tám dóc"; selfie = rủ vào đánh → "chụp cái đã" → lâu không vào → đang quay TikTok → zoom điện thoại thấy story + caption.

- **19/11 (sau): CHUYỂN ĐỘNG là quan trọng nhất.** Nhân vật phải đi lại, đỡ cầu, đánh cầu, lướt điện thoại, uống nước… không đứng yên một chỗ rồi cắt cảnh. Nhiều nhân vật trong một khung, có tương tác với nhau (vd chụp hình CHUNG với bạn). Chỉ cần 1 video làm tốt 3 thứ: nhân vật (hình), chuyển động (linh hoạt, thật), kịch bản. Các động tác (đánh cầu, di chuyển) vẽ thành clip mẫu riêng → agent chấm → đạt mới ghép video. Đồ vật phải nhìn ra ngay (kính lúp từng bị nhìn thành vợt thiếu lưới). Bộ động tác: `scripts/hoathinh/dong_tac.py`.

**Why:** người dùng chấm theo cảm giác người xem: hiểu được, mượt, đẹp – không phải nhiều gag dồn dập.
**How to apply:** quy trình: (1) vẽ nhân vật → agent chấm (chi tiết, sắc nét, đậm nhạt, giải phẫu/tay) → đạt mới (2) làm chuyển động → chấm → (3) kịch bản chi tiết → (4) dựng + vòng chấm skill `danh-gia-video`. Liên quan [[phong-cach-ve-sitcom-vn]], [[chuan-hoat-hinh-sitcom]], [[linh-vat-meo-nghe]].
