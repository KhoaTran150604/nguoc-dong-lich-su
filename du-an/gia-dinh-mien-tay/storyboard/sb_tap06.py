"""Storyboard tập 06 – "Mái tôn dột" (kịch bản bản 5, duyệt 03/12).  BỐI CẢNH TO + KHUNG 9:16 TRƯỢT (#50, #54).
    python sb_tap06.py → khung-tap06/kNN.png (1080x1920) + storyboard-tap06.png

Bối cảnh: nen/tang_tret.py – tầng trệt 4320×2160 (tiệm trái · phòng khách · cầu thang · bếp phải).
Mỗi khung = cam(cx, cy, z) trên bối cảnh: z 1 = rộng (thấy cả 5 chỗ dột), 1.4 trung, 2.4 cận nóc tivi.
Chân người đứng y TT.G_DUNG (1650). 7 đoạn A–G, 1 lần cắt duy nhất (D→E, cùng khung salon, chiều → tối).
"""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
from nhan_vat import ve_nv, ve_con_muc, net, to, oval, poly, NV, VI_TRI_TAY  # noqa: E402
from thuoc import bong_chan, px, k as khoi, hcn  # noqa: E402
import tang_tret as TT  # noqa: E402
import phong_khach as PK  # noqa: E402
import tap05 as T5  # noqa: E402
import hieu_ung as hu  # noqa: E402

W, H = 1080, 1920
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
CAM = dict(x0=0, y0=0, z=1.0, co=False, nen=None)
L_NV = 4.5
S_NV = TT.SCALE_TRONG
G = TT.G_DUNG
MAT_SALON = TT.SALON_DAY - px('mat_ghe')
NUOC = 0xFF8FC4E6

# ------------------------------------------------------------------ nền (cache)
_NEN = {}


def nen(gio='chieu', uot=(), non=True):
    key = (gio, tuple(uot), non)
    if key not in _NEN:
        _NEN[key] = TT.ve(gio, dot=(1, 2, 3), uot=uot, non_tren_moc=non).makeImageSnapshot()
    return _NEN[key]


NEN0 = nen()
NOC = TT.NOC_TIVI                               # nóc tivi (y)
MAN = (TT.TIVI_X - 148, NOC + 12, 296, 180)     # màn hình tivi


# ------------------------------------------------------------------ cam
def cam(c, cx, cy, z=1.0, n=None):
    n = n or NEN0
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), TT.W - w); y0 = min(max(cy - h / 2, 0), TT.H - h)
    CAM.update(x0=x0, y0=y0, z=z, co=True)
    c.drawImageRect(n, skia.Rect.MakeXYWH(x0, y0, w, h), skia.Rect.MakeWH(W, H), LOC)
    c.save(); c.scale(z, z); c.translate(-x0, -y0)


def ra(c):
    c.restore()


def S(x, y):
    return ((x - CAM['x0']) * CAM['z'], (y - CAM['y0']) * CAM['z'])


# ------------------------------------------------------------------ người
def nv(c, ma, X, Gc=G, tt=None, bong=True):
    tt = dict(tt or {})
    if ma == 'bao':
        tt.setdefault('cam_dt', False); tt.setdefault('tay_kieu', 'buong')
    if bong and not tt.get('ngoi'):
        bong_chan(c, X, Gc, NV[ma]['T'] * S_NV * 0.22)
    ve_nv(c, ma, X, Gc, scale=S_NV, L=L_NV, tt=tt)
    Tp = NV[ma]['T'] * S_NV
    sy = Gc + (Tp * NV[ma]['chan'] * 0.92 if tt.get('ngoi') else 0)
    hh = Tp / NV[ma]['dau']
    return dict(VI_TRI_TAY[ma], dau=(X, sy - Tp), hc=(X, sy - Tp + hh / 2), hh=hh, mat=(X, sy - Tp * 0.70),
                cam=(X, sy - Tp * 0.62), G=sy, T=Tp)


def nam_salon(c, ma='bao', x=1530, tt=None):
    """ngả người trên salon coi tivi: đầu kê GỐI cao tựa thành ghế (bên trái), thân nghiêng ~-72°, chân duỗi về phải."""
    Tp = NV[ma]['T'] * S_NV
    # gối kê đầu ở thành ghế trái
    c.drawPath(oval(x - 55, MAT_SALON - 48, 78, 44), to(0xFFE8D9B8)); c.drawPath(oval(x - 55, MAT_SALON - 48, 78, 44), net(3))
    c.save(); c.translate(x + Tp * 0.40, MAT_SALON - 66); c.rotate(-72)
    ve_nv(c, ma, 0, Tp * 0.5, scale=S_NV, L=L_NV, tt=dict(dict(cam_dt=False, tay_kieu='buong'), **(tt or {})))
    c.restore()
    return dict(dau=(x - 18, MAT_SALON - 150), cam=(x + 20, MAT_SALON - 110))


def ao_mua(c, r, uot=False):
    """áo mưa tiện lợi xanh lá trùm lên Má (mũ trùm + vạt dài tới gối)."""
    x, yc = r['hc']; hh = r['hh']; T = r['T']
    col = 0xD86FB57E if not uot else 0xD8559A66
    p = poly([(x - hh * 0.55, yc + hh * 0.45), (x + hh * 0.55, yc + hh * 0.45), (x + T * 0.34, r['G'] - T * 0.16),
              (x - T * 0.34, r['G'] - T * 0.16)])
    c.drawPath(p, to(col)); c.drawPath(p, net(3, 0xFF2E5A3A))
    mu = skia.Path(); mu.addArc(skia.Rect.MakeXYWH(x - hh * 0.62, yc - hh * 0.62, hh * 1.24, hh * 1.2), 180, 180)
    c.drawPath(mu, net(hh * 0.16, col)); c.drawPath(mu, net(3, 0xFF2E5A3A))
    if uot:
        for i in range(5):
            c.drawPath(oval(x - T * 0.2 + i * T * 0.1, r['G'] - T * 0.3 + (i % 2) * 30, 5, 10), to(0xCCDDF0FF))


