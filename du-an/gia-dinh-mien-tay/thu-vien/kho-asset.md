# Kho asset đã chốt – Gia đình miền Tây

> **Luật:** thứ nào có trong kho thì **gọi hàm có sẵn, KHÔNG vẽ lại**. Chỉ vẽ món chưa có. Món mới phải tìm ảnh mẫu thật trước (xem mục 5).
> Vẽ xong món mới, được dùng trong video đã đăng → **thêm 1 dòng vào file này**.
> Cập nhật: 30/11/2026 (sau tập 02).

## 1. Nhân vật – `nhan-vat/nhan_vat.py` (`ve_nv(c, ma, x, y, s, tt=...)`)
Kiểu C: thân quả lê, đầu đè thân, không cổ. Persona: `persona.md`. Ảnh: `nhan-vat/<ma>.png`, cả nhà `nhan-vat/ca-nha.png`.

| Mã | Ai | Ghi chú |
|---|---|---|
| `bao` | **Thanh** (thằng Hai, 13t) – mã code vẫn là `bao` | Áo cá lóc, short, dép tổ ong. Từ tập 02 tên là **Thanh** |
| `bao_hs` | Thanh mặc đồng phục | Sơ mi trắng, khăn quàng |
| `ma` | Má (Năm Hồng, 40t) | Đồ bộ hoa, túi bao tử (`tui_bao_tu`), kẹp càng cua |
| `ba` | Ba (Tư Lộc, 43t) | Thợ máy lạnh, `tua_vit` |
| `ut` | Bé Út (6t) | `gau_bong` |
| `ngoai` | Ngoại | `quat_nan` |
| `sau` | Chú Sáu (tiệm sửa xe đầu xóm) | |
| `bac_hai`, `co_ba` | Bác Hai, Cô Ba (họ hàng/xóm) | |
| `cu`, `ti`, `mai`, `teo` | Con nít họ hàng (hội ăn lẹ) | |
| `di_nam` | Dì Năm bán bánh mì dạo | + nón lá (`ui/tap02.non_la`) |
| `ve_con_muc` | Con Mực (chó) | |

**Biểu cảm** (`BIEU_CAM`): thuong, vui, gian, so, ngac_nhien, buon, lau_ca, cuoi_guong, khoc_nen, cui_dau. Bảng: `nhan-vat/bang-bieu-cam.png`.
**Tư thế / tay:** `tu_the`, `VI_TRI_TAY`; đạo cụ cầm tay: `dien_thoai`, `ly_bia`, `tua_vit`, `quat_nan`, `gau_bong`, `tui_bao_tu`.
**Nhép miệng:** `tt['mo']` từ `am-thanh/mo_mieng.py`.

## 2. Phim trường – `nen/` (tấm 3240×1920 = 3 góc 9:16; tỉ lệ ở `nen/thuoc.py`)
| Phim trường | File | Ảnh | Trạng thái |
|---|---|---|---|
| **Phòng khách** góc 1 hiên trong · góc 2 gian thờ · góc 3 tivi + cầu thang | `nen/phong_khach.py` | `phong-khach.png`, `phong-khach-dem.png` | ✅ chốt 29/11 |
| **Trước tiệm** (mặt tiền tạp hoá, vỉa hè, đường) | `nen/truoc_tiem.py` | `truoc-tiem.png`, `truoc-tiem-chieu.png` | ✅ dùng tập 02 |
| **Tầng trệt tiệm + phòng khách** (camera trượt, 4320×2160) | `nen/tang_tret.py` (thước `TT`: DOT, DOT_Y, G_DUNG, TUONG_SAN, THAU_X) | — | ✅ dùng tập 06 |
| Sân rạp đám giỗ nhà chú Sáu | `nen/dam_gio.py` (`ve_san_rap`, `ve_ban_tho`) | `san-rap.png`, `ban-tho.png` | ⚠️ tỉ lệ cũ (trước `thuoc.py`) |
| Phòng ngủ chú Sáu | `nen/phong_ngu.py` | `phong-ngu.png` | ⚠️ tỉ lệ cũ |
| Tiệm tạp hoá bên trong · Bếp + nhà sau · Phòng Thanh · Sân sau · Đầu xóm · Trường | — | — | ❌ chưa vẽ (danh sách ở `docs/rule-ve-phim-truong.md` mục 6) |

**Đồ có sẵn trong `phong_khach.py`** (gọi được riêng): ban_tho_than_tai, lich_bloc (lật được), dong_ho, tu_lanh, choi_long_ga, tranh_theu, anh_cuoi, hoanh_phi, tu_tho, bo_salon, ban_tra, giay_khen, cay_chau, ke_tivi, tivi, be_ca, loa_modem, cau_thang, tu_kinh, quat_treo, vong_xep, non_bao_hiem, thung_mi, ket_nuoc, bao_gao, binh_gas, dep_to_ong, ke_dep, xe_truoc (xe máy nhìn đầu), bong_bong (bong bóng thoại).
**Đồ tập 06 (`storyboard/sb_tap06.py` + `video/mai_ton_dot.py`):** thau (có/không nước), vung_nuoc, cot_giot, ao_mua (áo mưa Má), nam_salon (nằm salon có gối), xe_di (Wave quay trái, chữ xuôi), tay_dat_xe (Má đứng sau xe nắm ghi-đông), thau_do (thau lật + nước đổ), cho (Mực ngồi/phóng), ca_hung.
**Đồ trong `dam_gio.py`:** cay_dua, cay_chuoi, ghe_nhua, ban_tron, thung_bia, lon_nuoc, bong_den, xe_wave, xe_airblade, chau_kieng.

