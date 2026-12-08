"""PHIM TRƯỜNG – PHÒNG THANH TRÊN LẦU (tập 03 "Má mà kiếm ra"). Vẽ lại bằng code theo ref Gemini
docs/mau-tap03/ref-phong-thanh.png (KHÔNG dán ảnh). Cùng nét/màu phòng khách, thước thuoc.py, sàn men trắng.

    GÓC 1 (x 0–1080)     bàn học gỗ + sách, đèn bàn, ống bút, tập mở · poster đá banh · đồng hồ tròn · ghế nhựa xanh
                         (cặp KHÔNG vẽ ở nền – lớp riêng: ui/tap03_kiem.cap_sach tại CAP_XY)
    GÓC 2 (x 1080–2160)  tủ áo 2 cánh (mở / đóng) + giường gỗ đơn nệm hoa, gối, mền gấp, mùng vén cột gọn
    GÓC 3 (x 2160–3240)  cửa sổ song sắt nhìn ra cây · cửa phòng mở ra đầu cầu thang (lan can xanh, đi xuống bên PHẢI)

    ve_phong_thanh(c, gio='sang_som', tu_mo=True, dong_ho=(6, 45))
    python phong_thanh.py → phong-thanh-ngang-bo.png (BẢN NGANG ĐÃ BỎ 01/12 – phòng quá rộng; bản dùng: phong_thanh.py dọc) (3 góc có người + vạch chuẩn)
"""
import math
import os
import skia
from thuoc import (W, H, TUONG_SAN, G_DUNG, HN, SCALE_TRONG, L_NV, VN, LN, LN_NHO, DIR,
                   k, hcn, sang, bong, bong_chan, phu_gio, tuong_hai_mau, den_tuyp, xuat_thu, px)
from nhan_vat import to, net, poly, oval, toi, ve_nv
from gach import san_gach

GO = 0xFFB9774A          # gỗ dầu sáng (tủ, bàn, giường) – theo ref
GO_TOI = 0xFF8E5634
XANH_GHE = 0xFF4A74C8
LAN_CAN = 0xFF2F5A4A

# ---- mốc cho dựng phim
BAN_X0, BAN_X1, BAN_DAY = 130, 700, 1062
GHE_X, GHE_DAY = 400, 1150
CAP_XY = (400, 790)               # đỉnh quai cặp treo lưng ghế (cap_sach s=0.8)
TU_X0, TU_X1, TU_DAY = 780, 1330, 1062
GIUONG_X0, GIUONG_X1, GIUONG_DAY = 1400, 2120, 1130
GOI_XY = (1580, 760)
DH_XY, DH_R = (420, 330), 62
CUA_X0, CUA_X1, CUA_TOP = 2700, 3130, 160      # ô cửa phòng (Má đứng ở đây)


# =================================================================== góc 1
def dong_ho(c, gio=6, phut=45, x=DH_XY[0], y=DH_XY[1], r=DH_R):
    bong(c, oval(x + 8, y + 10, r, r), 0x20)
    k(c, oval(x, y, r, r), 0xFF7A4A2E)
    k(c, oval(x, y, r * 0.84, r * 0.84), 0xFFFDFBF4, LN_NHO)
    for i in range(12):
        a = math.radians(i * 30); l = 0.66 if i % 3 == 0 else 0.72
        c.drawLine(x + math.cos(a) * r * l, y + math.sin(a) * r * l, x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78,
                   net(3 if i % 3 == 0 else 2, VN))
    ag = math.radians((gio % 12 + phut / 60) * 30 - 90); ap = math.radians(phut * 6 - 90)
    c.drawLine(x, y, x + math.cos(ag) * r * 0.40, y + math.sin(ag) * r * 0.40, net(6, VN))
    c.drawLine(x, y, x + math.cos(ap) * r * 0.62, y + math.sin(ap) * r * 0.62, net(4, VN))
    c.drawCircle(x, y, 5, to(0xFFC8352B))


