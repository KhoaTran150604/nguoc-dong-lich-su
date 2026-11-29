"""Nền NHÀ CHÚ SÁU – ĐÁM GIỖ (miền Tây), vẽ bằng code, phẳng + viền nâu, khớp nhân vật.
Vẽ KHỔ RỘNG 3240×1920 để cắt dọc 9:16 (Short) hoặc ngang 16:9 (video dài) và lia máy được.

Cảnh dùng lại được:
    ve_san_rap(c, gio=True)   – sân trước nhà chú Sáu: tiệm sửa xe + rạp đám + bàn tiệc
                                (gio=False → bỏ rạp + bàn tiệc = sân nhà ngày thường)
    ve_ban_tho(c, gio=True)   – gian nhà trong: bàn thờ ông cố + tủ có cục modem wifi
    python dam_gio.py         → san-rap.png, ban-tho.png (+ bản không đám)
"""
import math, os, random, sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, poly, oval, toi  # noqa: E402

W, H = 3240, 1920
VN = 0xFF4A3628          # viền nền (nâu nhạt hơn viền nhân vật để nhân vật nổi lên)
LN = 4.0
TEN_ONG_CO = 'NGUYỄN VĂN PHÁT'


def k(c, path, col, w=LN, corner=0):
    c.drawPath(path, to(col, corner)); c.drawPath(path, net(w, VN, corner))


def hcn(x, y, w, h, r=0):
    p = skia.Path()
    if r:
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r))
    else:
        p.addRect(skia.Rect.MakeXYWH(x, y, w, h))
    return p


def chu(c, s, x, y, size, col, dam=True, giua=True, font='Segoe UI'):
    f = skia.Font(skia.Typeface(font, skia.FontStyle.Bold() if dam else skia.FontStyle.Normal()), size)
    w = f.measureText(s)
    c.drawString(s, x - (w / 2 if giua else 0), y, f, to(col))
    return w


# ============================================================== chi tiết dùng chung
def cay_dua(c, x, y, cao, nghieng=0.0, mau=0xFF6E9B5C):
    """cây dừa: thân cong + tàu lá."""
    top = (x + nghieng * cao, y - cao)
    p = skia.Path(); p.moveTo(x, y); p.quadTo(x + nghieng * cao * 0.2, y - cao * 0.5, *top)
    c.drawPath(p, net(cao * 0.06 + 2 * LN, VN)); c.drawPath(p, net(cao * 0.06, 0xFF9C7A55))
    for i in range(6):
        yy = y - cao * (0.15 + i * 0.13)
        xx = x + nghieng * cao * (0.15 + i * 0.13) ** 1.6
        c.drawLine(xx - cao * 0.025, yy, xx + cao * 0.025, yy - 4, net(2.5, 0xFF7A5C3E))
    for g in range(9):
        a = math.radians(-180 + g * 22 + 5)
        dai = cao * 0.42
        e = (top[0] + math.cos(a) * dai, top[1] + math.sin(a) * dai * 0.55 + dai * 0.35)
        m = (top[0] + math.cos(a) * dai * 0.5, top[1] + math.sin(a) * dai * 0.5 - dai * 0.12)
        la = skia.Path(); la.moveTo(*top); la.quadTo(m[0], m[1] - cao * 0.04, *e); la.quadTo(m[0], m[1] + cao * 0.05, *top); la.close()
        k(c, la, mau if g % 2 else toi(mau, 0.88), w=3)
    for s in (-1, 1):   # chùm trái
        c.drawCircle(top[0] + s * cao * 0.03, top[1] + cao * 0.04, cao * 0.03, to(0xFF8CA24A))
        c.drawCircle(top[0] + s * cao * 0.03, top[1] + cao * 0.04, cao * 0.03, net(2.5, VN))


def cay_chuoi(c, x, y, cao):
    c.drawLine(x, y, x, y - cao * 0.55, net(cao * 0.09 + 2 * LN, VN)); c.drawLine(x, y, x, y - cao * 0.55, net(cao * 0.09, 0xFF9DB56A))
    for g, (dx, dy, sx) in enumerate([(-0.45, -0.95, -1), (0.48, -0.90, 1), (-0.30, -1.08, -1), (0.32, -1.05, 1), (0.05, -1.12, 1)]):
        b = (x, y - cao * 0.5)
        e = (x + dx * cao, y + dy * cao * 0.75)
        la = skia.Path(); la.moveTo(*b)
        la.quadTo(x + dx * cao * 0.3, y + dy * cao * 0.95, *e)
        la.quadTo(x + dx * cao * 0.7, y + dy * cao * 0.55, *b); la.close()
        k(c, la, 0xFF7FAE5A if g % 2 else 0xFF6C9C4E, w=3)
        c.drawLine(b[0], b[1], e[0], e[1], net(2, toi(0xFF6C9C4E, 0.75)))


def ghe_nhua(c, x, y, s=1.0, mau=0xFFD2443A, quay=1):
    """ghế nhựa đỏ (nhìn chéo)."""
    w, h = 70 * s, 120 * s
    lung = hcn(x - w / 2, y - h, w, h * 0.55, 10 * s)
    k(c, lung, mau, w=3)
    for i in range(3):
        c.drawLine(x - w * 0.3 + i * w * 0.3, y - h + 12 * s, x - w * 0.3 + i * w * 0.3, y - h * 0.5 - 6 * s, net(4 * s, toi(mau, 0.75)))
    k(c, hcn(x - w * 0.6, y - h * 0.48, w * 1.2, 16 * s, 6 * s), toi(mau, 1.08), w=3)
    for dx in (-0.5, 0.5):
        c.drawLine(x + dx * w, y - h * 0.40, x + dx * w * 1.15, y, net(9 * s + 6, VN)); c.drawLine(x + dx * w, y - h * 0.40, x + dx * w * 1.15, y, net(9 * s, mau))