def muc_salon(c, x=1850, s=0.62):
    ve_con_muc(c, x, MAT_SALON - 10, s, 3.5)


# ------------------------------------------------------------------ đồ + hiệu ứng
def thau(c, x, Gc=G, nuoc=True):
    khoi(c, poly([(x - 70, Gc - 34), (x + 70, Gc - 34), (x + 54, Gc), (x - 54, Gc)]), 0xFFBFC6CA)
    khoi(c, oval(x, Gc - 34, 70, 11), NUOC if nuoc else 0xFFD9DEE1, 2.5)


def cot_giot(c, x, y0=TT.DOT_Y + 30, y1=G - 40, n=4, col=0xDD7FB8E0):
    for i in range(n):
        yy = y0 + (y1 - y0) * (i + 0.5) / n
        p = skia.Path(); p.moveTo(x, yy - 18); p.cubicTo(x + 9, yy, x + 8, yy + 12, x, yy + 12)
        p.cubicTo(x - 8, yy + 12, x - 9, yy, x, yy - 18)
        c.drawPath(p, to(col)); c.drawPath(p, net(2, 0xFF3E6E9A))


def vung_nuoc(c, x, y, rx, ry=None):
    ry = ry or rx * 0.22
    c.drawPath(oval(x, y, rx, ry), to(0xC08FC4E6)); c.drawPath(oval(x, y, rx, ry), net(2.5, 0xFF5E8EB0))
    c.drawPath(oval(x - rx * 0.3, y - ry * 0.2, rx * 0.25, ry * 0.25), to(0x80FFFFFF))


def nem_loang(c, x=1850):
    c.drawPath(oval(x, MAT_SALON - 6, 70, 14), to(0x904A6A8A))


def nhieu_tivi(c):
    x, y, w, h = MAN
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), to(0xFFDDE6EE))
    for i in range(0, h, 14):
        c.drawLine(x, y + i, x + w, y + i + (7 if i % 28 else -7), net(5, 0xFF7A8590 if i % 28 else 0xFFFFFFFF))
    c.restore()


def tivi_bat(c):
    x, y, w, h = MAN
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), to(0xFF6BA6D0))
    c.drawPath(oval(x + w * 0.5, y + h * 0.6, 50, 60), to(0xFFE07A5A))       # đào kép cải lương
    c.drawPath(oval(x + w * 0.5, y + h * 0.3, 26, 26), to(0xFFF2C9A0))


def long_noi_tivi(c, gao='sach'):
    TT.long_noi(c, TT.TIVI_X, NOC + 4, gao=gao, s=1.3)


def hot_gao(c, n=3):
    for i, (dx, g) in enumerate(((-120, 20), (-96, -30), (110, 50))[:n]):
        c.save(); c.translate(TT.TIVI_X + dx, NOC - 4); c.rotate(g)
        c.drawPath(oval(0, 0, 9, 4.5), to(0xFFFBF8EE)); c.drawPath(oval(0, 0, 9, 4.5), net(1.6, 0xFF6B5E52))
        c.restore()


def non(c, x, y, huong=1, day=True, r=62):
    PK.non_bao_hiem(c, x, y, 0xFFD8352B, huong, r)
    if day:
        c.drawPath(oval(x, y + r * 1.4, r * 0.85, r * 0.18), to(NUOC))


def so(c, s, x=880, y=360, col=0xFFFFD43B):
    hu.tuong_thanh(c, s, x, y, size=110, goc=-6, col=col)


def mat_nhin(c, a, b):
    p = skia.Paint(Color=0xEEF2C200, StrokeWidth=7, Style=skia.Paint.kStroke_Style, AntiAlias=True,
                   PathEffect=skia.DashPathEffect.Make([22, 14], 0))
    c.drawLine(*a, *b, p); c.drawCircle(*b, 12, to(0xEEF2C200))


def mui_ten(c, pts, col=0xDDF08A24):
    p = skia.Path(); p.moveTo(*pts[0])
    p.quadTo(*pts[1], *pts[2]) if len(pts) == 3 else p.lineTo(*pts[-1])
    c.drawPath(p, net(12, col))
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    c.drawPath(poly([(x2 + math.cos(a) * 26, y2 + math.sin(a) * 26), (x2 + math.cos(a + 2.4) * 30, y2 + math.sin(a + 2.4) * 30),
                     (x2 + math.cos(a - 2.4) * 30, y2 + math.sin(a - 2.4) * 30)]), to(col))


def cam_lia(c, txt):
    f = skia.Font(FB, 34); w = f.measureText(txt)
    x = 540 - w / 2
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 20, 130, w + 40, 56), 28, 28, to(0xE62E86DE))
    c.drawString(txt, x, 170, f, to(0xFFFFFFFF))


def bb(c, s, x, y, duoi, **kw):
    return hu.bong_thoai(c, s, x, y, duoi, **kw)


def mua_ngoai(c):
    """mưa ngoài cửa (vệt xiên) ở mép trái bối cảnh."""
    for i in range(30):
        x = (i * 41) % 150; y = 480 + (i * 67) % 800
        c.drawLine(x, y, x - 12, y + 60, net(3, 0xCCE8F0F6))


# ------------------------------------------------------------------ khung
CZ1 = (2025, 1010, 1.0)         # rộng: thấy cả 5 vệt dột + sàn
Y14 = 1376                       # tâm y ở zoom 1.4 (chân ~70% khung)


# ---------- A · Luật (0–9s)
def k01(c):
    """A1 · Rộng · 0s sấm, giọt D2 'tách' · Má áo mưa chỉ 3 vệt ố, số 1-2-3."""
    cam(c, *CZ1)
    cot_giot(c, TT.DOT[2], n=2)
    m = nv(c, 'ma', 1720, G + 20, dict(bc='gian', tay={1: (150, 10)}, nhin=0.3))
    ao_mua(c, m)
    t = nv(c, 'bao', 2380, G + 40, dict(bc='so', nhin=-0.5))
    ra(c)
    for i, d in enumerate((1, 2, 3)):
        hu.tuong_thanh(c, str(i + 1), *S(TT.DOT[d], TT.DOT_Y + 120), size=80, goc=0)
    hu.tuong_thanh(c, 'ĐÙNG!', 300, 420, size=100, goc=-8, col=0xFFFFFFFF)
    hu.tuong_thanh(c, 'tách', *S(TT.DOT[2] + 90, G - 60), size=56, goc=6)
    bb(c, 'Dột **ba chỗ**, **ba cái thau**. **Ướt một giọt**, tối lau nguyên nhà!', 540, 1700, S(*m['dau']),
       size=40, rong=900)


