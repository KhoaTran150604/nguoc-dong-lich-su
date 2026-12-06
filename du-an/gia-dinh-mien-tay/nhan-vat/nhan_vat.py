"""Bộ vẽ nhân vật – series Gia đình miền Tây.
Phong cách chốt 29/11/2026: kiểu C (tay chân ống mềm), đầu to ~2,9 đầu, THÂN QUẢ LÊ, ĐẦU ĐÈ THÂN.
Persona + gu ăn mặc: ../persona.md

    python nhan_vat.py          → ca-nha.png + <ma>.png (nền trong) cho từng người
"""
import math, os, sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
NET = 0xFF3B2A22            # viền nâu đậm (bảng màu chiều miền Tây)
TRANG = 0xFFFFFFFF


# =================================================================== bút cơ bản
def to(col, corner=0):
    p = skia.Paint(Color=col, AntiAlias=True)
    if corner:
        p.setPathEffect(skia.CornerPathEffect.Make(corner))
    return p


def net(w, col=NET, corner=0):
    p = skia.Paint(Color=col, AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    if corner:
        p.setPathEffect(skia.CornerPathEffect.Make(corner))
    return p


def toi(col, k=0.82):
    a = (col >> 24) & 255
    r, g, b = [int(((col >> s) & 255) * k) for s in (16, 8, 0)]
    return (a << 24) | (r << 16) | (g << 8) | b


def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close(); return p


def oval(cx, cy, rx, ry):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); return p


