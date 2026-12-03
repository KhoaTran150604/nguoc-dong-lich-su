# Tập 04 – "13 bậc thang" (giả bộ học) – Short 9:16, ~56s, hài – bản 4 (02/12/2026, chờ người dùng đọc)

> Người dùng chọn chủ đề "Giả bộ học" (02/12), dặn **kể theo phong cách khác** và **dùng lại phim trường cũ, diễn trong phòng Thanh**.
> Phong cách (Claude tự chấm, chọn điểm cao nhất – 41/50): **phim điệp viên đếm ngược** – tiếng dép Má lên từng bậc cầu thang, số bậc còn lại **13 → 0** hiện to trên màn hình, mỗi bậc Thanh xoá được một dấu vết. Hai phương án bị loại: Thanh nói với khán giả (37), Má biết hết từ đầu (36).
> Luật #29: một tình huống, một phòng, một lúc liền mạch, không nhảy giờ.
> Bản 4 = bản 3 (78 điểm) + sửa 4 góp ý vòng 3, **chưa chấm lại** (hết 3 vòng, điểm chững 74 → 77 → 78): Thanh nhét **máy còn sáng** xuống gối (không tắt màn) · đúng thứ tự Má hỏi → Thanh đáp → Má đặt dao → số 13 · 13 bậc nén còn ~21s, thêm pha ném trượt · vệt xanh to, mắt Má lướt sát qua nó.