def k02(c):
    """A2 · Lia phải · Má hất tay về gầm thang: chồng 3 thau."""
    cam(c, 3150, Y14, 1.4)
    m = nv(c, 'ma', 2860, G + 20, dict(bc='thuong', tay={1: (110, -10)}, nhin=0.6))
    ao_mua(c, m)
    ra(c)
    cam_lia(c, 'CAM LIA PHẢI →')
    tx, ty = S(TT.THAU_X, TT.TUONG_SAN + 10)
    mui_ten(c, [(tx + 160, ty - 380), (tx + 140, ty - 200), (tx + 20, ty - 120)], col=0xDDD8352B)
    hu.chu_dan(c, '3 CÁI THAU', 'dưới gầm cầu thang', y=1760)


def k03(c):
    """A3 · Lia qua bếp · lòng nồi gạo vo sẵn + bồn rửa ngập xoong chảo."""
    cam(c, 3900, Y14, 1.4)
    ra(c)
    cam_lia(c, 'CAM LIA PHẢI → BẾP')
    lx, ly = S(TT.LONG_NOI_X, TT.TUONG_SAN - 290)
    bx, by = S(TT.BON_RUA_X, TT.TUONG_SAN - 300)
    mui_ten(c, [(lx - 150, ly - 300), (lx - 120, ly - 150), (lx, ly - 40)], col=0xDDD8352B)
    mui_ten(c, [(bx + 160, by - 330), (bx + 140, by - 170), (bx + 20, by - 50)], col=0xDD2E86DE)
    hu.chu_dan(c, 'LÒNG NỒI GẠO · BỒN NGẬP XOONG', None, y=1760)


# ---------- B · Má đi, 3 thau (9–21s)
def k04(c):
    """B1 · Theo Má ra cửa · dắt xe, chỉ ngược về bếp · nón đỏ của Ba trên móc lọt khung."""
    cam(c, 760, 1250, 1.2)
    m = nv(c, 'ma', 640, G + 30, dict(bc='thuong', tay={1: (120, 0)}, nhin=0.6))
    ao_mua(c, m)
    t = nv(c, 'bao', 1100, G + 10, dict(bc='vui', nhin=-0.6))
    ra(c)
    nx, ny = S(*TT.MOC_NON)
    mui_ten(c, [(nx + 260, ny - 260), (nx + 200, ny - 120), (nx + 70, ny - 20)], col=0xDDD8352B)
    bb(c, 'Gạo vo rồi, **tới giờ bấm nồi** nghen!', 540, 300, S(*m['dau']), size=42, rong=820)
    hu.chu_dan(c, 'NÓN CỦA BA TRÊN MÓC', None, y=1800)


def k05(c):
    """B2 · Cận cửa sắt · Má (ngoài) kéo cửa xuống, bấm ổ khoá 'CẠCH'."""
    cam(c, 300, 1100, 1.8)
    mua_ngoai(c)
    t = nv(c, 'bao', 560, G, dict(bc='vui', tay={-1: (60, 20)}, nhin=-0.6))
    ra(c)
    lx, ly = S(87, TT.TUONG_SAN - 97)
    c.drawCircle(lx, ly, 70, net(8, 0xFFD8352B))
    hu.tuong_thanh(c, 'CẠCH', lx + 160, ly - 120, size=90, goc=-6)
    hu.tuong_thanh(c, 'RẸT RẸT', 330, 360, size=70, goc=4, col=0xFFFFFFFF)
    bb(c, 'Dạ con biết rồi Má!', 700, 620, S(*t['dau']), size=42, rong=520)
    hu.chu_dan(c, 'KHOÁ NGOÀI', None, y=1800)


def k06(c):
    """B3 · Rộng · mưa ào: Thanh đặt 3 thau D3→D2→D1 'tong–tong–tong', số 3/3 ✔."""
    cam(c, *CZ1)
    for d in (1, 2, 3):
        thau(c, TT.DOT[d]); cot_giot(c, TT.DOT[d])
    muc_salon(c)
    t = nv(c, 'bao', 1500, G + 30, dict(bc='vui', tay={-1: (40, 20), 1: (40, 20)}))
    ra(c)
    mui_ten(c, [S(2250, G + 150), S(1950, G + 220), S(1580, G + 140)])
    so(c, '3/3 ĐỦ', col=0xFF6BD08A)
    hu.tuong_thanh(c, 'tong–tong–tong', 540, 1700, size=60, goc=-3)


def k07(c):
    """B4 · Trung · Thanh bật tivi (cải lương), nằm dài trên salon cạnh con Mực, gác chân."""
    cam(c, 1920, 1298, 1.2)
    for d in (1, 2, 3):
        thau(c, TT.DOT[d]); cot_giot(c, TT.DOT[d], n=2, y0=G - 400)
    tivi_bat(c)
    r = nam_salon(c, 'bao', 1530, dict(bc='vui'))
    muc_salon(c, 1990, 0.45)
    ra(c)
    bb(c, 'Ba chỗ ba thau. **Dễ ợt!**', 480, 420, S(*r['cam']), size=46, rong=620)
    hu.chu_dan(c, 'TIVI CẢI LƯƠNG', None, y=1800)


# ---------- C · Dột 4, dột 5 (21–43s, không thoại)
def k08(c):
    """C1 · Tilt lên trần · gió 'RẦM', tôn rỉ xê dịch, vụn rỉ rơi lả tả."""
    cam(c, 1950, 680, 1.5)
    for i in range(18):
        x = 1700 + (i * 53) % 420; y = 300 + (i * 97) % 500
        c.drawPath(oval(x, y, 7, 4), to(TT.RI_DAM))
    ra(c)
    cam_lia(c, 'CAM TILT LÊN ↑')
    hu.tuong_thanh(c, 'RẦM!', 540, 520, size=130, goc=-8)
    hu.vach_rung(c, *S(1850, TT.DOT_Y + 40), r=110)
    hu.chu_dan(c, 'TÔN XÊ DỊCH', '(không thoại)', y=1760)


