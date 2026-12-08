"""Kiểu C (tay chân ống mềm) – 5 biến thể C1..C5, bản nâng cấp.
Chạy:  python ve_thu_c.py  → bang-kieu-c.png
"""
import math, os
import skia
from ve_thu import p_to, p_net, poly, oval, doan, chu, DIR

TRANG = 0xFFFFFFFF


def toi(col, k=0.82):
    a = (col >> 24) & 255
    r, g, b = [int(((col >> s) & 255) * k) for s in (16, 8, 0)]
    return (a << 24) | (r << 16) | (g << 8) | b


BIEN_THE = {
    'C1': dict(ten='C1 · Gốc chỉnh', mo='mắt tròn to, nét đen vừa',
               dau=3.4, hw=1.00, dang='tron', chan=0.33, than_w=0.95, chi_w=0.030, tay_r=0.032,
               L=5.0, net=0xFF1E1A1A, mat='tron', bong=False,
               da=0xFFF1C49E, ao_ma=0xFF8E6BAA, ao_bao=0xFF3D8FD6, quan_bao=0xFFC9A46A),
    'C2': dict(ten='C2 · Mắt bầu dục, đầu hạt đậu', mo='mặt phúng phính, rất "hoạt hình"',
               dau=3.2, hw=1.05, dang='hat_dau', chan=0.32, than_w=0.92, chi_w=0.030, tay_r=0.033,
               L=5.0, net=0xFF1E1A1A, mat='bau_duc', bong=True,
               da=0xFFF3C7A2, ao_ma=0xFF9C5B8E, ao_bao=0xFFE0633F, quan_bao=0xFF3E5C8C),
    'C3': dict(ten='C3 · Nét dày, tay chân bự', mo='chắc nịch, đọc rõ nhất trên điện thoại',
               dau=3.0, hw=1.08, dang='tron', chan=0.30, than_w=1.00, chi_w=0.042, tay_r=0.040,
               L=7.0, net=0xFF1E1A1A, mat='tron', bong=True,
               da=0xFFEFBF96, ao_ma=0xFF7E63A8, ao_bao=0xFF2F9E8F, quan_bao=0xFFC79A5E),
    'C4': dict(ten='C4 · Thanh mảnh, chân dài', mo='ra dáng teen hơn, đi đứng đẹp',
               dau=3.9, hw=0.94, dang='dai', chan=0.38, than_w=0.92, chi_w=0.024, tay_r=0.027,
               L=4.2, net=0xFF1E1A1A, mat='cham', bong=False,
               da=0xFFF0C29B, ao_ma=0xFF8A6FB0, ao_bao=0xFF3D8FD6, quan_bao=0xFF6E7B5A),
    'C5': dict(ten='C5 · Màu chiều miền Tây', mo='viền nâu, màu dịu, ấm như nắng chiều',
               dau=3.3, hw=1.02, dang='hat_dau', chan=0.33, than_w=0.95, chi_w=0.031, tay_r=0.033,
               L=5.0, net=0xFF3B2A22, mat='tron', bong=True,
               da=0xFFE9B994, ao_ma=0xFFA65A4C, ao_bao=0xFF5E9A6E, quan_bao=0xFFD1B07A),
}


class But:
    def __init__(self, c, V):
        self.c, self.V, self.L, self.N = c, V, V['L'], V['net']

    def net(self, w, col=None, corner=0):
        return p_net(w, self.N if col is None else col, corner)

    def khoi(self, path, col, corner=0, bong=None):
        self.c.drawPath(path, p_to(col, corner))
        if bong is not None and self.V['bong']:
            self.c.save(); self.c.clipPath(path, doAntiAlias=True)
            self.c.drawPath(bong, p_to(toi(col)))
            self.c.restore()
        self.c.drawPath(path, self.net(self.L, corner=corner))

    def ong(self, pts, w, col, cong=True):
        p = skia.Path(); p.moveTo(*pts[0])
        if cong and len(pts) == 3:
            p.quadTo(*pts[1], *pts[2])
        else:
            for q in pts[1:]:
                p.lineTo(*q)
        self.c.drawPath(p, self.net(w + 2 * self.L))
        self.c.drawPath(p, p_net(w, col))
        return p

    def ban_tay(self, x, y, r, col, huong=1):
        # ngón cái nhỏ rồi lòng bàn tay (găng tay hoạt hình)
        self.khoi(oval(x + huong * r * 0.75, y - r * 0.35, r * 0.42, r * 0.36), col)
        self.khoi(oval(x, y, r, r * 0.9), col)


