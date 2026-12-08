"""Phim trường TRONG TIỆM tạp hoá nhà Má (chốt 01/12/2026, thay cảnh "trước tiệm" cho các cảnh mua bán).
Theo góp ý người dùng: KHÔNG để quầy/tủ chắn mặt tiền – chừa LỐI ĐI VÀO, khách vô lối đó, đứng trong tiệm nói chuyện.
Ảnh mẫu: docs/mau-tap03/mau-trong_tiem.png (kệ sát tường, dây snack treo kín mép trên cửa, lối đi giữa trống).

Nền 3240×1920 = 3 góc máy 9:16, máy nhìn vào tường hông, LIA NGANG theo người (luật #28):
  GÓC 1 (0–1080)     CỬA RA ĐƯỜNG (TRÁI): ô cửa lớn mở, cửa sắt kéo xếp gom 2 bên, dây snack treo mép trên,
                     thấy vỉa hè + đường + nhà đối diện ngoài kia. Khách đi vô từ đây. Két nước sát chân tường.
  GÓC 2 (1080–2160)  KỆ HÀNG 4 tầng sát tường + thanh treo snack / dây cà phê + TỦ MÁT.
  GÓC 3 (2160–3240)  QUẦY bên hông (tủ kính thấp sát tường) + ghế nhựa Thanh ngồi + bàn thờ Thần Tài góc sàn
                     + cửa rèm hạt vô nhà sau (PHẢI).
Lối đi = cả dải sàn trước tường, không đồ chắn. Người đứng chân y = G_DUNG (trong nhà, SCALE_TRONG).

    python trong_tiem.py → trong-tiem-sang.png / -trua.png / -dem.png (+ trong-tiem-thu.png có người, vạch 3 góc)
"""
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
sys.path.insert(0, DIR)
from nhan_vat import to, net, poly, oval, toi  # noqa: E402
from thuoc import (W, H, TUONG_SAN, G_DUNG, HN, VN, LN, LN_NHO, k, hcn, chu, sang, bong, tuong_hai_mau,  # noqa: E402
                   den_tuyp, px)
from gach import san_gach  # noqa: E402  sàn đã chốt: gạch men trắng vân đá 40×40 (rule-ve-phim-truong.md)
import phong_khach as PK  # noqa: E402

CUA_L, CUA_R, CUA_T = 90, 760, 170            # ô cửa ra đường (góc 1)
KE_L, KE_R, KE_T = 1130, 1790, 330            # kệ hàng
TM_L, TM_R = 1840, 2110                       # tủ mát
QUAY_L, QUAY_R = 2240, 2660                   # quầy kính bên hông
GHE_X = 2770                                  # ghế nhựa Thanh ngồi
THAN_TAI_X = 2950
NHA_SAU_L = 3030                              # cửa rèm hạt vô nhà sau
THANH_TREO_Y = 250                            # thanh treo snack (trên kệ)

TROI = dict(sang=(0xFFF6C9B8, 0xFFFFE7C2), trua=(0xFFBFE0F2, 0xFFFFFBEA), dem=(0xFF1C2742, 0xFF2A3550))


