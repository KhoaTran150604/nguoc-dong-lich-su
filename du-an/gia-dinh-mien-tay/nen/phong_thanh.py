"""PHIM TRƯỜNG – PHÒNG THANH TRÊN LẦU, bản DỌC 9:16 (tập 03 "Má mà kiếm ra"). Vẽ lại bằng code theo ref Gemini
docs/mau-tap03/ref-phong-thanh.png (KHÔNG dán ảnh). Phòng nhỏ ~3 m × 2,6 m thấy được, phối cảnh 1 điểm tụ.
(Bản ngang 3240×1920 đã bỏ 01/12 vì phòng ra quá rộng – còn ở phong_thanh_ngang.py.)

    TƯỜNG TRÁI  giường đơn dọc tường (đầu giường sát tường sau), mùng vén cột trên móc
    TƯỜNG SAU   đồng hồ, poster đá banh, bàn học + ghế nhựa xanh (cặp = lớp riêng, neo CAP_XY), thùng rác,
                cửa phòng mở ra đầu cầu thang đi XUỐNG (lan can xanh) – Má xuất hiện ở đây
    TƯỜNG PHẢI  tủ áo 2 cánh mở (gần máy, bị mép khung cắt)

    Toạ độ thế giới (mét): x ngang (0 = điểm tụ), y cao, z sâu tính từ máy. P(x, y, z) → pixel.
    dat(x, z) → (sx, chân_y, scale) để đặt nhân vật đúng cỡ theo độ sâu.
    ve_phong_thanh(c, gio='sang_som', tu_mo=True, dong_ho_gio=(6, 45), tap_mo=True)   # gio='toi': không nắng (tập 04 phủ lớp tối ở storyboard)
    python phong_thanh.py → phong-thanh.png + phong-thanh-thu.png (có Thanh, Má, cặp)
"""
import math
import os
import random
import skia
from thuoc import HN, SCALE_TRONG, L_NV, VN, LN, LN_NHO, DIR, k, hcn, sang, bong
from nhan_vat import to, net, poly, oval, toi, ve_nv

W, H = 1080, 1920
F, VPX, YH, EYE = 1100.0, 560.0, 800.0, 1.5         # tiêu cự, điểm tụ, đường chân trời, tầm mắt (m)
XL, XR, ZB, ZN, TRAN = -1.4, 1.6, 4.07, 0.9, 2.8      # tường trái/phải, tường sau, mép gần, trần

GO = 0xFFB9774A
GO_TOI = 0xFF8E5634
TUONG = 0xFFF1E4C0
CHAN = 0xFF9CC9B4
TRAN_M = 0xFFE4DCC8
SAN = 0xFFEDEAE2
XANH_GHE = 0xFF4A74C8
LAN_CAN = 0xFF2F5A4A
HOA = 0xFFE89A86


def P(x, y, z):
    return (VPX + F * x / z, YH + F * (EYE - y) / z)


def dat(x, z):
    """chỗ đứng nhân vật ở (x, z) mét → (sx, chân_y, scale cho ve_nv)."""
    sx, sy = P(x, 0, z)
    return sx, sy, SCALE_TRONG * (F * 1.6 / z) / HN


def q(c, pts, col, w=LN, corner=0):
    k(c, poly([P(*p) for p in pts]), col, w, corner)


def hop(c, x0, x1, y0, y1, z0, z1, mat, nap=None, hong=None, w=LN):
    """hộp thế giới: vẽ mặt hông (nếu thấy), nắp (nếu dưới tầm mắt), mặt trước z0."""
    nap = nap or sang(mat, 1.10); hong = hong or toi(mat, 0.86)
    if x1 < 0:
        q(c, [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], hong, w)
    if x0 > 0:
        q(c, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], hong, w)
    if y1 < EYE:
        q(c, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], nap, w)
    q(c, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], mat, w)


def _hoa(c, path, buoc=60, r=7):
    b = path.getBounds()
    c.save(); c.clipPath(path, doAntiAlias=True)
    j = 0; y = b.top() + 10
    while y < b.bottom() + buoc:
        x = b.left() + (buoc / 2 if j % 2 else 0)
        while x < b.right() + buoc:
            for a in range(5):
                t = math.radians(a * 72 + 15)
                c.drawCircle(x + math.cos(t) * r, y + math.sin(t) * r * 0.8, r * 0.85, to(HOA))
            c.drawCircle(x, y, r * 0.5, to(0xFFF6E7B0))
            x += buoc
        y += buoc * 0.6; j += 1
    c.restore()


