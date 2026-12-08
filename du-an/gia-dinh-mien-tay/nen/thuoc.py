"""THƯỚC PHIM TRƯỜNG – tỉ lệ chung cho mọi nền của series Gia đình miền Tây (chốt 29/11/2026).
Học từ Hẻm Chibi: dựng như SÂN KHẤU – góc máy rộng cố định, người nhỏ, đồ đạc to đúng cỡ.

Khổ nền: 3240×1920 (= 3 khung dọc 1080×1920 đặt cạnh nhau → 3 GÓC MÁY, lia ngang được).
Mọi kích thước đồ vật tính theo đơn vị HN = chiều cao người lớn trên hình (Ba/Má ≈ 540 px).

    Trong nhà: người lớn ≈ 28% khung (540 px), con nít 13 tuổi ≈ 25%, bé Út ≈ 18%  → SCALE_TRONG
    Ngoài trời: người lớn ≈ 20% khung                                             → SCALE_NGOAI
    Đường chân tường (tường gặp sàn): y = TUONG_SAN (≈ 53%)
    Đường chân nhân vật: y = G_DUNG (≈ 69%), cho phép G_DUNG ± 60 khi đứng trước/sau
    Vùng trống dưới đáy (nút YouTube đè lên): y > VUNG_AN_TOAN (≈ 76%) – chỉ có sàn, không đặt gì quan trọng
    Vùng bong bóng thoại: y < VUNG_THOAI (≈ 20%) – trần nhà, đèn, phần trên tường (ít chi tiết)
"""
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, poly, oval, toi  # noqa: E402

W, H = 3240, 1920
KHUNG = 1080                       # bề ngang 1 góc máy 9:16
TUONG_SAN = 1010
G_DUNG = 1330
VUNG_AN_TOAN = 1460
VUNG_THOAI = 380

HN = 540                           # chiều cao người lớn (đơn vị đo đồ vật)
SCALE_TRONG = 0.73                 # Ba T=740 → 540
SCALE_NGOAI = 0.53                 # Ba → ~390 (20%)
L_NV = 4.0                         # nét nhân vật khi thu nhỏ trong cảnh

# nét nền: mảnh hơn + nâu nhạt hơn nhân vật để người nổi lên (luật nét 3 cấp)
VN = 0xFF5A4433
LN = 3.5
LN_NHO = 2.2

# ---- bảng kích thước đồ vật (bội số của HN) – dùng khi vẽ phim trường mới
CO = dict(
    cua_di=1.60,        # chiều cao cửa đi
    cua_rong=0.62,      # bề ngang 1 ô cửa đi
    tu_lanh=1.35,
    tu_tho=0.95,        # tủ thờ (tới mặt bàn thờ)
    ke_tivi=0.42,
    tivi_rong=0.80,
    ghe_tua=0.80,       # tựa lưng ghế salon
    mat_ghe=0.40,
    ban_tra=0.36,
    quat_dung=1.05,
    bac_thang=0.15,     # chiều cao 1 bậc thang
    xe_may=0.76,        # chiều cao xe máy tới tay lái (xe_may(..., s=1.6))
    cay_mit=3.5,
)


def px(ten):
    return CO[ten] * HN


# =================================================================== bút nền
def k(c, path, col, w=LN, corner=0):
    c.drawPath(path, to(col, corner)); c.drawPath(path, net(w, VN, corner))


def hcn(x, y, w, h, r=0):
    p = skia.Path()
    if r:
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r))
    else:
        p.addRect(skia.Rect.MakeXYWH(x, y, w, h))
    return p


def chu(c, s, x, y, size, col, dam=True, giua=True, font='Segoe UI'):
    f = skia.Font(skia.Typeface(font, skia.FontStyle.Bold() if dam else skia.FontStyle.Normal()), size)
    w = f.measureText(s)
    c.drawString(s, x - (w / 2 if giua else 0), y, f, to(col))
    return w


