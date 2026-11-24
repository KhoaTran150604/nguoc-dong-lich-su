# Bộ chuyển động cơ bản – dùng chung cho các tác phẩm sau

Bộ này làm một lần, dùng cho mọi tác phẩm. Không đổi giữa các tập để giữ phong cách.

## 1. Nói (miệng)
- 3 khung miệng: đóng, nửa, mở.
- Nhịp: 3 đến 4 khung mỗi giây khi nói, lặp theo lời.
- Dùng cho: mọi nhân vật có thoại.

## 2. Đi ngang
- Nhân vật đi từ mép trái sang mép phải (hoặc ngược lại).
- Nhịp bước: 2 khung chân luân phiên.
- Tốc độ: chậm (cảnh buồn) hoặc nhanh (cảnh vội).

## 3. Đi dọc (tiến, lùi)
- Thay đổi kích thước nhẹ để tạo cảm giác xa gần.
- Dùng cho: nhân vật đi vào nhà, đi ra cửa.

## 4. Lên xuống
- Cúi đầu hoặc ngẩng đầu: xoay đầu nhỏ quanh điểm đặt trên vai.
- Đứng lên, ngồi xuống: dịch chuyển theo trục đứng.

## 5. Bàn tay ảo (minh họa)
- Hình bàn tay đơn giản, màu da ấm, viền đậm đều như nhân vật.
- 4 trạng thái:
  1. **Xuất hiện** từ mép khung.
  2. **Chỉ** vào một chi tiết (cửa, thúng, lưỡi dao).
  3. **Nắm hoặc đẩy** một vật (chìa khóa, củ khoai, cánh cửa).
  4. **Rời** khỏi khung.
- Dùng khi cần nhấn một chi tiết mà không có thoại.

## 6. Quy ước chung
- Chuyển động đơn giản, ưu tiên rõ và ít khung.
- Không có hiệu ứng rung, zoom mạnh, hoặc xoay vòng.
- Cảnh chuyển: mờ dần đơn giản (fade) khi đổi cảnh, không dùng hiệu ứng khác.

---

## Thông số dựng (để ghép hình)
- Khung hình: 16:9.
- Tốc độ: 12 khung mỗi giây cho chuyển động nhân vật.
- Các chuyển động lưu thành JSON theo tên (ví dụ: `noi`, `di_ngang`, `di_doc`, `ban_tay`), để tái sử dụng.

**Ghi chú:** bộ này chỉ là khung chung. Khi bắt đầu vẽ code, mình sẽ kiểm tra engine hiện có trong repo (`scripts/hoathinh/but/`) để tránh viết lại thứ đã có.