def doan(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


class But:
    def __init__(self, c, L):
        self.c, self.L = c, L

    def khoi(self, path, col, corner=0, bong=None, hoa=None):
        c = self.c
        c.drawPath(path, to(col, corner))
        if hoa or bong is not None:
            c.save(); c.clipPath(path, doAntiAlias=True)
            if hoa:
                hoa_van(c, path.getBounds(), *hoa)
            if bong is not None:
                c.drawPath(bong, to(0x26000000))
            c.restore()
        c.drawPath(path, net(self.L, corner=corner))

    def ong(self, pts, w, col, hoa=None):
        p = skia.Path(); p.moveTo(*pts[0])
        if len(pts) == 3:
            p.quadTo(*pts[1], *pts[2])
        else:
            for q in pts[1:]:
                p.lineTo(*q)
        self.c.drawPath(p, net(w + 2 * self.L))
        self.c.drawPath(p, net(w, col))
        if hoa:
            # tô hoa văn trong lòng ống
            vung = skia.Path(); net(w).getFillPath(p, vung)
            self.c.save(); self.c.clipPath(vung, doAntiAlias=True)
            hoa_van(self.c, vung.getBounds(), *hoa)
            self.c.restore()
        return p

    def ban_tay(self, x, y, r, col, huong=1):
        self.khoi(oval(x + huong * r * 0.75, y - r * 0.35, r * 0.42, r * 0.36), col)
        self.khoi(oval(x, y, r, r * 0.9), col)


def hoa_van(c, b, col, buoc, kieu='hoa'):
    """hoa nhí rải đều (đồ bộ)."""
    r = buoc * 0.22
    j = 0
    y = b.top() - buoc
    while y < b.bottom() + buoc:
        x = b.left() - buoc + (buoc / 2 if j % 2 else 0)
        while x < b.right() + buoc:
            if kieu == 'hoa':
                for k in range(5):
                    a = k * 2 * math.pi / 5
                    c.drawCircle(x + math.cos(a) * r, y + math.sin(a) * r, r * 0.75, to(col))
                c.drawCircle(x, y, r * 0.6, to(0xFFF6E7B0))
            else:   # chấm bi
                c.drawCircle(x, y, r * 0.9, to(col))
            x += buoc
        y += buoc * 0.85; j += 1


def khan_ran(c, path, o, L):
    c.save(); c.clipPath(path, doAntiAlias=True)
    c.drawPaint(to(0xFFF2EEE4))
    b = path.getBounds()
    for i in range(int(b.height() / o) + 2):
        for j in range(int(b.width() / o) + 2):
            if (i + j) % 2 == 0:
                c.drawRect(skia.Rect.MakeXYWH(b.left() + j * o, b.top() + i * o, o, o), to(0xFF2A2420))
    c.restore()
    c.drawPath(path, net(L))


# =================================================================== thân quả lê
def than_qua_le(X, top, bot, a, b, bung=0.0):
    """a = nửa bề ngang vai, b = nửa bề ngang hông, bung = độ phình bụng."""
    h = bot - top
    p = skia.Path()
    p.moveTo(X - a, top)
    p.lineTo(X + a, top)
    p.cubicTo(X + a * 1.35 + b * bung, top + h * 0.25, X + b * (1.12 + bung), top + h * 0.62, X + b * 1.0, bot - h * 0.08)
    p.quadTo(X + b * 0.97, bot, X + b * 0.78, bot)
    p.lineTo(X - b * 0.78, bot)
    p.quadTo(X - b * 0.97, bot, X - b * 1.0, bot - h * 0.08)
    p.cubicTo(X - b * (1.12 + bung), top + h * 0.62, X - a * 1.35 - b * bung, top + h * 0.25, X - a, top)
    p.close()
    return p


# =================================================================== mặt
def ve_mat(B, S, cx, cy, w, h):
    c, L = B.c, B.L
    M = S['mat']
    da = S['da']
    if M.get('chi_mo_hoi'):
        gx, gy = cx + w * 0.42, cy - h * 0.22
        g = skia.Path(); g.moveTo(gx, gy - h * 0.10); g.quadTo(gx + w * 0.07, gy + h * 0.02, gx, gy + h * 0.04)
        g.quadTo(gx - w * 0.07, gy + h * 0.02, gx, gy - h * 0.10); g.close()
        c.drawPath(g, to(0xFFA8DDF2)); c.drawPath(g, net(L * 0.7))
        c.drawCircle(gx - w * 0.015, gy - h * 0.005, w * 0.012, to(TRANG))
        return
    ey = cy + h * 0.07
    rx, ry = w * M.get('mat_r', 0.12), h * M.get('mat_r', 0.12) * 1.08
    dx = w * 0.17
    nhin = M.get('nhin', 0.0)
    for s in (-1, 1):
        ex = cx + s * dx
        kieu = M['mat']
        if kieu == 'nhay' and s > 0:
            kieu = 'hip'
        if M.get('chop', 0) > 0.5 and kieu != 'hip':
            kieu = 'nham'
        if kieu == 'nham':
            pa = skia.Path(); pa.moveTo(ex - rx, ey + ry * 0.1); pa.quadTo(ex, ey + ry * 0.55, ex + rx, ey + ry * 0.1)
            c.drawPath(pa, net(L * 1.1))
        elif kieu == 'hip':
            pa = skia.Path(); pa.moveTo(ex - rx, ey + ry * 0.2); pa.quadTo(ex, ey - ry * 0.9, ex + rx, ey + ry * 0.2)
            c.drawPath(pa, net(L * 1.1))
        elif M.get('mat_chi'):   # mắt hột nhãn nhỏ (dì Năm) – khác mắt to của Má
            c.drawPath(oval(ex + rx * nhin * 0.3, ey + ry * 0.1, rx * 0.42, ry * 0.5), to(0xFF2A1E1A))
            c.drawCircle(ex + rx * nhin * 0.3 - rx * 0.12, ey - ry * 0.05, rx * 0.12, to(TRANG))
            if kieu in ('tron',) and M.get('dong_tu', 0.42) < 0.3:   # ngạc nhiên: thêm vòng mí
                c.drawPath(oval(ex, ey + ry * 0.1, rx * 0.62, ry * 0.7), net(L * 0.7))
        else:
            c.drawPath(oval(ex, ey, rx, ry), to(TRANG)); c.drawPath(oval(ex, ey, rx, ry), net(L * 0.8))
            px = ex + rx * nhin
            c.drawCircle(px, ey + ry * 0.15, rx * M.get('dong_tu', 0.42), to(0xFF2A1E1A))
            c.drawCircle(px - rx * 0.15, ey - ry * 0.02, rx * 0.13, to(TRANG))
            if M.get('long_lanh'):
                c.drawCircle(px + rx * 0.15, ey + ry * 0.32, rx * 0.07, to(TRANG))
            if kieu == 'luom':
                pa = skia.Path(); pa.addArc(skia.Rect.MakeLTRB(ex - rx, ey - ry, ex + rx, ey + ry), 180, 180)
                pa.lineTo(ex - rx, ey - ry * 0.02); pa.close()
                c.drawPath(pa, to(da)); c.drawPath(pa, net(L * 0.85))
            if kieu == 'lo':   # lo lắng: mí trên xệ phía trong
                pa = skia.Path(); pa.moveTo(ex - rx * 1.05, ey - ry * (0.75 if s > 0 else 0.2))
                pa.lineTo(ex + rx * 1.05, ey - ry * (0.2 if s > 0 else 0.75)); pa.lineTo(ex + rx * 1.05, ey - ry * 1.2); pa.lineTo(ex - rx * 1.05, ey - ry * 1.2); pa.close()
                c.save(); c.clipPath(oval(ex, ey, rx, ry), doAntiAlias=True); c.drawPath(pa, to(da)); c.restore()
                c.drawLine(ex - rx, ey - ry * (0.75 if s > 0 else 0.2), ex + rx, ey - ry * (0.2 if s > 0 else 0.75), net(L * 0.85))
        if M.get('mi'):
            c.drawLine(ex + s * rx * 0.8, ey - ry * 0.35, ex + s * rx * 1.25, ey - ry * 0.6, net(L * 0.75))
            c.drawLine(ex + s * rx * 0.95, ey - ry * 0.05, ex + s * rx * 1.35, ey - ry * 0.15, net(L * 0.75))
        # mày
        may = M.get('may', 'thuong')
        yb = ey - ry - h * 0.05
        pa = skia.Path()
        if may == 'nhuong' and s > 0:
            yb -= h * 0.05
        if may == 'cao':
            yb -= h * 0.07
        if may == 'gian':
            pa.moveTo(ex - s * rx * 0.9, yb + h * 0.05); pa.quadTo(ex, yb, ex + s * rx * 0.9, yb - h * 0.03)
        elif may == 'lo':
            pa.moveTo(ex - s * rx * 0.9, yb - h * 0.035); pa.quadTo(ex, yb - h * 0.01, ex + s * rx * 0.9, yb + h * 0.02)
        else:
            pa.moveTo(ex - rx * 0.9, yb + h * 0.02); pa.quadTo(ex, yb - h * 0.03, ex + rx * 0.9, yb + h * 0.02)
        c.drawPath(pa, net(L * (2.6 if M.get('may_ram') else 1.3), M.get('mau_may', NET)))
        # má hồng
        c.drawPath(oval(ex + s * w * 0.08, ey + ry + h * 0.07, w * 0.07, h * 0.035), to(0x55EF6F6F))
        # nếp nhăn đuôi mắt
        if M.get('nhan'):
            for k in (-1, 1):
                c.drawLine(ex + s * rx * 1.2, ey + k * ry * 0.15, ex + s * rx * 1.6, ey + k * ry * 0.45, net(L * 0.6, toi(da, 0.6)))
    if M.get('nhan'):
        for k in range(2):
            y = cy - h * (0.30 + k * 0.06)
            c.drawLine(cx - w * 0.12, y, cx + w * 0.12, y, net(L * 0.6, toi(da, 0.65)))
    # mũi
    c.drawPath(oval(cx + w * 0.01, cy + h * 0.21, w * 0.028, h * 0.02), to(toi(da, 0.72)))
    if M.get('not_ruoi'):   # nốt ruồi trên mép (dì Năm)
        c.drawCircle(cx + w * 0.15, cy + h * 0.25, w * 0.022, to(0xFF3A2A22))
    if M.get('bong_tai'):
        for s in (-1, 1):
            bx, by = cx + s * w * 0.49, cy + h * 0.20
            c.drawCircle(bx, by, w * 0.04, to(0xFFE8B83A)); c.drawCircle(bx, by, w * 0.04, net(L * 0.7))
    # ria mép
    if M.get('ria'):
        pa = skia.Path(); pa.moveTo(cx, cy + h * 0.25)
        pa.cubicTo(cx - w * 0.08, cy + h * 0.21, cx - w * 0.16, cy + h * 0.26, cx - w * 0.17, cy + h * 0.31)
        pa.quadTo(cx - w * 0.07, cy + h * 0.29, cx, cy + h * 0.28)
        pa.quadTo(cx + w * 0.07, cy + h * 0.29, cx + w * 0.17, cy + h * 0.31)
        pa.cubicTo(cx + w * 0.16, cy + h * 0.26, cx + w * 0.08, cy + h * 0.21, cx, cy + h * 0.25)
        pa.close()
    # miệng
    my = cy + h * (0.33 if M.get('ria') else 0.30)
    mieng = M.get('mieng', 'cuoi')
    son = M.get('son')
    pa2 = skia.Path()
    if mieng == 'nhech':
        pa2.moveTo(cx - w * 0.09, my + h * 0.01); pa2.quadTo(cx + w * 0.02, my + h * 0.025, cx + w * 0.09, my - h * 0.025)
        c.drawPath(pa2, net(L * (1.6 if son else 0.95), son or NET))
        if son:
            c.drawPath(pa2, net(L * 0.6))
    elif mieng in ('cuoi_to', 'cuoi_hien'):
        rong = 0.12 if mieng == 'cuoi_to' else 0.09
        sau = 0.14 if mieng == 'cuoi_to' else 0.09
        pa2.moveTo(cx - w * rong, my - h * 0.03); pa2.quadTo(cx, my + h * sau, cx + w * rong, my - h * 0.03); pa2.close()
        c.drawPath(pa2, to(0xFF8E3434))
        c.save(); c.clipPath(pa2, doAntiAlias=True)
        c.drawPath(oval(cx, my + h * 0.08, w * 0.07, h * 0.04), to(0xFFE07A7A))
        if mieng == 'cuoi_to':
            c.drawRect(skia.Rect.MakeLTRB(cx - w * 0.12, my - h * 0.04, cx + w * 0.12, my + h * 0.0), to(TRANG))
        c.restore()
        c.drawPath(pa2, net(L * 0.85))
    elif mieng == 'meo':   # méo, cười gượng
        pa2.moveTo(cx - w * 0.09, my); pa2.quadTo(cx - w * 0.03, my - h * 0.03, cx, my); pa2.quadTo(cx + w * 0.04, my + h * 0.03, cx + w * 0.09, my - h * 0.01)
        c.drawPath(pa2, net(L * 0.95))
    elif mieng == 'ho':
        o = oval(cx, my + h * 0.03, w * 0.055, h * 0.065)
        c.drawPath(o, to(0xFF8E3434)); c.drawPath(o, net(L * 0.85))
    elif mieng == 'meu':
        pa2.moveTo(cx - w * 0.09, my + h * 0.04); pa2.quadTo(cx, my - h * 0.05, cx + w * 0.09, my + h * 0.04)
        c.drawPath(pa2, net(L * 0.95))
    elif mieng in ('quat', 'noi'):
        mo = 1.0 if mieng == 'quat' else max(0.0, min(1.0, M.get('mo', 0.5)))
        rong = w * (0.13 if mieng == 'quat' else 0.075 + 0.02 * mo)
        sau = h * (0.17 if mieng == 'quat' else 0.02 + 0.10 * mo)
        pa2.moveTo(cx - rong, my - h * 0.02); pa2.quadTo(cx, my - h * 0.05, cx + rong, my - h * 0.02)
        pa2.quadTo(cx + rong * 0.9, my + sau, cx, my + sau); pa2.quadTo(cx - rong * 0.9, my + sau, cx - rong, my - h * 0.02)
        pa2.close()
        c.drawPath(pa2, to(0xFF8E3434))
        c.save(); c.clipPath(pa2, doAntiAlias=True)
        c.drawPath(oval(cx, my + sau, rong * 0.6, sau * 0.45), to(0xFFE07A7A))
        if mieng == 'quat':
            c.drawRect(skia.Rect.MakeLTRB(cx - rong, my - h * 0.06, cx + rong, my + h * 0.015), to(TRANG))
        c.restore()
        c.drawPath(pa2, net(L * 0.85))
    else:  # mim
        pa2.moveTo(cx - w * 0.07, my); pa2.quadTo(cx, my + h * 0.05, cx + w * 0.07, my)
        c.drawPath(pa2, net(L * 0.95))
    if M.get('mo_hoi') == 've':
        gx, gy = cx + w * 0.40, cy - h * 0.20
        g = skia.Path(); g.moveTo(gx, gy - h * 0.10); g.quadTo(gx + w * 0.07, gy + h * 0.02, gx, gy + h * 0.04)
        g.quadTo(gx - w * 0.07, gy + h * 0.02, gx, gy - h * 0.10); g.close()
        c.drawPath(g, to(0xFFA8DDF2)); c.drawPath(g, net(L * 0.7))
    if M.get('nuoc_mat'):
        for s in (-1, 1):
            ex = cx + s * dx
            c.drawLine(ex + s * rx * 0.3, ey + ry * 0.9, ex + s * rx * 0.4, ey + ry * 2.6, net(L * 1.6, 0xFF7CC4EC))
    if M.get('mi_do'):   # khóc nén: viền mi dưới đỏ (mảng phẳng) + giọt nước đọng khoé mắt, chưa rơi
        for s in (-1, 1):
            ex = cx + s * dx
            mi = skia.Path(); mi.addArc(skia.Rect.MakeLTRB(ex - rx * 1.05, ey - ry * 0.7, ex + rx * 1.05, ey + ry * 1.15), 15, 150)
            c.drawPath(mi, net(L * 1.5, 0xFFE0707A))
            gx, gy = ex - s * rx * 0.75, ey + ry * 0.85
            g = skia.Path(); g.moveTo(gx, gy - ry * 0.45); g.quadTo(gx + rx * 0.32, gy + ry * 0.05, gx, gy + ry * 0.18)
            g.quadTo(gx - rx * 0.32, gy + ry * 0.05, gx, gy - ry * 0.45); g.close()
            c.drawPath(g, to(0xFFA8DDF2)); c.drawPath(g, net(L * 0.6))
    if M.get('ria'):
        B.khoi(pa, 0xFF2A1F1C)


# =================================================================== tóc
def toc_sau(B, kieu, cx, cy, w, h, col):
    """đầu nhìn từ SAU: tóc phủ đỉnh + 2 bên, mép dưới răng cưa (chân tóc) chừa mảng gáy da;
    vệt sáng phẳng màu tóc nhạt cho ra khối (không gradient); xoáy tóc. Má: búi + kẹp càng cua."""
    dai = kieu in ('ma', 'ut', 'ngoai', 'di_nam')
    day = 0.40 if dai else 0.26                       # mép dưới tóc (so với tâm đầu)
    p = skia.Path()
    p.arcTo(skia.Rect.MakeLTRB(cx - w * 0.53, cy - h * 0.54, cx + w * 0.53, cy + h * 0.50), 168, 204, True)
    p.lineTo(cx + w * 0.47, cy + h * (day - 0.02))
    if dai:
        p.quadTo(cx, cy + h * (day + 0.10), cx - w * 0.47, cy + h * (day - 0.02))
    else:
        for x, y in [(0.30, day + 0.04), (0.18, day - 0.02), (0.06, day + 0.06), (-0.06, day - 0.01), (-0.18, day + 0.05),
                     (-0.30, day - 0.02), (-0.47, day - 0.04)]:
            p.lineTo(cx + w * x, cy + h * y)
    p.close()
    B.khoi(p, col, corner=4)
    sang = skia.Path(); sang.moveTo(cx - w * 0.34, cy - h * 0.22)
    sang.quadTo(cx - w * 0.10, cy - h * 0.44, cx + w * 0.22, cy - h * 0.38)
    sang.quadTo(cx - w * 0.06, cy - h * 0.32, cx - w * 0.34, cy - h * 0.22); sang.close()
    B.c.drawPath(sang, to(toi(col, 1.9) if (col & 0xFFFFFF) < 0x606060 else toi(col, 1.12)))
    xo = skia.Path(); xo.moveTo(cx + w * 0.02, cy - h * 0.18)
    xo.quadTo(cx + w * 0.14, cy - h * 0.20, cx + w * 0.12, cy - h * 0.08)
    xo.quadTo(cx + w * 0.02, cy + h * 0.02, cx - w * 0.10, cy - h * 0.06)
    B.c.drawPath(xo, net(B.L * 0.8, toi(col, 1.9) if (col & 0xFFFFFF) < 0x606060 else toi(col, 0.8)))
    if kieu == 'bao':                                  # chỏm tóc dựng
        pa = skia.Path(); pa.moveTo(cx + w * 0.02, cy - h * 0.48)
        pa.cubicTo(cx + w * 0.05, cy - h * 0.70, cx + w * 0.22, cy - h * 0.72, cx + w * 0.20, cy - h * 0.62)
        pa.cubicTo(cx + w * 0.15, cy - h * 0.62, cx + w * 0.12, cy - h * 0.55, cx + w * 0.12, cy - h * 0.47); pa.close()
        B.khoi(pa, col)
    if kieu == 'ma':                                   # lọn tóc vặn + kẹp càng cua trên đỉnh (như toc_ma truoc=False)
        toc_ma(B, cx, cy, w, h, col, truoc=False)


def toc_bao(B, cx, cy, w, h, col, truoc=True):
    if not truoc:
        return
    pa = skia.Path(); pa.moveTo(cx + w * 0.02, cy - h * 0.48)
    pa.cubicTo(cx + w * 0.05, cy - h * 0.70, cx + w * 0.22, cy - h * 0.72, cx + w * 0.20, cy - h * 0.62)
    pa.cubicTo(cx + w * 0.15, cy - h * 0.62, cx + w * 0.12, cy - h * 0.55, cx + w * 0.12, cy - h * 0.47); pa.close()
    B.khoi(pa, col)
    p = skia.Path(); p.arcTo(skia.Rect.MakeLTRB(cx - w * 0.55, cy - h * 0.57, cx + w * 0.55, cy + h * 0.45), 160, 220, True)
    for x, y in [(0.52, 0.02), (0.40, -0.12), (0.30, -0.02), (0.18, -0.22), (0.02, -0.06), (-0.10, -0.22),
                 (-0.26, -0.08), (-0.36, -0.20), (-0.50, 0.04)]:
        p.lineTo(cx + w * x, cy + h * y)
    p.close(); B.khoi(p, col, corner=6)
    for s in (-1, 1):
        B.khoi(poly([(cx + s * w * 0.50, cy - h * 0.05), (cx + s * w * 0.45, cy + h * 0.14), (cx + s * w * 0.40, cy - h * 0.02)]), col, corner=3)
    B.c.drawLine(cx - w * 0.25, cy - h * 0.36, cx - w * 0.08, cy - h * 0.42, net(B.L * 1.2, 0xFF55443F))


def toc_ma(B, cx, cy, w, h, col, truoc=True):
    if not truoc:   # lọn tóc vặn + kẹp càng cua phía sau đỉnh đầu
        B.khoi(oval(cx + w * 0.08, cy - h * 0.50, w * 0.26, h * 0.15), col)
        kep = skia.Path(); kep.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - w * 0.14, cy - h * 0.62, cx + w * 0.30, cy - h * 0.50), h * 0.05, h * 0.05))
        B.khoi(kep, 0xFFD9A441)
        for k in range(6):
            x = cx - w * 0.10 + k * w * 0.072
            B.c.drawLine(x, cy - h * 0.50, x + w * 0.01, cy - h * 0.44, net(B.L * 0.9, NET))
            B.c.drawLine(x, cy - h * 0.50, x + w * 0.01, cy - h * 0.445, net(B.L * 0.4, 0xFFD9A441))
        return
    p = skia.Path(); p.arcTo(skia.Rect.MakeLTRB(cx - w * 0.54, cy - h * 0.56, cx + w * 0.54, cy + h * 0.46), 168, 204, True)
    p.lineTo(cx + w * 0.50, cy + h * 0.10)
    p.quadTo(cx + w * 0.38, cy - h * 0.25, cx + w * 0.06, cy - h * 0.36)
    p.quadTo(cx - w * 0.36, cy - h * 0.28, cx - w * 0.50, cy + h * 0.12); p.close()
    B.khoi(p, col)
    B.c.drawLine(cx - w * 0.30, cy - h * 0.40, cx - w * 0.12, cy - h * 0.45, net(B.L * 1.2, 0xFF55443F))


