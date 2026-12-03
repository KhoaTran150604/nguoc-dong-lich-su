"""Storyboard tập 04 – "13 bậc thang" (kịch bản bản 4, duyệt 02/12).
    python sb_tap04.py → khung-tap04/kNN.png (1080x1920) + storyboard-tap04.png

Phim trường: nen/phong_thanh.py (phòng Thanh dọc 9:16) – MÀU BÌNH THƯỜNG (02/12 người dùng bỏ lớp tối; DEM=True để bật lại),
đèn bàn bật thì chừa mảng sáng vàng phẳng; ánh điện thoại / vệt xanh vẽ SAU lớp tối (tự phát sáng, không glow).
Số vàng góc phải = số bậc còn lại. Vạch vàng đứt = hướng mắt. Mũi tên cam = đường đi / đồ bay.
Đổi so với kịch bản: Thanh NGỒI XẾP BẰNG tựa đầu giường chơi game (không nằm ngửa) – dùng tư thế `ngoi` có sẵn.
Ngồi bàn = quay lưng ra máy: vẽ đầu sau gáy + lưng ghế đè lên (nhân vật chưa có mặt sau)."""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
from nhan_vat import ve_nv, net, to, oval, poly, NV, VI_TRI_TAY  # noqa: E402
import phong_thanh as PT  # noqa: E402
import tap03 as T3  # noqa: E402
import tap04 as T4  # noqa: E402
import hieu_ung as hu  # noqa: E402

W, H = 1080, 1920
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
CAM = dict(x0=0, y0=0, z=1.0)
TT = dict(men_phu=False, den=False, vo_banh=True)

DEM = False                 # 02/12: màu bình thường, không tắt đèn
TOI = 0xA8101A36            # lớp đêm phẳng (khi DEM=True)
TOI_DEN = 0x40101A36        # trong mảng đèn bàn


def _nen(tap_mo):
    s = skia.Surface(W * 2, H * 2); c = s.getCanvas(); c.scale(2, 2)
    PT.ve_phong_thanh(c, gio='toi', dong_ho_gio=(8, 0), tap_mo=tap_mo)
    return s.makeImageSnapshot()


NEN = {'dong': _nen(False), 'mo': _nen(True)}

# chỗ (mét)
TH_GIUONG = (-0.92, 3.30)      # ngồi xếp bằng trên nệm, tựa đầu giường
TH_GIUA = (0.05, 2.70)         # giữa phòng
TH_MEN = (-0.30, 3.15)         # cạnh giường, kéo mền
TH_GHE = (0.22, 3.30)          # ngồi ghế (quay lưng)
MA_CUA = (1.10, 3.88)          # trong ô cửa, đầu cầu thang
MA_BAN = (0.66, 3.22)          # đứng cạnh bàn, bên phải Thanh
NEM = 0.54                     # mặt nệm (m)


# ------------------------------------------------------------------ máy quay + lớp đêm
def cam(c, nen='dong', cx=W / 2, cy=H / 2, z=1.0):
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    CAM.update(x0=x0, y0=y0, z=z)
    c.drawImageRect(NEN[nen], skia.Rect.MakeXYWH(x0 * 2, y0 * 2, w * 2, h * 2), skia.Rect.MakeWH(W, H), LOC)
    c.save(); c.scale(z, z); c.translate(-x0, -y0)
    if TT['men_phu']:
        men_phu(c)
    if TT['vo_banh']:
        for i, (x, z_, g) in enumerate(((-0.75, 3.05, -30), (-1.05, 2.85, 20), (-0.70, 3.55, 70))):
            sx, sy = PT.P(x, NEM + 0.02, z_)
            T3.bich_snack(c, sx, sy, s=0.28, L=2.0, mau=(0xFFF2A23A, 0xFFE5484D, 0xFF4FA3D8)[i], rach=True, goc=g)