def k09(c):
    """C2 · Trung · D4 'tách' trúng mũi Mực → Mực nhảy xuống; nệm loang, nhỏ 'tong' xuống sàn."""
    cam(c, 1850, Y14, 1.4, nen('chieu', (4,)))
    for d in (1, 2, 3):
        thau(c, TT.DOT[d])
    cot_giot(c, TT.DOT[4], y1=MAT_SALON - 60, n=3)
    nem_loang(c)
    vung_nuoc(c, 1850, G + 10, 30)
    T5.muc_ngang(c, 2120, G + 30, 0.8, huong=1, pha=0.4, chay=True)
    ra(c)
    hu.tuong_thanh(c, 'TÁCH!', *S(1700, MAT_SALON - 300), size=90, goc=-8)
    hu.tuong_thanh(c, 'tong', *S(1980, G - 40), size=60, goc=6)
    so(c, '4/3', col=0xFFFF5A4A)


def k10(c):
    """C3 · Trung · Thanh quỳ lấy vạt áo chùi lẹ vệt nước, ngó trước ngó sau."""
    cam(c, 1850, Y14, 1.4, nen('chieu', (4,)))
    for d in (1, 2, 3):
        thau(c, TT.DOT[d])
    cot_giot(c, TT.DOT[4], y1=MAT_SALON - 60, n=3)
    nem_loang(c)
    t = nv(c, 'bao', 1850, G - 120, dict(ngoi=True, bc='so', tay={-1: (20, 10), 1: (30, 0)}, nhin=-0.8))
    ra(c)
    a = S(*t['mat'])
    mat_nhin(c, a, S(1300, G - 300)); mat_nhin(c, a, S(2400, G - 300))
    hu.tuong_thanh(c, 'chùi chùi', 540, 1700, size=60, goc=-4)


def k11(c):
    """C4 · Lia trái · mắt lướt qua NÓN ĐỎ trên móc → chạy giật nón."""
    cam(c, 900, Y14, 1.4, nen('chieu', (4,)))
    t = nv(c, 'bao', 950, G + 10, dict(bc='ngac_nhien', tay={-1: (150, 30)}, nhin=-0.8))
    ra(c)
    cam_lia(c, '← CAM LIA TRÁI')
    mat_nhin(c, S(*t['mat']), S(TT.MOC_NON[0], TT.MOC_NON[1] + 60))
    hu.icon(c, '!', *S(t['dau'][0] + 40, t['dau'][1] - 50), 1.2)
    hu.chu_dan(c, 'NÓN CỦA BA!', None, y=1800)


def k12(c):
    """C5 · Trung · nón đặt trên nệm hứng D4."""
    cam(c, 1850, Y14, 1.4, nen('chieu', (4,), non=False))
    for d in (1, 2, 3):
        thau(c, TT.DOT[d])
    cot_giot(c, TT.DOT[4], y1=MAT_SALON - 140, n=3)
    nem_loang(c)
    PK.non_bao_hiem(c, 1850, MAT_SALON - 130, 0xFFD8352B, 1, 62)
    t = nv(c, 'bao', 2150, G + 20, dict(bc='vui', nhin=-0.6))
    ra(c)
    so(c, '4/3', col=0xFFFF5A4A)
    hu.tuong_thanh(c, 'phù…', *S(t['dau'][0] + 60, t['dau'][1] - 60), size=56, goc=6)


def k13(c):
    """C6 · Trung · D5 'tách' trên NÓC TIVI, màn hình nhiễu 'XẸT'. Thanh ôm đầu."""
    cam(c, 2400, 1300, 1.6, nen('chieu', (4,), non=False))
    PK.non_bao_hiem(c, 1850, MAT_SALON - 130, 0xFFD8352B, 1, 62)
    cot_giot(c, TT.DOT[5], y1=NOC - 20, n=3)
    nhieu_tivi(c)
    t = nv(c, 'bao', 2150, G + 20, dict(bc='so', tay={-1: (160, 60), 1: (160, 60)}, nhin=0.6))
    ra(c)
    hu.tuong_thanh(c, 'XẸT!', *S(TT.TIVI_X + 60, NOC + 120), size=100, goc=-8)
    hu.tuong_thanh(c, 'tách', *S(TT.TIVI_X - 60, NOC - 80), size=60, goc=6)
    so(c, '5/3', col=0xFFFF5A4A)


def k14(c):
    """C7 · Bếp · bồn ngập xoong: lắc đầu → chộp lòng nồi gạo."""
    cam(c, 3900, Y14, 1.4, nen('chieu', (4, 5), non=False))
    t = nv(c, 'bao', 3980, G + 20, dict(bc='so', tay={-1: (120, 10)}, nhin=0.7))
    ra(c)
    bx, by = S(TT.BON_RUA_X, TT.TUONG_SAN - 300)
    c.drawLine(bx - 50, by - 60, bx + 50, by + 40, net(12, 0xFFD8352B)); c.drawLine(bx + 50, by - 60, bx - 50, by + 40, net(12, 0xFFD8352B))
    hu.tuong_thanh(c, 'lắc lắc', 540, 360, size=60, goc=-4)
    hu.chu_dan(c, 'CHỘP LÒNG NỒI GẠO', '(không thoại)', y=1780)


def k15(c):
    """C8 · Cận nóc tivi · lòng nồi đặt lên, vài hột gạo văng ra nằm trên nóc tivi đen. Tivi hết nhiễu."""
    cam(c, 2400, 900, 2.4, nen('chieu', (4, 5), non=False))
    long_noi_tivi(c)
    hot_gao(c)
    cot_giot(c, TT.DOT[5], y0=560, y1=NOC - 100, n=2)
    ra(c)
    for dx in (-120, -96, 110):
        x, y = S(TT.TIVI_X + dx, NOC - 4)
        c.drawCircle(x, y, 34, net(6, 0xFFD8352B))
    so(c, '5/3', col=0xFFFF5A4A)
    hu.chu_dan(c, 'HỘT GẠO VĂNG', '(gieo cho đoạn E)', y=1760)


