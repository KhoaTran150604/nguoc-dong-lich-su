# Master file – các dự án phim hoạt hình 2D

> Trả lời người dùng bằng **tiếng Việt**, thân thiện, ngắn gọn.
> File gốc này cố ý **mỏng** để đỡ tốn context. Chi tiết nằm trong CLAUDE.md của từng dự án — **mở đúng file dự án đang làm**.

## 🧭 Làm dự án nào đọc file đó
| Việc đang làm | Mở file |
|---|---|
| 🎯 **Gia đình miền Tây, sitcom Short, Thanh/Má, tập mới** (ĐANG LÀM) | `du-an/gia-dinh-mien-tay/CLAUDE.md` (skill `san-xuat-mien-tay`, `research-doi-thu`) |
| **Vẽ nhân vật chibi, Tây Du Ký, hoạt hình nhân vật** | `du-an/tay-du-ky/CLAUDE.md` |
| **Văn học VN (Ở hiền, Lão Hạc), limited animation, nền Gemini** | `du-an/claude_gemini_limited_animation/CLAUDE.md` |
| 📦 Sử Việt, Ngược Dòng, Bạch Đằng, Gâu Nghệ (LƯU TRỮ) | `_luu-tru/su-viet/du-an/CLAUDE.md` |

- Skill tách theo dự án: `du-an/<dự án>/.claude/skills/` — **chỉ hiện khi làm trong nhánh đó**. Gốc chỉ giữ skill **dùng chung**: `bo-ve`, `dong-bo`, `dang-short`, `dang-youtube`.

## 📦 `_luu-tru/` – KHÔNG đọc, KHÔNG tìm trong đây
Trừ khi người dùng nhắc đích danh. `.claude/settings.json` đã chặn Read `_luu-tru/` + file media/zip/cache. Khi tìm bằng Bash (`grep -r`, `find`) phải tự thêm `--exclude-dir=_luu-tru --exclude-dir=build` (luật chặn không áp cho Bash). Gồm:
- `_luu-tru/su-viet/` – dự án sử Việt: `assets/ build/ data/ docs/ kb/ video/`, zip gốc, CLAUDE.md + skill cũ (`du-an/`). Đường dẫn ghi trong CLAUDE.md/skill cũ (vd `kb/…`, `docs/research/…`) nay nằm dưới `_luu-tru/su-viet/`.
- `_luu-tru/du-an-phu/` – thử nghiệm bỏ dở: `Paper-Billion` (RobbiSkill), `google-ai-studio` (stickman lịch sử), `stickman-test_02`.

## 🔧 Dùng chung

### Bộ Bút – vẽ nhân vật
- Engine: `scripts/hoathinh/but/` (skia) — `but.py` lõi, `khung.py`, `bo_phan.py`, `nv/<ma>.py` spec, `ve.py` render. Skill **`bo-ve`**.
- `scripts/` hiện còn lẫn code sử Việt (`video/ short/ bando/ …`) vì `hoathinh/` import chéo — sẽ tách ở bước sau.

### Đăng YouTube (Claude in Chrome / trình duyệt app)
- Skill **`dang-short`** (Short 9:16) + **`dang-youtube`** (video dài): **chỉ lên lịch, không "Công khai ngay"** (trừ khi người dùng bảo). Kênh **Song Tử Kể Chuyện**.

### Đồng bộ cloud ↔ máy nhà
- **`main` là nhánh chuẩn.** Phiên cloud làm trên nhánh `claude/…` → kết thúc tạo PR vào main.
- Máy nhà: `dong-bo.bat` / `dong-bo.command` hoặc nói "đồng bộ" (skill `dong-bo`). Rời máy: commit + push.
- Video không đi qua git: dựng lại từ code theo `docs/videos/thanh-pham.json` (Short sử Việt đã lưu trữ → bỏ qua).

### Môi trường
- Python: `pip install cairosvg pillow numpy shapely fonttools brotli skia-python`; **ffmpeg**.
- Font: `fonts/*.ttf`. Khóa API: `G:\My Drive\env\api_key.txt`.

## 📂 Cấu trúc gốc
```
CLAUDE.md            ← file này
.claude/skills/      ← skill dùng chung
du-an/
  gia-dinh-mien-tay/ ← 🎯 đang làm
  tay-du-ky/
  claude_gemini_limited_animation/
scripts/             ← Bộ Bút (hoathinh/but) + code cũ còn import chéo
assets/nhan-vat/ assets/portraits/ docs/nhan-vat/ docs/plan/ docs/videos/ build/thu-hoathinh/  ← Tây Du/Bộ Bút đang dùng
fonts/
_luu-tru/            ← 📦 đồ cũ, không đọc
```
