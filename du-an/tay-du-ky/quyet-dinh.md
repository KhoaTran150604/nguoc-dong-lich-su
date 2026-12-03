# Lịch sử quyết định – Tây Du Ký

> Chuyển nguyên văn từ bộ nhớ (memory) của Claude ngày 03/12/2026 để bộ nhớ chung gọn lại.
> KHÔNG cần đọc mỗi phiên — tra file này khi cần lý do/chi tiết một quyết định cũ. Luật đang áp dụng nằm ở CLAUDE.md / thư viện của dự án.
> `[[tên]]` = tên mục khác (trong file này hoặc file quyet-dinh.md của dự án khác).

## nhan-vat-chibi-tay-du
_19/11/2026 – phong cách nhân vật chibi theo ảnh mẫu người dùng (đầu tròn + thân bia mộ + bàn tay tròn); khung chung theo R; bắt đầu Ngộ Không_

Người dùng muốn phim có dàn nhân vật chibi 2D theo ẢNH MẪU họ gửi (19/11/2026): một dãy nhân vật minh hoạ 4 "hàm" đầu() · thân() · bàn tay() · khuôn mặt() (Ngộ Không + các nhà khoa học mặc vest, mỗi người cầm 1 đồ vật). Làm NHÂN VẬT trước, chuyển động sau; mục tiêu: người dùng nói tên là Claude tự vẽ được nhân vật mới cùng phong cách.

Phong cách đã đo từ mẫu (đơn vị R = bán kính đầu): đầu TRÒN tuyệt đối, lệch phải ~0.31R so với thân (mặt quay 3/4 sang phải), đáy đầu chạm thân; thân "bia mộ" cao ~2.45R, rộng ~1.5–1.65R, bo góc; KHÔNG cánh tay/chân – chỉ bàn tay tròn r≈0.26R cách thân ~0.35R, chỉ có khi cầm đồ, đồ vật vẽ đè lên tay; mặt đơn giản (mắt đen bầu dục, lông mày cung); viền đều ~0.075R. Người dùng muốn mắt thường (không đỏ), nét thân thiện.

Code: `scripts/hoathinh/chibi/khung.py` (dau/than/ban_tay/khuon_mat + lớp Khung, toạ độ H() theo đầu, B() theo thân) · `ve.py` (bút: viền cả nhóm rồi tô) · `bang.py` (ảnh bảng chỉ số) · mỗi nhân vật 1 file có bảng P + `chi_so()` (vd `ngo_khong.py`, kèm ảnh so với mẫu). Ghi chú: `docs/nhan-vat/<tên>-chi-so.md`.

**Why:** người dùng cùng chấm/chỉnh từng chỉ số theo mã rồi dùng khung chung cho nhân vật sau.

Tôn Ngộ Không đã CHỐT ở bản 9 (người dùng duyệt 20/11): ảnh `assets/nhan-vat/ngo-khong.png`, chỉ số `docs/nhan-vat/ngo-khong-chi-so.md`. Luật khung A giữ nguyên cho nhân vật sau.

Thông số GỐC tách ở `scripts/hoathinh/chibi/goc.py` (KIEU kiểu vẽ · TI_LE tỉ lệ khung thân/tay · MAT_GOC mặt nền · `tao_P()`); nhân vật mới = `tao_P(... phần riêng ...)`, GIỮ NGUYÊN TI_LE để cùng tỉ lệ. Ngộ Không đã refactor kế thừa goc.py (render y hệt bản 9).

**How to apply:** nhân vật mới = Khung với cùng K (tỉ lệ thân/tay) + đồ riêng; khi có ảnh mẫu thì đo tỉ lệ từ ảnh (phóng to + lưới) trước khi vẽ, xuất ảnh so sánh mẫu–bản vẽ. Luôn gửi ảnh bảng chỉ số [[chi-so-kem-anh]]. Liên quan [[phong-cach-ve-sitcom-vn]].

## pipeline-tao-nhan-vat
_"Quy trình 4 agent tạo nhân vật chibi + luật dáng người chuẩn hoá (dang='map')"_