def toi(c):
    """lớp đêm (gọi TRƯỚC ra(), trong hệ toạ độ thế giới).
    02/12 người dùng: để MÀU BÌNH THƯỜNG, không tắt đèn → tắt lớp đêm, chỉ giữ mảng sáng vàng nhạt của đèn bàn."""
    full = skia.Rect.MakeWH(W, H)
    if not DEM:
        if TT['den']:
            hx, hy = PT.P(0.38, 1.11, 3.88)
            non = poly([(hx - 10, hy), (hx + 14, hy - 6), PT.P(0.62, 0.755, 3.56), PT.P(-0.30, 0.755, 3.56)])
            c.save(); c.clipPath(non, doAntiAlias=True); c.drawRect(full, to(0x40FFD36B)); c.restore()
        return
    if TT['den']:
        hx, hy = PT.P(0.38, 1.11, 3.88)
        non = poly([(hx - 10, hy), (hx + 14, hy - 6), PT.P(0.62, 0.755, 3.56), PT.P(-0.30, 0.755, 3.56)])
        non.addPath(poly([PT.P(-0.30, 0.755, 3.56), PT.P(0.62, 0.755, 3.56), PT.P(0.70, 0.755, 4.0), PT.P(-0.35, 0.755, 4.0)]))
        c.save(); c.clipPath(non, skia.ClipOp.kDifference, True); c.drawRect(full, to(TOI)); c.restore()
        c.save(); c.clipPath(non, doAntiAlias=True); c.drawRect(full, to(TOI_DEN)); c.restore()
        c.save(); c.clipPath(non, doAntiAlias=True); c.drawRect(full, to(0x30FFD36B)); c.restore()
    else:
        c.drawRect(full, to(TOI))


def ra(c):
    c.restore()


def S(x, y):
    return ((x - CAM['x0']) * CAM['z'], (y - CAM['y0']) * CAM['z'])


def men_phu(c):
    """mền trải phủ gối (bản tập 04): mặt trên + mép thõng phía phòng, phồng chỗ gối."""
    y0 = NEM + 0.07
    PT.q(c, [(-1.36, y0, 2.95), (-0.50, y0, 2.95), (-0.50, y0 + 0.10, 3.75), (-0.52, y0, 3.98), (-1.36, y0 + 0.10, 3.75)],
         0xFFE9DCC0)
    PT.q(c, [(-0.48, NEM + 0.07, 2.95), (-0.48, NEM + 0.07, 3.98), (-0.48, 0.36, 3.98), (-0.48, 0.36, 2.95)], 0xFFDCCBA8)
    for z in (3.2, 3.45):
        c.drawLine(*PT.P(-1.3, y0 + 0.02, z), *PT.P(-0.52, y0 + 0.02, z + 0.05), net(2, 0xFFC4B08A))


def vet_xanh(c):
    """02/12 phòng sáng → ánh trên sàn không thấy: dấu lộ = GÓC ĐIỆN THOẠI ló ra mép mền, màn còn sáng xanh
    (điểm mù #31: lộ suốt từ cảnh 4 tới hết phim, Thanh và Má không ai nhìn trúng)."""
    a, b = PT.P(-0.62, NEM + 0.10, 3.62), PT.P(-0.62, NEM + 0.10, 3.86)
    d = PT.P(-0.46, NEM + 0.11, 3.80); e = PT.P(-0.46, NEM + 0.11, 3.62)
    than = poly([a, b, d, e])
    c.drawPath(than, to(0xFF2C3440)); c.drawPath(than, net(3, 0xFF15110E))
    mh = poly([PT.P(-0.60, NEM + 0.105, 3.645), PT.P(-0.60, NEM + 0.105, 3.84), PT.P(-0.48, NEM + 0.112, 3.78),
               PT.P(-0.48, NEM + 0.112, 3.645)])
    c.drawPath(mh, to(0xFF3FD2EE))
    for k_ in range(3):                                          # vạch sáng nhỏ = màn game đang chạy
        x0, y0 = PT.P(-0.57 + k_ * 0.03, NEM + 0.107, 3.70 + k_ * 0.03)
        c.drawCircle(x0, y0, 3, to(0xFFFFE066))
    c.drawPath(mh, net(2, 0xFF1C8FA6))


