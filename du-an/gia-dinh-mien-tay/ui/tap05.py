"""Đạo cụ tập 05 – "Mười con khô". Màu phẳng, mọi khối có viền, không glow. Vẽ theo docs/mau-tap05/.

    kho_ca(c, x, y, s, kieu, goc, L)      khô cá lóc xẻ bướm NHÌN TỪ TRÊN: đầu trên, hai vạt hình chữ U, đuôi giữa dưới
                                          kieu: 'nguyen' | 'dau' (nửa có đầu, vết cắt THẲNG) | 'duoi' | 'gam' (Mực gặm dở)
    nong_tren(c, cx, cy, R, o, L)         nong tre tròn nhìn từ trên + khô xếp 2 hàng × 5 (o = list 10 ô: kieu | None)
    nong_nghieng(c, cx, cy, R, o, L)      nong nhìn nghiêng (góc rộng) – dẹp theo phối cảnh
    ghe_dau_go(c, x, G, s, L)             ghế đẩu gỗ (kê nong)   · ghe_nhua(c, x, G, s, L) ghế nhựa đỏ thấp
    keo(c, x, y, s, goc, L)               cây kéo cán ĐỎ (bằng chứng)
    chai_nuoc_mam(c, x, y, s, L, goc)     chai nước mắm nhãn đỏ
    so_dem(c, n, x, y, size, col)         số đếm nảy cạnh ngón tay
    tay_vao(c, x0, y0, x1, y1, w, ao, L)  cánh tay thò vào khung (cận từ trên) – tay áo màu `ao`
    muc_ngang(c, X, G, s, huong, pha, ngam, chay, L)   con Mực nhìn NGANG: đi/rón rén/chạy, ngậm khô
    muc_nam(c, X, G, s, gam, L)           con Mực nằm trong bóng dù, gặm khô giữa hai chân
    muc_ngoi(c, X, G, s, L, nuoc_mieng)   con Mực ngồi (ve_con_muc) + giọt nước miếng
    python tap05.py → dao-cu-tap05.png
"""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, oval, poly, ve_con_muc  # noqa: E402

FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
FBLACK = skia.Typeface('Segoe UI Black') or FB
VIEN = 0xFF2A2420
THIT, DA, DUOI = 0xFFF0D2B4, 0xFF8C7A6A, 0xFF7A5A44
NONG, NONG_DAN, NONG_VANH = 0xFFE3C98E, 0xFFC9AC6E, 0xFFC79D5A
DEN, MOM, CO_DO = 0xFF2E2826, 0xFF4A403C, 0xFFC0463E


def _k(c, p, col, L):
    c.drawPath(p, to(col)); c.drawPath(p, net(L, VIEN))


# ------------------------------------------------------------------ khô cá lóc
def _than_ca(s):
    """đường viền khô xẻ bướm, tâm (0,0), dài ~200*s: đầu ở y=-100, chỗ đuôi ở y=+100."""
    p = skia.Path()
    p.moveTo(0, -104 * s)
    p.cubicTo(44 * s, -104 * s, 70 * s, -64 * s, 72 * s, -4 * s)       # vai phải
    p.cubicTo(74 * s, 50 * s, 58 * s, 92 * s, 30 * s, 98 * s)           # vạt phải xuống đuôi
    p.quadTo(14 * s, 50 * s, 0, 46 * s)                                  # khe giữa hai vạt
    p.quadTo(-14 * s, 50 * s, -30 * s, 98 * s)
    p.cubicTo(-58 * s, 92 * s, -74 * s, 50 * s, -72 * s, -4 * s)
    p.cubicTo(-70 * s, -64 * s, -44 * s, -104 * s, 0, -104 * s)
    p.close()
    return p