def ban_tron(c, x, y, r, mon=True, rnd=None, lon='hai'):
    """bàn inox tròn + mâm cỗ."""
    rnd = rnd or random.Random(int(x))
    for dx in (-0.55, 0.0, 0.55):
        c.drawLine(x + dx * r, y, x + dx * r * 0.9, y + r * 0.55, net(8 + 2 * LN, VN)); c.drawLine(x + dx * r, y, x + dx * r * 0.9, y + r * 0.55, net(8, 0xFFB9C0C4))
    mat = oval(x, y, r, r * 0.30)
    k(c, mat, 0xFFD5DADD)
    c.drawPath(oval(x - r * 0.25, y - r * 0.06, r * 0.45, r * 0.08), to(0xFFE9EDEF))
    if not mon:
        return
    # dĩa thức ăn + chén + lon nước
    mons = [(0xFFB5542F, 0xFF8A3B22), (0xFF7FB05A, 0xFFE5C06A), (0xFFE8A15A, 0xFFF3D9A3), (0xFFD9473C, 0xFF7FB05A)]
    for i, (a1, a2) in enumerate(mons):
        ang = i * math.pi / 2 + 0.4
        dx, dy = math.cos(ang) * r * 0.45, math.sin(ang) * r * 0.12
        k(c, oval(x + dx, y + dy, r * 0.20, r * 0.065), 0xFFF7F4EC, w=2.5)
        c.drawPath(oval(x + dx, y + dy - r * 0.012, r * 0.13, r * 0.04), to(a1))
        for j in range(3):
            c.drawCircle(x + dx + rnd.uniform(-r * 0.08, r * 0.08), y + dy - r * 0.015 + rnd.uniform(-4, 3), r * 0.018, to(a2))
    k(c, oval(x, y - r * 0.02, r * 0.17, r * 0.06), 0xFFF2E6C8, w=2.5)     # nồi lẩu ở giữa
    c.drawPath(oval(x, y - r * 0.03, r * 0.12, r * 0.035), to(0xFFD9733A))
    # lon nước đứng sát mép bàn hai bên, chỗ trống ngoài vòng dĩa (dĩa chiếm |x| <= 0.61r)
    vt = {'trai': [(-0.86, 0.03, 'sting'), (-0.72, 0.15, 'coca')],
          'phai': [(0.86, -0.01, 'coca'), (0.72, 0.13, 'sting')]}
    if lon == 'bia':                                   # bàn hội nhậu: toàn lon bia Tiger
        vt = {'trai': [(-0.88, 0.01, 'tiger'), (-0.75, 0.15, 'tiger')], 'phai': [(0.88, -0.01, 'tiger'), (0.75, 0.14, 'tiger')]}
    for ben in (('trai', 'phai') if lon in ('hai', 'bia') else (lon,)):
        for fx, fy, loai in vt[ben]:
            lon_nuoc(c, x + fx * r, y + fy * r, max(0.8, r / 260), loai)


def thung_bia(c, x, y, s=1.0):
    """thùng bia Tiger 24 lon đặt dưới gầm bàn (đáy giữa tại x, y). Hộp xanh nhạt, mặt hông sẫm hơn, cọp + chữ cam."""
    w, h, d = 260 * s, 150 * s, 60 * s
    tr = [(x - w / 2, y - h), (x - w / 2 + d, y - h - d * 0.5), (x + w / 2 + d, y - h - d * 0.5), (x + w / 2, y - h)]
    k(c, poly(tr), 0xFFEEF5FA, w=3)                                                         # nắp thùng
    k(c, poly([(x + w / 2, y - h), (x + w / 2 + d, y - h - d * 0.5), (x + w / 2 + d, y - d * 0.5), (x + w / 2, y)]), 0xFFB5CFE3, w=3)
    k(c, hcn(x - w / 2, y - h, w, h, 4), 0xFFD7E8F4, w=3)                                    # mặt trước
    # đầu cọp cách điệu bên trái: tai, mặt cam, sọc xanh, mõm trắng, mắt
    hx, hy, R = x - w * 0.29, y - h * 0.50, 40 * s
    for sx in (-1, 1):
        k(c, poly([(hx + sx * R * 0.85, hy - R * 0.45), (hx + sx * R * 0.80, hy - R * 1.05), (hx + sx * R * 0.30, hy - R * 0.85)]), 0xFFF2A65A, w=2.5)
    k(c, oval(hx, hy, R, R * 0.92), 0xFFF2A65A, w=2.5)
    for sx in (-1, 1):
        for i in range(3):
            yy = hy - R * 0.35 + i * R * 0.30
            c.drawPath(poly([(hx + sx * R * 0.98, yy), (hx + sx * R * 0.45, yy - 4 * s), (hx + sx * R * 0.55, yy + 5 * s)]), to(0xFF1F4FA0))
    c.drawPath(poly([(hx - 6 * s, hy - R * 0.9), (hx + 6 * s, hy - R * 0.9), (hx, hy - R * 0.45)]), to(0xFF1F4FA0))
    k(c, oval(hx, hy + R * 0.42, R * 0.48, R * 0.32), 0xFFFDFBF4, w=2)
    c.drawCircle(hx, hy + R * 0.24, 5 * s, to(0xFF1F2A44))
    for sx in (-1, 1):
        c.drawCircle(hx + sx * R * 0.38, hy - R * 0.12, 5 * s, to(0xFF1F2A44))
    chu(c, 'Tiger', x + w * 0.14, y - h * 0.60, 30 * s, 0xFFF08A1C)
    chu(c, 'COOL PACK', x + w * 0.14, y - h * 0.30, 19 * s, 0xFF1F4FA0)
    k(c, hcn(x + w * 0.30, y - h * 0.20, 50 * s, 22 * s, 4), 0xFF1F4FA0, w=2)
    chu(c, '24', x + w * 0.30 + 25 * s, y - h * 0.20 + 16 * s, 15 * s, 0xFFFFFFFF)


