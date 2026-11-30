"""Phim trường TRƯỚC TIỆM (ngoài trời) – mặt tiền tiệm tạp hoá nhà Má nhìn từ lề đường, 1 góc máy 9:16 (1080×1920).
Vẽ theo ảnh mẫu docs/mau-tap02/mau-mat_tien.jpg: cửa sắt kéo xếp gom 2 bên, bảng hiệu xanh, mái bạt sọc xanh trắng,
kệ hàng + tủ mát bên trong, két nước bày trước cửa, bậc thềm, vỉa hè gạch, đường nhựa, cột điện.
Ngoài trời: người lớn ≈ 20% khung (SCALE_NGOAI). Chân nhân vật trên vỉa hè y = G_DUNG.
Hướng: TRÁI khung = đường đi về phía trường (Thanh đi học đi sang trái); xe bánh mì đi từ PHẢI sang TRÁI.

    python truoc_tiem.py → truoc-tiem.png (+ truoc-tiem-chieu.png)
"""
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, poly, oval, toi  # noqa: E402
from thuoc import VN, LN, LN_NHO, k, hcn, sang, bong, HN, SCALE_TRONG, SCALE_NGOAI, chu  # noqa: E402

W, H = 1080, 1920
U = HN * SCALE_NGOAI / SCALE_TRONG          # chiều cao người lớn ngoài trời ≈ 392 px
THEM = 1180                                  # chân mặt tiền (mặt bậc thềm)
VIA_HE = 1240                                # mép bậc thềm → vỉa hè
LE_DUONG = 1520                              # mép vỉa hè → mặt đường (dưới vùng nút YouTube)
CUA_TOP = THEM - int(1.65 * U)               # đỉnh ô cửa tiệm
CUA_L, CUA_R = 60, 880                       # ô cửa tiệm (gian dưới nhà ống)


def tang_tren(c):
    """lầu 1: tường kem, ban công lan can sắt, cửa sổ, chậu kiểng; hai bên là mép nhà hàng xóm."""
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, CUA_TOP - 150), to(0xFFBFD9E6))                    # trời
    k(c, hcn(-10, -10, 40, CUA_TOP), 0xFFE6C9A8)                                                # mép nhà trái
    k(c, hcn(950, -10, 140, CUA_TOP + 10), 0xFFC9D6C2)                                          # nhà phải (xanh nhạt)
    k(c, hcn(30, 40, 920, CUA_TOP - 40), 0xFFEFE2C6)                                            # mặt tiền lầu 1
    k(c, hcn(260, 90, 400, 210, 6), 0xFF8EB4C4)                                                 # cửa sổ kính
    for xx in (393, 526):
        c.drawLine(xx, 90, xx, 300, net(6, 0xFFEFE2C6)); c.drawLine(xx, 90, xx, 300, net(LN_NHO, VN))
    k(c, hcn(30, 300, 920, 18), 0xFFD9C8A8)                                                      # sàn ban công
    for i in range(24):                                                                         # lan can sắt
        xx = 50 + i * 38
        c.drawLine(xx, 318 - 110, xx, 300, net(4, 0xFF2F5A4A))
    c.drawLine(40, 205, 940, 205, net(8 + 2 * LN_NHO, VN)); c.drawLine(40, 205, 940, 205, net(8, 0xFF2F5A4A))
    for xx, col in ((120, 0xFFE0567A), (820, 0xFFF2C14E)):                                     # chậu kiểng
        k(c, poly([(xx - 30, 300), (xx + 30, 300), (xx + 22, 250), (xx - 22, 250)]), 0xFFB0644A)
        for dx in (-22, 0, 22):
            k(c, oval(xx + dx, 236, 20, 16), 0xFF5E9A3E, LN_NHO)
        k(c, oval(xx, 222, 10, 9), col, LN_NHO)


def bang_hieu(c, ten='TẠP HOÁ CHỊ TƯ'):
    y0, y1 = CUA_TOP - 150, CUA_TOP - 40
    k(c, hcn(40, y0, 900, y1 - y0, 6), 0xFF2E8A5A)
    c.drawRect(skia.Rect.MakeLTRB(52, y0 + 10, 928, y0 + 18), to(0xFFF2C14E))
    chu(c, ten, 490, y0 + 80, 62, 0xFFFDF8EC)
    chu(c, 'Bia – Nước ngọt – Gạo – Đồ khô', 490, y1 - 4, 22, 0xFFF2C14E, dam=False)