def kho_ca(c, x, y, s=1.0, kieu='nguyen', goc=0, L=3.0):
    """(x, y) = tâm con khô; dài ≈ 210*s px (gồm đuôi). Cắt ngang ở y = +6*s (giữa thân, chỗ to nhất)."""
    c.save(); c.translate(x, y); c.rotate(goc)
    CAT = 6 * s
    vung = None
    if kieu == 'dau':
        vung = skia.Rect.MakeLTRB(-200 * s, -200 * s, 200 * s, CAT)
    elif kieu == 'duoi':
        vung = skia.Rect.MakeLTRB(-200 * s, CAT, 200 * s, 200 * s)
    c.save()
    if vung:
        c.clipRect(vung, doAntiAlias=True)
    than = _than_ca(s)
    if kieu == 'gam':                                       # vết răng bên trái + mất khúc đuôi
        can = skia.Path()
        for i in range(4):
            can.addCircle(-66 * s, -30 * s + i * 22 * s, 15 * s)
        can.addRect(skia.Rect.MakeLTRB(-90 * s, 70 * s, 90 * s, 200 * s))
        than = skia.Op(than, can, skia.PathOp.kDifference_PathOp) or than
    # đuôi (2 thuỳ nâu sẫm ở khe giữa)
    if kieu != 'gam':
        d = skia.Path(); d.moveTo(0, 60 * s); d.quadTo(-26 * s, 96 * s, -18 * s, 118 * s); d.lineTo(0, 104 * s)
        d.lineTo(18 * s, 118 * s); d.quadTo(26 * s, 96 * s, 0, 60 * s); d.close()
        _k(c, d, DUOI, L * 0.8)
    c.drawPath(than, to(DA))                                # viền da xám nâu
    c.save(); c.clipPath(than, doAntiAlias=True)
    c.drawPath(_than_ca(s * 0.80), to(THIT))                # thịt kem hồng
    c.drawPath(oval(0, -78 * s, 22 * s, 26 * s), to(0xFF9C8470))          # đầu
    c.drawCircle(-9 * s, -84 * s, 4 * s, to(VIEN)); c.drawCircle(9 * s, -84 * s, 4 * s, to(VIEN))
    c.drawLine(0, -50 * s, 0, 44 * s, net(4 * s + 1, 0xFFD9B08E))         # sống giữa
    for i in range(5):                                      # thớ thịt xéo
        yy = -40 * s + i * 22 * s
        for sx in (-1, 1):
            c.drawLine(sx * 10 * s, yy, sx * 46 * s, yy + 14 * s, net(2.2 * s + 0.6, 0xFFDDB898))
    c.restore()
    c.drawPath(than, net(L, VIEN))
    c.restore()
    if vung:                                                # vết cắt THẲNG BĂNG (bằng chứng)
        c.drawLine(-62 * s, CAT, 62 * s, CAT, net(L * 1.3, VIEN))
        c.drawLine(-56 * s, CAT + (-3 if kieu == 'dau' else 3) * s, 56 * s, CAT + (-3 if kieu == 'dau' else 3) * s,
                   net(2.5 * s + 1, 0xFFF7E4CF))
    c.restore()


# ------------------------------------------------------------------ nong tre
def _nong_khoi(c, cx, cy, R, ry, L):
    c.drawPath(oval(cx, cy + ry * 0.10, R * 1.02, ry * 1.02), to(0x332A1A10))         # bóng phẳng
    _k(c, oval(cx, cy, R, ry), NONG_VANH, L)                                           # vành dày
    mat = oval(cx, cy, R * 0.92, ry * 0.92)
    c.drawPath(mat, to(NONG))
    c.save(); c.clipPath(mat, doAntiAlias=True)                                        # đan chéo
    buoc = max(10, R * 0.07)
    i = -R * 2
    while i < R * 2:
        c.drawLine(cx + i, cy - R, cx + i + R * 2, cy + R, net(max(1.2, R * 0.006), NONG_DAN))
        c.drawLine(cx + i, cy + R, cx + i + R * 2, cy - R, net(max(1.2, R * 0.006), NONG_DAN))
        i += buoc
    c.restore()
    c.drawPath(mat, net(L * 0.6, 0xFFA8834A))


O_MUOI = ['nguyen'] * 10