def poster(c, x=250, y=440, w=310, h=190):
    k(c, hcn(x, y, w, h), 0xFFAED6EE)
    k(c, hcn(x, y + h * 0.62, w, h * 0.38), 0xFF7DBA5A, LN_NHO)
    k(c, oval(x + 70, y + 80, 36, 36), 0xFFFDFBF4)                                    # trái banh
    for dx, dy in ((0, 0), (-18, -16), (18, -16), (-20, 14), (20, 14)):
        c.drawPath(oval(x + 70 + dx, y + 80 + dy, 8, 8), to(0xFF2A2420))
    # cầu thủ bóng đen đang sút
    sx, sy = x + 220, y + 70
    c.drawCircle(sx, sy - 22, 14, to(0xFF2E3F4E))
    c.drawPath(poly([(sx - 16, sy - 8), (sx + 14, sy - 8), (sx + 10, sy + 40), (sx - 12, sy + 40)]), to(0xFF2E3F4E))
    for p0, p1 in (((sx - 6, sy + 38), (sx - 40, sy + 80)), ((sx + 6, sy + 38), (sx + 20, sy + 92)),
                   ((sx - 14, sy), (sx - 44, sy + 18)), ((sx + 12, sy), (sx + 40, sy - 20))):
        c.drawLine(*p0, *p1, net(11, 0xFF2E3F4E))
    c.drawCircle(sx - 60, sy + 92, 9, to(0xFF2A2420))
    for cx, cy in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):                   # băng keo góc
        c.save(); c.rotate(45, cx, cy); k(c, hcn(cx - 16, cy - 7, 32, 14), 0xEEF4EEDC, LN_NHO); c.restore()


def ban_hoc(c):
    x0, x1, yd = BAN_X0, BAN_X1, BAN_DAY
    mat = yd - 262
    bong(c, poly([(x0 + 10, yd), (x1 + 40, yd), (x1 + 80, yd + 30), (x0 + 40, yd + 30)]), 0x1C)
    for lx in (x0 + 16, x1 - 46):
        k(c, hcn(lx, mat + 26, 30, yd - mat - 26), GO_TOI)
    k(c, hcn(x0 + 16, yd - 70, x1 - x0 - 32, 16), GO_TOI, LN_NHO)                    # thanh giằng
    k(c, hcn(x0 + 250, mat + 26, x1 - x0 - 280, 74), GO)                                # hộc kéo
    k(c, hcn(x0 + 400, mat + 58, 70, 12, 6), 0xFF7A7570, LN_NHO)
    k(c, poly([(x0 - 6, mat), (x0 + 22, mat - 22), (x1 - 22, mat - 22), (x1 + 6, mat)]), sang(GO, 1.12))
    k(c, hcn(x0 - 6, mat, x1 - x0 + 12, 28), GO)
    # sách đứng
    bx = x0 + 30
    for w_, h_, col in ((26, 150, 0xFF3E7FA8), (30, 140, 0xFFC0463E), (22, 150, 0xFF4F8F5A), (28, 132, 0xFF3E7FA8),
                        (26, 145, 0xFF9AA2A8)):
        k(c, hcn(bx, mat - 10 - h_, w_, h_ - 10), col, LN_NHO); bx += w_
    c.save(); c.rotate(14, bx + 10, mat - 12); k(c, hcn(bx + 4, mat - 132, 34, 120), 0xFFE0B84A, LN_NHO); c.restore()
    # tập mở + cây viết
    k(c, poly([(x0 + 250, mat - 6), (x0 + 330, mat - 22), (x0 + 410, mat - 6), (x0 + 330, mat - 2)]), 0xFFFDFBF4, LN_NHO)
    c.drawLine(x0 + 330, mat - 22, x0 + 330, mat - 2, net(2, VN))
    c.drawLine(x0 + 430, mat - 8, x0 + 480, mat - 16, net(6, 0xFF3E7FA8))
    # ống bút
    k(c, hcn(x0 + 410, mat - 74, 44, 66, 6), 0xFF7A7570)
    for dx, col in ((8, 0xFFC0463E), (20, 0xFFE0B84A), (32, 0xFF3E7FA8)):
        c.drawLine(x0 + 410 + dx, mat - 70, x0 + 404 + dx * 1.2, mat - 112, net(6, col))
    # đèn bàn
    lx, ly = x1 - 90, mat - 4
    k(c, oval(lx, ly - 8, 46, 12), 0xFF6E767C)
    c.drawLine(lx, ly - 12, lx + 26, ly - 120, net(8 + 2 * LN_NHO, VN)); c.drawLine(lx, ly - 12, lx + 26, ly - 120, net(8, 0xFF8A9298))
    c.drawLine(lx + 26, ly - 120, lx - 26, ly - 168, net(8 + 2 * LN_NHO, VN)); c.drawLine(lx + 26, ly - 120, lx - 26, ly - 168, net(8, 0xFF8A9298))
    k(c, poly([(lx - 10, ly - 196), (lx - 46, ly - 150), (lx - 92, ly - 132), (lx - 30, ly - 196)]), 0xFF6E767C)
    c.drawPath(oval(lx - 64, ly - 140, 22, 8), to(0xFFFFF1B8))


