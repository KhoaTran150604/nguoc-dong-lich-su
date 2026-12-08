---
name: research-doi-thu
description: Research kênh đối thủ YouTube của series Short "Gia đình miền Tây" (hiện tại Hẻm Chibi @hemchibi) – lấy metadata bằng yt-dlp, gom content thành nhóm chủ đề, keyword, thumbnail, cách dựng; ghi vào thu-vien/doi-thu/ và đề xuất bài học vào thu-vien/bai-hoc.md. Dùng khi bắt đầu tập mới, khi người dùng nói "research đối thủ", "coi Hẻm Chibi có gì mới", hoặc đưa một kênh đối thủ mới.
---

# Research đối thủ – Gia đình miền Tây

Mục tiêu: biết đối thủ **đã làm chuyện gì** (để mình tránh làm lại), **cái gì đang thắng** (để học cách đóng gói), và biến mỗi phát hiện thành **đề xuất cụ thể** cho video đang làm.

Thư mục gốc dự án: `du-an/gia-dinh-mien-tay/`. Mọi đường dẫn dưới đây tính từ đó.

## Đối thủ đang theo dõi
| Kênh | File | Ghi chú |
|---|---|---|
| Hẻm Chibi `@hemchibi` | `thu-vien/doi-thu/hem-chibi.md` | đối thủ chính |
| Ứng viên | `thu-vien/doi-thu/ung-vien-<handle>.md` | **chờ người dùng duyệt**, chưa tính là đối thủ |

Kênh mới chỉ thêm khi **người dùng đưa** hoặc **duyệt** một ứng viên. Duyệt rồi thì đổi tên file bỏ tiền tố `ung-vien-` và thêm dòng vào bảng này.

## Khi nào chạy, chạy tới đâu
- **Đầu mỗi tập (nhanh, ~10 lệnh):** chỉ lấy Short mới kể từ ngày cập nhật cuối trong file đối thủ → xếp vào nhóm chủ đề → cập nhật view top. Đủ để biết "có chuyện mới nào mình phải tránh".
- **Kỹ (khi người dùng yêu cầu, hoặc file đối thủ cũ hơn 7 ngày):** làm đủ 4 mục ở dưới, xem storyboard ≥5 Short.
- Đừng sa đà: nguồn nào lỗi thì ghi "chưa lấy được" rồi đi tiếp.

## Cách lấy dữ liệu (chỉ metadata, KHÔNG tải video)
```bash
yt-dlp --flat-playlist -J "https://www.youtube.com/@hemchibi/shorts" > shorts.json     # danh sách Short
yt-dlp --skip-download -J --extractor-args "youtube:lang=vi" "https://www.youtube.com/shorts/<id>" > <id>.json   # view, like, ngày, mô tả, tags
yt-dlp --skip-download --write-comments --extractor-args "youtube:comment_sort=top;max_comments=60" -o "%(id)s" "<url>"  # bình luận top
```
- **Thumbnail / cover:** `https://i.ytimg.com/vi/<id>/oardefault.jpg` (Short), dự phòng `hqdefault.jpg`.
- **Khung hình (cách dựng):** trong JSON lấy format `sb0`…`sb3` (storyboard) → tải tấm ghép → Read ảnh để xem. Ảnh tạm để trong scratchpad, không để trong repo.
- **Soi kỹ cách dựng (cách tốt nhất, ảnh nét):** mở Short bằng trình duyệt trong app (`preview_start` url), dùng `javascript_tool` tua `video.currentTime` tới từng mốc, vẽ khung lên canvas ghép lưới 6×2 (khung 170px), phủ lên trang rồi chụp màn hình. Video YouTube vẽ được lên canvas (không bị chặn). Đủ ~3 tấm/Short. Lưu bảng khung vào `thu-vien/doi-thu/anh/`, ghi phân tích vào `thu-vien/doi-thu/<kênh>-cach-dung.md` (khuôn: `hem-chibi-cach-dung.md`).
- `lang=vi` để lấy tiêu đề tiếng Việt gốc, không lấy bản dịch tiếng Anh.
- Phụ đề / lời thoại: chỉ dùng để hiểu nhịp, **không chép lời vào file**.

## File đối thủ – 5 mục bắt buộc
Mẫu: `thu-vien/doi-thu/hem-chibi.md`. Ghi **ngày lấy** ở đầu. Mỗi ý gắn **[DK]** (dữ kiện đọc từ nguồn) hoặc **[SL]** (suy luận).
0. **Thông tin kênh:** sub, số video, tổng view, nhịp đăng.
1. **Content → nhóm chủ đề:** bảng **toàn bộ** Short (tiêu đề, view, ngày, độ dài, link) chia theo nhóm. Mỗi nhóm có số Short, trung vị view, mô-típ chung, ai thắng cuối. Đây là **danh sách "đã có người làm"**, mình không làm lại.
2. **Keyword:** công thức tiêu đề, từ khoá, hashtag, tags, mẫu mô tả, kèm trung vị view của từng mẫu.
3. **Thumbnail:** cover/khung đầu là gì, có chữ không, nhân vật nào, biểu cảm, màu.
4. **Cách dựng:** số góc máy, độ dài mỗi shot, cận cảnh chèn, phụ đề, bong bóng, icon, hook 3 giây đầu, cách kết.
5. **Bài học cho series mình.**

## Sau khi research – bắt buộc
1. Mỗi phát hiện **mới** → thêm 1 dòng 🟡 vào `thu-vien/bai-hoc.md` (bảng "Đề xuất chờ duyệt"), cột "Đề xuất cho video hiện tại" phải **cụ thể**: tập nào, cảnh nào, sửa gì.
2. Báo người dùng ngắn gọn: (a) có chuyện mới nào của đối thủ **trùng** chủ đề trong `thu-vien/ngan-hang-chu-de.md` không, nếu trùng thì đánh dấu ⚠️ ở chủ đề đó; (b) 3 đề xuất đáng làm nhất.
3. Người dùng duyệt đề xuất nào thì chuyển sang bảng "Luật đã chốt" (✅), không duyệt thì ghi ❌.

## Không được
- Không chép kịch bản, lời thoại, nhân vật, tên bối cảnh (Bin, Hẻm 47…) của đối thủ.
- Không dùng tên kênh hay hashtag riêng của đối thủ (#hemchibi) trong video mình.
- Không bịa số liệu. Số nào không lấy được thì ghi "chưa lấy được".