# =================================================================== vỏ phòng
def vo_phong(c):
    tuong = lambda x: [(x, 0, ZN), (x, 0, ZB), (x, TRAN, ZB), (x, TRAN, ZN)]
    q(c, [(XL, 0, ZN), (XR, 0, ZN), (XR, 0, ZB), (XL, 0, ZB)], SAN)                       # sàn
    q(c, [(XL, TRAN, ZN), (XR, TRAN, ZN), (XR, TRAN, ZB), (XL, TRAN, ZB)], TRAN_M)        # trần
    q(c, tuong(XL), toi(TUONG, 0.95)); q(c, tuong(XR), toi(TUONG, 0.97))
    q(c, [(XL, 0, ZB), (XR, 0, ZB), (XR, TRAN, ZB), (XL, TRAN, ZB)], TUONG)
    cb = 1.0                                                                               # dải chân tường xanh mint
    q(c, [(XL, 0, ZN), (XL, 0, ZB), (XL, cb, ZB), (XL, cb, ZN)], toi(CHAN, 0.95), LN_NHO)
    q(c, [(XR, 0, ZN), (XR, 0, ZB), (XR, cb, ZB), (XR, cb, ZN)], toi(CHAN, 0.97), LN_NHO)
    q(c, [(XL, 0, ZB), (XR, 0, ZB), (XR, cb, ZB), (XL, cb, ZB)], CHAN, LN_NHO)
    gach(c)


def gach(c):
    """gạch men trắng 60 cm, ron xám mảnh + vân đá – theo phối cảnh phòng."""
    san = poly([P(XL, 0, ZN), P(XR, 0, ZN), P(XR, 0, ZB), P(XL, 0, ZB)])
    c.save(); c.clipPath(san, doAntiAlias=True)
    o = 0.6
    x = XL
    while x <= XR + 0.01:
        c.drawLine(*P(x, 0, ZN), *P(x, 0, ZB), net(2, 0xFFCFCBC2)); x += o
    z = ZB
    while z > ZN:
        c.drawLine(*P(XL, 0, z), *P(XR, 0, z), net(2, 0xFFCFCBC2)); z -= o
    rd = random.Random(3)
    for _ in range(40):                                                                    # vân đá
        x, z = rd.uniform(XL, XR), rd.uniform(1.2, ZB)
        pts = [P(x, 0, z)]
        for _ in range(3):
            x += rd.uniform(-0.15, 0.15); z += rd.uniform(-0.12, 0.12)
            pts.append(P(x, 0, max(1.0, z)))
        pth = skia.Path(); pth.addPoly(pts, False)
        c.drawPath(pth, net(1.3, 0xFFD6D2C8))
    c.restore()


def den_tuyp(c):
    q(c, [(-0.45, TRAN, 3.05), (0.6, TRAN, 3.05), (0.6, TRAN, 2.85), (-0.45, TRAN, 2.85)], 0xFFD9D4C8)
    q(c, [(-0.42, TRAN - 0.05, 2.95), (0.57, TRAN - 0.05, 2.95), (0.57, TRAN - 0.09, 2.95), (-0.42, TRAN - 0.09, 2.95)],
      0xFFFFFCF0, LN_NHO)


# =================================================================== tường sau
def dong_ho(c, gio=6, phut=45):
    x, y = P(-0.85, 2.05, ZB); r = 0.18 * F / ZB
    bong(c, oval(x + 4, y + 5, r, r), 0x20)
    k(c, oval(x, y, r, r), 0xFF7A4A2E)
    k(c, oval(x, y, r * 0.84, r * 0.84), 0xFFFDFBF4, LN_NHO)
    for i in range(12):
        a = math.radians(i * 30); l = 0.64 if i % 3 == 0 else 0.72
        c.drawLine(x + math.cos(a) * r * l, y + math.sin(a) * r * l, x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78,
                   net(2.4 if i % 3 == 0 else 1.4, VN))
    ag = math.radians((gio % 12 + phut / 60) * 30 - 90); ap = math.radians(phut * 6 - 90)
    c.drawLine(x, y, x + math.cos(ag) * r * 0.42, y + math.sin(ag) * r * 0.42, net(4.5, VN))
    c.drawLine(x, y, x + math.cos(ap) * r * 0.64, y + math.sin(ap) * r * 0.64, net(3, VN))
    c.drawCircle(x, y, 3, to(0xFFC8352B))


