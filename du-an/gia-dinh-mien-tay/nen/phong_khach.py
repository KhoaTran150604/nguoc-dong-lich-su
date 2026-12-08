"""PHIM TRƯỜNG 1 – PHÒNG KHÁCH NHÀ BẢO (nhà ống 1 trệt 1 lầu, thị trấn Cần Thơ, mặt tiền là tiệm tạp hoá Má).
Máy quay nhìn vào TƯỜNG HÔNG nhà ống: TRÁI = phía tiệm (ra đường), PHẢI = phía nhà sau / cầu thang lên lầu.
Tỉ lệ theo thuoc.py (người lớn 28% khung, chân NV y=1330, đáy 24% để trống).

    GÓC 1 (x 0–1080)     hiên trong sau cửa tiệm: ô cửa thông ra tiệm, Thần Tài – Ông Địa, lịch bloc, móc nón bảo hiểm
                         + áo mưa, kệ dép, chổi lông gà. NGÀY: võng xếp giăng. ĐÊM: 2 xe máy dắt vô đậu, võng gấp dựng tường.
    GÓC 2 (x 1080–2160)  gian thờ: tủ thờ gia tiên + hoành phi, ảnh cưới, giấy khen, quạt đứng, cây kim tiền
    GÓC 3 (x 2160–3240)  sinh hoạt: bộ salon gỗ + bàn trà quay ra máy (TIVI ở bức tường thứ 4), tủ kính ly chén + modem,
                         tranh thêu, cầu thang lên lầu, gầm thang để cặp sách/banh (salon, bàn trà, quạt treo, công tắc đã bỏ 29/11)
    (TỦ LẠNH không để phòng khách – để ở phim trường bếp; hàm tu_lanh() giữ lại để dùng bên đó)

    ve_phong_khach(c, gio='trua'|'chieu'|'dem', lop={'vong'} | {'xe'} | ...)
    python phong_khach.py → phong-khach(.png|-dem.png) + -thu.png (3 góc có người + vạch chuẩn) + -dem-thu.png
"""
import math
import os
import random
import skia
from thuoc import (W, H, TUONG_SAN, G_DUNG, HN, SCALE_TRONG, L_NV, VN, LN, LN_NHO, DIR,
                   k, hcn, chu, khoi_hop, sang, bong, bong_chan, phu_gio, tuong_hai_mau, san_gach_bong,
                   den_tuyp, xuat_thu, px)
from nhan_vat import to, net, poly, oval, toi, ve_nv
from gach import san_gach

GO = 0xFF7A3E26          # gỗ nâu đỏ (tủ thờ, salon)
GO_SANG = 0xFF9A5636
GO_SALON = 0xFFB07444      # gỗ tràm vàng mật – khác màu tủ thờ để 2 khối không dính
DO_THO = 0xFFB8352B
VANG = 0xFFD9A441


# =================================================================== chi tiết nhỏ dùng lại
def den_do(c, x, y, r=16):
    """bóng đèn thờ đỏ hình búp sen."""
    p = skia.Path(); p.moveTo(x, y - r * 1.6)
    p.quadTo(x + r * 1.1, y - r * 0.3, x, y + r * 0.4); p.quadTo(x - r * 1.1, y - r * 0.3, x, y - r * 1.6); p.close()
    k(c, p, 0xFFE8463A, LN_NHO)
    c.drawPath(oval(x - r * 0.25, y - r * 0.6, r * 0.18, r * 0.4), to(0xFFFFB3A6))
    k(c, hcn(x - r * 0.5, y + r * 0.35, r, r * 0.5, 3), VANG, LN_NHO)


def nhang(c, x, y, cao=70, so=3):
    for i in range(so):
        dx = (i - (so - 1) / 2) * 7
        c.drawLine(x + dx, y, x + dx * 1.6, y - cao, net(2.4, 0xFFB5523A))
        c.drawCircle(x + dx * 1.6, y - cao, 3.2, to(0xFFFF6A3A))


def ve_quat(c, x, y_day, cao):
    """quạt đứng: chân tròn, cần, lồng quạt + cánh."""
    r = cao * 0.19
    cy = y_day - cao + r
    c.drawLine(x, y_day - 10, x, cy + r * 0.6, net(10 + 2 * LN, VN)); c.drawLine(x, y_day - 10, x, cy + r * 0.6, net(10, 0xFFC4CACC))
    k(c, oval(x, y_day - 8, cao * 0.17, cao * 0.045), 0xFF6FA3C8)
    k(c, hcn(x - 16, cy + r * 0.55, 32, 34, 8), 0xFF6FA3C8, LN_NHO)          # hộp nút
    for i in range(3):
        c.drawCircle(x - 8 + i * 8, cy + r * 0.55 + 22, 3, to(0xFFEFEFEF))
    k(c, oval(x, cy, r, r), 0xFFE6ECEE)
    for a in range(3):
        an = math.radians(a * 120 + 25)
        k(c, oval(x + math.cos(an) * r * 0.48, cy + math.sin(an) * r * 0.48, r * 0.40, r * 0.24), 0xFF6FA3C8, LN_NHO)
    c.drawCircle(x, cy, r * 0.17, to(0xFF2E2B2A))
    for g in range(-5, 6):
        hx = g * r / 5.5
        hh = math.sqrt(max(0, r * r - hx * hx))
        c.drawLine(x + hx, cy - hh, x + hx, cy + hh, net(1.4, 0xFF98A2A6))
    c.drawPath(oval(x, cy, r, r), net(LN, VN))


# =================================================================== GÓC 1 – giáp tiệm
CUA_X0, CUA_X1, CUA_TOP = 90, 490, 150


def _chai(c, x, y_day, w, h, nuoc, nap, nhan, nhan2=None, co=0.30):
    """chai đứng trên kệ: thân (màu nước), cổ thu nhỏ, nắp, băng nhãn (+ sọc nhãn phụ)."""
    co_h = h * co
    than = skia.Path(); than.moveTo(x, y_day); than.lineTo(x, y_day - h + co_h + 6)
    than.quadTo(x, y_day - h + co_h - 4, x + w * 0.32, y_day - h + co_h - 14); than.lineTo(x + w * 0.32, y_day - h + 10)
    than.lineTo(x + w * 0.68, y_day - h + 10); than.lineTo(x + w * 0.68, y_day - h + co_h - 14)
    than.quadTo(x + w, y_day - h + co_h - 4, x + w, y_day - h + co_h + 6); than.lineTo(x + w, y_day); than.close()
    k(c, than, nuoc, LN_NHO)
    k(c, hcn(x + w * 0.28, y_day - h, w * 0.44, 12, 3), nap, LN_NHO)
    ny = y_day - h * 0.55
    k(c, hcn(x + 1, ny, w - 2, h * 0.30, 2), nhan, LN_NHO)
    if nhan2:
        c.drawRect(skia.Rect.MakeXYWH(x + 2, ny + h * 0.11, w - 4, h * 0.08), to(nhan2))
    c.drawLine(x + w * 0.22, y_day - h * 0.62, x + w * 0.22, y_day - 6, net(2, 0x40FFFFFF))


def _goi(c, x, y_day, w, h, nen, bang, dau=None, hinh=None):
    """gói (bột ngọt / bột nêm / snack): thân gối phồng, mép răng cưa trên dưới."""
    p = skia.Path(); p.moveTo(x + 3, y_day - h + 8); p.quadTo(x + w / 2, y_day - h + 2, x + w - 3, y_day - h + 8)
    p.quadTo(x + w + 4, y_day - h / 2, x + w - 3, y_day - 4); p.quadTo(x + w / 2, y_day + 1, x + 3, y_day - 4)
    p.quadTo(x - 4, y_day - h / 2, x + 3, y_day - h + 8); p.close()
    k(c, p, nen, LN_NHO)
    c.save(); c.clipPath(p, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(x, y_day - h * 0.62, w, h * 0.22), to(bang))
    if dau:
        c.drawRect(skia.Rect.MakeXYWH(x, y_day - h, w, h * 0.20), to(dau))
    c.restore()
    if hinh:
        c.drawCircle(x + w / 2, y_day - h * 0.28, w * 0.17, to(hinh)); c.drawCircle(x + w / 2, y_day - h * 0.28, w * 0.17, net(1.4, VN))
    for xx in range(int(x + 4), int(x + w - 2), 6):                         # răng cưa mép
        c.drawLine(xx, y_day - h + 5, xx + 3, y_day - h + 10, net(1.2, toi(nen, 0.7)))


def _lon(c, x, y_day, w, h, than, vien, hoa=None, kieu=''):
    k(c, hcn(x, y_day - h, w, h, 4), than, LN_NHO)
    k(c, hcn(x + 1, y_day - h - 4, w - 2, 7, 3), 0xFFC9CDD0, 1.4)
    if kieu == 'coca':                                                    # dải sóng trắng
        p = skia.Path(); p.moveTo(x, y_day - h * 0.45); p.quadTo(x + w / 2, y_day - h * 0.70, x + w, y_day - h * 0.50)
        c.drawPath(p, net(3.2, 0xFFFFFFFF))
    elif kieu == 'pepsi':                                                 # vòng tròn đỏ-trắng-xanh
        cx, cy, r = x + w / 2, y_day - h * 0.5, w * 0.30
        c.drawCircle(cx, cy, r, to(0xFFFFFFFF)); c.drawArc(skia.Rect.MakeXYWH(cx - r, cy - r, 2 * r, 2 * r), 180, 180, True, to(0xFFE32934))
        c.drawPath(skia.Path().addRect(skia.Rect.MakeXYWH(cx - r, cy - 1.5, 2 * r, 3)), to(0xFFFFFFFF))
    elif kieu == '7up':                                                   # chấm đỏ
        c.drawCircle(x + w / 2, y_day - h * 0.42, w * 0.22, to(0xFFE32934))
        c.drawRect(skia.Rect.MakeXYWH(x + 3, y_day - h * 0.78, w - 6, 4), to(0xFFFFFFFF))
    if vien:
        c.drawRect(skia.Rect.MakeXYWH(x + 1, y_day - 8, w - 2, 4), to(vien))