def vi_tri_o(cx, cy, R, ry=None):
    """10 ô khô: 2 hàng × 5 – trả về list (x, y)."""
    ry = ry or R
    out = []
    for h in range(2):
        for j in range(5):
            out.append((cx + (j - 2) * R * 0.30, cy + (h - 0.5) * ry * 0.82))
    return out


def nong_tren(c, cx, cy, R=420, o=None, L=4.0, co=None):
    """nong nhìn thẳng từ trên. o = list 10 phần tử ('nguyen'|'dau'|'duoi'|'gam'|None). co = list cỡ riêng từng con."""
    o = O_MUOI if o is None else o
    _nong_khoi(c, cx, cy, R, R, L)
    for i, (x, y) in enumerate(vi_tri_o(cx, cy, R)):
        if i < len(o) and o[i]:
            ss = R / 420 * 0.82 * (co[i] if co else 1.0)
            kho_ca(c, x, y, ss, o[i], goc=(-4, 3, -2, 5, -3, 2, -5, 4, -2, 3)[i], L=L * 0.75)


def nong_nghieng(c, cx, cy, R=110, o=None, L=3.0):
    """nong ở góc rộng: dẹp 0.36 theo chiều sâu. (cx, cy) = tâm mặt nong."""
    o = O_MUOI if o is None else o
    ry = R * 0.36
    c.drawPath(poly([(cx - R, cy), (cx + R, cy), (cx + R * 0.98, cy + ry * 0.32), (cx - R * 0.98, cy + ry * 0.32)]), to(NONG_VANH))
    _nong_khoi(c, cx, cy, R, ry, L)
    for i, (x, y) in enumerate(vi_tri_o(cx, cy, R, ry)):
        if i < len(o) and o[i]:
            c.save(); c.translate(x, y); c.scale(1, 0.40)
            kho_ca(c, 0, 0, R / 420 * 0.82, o[i], L=L * 0.6 / 0.7)
            c.restore()


# ------------------------------------------------------------------ ghế, kéo, chai
def ghe_dau_go(c, x, G, s=1.0, L=3.0):
    """ghế đẩu gỗ cao ~0,45 m (kê nong). Trả về y mặt ghế."""
    h, w = 112 * s, 96 * s
    for sx in (-1, 1):
        c.drawPath(poly([(x + sx * w * 0.40, G - h + 10 * s), (x + sx * w * 0.48, G), (x + sx * w * 0.36, G),
                         (x + sx * w * 0.30, G - h + 10 * s)]), to(0xFF8A5A3A))
        c.drawPath(poly([(x + sx * w * 0.40, G - h + 10 * s), (x + sx * w * 0.48, G), (x + sx * w * 0.36, G),
                         (x + sx * w * 0.30, G - h + 10 * s)]), net(L, VIEN))
    c.drawLine(x - w * 0.42, G - h * 0.35, x + w * 0.42, G - h * 0.35, net(8 * s + 2 * L, VIEN))
    c.drawLine(x - w * 0.42, G - h * 0.35, x + w * 0.42, G - h * 0.35, net(8 * s, 0xFF7A4E30))
    _k(c, skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2, G - h - 4 * s, x + w / 2, G - h + 12 * s), 4, 4)),
       0xFFA8704A, L)
    return G - h


def ghe_nhua(c, x, G, s=1.0, L=3.0, mau=0xFFD8352B):
    """ghế nhựa đỏ thấp (ghế quán cóc). Trả về y mặt ghế."""
    h, w = 78 * s, 84 * s
    p = poly([(x - w / 2, G - h), (x + w / 2, G - h), (x + w * 0.46, G), (x + w * 0.30, G), (x + w * 0.24, G - h * 0.45),
              (x - w * 0.24, G - h * 0.45), (x - w * 0.30, G), (x - w * 0.46, G)])
    _k(c, p, mau, L)
    _k(c, skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w * 0.54, G - h - 8 * s, x + w * 0.54, G - h + 6 * s), 5, 5)),
       0xFFE5483C, L)
    c.drawPath(oval(x, G - h * 0.70, w * 0.12, h * 0.08), to(0xFF9E2A22))
    return G - h - 8 * s