def lon_nuoc(c, x, y, s, loai='coca'):
    """nước ngọt đứng (đáy tại y). loai: 'sting' = chai nhựa đỏ nắp đỏ sậm | 'coca' = lon đỏ chữ trắng + sóng trắng."""
    if loai == 'sting':
        w, h = 24 * s, 66 * s
        than = skia.Path()                                   # thân chai: vai thon lên cổ, đáy hơi loe
        than.moveTo(x - w * 0.22, y - h * 0.86)
        than.lineTo(x - w * 0.22, y - h * 0.80); than.quadTo(x - w / 2, y - h * 0.74, x - w / 2, y - h * 0.58)
        than.lineTo(x - w / 2, y - h * 0.06); than.quadTo(x - w / 2, y, x - w * 0.36, y)
        than.lineTo(x + w * 0.36, y); than.quadTo(x + w / 2, y, x + w / 2, y - h * 0.06)
        than.lineTo(x + w / 2, y - h * 0.58); than.quadTo(x + w / 2, y - h * 0.74, x + w * 0.22, y - h * 0.80)
        than.lineTo(x + w * 0.22, y - h * 0.86); than.close()
        k(c, than, 0xFFD7261E, w=2.5)
        c.drawRect(skia.Rect.MakeLTRB(x - w / 2 + 2, y - h * 0.50, x + w / 2 - 2, y - h * 0.16), to(0xFFB01812))   # nhãn
        chu(c, 'STING', x, y - h * 0.29, 8 * s, 0xFFFFFFFF)
        c.drawLine(x - w * 0.3, y - h * 0.40, x + w * 0.3, y - h * 0.40, net(1.5 * s, 0xFFF2C14E))
        k(c, hcn(x - w * 0.27, y - h, w * 0.54, h * 0.15, 2 * s), 0xFF9E1B14, w=2.5)                           # nắp
        return
    if loai == 'tiger':                                # lon bia Tiger: bạc, sọc cọp xanh, chữ cam
        w, h = 24 * s, 46 * s
        k(c, hcn(x - w / 2, y - h, w, h, 4 * s), 0xFFE3E8ED, w=2.5)
        c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 2, y - h + 2, w - 4, 5 * s), to(0xFFB7C0C8))       # nắp nhôm
        c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 2, y - h + 7 * s, w - 4, 4 * s), to(0xFF1F4FA0))   # viền xanh
        for i in range(3):                                                                           # sọc cọp
            yy = y - h * (0.70 - i * 0.09)
            c.drawPath(poly([(x - w * 0.42, yy), (x + w * 0.05, yy - 3 * s), (x - w * 0.10, yy + 2.5 * s)]), to(0xFF1F4FA0))
        chu(c, 'Tiger', x, y - h * 0.30, 8.5 * s, 0xFFF08A1C)
        c.drawLine(x - w * 0.4, y - h * 0.14, x + w * 0.4, y - h * 0.20, net(2 * s, 0xFF1F4FA0))
        return
    w, h = 22 * s, 42 * s
    than = hcn(x - w / 2, y - h, w, h, 4 * s)
    k(c, than, 0xFFD32F2F, w=2.5)
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 2, y - h + 2, w - 4, 6 * s), to(0xFFCFD6D9))       # nắp nhôm
    p = skia.Path(); p.moveTo(x - w / 2, y - h * 0.30); p.quadTo(x, y - h * 0.45, x + w / 2, y - h * 0.25)
    c.drawPath(p, net(3 * s, 0xFFFFFFFF))
    chu(c, 'Coca', x, y - h * 0.50, 9 * s, 0xFFFFFFFF)


def bong_den(c, x0, x1, y, vong=40, n=10):
    p = skia.Path(); p.moveTo(x0, y); p.quadTo((x0 + x1) / 2, y + vong * 2, x1, y)
    c.drawPath(p, net(3, VN))
    for i in range(1, n):
        t = i / n
        bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1
        by = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + vong * 2) + t * t * y
        mau = [0xFFF6D25A, 0xFFF08A5D, 0xFF8FD3F0, 0xFFA8E07A][i % 4]
        k(c, oval(bx, by + 16, 11, 15), mau, w=2.5)


def _banh(c, cx, cy, R, kieu='nan'):
    """bánh xe: lốp đen, vành bạc nan hoa (Wave) hoặc mâm đúc 5 chấu tối (Air Blade)."""
    k(c, oval(cx, cy, R, R), 0xFF2E2B2A, w=3)
    if kieu == 'nan':
        k(c, oval(cx, cy, R * 0.80, R * 0.80), 0xFFB9C0C4, w=2.5)
        c.drawPath(oval(cx, cy, R * 0.70, R * 0.70), to(0xFFE9E2D2))
        for i in range(12):
            an = i * math.pi / 6
            c.drawLine(cx, cy, cx + math.cos(an) * R * 0.70, cy + math.sin(an) * R * 0.70, net(1.8, 0xFF8C93A0))
        k(c, oval(cx, cy, R * 0.22, R * 0.22), 0xFFB9C0C4, w=2.5)
    else:
        k(c, oval(cx, cy, R * 0.80, R * 0.80), 0xFF3A3A3E, w=2.5)
        for i in range(5):
            an = i * 2 * math.pi / 5 - math.pi / 2
            c.drawLine(cx, cy, cx + math.cos(an) * R * 0.74, cy + math.sin(an) * R * 0.74, net(R * 0.16, 0xFF1F1F22))
        c.drawPath(oval(cx, cy, R * 0.55, R * 0.55), net(R * 0.06, 0xFF55565C))
        k(c, oval(cx, cy, R * 0.18, R * 0.18), 0xFF8C93A0, w=2)


def _ong(c, p0, p1, w, col):
    c.drawLine(*p0, *p1, net(w + 4, VN)); c.drawLine(*p0, *p1, net(w, col))