def k16(c):
    """C9 · Rộng · Thanh đứng giữa 5 cột giọt, mắt đảo theo từng giọt, cười run."""
    cam(c, *CZ1, n=nen('chieu', (4, 5), non=False))
    for d in (1, 2, 3):
        thau(c, TT.DOT[d]); cot_giot(c, TT.DOT[d])
    cot_giot(c, TT.DOT[4], y1=MAT_SALON - 140, n=3)
    PK.non_bao_hiem(c, 1850, MAT_SALON - 130, 0xFFD8352B, 1, 62)
    cot_giot(c, TT.DOT[5], y1=NOC - 60, n=3)
    long_noi_tivi(c)
    t = nv(c, 'bao', 2560, G + 40, dict(bc='cuoi_guong', nhin=-0.6))
    ra(c)
    so(c, '5/3', col=0xFFFF5A4A)
    hu.chu_dan(c, '5 CỘT GIỌT', 'nhạc "đánh trùm"', y=1800)


# ---------- D · Vo gạo, cái nón (43–64s)
def k17(c):
    """D1 · Cận lòng nồi · nước đục ngầu, vụn rỉ nổi trên gạo."""
    cam(c, 2400, 900, 2.4, nen('chieu', (4, 5), non=False))
    long_noi_tivi(c, 'duc')
    hot_gao(c)
    ra(c)
    bb(c, '[thì thầm] **Thôi xong…**', 540, 1700, (540, 1080), size=46, rong=600)
    hu.chu_dan(c, 'NƯỚC ĐỤC · VỤN RỈ', 'mưa nhỏ dần', y=300)


def k18(c):
    """D2 · Bếp · vo gạo ở vòi; ngoài kia 'TÁCH–XẸT' → giật mình vặn vòi hết cỡ, nước ào."""
    cam(c, 3900, Y14, 1.4, nen('chieu', (4, 5), non=False))
    t = nv(c, 'bao', 4010, G + 10, dict(bc='ngac_nhien', tay={-1: (70, 40), 1: (60, 50)}, nhin=-0.8))
    vx, vy = TT.BON_RUA_X + 30, TT.TUONG_SAN - 0.56 * 540 + 30 - 104
    c.drawRect(skia.Rect.MakeXYWH(vx - 10, vy, 20, 120), to(0xCC8FC4E6))
    ra(c)
    hu.tuong_thanh(c, 'TÁCH–XẸT!', 300, 420, size=80, goc=-8)
    hu.tuong_thanh(c, 'ÀO!', *S(vx + 60, vy + 40), size=80, goc=8)
    mat_nhin(c, S(*t['mat']), (40, 700))
    hu.chu_dan(c, 'VẶN VÒI HẾT CỠ', 'lố nước → cơm nhão', y=1780)


def k19(c):
    """D3 · Theo Thanh ra cửa · bưng nón đầy nước khép nép; cửa sắt khoá cứng → treo tạm lên móc."""
    cam(c, 760, 1250, 1.2, nen('chieu', (4, 5), non=True))
    for d in (1,):
        thau(c, TT.DOT[d])
    t = nv(c, 'bao', 980, G + 20, dict(bc='so', tay={-1: (130, 20)}, nhin=-0.6))
    ra(c)
    nx, ny = S(*TT.MOC_NON)
    vung = S(TT.MOC_NON[0], TT.MOC_NON[1] + 62 * 1.4)
    c.drawPath(oval(vung[0], vung[1], 62 * 0.85 * 1.2, 12), to(NUOC))
    mui_ten(c, [(nx + 260, ny - 280), (nx + 200, ny - 140), (nx + 80, ny - 40)], col=0xDDD8352B)
    hu.tuong_thanh(c, 'lạch cạch', 260, 600, size=60, goc=-6)
    bb(c, 'Lát đổ…', 760, 360, S(*t['dau']), size=46, rong=360)
    hu.chu_dan(c, 'NÓN ĐẦY NƯỚC TRÊN MÓC', 'điểm mù #31 – lộ suốt tới đoạn F', y=1780)


def k20(c):
    """D4 · Salon · nhìn sàn khô bóng, nằm vật ra ngủ; con Mực leo lên nằm cạnh."""
    cam(c, 1750, Y14, 1.4, nen('chieu', (4, 5), non=True))
    for d in (1, 2, 3):
        thau(c, TT.DOT[d])
    r = nam_salon(c, 'bao', 1530, dict(bc='vui', chop=1))
    muc_salon(c, 1990, 0.45)
    ra(c)
    bb(c, 'Năm chỗ… mà **sàn khô re!**', 520, 420, S(*r['cam']), size=44, rong=640)
    hu.tuong_thanh(c, 'Zzz', *S(r['dau'][0] - 40, r['dau'][1] - 140), size=70, goc=-10, col=0xFFFFFFFF)
    hu.chu_dan(c, 'CẮT DUY NHẤT', 'giữ nguyên khung này', y=1800)


# ---------- E · Cơm nhão, hột gạo (64–84s, TỐI)
def k21(c):
    """E1 · CÙNG KHUNG, tối · cửa sắt kéo lên 'RẸT' → Thanh giật mình ngồi dậy."""
    cam(c, 1750, Y14, 1.4, nen('toi'))
    for d in (1, 2, 3):
        thau(c, TT.DOT[d]); cot_giot(c, TT.DOT[d], n=2, y0=G - 400)
    t = nv(c, 'bao', 1750, MAT_SALON, dict(ngoi=True, bc='ngac_nhien', nhin=-0.8))
    muc_salon(c, 1960, 0.5)
    ra(c)
    hu.tuong_thanh(c, 'RẸT!', 200, 600, size=110, goc=-8, col=0xFFFFFFFF)
    hu.icon(c, '!', *S(t['dau'][0] + 40, t['dau'][1] - 50), 1.2)
    hu.chu_dan(c, 'TỐI · LÂM RÂM', 'đèn tuýp', y=1800)


