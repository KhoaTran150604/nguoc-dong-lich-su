# Tập 01 (bản 4) – Hội ăn lẹ (Short 9:16)

**Ý chính:** đám giỗ người lớn là *hội nhậu*, con nít là *hội ăn lẹ* – ăn cho xong rồi rủ nhau vô phòng leo rank. Không câu chốt: hết tình huống là xong.
**Hội ăn lẹ (5 đứa):** Bảo (trùm), thằng Cu, Tí, con Mai, thằng Tèo – 4 đứa em họ cần vẽ thêm Tí, Mai, Tèo (Cu đã có).
**Người lớn:** Ba + bác Hai (hội nhậu), Ngoại.

| # | Cảnh | Hình | Thoại / âm thanh |
|---|---|---|---|
| 0 | **Bước vô tiệc** | Lia ngang thấy nguyên đám giỗ (khách 3 bàn cụng ly, Wave + Air Blade đậu), 5 đứa đi tiền cảnh, Bảo chỉ bàn → cả đám phóng vô | Nhạc "Hãy vâng lời" |
| 1 | Sân rạp | Bàn nhậu (Ba, bác Hai nâng ly) và bàn con nít (5 đứa, đũa cầm sẵn). Bảo nháy mắt ra hiệu | Bàn nhậu: "Một hai ba, DÔ!" |
| 2 | Bàn con nít | Ăn lia lịa: Bảo gắp 3 đũa một giây, Cu cạp trọn cái đùi gà, Mai húp cạn chén canh. Chén sạch trơn | Ngoại: "Từ từ mấy đứa, mắc nghẹn bây giờ!" · Bảo (miệng đầy): "Dạ… con no rồi Ngoại!" |
| 3 | Sân rạp → nhà | 5 đứa bật dậy cùng lúc, ghế nhựa đổ lăn, chạy lia lịa | Bảo: "Vô phòng! Vô phòng!" · nhạc Dog Park |
| 3b | Cửa phòng | Xô cửa ùa vô | RẦM! |
| 4 | Phòng chú Sáu (nền mới) | 5 đứa leo lên giường, xoay ngang điện thoại | Bảo: "Vô vô! Leo rank Tinh Anh nghen, đi gank cho đàng hoàng!" |
| 5 | **Chèn màn hình: chọn tướng (rank Tinh Anh)** | Bố cục giống màn chọn tướng thật. 4 đứa khóa đàng hoàng: Cu **Raz**, Tí **Tulen**, Mai **Krixi**, Tèo **Omen** | Tiếng "tạch" khóa tướng ×4 |
| 6 | **Chèn màn hình** | Tới lượt Bảo → khóa **Elsu**, ảnh Elsu bung to giữa màn hình | …tạch |
| 7 | Phòng | 4 đứa quay qua nhìn Bảo, mặt giận – nhưng vẫn vô trận | Cả đám: "ELSU?!" |
| 8 | **Chèn: DEFEAT** (ván 1) | Màn DEFEAT | Tiếng "DEFEAT" thật |
| 9 | **Chèn: chọn tướng ván 2** | 4 đứa pick lại đàng hoàng, Bảo **lại khóa Elsu** | Cả đám thở dài |
| 10 | **Chèn: DEFEAT** (ván 2) | Màn DEFEAT lần 2 | Tiếng "DEFEAT" thật |
| 10b | Phòng | Bảo chữa thẹn, cả đám nhìn khinh | Bảo: "Lỗi kỹ thuật! Hai ván đó nháp thôi, tao chấp tụi bây cho vui á!" |
| 11 | **Chèn: chọn tướng ván 3** | Bảo khóa **Elsu lần 3** | Im 1 nhịp… |
| 12 | Phòng | Quăng máy, nhào vô **cục bụi quýnh** (mây bụi, tay chân, dép, sao), điện thoại bay | SFX bốp, chát, la oai oái → hết |

## Ghi chú
- Màn game (`ui/game.py`): bố cục giống màn chọn tướng thật; avatar 15 tướng tải từ trang chủ Liên Quân (`ui/anh/tuong/`), ảnh Elsu + DEFEAT do người dùng đưa (`ui/anh/`). Là hình bản quyền của Garena – người dùng đã biết rủi ro khi đăng video kiếm tiền.
- Cần làm: nền phòng ngủ chú Sáu, 3 nhân vật Tí + Mai + Tèo, module màn hình chọn tướng + thoát trận, hiệu ứng cục bụi quýnh, SFX đánh nhau (theo `docs/am-thanh.md`).
- Video thật: `video/hoi_an_le.py` (55s, 24fps) – nhạc đầu "Hãy vâng lời", đoạn sau Silent Partner – Dog Park, tiếng DEFEAT cắt từ clip TikTok người dùng đưa (`am-thanh/sfx/defeat.wav`).
