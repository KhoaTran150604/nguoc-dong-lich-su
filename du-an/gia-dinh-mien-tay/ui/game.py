"""Màn hình game (cầm NGANG) cho cảnh chèn – giao diện TỰ VẼ kiểu game đấu trường chung chung,
không chép art/logo game thật; tướng chỉ là biểu tượng + tên chữ.

    ve_dt_ngang(c, cx, cy, rong, st)
      st = dict(man='chon' | 'thoat', khoa=số ô đã khóa 0..5, dang=ô đang chọn,
                soc=True (chữ ELSU nháy đỏ), thoat=số dòng 'đã thoát trận' 0..5)
    python game.py → bang-game.png
"""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, oval, poly, NET  # noqa: E402

SW, SH = 1280, 590
NEN = 0xFF1E2A44
O = 0xFF2C3C5E
VANG = 0xFFF2C14E
DO = 0xFFE5484D
TRANG = 0xFFF7F4EE

# (người chơi, vai, tên tướng, màu, biểu tượng)
DOI = [('Cu', 'Đi rừng', 'Rìu Lửa', 0xFFE8913A, 'riu'),
       ('Tí', 'Đường giữa', 'Pháp Sư Sấm', 0xFF8E6BB0, 'set'),
       ('Mai', 'Hỗ trợ', 'Tiên Lá', 0xFF5FB58A, 'tim'),
       ('Tèo', 'Đỡ đòn', 'Khiên Đá', 0xFF6E8BA8, 'khien'),
       ('Bảo', 'Xạ thủ', 'Elsu', 0xFFC0463E, 'cung')]


def _f(size, dam=True):
    return skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold() if dam else skia.FontStyle.Normal()), size)


def _chu(c, s, x, y, size, col=TRANG, dam=True, giua=False):
    f = _f(size, dam)
    c.drawString(s, x - (f.measureText(s) / 2 if giua else 0), y, f, to(col))


def bieu_tuong(c, kieu, x, y, r, col=TRANG):
    """biểu tượng tướng tự vẽ (không phải art game)."""
    w = net(r * 0.16, col); w.setStrokeCap(skia.Paint.kRound_Cap)
    if kieu == 'riu':
        c.drawLine(x - r * 0.5, y + r * 0.6, x + r * 0.3, y - r * 0.5, w)
        c.drawPath(poly([(x + r * 0.05, y - r * 0.6), (x + r * 0.65, y - r * 0.35), (x + r * 0.35, y + r * 0.1)]), to(col))
    elif kieu == 'set':
        c.drawPath(poly([(x + r * 0.15, y - r * 0.7), (x - r * 0.4, y + r * 0.1), (x, y + r * 0.1), (x - r * 0.15, y + r * 0.7),
                         (x + r * 0.45, y - r * 0.15), (x + r * 0.05, y - r * 0.15)]), to(col))
    elif kieu == 'tim':
        p = skia.Path(); p.moveTo(x, y + r * 0.6)
        p.cubicTo(x - r * 0.9, y, x - r * 0.4, y - r * 0.8, x, y - r * 0.25)
        p.cubicTo(x + r * 0.4, y - r * 0.8, x + r * 0.9, y, x, y + r * 0.6); c.drawPath(p, to(col))
    elif kieu == 'khien':
        p = skia.Path(); p.moveTo(x - r * 0.55, y - r * 0.55); p.lineTo(x + r * 0.55, y - r * 0.55)
        p.quadTo(x + r * 0.55, y + r * 0.3, x, y + r * 0.7); p.quadTo(x - r * 0.55, y + r * 0.3, x - r * 0.55, y - r * 0.55)
        c.drawPath(p, to(col))
    elif kieu == 'cung':
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 0.9, y - r * 0.7, x + r * 0.3, y + r * 0.7), -70, 140)
        c.drawPath(p, w)
        c.drawLine(x + r * 0.1, y - r * 0.66, x + r * 0.1, y + r * 0.66, net(r * 0.05, col))
        c.drawLine(x - r * 0.4, y, x + r * 0.7, y, w)
        c.drawPath(poly([(x + r * 0.75, y), (x + r * 0.5, y - r * 0.15), (x + r * 0.5, y + r * 0.15)]), to(col))


