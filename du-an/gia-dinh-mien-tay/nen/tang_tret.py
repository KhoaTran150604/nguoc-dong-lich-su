"""BỐI CẢNH TO – Tầng trệt nhà Thanh, mặt cắt dọc (tập 06 "Mái tôn dột", luật #54).
Ref: docs/mau-tap06/ref-tang-tret.png (Google Flow) – chỉ để tham khảo bố cục; vẽ lại 100% bằng code theo toạ độ dưới.

Khổ 4320×2160. Khung 9:16 (zoom z thấy 1080/z × 1920/z) trượt trên đó – xem GIOI_HAN_KHUNG().
Nhìn ngang hông nhà ống: TRÁI = tiệm/đường, PHẢI = nhà sau/bếp. Tường trước đã "cắt bỏ" như nhà búp bê.

    Mái tôn rỉ (mặt dưới) + kèo gỗ   y 0 – TUONG_TOP
    Tường kem + chân xanh ngọc        y TUONG_TOP – TUONG_SAN
    Sàn (phối cảnh nhẹ)               y TUONG_SAN – SAN_MEP ; chân người đứng giữa sàn: G_DUNG
    Mép sàn cắt + nền đất             y SAN_MEP – H

Vùng (x):  ① tiệm 0–900 · ② phòng khách 900–2760 · ③ cầu thang 2760–3550 · ④ bếp (phòng riêng, có gác lửng) 3550–4320
Dột:       D1–D3 (có vệt ố từ đầu), D4 (nệm salon), D5 (nóc tivi) – x trong DOT, vệt ố trên mái ở y DOT_Y.

    ve(gio='chieu'|'toi', dot=(1,2,3)) -> skia.Surface 4320×2160
    python tang_tret.py → tang-tret.png, tang-tret-toi.png, tang-tret-thu.png (có người + 4 khung 9:16 mẫu)
"""
import math
import os
import random
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
sys.path.insert(0, os.path.join(DIR, '..', 'ui'))
sys.path.insert(0, DIR)
from nhan_vat import to, net, poly, oval, toi  # noqa: E402
from thuoc import HN, VN, LN, LN_NHO, k, hcn, chu, khoi_hop, sang, bong, px  # noqa: E402
import gach  # noqa: E402
import phong_khach as PK  # noqa: E402
from dam_gio import xe_wave  # noqa: E402

W, H = 4320, 2160
TUONG_TOP = 250          # đỉnh tường = mép mái phía sau
TUONG_SAN = 1330         # chân tường sau
G_DUNG = 1650            # chân người đứng giữa sàn (đứng trước/sau ± 70)
SAN_MEP = 1960           # mép sàn cắt phía trước
SCALE_TRONG = 0.73       # như thuoc.py: người lớn 540 px

# vùng
TIEM_R = 900
CT_X0, CT_X1 = 2790, 3530          # chân → đỉnh cầu thang
VACH_X0, VACH_X1 = 3550, 3610      # vách ngăn bếp (mặt cắt)
CUA_BEP_TOP = 880                  # đỉnh ô cửa thông (không cánh)
GAC_Y = 640                        # sàn gác lửng phía trên bếp

# đồ cố định (toạ độ dùng cho storyboard / video)
MOC_NON = (770, 960)               # móc nón bảo hiểm của Ba (điểm móc)
XE_X = 420                         # xe Wave (tâm)
SALON = (1450, 2010)               # x0, x1 bộ salon; nệm (chỗ Mực nằm) quanh x 1850
SALON_DAY = TUONG_SAN + 70
DONG_HO = (2050, 760)
KE_TIVI_X, KE_TIVI_W = 2150, 500
TIVI_X = 2400                      # tâm tivi; nóc tivi = NOC_TIVI (tính khi vẽ)
GHE_DAU_X = 2085                   # ghế đẩu đỏ giữa salon và kệ
CAY_X = 2700
THAU_X = 3330                      # 3 thau chồng dưới gầm cầu thang
BEP_GA_X, NOI_COM_X, LONG_NOI_X, BON_RUA_X = 3760, 3880, 3975, 4090
CUA_SAU = (4190, 4300)
CAY_LAU_X = 3660
DOT = {1: 1650, 2: 2050, 3: 2250, 4: 1850, 5: 2400}
DOT_Y = 158                        # vệt ố trên mặt dưới mái (độ sâu giữa)

# màu
TON, TON_TOI, RI, RI_DAM = 0xFFAEB6BB, 0xFF8E979D, 0xFFB8703E, 0xFF8E4E2A
KEO_GO = 0xFF5E3A24
TUONG, CHAN_TUONG = 0xFFEDE3CC, 0xFF9CC2B4
O_DOT = 0xFF6E5A48

NOC_TIVI = None


