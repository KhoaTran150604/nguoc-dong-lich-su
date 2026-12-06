# Bước 2 – Storyboard

Nguyên tắc: **dùng lại cái đã chốt, research rồi mới vẽ cái mới, đừng vẽ cho có.**

## 2a. Tra kho
Với từng dòng "Asset cần làm" trong kịch bản: tìm trong `thu-vien/kho-asset.md` (và `grep "^def " nen/*.py ui/*.py nhan-vat/nhan_vat.py`).
- Có rồi → ghi tên hàm, **không vẽ lại, không "sửa cho đẹp hơn"** nhân vật hay nền đã chốt.
- Nhân vật cần biểu cảm/tư thế mới → thêm vào `BIEU_CAM` / `tu_the`, không đổi mặt, dáng gốc.
- Phim trường chưa có → vẽ mới theo `docs/rule-ve-phim-truong.md` + `nen/thuoc.py` (tấm 3240×1920, 3 góc). Món nào chưa chắc đặt phòng nào thì hỏi người dùng.

## 2b. Research ảnh mẫu cho món MỚI (lần đầu vẽ)
Ví dụ lon Coca, xe bánh mì, máy lạnh treo tường, ghe xuồng: phải biết dáng thật.
1. Mở Bing Images bằng **trình duyệt trong app** (`mcp__Claude_Browser__*`), tìm bằng tiếng Việt + tiếng Anh. Lấy link ảnh thumbnail bằng JS trong trang, tải 3–6 ảnh/món vào `docs/mau-tapNN/` (ghi link gốc ở `urls.json`). Chỉ để tham khảo, không chép hình.
2. Viết `docs/mau-tapNN/ghi-chu-mau.md` dạng bảng: `Đồ vật | Đặc điểm rút từ mẫu (dáng, tỉ lệ, màu, chi tiết nhận diện) | Vẽ thế nào (tên hàm)`. Khuôn: `docs/mau-tap02/ghi-chu-mau.md`.
3. Vẽ bằng code vào `ui/tapNN.py` (đạo cụ) hoặc `nen/…` (đồ của phim trường). Màu phẳng, mọi chi tiết có nét viền. Logo/nhãn thật thì mô phỏng màu, dáng, **không viết chữ hay logo thật**; logo nhỏ phải to, đậm mới thấy trên điện thoại.
4. Render bảng đạo cụ (`python ui/tapNN.py` → `ui/dao-cu-tapNN.png`), **Read ảnh và so với mẫu**. Phải nhìn ra ngay là món gì; chưa ra thì sửa (tối đa 3 vòng, không lên thì đổi cách vẽ).

## 2c. Vẽ storyboard – `storyboard/sb_tapNN.py`
Khuôn: `storyboard/sb_04.py` (tập 02). Mỗi cảnh 1 khung 1080×1920 (`khung-tapNN/kNN.png`), ghép 1 tấm `storyboard-tapNN.png` có số cảnh + giây + mũi tên hướng đi.
Kiểm từng khung (Read ảnh):
- Tỉ lệ đúng thước: người lớn ~28% khung (trong nhà), chân trên đường sàn `G_DUNG`, đứng sâu thì thu nhỏ theo phối cảnh sàn.
- Hướng: trái = tiệm/đường, phải = nhà sau/cầu thang. Vào/ra qua cửa thật trên nền.
- Không ai đứng chắn lối đi, không đi xuyên đồ vật; leo thang thì chân đặt đúng bậc, lan can vẽ đè lên người.
- Đồ vật trung tâm của tập to, rõ khi xem trên điện thoại.
- Nhân vật đủ tay chân, không cổ, đúng trang phục theo cảnh (ở nhà / đi học).

## 2d. Kiểm động tác – thiếu thì VIẾT VÀO THƯ VIỆN TRƯỚC KHI DỰNG
Liệt kê động tác từng cảnh, đối với `thu-vien/dong-tac.md` (mục ✅).
- Đủ hết → sang bước 3, chỉ việc gọi tên trong kịch bản máy.
- Thiếu động tác → ghi vào mục 🟡 của `thu-vien/dong-tac.md` (đầu–giữa–cuối, ai dùng) → viết vào `may-dung/dong_tac.py` (dùng được cho **mọi** nhân vật, không viết riêng cho tập) → thêm ô vào trang duyệt `dung.py` → ⏸ **gửi người dùng duyệt động tác mới**. Duyệt xong mới chuyển lên mục ✅ và dựng.
- Nhân vật lần đầu đi ngang mà chưa có hình ¾ → làm trong `may-dung/xoay.py`, soi, gửi duyệt cùng lúc.
- **Không** tự chế chuyển động riêng trong `video/<slug>.py` để né bước này.

Không có điểm dừng ở đây (trừ khi có động tác mới). Gửi người dùng `storyboard-tapNN.png` để họ xem trong lúc mình dựng tiếp; người dùng góp ý thì sửa.