# 15 tướng trong lưới (tên tự đặt, trừ Elsu) – (tên, màu nền ô, màu tóc, kiểu tóc)
# 15 tướng trong lưới (đúng thứ tự màn hình mẫu); avatar lấy ở anh/tuong/<tên>.jpg (trang chủ Liên Quân)
LUOI = [('Liliana', 0xFF5FB58A, 0xFF2E2B2A, 'mu'), ('Lorion', 0xFF6E8BA8, 0xFF2E2B2A, 'mu'), ('Dirak', 0xFFE8913A, 0xFF2E2B2A, 'mu'), ('Krixi', 0xFFE58CB0, 0xFF2E2B2A, 'mu'), ('Tulen', 0xFF9AA8C4, 0xFF2E2B2A, 'mu'), ('Violet', 0xFFB0703E, 0xFF2E2B2A, 'mu'), ('Laville', 0xFF6FC3D8, 0xFF2E2B2A, 'mu'), ('Veres', 0xFFC0463E, 0xFF2E2B2A, 'mu'), ('Iggy', 0xFFE7B9C8, 0xFF2E2B2A, 'mu'), ('Raz', 0xFF8E6BB0, 0xFF2E2B2A, 'mu'), ('Omen', 0xFF7A8088, 0xFF2E2B2A, 'mu'), ('Maloch', 0xFF8E3B2A, 0xFF2E2B2A, 'mu'), ('Elsu', 0xFF4E6E4A, 0xFF2E2B2A, 'mu'), ('Hayate', 0xFF5A5E78, 0xFF2E2B2A, 'mu'), ('Kahlii', 0xFFD9A441, 0xFF2E2B2A, 'mu')]
CHON = {0: 9, 1: 4, 2: 3, 3: 10, 4: 12}        # Cu Raz · Tí Tulen · Mai Krixi · Tèo Omen · Bảo Elsu        # người chơi → ô tướng trong LUOI
NEN_TIM = 0xFF2B2C5A


def _mo(ten):
    f = os.path.join(DIR, 'anh', ten)
    return skia.Image.open(f) if os.path.exists(f) else None


_ELSU = _mo('elsu-splash.webp')          # ảnh Elsu người dùng đưa
_DEFEAT = _mo('defeat.webp')             # ảnh màn DEFEAT người dùng đưa
_AVATAR = {}


def avatar(ten):
    if ten not in _AVATAR:
        _AVATAR[ten] = _mo(os.path.join('tuong', ten + '.jpg'))
    return _AVATAR[ten]
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)


def _ve_anh(c, img, dst, tam=(0.33, 0.24), zoom=1.0):
    """vẽ ảnh phủ kín dst (kiểu cover), lấy tâm theo tỉ lệ tam của ảnh."""
    iw, ih = img.width(), img.height()
    k = max(dst.width() / iw, dst.height() / ih) * zoom
    sw, sh = dst.width() / k, dst.height() / k
    sx = min(max(iw * tam[0] - sw / 2, 0), iw - sw); sy = min(max(ih * tam[1] - sh / 2, 0), ih - sh)
    c.drawImageRect(img, skia.Rect.MakeXYWH(sx, sy, sw, sh), dst, LOC)