def tiem_qua_cua(c):
    """nhìn qua ô cửa thấy tiệm tạp hoá của Má: kệ 4 tầng xếp theo loại (mô phỏng màu bao bì hàng quen ở VN):
       1) dầu ăn – nước tương – nước mắm   2) bột ngọt – bột nêm   3) nước ngọt theo nhóm 3 lon   4) snack."""
    c.save(); c.clipRect(skia.Rect.MakeLTRB(CUA_X0, CUA_TOP, CUA_X1, TUONG_SAN))
    c.drawRect(skia.Rect.MakeLTRB(CUA_X0, CUA_TOP, CUA_X1, TUONG_SAN), to(0xFFF7EDD5))
    c.drawRect(skia.Rect.MakeLTRB(CUA_X0, 880, CUA_X1, TUONG_SAN), to(0xFFEFE5CF))
    for x in range(CUA_X0, CUA_X1, 70):
        c.drawLine(x, 880, x - 30, TUONG_SAN, net(1.5, 0xFFDCCFB4))
    c.drawLine(CUA_X0, 880, CUA_X1, 880, net(LN_NHO, VN))
    k(c, hcn(CUA_X0 + 6, 170, 14, 700), 0xFF8C939A, LN_NHO)                 # cột kệ sắt
    K1, K2, K3, K4 = 310, 460, 600, 760                                     # mặt 4 tầng kệ
    x = CUA_X0 + 26
    # ---- tầng 1: dầu ăn (vàng, nhãn đỏ-vàng / nhãn xanh) – nước tương (nâu đen, nắp đỏ, nhãn đỏ) – nước mắm (đỏ hổ phách, nhãn đỏ cá vàng)
    for _ in range(2):
        _chai(c, x, K1, 34, 112, 0xFFF2C14E, 0xFFD8352B, 0xFFC8352B, 0xFFF6D25A); x += 37
    _chai(c, x, K1, 34, 112, 0xFFF6E08A, 0xFF3E8A3A, 0xFF4E9A3A, 0xFFFFFFFF); x += 44
    for _ in range(2):
        _chai(c, x, K1, 24, 104, 0xFF3A2218, 0xFFD8352B, 0xFFD8352B, 0xFFF2C14E, co=0.38); x += 27
    _chai(c, x, K1, 26, 98, 0xFF3A2218, 0xFFF2C14E, 0xFFF2C14E, 0xFFC8352B, co=0.38); x += 36
    for _ in range(2):
        _chai(c, x, K1, 26, 112, 0xFFB8452A, 0xFFD8352B, 0xFFC8352B, None, co=0.40)
        k(c, oval(x + 13, K1 - 38, 8, 4), 0xFFF2C14E, 1.2); x += 29
    # ---- tầng 2: bột ngọt (bao trắng, chén đỏ, băng xanh dương) – bột nêm (xanh lá-vàng) – bột nêm (trắng, băng cam đỏ)
    x = CUA_X0 + 26
    for _ in range(2):
        _goi(c, x, K2, 44, 74, 0xFFF6F6F2, 0xFF2E5FAE, None, 0xFFD8352B); x += 47
    x += 6
    for _ in range(2):
        _goi(c, x, K2, 46, 82, 0xFF2E8A3E, 0xFFF2C14E, 0xFF1F6A2E, 0xFFE8562A); x += 49
    x += 6
    for _ in range(2):
        _goi(c, x, K2, 44, 78, 0xFFF6F2EA, 0xFFE8562A, 0xFF2E5FAE, 0xFFF2C14E); x += 47
    # ---- tầng 3: nước ngọt – mỗi loại 3 cái đứng chung: coca (đỏ) → pepsi (xanh dương) → sting (chai đỏ nhãn vàng) → 7up (xanh lá)
    x = CUA_X0 + 26
    for i in range(3):
        _lon(c, x, K3, 22, 44, 0xFFD9232D, None, kieu='coca'); x += 24
    x += 8
    for i in range(3):
        _lon(c, x, K3, 22, 44, 0xFF1D4FA0, 0xFF0E2E6A, kieu='pepsi'); x += 24
    x += 8
    for i in range(3):
        _chai(c, x, K3, 22, 62, 0xFFC8102E, 0xFFC8102E, 0xFFF2C14E, 0xFFC8102E, co=0.34); x += 24
    x += 8
    for i in range(3):
        _lon(c, x, K3, 22, 44, 0xFF2E9A48, None, kieu='7up'); x += 24
    # ---- tầng 4: snack gói phồng (cam-đỏ / vàng-đỏ / vàng băng đỏ)
    x = CUA_X0 + 26
    for nen, bang, dau in ((0xFFF08A24, 0xFFD8352B, 0xFF2E5FAE), (0xFFF08A24, 0xFFD8352B, 0xFF2E5FAE),
                           (0xFFF6D23A, 0xFFE8562A, 0xFFD8352B), (0xFFF6D23A, 0xFFE8562A, 0xFFD8352B),
                           (0xFFF7C731, 0xFFC8102E, None), (0xFFF7C731, 0xFFC8102E, None)):
        _goi(c, x, K4, 46, 92, nen, bang, dau); x += 49
    for ky in (K1, K2, K3, K4):
        k(c, hcn(CUA_X0, ky, CUA_X1 - CUA_X0, 12), 0xFF8C939A, LN_NHO)
    # két nước ngọt + thùng đá xốp dưới sàn tiệm
    k(c, hcn(CUA_X0 + 30, 900, 120, 80, 4), 0xFFC8352B, LN_NHO)
    for i in range(4):
        k(c, hcn(CUA_X0 + 40 + i * 27, 866, 18, 40, 6), 0xFF5E3A22, LN_NHO)
    k(c, hcn(CUA_X1 - 160, 880, 140, 110, 6), 0xFFF8F8F4, LN_NHO)
    k(c, hcn(CUA_X1 - 168, 866, 156, 22, 6), 0xFF4A90C8, LN_NHO)
    c.restore()
    # khung cửa gỗ + rèm vải hoa vén gọn sát mép phải (không che kệ hàng)
    for r in ((CUA_X0 - 30, CUA_TOP - 30, 30, TUONG_SAN - CUA_TOP + 30), (CUA_X1, CUA_TOP - 30, 30, TUONG_SAN - CUA_TOP + 30),
              (CUA_X0 - 30, CUA_TOP - 30, CUA_X1 - CUA_X0 + 60, 30)):
        k(c, hcn(*r), GO_SANG)
    c.drawLine(CUA_X0 - 10, CUA_TOP + 12, CUA_X1 + 10, CUA_TOP + 12, net(6, 0xFF8C939A))
    rem = poly([(CUA_X1 - 60, CUA_TOP + 12), (CUA_X1 + 6, CUA_TOP + 12), (CUA_X1 + 4, 900), (CUA_X1 - 24, 900), (CUA_X1 - 34, 560)])
    k(c, rem, 0xFFD9806E, LN_NHO, corner=20)
    c.save(); c.clipPath(rem, doAntiAlias=True)
    for i in range(14):
        c.drawCircle(CUA_X1 - 44 + (i % 2) * 30, CUA_TOP + 50 + i * 60, 8, to(0xFFF6E7C8))
    c.restore()
    c.drawLine(CUA_X1 - 32, 640, CUA_X1 + 6, 630, net(5, 0xFFF2C14E))     # dây buộc rèm


def ban_tho_than_tai(c, x=520, y_day=1052):
    """khám Thần Tài – Ông Địa đặt sát đất, quay ra cửa (nếp nhà buôn bán miền Nam)."""
    w = 220
    bong(c, poly([(x - 6, y_day), (x + w + 6, y_day), (x + w + 40, y_day + 30), (x + 20, y_day + 30)]))
    khoi_hop(c, x, y_day, w, 54, 16, 0xFF8E3B2E)                        # bục gỗ
    k(c, hcn(x + 10, y_day - 54 - 200, w - 20, 200, 4), DO_THO)          # thân khám
    k(c, hcn(x + 30, y_day - 54 - 180, w - 60, 150, 4), 0xFF6E1F1A)      # lòng khám
    c.drawPath(hcn(x + 36, y_day - 54 - 174, w - 72, 138, 4), net(3, VANG))
    mai = skia.Path(); top = y_day - 54 - 200
    mai.moveTo(x - 14, top + 6); mai.quadTo(x + 10, top - 8, x + 30, top - 40); mai.lineTo(x + w - 30, top - 40)
    mai.quadTo(x + w - 10, top - 8, x + w + 14, top + 6); mai.close()
    k(c, mai, 0xFFC9452F)
    c.drawLine(x + 30, top - 30, x + w - 30, top - 30, net(4, VANG))
    chu(c, 'TÀI LỘC', x + w / 2, top - 6, 22, 0xFFF2C14E)
    # 2 ông: Thần Tài (áo đỏ, mũ đen) – Ông Địa (bụng phệ, cười)
    gy = y_day - 54 - 36
    k(c, poly([(x + 52, gy), (x + 98, gy), (x + 92, gy - 60), (x + 58, gy - 60)]), 0xFFD84B3A, LN_NHO, corner=10)
    k(c, oval(x + 75, gy - 76, 18, 20), 0xFFEBC29A, LN_NHO)
    k(c, hcn(x + 56, gy - 104, 38, 16, 4), 0xFF2A2A2A, LN_NHO)
    k(c, oval(x + 146, gy - 30, 34, 32), 0xFFEFE2C8, LN_NHO)
    k(c, oval(x + 146, gy - 78, 22, 22), 0xFFEBC29A, LN_NHO)
    c.drawArc(skia.Rect.MakeXYWH(x + 134, gy - 80, 24, 14), 10, 160, False, net(2, VN))
    k(c, oval(x + 176, gy - 40, 16, 10), 0xFFF2C14E, LN_NHO)             # quạt Ông Địa
    # bàn cúng nhỏ phía trước: lư, 2 đèn đỏ, dĩa cam, ly nước
    ly = y_day - 54
    k(c, hcn(x + 92, ly - 26, 36, 26, 6), VANG, LN_NHO); nhang(c, x + 110, ly - 26, 50)
    den_do(c, x + 30, ly - 14, 11); den_do(c, x + w - 30, ly - 14, 11)
    k(c, oval(x + 160, ly - 6, 26, 6), 0xFFE9E4D8, LN_NHO)
    for dx in (-10, 8, 0):
        k(c, oval(x + 160 + dx, ly - 18 - (dx == 0) * 12, 10, 10), 0xFFF08A24, LN_NHO)
    k(c, hcn(x + 54, ly - 28, 16, 26, 3), 0xFFEAF4F6, LN_NHO)


def lich_bloc(c, x=560, y=330, ngay='29', thu='CHỦ NHẬT'):
    w = 170
    k(c, hcn(x, y, w, 150, 4), 0xFF8FC7E2)                               # tranh quê: trời, ruộng, đường
    c.drawRect(skia.Rect.MakeXYWH(x, y + 92, w, 58), to(0xFF7DB45A))
    c.drawPath(poly([(x + 70, y + 150), (x + 100, y + 150), (x + 88, y + 92), (x + 84, y + 92)]), to(0xFFE3C98E))
    c.drawCircle(x + 130, y + 50, 20, to(0xFFF08A3A))
    c.drawPath(hcn(x, y, w, 150, 4), net(LN_NHO, VN))
    k(c, hcn(x, y + 150, w, 26), 0xFFC8352B, LN_NHO)
    chu(c, 'ĐẠI LÝ GAS PHÚC LỘC', x + w / 2, y + 170, 15, 0xFFF6E7C8)
    k(c, hcn(x + 10, y + 176, w - 20, 120, 3), 0xFFFDFBF4, LN_NHO)
    mau = 0xFFC8352B if thu == 'CHỦ NHẬT' else 0xFF2A2A2E
    chu(c, ngay, x + w / 2, y + 262, 76, mau)
    chu(c, thu, x + w / 2, y + 196, 16, mau)
    for i in range(4):
        c.drawLine(x + 14, y + 298 + i * 3, x + w - 14, y + 298 + i * 3, net(1.2, 0xFFCFC6B4))
    c.drawCircle(x + w / 2, y - 6, 5, to(VN)); c.drawLine(x + 30, y, x + w / 2, y - 6, net(1.5, VN)); c.drawLine(x + w - 30, y, x + w / 2, y - 6, net(1.5, VN))


def dong_ho(c, x, y, r=50):
    k(c, oval(x, y, r, r), 0xFF8E5A3A)
    k(c, oval(x, y, r * 0.84, r * 0.84), 0xFFFDFBF4, LN_NHO)
    for i in range(12):
        a = math.radians(i * 30)
        c.drawLine(x + math.cos(a) * r * 0.70, y + math.sin(a) * r * 0.70, x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78, net(2, VN))
    c.drawLine(x, y, x + r * 0.42, y - r * 0.18, net(4, VN)); c.drawLine(x, y, x - r * 0.08, y - r * 0.62, net(3, VN))
    c.drawCircle(x, y, 4, to(0xFFC8352B))


def tu_lanh(c, x=790, y_day=1052, w=270):
    h = px('tu_lanh')
    bong(c, poly([(x - 8, y_day), (x + w + 8, y_day), (x + w + 50, y_day + 36), (x + 30, y_day + 36)]), 0x2C)
    khoi_hop(c, x, y_day, w, h, 22, 0xFFE4ECEE)
    top = y_day - h
    c.drawLine(x, top + h * 0.33, x + w, top + h * 0.33, net(LN, VN))
    for y0, y1 in ((top + 40, top + h * 0.28), (top + h * 0.38, top + h * 0.62)):
        k(c, hcn(x + w - 34, y0, 14, y1 - y0, 7), 0xFFAEB8BC, LN_NHO)
    c.drawRect(skia.Rect.MakeXYWH(x + 8, top + 8, 18, h - 16), to(0x18FFFFFF))
    rnd = random.Random(3)
    for i in range(16):                                                 # nam châm du lịch
        mx, my = x + 30 + rnd.random() * (w - 90), top + 30 + rnd.random() * (h * 0.85)
        col = rnd.choice((0xFFD84B3A, 0xFFF2C14E, 0xFF4E9A5E, 0xFF3E7CC4, 0xFFEF6F9A, 0xFFF08A3A))
        if i % 3:
            k(c, oval(mx, my, 13, 13), col, LN_NHO)
        else:
            k(c, hcn(mx - 16, my - 11, 32, 22, 4), col, LN_NHO)
    for (nx, ny, ww, hh, col, rot) in ((x + 40, top + h * 0.42, 90, 110, 0xFFFDFBF4, -4), (x + 140, top + h * 0.70, 80, 96, 0xFFF6C9D2, 5),
                                        (x + 60, top + h * 0.12, 70, 84, 0xFFFFF2A8, 3)):
        c.save(); c.rotate(rot, nx + ww / 2, ny)
        k(c, hcn(nx, ny, ww, hh, 2), col, LN_NHO)
        for j in range(4):
            c.drawLine(nx + 10, ny + 22 + j * 16, nx + ww - 12, ny + 22 + j * 16, net(1.6, 0xFF9C9080))
        c.drawCircle(nx + ww / 2, ny + 4, 7, to(0xFFD84B3A))
        c.restore()
    chu(c, 'TIỀN ĐIỆN!!', x + 180, top + h * 0.70 + 18, 13, 0xFFC8352B)
    # nóc tủ: hộp bánh thiếc + rổ nhựa
    k(c, hcn(x + 30, top - 22 - 58, 110, 58, 8), 0xFF3E6FB0)
    c.drawPath(oval(x + 85, top - 22 - 58, 55, 10), to(0xFF5A8AC8))
    k(c, poly([(x + 160, top - 22), (x + 250, top - 22), (x + 260, top - 82), (x + 150, top - 82)]), 0xFFEF6F9A)
    for i in range(5):
        c.drawLine(x + 165 + i * 20, top - 80, x + 165 + i * 20, top - 26, net(1.6, toi(0xFFEF6F9A, 0.8)))


