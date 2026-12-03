"""Đạo cụ tập 03 – Bán mở hàng: ống tre tiết kiệm, hộp bánh quy thiếc đựng tiền, chai nước suối, dây cà phê 3in1,
bịch snack + vỏ rách, giỏ nhựa đan đi chợ, tiền 5k/10k/50k (thẳng / cuộn tròn), que tre.
Vẽ theo ảnh mẫu docs/mau-tap03/ (ghi-chu-mau.md). Màu phẳng, mọi chi tiết có nét viền, không chữ/logo thật.
    python tap03.py → dao-cu-tap03.png (bảng xem nhanh)"""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
sys.path.insert(0, DIR)
from nhan_vat import to, net, poly, oval, But  # noqa: E402
from tap02 import viet  # noqa: E402

FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())


def _rr(x, y, w, h, r):
    return skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r))


# ------------------------------------------------------------------ ống tre
def ong_tre(c, x, y, h=220, L=4.0, lac=0.0, giay=True):
    """ống tre tiết kiệm đứng. (x, y) = đáy giữa. lac = độ nghiêng (độ) khi lắc."""
    B = But(c, L)
    w = h * 0.5
    c.save(); c.rotate(lac, x, y)
    than = _rr(x - w / 2, y - h, w, h, w * 0.10)
    B.khoi(than, 0xFFD9A54E)
    c.save(); c.clipPath(than, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(x + w * 0.22, y - h, w * 0.28, h), to(0xFFC08A3A))        # mảng tối bên phải
    for k in (-0.30, -0.12, 0.08, 0.30):                                                     # vân dọc
        c.drawLine(x + k * w, y - h * 0.93, x + k * w + 2, y - h * 0.06, net(max(1.5, L * 0.45), 0x80A46A26))
    c.restore()
    # mắt tre: gờ ở đỉnh và ở 1/3 dưới
    for yy in (y - h + h * 0.05, y - h * 0.32):
        B.khoi(_rr(x - w * 0.54, yy - h * 0.025, w * 1.08, h * 0.05, h * 0.02), 0xFFC99540)
    # mặt đỉnh kín (elip)
    B.khoi(oval(x, y - h, w * 0.47, w * 0.13), 0xFFE7BE6A)
    # khe nhét tiền
    c.drawPath(_rr(x - w * 0.24, y - h * 0.84, w * 0.48, h * 0.035, h * 0.015), to(0xFF2A1A10))
    if giay:   # mẩu giấy dán "MUA BANH"
        g = _rr(x - w * 0.40, y - h * 0.66, w * 0.80, h * 0.20, 4)
        B.khoi(g, 0xFFFBF6E8)
        viet(c, 'MUA BANH', x, y - h * 0.53, h * 0.062, 0xFF2A3A6A, dam=True, giua=True)
    c.restore()


def que_tre(c, x1, y1, x2, y2, L=4.0):
    c.drawLine(x1, y1, x2, y2, net(L * 2 + 6, 0xFF3B2A22))
    c.drawLine(x1, y1, x2, y2, net(6, 0xFFD9B16A))


# ------------------------------------------------------------------ hộp bánh thiếc
def hop_thiec(c, x, y, r=110, L=4.0, mo=0.0, tien=0):
    """hộp bánh quy thiếc tròn xanh dương (nhìn chéo trên xuống). (x, y) = tâm đáy hộp.
    mo 0..1 = nắp hé lên; tien = số tờ tiền thấy bên trong khi mở."""
    B = But(c, L)
    ry = r * 0.36; h = r * 0.42
    # thân
    than = skia.Path(); than.addRect(skia.Rect.MakeXYWH(x - r, y - h, 2 * r, h))
    than.addPath(oval(x, y, r, ry))
    B.khoi(than, 0xFF2F6FB8)
    c.drawRect(skia.Rect.MakeXYWH(x - r + L, y - h * 0.62, 2 * r - 2 * L, h * 0.14), to(0xFFF2C14E))   # sọc vàng
    # miệng hộp
    B.khoi(oval(x, y - h, r, ry), 0xFFB9C4CE)
    if tien:
        for i in range(min(tien, 4)):
            tien_to(c, x - r * 0.25 + i * r * 0.16, y - h - ry * 0.05, 5000 if i % 2 else 10000, s=r / 260, L=L * 0.8, goc=-8 + i * 9)
    # nắp
    ny = y - h - (r * 0.55) * mo
    c.save()
    if mo:
        c.rotate(-22 * mo, x - r, ny)
    B.khoi(oval(x, ny - 6, r * 1.03, ry * 1.03), 0xFF2A63A8)
    B.khoi(oval(x, ny - 10, r * 0.86, ry * 0.84), 0xFF3B7FCC)
    for k, (dx, dy) in enumerate(((-0.42, -0.05), (-0.05, 0.12), (0.36, -0.04), (0.0, -0.32))):   # bánh quy in nắp
        cx, cy = x + dx * r, ny - 10 + dy * ry * 1.6
        B.khoi(oval(cx, cy, r * 0.17, r * 0.17 * 0.40), 0xFFE8B14C)
        c.drawPath(oval(cx, cy, r * 0.08, r * 0.08 * 0.40), to(0xFFC98A2E))
    c.restore()