def ghe_nhua(c, x=GHE_X, yd=GHE_DAY):
    """ghế nhựa xanh quay lưng ra máy (cặp treo lưng ghế = lớp riêng)."""
    mat = yd - int(HN * 0.30); tua = yd - int(HN * 0.62)
    bong(c, oval(x + 20, yd + 6, 150, 22), 0x22)
    for lx, ly in ((-120, 0), (100, 0), (-90, -40), (78, -40)):
        c.drawLine(x + lx * 0.8, mat + 10, x + lx, yd + ly, net(18 + 2 * LN, VN)); c.drawLine(x + lx * 0.8, mat + 10, x + lx, yd + ly, net(18, XANH_GHE))
    k(c, poly([(x - 112, mat), (x + 112, mat), (x + 100, mat + 30), (x - 100, mat + 30)]), sang(XANH_GHE, 1.1))
    lung = poly([(x - 98, tua + 10), (x - 82, tua - 6), (x + 82, tua - 6), (x + 98, tua + 10), (x + 92, mat), (x - 92, mat)])
    k(c, lung, XANH_GHE)
    for dx in (-44, 0, 44):
        c.drawPath(hcn(x + dx - 9, tua + 40, 18, mat - tua - 70, 8), to(toi(XANH_GHE, 0.78)))