Làm nhân vật chibi mới (Tây Du…) chạy pipeline 4 bước: **nghien-cuu-nhan-vat** (tra web + tải ẢNH mẫu → hồ sơ `docs/nhan-vat/<mã>-hoso.md`) → **tham-dinh-ho-so** (chấm hồ sơ) → **ve-va-cham-anh** (vẽ code `scripts/hoathinh/chibi/<mã>.py`) → **cham-nhan-vat** (chấm bản vẽ so hồ sơ + ảnh, **mốc 80**, lặp). Điều phối: skill **tao-nhan-vat**. Ảnh mẫu & bản chốt: `assets/nhan-vat/mau/<mã>/` và `assets/nhan-vat/<mã>.png`.

**Why:** người dùng muốn tự động hoá, không feedback tay từng lần; agent nghiên cứu ra "hồ sơ tạo hình" + ảnh minh họa làm bản chuẩn để agent chấm đo theo. Khi người dùng gửi ảnh mẫu cụ thể, lấy ảnh đó làm chuẩn chấm.

**How to apply:** MỌI nhân vật DÙNG CHUNG khung tỉ lệ gốc (chuẩn Ngộ Không, `scripts/hoathinh/chibi/goc.py` → `TI_LE`) — chỉ đổi màu/mặt/nón/trang phục/vật phẩm, **KHÔNG tự chế số khung riêng từng nhân vật**. Nhân vật MẬP (Bát Giới, Sa Tăng…) khai báo `dang='map'` khi gọi `tao_P` (bảng `DANG` trong goc.py: giữ nguyên `than_cao` → cùng chiều cao, chỉ rộng hơn + bo tròn hơn → vẫn khớp đỉnh đầu/vai/đáy thân). Bát Giới đã chốt 20/11/2026. [[nhan-vat-chibi-tay-du]] [[agent-ve-cham-anh]] [[chi-so-kem-anh]]

## tu-ve-khong-vector-hoa
_20/11/2026 – người dùng muốn Claude TỰ VẼ nhân vật bằng code (Bộ Bút) rồi đóng gói skill; KHÔNG vector hoá ảnh Gemini_

Nhân vật phải do Claude tự thiết kế và vẽ bằng code (bộ `scripts/hoathinh/but/`, skill `tu-ve-nhan-vat` / `but-ve` / `cham-but`). Người dùng vẫn đưa tên hoặc ảnh mẫu, nhưng ảnh chỉ để rút đặc trưng nhận diện, không trace/vector hoá/bám nét.

**Why:** phụ thuộc ảnh Gemini tạo ra thì khó kiểm soát chất lượng (mỗi lần ra khác nhau, không chỉnh được).

**How to apply:** khi người dùng hỏi "vẽ đẹp hơn" thì nâng Bộ Bút (luật vẽ, bộ phận) chứ không đề xuất API vẽ ảnh hay vector hoá. Chấm bằng subagent Claude, không cần Gemini. Liên quan [[vu-khi-thap-mot-tay]], [[flow-gemini-nhan-vat]] (flow cũ, không dùng cho nhân vật mới).

## nhan-vat-khong-co
_"21/11/2026 luật: nhân vật chibi (Bộ Bút) KHÔNG được có cổ – đầu đặt thẳng lên thân, không lấp khe cằm–vai"_

Nhân vật chibi Bộ Bút **không được có cổ** – người dùng gọi đây là "quy tắc". Đầu đặt thẳng lên mép trên thân. Khe nhỏ giữa cằm và vai trái là chủ ý của khung, giống Ngộ Không đã duyệt.

**Why:** 20–21/11/2026 mình đã thử hai cách và người dùng bác cả hai:
- Lấp khe cằm–vai bằng mảng da (`co_nguoi`): bị chê "dư ra".
- Thêm cổ thật + vai xuôi vào khung chung: bị bác thẳng, "nhân vật ko được có cổ đây là quy tắt".

**How to apply:**
- Khi muốn sửa chỗ đầu nối thân, chỉ được chỉnh những thứ nằm TRÊN thân hoặc đầu: cổ áo, khăn, râu, dải mũ. Không thêm khối cổ, không nâng/hạ thân để lộ cổ.
- Luật đã ghi trong `khung.py` và skill `but-ve` (luật 9b).

Liên quan: [[vu-khi-thap-mot-tay]], [[tu-ve-khong-vector-hoa]].

## vu-khi-thap-mot-tay
_"Nhân vật chibi – vũ khí cầm thấp theo chuẩn Ngộ Không, mỗi nhân vật chỉ MỘT bàn tay"_