def toc_di_nam(B, cx, cy, w, h, col, truoc=True):
    """muối tiêu, rẽ ngôi GIỮA, hai mái ôm sát hai bên má, búi tròn thấp sau gáy (Má: rẽ lệch + kẹp càng cua)."""
    if not truoc:
        for sx in (-1, 1):
            B.khoi(oval(cx + sx * w * 0.36, cy + h * 0.22, w * 0.20, h * 0.18), col)
        return
    nap = skia.Path(); nap.arcTo(skia.Rect.MakeLTRB(cx - w * 0.53, cy - h * 0.56, cx + w * 0.53, cy + h * 0.40), 180, 180, True)
    nap.quadTo(cx + w * 0.30, cy - h * 0.34, cx, cy - h * 0.30); nap.quadTo(cx - w * 0.30, cy - h * 0.34, cx - w * 0.53, cy - h * 0.08)
    nap.close(); B.khoi(nap, col)
    for sx in (-1, 1):
        p = skia.Path(); p.moveTo(cx, cy - h * 0.40)
        p.quadTo(cx + sx * w * 0.50, cy - h * 0.40, cx + sx * w * 0.53, cy + h * 0.28)
        p.lineTo(cx + sx * w * 0.42, cy + h * 0.24)
        p.quadTo(cx + sx * w * 0.40, cy - h * 0.18, cx, cy - h * 0.30); p.close()
        B.khoi(p, col)
        for k in range(2):   # sợi bạc
            B.c.drawLine(cx + sx * w * (0.12 + 0.14 * k), cy - h * (0.36 - 0.03 * k), cx + sx * w * (0.36 + 0.08 * k),
                         cy - h * (0.12 - 0.12 * k), net(B.L * 0.9, 0xFFC9C2BA))


def toc_ba(B, cx, cy, w, h, col, truoc=True):
    if not truoc:
        return
    p = skia.Path(); p.arcTo(skia.Rect.MakeLTRB(cx - w * 0.54, cy - h * 0.55, cx + w * 0.54, cy + h * 0.45), 170, 200, True)
    p.lineTo(cx + w * 0.50, cy - h * 0.06)
    p.lineTo(cx + w * 0.36, cy - h * 0.26)
    p.quadTo(cx + w * 0.10, cy - h * 0.34, cx - w * 0.10, cy - h * 0.30)   # trán cao
    p.lineTo(cx - w * 0.36, cy - h * 0.22)
    p.lineTo(cx - w * 0.50, cy - h * 0.04); p.close()
    B.khoi(p, col, corner=6)
    B.c.drawLine(cx - w * 0.22, cy - h * 0.46, cx - w * 0.16, cy - h * 0.32, net(B.L * 0.8, 0xFF55443F))   # đường rẽ ngôi