def keo(c, x, y, s=1.0, goc=0, L=3.0, mo=0.0):
    """kéo cán ĐỎ, dài ~150*s; (x, y) = chốt kéo."""
    c.save(); c.translate(x, y); c.rotate(goc)
    for sx in (-1, 1):
        a = sx * (4 + mo * 14)
        c.save(); c.rotate(a)
        l = poly([(0, -6 * s), (80 * s, -2 * s), (82 * s, 1 * s), (0, 6 * s)])
        _k(c, l, 0xFFD8DDE0, L * 0.8)
        c.restore()
        c.save(); c.rotate(-a)
        c.drawLine(0, 0, -30 * s, sx * 12 * s, net(8 * s + 2 * L * 0.8, VIEN)); c.drawLine(0, 0, -30 * s, sx * 12 * s, net(8 * s, 0xFFD8352B))
        _k(c, oval(-48 * s, sx * 20 * s, 22 * s, 14 * s), 0xFFD8352B, L * 0.8)
        c.drawPath(oval(-48 * s, sx * 20 * s, 12 * s, 6 * s), to(0xFFF4EEE4))
        c.drawPath(oval(-48 * s, sx * 20 * s, 12 * s, 6 * s), net(L * 0.5, VIEN))
        c.restore()
    c.drawCircle(0, 0, 5 * s, to(0xFF8A9096)); c.drawCircle(0, 0, 5 * s, net(L * 0.6, VIEN))
    c.restore()


def chai_nuoc_mam(c, x, y, s=1.0, L=3.0, goc=0):
    """(x, y) = đáy chai; cao ~170*s."""
    c.save(); c.translate(x, y); c.rotate(goc)
    p = skia.Path(); p.moveTo(-26 * s, 0); p.lineTo(-26 * s, -100 * s); p.quadTo(-26 * s, -124 * s, -10 * s, -134 * s)
    p.lineTo(-10 * s, -160 * s); p.lineTo(10 * s, -160 * s); p.lineTo(10 * s, -134 * s); p.quadTo(26 * s, -124 * s, 26 * s, -100 * s)
    p.lineTo(26 * s, 0); p.close()
    _k(c, p, 0xFFA8602A, L)
    _k(c, skia.Path().addRect(skia.Rect.MakeLTRB(-26 * s, -88 * s, 26 * s, -36 * s)), 0xFFD8352B, L * 0.7)
    c.drawRect(skia.Rect.MakeLTRB(-20 * s, -70 * s, 20 * s, -56 * s), to(0xFFF2C14E))
    _k(c, skia.Path().addRect(skia.Rect.MakeLTRB(-12 * s, -176 * s, 12 * s, -158 * s)), 0xFFD8352B, L * 0.7)
    c.restore()


def so_dem(c, n, x, y, size=120, col=0xFFFFD43B):
    f = skia.Font(FBLACK, size); s = str(n); w = f.measureText(s)
    p = skia.Paint(Color=VIEN, Style=skia.Paint.kStroke_Style, StrokeWidth=size * 0.14, AntiAlias=True,
                   StrokeJoin=skia.Paint.kRound_Join)
    c.drawString(s, x - w / 2, y, f, p); c.drawString(s, x - w / 2, y, f, to(col))