def poster(c):
    x0, y0 = P(-1.12, 1.72, ZB); x1, y1 = P(-0.62, 1.15, ZB)
    w, h = x1 - x0, y1 - y0
    k(c, hcn(x0, y0, w, h), 0xFFAED6EE, LN_NHO)
    k(c, hcn(x0, y0 + h * 0.62, w, h * 0.38), 0xFF7DBA5A, LN_NHO)
    bx, by, br = x0 + w * 0.68, y0 + h * 0.72, w * 0.12
    k(c, oval(bx, by, br, br), 0xFFFDFBF4, LN_NHO)
    for dx, dy in ((0, 0), (-0.5, -0.45), (0.5, -0.45), (-0.55, 0.4), (0.55, 0.4)):
        c.drawCircle(bx + dx * br, by + dy * br, br * 0.24, to(0xFF2A2420))
    sx, sy, u = x0 + w * 0.36, y0 + h * 0.36, w / 100                                     # cầu thủ bóng đen
    col = 0xFF2E3F4E
    c.drawCircle(sx, sy - 9 * u, 5 * u, to(col))
    c.drawPath(poly([(sx - 6 * u, sy - 3 * u), (sx + 5 * u, sy - 3 * u), (sx + 4 * u, sy + 14 * u), (sx - 5 * u, sy + 14 * u)]), to(col))
    for p0, p1 in (((sx - 2 * u, sy + 13 * u), (sx - 14 * u, sy + 28 * u)), ((sx + 2 * u, sy + 13 * u), (sx + 12 * u, sy + 30 * u)),
                   ((sx - 5 * u, sy), (sx - 16 * u, sy + 6 * u)), ((sx + 4 * u, sy), (sx + 15 * u, sy - 7 * u))):
        c.drawLine(*p0, *p1, net(4 * u, col))
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        c.save(); c.rotate(45, cx, cy); k(c, hcn(cx - 9, cy - 4, 18, 8), 0xEEF4EEDC, 1.4); c.restore()


def lich_tuong(c):
    x, y = P(0.52, 1.62, ZB); s = F / ZB
    c.drawLine(x, y - 0.06 * s, x, y - 0.02 * s, net(1.5, VN))
    k(c, hcn(x - 0.09 * s, y - 0.02 * s, 0.18 * s, 0.22 * s, 3), 0xFFFDFBF4, LN_NHO)
    c.drawRect(skia.Rect.MakeXYWH(x - 0.09 * s, y - 0.02 * s, 0.18 * s, 0.05 * s), to(0xFFC0463E))
    for i in range(3):
        for j in range(4):
            c.drawRect(skia.Rect.MakeXYWH(x - 0.07 * s + j * 0.038 * s, y + 0.06 * s + i * 0.035 * s, 0.024 * s, 0.02 * s),
                       to(0xFF9AA2A8))
    ox, oy = P(0.62, 0.42, ZB)                                                               # ổ điện
    k(c, hcn(ox - 9, oy - 12, 18, 24, 3), 0xFFF6F4EE, 1.4)


