# Thư viện động tác – máy dựng (`may-dung/`)

Động tác **viết 1 lần, mọi nhân vật dùng** (máy lấy số đo từng người). Kịch bản máy chỉ **gọi tên**, không viết code chuyển động riêng cho từng tập.
Code: `may-dung/dong_tac.py` (`THU_VIEN`). Trang duyệt: `python may-dung/dung.py --duyet` / `--duyet2`.

## ✅ Đã chốt (06/12/2026)
| Động tác | Lệnh kịch bản máy | Ghi chú |
|---|---|---|
| Đứng thở | (tự có) | thở, chớp mắt, đầu đung đưa – luôn bật |
| Đi | `di <ghe.trai \| x,z>` | đi ngang → tự xoay ¾; chân trụ không trượt, tay vung ngược chân |
| Lên / xuống ghế | `len <ghe>` · `xuong <trai\|phai>` | phải `di ghe.trai` tới sát trước |
| Đặt đồ | `dat <vat> <mat>` | tự chọn chỗ đặt máy còn thấy; báo "với không tới" |
| Ngồi / đứng dậy | `ngoi <ghe>` · `day <trai\|phai>` | giữ tư thế ngồi tới khi `day` |
| Chỉ tay | `chi <ten \| x,y>` | chỉ vào người: máy tự tìm mặt người đó |
| Chống nạnh | `chong_nanh` | giữ tư thế tới động tác sau |
| Giật mình | `giat` | tự đổi mặt ngạc nhiên + vạch giật mình |

Nhịp: `+0.2` = sau động tác trước **của chính người đó**; `ma+0.1` = đợi **Má** xong. **Mỗi lúc một người diễn** (máy báo ⚠️ nếu trùng).

## Lệnh dựng cả tập (06/12/2026 – mẫu: `may-dung/kich-ban/tap06-canh-D.txt`)
`khung` · `may` · `cat` (cắt góc máy) · `rung` · `chu` (tượng thanh) · `dem` (số đếm) · `sfx` · `nhac` (tự né thoại) · `thoai` + `<ten> noi <mã câu> "<chữ>"` (bong bóng + giọng + nhép miệng) · `<ten> icon`.
Tự có: tiếng dép theo bước, "cạch" khi đặt đồ, "pop" icon, "boing" giật mình. Cú pháp đầy đủ: đầu file `may-dung/dung.py`.
Chưa có (làm khi tập 07 cần): giọt dột, tivi nhiễu, chuyển chiều→tối, nhép miệng khi đang đi ¾, phim trường ngoài phòng khách tầng trệt.

## Hình xoay ¾ đã có (dùng cho `di` ngang)
Thanh (`bao`), Má (`ma`). Nhân vật khác lần đầu đi ngang → làm hình ¾ trong `may-dung/xoay.py` + soi trước.

## 🟡 Cần thêm (ghi khi làm storyboard tập mới – VIẾT + DUYỆT TRƯỚC KHI DỰNG)
| Tập | Động tác | Mô tả (đầu – giữa – cuối) | Ai dùng | Trạng thái |
|---|---|---|---|---|
| – | – | – | – | – |