# ------------------------------------------------------------------ góc 1: cửa ra đường
def ngoai_cua(c, gio):
    """khung cảnh ngoài ô cửa: trời, nhà đối diện, vỉa hè, mặt đường (vẽ trước, tường đè lên)."""
    troi, nang = TROI[gio]
    c.drawRect(skia.Rect.MakeLTRB(CUA_L, CUA_T, CUA_R, TUONG_SAN), to(troi))
    # nhà đối diện bên kia đường
    for x0, w, col in ((CUA_L - 20, 260, 0xFFE8D29A), (CUA_L + 240, 240, 0xFFB9D3C0), (CUA_L + 480, 320, 0xFFEBC3B0)):
        cc = col if gio != 'dem' else toi(col, 0.45)
        k(c, hcn(x0, 330, w, 420), cc, LN_NHO)
        for i in range(2):
            k(c, hcn(x0 + 40 + i * (w / 2 - 10), 420, w / 2 - 70, 110, 4), 0xFF8EB4C4 if gio != 'dem' else 0xFFF2D27A, LN_NHO)
        k(c, hcn(x0 + w * 0.3, 620, w * 0.4, 130), toi(cc, 0.8), LN_NHO)
    c.drawRect(skia.Rect.MakeLTRB(CUA_L, 750, CUA_R, 830), to(0xFF77777A if gio != 'dem' else 0xFF3A3A48))   # đường
    for xx in range(CUA_L, CUA_R, 200):
        c.drawRect(skia.Rect.MakeLTRB(xx, 786, xx + 110, 796), to(0xFFE9E6DC))
    c.drawRect(skia.Rect.MakeLTRB(CUA_L, 830, CUA_R, TUONG_SAN), to(0xFFD9C9A8 if gio != 'dem' else 0xFF4A4658))  # vỉa hè trước tiệm
    for yy in range(850, TUONG_SAN, 40):
        c.drawLine(CUA_L, yy, CUA_R, yy, net(LN_NHO, 0x40000000))
    # cột điện bên kia đường
    k(c, hcn(CUA_R - 110, 260, 26, 500), 0xFFB8B2A6, LN_NHO)


def cua_ra_duong(c):
    """khung cửa + cửa sắt kéo xếp gom 2 bên + ray + dây snack treo kín mép trên cửa + bậc cửa."""
    for x0, x1 in ((CUA_L - 50, CUA_L + 10), (CUA_R - 10, CUA_R + 50)):
        k(c, hcn(x0, CUA_T, x1 - x0, TUONG_SAN - CUA_T), 0xFF5E6E6A)
        for i in range(0, TUONG_SAN - CUA_T, 34):
            c.drawLine(x0 + 4, CUA_T + i, x1 - 4, CUA_T + i + 17, net(3, 0xFF8A9A96))
            c.drawLine(x1 - 4, CUA_T + i, x0 + 4, CUA_T + i + 17, net(3, 0xFF8A9A96))
    k(c, hcn(CUA_L - 60, CUA_T - 22, CUA_R - CUA_L + 120, 24), 0xFF4A5654, LN_NHO)            # ray trên
    # dây snack treo kín mép trên cửa (đặc trưng tạp hoá)
    cols = (0xFFF2A23A, 0xFF3FA65A, 0xFFE0567A, 0xFF3E7CC4, 0xFFF2C14E)
    c.drawLine(CUA_L + 10, CUA_T + 10, CUA_R - 10, CUA_T + 10, net(4, 0xFF6A6A6A))
    for i in range(14):
        x = CUA_L + 40 + i * 47
        for j in range(3 - (i % 2)):
            y = CUA_T + 22 + j * 64
            k(c, hcn(x - 19, y, 38, 58, 5), cols[(i + j) % 5], LN_NHO)
            c.drawPath(oval(x, y + 32, 10, 12), to(0xFFFBE7B0))
    k(c, hcn(CUA_L - 60, TUONG_SAN - 18, CUA_R - CUA_L + 120, 24), 0xFF9A8E7C, LN_NHO)        # bậc cửa
    # két nước ngọt sát chân tường cạnh cửa (KHÔNG chắn lối)
    for j in range(3):
        k(c, hcn(820, TUONG_SAN - 70 - j * 70, 150, 70, 4), 0xFFC8352B, LN_NHO)
        for i in range(4):
            c.drawPath(oval(842 + i * 36, TUONG_SAN - 66 - j * 70, 11, 8), to(0xFF2A2A2E))
    k(c, hcn(985, TUONG_SAN - 150, 80, 150, 10), 0xFFF1E6C8, LN_NHO)                          # bao gạo
    chu(c, 'GẠO', 1025, TUONG_SAN - 60, 26, 0xFF6B4A3A)