def choi_long_ga(c, x=768, y_day=1050):
    """chổi lông gà của Má dựng góc: cán tre + chùm lông gà trống xoè (nâu, đen ánh xanh, cam)."""
    tx, ty = x + 12, 790
    c.drawLine(x, y_day, tx, ty, net(7 + 2 * LN_NHO, VN)); c.drawLine(x, y_day, tx, ty, net(7, 0xFFC08A52))
    MAU = (0xFF5E3A22, 0xFF2E5E4A, 0xFFB5652E, 0xFF3A2A2A, 0xFF8C5A2A, 0xFF2E5E4A, 0xFFB5652E, 0xFF5E3A22, 0xFF3A2A2A)
    for i, col in enumerate(MAU):
        a = math.radians(-90 + (i - 4) * 11)
        ln = 120 - abs(i - 4) * 8
        ex, ey = tx + math.cos(a) * ln, ty + math.sin(a) * ln
        p = skia.Path(); p.moveTo(tx, ty + 10)
        nx, ny = -math.sin(a) * 11, math.cos(a) * 11
        p.quadTo((tx + ex) / 2 + nx, (ty + ey) / 2 + ny, ex, ey)
        p.quadTo((tx + ex) / 2 - nx, (ty + ey) / 2 - ny, tx, ty + 10); p.close()
        k(c, p, col, LN_NHO)
    k(c, hcn(tx - 9, ty, 18, 26, 4), 0xFFD84B3A, LN_NHO)


def tranh_theu(c, x=2240, y=300, w=300, h=180):
    """tranh thêu 'Thuận buồm xuôi gió' treo trên tivi."""
    k(c, hcn(x, y, w, h, 4), VANG)
    k(c, hcn(x + 14, y + 14, w - 28, h - 28, 2), 0xFFE9EEF0, LN_NHO)
    c.drawRect(skia.Rect.MakeXYWH(x + 14, y + h - 70, w - 28, 56), to(0xFF7FB2D6))
    for i in range(4):
        c.drawLine(x + 30 + i * 60, y + h - 44, x + 60 + i * 60, y + h - 44, net(2, 0xFFE9EEF0))
    k(c, poly([(x + 90, y + h - 70), (x + 210, y + h - 70), (x + 190, y + h - 46), (x + 110, y + h - 46)]), 0xFF8E5A3A, LN_NHO)
    k(c, poly([(x + 150, y + 30), (x + 150, y + h - 76), (x + 96, y + h - 76)]), 0xFFD84B3A, LN_NHO)
    k(c, poly([(x + 156, y + 44), (x + 156, y + h - 76), (x + 200, y + h - 76)]), 0xFFF2C14E, LN_NHO)
    c.drawCircle(x + w - 50, y + 46, 16, to(0xFFF08A3A))
    c.drawCircle(x + w / 2, y - 12, 5, to(VN))
    c.drawLine(x + 30, y + 2, x + w / 2, y - 12, net(1.5, VN)); c.drawLine(x + w - 30, y + 2, x + w / 2, y - 12, net(1.5, VN))


# =================================================================== GÓC 2 – gian thờ, tiếp khách
def anh_cuoi(c, x=1140, y=250, w=210, h=260):
    k(c, hcn(x, y, w, h, 6), VANG, w=LN)
    k(c, hcn(x + 16, y + 16, w - 32, h - 32, 3), 0xFFF3E9D4, LN_NHO)
    c.drawRect(skia.Rect.MakeXYWH(x + 16, y + 16, w - 32, h * 0.38), to(0xFFE8C9C9))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x + 16, y + 16, w - 32, h - 32))   # người nằm gọn trong khung ảnh
    for dx, toc, ao in ((-42, 0xFF2A1F1C, 0xFF2E3F66), (42, 0xFF2A1F1C, 0xFFF6F2EA)):
        cx = x + w / 2 + dx
        k(c, oval(cx, y + h - 40, 50, 46), ao, LN_NHO)
        k(c, oval(cx, y + h - 118, 36, 40), 0xFFE9B994, LN_NHO)
        c.drawPath(oval(cx, y + h - 146, 38, 20), to(toc))
        c.drawCircle(cx - 11, y + h - 116, 3.5, to(VN)); c.drawCircle(cx + 11, y + h - 116, 3.5, to(VN))
        c.drawArc(skia.Rect.MakeXYWH(cx - 10, y + h - 108, 20, 12), 20, 140, False, net(2, VN))
    k(c, oval(x + w / 2 + 62, y + h - 146, 16, 11), 0xFFF6F2EA, LN_NHO)         # voan cô dâu
    c.restore()
    c.drawPath(hcn(x + 16, y + 16, w - 32, h - 32, 3), net(LN_NHO, VN))
    c.drawCircle(x + w / 2, y - 14, 5, to(VN))
    c.drawLine(x + 30, y + 2, x + w / 2, y - 14, net(1.5, VN)); c.drawLine(x + w - 30, y + 2, x + w / 2, y - 14, net(1.5, VN))


def hoanh_phi(c, x=1440, y=150, w=360, h=86):
    k(c, hcn(x, y, w, h, 8), 0xFFA8322A)
    c.drawPath(hcn(x + 8, y + 8, w - 16, h - 16, 5), net(3, 0xFFD9A441))
    chu(c, 'ĐỨC LƯU QUANG', x + w / 2, y + h / 2 + 15, 40, 0xFFF2C14E, font='Times New Roman')
    for sx in (x - 26, x + w + 8):                                      # 2 tua đỏ
        c.drawLine(sx + 9, y + 10, sx + 9, y + h + 40, net(4, 0xFFC8352B))
        k(c, oval(sx + 9, y + h + 46, 9, 12), 0xFFC8352B, LN_NHO)


def tu_tho(c, x=1390, y_day=1052, w=460):
    h = px('tu_tho')
    top = y_day - h
    bong(c, poly([(x - 10, y_day), (x + w + 10, y_day), (x + w + 40, y_day + 30), (x + 20, y_day + 30)]))
    khoi_hop(c, x, y_day, w, h - 30, 30, GO, nap=GO_SANG)
    # chân + diềm chạm
    k(c, hcn(x + 14, top + 30, w - 28, 76, 4), GO_SANG, LN_NHO)
    for i in range(3):
        k(c, hcn(x + 30 + i * (w - 60) / 3, top + 44, (w - 60) / 3 - 14, 48, 6), toi(GO_SANG, 0.92), LN_NHO)
        c.drawCircle(x + 30 + i * (w - 60) / 3 + ((w - 60) / 3 - 14) / 2, top + 68, 6, to(VANG))
    for s in range(2):
        px0 = x + 24 + s * (w / 2 - 12)
        k(c, hcn(px0, top + 122, w / 2 - 36, h - 30 - 140, 6), sang(GO, 1.06), LN_NHO)
        k(c, oval(px0 + (w / 2 - 36) / 2, top + 122 + (h - 170) / 2, (w / 2 - 36) * 0.32, (h - 170) * 0.30), toi(GO, 0.9), LN_NHO)
        c.drawCircle(px0 + (w / 2 - 36) / 2, top + 122 + (h - 170) / 2, 12, to(VANG))
    k(c, oval(x + w / 2 - 14, top + 122 + (h - 170) / 2, 6, 14), VANG, LN_NHO)
    k(c, oval(x + w / 2 + 14, top + 122 + (h - 170) / 2, 6, 14), VANG, LN_NHO)
    return top


def do_tren_ban_tho(c, top, x=1390, w=460):
    """đồ thờ trên mặt tủ: ảnh ông bà, đèn đỏ, bình bông (đông bình), mâm ngũ quả (tây quả), chân đèn, lư hương."""
    y = top + 4
    # ảnh ông bà
    for cx, toc in ((x + w / 2 - 70, 0xFFC9C3BB), (x + w / 2 + 70, 0xFF3A3532)):
        k(c, hcn(cx - 54, y - 150, 108, 136, 4), 0xFF4A3020)
        k(c, hcn(cx - 44, y - 140, 88, 116, 2), 0xFFE9E2D2, LN_NHO)
        k(c, oval(cx, y - 40, 34, 22), 0xFF3A3A44, LN_NHO)
        k(c, oval(cx, y - 82, 24, 28), 0xFFE2B58E, LN_NHO)
        c.drawPath(oval(cx, y - 104, 26, 13), to(toc))
        c.drawLine(cx - 12, y - 82, cx - 4, y - 82, net(2, VN)); c.drawLine(cx + 4, y - 82, cx + 12, y - 82, net(2, VN))
        c.drawPath(oval(cx, y - 150, 22, 8), to(0xFFC8352B))              # nơ đen đỏ trên khung
    # 2 đèn thờ đỏ hai mép
    den_do(c, x + 26, y - 18, 16); den_do(c, x + w - 26, y - 18, 16)
    # bình bông vạn thọ (trái)
    bx = x + 84
    for i in range(9):
        a = math.radians(-150 + i * 15)
        c.drawLine(bx, y - 70, bx + math.cos(a) * 60, y - 80 + math.sin(a) * 50, net(3, 0xFF4E8A3A))
    for i in range(8):
        a = math.radians(-160 + i * 20)
        k(c, oval(bx + math.cos(a) * 44, y - 104 + math.sin(a) * 36, 17, 15), 0xFFF0961E if i % 2 else 0xFFF2B32E, LN_NHO)
    k(c, oval(bx, y - 118, 17, 15), 0xFFF0961E, LN_NHO)
    k(c, poly([(bx - 22, y), (bx + 22, y), (bx + 30, y - 40), (bx + 12, y - 72), (bx - 12, y - 72), (bx - 30, y - 40)]), 0xFFE9EEF2, corner=14)
    c.drawLine(bx - 24, y - 36, bx + 24, y - 36, net(4, 0xFF3E6FB0)); c.drawLine(bx - 18, y - 18, bx + 18, y - 18, net(3, 0xFF3E6FB0))
    # mâm ngũ quả (phải): dừa, đu đủ, xoài, mãng cầu → "cầu vừa đủ xài"
    mx = x + w - 92
    k(c, poly([(mx - 54, y), (mx + 54, y), (mx + 30, y - 22), (mx - 30, y - 22)]), VANG, LN_NHO)
    k(c, oval(mx, y - 24, 62, 10), VANG, LN_NHO)
    k(c, oval(mx, y - 70, 34, 36), 0xFF6E8A3A)                          # trái dừa
    k(c, oval(mx - 34, y - 46, 30, 18), 0xFFF2C14E, LN_NHO)               # xoài
    k(c, oval(mx + 36, y - 46, 30, 18), 0xFFF2C14E, LN_NHO)
    k(c, oval(mx, y - 38, 40, 16), 0xFFF08A24, LN_NHO)                    # đu đủ nằm
    c.drawPath(oval(mx + 12, y - 40, 22, 7), to(0xFF8DB04A))
    k(c, oval(mx, y - 112, 24, 22), 0xFF9CC25A, LN_NHO)                   # mãng cầu
    for i in range(5):
        for j in range(3):
            c.drawCircle(mx - 14 + i * 7, y - 122 + j * 9, 2.2, to(0xFF6E9A3A))
    # chân đèn đồng + nến đỏ
    for cx in (x + 160, x + w - 160):
        k(c, poly([(cx - 20, y), (cx + 20, y), (cx + 6, y - 14), (cx - 6, y - 14)]), VANG, LN_NHO)
        k(c, hcn(cx - 5, y - 96, 10, 84, 3), VANG, LN_NHO)
        k(c, oval(cx, y - 96, 18, 5), VANG, LN_NHO)
        k(c, hcn(cx - 7, y - 140, 14, 42, 3), 0xFFD84B3A, LN_NHO)
        c.drawPath(oval(cx, y - 150, 5, 10), to(0xFFFFC04A))
    # lư hương giữa
    lx = x + w / 2
    k(c, poly([(lx - 46, y - 46), (lx + 46, y - 46), (lx + 34, y - 6), (lx - 34, y - 6)]), 0xFFC9963A)
    k(c, oval(lx, y - 46, 46, 8), 0xFFB5822E, LN_NHO)
    for dx in (-28, 0, 28):
        c.drawLine(lx + dx, y - 6, lx + dx * 1.2, y, net(5, VN))
    c.drawPath(skia.Path().addRect(skia.Rect.MakeLTRB(lx - 22, y - 34, lx + 22, y - 20)), to(0xFFE0B256))
    nhang(c, lx, y - 50, 76, 3)