def k22(c):
    """E2 · Lia trái · Má (áo mưa ướt) vô, ngó sàn khô + 3 thau, gật gù – đi ngang móc không để ý nón."""
    cam(c, 1000, Y14, 1.4, nen('toi'))
    thau(c, TT.DOT[1])
    m = nv(c, 'ma', 1150, G + 20, dict(bc='vui', tay_kieu='chong_nanh', nhin=0.6))
    ao_mua(c, m, uot=True)
    ra(c)
    cam_lia(c, '← CAM LIA TRÁI')
    bb(c, 'Sàn khô. **Giỏi!**', 640, 360, S(*m['dau']), size=48, rong=480)
    nx, ny = S(*TT.MOC_NON)
    c.drawCircle(nx, ny + 70, 90, net(6, 0xAAF2C200))
    hu.chu_dan(c, 'MÁ ĐI NGANG NÓN', 'không để ý', y=1800)


def k23(c):
    """E3 · Bếp · Má xới: cơm nhão nhoẹt, vá kéo chảy dây · Thanh ló đầu gãi đầu."""
    cam(c, 3850, Y14, 1.4, nen('toi'))
    m = nv(c, 'ma', 3900, G + 20, dict(bc='ngac_nhien', tay={1: (110, 20)}, nhin=0.3))
    hx, hy = m[1]
    c.drawLine(hx, hy, hx + 60, hy - 70, net(10, 0xFF8C939A))
    c.drawPath(poly([(hx + 60, hy - 70), (hx + 70, hy - 10), (hx + 50, hy + 40), (hx + 64, hy + 80)]), net(10, 0xFFFBF8EE))
    t = nv(c, 'bao', 3530, G + 30, dict(bc='so', tay_kieu='gai_gay', nhin=0.8))
    ra(c)
    bb(c, '**Trời đất quỷ thần ơi!** Cơm gì mà **nhão như cháo** dị?', 540, 300, S(*m['dau']), size=40, rong=900)
    bb(c, 'Dạ… gạo mùa mưa nó… **hút nước** đó Má.', 460, 1680, S(*t['cam']), size=38, rong=720)


def k24(c):
    """E4 · Cận nóc tivi · Má bưng nồi đi ngang: 'TÁCH' – giọt D5 trúng ngay hột gạo. Má ngước lên."""
    cam(c, 2400, 900, 2.4, nen('toi'))
    hot_gao(c)
    cot_giot(c, TT.DOT[5], y0=560, y1=NOC - 40, n=2)
    vung_nuoc(c, TT.TIVI_X - 120, NOC - 4, 26, 6)
    ra(c)
    x, y = S(TT.TIVI_X - 120, NOC - 4)
    c.drawCircle(x, y, 60, net(8, 0xFFD8352B))
    hu.tuong_thanh(c, 'TÁCH!', x + 220, y - 200, size=110, goc=-8)
    bb(c, 'Hút nước… mà gạo **leo lên nóc tivi** hút hả con?', 540, 1650, (540, 1400), size=42, rong=880)


# ---------- F · Cái nón (84–100s)
def k25(c):
    """F1 · Trung 2 người · Thanh ưỡn ngực chỉ sàn; Má ngước nhìn vệt ố 4 + nệm loang tròn đúng cỡ đáy nón."""
    cam(c, 2050, Y14, 1.4, nen('toi'))
    nem_loang(c)
    m = nv(c, 'ma', 2350, G + 10, dict(bc='lau_ca', tay_kieu='chong_nanh', nhin=-0.6, nghieng=-6))
    ao_mua(c, m, uot=True)
    t = nv(c, 'bao', 1800, G + 40, dict(bc='vui', tay={1: (40, 10)}, nhin=0.6))
    ra(c)
    mat_nhin(c, S(*m['mat']), S(1850, TT.DOT_Y + 300))
    mat_nhin(c, S(*m['mat']), S(1850, MAT_SALON - 10))
    bb(c, 'Dạ… nhưng **sàn khô re** mà Má! Con **đâu có phạm luật**!', 540, 300, S(*t['dau']), size=40, rong=900)


def k26(c):
    """F2 · Rộng · ánh mắt Má trượt sang trái: NÓN ĐỎ OẰN trên móc."""
    cam(c, 1200, 1150, 1.0, nen('toi'))
    nem_loang(c)
    m = nv(c, 'ma', 1500, G + 10, dict(bc='lau_ca', nhin=-0.9))
    ao_mua(c, m, uot=True)
    t = nv(c, 'bao', 1250, G + 40, dict(bc='so', nhin=-0.9))
    ra(c)
    mat_nhin(c, S(*m['mat']), S(TT.MOC_NON[0], TT.MOC_NON[1] + 70))
    mat_nhin(c, S(*t['mat']), S(TT.MOC_NON[0] + 20, TT.MOC_NON[1] + 90))
    hu.chu_dan(c, 'NÓN CÒN NGUYÊN NƯỚC', None, y=1820)


def k27(c):
    """F3 · Trung · Thanh phóng lên giành nón, giật mạnh → nước ĐỔ ÀO lên chân, loang ra sàn."""
    cam(c, 850, Y14, 1.4, nen('toi', non=False))
    vung_nuoc(c, 830, G + 30, 190, 40)
    t = nv(c, 'bao', 830, G + 20, dict(bc='so', tay={-1: (150, 20), 1: (150, 20)}, nhin=0.2))
    hx, hy = t[1]
    PK.non_bao_hiem(c, hx - 40, hy - 70, 0xFFD8352B, -1, 62)
    c.drawPath(poly([(hx - 70, hy - 10), (hx - 20, hy - 10), (830 - 40, G - 20), (830 - 130, G - 10)]), to(0xB08FC4E6))
    m = nv(c, 'ma', 1180, G + 10, dict(bc='lau_ca', tay_kieu='chong_nanh', nhin=-0.7))
    ao_mua(c, m, uot=True)
    ra(c)
    hu.tuong_thanh(c, 'ÀO!', 300, 1300, size=120, goc=-8)
    bb(c, 'Để… để con cất cho Má!', 420, 300, S(*t['dau']), size=40, rong=600)
    bb(c, 'Ừ. **Giờ thì ướt rồi đó.**', 640, 1700, S(*m['dau']), size=44, rong=620)