def xe_wave(c, x, y, s=1.0, mau=0xFFE5532D, mau2=0xFFF2A33A):
    """xe số kiểu Wave (đầu xe quay phải): yếm trắng kem, dè + ốp đỏ cam, yên dài đen, nan hoa, máy bạc."""
    def P(px, py):
        return (x + px * s, y + py * s)
    R = 46 * s
    rx, fx, wy = -100, 105, -46
    k(c, poly([P(rx, wy - 6), P(-20, wy - 20), P(-10, wy - 4), P(rx + 5, wy + 10)]), 0xFF2E2B2A, w=3)          # gắp sau
    _banh(c, *P(rx, wy), R, 'nan'); _banh(c, *P(fx, wy), R, 'nan')
    k(c, poly([P(-55, -78), P(15, -80), P(28, -52), P(5, -30), P(-50, -32)]), 0xFFCFD6D9, w=3, corner=10)   # lốc máy
    k(c, oval(*P(-15, -54), 15 * s, 15 * s), 0xFFB9C0C4, w=2.5)
    _ong(c, P(-50, -30), P(-150, -48), 8 * s, 0xFF8C93A0)                                                    # ống pô
    _ong(c, P(-88, -52), P(-72, -112), 9 * s, 0xFF2E2B2A)                                                    # phuộc sau
    for i in range(5):
        c.drawLine(*P(-92 + i * 3.4, -62 - i * 10), *P(-78 + i * 3.4, -65 - i * 10), net(3 * s, 0xFFD9D3C4))
    than = skia.Path(); than.moveTo(*P(-152, -114)); than.quadTo(*P(-150, -88), *P(-110, -82))      # ốp thân sau
    than.lineTo(*P(-20, -84)); than.lineTo(*P(5, -118)); than.lineTo(*P(-140, -128)); than.close()
    k(c, than, mau, w=3)
    c.drawPath(poly([P(-120, -102), P(-20, -102), P(-27, -94), P(-118, -94)]), to(mau2))
    chu(c, 'Wave', *P(-70, -106), 17 * s, 0xFFFFFFFF)
    k(c, hcn(*P(-148, -144), 152 * s, 22 * s, 11 * s), 0xFF2E2B2A, w=3)                                     # yên dài
    _ong(c, P(-158, -126), P(-118, -134), 5 * s, 0xFFB9C0C4)                                                 # tay dắt sau
    c.drawLine(*P(8, -40), *P(-45, -40), net(10 * s, 0xFF3A3A3E))                                            # sàn để chân
    yem = skia.Path(); yem.moveTo(*P(60, -172)); yem.quadTo(*P(40, -120), *P(18, -90))               # yếm trắng kem
    yem.quadTo(*P(4, -62), *P(16, -36)); yem.lineTo(*P(48, -36)); yem.quadTo(*P(40, -70), *P(70, -112))
    yem.quadTo(*P(92, -140), *P(88, -168)); yem.close()
    k(c, yem, 0xFFF3EAD2, w=3)
    _ong(c, P(fx, wy), P(84, -166), 9 * s, 0xFFB9C0C4)                                                       # phuộc trước
    de = skia.Path(); de.moveTo(*P(fx - 52, wy - 4)); de.quadTo(*P(fx - 40, wy - 60), *P(fx + 8, wy - 58))
    de.quadTo(*P(fx + 46, wy - 52), *P(fx + 54, wy - 18)); de.lineTo(*P(fx + 38, wy - 20))
    de.quadTo(*P(fx + 22, wy - 44), *P(fx - 4, wy - 44)); de.quadTo(*P(fx - 30, wy - 42), *P(fx - 38, wy - 4)); de.close()
    k(c, de, mau, w=3)                                                                                        # dè trước
    dau = skia.Path(); dau.moveTo(*P(54, -176)); dau.quadTo(*P(85, -206), *P(120, -192))             # ốp đầu đèn
    dau.quadTo(*P(134, -174), *P(118, -160)); dau.lineTo(*P(68, -160)); dau.close()
    k(c, dau, mau, w=3)
    k(c, oval(*P(117, -179), 14 * s, 11 * s), 0xFFF6E7A0, w=2.5)
    k(c, oval(*P(92, -192), 10 * s, 6 * s), mau2, w=2)
    _ong(c, P(55, -197), P(116, -205), 8 * s, 0xFF2E2B2A)                                                    # ghi đông
    for mx, my in ((62, -198), (102, -203)):
        c.drawLine(*P(mx, my), *P(mx - 8, my - 42), net(3.5 * s, 0xFF2E2B2A))
        k(c, oval(*P(mx - 10, my - 50), 10 * s, 8 * s), 0xFF2E2B2A, w=2)


def xe_airblade(c, x, y, s=1.0, mau=0xFFB3202E):
    """xe tay ga kiểu Air Blade (đầu xe quay phải): thân liền đỏ đô góc cạnh, sàn phẳng, mâm đúc đen."""
    def P(px, py):
        return (x + px * s, y + py * s)
    R = 44 * s
    rx, fx, wy = -105, 100, -44
    k(c, poly([P(-128, -72), P(-30, -74), P(-20, -50), P(-60, -30), P(-112, -32)]), 0xFF2E2B2A, w=3, corner=8)   # cụm máy
    for i in range(3):
        c.drawLine(*P(-95 + i * 18, -66), *P(-90 + i * 18, -40), net(3 * s, 0xFF55565C))
    _banh(c, *P(rx, wy), R, 'duc'); _banh(c, *P(fx, wy), R, 'duc')
    _ong(c, P(-132, -60), P(-118, -112), 10 * s, 0xFF2E2B2A)                                                 # phuộc sau
    than = skia.Path(); than.moveTo(*P(-180, -130)); than.lineTo(*P(-152, -112))                      # thân sau
    than.quadTo(*P(-120, -84), *P(-70, -78)); than.lineTo(*P(-24, -68)); than.lineTo(*P(-14, -114))
    than.lineTo(*P(-150, -140)); than.close()
    k(c, than, mau, w=3)
    c.drawPath(poly([P(-92, -86), P(-30, -78), P(-38, -94), P(-76, -98)]), to(0xFF9AA3AB))                 # nẹp bạc
    chu(c, 'AIR BLADE', *P(-104, -114), 11 * s, 0xFFF3E9EC)
    k(c, poly([P(-182, -132), P(-164, -128), P(-166, -120), P(-184, -124)]), 0xFFE84A5F, w=2)                 # đèn hậu
    yen = skia.Path(); yen.moveTo(*P(-168, -138)); yen.quadTo(*P(-120, -152), *P(-60, -148))          # yên dốc
    yen.quadTo(*P(-24, -150), *P(-14, -128)); yen.lineTo(*P(-152, -134)); yen.close()
    k(c, yen, 0xFF2E2B2A, w=3)
    k(c, poly([P(-28, -68), P(50, -68), P(54, -50), P(-24, -48)]), 0xFF3A3A3E, w=3)                          # sàn phẳng
    _ong(c, P(fx, wy), P(92, -112), 9 * s, 0xFF2E2B2A)                                                       # phuộc trước
    yem = skia.Path(); yem.moveTo(*P(50, -68)); yem.lineTo(*P(30, -122)); yem.quadTo(*P(42, -172), *P(70, -194))
    yem.lineTo(*P(98, -188)); yem.quadTo(*P(102, -142), *P(120, -114)); yem.lineTo(*P(84, -94)); yem.close()
    k(c, yem, mau, w=3)                                                                                       # yếm trước
    c.drawPath(poly([P(40, -128), P(66, -172), P(73, -152), P(53, -114)]), to(0xFF2E2B2A))                    # khe gió
    chu(c, '125', *P(86, -142), 11 * s, 0xFFF3E9EC)
    de = skia.Path(); de.moveTo(*P(fx - 42, wy - 30)); de.quadTo(*P(fx - 10, wy - 60), *P(fx + 36, wy - 40))
    de.lineTo(*P(fx + 26, wy - 30)); de.quadTo(*P(fx - 6, wy - 46), *P(fx - 32, wy - 24)); de.close()
    k(c, de, mau, w=2.5)                                                                                      # dè trước
    k(c, poly([P(62, -198), P(106, -206), P(114, -190), P(80, -184)]), mau, w=3)                              # đầu xe
    k(c, poly([P(100, -201), P(118, -198), P(114, -190), P(102, -192)]), 0xFFF6E7A0, w=2)
    _ong(c, P(58, -208), P(108, -214), 8 * s, 0xFF2E2B2A)                                                    # ghi đông
    c.drawLine(*P(70, -210), *P(64, -250), net(3.5 * s, 0xFF2E2B2A))
    k(c, oval(*P(62, -258), 11 * s, 8 * s), 0xFF2E2B2A, w=2)