def cua_phong(c):
    x0, x1, h = 0.72, 1.42, 2.1
    q(c, [(x0 - 0.07, 0, ZB), (x1 + 0.07, 0, ZB), (x1 + 0.07, h + 0.07, ZB), (x0 - 0.07, h + 0.07, ZB)], GO)  # khung
    a = P(x0, h, ZB); b = P(x1, 0, ZB)
    o = skia.Rect.MakeLTRB(a[0], a[1], b[0], b[1]); ow, oh = o.width(), o.height()
    c.save(); c.clipRect(o)
    c.drawRect(o, to(0xFFE6D9BC))                                                           # vách chiếu nghỉ
    c.drawRect(skia.Rect.MakeLTRB(o.left(), o.bottom() - oh * 0.42, o.right(), o.bottom()), to(0xFF9CC2B4))
    c.drawRect(skia.Rect.MakeLTRB(o.left(), o.bottom() - oh * 0.10, o.right(), o.bottom()), to(0xFFEDE8DE))
    c.drawLine(o.left(), o.bottom() - oh * 0.10, o.right(), o.bottom() - oh * 0.10, net(LN_NHO, VN))
    for i in range(4):                                                                       # bậc thang đi xuống (phải)
        sx = o.left() + ow * (0.42 + i * 0.16); sy = o.bottom() - oh * 0.10 + i * oh * 0.05
        k(c, hcn(sx, sy, ow, oh * 0.05), 0xFFE2D6C0, LN_NHO)
        c.drawRect(skia.Rect.MakeXYWH(sx - 2, sy - 3, ow, 5), to(0xFFB0644A))
    ya, yb = o.bottom() - oh * 0.55, o.bottom() - oh * 0.30                                  # lan can xuống phải
    xa, xb = o.left() + ow * 0.12, o.right() + 20
    c.drawLine(xa, ya, xb, yb, net(9 + 2 * LN, VN)); c.drawLine(xa, ya, xb, yb, net(9, LAN_CAN))
    for i in range(7):
        bx = xa + 20 + i * ow * 0.13; by = ya + (bx - xa) * (yb - ya) / (xb - xa)
        c.drawLine(bx, by, bx, by + oh * 0.36, net(5 + 2 * LN_NHO, VN)); c.drawLine(bx, by, bx, by + oh * 0.36, net(5, LAN_CAN))
    k(c, hcn(xa - 8, ya - 6, 16, oh * 0.52), LAN_CAN, LN_NHO)
    c.drawRect(skia.Rect.MakeLTRB(o.left(), o.top(), o.right(), o.top() + oh * 0.06), to(0x18000000))
    c.restore()
    c.drawRect(o, net(LN, VN))


def canh_cua_phong(c):
    """cánh cửa phòng mở vào trong ~75°, bản lề mép phải ô cửa."""
    xh, w, h = 1.42, 0.70, 2.08
    xe, ze = xh - w * math.cos(math.radians(75)), ZB - w * math.sin(math.radians(75))
    q(c, [(xh, 0, ZB), (xe, 0, ze), (xe, h, ze), (xh, h, ZB)], sang(GO, 1.04))
    t = lambda u, y: (xh + (xe - xh) * u, y, ZB + (ze - ZB) * u)
    q(c, [t(0.18, 1.2), t(0.82, 1.2), t(0.82, 1.9), t(0.18, 1.9)], GO, LN_NHO)
    q(c, [t(0.18, 0.2), t(0.82, 0.2), t(0.82, 1.0), t(0.18, 1.0)], GO, LN_NHO)
    kx, ky = P(*t(0.9, 1.0)); k(c, oval(kx, ky, 6, 7), 0xFFC9CED6, 1.4)


