"""Vẽ thử phong cách nhân vật ĐỦ TAY CHÂN cho series gia đình miền Tây.
Mỗi nhân vật = các khối rời (đầu, thân, cánh tay trên/dưới, bàn tay, đùi, cẳng, bàn chân)
→ sau này gắn khớp xoay để làm chuyển động (rig cut-out).

Chạy:  python ve_thu.py   → ra bang-phong-cach.png
"""
import math, os
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
NET = 0xFF1E1A1A          # màu nét viền
DA = 0xFFF1C49E           # da (rám nắng nhẹ miền Tây)
DA_TOI = 0xFFE0A985
NEN = 0xFFF6F1E7


# ------------------------------------------------------------------ nét cơ bản
def p_to(col, corner=0):
    p = skia.Paint(Color=col, AntiAlias=True)
    if corner:
        p.setPathEffect(skia.CornerPathEffect.Make(corner))
    return p


def p_net(w, col=NET, corner=0):
    p = skia.Paint(Color=col, AntiAlias=True, Style=skia.Paint.kStroke_Style,
                   StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                   StrokeJoin=skia.Paint.kRound_Join)
    if corner:
        p.setPathEffect(skia.CornerPathEffect.Make(corner))
    return p


def khoi(c, path, col, L, corner=0):
    """Khối tô màu + viền."""
    c.drawPath(path, p_to(col, corner))
    c.drawPath(path, p_net(L, corner=corner))


def poly(pts):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return p