# ------------------------------------------------------------------ nhân vật
def nv(c, ma, xz, tt=None, y=0.0):
    sx, sy, sc = PT.dat(*xz)
    if y:
        sy = PT.P(xz[0], y, xz[1])[1]
    tt = dict(tt or {})
    if ma == 'bao':
        tt.setdefault('cam_dt', False)
        tt.setdefault('tay_kieu', 'buong')
    if not tt.get('ngoi'):
        c.drawPath(oval(sx, sy + 3, NV[ma]['T'] * sc * 0.2, NV[ma]['T'] * sc * 0.035), to(0x302A1A10))
    ve_nv(c, ma, sx, sy, scale=sc, L=4.0, tt=tt)
    Tp = NV[ma]['T'] * sc
    if tt.get('ngoi'):
        sy += Tp * NV[ma]['chan'] * 0.92
    hh = Tp / NV[ma]['dau']
    return dict(VI_TRI_TAY[ma], sx=sx, sy=sy, sc=sc, dau=(sx, sy - Tp * 1.0), hc=(sx, sy - Tp + hh / 2), hh=hh,
                mat=(sx, sy - Tp * 0.70), cam=(sx, sy - Tp * 0.62))


def gay_sau(c, r):
    """che mặt = đầu nhìn từ sau (tóc đen + chỏm vểnh)."""
    x, y = r['hc']; hh = r['hh']; hw = hh * 1.02
    c.drawPath(oval(x, y, hw / 2 * 1.02, hh / 2 * 1.02), to(0xFF2A2420))
    c.drawPath(oval(x, y + hh * 0.30, hw * 0.30, hh * 0.18), to(0xFFE9B994))
    c.drawPath(oval(x, y, hw / 2 * 1.02, hh / 2 * 1.02), net(4, 0xFF15110E))
    p = skia.Path(); p.moveTo(x - hw * 0.05, y - hh * 0.48); p.quadTo(x + hw * 0.05, y - hh * 0.72, x + hw * 0.18, y - hh * 0.62)
    c.drawPath(p, net(9, 0xFF2A2420))


def thanh_ghe(c, tt=None):
    sx, sy = PT.P(TH_GHE[0], 0.42, TH_GHE[1] + 0.05)
    _, _, sc = PT.dat(*TH_GHE)
    ve_nv(c, 'bao', sx, sy, scale=sc, L=4.0, tt=dict(dict(ngoi=True, cam_dt=False, tay_kieu='buong'), **(tt or {})))
    Tp = NV['bao']['T'] * sc; hh = Tp / NV['bao']['dau']
    sy2 = sy + Tp * NV['bao']['chan'] * 0.92
    r = dict(VI_TRI_TAY['bao'], sx=sx, sy=sy2, sc=sc, hc=(sx, sy2 - Tp + hh / 2), hh=hh, dau=(sx, sy2 - Tp))
    gay_sau(c, r)
    PT.ghe_nhua(c)                       # lưng ghế đè lên lưng Thanh
    return r


def ma_cau_thang(c, con, xoai=True, nhin=0.0):
    """Má trên cầu thang, còn `con` bậc: hạ thấp con*0.246 m, cắt ở sàn chiếu nghỉ."""
    a = PT.P(0.72, 2.1, PT.ZB); b = PT.P(1.42, 0, PT.ZB)
    san_y = b[1] - (b[1] - a[1]) * 0.10
    sx, sy, sc = PT.dat(*MA_CUA)
    sy += con * 0.246 * PT.F / MA_CUA[1]
    c.save(); c.clipRect(skia.Rect.MakeLTRB(a[0], a[1], b[0], san_y))
    ve_nv(c, 'ma', sx, sy, scale=sc, L=3.0, tt=dict(bc='thuong', tay_kieu='buong', tay={1: (70, 20)}, nhin=nhin))
    c.restore()
    if xoai:                                   # dĩa giơ cao qua lan can cho thấy
        hx, hy = VI_TRI_TAY['ma'][1]
        T4.dia_xoai(c, hx + 20, min(hy - 6, san_y - 30), s=sc * 0.95, L=2.5)
    return sx, sy - NV['ma']['T'] * sc