# =================================================================== khung xương nhà
def mai_ton(c, dot=(1, 2, 3), uot=()):
    """mặt dưới mái tôn nhìn từ dưới lên: sóng tôn, xà gồ ngang, kèo xiên, mảng rỉ phẳng, vệt ố (dot), vệt ướt sẫm (uot)."""
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, TUONG_TOP), to(TON))
    for x in range(-200, W + 200, 46):                                    # sóng tôn (chạy về phía người xem)
        c.drawLine(x, TUONG_TOP, x + (x - W / 2) * 0.10, 0, net(5, TON_TOI))
        c.drawLine(x + 20, TUONG_TOP, x + 20 + (x - W / 2) * 0.10, 0, net(2, sang(TON, 1.08)))
    rnd = random.Random(6)
    for _ in range(34):                                                   # vệt rỉ phẳng, chảy dọc sóng
        x = rnd.uniform(0, W); y = rnd.uniform(10, TUONG_TOP - 30)
        L_ = rnd.uniform(40, 150); w_ = rnd.uniform(10, 26)
        c.drawPath(poly([(x, y), (x + w_, y + 6), (x + w_ * 0.6 + 4, y + L_), (x - 4, y + L_ * 0.8)]), to(RI if rnd.random() < 0.7 else RI_DAM))
    for i, x in enumerate(range(150, W, 260)):
        if i % 3 == 0:
            c.drawPath(oval(x + rnd.uniform(-40, 40), rnd.uniform(40, 200), rnd.uniform(40, 90), rnd.uniform(10, 18)), to(0x90B8703E))
    # vệt ố dột (tròn, quầng 2 lớp phẳng)
    for d in dot:
        x = DOT[d]
        c.drawPath(oval(x, DOT_Y, 64, 22), to(0xFF8F7A62))
        c.drawPath(oval(x, DOT_Y, 40, 14), to(O_DOT))
        c.drawPath(oval(x, DOT_Y, 64, 22), net(LN_NHO, 0xFF5E4A3A))
    for d in uot:                                                          # vệt mới ướt sẫm (tối)
        x = DOT[d]
        c.drawPath(oval(x, DOT_Y, 58, 20), to(0xFF4A4038))
        c.drawPath(oval(x - 14, DOT_Y - 5, 16, 5), to(0x60FFFFFF))
        c.drawPath(oval(x, DOT_Y, 58, 20), net(LN_NHO, 0xFF2E2620))
    # xà gồ ngang + kèo xiên
    for y in (40, 120, 196):
        k(c, hcn(-10, y - 9, W + 20, 18), KEO_GO, LN_NHO)
    for x in range(0, W + 1, 720):
        k(c, poly([(x - 14, TUONG_TOP), (x + 14, TUONG_TOP), (x + 14 + (x - W / 2) * 0.10, 0), (x - 14 + (x - W / 2) * 0.10, 0)]), toi(KEO_GO, 0.85), LN_NHO)
    k(c, hcn(-10, TUONG_TOP - 16, W + 20, 26), toi(KEO_GO, 0.9))           # đà tường


def tuong(c):
    c.drawRect(skia.Rect.MakeLTRB(0, TUONG_TOP, W, TUONG_SAN), to(TUONG))
    ch = 300
    c.drawRect(skia.Rect.MakeLTRB(0, TUONG_SAN - ch, W, TUONG_SAN), to(CHAN_TUONG))
    c.drawRect(skia.Rect.MakeLTRB(0, TUONG_SAN - ch - 14, W, TUONG_SAN - ch), to(toi(CHAN_TUONG, 0.86)))
    c.drawLine(0, TUONG_SAN - ch - 14, W, TUONG_SAN - ch - 14, net(LN_NHO, VN))
    c.drawLine(0, TUONG_SAN - ch, W, TUONG_SAN - ch, net(LN_NHO, VN))
    # vệt ố nước mưa chảy xuống tường dưới đà (nhà cũ) – phẳng, nhạt
    for x in (520, 1300, 2620, 3120):
        c.drawPath(poly([(x, TUONG_TOP + 10), (x + 50, TUONG_TOP + 10), (x + 38, TUONG_TOP + 120), (x + 8, TUONG_TOP + 90)]), to(0x18705030))


def den_tuyp(c, x, y, dai=300, sang_den=False):
    k(c, hcn(x - dai / 2, y - 12, dai, 24, 8), 0xFFD9D4C8)
    k(c, hcn(x - dai / 2 + 14, y + 4, dai - 28, 16, 8), 0xFFFFFCF0 if not sang_den else 0xFFFFFFFF, LN_NHO)


