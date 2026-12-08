# Dự án: Gia đình miền Tây – sitcom hoạt hình Short 9:16

> Trả lời người dùng bằng **tiếng Việt**, thân thiện, ngắn gọn.
> Quy ước chung: `../../CLAUDE.md`.

- Series Short 50–65s, nhà ống có tiệm tạp hoá ở thị trấn ven sông Cần Thơ. Nhân vật chính **Thanh** (mã code `bao`), Má, Ba, bé Út, Ngoại. Persona: `persona.md`.
- Vẽ + chuyển động + dựng **100% bằng code** (skia). Giọng ElevenLabs. Đăng kênh Song Tử Kể Chuyện, playlist "Gia đình miền Tây". Mục tiêu **1 tập/ngày**.

## Làm tập mới → skill `san-xuat-mien-tay`
6 bước, chỉ **2 điểm dừng chờ người dùng**: chọn chủ đề, và duyệt video thô trước khi ghép giọng. Kịch bản do **agent khác** chấm (≥85), không gửi Gemini.

## Thư viện kiến thức – `thu-vien/`
| File | Nội dung |
|---|---|
| `bai-hoc.md` | Luật đã chốt ✅ + đề xuất chờ duyệt 🟡. Đọc đầu mỗi tập |
| `kho-asset.md` | Nhân vật, nền, đạo cụ, giọng, nhạc **đã chốt**: dùng lại, không vẽ lại |
| `ngan-hang-chu-de.md` | ≥10 chủ đề xếp hạng + tập đã làm |
| `bang-cham-video.md` | 10 tiêu chí chấm video. **Tập sau phải cao điểm hơn tập trước** |
| `quyet-dinh.md` | Lịch sử quyết định (giọng, tên NV, phim trường, thumbnail…) chuyển từ memory 03/12. **Không đọc mỗi phiên**, tra khi cần lý do cũ |
| `dong-tac.md` | Thư viện động tác máy dựng (`may-dung/`) – gọi tên trong kịch bản máy. Thiếu thì ghi + viết + duyệt trước khi dựng |
| `viet-kich-ban.md` | Nền tảng viết kịch bản (Pixar, McKee, Story Circle, case study *Bao*) – đọc khi viết video dài |
| `doi-thu/` | Research đối thủ (Hẻm Chibi) – skill `research-doi-thu`; `hem-chibi-cach-dung.md` = 10 kỹ thuật dựng |

## Tài liệu kỹ thuật
- `docs/rule-ve-phim-truong.md` – tỉ lệ, đặt đồ, hướng trái/phải, góc máy. Thước: `nen/thuoc.py`.
- `docs/am-thanh.md` – giọng, SFX, nhạc, nhép miệng, mix −14 LUFS.

## Tập đã làm
| # | Tên | Link |
|---|---|---|
| 01 | Hội ăn lẹ (Đám giỗ nhà ông Sáu) | lên lịch 29/11 – `docs/01-hoi-an-le-dang-youtube.md` |
| 02 | Đôi dép cho Má | https://youtube.com/shorts/s-Q38Fa_fLc |
| 03 | Má mà kiếm ra là biết tay Má! | https://youtube.com/shorts/-Wlago2G6oA |
| 04 | 13 bậc thang (Giả bộ học) | https://youtube.com/shorts/sqWd9fwUaJ4 |
| 05 | Mười con khô | `docs/05-muoi-con-kho-dang-youtube.md` |
| 06 | Mái tôn dột | https://youtube.com/shorts/cz1cuI3Oypc (lịch 19:00 05/12) |