def oval(cx, cy, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    return p


def chi(c, pts, w, col, L, mem=False):
    """Chi (tay/chân) dạng ống: viền đen dày rồi tô màu bên trong.
    mem=True: cong mềm kiểu 'ống cao su' (không thấy khuỷu)."""
    p = skia.Path()
    p.moveTo(*pts[0])
    if mem and len(pts) == 3:
        p.quadTo(*pts[1], *pts[2])
    else:
        for q in pts[1:]:
            p.lineTo(*q)
    c.drawPath(p, p_net(w + 2 * L))
    c.drawPath(p, p_net(w, col))


def doan(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ------------------------------------------------------------------ phong cách
PHONG_CACH = {
    'A': dict(ten='A · Chibi tròn (2,6 đầu)', mo='dễ thương, dễ làm chuyển động nhất',
              dau=2.6, hw=1.10, chan=0.27, than_w=0.80, chi_w=0.060, tay_r=0.040,
              L=6.0, mem=False, mat='chibi', co=False),
    'B': dict(ten='B · Sitcom gia đình (4,5 đầu)', mo='ra dáng người thật, teen ra teen',
              dau=4.5, hw=0.86, chan=0.45, than_w=1.30, chi_w=0.036, tay_r=0.024,
              L=4.5, mem=False, mat='sitcom', co=True),
    'C': dict(ten='C · Tay chân ống mềm (3,4 đầu)', mo='hài, lém, cử động dẻo như cao su',
              dau=3.4, hw=1.00, chan=0.33, than_w=0.95, chi_w=0.028, tay_r=0.032,
              L=5.0, mem=True, mat='mat_to', co=False),
}


# ------------------------------------------------------------------ mặt
def ve_mat(c, kieu, cx, cy, w, h, L, ai):
    den = p_to(NET)
    trang = p_to(0xFFFFFFFF)
    if kieu == 'chibi':
        dx, ey = w * 0.21, cy + h * 0.10
        for s in (-1, 1):
            ex = cx + s * dx
            if ai == 'ma':
                # mắt hơi híp, ánh nhìn "radar"
                c.drawPath(oval(ex, ey, w * 0.058, h * 0.075), den)
                c.drawCircle(ex - w * 0.018, ey - h * 0.03, w * 0.020, trang)
                c.drawLine(ex - w * 0.07, ey - h * 0.07, ex + w * 0.07, ey - h * 0.10 if s > 0 else ey - h * 0.055,
                           p_net(L * 0.9))  # mí trên
            else:
                c.drawPath(oval(ex, ey, w * 0.065, h * 0.09), den)
                c.drawCircle(ex - w * 0.02, ey - h * 0.035, w * 0.024, trang)
                c.drawCircle(ex + w * 0.02, ey + h * 0.03, w * 0.010, trang)
            c.drawPath(oval(ex + s * w * 0.02, ey + h * 0.13, w * 0.06, h * 0.03), p_to(0x55F07A7A))
        # mày
        for s in (-1, 1):
            x0 = cx + s * dx
            nang = (ai == 'ma' and s > 0)
            yb = cy - h * (0.10 if nang else 0.05)
            pa = skia.Path(); pa.moveTo(x0 - w * 0.07, yb + h * 0.015); pa.quadTo(x0, yb - h * 0.03, x0 + w * 0.07, yb + h * 0.015)
            c.drawPath(pa, p_net(L * 0.9))
        # miệng
        pa = skia.Path()
        if ai == 'ma':
            pa.moveTo(cx - w * 0.06, cy + h * 0.25); pa.quadTo(cx + w * 0.02, cy + h * 0.28, cx + w * 0.08, cy + h * 0.22)
        else:
            pa.moveTo(cx - w * 0.08, cy + h * 0.22); pa.quadTo(cx, cy + h * 0.32, cx + w * 0.08, cy + h * 0.22); pa.close()
            c.drawPath(pa, p_to(0xFFB5443F))
        c.drawPath(pa, p_net(L * 0.8))
    elif kieu == 'sitcom':
        dx, ey = w * 0.20, cy + h * 0.02
        for s in (-1, 1):
            ex = cx + s * dx
            c.drawPath(oval(ex, ey, w * 0.075, h * 0.06), trang)
            c.drawPath(oval(ex, ey, w * 0.075, h * 0.06), p_net(L * 0.7))
            c.drawPath(oval(ex + w * 0.012, ey + h * 0.005, w * 0.035, h * 0.045), den)
            nang = (ai == 'ma' and s > 0)
            yb = ey - h * (0.15 if nang else 0.11)
            c.drawLine(ex - w * 0.09, yb + (h * 0.01 if s < 0 else 0), ex + w * 0.09, yb + (0 if s < 0 else h * 0.01),
                       p_net(L * 1.4, 0xFF2A2020))
        # mũi
        pa = skia.Path(); pa.moveTo(cx + w * 0.01, cy + h * 0.06); pa.quadTo(cx - w * 0.05, cy + h * 0.16, cx + w * 0.02, cy + h * 0.16)
        c.drawPath(pa, p_net(L * 0.8, 0xFF8A5A40))
        pa = skia.Path()
        if ai == 'ma':
            pa.moveTo(cx - w * 0.08, cy + h * 0.27); pa.quadTo(cx + w * 0.02, cy + h * 0.29, cx + w * 0.10, cy + h * 0.24)
            c.drawPath(pa, p_net(L * 0.9))
        else:
            pa.moveTo(cx - w * 0.11, cy + h * 0.24); pa.quadTo(cx, cy + h * 0.36, cx + w * 0.11, cy + h * 0.24); pa.close()
            c.drawPath(pa, p_to(0xFFFFFFFF)); c.drawPath(pa, p_net(L * 0.8))
    else:  # mat_to
        dx, ey = w * 0.17, cy + h * 0.02
        for s in (-1, 1):
            ex = cx + s * dx
            c.drawPath(oval(ex, ey, w * 0.13, h * 0.14), trang)
            c.drawPath(oval(ex, ey, w * 0.13, h * 0.14), p_net(L * 0.8))
            lech = w * 0.05 if ai == 'ma' else -w * 0.03
            c.drawCircle(ex + lech, ey + h * 0.03, w * 0.045, den)
            if ai == 'ma':  # mí sụp nửa mắt
                pa = skia.Path(); pa.addArc(skia.Rect.MakeLTRB(ex - w * 0.13, ey - h * 0.14, ex + w * 0.13, ey + h * 0.14), 180, 180)
                pa.close(); c.drawPath(pa, p_to(DA)); c.drawPath(pa, p_net(L * 0.8))
        pa = skia.Path()
        if ai == 'ma':
            pa.moveTo(cx - w * 0.10, cy + h * 0.30); pa.lineTo(cx + w * 0.08, cy + h * 0.28)
        else:
            pa.moveTo(cx - w * 0.12, cy + h * 0.25); pa.quadTo(cx, cy + h * 0.40, cx + w * 0.12, cy + h * 0.25)
        c.drawPath(pa, p_net(L * 0.9))


# ------------------------------------------------------------------ tóc
def toc_bao(c, cx, cy, w, h, L, col=0xFF231C1A):
    # vài chỏm dựng trên đỉnh
    for dxr, dyr, g in ((-0.18, -0.52, -20), (0.05, -0.58, 5), (0.25, -0.50, 25)):
        bx, by = cx + w * dxr, cy + h * dyr
        a = math.radians(g - 90)
        dinh = (bx + math.cos(a) * h * 0.22, by + math.sin(a) * h * 0.22)
        khoi(c, poly([(bx - w * 0.12, by + h * 0.12), dinh, (bx + w * 0.12, by + h * 0.12)]), col, L, corner=4)
    p = skia.Path()
    r = skia.Rect.MakeLTRB(cx - w * 0.55, cy - h * 0.56, cx + w * 0.55, cy + h * 0.46)
    p.arcTo(r, 168, 204, True)
    # mái răng cưa
    xs = [cx + w * 0.53, cx + w * 0.36, cx + w * 0.22, cx + w * 0.05, cx - w * 0.12, cx - w * 0.30, cx - w * 0.47, cx - w * 0.53]
    yl = cy - h * 0.18
    for i, x in enumerate(xs):
        p.lineTo(x, yl + (h * 0.12 if i % 2 else 0) + (h * 0.10 if i in (0, len(xs) - 1) else 0))
    p.close()
    khoi(c, p, col, L, corner=3)


def toc_ma(c, cx, cy, w, h, L, col=0xFF2A1F1C):
    p = skia.Path()
    r = skia.Rect.MakeLTRB(cx - w * 0.54, cy - h * 0.55, cx + w * 0.54, cy + h * 0.47)
    p.arcTo(r, 172, 196, True)
    p.quadTo(cx + w * 0.30, cy - h * 0.30, cx + w * 0.04, cy - h * 0.34)   # rẽ ngôi
    p.quadTo(cx - w * 0.32, cy - h * 0.28, cx - w * 0.53, cy + h * 0.02)
    p.close()
    khoi(c, p, col, L, corner=3)


def bui_toc(c, cx, cy, w, h, L, col=0xFF2A1F1C):
    khoi(c, oval(cx + w * 0.40, cy - h * 0.36, w * 0.21, h * 0.19), col, L)


# ------------------------------------------------------------------ nhân vật
def ve_nguoi(c, ai, pc, X, G, T):
    P = PHONG_CACH[pc]
    L = P['L']
    hh = T / P['dau']
    hw = hh * P['hw']
    hcx, hcy = X, G - T + hh / 2
    chan_dai = T * P['chan']
    hong_y = G - chan_dai
    than_top = hcy + hh / 2 + (T * 0.025 if P['co'] else -hh * 0.10)
    tw = hw * P['than_w']
    cw = T * P['chi_w']
    tr = T * P['tay_r']
    mem = P['mem']

    if ai == 'bao':
        ao, ong_tay_ngan, quan, quan_dai, dep = 0xFF3D8FD6, True, 0xFFC9A46A, False, 0xFF4BAF6A
    else:
        ao, ong_tay_ngan, quan, quan_dai, dep = 0xFF8E6BAA, False, 0xFF2E2B33, True, 0xFFB0463E

    # ---- chân
    for s in (-1, 1):
        hip = (X + s * tw * 0.24, hong_y - cw * 0.3)
        goi = (X + s * tw * 0.27, hong_y + chan_dai * 0.5)
        co_chan = (X + s * tw * 0.29, G - cw * 0.55)
        chi(c, [hip, goi, co_chan], cw * 1.05, DA if not quan_dai else quan, L, mem)
        if not quan_dai:  # ống quần short
            chi(c, [hip, doan(hip, goi, 0.75)], cw * 1.55, quan, L)
        # bàn chân + dép
        fx = co_chan[0] + s * cw * 0.45
        khoi(c, oval(fx, G - cw * 0.12, cw * 1.05, cw * 0.32), dep, L)
        khoi(c, oval(fx, G - cw * 0.45, cw * 0.70, cw * 0.38), DA, L)
        c.drawLine(fx - cw * 0.55, G - cw * 0.40, fx + cw * 0.55, G - cw * 0.40, p_net(cw * 0.28, dep))
    if not quan_dai:  # lưng quần short
        khoi(c, poly([(X - tw * 0.46, hong_y - cw * 0.9), (X + tw * 0.46, hong_y - cw * 0.9),
                      (X + tw * 0.48, hong_y + cw * 0.5), (X - tw * 0.48, hong_y + cw * 0.5)]), quan, L, corner=8)
    else:
        khoi(c, poly([(X - tw * 0.44, hong_y - cw * 0.9), (X + tw * 0.44, hong_y - cw * 0.9),
                      (X + tw * 0.45, hong_y + cw * 0.6), (X - tw * 0.45, hong_y + cw * 0.6)]), quan, L, corner=8)

    # ---- búi tóc (sau đầu)
    if ai == 'ma':
        bui_toc(c, hcx, hcy, hw, hh, L)

    # ---- thân áo
    if P['co']:
        chi(c, [(X, hcy + hh * 0.35), (X, than_top + cw * 0.5)], hw * 0.32, DA, L)
    day = hong_y + (chan_dai * 0.12 if ai == 'ma' else cw * 0.2)
    vai = tw * 0.5
    than = poly([(X - vai, than_top), (X + vai, than_top), (X + tw * 0.53, day), (X - tw * 0.53, day)])
    khoi(c, than, ao, L, corner=tw * 0.18)
    if ai == 'ma':  # nút áo bà ba + xẻ tà
        for i in range(4):
            y = than_top + (day - than_top) * (0.18 + i * 0.18)
            c.drawCircle(X + tw * 0.06, y, max(2.5, cw * 0.14), p_to(0xFFEDE3F2))
        c.drawLine(X + tw * 0.06, than_top + 4, X + tw * 0.06, day - 4, p_net(L * 0.45, 0xFF5E4475))
        for s in (-1, 1):
            c.drawLine(X + s * tw * 0.40, day, X + s * tw * 0.37, day - (day - than_top) * 0.22, p_net(L * 0.6))
    else:  # cổ áo thun + chữ
        pa = skia.Path(); pa.addArc(skia.Rect.MakeLTRB(X - tw * 0.16, than_top - tw * 0.10, X + tw * 0.16, than_top + tw * 0.12), 0, 180)
        c.drawPath(pa, p_net(L * 0.7))

    # ---- khăn rằn của Má (vắt vai)
    if ai == 'ma':
        a0 = (X - vai * 0.95, than_top + cw * 0.2)
        dai = (day - than_top) * 0.9
        kw = tw * 0.20
        khan = poly([(a0[0] - kw * 0.3, a0[1] - kw * 0.2), (a0[0] + kw * 0.9, a0[1] - kw * 0.2),
                     (a0[0] + kw * 1.1, a0[1] + dai), (a0[0] + kw * 0.0, a0[1] + dai)])
        c.save(); c.clipPath(khan, doAntiAlias=True)
        c.drawPaint(p_to(0xFFF4F1EA))
        o = kw * 0.33
        for i in range(-2, 40):
            for j in range(-2, 12):
                if (i + j) % 2 == 0:
                    c.drawRect(skia.Rect.MakeXYWH(a0[0] - kw + j * o, a0[1] - kw + i * o, o, o), p_to(0xFF26221F))
        c.restore()
        c.drawPath(khan, p_net(L))
        for k in range(5):  # tua khăn
            x = a0[0] + kw * (0.05 + k * 0.25)
            c.drawLine(x, a0[1] + dai, x + 2, a0[1] + dai + kw * 0.45, p_net(L * 0.5))

    # ---- tay
    vy = than_top + cw * 0.55
    if ai == 'bao':
        # tay trái buông, tay phải cầm điện thoại trước ngực
        tay = [
            [(X - vai * 0.82, vy), (X - tw * 0.66, vy + (day - vy) * 0.50), (X - tw * 0.62, day - cw * 0.2)],
            [(X + vai * 0.82, vy), (X + tw * 0.72, vy + (day - vy) * 0.55), (X + tw * 0.18, vy + (day - vy) * 0.42)],
        ]
    else:
        # chống nạnh hai tay – dáng "boss"
        tay = [
            [(X + s * vai * 0.82, vy), (X + s * tw * 0.92, vy + (day - vy) * 0.42), (X + s * tw * 0.50, day - cw * 0.9)]
            for s in (-1, 1)
        ]
    for k, t in enumerate(tay):
        chi(c, t, cw, DA if ong_tay_ngan else ao, L, mem)
        if ong_tay_ngan:
            chi(c, [t[0], doan(t[0], t[1], 0.55)], cw * 1.5, ao, L)
        if ai == 'bao' and k == 1:  # điện thoại
            dt = skia.Rect.MakeXYWH(t[2][0] - tr * 1.0, t[2][1] - tr * 2.3, tr * 1.6, tr * 2.6)
            c.drawRoundRect(dt, tr * 0.3, tr * 0.3, p_to(0xFF2C3440))
            c.drawRoundRect(dt, tr * 0.3, tr * 0.3, p_net(L * 0.8))
        khoi(c, oval(t[2][0], t[2][1], tr, tr * 0.92), DA, L)

    # ---- đầu
    for s in (-1, 1):  # tai
        khoi(c, oval(hcx + s * hw * 0.49, hcy + hh * 0.06, hw * 0.09, hh * 0.11), DA, L)
    dau = skia.Path()
    dau.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hcx - hw / 2, hcy - hh / 2, hcx + hw / 2, hcy + hh / 2),
                                       hw * 0.46, hh * 0.48))
    khoi(c, dau, DA, L)
    if ai == 'bao':
        toc_bao(c, hcx, hcy, hw, hh, L)
    else:
        toc_ma(c, hcx, hcy, hw, hh, L)
    ve_mat(c, P['mat'], hcx, hcy, hw, hh, L, ai)