def san(c):
    """sàn phối cảnh: men trắng vân đá (tiệm + phòng khách + cầu thang), gạch tàu (bếp)."""
    vp_x, vp_y = W / 2, -1400.0
    def x_tai(x0, y):
        return vp_x + (x0 - vp_x) * (y - vp_y) / (TUONG_SAN - vp_y)
    def lat(kieu, x0, x1, s):
        xa, xb = -2600, W + 2600
        n = int((xb - xa) / s); xb = xa + n * s
        sau = int(math.ceil((SAN_MEP - TUONG_SAN) / s * 1.6)) + 1
        m = skia.Matrix()
        m.setPolyToPoly([skia.Point(0, 0), skia.Point(n * s, 0), skia.Point(n * s, sau * s), skia.Point(0, sau * s)],
                        [skia.Point(xa, TUONG_SAN), skia.Point(xb, TUONG_SAN), skia.Point(x_tai(xb, SAN_MEP), SAN_MEP),
                         skia.Point(x_tai(xa, SAN_MEP), SAN_MEP)])
        c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, TUONG_SAN, x1, SAN_MEP)); c.concat(m)
        for j in range(sau):
            for i in range(n):
                c.save(); c.translate(i * s, j * s); gach._vien(c, kieu, i, j, s); c.restore()
        c.restore()
    # ranh giới vùng bếp chạy theo phối cảnh (vách ngăn vuông góc tường sau)
    xb_mep = x_tai(VACH_X0, SAN_MEP)
    c.save()
    p = poly([(0, TUONG_SAN), (VACH_X0, TUONG_SAN), (xb_mep, SAN_MEP), (0, SAN_MEP)])
    c.clipPath(p, doAntiAlias=True); lat('men_trang', 0, W, 190); c.restore()
    k(c, poly([(VACH_X0, TUONG_SAN), (VACH_X1, TUONG_SAN), (x_tai(VACH_X1, SAN_MEP), SAN_MEP), (xb_mep, SAN_MEP)]), 0xFFB9B2A4, LN_NHO)  # ngạch cửa
    c.save()
    p = poly([(VACH_X1, TUONG_SAN), (W, TUONG_SAN), (W, SAN_MEP), (x_tai(VACH_X1, SAN_MEP), SAN_MEP)])
    c.clipPath(p, doAntiAlias=True); lat('tau', 0, W, 150); c.restore()
    c.drawLine(0, TUONG_SAN, W, TUONG_SAN, net(LN, VN))
    # mép sàn cắt + nền đất
    k(c, hcn(-10, SAN_MEP, W + 20, 36), 0xFFB9B2A4, LN)
    c.drawRect(skia.Rect.MakeLTRB(0, SAN_MEP + 36, W, H), to(0xFF6E5E4C))
    for x in range(0, W, 120):
        c.drawLine(x, SAN_MEP + 36, x - 30, H, net(2, 0x22000000))
    return x_tai