def toc_ut(B, cx, cy, w, h, col, truoc=True):
    if not truoc:   # hai chùm + dây cột
        for s in (-1, 1):
            B.khoi(oval(cx + s * w * 0.62, cy - h * 0.12, w * 0.17, h * 0.22), col)
            B.khoi(oval(cx + s * w * 0.50, cy - h * 0.20, w * 0.07, h * 0.07), 0xFFEF6F9A)
        return
    p = skia.Path(); p.arcTo(skia.Rect.MakeLTRB(cx - w * 0.54, cy - h * 0.56, cx + w * 0.54, cy + h * 0.46), 165, 210, True)
    for x, y in [(0.52, 0.05), (0.40, -0.16), (0.24, -0.12), (0.10, -0.17), (-0.06, -0.12), (-0.22, -0.17), (-0.38, -0.12), (-0.52, 0.05)]:
        p.lineTo(cx + w * x, cy + h * y)
    p.close(); B.khoi(p, col, corner=8)


def toc_ngoai(B, cx, cy, w, h, col, truoc=True):
    if not truoc:
        return
    # tóc bạc lộ hai bên mai
    for s in (-1, 1):
        B.khoi(oval(cx + s * w * 0.42, cy - h * 0.05, w * 0.13, h * 0.20), col)
    # khăn rằn quấn đầu
    k = skia.Path(); k.arcTo(skia.Rect.MakeLTRB(cx - w * 0.56, cy - h * 0.58, cx + w * 0.56, cy + h * 0.40), 175, 190, True)
    k.quadTo(cx, cy - h * 0.30, cx - w * 0.555, cy - h * 0.12); k.close()
    khan_ran(B.c, k, w * 0.075, B.L)
    # nút khăn bên phải
    for dy, g in ((-0.36, 0.0), (-0.24, 0.0)):
        B.c.save()
        nut = oval(cx + w * 0.58, cy + h * dy, w * 0.11, h * 0.07)
        khan_ran(B.c, nut, w * 0.06, B.L)
        B.c.restore()


def toc_cu(B, cx, cy, w, h, col, truoc=True):
    """thằng Cu: đầu húi cua, chỏm tóc nhỏ phía trước (kiểu 'hớt ngắn đi học')."""
    if not truoc:
        return
    p = skia.Path(); p.arcTo(skia.Rect.MakeLTRB(cx - w * 0.53, cy - h * 0.54, cx + w * 0.53, cy + h * 0.44), 172, 196, True)
    p.lineTo(cx + w * 0.48, cy - h * 0.14)
    for x, y in [(0.30, -0.30), (0.14, -0.26), (0.0, -0.34), (-0.14, -0.27), (-0.30, -0.31)]:
        p.lineTo(cx + w * x, cy + h * y)
    p.lineTo(cx - w * 0.48, cy - h * 0.12); p.close()
    B.khoi(p, col, corner=4)
    B.khoi(poly([(cx - w * 0.04, cy - h * 0.50), (cx + w * 0.02, cy - h * 0.66), (cx + w * 0.10, cy - h * 0.49)]), col, corner=3)


TOC = dict(bao=toc_bao, ma=toc_ma, di_nam=toc_di_nam, ba=toc_ba, ut=toc_ut, ngoai=toc_ngoai, cu=toc_cu)


# =================================================================== tư thế tay
def tu_the(kieu, X, vx, vy, day, hong_y, tw, b_hong, hcx, hcy, hw, hh, cw, goc=None, keo=None):
    """Trả về list (vai, khuỷu, tay, hướng ngón cái, sau_lưng).
    goc = {-1/1: (vai_độ, khuỷu_độ)}: góc tính từ phương thẳng đứng hướng xuống,
    dương = mở ra ngoài / giơ lên. Có goc thì bỏ tư thế đặt tên của bên đó."""
    tay = []
    dai = (day - vy) + cw * 1.2
    for s in (-1, 1):
        a = (X + s * vx, vy)
        if goc and s in goc:
            t1, t2 = [math.radians(v) for v in goc[s]]
            dai = (day - vy + cw * 1.2) * (keo or {}).get(s, 1.0)      # keo: tay duỗi dài thêm khi với (co giãn hoạt hình)
            m = (a[0] + s * math.sin(t1) * dai * 0.5, a[1] + math.cos(t1) * dai * 0.5)
            b2 = (m[0] + s * math.sin(t1 + t2) * dai * 0.5, m[1] + math.cos(t1 + t2) * dai * 0.5)
            mc = (2 * m[0] - (a[0] + b2[0]) / 2, 2 * m[1] - (a[1] + b2[1]) / 2)
            tay.append((a, mc, b2, -s, False))
            continue
        buong = (a, (X + s * (vx + tw * 0.30), vy + (day - vy) * 0.55), (X + s * (vx + tw * 0.14), day + cw * 1.2), -s, False)
        if kieu == 'dien_thoai' and s > 0:
            tay.append((a, (X + vx + tw * 0.42, vy + (day - vy) * 0.85), (X + tw * 0.12, vy + (day - vy) * 0.45), -1, False))
        elif kieu == 'chong_nanh':
            tay.append((a, (X + s * (vx + tw * 0.62), vy + (day - vy) * 0.20), (X + s * b_hong * 0.92, hong_y - cw * 1.6), -s, False))
        elif kieu == 'gai_gay' and s > 0:
            tay.append((a, (X + vx + tw * 0.75, vy - hh * 0.05), (X + hw * 0.40, hcy + hh * 0.12), -1, False))
        elif kieu == 'om_gau':
            tay.append((a, (X + s * (vx + tw * 0.28), vy + (day - vy) * 0.65), (X + s * tw * 0.20, vy + (day - vy) * 0.58), -s, False))
        elif kieu == 'quat':
            if s > 0:
                tay.append((a, (X + vx + tw * 0.40, vy + (day - vy) * 0.80), (X + tw * 0.25, vy + (day - vy) * 0.38), -1, False))
            else:   # tay chắp sau lưng
                tay.append((a, (X - vx - tw * 0.22, vy + (day - vy) * 0.55), (X - vx + tw * 0.10, day - cw * 0.5), 1, True))
        else:
            tay.append(buong)
    return tay


# =================================================================== đạo cụ
def dien_thoai(B, x, y, r):
    dt = skia.Rect.MakeXYWH(x - r * 0.9, y - r * 2.4, r * 1.6, r * 2.7)
    B.c.drawRoundRect(dt, r * 0.3, r * 0.3, to(0xFF2C3440)); B.c.drawRoundRect(dt, r * 0.3, r * 0.3, net(B.L * 0.8))
    B.c.drawRoundRect(skia.Rect.MakeXYWH(dt.left() + r * 0.18, dt.top() + r * 0.22, r * 1.24, r * 1.6), 4, 4, to(0xFF8FD3F0))


def ly_bia(B, x, y, r, huong=1):
    """ly bia thủy tinh có quai, bia vàng + bọt trắng; bàn tay (x, y) nắm quai, thân ly nằm phía `huong`."""
    c = B.c
    w, h = r * 2.3, r * 3.0
    cx, cy = x + huong * (r * 0.55 + w / 2), y - r * 0.3
    quai = skia.Path(); quai.moveTo(cx - huong * w / 2, cy - h * 0.30)
    quai.quadTo(cx - huong * (w / 2 + r * 0.95), cy - h * 0.25, cx - huong * (w / 2 + r * 0.85), cy + h * 0.05)
    quai.quadTo(cx - huong * (w / 2 + r * 0.8), cy + h * 0.28, cx - huong * w / 2, cy + h * 0.28)
    c.drawPath(quai, net(r * 0.42 + 2 * B.L)); c.drawPath(quai, net(r * 0.42, 0xFFDCEEF2))
    than = skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h)
    c.drawRoundRect(than, r * 0.25, r * 0.25, to(0xFFE4F1F4))                            # thủy tinh
    bia = skia.Rect.MakeXYWH(cx - w / 2 + r * 0.18, cy - h / 2 + h * 0.20, w - r * 0.36, h * 0.74)
    c.drawRoundRect(bia, r * 0.15, r * 0.15, to(0xFFF0B030))                              # bia vàng hổ phách
    for i in range(2):                                                                     # ô lõm của ly
        for j in range(2):
            c.drawPath(oval(cx + (j - 0.5) * w * 0.42, cy + h * (0.02 + i * 0.26), w * 0.13, h * 0.09), to(0xFFF7CF6A))
    bot = skia.Path()
    for i in range(4):
        bot.addCircle(cx - w * 0.36 + i * w * 0.24, cy - h / 2 + h * 0.17, r * 0.42)
    c.drawPath(bot, to(0xFFFDFBF4)); c.drawPath(bot, net(B.L * 0.6))                      # bọt bia
    c.drawRoundRect(than, r * 0.25, r * 0.25, net(B.L))
    c.drawLine(cx - w * 0.30, cy - h * 0.30, cx - w * 0.30, cy + h * 0.30, net(r * 0.12, 0xBBFFFFFF))   # vệt sáng phẳng


def tua_vit(B, x, y, r):
    B.c.drawLine(x, y, x - r * 0.5, y + r * 3.0, net(r * 0.35 + 2 * B.L))
    B.c.drawLine(x, y, x - r * 0.5, y + r * 3.0, net(r * 0.35, 0xFFB8C0C8))
    B.khoi(oval(x + r * 0.05, y - r * 0.2, r * 0.45, r * 1.1), 0xFFE8B83A)