# ---------- G · Phạt êm (100–116s)
def k28(c):
    """G1 · Thanh cầm cây lau nhà lau từ cửa vô; Má ngồi salon ăn cháo, Mực cạnh Má."""
    cam(c, 1500, 1300, 1.2, nen('toi', non=False))
    vung_nuoc(c, 1000, G + 30, 120, 28)
    m = nv(c, 'ma', 1650, MAT_SALON, dict(ngoi=True, bc='vui', tay={1: (60, 60)}, nhin=-0.5))
    muc_salon(c, 1900, 0.5)
    t = nv(c, 'bao', 1200, G + 20, dict(bc='so', tay={-1: (40, 30), 1: (40, 30)}, nhin=-0.4))
    c.drawLine(1170, t[1][1] - 120, 1090, G + 30, net(12, 0xFF3E7CC4))
    ra(c)
    hu.icon(c, 'mo_hoi', *S(t['dau'][0] + 60, t['dau'][1] + 30), 1.2)
    hu.chu_dan(c, 'LAU NGUYÊN NHÀ', 'đúng luật đầu phim', y=1800)


def k29(c):
    """G2 · Trung · D5 'tách–xẹt' trên tivi trống · Má đưa tô cháo, hất cằm về ghế đẩu."""
    cam(c, 2250, Y14, 1.4, nen('toi', non=False))
    cot_giot(c, TT.DOT[5], y1=NOC - 20, n=3)
    nhieu_tivi(c)
    m = nv(c, 'ma', 1980, MAT_SALON, dict(ngoi=True, bc='lau_ca', tay={1: (90, 10)}, nhin=0.6))
    t = nv(c, 'bao', 2500, G + 40, dict(bc='so', nhin=-0.6))
    ra(c)
    hu.tuong_thanh(c, 'tách – XẸT', *S(TT.TIVI_X + 40, NOC - 120), size=70, goc=-6)
    bb(c, 'Lau xong rồi thì… **con hứng thế nồi** nghen.', 540, 300, S(*m['dau']), size=40, rong=880)


def k30(c):
    """G3 · Zoom ra · Thanh đứng trên ghế đẩu sát kệ, giơ tô đúng chỗ lòng nồi hồi chiều; Mực ngửa mặt hứng D4."""
    cam(c, 2150, 1150, 1.0, nen('toi', non=False))
    for d in (1, 2, 3):
        thau(c, TT.DOT[d]); cot_giot(c, TT.DOT[d], n=2, y0=G - 400)
    cot_giot(c, TT.DOT[5], y1=NOC - 90, n=2)
    muc_salon(c, 1850, 0.55)
    gy = T5.ghe_nhua(c, TT.TIVI_X, G + 90, 1.5, 3)
    t = nv(c, 'bao', TT.TIVI_X, gy, dict(bc='khoc_nen', tay={-1: (172, 0), 1: (172, 0)}, nhin=0.0), bong=False)
    bx, by = TT.TIVI_X, min(t[1][1], t[-1][1]) - 6                      # tô giơ qua đầu, ngay dưới D5
    to_ = poly([(bx - 60, by - 40), (bx + 60, by - 40), (bx + 36, by), (bx - 36, by)])
    c.drawPath(to_, to(0xFFF6F2EA)); c.drawPath(to_, net(3)); c.drawPath(oval(bx, by - 40, 60, 12), to(0xFFE9DCC0)); c.drawPath(oval(bx, by - 40, 60, 12), net(3))
    m = nv(c, 'ma', 1720, MAT_SALON, dict(ngoi=True, bc='vui', nhin=0.6))
    ra(c)
    bb(c, 'Má ơiii…', 820, 380, S(*t['dau']), size=48, rong=360)
    hu.tuong_thanh(c, 'tách', *S(TT.TIVI_X - 100, NOC - 220), size=60, goc=6)


def k31(c):
    CAM['co'] = False
    hu.end_card(c)