def tay_vao(c, x0, y0, x1, y1, w=70, ao=0xFF5E9A6E, da=0xFFE9B994, L=5.0, nam=True):
    """cánh tay từ mép khung (x0,y0) tới bàn tay (x1,y1) – cận từ trên xuống."""
    dx, dy = x1 - x0, y1 - y0; d = math.hypot(dx, dy) or 1
    mx, my = x0 + dx * 0.45, y0 + dy * 0.45
    c.drawLine(x0, y0, x1, y1, net(w + 2 * L, VIEN)); c.drawLine(x0, y0, x1, y1, net(w, da))
    c.drawLine(x0 - dx / d * 60, y0 - dy / d * 60, mx, my, net(w * 1.35 + 2 * L, VIEN))
    c.drawLine(x0 - dx / d * 60, y0 - dy / d * 60, mx, my, net(w * 1.35, ao))
    r = w * (0.78 if nam else 0.70)
    c.drawPath(oval(x1, y1, r, r * 0.86), to(da)); c.drawPath(oval(x1, y1, r, r * 0.86), net(L, VIEN))
    ux, uy = dx / d, dy / d
    for i in (-1, 0, 1):                                   # ngón
        px, py = -uy * i * r * 0.42, ux * i * r * 0.42
        c.drawLine(x1 + px + ux * r * 0.55, y1 + py + uy * r * 0.55, x1 + px + ux * r * 0.95, y1 + py + uy * r * 0.95,
                   net(L * 0.7, 0xFFB07A5A))


# ------------------------------------------------------------------ con Mực (nhìn ngang)
def _chan(c, x, G, y0, goc, dai, L, w):
    ex = x + math.sin(math.radians(goc)) * dai; ey = y0 + math.cos(math.radians(goc)) * dai
    c.drawLine(x, y0, ex, ey, net(w + 2 * L, VIEN)); c.drawLine(x, y0, ex, ey, net(w, DEN))
    c.drawPath(oval(ex + w * 0.25, ey - w * 0.15, w * 0.62, w * 0.40), to(DEN))
    c.drawPath(oval(ex + w * 0.25, ey - w * 0.15, w * 0.62, w * 0.40), net(L, VIEN))


def muc_ngang(c, X, G, s=1.0, huong=1, pha=0.0, ngam=None, chay=False, ron=False, L=3.5, nuoc_mieng=False):
    """con Mực đứng/đi nhìn ngang. huong 1 = quay PHẢI. pha 0..1 = chu kỳ bước. ron = rón rén (thân hạ, cổ vươn).
    ngam = kiểu khô đang ngậm ('nguyen'|'gam'). Cao lưng ~ 92*s, dài ~ 200*s."""
    c.save(); c.translate(X, 0); c.scale(huong, 1); c.translate(-X, 0)
    r = 50 * s
    ha = r * (0.35 if ron else 0)
    nay = -abs(math.sin(pha * math.pi * 2)) * r * (0.35 if chay else 0.08)
    ty = G - r * 1.75 + ha + nay                                         # tâm thân
    ca = math.sin(pha * math.pi * 2) * (34 if chay else 20)
    w = r * 0.32
    # chân phía xa (đậm hơn chút)
    for dx, g in ((-r * 0.85, -ca), (r * 0.75, ca)):
        _chan(c, X + dx, G, ty + r * 0.2, g * 0.8 + 4, r * 1.55 - ha * 0.6, L, w * 0.9)
    # đuôi
    d = skia.Path(); d.moveTo(X - r * 1.25, ty - r * 0.15)
    d.quadTo(X - r * 1.9, ty - r * (1.1 if not ron else 0.2), X - r * 1.75, ty - r * (1.55 if not ron else 0.5))
    c.drawPath(d, net(w * 0.8 + 2 * L, VIEN)); c.drawPath(d, net(w * 0.8, DEN))
    # thân
    than = oval(X, ty, r * 1.40, r * 0.62)
    c.drawPath(than, to(DEN)); c.drawPath(than, net(L, VIEN))
    c.drawPath(oval(X + r * 0.1, ty + r * 0.30, r * 0.9, r * 0.22), to(0xFF3C3431))
    # chân phía gần
    for dx, g in ((-r * 0.70, ca), (r * 0.90, -ca)):
        _chan(c, X + dx, G, ty + r * 0.2, g, r * 1.55 - ha * 0.6, L, w)
    # đầu
    hx, hy = X + r * 1.55, ty - r * (0.55 if ron else 0.95)
    if ron:
        hx += r * 0.25
    c.drawLine(X + r * 0.95, ty - r * 0.2, hx - r * 0.2, hy + r * 0.2, net(r * 0.75 + 2 * L, VIEN))
    c.drawLine(X + r * 0.95, ty - r * 0.2, hx - r * 0.2, hy + r * 0.2, net(r * 0.75, DEN))
    c.drawLine(X + r * 0.80, ty - r * 0.05, hx - r * 0.35, hy + r * 0.45, net(r * 0.22 + 2 * L, VIEN))
    c.drawLine(X + r * 0.80, ty - r * 0.05, hx - r * 0.35, hy + r * 0.45, net(r * 0.22, CO_DO))    # vòng cổ
    c.drawPath(oval(hx, hy, r * 0.62, r * 0.55), to(DEN)); c.drawPath(oval(hx, hy, r * 0.62, r * 0.55), net(L, VIEN))
    mom = oval(hx + r * 0.55, hy + r * 0.12, r * 0.38, r * 0.25)
    c.drawPath(mom, to(MOM)); c.drawPath(mom, net(L, VIEN))
    c.drawPath(oval(hx + r * 0.90, hy + r * 0.02, r * 0.10, r * 0.08), to(0xFF111111))
    tai = skia.Path(); tai.moveTo(hx - r * 0.15, hy - r * 0.45); tai.quadTo(hx - r * 0.65, hy - r * 0.35, hx - r * 0.50, hy + r * 0.30)
    tai.quadTo(hx - r * 0.25, hy + r * 0.05, hx + r * 0.05, hy - r * 0.35); tai.close()
    c.drawPath(tai, to(0xFF1E1918)); c.drawPath(tai, net(L, VIEN))
    c.drawPath(oval(hx + r * 0.22, hy - r * 0.15, r * 0.14, r * 0.16), to(0xFFFFFFFF))
    c.drawPath(oval(hx + r * 0.22, hy - r * 0.15, r * 0.14, r * 0.16), net(L * 0.6, VIEN))
    c.drawCircle(hx + r * 0.27, hy - r * 0.13, r * 0.07, to(0xFF111111))
    if nuoc_mieng:
        c.drawPath(oval(hx + r * 0.60, hy + r * 0.52, r * 0.07, r * 0.14), to(0xFF8FD3F0))
        c.drawPath(oval(hx + r * 0.60, hy + r * 0.52, r * 0.07, r * 0.14), net(L * 0.5, VIEN))
    if ngam:
        kho_ca(c, hx + r * 0.95, hy + r * 0.35, s * 0.42, ngam, goc=-75, L=L * 0.8)
    c.restore()