# =================================================================== bàn học + ghế
def ban_hoc(c, tap_mo=True):
    x0, x1, z0, z1, hb = -0.40, 0.55, 3.52, ZB, 0.75
    bong(c, poly([P(x0, 0, z0), P(x1 + 0.1, 0, z0), P(x1 + 0.1, 0, z0 - 0.08), P(x0, 0, z0 - 0.08)]), 0x18)
    for lx in (x0 + 0.02, x1 - 0.07):
        hop(c, lx, lx + 0.05, 0, hb - 0.12, z1 - 0.08, z1 - 0.03, GO_TOI, w=LN_NHO)
    for lx in (x0 + 0.02, x1 - 0.07):
        hop(c, lx, lx + 0.05, 0, hb - 0.12, z0 + 0.02, z0 + 0.07, GO, w=LN_NHO)
    hop(c, x0 + 0.02, x1 - 0.02, hb - 0.16, hb - 0.04, z0 + 0.02, z1 - 0.03, GO)           # hộc
    a = P(0.10, hb - 0.09, z0 + 0.02); k(c, hcn(a[0] - 16, a[1] - 3, 32, 6, 3), 0xFF7A7570, 1.4)
    hop(c, x0, x1, hb - 0.04, hb, z0, z1, GO, nap=sang(GO, 1.14))                           # mặt bàn
    # đồ trên bàn
    for i, col in enumerate((0xFF3E7FA8, 0xFFC0463E, 0xFFE0B84A, 0xFF4F8F5A)):              # chồng sách
        hop(c, -0.34 + i * 0.01, -0.12 + i * 0.01, hb + i * 0.035, hb + (i + 1) * 0.035, 3.72, 3.95, col, w=1.6)
    if tap_mo:
        q(c, [(-0.02, hb + 0.002, 3.62), (0.26, hb + 0.002, 3.62), (0.26, hb + 0.002, 3.80), (-0.02, hb + 0.002, 3.80)],
          0xFFFDFBF4, 1.6)                                                                   # tập mở
        c.drawLine(*P(0.12, hb + 0.003, 3.62), *P(0.12, hb + 0.003, 3.80), net(1.4, VN))
    else:                                                                                    # tập đóng (tập 04)
        q(c, [(0.04, hb + 0.012, 3.64), (0.20, hb + 0.012, 3.64), (0.20, hb + 0.012, 3.80), (0.04, hb + 0.012, 3.80)],
          0xFF3E7FA8, 1.6)
    hop(c, 0.30, 0.36, hb, hb + 0.10, 3.80, 3.86, 0xFF7A7570, w=1.6)                        # ống bút
    for dx, col in ((0.0, 0xFFC0463E), (0.02, 0xFFE0B84A), (0.04, 0xFF3E7FA8)):
        c.drawLine(*P(0.31 + dx, hb + 0.10, 3.83), *P(0.30 + dx * 1.3, hb + 0.17, 3.83), net(3, col))
    bx, by = P(0.45, hb, 3.88)                                                               # đèn bàn
    k(c, oval(bx, by - 3, 16, 5), 0xFF6E767C, 1.6)
    p1 = P(0.47, hb + 0.25, 3.88); p2 = P(0.38, hb + 0.36, 3.88)
    for a_, b_ in (((bx, by - 5), p1), (p1, p2)):
        c.drawLine(*a_, *b_, net(4 + 2 * 1.6, VN)); c.drawLine(*a_, *b_, net(4, 0xFF8A9298))
    k(c, poly([(p2[0] + 6, p2[1] - 8), (p2[0] - 10, p2[1] + 12), (p2[0] - 30, p2[1] + 18), (p2[0] - 8, p2[1] - 12)]), 0xFF6E767C, 1.6)
    # thùng rác cạnh bàn
    hop(c, 0.58, 0.70, 0, 0.26, 3.70, 3.82, 0xFF7A8A96, w=1.8)


GHE = dict(x0=0.02, x1=0.42, z0=3.12, z1=3.48)


def ghe_nhua(c):
    x0, x1, z0, z1 = GHE['x0'], GHE['x1'], GHE['z0'], GHE['z1']; ym = 0.42
    bong(c, poly([P(x0 - 0.04, 0, z0 - 0.04), P(x1 + 0.04, 0, z0 - 0.04), P(x1 + 0.04, 0, z1), P(x0 - 0.04, 0, z1)]), 0x22)
    for (xa, za), (xb, zb) in ((((x0 + 0.03, z1 - 0.03), (x0 - 0.02, z1 + 0.02))), (((x1 - 0.03, z1 - 0.03), (x1 + 0.02, z1 + 0.02))),
                               (((x0 + 0.03, z0 + 0.03), (x0 - 0.02, z0 - 0.01))), (((x1 - 0.03, z0 + 0.03), (x1 + 0.02, z0 - 0.01)))):
        a_, b_ = P(xa, ym, za), P(xb, 0, zb)
        c.drawLine(*a_, *b_, net(9 + 2 * LN_NHO, VN)); c.drawLine(*a_, *b_, net(9, XANH_GHE))
    hop(c, x0, x1, ym - 0.03, ym, z0, z1, XANH_GHE, nap=sang(XANH_GHE, 1.12))
    # lưng ghế quay ra máy
    lung = [(x0 + 0.01, ym, z0), (x1 - 0.01, ym, z0), (x1, 0.86, z0 - 0.02), (x0, 0.86, z0 - 0.02)]
    q(c, lung, XANH_GHE, corner=8)
    for dx in (0.11, 0.20, 0.29):
        a_ = P(x0 + dx - 0.02, 0.80, z0 - 0.02); b_ = P(x0 + dx + 0.02, ym + 0.08, z0)
        c.drawPath(hcn(a_[0], a_[1], b_[0] - a_[0], b_[1] - a_[1], 5), to(toi(XANH_GHE, 0.78)))