def khoi_hop(c, x, y_day, w, h, sau, mat, nap=None, w_net=LN):
    """Đồ vật dạng hộp nhìn hơi từ trên xuống: mặt trước (x, y_day-h, w, h) + nắp trên dày `sau`."""
    nap = nap or sang(mat, 1.10)
    k(c, poly([(x, y_day - h), (x + 18, y_day - h - sau), (x + w - 18, y_day - h - sau), (x + w, y_day - h)]), nap, w_net)
    k(c, hcn(x, y_day - h, w, h), mat, w_net)


def sang(col, k_=1.12):
    a = (col >> 24) & 255
    r, g, b = [min(255, int(((col >> s) & 255) * k_)) for s in (16, 8, 0)]
    return (a << 24) | (r << 16) | (g << 8) | b


def bong(c, path, dam=0x24):
    """bóng mảng phẳng (KHÔNG blur) – dùng cho bóng dưới đồ vật, góc phòng."""
    c.drawPath(path, to((dam << 24) | 0x2A1A10))


def bong_chan(c, X, G, rong, dam=0x30):
    c.drawPath(oval(X, G + 4, rong, rong * 0.18), to((dam << 24) | 0x2A1A10))


def phu_gio(c, gio='trua'):
    """phủ màu theo giờ – 1 lớp màu phẳng trong suốt, không gradient."""
    m = dict(trua=None, chieu=0x22FF8C2A, dem=0x55203560, sang_som=0x18A0C8FF).get(gio)
    if m:
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), to(m))


# =================================================================== tường + sàn dùng chung
def tuong_hai_mau(c, tren=0xFFEDE3CC, chan=0xFF9CC2B4, chan_cao=330, tran=0xFFD8CDB8):
    """tường sơn 2 màu kiểu nhà miền Tây: trên kem, chân tường xanh ngọc + nẹp."""
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, TUONG_SAN), to(tren))
    c.drawRect(skia.Rect.MakeLTRB(0, TUONG_SAN - chan_cao, W, TUONG_SAN), to(chan))
    c.drawRect(skia.Rect.MakeLTRB(0, TUONG_SAN - chan_cao - 14, W, TUONG_SAN - chan_cao), to(toi(chan, 0.86)))
    c.drawLine(0, TUONG_SAN - chan_cao - 14, W, TUONG_SAN - chan_cao - 14, net(LN_NHO, VN))
    c.drawLine(0, TUONG_SAN - chan_cao, W, TUONG_SAN - chan_cao, net(LN_NHO, VN))
    # trần + đà
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 46), to(tran))
    c.drawLine(0, 46, W, 46, net(LN, VN))
    # vệt ố nhẹ (phẳng) cho tường có tuổi


def san_gach_bong(c, nen=0xFFE4D7BF, vach=0xFFCDBB9E, hoa1=0xFFC9A08E, hoa2=0xFF95ADA6, so_hang=7):
    """sàn gạch bông phối cảnh 1 điểm tụ (điểm tụ trên cao giữa nền) – hoa văn mờ để người nổi."""
    import math
    c.drawRect(skia.Rect.MakeLTRB(0, TUONG_SAN, W, H), to(nen))
    vp_x, vp_y = W / 2, -900.0
    kk = (H - vp_y) / (TUONG_SAN - vp_y)

    def x_tai(x0, y):           # đường dọc từ (x0, TUONG_SAN) chạy về phía người xem
        t = (y - vp_y) / (TUONG_SAN - vp_y)
        return vp_x + (x0 - vp_x) * t

    ys = [TUONG_SAN + (H - TUONG_SAN) * ((i / so_hang) ** 1.25) for i in range(so_hang + 1)]
    buoc = 190
    xs = [vp_x + i * buoc for i in range(-12, 13)]
    # hoa văn ở tâm từng viên (hình thoi 4 cánh, co theo phối cảnh)
    for j in range(so_hang):
        y0, y1 = ys[j], ys[j + 1]; ym = (y0 + y1) / 2
        for i in range(len(xs) - 1):
            xm = (x_tai(xs[i], ym) + x_tai(xs[i + 1], ym)) / 2
            sx = (x_tai(xs[i + 1], ym) - x_tai(xs[i], ym)) * 0.16
            sy = (y1 - y0) * 0.16
            col = hoa1 if (i + j) % 2 else hoa2
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                c.drawPath(oval(xm + dx * sx * 1.1, ym + dy * sy * 1.1, sx * 0.62, sy * 0.62), to(col & 0x50FFFFFF))
            c.drawPath(oval(xm, ym, sx * 0.35, sy * 0.35), to(sang(nen, 1.04)))
    for x0 in xs:
        c.drawLine(x0, TUONG_SAN, x_tai(x0, H), H, net(LN_NHO, vach))
    for y in ys[1:]:
        c.drawLine(0, y, W, y, net(LN_NHO, vach))
    c.drawLine(0, TUONG_SAN, W, TUONG_SAN, net(LN, VN))
    _ = kk, math