def muc_nam(c, X, G, s=1.0, gam=True, L=3.5, huong=1):
    """con Mực nằm sấp nhìn ngang, đầu cúi gặm khô kẹp giữa hai chân trước."""
    c.save(); c.translate(X, 0); c.scale(huong, 1); c.translate(-X, 0)
    r = 50 * s
    ty = G - r * 0.62
    d = skia.Path(); d.moveTo(X - r * 1.3, ty + r * 0.1); d.quadTo(X - r * 2.0, ty + r * 0.2, X - r * 2.2, ty - r * 0.3)
    c.drawPath(d, net(r * 0.26 + 2 * L, VIEN)); c.drawPath(d, net(r * 0.26, DEN))
    than = oval(X, ty, r * 1.45, r * 0.62)
    c.drawPath(than, to(DEN)); c.drawPath(than, net(L, VIEN))
    c.drawPath(oval(X - r * 0.9, G - r * 0.22, r * 0.55, r * 0.24), to(DEN)); c.drawPath(oval(X - r * 0.9, G - r * 0.22, r * 0.55, r * 0.24), net(L, VIEN))
    for dy in (0, -6 * s):
        c.drawPath(oval(X + r * 1.6, G - r * 0.15 + dy, r * 0.60, r * 0.17), to(DEN))
        c.drawPath(oval(X + r * 1.6, G - r * 0.15 + dy, r * 0.60, r * 0.17), net(L, VIEN))
    if gam:
        kho_ca(c, X + r * 2.05, G - r * 0.30, s * 0.40, 'gam', goc=90, L=L * 0.8)
    hx, hy = X + r * 1.45, ty - r * 0.35
    c.drawPath(oval(hx, hy, r * 0.62, r * 0.52), to(DEN)); c.drawPath(oval(hx, hy, r * 0.62, r * 0.52), net(L, VIEN))
    c.drawLine(hx - r * 0.45, hy + r * 0.40, hx - r * 0.1, hy + r * 0.52, net(r * 0.20 + 2 * L, VIEN))
    c.drawLine(hx - r * 0.45, hy + r * 0.40, hx - r * 0.1, hy + r * 0.52, net(r * 0.20, CO_DO))
    mom = oval(hx + r * 0.52, hy + r * 0.28, r * 0.36, r * 0.24)
    c.drawPath(mom, to(MOM)); c.drawPath(mom, net(L, VIEN))
    tai = skia.Path(); tai.moveTo(hx - r * 0.15, hy - r * 0.42); tai.quadTo(hx - r * 0.65, hy - r * 0.3, hx - r * 0.45, hy + r * 0.32)
    tai.quadTo(hx - r * 0.22, hy + r * 0.05, hx + r * 0.05, hy - r * 0.32); tai.close()
    c.drawPath(tai, to(0xFF1E1918)); c.drawPath(tai, net(L, VIEN))
    c.drawLine(hx + r * 0.10, hy - r * 0.10, hx + r * 0.38, hy - r * 0.12, net(L * 1.1, 0xFFF4EEE4))   # mắt híp sướng
    c.restore()