def quat_nan(B, x, y, r):
    B.c.drawLine(x, y, x + r * 0.2, y + r * 1.4, net(r * 0.3 + 2 * B.L)); B.c.drawLine(x, y, x + r * 0.2, y + r * 1.4, net(r * 0.3, 0xFFA27B4B))
    q = skia.Path(); q.moveTo(x, y)
    q.cubicTo(x - r * 2.6, y - r * 0.8, x - r * 2.2, y - r * 4.0, x, y - r * 3.6)
    q.cubicTo(x + r * 2.2, y - r * 4.0, x + r * 2.6, y - r * 0.8, x, y); q.close()
    B.c.drawPath(q, to(0xFFE6CD95))
    B.c.save(); B.c.clipPath(q, doAntiAlias=True)
    for k in range(-8, 9):
        B.c.drawLine(x + k * r * 0.35 - r * 3, y - r * 4, x + k * r * 0.35 + r * 3, y + r * 1, net(B.L * 0.4, 0xFFC4A46A))
        B.c.drawLine(x + k * r * 0.35 + r * 3, y - r * 4, x + k * r * 0.35 - r * 3, y + r * 1, net(B.L * 0.4, 0xFFC4A46A))
    B.c.restore()
    B.c.drawPath(q, net(B.L))


def gau_bong(B, x, y, r):
    nau = 0xFFB07A4F
    for s in (-1, 1):
        B.khoi(oval(x + s * r * 0.85, y - r * 1.75, r * 0.38, r * 0.38), nau)
    B.khoi(oval(x, y + r * 0.55, r * 1.25, r * 1.05), nau)
    B.khoi(oval(x, y - r * 1.05, r * 1.05, r * 0.95), nau)
    B.khoi(oval(x, y - r * 0.75, r * 0.45, r * 0.32), 0xFFE7C9A3)
    B.c.drawCircle(x, y - r * 0.85, r * 0.12, to(NET))
    for s in (-1, 1):
        B.c.drawCircle(x + s * r * 0.40, y - r * 1.20, r * 0.11, to(NET))


def tui_bao_tu(B, X, y, tw):
    B.c.drawLine(X - tw * 0.55, y, X + tw * 0.55, y, net(B.L * 2.6))
    B.c.drawLine(X - tw * 0.55, y, X + tw * 0.55, y, net(B.L * 1.2, 0xFF6B4A3A))
    t = skia.Path(); t.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(X + tw * 0.08, y - tw * 0.12, X + tw * 0.46, y + tw * 0.16), tw * 0.08, tw * 0.08))
    B.khoi(t, 0xFF8A5A44)
    B.c.drawLine(X + tw * 0.13, y - tw * 0.03, X + tw * 0.41, y - tw * 0.03, net(B.L * 0.6))


# =================================================================== BIỂU CẢM
BIEU_CAM = {
    'thuong': {},
    'vui': dict(mat='hip', mieng='cuoi_to', may='thuong'),
    'gian': dict(mat='tron', nhin=0.0, may='gian', mieng='quat', dong_tu=0.30),
    'so': dict(mat='tron', dong_tu=0.22, may='lo', mieng='meo', mo_hoi=True),
    'ngac_nhien': dict(mat='tron', dong_tu=0.22, nhin=0.0, may='cao', mieng='ho'),
    'buon': dict(mat='lo', nhin=0.0, may='lo', mieng='meu', nuoc_mat=True),
    'lau_ca': dict(mat='luom', nhin=0.45, may='nhuong', mieng='nhech'),
    'cuoi_guong': dict(mat='hip', may='lo', mieng='meo', mo_hoi=True),
    'khoc_nen': dict(mat='lo', nhin=0.0, may='lo', mieng='meu', mi_do=True, dong_tu=0.36),   # tập 02: mím môi, mắt đỏ hoe
    'cui_dau': dict(mat='lo', nhin=0.0, may='lo', mieng='meu', dong_tu=0.30),                 # buồn, không khóc (kèm dau_dy, nghieng)
}
TEN_BIEU_CAM = dict(thuong='Thường', vui='Vui', gian='Giận', so='Sợ', ngac_nhien='Ngạc nhiên',
                    buon='Buồn', lau_ca='Láu cá', cuoi_guong='Cười gượng',
                    khoc_nen='Khóc nén', cui_dau='Cúi đầu')


# =================================================================== NHÂN VẬT
NV = {
    'bao': dict(ten='Bảo', T=650, dau=2.9, hw=1.02, chan=0.36, a=0.27, b=0.40, bung=0.0, chi_w=0.030,
                da=0xFFE9B994, toc=('bao', 0xFF231C1A),
                ao=dict(kieu='thun', mau=0xFF5E9A6E, in_ca=True), quan=dict(kieu='short', mau=0xFF3E4F7A, soc=True),
                dep=('to_ong', 0xFF4BAF6A), tay='dien_thoai',
                mat=dict(mat='tron', nhin=-0.15, mieng='cuoi_to')),
    'ma': dict(ten='Má', T=690, dau=2.95, hw=1.02, chan=0.33, a=0.27, b=0.47, bung=0.05, chi_w=0.031,
               da=0xFFE9B994, toc=('ma', 0xFF2A1F1C),
               ao=dict(kieu='do_bo', mau=0xFFA65A4C, hoa=0xFFF2C9B0), quan=dict(kieu='dai', mau=0xFFA65A4C, hoa=0xFFF2C9B0),
               dep=('kep', 0xFFC0463E), tay='chong_nanh', phu=['tui_bao_tu'],
               mat=dict(mat='luom', nhin=0.35, mieng='nhech', may='nhuong', mi=True, son=0xFFB5524A)),
    'ba': dict(ten='Ba', T=740, dau=3.0, hw=1.04, chan=0.33, a=0.30, b=0.50, bung=0.12, chi_w=0.032,
               da=0xFFD9A57E, toc=('ba', 0xFF231C1A),
               ao=dict(kieu='ba_lo', mau=0xFFE9E6DF), quan=dict(kieu='xan_ong', mau=0xFF6E6252),
               dep=('kep', 0xFF4A78A8), tay='gai_gay', phu=['tua_vit'],
               mat=dict(mat='lo', nhin=0.0, mieng='meo', may='lo', ria=True)),
    'ut': dict(ten='Bé Út', T=470, dau=2.45, hw=1.06, chan=0.30, a=0.25, b=0.38, bung=0.0, chi_w=0.036,
               da=0xFFF0C29B, toc=('ut', 0xFF2A1F1C),
               ao=dict(kieu='do_bo', mau=0xFFF2A0B8, hoa=0xFFFFFFFF, cham=True), quan=dict(kieu='short', mau=0xFFF2A0B8, hoa=0xFFFFFFFF, cham=True),
               dep=('chan_dat', None), tay='om_gau', phu=['gau_bong'],
               mat=dict(mat='tron', nhin=0.0, mieng='cuoi_hien', mi=True, long_lanh=True, mat_r=0.14)),
    'ngoai': dict(ten='Ngoại', T=600, dau=2.85, hw=1.00, chan=0.31, a=0.27, b=0.44, bung=0.05, chi_w=0.030,
                  da=0xFFE2AE88, toc=('ngoai', 0xFFC9C3BB),
                  ao=dict(kieu='ba_ba', mau=0xFFEDEAE2), quan=dict(kieu='dai', mau=0xFF2E2B33),
                  dep=('kep', 0xFF8A6A4A), tay='quat', phu=['quat_nan'],
                  mat=dict(mat='hip', mieng='cuoi_hien', nhan=True, mau_may=0xFF9A928A)),
    # ---------------- Bảo mặc đồng phục đi học (tập 02): áo trắng, quần tây xanh đậm, khăn quàng đỏ, dép quai hậu
    'bao_hs': dict(ten='Bảo (đi học)', T=650, dau=2.9, hw=1.02, chan=0.36, a=0.27, b=0.40, bung=0.0, chi_w=0.030,
                   da=0xFFE9B994, toc=('bao', 0xFF231C1A),
                   ao=dict(kieu='thun', mau=0xFFF6F4EE), quan=dict(kieu='dai', mau=0xFF2E3F66),
                   dep=('kep', 0xFF5A4433), tay='buong', phu=['khan_quang'],
                   mat=dict(mat='tron', nhin=-0.15, mieng='cuoi_to')),
    # ---------------- nhân vật phụ (họ hàng bên nội)
    'sau': dict(ten='Chú Sáu', T=720, dau=3.0, hw=1.04, chan=0.33, a=0.29, b=0.47, bung=0.08, chi_w=0.032,
                da=0xFFCF9A72, toc=('ba', 0xFF2A2220),
                ao=dict(kieu='thun', mau=0xFF4F6E8C), quan=dict(kieu='xan_ong', mau=0xFF3B3F46),
                dep=('kep', 0xFF3A3A3A), tay='buong',
                mat=dict(mat='tron', nhin=0.0, mieng='cuoi_to', may='thuong', ria=True)),
    'cu': dict(ten='Thằng Cu', T=470, dau=2.5, hw=1.05, chan=0.31, a=0.26, b=0.39, bung=0.04, chi_w=0.035,
               da=0xFFD9A57E, toc=('cu', 0xFF231C1A),
               ao=dict(kieu='thun', mau=0xFFE8913A), quan=dict(kieu='short', mau=0xFF6E7F45),
               dep=('to_ong', 0xFF3E7CC4), tay='buong',
               mat=dict(mat='luom', nhin=0.3, mieng='nhech', may='nhuong')),
    'bac_hai': dict(ten='Bác Hai', T=690, dau=2.95, hw=1.0, chan=0.32, a=0.28, b=0.46, bung=0.08, chi_w=0.031,
                    da=0xFFD4A07A, toc=('ba', 0xFFBDB7AE),
                    ao=dict(kieu='ba_ba', mau=0xFF8A6A4A), quan=dict(kieu='dai', mau=0xFF2E2B33),
                    dep=('kep', 0xFF6B4A3A), tay='buong',
                    mat=dict(mat='hip', mieng='cuoi_hien', nhan=True, ria=True, mau_may=0xFFBDB7AE)),
    'co_ba': dict(ten='Cô Ba', T=670, dau=2.95, hw=1.02, chan=0.33, a=0.27, b=0.46, bung=0.04, chi_w=0.031,
                  da=0xFFE9B994, toc=('ma', 0xFF2A1F1C),
                  ao=dict(kieu='ba_ba', mau=0xFF8E6BB0), quan=dict(kieu='dai', mau=0xFF2E2B33),
                  dep=('kep', 0xFFC0463E), tay='buong',
                  mat=dict(mat='tron', nhin=0.0, mieng='cuoi_to', mi=True, son=0xFFB5524A)),
    'ti': dict(ten='Tí', T=540, dau=2.6, hw=1.04, chan=0.33, a=0.26, b=0.39, bung=0.0, chi_w=0.033,
               da=0xFFE2AE88, toc=('ba', 0xFF231C1A),
               ao=dict(kieu='thun', mau=0xFFD2443A), quan=dict(kieu='short', mau=0xFF2E2B33),
               dep=('kep', 0xFF3E7CC4), tay='buong',
               mat=dict(mat='tron', nhin=0.0, mieng='nhech', may='thuong')),
    'mai': dict(ten='Mai', T=520, dau=2.55, hw=1.05, chan=0.32, a=0.25, b=0.39, bung=0.0, chi_w=0.034,
                da=0xFFF0C29B, toc=('ut', 0xFF2A1F1C),
                ao=dict(kieu='thun', mau=0xFFF2C14E), quan=dict(kieu='short', mau=0xFF5A7FB5),
                dep=('kep', 0xFFEF6F9A), tay='buong',
                mat=dict(mat='tron', nhin=0.0, mieng='cuoi_hien', mi=True)),
    # ---------------- tập 02: dì Năm đẩy xe bánh mì bán dạo ngang tiệm (đội nón lá: vẽ đè bằng ui/tap02.non_la)
    'di_nam': dict(ten='Dì Năm (bánh mì)', T=660, dau=2.85, hw=1.16, chan=0.31, a=0.31, b=0.53, bung=0.14, chi_w=0.033,
                   da=0xFFC48A5E, toc=('di_nam', 0xFF5E5650),
                   ao=dict(kieu='ba_ba', mau=0xFF4F8A8B), quan=dict(kieu='dai', mau=0xFF2E2B33),
                   dep=('kep', 0xFF6B4A3A), tay='buong',
                   mat=dict(mat='tron', mieng='cuoi_hien', nhan=True, may='thuong', mat_chi=True, may_ram=True,
                            not_ruoi=True, bong_tai=True, mau_may=0xFF4A403A)),
    'teo': dict(ten='Tèo', T=490, dau=2.5, hw=1.08, chan=0.30, a=0.30, b=0.46, bung=0.14, chi_w=0.037,
                da=0xFFD9A57E, toc=('cu', 0xFF3A2A22),
                ao=dict(kieu='ba_lo', mau=0xFF4FA3C7), quan=dict(kieu='short', mau=0xFFC0463E),
                dep=('to_ong', 0xFFE8B83A), tay='buong',
                mat=dict(mat='tron', nhin=0.0, mieng='cuoi_to', may='thuong')),
}