Vũ khí/vật phẩm cầm THẤP, lấy Tôn Ngộ Không (`scripts/hoathinh/chibi/ngo_khong.py`) làm chuẩn: bàn tay ở vị trí `tay_x/tay_y` của khung gốc, vũ khí dựng đứng cạnh thân, đầu vũ khí không vượt cao quá đỉnh đầu nhiều như Đường Tăng/Sa Tăng bản cũ. Mỗi nhân vật chỉ có MỘT bàn tay (tay phải, tròn).

**Why:** người dùng dặn 20/11/2026 khi xem Sa Tăng (trượng giơ cao quá đầu, trông lệch khung).

**How to apply:** mọi nhân vật trong bộ vẽ mới (skill tự vẽ) và mọi bản sửa nhân vật cũ – khóa vị trí vũ khí trong khung chung, không để từng nhân vật tự đặt. Liên quan [[nhan-vat-chibi-tay-du]], [[pipeline-tao-nhan-vat]].

## chi-so-kem-anh
_Mỗi lần đưa thông số vẽ nhân vật LUÔN kèm ảnh bảng chỉ số (nhân vật + nhãn mã chỉ vào bộ phận + bảng giá trị)_

Khi đưa thông số/chỉ số vẽ (nhân vật, cảnh…) cho người dùng, lúc nào cũng phải xuất và gửi kèm ẢNH bảng chỉ số: hình nhân vật có nhãn mã (A1, B7, D4…) kéo đường chỉ vào đúng bộ phận + bảng giá trị bên cạnh. Dùng `scripts/hoathinh/chibi/bang.py` (`sheet()`), số lấy thẳng từ bảng `P` qua hàm `chi_so(P)` trong file nhân vật → ảnh `build/thu-hoathinh/nhan-vat/<tên>-bang.png`.

**Why:** người dùng nói (19/11/2026) "lúc nào cũng phải có ảnh kèm tham số để tôi với bạn cùng nhau chỉnh sửa" – nhìn hình + mã thì góp ý nhanh, không phải dò bảng chữ.

**How to apply:** mỗi nhân vật mới viết thêm `chi_so(P)`; sau mỗi lần sửa, render lại và gửi ảnh bảng (SendUserFile) chứ không chỉ liệt kê số bằng chữ. Liên quan [[nhan-vat-chibi-tay-du]].

## agent-ve-cham-anh
_"Người dùng gọi quy trình vẽ nhân vật bằng code + chấm điểm bằng subagent là \"agent vẽ và chấm ảnh\"; skill ve-va-cham-anh"_

Người dùng (19/11/2026) đặt tên cho quy trình vẽ nhân vật chibi bằng code rồi tự chấm điểm so với ảnh mẫu và sửa đến khi đạt là **"agent vẽ và chấm ảnh"**, muốn dùng lại về sau.

**How to apply:** khi người dùng nói "agent vẽ và chấm ảnh" (hoặc vẽ/sửa/chấm nhân vật), dùng skill `ve-va-cham-anh` (.claude/skills/ve-va-cham-anh/SKILL.md) – gồm bộ vẽ `scripts/hoathinh/chibi/` + chấm bằng subagent độc lập (skill `cham-nhan-vat`), lặp tới khi đạt ≥85. Luôn gửi kèm ảnh bảng chỉ số [[chi-so-kem-anh]]. Liên quan [[nhan-vat-chibi-tay-du]].

## diem-chung-thi-doi-cong-cu
_"Khi điểm chấm chững lại qua nhiều vòng sửa số, xem lại CÔNG CỤ/CÁCH LÀM thay vì tiếp tục chỉnh thông số"_

Bát Giới chững 73–76 suốt 13 vòng chỉnh bảng P trên bộ vẽ Pillow cũ. Đổi sang Bộ Bút (skia, nét 3 cấp, khối cộng/trừ, thiết kế theo phiếu nhận diện, giám khảo subagent) thì Sa Tăng lên 82 sau 4 vòng. Người dùng hỏi (20/11/2026) "sao từ đầu không làm vậy".

**Why:** các phiên trước cứ xây tiếp trên công cụ có sẵn và mục tiêu "giống ảnh mẫu", không ai đặt lại câu hỏi công cụ có phải nút thắt không.

