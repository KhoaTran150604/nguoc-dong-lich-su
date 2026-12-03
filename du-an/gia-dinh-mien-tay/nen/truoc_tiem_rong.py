"""TOÀN CẢNH RỘNG trước tiệm (luật #33 – khung rộng, cam lia/zoom theo người) – 2160×1920 = 2 khung 9:16 nằm ngang.
Trái (x 0–1080): mặt tiền tiệm tạp hoá – dùng lại tang_tren/trong_tiem/bang_hieu/mai_bat của nen/truoc_tiem.py.
Phải (x 950–2160): nhà hàng xóm cửa cuốn + bồn nước inox trên mái, dây phơi đồ; dù bạt sọc đỏ trên vỉa hè
(mảng bóng phẳng); lu nước; cột điện dây chằng chịt; mép nhà thứ ba có giàn bông giấy. (#35: ≥3 đồ quen thuộc VN)
Trong tiệm: MÓC TREO KÉO ở tường trong giữa kệ và tủ mát (MOC_KEO) – cây kéo vẽ riêng theo khung (có/không).
Nét nền LN_NHO/LN mảnh hơn nét nhân vật (#34).

    python truoc_tiem_rong.py → truoc-tiem-rong.png
"""
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, poly, oval  # noqa: E402
from thuoc import VN, LN, LN_NHO, k, hcn, bong, chu  # noqa: E402
import truoc_tiem as TT  # noqa: E402

W, H = 2160, 1920
THEM, VIA_HE, LE_DUONG, CUA_TOP = TT.THEM, TT.VIA_HE, TT.LE_DUONG, TT.CUA_TOP
MOC_KEO = (600, CUA_TOP + 300)          # móc kéo trong tiệm (toạ độ toàn cảnh)
DU_X = 1560                             # chân dù bạt
COT_X = 1960                            # cột điện
NHA2 = (950, 1880)                      # nhà hàng xóm


def nen_dat(c):
    k(c, hcn(-10, THEM, W + 20, VIA_HE - THEM), 0xFFC9BBA0, LN_NHO)                          # bậc thềm
    c.drawRect(skia.Rect.MakeLTRB(0, VIA_HE, W, LE_DUONG), to(0xFFD9C9A8))                    # vỉa hè gạch
    for j, yy in enumerate(range(VIA_HE, LE_DUONG, 46)):
        c.drawLine(0, yy, W, yy, net(LN_NHO, 0xFFC2AF8C))
        for xx in range(-60 + (j % 2) * 45, W, 90):
            c.drawLine(xx, yy, xx, yy + 46, net(LN_NHO, 0xFFC2AF8C))
    k(c, hcn(-10, LE_DUONG, W + 20, 26), 0xFFB8B2A6, LN_NHO)                                  # bó vỉa
    c.drawRect(skia.Rect.MakeLTRB(0, LE_DUONG + 26, W, H), to(0xFF77777A))                    # đường nhựa
    for xx in range(-40, W, 260):
        c.drawRect(skia.Rect.MakeLTRB(xx, 1760, xx + 140, 1778), to(0xFFE9E6DC))