def bo_salon(c, x=1350, y_day=1262, w=540):
    """ghế dài gỗ (kiểu salon miền Tây: tay vịn tròn, lưng chạm, nệm vải hoa)."""
    tua, mat = HN * 0.68, px('mat_ghe')
    GO, GO_SANG = GO_SALON, sang(GO_SALON, 1.12)
    bong(c, poly([(x, y_day), (x + w, y_day), (x + w + 40, y_day + 30), (x + 30, y_day + 30)]), 0x2C)
    lt = y_day - tua                                                    # đỉnh lưng
    lung = skia.Path(); lung.moveTo(x + 30, y_day - mat); lung.lineTo(x + 30, lt + 40)
    lung.quadTo(x + w / 2, lt - 40, x + w - 30, lt + 40); lung.lineTo(x + w - 30, y_day - mat); lung.close()
    k(c, lung, GO)
    for i in range(3):
        px0 = x + 60 + i * (w - 120) / 3
        k(c, hcn(px0 + 6, lt + 56, (w - 120) / 3 - 12, tua - mat - 80, 10), GO_SANG, LN_NHO)
        k(c, oval(px0 + (w - 120) / 6, lt + 56 + (tua - mat - 80) / 2, 22, 30), toi(GO_SANG, 0.88), LN_NHO)
    # nệm ngồi vải hoa
    nem = hcn(x + 40, y_day - mat - 30, w - 80, 40, 14)
    k(c, nem, 0xFFC86A52)
    c.save(); c.clipPath(nem, doAntiAlias=True)
    for i in range(16):
        c.drawCircle(x + 60 + i * 30, y_day - mat - 10, 6, to(0xFFF6E1C2))
    c.restore()
    k(c, hcn(x + 30, y_day - mat + 8, w - 60, 46, 4), GO_SANG)            # diềm mặt ghế
    for lx in (x + 50, x + w - 74):
        k(c, hcn(lx, y_day - mat + 54, 24, mat - 54, 4), GO)
    for s in (0, 1):                                                    # tay vịn
        ax = x if s == 0 else x + w - 56
        k(c, hcn(ax, y_day - mat - 110, 56, mat + 110, 10), GO)
        k(c, hcn(ax - 8, y_day - mat - 130, 72, 30, 14), GO_SANG)
    return y_day - mat - 30                                             # mặt ngồi (để đặt nhân vật ngồi)


def ban_tra(c, x=1480, y_day=1350, w=280):
    h = px('ban_tra') - 34
    bong(c, poly([(x, y_day), (x + w, y_day), (x + w + 30, y_day + 24), (x + 20, y_day + 24)]), 0x26)
    for lx in (x + 12, x + w - 34):
        k(c, hcn(lx, y_day - h + 26, 22, h - 26, 4), GO)
    k(c, hcn(x + 30, y_day - 40, w - 60, 12, 3), GO, LN_NHO)              # thanh giằng
    k(c, poly([(x - 8, y_day - h + 26), (x + 14, y_day - h), (x + w - 14, y_day - h), (x + w + 8, y_day - h + 26)]), 0xFFBFDCE0)
    k(c, hcn(x - 8, y_day - h + 26, w + 16, 22, 3), GO_SANG, LN_NHO)
    t = y_day - h + 12
    # bình trà + 3 tách, dĩa kẹo, bình thủy đỏ
    k(c, oval(x + 70, t - 26, 30, 24), 0xFFF4F4EE, LN_NHO)
    c.drawLine(x + 98, t - 30, x + 118, t - 44, net(5, VN)); k(c, oval(x + 70, t - 50, 10, 6), 0xFFF4F4EE, LN_NHO)
    c.drawLine(x + 52, t - 30, x + 92, t - 30, net(2.5, 0xFF3E6FB0))
    for i in range(3):
        k(c, hcn(x + 112 + i * 30, t - 18, 22, 18, 5), 0xFFF4F4EE, LN_NHO)
    k(c, oval(x + 200, t - 4, 34, 8), 0xFFC8352B, LN_NHO)
    for i, col in enumerate((0xFFF2C14E, 0xFF4E9A5E, 0xFFEF6F9A, 0xFF3E7CC4)):
        c.drawCircle(x + 186 + i * 9, t - 12, 6, to(col))
    k(c, hcn(x + w - 56, t - 92, 36, 92, 8), 0xFFD84B3A, LN_NHO)
    k(c, hcn(x + w - 52, t - 108, 28, 18, 4), 0xFF8C939A, LN_NHO)
    c.drawPath(oval(x + w - 38, t - 52, 9, 16), to(0xFFF6D25A))


def giay_khen(c, x=1910, y=320):
    """giấy khen của bé Út (3 tấm) + 1 cây đinh trống chừa chỗ cho Bảo (miếng hài)."""
    for i, (gx, gy) in enumerate(((x, y), (x + 122, y), (x, y + 150), (x + 122, y + 150))):
        if i == 3:
            c.drawPath(hcn(gx + 6, gy + 6, 96, 124, 3), to(0x14403020))  # vệt bụi khung đã gỡ
            c.drawCircle(gx + 54, gy - 4, 4, to(VN))
            continue
        k(c, hcn(gx, gy, 108, 136, 3), 0xFFD9A441, LN_NHO)
        k(c, hcn(gx + 8, gy + 8, 92, 120, 2), 0xFFFDFBF4, LN_NHO)
        c.drawRect(skia.Rect.MakeXYWH(gx + 8, gy + 8, 92, 24), to(0xFFC8352B))
        chu(c, 'GIẤY KHEN', gx + 54, gy + 26, 13, 0xFFF6E7C8)
        for j in range(4):
            c.drawLine(gx + 18, gy + 48 + j * 12, gx + 90, gy + 48 + j * 12, net(1.3, 0xFFB9AE9C))
        k(c, oval(gx + 76, gy + 110, 12, 12), 0xFFC8352B, LN_NHO)
        c.drawCircle(gx + 54, gy - 4, 4, to(VN))


def cay_chau(c, x, y_day, cao=320):
    k(c, poly([(x - 46, y_day), (x + 46, y_day), (x + 56, y_day - 96), (x - 56, y_day - 96)]), 0xFFB5653A)
    k(c, hcn(x - 62, y_day - 112, 124, 20, 6), 0xFFC97A4A, LN_NHO)
    for i in range(9):                                                  # cây kim tiền: cành chéo lá tròn
        a = math.radians(-90 + (i - 4) * 12)
        ex, ey = x + math.cos(a) * cao * (0.7 + 0.3 * (i % 2)), y_day - 108 + math.sin(a) * cao * (0.7 + 0.3 * (i % 2))
        c.drawLine(x, y_day - 108, ex, ey, net(4, 0xFF4E7A34))
        for t in (0.45, 0.7, 0.95):
            lx, ly = x + (ex - x) * t, y_day - 108 + (ey - y_day + 108) * t
            k(c, oval(lx + 12, ly, 15, 9), 0xFF5E9A3E, LN_NHO)
            k(c, oval(lx - 12, ly + 4, 15, 9), 0xFF6EAA4A, LN_NHO)


# =================================================================== GÓC 3 – sinh hoạt
def ke_tivi(c, x=2200, y_day=1062, w=500):
    h = px('ke_tivi')
    top = y_day - h
    bong(c, poly([(x - 8, y_day), (x + w + 8, y_day), (x + w + 40, y_day + 30), (x + 24, y_day + 30)]))
    khoi_hop(c, x, y_day, w, h, 24, 0xFF8A5234)
    # 3 ngăn: đầu karaoke + micro | đĩa | ngăn kéo
    k(c, hcn(x + 16, top + 18, 180, h - 60, 4), 0xFF5A3420, LN_NHO)
    k(c, hcn(x + 26, top + 40, 160, 46, 4), 0xFF2E2E34, LN_NHO)
    c.drawRect(skia.Rect.MakeXYWH(x + 40, top + 52, 60, 18), to(0xFF4AD07A))
    for i in range(3):
        c.drawCircle(x + 130 + i * 18, top + 62, 6, to(0xFF8C939A))
    k(c, hcn(x + 30, top + 110, 120, 24, 10), 0xFF2E2E34, LN_NHO)          # micro nằm
    k(c, oval(x + 160, top + 122, 18, 16), 0xFF8C939A, LN_NHO)
    k(c, hcn(x + 210, top + 18, 130, h - 60, 4), 0xFF5A3420, LN_NHO)
    for i in range(6):
        k(c, hcn(x + 222 + i * 19, top + 60, 15, h - 110, 2), (0xFFD84B3A, 0xFF3E7CC4, 0xFFF2C14E)[i % 3], LN_NHO)
    k(c, hcn(x + 354, top + 18, 130, h - 60, 4), sang(0xFF8A5234, 1.08), LN_NHO)
    k(c, hcn(x + 400, top + 70, 40, 12, 6), VANG, LN_NHO)
    for lx in (x + 10, x + w - 34):
        k(c, hcn(lx, y_day - 4, 24, 14, 3), 0xFF5A3420, LN_NHO)
    return top


def tivi(c, top, x=2225, w=320, h=210):
    y1 = top - 18
    k(c, poly([(x + w / 2 - 50, top), (x + w / 2 + 50, top), (x + w / 2 + 30, y1), (x + w / 2 - 30, y1)]), 0xFF2B2B30, LN_NHO)
    k(c, hcn(x, y1 - h, w, h, 8), 0xFF2B2B30)
    k(c, hcn(x + 12, y1 - h + 12, w - 24, h - 30, 3), 0xFF3A4654, LN_NHO)
    c.drawPath(poly([(x + 40, y1 - h + 12), (x + 110, y1 - h + 12), (x + 40, y1 - 30)]), to(0x1AFFFFFF))
    c.drawCircle(x + w - 20, y1 - 10, 3, to(0xFFE84A3A))
    # khăn ren phủ đầu tivi
    kt = skia.Path(); kt.moveTo(x - 6, y1 - h - 6); kt.lineTo(x + w + 6, y1 - h - 6); kt.lineTo(x + w + 6, y1 - h + 22)
    n = 12
    for i in range(n):
        xa = x + w + 6 - (i + 1) * (w + 12) / n
        kt.quadTo(xa + (w + 12) / n / 2, y1 - h + 44, xa, y1 - h + 22)
    kt.close()
    k(c, kt, 0xFFF8F5EE, LN_NHO)
    for i in range(n):
        c.drawCircle(x - 6 + (i + 0.5) * (w + 12) / n, y1 - h + 24, 4, to(0xFFD8D2C4))


def be_ca(c, x=2560, top=838, w=130, h=112):
    y0 = top - 24 - h
    k(c, hcn(x, y0, w, h, 4), 0xFFA8D8E0)
    c.drawRect(skia.Rect.MakeXYWH(x + 4, y0 + h - 22, w - 8, 18), to(0xFFE3CC98))
    for i in range(3):
        c.drawLine(x + 30 + i * 30, y0 + h - 8, x + 24 + i * 32, y0 + h - 60 + i * 10, net(5, 0xFF4E9A5E))
    for fx, fy, s in ((x + 50, y0 + 46, 1), (x + 92, y0 + 70, -1)):
        k(c, oval(fx, fy, 14, 9), 0xFFF08A24, LN_NHO)
        k(c, poly([(fx - 12 * s, fy), (fx - 26 * s, fy - 9), (fx - 26 * s, fy + 9)]), 0xFFF08A24, LN_NHO)
        c.drawCircle(fx + 7 * s, fy - 2, 2, to(VN))
    for i in range(3):
        c.drawCircle(x + 104, y0 + 40 - i * 12, 3 + i, net(1.5, 0xFFFFFFFF))
    k(c, hcn(x - 4, y0 - 12, w + 8, 16, 4), 0xFF2B2B30, LN_NHO)
    c.drawPath(hcn(x, y0, w, h, 4), net(LN, VN))
    k(c, hcn(x - 6, top - 24, w + 12, 24, 3), 0xFF2B2B30, LN_NHO)