# ------------------------------------------------------------------ tiền
MAU_TIEN = {5000: (0xFF9CC3E8, 0xFF5F8FC4), 10000: (0xFFD9B46A, 0xFFAF8338), 20000: (0xFF8DB8E6, 0xFF6E9ED6),
            50000: (0xFFE2A3C8, 0xFFC46FA6)}


def tien_to(c, x, y, menh_gia=10000, s=1.0, L=4.0, goc=0):
    """tờ tiền polymer thẳng (cách điệu, không in hình thật). (x, y) = tâm."""
    nen, dam = MAU_TIEN[menh_gia]
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    B.khoi(_rr(x - 92 * s, y - 44 * s, 184 * s, 88 * s, 8 * s), nen)
    c.drawPath(oval(x + 54 * s, y - 4 * s, 22 * s, 28 * s), to(0xFFEFF4F8))
    c.drawPath(oval(x - 34 * s, y - 6 * s, 30 * s, 26 * s), to(dam))
    f = skia.Font(FB, 22 * s)
    t = str(menh_gia)
    c.drawString(t, x + 40 * s - f.measureText(t), y + 36 * s, f, to(0xFF2A2A40))
    c.restore()


def tien_cuon(c, x, y, menh_gia=5000, s=1.0, L=4.0, goc=0):
    """tờ tiền lẻ cuộn tròn (rút từ ống tre): trụ ngắn nằm ngang, đầu cuộn xoắn, cột thun đỏ."""
    nen, dam = MAU_TIEN[menh_gia]
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    B.khoi(_rr(x - 46 * s, y - 15 * s, 92 * s, 30 * s, 14 * s), nen)
    c.drawRect(skia.Rect.MakeXYWH(x - 10 * s, y - 13 * s, 30 * s, 26 * s), to(dam))
    B.khoi(oval(x + 44 * s, y, 8 * s, 15 * s), nen)
    q = skia.Path(); q.moveTo(x + 44 * s, y - 8 * s); q.quadTo(x + 50 * s, y, x + 42 * s, y + 6 * s)
    c.drawPath(q, net(L * 0.6))
    c.drawLine(x - 26 * s, y - 15 * s, x - 26 * s, y + 15 * s, net(5 * s, 0xFFD8352B))
    c.restore()


# ------------------------------------------------------------------ nước, cà phê, snack
def chai_nuoc(c, x, y, h=200, L=4.0, muc=1.0, co_nap=True, goc=0):
    """chai nước suối 500ml nhựa trong, nắp xanh, nhãn băng xanh–trắng. (x, y) = đáy giữa. muc = mực nước 0..1."""
    B = But(c, L)
    w = h * 0.30
    c.save(); c.rotate(goc, x, y)
    p = skia.Path()
    p.moveTo(x - w / 2, y); p.lineTo(x - w / 2, y - h * 0.62)
    p.quadTo(x - w / 2, y - h * 0.80, x - w * 0.20, y - h * 0.86); p.lineTo(x - w * 0.20, y - h * 0.92)
    p.lineTo(x + w * 0.20, y - h * 0.92); p.lineTo(x + w * 0.20, y - h * 0.86)
    p.quadTo(x + w / 2, y - h * 0.80, x + w / 2, y - h * 0.62); p.lineTo(x + w / 2, y); p.close()
    B.khoi(p, 0xFFEAF4FA)
    c.save(); c.clipPath(p, doAntiAlias=True)
    top = y - h * 0.86 * muc
    c.drawRect(skia.Rect.MakeLTRB(x - w, top, x + w, y), to(0xFFBFDDEF))
    c.drawRect(skia.Rect.MakeXYWH(x - w, y - h * 0.50, 2 * w, h * 0.20), to(0xFF2C6CB5))      # nhãn
    c.drawRect(skia.Rect.MakeXYWH(x - w, y - h * 0.44, 2 * w, h * 0.07), to(0xFFFFFFFF))
    c.drawLine(x - w * 0.30, y - h * 0.75, x - w * 0.30, y - h * 0.08, net(3, 0xB0FFFFFF))    # vệt bóng phẳng
    c.restore()
    c.drawPath(p, net(L))
    if co_nap:
        B.khoi(_rr(x - w * 0.24, y - h * 1.0, w * 0.48, h * 0.09, 3), 0xFF2C6CB5)
    c.restore()


