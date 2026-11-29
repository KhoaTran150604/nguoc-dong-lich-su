"""Nền PHÒNG NGỦ CHÚ SÁU (miền Tây) – 3240×1920, phẳng + viền nâu, dùng lại được.
    ve_phong_ngu(c)   – giường gỗ trải chiếu bông + mùng vén, tủ áo, quạt đứng, cửa sổ song sắt,
                        móc treo đồ, lịch, kệ có tivi nhỏ, cúp đá banh.
    python phong_ngu.py → phong-ngu.png
"""
import math
import os
import skia
from dam_gio import k, hcn, chu, W, H, VN, LN, DIR
from nhan_vat import to, net, poly, oval, toi

FLOOR = 1240
GIUONG_Y = 1330          # mặt nệm (nhân vật đứng/ngồi trước giường: G ~ 1700–1800)


def ve_thanh_giuong(c):
    """thành giường phía trước – gọi lại sau khi vẽ nhân vật đứng trên giường để che chân."""
    GX0, GX1 = 900, 2420
    k(c, hcn(GX0 - 30, GIUONG_Y, GX1 - GX0 + 60, 120, 10), 0xFF8E5A3A)
    for x in (GX0 + 10, GX1 - 70):
        k(c, hcn(x, GIUONG_Y + 110, 60, 110, 6), 0xFF7A4A2E)