def mat_nhin(c, a, b):
    p = skia.Paint(Color=0xEEF2C200, StrokeWidth=7, Style=skia.Paint.kStroke_Style, AntiAlias=True,
                   PathEffect=skia.DashPathEffect.Make([22, 14], 0))
    c.drawLine(*a, *b, p); c.drawCircle(*b, 12, to(0xEEF2C200))


def mui_ten(c, pts, col=0xDDF08A24):
    p = skia.Path(); p.moveTo(*pts[0])
    p.quadTo(*pts[1], *pts[2]) if len(pts) == 3 else p.lineTo(*pts[-1])
    c.drawPath(p, net(12, col))
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    c.drawPath(poly([(x2 + math.cos(a) * 26, y2 + math.sin(a) * 26), (x2 + math.cos(a + 2.4) * 30, y2 + math.sin(a + 2.4) * 30),
                     (x2 + math.cos(a - 2.4) * 30, y2 + math.sin(a - 2.4) * 30)]), to(col))


def bb(c, s, x, y, duoi, **kw):
    return hu.bong_thoai(c, s, x, y, duoi, **kw)


def cua(c):
    return S(*PT.P(1.07, 1.2, PT.ZB))


def dt_tay(c, r, sang=True):
    """điện thoại nhỏ trong tay Thanh (màn sáng xanh phẳng)."""
    hx, hy = r[1]
    c.save(); c.translate(hx - 6, hy - 18); c.rotate(-8)
    c.drawRoundRect(skia.Rect.MakeXYWH(-26, -16, 52, 30), 6, 6, to(0xFF2C3440))
    if sang:
        c.drawRect(skia.Rect.MakeXYWH(-22, -13, 44, 24), to(0xFF5FE0F0))
    c.drawRoundRect(skia.Rect.MakeXYWH(-26, -16, 52, 30), 6, 6, net(3, 0xFF15110E))
    c.restore()


# ------------------------------------------------------------------ khung
def k01(c):
    """1 · Cận · Hook: mặt xanh lè trong phòng tối, game + loa ngoài Tí."""
    x, y = PT.P(TH_GIUONG[0], 1.0, TH_GIUONG[1])
    cam(c, cx=x + 40, cy=y - 30, z=2.6)
    r = nv(c, 'bao', TH_GIUONG, dict(ngoi=True, tay_kieu='dien_thoai', cam_dt=True, bc='vui', nhin=0.2), y=NEM)
    toi(c)
    dt_tay(c, r)
    ra(c)
    hu.chu_dan(c, '8 GIỜ TỐI', 'GIỜ HỌC BÀI', y=230)
    bb(c, '(loa ngoài) Lẹ lên **mậy**!', 760, 560, S(*r[1]), size=36, rong=520)
    bb(c, '**Chờ tao xíu!**', 360, 1500, S(*r['cam']), size=46, rong=560)
    hu.tuong_thanh(c, 'PẰNG PẰNG', 790, 1250, size=64, goc=8, col=0xFF5FE0F0)


def k02(c):
    """2a · Rộng · Bàn trống, tập đóng, đồng hồ 8:00 · Má vọng lên (cộp cộp) · Thanh gãi đầu."""
    cam(c)
    r = nv(c, 'bao', TH_GIUONG, dict(ngoi=True, tay_kieu='gai_gay', bc='so', nhin=0.9), y=NEM)
    toi(c)
    ra(c)
    bb(c, '**Thanh!** Má cắt xoài nè… **học bài chưa** con?', 600, 330, cua(c), size=38, rong=820)
    bb(c, 'Dạ **đang học** nè Má!', 420, 1560, S(*r['cam']), size=42, rong=620)
    hu.tuong_thanh(c, 'CỘP CỘP', 880, 1180, size=58, goc=8)
    mat_nhin(c, S(*r['mat']), cua(c))