def day_ca_phe(c, x, y, n=5, s=1.0, L=4.0, goc=0):
    """dây cà phê sữa 3in1: n gói đỏ nâu nối dọc, mỗi gói in 1 ly cà phê sữa (không logo). (x, y) = đỉnh giữa."""
    B = But(c, L)
    gw, gh = 70 * s, 92 * s
    c.save(); c.rotate(goc, x, y)
    for i in range(n):
        yy = y + i * gh
        B.khoi(_rr(x - gw / 2, yy, gw, gh, 4 * s), 0xFF9E2A22)
        c.drawRect(skia.Rect.MakeXYWH(x - gw / 2 + L, yy + gh * 0.08, gw - 2 * L, gh * 0.14), to(0xFFE6B34A))
        # ly cà phê sữa
        ly = poly([(x - 14 * s, yy + gh * 0.42), (x + 14 * s, yy + gh * 0.42), (x + 10 * s, yy + gh * 0.82), (x - 10 * s, yy + gh * 0.82)])
        B.khoi(ly, 0xFFFBF3E4)
        c.drawRect(skia.Rect.MakeXYWH(x - 12 * s, yy + gh * 0.50, 24 * s, gh * 0.10), to(0xFFB07A4A))
        if i:   # mép răng cưa chỗ nối
            for k in range(6):
                xx = x - gw / 2 + (k + 0.5) * gw / 6
                c.drawPath(poly([(xx - 5 * s, yy), (xx, yy + 5 * s), (xx + 5 * s, yy)]), to(0xFF7A1E18))
    c.restore()


def bich_snack(c, x, y, s=1.0, L=4.0, mau=0xFFF2A23A, rach=False, goc=0):
    """bịch snack: gối phồng, 2 mép răng cưa trên–dưới, cửa sổ hình bánh (không logo). rach = vỏ đã xé, xẹp."""
    B = But(c, L)
    w, h = 110 * s, 150 * s
    c.save(); c.rotate(goc, x, y)
    if rach:
        p = poly([(x - w * 0.45, y - h * 0.32), (x - w * 0.10, y - h * 0.42), (x + w * 0.05, y - h * 0.28), (x + w * 0.22, y - h * 0.44),
                  (x + w * 0.46, y - h * 0.30), (x + w * 0.42, y + h * 0.40), (x - w * 0.48, y + h * 0.42)])
        B.khoi(p, mau)
        for k in (-0.25, 0.05, 0.28):
            c.drawLine(x + k * w, y - h * 0.20, x + k * w + 8 * s, y + h * 0.30, net(L * 0.6, 0x60000000))
    else:
        p = skia.Path(); p.moveTo(x - w / 2, y - h / 2)
        p.quadTo(x, y - h * 0.44, x + w / 2, y - h / 2); p.quadTo(x + w * 0.58, y, x + w / 2, y + h / 2)
        p.quadTo(x, y + h * 0.44, x - w / 2, y + h / 2); p.quadTo(x - w * 0.58, y, x - w / 2, y - h / 2); p.close()
        B.khoi(p, mau)
        c.drawPath(oval(x, y + h * 0.05, w * 0.28, h * 0.16), to(0xFFFBE7B0))
        for k in range(3):
            c.drawPath(oval(x - w * 0.12 + k * w * 0.12, y + h * 0.05 + (k % 2) * 6 * s, 11 * s, 7 * s), to(0xFFE0A13A))
    for yy in (y - h / 2, y + h * (0.40 if rach else 0.5)):   # mép răng cưa
        for k in range(7):
            xx = x - w * 0.45 + k * w * 0.15
            c.drawPath(poly([(xx - 6 * s, yy), (xx, yy + (6 if yy < y else -6) * s), (xx + 6 * s, yy)]), to(0xFFC07A20))
    c.restore()