CAP_XY = P(0.22, 0.88, 3.08)            # đỉnh quai cặp treo lưng ghế
CAP_S = 0.32 * F / 3.08 / 190            # scale cho tap03_kiem.cap_sach (cặp rộng 32 cm)


# =================================================================== giường + mùng (tường trái)
GIUONG = dict(x0=XL, x1=-0.48, z0=2.55, z1=ZB)
GOI_XY = P(-0.95, 0.60, 3.75)


def giuong(c):
    x0, x1, z0, z1 = GIUONG['x0'], GIUONG['x1'], GIUONG['z0'], GIUONG['z1']
    bong(c, poly([P(x1, 0, z0), P(x1 + 0.10, 0, z0 + 0.05), P(x1 + 0.10, 0, z1), P(x1, 0, z1)]), 0x22)
    hop(c, x0, x1, 0, 0.98, z1 - 0.09, z1, GO, nap=sang(GO, 1.12))                         # đầu giường
    hop(c, x0, x1, 0.10, 0.34, z0 + 0.08, z1 - 0.09, GO)                                    # thành
    for z in (z1 - 0.15, z0 + 0.12):
        hop(c, x1 - 0.07, x1, 0, 0.12, z, z + 0.06, GO_TOI, w=LN_NHO)                       # chân
    # nệm dày 20 cm, hoa
    n0, n1 = 0.34, 0.54
    hong = poly([P(x1 + 0.01, n0, z0 + 0.08), P(x1 + 0.01, n0, z1 - 0.09), P(x1 + 0.01, n1, z1 - 0.09), P(x1 + 0.01, n1, z0 + 0.08)])
    mat = poly([P(x0, n1, z0 + 0.08), P(x1 + 0.01, n1, z0 + 0.08), P(x1 + 0.01, n1, z1 - 0.09), P(x0, n1, z1 - 0.09)])
    k(c, hong, 0xFFF1E0CC); _hoa(c, hong, 46, 6); c.drawPath(hong, net(LN, VN))
    k(c, mat, 0xFFF8ECDD); _hoa(c, mat, 58, 7); c.drawPath(mat, net(LN, VN))
    # gối phồng ở đầu giường
    pts = [P(-1.30, n1, 3.58), P(-0.60, n1, 3.58), P(-0.60, n1 + 0.16, 3.62), P(-0.62, n1, 3.94), P(-1.30, n1 + 0.16, 3.62)]
    goi = skia.Path(); a = pts[0]; b = pts[1]; t1 = P(-0.58, n1 + 0.15, 3.75); t0 = P(-1.32, n1 + 0.15, 3.75)
    goi.moveTo(*a); goi.quadTo((a[0] + b[0]) / 2, a[1] + 10, *b)
    goi.cubicTo(b[0] + 14, b[1] - 10, t1[0] + 10, t1[1] + 4, t1[0], t1[1])
    goi.quadTo((t0[0] + t1[0]) / 2, t1[1] - 14, *t0)
    goi.cubicTo(t0[0] - 10, t0[1] + 6, a[0] - 14, a[1] - 8, *a); goi.close()
    k(c, goi, 0xFFF8ECDD); _hoa(c, goi, 40, 5); c.drawPath(goi, net(LN, VN))
    # mền gấp dày 2 lớp ở cuối giường
    for i, (h0, col) in enumerate(((n1, 0xFFE9DCC0), (n1 + 0.08, 0xFFF3E8D0))):
        hop(c, -1.25 + i * 0.04, -0.62 - i * 0.04, h0, h0 + 0.08, 2.95 + i * 0.03, 3.30 - i * 0.03, col, w=LN)
    hop(c, x0, x1, 0, 0.60, z0, z0 + 0.07, GO, nap=sang(GO, 1.12))                         # chân giường (gần máy)


