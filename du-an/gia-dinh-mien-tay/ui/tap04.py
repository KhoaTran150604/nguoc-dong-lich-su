"""Đạo cụ tập 04 – "13 bậc thang". Màu phẳng, mọi khối có viền, không glow.

    dia_xoai(c, x, y, s, L)            dĩa sứ trắng viền xanh + xoài cát cắt miếng (khía ô vuông)
    dt_game(c, cx, cy, rong, L, loa)    điện thoại cầm NGANG, màn game tự vẽ + nhãn 'LOA NGOÀI · TÍ'
    so_bac(c, n, x, y, size)            số bậc còn lại (đếm ngược) góc màn hình
    python tap04.py → dao-cu-tap04.png
"""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, oval, poly  # noqa: E402

FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
FBLACK = skia.Typeface('Segoe UI Black') or FB
VIEN = 0xFF2A2420
XANH_DT = 0xFF5FE0F0          # ánh màn hình điện thoại (phẳng)


def dia_xoai(c, x, y, s=1.0, L=4.0):
    """(x, y) = tâm dĩa. Dĩa rộng ~220*s px."""
    c.drawPath(oval(x, y + 6 * s, 112 * s, 34 * s), to(0x33000000))
    c.drawPath(oval(x, y, 112 * s, 34 * s), to(0xFFFDFBF4)); c.drawPath(oval(x, y, 112 * s, 34 * s), net(L, VIEN))
    c.drawPath(oval(x, y - 2 * s, 92 * s, 24 * s), net(L * 0.6, 0xFF3E7FA8))
    for i, (dx, dy, g) in enumerate(((-48, -14, -12), (0, -20, 4), (46, -12, 14), (-22, -2, -4), (24, 0, 8))):
        c.save(); c.translate(x + dx * s, y + dy * s); c.rotate(g)
        mieng = skia.Path(); mieng.moveTo(-34 * s, 8 * s); mieng.quadTo(0, -34 * s, 34 * s, 8 * s); mieng.close()
        c.drawPath(mieng, to(0xFFF7B733)); c.drawPath(mieng, net(L * 0.8, VIEN))
        for k in (-14, 0, 14):                                   # khía ô vuông
            c.drawLine(k * s, -14 * s, k * s, 6 * s, net(L * 0.4, 0xFFD98A14))
        c.drawLine(-26 * s, 0, 26 * s, 0, net(L * 0.4, 0xFFD98A14))
        c.drawLine(-32 * s, 8 * s, 32 * s, 8 * s, net(L * 0.9, 0xFFB9D46A))   # vỏ xanh vàng
        c.restore()


def dt_game(c, cx, cy, rong=600, L=5.0, loa=True, sang=True):
    """điện thoại nằm ngang; sang=False → màn tối."""
    cao = rong * 0.48
    than = skia.Rect.MakeXYWH(cx - rong / 2, cy - cao / 2, rong, cao)
    c.drawRoundRect(than, cao * 0.16, cao * 0.16, to(0xFF2C3440)); c.drawRoundRect(than, cao * 0.16, cao * 0.16, net(L, VIEN))
    m = skia.Rect.MakeXYWH(cx - rong * 0.44, cy - cao * 0.40, rong * 0.88, cao * 0.80)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(m, 10, 10), doAntiAlias=True)
    if not sang:
        c.drawRect(m, to(0xFF10141C)); c.restore(); return
    c.drawRect(m, to(0xFF4F7A45))
    c.drawLine(m.left(), m.bottom() + 20, m.right(), m.top() - 20, net(cao * 0.22, 0xFF9C8460))   # đường giữa
    for fx, fy, col in ((0.30, 0.65, 0xFF3E7CC4), (0.62, 0.42, 0xFFC0463E), (0.70, 0.55, 0xFFC0463E)):
        c.drawCircle(m.left() + m.width() * fx, m.top() + m.height() * fy, cao * 0.07, to(col))
        c.drawCircle(m.left() + m.width() * fx, m.top() + m.height() * fy, cao * 0.07, net(3, VIEN))
    for a in range(3):                                            # tia bắn
        x0 = m.left() + m.width() * (0.34 + a * 0.06); y0 = m.top() + m.height() * (0.60 - a * 0.04)
        c.drawLine(x0, y0, x0 + m.width() * 0.08, y0 - m.height() * 0.05, net(5, 0xFFFFE066))
    for fx, fy, r in ((0.88, 0.75, 0.10), (0.78, 0.86, 0.06), (0.80, 0.62, 0.06)):
        c.drawCircle(m.left() + m.width() * fx, m.top() + m.height() * fy, cao * r, to(0x88FFFFFF))
    c.drawCircle(m.left() + m.width() * 0.12, m.top() + m.height() * 0.78, cao * 0.12, to(0x55FFFFFF))
    if loa:                                                       # nhãn cuộc gọi loa ngoài
        nh = skia.Rect.MakeXYWH(m.left() + 10, m.top() + 10, m.width() * 0.52, cao * 0.17)
        c.drawRoundRect(nh, 14, 14, to(0xEE2FB35A)); c.drawRoundRect(nh, 14, 14, net(3, VIEN))
        u = cao * 0.17; lx, ly = nh.left() + u * 0.35, nh.centerY()               # cái loa vẽ tay
        c.drawPath(poly([(lx, ly - u * 0.12), (lx + u * 0.14, ly - u * 0.12), (lx + u * 0.32, ly - u * 0.30),
                         (lx + u * 0.32, ly + u * 0.30), (lx + u * 0.14, ly + u * 0.12), (lx, ly + u * 0.12)]), to(0xFFFFFFFF))
        for r in (0.22, 0.36):
            c.drawArc(skia.Rect.MakeLTRB(lx + u * 0.32 - u * r, ly - u * r, lx + u * 0.32 + u * r, ly + u * r), -45, 90, False,
                      net(3, 0xFFFFFFFF))
        f = skia.Font(FB, cao * 0.10)
        c.drawString('LOA NGOÀI · TÍ', lx + u * 0.85, nh.top() + cao * 0.125, f, to(0xFFFFFFFF))
    c.restore()


def so_bac(c, n, x=900, y=300, size=230):
    """số bậc còn lại + chữ 'BẬC' nhỏ. Viền đen dày, vàng."""
    f = skia.Font(FBLACK, size); s = str(n)
    w = f.measureText(s)
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=size * 0.16, Color=VIEN,
                   StrokeJoin=skia.Paint.kRound_Join)
    c.drawString(s, x - w / 2, y, f, p); c.drawString(s, x - w / 2, y, f, to(0xFFFFD23F))
    f2 = skia.Font(FBLACK, size * 0.22); s2 = 'BẬC'
    w2 = f2.measureText(s2)
    p.setStrokeWidth(size * 0.05)
    c.drawString(s2, x - w2 / 2, y + size * 0.32, f2, p); c.drawString(s2, x - w2 / 2, y + size * 0.32, f2, to(0xFFFFFFFF))


def main():
    s = skia.Surface(1600, 700); c = s.getCanvas(); c.clear(0xFFF6F1E7)
    dia_xoai(c, 220, 300, s=1.4)
    dt_game(c, 760, 260, 620)
    dt_game(c, 760, 560, 400, sang=False)
    so_bac(c, 13, 1350, 330)
    s.makeImageSnapshot().save(os.path.join(DIR, 'dao-cu-tap04.png'), skia.kPNG)
    print('dao-cu-tap04 xong')


if __name__ == '__main__':
    main()