**How to apply:** sau 3–4 vòng sửa mà điểm không tăng rõ thì dừng chỉnh số, chủ động đề xuất người dùng đổi công cụ/cách tiếp cận (kèm demo nhỏ). Liên quan [[tu-ve-khong-vector-hoa]].

## flow-gemini-nhan-vat
_Flow làm nhân vật chibi bằng Gemini (skill nhan-vat-gemini) + giới hạn quota free tier_

20/11/2026 người dùng chốt FLOW GEMINI làm nhân vật, đóng thành skill `nhan-vat-gemini`:
prompt tạo hình (khung giống `docs/nhan-vat/prompt/bat-gioi.txt`) → Gemini vẽ ảnh mẫu, **Copy lưu về** `assets/nhan-vat/gemini/<mã>/mau.png` → `scripts/hoathinh/gemini_nv.py mota` (spec) → vẽ lại bằng code `scripts/hoathinh/chibi/<mã>.py` (giữ khung gốc `goc.py`) → `gemini_nv.py cham` chấm /100.

**Mốc đạt = 75–80** (không bắt buộc 80; Bát Giới chốt ở 73, người dùng duyệt bằng mắt).

**CHẤM ĐIỂM bằng Gemini web qua Claude in Chrome (người dùng chốt 20/11/2026) — KHÔNG dùng API:**
- Mở gemini.google.com/app, tạo 1 chat "chấm điểm". Lần đầu tải 2 ảnh (mau.png + bản code) + prompt chấm. **Những lần sau chấm TRONG CÙNG CHAT**: chỉ tải bản code mới + "chấm lại so với ảnh mẫu đầu chat" (Gemini nhớ mẫu + điểm trước).
- Tải ảnh: bấm "+" (Upload & tools) → `find` ô `type="file"` → `file_upload` đường dẫn tuyệt đối (KHÔNG click "Upload files" vì mở hộp thoại OS). Đọc kết quả bằng `get_page_text`.
- Đường Tăng đi 3 vòng: **67→73→82** (≥75 là đạt).

**Giới hạn quota Gemini free tier (API):**
- Vẽ ảnh qua API = **limit 0** → tạo ảnh mẫu trên Gemini web.
- Text (mota + cham) qua API = **~20 lượt/ngày** → nên chấm qua web thay vì API.
- Key có billing thì đặt `GEMINI_API_KEY` (biến môi trường / `.env` gốc).

Liên quan: [[gemini-mau-va-cham]], [[pipeline-tao-nhan-vat]], [[nhan-vat-chibi-tay-du]].

**Why:** tránh lãng phí lượt gọi và khỏi thử gen ảnh qua API (luôn fail).
**How to apply:** khi làm nhân vật mới, đi theo skill `nhan-vat-gemini`; nếu `cham` báo 429 thì đợi reset hoặc dùng key billing, đừng gọi lặp.

## gemini-mau-va-cham
_"20/11/2026 quy trình nhân vật bằng Gemini – ảnh mẫu lấy qua Gemini web (Chrome, nút Copy), chấm bằng API; tỉ lệ luôn theo khung Ngộ Không"_

Quy trình người dùng chốt 20/11/2026: Gemini vẽ ẢNH MẪU → lấy mô tả chi tiết (vũ khí, màu HEX, trang phục, mũ/tóc) → Claude vẽ bằng code → Gemini chấm, ≥80 là đạt.

- Key API: file `G:\My Drive\env\api_key.txt` (script tự đọc). Gói MIỄN PHÍ: model vẽ ảnh bị chặn (quota 0) → ảnh mẫu lấy qua **Gemini web** bằng Claude in Chrome, chat "Image Nhân Vật" (gemini.google.com/app/88e2f8d4a033cb2e). Lấy ảnh bằng nút **Copy** trên ảnh rồi đọc clipboard bằng PowerShell (nút Download mở hộp Save As của Windows, Claude không bấm được). Chữ/chấm dùng `gemini-3.5-flash` (3.1-pro cũng bị 429).
- **Tỉ lệ LUÔN theo khung gốc Ngộ Không (`goc.py`)**, mẫu Gemini chỉ để lấy màu + chi tiết (người dùng nhấn mạnh).
- Code: `scripts/hoathinh/gemini_nv.py` (mau/mota/cham, chấm -n 3 lấy trung bình), mẫu ở `assets/nhan-vat/gemini/<nv>/`.
- Bài học: điểm Gemini dao động ±4 giữa các lần và góp ý hay ngược nhau; Bát Giới kẹt 73–76 sau 13 vòng – nên chấm trung bình nhiều lần và dừng hỏi người dùng khi chững lại.
- Bát Giới: người dùng CHỐT v14 (20/11) bằng mắt dù Gemini chỉ cho 73–76 → khi chững lại, đưa ảnh cho người dùng duyệt; họ góp ý chi tiết nhỏ (vd miệng chạm mõm) chính xác hơn giám khảo AI.