def chan_dung(c, x, y, s, nen, toc, kieu, ten=''):
    """chân dung tướng tự vẽ, đơn giản (không phải art game). Elsu dùng ảnh thật nếu có."""
    av = avatar(ten) if ten else None
    if av is not None:
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, s, s), s * 0.08, s * 0.08), True)
        c.drawImageRect(av, skia.Rect.MakeXYWH(x, y, s, s), LOC)
        c.restore(); return
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, s, s), s * 0.08, s * 0.08, to(nen))
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, s, s), s * 0.08, s * 0.08), True)
    cx = x + s / 2
    c.drawPath(oval(cx, y + s * 1.02, s * 0.42, s * 0.30), to(toc))                        # vai
    if kieu == 'mu_trum':                                                                  # mũ trùm (Elsu – xạ thủ)
        c.drawPath(oval(cx, y + s * 0.48, s * 0.34, s * 0.38), to(toc))
    c.drawPath(oval(cx, y + s * 0.52, s * 0.22, s * 0.25), to(0xFFF0C9A8))                # mặt
    c.drawPath(oval(cx, y + s * 0.52, s * 0.22, s * 0.25), net(2, NET))
    if kieu == 'dai':
        c.drawPath(oval(cx, y + s * 0.36, s * 0.27, s * 0.17), to(toc))
        for sx in (-1, 1):
            c.drawRect(skia.Rect.MakeXYWH(cx + sx * s * 0.22 - s * 0.06, y + s * 0.38, s * 0.12, s * 0.42), to(toc))
    elif kieu == 'nhon':
        c.drawPath(poly([(cx - s * 0.28, y + s * 0.45), (cx - s * 0.2, y + s * 0.12), (cx - s * 0.05, y + s * 0.28),
                         (cx + s * 0.08, y + s * 0.08), (cx + s * 0.16, y + s * 0.27), (cx + s * 0.3, y + s * 0.15),
                         (cx + s * 0.28, y + s * 0.45)]), to(toc))
    elif kieu in ('mu', 'mu_trum'):
        c.drawPath(oval(cx, y + s * 0.36, s * 0.26, s * 0.15), to(toc))
    elif kieu == 'tron':
        for sx in (-1, 1):
            c.drawCircle(cx + sx * s * 0.25, y + s * 0.30, s * 0.11, to(toc))
        c.drawPath(oval(cx, y + s * 0.36, s * 0.25, s * 0.14), to(toc))
    elif kieu == 'sung':
        c.drawPath(oval(cx, y + s * 0.36, s * 0.25, s * 0.14), to(toc))
        for sx in (-1, 1):
            c.drawPath(poly([(cx + sx * s * 0.12, y + s * 0.30), (cx + sx * s * 0.32, y + s * 0.06), (cx + sx * s * 0.22, y + s * 0.32)]), to(0xFFEDE3CF))
    for sx in (-1, 1):                                                                     # mắt
        c.drawCircle(cx + sx * s * 0.08, y + s * 0.53, s * 0.025, to(NET))
    c.restore()


def huy_hieu(c, x, y, r, col=0xFF3A3C70):
    c.drawCircle(x, y, r, to(col)); c.drawCircle(x, y, r, net(3, 0xFF6E70A8))
    c.drawPath(poly([(x - r * 0.45, y - r * 0.3), (x, y + r * 0.5), (x + r * 0.45, y - r * 0.3), (x, y - r * 0.05)]), to(0xFF8E90C8))


def _o_nguoi_choi(c, i, x, y, w, h, khoa, dang, soc):
    ten = DOI[i][0]
    sang = i == dang
    if sang:
        c.drawRect(skia.Rect.MakeXYWH(x - 20, y, w + 40, h), to(0xFF3E6FC4))
        _chu(c, '8', x + w + 40, y + h / 2 + 14, 36, 0xFF8FD3F0)
    cx, cy, r = x + h / 2, y + h / 2, h * 0.40
    if khoa:
        tn, nen, toc, kieu = LUOI[CHON[i]]
        c.save(); c.clipPath(oval(cx, cy, r, r), True)
        chan_dung(c, cx - r, cy - r, r * 2, nen, toc, kieu, tn); c.restore()
        c.drawCircle(cx, cy, r, net(3, DO if (soc and tn == 'Elsu') else 0xFF8E90C8))
    else:
        huy_hieu(c, cx, cy, r)
    _chu(c, ten, x + h + 12, y + h * 0.42, 24, 0xFFF2C14E)
    if khoa:
        tn = LUOI[CHON[i]][0]
        _chu(c, tn, x + h + 12, y + h * 0.78, 22, DO if (soc and tn == 'Elsu') else 0xFFCFD6E4)
    else:
        _chu(c, 'Tướng gần đây', x + h + 12, y + h * 0.78, 18, 0xFF9AA8C4, dam=False)