def nha_hang_xom(c):
    x0, x1 = NHA2
    top = 260
    # bồn nước inox trên mái (đồ quen thuộc)
    bx, by = 1420, top - 10
    k(c, hcn(bx - 130, by - 40, 260, 40), 0xFF9AA0A6, LN_NHO)                                   # chân kê
    k(c, hcn(bx - 150, by - 170, 300, 130, 60), 0xFFDDE3E6, LN)
    for dx in (-80, 0, 80):
        c.drawLine(bx + dx, by - 165, bx + dx, by - 45, net(LN_NHO, 0xFFB5BDC2))
    k(c, oval(bx, by - 172, 40, 12), 0xFFC4CCD0, LN_NHO)
    k(c, hcn(bx + 70, by - 140, 70, 34, 6), 0xFF3E7CC4, LN_NHO)
    chu(c, 'INOX', bx + 105, by - 114, 20, 0xFFFFFFFF)
    # thân nhà 2 tầng – vàng nhạt
    k(c, hcn(x0, top, x1 - x0, THEM - top), 0xFFF0D9A0, LN)
    k(c, hcn(x0 - 10, top - 16, x1 - x0 + 20, 24), 0xFFD8B878, LN_NHO)                          # mép mái bằng
    # tầng trên: cửa sổ song sắt + dây phơi đồ
    for wx in (1080, 1460):
        k(c, hcn(wx, 380, 260, 220, 4), 0xFF7FA8B8, LN_NHO)
        for i in range(1, 7):
            c.drawLine(wx + i * 37, 380, wx + i * 37, 600, net(4, 0xFF4A5654))
    c.drawLine(x0 + 20, 660, x1 - 20, 660, net(2.5, 0xFF4A4A4A))
    for i, (dx, col, ww, hh) in enumerate(((120, 0xFFE0567A, 90, 110), (260, 0xFF3E7CC4, 80, 140), (380, 0xFFF2C14E, 100, 90),
                                           (560, 0xFFFFFFFF, 90, 120), (700, 0xFF5E9A3E, 80, 150))):
        k(c, hcn(x0 + dx, 660, ww, hh, 6), col, LN_NHO)
        c.drawLine(x0 + dx + 10, 656, x0 + dx + 10, 668, net(5, 0xFF8A5A3A))
    k(c, hcn(x0 - 10, 760, x1 - x0 + 20, 22), 0xFFD8B878, LN_NHO)                              # gờ tầng
    # mái tôn chìa (xanh) che cửa cuốn
    k(c, poly([(x0, 800), (x1, 800), (x1 + 30, 880), (x0 - 10, 880)]), 0xFF4F8AA6, LN)
    for i in range(0, x1 - x0, 34):
        c.drawLine(x0 + i, 800, x0 + i - 4, 880, net(2, 0xFF3C7090))
    # cửa cuốn kéo xuống 2/3 (đóng – nhà vắng)
    cx0, cx1 = 1040, 1780
    k(c, hcn(cx0, 900, cx1 - cx0, THEM - 900), 0xFF3A3A3E, LN_NHO)
    k(c, hcn(cx0, 900, cx1 - cx0, 200), 0xFFB9C0C4, LN_NHO)
    for yy in range(912, 1100, 18):
        c.drawLine(cx0, yy, cx1, yy, net(2, 0xFF9AA2A6))
    c.drawLine(cx0, 1100, cx1, 1100, net(10, 0xFF6E767A))
    # lu nước sát tường
    lx = 1830
    k(c, oval(lx, THEM - 70, 62, 72), 0xFF8A5A3A, LN)
    k(c, oval(lx, THEM - 136, 46, 12), 0xFF6E4A30, LN_NHO)
    c.drawPath(poly([(lx - 50, THEM - 90), (lx + 50, THEM - 90), (lx + 46, THEM - 80), (lx - 46, THEM - 80)]), to(0xFFF2C14E))
    k(c, oval(lx, THEM - 146, 52, 12), 0xFFB0B4B8, LN_NHO)                                     # nắp tôn


def nha_ba(c):
    """mép nhà thứ ba + giàn bông giấy."""
    k(c, hcn(1880, 120, 300, THEM - 120), 0xFFE7C2B0, LN)
    k(c, hcn(1930, 300, 260, 260, 4), 0xFF8EB4C4, LN_NHO)
    for (x, y, r) in ((1900, 150, 70), (1990, 120, 60), (2080, 160, 80), (1950, 230, 60), (2120, 260, 70)):
        k(c, oval(x, y, r, r * 0.8), 0xFF5E9A3E, LN_NHO)
    for (x, y) in ((1880, 130), (1960, 100), (2030, 150), (2110, 120), (1920, 240), (2060, 230), (2140, 290), (1990, 200)):
        k(c, oval(x, y, 22, 18), 0xFFE0408A, LN_NHO)