# ------------------------------------------------------------------ giỏ đi chợ
def gio_cho(c, x, y, w=180, L=4.0, rau=True, m1=0xFF3FA65A, m2=0xFFF2C94C):
    """giỏ nhựa đan đi chợ: hình thang ngược, ô caro 2 màu, 2 quai cung xanh. (x, y) = đáy giữa."""
    B = But(c, L)
    h = w * 0.62
    if rau:   # ngọn rau muống + hành lú lên
        for k, dx in enumerate((-0.30, -0.10, 0.12, 0.30)):
            q = skia.Path(); q.moveTo(x + dx * w, y - h)
            q.quadTo(x + dx * w - 10, y - h - w * 0.28, x + dx * w + (14 if k % 2 else -14), y - h - w * 0.38)
            c.drawPath(q, net(L * 2 + 7, 0xFF3B2A22)); c.drawPath(q, net(7, 0xFF4E9A3A))
        B.khoi(oval(x + w * 0.05, y - h - 6, w * 0.30, w * 0.10), 0xFF6DB24A)
    than = poly([(x - w / 2, y - h), (x + w / 2, y - h), (x + w * 0.38, y), (x - w * 0.38, y)])
    B.khoi(than, m1)
    c.save(); c.clipPath(than, doAntiAlias=True)
    o = w / 9
    for i in range(10):
        for j in range(8):
            if (i + j) % 2:
                c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + i * o, y - h + j * o, o, o), to(m2))
    c.restore()
    c.drawPath(than, net(L))
    for sx in (-1, 1):   # quai
        q = skia.Path(); q.moveTo(x + sx * w * 0.38, y - h)
        q.quadTo(x + sx * w * 0.20, y - h - w * 0.55, x + sx * w * 0.02, y - h)
        c.drawPath(q, net(L * 2 + 8, 0xFF3B2A22)); c.drawPath(q, net(8, 0xFF2E7FC0))


def tui_quan_lon(c, x, y, s=1.0, L=4.0):
    """túi quần lộn ra trống trơn (cận): vải túi trắng ngà lòi ra khỏi đường may quần."""
    B = But(c, L)
    B.khoi(_rr(x - 130 * s, y - 120 * s, 260 * s, 240 * s, 10 * s), 0xFF4A5A72)                 # vải quần
    c.drawLine(x - 70 * s, y - 120 * s, x - 30 * s, y - 40 * s, net(L))
    p = skia.Path(); p.moveTo(x - 30 * s, y - 40 * s)
    p.quadTo(x - 70 * s, y + 40 * s, x - 10 * s, y + 90 * s); p.quadTo(x + 40 * s, y + 70 * s, x + 30 * s, y - 10 * s); p.close()
    B.khoi(p, 0xFFF1EAD8)


def main():
    W, H = 2000, 1150
    s_ = skia.Surface(W, H); c = s_.getCanvas(); c.clear(0xFFF6F1E7)
    f = skia.Font(FB, 44); fn = skia.Font(FB, 26)
    c.drawString('Tập 03 – Bán mở hàng: đạo cụ (vẽ theo ảnh mẫu docs/mau-tap03)', 40, 70, f, to(0xFF3B2A22))

    def nhan(t, x, y):
        c.drawString(t, x - fn.measureText(t) / 2, y, fn, to(0xFFC0392B))
    ong_tre(c, 150, 420); ong_tre(c, 330, 420, lac=12, giay=False); nhan('ống tre tiết kiệm · lắc', 240, 470)
    que_tre(c, 230, 560, 300, 700)
    hop_thiec(c, 600, 400); hop_thiec(c, 860, 400, mo=1.0, tien=4); nhan('hộp bánh thiếc · đóng / mở', 730, 470)
    chai_nuoc(c, 1060, 420); chai_nuoc(c, 1160, 420, muc=0.45, co_nap=False); nhan('nước suối · đã uống', 1110, 470)
    day_ca_phe(c, 1320, 150, n=3); nhan('dây cà phê', 1320, 470)
    bich_snack(c, 1500, 330); bich_snack(c, 1660, 360, mau=0xFF3FA65A); nhan('bịch snack', 1580, 470)
    bich_snack(c, 1850, 360, rach=True, goc=-10); nhan('vỏ rách', 1850, 470)
    gio_cho(c, 200, 960); nhan('giỏ đi chợ có rau', 200, 1010)
    for i, (m, cu) in enumerate(((5000, 0), (10000, 0), (50000, 0))):
        tien_to(c, 520 + i * 210, 820, m)
    nhan('tiền 5k · 10k · 50k', 730, 900)
    for i, m in enumerate((5000, 5000, 5000, 10000)):
        tien_cuon(c, 1100 + i * 120, 820 + (i % 2) * 40, m, goc=-10 + i * 7)
    nhan('tiền lẻ cuộn tròn (từ ống tre)', 1280, 900)
    tui_quan_lon(c, 1750, 820, 0.9); nhan('túi quần lộn', 1750, 1010)
    out = os.path.join(DIR, 'dao-cu-tap03.png')
    s_.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()


def tien_xap(c, hx, hy, menh=(20000, 5000), s=0.3, L=3.0, huong=1, goc=0):
    """xấp tiền CẦM trong tay: (hx, hy) = bàn tay, các tờ xòe ra phía `huong` (+1 phải / -1 trái), tay kẹp đầu tờ.
    mặc định 20k + 5k = 25 ngàn."""
    for i, m in enumerate(menh):
        tien_to(c, hx + huong * (62 + i * 10) * s, hy - 6 * s - i * 16 * s, m, s, L, goc + huong * (i * 12 - 4))