# =================================================================== ① cuối tiệm
def tiem(c, gio, cua=None):
    cua = cua or ('nua' if gio == 'chieu' else 'mo')
    # cửa sắt kéo ở mặt tiền (mép trái): ô thấy đường + mưa
    ox0, ox1, oy0 = 0, 150, 470
    troi = 0xFF9FB0BC if gio == 'chieu' else 0xFF1E2A44
    c.drawRect(skia.Rect.MakeLTRB(ox0, oy0, ox1, TUONG_SAN), to(troi))
    c.drawRect(skia.Rect.MakeLTRB(ox0, TUONG_SAN - 220, ox1, TUONG_SAN), to(0xFF6E6E74 if gio == 'chieu' else 0xFF2E3040))
    k(c, hcn(ox0 - 10, oy0 + 120, 120, 300), 0xFFE0CFA8 if gio == 'chieu' else 0xFF3A3A50, LN_NHO)   # nhà đối diện
    if gio == 'chieu':
        for i in range(26):                                                 # mưa: vạch xiên phẳng
            x = (i * 37) % 160; y = oy0 + (i * 53) % (TUONG_SAN - oy0)
            c.drawLine(x, y, x - 10, y + 46, net(2.5, 0xCCE8F0F6))
    # cửa sắt: 'nua' kéo xuống nửa (khoá ngoài) · 'mo' gom sát · 'khong' (video tự vẽ cửa đang kéo)
    if cua == 'khong':
        pass
    elif cua == 'nua':
        top = 760
        k(c, hcn(ox0, oy0 - 30, ox1 + 20, top - oy0 + 30), 0xFF5E6E6A)
        for yy in range(oy0, top, 30):
            c.drawLine(ox0, yy, ox1 + 20, yy + 15, net(3, 0xFF8A9A96)); c.drawLine(ox1 + 20, yy, ox0, yy + 15, net(3, 0xFF8A9A96))
        for i in range(0, ox1 + 20, 28):
            c.drawLine(i, top, i, TUONG_SAN - 6, net(6 + 2 * LN_NHO, VN)); c.drawLine(i, top, i, TUONG_SAN - 6, net(6, 0xFF6E7E7A))
        k(c, hcn(70, TUONG_SAN - 120, 34, 46, 6), 0xFFC9A441, LN_NHO)            # ổ khoá
    else:
        k(c, hcn(ox1 - 10, oy0 - 30, 46, TUONG_SAN - oy0 + 30), 0xFF5E6E6A)
        for yy in range(oy0, TUONG_SAN, 34):
            c.drawLine(ox1 - 6, yy, ox1 + 32, yy + 17, net(3, 0xFF8A9A96))
    k(c, hcn(ox0, oy0 - 50, ox1 + 40, 24), 0xFF4A5654, LN_NHO)                    # ray trên
    k(c, hcn(ox1 + 20, TUONG_TOP, 60, TUONG_SAN - TUONG_TOP), 0xFFE3D6BA, LN)    # trụ mặt tiền
    # kệ hàng sát tường sau
    kx0, kx1, kt = 260, 640, 640
    k(c, hcn(kx0, kt, kx1 - kx0, TUONG_SAN - kt), 0xFFCDB99A)
    hh = (TUONG_SAN - kt - 30) / 4
    for j, (kieu, a, b) in enumerate((('chai', 0xFFC8352B, 0xFFF2A23A), ('goi', 0xFFF2C14E, 0xFF3FA65A),
                                       ('lon', 0xFFD8352B, 0xFF3E6FB0), ('goi', 0xFFE0567A, 0xFFF2C14E))):
        yd = kt + (j + 1) * hh
        for i in range(7):
            x = kx0 + 36 + i * 52; col = a if (i // 2) % 2 == 0 else b
            if kieu == 'chai':
                PK._chai(c, x, yd - 4, 32, hh * 0.78, col, 0xFF2A6A3A, 0xFFFDFBF4)
            elif kieu == 'lon':
                PK._lon(c, x, yd - 4, 38, hh * 0.55, col, 0xFFDADADA)
            else:
                PK._goi(c, x, yd - 4, 42, hh * 0.70, col, 0xFFFDFBF4)
        k(c, hcn(kx0 - 6, yd - 4, kx1 - kx0 + 12, 14), 0xFF9AA0A6, LN_NHO)
    for x in (kx0, kx1):
        k(c, hcn(x - 10, kt - 10, 20, TUONG_SAN - kt + 10), 0xFF7A8088, LN_NHO)
    # quầy kính thấp sát tường + móc nón trên tường
    qx0, qx1, qh = 660, 880, 0.62 * HN
    k(c, hcn(qx0, TUONG_SAN + 20 - qh, qx1 - qx0, qh, 4), 0xFFDCEEF2)
    c.drawRect(skia.Rect.MakeLTRB(qx0, TUONG_SAN + 20 - qh, qx1, TUONG_SAN + 46 - qh), to(0xFF8A5A3A))
    c.drawRect(skia.Rect.MakeLTRB(qx0, TUONG_SAN + 20 - qh, qx1, TUONG_SAN + 46 - qh), net(LN_NHO, VN))
    for i in range(4):
        k(c, hcn(qx0 + 20 + i * 50, TUONG_SAN - 130, 38, 110, 4), (0xFFF2C14E, 0xFFE0567A, 0xFF3E7CC4)[i % 3], 1.2)
        k(c, hcn(qx0 + 20 + i * 50, TUONG_SAN + 70 - qh, 38, 80, 4), (0xFF5E9A3E, 0xFFF2A23A)[i % 2], 1.2)


def moc_non(c, co_non=True):
    x, y = MOC_NON
    k(c, hcn(x - 40, y - 30, 80, 22, 4), PK.GO_SANG, LN_NHO)
    c.drawCircle(x, y - 19, 5, to(VN))
    c.drawLine(x, y - 19, x, y, net(4, 0xFF6E767A))
    if co_non:
        PK.non_bao_hiem(c, x, y, 0xFFD8352B, 1, 62)
    # áo mưa của Má treo cạnh (tối: áo mưa ướt treo lại)
    ax = x + 120
    ao = poly([(ax - 20, y - 14), (ax + 25, y - 14), (ax + 44, y + 190), (ax + 12, y + 206), (ax - 10, y + 194), (ax - 38, y + 206)])
    k(c, ao, 0xFF7CC08A, LN_NHO, corner=14)
    c.drawCircle(ax, y - 19, 5, to(VN))


# =================================================================== ② phòng khách
def phong_khach(c, gio, ghe_dau=True):
    global NOC_TIVI
    den_tuyp(c, 1500, 420, sang_den=(gio == 'toi'))
    PK.dong_ho(c, *DONG_HO, r=52)
    # tranh thêu nhỏ trên salon (đồ quen thuộc)
    PK.tranh_theu(c, 1560, 560, 300, 170)
    PK.bo_salon(c, SALON[0], SALON_DAY, SALON[1] - SALON[0])
    top = PK.ke_tivi(c, KE_TIVI_X, TUONG_SAN + 60, KE_TIVI_W)
    PK.tivi(c, top, TIVI_X - 160, 320, 210)
    NOC_TIVI = top - 18 - 210
    PK.cay_chau(c, CAY_X, TUONG_SAN + 70, 300)
    import tap05 as T5
    if ghe_dau:
        T5.ghe_nhua(c, GHE_DAU_X, TUONG_SAN + 90, 1.25, LN_NHO)
    # gạch thông gió trên cao
    PK.bong_gio(c, 1000, 1400, y=TUONG_TOP + 40); PK.bong_gio(c, 2480, 2700, y=TUONG_TOP + 40)


# =================================================================== ③ cầu thang lên gác lửng
def cau_thang(c):
    n = 9
    br = (CT_X1 - CT_X0) / n
    bc = (TUONG_SAN - GAC_Y) / n
    gam = poly([(CT_X0 + 40, TUONG_SAN), (CT_X1, GAC_Y + 60), (CT_X1, TUONG_SAN)])
    c.drawPath(gam, to(0xFFD9CDB2)); bong(c, gam, 0x26)
    rang = skia.Path(); rang.moveTo(CT_X0, TUONG_SAN)
    for i in range(n):
        x0 = CT_X0 + i * br; y0 = TUONG_SAN - i * bc
        rang.lineTo(x0, y0 - bc); rang.lineTo(x0 + br, y0 - bc)
    rang.lineTo(CT_X1, GAC_Y + 70); rang.lineTo(CT_X0 + 60, TUONG_SAN); rang.close()
    k(c, rang, 0xFFE2D6C0)
    for i in range(n):
        x0 = CT_X0 + i * br; y0 = TUONG_SAN - (i + 1) * bc
        k(c, hcn(x0 - 6, y0 - 12, br + 6, 14, 3), 0xFFB0644A, LN_NHO)
    tv = 300
    for i in range(n):
        x0 = CT_X0 + i * br + br / 2; y0 = TUONG_SAN - (i + 1) * bc - 12
        c.drawLine(x0, y0, x0, y0 - tv + 30, net(5 + 2 * LN_NHO, VN)); c.drawLine(x0, y0, x0, y0 - tv + 30, net(5, 0xFF2F5A4A))
    xa, ya = CT_X0 + 20, TUONG_SAN - bc - tv + 8
    xb, yb = CT_X1, ya - (CT_X1 - xa) * bc / br
    c.drawLine(xa, ya, xb, yb, net(14 + 2 * LN, VN)); c.drawLine(xa, ya, xb, yb, net(14, 0xFF8E5A3A))
    k(c, hcn(CT_X0 + 4, TUONG_SAN - tv - 20, 34, tv + 20, 6), 0xFF2F5A4A)
    k(c, oval(CT_X0 + 21, TUONG_SAN - tv - 26, 24, 14), 0xFF8E5A3A, LN_NHO)


def thau_chong(c, x, G, n=3):
    """n thau nhôm chồng nhau (nhìn nghiêng)."""
    for i in range(n):
        y = G - i * 26
        k(c, poly([(x - 92, y - 40), (x + 92, y - 40), (x + 70, y), (x - 70, y)]), 0xFFBFC6CA)
        k(c, oval(x, y - 40, 92, 14), 0xFFD9DEE1, LN_NHO)
        c.drawPath(oval(x, y - 38, 76, 9), to(0xFFA9B1B6))


# =================================================================== ④ bếp + gác lửng
def bep(c, gio, co_long_noi=True):
    x0 = VACH_X1
    # gác lửng: sàn gác + đồ cũ trên gác (bao lúa, thùng giấy) + lan can
    c.drawRect(skia.Rect.MakeLTRB(x0, TUONG_TOP, W, GAC_Y), to(toi(TUONG, 0.86)))
    for i, (gx, gw, gh, col) in enumerate(((3700, 150, 120, 0xFFC9A877), (3880, 120, 160, 0xFFF1E6C8), (4040, 170, 100, 0xFFC9A877), (4240, 90, 140, 0xFF9AA0A6))):
        k(c, hcn(gx, GAC_Y - gh, gw, gh, 6 if i == 1 else 2), col, LN_NHO)
    k(c, hcn(x0 - 10, GAC_Y, W - x0 + 20, 40), 0xFFCFC4AE, LN)
    # tường bếp: ốp gạch men xanh nhạt tới ngang vai
    oy = TUONG_SAN - 560
    c.drawRect(skia.Rect.MakeLTRB(x0, oy, CUA_SAU[0] - 20, TUONG_SAN), to(0xFFCFE6E8))
    for yy in range(int(oy), TUONG_SAN, 70):
        c.drawLine(x0, yy, CUA_SAU[0] - 20, yy, net(2, 0xFFA9C8CC))
    for xx in range(x0, CUA_SAU[0] - 20, 70):
        c.drawLine(xx, oy, xx, TUONG_SAN, net(2, 0xFFA9C8CC))
    c.drawRect(skia.Rect.MakeLTRB(x0, oy, CUA_SAU[0] - 20, TUONG_SAN), net(LN_NHO, VN))
    den_tuyp(c, 3900, GAC_Y + 90, 220, sang_den=(gio == 'toi'))
    # cửa sau gỗ
    cx0, cx1 = CUA_SAU
    k(c, hcn(cx0 - 14, TUONG_SAN - 1.6 * HN - 14, cx1 - cx0 + 28, 1.6 * HN + 14), 0xFF7A5A3A)
    k(c, hcn(cx0, TUONG_SAN - 1.6 * HN, cx1 - cx0, 1.6 * HN), 0xFFA8693E)
    for yy in (TUONG_SAN - 1.6 * HN + 40, TUONG_SAN - 0.8 * HN):
        k(c, hcn(cx0 + 16, yy, cx1 - cx0 - 32, 0.6 * HN, 4), sang(0xFFA8693E, 1.08), LN_NHO)
    k(c, oval(cx0 + 18, TUONG_SAN - 0.8 * HN, 9, 9), 0xFFD9A441, LN_NHO)
    # giá chén trên tường (trên bồn rửa)
    gx, gy = BON_RUA_X, oy + 90
    k(c, hcn(gx - 80, gy + 70, 160, 12, 4), 0xFFB9C0C4, LN_NHO)
    for i in range(5):
        k(c, oval(gx - 56 + i * 28, gy + 46, 12, 32), 0xFFF4F4EE, LN_NHO)
    c.drawLine(gx - 80, gy, gx - 80, gy + 80, net(3, 0xFF8C939A)); c.drawLine(gx + 80, gy, gx + 80, gy + 80, net(3, 0xFF8C939A))
    # bàn bếp xây ốp gạch, mặt đá
    bx0, bx1, bh = 3690, CUA_SAU[0] - 40, 0.56 * HN
    by_day = TUONG_SAN + 40; btop = by_day - bh
    k(c, hcn(bx0, btop, bx1 - bx0, bh), 0xFFDCEBEC)
    for xx in range(bx0, bx1, 60):
        c.drawLine(xx, btop + 30, xx, by_day, net(1.5, 0xFFA9C8CC))
    k(c, hcn(bx0 - 10, btop - 8, bx1 - bx0 + 20, 30, 4), 0xFF8E8A86)
    k(c, hcn(bx0 + 40, btop + 60, 130, bh - 70, 4), 0xFFB9C0C4, LN_NHO)                 # cánh tủ dưới (bình gas sau)
    # bếp ga đôi
    k(c, hcn(BEP_GA_X - 70, btop - 30, 140, 26, 6), 0xFF2E2E34, LN_NHO)
    for dx in (-36, 36):
        k(c, oval(BEP_GA_X + dx, btop - 34, 22, 6), 0xFF4A4A52, LN_NHO)
    # nồi cơm điện + lòng nồi gạo bên cạnh
    noi_com(c, NOI_COM_X, btop - 8)
    if co_long_noi:
        long_noi(c, LONG_NOI_X, btop - 8, gao='sach')
    # bồn rửa inox ngập xoong chảo + vòi
    k(c, hcn(BON_RUA_X - 80, btop - 10, 160, 22, 4), 0xFFB9C0C4, LN_NHO)
    for i, (dx, col) in enumerate(((-40, 0xFF8C939A), (10, 0xFF2E2E34), (44, 0xFFC97A4A))):
        k(c, hcn(BON_RUA_X + dx - 6, btop - 46 - i * 6, 12, 44 + i * 6, 4), col, LN_NHO)      # cán xoong chảo lòi lên
    k(c, oval(BON_RUA_X - 10, btop - 12, 60, 8), 0xFF9CC0D0, LN_NHO)                    # mặt nước
    v = skia.Path(); v.moveTo(BON_RUA_X + 60, btop - 10); v.lineTo(BON_RUA_X + 60, btop - 90); v.quadTo(BON_RUA_X + 60, btop - 110, BON_RUA_X + 30, btop - 104)
    c.drawPath(v, net(10 + 2 * LN_NHO, VN)); c.drawPath(v, net(10, 0xFFC4CCD0))
    # cây lau nhà dựng ngay trong cửa thông
    c.drawLine(CAY_LAU_X, TUONG_SAN + 60, CAY_LAU_X + 40, TUONG_SAN - 420, net(8 + 2 * LN_NHO, VN))
    c.drawLine(CAY_LAU_X, TUONG_SAN + 60, CAY_LAU_X + 40, TUONG_SAN - 420, net(8, 0xFF3E7CC4))
    for i in range(9):
        c.drawLine(CAY_LAU_X - 2, TUONG_SAN + 50, CAY_LAU_X - 40 + i * 10, TUONG_SAN + 100, net(6, 0xFFE9E4D8))


def noi_com(c, x, y_day, s=1.0):
    """nồi cơm điện trắng hoa đỏ, nắp bầu, đèn nấu (đỏ) / giữ ấm (cam)."""
    w, h = 110 * s, 90 * s
    k(c, hcn(x - w / 2, y_day - h, w, h, 18 * s), 0xFFF6F2EA)
    k(c, oval(x, y_day - h, w * 0.55, 22 * s), 0xFFE9E4DA)
    k(c, hcn(x - 16 * s, y_day - h - 34 * s, 32 * s, 14 * s, 6 * s), 0xFF8C939A, LN_NHO)
    for dx in (-24, 0, 24):
        c.drawPath(oval(x + dx * s, y_day - h * 0.55, 8 * s, 8 * s), to(0xFFE0567A))
    k(c, hcn(x - 18 * s, y_day - 24 * s, 36 * s, 14 * s, 4 * s), 0xFF4A4A52, LN_NHO)


def long_noi(c, x, y_day, gao='sach', s=1.0):
    """lòng nồi nhôm (không quai) nhìn nghiêng; gao: 'sach' | 'duc' (nước dột đục + vụn rỉ) | None."""
    w, h = 96 * s, 70 * s
    k(c, poly([(x - w / 2, y_day - h), (x + w / 2, y_day - h), (x + w * 0.44, y_day), (x - w * 0.44, y_day)]), 0xFFC4CCD0)
    k(c, oval(x, y_day - h, w / 2, 12 * s), 0xFFDDE3E6, LN_NHO)
    if gao == 'sach':
        c.drawPath(oval(x, y_day - h + 2 * s, w * 0.42, 8 * s), to(0xFFFBF8EE))
    elif gao == 'duc':
        c.drawPath(oval(x, y_day - h + 2 * s, w * 0.44, 9 * s), to(0xFFB5A27E))
        for dx in (-22, -6, 14, 26):
            c.drawPath(oval(x + dx * s, y_day - h + 2 * s, 4 * s, 2 * s), to(RI_DAM))


def vach_ngan(c):
    """vách ngăn bếp nhìn mặt cắt: dải tường dày + ô cửa thông không cánh (mảnh phía trên = đà cửa)."""
    k(c, hcn(VACH_X0, TUONG_TOP - 10, VACH_X1 - VACH_X0, CUA_BEP_TOP - TUONG_TOP + 10), 0xFFE7DCC4)
    c.drawLine(VACH_X0, CUA_BEP_TOP - 20, VACH_X1, CUA_BEP_TOP - 20, net(LN_NHO, VN))
    # trụ sau (phần vách phía sau ô cửa, sát tường sau)
    k(c, hcn(VACH_X0 + 6, CUA_BEP_TOP, 22, TUONG_SAN - CUA_BEP_TOP + 4), toi(0xFFE7DCC4, 0.9), LN_NHO)


# =================================================================== ráp
def ve(gio='chieu', dot=None, uot=None, non_tren_moc=True, cua=None, xe=True, thau=True, co_long_noi=True, ghe_dau=True):
    """gio 'chieu' (mưa, cửa sắt kéo xuống) | 'toi' (đèn tuýp, cửa mở, 2 vệt ố mới ướt sẫm)."""
    dot = (1, 2, 3) if dot is None else dot
    uot = ((4, 5) if gio == 'toi' else ()) if uot is None else uot
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFFFFFFF)
    tuong(c)
    mai_ton(c, dot, uot)
    tiem(c, gio, cua)
    moc_non(c, non_tren_moc)
    bep(c, gio, co_long_noi)
    san(c)
    phong_khach(c, gio, ghe_dau)
    cau_thang(c)
    if thau:
        thau_chong(c, THAU_X, TUONG_SAN + 70)
    vach_ngan(c)
    if xe:
        xe_wave(c, XE_X, TUONG_SAN + 230, 1.8)
    if gio == 'toi':
        c.drawRect(skia.Rect.MakeWH(W, H), to(0x48203560))
        for x, y, d in ((1500, 420, 300), (3900, GAC_Y + 90, 220)):            # đèn tuýp vẫn sáng + mảng sáng phẳng
            den_tuyp(c, x, y, d, True)
            c.drawPath(poly([(x - d / 2, y + 20), (x + d / 2, y + 20), (x + d * 1.3, TUONG_SAN), (x - d * 1.3, TUONG_SAN)]), to(0x1EFFF1C8))
    else:
        c.drawRect(skia.Rect.MakeWH(W, H), to(0x10506878))                     # chiều mưa: ngả xám lạnh phẳng
    return s