def xe_may(c, x, y, s=1.0, mau=None, loai='wave'):
    (xe_airblade if loai == 'airblade' else xe_wave)(c, x, y, s)


def chau_kieng(c, x, y, s=1.0):
    k(c, poly([(x - 50 * s, y - 70 * s), (x + 50 * s, y - 70 * s), (x + 38 * s, y), (x - 38 * s, y)]), 0xFFB86A45, w=3)
    c.drawLine(x - 50 * s, y - 58 * s, x + 50 * s, y - 58 * s, net(3, VN))
    for i, (dx, dy, r) in enumerate([(-25, -120, 45), (25, -135, 48), (0, -170, 42), (-40, -150, 30), (42, -105, 30)]):
        k(c, oval(x + dx * s, y + dy * s, r * s, r * s * 0.8), [0xFF6C9C4E, 0xFF7FAE5A][i % 2], w=3)
    for i in range(5):   # bông vạn thọ
        c.drawCircle(x + (-35 + i * 18) * s, y + (-140 + (i % 2) * 25) * s, 9 * s, to(0xFFF0A230))


# ============================================================== CẢNH 1: SÂN RẠP
def ve_san_rap(c, gio=True, seed=7):
    rnd = random.Random(seed)
    GROUND = 1180
    # trời chiều phẳng + mặt trời + mây
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, GROUND), to(0xFFF6E2BC))
    c.drawCircle(2760, 230, 95, to(0xFFFBD58A))
    for (x, y, s) in [(420, 210, 1.0), (1500, 140, 0.8), (2250, 300, 1.1)]:
        m = skia.Path()
        for dx, dy, r in [(0, 0, 60), (70, -25, 70), (150, 0, 55), (75, 15, 60)]:
            m.addCircle(x + dx * s, y + dy * s, r * s)
        c.drawPath(m, to(0xFFFDF4E2))
    # hàng cây xa
    for i in range(16):
        x = i * 220 + rnd.uniform(-40, 40)
        c.drawPath(oval(x, GROUND - 190, 170, 120), to(0xFFA9C08F))
    for x, h_, ng in [(160, 760, 0.08), (2980, 820, -0.10), (3150, 640, -0.05), (380, 620, 0.12)]:
        cay_dua(c, x, GROUND - 60, h_, ng, 0xFF85AD6B)
    # nhà hàng xóm xa (trái, phải)
    for x0, w_, mau in [(-60, 520, 0xFFE9D2A8), (2780, 520, 0xFFE4C9A6)]:
        k(c, hcn(x0, GROUND - 360, w_, 360), mau)
        k(c, poly([(x0 - 30, GROUND - 360), (x0 + w_ / 2, GROUND - 520), (x0 + w_ + 30, GROUND - 360)]), 0xFF9AA6A8)
        k(c, hcn(x0 + 160, GROUND - 230, 120, 230), 0xFF8E6A52)

    # ---------------- NHÀ CHÚ SÁU
    NX0, NX1, NTOP = 640, 2740, 470
    k(c, poly([(NX0 - 80, NTOP + 40), ((NX0 + NX1) / 2, NTOP - 210), (NX1 + 80, NTOP + 40)]), 0xFFB4513E)   # mái
    for i in range(30):
        x = NX0 - 60 + i * 75
        c.drawLine(x, NTOP + 30, (NX0 + NX1) / 2 + (x - (NX0 + NX1) / 2) * 0.05, NTOP - 190, net(2.5, toi(0xFFB4513E, 0.8)))
    k(c, hcn(NX0, NTOP + 40, NX1 - NX0, GROUND - NTOP - 40), 0xFFF1D58E)                               # tường
    k(c, hcn(NX0, GROUND - 70, NX1 - NX0, 70), 0xFFC9A66A)                                                # chân tường
    # tiệm sửa xe (trái): bảng hiệu + cửa cuốn mở + lốp xe
    k(c, hcn(NX0 + 40, NTOP + 80, 640, 150, 10), 0xFFFDFBF4)
    chu(c, 'SỬA XE SÁU NHỎ', NX0 + 360, NTOP + 165, 74, 0xFFC0392B)
    chu(c, 'VÁ VỎ • THAY NHỚT • RỬA XE', NX0 + 360, NTOP + 210, 32, 0xFF2D5D9B)
    k(c, hcn(NX0 + 70, NTOP + 270, 580, GROUND - NTOP - 340), 0xFF5E4A3E)                                # lòng tiệm tối
    for i in range(12):
        c.drawLine(NX0 + 70, NTOP + 270 + i * 8, NX0 + 650, NTOP + 270 + i * 8, net(2, 0xFF9AA2A6))       # cửa cuốn kéo lên
    k(c, hcn(NX0 + 70, NTOP + 270, 580, 96), 0xFFB9C0C4)
    for i in range(12):
        c.drawLine(NX0 + 70, NTOP + 278 + i * 8, NX0 + 650, NTOP + 278 + i * 8, net(2, 0xFF8E979C))
    for j in range(4):   # chồng lốp xe
        k(c, oval(NX0 + 170, GROUND - 100 - j * 52, 95, 30), 0xFF2E2B2A)
        c.drawPath(oval(NX0 + 170, GROUND - 100 - j * 52, 50, 14), to(0xFF4A4644))
    k(c, hcn(NX0 + 330, GROUND - 210, 80, 140, 8), 0xFFC0392B)                                         # thùng nhớt
    chu(c, 'NHỚT', NX0 + 370, GROUND - 130, 26, 0xFFFDF4E2)
    k(c, hcn(NX0 + 470, GROUND - 260, 26, 190), 0xFF7A8A92)                                            # bơm hơi
    k(c, oval(NX0 + 483, GROUND - 265, 30, 30), 0xFFE8B83A)
    # gian giữa: cửa sắt xếp mở, thấy bàn thờ trong nhà
    gx0, gx1 = 1420, 2020
    k(c, hcn(gx0, NTOP + 200, gx1 - gx0, GROUND - NTOP - 270), 0xFF6B4F3F)
    k(c, hcn(gx0 + 150, NTOP + 330, 300, 230), 0xFF8E3B2A)                                              # bàn thờ thấp thoáng
    k(c, hcn(gx0 + 255, NTOP + 260, 90, 110, 4), 0xFFE8C46A)
    c.drawPath(oval(gx0 + 300, NTOP + 305, 28, 34), to(0xFF9A928A))
    for dx in (175, 425):
        k(c, hcn(gx0 + dx - 8, NTOP + 300, 16, 40, 3), 0xFFD9473C)
    for x in (gx0, gx1 - 80):    # cánh cửa sắt xếp gấp hai bên
        k(c, hcn(x, NTOP + 200, 80, GROUND - NTOP - 270), 0xFF4E8C86)
        for i in range(5):
            c.drawLine(x + 8 + i * 16, NTOP + 205, x + 8 + i * 16, GROUND - 75, net(3, toi(0xFF4E8C86, 0.7)))
    # cửa sổ song sắt (phải)
    for wx in (2140, 2440):
        k(c, hcn(wx, NTOP + 260, 200, 220), 0xFF9CC9D4)
        for i in range(1, 5):
            c.drawLine(wx + i * 40, NTOP + 260, wx + i * 40, NTOP + 480, net(5, 0xFF4E8C86))
        k(c, hcn(wx - 15, NTOP + 480, 230, 18), 0xFFC9A66A)
    # số nhà + đèn
    k(c, hcn(2050, NTOP + 110, 150, 70, 8), 0xFF2D5D9B)
    chu(c, 'Số 47', 2125, NTOP + 158, 40, 0xFFFDFBF4)

    # ---------------- sân
    c.drawRect(skia.Rect.MakeLTRB(0, GROUND, W, H), to(0xFFDCCDAF))
    c.drawLine(0, GROUND, W, GROUND, net(LN, VN))
    for i in range(14):
        x = i * 260 + rnd.uniform(-30, 30)
        c.drawLine(x, GROUND, x - 300, H, net(2.5, 0xFFCBB993))
    for i in range(8):   # vết nứt sân xi măng
        x, y = rnd.uniform(100, W - 100), rnd.uniform(GROUND + 80, H - 40)
        c.drawLine(x, y, x + rnd.uniform(-60, 60), y + rnd.uniform(10, 40), net(2.5, 0xFFB9A57E))

    if gio:
        # ---------------- RẠP ĐÁM: bạt sọc xanh–trắng + diềm + cột
        RT, RB = 330, 520
        for x in (150, 1370, 2390, 3090):   # né bảng hiệu, biển số nhà, cửa sổ
            c.drawLine(x, RB, x, H - 60, net(14 + 2 * LN, VN)); c.drawLine(x, RB, x, H - 60, net(14, 0xFFB9C0C4))
        bat = poly([(60, RB), (300, RT), (W - 300, RT), (W - 60, RB)])
        c.save(); c.clipPath(bat, doAntiAlias=True)
        c.drawPaint(to(0xFFF4F7F8))
        for i in range(0, 40):
            x = 60 + i * 150
            c.drawPath(poly([(x, RB), (x + 75, RB), (x + 75 + (x - W / 2) * -0.10, RT), (x + (x - W / 2) * -0.10, RT)]), to(0xFF3E7CC4))
        c.restore()
        c.drawPath(bat, net(LN, VN))
        dieM = skia.Path(); dieM.moveTo(60, RB)
        for i in range(44):
            x = 60 + i * 72
            dieM.quadTo(x + 36, RB + 60, x + 72, RB)
        dieM.lineTo(W - 60, RB); dieM.close()
        k(c, dieM, 0xFFE9B94A)
        for i in range(44):
            c.drawCircle(96 + i * 72, RB + 26, 7, to(0xFFC0392B))
        bong_den(c, 200, 1600, RB + 70, 45, 12)
        bong_den(c, 1640, 3040, RB + 70, 45, 12)
        # quạt công nghiệp + loa kéo
        c.drawLine(2900, H - 160, 2900, 980, net(12 + 2 * LN, VN)); c.drawLine(2900, H - 160, 2900, 980, net(12, 0xFF7A8A92))
        k(c, oval(2900, H - 150, 90, 22), 0xFF7A8A92)
        k(c, oval(2900, 900, 105, 105), 0xFFB9C0C4)
        for a in range(3):
            an = math.radians(a * 120 + 20)
            k(c, oval(2900 + math.cos(an) * 50, 900 + math.sin(an) * 50, 40, 26), 0xFF8FD3F0, w=3)
        c.drawCircle(2900, 900, 18, to(0xFF2E2B2A))
        k(c, hcn(260, 1020, 170, 300, 12), 0xFF2E2B2A)
        k(c, oval(345, 1110, 60, 60), 0xFF4A4644); k(c, oval(345, 1235, 45, 45), 0xFF4A4644)
        for i, col in enumerate([0xFFE84A5F, 0xFF8FD3F0, 0xFFF6D25A]):
            c.drawCircle(300 + i * 45, 1045, 8, to(col))
        c.drawLine(345, 1020, 345, 960, net(8, VN)); k(c, hcn(300, 940, 90, 26, 8), 0xFF2E2B2A)
        # thùng đá + két nước
        k(c, hcn(2560, 1250, 190, 130, 10), 0xFFF7F8F8)
        k(c, hcn(2550, 1225, 210, 40, 10), 0xFFE9EDEF)
        k(c, hcn(2580, 1390, 170, 90, 6), 0xFF2F8F5B)
        for i in range(4):
            c.drawCircle(2610 + i * 38, 1400, 12, to(0xFFB5542F))
        # bàn tiệc + ghế đỏ
        for (bx, by, r) in [(800, 1430, 230), (1700, 1460, 250), (2400, 1520, 230)]:
            for a in (-150, -110, -70, -30):
                an = math.radians(a)
                ghe_nhua(c, bx + math.cos(an) * r * 1.05, by + math.sin(an) * r * 0.33 + 10, 1.1)
            ban_tron(c, bx, by, r, rnd=rnd)
        # chậu kiểng + cây chuối + xe máy tiền cảnh
        chau_kieng(c, 1300, 1235, 0.9)
        chau_kieng(c, 2080, 1235, 0.9)
    else:
        chau_kieng(c, 1300, 1235, 0.9); chau_kieng(c, 2080, 1235, 0.9)
    cay_chuoi(c, 40, 1400, 520)
    xe_may(c, 3010, 1820, 1.25, loai='airblade')
    xe_may(c, 2650, 1880, 1.15, loai='wave')