def _man_chon(c, st):
    c.drawRect(skia.Rect.MakeWH(SW, SH), to(NEN_TIM))
    c.drawRect(skia.Rect.MakeXYWH(SW * 0.62, 0, SW * 0.38, SH), to(0xFF3A2A5A))           # mảng tím đậm bên phải
    khoa, dang, soc = st.get('khoa', 0), st.get('dang', None), st.get('soc')
    # thanh trên: ô cấm + tiêu đề
    for j, x in enumerate([330, 380, 430, 850, 900, 950]):
        huy_hieu(c, x, 28, 18, 0xFF2A2A50)
    _chu(c, 'Chọn tướng', SW / 2, 40, 28, TRANG, giua=True)
    c.drawLine(40, 62, SW - 40, 62, net(2, 0xFF4A4C80))
    # cột người chơi (trái)
    for i in range(5):
        _o_nguoi_choi(c, i, 60, 80 + i * 92, 230, 80, i < khoa, dang, soc)
    # tab vai
    tabs = ['Tất cả', 'Đỡ đòn', 'Đấu sĩ', 'Sát thủ', 'Pháp sư', 'Xạ thủ', 'Trợ thủ']
    for j, t in enumerate(tabs):
        x = 380 + j * 82
        if j == 0:
            c.drawRect(skia.Rect.MakeXYWH(x - 8, 76, 78, 36), to(0xFF4A4C80))
        _chu(c, t, x, 102, 18, TRANG if j == 0 else 0xFF9AA8C4, dam=(j == 0))
    # lưới 5 x 3 chân dung
    s, gap = 92, 18
    for idx, (tn, nen, toc, kieu) in enumerate(LUOI):
        x = 380 + (idx % 5) * (s + gap); y = 125 + (idx // 5) * (s + 38)
        chan_dung(c, x, y, s, nen, toc, kieu, tn)
        da_chon = idx in [CHON[i] for i in range(min(khoa, 4))]
        elsu_do = soc and tn == 'Elsu'
        if da_chon:
            c.drawRoundRect(skia.Rect.MakeXYWH(x, y, s, s), 8, 8, to(0x99000000))
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, s, s), 8, 8,
                        net(6 if elsu_do or (dang == 4 and tn == 'Elsu') else 2,
                            DO if elsu_do else (VANG if (dang == 4 and tn == 'Elsu') else 0xFF4A4C80)))
        _chu(c, tn, x + s / 2, y + s + 24, 17, DO if elsu_do else 0xFFCFD6E4, dam=False, giua=True)
    # cột đối thủ (phải)
    for i in range(5):
        y = 80 + i * 92
        if i == 3:
            c.drawRect(skia.Rect.MakeXYWH(SW - 260, y, 260, 80), to(0xFF8E2E3E))
            _chu(c, '8', SW - 230, y + 54, 36, 0xFFFF8A8A)
        huy_hieu(c, SW - 90, y + 40, 32)
    # Bảo vừa khóa Elsu: ảnh tướng bung to giữa màn hình (như lúc khóa tướng trong game)
    if soc and _ELSU is not None and not st.get('nen_thoat'):
        o = skia.Rect.MakeXYWH(320, 70, SW - 600, SH - 150)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(o, 16, 16), True)
        _ve_anh(c, _ELSU, o, tam=(0.33, 0.30)); c.restore()
        c.drawRoundRect(o, 16, 16, net(6, DO))
        _chu(c, 'ELSU', o.left() + 30, o.bottom() - 30, 64, TRANG)
    # nút dưới
    for x, t in [(520, 'Muốn cấm'), (700, 'Muốn chọn')]:
        c.drawRect(skia.Rect.MakeXYWH(x - 75, SH - 62, 150, 40), to(0xFF4A4C80))
        _chu(c, t, x, SH - 33, 20, TRANG, giua=True)
    for j in range(5):
        c.drawCircle(SW - 300 + j * 60, SH - 40, 12, net(3, 0xFFCFD6E4))