# ------------------------------------------------------------------ góc 2: kệ + tủ mát
def ke_hang(c):
    k(c, hcn(KE_L, KE_T, KE_R - KE_L, TUONG_SAN - KE_T), 0xFFCDB99A)
    tang = [('goi', 0xFFF2C14E, 0xFFE8963A), ('chai', 0xFFC8352B, 0xFFF4F4EE), ('lon', 0xFFD8352B, 0xFF3E6FB0),
            ('goi', 0xFF5E9A3E, 0xFFF2C14E)]
    hh = (TUONG_SAN - KE_T - 40) / 4
    for j, (kieu, a, b) in enumerate(tang):
        yd = KE_T + (j + 1) * hh
        for i in range(12):
            x = KE_L + 40 + i * 52
            col = a if (i // 3) % 2 == 0 else b
            if kieu == 'chai':
                PK._chai(c, x, yd - 4, 34, hh * 0.78, col, 0xFF2A6A3A, 0xFFFDFBF4)
            elif kieu == 'lon':
                PK._lon(c, x, yd - 4, 40, hh * 0.55, col, 0xFFDADADA)
            else:
                PK._goi(c, x, yd - 4, 44, hh * 0.70, col, 0xFFFDFBF4)
        k(c, hcn(KE_L - 6, yd - 4, KE_R - KE_L + 12, 14), 0xFF9AA0A6, LN_NHO)                # mâm kệ
    for x in (KE_L, KE_R):
        k(c, hcn(x - 10, KE_T - 10, 20, TUONG_SAN - KE_T + 10), 0xFF7A8088, LN_NHO)


DAY_SNACK_X = (1500, 1630)                    # 2 dây snack treo DỌC từ trần, đầu dưới ngang tầm với của Thanh
DAY_SNACK_Y0, DAY_SNACK_DY, DAY_SNACK_N = 520, 82, 5   # tâm bịch trên cùng, khoảng cách, số bịch / dây
DAY_CA_PHE_X = 1290


def vi_tri_ho(i):
    """tâm chỗ hở của bịch bị lấy (bịch dưới cùng của dây i % 2)."""
    return DAY_SNACK_X[i % 2], DAY_SNACK_Y0 + (DAY_SNACK_N - 1) * DAY_SNACK_DY


def thanh_treo(c, ho=(), ca_phe=5):
    """dây snack + dây cà phê treo dọc từ trần xuống trước kệ (với tới được).
    ho = bịch đã bị lấy: mỗi phần tử gỡ 1 bịch DƯỚI CÙNG của dây (i % 2)."""
    import tap03 as d3
    mat = [0, 0]
    for i in ho:
        mat[i % 2] += 1
    y_cuoi = DAY_SNACK_Y0 + (DAY_SNACK_N - 1) * DAY_SNACK_DY
    for j, x in enumerate(DAY_SNACK_X):
        c.drawLine(x, 0, x, y_cuoi - 30, net(3, 0xFF8A6A4A))
        for m in range(mat[j]):
            k(c, hcn(x - 7, y_cuoi - m * DAY_SNACK_DY - 40, 14, 10), 0xFF9A9A9A, 1.2)       # kẹp trống
        for i in range(DAY_SNACK_N - mat[j]):
            d3.bich_snack(c, x, DAY_SNACK_Y0 + i * DAY_SNACK_DY, s=0.52, L=2.5, mau=(0xFFF2A23A, 0xFF3FA65A)[j])
    if ca_phe:
        c.drawLine(DAY_CA_PHE_X, 0, DAY_CA_PHE_X, 520, net(3, 0xFF8A6A4A))
        d3.day_ca_phe(c, DAY_CA_PHE_X, 520, n=ca_phe, s=0.48, L=2.5)



def tu_mat(c):
    h = px('tu_lanh')
    k(c, hcn(TM_L, TUONG_SAN - h, TM_R - TM_L, h, 10), 0xFFD8352B)
    k(c, hcn(TM_L + 18, TUONG_SAN - h + 70, TM_R - TM_L - 36, h - 110, 4), 0xFFDCEEF2, LN_NHO)
    for j in range(4):
        yy = TUONG_SAN - h + 70 + (j + 1) * (h - 110) / 4
        c.drawLine(TM_L + 18, yy, TM_R - 18, yy, net(3, 0xFF9AA0A6))
        for i in range(6):
            if j == 2:     # tầng nước suối: chai trong nắp xanh
                k(c, hcn(TM_L + 30 + i * 37, yy - 66, 26, 62, 6), 0xFFEAF4FA, 1.2)
                c.drawRect(skia.Rect.MakeXYWH(TM_L + 30 + i * 37, yy - 40, 26, 12), to(0xFF2C6CB5))
                k(c, hcn(TM_L + 35 + i * 37, yy - 74, 16, 10, 2), 0xFF2C6CB5, 1)
            else:
                k(c, hcn(TM_L + 30 + i * 37, yy - 62, 26, 58, 6), (0xFFC8352B, 0xFF2F5A9A, 0, 0xFFF2C14E)[j], 1.2)
    chu(c, 'MÁT LẠNH', (TM_L + TM_R) / 2, TUONG_SAN - h + 50, 32, 0xFFFDF8EC)


# ------------------------------------------------------------------ góc 3: quầy bên hông, thần tài, nhà sau
def quay_kinh(c):
    """tủ kính thấp sát tường (quầy thu ngân) – đồ trên mặt quầy để storyboard/video vẽ riêng."""
    h = 0.62 * HN
    k(c, hcn(QUAY_L, TUONG_SAN - h, QUAY_R - QUAY_L, h, 4), 0xFFDCEEF2)
    c.drawRect(skia.Rect.MakeLTRB(QUAY_L, TUONG_SAN - h, QUAY_R, TUONG_SAN - h + 26), to(0xFF8A5A3A))
    c.drawRect(skia.Rect.MakeLTRB(QUAY_L, TUONG_SAN - h, QUAY_R, TUONG_SAN - h + 26), net(LN_NHO, VN))
    for i in range(7):
        k(c, hcn(QUAY_L + 24 + i * 56, TUONG_SAN - 150, 42, 120, 4), (0xFFF2C14E, 0xFFE0567A, 0xFF3E7CC4)[i % 3], 1.2)
    for i in range(7):
        k(c, hcn(QUAY_L + 24 + i * 56, TUONG_SAN - h + 60, 42, 90, 4), (0xFF5E9A3E, 0xFFF2A23A)[i % 2], 1.2)
    c.drawRect(skia.Rect.MakeLTRB(QUAY_L, TUONG_SAN - 22, QUAY_R, TUONG_SAN), to(0xFF8A5A3A))
    # bảng giá viết tay trên tường
    k(c, hcn(QUAY_L + 60, 320, 300, 200, 4), 0xFF2E4A3A)
    chu(c, 'BẢNG GIÁ', QUAY_L + 210, 370, 34, 0xFFF2C14E)
    for i, s in enumerate(('Nước suối 5k', 'Cà phê 15k', 'Bánh snack 12k')):
        chu(c, s, QUAY_L + 210, 420 + i * 36, 26, 0xFFFDF8EC, dam=False)


def ghe_thanh(c):
    from dam_gio import ghe_nhua
    ghe_nhua(c, GHE_X, G_DUNG - 30, s=1.0, mau=0xFF3E7CC4, quay=-1)


def nha_sau(c):
    k(c, hcn(NHA_SAU_L, 200, 3240 - NHA_SAU_L + 20, TUONG_SAN - 200), 0xFF6B5A48)
    c.drawRect(skia.Rect.MakeLTRB(NHA_SAU_L + 14, 214, 3240, TUONG_SAN), to(0xFF3A2E26))
    for i in range(11):                                           # rèm hạt
        x = NHA_SAU_L + 30 + i * 20
        for y in range(226, TUONG_SAN - 30, 26):
            c.drawPath(oval(x, y, 6, 9), to((0xFFE0567A, 0xFFF2C14E, 0xFF5E9A3E)[(i + y // 26) % 3]))


def ve(gio='sang'):
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFFFFFFF)
    ngoai_cua(c, gio)
    tr = skia.Path(); tr.addRect(skia.Rect.MakeWH(W, TUONG_SAN))
    lo = skia.Path(); lo.addRect(skia.Rect.MakeLTRB(CUA_L, CUA_T, CUA_R, TUONG_SAN))
    c.save(); c.clipPath(lo, skia.ClipOp.kDifference, True)
    tuong_hai_mau(c, tren=0xFFEEE2C4, chan=0xFF9CC2B4)
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(CUA_L, CUA_T, CUA_R, TUONG_SAN), net(LN, VN))
    san_gach(c, 'men_trang')
    cua_ra_duong(c)
    ke_hang(c); tu_mat(c)
    quay_kinh(c); nha_sau(c)
    PK.ban_tho_than_tai(c, THAN_TAI_X, TUONG_SAN + 40)
    for x in (540, 1620, 2700):
        den_tuyp(c, x)
    # ánh sáng phẳng theo giờ (luật: mảng sáng cắt cạnh, không gradient)
    if gio == 'sang':      # nắng sớm xiên vô cửa → vệt sáng hồng cam trên sàn
        c.drawPath(poly([(CUA_L, TUONG_SAN), (CUA_R, TUONG_SAN), (CUA_R + 420, H), (CUA_L + 300, H)]), to(0x30FFC59A))
        c.drawRect(skia.Rect.MakeWH(W, H), to(0x14FF9A8A))
    elif gio == 'trua':    # trưa: cửa chói, vệt nắng trắng ngắn
        c.drawPath(poly([(CUA_L, TUONG_SAN), (CUA_R, TUONG_SAN), (CUA_R + 120, TUONG_SAN + 260), (CUA_L + 80, TUONG_SAN + 260)]), to(0x40FFF6D0))
    elif gio == 'dem':     # đêm: tối phẳng, 1 bóng đèn quầy rọi xuống góc 3
        c.drawRect(skia.Rect.MakeWH(W, H), to(0xA0142038))
        c.drawPath(poly([(QUAY_L + 160, 120), (QUAY_L + 260, 120), (QUAY_R + 140, H), (QUAY_L - 120, H)]), to(0x40FFE9A0))
    return s


def main():
    for gio in ('sang', 'trua', 'dem'):
        ve(gio).makeImageSnapshot().save(os.path.join(DIR, f'trong-tiem-{gio}.png'), skia.kPNG)
    # bản xem thử có người + vạch 3 góc
    from nhan_vat import ve_nv
    from thuoc import SCALE_TRONG, xuat_thu
    s = ve('sang')

    def nguoi(c):
        ghe_thanh(c)
        ve_nv(c, 'bao', GHE_X, G_DUNG, scale=SCALE_TRONG * 0.93, L=4, tt=dict(cam_dt=False, tay_kieu='buong'))
        ve_nv(c, 'sau', 450, G_DUNG + 20, scale=SCALE_TRONG, L=4, tt=dict(tay_kieu='buong'))
        ve_nv(c, 'ma', 1500, G_DUNG, scale=SCALE_TRONG, L=4, tt={})
    xuat_thu(s, nguoi, os.path.join(DIR, 'trong-tiem-thu.png'), nhan=('GÓC 1 · CỬA RA ĐƯỜNG', 'GÓC 2 · KỆ + TỦ MÁT', 'GÓC 3 · QUẦY + NHÀ SAU'))
    print(os.path.join(DIR, 'trong-tiem-thu.png'))


if __name__ == '__main__':
    main()