# ============================================================== CẢNH 2: BÀN THỜ
def ong_co(c, cx, cy, w, h):
    """di ảnh trắng đen ông cố (nét đơn giản)."""
    k(c, hcn(cx - w / 2, cy - h / 2, w, h, 6), 0xFFD9A441, w=5)
    k(c, hcn(cx - w / 2 + 14, cy - h / 2 + 14, w - 28, h - 28, 4), 0xFFE7E3DA)
    fx, fy, r = cx, cy - h * 0.06, w * 0.26
    c.drawPath(oval(fx, fy + h * 0.38, w * 0.36, h * 0.20), to(0xFF6E6A66))            # vai áo
    k(c, oval(fx, fy, r, r * 1.15), 0xFFC9C3BB, w=3)
    c.drawPath(oval(fx, fy - r * 0.85, r * 0.85, r * 0.35), to(0xFF8E8882))             # khăn đóng
    for s in (-1, 1):
        c.drawLine(fx + s * r * 0.40, fy - r * 0.05, fx + s * r * 0.15, fy - r * 0.02, net(3, 0xFF4A4644))
        c.drawCircle(fx + s * r * 0.28, fy + r * 0.12, 3.5, to(0xFF3B3836))
    b = skia.Path(); b.moveTo(fx - r * 0.35, fy + r * 0.45); b.quadTo(fx, fy + r * 1.5, fx + r * 0.35, fy + r * 0.45)
    c.drawPath(b, to(0xFFF4F1EA)); c.drawPath(b, net(2.5, 0xFF8E8882))                     # râu bạc


