# Quy trình dựng phim – Limited animation văn học VN

> Rút từ tập 1 **"Ở hiền" (Nam Cao)**, đăng 12:00 ngày 28/11/2026: https://youtu.be/zyDp2yTg6Fk
> Luật phong cách / kể chuyện đã chốt nằm ở `../CLAUDE.md`. File này chỉ ghi **trình tự làm + lệnh chạy + bài học**.
> Chạy mọi lệnh từ thư mục dự án `du-an/claude_gemini_limited_animation/`.

## Tổng quan 1 tập

```
Kịch bản dữ liệu (.py) → Storyboard (duyệt) → Giọng (VieNeu) → Soát lặp (whisper) → Dựng video → Thumbnail → Đăng YouTube
```

Một nguồn dữ liệu duy nhất: `kich-ban/o_hien_v5.py`. Kịch bản 2 cột, storyboard và video đều đọc từ file này, nên sửa ở đây là đủ.

---

## 1. Kịch bản – `kich-ban/<truyen>_v<n>.py`

- Mỗi dòng `ROWS` = 1 khung, gồm:
  - `id` (vd `C4-8`);
  - lời kể;
  - nền;
  - `vai` = `(ma, bieu_cam, x, tuỳ chọn)`;
  - tay, icon, thẻ chữ.
- Câu trong «…» là **nguyên văn**, phải đối chiếu bản gốc (Ở hiền: `ref/nam_cao/OHienE_NamCao.pdf`). Không bịa nhân vật hay chi tiết.
- Trường hay dùng:

| Trường | Ý nghĩa |
|---|---|
| `thoai=[(vai,'lời',mốc)]` | mây thoại **kiểu E** (giấy cũ, chữ Courier) bật trên đầu nhân vật khi giọng tới `mốc` (cụm từ hoặc 0). Chỉ dùng cho thoại cao trào; câu đã vào mây thì **bỏ `the`** (thẻ chữ) |
| `tay=('tro'\|'chi'\|'do', x, y, huong, vat)` | bàn tay ảo: `tro` = ngón trỏ chỉ chỗ cụ thể (đặt **giữa** vật, vd giữa khung cửa); `chi` = chỉ nhân vật; `do` = ngửa tay đỡ đạo cụ |
| `tay_di=[(mốc,x,y),…]` | tay chuyền đạo cụ theo lời |
| `{'vao':'trai'}` (trong vai) | đi vào từ cổng của nền (`CONG` trong `dung.py`); người vào trước đi xa nhất |
| `{'nhip':[('cụm','bc')]}` | đổi biểu cảm khi giọng tới cụm từ |
| `giay_im=1.0` | nghỉ thêm sau giọng |
| `bl=True` | khung bình luận chủ kênh (nền be, cắt thẳng, giọng Thiện Minh) |

- Biểu cảm `khoc`: video **tự cho lệ chảy** từ khoé mắt. Icon `nuoc_mat` không vẽ vòng xanh to nữa.
- Nền có cổng mới thì thêm toạ độ vào `CONG` trong `video/o-hien-v4/dung.py`.

## 2. Storyboard – cho người dùng duyệt trước khi tạo giọng

```powershell
python chuyen-dong/storyboard.py
```
- Ra `storyboard/o-hien-<BAN>/khung/*.jpg`, `khung.json` và `kich-ban/o-hien-<BAN>.md` (bảng 2 cột).
- Đổi bản: `$env:OHIEN_BAN='v4'` (mặc định `v5`).
- Lời bình chủ kênh: Claude viết nháp, người dùng duyệt rồi mới dựng.

## 3. Giọng – VieNeu-TTS (chỉ có trong venv riêng)

```powershell
& "$env:USERPROFILE\venvs\vieneu\Scripts\python.exe" video/o-hien-v4/giong.py            # mọi khung
& "$env:USERPROFILE\venvs\vieneu\Scripts\python.exe" video/o-hien-v4/giong.py C4 C5      # theo phần / mã khung
& "$env:USERPROFILE\venvs\vieneu\Scripts\python.exe" video/o-hien-v4/giong.py --lai C7-2 # đọc lại khung lỗi
```
- Giọng kể: **Đức Trí, tốc độ gốc** (không nhanh/chậm %). Chủ kênh: **Thiện Minh, tốc độ thường** (`VIENEU_GIONG_BL`). Không nhạc nền.
- Đệm: `video/o-hien-v4/work/giong-vieneu/<id>.npy`. Khoá đệm = lời + tốc độ + giọng, nên đổi lời là tự đọc lại.
- VieNeu lấy mẫu ngẫu nhiên (temperature 0.8), nên **có khi đọc lặp đuôi câu**. Đọc lại (`--lai`) sẽ ra bản khác.

## 4. Soát lặp giọng – bắt buộc trước khi dựng