KHUNG = [
    (k01, 'A1 · Rộng · 0s ĐÙNG + tách', 'Má áo mưa chỉ 3 vệt ố · 1-2-3 · "Ướt một giọt, tối lau nguyên nhà!"'),
    (k02, 'A2 · LIA PHẢI · 3 thau', 'Má hất tay về gầm cầu thang'),
    (k03, 'A3 · LIA PHẢI · bếp', 'Lòng nồi gạo vo sẵn · bồn ngập xoong chảo'),
    (k04, 'B1 · Theo Má ra cửa', '"Tới giờ bấm nồi nghen!" · nón của Ba trên móc'),
    (k05, 'B2 · Cận cửa sắt', 'Kéo xuống · ổ khoá CẠCH · "Dạ con biết rồi Má!"'),
    (k06, 'B3 · Rộng · 3/3 đủ', 'Mưa ào · đặt 3 thau tong–tong–tong'),
    (k07, 'B4 · Trung · salon', 'Bật tivi, nằm cạnh Mực · "Dễ ợt!"'),
    (k08, 'C1 · TILT TRẦN', 'RẦM · tôn xê dịch, vụn rỉ (không thoại)'),
    (k09, 'C2 · D4 trúng Mực', 'Nệm loang, nhỏ tong xuống sàn · 4/3'),
    (k10, 'C3 · Quỳ chùi sàn', 'Vạt áo chùi lẹ, ngó trước ngó sau'),
    (k11, 'C4 · LIA TRÁI · nón', 'Mắt lướt qua nón đỏ → giật nón'),
    (k12, 'C5 · Nón hứng D4', 'Đặt nón trên nệm · phù…'),
    (k13, 'C6 · D5 nóc tivi', 'Tách – XẸT nhiễu · ôm đầu · 5/3'),
    (k14, 'C7 · Bếp', 'Bồn ngập xoong → chộp lòng nồi'),
    (k15, 'C8 · Cận nóc tivi', 'Lòng nồi trên tivi · hột gạo văng (gieo)'),
    (k16, 'C9 · Rộng · 5 cột giọt', 'Thanh cười run · nhạc đánh trùm'),
    (k17, 'D1 · Cận lòng nồi', 'Nước đục, vụn rỉ · "Thôi xong…"'),
    (k18, 'D2 · Bếp · vo gạo', 'TÁCH–XẸT → vặn vòi hết cỡ, lố nước'),
    (k19, 'D3 · Cửa khoá · treo nón', '"Lát đổ…" · nón đầy nước trên móc (#31)'),
    (k20, 'D4 · Ngủ quên trên salon', '"Năm chỗ… mà sàn khô re!" · CẮT'),
    (k21, 'E1 · CÙNG KHUNG · tối', 'Cửa sắt RẸT · Thanh giật mình ngồi dậy'),
    (k22, 'E2 · LIA TRÁI · Má vô', '"Sàn khô. Giỏi!" · đi ngang nón không để ý'),
    (k23, 'E3 · Bếp · cơm nhão', '"Nhão như cháo dị?" · "gạo… hút nước"'),
    (k24, 'E4 · Cận · TÁCH hột gạo', '"Gạo leo lên nóc tivi hút hả con?"'),
    (k25, 'F1 · Trung 2 người', '"Con đâu có phạm luật!" · Má nhìn vệt ố 4, nệm'),
    (k26, 'F2 · Rộng · nón trên móc', 'Mắt Má trượt sang nón oằn'),
    (k27, 'F3 · NƯỚC ĐỔ ÀO', 'Thanh giành nón, tự đổ · "Giờ thì ướt rồi đó."'),
    (k28, 'G1 · Lau nhà', 'Má ăn cháo trên salon · Mực cạnh Má'),
    (k29, 'G2 · D5 lại xẹt', '"Con hứng thế nồi nghen."'),
    (k30, 'G3 · Zoom ra · hứng thế nồi', 'Đứng ghế giơ tô · "Má ơiii…"'),
    (k31, 'End card', 'GIA ĐÌNH MIỀN TÂY · ĐĂNG KÝ'),
]


def main():
    od = os.path.join(DIR, 'khung-tap06'); os.makedirs(od, exist_ok=True)
    s = skia.Surface(W, H); anh, cams = [], []
    for i, (fn, *_r) in enumerate(KHUNG):
        CAM['co'] = False
        c = s.getCanvas(); c.clear(0xFFFFFFFF); c.save(); fn(c); c.restore()
        cams.append(dict(CAM) if CAM['co'] else None)
        im = s.makeImageSnapshot(); im.save(os.path.join(od, f'k{i + 1:02d}.png'), skia.kPNG); anh.append(im)
    tw, th, cap_, cot = 270, 480, 90, 8
    hang = (len(anh) + cot - 1) // cot
    SW = 40 + cot * (tw + 24)
    pw = SW - 80; ph = pw * TT.H / TT.W
    top = 150 + ph + 60
    SH = int(top + hang * (th + cap_ + 24))
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    c.drawString('Tập 06 – Mái tôn dột  (BỐI CẢNH TO + KHUNG 9:16 TRƯỢT · 1 lần cắt)', 40, 70, skia.Font(FB, 40), to(0xFF3B2A22))
    c.drawString('Dải trên: toàn cảnh tầng trệt, ô màu = khung cam (số = khung) · vạch vàng đứt = hướng mắt · mũi tên cam = đường đi'
                 ' · nhãn xanh = cam lia', 40, 110, skia.Font(skia.Typeface('Segoe UI'), 24), to(0xFF2E86DE))
    pr = skia.Rect.MakeXYWH(40, 140, pw, ph)
    c.drawImageRect(NEN0, pr, LOC); c.drawRect(pr, net(4))
    k_ = pw / TT.W
    mau = [0xFFD8352B, 0xFF2E86DE, 0xFF2E9A5A, 0xFFE08A1E, 0xFF8E44AD]
    fo = skia.Font(FB, 26)
    for i, cm in enumerate(cams):
        if not cm:
            continue
        col = mau[i % len(mau)]
        r = skia.Rect.MakeXYWH(40 + cm['x0'] * k_, 140 + cm['y0'] * k_, W / cm['z'] * k_, H / cm['z'] * k_)
        r.inset(i % 3 * 3, i % 3 * 3)
        c.drawRect(r, net(3, col))
        c.drawCircle(r.left() + 18, r.top() + 18 + (i % 5) * 34, 17, to(col))
        lb = str(i + 1); c.drawString(lb, r.left() + 18 - fo.measureText(lb) / 2, r.top() + 27 + (i % 5) * 34, fo, to(0xFFFFFFFF))
    fn_ = skia.Font(FB, 20); fr = skia.Font(skia.Typeface('Segoe UI'), 18)
    for i, im in enumerate(anh):
        x = 40 + (i % cot) * (tw + 24); y = top + (i // cot) * (th + cap_ + 24)
        r = skia.Rect.MakeXYWH(x, y, tw, th)
        c.drawImageRect(im, r, LOC); c.drawRect(r, net(4))
        c.drawCircle(x + 24, y + 24, 20, to(mau[i % len(mau)] if cams[i] else 0xFF6B5E52))
        lb = str(i + 1); c.drawString(lb, x + 24 - fo.measureText(lb) / 2, y + 33, fo, to(0xFFFFFFFF))
        _, mo_ta, ghi = KHUNG[i]
        c.drawString(mo_ta, x, y + th + 28, fn_, to(0xFFC0392B))
        dong, cur = [], ''
        for tu in ghi.split():
            if fr.measureText(cur + ' ' + tu) > tw and cur:
                dong.append(cur); cur = tu
            else:
                cur = (cur + ' ' + tu).strip()
        dong.append(cur)
        for j, d in enumerate(dong[:2]):
            c.drawString(d, x, y + th + 52 + j * 22, fr, to(0xFF6B5E52))
    out = os.path.join(DIR, 'storyboard-tap06.png')
    t.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