Liên quan: [[pipeline-tao-nhan-vat]], [[nhan-vat-chibi-tay-du]]

## gemini-gop-nhieu-nhan-vat
_20/11/2026 – làm nhiều nhân vật thì nhờ Gemini vẽ chung 1 ảnh rồi vẽ + chấm song song; Gemini web có giới hạn lượt theo giờ_

Khi làm nhiều nhân vật cùng lúc, người dùng muốn **một prompt Gemini vẽ nhiều nhân vật trong một ảnh**, copy về một lần. Sau đó vẽ và chấm các nhân vật song song cho nhanh.

**Why:** người dùng tự đề xuất ngày 20/11/2026, khi làm Bạch Cốt Tinh + Nữ Vương. Lấy ảnh từng nhân vật một thì chậm.

**How to apply:**
- Prompt gộp: đính kèm ảnh `thay-tro.png` để Gemini bắt cùng nét; nêu rõ vị trí trái/phải của từng nhân vật.
- Vẽ: tự làm tuần tự, vì các nhân vật dùng chung `bo_phan.py` và chia cho nhiều agent sẽ đè file.
- Chấm: gọi các giám khảo `cham-but` song song.
- Gemini web có thể báo "Limit reached" và cho biết giờ reset. Khi đó báo người dùng và đề xuất tự vẽ không cần ảnh mẫu (Bạch Cốt Tinh 83, Nữ Vương 81 đều đạt dù không có ảnh).
- Claude in Chrome có thể rớt kết nối. Trình duyệt trong app vẫn dùng được nhưng không tải file lên được.

Liên quan: [[tu-ve-khong-vector-hoa]], [[flow-gemini-nhan-vat]].

## nen-theo-phong-cach-minh
_"21/11/2026 - nền (background) vẽ theo phong cách flat cel-shaded của mình, ảnh Gemini chỉ tham khảo bố cục"_

Khi làm NỀN (background) cho Short: vẽ theo **phong cách flat cel-shaded của mình** (khối phẳng, viền đậm, vẽ bằng code PIL), để **khớp chất với nhân vật chibi flat**. Ảnh Gemini chỉ dùng **tham khảo bố cục**, KHÔNG bám chất painterly (gradient/texture tả thực) của Gemini.

**Why:** ghép nhân vật flat lên nền painterly bị lệch chất; giữ cùng một style cho cả nền + nhân vật thì cảnh đồng bộ. Giống luật [[tu-ve-khong-vector-hoa]] nhưng áp cho nền.

**How to apply:** người dùng đưa ảnh Gemini → vẽ lại bố cục đó bằng code flat, không copy texture. Nền để ở `du-an/tay-du-ky/background/`, bản chốt copy vào `background/chot/`.

Short 01 (21/11/2026): đã chốt 2 nền `01-hang-yeu` + `03-cung-nu-nhi-quoc` (bản code flat). Còn 4 nền (thẻ chữ tối, khói lửa, đường thiên lý, CTA 2 phe) chờ duyệt/chỉnh.

## flow-nen-tay-du
_"28/11/2026 – cách làm nền Tây Du bằng Google Flow Agent (Short 03): ref dán, copy về, thư viện background/chot, xoá logo Gemini; bài học token"_

Short 03 (Ngộ Không) lần đầu làm NỀN bằng Google Flow thay vì vẽ code, người dùng duyệt cách này.