def k03(c):
    """2b · Rộng · CẠCH (đặt dao) → số 13, dép đầu → 12 · "Mười ba bậc… kịp!"."""
    cam(c)
    r = nv(c, 'bao', TH_GIUONG, dict(ngoi=True, bc='ngac_nhien', nhin=0.9), y=NEM)
    toi(c)
    ra(c)
    T4.so_bac(c, 13)
    hu.tuong_thanh(c, 'CẠCH', 820, 640, size=62, goc=-6)
    hu.tuong_thanh(c, 'LẠCH BẠCH', 800, 1180, size=58, goc=6)
    bb(c, '(thì thầm) **Mười ba bậc**… kịp!', 460, 1560, S(*r['cam']), size=40, rong=760)


def k04(c):
    """3 · Cận điện thoại · nhét máy CÒN SÁNG xuống gối: game vẫn chạy, loa ngoài – Tí."""
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xFF1C2440))
    gx, gy = 540, 1180                                      # gối hoa (phẳng) + tay nhét
    c.drawPath(oval(gx, gy + 250, 520, 200), to(0xFFF8ECDD)); c.drawPath(oval(gx, gy + 250, 520, 200), net(6))
    T4.dt_game(c, 540, 980, 720, L=6)
    c.drawPath(oval(170, 1060, 90, 70), to(0xFFE9B994)); c.drawPath(oval(170, 1060, 90, 70), net(6))
    mui_ten(c, [(540, 700), (560, 860), (560, 1200)])
    T4.so_bac(c, 11)
    hu.chu_dan(c, 'MÀN HÌNH VẪN SÁNG', 'GAME VẪN CHẠY', y=420)


def k05(c):
    """4a · Rộng · ném vỏ bánh về thùng rác – TRƯỢT ra ngoài. BỘP!"""
    TT['vo_banh'] = False
    cam(c)
    r = nv(c, 'bao', TH_GIUA, dict(bc='so', tay={1: (150, 20)}, nhin=0.6))
    tx, ty = PT.P(0.64, 0.0, 3.62)
    for i, d in enumerate((-30, 0, 25)):
        T3.bich_snack(c, tx + 40 + d, ty + 10 + i * 6, s=0.30, L=2.0, mau=(0xFFF2A23A, 0xFFE5484D, 0xFF4FA3D8)[i], rach=True, goc=d)
    toi(c)
    ra(c)
    mui_ten(c, [S(*r[1]), (760, 820), S(tx + 40, ty)])
    T4.so_bac(c, 9)
    hu.tuong_thanh(c, 'BỘP!', 820, 1300, size=100, goc=-8)
    hu.icon(c, 'mo_hoi', *S(r['dau'][0] + 60, r['dau'][1] + 40), 1.2)


def k06(c):
    """4b · Rộng · lượm bỏ vô (PHỤP) → kéo mền trải phủ gối. Số 6."""
    TT['vo_banh'] = False; TT['men_phu'] = True
    cam(c)
    r = nv(c, 'bao', TH_MEN, dict(bc='so', tay={-1: (120, 30), 1: (110, 30)}, nhin=-0.8))
    toi(c)
    vet_xanh(c)
    ra(c)
    mui_ten(c, [S(*PT.P(-0.9, 0.7, 2.9)), (220, 900), S(*PT.P(-0.9, 0.75, 3.8))])
    T4.so_bac(c, 6)
    hu.tuong_thanh(c, 'PHỤP · PHẠCH', 560, 1560, size=60, goc=-4)


def k07(c):
    """4c · Cận mép mền 1s · VỆT XANH lọt ra – lộ suốt tới hết phim (điểm mù #31)."""
    x, y = PT.P(-0.40, 0.65, 3.72)
    cam(c, cx=x, cy=y + 80, z=3.0)
    toi(c)
    vet_xanh(c)
    ra(c)
    px, py = S(*PT.P(-0.54, NEM + 0.11, 3.72))
    mui_ten(c, [(540, 1250), (560, py + 200), (px + 20, py + 40)])
    hu.tuong_thanh(c, 'ĐIỆN THOẠI LÓ RA NÈ!', 540, 1330, size=58, goc=-4, col=0xFF5FE0F0)
    hu.chu_dan(c, 'LỘ SUỐT TỚI HẾT PHIM', None, y=320)


