"""Đạo cụ tập 03 – "Má mà kiếm ra là biết tay Má!": cặp sách (có/không khăn đỏ cột ở quai, đung đưa),
khăn quàng đỏ rời (Má cầm giơ lên), cái vá, đồng hồ treo tường (giờ:phút), đồ bay (áo, quần, vớ).
Thanh: ve_nv(c, 'bao_hs', ..., tt={'phu': []}) = không khăn · ['khan_hoi'] = quàng hờ · ['khan_quang'] = đã thắt.
Màu phẳng, viền đều, không chữ/logo thật.
    python tap03_kiem.py → dao-cu-tap03b.png (bảng xem nhanh)"""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, poly, oval, But, ve_nv  # noqa: E402

FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
DO = 0xFFD8352B; DO_TOI = 0xFFB82A22


def _rr(x, y, w, h, r):
    return skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r))


# ------------------------------------------------------------------ khăn quàng
def khan_cot(c, x, y, s=1.0, L=4.0, dua=0.0):
    """khăn đỏ cột nút ở quai cặp: (x, y) = nút. dua = góc đung đưa (độ) của 2 vạt."""
    B = But(c, L)
    c.save(); c.rotate(dua, x, y)
    for k, (dx, dl) in enumerate(((-14, 70), (12, 58))):
        B.khoi(poly([(x - 9 * s, y), (x + 9 * s, y), (x + (dx + 10) * s, y + dl * s), (x + (dx - 12) * s, y + (dl - 8) * s)]), DO)
    c.restore()
    B.khoi(oval(x, y, 14 * s, 11 * s), DO_TOI)


def khan_roi(c, x, y, s=1.0, L=4.0, goc=0):
    """khăn quàng tam giác rời – Má cầm 1 góc giơ lên. (x, y) = chỗ tay cầm (góc trên)."""
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    B.khoi(poly([(x, y), (x + 40 * s, y + 150 * s), (x - 70 * s, y + 120 * s)]), DO)
    c.drawLine(x - 4 * s, y + 20 * s, x - 30 * s, y + 110 * s, net(L * 0.6, DO_TOI))
    c.restore()


# ------------------------------------------------------------------ cặp sách
def cap_sach(c, x, y, s=1.0, L=4.0, khan=True, dua=0.0, goc=0, lo=1.0):
    """cặp học sinh xanh dương treo. (x, y) = đỉnh quai xách. khan = có khăn cột ở quai.
    dua = góc đung đưa khăn; goc = cặp nghiêng (bị hất); lo 0..1 = phần khăn ló ra (0 = bị đống áo che)."""
    B = But(c, L)
    w, h = 190 * s, 210 * s
    c.save(); c.rotate(goc, x, y)
    q = skia.Path(); q.moveTo(x - 40 * s, y + 40 * s); q.cubicTo(x - 40 * s, y - 8 * s, x + 40 * s, y - 8 * s, x + 40 * s, y + 40 * s)
    c.drawPath(q, net(16 * s + 2 * L)); c.drawPath(q, net(16 * s, 0xFF2F4E86))                       # quai xách
    than = _rr(x - w / 2, y + 36 * s, w, h, 26 * s)
    B.khoi(than, 0xFF3D63A8)
    B.khoi(_rr(x - w / 2, y + 36 * s, w, h * 0.42, 26 * s), 0xFF4F78C0)                                 # nắp
    B.khoi(_rr(x - 16 * s, y + 36 * s + h * 0.36, 32 * s, 26 * s, 6 * s), 0xFFE0B84A)                   # khoá
    B.khoi(_rr(x - w * 0.34, y + 36 * s + h * 0.58, w * 0.68, h * 0.30, 16 * s), 0xFF345894)            # túi trước
    if khan and lo > 0:
        c.save()
        if lo < 1:
            c.clipRect(skia.Rect.MakeLTRB(x - w, y + 30 * s + (1 - lo) * 90 * s, x + w, y + 400 * s))
        khan_cot(c, x + 34 * s, y + 30 * s, s * 1.5, L, dua)
        c.restore()
    c.restore()