def mung_ven(c):
    """mùng trắng vén gọn thành cuộn trên tường trái, 3 dây buộc, treo 2 móc."""
    za, zb, yt, yb = 3.05, 3.95, 2.02, 1.72
    for zh in (za - 0.12, zb + 0.12):
        hx, hy = P(XL, yt + 0.15, zh); k(c, oval(hx, hy, 4, 5), 0xFF9AA2A8, 1.4)
        ex, ey = P(XL, yt - 0.02, za if zh < za else zb)
        c.drawLine(hx, hy, ex, ey, net(1.8, VN))
    top = [P(XL, yt, za + (zb - za) * i / 10) for i in range(11)]
    bot = []
    for i in range(10, -1, -1):
        bot.append(P(XL, yb - (0.05 if i % 2 else 0), za + (zb - za) * i / 10))
    p = skia.Path(); p.moveTo(*top[0])
    for pt in top[1:]:
        p.lineTo(*pt)
    r = P(XL, (yt + yb) / 2, zb + 0.04); p.quadTo(r[0] + 4, r[1], *bot[0])
    for j in range(1, len(bot)):
        m = ((bot[j - 1][0] + bot[j][0]) / 2, (bot[j - 1][1] + bot[j][1]) / 2 + 6)
        p.quadTo(*m, *bot[j])
    l_ = P(XL, (yt + yb) / 2, za - 0.04); p.quadTo(l_[0] - 6, l_[1], *top[0]); p.close()
    k(c, p, 0xFFF7F5EF)
    for i in range(1, 10):
        a_ = P(XL, yt - 0.02, za + (zb - za) * i / 10); b_ = P(XL, yb + 0.02, za + (zb - za) * (i - 0.4) / 10)
        c.drawLine(*a_, *b_, net(1.2, 0xFFC9C4B8))
    for z in (za + 0.12, (za + zb) / 2, zb - 0.12):
        q(c, [(XL, yt + 0.03, z - 0.025), (XL, yt + 0.03, z + 0.025), (XL, yb - 0.02, z + 0.025), (XL, yb - 0.02, z - 0.025)],
          0xFFE6DFD0, 1.4)


def dep(c):
    for dx, dz, col in ((0.0, 0.0, 0xFF5A4433), (0.16, 0.06, 0xFF5A4433)):
        x, z = -0.36 + dx, 2.85 + dz
        q(c, [(x, 0.005, z), (x + 0.10, 0.005, z), (x + 0.10, 0.005, z + 0.26), (x, 0.005, z + 0.26)], 0xFFE0C9A0, 1.6, corner=6)
        q(c, [(x - 0.005, 0.03, z + 0.05), (x + 0.105, 0.03, z + 0.05), (x + 0.105, 0.005, z + 0.12), (x - 0.005, 0.005, z + 0.12)],
          col, 1.6)


# =================================================================== tủ áo (tường phải, gần máy)
TU = dict(x0=1.05, z0=1.90, z1=3.00, h=2.05)