- Thư viện nền chung: `du-an/tay-du-ky/background/chot/` (01→09, `06-ngu-hanh-son.png` từ Flow; `_ref/_ref-phong-cach-916.png` = ảnh mẫu phong cách). KHÔNG tạo thư mục nền khác.
- Quy trình: ảnh mẫu (nền code có sẵn, tỉ lệ 9:16) → prompt gộp luật phong cách + mô tả cảnh → bật **Flow Agent** (nút "Flow Agent", bấm "Start generation") → tỉ lệ 9:16.
- Khung trình duyệt app: Claude **không** dán/copy clipboard được (Ctrl+V và nút ⋮→Copy đều bị chặn). Người dùng tự Ctrl+V ảnh mẫu; lấy ảnh về: người dùng tải 2K bỏ vào `background/chot`. Ảnh mẫu đã nằm trong project Flow → lần sau Claude tự gắn qua (+).
- Cookie khung trình duyệt đã đặt **Shared** (28/11) → không phải đăng nhập lại.
- Luôn **xoá logo ✦ Gemini** góc dưới phải ảnh Flow trước khi dùng.
- Token: subagent tốn ~80k phí khởi động mỗi lần → gộp tiêu chí chấm vào 1 agent, việc nhỏ tự làm. Bảng chi tiết: `du-an/tay-du-ky/output/short03-token.md`.

**Why:** người dùng muốn nhanh hơn vẽ nền tay và theo dõi token từng bước.
**How to apply:** short sau làm nền theo flow này; nhân vật vẫn vẽ code (Bộ Bút). Liên quan [[flow-agent-tao-anh]], [[nen-theo-phong-cach-minh]].

## Âm thanh (28/11, Short 03)
- Người dùng thấy **whoosh "xịt khói"** và **clash (tiếng xì nhiễu)** chói tai → bỏ, không dùng tiếng nhiễu trắng.
- Nhạc nền chốt: bản **F "Tây Hành 3 – tằng"** tự tổng hợp (`scripts/hoathinh/but/nhac_tay_du.py ban_f`): phong cách mở đầu Tây Du 1986 (âm vút, chiêng, trống dồn, bass chạy, lead đánh "tằng" dứt khoát) nhưng giai điệu tự viết. KHÔNG remix/chép nốt nhạc phim 1986 (bản quyền Hứa Kính Thanh).

## dong-tac-nhay-duyet
_"20/11/2026 người dùng duyệt động tác \"nhảy nhún\" của Ngộ Không (di_chuyen.py); muốn thêm động tác đi lướt có chân"_

20/11/2026: Thử chuyển động nhân vật Tây Du bằng cách hoạt hoạ sprite Bộ Bút trong PIL.

- **Động tác NHẢY NHÚN (duyệt ✅)**: Ngộ Không trượt ngang + nhún 2 bước, bóng co khi bay, ép–giãn người. Code `scripts/hoathinh/but/di_chuyen.py`, khung ở `build/thu-hoathinh/but-dichuyen/`. Bàn soát khung HTML (artifact) có tua từng khung + ghi chú.
- **Động tác ĐI LƯỚT (duyệt ✅)**: người dùng chốt **KHÔNG thêm chân** — "dùng nhân vật mẫu lướt trên đất là được". Cảm giác tiến tới tạo bằng **CẢ KHUNG CẢNH TRÔI** (parallax: tre/đồi xa cuộn nhanh, cỏ/đá gần chậm hơn), nhân vật mẫu bám đất, nhún + đung đưa rất nhẹ. Code `scripts/hoathinh/but/luot_toi.py`, khung `build/thu-hoathinh/but-luot/`. ⛔ Đã thử thêm chân → người dùng từ chối, bỏ.

**LUẬT chuyển động nhân vật (chốt 20/11)**: hoạt hoạ bằng cách TRÔI SPRITE + nền cuộn, **KHÔNG thêm bộ phận (chân…) vào nhân vật mẫu**. Nhân vật chibi không chân thì giữ nguyên, chuyển động = trượt/nhún/nền parallax.

**4 động tác nền ĐÃ DUYỆT (20/11, commit)** — tất cả ở `scripts/hoathinh/but/`:
1. Nhảy nhún — `di_chuyen.py`
2. Đi lướt (nền cuộn parallax) — `luot_toi.py`
3. Chạy (ngả người ~12° + vệt tốc độ; ghim ĐÁY = mép áo rộng nhất để thân chạm đất, KHÔNG ghim theo đuôi gậy) — `chay_toi.py`
4. Đứng–thở–nói–biểu cảm (render lại mặt: miệng mim/o/noi/cuoi_mo + biểu cảm hien/ngac/vui; nhịp thở phình nhẹ) — `dung_tho_noi.py`
**Bộ tối thiểu làm 1 tập hội thoại = 4 động tác**: đứng-thở, nói (khẩu hình), biểu cảm, đi. Nên có thêm: chạy, nhảy, quay/nhìn, cử chỉ tay. Bàn soát khung (artifact) gom các clip để duyệt + comment từng khung.