def loa_modem(c, x=2715, y_day=1062, w=100):
    h = 380
    bong(c, poly([(x - 6, y_day), (x + w + 6, y_day), (x + w + 30, y_day + 24), (x + 16, y_day + 24)]))
    khoi_hop(c, x, y_day, w, h, 16, 0xFF3A3236)
    for cy, r in ((y_day - h + 80, 30), (y_day - h + 200, 40)):
        k(c, oval(x + w / 2, cy, r, r), 0xFF26262A, LN_NHO)
        k(c, oval(x + w / 2, cy, r * 0.42, r * 0.42), 0xFF5A5A62, LN_NHO)
    k(c, hcn(x + 20, y_day - 70, w - 40, 14, 6), 0xFF26262A, LN_NHO)
    # modem wifi trên nóc loa: đèn xanh chớp (đồ vật hay "đóng vai")
    mt = y_day - h - 16
    for ax in (x + 22, x + w / 2, x + w - 22):
        c.drawLine(ax, mt - 30, ax + (ax - x - w / 2) * 0.3, mt - 88, net(6 + 2 * LN_NHO, VN)); c.drawLine(ax, mt - 30, ax + (ax - x - w / 2) * 0.3, mt - 88, net(6, 0xFF2E2E34))
    k(c, hcn(x + 8, mt - 34, w - 16, 34, 6), 0xFFF4F4EE)
    for i in range(4):
        c.drawCircle(x + 26 + i * 16, mt - 16, 4, to(0xFF3ACB5A if i < 3 else 0xFFF2A12E))
    c.drawPath(skia.Path().moveTo(x + w - 8, mt - 10).quadTo(x + w + 30, mt + 40, x + w + 6, y_day - 40), net(2.5, 0xFF2E2E34))


CT_X0 = 2850           # chân cầu thang
BAC_R, BAC_C = 82, px('bac_thang')


def cau_thang(c, y_day=1046):
    """cầu thang bê tông ốp gạch đỏ, tay vịn sắt, chạy dọc tường hông lên lầu (ra mép phải khung)."""
    n = int((W - CT_X0) / BAC_R) + 2
    # gầm cầu thang: kho (bóng phẳng tối hơn)
    gam = skia.Path(); gam.moveTo(CT_X0 + 30, y_day)
    gam.lineTo(CT_X0 + 30 + n * BAC_R, y_day - n * BAC_C + 100); gam.lineTo(W + 50, y_day); gam.close()
    c.drawPath(gam, to(0xFFCBBFA6))
    bong(c, gam, 0x22)
    do_gam_cau_thang(c, y_day)                                          # cặp sách, trái banh, thùng giấy (không gạo)
    # bậc thang
    rang = skia.Path(); rang.moveTo(CT_X0, y_day)
    for i in range(n):
        x0 = CT_X0 + i * BAC_R; y0 = y_day - i * BAC_C
        rang.lineTo(x0, y0 - BAC_C); rang.lineTo(x0 + BAC_R, y0 - BAC_C)
    rang.lineTo(CT_X0 + n * BAC_R + 40, y_day - n * BAC_C + 120); rang.lineTo(CT_X0 + 70, y_day); rang.close()
    k(c, rang, 0xFFE2D6C0)
    for i in range(n):
        x0 = CT_X0 + i * BAC_R; y0 = y_day - (i + 1) * BAC_C
        k(c, hcn(x0 - 6, y0 - 12, BAC_R + 6, 14, 3), 0xFFB0644A, LN_NHO)   # mũi bậc ốp gạch đỏ
    # tay vịn sắt
    tv = 300
    for i in range(n):
        x0 = CT_X0 + i * BAC_R + BAC_R / 2; y0 = y_day - (i + 1) * BAC_C - 12
        c.drawLine(x0, y0, x0, y0 - tv + 30, net(5 + 2 * LN_NHO, VN)); c.drawLine(x0, y0, x0, y0 - tv + 30, net(5, 0xFF2F5A4A))
    x_a, y_a = CT_X0 + 20, y_day - BAC_C - tv + 8
    x_b, y_b = CT_X0 + n * BAC_R + 40, y_a - (n * BAC_R + 20) * BAC_C / BAC_R
    c.drawLine(x_a, y_a, x_b, y_b, net(14 + 2 * LN, VN)); c.drawLine(x_a, y_a, x_b, y_b, net(14, 0xFF8E5A3A))
    k(c, hcn(CT_X0 + 4, y_day - tv - 20, 34, tv + 20, 6), 0xFF2F5A4A)          # trụ đầu cầu thang
    k(c, oval(CT_X0 + 21, y_day - tv - 26, 24, 14), 0xFF8E5A3A, LN_NHO)


# ---- góc 3 bản 2 (29/11): tivi là "bức tường thứ 4" – salon quay ra máy, tường sau là tủ kính
def tu_kinh(c, x=2190, y_day=1052, w=330):
    """tủ kính trưng ly chén (gỗ nâu đỏ, 2 cánh kính trên, ngăn gỗ dưới): ly thuỷ tinh, bộ ấm tách, hũ rượu thuốc, cúp."""
    h = int(HN * 1.15)
    top = y_day - h
    bong(c, poly([(x - 8, y_day), (x + w + 8, y_day), (x + w + 40, y_day + 30), (x + 24, y_day + 30)]))
    khoi_hop(c, x, y_day, w, h, 22, GO, nap=GO_SANG)
    kx, kw, ky, kh = x + 18, w - 36, top + 22, h * 0.60
    k(c, hcn(kx, ky, kw, kh, 3), 0xFFDCEBEA, LN_NHO)                      # lòng tủ sáng
    ke = [ky + kh * 0.34, ky + kh * 0.67, ky + kh - 6]                   # 3 mặt kệ kính
    for yy in ke:
        k(c, hcn(kx + 4, yy - 6, kw - 8, 8, 2), 0xFFB9D6D6, LN_NHO)
    # tầng 1: hàng ly thuỷ tinh úp
    for i in range(7):
        lx = kx + 16 + i * 38
        k(c, poly([(lx, ke[0] - 6), (lx + 26, ke[0] - 6), (lx + 22, ke[0] - 52), (lx + 4, ke[0] - 52)]), 0xFFC4E2EC, 1.4)
        c.drawLine(lx + 8, ke[0] - 46, lx + 9, ke[0] - 14, net(2, 0x80FFFFFF))
    # tầng 2: bộ ấm trà + 4 tách trên khay, dĩa sứ dựng
    t = ke[1] - 6
    k(c, hcn(kx + 14, t - 10, 160, 10, 3), 0xFFC8352B, 1.4)
    k(c, oval(kx + 56, t - 38, 30, 26), 0xFFF4F4EE, 1.4)
    c.drawLine(kx + 84, t - 42, kx + 104, t - 58, net(5, VN)); c.drawLine(kx + 84, t - 42, kx + 104, t - 58, net(3, 0xFFF4F4EE))
    k(c, oval(kx + 56, t - 64, 10, 6), 0xFFF4F4EE, 1.4)
    c.drawLine(kx + 34, t - 40, kx + 78, t - 40, net(3, 0xFF3E6FB0))
    for i in range(3):
        k(c, hcn(kx + 104 + i * 22, t - 30, 18, 20, 5), 0xFFF4F4EE, 1.4)
    for i in range(2):                                                   # 2 dĩa sứ dựng đứng
        k(c, oval(kx + kw - 70 + i * 38, t - 40, 30, 32), 0xFFF4F4EE, 1.4)
        c.drawPath(oval(kx + kw - 70 + i * 38, t - 40, 20, 22), net(2.5, 0xFF3E6FB0))
    # tầng 3: hũ rượu thuốc (ngâm rễ) + cúp vàng
    t = ke[2] - 6
    hx = kx + 70
    k(c, poly([(hx - 50, t), (hx + 50, t), (hx + 58, t - 70), (hx + 34, t - 112), (hx - 34, t - 112), (hx - 58, t - 70)]), 0xFFE9D9A0, 1.6, corner=20)
    c.save(); c.clipPath(poly([(hx - 56, t), (hx + 56, t), (hx + 58, t - 84), (hx - 58, t - 84)]))
    k(c, poly([(hx - 50, t), (hx + 50, t), (hx + 58, t - 70), (hx + 44, t - 84), (hx - 44, t - 84), (hx - 58, t - 70)]), 0xFFD69A3A, 1.2, corner=20)
    for i in range(4):                                                   # rễ cây ngâm
        c.drawLine(hx - 30 + i * 20, t - 10, hx - 20 + i * 14, t - 70, net(4, 0xFF8A5A2E))
    c.restore()
    k(c, hcn(hx - 32, t - 128, 64, 20, 4), 0xFFC8352B, 1.4)              # nắp đỏ
    cx = kx + kw - 70
    k(c, poly([(cx - 26, t), (cx + 26, t), (cx + 14, t - 16), (cx - 14, t - 16)]), 0xFF5A3420, 1.4)
    k(c, hcn(cx - 5, t - 44, 10, 30, 2), VANG, 1.4)
    k(c, poly([(cx - 30, t - 96), (cx + 30, t - 96), (cx + 18, t - 50), (cx - 18, t - 50)]), VANG, 1.6, corner=10)
    for s in (-1, 1):
        c.drawArc(skia.Rect.MakeXYWH(cx + s * 30 - 14, t - 92, 28, 30), 90 if s < 0 else -90, 180, False, net(4, VANG))
    # kính: viền khung giữa + vệt phản chiếu phẳng
    c.drawLine(x + w / 2, ky, x + w / 2, ky + kh, net(6 + 2 * LN_NHO, VN)); c.drawLine(x + w / 2, ky, x + w / 2, ky + kh, net(6, GO_SANG))
    for s in (0, 1):
        x0 = kx + s * kw / 2
        c.drawPath(poly([(x0 + 18, ky), (x0 + 52, ky), (x0 + 12, ky + 140), (x0 + 6, ky + 140), (x0 + 6, ky + 50)]), to(0x40FFFFFF))
        k(c, hcn(x0 + kw / 2 - 18 if s == 0 else x0 + 8, ky + kh / 2 - 16, 10, 32, 4), VANG, 1.4)   # tay nắm
    c.drawPath(hcn(kx, ky, kw, kh, 3), net(LN, VN))
    # phần gỗ dưới: 2 ngăn kéo + 2 cánh
    yb = ky + kh + 14
    for s in (0, 1):
        k(c, hcn(kx + s * kw / 2 + 4, yb, kw / 2 - 8, 46, 4), sang(GO, 1.08), LN_NHO)
        k(c, hcn(kx + s * kw / 2 + kw / 4 - 16, yb + 18, 32, 10, 5), VANG, 1.2)
        k(c, hcn(kx + s * kw / 2 + 4, yb + 58, kw / 2 - 8, y_day - yb - 74, 4), sang(GO, 1.04), LN_NHO)
        c.drawCircle(kx + kw / 2 + (-16 if s == 0 else 16), yb + 58 + (y_day - yb - 74) / 2, 6, to(VANG))   # núm cánh dưới
    for lx in (x + 8, x + w - 30):
        k(c, hcn(lx, y_day - 4, 22, 12, 3), toi(GO, 0.8), LN_NHO)
    # trên nóc: modem wifi (đèn chớp) + bình hoa nhựa
    mt = top - 22
    for ax in (x + 40, x + 66, x + 92):
        c.drawLine(ax, mt - 26, ax + (ax - x - 66) * 0.25, mt - 70, net(6 + 2 * LN_NHO, VN)); c.drawLine(ax, mt - 26, ax + (ax - x - 66) * 0.25, mt - 70, net(6, 0xFF2E2E34))
    k(c, hcn(x + 24, mt - 30, 86, 30, 6), 0xFFF4F4EE)
    for i in range(4):
        c.drawCircle(x + 42 + i * 16, mt - 14, 4, to(0xFF3ACB5A if i < 3 else 0xFFF2A12E))
    bx = x + w - 70
    for i in range(7):
        a = math.radians(-150 + i * 20)
        c.drawLine(bx, mt - 40, bx + math.cos(a) * 46, mt - 50 + math.sin(a) * 30, net(3, 0xFF4E8A3A))
    for i, col in enumerate((0xFFE0567A, 0xFFF2C14E, 0xFFE0567A, 0xFFF08A3A, 0xFFE0567A)):
        a = math.radians(-160 + i * 35)
        k(c, oval(bx + math.cos(a) * 40, mt - 56 + math.sin(a) * 26, 13, 11), col, 1.4)
    k(c, poly([(bx - 18, mt), (bx + 18, mt), (bx + 24, mt - 30), (bx + 10, mt - 46), (bx - 10, mt - 46), (bx - 24, mt - 30)]), 0xFF4E9AB4, corner=10)
    return top