## 3. Đạo cụ & màn hình chèn – `ui/`
| File | Có gì |
|---|---|
| `ui/tap02.py` | dep_kep (lành/đứt quai), doi_dep_moi, bich_den, banh_mi, tien_20k, keo, thung_giay, to_giay_xep, xe_banh_mi, non_la, so_no_ma (sổ nợ kẻ cột), tap_bao (trang tập viết tay), may_tinh, `viet` (chữ tay Segoe Print) |
| `ui/dien_thoai.py` | Màn hình điện thoại dọc: wifi, nhập pass, sai/đúng |
| `ui/game.py` | Màn hình game cầm ngang (tự vẽ, không logo thật): chọn tướng, trận, defeat |

## 4. Âm thanh
| Loại | Ở đâu | Ghi chú |
|---|---|---|
| Giọng Thanh | ElevenLabs `CuHXftmpgrOVi0bH0sr3` (Nam Bến Tre) | model eleven_v4 / v3, audio tag |
| Giọng Má | ElevenLabs `BfchfKCM67ImGdaJ1smU` (Lam Vy) | |
| Giọng Tí (bạn game, qua loa ĐT) | ElevenLabs `wTJvwlFAK7sKSnLggHpF` (Bin – Playful) + highpass 300 / lowpass 3400 | tập 04 |
| Dì Năm | ElevenLabs `EMReIZ5lTnliUU7kH10X` (Phương Loan) | |
| Bé Út | ElevenLabs `cn9QbYLDiF52pxTcyPCR` (Thảo) | |
| Ba, Ngoại | **chưa chốt** | chọn khi tập cần |
| Nhạc vui | `../claude_gemini_limited_animation/voice/sound/Silent Partner - Dog Park.mp3` | YouTube Audio Library |
| Nhạc buồn | `…/Beethoven - Moonlight Sonata.mp3`, `Sir Cubworth - Sad Minuet.mp3` | |
| Nhạc hồi hộp | `…/Jimena Contreras - Restless Heart.mp3` | |
| Nhạc tự làm | `am-thanh/nhac/` (nhac-cam-dong, nhac-hieu-v1, loa-keo-bolero) | |
| **Nhạc Audio Library (01/12, "Attribution not required")** | `am-thanh/nhac/audio-library/` | Nhạc nền **chạy suốt, đổi theo nhịp** (luật #27) |
| · vui láu cá | `Silly Snickerdoodle - Joel Cummins.mp3` | mở đầu, đắc thắng, Má về |
| · ngượng / hết tiền | `A Fool's Theme - Brian Bolger.mp3` | khách quên bóp, cười trừ |
| · hồi hộp | `Shadowstep - The Mini Vandals.mp3` | chắn sổ, moi ống tre |
| · rón rén | `Stealth - Aakash Gandhi.mp3` | lén ăn vụng, lén làm gì đó |
| · lật kèo náo loạn | `Slapstick Sports Jam - Joel Cummins.mp3` | giành nhau, cú lật |
| · kết ấm | `Ghibli Station - The Mini Vandals.mp3` | cảnh cuối ban đêm, thương nhau |
| **Nhạc đã dùng (luật #53: nghỉ ≥3 tập)** | | 01: Dog Park + hãy vâng lời · 02: Dog Park + Moonlight · 03: If I Had a Chicken + Apprehensive at Best · 04: Silly Snickerdoodle + Stealth · 05: Silly Snickerdoodle + Stealth · 06: Sugar Zone + Final Boss + The Drive + Inescapable + Spring In My Step → **tập 07–09 tránh các bản này** |
| SFX | `am-thanh/sfx/` | còn ít – thêm SFX nào ghi vào đây |
| Mix | `am-thanh/tron_am.py`, chuẩn −14 LUFS | `docs/am-thanh.md` mục 5 |

## 5. Ảnh mẫu đồ vật đã research
| Tập | Thư mục | Món |
|---|---|---|
| 02 | `docs/mau-tap02/` (+ `ghi-chu-mau.md`) | bánh mì, dép kẹp, bịch đen, kẹo, tiền 20k, lịch bloc, thùng giấy, tờ giấy xé, xe bánh mì, người bán dạo, mặt tiền tạp hoá |

Tập mới: `docs/mau-tapNN/` + `ghi-chu-mau.md` cùng mẫu bảng *Đồ vật | Đặc điểm rút từ mẫu | Vẽ thế nào*.

## 6. Kiểu thumbnail đã dùng (mỗi tập một kiểu, trừ ngoại lệ sticker)
| Tập | Kiểu | File |
|---|---|---|
| 01 | cảnh đám giỗ + chữ to | `video/thumbnail_01.py` |
| 02, 04, 05 | STICKER viền trắng, nền vàng chấm bi | `video/thumbnail_02.py` (hàm `sticker`, `chu`) |
| 03 | 2 dòng chữ trên + toàn cảnh 1 phòng (khung Hẻm Chibi) | `video/thumbnail_03.py` |
| 06 | ĐÊM MƯA + KHUNG NỔ TRUYỆN TRANH: nền xanh đêm mưa xiên, dải mái tôn dột trên đỉnh, nổ răng cưa trắng + chữ hiệu ứng "ÀO!" | `video/thumbnail_06.py` |