# ------------------------------------------------------------------ cái vá
def cai_va(c, x, y, s=1.0, L=4.0, goc=0):
    """vá múc canh inox cán gỗ. (x, y) = chỗ tay cầm; goc 0 = muỗng chĩa lên."""
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    B.khoi(_rr(x - 9 * s, y - 40 * s, 18 * s, 90 * s, 8 * s), 0xFF8A5A34)        # cán gỗ
    B.khoi(_rr(x - 5 * s, y - 150 * s, 10 * s, 115 * s, 4 * s), 0xFFC9CED6)       # cán inox
    B.khoi(oval(x, y - 185 * s, 42 * s, 34 * s), 0xFFD9DEE6)                         # lòng vá
    B.khoi(oval(x + 8 * s, y - 192 * s, 14 * s, 9 * s), 0xFFF4F6FA)
    c.restore()


def roi_may(c, x, y, s=1.0, L=4.0, goc=150):
    """roi mây dài, mảnh, màu mây vàng nhạt có đốt. (x, y) = chỗ tay cầm (gần đuôi roi);
    goc 0 = roi chĩa thẳng lên, 180 = chĩa xuống. Cầm thấp: goc ~150 / -150."""
    B = But(c, L)
    dai, ro = 330 * s, 6.5 * s
    c.save(); c.rotate(goc, x, y)
    B.khoi(_rr(x - ro, y - dai, ro * 2, dai + 34 * s, ro), 0xFFE3C48E)
    for i in range(1, 6):                                                   # đốt mây
        yy = y - dai * i / 6
        c.drawLine(x - ro, yy, x + ro, yy, net(L * 0.7, 0xFFA77F4C))
    c.restore()


# ------------------------------------------------------------------ đồng hồ
def dong_ho(c, x, y, r=90, L=4.0, gio=6, phut=45):
    B = But(c, L)
    B.khoi(oval(x, y, r, r), 0xFFC0463E)
    B.khoi(oval(x, y, r * 0.84, r * 0.84), 0xFFFBF6E8)
    for i in range(12):
        a = i * math.pi / 6
        l = 0.16 if i % 3 == 0 else 0.08
        c.drawLine(x + math.sin(a) * r * 0.74, y - math.cos(a) * r * 0.74,
                   x + math.sin(a) * r * (0.74 - l), y - math.cos(a) * r * (0.74 - l), net(L * (1.2 if i % 3 == 0 else 0.7)))
    ag = (gio % 12 + phut / 60) * math.pi / 6; ap = phut * math.pi / 30
    c.drawLine(x, y, x + math.sin(ag) * r * 0.42, y - math.cos(ag) * r * 0.42, net(L * 2.2))
    c.drawLine(x, y, x + math.sin(ap) * r * 0.64, y - math.cos(ap) * r * 0.64, net(L * 1.4))
    c.drawCircle(x, y, L * 1.6, to(0xFF2A1A10))


# ------------------------------------------------------------------ đồ bay
def ao_thun(c, x, y, s=1.0, L=4.0, goc=0, mau=0xFFF2C94C):
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    B.khoi(poly([(x - 30 * s, y - 50 * s), (x - 70 * s, y - 30 * s), (x - 56 * s, y), (x - 38 * s, y - 8 * s), (x - 38 * s, y + 55 * s),
                 (x + 38 * s, y + 55 * s), (x + 38 * s, y - 8 * s), (x + 56 * s, y), (x + 70 * s, y - 30 * s), (x + 30 * s, y - 50 * s),
                 (x + 12 * s, y - 40 * s), (x - 12 * s, y - 40 * s)]), mau)
    c.restore()


def quan_dui(c, x, y, s=1.0, L=4.0, goc=0, mau=0xFF4F8F5A):
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    B.khoi(poly([(x - 44 * s, y - 40 * s), (x + 44 * s, y - 40 * s), (x + 52 * s, y + 40 * s), (x + 6 * s, y + 44 * s),
                 (x, y + 5 * s), (x - 6 * s, y + 44 * s), (x - 52 * s, y + 40 * s)]), mau)
    c.drawLine(x - 44 * s, y - 28 * s, x + 44 * s, y - 28 * s, net(L * 0.6))
    c.restore()


def vo(c, x, y, s=1.0, L=4.0, goc=0, mau=0xFFF6F4EE):
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    p = poly([(x - 12 * s, y - 40 * s), (x + 12 * s, y - 40 * s), (x + 12 * s, y + 10 * s), (x + 40 * s, y + 18 * s),
              (x + 38 * s, y + 38 * s), (x - 12 * s, y + 36 * s)])
    B.khoi(p, mau)
    c.drawLine(x - 12 * s, y - 30 * s, x + 12 * s, y - 30 * s, net(L * 0.6, 0xFFC0392B))
    c.restore()