def k08(c):
    """5a · Cận cửa 1,5× · số 5: kẹp càng cua của Má ló lên sau lan can."""
    x, y = PT.P(1.07, 1.3, PT.ZB)
    cam(c, cx=x, cy=y, z=1.9)
    ma_cau_thang(c, 5, xoai=False)
    PT.cua_phong.__globals__  # (lan can vẽ trong nền)
    toi(c)
    ra(c)
    T4.so_bac(c, 5)
    hu.tuong_thanh(c, 'LẠCH BẠCH', 540, 420, size=62, goc=6)
    kx, ky = S(*PT.P(1.10, 0.25, PT.ZB))
    mui_ten(c, [(300, 1500), (330, ky + 120), (kx - 50, ky + 40)])
    hu.chu_dan(c, 'KẸP CÀNG CUA LÓ LÊN', None, y=1640)


def k09(c):
    """5b · Rộng · Thanh trượt vào ghế từ hông trái, bật đèn bàn TÁCH, mở tập PHẠCH. Số 4."""
    TT['den'] = True
    cam(c, 'mo')
    thanh_ghe(c)
    toi(c)
    vet_xanh(c)
    ra(c)
    mui_ten(c, [S(*PT.P(-0.30, 0.9, 3.1)), (300, 1060), S(*PT.P(0.15, 0.9, 3.3))])
    T4.so_bac(c, 4)
    hu.tuong_thanh(c, 'TÁCH!', 700, 760, size=96, goc=-6)
    hu.tuong_thanh(c, 'PHẠCH', 330, 820, size=60, goc=6)


def k10(c):
    """5c · Cận cửa 1,5× · số 2: nửa mặt Má + dĩa xoài nhô lên."""
    x, y = PT.P(1.07, 1.3, PT.ZB)
    cam(c, 'mo', cx=x, cy=y, z=1.9)
    ma_cau_thang(c, 2)
    toi(c)
    ra(c)
    T4.so_bac(c, 2)
    hu.chu_dan(c, 'DĨA XOÀI CÁT', None, y=1560)


def k11(c):
    """6 · Cận mặt Thanh (nền phẳng) · số 1: cắn bút, nhíu mày, 1 giọt mồ hôi."""
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xFFF2D27A))
    ve_nv(c, 'bao', 540, 2350, scale=2.6, L=7, tt=dict(bc='lau_ca', nhin=0.5, nghieng=-6, cam_dt=False, tay_kieu='buong'))
    c.drawLine(470, 1080, 300, 1240, net(26, 0xFF2A2420)); c.drawLine(470, 1080, 300, 1240, net(18, 0xFFE5484D))
    hu.icon(c, 'mo_hoi', 820, 560, 1.6)
    T4.so_bac(c, 1)
    hu.chu_dan(c, 'NHẠC NGƯNG', None, y=1700)


def k12(c):
    """7a · Rộng · 0: Má đứng cửa, mắt quét LƯỚT SÁT vệt xanh rồi dừng ở mền phẳng – lườm nửa mi."""
    cam(c, 'mo')
    m = nv(c, 'ma', (1.02, 3.70), dict(bc='lau_ca', tay_kieu='buong', tay={1: (70, 20)}, nhin=-0.8))
    hx, hy = m[1]; T4.dia_xoai(c, hx + 12, hy - 6, s=m['sc'] * 0.95, L=2.5)
    thanh_ghe(c)
    toi(c)
    vet_xanh(c)
    ra(c)
    a = S(*m['mat'])
    mat_nhin(c, a, S(*PT.P(-0.40, 0.45, 3.45)))
    mat_nhin(c, a, S(*PT.P(-0.95, 0.68, 3.20)))
    T4.so_bac(c, 0)
    bb(c, 'Ờ… học **dị** mới ngoan chớ.', 560, 330, S(*m['dau']), size=40, rong=760)
    hu.chu_dan(c, 'MẮT LƯỚT QUA MÁY', 'DỪNG Ở CÁI MỀN', y=1560)