VI_TRI_TAY = {}   # ma -> {-1/1: (x, y) bàn tay} của lần vẽ gần nhất


def chan_ik(hip, ank, Ld, s):
    """chân 2 đoạn (đùi = cẳng ≈ Ld/2): trả (điểm điều khiển cong, cổ chân). Gối gập ra NGOÀI phía s.
    Bàn chân xa quá tầm thì bị kéo về (chân duỗi thẳng, không giãn dài)."""
    l = Ld * 0.515
    dx, dy = ank[0] - hip[0], ank[1] - hip[1]
    d = math.hypot(dx, dy) or 1e-6
    if d > 2 * l * 0.999:
        k_ = 2 * l * 0.999 / d
        ank = (hip[0] + dx * k_, hip[1] + dy * k_); d = 2 * l * 0.999
    half = math.acos(d / (2 * l)); phi = math.atan2(dx, dy)
    goi = (hip[0] + l * math.sin(phi + s * half), hip[1] + l * math.cos(phi + s * half))
    giua = ((hip[0] + ank[0]) / 2, (hip[1] + ank[1]) / 2)          # nhìn chính diện: gối chủ yếu nhô về phía máy
    k_ = 0.45 + 0.5 * max(0.0, min(1.0, (half - 0.5) / 0.5))        # gập ít: gối nép; gập nhiều (bước lên bậc): gối nhô rõ
    goi = (giua[0] + (goi[0] - giua[0]) * k_, giua[1] + (goi[1] - giua[1]) * k_)
    return (2 * goi[0] - (hip[0] + ank[0]) / 2, 2 * goi[1] - (hip[1] + ank[1]) / 2), ank


