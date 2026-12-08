# Tập 01 – Mò pass wifi ở đám giỗ (Short 9:16, ~60s)

**Bối cảnh:** đám giỗ ông cố ở nhà chú Sáu (tiệm "Sửa xe Sáu Nhỏ"). Nền: `nen/san-rap.png` (sân, rạp) + `nen/ban-tho.png` (nhà trong, bàn thờ, modem).
**Câu chốt:** pass wifi là tên ông cố → Bảo lần đầu biết tên ông cố.

| # | Thời gian | Khung | Hình | Thoại / chữ |
|---|---|---|---|---|
| 1 | 0–5s | Sân rạp, trung | Bảo bước vô rạp, dán mắt điện thoại, khựng lại. Chữ nổi: **4G ✗ · pin 12%** | Bảo (thì thầm): "Trời đất… mất sóng. Cứu con." |
| 2 | 5–10s | **Chèn màn hình** | Danh sách wifi, ngón cái nhấn **NHA CHU SAU** 🔒 | Bảo: "Nhà chú Sáu… có wifi nè!" |
| 3 | 10–17s | **Chèn màn hình** | Gõ 12345678 → *Sai*. Gõ 88888888 → *Sai* (khung đỏ rung). Gõ số điện thoại trên bảng hiệu → *Sai* | Bảo: "Một hai ba bốn… Tám tám tám… Số điện thoại tiệm… Thôi xong." |
| 4 | 17–22s | Nhà trong, bên tủ modem | Bảo rón rén lại modem, mắt láu cá, giơ tay lật tờ giấy dán | Bảo: "Pass hay dán ở cục này nè…" |
| 5 | 22–28s | Nhà trong | Má xuất hiện sau lưng, nắm cổ áo kéo lại | Má: "Mới tới chưa chào ai mà đi kiếm wifi hả mậy!" |
| 6 | 28–34s | Sân rạp | Montage khoanh tay chào: bác Hai, cô Ba… Bảo cười gượng | Bảo: "Dạ con chào bác Hai… dạ con chào cô Ba…" Bác Hai: "Thằng Bảo lớn quá trời!" |
| 7 | 34–41s | Sân rạp, góc bàn | Thằng Cu ghé tai, mặt láu cá | Cu: "Em biết pass. Một cái đùi gà." · Bảo: "…Chốt." · Cu: "Pass là tên ông cố, viết liền không dấu." |
| 8 | 41–47s | Nhà trong, trước bàn thờ | Bảo đứng hình. Má nghe được, chống nạnh | Bảo: "…Ông cố tên gì vậy má?" · Má: "Đám giỗ ông cố mà mày không biết ông cố tên gì hả?!" |
| 9 | 47–53s | **Chèn bài vị** (phóng to) | Bảo khoanh tay xá ba cái, mắt liếc lên bài vị: **NGUYỄN VĂN PHÁT** | Bảo: "Con xin phép ông cố…" |
| 10 | 53–60s | **Chèn màn hình** → kết | Gõ `nguyenvanphat` → **Đã kết nối ✓**. Chữ chốt | Chữ: "Lần đầu biết tên ông cố. Nhờ wifi." · CTA: "Pass wifi nhà bà con bạn là gì?" |

## Ghi chú dựng
- Cảnh chèn màn hình: nền cảnh phía sau tối đi (lớp phủ màu phẳng, không mờ), điện thoại to giữa khung, ngón cái nhấn đúng phím (`ui/dien_thoai.py`: `toa_do_phim`, `toa_do_wifi`).
- Nhịp chậm rõ: mỗi lần "Sai mật khẩu" giữ ~1s, rung ngang khung nhập.
- Giọng: chờ kết luận phiên âm thanh (`docs/am-thanh.md`) – giọng miền Nam theo vai.