def cong_tac(c, x=2846, y=520):
    """bảng công tắc + ổ cắm trên tường gần chân cầu thang, dây điện đi nổi trong nẹp nhựa lên trần."""
    k(c, hcn(x - 7, 40, 14, y - 40, 2), 0xFFF4F2EC, LN_NHO)                      # nẹp dây điện
    k(c, hcn(x - 34, y, 68, 96, 6), 0xFFF4F2EC, LN_NHO)
    for i in range(2):
        k(c, hcn(x - 24 + i * 26, y + 12, 22, 30, 3), 0xFFE2DED4, 1.2)
        c.drawLine(x - 13 + i * 26, y + 18, x - 13 + i * 26, y + 26, net(2.4, 0xFF8C8478))
    k(c, hcn(x - 24, y + 52, 48, 32, 4), 0xFFE2DED4, 1.2)                        # ổ cắm
    for dx in (-8, 8):
        c.drawLine(x + dx, y + 60, x + dx, y + 74, net(2.6, VN))


def quat_treo(c, x=2690, y=640, r=72):
    """quạt treo tường (lồng trắng, cánh xanh, 2 dây giật) – nhìn chính diện, chúc nhẹ xuống."""
    k(c, hcn(x - 16, y - r - 64, 32, 44, 5), 0xFFEDEDE8, LN_NHO)                  # pát gắn tường
    k(c, hcn(x - 8, y - r - 24, 16, 30, 3), 0xFFD6D6D0, LN_NHO)
    k(c, oval(x, y, r, r), 0xFFF2F4F4)
    for i in range(3):                                                           # 3 cánh
        a = math.radians(-90 + i * 120)
        p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(-14, -r * 0.82, 28, r * 0.70))
        m = skia.Matrix(); m.setRotate(math.degrees(a) + 90); m.postTranslate(x, y); p.transform(m)
        k(c, p, 0xFF7FB8D8, 1.4)
    for i in range(16):                                                          # nan lồng
        a = math.radians(i * 22.5)
        c.drawLine(x + math.cos(a) * 16, y + math.sin(a) * 16, x + math.cos(a) * (r - 3), y + math.sin(a) * (r - 3), net(1.3, 0xFFB8BEC2))
    c.drawPath(oval(x, y, r * 0.55, r * 0.55), net(1.3, 0xFFB8BEC2))
    k(c, oval(x, y, 15, 15), 0xFF3E7CC4, LN_NHO)
    c.drawPath(oval(x, y, r, r), net(LN + 2, VN)); c.drawPath(oval(x, y, r - 3, r - 3), net(4, 0xFFF2F4F4))
    for dx, dai in ((-10, 120), (12, 150)):                                      # 2 dây giật
        c.drawLine(x + dx, y + r - 4, x + dx, y + r + dai, net(1.6, 0xFF6A6A70))
        k(c, oval(x + dx, y + r + dai + 8, 6, 9), 0xFFF2C14E if dx < 0 else 0xFFE0567A, 1.2)


def do_gam_cau_thang(c, y_day=1046):
    """gầm cầu thang (thấp): cặp sách Bảo, trái banh, thùng giấy đồ cũ – đồ ngắn, không có gạo/gas."""
    k(c, hcn(3090, y_day - 110, 130, 110, 2), 0xFFC9A877)                         # thùng giấy
    c.drawLine(3090, y_day - 90, 3220, y_day - 90, net(2, VN))
    c.drawLine(3155, y_day - 110, 3155, y_day - 90, net(4, 0xFFB08A58))
    k(c, oval(3050, y_day - 26, 26, 26), 0xFFF4F4EE, LN_NHO)                    # trái banh
    for a in (0, 120, 240):
        q = math.radians(a)
        k(c, oval(3050 + math.cos(q) * 12, y_day - 26 + math.sin(q) * 12, 7, 7), 0xFF2A2A2E, 1.0)
    # cặp sách xanh dương dựa thùng
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(2960, y_day - 96, 70, 96), 18, 18))
    k(c, p, 0xFF3E6FB0, LN_NHO)
    k(c, hcn(2970, y_day - 50, 50, 38, 8), 0xFF2F5A94, LN_NHO)
    c.drawLine(2972, y_day - 50, 3018, y_day - 50, net(2.5, 0xFFF2C14E))
    hq = skia.Path(); hq.addArc(skia.Rect.MakeXYWH(2980, y_day - 114, 30, 34), 180, 180)
    c.drawPath(hq, net(6 + 2, VN)); c.drawPath(hq, net(6, 0xFF2F5A94))


def anh_tivi_dem(c):
    """ánh tivi (tivi ở phía máy quay – bức tường thứ 4) hắt vào bộ salon ban đêm: mảng sáng xanh phẳng, không glow."""
    c.drawPath(poly([(2230, 900), (2790, 900), (2900, 1460), (2120, 1460)]), to(0x1E9CC8FF))


# =================================================================== ráp cả phòng
def bong_gio(c, x0, x1, y=58, o=40):
    """hàng gạch thông gió (bông gió) sát trần."""
    x = x0
    while x + o <= x1:
        k(c, hcn(x, y, o, o, 3), 0xFFE3D8C2, LN_NHO)
        c.drawPath(oval(x + o / 2, y + o / 2, o * 0.30, o * 0.30), to(0xFF8C8070))
        c.drawPath(oval(x + o / 2, y + o / 2, o * 0.14, o * 0.14), to(0xFFE3D8C2))
        x += o + 6


# =================================================================== GÓC 1 – hiên trong: võng (ngày) / đậu xe (đêm)
SON_XANH = 0xFF3E7FA8


def _ong(c, p0, p1, w, col):
    c.drawLine(*p0, *p1, net(w + 2 * LN, VN)); c.drawLine(*p0, *p1, net(w, col))


INOX = 0xFF9AA2A8
INOX_TOI = 0xFF6E767C
LUOI = 0xFF3DAA4E


def vong_xep(c, tx=690, ty=1072, dai=700, ax=0.37, ay=0.36):
    """võng xếp khung inox + lưới xanh lá, ĐẶT DỌC (đầu xa sát tường, đầu gần hướng ra máy quay).
    Vẽ theo hệ toạ độ dọc võng (u theo chiều dài, v lên trên) rồi xiên vào phối cảnh: x = tx + ax*u, y = ty + ay*u - v."""
    def P(u, v):
        return (tx + ax * u, ty + ay * u - v)
    L = dai
    a0, a1 = P(-20, 0), P(L + 20, 0)
    bong(c, poly([a0, a1, (a1[0] + 60, a1[1] + 10), (a0[0] + 60, a0[1] + 10)]), 0x24)

    def khung_dau(u0, s):
        dinh = P(u0 + s * 14, 390)
        for ub in (u0, u0 + s * 170):                                       # 2 ống chéo chụm lên móc
            _ong(c, P(ub, 0), dinh, 9, INOX)
            m = ((P(ub, 0)[0] + dinh[0]) / 2, (P(ub, 0)[1] + dinh[1]) / 2)
            k(c, oval(m[0], m[1], 9, 9), INOX_TOI, LN_NHO)                # khớp gập
        k(c, oval(dinh[0], dinh[1], 11, 11), INOX_TOI, LN_NHO)            # móc
        return dinh

    d0 = khung_dau(0, 1)                                                  # đầu xa (sát tường) vẽ trước
    _ong(c, P(0, 0), P(L, 0), 10, INOX)                                   # ống đáy
    for u in (0, L):
        q = P(u, 0)
        k(c, hcn(q[0] - 26, q[1] - 6, 52, 12, 6), INOX_TOI, LN_NHO)      # chân ngang
    for u in (L * 0.3, L * 0.7):                                          # 2 chân đỡ giữa
        _ong(c, P(u, 0), P(u + (L * 0.5 - u) * 0.25, 60), 6, INOX)
    ea, eb = 130, L - 130
    for t in range(5):
        c.drawLine(*d0, *P(ea, 312 - t * 14), net(2, 0xFF5A6A60))
    vong = skia.Path(); vong.moveTo(*P(ea, 340))
    vong.quadTo(*P(L / 2, 130), *P(eb, 340)); vong.lineTo(*P(eb, 236)); vong.quadTo(*P(L / 2, -70), *P(ea, 236)); vong.close()
    c.drawPath(vong, to(LUOI))
    c.save(); c.clipPath(vong, doAntiAlias=True)
    for i in range(-30, 60):                                                # mắt lưới đan chéo
        c.drawLine(tx + i * 16, ty - 400, tx + i * 16 + 300, ty + 400, net(1.6, 0xFF2E8A3E))
        c.drawLine(tx + i * 16, ty + 400, tx + i * 16 + 300, ty - 400, net(1.6, 0xFF2E8A3E))
    q = skia.Path(); q.moveTo(*P(ea, 290)); q.quadTo(*P(L / 2, 40), *P(eb, 290))
    c.drawPath(q, net(5, 0x55FFFFFF))
    c.restore(); c.drawPath(vong, net(LN, VN))
    for ue in (ea, eb):                                                    # 2 thanh căng đầu võng
        k(c, poly([P(ue - 8, 350), P(ue + 8, 350), P(ue + 8, 226), P(ue - 8, 226)]), 0xFFC9C3B4, LN_NHO)
    d1 = khung_dau(L, -1)                                                  # đầu gần vẽ sau cùng
    for t in range(5):
        c.drawLine(*d1, *P(eb, 312 - t * 14), net(2, 0xFF5A6A60))


def non_bao_hiem(c, x, y, mau, huong=1, r=56):
    """nón bảo hiểm nửa đầu kiểu VN (nhìn ngang): vỏ tròn trơn, lưỡi trai ngắn đen, lỗ thông gió tròn, đinh tán, quai.
    (x, y) = điểm móc ở đỉnh nón; huong = 1 lưỡi trai quay phải."""
    s = huong
    cx, cy = x, y + r * 0.95
    vo = skia.Path(); vo.moveTo(cx - s * r * 1.05, cy + r * 0.55)
    vo.cubicTo(cx - s * r * 1.15, cy - r * 0.55, cx - s * r * 0.35, cy - r * 0.98, cx + s * r * 0.25, cy - r * 0.92)
    vo.cubicTo(cx + s * r * 0.85, cy - r * 0.82, cx + s * r * 1.05, cy - r * 0.15, cx + s * r * 1.0, cy + r * 0.40)
    vo.quadTo(cx + s * r * 0.55, cy + r * 0.52, cx + s * r * 0.20, cy + r * 0.62)
    vo.quadTo(cx - s * r * 0.30, cy + r * 0.48, cx - s * r * 1.05, cy + r * 0.55); vo.close()
    k(c, vo, mau)
    c.drawPath(oval(cx - s * r * 0.15, cy - r * 0.55, r * 0.45, r * 0.12), to(0x40FFFFFF))      # vệt bóng phẳng
    c.drawPath(vo, net(LN_NHO, VN))
    lt = skia.Path(); lt.moveTo(cx + s * r * 0.70, cy + r * 0.40)                               # lưỡi trai đen
    lt.quadTo(cx + s * r * 1.35, cy + r * 0.40, cx + s * r * 1.55, cy + r * 0.78)
    lt.quadTo(cx + s * r * 1.20, cy + r * 0.80, cx + s * r * 0.78, cy + r * 0.66); lt.close()
    k(c, lt, 0xFF2A2A2E, LN_NHO)
    k(c, oval(cx + s * r * 0.80, cy + r * 0.48, r * 0.09, r * 0.09), 0xFF3A3A40, LN_NHO)       # nút lưỡi trai
    vx, vy = cx - s * r * 0.15, cy + r * 0.08                                                  # lỗ thông gió có chấm
    k(c, oval(vx, vy, r * 0.20, r * 0.20), 0xFF4A4A52, LN_NHO)
    for i in range(6):
        a = math.radians(i * 60)
        c.drawCircle(vx + math.cos(a) * r * 0.10, vy + math.sin(a) * r * 0.10, 1.8, to(0xFF15151A))
    c.drawCircle(vx, vy, 1.8, to(0xFF15151A))
    for ux in (0.45, -0.75):                                                                    # đinh tán
        k(c, oval(cx + s * r * ux, cy + r * 0.40, r * 0.06, r * 0.06), 0xFF3A3A40, 1.5)
    c.drawLine(cx + s * r * 0.30, cy + r * 0.55, cx + s * r * 0.10, cy + r * 1.25, net(3.5, 0xFF2A2A2E))   # quai
    c.drawLine(cx - s * r * 0.50, cy + r * 0.52, cx - s * r * 0.05, cy + r * 1.25, net(3.5, 0xFF2A2A2E))
    k(c, hcn(cx - r * 0.02 - 8, cy + r * 1.22, 18, 10, 3), 0xFF2A2A2E, 1.5)
    c.drawLine(x, y - 6, x, y + 6, net(3, VN))