def mai_bat(c):
    """mái bạt sọc xanh trắng chìa ra lề, mép dưới có diềm."""
    y0, y1 = CUA_TOP - 40, CUA_TOP + 40
    p = poly([(30, y0), (950, y0), (990, y1), (-10, y1)])
    c.drawPath(p, to(0xFFF4F4EE))
    c.save(); c.clipPath(p, doAntiAlias=True)
    for i in range(0, 20, 2):
        c.drawPath(poly([(30 + i * 46, y0), (30 + (i + 1) * 46, y0), (-10 + (i + 1) * 50, y1), (-10 + i * 50, y1)]), to(0xFF3E7CC4))
    c.restore(); c.drawPath(p, net(LN, VN))
    for i in range(20):
        k(c, oval(15 + i * 50, y1 + 4, 25, 12), 0xFF3E7CC4 if i % 2 == 0 else 0xFFF4F4EE, LN_NHO)


def trong_tiem(c):
    """lòng tiệm: tường trong, kệ hàng 4 tầng, quầy kính, tủ mát nước ngọt; cửa sắt kéo xếp gom 2 bên."""
    c.drawRect(skia.Rect.MakeLTRB(CUA_L, CUA_TOP, CUA_R, THEM), to(0xFFE4D6B8))
    bong(c, hcn(CUA_L, CUA_TOP, CUA_R - CUA_L, 60), 0x30)                                       # bóng mái đổ vào trong
    # kệ hàng sát tường trong (xếp theo loại – luật kệ tạp hoá)
    kx0, kx1, ky0 = 120, 560, CUA_TOP + 70
    k(c, hcn(kx0, ky0, kx1 - kx0, THEM - ky0 - 40), 0xFFD8CCB4)
    tang = [(0xFFF2C14E, 0xFFE8963A), (0xFFFDFDF8, 0xFFD8352B), (0xFFC8352B, 0xFF3E6FB0), (0xFF5E9A3E, 0xFFF2C14E)]
    hh = (THEM - ky0 - 60) / 4
    for j, (a, b) in enumerate(tang):
        yy = ky0 + (j + 1) * hh
        c.drawLine(kx0, yy, kx1, yy, net(6, 0xFF9AA0A6))
        for i in range(10):                                                                     # nhóm 2–3 món giống nhau
            col = a if (i // 3) % 2 == 0 else b
            k(c, hcn(kx0 + 10 + i * 43, yy - hh * 0.62, 34, hh * 0.58, 4), col, 1.4)
    # tủ mát nước ngọt (phải)
    tx = 640
    k(c, hcn(tx, CUA_TOP + 60, 200, THEM - CUA_TOP - 60, 8), 0xFFD8352B)
    k(c, hcn(tx + 16, CUA_TOP + 120, 168, THEM - CUA_TOP - 200, 4), 0xFFDCEEF2, LN_NHO)
    for j in range(4):
        yy = CUA_TOP + 120 + (j + 1) * (THEM - CUA_TOP - 200) / 4
        c.drawLine(tx + 16, yy, tx + 184, yy, net(3, 0xFF9AA0A6))
        for i in range(5):
            col = (0xFFC8352B, 0xFF2F5A9A, 0xFF5E9A3E, 0xFFF2C14E)[j]
            k(c, hcn(tx + 26 + i * 31, yy - 56, 22, 52, 6), col, 1.2)
    chu(c, 'MÁT LẠNH', tx + 100, CUA_TOP + 104, 28, 0xFFFDF8EC)
    # quầy kính thấp phía trước kệ
    k(c, hcn(150, THEM - 190, 380, 150, 4), 0xFFDCEEF2)
    for i in range(6):
        k(c, hcn(170 + i * 58, THEM - 120, 44, 70, 4), (0xFFF2C14E, 0xFFE0567A, 0xFF3E7CC4)[i % 3], 1.2)
    c.drawRect(skia.Rect.MakeLTRB(150, THEM - 40, 530, THEM), to(0xFF8A5A3A)); c.drawRect(skia.Rect.MakeLTRB(150, THEM - 40, 530, THEM), net(LN_NHO, VN))
    # cửa sắt kéo xếp (lưới thoi) gom 2 bên
    for x0, x1 in ((CUA_L - 30, CUA_L + 40), (CUA_R - 40, CUA_R + 30)):
        k(c, hcn(x0, CUA_TOP, x1 - x0, THEM - CUA_TOP), 0xFF5E6E6A)
        for i in range(0, int(THEM - CUA_TOP), 34):
            c.drawLine(x0 + 4, CUA_TOP + i, x1 - 4, CUA_TOP + i + 17, net(3, 0xFF8A9A96))
            c.drawLine(x1 - 4, CUA_TOP + i, x0 + 4, CUA_TOP + i + 17, net(3, 0xFF8A9A96))
    k(c, hcn(CUA_L - 40, CUA_TOP - 12, CUA_R - CUA_L + 80, 16), 0xFF4A5654, LN_NHO)              # ray cửa sắt


def truoc_cua(c):
    """bậc thềm, két nước ngọt + thùng mì bày trước cửa, móc snack; vỉa hè gạch; đường nhựa; cột điện."""
    k(c, hcn(0, THEM, W, VIA_HE - THEM), 0xFFC9BBA0)                                             # bậc thềm
    c.drawRect(skia.Rect.MakeLTRB(0, VIA_HE, W, LE_DUONG), to(0xFFD9C9A8))                       # vỉa hè gạch con sâu
    for j, yy in enumerate(range(VIA_HE, LE_DUONG, 46)):
        c.drawLine(0, yy, W, yy, net(LN_NHO, 0xFFC2AF8C))
        for xx in range(-60 + (j % 2) * 45, W, 90):
            c.drawLine(xx, yy, xx, yy + 46, net(LN_NHO, 0xFFC2AF8C))
    k(c, hcn(-10, LE_DUONG, W + 20, 26), 0xFFB8B2A6)                                             # bó vỉa
    c.drawRect(skia.Rect.MakeLTRB(0, LE_DUONG + 26, W, H), to(0xFF77777A))                       # đường nhựa
    for xx in range(-40, W, 260):
        c.drawRect(skia.Rect.MakeLTRB(xx, 1760, xx + 140, 1778), to(0xFFE9E6DC))
    # két nước ngọt chồng + thùng mì bày bên trái cửa
    for j in range(3):
        k(c, hcn(70, THEM - 70 - j * 70, 130, 70, 4), 0xFFC8352B)
        for i in range(4):
            k(c, oval(90 + i * 30, THEM - 70 - j * 70 + 4, 10, 8), 0xFF2A2A2E, 1.2)
    # cột điện bên phải + dây điện
    k(c, hcn(990, 0, 40, VIA_HE + 40), 0xFFB8B2A6)
    for yy in (220, 300):
        k(c, hcn(960, yy, 100, 12), 0xFF8A8478, LN_NHO)
    for i, yy in enumerate((40, 70, 100)):
        q = skia.Path(); q.moveTo(-20, yy + 30); q.quadTo(500, yy + 90, 1010, 230 + i * 10)
        c.drawPath(q, net(2.5, 0xFF2E2E34))


def ve(gio='trua'):
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFFFFFFF)
    tang_tren(c); trong_tiem(c); bang_hieu(c); mai_bat(c); truoc_cua(c)
    m = dict(trua=None, chieu=0x22FF8C2A, sang=0x10A0C8FF).get(gio)
    if m:
        c.drawRect(skia.Rect.MakeWH(W, H), to(m))
    return s


def main():
    for gio, ten in (('trua', 'truoc-tiem.png'), ('chieu', 'truoc-tiem-chieu.png')):
        ve(gio).makeImageSnapshot().save(os.path.join(DIR, ten), skia.kPNG)
    print(os.path.join(DIR, 'truoc-tiem.png'))


if __name__ == '__main__':
    main()