def k13(c):
    """7b · Trung · Má đặt xoài lên bàn, xoa đầu · Thanh gãi đầu cám ơn."""
    x, y = PT.P(0.45, 1.0, 3.4)
    cam(c, 'mo', cx=x, cy=y, z=1.5)
    T4.dia_xoai(c, *PT.P(-0.15, 0.80, 3.70), s=0.38, L=2.5)
    m = nv(c, 'ma', (0.80, 3.42), dict(bc='vui', tay_kieu='buong', tay={-1: (160, 40)}, nhin=-0.6))
    r = thanh_ghe(c)
    toi(c)
    vet_xanh(c)
    ra(c)
    bb(c, '**Xoài cát** nè, ăn rồi học tiếp nghen.', 560, 300, S(*m['dau']), size=38, rong=800)
    bb(c, 'Dạ, con **cám ơn** Má!', 400, 1560, S(*r['hc']), size=40, rong=600)
    hu.chu_dan(c, '(Thanh gãi đầu)', None, y=1720)


def k14(c):
    """8 · Rộng · Má vừa tới cửa – giọng Tí oang oang từ dưới mền (chỗ góc điện thoại). Icon "!"."""
    cam(c, 'mo')
    T4.dia_xoai(c, *PT.P(-0.15, 0.80, 3.70), s=0.38, L=2.5)
    m = nv(c, 'ma', (1.05, 3.78), dict(bc='ngac_nhien', tay_kieu='buong', nhin=-0.9))
    r = thanh_ghe(c)
    toi(c)
    vet_xanh(c)
    ra(c)
    g = S(*PT.P(-0.48, 0.5, 3.75))
    bb(c, '(loa ngoài) **Thanh ơi vô lẹ!** Tụi nó gánh **hông nổi**!', 520, 1480, g, size=40, rong=900)
    hu.icon(c, '!', *S(m['dau'][0], m['dau'][1] - 30), 1.2)
    hu.icon(c, '!', *S(r['dau'][0], r['dau'][1] - 30), 1.2)
    hu.vach_rung(c, *g, r=110)


def k15(c):
    """9 · Rộng · Má lật mền rút điện thoại + bưng luôn dĩa xoài · không la."""
    TT['men_phu'] = False
    cam(c, 'mo')
    m = nv(c, 'ma', (0.10, 2.85), dict(bc='vui', tay_kieu='buong', cam_dt=True, tay={-1: (70, 20), 1: (60, 20)}, nhin=0.6))
    hx, hy = m[-1]; T4.dia_xoai(c, hx - 14, hy - 6, s=m['sc'] * 0.95, L=2.5)
    r = thanh_ghe(c)
    toi(c)
    ra(c)
    mui_ten(c, [S(*m['dau']), (900, 700), cua(c)])
    bb(c, '**Má đẻ ra mày** mà…', 560, 300, S(*m['dau']), size=40, rong=640)
    bb(c, 'Để **Má vô gánh giùm** cho.', 560, 1520, S(*m['cam']), size=40, rong=700)


def k16(c):
    """10 · Rộng · Thanh một mình dưới đèn bàn · dép đi xuống 0 → 13 · tiếng game dưới nhà."""
    cam(c, 'mo')
    r = thanh_ghe(c)
    toi(c)
    ra(c)
    T4.so_bac(c, 13)
    hu.tuong_thanh(c, '0 → 13', 860, 520, size=56, goc=0, col=0xFFFFFFFF)
    bb(c, 'Thôi xong…', 330, 820, S(*r['hc']), size=44, rong=420)
    bb(c, '(vọng lên) Ủa… **bắn** cái nào dị?', 560, 1520, cua(c), size=40, rong=760)
    hu.tuong_thanh(c, 'PẰNG PẰNG', 820, 1250, size=58, goc=8, col=0xFF5FE0F0)


def k17(c):
    hu.end_card(c)