# =================================================================== góc 2
def tu_ao(c, mo=True):
    x0, x1, yd = TU_X0, TU_X1, TU_DAY
    top = yd - int(px('cua_di') * 1.0)
    bong(c, poly([(x0 + 20, yd), (x1 + 30, yd), (x1 + 70, yd + 26), (x0 + 50, yd + 26)]), 0x1C)
    for lx in (x0 + 26, x1 - 56):
        k(c, poly([(lx, yd - 40), (lx + 30, yd - 40), (lx + 24, yd), (lx + 6, yd)]), GO_TOI)
    k(c, poly([(x0 - 10, top), (x0 + 14, top - 26), (x1 - 14, top - 26), (x1 + 10, top)]), sang(GO, 1.12))
    k(c, hcn(x0, top, x1 - x0, yd - 40 - top), GO)
    ng = yd - 40 - 150                                                                  # ngăn kéo dưới
    k(c, hcn(x0 + 16, ng, (x1 - x0) / 2 - 20, 136), GO, LN_NHO)
    k(c, hcn((x0 + x1) / 2 + 4, ng, (x1 - x0) / 2 - 20, 136), GO, LN_NHO)
    for cx in ((x0 * 3 + x1) / 4, (x0 + x1 * 3) / 4):
        k(c, hcn(cx - 35, ng + 60, 70, 12, 6), 0xFF7A7570, LN_NHO)
    ix0, ix1, it, ib = x0 + 22, x1 - 22, top + 22, ng - 14
    if not mo:
        for a, b in ((ix0, (ix0 + ix1) / 2 - 2), ((ix0 + ix1) / 2 + 2, ix1)):
            k(c, hcn(a, it, b - a, ib - it), sang(GO, 1.04), LN_NHO)
        for hx in ((ix0 + ix1) / 2 - 26, (ix0 + ix1) / 2 + 16):
            k(c, hcn(hx, (it + ib) / 2 - 40, 10, 80, 5), 0xFF7A7570, LN_NHO)
        return
    k(c, hcn(ix0, it, ix1 - ix0, ib - it), 0xFF6B4028)                                 # lòng tủ tối
    ke = it + 170
    k(c, hcn(ix0, ke, ix1 - ix0, 14), GO_TOI, LN_NHO)
    fx = ix0 + 130
    for col, n in ((0xFFE0B84A, 3), (0xFFC0463E, 2), (0xFF3E7FA8, 3)):                # đồ xếp ngăn trên
        for j in range(n):
            k(c, hcn(fx, ke - 22 - j * 22, 100, 22, 5), col if j % 2 == 0 else sang(col, 1.15), LN_NHO)
        fx += 92
    so = ke + 60
    c.drawLine(ix0 + 110, so, ix1 - 110, so, net(6, 0xFF9AA2A8))
    ax = ix0 + 150
    for col in (0xFF4F8F5A, 0xFFF2EEE4, 0xFFE07A5A, 0xFF3E7FA8, 0xFFF2EEE4):          # áo treo
        c.drawPath(poly([(ax, so), (ax - 10, so + 18)]), net(3, VN))
        k(c, poly([(ax - 34, so + 18), (ax + 34, so + 18), (ax + 40, so + 60), (ax + 30, so + 60), (ax + 28, so + 250),
                   (ax - 28, so + 250), (ax - 30, so + 60), (ax - 40, so + 60)]), col, LN_NHO)
        ax += 52
    k(c, hcn(ix1 - 200, ib - 80, 130, 80, 4), 0xFFD9B16A, LN_NHO)                      # hộp giấy đáy tủ
    # 2 cánh mở hé ra phía máy (hình bình hành)
    k(c, poly([(ix0, it), (ix0 + 130, it + 30), (ix0 + 130, ib + 20), (ix0, ib)]), sang(GO, 1.06))
    k(c, poly([(ix1, it), (ix1 - 130, it + 30), (ix1 - 130, ib + 20), (ix1, ib)]), sang(GO, 1.06))
    for hx in (ix0 + 104, ix1 - 114):
        k(c, hcn(hx, (it + ib) / 2 - 30, 10, 80, 5), 0xFF7A7570, LN_NHO)


def _hoa_nem(c, vung, buoc=88, r=9):
    b = vung.getBounds()
    c.save(); c.clipPath(vung, doAntiAlias=True)
    j = 0; y = b.top() + buoc * 0.35
    while y < b.bottom() + buoc:
        x = b.left() + (buoc / 2 if j % 2 else 0) + 20
        while x < b.right() + buoc:
            for a in range(5):
                t = math.radians(a * 72 + 15)
                c.drawCircle(x + math.cos(t) * r, y + math.sin(t) * r * 0.8, r * 0.85, to(0xFFE89A86))
            c.drawCircle(x, y, r * 0.5, to(0xFFF6E7B0))
            x += buoc
        y += buoc * 0.55; j += 1
    c.restore()