def gioi_han_khung(zoom):
    """(x_min, x_max, y_min, y_max) cho TÂM khung 9:16 ở mức zoom – để khung không lọt ra ngoài bối cảnh."""
    w, h = 1080 / zoom, 1920 / zoom
    return w / 2, W - w / 2, h / 2, H - h / 2


def xuat_thu(out):
    """ảnh duyệt: toàn cảnh có người (thu nhỏ) + 4 khung 9:16 mẫu."""
    from nhan_vat import ve_nv, ve_con_muc
    base = ve('chieu')
    full = skia.Surface(W, H); cf = full.getCanvas(); cf.drawImage(base.makeImageSnapshot(), 0, 0)
    # cột giọt dột D1–D3 + thau (minh hoạ)
    for d in (1, 2, 3):
        x = DOT[d]
        for yy in range(DOT_Y + 40, G_DUNG - 60, 140):
            cf.drawPath(oval(x, yy, 6, 14), to(0xCC9CC8E8))
        k(cf, poly([(x - 70, G_DUNG - 30), (x + 70, G_DUNG - 30), (x + 54, G_DUNG), (x - 54, G_DUNG)]), 0xFFBFC6CA)
        k(cf, oval(x, G_DUNG - 30, 70, 11), 0xFF9CC0D0, LN_NHO)
    ve_con_muc(cf, 1850, SALON_DAY - px('mat_ghe') - 20, 0.7, 4)
    ve_nv(cf, 'ma', 1150, G_DUNG, scale=SCALE_TRONG, L=4, tt={})
    ve_nv(cf, 'bao', 2700, G_DUNG + 40, scale=SCALE_TRONG * 0.93, L=4, tt={})
    fi = full.makeImageSnapshot()
    S = 0.25
    khung = (((2050, 1200, 1.0), 'TOÀN 5 CHỖ DỘT ·1.0'), ((1950, 680, 1.5), 'TILT TRẦN ·1.5'),
             ((800, 1300, 1.4), 'MÓC NÓN ·1.4'), ((3900, 1300, 1.4), 'BẾP ·1.4'))
    gw = 1080 * 0.24
    ow, oh = int(max(W * S + 60, 30 + 4 * (gw + 40))), int(H * S + 120 + 1920 * 0.24 + 80)
    o = skia.Surface(ow, oh); co = o.getCanvas(); co.clear(0xFFFFFFFF)
    co.save(); co.translate(30, 60); co.scale(S, S); co.drawImage(fi, 0, 0)
    for (cx, cy, z), ten in khung:
        x0, x1, y0, y1 = gioi_han_khung(z)
        cx, cy = min(max(cx, x0), x1), min(max(cy, y0), y1)
        w, h = 1080 / z, 1920 / z
        co.drawRect(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), net(10, 0xFFE74C3C))
        chu(co, ten, cx, cy - h / 2 + 70, 56, 0xFFE74C3C)
    co.restore()
    chu(co, 'TẦNG TRỆT NHÀ THANH – bối cảnh to 4320×2160 (chiều mưa) · khung đỏ = 4 khung 9:16 mẫu', 30, 40, 26, 0xFF333333, giua=False)
    for i, ((cx, cy, z), ten) in enumerate(khung):
        x0, x1, y0, y1 = gioi_han_khung(z)
        cx, cy = min(max(cx, x0), x1), min(max(cy, y0), y1)
        w, h = 1080 / z, 1920 / z
        px0, py0 = 30 + i * (gw + 40), H * S + 120
        co.save(); co.translate(px0, py0); co.scale(gw / w, gw / w)
        co.clipRect(skia.Rect.MakeWH(w, h)); co.drawImage(fi, -(cx - w / 2), -(cy - h / 2)); co.restore()
        co.drawRect(skia.Rect.MakeXYWH(px0, py0, gw, 1920 * 0.24), net(2, 0xFF888888))
        chu(co, ten, px0 + gw / 2, py0 - 12, 22, 0xFF333333)
    o.makeImageSnapshot().save(out, skia.kPNG)


def main():
    ve('chieu').makeImageSnapshot().save(os.path.join(DIR, 'tang-tret.png'), skia.kPNG)
    ve('toi').makeImageSnapshot().save(os.path.join(DIR, 'tang-tret-toi.png'), skia.kPNG)
    xuat_thu(os.path.join(DIR, 'tang-tret-thu.png'))
    print('ok', NOC_TIVI)


if __name__ == '__main__':
    main()