KHUNG = [
    (k01, '1 · Cận · Hook 0–1,2s', 'Mặt xanh lè · loa ngoài Tí "Lẹ lên mậy!" · "Chờ tao xíu!"'),
    (k02, '2a · Rộng · Má hỏi', '8:00, tập đóng · "Má cắt xoài nè… học bài chưa con?" · gãi đầu'),
    (k03, '2b · CẠCH → 13', 'Đặt dao · dép đầu · "Mười ba bậc… kịp!"'),
    (k04, '3 · Cận điện thoại · 11', 'Nhét máy CÒN SÁNG xuống gối · loa ngoài Tí'),
    (k05, '4a · Rộng · BỘP! · 9', 'Ném vỏ bánh trượt khỏi thùng rác'),
    (k06, '4b · Rộng · mền · 6', 'Lượm bỏ vô · kéo mền phủ gối'),
    (k07, '4c · Cận · GÓC ĐIỆN THOẠI', 'Ló ra mép mền, màn còn sáng – lộ suốt (#31)'),
    (k08, '5a · Cận cửa · 5', 'Kẹp càng cua Má ló sau lan can'),
    (k09, '5b · Rộng · TÁCH · 4', 'Trượt vào ghế từ hông · đèn bàn · mở tập'),
    (k10, '5c · Cận cửa · 2', 'Nửa mặt Má + dĩa xoài'),
    (k11, '6 · Cận nền phẳng · 1', 'Cắn bút, nhíu mày "suy nghĩ"'),
    (k12, '7a · Rộng · 0', 'Mắt Má lướt sát góc điện thoại, dừng ở mền · "học dị mới ngoan"'),
    (k13, '7b · Trung · xoài', 'Đặt xoài, xoa đầu · Thanh gãi đầu cám ơn'),
    (k14, '8 · Rộng · Tí phản chủ', '"Thanh ơi vô lẹ! Tụi nó gánh hông nổi!"'),
    (k15, '9 · Rộng · phạt êm', 'Rút điện thoại + bưng xoài · "Má vô gánh giùm"'),
    (k16, '10 · Rộng · 0 → 13', '"Thôi xong…" · "Ủa… bắn cái nào dị?"'),
    (k17, 'End card', 'GIA ĐÌNH MIỀN TÂY · ĐĂNG KÝ'),
]


def main():
    od = os.path.join(DIR, 'khung-tap04'); os.makedirs(od, exist_ok=True)
    s = skia.Surface(W, H); anh = []
    for i, (fn, *_r) in enumerate(KHUNG):
        TT.update(men_phu=i >= 5, den=i >= 8, vo_banh=i < 4)
        c = s.getCanvas(); c.clear(0xFFFFFFFF); c.save(); fn(c); c.restore()
        im = s.makeImageSnapshot(); im.save(os.path.join(od, f'k{i + 1:02d}.png'), skia.kPNG); anh.append(im)
    tw, th, cap_, cot = 300, 533, 90, 6
    hang = (len(anh) + cot - 1) // cot
    SW, SH = 40 + cot * (tw + 26), 130 + hang * (th + cap_ + 26)
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    c.drawString('Tập 04 – 13 bậc thang  (phòng Thanh · đếm ngược · điểm mù góc điện thoại)', 40, 80, skia.Font(FB, 38), to(0xFF3B2A22))
    c.drawString('số vàng = bậc còn lại · vạch vàng đứt = hướng mắt · mũi tên cam = đường đi / đồ bay', 40, 112,
                 skia.Font(skia.Typeface('Segoe UI'), 24), to(0xFF2E86DE))
    fn_ = skia.Font(FB, 21); fr = skia.Font(skia.Typeface('Segoe UI'), 19)
    for i, im in enumerate(anh):
        x = 40 + (i % cot) * (tw + 26); y = 130 + (i // cot) * (th + cap_ + 26)
        r = skia.Rect.MakeXYWH(x, y, tw, th)
        c.drawImageRect(im, r, LOC); c.drawRect(r, net(4))
        _, mo_ta, ghi = KHUNG[i]
        c.drawString(mo_ta, x, y + th + 30, fn_, to(0xFFC0392B))
        dong, cur = [], ''
        for tu in ghi.split():
            if fr.measureText(cur + ' ' + tu) > tw and cur:
                dong.append(cur); cur = tu
            else:
                cur = (cur + ' ' + tu).strip()
        dong.append(cur)
        for j, d in enumerate(dong[:2]):
            c.drawString(d, x, y + th + 56 + j * 24, fr, to(0xFF6B5E52))
    out = os.path.join(DIR, 'storyboard-tap04.png')
    t.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