def giuong(c):
    """giường gỗ đơn nhìn hơi từ trên xuống (thấy mặt nệm), nệm DÀY, gối phồng, mền gấp dày – theo ref."""
    x0, x1, yd = GIUONG_X0, GIUONG_X1, GIUONG_DAY
    sau = 110                                    # chiều sâu mặt nệm thấy được
    nf = yd - 250                                # mép trước mặt nệm
    nb = nf - sau                                # mép sau mặt nệm
    nd = nf + 78                                 # đáy nệm (nệm dày 78)
    thanh_b = nd + 62                            # đáy thành giường
    bong(c, poly([(x0 + 20, yd), (x1 + 10, yd), (x1 + 70, yd + 34), (x0 + 70, yd + 34)]), 0x22)
    # đầu giường (trái) + chân giường (phải): tấm ván dày, phần sau thụt vào
    k(c, poly([(x0 + 18, yd - 540), (x0 + 74, yd - 556), (x0 + 74, nb + 40), (x0 + 18, nb + 60)]), GO_TOI)
    k(c, hcn(x0, yd - 540, 56, 540), GO)
    k(c, poly([(x1 - 74, yd - 400), (x1 - 18, yd - 414), (x1 - 18, nb + 40), (x1 - 74, nb + 60)]), GO_TOI)
    # gầm giường tối
    c.drawRect(skia.Rect.MakeLTRB(x0 + 56, thanh_b, x1 - 56, yd - 6), to(0x332A1A10))
    # mặt nệm (hình thang, mép sau thụt vào) + mặt trước nệm dày
    mat = poly([(x0 + 56, nf), (x1 - 56, nf), (x1 - 70, nb), (x0 + 70, nb)])
    k(c, mat, 0xFFF8ECDD); _hoa_nem(c, mat)
    truoc = hcn(x0 + 56, nf, x1 - x0 - 112, nd - nf, 10)
    k(c, truoc, 0xFFF1E0CC); _hoa_nem(c, truoc, 96, 8)
    c.drawLine(x0 + 60, nf + 4, x1 - 60, nf + 4, net(2, 0xFFE2CCB0))                     # viền may nệm
    # thành giường + chân
    k(c, hcn(x0 + 50, nd, x1 - x0 - 100, thanh_b - nd), GO)
    c.drawLine(x0 + 56, nd + 14, x1 - 56, nd + 14, net(2, GO_TOI))
    k(c, hcn(x1 - 56, yd - 400, 56, 400), GO)                                             # trụ chân giường phía trước
    # gối phồng
    gx, gy = GOI_XY
    goi = skia.Path(); goi.moveTo(gx - 110, gy + 34)
    goi.cubicTo(gx - 128, gy - 10, gx - 110, gy - 52, gx - 70, gy - 50)
    goi.cubicTo(gx - 10, gy - 62, gx + 60, gy - 60, gx + 100, gy - 44)
    goi.cubicTo(gx + 132, gy - 20, gx + 128, gy + 24, gx + 104, gy + 40)
    goi.cubicTo(gx + 40, gy + 52, gx - 50, gy + 52, gx - 110, gy + 34); goi.close()
    k(c, goi, 0xFFF8ECDD); _hoa_nem(c, goi, 70, 8)
    c.drawPath(goi, net(LN, VN))
    c.drawLine(gx - 70, gy + 30, gx + 70, gy + 34, net(2, 0xFFE2CCB0))
    # mền gấp dày 2 lớp, may ô trám
    mx, my = x1 - 330, nf - 34
    for (dy, h_, col) in ((0, 52, 0xFFE9DCC0), (-48, 56, 0xFFF3E8D0)):
        lop = hcn(mx + (0 if dy == 0 else 12), my - h_ + dy, 240 - (0 if dy == 0 else 24), h_, 22)
        k(c, lop, col)
        c.save(); c.clipPath(lop, doAntiAlias=True)
        for i in range(-3, 10):
            c.drawLine(mx + i * 34, my + dy, mx + i * 34 + 50, my - h_ + dy, net(1.6, 0xFFCDB890))
            c.drawLine(mx + i * 34, my - h_ + dy, mx + i * 34 + 50, my + dy, net(1.6, 0xFFCDB890))
        c.restore()
        c.drawPath(lop, net(LN, VN))