def den_tuyp(c, x, y=118, dai=300):
    c.drawLine(x - dai * 0.3, 46, x - dai * 0.3, y - 8, net(2, VN)); c.drawLine(x + dai * 0.3, 46, x + dai * 0.3, y - 8, net(2, VN))
    k(c, hcn(x - dai / 2, y - 12, dai, 22, 8), 0xFFD9D4C8)
    k(c, hcn(x - dai / 2 + 14, y + 4, dai - 28, 16, 8), 0xFFFFFCF0, LN_NHO)


# =================================================================== xem thử: lưới 3 góc máy + vạch chuẩn
def xuat_thu(surf_nen, ve_nguoi, out, nhan=('GÓC 1', 'GÓC 2', 'GÓC 3'), vach=True):
    """surf_nen: ảnh nền 3240×1920; ve_nguoi(c): vẽ nhân vật lên canvas khổ rộng.
    Xuất: hàng trên = 3 khung 9:16 có người; hàng dưới = cùng khung + vạch chuẩn."""
    img = surf_nen.makeImageSnapshot()
    full = skia.Surface(W, H); cf = full.getCanvas(); cf.drawImage(img, 0, 0); ve_nguoi(cf)
    fi = full.makeImageSnapshot()
    S = 0.5
    gw, gh = int(KHUNG * S), int(H * S)
    out_s = skia.Surface(gw * 3 + 40 * 4, (gh + 70) * (2 if vach else 1) + 20)
    co = out_s.getCanvas(); co.clear(0xFFFFFFFF)
    for row in range(2 if vach else 1):
        for i in range(3):
            x0 = 40 + i * (gw + 40); y0 = 60 + row * (gh + 70)
            co.save(); co.translate(x0, y0); co.scale(S, S)
            co.clipRect(skia.Rect.MakeWH(KHUNG, H))
            co.drawImage(fi, -i * KHUNG, 0)
            if row == 1:
                for y, col, ten in ((VUNG_THOAI, 0xCC2E86DE, 'vùng thoại'), (TUONG_SAN, 0xCC27AE60, 'chân tường 53%'),
                                    (G_DUNG, 0xCCE74C3C, 'chân NV 69%'), (VUNG_AN_TOAN, 0xCC8E44AD, 'vùng nút YouTube 76%')):
                    co.drawLine(0, y, KHUNG, y, net(5, col))
                    chu(co, ten, 20, y - 12, 40, col, giua=False)
                co.drawRect(skia.Rect.MakeLTRB(0, VUNG_AN_TOAN, KHUNG, H), to(0x228E44AD))
                co.drawLine(KHUNG - 40, G_DUNG, KHUNG - 40, G_DUNG - HN, net(8, 0xCCE74C3C))
                chu(co, '1 HN', KHUNG - 130, G_DUNG - HN / 2, 40, 0xCCE74C3C, giua=False)
            co.restore()
            co.drawRect(skia.Rect.MakeXYWH(x0, y0, gw, gh), net(2, 0xFF888888))
            chu(co, nhan[i] + (' – vạch chuẩn' if row else ''), x0 + gw / 2, y0 - 16, 30, 0xFF333333)
    out_s.makeImageSnapshot().save(out, skia.kPNG)
    fi.save(out.replace('-thu.png', '-co-nguoi.png'), skia.kPNG)