**PIPELINE GHÉP CẢNH + ÂM THANH (20/11, commit)** — `scripts/hoathinh/but/`:
- `canh_thu.py`: nối nhiều động tác thành cảnh liên tục (render(ma, talk_keys) — talk_keys là chuỗi miệng theo khung). SEG tính theo giây × FPS.
- `tieng_canh.py`: tổng hợp 100% bằng code theo ĐÚNG mốc khung (nhạc ngũ cung, tiếng chân, bịch, blip, boing, chuông) rồi mux ffmpeg.
- `canh_giong.py`: GIỌNG THẬT + LIP-SYNC — ZeroTTS (`giahuy`/`tiendat`, đã cài sẵn, không cần cài gì) tạo giọng → biên độ RMS mỗi khung → suy ĐỘ HÁ MIỆNG (mim/o/noi/cuoi_mo) → render lại mặt khớp giọng → trộn giọng + tiếng động. Tham số `--fps`, `--voice`, câu thoại ở biến `LINE`.
**LUẬT: âm thanh làm NGAY trong pipeline (cùng một timeline với hình), chỉ mux ở khâu cuối — KHÔNG làm tiếng rời.**
**CHUẨN FPS = 24 (chốt 20/11)**: mượt đủ, nhẹ hơn 30. fps là tham số, đổi lúc nào cũng được, thời lượng/tốc độ giữ nguyên. 12fps bị giật.

**Cách làm chốt được:** render 1 sprite nhân vật trong suốt (nen=None) rồi hoạt hoạ bằng PIL (ép/giãn, nghiêng, ghép chân, cuộn nền) — nhanh, giữ đúng nhân vật đã chốt, không cần sửa engine skia. Xem [[chi-so-kem-anh]] [[nhan-vat-chibi-tay-du]].

**Bàn soát khung** = artifact HTML tự dựng: tua khung, Claude chấm sẵn vài khung, người dùng ghi chú/Comment lên khung để cùng sửa. Có thể nâng lên loại artifact "Motion" (scrub + comment khoảnh khắc + xuất MP4) sau.

## short01-chinh-sua
_"Short 01 Tây Du Ký — các chốt chỉnh sửa khi dựng video (bỏ phụ đề đen, cảnh 7 đi bộ không nhảy, storyboard trước khi làm video)"_

Short 01 "Đường Tăng: lãnh đạo hay gánh nặng?" — người dùng duyệt từng cảnh (21/11/2026):

- **Video KHÔNG để thanh phụ đề màu đen phía dưới** — bỏ hẳn. Lời dẫn chỉ cần trong storyboard để hiểu, lúc làm video thì khỏi.
- **Cảnh 7 (đường xa): dùng động tác ĐI BỘ (bước chân), KHÔNG dùng nhảy/nhún.** `walk_tf` trong `scripts/hoathinh/but/short01.py` đã đổi sang bước đi (thân gần như không nảy, có waddle nhẹ). Nền cuộn trái→phải OK.
- **ĐỘI HÌNH đoàn (cảnh đường xa + cảnh chốt), trái→phải:** **Sa Tăng · ngựa (Bạch Long Mã) · Đường Tăng (giữa) · Bát Giới · Ngộ Không (dẫn, đầu bên phải).** Đổi `team` trong `short01.py` (shot `duongxa`) và `sc_chot` trong `storyboard01.py`.
- **Storyboard trọn 90s = 17 cảnh (~1:32)**, thêm cảnh Sa Tăng (cảnh 14) phản lại Bát Giới để rõ ý "mất sư phụ → tan đàn". Render bằng `scripts/hoathinh/but/storyboard01.py --web <thư mục>`.
- **Cảnh 2:** khoe 3 học trò oai phong, KHÔNG để đánh nhau, bỏ âm thanh loảng xoảng loạn.
- **Cảnh 6:** để hình yêu tinh (Bạch Cốt Tinh) bị đánh trúng rồi NGÃ XUỐNG, không ghép hàng thầy trò.
- **Chữ trên nền sáng (đường xa) phải màu KEM SÁNG** trên khung tối, không dùng nâu đậm (bị chìm).