def ve_nv(c, ma, X, G, scale=1.0, L=5.5, tt=None):
    """tt = tư thế 1 khung hình (khoá nào cũng tuỳ chọn):
      bc biểu cảm · mo độ mở miệng khi nói 0..1 · chop 1=nhắm · nhin liếc -1..1
      nghieng độ nghiêng đầu · dau_dx/dau_dy lệch đầu (theo chiều cao) · nhun nhún thân (âm = nhổm)
      chan {-1/1: nhấc chân 0..1} · tay {-1/1: (góc vai, góc khuỷu)} · tay_kieu · cam_dt · cam_ly {-1/1: True} · ngoi (G = mặt ngồi)"""
    tt = tt or {}
    S = dict(NV[ma])
    M = dict(S['mat']); M.update(BIEU_CAM.get(tt.get('bc', 'thuong'), {}))
    for k in ('chop', 'nhin'):
        if k in tt:
            M[k] = tt[k]
    if tt.get('mo') is not None:
        M['mieng'] = 'noi'; M['mo'] = tt['mo']
    S['mat'] = M
    kieu_tay = tt.get('tay_kieu', S['tay'])
    B = But(c, L)
    T = S['T'] * scale
    hh = T / S['dau']; hw = hh * S['hw']
    hcx, hcy = X, G - T + hh / 2
    chan_dai = T * S['chan']; hong_y = G - chan_dai
    ngoi = tt.get('ngoi', False)
    if ngoi:                     # ngồi xếp bằng: G = mặt giường/chiếu → hạ cả người, hông sát mặt ngồi
        d = chan_dai * 0.92
        G += d; hcy += d; hong_y += d
    than_top = hcy + hh / 2 - hh * 0.10
    a, b = hw * S['a'], hw * S['b']
    cw = T * S['chi_w']; tr = cw * 1.12
    da = S['da']
    ao, quan = S['ao'], S['quan']
    day = hong_y + cw * 0.6
    nh = tt.get('nhun', 0.0) * T
    hcy += nh; hong_y += nh; than_top += nh; day += nh
    vx, vy = a * 0.95, than_top + (day - than_top) * 0.15
    trucx, trucy = hcx, hcy + hh * 0.42
    ddx, ddy = tt.get('dau_dx', 0) * T, tt.get('dau_dy', 0) * T

    def xoay_dau():
        c.save(); c.translate(ddx, ddy); c.rotate(tt.get('nghieng', 0), trucx, trucy)

    def hoa_cua(d):
        if 'hoa' not in d:
            return None
        return (d['hoa'], cw * 1.6, 'cham' if d.get('cham') else 'hoa')

    tay = tu_the(kieu_tay, X, vx, vy, day, hong_y, b * 1.3, b, hcx, hcy, hw, hh, cw, goc=tt.get('tay'), keo=tt.get('tay_keo'))
    mau_tay_ao = da if ao['kieu'] in ('thun', 'ba_lo', 'do_bo') else ao['mau']
    VI_TRI_TAY[ma] = {(1 if pa[0] > X else -1): pb for (pa, pm, pb, hg, sau) in tay}

    # ---- tay sau lưng
    for (pa, pm, pb, hg, sau) in tay:
        if sau:
            B.ong([pa, pm, pb], cw, mau_tay_ao)
            B.ban_tay(pb[0], pb[1], tr, da, hg)

    # ---- chân + dép
    rong_quan = {'short': 1.0, 'dai': 1.55, 'xan_ong': 1.35}[quan['kieu']]
    for s in (() if ngoi else (-1, 1)):
        nhac = tt.get('chan', {}).get(s, 0.0)
        Gc = G - nhac * chan_dai * 0.30
        hip = (X + s * b * 0.45, hong_y - cw * 0.5)
        mid = (X + s * (b * 0.55 + nhac * cw * 1.8), (hong_y + Gc) / 2 - nhac * chan_dai * 0.08)
        ank = (X + s * b * 0.50, Gc - cw * 0.8)
        cd = (tt.get('chan_dat') or {}).get(s)
        if cd is not None:          # máy dựng: đặt bàn chân tự do (dx, dy) so với chỗ đứng → gối gập theo IK
            mid, ank = chan_ik(hip, (X + s * b * 0.50 + cd[0], G - cw * 0.8 + cd[1]), chan_dai - cw * 0.3, s)
            Gc = ank[1] + cw * 0.8
        if quan['kieu'] == 'short':
            B.ong([hip, mid, ank], cw, da)
        else:
            B.ong([hip, mid, ank], cw * rong_quan, quan['mau'], hoa=hoa_cua(quan))
            if quan['kieu'] == 'xan_ong':   # gấu xắn
                B.khoi(oval(ank[0], ank[1] - cw * 0.9, cw * 0.95, cw * 0.45), toi(quan['mau'], 1.18))
        kieu_dep, mau_dep = S['dep']
        fx = ank[0] + s * cw * 0.9
        if kieu_dep != 'chan_dat':
            B.khoi(oval(fx, Gc - cw * 0.22, cw * 2.0, cw * 0.48), mau_dep)
        B.khoi(oval(fx, Gc - cw * 0.78, cw * 1.55, cw * 0.66), da)
        if kieu_dep == 'to_ong':
            c.drawLine(fx - cw * 1.3, Gc - cw * 0.78, fx + cw * 1.3, Gc - cw * 0.78, net(cw * 0.5, mau_dep))
        elif kieu_dep == 'kep':
            c.drawLine(fx - cw * 0.9, Gc - cw * 0.55, fx + cw * 0.5, Gc - cw * 1.1, net(cw * 0.22, mau_dep))
            c.drawLine(fx + cw * 0.9, Gc - cw * 0.55, fx + cw * 0.5, Gc - cw * 1.1, net(cw * 0.22, mau_dep))
    # lưng quần
    if ngoi:
        pass                        # ngồi: vẽ mảng đùi xếp bằng sau thân áo (bên dưới)
    elif quan['kieu'] == 'short':
        q = poly([(X - b * 0.92, hong_y - cw * 1.6), (X + b * 0.92, hong_y - cw * 1.6),
                  (X + b * 1.02, hong_y + chan_dai * 0.30), (X + b * 0.10, hong_y + chan_dai * 0.30), (X, hong_y + cw * 0.5),
                  (X - b * 0.10, hong_y + chan_dai * 0.30), (X - b * 1.02, hong_y + chan_dai * 0.30)])
        B.khoi(q, quan['mau'], corner=6, hoa=hoa_cua(quan))
        if quan.get('soc'):
            for s in (-1, 1):
                c.drawLine(X + s * b * 0.94, hong_y - cw * 0.8, X + s * b * 1.0, hong_y + chan_dai * 0.27, net(cw * 0.28, TRANG))
    else:
        B.khoi(poly([(X - b * 0.90, hong_y - cw * 1.4), (X + b * 0.90, hong_y - cw * 1.4),
                     (X + b * 0.98, hong_y + cw * 1.0), (X - b * 0.98, hong_y + cw * 1.0)]), quan['mau'], corner=8, hoa=hoa_cua(quan))

    # ---- tóc phía sau đầu
    xoay_dau(); TOC[S['toc'][0]](B, hcx, hcy, hw, hh, S['toc'][1], truoc=False); c.restore()

    # ---- thân áo
    than = than_qua_le(X, than_top, day, a, b, S['bung'])
    B.khoi(than, ao['mau'], corner=hw * 0.05, hoa=hoa_cua(ao),
           bong=oval(X + b * 1.25, (than_top + day) / 2, b * 0.45, (day - than_top) * 0.8))
    k = ao['kieu']
    if k == 'ba_lo':   # cổ khoét chữ U + nách
        u = skia.Path(); u.moveTo(X - a * 0.55, than_top); u.quadTo(X, than_top + (day - than_top) * 0.45, X + a * 0.55, than_top); u.close()
        B.khoi(u, da)
        c.drawLine(X - b * 0.3, day - (day - than_top) * 0.25, X - b * 0.1, day - (day - than_top) * 0.2, net(B.L * 0.6, toi(ao['mau'], 0.7)))
    elif k == 'ba_ba' and not tt.get('sau'):
        for i in range(4):
            c.drawCircle(X, than_top + (day - than_top) * (0.22 + i * 0.15), max(3, cw * 0.17), to(0xFFBDB6A8))
        c.drawLine(X, than_top + 8, X, day - 6, net(B.L * 0.45, toi(ao['mau'], 0.7)))
        for s in (-1, 1):
            c.drawLine(X + s * b * 0.9, day, X + s * b * 0.86, day - (day - than_top) * 0.2, net(B.L * 0.7))
            c.drawRoundRect(skia.Rect.MakeXYWH(X + s * b * 0.5 - b * 0.2, than_top + (day - than_top) * 0.62, b * 0.4, (day - than_top) * 0.18), 6, 6, net(B.L * 0.6))
    elif k == 'thun' and ao.get('in_ca') and not tt.get('sau'):   # tt['sau'] = quay lưng: áo trơn
        fy = than_top + (day - than_top) * 0.58
        cl = 0xFFF4E9D0
        f = skia.Path(); f.moveTo(X - b * 0.35, fy); f.quadTo(X - b * 0.05, fy - b * 0.24, X + b * 0.25, fy)
        f.quadTo(X - b * 0.05, fy + b * 0.24, X - b * 0.35, fy); f.close()
        c.drawPath(f, to(cl))
        c.drawPath(poly([(X + b * 0.20, fy), (X + b * 0.45, fy - b * 0.16), (X + b * 0.45, fy + b * 0.16)]), to(cl))
        c.drawCircle(X - b * 0.20, fy - b * 0.04, max(2.5, b * 0.035), to(toi(ao['mau'], 0.5)))

    # ---- ngồi xếp bằng: mảng đùi + mông liền hông (che đáy thân áo), cẳng chân bắt chéo phía trước
    if ngoi:
        yg = hong_y + cw * 0.9                       # mặt ngồi
        rk = b * 1.75                                # đầu gối tỏa ra
        short = quan['kieu'] == 'short'
        lap = skia.Path()
        lap.moveTo(X - b * 0.95, hong_y - cw * 1.8)
        lap.lineTo(X + b * 0.95, hong_y - cw * 1.8)
        lap.quadTo(X + rk * 0.95, hong_y - cw * 0.6, X + rk, yg - cw * 0.2)
        lap.quadTo(X + rk * 0.9, yg + cw * 1.1, X + rk * 0.55, yg + cw * 1.0)
        lap.lineTo(X - rk * 0.55, yg + cw * 1.0)
        lap.quadTo(X - rk * 0.9, yg + cw * 1.1, X - rk, yg - cw * 0.2)
        lap.quadTo(X - rk * 0.95, hong_y - cw * 0.6, X - b * 0.95, hong_y - cw * 1.8)
        lap.close()
        B.khoi(lap, quan['mau'], corner=cw * 0.5, hoa=hoa_cua(quan))
        if short:                                     # quần short: đùi lộ da từ giữa ra tới gối
            for sx in (-1, 1):
                B.khoi(oval(X + sx * rk * 0.80, yg - cw * 0.05, rk * 0.24, cw * 0.85), da)
        for sx in (-1, 1):                            # cẳng chân bắt chéo: gối bên này → bàn chân dưới bên kia
            goi = (X + sx * rk * 0.85, yg + cw * 0.2)
            ban = (X - sx * rk * 0.30, yg + cw * 1.25)
            B.ong([goi, ((goi[0] + ban[0]) / 2, yg + cw * 1.45), ban], cw * (1.0 if short else rong_quan),
                  da if short else quan['mau'])
            B.khoi(oval(ban[0] - sx * cw * 0.7, ban[1] - cw * 0.1, cw * 1.4, cw * 0.62), da)

    # ---- đạo cụ trước ngực
    phu = tt.get('phu', S.get('phu', []))       # tt['phu'] ghi đè (vd [] = không khăn, ['khan_hoi'] = quàng hờ)
    if tt.get('sau'):                           # quay lưng: đồ trước ngực bị thân che
        phu = [p for p in phu if p not in ('tui_bao_tu', 'gau_bong', 'khan_quang', 'khan_hoi')]
        tt['cam_dt'] = False
    if 'khan_hoi' in phu:       # khăn quàng đỏ vắt hờ quanh cổ, 2 vạt thõng thẳng, chưa thắt (tập 03)
        kq = than_top + (day - than_top) * 0.04
        B.khoi(poly([(X - a * 0.66, than_top - cw * 0.25), (X + a * 0.66, than_top - cw * 0.25),
                     (X + a * 0.40, kq + cw * 0.5), (X - a * 0.40, kq + cw * 0.5)]), 0xFFD8352B)
        for s_ in (-1, 1):
            x0 = X + s_ * a * 0.30
            B.khoi(poly([(x0 - a * 0.17, kq), (x0 + a * 0.17, kq), (x0 + s_ * a * 0.08 + a * 0.13, kq + (day - than_top) * 0.62),
                         (x0 + s_ * a * 0.08 - a * 0.15, kq + (day - than_top) * 0.56)]), 0xFFD8352B)
    if 'gau_bong' in phu:
        gau_bong(B, X, than_top + (day - than_top) * 0.55, cw * 2.0)
    if 'tui_bao_tu' in phu:
        tui_bao_tu(B, X, day - (day - than_top) * 0.10, b * 1.3)
    if 'khan_quang' in phu:     # khăn quàng đỏ: nút thắt + 2 vạt
        kq = than_top + (day - than_top) * 0.06
        for s_, dx_ in ((-1, 0.10), (1, 0.16)):
            B.khoi(poly([(X - a * 0.08, kq), (X + a * 0.10, kq), (X + s_ * a * dx_ + a * 0.04, kq + (day - than_top) * 0.42),
                         (X + s_ * a * dx_ - a * 0.12, kq + (day - than_top) * 0.38)]), 0xFFD8352B)
        B.khoi(poly([(X - a * 0.62, than_top - cw * 0.2), (X + a * 0.62, than_top - cw * 0.2), (X, kq + cw * 0.6)]), 0xFFD8352B)
        B.khoi(oval(X, kq, cw * 0.75, cw * 0.6), 0xFFB82A22)

    # ---- tay
    for idx, (pa, pm, pb, hg, sau) in enumerate(tay):
        if sau:
            continue
        B.ong([pa, pm, pb], cw, mau_tay_ao, hoa=hoa_cua(ao) if k == 'do_bo' and False else None)
        if k in ('thun', 'do_bo'):   # tay áo ngắn
            ong = skia.Path(); ong.moveTo(*pa); ong.quadTo(*doan(pa, pm, 0.35), *doan(pa, pm, 0.55 if k == 'do_bo' else 0.5))
            c.drawPath(ong, net(cw * 1.9 + 2 * B.L)); c.drawPath(ong, net(cw * 1.9, ao['mau']))
            if hoa_cua(ao):
                vung = skia.Path(); net(cw * 1.9).getFillPath(ong, vung)
                c.save(); c.clipPath(vung, doAntiAlias=True); hoa_van(c, vung.getBounds(), *hoa_cua(ao)); c.restore()
        elif k == 'ba_ba':
            cu = doan(pm, pb, 0.82)
            c.drawCircle(*cu, cw * 0.72, to(ao['mau'])); c.drawCircle(*cu, cw * 0.72, net(B.L * 0.8))
        is_phai = pa[0] > X
        if tt.get('cam_dt', S['tay'] == 'dien_thoai') and is_phai:
            dien_thoai(B, pb[0], pb[1], tr)
        if (tt.get('cam_ly') or {}).get(1 if is_phai else -1):
            ly_bia(B, pb[0], pb[1], tr, 1 if is_phai else -1)
        if 'tua_vit' in phu and not is_phai:
            tua_vit(B, pb[0], pb[1], tr)
        if 'quat_nan' in phu and is_phai:
            quat_nan(B, pb[0], pb[1] - tr * 0.2, tr)
        B.ban_tay(pb[0], pb[1], tr, da, hg)

    # ---- đầu (xoay quanh cằm)
    xoay_dau()
    for s in (-1, 1):
        B.khoi(oval(hcx + s * hw * 0.48, hcy + hh * 0.08, hw * 0.10, hh * 0.12), da)
    dau = skia.Path(); dau.addOval(skia.Rect.MakeLTRB(hcx - hw / 2, hcy - hh / 2, hcx + hw / 2, hcy + hh / 2))
    B.khoi(dau, da)
    if tt.get('sau'):                 # quay lưng: khối tóc ôm đầu, chừa gáy da + tai hai bên (không vẽ mặt)
        toc_sau(B, S['toc'][0], hcx, hcy, hw, hh, S['toc'][1])
        c.restore()
        return
    ve_mat(B, S, hcx, hcy, hw, hh)
    TOC[S['toc'][0]](B, hcx, hcy, hw, hh, S['toc'][1], truoc=True)
    if M.get('mo_hoi'):   # giọt mồ hôi vẽ sau tóc cho khỏi bị che
        ve_mat(B, dict(S, mat=dict(M, mo_hoi='ve', mieng='_', mat='_bo', nuoc_mat=False, chi_mo_hoi=True)), hcx, hcy, hw, hh)
    # tay gãi gáy của Ba: bàn tay ló ra sau tai
    c.restore()
    if kieu_tay == 'gai_gay' and not (tt.get('tay') and 1 in tt['tay']):
        B.ban_tay(hcx + hw * 0.52 + ddx, hcy - hh * 0.02 + ddy, tr, da, -1)


