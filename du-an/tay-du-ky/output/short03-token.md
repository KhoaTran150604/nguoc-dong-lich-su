# Short 03 – nhật ký token (theo bước lớn)

Đo bằng get_usage (context phiên chính) + usage subagent. Phiên chính bắt đầu ở 98k (đã có phần hỏi đáp/plan trước đó).

| Bước | Phiên chính (ước) | Subagent | Vòng | Ghi chú |
|---|---|---|---|---|
| 0. Đọc short02.py + giọng VieNeu | ~18k | – | – | đọc short02.py ≈ 12k |
| 1. Viết kịch bản v1 → v2 | ~12k | – | 2 | |
| 2. Chấm kịch bản | ~4k | 3×~84k + 84k = **337k** | 2 | ⚠️ mỗi agent ~80k là PHÍ KHỞI ĐỘNG, đọc kịch bản chỉ ~3k |
| 3. Prompt nền (subagent) | ~1k | **77k** | 1 | lại phí khởi động ~75k cho 1 prompt 120 từ |
| 4. Nền Ngũ Hành Sơn trên Flow | **~55k** | – | – | chụp màn hình + đăng nhập lại + dán/copy ảnh không được, phải nhờ người dùng |
| 5. Viết short03.py + thumbnail | ~25k | – | – | tái dùng helper short02 |
| 6. Xem khung thử + sửa | ~20k | – | 3 | ảnh ghép 14 khung 1 lần đọc ≈ 2k (rẻ hơn đọc từng ảnh) |
| 7. Render giọng + video | ~2k | – | 1 | máy tự chạy, gần như 0 token |
| **Tổng** | **~170k** (98k → 269k) | **~414k** | | |

## Bài học
- **Subagent là khoản đắt nhất** (~70% tổng). Mỗi lần gọi tốn ~80k chỉ để khởi động. Gộp nhiều tiêu chí vào 1 agent; việc nhỏ (soạn 1 prompt) tự làm thay vì gọi agent.
- **Trình duyệt tốn thứ hai**: mỗi chụp màn hình ~1–2k, cộng thao tác hỏng. Lần sau: cookie đã để Shared (không phải đăng nhập lại); ảnh mẫu đã có trong project Flow → tự gắn qua (+).
- Render/giọng/ffmpeg gần như không tốn token.