def tu_ao(c, mo=True):
    x0, z0, z1, h = TU['x0'], TU['z0'], TU['z1'], TU['h']
    bong(c, poly([P(x0 - 0.1, 0, z0), P(x0, 0, z0), P(x0, 0, z1), P(x0 - 0.1, 0, z1)]), 0x1C)
    q(c, [(x0, 0, z0), (x0, 0, z1), (x0, h, z1), (x0, h, z0)], GO)                           # mặt tủ (nhìn từ phòng)
    q(c, [(x0, 0, z1), (XR, 0, z1), (XR, h, z1), (x0, h, z1)], toi(GO, 0.86))                # hông tủ phía tường sau
    q(c, [(x0 - 0.03, h, z0), (x0 - 0.03, h, z1 + 0.03), (x0 - 0.03, h + 0.06, z1 + 0.03), (x0 - 0.03, h + 0.06, z0)], GO_TOI)
    zm = (z0 + z1) / 2
    for a_, b_ in ((z0 + 0.04, zm - 0.01), (zm + 0.01, z1 - 0.04)):                          # 2 ngăn kéo
        q(c, [(x0, 0.10, a_), (x0, 0.10, b_), (x0, 0.40, b_), (x0, 0.40, a_)], GO, LN_NHO)
        m = P(x0, 0.27, (a_ + b_) / 2); k(c, hcn(m[0] - 3, m[1] - 10, 6, 20, 3), 0xFF7A7570, 1.4)
    yi0, yi1, za, zb = 0.46, 1.98, z0 + 0.04, z1 - 0.04
    if not mo:
        for a_, b_ in ((za, zm - 0.01), (zm + 0.01, zb)):
            q(c, [(x0, yi0, a_), (x0, yi0, b_), (x0, yi1, b_), (x0, yi1, a_)], sang(GO, 1.04), LN_NHO)
        return
    q(c, [(x0, yi0, za), (x0, yi0, zb), (x0, yi1, zb), (x0, yi1, za)], 0xFF6B4028)          # lòng tủ
    q(c, [(x0, 1.52, za), (x0, 1.52, zb), (x0, 1.56, zb), (x0, 1.56, za)], GO_TOI, LN_NHO)   # kệ
    for i, col in enumerate((0xFFE0B84A, 0xFF3E7FA8, 0xFFC0463E)):                          # đồ xếp trên kệ
        for j in range(3):
            zc = zb - 0.10 - i * 0.26
            q(c, [(x0, 1.56 + j * 0.05, zc - 0.11), (x0, 1.56 + j * 0.05, zc + 0.11), (x0, 1.61 + j * 0.05, zc + 0.11),
                  (x0, 1.61 + j * 0.05, zc - 0.11)], col if j % 2 == 0 else sang(col, 1.15), 1.4)
    c.drawLine(*P(x0, 1.45, za + 0.05), *P(x0, 1.45, zb - 0.05), net(3, 0xFF9AA2A8))       # sào treo
    for i, col in enumerate((0xFFF2EEE4, 0xFF4F8F5A, 0xFFE07A5A, 0xFF3E7FA8, 0xFFF2EEE4)):
        zc = zb - 0.14 - i * 0.15
        q(c, [(x0, 1.42, zc - 0.07), (x0, 1.42, zc + 0.07), (x0, 0.80, zc + 0.06), (x0, 0.80, zc - 0.06)], col, 1.6)
    q(c, [(x0, yi0, za + 0.05), (x0, yi0, za + 0.30), (x0, yi0 + 0.18, za + 0.30), (x0, yi0 + 0.18, za + 0.05)], 0xFFD9B16A, 1.4)
    # cánh mở: bản lề mép trong (phía tường sau), xoè ra phòng ~35°
    wd = (zb - za) / 2
    xe, ze = x0 - wd * math.sin(math.radians(35)), zb - wd * math.cos(math.radians(35))
    q(c, [(x0, yi0 - 0.02, zb), (xe, yi0 - 0.02, ze), (xe, yi1 + 0.02, ze), (x0, yi1 + 0.02, zb)], sang(GO, 1.06))
    t = lambda u, y: (x0 + (xe - x0) * u, y, zb + (ze - zb) * u)
    q(c, [t(0.2, 0.6), t(0.8, 0.6), t(0.8, 1.85), t(0.2, 1.85)], GO, LN_NHO)


# =================================================================== ráp
def ve_phong_thanh(c, gio='sang_som', tu_mo=True, dong_ho_gio=(6, 45), tap_mo=True):
    vo_phong(c)
    den_tuyp(c)
    dong_ho(c, *dong_ho_gio)
    poster(c)
    lich_tuong(c)
    cua_phong(c)
    ban_hoc(c, tap_mo)
    canh_cua_phong(c)
    mung_ven(c)
    giuong(c)
    ghe_nhua(c)
    dep(c)
    tu_ao(c, tu_mo)
    m = dict(sang_som=0x14FFE8B0).get(gio)                                                  # nắng sớm nhạt, phẳng
    if m:
        c.drawRect(skia.Rect.MakeWH(W, H), to(m))


# =================================================================== xem thử
def main():
    import sys
    sys.path.insert(0, os.path.join(DIR, '..', 'ui'))
    from tap03_kiem import cap_sach
    from nhan_vat import NV
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFFFFFFF)
    ve_phong_thanh(c)
    s.makeImageSnapshot().save(os.path.join(DIR, 'phong-thanh.png'), skia.kPNG)
    cap_sach(c, *CAP_XY, s=CAP_S, L=2.5)
    for ma, x, z, tt in (('ma', 1.07, 3.85, dict(bc='gian')), ('bao_hs', -0.05, 2.60, dict(phu=[], bc='so'))):
        sx, sy, sc = dat(x, z)
        bong(c, oval(sx, sy + 3, NV[ma]['T'] * sc * 0.2, NV[ma]['T'] * sc * 0.035), 0x30)
        ve_nv(c, ma, sx, sy, scale=sc, L=L_NV, tt=tt)
    s.makeImageSnapshot().save(os.path.join(DIR, 'phong-thanh-thu.png'), skia.kPNG)
    print('phong-thanh xong')


if __name__ == '__main__':
    main()