def ve_phong_ngu(c):
    # tường vàng chanh nhạt + chân tường
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, FLOOR), to(0xFFF1DFA6))
    c.drawRect(skia.Rect.MakeLTRB(0, FLOOR - 70, W, FLOOR), to(0xFFDCC388))
    c.drawLine(0, FLOOR - 70, W, FLOOR - 70, net(LN, VN))
    # sàn gạch men trắng ngà
    c.drawRect(skia.Rect.MakeLTRB(0, FLOOR, W, H), to(0xFFE8DCC6))
    for i in range(-6, 24):
        c.drawLine(W / 2 + (i - 9) * 160, FLOOR, W / 2 + (i - 9) * 330, H, net(2.5, 0xFFCDBEA2))
    for j, y in enumerate([FLOOR + 90, FLOOR + 230, FLOOR + 420, FLOOR + 680]):
        c.drawLine(0, y, W, y, net(2.5, 0xFFCDBEA2))
    c.drawLine(0, FLOOR, W, FLOOR, net(LN, VN))

    # cửa sổ song sắt + rèm hoa (trái)
    k(c, hcn(200, 300, 620, 560, 6), 0xFF9FD4E6)
    for i in range(1, 7):
        c.drawLine(200 + i * 88, 300, 200 + i * 88, 860, net(8, 0xFF5E6E78))
    for j in (450, 640):
        c.drawLine(200, j, 820, j, net(6, 0xFF5E6E78))
    k(c, hcn(200, 300, 620, 560, 6), 0x00000000)
    c.drawPath(hcn(200, 300, 620, 560, 6), net(14, 0xFF8E6A4A))
    for s, x in ((1, 150), (-1, 870)):           # rèm vén hai bên
        r = skia.Path(); r.moveTo(x - 60 * s * -1 if s < 0 else x - 60, 260)
        r = poly([(x - 70, 250), (x + 70, 250), (x + 40 * s, 700), (x + 70, 940), (x - 70, 940), (x - 40 * -s, 700)])
        k(c, r, 0xFFE58C7A, corner=30)
        for t in range(5):
            c.drawCircle(x - 30 + (t % 2) * 50, 330 + t * 120, 12, to(0xFFF6E7C8))
    c.drawLine(80, 250, 940, 250, net(10, 0xFF8E6A4A))

    # giường gỗ + chiếu bông + gối + mùng vén
    GX0, GX1 = 900, 2420
    # ảnh cưới chú Sáu – thím Sáu + poster đá banh trên tường (dấu hiệu phòng ngủ)
    k(c, hcn(1300, 330, 340, 420, 8), 0xFFD9A441, w=5)
    k(c, hcn(1322, 352, 296, 376, 4), 0xFFF3E9D4)
    for dx, toc, ao in ((-55, 0xFF2A1F1C, 0xFF3B3F46), (55, 0xFF2A1F1C, 0xFFF2F0EA)):
        cx = 1470 + dx
        c.drawPath(oval(cx, 690, 70, 60), to(ao)); c.drawPath(oval(cx, 690, 70, 60), net(3, VN))
        c.drawPath(oval(cx, 560, 52, 60), to(0xFFE9B994)); c.drawPath(oval(cx, 560, 52, 60), net(3, VN))
        c.drawPath(oval(cx, 515, 54, 28), to(toc))
        c.drawCircle(cx - 16, 565, 5, to(VN)); c.drawCircle(cx + 16, 565, 5, to(VN))
    c.drawPath(oval(1525, 470, 60, 16), to(0xFFF8F4F0))
    # poster cổ động MU (đỏ): huy hiệu khiên vàng + quỷ đỏ cầm chĩa, chữ MU VÔ ĐỊCH
    k(c, hcn(1780, 380, 300, 400, 6), 0xFFC8102E)
    cx, cy = 1930, 545
    k(c, oval(cx, cy, 108, 108), 0xFFF2C14E, w=4)                                  # vòng vàng ngoài
    k(c, oval(cx, cy, 86, 86), 0xFFC8102E, w=3)
    for sx in (-1, 1):                                                              # 2 quả bóng hai bên
        k(c, oval(cx + sx * 97, cy + 4, 14, 14), 0xFFF2C14E, w=2.5)
    khien = skia.Path(); khien.moveTo(cx - 52, cy - 58); khien.lineTo(cx + 52, cy - 58)
    khien.lineTo(cx + 52, cy + 10); khien.quadTo(cx + 48, cy + 58, cx, cy + 78)
    khien.quadTo(cx - 48, cy + 58, cx - 52, cy + 10); khien.close()
    k(c, khien, 0xFFF2C14E, w=3)
    k(c, hcn(cx - 52, cy - 58, 104, 26), 0xFFC8102E, w=3)                         # dải con tàu (đỏ)
    c.drawPath(poly([(cx - 30, cy - 40), (cx + 30, cy - 40), (cx + 22, cy - 34), (cx - 22, cy - 34)]), to(0xFFF2C14E))
    c.drawLine(cx, cy - 52, cx, cy - 40, net(3, 0xFFF2C14E))
    qu = poly([(cx - 8, cy - 18), (cx + 8, cy - 18), (cx + 14, cy + 10), (cx + 22, cy + 46), (cx + 8, cy + 46),
               (cx, cy + 22), (cx - 8, cy + 46), (cx - 22, cy + 46), (cx - 14, cy + 10)])
    c.drawPath(qu, to(0xFFC8102E))                                                  # thân quỷ đỏ
    c.drawCircle(cx, cy - 26, 11, to(0xFFC8102E))
    for sx in (-1, 1):
        c.drawPath(poly([(cx + sx * 5, cy - 34), (cx + sx * 13, cy - 44), (cx + sx * 9, cy - 30)]), to(0xFFC8102E))
    c.drawLine(cx + 26, cy - 30, cx + 26, cy + 48, net(5, 0xFFC8102E))             # cây chĩa
    for dx in (-8, 0, 8):
        c.drawLine(cx + 26 + dx, cy - 30, cx + 26 + dx, cy - 44, net(4, 0xFFC8102E))
    c.drawLine(cx + 18, cy - 30, cx + 34, cy - 30, net(4, 0xFFC8102E))
    c.drawLine(cx + 12, cy - 6, cx + 26, cy - 14, net(6, 0xFFC8102E))              # tay cầm chĩa
    logo = os.path.join(DIR, '..', 'ui', 'anh', 'mu-logo.png')       # có logo thật người dùng đưa thì dán đè lên
    if os.path.exists(logo):
        k(c, hcn(1790, 395, 280, 290, 8), 0xFFFFFFFF, w=3)
        img = skia.Image.open(logo)
        sc = min(260 / img.width(), 270 / img.height())
        dw, dh = img.width() * sc, img.height() * sc
        c.drawImageRect(img, skia.Rect.MakeXYWH(1930 - dw / 2, 540 - dh / 2, dw, dh), skia.SamplingOptions(skia.FilterMode.kLinear))
    else:
        chu(c, 'MU', 1930, 420, 38, 0xFFF2C14E)
    chu(c, 'VÔ ĐỊCH!', 1930, 735, 50, 0xFFF2C14E)
    # đầu giường gỗ thấp, vòm trên
    dg = skia.Path(); dg.moveTo(GX0, 1200); dg.lineTo(GX0, 960)
    dg.quadTo((GX0 + GX1) / 2, 820, GX1, 960); dg.lineTo(GX1, 1200); dg.close()
    k(c, dg, 0xFF9E6644)
    for i in range(4):
        k(c, hcn(GX0 + 120 + i * 340, 990, 260, 150, 10), 0xFFAE7450, w=3)
    for x in (GX0 - 40, GX1 - 50):
        k(c, hcn(x, 300, 90, 1100, 10), 0xFF8E5A3A)
    c.drawLine(GX0, 310, GX1, 310, net(12 + 2 * LN, VN)); c.drawLine(GX0, 310, GX1, 310, net(12, 0xFF8E5A3A))
    # mùng cuốn gọn buộc ở 2 góc + mép mùng thả dọc thanh trên
    for x in (GX0 + 60, GX1 - 110):
        k(c, poly([(x - 10, 320), (x + 60, 320), (x + 50, 900), (x, 900)]), 0xFFF4F7F8, corner=20)
        for y in (520, 760):
            c.drawLine(x - 10, y, x + 58, y, net(8, 0xFFE58C7A))
    m = skia.Path(); m.moveTo(GX0 + 80, 318)
    st = (GX1 - GX0 - 160) / 12
    for i in range(12):
        x0 = GX0 + 80 + i * st
        m.quadTo(x0 + st / 2, 380, x0 + st, 318)
    m.close(); c.drawPath(m, to(0xFFF4F7F8)); c.drawPath(m, net(3, 0xFFB9C0C4))
    # nệm + chiếu
    nem = hcn(GX0 - 20, GIUONG_Y - 150, GX1 - GX0 + 40, 150, 18)
    k(c, nem, 0xFFF2E2C0)
    c.save(); c.clipPath(nem, doAntiAlias=True)
    for i in range(0, 60):
        x = GX0 - 20 + i * 30
        c.drawLine(x, GIUONG_Y - 150, x, GIUONG_Y, net(10, 0xFFE3CC98 if i % 2 else 0xFFEBD8AE))
    for i in range(6):
        cx = GX0 + 130 + i * 250
        c.drawPath(poly([(cx, GIUONG_Y - 120), (cx + 60, GIUONG_Y - 75), (cx, GIUONG_Y - 30), (cx - 60, GIUONG_Y - 75)]), to(0xFFD2443A if i % 2 else 0xFF3E8F7A))
    c.restore(); c.drawPath(nem, net(LN, VN))
    ve_thanh_giuong(c)
    for x, col in ((GX0 + 260, 0xFFF6F1E7), (GX0 + 620, 0xFFF2C9D2)):       # gối
        k(c, hcn(x, GIUONG_Y - 230, 300, 110, 50), col)
    k(c, hcn(GX1 - 560, GIUONG_Y - 210, 380, 80, 30), 0xFF7FB2D6)           # mền xếp
    c.drawLine(GX1 - 540, GIUONG_Y - 170, GX1 - 200, GIUONG_Y - 170, net(3, toi(0xFF7FB2D6, 0.75)))

    # tủ áo gỗ (phải) + cúp + tivi nhỏ trên kệ
    TX = 2560
    k(c, hcn(TX, 300, 560, 940, 10), 0xFF8E5A3A)
    for s in (0, 1):
        k(c, hcn(TX + 30 + s * 255, 340, 245, 640, 8), 0xFFA46C48)
        k(c, hcn(TX + 70 + s * 255, 420, 165, 400, 6), 0xFFE7EEF1)            # gương cửa tủ
        c.drawLine(TX + 110 + s * 255, 460, TX + 150 + s * 255, 420, net(5, 0xFFFFFFFF))
        k(c, oval(TX + 255 + (s * 2 - 1) * 24, 660, 10, 22), 0xFFD9A441, w=3)
    k(c, hcn(TX + 30, 1000, 500, 200, 8), 0xFFA46C48)
    k(c, oval(TX + 280, 1100, 16, 16), 0xFFD9A441, w=3)
    # cúp đá banh + hộp trên nóc tủ
    k(c, poly([(TX + 120, 300), (TX + 180, 300), (TX + 170, 260), (TX + 130, 260)]), 0xFF6B4A3A, w=3)
    k(c, oval(TX + 150, 210, 50, 55), 0xFFE8B83A)
    k(c, hcn(TX + 300, 210, 200, 90, 6), 0xFFC9A877)

    # quạt đứng (giữa giường và tủ)
    QX = 2470
    c.drawLine(QX, H - 300, QX, 880, net(12 + 2 * LN, VN)); c.drawLine(QX, H - 300, QX, 880, net(12, 0xFFB9C0C4))
    k(c, oval(QX, H - 290, 100, 26), 0xFF7FB2D6)
    k(c, oval(QX, 800, 120, 120), 0xFFDDE5E8)
    for a in range(3):
        an = math.radians(a * 120 + 40)
        k(c, oval(QX + math.cos(an) * 56, 800 + math.sin(an) * 56, 46, 28), 0xFF7FB2D6, w=3)
    c.drawCircle(QX, 800, 20, to(0xFF2E2B2A))
    for g in range(-5, 6):
        c.drawLine(QX + g * 22, 690, QX + g * 22, 910, net(1.5, 0xFF9AA4A8))

    # móc treo đồ (trái dưới) + nón kết + áo
    c.drawLine(120, 1000, 520, 1000, net(10, 0xFF8E6A4A))
    k(c, poly([(160, 1010), (300, 1010), (320, 1120), (290, 1300), (170, 1300), (140, 1120)]), 0xFF5E9A6E, corner=18)
    k(c, oval(420, 1050, 70, 40), 0xFFC0392B)
    k(c, oval(470, 1068, 50, 14), 0xFFC0392B)
    # thảm chùi chân + dép trước giường
    k(c, oval(1660, 1710, 380, 70), 0xFF7FB05A)
    for i, (x, col) in enumerate([(1450, 0xFF3E7CC4), (1540, 0xFF3E7CC4), (1820, 0xFFEF6F9A), (1900, 0xFFEF6F9A)]):
        k(c, oval(x, 1700 + (i % 2) * 10, 40, 16), col, w=3)


