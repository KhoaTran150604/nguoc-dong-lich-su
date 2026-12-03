# Bước 4 – Ghép giọng (ElevenLabs, mỗi câu một file, có audio tag)

## 4a. Danh sách thoại – `am-thanh/thoai-NN/thoai.md`
Một dòng một câu, đánh số theo thứ tự trong phim:
```
01 | ma    | [la lớn] Nguyễn Gia Thanh! Mày giấu cái gì đó?
02 | thanh | [ấp úng] Dạ… dạ đồ chơi…
03 | ut    | [thì thầm] Má ơi, anh Hai…
```
- **Audio tag** (ElevenLabs v3, viết trong ngoặc vuông, tiếng Anh ăn chắc hơn): `[laughs]`, `[whispers]`, `[shouting]`, `[sighs]`, `[crying]`, `[nervous]`, `[excited]`, `[sad]`. Mỗi câu tối đa 1–2 tag, đặt đầu câu hoặc ngay trước chỗ đổi cảm xúc. Không đọc được thành chữ.
- Từ tiếng Anh viết theo cách đọc Việt. Số viết bằng chữ ("hai chục ngàn").
- Người dùng đưa thoại cách nhau bằng `|` → mỗi đoạn là một câu; có tên vai thì dùng giọng vai đó, thiếu tên vai thì hỏi 1 lần.

## 4b. Tạo giọng
Giọng đã chốt (xem `thu-vien/kho-asset.md` mục 4): Thanh `CuHXftmpgrOVi0bH0sr3` · Má `BfchfKCM67ImGdaJ1smU` · dì Năm `EMReIZ5lTnliUU7kH10X` · Út `cn9QbYLDiF52pxTcyPCR`. Vai chưa có giọng (Ba, Ngoại…) → nghe thử 2–3 giọng miền Nam trong `creative_list_voices`, đưa người dùng chọn, chốt xong ghi vào kho.
1. `creative_create_flow` một lần cho cả tập → dùng chung `flow_id`.
2. Mỗi câu một lệnh `creative_generate_speech` (model v3 / `eleven_v4` có hỗ trợ tag, `generations_count` 1). **Không gọi lại để "thử lại"** (tốn credit gấp đôi).
3. Gói Free bị chặn khi tạo ~15 câu liền → nghỉ 1 phút rồi tạo tiếp.
4. Lấy link bằng `creative_get_generations`, curl về `am-thanh/elevenlabs/tapNN/NN_<vai>.mp3` (link hết hạn sau ~3 giờ, tải ngay).
5. ⚠️ Gói Free **không được dùng thương mại**. Kênh bật kiếm tiền → nhắc người dùng nâng Starter trước khi đăng.

## 4c. Xử lý & ghép
- Cắt lặng đầu/cuối + tăng tốc nhẹ (Má `atempo=1.12`, vai khác 1.08), chuẩn hoá từng câu `loudnorm=I=-16:TP=-2` → `am-thanh/thoai-NN/NN_<vai>.wav`.
- Kiểm tốc độ ~3 âm tiết/giây; câu sai chữ rõ ràng thì tạo lại **riêng câu đó**.
- Nhép miệng: `am-thanh/mo_mieng.py` (`tinh_mo`) → mỗi vai một dãy `mo`, ai không nói thì miệng đóng.
- Đổi đường dẫn thoại trong `video/<slug>.py` từ giọng tạm sang `thoai-NN/` → render lại. Thời gian cảnh tự khớp theo độ dài câu thật.