def mung_ven(c):
    """mùng trắng vén gọn: cuộn thẳng dọc vách trên giường, 3 dây buộc, treo 2 móc (KHÔNG võng giữa như ref)."""
    xa, xb, y = GIUONG_X0 + 60, GIUONG_X1 - 60, 430
    for hx in (GIUONG_X0 + 30, GIUONG_X1 - 30):
        k(c, oval(hx, y - 70, 8, 8), 0xFF9AA2A8, LN_NHO)
    c.drawLine(GIUONG_X0 + 30, y - 70, xa + 10, y - 10, net(2.2, VN)); c.drawLine(GIUONG_X1 - 30, y - 70, xb - 10, y - 10, net(2.2, VN))
    p = skia.Path(); p.moveTo(xa, y - 24)
    p.cubicTo(xa + 200, y - 34, xb - 200, y - 34, xb, y - 24)
    p.cubicTo(xb + 16, y + 6, xb + 6, y + 30, xb - 12, y + 36)
    for i in range(8, 0, -1):                                                           # mép dưới gợn sóng (vải rủ)
        tx = xa + (xb - xa) * (i - 0.5) / 8
        p.quadTo(tx + (xb - xa) / 16, y + 58, tx, y + 34)
    p.cubicTo(xa - 8, y + 30, xa - 16, y + 6, xa, y - 24); p.close()
    k(c, p, 0xFFF7F5EF)
    for i in range(1, 8):
        tx = xa + (xb - xa) * i / 8
        c.drawLine(tx, y - 18, tx - 10, y + 30, net(1.4, 0xFFC9C4B8))
    for tx in (xa + 40, (xa + xb) / 2, xb - 40):                                        # dây buộc
        k(c, hcn(tx - 7, y - 32, 14, 70, 6), 0xFFE6DFD0, LN_NHO)


# =================================================================== góc 3
def cua_so(c, x0=2230, y0=400, w=380, h=340):
    k(c, hcn(x0 - 16, y0 - 16, w + 32, h + 32), 0xFF9AA2A8)
    o = hcn(x0, y0, w, h); k(c, o, 0xFFB8DDF0)
    c.save(); c.clipPath(o, doAntiAlias=True)
    c.drawPath(oval(x0 + w * 0.7, y0 + h * 1.05, w * 0.55, h * 0.45), to(0xFF5FA24E))   # bụi cây
    c.drawPath(oval(x0 + w * 0.1, y0 + h * 1.0, w * 0.35, h * 0.30), to(0xFF6DB05A))
    c.drawLine(x0 + w * 0.55, y0 + h, x0 + w * 0.40, y0 - 20, net(26, 0xFF8A5A3A))         # thân cây
    c.drawLine(x0 + w * 0.47, y0 + h * 0.45, x0 + w * 0.80, y0 + h * 0.18, net(14, 0xFF8A5A3A))
    for cx, cy, r in ((0.40, 0.05, 0.34), (0.78, 0.12, 0.26), (0.15, 0.25, 0.20), (0.62, 0.32, 0.22)):
        c.drawPath(oval(x0 + w * cx, y0 + h * cy, w * r, h * r * 0.9), to(0xFF4F9A48))
        c.drawPath(oval(x0 + w * cx, y0 + h * cy, w * r, h * r * 0.9), net(LN_NHO, toi(0xFF4F9A48, 0.7)))
    c.restore()
    for i in range(1, 7):
        bx = x0 + w * i / 7
        c.drawLine(bx, y0, bx, y0 + h, net(10 + 2 * LN_NHO, VN)); c.drawLine(bx, y0, bx, y0 + h, net(10, 0xFF8A9298))
    for yy in (y0 + h * 0.48, y0 + h * 0.56):
        c.drawLine(x0, yy, x0 + w, yy, net(10 + 2 * LN_NHO, VN)); c.drawLine(x0, yy, x0 + w, yy, net(10, 0xFF8A9298))
    k(c, hcn(x0 - 30, y0 + h + 12, w + 60, 22, 4), 0xFFE2D6C0)                          # bậu cửa