**Mô-típ:** con chơi game, Má hỏi "học bài chưa?", con "dạ đang học" rồi cuống cuồng dọn hiện trường trước khi Má lên tới.
**Ý chính:** 8 giờ tối. Thanh nằm trên giường chơi game, **mở loa ngoài gọi** thằng Tí. Dưới nhà Má đang cắt xoài, hỏi vọng lên, rồi đặt dao bưng dĩa xoài lên lầu. Thanh biết cầu thang nhà mình **13 bậc** → mỗi tiếng dép "lạch bạch" là một bước dọn: **nhét luôn cái điện thoại đang sáng** xuống gối, quét vỏ bánh vô thùng rác (ném trượt, phải lượm lại), kéo mền phủ gối, trượt vào ghế, bật đèn, mở tập, cắn bút. Nhưng **ánh xanh vẫn lọt ra mép mền thành một vệt rõ** – khán giả thấy suốt, Thanh và Má không ai nhìn trúng. Số về **0**: Má đứng ở cửa, mắt quét lướt sát vệt xanh rồi dừng ở cái mền phẳng phiu, lườm nửa mi, rồi gật gù khen ngoan, đặt xoài lên bàn, quay ra. Thanh thở phào – thì từ dưới mền, giọng Tí oang oang qua loa ngoài "Thanh ơi vô lẹ! Tụi nó gánh hông nổi!". Má không la: rút điện thoại, bưng **luôn dĩa xoài** đi ra, "để Má vô gánh giùm". Tiếng dép đi xuống, số chạy ngược **0 → 13**.
**Điểm ăn tiền:**
1. Đếm ngược 13 → 0 + tiếng dép = đồng hồ hồi hộp ai cũng hiểu, tắt tiếng vẫn theo được (số to trên hình).
2. **Điểm mù (#31):** vệt xanh ở mép mền lộ suốt từ cảnh 4; mắt Má lướt sát qua nó mà dừng ở chỗ khác.
3. Má không la mà "phạt êm": tịch thu cả xoài lẫn điện thoại → cú lật nằm ở hành động.
4. Kết lặp nhịp đếm nhưng chạy ngược (13 bậc đi xuống) = callback đóng vòng.

**Phim trường:** **phòng Thanh trên lầu** (✅ `nen/phong_thanh.py`, tập 03) – **màu bình thường, đèn phòng sáng** (02/12 người dùng: không cần tắt đèn; giờ tối thể hiện bằng đồng hồ 8:00 + chữ). Phòng sáng nên "vệt xanh" đổi thành **góc điện thoại ló ra mép mền, màn còn sáng** – cùng vai trò điểm mù. Đèn bàn bật chỉ thêm mảng sáng vàng nhạt. Đồng hồ tường `dong_ho_gio=(8, 0)`. Giường (mùng vén `mung_ven`, gối `GOI_XY`) ở tường trái, bàn học + ghế nhựa xanh (quay lưng ra máy, sát bàn) + thùng rác ở tường sau, **cửa phòng (tường sau, bên phải) mở ra đầu cầu thang, lan can xanh**, cầu thang đi xuống phía phải (luật #9).
**Góc máy:** góc rộng thấy cả giường, bàn và cửa + **cận zoom 1,5× vào ô cửa** khi Má nhô lên (cửa ở z≈4 m) + cận điện thoại, mép mền, và **cận mặt Thanh trên nền phẳng một màu** (ngồi bàn thì Thanh quay lưng ra máy).
**Nhân vật:** Thanh (`bao`, áo cá lóc, short), Má (`ma`, đồ bộ hoa, kẹp càng cua, **dép kẹp**, bưng dĩa xoài). Thằng Tí **chỉ có giọng qua loa ngoài điện thoại** (gieo ở cảnh 1).
**Số liệu:** 8 giờ tối, giờ học bài của học sinh thị trấn. Xoài cát Hòa Lộc mùa cuối năm. Cầu thang nhà ống 13 bậc (~25 cm/bậc, lầu ~3,2 m) → Má cao ~1,55 m: **kẹp tóc ló lên khi còn 5 bậc, nửa mặt khi còn 3–2**. Số trên màn hình = **số bậc còn lại**: hiện 13 khi Má bắt đầu bước, mỗi tiếng dép trừ 1 (~1,6s/bậc), về 0 đúng lúc Má đứng ở cửa.

| # | Thời gian | Góc | Hình | Thoại / âm thanh |
|---|---|---|---|---|
| 1 | 0–1,2s | **Cận** mặt Thanh | **Hook:** Thanh ngồi xếp bằng trên giường, mặt xanh lè ánh điện thoại, bấm lia lịa, vỏ bánh snack rải quanh. Màn hình: game + biểu tượng **loa ngoài – đang gọi Tí** | Tiếng game "pằng pằng" · Tí (loa ngoài, rè): "Lẹ lên mậy!" · Thanh (**la lớn**): "**Chờ tao xíu!**" |
| 2 | 1,2–6s | Rộng | Lùi ra rộng: đồng hồ tường **8:00**, bàn học trống, **tập đóng**, đèn bàn tắt. Tiếng Má vọng lên **chồng lên tiếng game** (dưới nhà có tiếng dao "cộp cộp"). Thanh đứng hình, **gãi đầu**, la đáp. Dưới nhà: tiếng **đặt dao "cạch"** → **số 13 bật lên** + tiếng dép kẹp đầu → **12** | Má (vọng, ~1,2s): "**Thanh!** Má cắt xoài nè… **học bài chưa** con?" · Thanh (gãi đầu, la): "Dạ **đang học** nè Má!" · SFX dao "cạch" · Thanh (thì thầm, mắt trợn): "**Mười ba bậc**… kịp!" |
| 3 | 6–9s | Rộng → **cận điện thoại 1s** | **12 → 11:** mỗi tiếng dép số nảy, trống nhạc gõ theo. Thanh hoảng, **nhét luôn cái máy đang sáng** xuống gối – **cận 1s: màn game vẫn chạy, góc có biểu tượng loa ngoài – Tí** – Thanh không nhìn lại | Dép lạch bạch mỗi bậc |
| 4 | 9–16s | Rộng → **cận mép mền 1s** → rộng | **10 → 6:** Thanh vơ hết vỏ bánh, **ném về thùng rác – trượt ra ngoài** (💥 "BỘP", nhạc khựng ½ nhịp, Thanh nhăn mặt) → lao tới **lượm bỏ vô** (💥 "PHỤP"); chạy lại **kéo mền trải phủ lên gối**. **Cận 1s: ánh xanh lọt ra mép mền thành một vệt to, tương phản** – từ đây vệt xanh **đứng yên trong mọi góc rộng tới hết phim**; Thanh quay lưng với nó | SFX sột soạt, "bộp", "phụp", mền phạch · dép lạch bạch |
| 5 | 16–24s | Rộng → **cận cửa 1,5×** → rộng → **cận cửa 1,5×** | **5 → 2:** số 5: cận cửa – **kẹp càng cua của Má ló lên** sau lan can xanh. Thanh **trượt vào ghế từ phía hông trái**, **bật đèn bàn** (💥 "TÁCH", mảng sáng vàng phẳng), **mở tập** cái phạch, chộp bút. Số 3–2: cận cửa – **nửa mặt Má + dĩa xoài** nhô lên | SFX ghế két, "tách", "phạch" · dép nhanh dần |
| 6 | 24–27s | **Cận mặt Thanh (nền phẳng 1 màu)** | **1:** Thanh vuốt chỏm tóc (vẫn vểnh), **cắn bút, nhíu mày "suy nghĩ"**, 1 giọt mồ hôi | Nhạc ngưng · tiếng dép cuối |
| 7 | 27–37s | Rộng → **cận Má 0,5s** → rộng | **0:** Má đứng ở cửa, bưng dĩa xoài cát cắt miếng. Má **quét mắt** một vòng: **mắt (`nhin`) lướt ngang qua sát vệt xanh** rồi **dừng ở cái mền phẳng phiu lạ thường**, lườm nửa mi 0,5s; rồi gật gù, đi vô **đặt dĩa xoài lên bàn**, xoa đầu Thanh, quay ra cửa. Thanh **gãi đầu** cám ơn, thở phào | Má: "Ờ… học **dị** mới ngoan chớ." · Má: "**Xoài cát** nè, ăn rồi học tiếp nghen." · Thanh (gãi đầu): "Dạ, con **cám ơn** Má!" |
| 8 | 37–43s | Rộng → **cận mép mền** | Má vừa tới cửa thì từ dưới mền – **ngay chỗ vệt xanh** – giọng Tí oang oang qua loa ngoài. 💥 icon "!" trên đầu Thanh và Má | Tí (loa ngoài, rè): "**Thanh ơi vô lẹ!** Tụi nó gánh **hông nổi**!" · Thanh đứng hình |
| 9 | 43–52s | Rộng | Má khựng, quay lại **chầm chậm**, chống nạnh. Không la. Má đi tới, **lật mền, rút điện thoại**; quay qua bàn **bưng luôn dĩa xoài**; đi ra cửa. Thanh với tay theo dĩa xoài, miệng há hốc | Má (nhẹ nhàng): "**Má đẻ ra mày** mà…" · Má (cười mỉm): "Để **Má vô gánh giùm** cho." · Thanh: "**Thôi xong…**" |
| 10 | 52–56s | Rộng → end card | Thanh ngồi một mình dưới đèn bàn, tập mở. Tiếng dép **đi xuống**, số chạy ngược **0 → 13**. Ngoài cửa vọng lên tiếng game "pằng pằng" → end card | SFX dép xuống · tiếng game · Má (vọng): "Ủa… **bắn** cái nào dị?" |

## Gieo – gặt
| Thông tin | Gặt ở cảnh | Gieo ở cảnh | Gieo bằng gì |
|---|---|---|---|
| Thanh đang chơi game, không học | 2 (nói xạo "đang học") | 1, 2 | Cận mặt Thanh + tiếng game; góc rộng: bàn trống, tập đóng, đèn bàn tắt, đồng hồ 8:00 |
| Má lên lầu có lý do | 2 | 2 | Tiếng dao "cộp cộp" + "Má cắt xoài nè…" + đặt dao "cạch" → bước lên |
| Thanh nói xạo | 2, 7 | (persona) | Gãi đầu – tật cố định của Thanh |
| Cầu thang 13 bậc = thời gian còn lại | 3–7 | 2 | Thanh thì thầm "Mười ba bậc… kịp!" + số 13 hiện cùng tiếng dép đầu |
| Má đang lên tới đâu | 7 | 5 | Cận cửa: kẹp càng cua (số 5) → nửa mặt + dĩa xoài (số 3–2) |
| Tí nghe được qua loa ngoài | 8 | 1 | Tí nói "Lẹ lên mậy!" ra loa ngoài ngay giây đầu |
| Máy vẫn chạy, cuộc gọi chưa tắt | 8 | 3 | Cận: nhét máy đang sáng, màn game + biểu tượng loa ngoài – Tí |
| Điện thoại dưới gối, dưới mền | 8, 9 | 3, 4 | Nhét dưới gối (3), kéo mền phủ (4), **vệt xanh ở mép mền lộ suốt** (4–8) |
| Má nghi cái giường | 9 | 7 | Mắt Má lướt sát vệt xanh, dừng ở mền, lườm nửa mi 0,5s |
| Dĩa xoài là phần thưởng | 9 (lấy lại xoài) | 2, 5, 7 | "Má cắt xoài nè", dĩa xoài nhô lên, đặt lên bàn |
| Tí "gánh hông nổi" → Má "gánh giùm" | 9, 10 | 8 | Câu của Tí phát ra từ chỗ vệt xanh trên hình |

## Thoại (≈95 âm tiết, phần còn lại là nhạc + SFX đếm bậc)
```
01 | ti    | [la lớn] Lẹ lên mậy!
02 | thanh | [la lớn] Chờ tao xíu!
03 | ma    | [la lớn] Thanh! Má cắt xoài nè… học bài chưa con?
04 | thanh | [la lớn] Dạ đang học nè Má!
05 | thanh | [thì thầm] Mười ba bậc… kịp!
06 | ma    | Ờ… học dị mới ngoan chớ.
07 | ma    | Xoài cát nè, ăn rồi học tiếp nghen.
08 | thanh | Dạ, con cám ơn Má!
09 | ti    | [la lớn] Thanh ơi vô lẹ! Tụi nó gánh hông nổi!
10 | ma    | Má đẻ ra mày mà…
11 | ma    | [cười] Để Má vô gánh giùm cho.
12 | thanh | Thôi xong…
13 | ma    | Ủa… bắn cái nào dị?
```
> Giọng Tí: chưa có – chọn 1 giọng nam thiếu niên ElevenLabs, lọc "loa điện thoại" (band-pass 300–3400 Hz). Hoặc VieNeu 'Thanh' đổi cao độ.

## Asset
| Có sẵn | Phải làm mới |
|---|---|
| Phòng Thanh `nen/phong_thanh.py` (giường, `mung_ven`, gối `GOI_XY`, bàn học, ghế nhựa xanh, **đèn bàn**, thùng rác, cửa + lan can cầu thang, đồng hồ `dong_ho_gio=(8,0)`) | Mảng sáng đèn bàn bật/tắt (phẳng, cắt cạnh, không glow) · cờ **tập đóng/mở** cho `ban_hoc()` (hiện vẽ sẵn tập mở) |
| Thanh `bao` (áo cá lóc), Má `ma` (kẹp càng cua), đạo cụ `dien_thoai` (`ui/dien_thoai.py`) | Màn hình điện thoại: game + biểu tượng loa ngoài – Tí · **vệt sáng xanh mép mền** (mảng phẳng, to, tương phản, đứng yên) |
| Bộ hiệu ứng `ui/hieu_ung.py` (tượng thanh, mồ hôi, "!"), bong bóng thoại, `end_card` | **Số bậc còn lại 13 → 0** (chữ to góc màn hình, nảy mỗi bậc) |
| Giọng Thanh + Má ElevenLabs | **Mền trải phủ gối** (asset cũ chỉ có mền gấp cuối giường) · dĩa xoài cát · vỏ bánh snack (2–3 sprite) · Má nhô dần sau lan can (mặt nạ lan can che nửa dưới) |
| SFX dép kẹp, "tách", "phạch" (kho SFX) | SFX dao "cộp/cạch", "bộp" · tư thế Thanh: nằm ngửa cầm điện thoại, ném, lượm, trượt vào ghế, cắn bút (cận nền phẳng), với tay · giọng Tí |

## Chấm điểm (agent khác)
| Vòng | Điểm | Ghi chú |
|---|---|---|
| 1 | 74 (18/19/19/18) | Tắt tiếng mà Tí vẫn nghe → lỗ logic; hook chưa có sự cố ≤3s; số đếm lệch 1; mùng thả chưa có asset, cửa xa khó thấy Má; thiếu gãi đầu/lườm nửa mi, Má mang dép kẹp → bản 2 sửa hết. Không trùng chuyện đối thủ (gần nhất: "kẹp truyện tranh trong SGK" của Hẻm Chibi); tránh tiêu đề "giả bộ học bài" |
| 2 | 77 (20/19/20/18) | Máy tắt màn hình mà "sáng rực + rung" vô lý; dĩa xoài chưa có lý do; Má hỏi trễ hook; Má nhô lên quá sớm so với cầu thang; ghế quay lưng ra máy; "mậy" từ miệng Má hơi cộc → bản 3 sửa |
| 3 | 78 (19/19/21/19) | Tắt màn mà vẫn có vệt xanh; số 13 hiện trước khi Thanh đáp; 13 bậc kéo 28s chùng; vệt xanh phải to + mắt Má lướt sát qua → **bản 4 sửa cả 4, chưa chấm lại**. Hết 3 vòng, điểm chững 74→77→78 – chờ người dùng đọc. Tiêu đề tránh "giả bộ", "và cái kết"; gợi ý: *"8 giờ tối Má lên lầu, 13 bậc thang để phi tang cái điện thoại"* |