CUA_X0, CUA_X1, CUA_TOP = 1270, 1970, 380     # ô cửa phòng (nhìn từ trong phòng ra hành lang)


def ve_cua_phong(c):
    """Bức tường có cửa phòng ngủ chú Sáu, cửa vừa bị xô bật vào trong; thấy hành lang xanh ngọc phía ngoài."""
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, FLOOR), to(0xFFF1DFA6))
    c.drawRect(skia.Rect.MakeLTRB(0, FLOOR - 70, W, FLOOR), to(0xFFDCC388))
    c.drawLine(0, FLOOR - 70, W, FLOOR - 70, net(LN, VN))
    c.drawRect(skia.Rect.MakeLTRB(0, FLOOR, W, H), to(0xFFE8DCC6))
    for i in range(-6, 24):
        c.drawLine(W / 2 + (i - 9) * 160, FLOOR, W / 2 + (i - 9) * 330, H, net(2.5, 0xFFCDBEA2))
    for y in (FLOOR + 90, FLOOR + 230, FLOOR + 420, FLOOR + 680):
        c.drawLine(0, y, W, y, net(2.5, 0xFFCDBEA2))
    c.drawLine(0, FLOOR, W, FLOOR, net(LN, VN))
    # hành lang phía ngoài cửa (tường xanh ngọc + gạch bông như gian nhà trước)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(CUA_X0, CUA_TOP, CUA_X1, FLOOR))
    c.drawRect(skia.Rect.MakeLTRB(CUA_X0, CUA_TOP, CUA_X1, FLOOR - 120), to(0xFFA9D3C4))
    c.drawRect(skia.Rect.MakeLTRB(CUA_X0, FLOOR - 120, CUA_X1, FLOOR), to(0xFFE6D3B3))
    for i in range(10):
        x = CUA_X0 + i * 80
        c.drawPath(poly([(x + 40, FLOOR - 110), (x + 70, FLOOR - 80), (x + 40, FLOOR - 50), (x + 10, FLOOR - 80)]),
                   to(0xFFC26B4F if i % 2 else 0xFF4E8C86))
    k(c, hcn(CUA_X0 + 380, CUA_TOP + 120, 200, 140, 6), 0xFFFDFBF4)        # lịch treo ngoài hành lang
    k(c, hcn(CUA_X0 + 380, CUA_TOP + 120, 200, 40, 6), 0xFFC0392B)
    c.restore()
    # khung cửa gỗ
    for r in ((CUA_X0 - 50, CUA_TOP - 50, 50, FLOOR - CUA_TOP + 50), (CUA_X1, CUA_TOP - 50, 50, FLOOR - CUA_TOP + 50),
              (CUA_X0 - 50, CUA_TOP - 50, CUA_X1 - CUA_X0 + 100, 50)):
        k(c, hcn(*r), 0xFF8E5A3A)
    # cánh cửa bật vào trong (hình thang, phối cảnh) + tay nắm
    canh = poly([(CUA_X0, CUA_TOP), (CUA_X0 - 330, CUA_TOP - 110), (CUA_X0 - 330, FLOOR + 170), (CUA_X0, FLOOR)])
    k(c, canh, 0xFFA46C48)
    for t0, t1 in ((0.10, 0.45), (0.55, 0.90)):
        pa = poly([(CUA_X0 - 40, CUA_TOP + (FLOOR - CUA_TOP) * t0 - 5), (CUA_X0 - 290, CUA_TOP - 110 + (FLOOR - CUA_TOP + 280) * t0),
                   (CUA_X0 - 290, CUA_TOP - 110 + (FLOOR - CUA_TOP + 280) * t1), (CUA_X0 - 40, CUA_TOP + (FLOOR - CUA_TOP) * t1)])
        k(c, pa, 0xFFAE7450, w=3)
    k(c, oval(CUA_X0 - 270, (CUA_TOP + FLOOR) / 2 + 40, 16, 26), 0xFFD9A441, w=3)
    # móc treo khăn + công tắc đèn trên tường trong phòng
    k(c, hcn(2150, 760, 70, 110, 8), 0xFFFDFBF4)
    c.drawCircle(2185, 800, 10, to(0xFF8C93A0))
    c.drawLine(2350, 640, 2650, 640, net(10, 0xFF8E6A4A))
    k(c, poly([(2380, 650), (2480, 650), (2470, 980), (2390, 980)]), 0xFFE58C7A, corner=12)
    k(c, poly([(2520, 650), (2620, 650), (2610, 900), (2530, 900)]), 0xFF7FB2D6, corner=12)


def main():
    s = skia.Surface(W, H); c = s.getCanvas()
    ve_phong_ngu(c)
    s.makeImageSnapshot().save(os.path.join(DIR, 'phong-ngu.png'), skia.kPNG)
    c.clear(0xFFFFFFFF); ve_cua_phong(c)
    s.makeImageSnapshot().save(os.path.join(DIR, 'cua-phong.png'), skia.kPNG)
    print('phong-ngu')


if __name__ == '__main__':
    main()