def ve_con_muc(c, X, G, s=1.0, L=5.5):
    B = But(c, L)
    den, mom = 0xFF2E2826, 0xFF4A403C
    r = 60 * s
    B.khoi(oval(X + r * 1.1, G - r * 0.5, r * 0.75, r * 0.22), den)                      # đuôi
    B.khoi(oval(X, G - r * 1.2, r * 1.05, r * 1.25), den, bong=oval(X + r * 1.0, G - r * 1.2, r * 0.4, r * 1.3))  # thân ngồi
    for sx in (-1, 1):
        B.khoi(oval(X + sx * r * 0.45, G - r * 0.18, r * 0.40, r * 0.22), den)             # chân trước
    hx, hy = X - r * 0.05, G - r * 2.75
    for sx in (-1, 1):   # tai cụp
        e = skia.Path(); e.moveTo(hx + sx * r * 0.55, hy - r * 0.55)
        e.quadTo(hx + sx * r * 1.25, hy - r * 0.45, hx + sx * r * 1.0, hy + r * 0.35)
        e.quadTo(hx + sx * r * 0.75, hy, hx + sx * r * 0.40, hy - r * 0.30); e.close()
        B.khoi(e, den)
    B.khoi(oval(hx, hy, r * 0.88, r * 0.80), den)
    B.khoi(oval(hx, hy + r * 0.38, r * 0.48, r * 0.33), mom)
    c.drawPath(oval(hx, hy + r * 0.24, r * 0.16, r * 0.11), to(0xFF111111))
    lung = skia.Path(); lung.moveTo(hx - r * 0.12, hy + r * 0.55); lung.quadTo(hx, hy + r * 1.05, hx + r * 0.15, hy + r * 0.55); lung.close()
    B.khoi(lung, 0xFFE07A7A)
    for sx in (-1, 1):
        ex = hx + sx * r * 0.33
        c.drawPath(oval(ex, hy - r * 0.12, r * 0.19, r * 0.21), to(TRANG)); c.drawPath(oval(ex, hy - r * 0.12, r * 0.19, r * 0.21), net(L * 0.7))
        c.drawCircle(ex + r * 0.04, hy - r * 0.08, r * 0.09, to(0xFF111111))
        c.drawCircle(ex, hy - r * 0.14, r * 0.035, to(TRANG))
    # vòng cổ đỏ
    c.drawLine(hx - r * 0.55, hy + r * 0.80, hx + r * 0.55, hy + r * 0.80, net(r * 0.16 + 2 * L)); c.drawLine(hx - r * 0.55, hy + r * 0.80, hx + r * 0.55, hy + r * 0.80, net(r * 0.16, 0xFFC0463E))


# =================================================================== xuất ảnh
def chu(c, s, x, y, size, col=NET, dam=True):
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold() if dam else skia.FontStyle.Normal()), size)
    c.drawString(s, x - f.measureText(s) / 2, y, f, to(col))


def main():
    W, H = 3000, 1150
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(0xFFF6F1E7)
    chu(c, 'GIA ĐÌNH MIỀN TÂY – bản vẽ 1 (thân quả lê · đầu đè thân · tay chân ống mềm)', W / 2, 70, 46)
    G = 1030
    c.drawLine(60, G + 4, W - 60, G + 4, net(3, 0xFFCFC3B0))
    vt = [('ngoai', 330), ('ba', 820), ('ma', 1330), ('bao', 1830), ('ut', 2290)]
    nhan = dict(ngoai='Ngoại (72)', ba='Ba – Tư Lộc (43)', ma='Má – Năm Hồng (40)', bao='Bảo – anh Hai (13)', ut='Bé Út (6)')
    for ma, x in vt:
        ve_nv(c, ma, x, G)
        chu(c, nhan[ma], x, G + 70, 32, 0xFF6B5E52)
    ve_con_muc(c, 2700, G)
    chu(c, 'Con Mực', 2700, G + 70, 32, 0xFF6B5E52)
    out = os.path.join(DIR, 'ca-nha.png')
    surf.makeImageSnapshot().save(out, skia.kPNG)
    print(out)
    # từng người, nền trong suốt
    for ma, _ in vt:
        s2 = skia.Surface(700, 900); c2 = s2.getCanvas(); c2.clear(0x00000000)
        ve_nv(c2, ma, 350, 860, scale=min(1.0, 760 / NV[ma]['T']))
        s2.makeImageSnapshot().save(os.path.join(DIR, f'{ma}.png'), skia.kPNG)


if __name__ == '__main__':
    main()