```powershell
$env:PYTHONIOENCODING='utf-8'; python video/o-hien-v4/work/quet_lap.py          # mọi khung
python video/o-hien-v4/work/quet_lap.py C7-2 C8-10                               # khung vừa đọc lại
```
- faster-whisper `small` (CPU) so 4-gram giữa bản nghe lại và lời.
- Vòng lặp: thấy khung lặp → `giong.py --lai <id>` → quét lại tới khi sạch. Ở hiền: C7-2, C8-10 phải đọc lại vài lần.
- **Báo sai thường gặp**: số viết bằng chữ và bằng số ("mười" ↔ "10"), như C8-6. Nghe lại rồi bỏ qua.

## 5. Dựng video

```powershell
$env:PYTHONIOENCODING='utf-8'; python video/o-hien-v4/dung.py soi mau   # ảnh soi nhiều thời điểm → work/soi.jpg (không render)
python video/o-hien-v4/dung.py mau                                       # bản mẫu Hook + Mở bài + Cảnh 1
python video/o-hien-v4/dung.py                                           # cả phim → o-hien-v5.mp4
```
- Chạy dài → chạy nền, ghi log `work/render_*.log` và **báo thanh tiến độ** cho người dùng (họ yêu cầu).
- Thiếu `PYTHONIOENCODING=utf-8` thì log chữ Việt làm script chết (UnicodeEncodeError).
- Xong thì cắt vài khung để soi (biểu cảm, mây thoại, tay, lệ) trước khi báo xong. Ở hiền v5: 18:02, 1280×720, 30fps, 107 MB.

## 6. Thumbnail – style Bảnh Tỏn

```powershell
python video/o-hien-v4/thumbnail.py      # thumbnail-A.png, thumbnail-B.png
```
- Research: `phong-cach/thumbnail-banh-ton.md`.
- Bố cục:
  - nhân vật chibi to, viền trắng sticker, cảm xúc mạnh (khóc lệ xanh dài);
  - đạo cụ biểu tượng ở giữa;
  - **chỉ tên truyện** chữ đỏ Segoe UI Black ở mép trên, thêm dải giấy câu hỏi;
  - nền cảnh truyện mờ, sương trắng nửa dưới.
- Làm 2 phương án cho người dùng chọn. Ở hiền chọn B (cái cân HIỀN/LÀNH?, "Hiền quá hoá hỏng?") → `o-hien-v5-thumbnail.png`.
- Lưu ý code: import `dung.py` bằng importlib có đường dẫn rõ, vì `o-hien-40s/dung.py` trùng tên.
- Soát:
  - nhân vật không quá to;
  - đạo cụ không che mặt/miệng;
  - không có tam giác trắng lạ trong hình vẽ.

## 7. Đăng YouTube – skill `dang-youtube`

1. Soạn `docs/videos/<MÃ>-dang-youtube.md`:
   - tiêu đề `Toàn bộ truyện <TÊN> của <tác giả> trong N phút | Văn học Việt Nam`;
   - mô tả có câu hỏi mở + mục lục theo mốc thật + CTA bình luận + nguồn (truyện + ảnh tư liệu PD/CC0) + hashtag;
   - thẻ.
2. Mở Studio trong **trình duyệt của app** (người dùng xem được). Kênh **Song Tử Kể Chuyện** đã đăng nhập sẵn, app tự nhớ, không lưu token ra file.
3. **Người dùng tự chọn file** ở 2 chỗ (trình duyệt app không đưa file lên được, máy chủ 127.0.0.1 bị chặn). Claude chép sẵn đường dẫn vào clipboard, người dùng Ctrl+V vào hộp "Open":
   - "Select files" (video);
   - "Upload file" (thumbnail).
   - Muốn tự động hoàn toàn thì nối **Claude in Chrome** và dùng cách cắt mảnh 9 MB như skill `dang-short`.
4. Mục cố định cho series văn học:
   - playlist **Văn học Việt Nam**;
   - danh mục **Film & Animation** (KHÔNG phải Education);
   - không dành cho trẻ em, AI use: No, Don't allow remixing;
   - ngôn ngữ Vietnamese.
5. Lên lịch → **dừng, chờ người dùng duyệt** → bấm Schedule → ghi link vào file đăng.

---

## Bài học của tập 1 (ghi để tập sau khỏi lặp)

- **Giọng**: người dùng thấy tăng/giảm tốc nghe "chậm chậm/giả", nên giữ tốc độ gốc cho cả 2 giọng.
- **Mây thoại**: mẫu đầu bị chê xấu. Làm bảng nhiều kiểu (`work/mau_may.py` → `mau-may-thoai.png`) cho người dùng chọn thì chốt nhanh. Khi chữ rớt 1 từ xuống dòng cuối thì cân dòng.
- **Bàn tay chỉ cửa**: dùng `tro`, đặt đúng **giữa khung cửa**, không lệch.
- **Đọc lặp**: người dùng bắt được ở 12:35. Luôn chạy `quet_lap.py` cho cả phim trước khi giao.
- **Thứ tự làm việc**: storyboard duyệt → giọng → soát → dựng mẫu → dựng full → thumbnail 2 phương án → đăng. Mỗi bước đưa ảnh/clip cho người dùng xem rồi mới đi tiếp.
- **Lịch đăng** có thể đổi phút chót. Hỏi ngày và giờ cụ thể, kiểm tra giờ máy, Studio cho chọn bước 15 phút.