def _man_thoat(c, st):
    _man_chon(c, dict(khoa=5, soc=True, nen_thoat=True))
    c.drawRect(skia.Rect.MakeWH(SW, SH), to(0xCC0F1626))
    n = st.get('thoat', 5)
    for i in range(n):
        ten = DOI[[3, 0, 2, 1, 4][i]][0]
        r = skia.Rect.MakeXYWH(SW / 2 - 330, 60 + i * 100, 660, 80)
        c.drawRoundRect(r, 16, 16, to(0xFF5A1E24)); c.drawRoundRect(r, 16, 16, net(4, DO))
        _chu(c, f'{ten} đã thoát trận', SW / 2, r.top() + 53, 34, TRANG, giua=True)


def _man_tran(c, st):
    """trong trận phút 6 – bản đồ tự vẽ đơn giản + HUD + bỏ phiếu đầu hàng."""
    c.drawRect(skia.Rect.MakeWH(SW, SH), to(0xFF4F7A45))
    for i in range(-3, 6):                                          # cỏ sọc
        c.drawLine(i * 260, SH, i * 260 + 500, 0, net(60, 0xFF557F4A))
    c.drawLine(-50, SH + 50, SW + 50, -50, net(120, 0xFF9C8460))     # đường giữa
    c.drawLine(-50, SH + 50, SW + 50, -50, net(6, 0xFF7E6A4C))
    for x, y, col in [(260, 470, 0xFF3E7CC4), (1010, 140, 0xFFC0463E)]:   # trụ
        c.drawRect(skia.Rect.MakeXYWH(x - 26, y - 90, 52, 90), to(0xFF8C93A0)); c.drawRect(skia.Rect.MakeXYWH(x - 26, y - 90, 52, 90), net(3, NET))
        c.drawCircle(x, y - 100, 22, to(col)); c.drawCircle(x, y - 100, 22, net(3, NET))
    # Elsu nằm sấp (dấu X đỏ) + đếm hồi sinh
    av = avatar('Elsu')
    EX, EY = 470, 470
    c.drawCircle(EX, EY, 46, to(0xFF2E2B2A))
    if av is not None:
        c.save(); c.clipPath(oval(EX, EY, 42, 42), True); c.drawImageRect(av, skia.Rect.MakeXYWH(EX - 42, EY - 42, 84, 84), LOC); c.restore()
    c.save(); c.clipPath(oval(EX, EY, 42, 42), True); c.drawRect(skia.Rect.MakeXYWH(EX - 42, EY - 42, 84, 84), to(0x99000000)); c.restore()
    _chu(c, '28', EX, EY + 15, 40, TRANG, giua=True)
    # minimap
    c.drawRect(skia.Rect.MakeXYWH(10, 10, 150, 150), to(0xFF2C3B2A)); c.drawRect(skia.Rect.MakeXYWH(10, 10, 150, 150), net(3, 0xFF9AA8C4))
    c.drawLine(15, 155, 155, 15, net(5, 0xFF9C8460))
    for x, y, col in [(40, 120, 0xFF3E7CC4), (60, 100, 0xFF3E7CC4), (120, 40, 0xFFC0463E), (100, 70, 0xFFC0463E), (90, 80, 0xFFC0463E)]:
        c.drawCircle(x, y, 6, to(col))
    # điểm số + giờ
    c.drawRoundRect(skia.Rect.MakeXYWH(SW / 2 - 150, 6, 300, 56), 12, 12, to(0xCC141D31))
    _chu(c, '2', SW / 2 - 90, 48, 36, 0xFF8FD3F0, giua=True)
    _chu(c, '06:00', SW / 2, 46, 28, TRANG, giua=True)
    _chu(c, '19', SW / 2 + 90, 48, 36, 0xFFFF8A8A, giua=True)
    # KDA Elsu
    c.drawRoundRect(skia.Rect.MakeXYWH(SW - 290, 6, 280, 56), 12, 12, to(0xCC141D31))
    _chu(c, 'KDA', SW - 270, 44, 22, 0xFF9AA8C4)
    _chu(c, '0 / 5 / 0', SW - 200, 46, 30, DO)
    # nút kỹ năng + cần điều khiển
    for x, y, r in [(SW - 110, SH - 100, 60), (SW - 230, SH - 60, 40), (SW - 220, SH - 170, 40), (SW - 120, SH - 230, 40)]:
        c.drawCircle(x, y, r, to(0x88FFFFFF)); c.drawCircle(x, y, r, net(3, 0xCCFFFFFF))
    c.drawCircle(150, SH - 120, 80, to(0x55FFFFFF)); c.drawCircle(150, SH - 120, 34, to(0xAAFFFFFF))
    # bỏ phiếu đầu hàng
    n = st.get('phieu', 5)
    o = skia.Rect.MakeXYWH(SW / 2 - 260, 140, 520, 240)
    c.drawRoundRect(o, 20, 20, to(0xEE1E2A44)); c.drawRoundRect(o, 20, 20, net(4, VANG))
    _chu(c, 'Đầu hàng?', SW / 2, 200, 40, TRANG, giua=True)
    for i in range(5):
        x = SW / 2 - 180 + i * 90
        c.drawCircle(x, 270, 30, to(0xFF3FAE6A if i < n else 0xFF4A5A7A)); c.drawCircle(x, 270, 30, net(3, 0xFF0F1626))
        if i < n:
            p = skia.Path(); p.moveTo(x - 13, 270); p.lineTo(x - 3, 281); p.lineTo(x + 15, 259)
            c.drawPath(p, net(6, TRANG))
    _chu(c, f'{n}/5 đồng ý', SW / 2, 350, 28, VANG, giua=True)