def cua_phong(c):
    x0, x1, top, yd = CUA_X0, CUA_X1, CUA_TOP, TUONG_SAN
    k(c, hcn(x0 - 26, top - 26, x1 - x0 + 52, yd - top + 26), GO)                        # khung cửa
    o = hcn(x0, top, x1 - x0, yd - top)
    k(c, o, 0xFFE2D4BA)                                                                   # vách đầu cầu thang
    c.save(); c.clipPath(o, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(x0, yd - 260, x1, yd), to(0xFF9CC2B4))
    c.drawPath(poly([(x0, yd - 90), (x1, yd - 90), (x1, yd), (x0, yd)]), to(0xFFEDE8DE))   # sàn chiếu nghỉ
    c.drawLine(x0, yd - 90, x1, yd - 90, net(LN_NHO, VN))
    # lan can cầu thang đi XUỐNG bên phải
    ya, yb = yd - 330, yd - 170
    c.drawLine(x0 + 40, ya, x1 + 30, yb, net(16 + 2 * LN, VN)); c.drawLine(x0 + 40, ya, x1 + 30, yb, net(16, LAN_CAN))
    for i in range(7):
        bx = x0 + 70 + i * 60; by = ya + (bx - x0 - 40) * (yb - ya) / (x1 + 30 - x0 - 40)
        c.drawLine(bx, by, bx, by + 250, net(8 + 2 * LN_NHO, VN)); c.drawLine(bx, by, bx, by + 250, net(8, LAN_CAN))
    k(c, hcn(x0 + 26, ya - 10, 30, 320), LAN_CAN)
    bong(c, poly([(x0, top), (x1, top), (x1, top + 60), (x0, top + 30)]), 0x18)
    c.restore()
    c.drawPath(o, net(LN, VN))
    # cánh cửa mở hé ra phía máy, bản lề bên phải
    k(c, poly([(x1, top), (x1 + 96, top - 30), (x1 + 96, yd + 50), (x1, yd)]), sang(GO, 1.04))
    k(c, poly([(x1 + 16, top + 40), (x1 + 80, top + 20), (x1 + 80, top + 360), (x1 + 16, top + 370)]), GO, LN_NHO)
    k(c, oval(x1 + 34, (top + yd) / 2 + 40, 12, 14), 0xFFC9CED6, LN_NHO)


# =================================================================== ráp
def ve_phong_thanh(c, gio='sang_som', tu_mo=True, dong_ho_gio=(6, 45)):
    tuong_hai_mau(c)
    san_gach(c, 'men_trang')
    den_tuyp(c, 1620)
    # nắng sớm xiên từ cửa sổ xuống sàn (mảng phẳng)
    if gio != 'dem':
        c.drawPath(poly([(2230, TUONG_SAN), (2610, TUONG_SAN), (2440, 1560), (1980, 1560)]), to(0x26FFF4C8))
    dong_ho(c, *dong_ho_gio)
    poster(c)
    ban_hoc(c)
    ghe_nhua(c)
    tu_ao(c, tu_mo)
    mung_ven(c)
    giuong(c)
    cua_so(c)
    cua_phong(c)
    phu_gio(c, gio)


# =================================================================== xem thử
def _xem_nguoi(c):
    import sys
    sys.path.insert(0, os.path.join(DIR, '..', 'ui'))
    from tap03_kiem import cap_sach
    from nhan_vat import NV
    cap_sach(c, *CAP_XY, s=0.8, L=3.0)
    for ma, x, tt in (('bao_hs', 1180, dict(phu=[], bc='so')), ('ma', 2560, dict(bc='gian'))):
        bong_chan(c, x, G_DUNG, NV[ma]['T'] * SCALE_TRONG * 0.22)
        ve_nv(c, ma, x, G_DUNG, scale=SCALE_TRONG, L=L_NV, tt=tt)


def main():
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFFFFFFF)
    ve_phong_thanh(c)
    s.makeImageSnapshot().save(os.path.join(DIR, 'phong-thanh-ngang-bo.png'), skia.kPNG)
    xuat_thu(s, _xem_nguoi, os.path.join(DIR, 'phong-thanh-thu.png'),
             nhan=('GÓC 1 – bàn học', 'GÓC 2 – tủ áo + giường', 'GÓC 3 – cửa sổ + cửa phòng'))
    print('phong-thanh xong')


if __name__ == '__main__':
    main()