**Quy trình chốt:** trước khi làm video phải dựng **storyboard** (mỗi cảnh 1 hình, có lời dẫn dưới hình) cho người dùng duyệt trọn mạch 90s, rồi mới render video.

**ĐÃ CHỐT TẬP 1 (21/11/2026)** — video full ~84s, 17 cảnh (`short01-full.mp4`). Thumbnail **DỌC 9:16** (vì là Short): nhân vật chia đôi 2 phe + dấu "?" + chữ viền dày + keyword (`thumb_short01.py`). Banner đoàn 16:9 (`banner_doan.py`). Giọng ZeroTTS: dẫn=giahuy, Đường Tăng=tiendat, Bát Giới=quangminh, Sa Tăng=huuduc. **Tập 1 là STANDARD** — chi tiết + cải tiến tập 2 ở `du-an/tay-du-ky/kich-ban/_CHUAN-tap-1-va-note-tap-2.md`.

**Why:** người dùng muốn duyệt bố cục + mạch kể trước khi tốn công render.
**How to apply:** sửa [[chi-so-kem-anh]]; dùng cache giọng ở `build/thu-hoathinh/short01/voices.npz` để render lại nhanh.

## thumbnail-moi-nhan-vat-khac-nhau
_"Mỗi nhân vật/tập Short Tây Du phải có kiểu thumbnail riêng, không lặp khuôn"_

21/11/2026: Mỗi nhân vật (mỗi tập Short Tây Du) phải có **kiểu thumbnail KHÁC NHAU**, không dùng lại khuôn "chia đôi mặt BẤT TÀI/CHỈ HUY + dấu ?" như Short 01 Đường Tăng.

**Why:** Nhân vật nào cũng chung một khuôn thumbnail thì nhìn chán, mất nhận diện riêng từng tập — bị coi là "spam".

**How to apply:** Khi làm thumbnail tập mới, thiết kế concept riêng hợp đặc trưng nhân vật đó (vd Bát Giới khai thác tương phản Thiên Bồng Nguyên Soái ↔ kẻ ham ăn, nhưng bố cục/ý tưởng mới, không copy layout tập 1). Liên quan [[short01-chinh-sua]].

## video-dai-phapbao
_"21/11/2026 - luật dựng video DÀI \"Top 15 Pháp Bảo\" Tây Du; fade/nhịp/chấm cụm 5p"_

Video dài 01 "Đại chiến pháp bảo — Top 15 Tây Du" (16:9, 1920×1080, 24fps, ~15p+). Kịch bản v2 đã đạt 91/100 (`du-an/tay-du-ky/kich-ban/phap-bao-tay-du-v2.md`). Pipeline: `scripts/hoathinh/but/video_phapbao.py` (tái dùng `short01.py` + `storyboard_phapbao.py`: 15 item card ở `phap_bao.py`, 6 nền, demo_* hiệu ứng từng món).

Luật người dùng chốt 21/11/2026:
1. **CHỈ fade khi ĐỔI khung hình/cảnh.** Cùng một cảnh (nhiều câu trong 1 món) thì KHÔNG fade — để khung chạy liên tiếp, chỉ cho nhân vật **nhịp nhẹ (thở/nhún)**. Lỗi cũ: `frame()` fade-to-black đầu+cuối MỖI câu → chớp đen liên tục (đã sửa: dissolve giữa cảnh, idle bob mọi nhân vật).
2. **Nhân vật quan trọng vẽ CHI TIẾT** bằng Bộ Bút trong folder nhân vật (vd Ngưu Ma Vương, Độc Giác Tỷ, Hồng Hài Nhi…), không để silhouette. Bổ sung **info: gặp ở ải/kiếp nạn nào, boss/yêu quái đó ra sao**. Video dài hơn cũng OK.
3. **Dựng + chấm theo CỤM 5 PHÚT:** render 5p → subagent chấm 5 tiêu chí (chuyển cảnh · âm thanh · phông chữ · item có đè nhau không · hiệu ứng), **≥85 mới làm cụm tiếp**, tới khi xong cả video. Chia: cụm1 hook→⑤ tịnh bình; cụm2 ⑥→⑪; cụm3 ⑫→kết.

Xem [[nhan-vat-khong-co]] [[vu-khi-thap-mot-tay]] [[nen-theo-phong-cach-minh]] cho luật vẽ.