# ------------------------------------------------------------------ bảng
def chu(c, s, x, y, size, col=NET, dam=True):
    tf = skia.Typeface('Segoe UI', skia.FontStyle.Bold() if dam else skia.FontStyle.Normal())
    f = skia.Font(tf, size)
    wdt = f.measureText(s)
    c.drawString(s, x - wdt / 2, y, f, p_to(col))


def main():
    CW, CH = 1000, 1080
    W, H = CW * 3, CH
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    c.clear(NEN)
    for i, pc in enumerate('ABC'):
        x0 = i * CW
        if i:
            c.drawLine(x0, 40, x0, H - 40, p_net(2, 0xFFD9CFBF))
        P = PHONG_CACH[pc]
        chu(c, P['ten'], x0 + CW / 2, 80, 46)
        chu(c, P['mo'], x0 + CW / 2, 132, 30, 0xFF6B5E52, dam=False)
        G = H - 110
        c.drawLine(x0 + 60, G + 4, x0 + CW - 60, G + 4, p_net(3, 0xFFCFC3B0))
        ve_nguoi(c, 'ma', pc, x0 + CW * 0.30, G, 720)
        ve_nguoi(c, 'bao', pc, x0 + CW * 0.72, G, 690)
        chu(c, 'Má', x0 + CW * 0.30, H - 40, 34, 0xFF6B5E52)
        chu(c, 'Bảo (lớp 8)', x0 + CW * 0.72, H - 40, 34, 0xFF6B5E52)
    out = os.path.join(DIR, 'bang-phong-cach.png')
    surf.makeImageSnapshot().save(out, skia.kPNG)
    print(out)


if __name__ == '__main__':
    main()