def moc_non(c, x=540, y=540):
    """thanh gỗ treo 2 nón bảo hiểm nửa đầu (trắng, đen) + áo mưa – đúng nhà có xe dắt vô."""
    k(c, hcn(x, y, 340, 22, 4), GO_SANG)
    for i in range(3):
        c.drawCircle(x + 50 + i * 140, y + 11, 5, to(VN))
    non_bao_hiem(c, x + 50, y + 20, 0xFFF4F4F2, 1, 60)
    non_bao_hiem(c, x + 190, y + 20, 0xFF26262A, 1, 60)
    ao = poly([(x + 282, y + 14), (x + 327, y + 14), (x + 346, y + 220), (x + 314, y + 236), (x + 292, y + 224), (x + 264, y + 236)])
    k(c, ao, 0xFF7CC08A, LN_NHO, corner=14)                                                     # áo mưa tiện lợi
    c.drawLine(x + 304, y + 40, x + 308, y + 210, net(2, toi(0xFF7CC08A, 0.8)))


def thung_mi(c, x, y_day, w=170, h=96):
    """thùng carton mì gói (nâu, băng đỏ-vàng, hình tô mì)."""
    khoi_hop(c, x, y_day, w, h, 18, 0xFFC9A26E, nap=0xFFD8B884)
    c.drawRect(skia.Rect.MakeXYWH(x + 2, y_day - h + 18, w - 4, 26), to(0xFFD8352B))
    c.drawRect(skia.Rect.MakeXYWH(x + 2, y_day - h + 44, w - 4, 6), to(0xFFF2C14E))
    k(c, oval(x + w * 0.72, y_day - 26, 22, 12), 0xFFF4F4EE, 1.4)
    c.drawPath(oval(x + w * 0.72, y_day - 30, 16, 6), to(0xFFF2C14E))
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 17)
    c.drawString('MÌ', x + 12, y_day - h + 38, f, to(0xFFFFFFFF))
    c.drawLine(x + w / 2, y_day - h - 18, x + w / 2, y_day - h, net(3, 0xFFB08A58))         # băng keo


def ket_nuoc(c, x, y_day, w=150, h=70):
    """két nhựa đỏ đựng chai nước ngọt (thấy nắp chai)."""
    for i in range(5):
        k(c, hcn(x + 10 + i * 27, y_day - h - 22, 20, 30, 6), 0xFF5E3A22, 1.4)
        c.drawCircle(x + 20 + i * 27, y_day - h - 22, 7, to(0xFFD8352B))
    k(c, hcn(x, y_day - h, w, h, 6), 0xFFC8352B)
    for i in range(3):
        k(c, hcn(x + 14 + i * 44, y_day - h + 14, 34, 18, 6), 0xFF9E2620, 1.4)


def bao_gao(c, x, y_day, w=130, h=150):
    p = poly([(x, y_day), (x + w, y_day), (x + w - 8, y_day - h + 30), (x + w / 2 + 12, y_day - h), (x + w / 2 - 12, y_day - h),
              (x + 8, y_day - h + 30)])
    k(c, p, 0xFFF2EEE2, corner=18)
    c.save(); c.clipPath(p, doAntiAlias=True)
    for i in range(0, 200, 12):
        c.drawLine(x - 20, y_day - h + i, x + w + 20, y_day - h + i, net(1.2, 0xFFDCD6C6))
    c.restore()
    c.drawLine(x + w / 2 - 14, y_day - h + 8, x + w / 2 + 14, y_day - h + 8, net(4, 0xFFC8352B))   # dây buộc
    k(c, hcn(x + 18, y_day - h * 0.62, w - 36, 44, 4), 0xFF4E9A3A, 1.4)
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 22)
    c.drawString('GẠO', x + w / 2 - 24, y_day - h * 0.62 + 31, f, to(0xFFFFFFFF))


def binh_gas(c, x, y_day, w=96, h=170):
    """bình gas dự phòng (đỏ, vai tròn, van + quai)."""
    k(c, hcn(x + 6, y_day - 18, w - 12, 18, 4), toi(0xFFC8352B, 0.8), LN_NHO)          # đế
    than = skia.Path(); than.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y_day - h + 20, w, h - 34), 34, 34))
    k(c, than, 0xFFC8352B)
    c.drawRect(skia.Rect.MakeXYWH(x + 8, y_day - h + 40, 12, h - 80), to(0x30FFFFFF))
    k(c, hcn(x + 8, y_day - h * 0.55, w - 16, 34, 3), 0xFFF4F4EE, 1.4)
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 14)
    c.drawString('GAS', x + w / 2 - 15, y_day - h * 0.55 + 23, f, to(0xFFC8352B))
    k(c, hcn(x + w / 2 - 14, y_day - h + 4, 28, 20, 4), 0xFFB9C0C4, 1.4)              # van
    q = skia.Path(); q.moveTo(x + 14, y_day - h + 30); q.quadTo(x + w / 2, y_day - h - 30, x + w - 14, y_day - h + 30)
    c.drawPath(q, net(9 + 2 * LN_NHO, VN)); c.drawPath(q, net(9, 0xFFC8352B))


def kho_tam(c):
    """'kho tạm' của tiệm chất ở hiên trong: thùng mì, két nước."""
    x0, yd = 800, 1062
    bong(c, poly([(x0 - 10, yd), (x0 + 184, yd), (x0 + 210, yd + 26), (x0 + 16, yd + 26)]), 0x26)
    thung_mi(c, x0, yd)
    thung_mi(c, x0 + 8, yd - 114)
    ket_nuoc(c, x0 + 14, yd - 228, 150, 60)
    # 29/11: bỏ bình gas + bao gạo (không ai để ở phòng khách) – hàm vẫn giữ cho phim trường bếp/tiệm


def dep_to_ong(c, x, y, Lg=96, mau=0xFFF0DE9C):
    """dép tổ ong kiểu lê (theo ảnh mẫu): màu vàng kem, đế xuồng dày dần về gót, quai bản to phủ mu bàn chân
    đục lỗ hình thoi, hở mũi, hở gót (không quai hậu). Nhìn ngang, mũi quay phải; (x, y) = gót, đáy đế."""
    de = poly([(x, y), (x + Lg, y), (x + Lg - 2, y - 9), (x + 30, y - 13), (x + 2, y - 20)])
    k(c, de, toi(mau, 0.9), 1.8, corner=5)
    c.drawLine(x + 6, y - 6, x + Lg - 6, y - 4, net(1.4, toi(mau, 0.72)))            # rãnh đế
    q = skia.Path(); q.moveTo(x + 30, y - 13)                                       # quai bản to
    q.quadTo(x + 38, y - 44, x + 62, y - 40); q.quadTo(x + 80, y - 36, x + Lg - 16, y - 10); q.close()
    k(c, q, mau, 1.8)
    c.save(); c.clipPath(q, doAntiAlias=True)
    for r in range(4):                                                              # lỗ tổ ong hình thoi
        for i in range(8):
            cx = x + 34 + i * 7 + (r % 2) * 3.5; cy = y - 16 - r * 7
            c.drawPath(poly([(cx, cy - 2.6), (cx + 2.4, cy), (cx, cy + 2.6), (cx - 2.4, cy)]), to(toi(mau, 0.62)))
    c.restore()


def _quai(c, p0, p1, w, col):
    """quai dép có viền (nét nâu ngoài + màu trong) – không để nét trơ."""
    c.drawLine(*p0, *p1, net(w + 3, VN)); c.drawLine(*p0, *p1, net(w, col))


def _giay(c, x, y, loai, Lg=96):
    """1 chiếc giày/dép nhìn ngang, mũi quay phải. (x, y) = gót, mặt đáy đế. Logo vẽ TO, đậm để nhìn ra trên điện thoại."""
    if loai in ('nike', 'adidas', 'bitis'):
        than = {'nike': 0xFFF4F4F2, 'adidas': 0xFF26262A, 'bitis': 0xFF2E3F66}[loai]
        k(c, hcn(x, y - 13, Lg, 13, 6), 0xFFF4F4F2, 1.8)                         # đế trắng
        if loai == 'bitis':
            c.drawRect(skia.Rect.MakeXYWH(x + 3, y - 8, Lg - 6, 4), to(0xFFF08A24))
        p = skia.Path(); p.moveTo(x + 2, y - 12); p.lineTo(x + 4, y - 46); p.quadTo(x + 20, y - 53, x + 34, y - 46)
        p.quadTo(x + 58, y - 34, x + Lg - 16, y - 30); p.quadTo(x + Lg + 2, y - 25, x + Lg - 2, y - 12); p.close()
        k(c, p, than, 1.8)
        c.drawLine(x + 34, y - 44, x + 54, y - 34, net(2.4, 0xFFBFBFBF if loai != 'adidas' else 0xFF6A6A70))   # dây giày
        if loai == 'nike':                                                       # dấu móc to, đậm
            sw = skia.Path(); sw.moveTo(x + 14, y - 22)
            sw.quadTo(x + 16, y - 13, x + 34, y - 16); sw.lineTo(x + 70, y - 32)
            sw.lineTo(x + 34, y - 22); sw.quadTo(x + 20, y - 19, x + 14, y - 22); sw.close()
            c.save(); c.clipPath(p, doAntiAlias=True); c.drawPath(sw, to(0xFF1A1A1E)); c.restore()
        elif loai == 'adidas':                                                   # 3 sọc trắng dày, xiên
            c.save(); c.clipPath(p, doAntiAlias=True)
            for i in range(3):
                c.drawPath(poly([(x + 30 + i * 12, y - 14), (x + 37 + i * 12, y - 14), (x + 47 + i * 12, y - 36), (x + 40 + i * 12, y - 36)]),
                           to(0xFFF4F4F2))
            c.restore()
        else:                                                                    # Biti's Hunter: gót cam + chữ đỏ trên nền trắng
            k(c, hcn(x + 2, y - 46, 14, 32, 4), 0xFFF08A24, 1.4)
            k(c, hcn(x + 28, y - 34, 50, 16, 5), 0xFFF4F4F2, 1.4)
            f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 13)
            c.drawString("biti's", x + 31, y - 21.5, f, to(0xFFD8352B))
    elif loai == 'bitis_quai':                                                  # dép quai hậu Biti's (hồng) – đủ nét
        k(c, hcn(x, y - 13, Lg - 12, 13, 5), 0xFFF2A0B8, 1.8)
        for qx in (x + 24, x + 52):
            _quai(c, (qx, y - 12), (qx + 10, y - 34), 6, 0xFFE0708E)
        _quai(c, (x + 30, y - 30), (x + 60, y - 30), 5, 0xFFE0708E)
        hau = skia.Path(); hau.addArc(skia.Rect.MakeXYWH(x - 2, y - 40, 30, 34), 170, 130)
        c.drawPath(hau, net(8, VN)); c.drawPath(hau, net(5, 0xFFE0708E))
        f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 10)
        c.drawString("biti's", x + 46, y - 3, f, to(0xFFFFFFFF))
    elif loai == 'to_ong':
        dep_to_ong(c, x, y, Lg)
    else:                                                                       # dép kẹp đỏ
        k(c, hcn(x, y - 10, Lg - 10, 10, 4), 0xFFC0463E, 1.8)
        _quai(c, (x + 24, y - 10), (x + 48, y - 28), 4, 0xFFC0463E); _quai(c, (x + 72, y - 10), (x + 48, y - 28), 4, 0xFFC0463E)


def ke_dep(c, x=526, y_day=1056, w=250):
    """kệ giày dép 3 ngăn (nhựa trắng sữa): giày thể thao trên, giày/dép quai giữa, dép đi trong nhà dưới."""
    cao = 250
    tang = (y_day - 172, y_day - 90, y_day - 8)
    for lx in (x, x + w - 12):
        k(c, hcn(lx, y_day - cao, 12, cao, 3), 0xFFD9D3C4, LN_NHO)
    k(c, hcn(x, y_day - cao, w, 12, 3), 0xFFE9E4D8, LN_NHO)
    hang = (('nike', 'adidas'), ('bitis', 'bitis_quai'), ('to_ong', 'kep'))
    for yy, (a, b) in zip(tang, hang):
        for i, loai in enumerate((a, b)):
            gx = x + 14 + i * 116
            _giay(c, gx + 8, yy - 4, loai)                                       # chiếc phía sau (lệch nhẹ)
            _giay(c, gx, yy, loai)
        k(c, hcn(x, yy, w, 10, 3), 0xFFE9E4D8, LN_NHO)