def _man_defeat(c, st):
    if _DEFEAT is not None:
        _ve_anh(c, _DEFEAT, skia.Rect.MakeWH(SW, SH), tam=(0.5, 0.16))
    else:
        c.drawRect(skia.Rect.MakeWH(SW, SH), to(0xFF2B2C5A))
        _chu(c, 'DEFEAT', SW / 2, SH / 2 + 40, 120, TRANG, giua=True)


def ve_dt_ngang(c, cx, cy, rong, st, da=0xFFE9B994, rung=0.0):
    k = rong / (SW + 140)
    cao = (SH + 60) * k
    x0, y0 = cx - rong / 2 + rung, cy - cao / 2
    L = 6
    for s in (-1, 1):                                         # hai bàn tay ôm hai đầu máy
        hx = cx + rung + s * rong * 0.50
        c.drawPath(oval(hx, cy + cao * 0.30, rong * 0.08, cao * 0.36), to(da))
        c.drawPath(oval(hx, cy + cao * 0.30, rong * 0.08, cao * 0.36), net(L, NET))
    than = skia.Rect.MakeXYWH(x0, y0, rong, cao)
    c.drawRoundRect(than, 60 * k, 60 * k, to(0xFF2C3440)); c.drawRoundRect(than, 60 * k, 60 * k, net(L, NET))
    c.save(); c.translate(x0 + 70 * k, y0 + 30 * k); c.scale(k, k)
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(SW, SH), 26, 26), doAntiAlias=True)
    dict(thoat=_man_thoat, tran=_man_tran, defeat=_man_defeat).get(st.get('man'), _man_chon)(c, st)
    c.restore()
    for s in (-1, 1):                                         # ngón cái hai bên
        tx = cx + rung + s * rong * 0.475
        c.drawPath(oval(tx, cy + cao * 0.22, rong * 0.03, cao * 0.11), to(da))
        c.drawPath(oval(tx, cy + cao * 0.22, rong * 0.03, cao * 0.11), net(L, NET))


def main():
    W, H = 2800, 1500
    s = skia.Surface(W, H); cv = s.getCanvas(); cv.clear(0xFFEFE6D6)
    ve_dt_ngang(cv, 700, 380, 1300, dict(khoa=4, dang=4))
    ve_dt_ngang(cv, 2100, 380, 1300, dict(khoa=5, soc=True))
    ve_dt_ngang(cv, 700, 1100, 1300, dict(man='tran', phieu=5))
    ve_dt_ngang(cv, 2100, 1100, 1300, dict(man='defeat'))
    s.makeImageSnapshot().save(os.path.join(DIR, 'bang-game.png'), skia.kPNG)
    print('bang-game')


if __name__ == '__main__':
    main()