def ve_ban_tho(c, gio=True, ghi_chu='', seed=3):
    rnd = random.Random(seed)
    FLOOR = 1300
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, FLOOR), to(0xFFA9D3C4))                         # tường xanh ngọc
    c.drawRect(skia.Rect.MakeLTRB(0, FLOOR - 160, W, FLOOR), to(0xFF86B5A5))
    c.drawLine(0, FLOOR - 160, W, FLOOR - 160, net(LN, VN))
    # sàn gạch bông
    c.drawRect(skia.Rect.MakeLTRB(0, FLOOR, W, H), to(0xFFE6D3B3))
    T = 150
    for i in range(int(W / T) + 2):
        for j in range(int((H - FLOOR) / (T * 0.45)) + 1):
            x, y = i * T - (j * 30) % T, FLOOR + j * T * 0.45
            hh = T * 0.45
            c.drawRect(skia.Rect.MakeXYWH(x, y, T, hh), net(2.5, 0xFFB79C73))
            c.drawPath(poly([(x + T / 2, y + 6), (x + T - 18, y + hh / 2), (x + T / 2, y + hh - 6), (x + 18, y + hh / 2)]),
                       to(0xFFC26B4F if (i + j) % 2 else 0xFF4E8C86))
            c.drawCircle(x + T / 2, y + hh / 2, 6, to(0xFFF3E7CF))
    c.drawLine(0, FLOOR, W, FLOOR, net(LN, VN))
    # đèn tuýp + quạt trần + đồng hồ + lịch
    k(c, hcn(1250, 90, 740, 34, 14), 0xFFFDFBF4)
    c.drawLine(1620, 0, 1620, 170, net(6, VN))
    k(c, oval(1620, 180, 60, 22), 0xFFB9C0C4)
    for s in (-1, 1):
        k(c, poly([(1620, 180), (1620 + s * 260, 165), (1620 + s * 260, 200)]), 0xFF8E6A52, w=3, corner=10)
    k(c, oval(560, 380, 90, 90), 0xFFFDFBF4, w=5)
    for g in range(12):
        a = g * math.pi / 6
        c.drawCircle(560 + math.cos(a) * 70, 380 + math.sin(a) * 70, 4, to(VN))
    c.drawLine(560, 380, 560, 325, net(6, VN)); c.drawLine(560, 380, 600, 400, net(5, VN))
    k(c, hcn(2840, 300, 200, 270, 6), 0xFFFDFBF4)
    k(c, hcn(2840, 300, 200, 70, 6), 0xFFC0392B)
    chu(c, '29', 2940, 500, 110, 0xFFC0392B)
    chu(c, 'THÁNG 11', 2940, 352, 34, 0xFFFDFBF4)

    # ---------------- bàn thờ
    CX = 1620
    k(c, hcn(CX - 520, 150, 1040, 150, 10), 0xFF9E2B25)                                     # hoành phi
    chu(c, 'PHÚC  ĐỨC  LƯU  TRUYỀN', CX, 250, 74, 0xFFF0C14B)
    for s in (-1, 1):                                                                         # liễn đối
        x = CX + s * 640
        k(c, hcn(x - 60, 300, 120, 680, 10), 0xFF9E2B25)
        for i in range(6):
            c.drawPath(oval(x, 360 + i * 105, 32, 32), net(5, 0xFFF0C14B))
            c.drawLine(x - 22, 360 + i * 105, x + 22, 360 + i * 105, net(5, 0xFFF0C14B))
    # tủ thờ
    k(c, hcn(CX - 470, 760, 940, 540, 8), 0xFF7A3B2A)
    k(c, hcn(CX - 500, 730, 1000, 50, 8), 0xFF8E4632)
    for s in (-1, 1):
        k(c, hcn(CX + s * 230 - 190, 830, 380, 380, 8), 0xFF8E4632)
        c.drawPath(oval(CX + s * 230, 1020, 110, 110), net(5, 0xFFD9A441))
        c.drawPath(oval(CX + s * 230, 1020, 60, 60), net(4, 0xFFD9A441))
        k(c, oval(CX + s * 40, 1020, 12, 12), 0xFFD9A441)
    # di ảnh + bài vị + bát hương + đèn + nhang khói
    ong_co(c, CX, 520, 250, 320)
    k(c, hcn(CX + 160, 470, 120, 260, 8), 0xFF9E2B25)                                        # bài vị
    k(c, hcn(CX + 172, 482, 96, 236, 6), 0xFFE8C46A)
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 21)
    for i, tu in enumerate(TEN_ONG_CO.split()):
        wtu = f.measureText(tu)
        c.drawString(tu, CX + 220 - wtu / 2, 540 + i * 62, f, to(0xFF7A1F1A))
    k(c, poly([(CX - 110, 730), (CX + 110, 730), (CX + 80, 660), (CX - 80, 660)]), 0xFFD9A441)  # bát hương
    for i in range(5):
        x = CX - 40 + i * 20
        c.drawLine(x, 660, x + (i - 2) * 4, 560, net(4, 0xFFC0392B))
        c.drawCircle(x + (i - 2) * 4, 558, 5, to(0xFFF08A5D))
    for i in range(3):   # khói nhang (nét cong, không mờ)
        p = skia.Path(); x = CX - 20 + i * 20; p.moveTo(x, 550)
        p.cubicTo(x - 30, 500, x + 30, 460, x - 10, 400)
        c.drawPath(p, net(3, 0xFFD8DDE0))
    for s in (-1, 1):
        x = CX + s * 380
        k(c, hcn(x - 16, 600, 32, 130, 6), 0xFFD9473C)
        k(c, oval(x, 590, 14, 22), 0xFFF6D25A)
    # mâm ngũ quả (cầu – dừa – đủ – xoài – sung)
    MX, MY = CX - 280, 720
    k(c, oval(MX, MY, 150, 30), 0xFFD9A441)
    k(c, oval(MX - 70, MY - 55, 55, 55), 0xFF8CB55A)                                         # mãng cầu
    for i in range(6):
        c.drawCircle(MX - 95 + (i % 3) * 25, MY - 75 + (i // 3) * 30, 6, net(2.5, toi(0xFF8CB55A, 0.7)))
    k(c, oval(MX + 55, MY - 50, 60, 52), 0xFFA9C76A)                                         # dừa
    k(c, oval(MX - 5, MY - 105, 34, 60), 0xFFF0A230)                                         # đu đủ
    for i in range(4):
        k(c, oval(MX - 40 + i * 28, MY - 20, 15, 15), 0xFFB5C24A, w=2.5)                     # sung
    k(c, oval(MX + 100, MY - 15, 40, 24), 0xFFF2C94C, w=3)                                    # xoài
    # bình bông vạn thọ
    for s in (-1, 1):
        x = CX + s * 470
        k(c, poly([(x - 35, 730), (x + 35, 730), (x + 25, 630), (x - 25, 630)]), 0xFF4E8C86)
        for i in range(7):
            ang = -math.pi / 2 + (i - 3) * 0.35
            c.drawLine(x, 630, x + math.cos(ang) * 90, 630 + math.sin(ang) * 110, net(4, 0xFF6C9C4E))
            k(c, oval(x + math.cos(ang) * 95, 630 + math.sin(ang) * 115, 26, 24), 0xFFF0A230 if i % 2 else 0xFFF6C437, w=3)

    # ---------------- tủ nhỏ bên phải + cục modem wifi + giấy ghi chú
    TX = 2560
    k(c, hcn(TX - 230, 900, 460, 400, 8), 0xFFB07A4F)
    for i in range(2):
        k(c, hcn(TX - 200, 940 + i * 175, 400, 150, 6), 0xFFC08B5E)
        k(c, oval(TX, 1015 + i * 175, 14, 9), 0xFFD9A441)
    k(c, hcn(TX - 150, 830, 300, 70, 14), 0xFFF7F8F8)                                         # modem
    for s in (-1, 1):
        c.drawLine(TX + s * 110, 840, TX + s * 135, 700, net(14 + 2 * LN, VN)); c.drawLine(TX + s * 110, 840, TX + s * 135, 700, net(14, 0xFF2E2B2A))
    for i, col in enumerate([0xFF5BD16A, 0xFF5BD16A, 0xFF5BD16A, 0xFFF6D25A]):
        c.drawCircle(TX - 90 + i * 40, 870, 8, to(col))
    giay = hcn(TX - 120, 905, 240, 120, 4)                                                    # mảnh giấy dán
    c.save(); c.rotate(-4, TX, 960)
    k(c, giay, 0xFFFFF3A8, w=3)
    k(c, hcn(TX - 40, 895, 80, 26), 0x99F4F1EA, w=0.1)                                        # băng keo
    if ghi_chu:
        for i, dong in enumerate(ghi_chu.split('\n')):
            chu(c, dong, TX, 955 + i * 38, 30, 0xFF2D5D9B, font='Segoe Print')
    else:
        for i in range(3):
            c.drawLine(TX - 90, 945 + i * 28, TX + 70 - i * 30, 948 + i * 28, net(4, 0xFF2D5D9B))
    c.restore()
    # bộ bàn ghế salon gỗ bên trái
    k(c, hcn(260, 1080, 520, 40, 8), 0xFF8E4632)
    for x in (290, 730):
        k(c, hcn(x, 1120, 30, 180), 0xFF7A3B2A)
    k(c, oval(420, 1060, 55, 22), 0xFFF2E6C8); k(c, oval(420, 1035, 38, 30), 0xFFF2E6C8)       # ấm trà
    for i in range(3):
        k(c, oval(540 + i * 60, 1065, 22, 12), 0xFFF2E6C8, w=3)
    if gio:   # mâm cỗ cúng bày dưới đất trước bàn thờ
        k(c, oval(CX, 1420, 360, 70), 0xFFD9A441)
        for i, (dx, col) in enumerate([(-220, 0xFFB5542F), (-80, 0xFFF0C14B), (80, 0xFF7FB05A), (220, 0xFFD9473C)]):
            k(c, oval(CX + dx, 1405, 70, 22), 0xFFF7F4EC, w=3)
            c.drawPath(oval(CX + dx, 1400, 48, 14), to(col))
        k(c, oval(CX, 1370, 60, 40), 0xFFF2E6C8)                                              # con gà luộc
        c.drawPath(oval(CX, 1362, 46, 28), to(0xFFF0C14B))


def main():
    for ten, ham, kw in [('san-rap', ve_san_rap, {}), ('san-thuong', ve_san_rap, dict(gio=False)),
                         ('ban-tho', ve_ban_tho, {})]:
        s = skia.Surface(W, H); c = s.getCanvas()
        ham(c, **kw)
        s.makeImageSnapshot().save(os.path.join(DIR, f'{ten}.png'), skia.kPNG)
        print(ten)


if __name__ == '__main__':
    main()