def ao_khoac(c, x, y, s=1.0, L=4.0, goc=0, mau=0xFF2F4E86):
    """áo khoác đồng phục xanh đậm tay dài, dây kéo giữa, bo tay trắng (tập 03 – Thanh quên)."""
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    for sx in (-1, 1):                                                       # tay dài
        B.khoi(poly([(x + sx * 34 * s, y - 50 * s), (x + sx * 72 * s, y - 34 * s), (x + sx * 96 * s, y + 52 * s),
                     (x + sx * 74 * s, y + 60 * s), (x + sx * 40 * s, y - 4 * s)]), mau)
        B.khoi(poly([(x + sx * 96 * s, y + 52 * s), (x + sx * 74 * s, y + 60 * s), (x + sx * 70 * s, y + 48 * s),
                     (x + sx * 92 * s, y + 40 * s)]), 0xFFF6F4EE)
    B.khoi(poly([(x - 40 * s, y - 50 * s), (x - 12 * s, y - 42 * s), (x + 12 * s, y - 42 * s), (x + 40 * s, y - 50 * s),
                 (x + 42 * s, y + 62 * s), (x - 42 * s, y + 62 * s)]), mau)
    c.drawLine(x, y - 40 * s, x, y + 60 * s, net(L * 0.8, 0xFFC9CED6))     # dây kéo
    B.khoi(poly([(x - 14 * s, y - 44 * s), (x, y - 28 * s), (x + 14 * s, y - 44 * s), (x, y - 52 * s)]), 0xFFF6F4EE)  # cổ trắng
    c.restore()


DO_BAY = (ao_thun, quan_dui, vo, ao_khoac)
MAU_BAY = (0xFFF2C94C, 0xFF4F8F5A, 0xFFF6F4EE, 0xFF2F4E86)


def do_bay(c, k, t, x0, y0, x1, y1, s=1.0, L=4.0, cao=260):
    """sprite đồ thứ k (0..3) bay vòng cung từ (x0,y0) qua vai → rơi xuống sàn (x1,y1). t 0..1."""
    t = max(0.0, min(1.0, t))
    x = x0 + (x1 - x0) * t
    y = y0 + (y1 - y0) * t - cao * 4 * t * (1 - t)
    DO_BAY[k % 4](c, x, y, s, L, goc=(1 - t) * 0 + t * (200 + 90 * k) * (1 if k % 2 else -1), mau=MAU_BAY[k % 4])


def main():
    W, H = 2200, 1250
    s_ = skia.Surface(W, H); c = s_.getCanvas(); c.clear(0xFFF6F1E7)
    f = skia.Font(FB, 44); fn = skia.Font(FB, 26)
    c.drawString('Tập 03 – Má mà kiếm ra: đạo cụ + Thanh 3 trạng thái khăn', 40, 70, f, to(0xFF3B2A22))

    def nhan(t, x, y):
        c.drawString(t, x - fn.measureText(t) / 2, y, fn, to(0xFFC0392B))
    for i, (phu, ten) in enumerate((([], 'không khăn · ngực trống'), (['khan_hoi'], 'quàng hờ'), (['khan_quang'], 'đã thắt'))):
        X = 200 + i * 330
        ve_nv(c, 'bao_hs', X, 820, 0.85, tt={'phu': phu}); nhan(ten, X, 870)
    cap_sach(c, 1180, 160); nhan('cặp + khăn cột quai', 1180, 470)
    cap_sach(c, 1440, 160, dua=25, goc=-14); nhan('bị hất (đung đưa)', 1440, 470)
    cap_sach(c, 1700, 160, khan=False); nhan('cặp không khăn', 1700, 470)
    khan_roi(c, 1950, 200); nhan('khăn rời (Má giơ)', 1940, 470)
    cai_va(c, 1180, 790); nhan('cái vá', 1180, 870)
    dong_ho(c, 1440, 700); nhan('6:45', 1440, 870)
    dong_ho(c, 1680, 700, gio=6, phut=58); nhan('6:58', 1680, 870)
    for k in range(4):
        do_bay(c, k, 1.0, 0, 0, 1180 + k * 230, 1080)
    nhan('đồ bay: áo · quần · vớ · áo khoác', 1500, 1190)
    for k, t in enumerate((0.2, 0.45, 0.7)):     # quỹ đạo thử
        do_bay(c, k, t, 1950, 1150, 2150, 1150, s=0.6, cao=500)
    out = os.path.join(DIR, 'dao-cu-tap03b.png')
    s_.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
