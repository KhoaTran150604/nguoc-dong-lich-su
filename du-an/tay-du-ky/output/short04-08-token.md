# Bảng token — lô Short 04–08 (28/11/2026)

Đo bằng `get_usage` ở mốc mỗi bước. "Ngữ cảnh" = số token ngữ cảnh phiên chính tại mốc (tích luỹ, gồm ~60k phí nền: hệ thống + công cụ + kỹ năng + bộ nhớ). Subagent tính riêng.

| Bước | Ngữ cảnh phiên chính (mốc) | Tăng thêm ≈ | Subagent | Quota 5h (mốc) |
|---|---|---|---|---|
| 0. Nạp phiên + đọc kế hoạch + mẫu short03/short02 | 95k | ~95k (≈60k là phí nền) | — | 14% |
| 1. Viết 5 kịch bản (dạng dữ liệu `shorts_tay_du.py` → tự sinh .md) | — | ~45k | — | — |
| 2. Chấm cả 5 bằng **1** agent (TB 81, 1 vòng) + áp sửa | 180k | ~40k | 83k | 21% |
| 3. Vẽ Long Vương (bộ phận mới `rau_rong`, `hot_ngoc`, sừng) + chấm 2 vòng (77 → 80) | ~205k | ~25k | 80k + 76k | — |
| 4. Engine `short_dl.py` (~40 đạo cụ/nền flat) | ~225k | ~20k | — | — |
| 5. Khung thử 5 tập (5 ảnh ghép) + sửa | ~245k | ~20k | — | — |
| 6. 5 thumbnail + đăng ký `thanh-pham.json` | 260k | ~15k | — | 30% |
| 7. Render nền 5 video (5 tiến trình song song, ~30 phút) + soát ảnh ghép + gửi | 277k | ~17k | — | 32% |

**Tổng (đo):** ngữ cảnh phiên chính cuối = **277k**, subagent 3 lượt = **239k** → ≈ **516k token**; quota 5h tăng **14% → 32% (+18%)**, quota tuần **8% → 10% (+2%)** (gói Pro).

**Bài học tối ưu cho lô sau**
- Engine dữ liệu đã có → tập mới chỉ cần khai báo dict trong `shorts_tay_du.py` (+ đạo cụ mới nếu cần): bước 4 gần như 0.
- Chấm nhân vật tốn ~80k/vòng → tự soát kỹ trước (vòng 1 trượt 77 vì râu rồng mảnh — lỗi nhìn được bằng mắt).
- Xem ảnh ghép 14 khung/tập (5 ảnh cho cả lô) rẻ hơn nhiều so với từng khung.