def vong_gap(c, x=960, y_day=1060):
    """võng xếp gấp gọn dựng sát tường (ban đêm nhường chỗ đậu xe): 4 ống inox + cuộn lưới xanh."""
    bong(c, oval(x + 40, y_day + 4, 70, 12), 0x26)
    for dx in (0, 16, 50, 66):
        _ong(c, (x + dx, y_day), (x + dx + 22, y_day - 430), 7, INOX)
    k(c, poly([(x + 10, y_day - 90), (x + 70, y_day - 90), (x + 84, y_day - 360), (x + 26, y_day - 360)]), LUOI, LN_NHO, corner=14)
    for i in range(6):
        c.drawLine(x + 18 + i * 2, y_day - 110 - i * 40, x + 74 + i * 2, y_day - 110 - i * 40, net(1.6, 0xFF2E8A3E))
    k(c, hcn(x + 14, y_day - 236, 70, 14, 5), 0xFFC9C3B4, LN_NHO)


def xe_truoc(c, x, y_day, s=1.1, loai='wave'):
    """xe máy NHÌN TỪ ĐẦU XE (đậu dọc: dắt thẳng từ cửa vô, đầu xe hướng ra máy quay)."""
    def P(u, v):
        return (x + u * s, y_day - v * s)
    mau = 0xFFE5532D if loai == 'wave' else 0xFF9E1E2E
    yem = 0xFFF3EAD2 if loai == 'wave' else mau
    bong(c, oval(x + 20 * s, y_day + 4, 120 * s, 20 * s), 0x30)
    q = P(-62, 300); k(c, hcn(q[0], q[1], 124 * s, 40 * s, 18 * s), 0xFF2E2B2A)               # yên phía sau
    q = P(-70, 270); k(c, hcn(q[0], q[1], 140 * s, 70 * s, 14 * s), toi(mau, 0.85))           # ốp thân sau
    _ong(c, P(70, 150), P(110, 120), 9 * s, 0xFF8C93A0)                                        # ống pô lấp ló
    ym = skia.Path(); ym.moveTo(*P(-78, 120)); ym.quadTo(*P(-86, 230), *P(-46, 300)); ym.lineTo(*P(46, 300))
    ym.quadTo(*P(86, 230), *P(78, 120)); ym.quadTo(*P(0, 100), *P(-78, 120)); ym.close()
    k(c, ym, yem)                                                                               # yếm chắn chân
    if loai == 'airblade':
        for sx in (-1, 1):
            c.drawPath(poly([P(sx * 30, 270), P(sx * 58, 250), P(sx * 56, 210), P(sx * 26, 236)]), to(0xFF2A2A2E))
    q = P(-20, 104); k(c, hcn(q[0], q[1], 40 * s, 104 * s, 18 * s), 0xFF2A2A2E)               # bánh trước
    c.drawLine(*P(0, 100), *P(0, 6), net(3, 0xFF4A4A52))
    for sx in (-1, 1):
        _ong(c, P(sx * 28, 100), P(sx * 26, 300), 7 * s, 0xFFB9C0C4)                          # phuộc
    de = skia.Path(); de.moveTo(*P(-34, 70)); de.quadTo(*P(-36, 124), *P(0, 128)); de.quadTo(*P(36, 124), *P(34, 70))
    de.lineTo(*P(24, 72)); de.quadTo(*P(22, 112), *P(0, 114)); de.quadTo(*P(-22, 112), *P(-24, 72)); de.close()
    k(c, de, mau, LN_NHO)                                                                       # dè trước
    dau = skia.Path(); dau.moveTo(*P(-70, 330)); dau.quadTo(*P(-64, 392), *P(0, 398)); dau.quadTo(*P(64, 392), *P(70, 330))
    dau.quadTo(*P(0, 300), *P(-70, 330)); dau.close()
    k(c, dau, mau)                                                                              # ốp đầu
    if loai == 'wave':
        k(c, oval(*P(0, 350), 30 * s, 22 * s), 0xFFF6E7A0, LN_NHO)
    else:
        k(c, poly([P(-48, 344), P(48, 344), P(30, 324), P(-30, 324)]), 0xFFF6E7A0, LN_NHO)
    for sx in (-1, 1):
        k(c, oval(*P(sx * 62, 340), 9 * s, 7 * s), 0xFFF2A12E, LN_NHO)                       # xi nhan
    _ong(c, P(-118, 392), P(118, 392), 8 * s, 0xFF2E2B2A)                                      # ghi đông
    for sx in (-1, 1):
        q = P(sx * 118 - 18, 400); k(c, hcn(q[0], q[1], 36 * s, 16 * s, 8 * s), 0xFF2E2B2A, LN_NHO)
        c.drawLine(*P(sx * 70, 396), *P(sx * 92, 450), net(3.5, 0xFF2E2B2A))
        k(c, oval(*P(sx * 96, 462), 20 * s, 14 * s), 0xFF2E2B2A, LN_NHO)                     # gương
        c.drawPath(oval(*P(sx * 96, 462), 13 * s, 8 * s), to(0xFF8FAFC2))
    q = P(-40, 116); k(c, hcn(q[0], q[1], 80 * s, 26 * s, 3), 0xFFF4F4EE, LN_NHO)             # biển số
    q = P(0, 96); chu(c, '65-F1' if loai == 'wave' else '65-B1', q[0], q[1], 15 * s, 0xFF2A2A2E)


def ve_phong_khach(c, gio='trua', lop=None):
    """lop: tập đồ bật/tắt – 'vong' (võng giăng), 'xe' (2 xe máy đậu, võng gấp).
    Mặc định: ngày = {'vong'}, đêm = {'xe'}."""
    if lop is None:
        lop = {'xe'} if gio == 'dem' else set()        # võng đã bỏ (vướng) – còn hàm để dùng phim trường khác
    tuong_hai_mau(c)
    san_gach(c, 'men_trang')                 # 29/11 chốt: gạch men trắng vân đá (bỏ hoa 4 cánh giống Hẻm Chibi)
    bong_gio(c, 120, 1040); bong_gio(c, 2190, 2800)
    for x in (560, 1620, 2460):
        den_tuyp(c, x)
    # mảng nắng phẳng từ phía tiệm rọi vào (ban ngày)
    if gio != 'dem':
        c.drawPath(poly([(CUA_X0, TUONG_SAN), (CUA_X1, TUONG_SAN), (CUA_X1 + 380, 1700), (CUA_X0 - 160, 1700)]), to(0x30FFF4C8))
    # ---- GÓC 1 (hiên trong: chỗ để dép, nón, đậu xe, giăng võng – KHÔNG đặt bàn thờ)
    tiem_qua_cua(c)
    dong_ho(c, 980, 240)
    lich_bloc(c, 880, 330)
    choi_long_ga(c, 40, 1050)
    moc_non(c)
    ke_dep(c)
    kho_tam(c)
    if 'vong' in lop:                                          # võng NGANG song song tường (nhìn nghiêng như ảnh mẫu)
        vong_xep(c, tx=420, ty=1300, dai=640, ax=1.0, ay=0.0)
    if 'vong_gap' in lop:
        vong_gap(c)
    if 'vong_doc' in lop:                                      # bản thử võng dọc (xiên phối cảnh) – để so
        vong_xep(c)
    if 'xe' in lop:                                           # dắt thẳng từ cửa vô -> đậu dọc, đầu xe ra ngoài
        xe_truoc(c, 200, 1150, 1.08, 'wave')                  # xe Wave của Ba
        xe_truoc(c, 420, 1210, 1.10, 'airblade')              # xe Air Blade của Má
    # ---- GÓC 2
    anh_cuoi(c)
    hoanh_phi(c)
    top = tu_tho(c)
    do_tren_ban_tho(c, top)
    giay_khen(c)
    cay_chau(c, 2080, 1092)
    ve_quat(c, 1215, 1098, px('quat_dung'))
    # ---- GÓC 3 (tivi ở bức tường thứ 4, phía máy quay: người ngồi salon xem tivi = quay mặt ra khán giả)
    tu_kinh(c)
    tranh_theu(c, 2545, 300, 280, 166)
    # 29/11: bỏ quạt treo + công tắc/nẹp điện theo ý người dùng (hàm vẫn giữ)
    cau_thang(c)
    # 29/11: bỏ bộ salon theo ý người dùng – góc 3 để trống sàn cho diễn (hàm bo_salon() vẫn giữ)
    # 29/11: bỏ bàn trà đứng trước salon (vướng lối đi, như ghế giữa đường) – hàm ban_tra() vẫn giữ
    # góc trong (phía nhà sau) tối hơn một chút – mảng phẳng
    phu_gio(c, gio)
    if gio == 'dem':
        # đèn đỏ + đèn tuýp vẫn sáng khi phủ đêm
        for x in (560, 1620, 2460):
            den_tuyp(c, x)
        den_do(c, 1390 + 26, top_tu_tho() - 14, 16); den_do(c, 1390 + 460 - 26, top_tu_tho() - 14, 16)


def top_tu_tho(y_day=1052):
    return y_day - px('tu_tho') + 4


# =================================================================== xem thử
def bong_bong(c, s, x, y, w, tail, nhan=None):
    """bong bóng thoại trắng nhỏ, chữ khoá tô đỏ: nhan = cụm chữ cần tô."""
    h = 96
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 26, 26))
    t = poly([(tail[0] - 18, y + h - 2), (tail[0] + 18, y + h - 2), tail])
    c.drawPath(p, to(0xFFFFFFFF)); c.drawPath(t, to(0xFFFFFFFF))
    c.drawPath(p, net(4, 0xFF3B2A22)); c.drawLine(tail[0] - 18, y + h, tail[0], tail[1], net(4, 0xFF3B2A22)); c.drawLine(tail[0] + 18, y + h, tail[0], tail[1], net(4, 0xFF3B2A22))
    c.drawRect(skia.Rect.MakeXYWH(tail[0] - 15, y + h - 6, 30, 6), to(0xFFFFFFFF))
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 40)
    tong = f.measureText(s); cx = x + (w - tong) / 2
    if nhan and nhan in s:
        a, b = s.split(nhan, 1)
        for part, col in ((a, 0xFF3B2A22), (nhan, 0xFFD8352B), (b, 0xFF3B2A22)):
            c.drawString(part, cx, y + 62, f, to(col)); cx += f.measureText(part)
    else:
        c.drawString(s, cx, y + 62, f, to(0xFF3B2A22))


def _dat_nguoi(c, vt):
    from nhan_vat import NV
    S, G = SCALE_TRONG, G_DUNG
    for ma, x, tt in vt:
        bong_chan(c, x, G, NV[ma]['T'] * S * 0.22)
        ve_nv(c, ma, x, G, scale=S, L=L_NV, tt=tt)


MAT_SALON = 1262 - int(HN * 0.40) - 30


def _ngoi_salon(c, ma, x, tt):
    ve_nv(c, ma, x, MAT_SALON, scale=SCALE_TRONG, L=L_NV, tt=dict(tt, ngoi=True))


def ve_ca_nha(c):
    _dat_nguoi(c, [('ma', 300, dict(bc='lau_ca')), ('ut', 940, {}), ('ngoai', 1250, {}), ('ba', 1990, dict(bc='so'))])
    _dat_nguoi(c, [('bao', 2560, dict(bc='vui'))])
    bong_bong(c, 'Nói nhỏ thôi, má bây nghe!', 1350, 300, 700, (1900, 470), nhan='má bây')


def ve_ca_nha_dem(c):
    _dat_nguoi(c, [('ba', 680, dict(bc='cuoi_guong')), ('ma', 1250, dict(bc='gian'))])
    _dat_nguoi(c, [('bao', 2560, dict(bc='so'))])
    bong_bong(c, 'Mấy giờ rồi mới về?!', 1120, 300, 560, (1250, 470), nhan='Mấy giờ')


def main():
    for gio, ten in (('trua', 'phong-khach.png'), ('dem', 'phong-khach-dem.png')):
        s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFFFFFFF)
        ve_phong_khach(c, gio)
        s.makeImageSnapshot().save(os.path.join(DIR, ten), skia.kPNG)
        ten_thu = 'phong-khach-thu.png' if gio == 'trua' else 'phong-khach-dem-thu.png'
        xuat_thu(s, ve_ca_nha if gio == 'trua' else ve_ca_nha_dem, os.path.join(DIR, ten_thu),
                 nhan=('GÓC 1 – hiên trong', 'GÓC 2 – gian thờ', 'GÓC 3 – sinh hoạt'), vach=(gio == 'trua'))
    print('phong-khach xong')


if __name__ == '__main__':
    main()