def muc_ngoi(c, X, G, s=1.0, L=3.5, nuoc_mieng=True):
    ve_con_muc(c, X, G, s=s, L=L)
    if nuoc_mieng:
        r = 60 * s
        hx, hy = X - r * 0.05, G - r * 2.75
        c.drawPath(oval(hx + r * 0.32, hy + r * 0.95, r * 0.09, r * 0.17), to(0xFF8FD3F0))
        c.drawPath(oval(hx + r * 0.32, hy + r * 0.95, r * 0.09, r * 0.17), net(L * 0.5, VIEN))


def main():
    W, H = 1600, 1300
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFF6F1E7)
    f = skia.Font(FB, 26)
    for i, k_ in enumerate(('nguyen', 'dau', 'duoi', 'gam')):
        kho_ca(c, 110 + i * 190, 160, 0.8, k_, L=3.5)
        c.drawString(k_, 70 + i * 190, 290, f, to(VIEN))
    o = ['nguyen'] * 10; o[3] = 'dau'; o[7] = 'duoi'
    nong_tren(c, 1150, 330, 300, o, L=4)
    c.drawString('nong từ trên (cận) – sau mánh: ô 4 nửa đầu, ô 8 nửa đuôi', 860, 670, f, to(VIEN))
    G = 900
    y = ghe_dau_go(c, 160, G, 1.0)
    nong_nghieng(c, 160, y - 6, 120)
    ghe_nhua(c, 330, G, 1.0)
    keo(c, 330, G - 92, 0.55, goc=-10)
    chai_nuoc_mam(c, 430, G)
    c.drawString('nong nghiêng + ghế đẩu · ghế nhựa + kéo · nước mắm', 40, G + 50, f, to(VIEN))
    keo(c, 640, 800, 1.2, goc=-20, mo=0.6)
    so_dem(c, 9, 820, 860)
    tay_vao(c, 980, 1000, 900, 820)
    for i, (fn, kw) in enumerate(((muc_ngoi, {}), (muc_ngang, dict(pha=0.0)), (muc_ngang, dict(pha=0.25, ron=True)),
                                  (muc_ngang, dict(pha=0.35, chay=True, ngam='nguyen')), (muc_nam, {}))):
        fn(c, 150 + i * 300, 1220, 0.9, **kw)
    c.drawString('Mực: ngồi thèm · đi · rón rén · chạy ngậm khô · nằm gặm', 40, 1280, f, to(VIEN))
    out = os.path.join(DIR, 'dao-cu-tap05.png')
    s.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