def du_bat(c):
    """dù bạt sọc đỏ trắng cắm trên vỉa hè + mảng bóng phẳng dưới dù."""
    x, g = DU_X, 1420
    c.drawPath(oval(x - 30, g + 20, 250, 46), to(0x382A1A10))                                  # bóng dù (phẳng)
    k(c, poly([(x - 60, g + 6), (x + 60, g + 6), (x + 40, g - 20), (x - 40, g - 20)]), 0xFF5E6E6A, LN_NHO)   # chân đế
    c.drawLine(x, g - 20, x, 900, net(14 + 2 * LN_NHO, VN)); c.drawLine(x, g - 20, x, 900, net(14, 0xFFDDE3E6))
    top = 830
    tan = poly([(x, top - 60), (x + 300, top + 70), (x - 300, top + 70)])
    c.drawPath(tan, to(0xFFF4F4EE))
    c.save(); c.clipPath(tan, doAntiAlias=True)
    for i in range(-6, 6, 2):
        c.drawPath(poly([(x, top - 60), (x + i * 50, top + 80), (x + (i + 1) * 50, top + 80)]), to(0xFFD8352B))
    c.restore(); c.drawPath(tan, net(LN, VN))
    for i in range(12):
        k(c, oval(x - 275 + i * 50, top + 76, 25, 11), 0xFFD8352B if i % 2 == 0 else 0xFFF4F4EE, LN_NHO)


def cot_dien(c):
    x = COT_X
    k(c, hcn(x - 20, 0, 40, VIA_HE + 40), 0xFFB8B2A6, LN_NHO)
    for yy in (220, 300):
        k(c, hcn(x - 70, yy, 140, 12), 0xFF8A8478, LN_NHO)
    k(c, hcn(x - 40, 560, 80, 50, 4), 0xFF5E6E6A, LN_NHO)                                       # hộp công tơ
    for i, yy in enumerate((40, 70, 100, 130)):                                               # dây chằng chịt về phía tiệm
        q = skia.Path(); q.moveTo(-20, yy + 40); q.quadTo(1000, yy + 160 + i * 14, x, 230 + i * 12)
        c.drawPath(q, net(2.5, 0xFF2E2E34))
    for i in range(3):
        q = skia.Path(); q.moveTo(x, 240 + i * 14); q.quadTo(x + 90, 330 + i * 20, W + 20, 260 + i * 30)
        c.drawPath(q, net(2.5, 0xFF2E2E34))
    q = skia.Path(); q.moveTo(x - 10, 300); q.cubicTo(x - 80, 420, x + 40, 450, x - 30, 560)   # cuộn dây thõng
    c.drawPath(q, net(2.5, 0xFF2E2E34))


def moc_keo(c):
    x, y = MOC_KEO
    k(c, hcn(x - 50, y - 70, 100, 150, 4), 0xFFD8CCB4, LN_NHO)                                  # tấm gỗ treo đồ lặt vặt
    c.drawCircle(x, y - 40, 7, to(0xFF6E767A)); c.drawCircle(x, y - 40, 7, net(LN_NHO, VN))
    c.drawLine(x, y - 40, x, y - 22, net(4, 0xFF6E767A))


def ve():
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFFFFFFF)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), to(0xFFBFD9E6))
    nha_ba(c)
    nha_hang_xom(c)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 955, H))
    TT.tang_tren(c)
    c.restore()
    k(c, hcn(-10, CUA_TOP - 160, 975, THEM - CUA_TOP + 160), 0xFFEFE2C6, LN_NHO)           # trụ tường mặt tiền
    TT.trong_tiem(c)
    moc_keo(c)
    TT.bang_hieu(c); TT.mai_bat(c)
    nen_dat(c)
    for j in range(3):                                                                          # két nước ngọt trước cửa
        k(c, hcn(70, THEM - 70 - j * 70, 130, 70, 4), 0xFFC8352B, LN_NHO)
        for i in range(4):
            k(c, oval(90 + i * 30, THEM - 70 - j * 70 + 4, 10, 8), 0xFF2A2A2E, 1.2)
    du_bat(c)
    cot_dien(c)
    return s


def main():
    out = os.path.join(DIR, 'truoc-tiem-rong.png')
    ve().makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
