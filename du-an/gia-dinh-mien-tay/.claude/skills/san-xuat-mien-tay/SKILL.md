---
name: san-xuat-mien-tay
description: Quy trình sản xuất một tập Short 9:16 (50–65s) của series hoạt hình "Gia đình miền Tây" từ đầu tới lúc lên lịch YouTube – research đối thủ → chủ đề → kịch bản → storyboard → dựng phim → ghép giọng ElevenLabs → hoàn thiện → đăng. Dùng khi người dùng nói "làm tập mới", "làm Short N", "tập tiếp theo", "sản xuất Gia đình miền Tây", hoặc tiếp tục một tập đang dở ở bất kỳ bước nào.
---

# Sản xuất một tập – Gia đình miền Tây

Thư mục gốc: `du-an/gia-dinh-mien-tay/`. Mọi đường dẫn trong skill tính từ đó.
Mục tiêu nhịp: **1 tập/ngày**. Vì vậy dùng lại tối đa, không vẽ lại cái đã có, không hỏi lại điều đã chốt.

## Đọc trước khi bắt đầu (mỗi tập)
1. `thu-vien/bai-hoc.md`: luật ✅ phải theo, đề xuất 🟡 còn treo.
2. `thu-vien/kho-asset.md`: nhân vật, nền, đạo cụ, giọng, nhạc đã có.
3. `persona.md`: tính cách, câu cửa miệng, quan hệ.
4. `thu-vien/ngan-hang-chu-de.md`: chủ đề đã xếp hạng, tập đã làm.
5. Tập trước gần nhất (`kich-ban/`, `video/*.py`) làm khuôn.
6. `thu-vien/bang-cham-video.md`: điểm tập trước. **Tập này phải cao hơn**, và 2 tiêu chí thấp nhất của tập trước phải tăng ≥2 điểm. Ghi ngay từ đầu: tập này sửa 2 tiêu chí nào, sửa bằng cách gì.
7. `thu-vien/doi-thu/hem-chibi-cach-dung.md`: 10 kỹ thuật dựng học từ Hẻm Chibi.
8. `thu-vien/dong-tac.md`: động tác đã có trong máy dựng. Tập cần động tác mới → ghi + viết + duyệt **trước khi dựng** (bước 2d).

## 6 bước – có 2 điểm DỪNG chờ người dùng (⏸)

| Bước | Hướng dẫn chi tiết | Ra cái gì | Dừng? |
|---|---|---|---|
| 1. Research → chủ đề → kịch bản | `buoc-1-kich-ban.md` (+ skill `research-doi-thu`) | `kich-ban/NN-<slug>.md` | ⏸ **người dùng chọn chủ đề** |
| 2. Storyboard | `buoc-2-storyboard.md` | `docs/mau-tapNN/`, đạo cụ mới, `storyboard/sb_tapNN.py` + `storyboard-tapNN.png` | — |
| 3. Dựng phim (thô) | `buoc-3-dung-phim.md` | `video/<slug>.py` → `<slug>-tho.mp4` | ⏸ **duyệt video thô** (trước khi tốn credit ElevenLabs) |
| 4. Ghép giọng | `buoc-4-giong.md` | `am-thanh/thoai-NN/thoai.md`, `am-thanh/elevenlabs/tapNN/*.mp3` | — |
| 5. Hoàn thiện | `buoc-5-hoan-thien.md` | `video/<slug>.mp4` (−14 LUFS), `video/thumbnail_NN.py/.jpg`, `docs/NN-<slug>-dang-youtube.md` | — |
| 6. Đăng YouTube | `buoc-6-dang.md` | link Short đã lên lịch | hỏi giờ lên lịch |

Bước không có ⏸ thì Claude **tự làm và tự kiểm** (đọc ảnh, xem khung), rồi đi tiếp. Gặp chỗ mơ hồ thật sự (đồ vật không biết đặt phòng nào, nhân vật chưa có giọng) thì mới hỏi.

## Đặt tên file cho tập NN
`NN` = số tập 2 chữ số (03, 04…). `<slug>` = tên tập không dấu, gạch nối (vd `doi-dep-cho-ma`).
```
kich-ban/NN-<slug>.md            kịch bản + bảng gieo–gặt + điểm chấm
docs/mau-tapNN/                  ảnh mẫu đồ vật mới + ghi-chu-mau.md
ui/tapNN.py                      đạo cụ mới của tập
storyboard/sb_tapNN.py           storyboard (khung-tapNN/kNN.png + storyboard-tapNN.png)
video/<slug>.py                  dựng phim (--thu: ảnh duyệt nhanh; mặc định: mp4)
am-thanh/thoai-NN/thoai.md       danh sách câu thoại có audio tag
am-thanh/elevenlabs/tapNN/       mp3 gốc ElevenLabs  →  am-thanh/thoai-NN/*.wav (đã cắt lặng)
video/thumbnail_NN.py            thumbnail
docs/NN-<slug>-dang-youtube.md   tiêu đề, mô tả, tags, link sau khi đăng
```

## Xong một tập – cập nhật thư viện (bắt buộc)
- Đạo cụ, nền, biểu cảm, giọng mới → thêm vào `thu-vien/kho-asset.md`.
- Góp ý của người dùng trong tập → thêm vào `thu-vien/bai-hoc.md` (luật ✅ nếu người dùng đã nói rõ).
- Đánh dấu chủ đề đã làm trong `thu-vien/ngan-hang-chu-de.md`, ghi link video.
- Commit theo luật đồng bộ (nhánh `claude/…` → PR vào main). Không commit file mp4/wav lớn.

## Luật nền (không bao giờ phá)
- **Không chi tiết "từ trên trời rơi xuống"**: mọi thông tin lộ ra phải có nguồn trên hình (người đang có mặt, đồ vật đã gieo trước).
- **Không copy** chuyện, nhân vật, tên bối cảnh của kênh khác.
- **Không vẽ lại** nhân vật, nền đã chốt. Món mới thì **research ảnh mẫu trước rồi mới vẽ**.
- Vẽ 100% bằng code (skia, Bộ Bút), màu phẳng, viền nâu, không gradient/blur/glow. Nền không dùng Gemini.
- Hướng trong nhà: **trái = tiệm/đường, phải = nhà sau/cầu thang**. Góc 1 ↔ góc 3 phòng khách: cắt cảnh, không lia.