# ------------------------------------------------------------------ đầu
def duong_dau(V, cx, cy, w, h):
    p = skia.Path()
    if V['dang'] == 'hat_dau':   # trên hẹp, má phúng phính
        p.moveTo(cx, cy - h / 2)
        p.cubicTo(cx + w * 0.42, cy - h / 2, cx + w * 0.52, cy - h * 0.05, cx + w * 0.50, cy + h * 0.15)
        p.cubicTo(cx + w * 0.47, cy + h * 0.45, cx + w * 0.22, cy + h / 2, cx, cy + h / 2)
        p.cubicTo(cx - w * 0.22, cy + h / 2, cx - w * 0.47, cy + h * 0.45, cx - w * 0.50, cy + h * 0.15)
        p.cubicTo(cx - w * 0.52, cy - h * 0.05, cx - w * 0.42, cy - h / 2, cx, cy - h / 2)
        p.close()
    elif V['dang'] == 'dai':
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), w * 0.45, h * 0.40))
    else:
        p.addOval(skia.Rect.MakeLTRB(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return p


def ve_mat(B, ai, cx, cy, w, h):
    V, c, L = B.V, B.c, B.L
    den = p_to(B.N)
    kieu = V['mat']
    ey = cy + h * 0.06
    if kieu == 'cham':
        dx, rx, ry = w * 0.17, w * 0.045, h * 0.065
    elif kieu == 'bau_duc':
        dx, rx, ry = w * 0.15, w * 0.10, h * 0.16
    else:
        dx, rx, ry = w * 0.17, w * 0.125, h * 0.13
    for s in (-1, 1):
        ex = cx + s * dx
        if kieu == 'cham':
            c.drawPath(oval(ex, ey, rx, ry), den)
            c.drawCircle(ex - rx * 0.3, ey - ry * 0.4, rx * 0.35, p_to(TRANG))
            if ai == 'ma':
                c.drawLine(ex - rx * 1.6, ey - ry * 0.2, ex + rx * 1.6, ey - ry * 0.2, B.net(L * 0.9))
        else:
            c.drawPath(oval(ex, ey, rx, ry), p_to(TRANG))
            c.drawPath(oval(ex, ey, rx, ry), B.net(L * 0.8))
            lech = rx * 0.35 if ai == 'ma' else -rx * 0.15
            c.drawCircle(ex + lech, ey + ry * 0.18, rx * 0.40, den)
            c.drawCircle(ex + lech - rx * 0.14, ey + ry * 0.05, rx * 0.12, p_to(TRANG))
            if ai == 'ma':   # mí sụp nửa mắt – ánh nhìn "radar"
                pa = skia.Path()
                pa.addArc(skia.Rect.MakeLTRB(ex - rx, ey - ry, ex + rx, ey + ry), 180, 180)
                pa.lineTo(ex - rx, ey - ry * 0.05); pa.close()
                c.drawPath(pa, p_to(V['da'])); c.drawPath(pa, B.net(L * 0.8))
                c.drawLine(ex + s * rx * 0.85, ey - ry * 0.1, ex + s * rx * 1.25, ey - ry * 0.35, B.net(L * 0.7))  # mi
        # mày
        nang = ai == 'ma' and s > 0
        yb = ey - ry - h * (0.10 if nang else 0.05)
        pa = skia.Path(); pa.moveTo(ex - rx * 0.9, yb + h * 0.02); pa.quadTo(ex, yb - h * 0.03, ex + rx * 0.9, yb + h * (0.0 if nang else 0.02))
        c.drawPath(pa, B.net(L * 1.3))
        # má hồng
        c.drawPath(oval(ex + s * w * 0.08, ey + ry + h * 0.07, w * 0.07, h * 0.035), p_to(0x55EF6F6F))
    # mũi nhỏ
    c.drawPath(oval(cx + w * 0.01, cy + h * 0.21, w * 0.025, h * 0.018), p_to(toi(V['da'], 0.75)))
    # miệng
    pa = skia.Path()
    my = cy + h * 0.30
    if ai == 'ma':
        pa.moveTo(cx - w * 0.09, my + h * 0.01); pa.quadTo(cx + w * 0.02, my + h * 0.025, cx + w * 0.09, my - h * 0.02)
        c.drawPath(pa, B.net(L * 0.95))
    else:
        pa.moveTo(cx - w * 0.12, my - h * 0.03); pa.quadTo(cx, my + h * 0.14, cx + w * 0.12, my - h * 0.03); pa.close()
        c.drawPath(pa, p_to(0xFF8E3434))
        c.save(); c.clipPath(pa, doAntiAlias=True)
        c.drawPath(oval(cx, my + h * 0.09, w * 0.07, h * 0.04), p_to(0xFFE07A7A))
        c.restore()
        c.drawPath(pa, B.net(L * 0.85))


# ------------------------------------------------------------------ tóc
def toc_bao(B, cx, cy, w, h):
    col = 0xFF231C1A
    c, L = B.c, B.L
    # chỏm tóc vểnh (cowlick)
    pa = skia.Path(); pa.moveTo(cx + w * 0.02, cy - h * 0.48)
    pa.cubicTo(cx + w * 0.05, cy - h * 0.70, cx + w * 0.22, cy - h * 0.72, cx + w * 0.20, cy - h * 0.62)
    pa.cubicTo(cx + w * 0.15, cy - h * 0.62, cx + w * 0.12, cy - h * 0.55, cx + w * 0.12, cy - h * 0.47)
    pa.close()
    B.khoi(pa, col)
    p = skia.Path()
    r = skia.Rect.MakeLTRB(cx - w * 0.55, cy - h * 0.57, cx + w * 0.55, cy + h * 0.45)
    p.arcTo(r, 160, 220, True)
    # mái lởm chởm 4 lọn, hơi lệch sang phải
    pts = [(0.52, 0.02), (0.40, -0.12), (0.30, -0.02), (0.18, -0.22), (0.02, -0.06), (-0.10, -0.22),
           (-0.26, -0.08), (-0.36, -0.20), (-0.50, 0.04)]
    for x, y in pts:
        p.lineTo(cx + w * x, cy + h * y)
    p.close()
    B.khoi(p, col, corner=6)
    # tóc mai
    for s in (-1, 1):
        B.khoi(poly([(cx + s * w * 0.50, cy - h * 0.05), (cx + s * w * 0.45, cy + h * 0.14), (cx + s * w * 0.40, cy - h * 0.02)]), col, corner=3)
    # vệt bóng tóc
    c.drawLine(cx - w * 0.25, cy - h * 0.36, cx - w * 0.08, cy - h * 0.42, p_net(L * 1.2, 0xFF55443F))


def toc_ma(B, cx, cy, w, h, sau=False):
    col = 0xFF2A1F1C
    if sau:   # búi tóc + cây trâm
        B.c.drawLine(cx + w * 0.22, cy - h * 0.62, cx + w * 0.62, cy - h * 0.38, B.net(B.L * 2.2))
        B.c.drawLine(cx + w * 0.22, cy - h * 0.62, cx + w * 0.62, cy - h * 0.38, p_net(B.L * 0.9, 0xFFC99A3E))
        B.khoi(oval(cx + w * 0.40, cy - h * 0.42, w * 0.22, h * 0.20), col)
        B.c.drawLine(cx + w * 0.30, cy - h * 0.48, cx + w * 0.47, cy - h * 0.36, p_net(B.L * 0.8, 0xFF55443F))
        return
    p = skia.Path()
    r = skia.Rect.MakeLTRB(cx - w * 0.54, cy - h * 0.56, cx + w * 0.54, cy + h * 0.46)
    p.arcTo(r, 168, 204, True)
    p.lineTo(cx + w * 0.50, cy + h * 0.10)
    p.quadTo(cx + w * 0.38, cy - h * 0.25, cx + w * 0.06, cy - h * 0.36)
    p.quadTo(cx - w * 0.36, cy - h * 0.28, cx - w * 0.50, cy + h * 0.12)
    p.close()
    B.khoi(p, col)
    B.c.drawLine(cx - w * 0.30, cy - h * 0.40, cx - w * 0.12, cy - h * 0.45, p_net(B.L * 1.2, 0xFF55443F))


# ------------------------------------------------------------------ khăn rằn
def khan_ran(B, path, o):
    c = B.c
    c.save(); c.clipPath(path, doAntiAlias=True)
    c.drawPaint(p_to(0xFFF4F1EA))
    b = path.getBounds()
    nx, ny = int(b.width() / o) + 2, int(b.height() / o) + 2
    for i in range(ny):
        for j in range(nx):
            if (i + j) % 2 == 0:
                c.drawRect(skia.Rect.MakeXYWH(b.left() + j * o, b.top() + i * o, o, o), p_to(0xFF26221F))
    c.restore()
    c.drawPath(path, B.net(B.L))


# ------------------------------------------------------------------ người
def ve_nguoi(c, V, ai, X, G, T):
    B = But(c, V)
    L = B.L
    hh = T / V['dau']; hw = hh * V['hw']
    hcx, hcy = X, G - T + hh / 2
    chan_dai = T * V['chan']
    hong_y = G - chan_dai
    than_top = hcy + hh / 2 - hh * 0.10
    tw = hw * V['than_w']
    cw = T * V['chi_w']; tr = T * V['tay_r']
    da = V['da']
    if ai == 'bao':
        ao, quan, quan_dai, dep = V['ao_bao'], V['quan_bao'], False, 0xFF4BAF6A
    else:
        ao, quan, quan_dai, dep = V['ao_ma'], 0xFF2E2B33, True, 0xFFB0463E

    # ---- chân (ống mềm) + dép
    for s in (-1, 1):
        hip = (X + s * tw * 0.22, hong_y - cw * 0.5)
        mid = (X + s * tw * 0.30, hong_y + chan_dai * 0.5)
        ankle = (X + s * tw * 0.26, G - cw * 0.7)
        B.ong([hip, mid, ankle], cw * (1.25 if quan_dai else 1.0), quan if quan_dai else da)
        if quan_dai:   # gấu quần
            B.khoi(poly([(ankle[0] - cw * 0.9, ankle[1] - cw * 0.9), (ankle[0] + cw * 0.9, ankle[1] - cw * 0.9),
                         (ankle[0] + cw * 1.0, ankle[1] - cw * 0.1), (ankle[0] - cw * 1.0, ankle[1] - cw * 0.1)]), quan, corner=3)
        fx = ankle[0] + s * cw * 0.9
        B.khoi(oval(fx, G - cw * 0.22, cw * 2.0, cw * 0.48), dep)                       # đế dép
        B.khoi(oval(fx, G - cw * 0.78, cw * 1.55, cw * 0.66), da)                         # bàn chân
        c.drawLine(fx - cw * 1.3, G - cw * 0.78, fx + cw * 1.3, G - cw * 0.78, p_net(cw * 0.5, dep))  # quai
        
    if not quan_dai:  # quần short
        q = poly([(X - tw * 0.46, hong_y - cw * 1.4), (X + tw * 0.46, hong_y - cw * 1.4),
                  (X + tw * 0.52, hong_y + chan_dai * 0.30), (X + tw * 0.06, hong_y + chan_dai * 0.30),
                  (X, hong_y + cw * 0.6),
                  (X - tw * 0.06, hong_y + chan_dai * 0.30), (X - tw * 0.52, hong_y + chan_dai * 0.30)])
        B.khoi(q, quan, corner=6, bong=oval(X + tw * 0.55, hong_y, tw * 0.15, chan_dai))
    else:
        B.khoi(poly([(X - tw * 0.44, hong_y - cw * 1.2), (X + tw * 0.44, hong_y - cw * 1.2),
                     (X + tw * 0.46, hong_y + cw * 0.8), (X - tw * 0.46, hong_y + cw * 0.8)]), quan, corner=8)

    if ai == 'ma':
        toc_ma(B, hcx, hcy, hw, hh, sau=True)

    # ---- thân áo
    day = hong_y + (chan_dai * 0.15 if ai == 'ma' else -cw * 0.6)
    vai = tw * 0.47
    than = skia.Path()
    than.moveTo(X - vai, than_top)
    than.lineTo(X + vai, than_top)
    than.cubicTo(X + tw * 0.56, than_top + (day - than_top) * 0.2, X + tw * 0.55, day - (day - than_top) * 0.3, X + tw * 0.55, day)
    than.lineTo(X - tw * 0.55, day)
    than.cubicTo(X - tw * 0.55, day - (day - than_top) * 0.3, X - tw * 0.56, than_top + (day - than_top) * 0.2, X - vai, than_top)
    than.close()
    bong = oval(X + tw * 0.62, (than_top + day) / 2, tw * 0.22, (day - than_top) * 0.8)
    B.khoi(than, ao, corner=tw * 0.12, bong=bong)
    if ai == 'ma':
        # túi áo bà ba + nút + xẻ tà
        for s in (-1, 1):
            tx = X + s * tw * 0.26
            ty = than_top + (day - than_top) * 0.66
            c.drawRoundRect(skia.Rect.MakeXYWH(tx - tw * 0.11, ty, tw * 0.22, (day - than_top) * 0.17), 6, 6, B.net(L * 0.6))
            c.drawLine(X + s * tw * 0.47, day, X + s * tw * 0.45, day - (day - than_top) * 0.2, B.net(L * 0.7))
        for i in range(4):
            c.drawCircle(X, than_top + (day - than_top) * (0.2 + i * 0.13), max(3, cw * 0.17), p_to(0xFFF2E6D8))
        c.drawLine(X, than_top + 6, X, day - 6, p_net(L * 0.45, toi(ao, 0.6)))
    else:
        # hình in trên áo thun: con cá
        fy = than_top + (day - than_top) * 0.55
        fish = skia.Path()
        fish.moveTo(X - tw * 0.16, fy)
        fish.quadTo(X - tw * 0.02, fy - tw * 0.13, X + tw * 0.12, fy)
        fish.quadTo(X - tw * 0.02, fy + tw * 0.13, X - tw * 0.16, fy)
        fish.close()
        c.drawPath(fish, p_to(0xFFF4E9D0))
        c.drawPath(poly([(X + tw * 0.10, fy), (X + tw * 0.22, fy - tw * 0.08), (X + tw * 0.22, fy + tw * 0.08)]), p_to(0xFFF4E9D0))
        c.drawCircle(X - tw * 0.09, fy - tw * 0.02, max(2, tw * 0.018), p_to(toi(ao, 0.5)))

    # ---- khăn rằn quàng cổ (Má)
    if ai == 'ma':
        o = max(5, tw * 0.055)
        vong = skia.Path()
        vong.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(X - vai * 0.95, than_top - cw * 0.9, X + vai * 0.95, than_top + cw * 1.3), cw * 1.2, cw * 1.2))
        mot = poly([(X - tw * 0.30, than_top), (X - tw * 0.10, than_top), (X - tw * 0.14, than_top + (day - than_top) * 0.55), (X - tw * 0.32, than_top + (day - than_top) * 0.50)])
        khan_ran(B, mot, o)
        khan_ran(B, vong, o)
        for k in range(4):
            x = X - tw * 0.31 + k * tw * 0.055
            y0 = than_top + (day - than_top) * (0.50 + 0.012 * k)
            c.drawLine(x, y0, x - 1, y0 + cw * 0.9, B.net(L * 0.55))

    # ---- tay (ống mềm)
    vy = than_top + cw * 0.9
    if ai == 'bao':
        tay = [((X - vai * 0.92, vy), (X - tw * 0.85, vy + (day - vy) * 0.55), (X - tw * 0.68, day + cw * 0.6), -1),
               ((X + vai * 0.92, vy), (X + tw * 0.95, vy + (day - vy) * 0.85), (X + tw * 0.20, vy + (day - vy) * 0.42), -1)]
    else:   # chống nạnh
        tay = [((X + s * vai * 0.92, vy), (X + s * tw * 1.30, vy + (day - vy) * 0.20), (X + s * tw * 0.52, hong_y - cw * 0.6), -s)
               for s in (-1, 1)]
    for k, (a, m, b, hg) in enumerate(tay):
        B.ong([a, m, b], cw, da if ai == 'bao' else ao)
        if ai == 'bao':   # tay áo ngắn
            ong = skia.Path(); ong.moveTo(*a); ong.quadTo(*doan(a, m, 0.35), *doan(a, m, 0.5))
            c.drawPath(ong, B.net(cw * 1.9 + 2 * L)); c.drawPath(ong, p_net(cw * 1.9, ao))
        else:             # cổ tay áo
            cu = doan(m, b, 0.82)
            c.drawCircle(*cu, cw * 0.75, p_to(ao)); c.drawCircle(*cu, cw * 0.75, B.net(L * 0.8))
        if ai == 'bao' and k == 1:   # điện thoại
            dt = skia.Rect.MakeXYWH(b[0] - tr * 0.9, b[1] - tr * 2.4, tr * 1.6, tr * 2.7)
            c.drawRoundRect(dt, tr * 0.3, tr * 0.3, p_to(0xFF2C3440)); c.drawRoundRect(dt, tr * 0.3, tr * 0.3, B.net(L * 0.8))
            c.drawRoundRect(skia.Rect.MakeXYWH(dt.left() + tr * 0.18, dt.top() + tr * 0.22, tr * 1.24, tr * 1.6), 4, 4, p_to(0xFF8FD3F0))
        B.ban_tay(b[0], b[1], tr, da, hg)

    # ---- đầu
    for s in (-1, 1):
        B.khoi(oval(hcx + s * hw * 0.48, hcy + hh * 0.08, hw * 0.10, hh * 0.12), da)
    B.khoi(duong_dau(V, hcx, hcy, hw, hh), da)
    (toc_bao if ai == 'bao' else toc_ma)(B, hcx, hcy, hw, hh)
    ve_mat(B, ai, hcx, hcy, hw, hh)


def main():
    CW, CH = 1000, 1000
    W, H = CW * 3, CH * 2
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    c.clear(0xFFF6F1E7)
    for i, (k, V) in enumerate(BIEN_THE.items()):
        col, row = (i % 3, i // 3) if i < 3 else (i - 3 + 0.5, 1)
        x0, y0 = col * CW, row * CH
        c.save(); c.translate(x0, y0)
        chu(c, V['ten'], CW / 2, 70, 44)
        chu(c, V['mo'], CW / 2, 118, 28, 0xFF6B5E52, dam=False)
        G = CH - 70
        c.drawLine(80, G + 4, CW - 80, G + 4, p_net(3, 0xFFCFC3B0))
        ve_nguoi(c, V, 'ma', CW * 0.30, G, 700)
        ve_nguoi(c, V, 'bao', CW * 0.72, G, 670)
        c.restore()
    out = os.path.join(DIR, 'bang-kieu-c.png')
    surf.makeImageSnapshot().save(out, skia.kPNG)
    print(out)


if __name__ == '__main__':
    main()
