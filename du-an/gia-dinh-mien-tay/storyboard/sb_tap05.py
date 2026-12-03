"""Storyboard tập 05 – "Mười con khô" (kịch bản bản 4, duyệt 03/12).  CÁCH DỰNG MỚI (#33): KHUNG RỘNG + CAM DI CHUYỂN.
    python sb_tap05.py → khung-tap05/kNN.png (1080x1920) + storyboard-tap05.png

Phim trường: nen/truoc_tiem_rong.py – toàn cảnh 2160×1920 (tiệm trái, nhà hàng xóm + dù bạt + cột điện phải).
Mỗi khung = một ô cam trên toàn cảnh: cam(cx, cy, z) – z 1 = rộng, ~1.4 trung, ≥2 cận. Dải trên tấm ghép vẽ toàn cảnh
+ ô cam đánh số để thấy cam lia/zoom thế nào. Cận nong từ trên = khung riêng (nền gạch vỉa hè).
Hướng: Má + xe ra/vô bên PHẢI (phía đường lớn); Mực chạy ra/vô bên PHẢI. Cửa tiệm bên TRÁI.
Nét nhân vật L=4.5 > nét nền (≤3.5) (#34). Kéo cán đỏ nằm trên ghế nhựa từ khung 11 tới 16 (điểm mù #31)."""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
from nhan_vat import ve_nv, net, to, oval, poly, NV, VI_TRI_TAY  # noqa: E402
from thuoc import G_DUNG, SCALE_NGOAI, bong_chan  # noqa: E402
import truoc_tiem_rong as TR  # noqa: E402
import tap05 as T5  # noqa: E402
import tap02 as dc  # noqa: E402
import dam_gio as DG  # noqa: E402
import hieu_ung as hu  # noqa: E402

W, H = 1080, 1920
PW = TR.W
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
CAM = dict(x0=0, y0=0, z=1.0, co=False)
VP_Y = -900.0
L_NV = 4.5


def _nen():
    s = skia.Surface(PW * 2, H * 2); c = s.getCanvas(); c.scale(2, 2)
    c.drawImage(TR.ve().makeImageSnapshot(), 0, 0)
    return s.makeImageSnapshot()


NEN = _nen()

# chỗ đứng (toạ độ toàn cảnh)
NONG = (930, 1470)          # ghế đẩu kê nong (x, chân ghế)
GHE = (1075, 1490)          # ghế nhựa đỏ (chỗ bỏ quên kéo)
XE = (1330, 1450)           # xe Wave Má đậu (tâm bánh ~ y)
XE_S = 1.55
G_TRONG = 1172              # sàn trong tiệm


def k_sau(G):
    return (G - VP_Y) / (G_DUNG - VP_Y)


# ------------------------------------------------------------------ cam
def cam(c, cx=540, cy=960, z=1.0):
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), PW - w); y0 = min(max(cy - h / 2, 0), H - h)
    CAM.update(x0=x0, y0=y0, z=z, co=True)
    c.drawImageRect(NEN, skia.Rect.MakeXYWH(x0 * 2, y0 * 2, w * 2, h * 2), skia.Rect.MakeWH(W, H), LOC)
    c.save(); c.scale(z, z); c.translate(-x0, -y0)


def ra(c):
    c.restore()


def S(x, y):
    return ((x - CAM['x0']) * CAM['z'], (y - CAM['y0']) * CAM['z'])


# ------------------------------------------------------------------ đồ + người
def nong(c, o=None, keo_tren_ghe=False):
    y = T5.ghe_dau_go(c, NONG[0], NONG[1], 1.06)
    T5.nong_nghieng(c, NONG[0], y - 6, 122, o)
    ym = T5.ghe_nhua(c, GHE[0], GHE[1], 1.05)
    if keo_tren_ghe:
        T5.keo(c, GHE[0] + 6, ym + 2, 0.55, goc=-12)
    return y


def keo_moc(c):
    x, y = TR.MOC_KEO
    T5.keo(c, x, y - 22, 0.5, goc=90)


def xe(c, x=None, y=None, gao=True, huong=1):
    """xe Wave; huong 1 = đầu xe quay PHẢI (chạy ra), -1 = quay TRÁI (chạy vô từ phải). Trả về chỗ ngồi (yên)."""
    x = XE[0] if x is None else x; y = XE[1] if y is None else y
    c.save(); c.translate(x, 0); c.scale(huong, 1); c.translate(-x, 0)
    DG.xe_wave(c, x, y, XE_S)
    if gao:
        b = skia.Path(); b.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 160 * XE_S, y - 200 * XE_S, 95 * XE_S, 60 * XE_S), 14, 14))
        c.drawPath(b, to(0xFFF2EAD6)); c.drawPath(b, net(3))
        c.drawLine(x - 150 * XE_S, y - 170 * XE_S, x - 75 * XE_S, y - 170 * XE_S, net(4, 0xFFC0463E))
    c.restore()
    return (x - huong * 60 * XE_S, y - 150 * XE_S)          # chỗ ngồi


def ma_chay_xe(c, seat, huong=1, tt=None):
    """Má NGỒI CHẠY XE (không xếp bằng): hông đặt lên yên, chân thả xuống chỗ để chân, hai tay đưa về ghi đông."""
    G = seat[1] + 128
    t = dict(tay={1 if huong > 0 else -1: (58, 18), -1 if huong > 0 else 1: (22, 8)}, chan={-1: 0.25, 1: 0.25})
    t.update(tt or {})
    return nv(c, 'ma', seat[0] + huong * 14, G, t, non=True, bong=False)


def nv(c, ma, X, G, tt=None, non=False, sau=False, bong=True):
    """nhân vật ngoài trời: cỡ theo độ sâu. sau=True → quay lưng (vẽ gáy đè mặt)."""
    tt = dict(tt or {})
    if ma == 'bao':
        tt.setdefault('cam_dt', False); tt.setdefault('tay_kieu', 'buong')
    s = SCALE_NGOAI * k_sau(G if not tt.get('ngoi') else G + 120)
    if not tt.get('ngoi') and bong:
        bong_chan(c, X, G, NV[ma]['T'] * s * 0.22)
    if sau:
        tt['sau'] = True
    ve_nv(c, ma, X, G, scale=s, L=L_NV, tt=tt)
    Tp = NV[ma]['T'] * s
    sy = G + (Tp * NV[ma]['chan'] * 0.92 if tt.get('ngoi') else 0)
    hh = Tp / NV[ma]['dau']
    r = dict(VI_TRI_TAY[ma], s=s, dau=(X, sy - Tp), hc=(X, sy - Tp + hh / 2), hh=hh, mat=(X, sy - Tp * 0.70),
             cam=(X, sy - Tp * 0.62), G=sy)
    if sau:
        pass                     # đầu quay lưng vẽ thật trong ve_nv (toc_sau)
    if non or ma == 'di_nam':
        dc.non_la(c, X + tt.get('dau_dx', 0) * Tp, sy, NV[ma]['T'], NV[ma]['dau'], s, L=L_NV, nghieng=tt.get('nghieng', 0))
    return r


def gay_sau(c, r, toc=0xFF2A2420, da=0xFFE9B994):
    """quay lưng: cả đầu là TÓC (không chừa mảng da giữa – trước đây nhìn như mặt đen), 2 tai da hai bên, xoáy tóc."""
    x, y = r['hc']; hh = r['hh']; hw = hh * 1.02
    for sx in (-1, 1):                                                      # tai
        e = oval(x + sx * hw * 0.50, y + hh * 0.06, hw * 0.10, hh * 0.13)
        c.drawPath(e, to(da)); c.drawPath(e, net(L_NV * 0.7, 0xFF15110E))
    dau = oval(x, y, hw / 2 * 1.02, hh / 2 * 1.02)
    c.drawPath(dau, to(toc)); c.drawPath(dau, net(L_NV, 0xFF15110E))
    p = skia.Path(); p.moveTo(x - hw * 0.08, y - hh * 0.12); p.quadTo(x + hw * 0.06, y - hh * 0.26, x + hw * 0.10, y - hh * 0.06)
    c.drawPath(p, net(2.5, 0xFF4A403A))                                    # xoáy tóc
    c.drawLine(x - hw * 0.14, y + hh * 0.44, x + hw * 0.14, y + hh * 0.44, net(2.5, 0xFF4A403A))   # chân tóc gáy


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


def cam_lia(c, txt, huong=1):
    """nhãn chuyển động máy (xanh) ở mép trên."""
    f = skia.Font(FB, 34); w = f.measureText(txt)
    x = 540 - w / 2
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 20, 130, w + 40, 56), 28, 28, to(0xE62E86DE))
    c.drawString(txt, x, 170, f, to(0xFFFFFFFF))


def bb(c, s, x, y, duoi, **kw):
    return hu.bong_thoai(c, s, x, y, duoi, **kw)


# ------------------------------------------------------------------ cận nong từ trên
O_DU = ['nguyen'] * 10
O_MAT = ['nguyen'] * 8 + [None, 'nguyen']                    # Mực tha ô 9 (hàng dưới)
O_CAT = ['nguyen', 'nguyen', 'dau', 'nguyen', 'nguyen', 'nguyen', 'nguyen', 'nguyen', None, 'nguyen']
O_XEP = ['nguyen', 'nguyen', 'dau', 'nguyen', 'nguyen', 'nguyen', 'nguyen', 'nguyen', 'duoi', 'nguyen']
CO = [1, 0.95, 1.18, 1, 0.97, 1, 0.96, 1, 1, 0.98]           # ô 3 = con TO NHẤT
CN = (540, 1020, 470)


def can_nong(c, o):
    CAM['co'] = False
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xFFD9C9A8))
    for j, yy in enumerate(range(0, H, 120)):
        c.drawLine(0, yy, W, yy, net(3, 0xFFC2AF8C))
        for xx in range(-60 + (j % 2) * 110, W, 220):
            c.drawLine(xx, yy, xx, yy + 120, net(3, 0xFFC2AF8C))
    T5.nong_tren(c, *CN, o=o, L=5, co=CO)
    return T5.vi_tri_o(*CN)


# ------------------------------------------------------------------ khung
def k01(c):
    """1 · Cận nong từ trên · Hook: ngón tay Má chỉ con thứ 10, số 10 nảy."""
    o = can_nong(c, O_DU)
    x, y = o[9]
    T5.tay_vao(c, 1000, 1960, x + 20, y + 100, w=64, ao=0xFFA65A4C, L=6)
    T5.so_dem(c, 10, x + 110, y - 40, 150)
    bb(c, '…chín, **mười**! **Mất một con** là tháng này **khỏi tiền tiêu vặt**!', 540, 330, (x, y - 140), size=40, rong=900)
    hu.chu_dan(c, 'ĐỦ 10 CON', None, y=1720)


def k02(c):
    """1b · Trung · lùi ra: Má chống nạnh cạnh nong, Thanh gật lia lịa; Mực dưới gầm ghế (💧)."""
    cam(c, cx=900, cy=1150, z=1.45)
    nong(c)
    T5.muc_ngoi(c, NONG[0] - 4, NONG[1] - 2, 0.45, L=3.5)
    m = nv(c, 'ma', 740, 1400, dict(tay_kieu='chong_nanh', bc='gian', nhin=0.4))
    t = nv(c, 'bao', 1130, 1420, dict(bc='so', nhin=-0.5, nghieng=6))
    ra(c)
    bb(c, '**Dạ con biết rồi Má!**', 760, 430, S(*t['cam']), size=42, rong=600)
    mat_nhin(c, S(NONG[0] + 20, NONG[1] - 110), S(NONG[0], NONG[1] - 160))
    hu.chu_dan(c, 'MỰC THÈM NHỎ DÃI', None, y=1700)


def k03(c):
    """2a · Trung · Má lên xe đậu sẵn, dậm chân đuổi Mực."""
    cam(c, cx=1080, cy=1150, z=1.35)
    nong(c)
    seat = xe(c)
    m = nv(c, 'ma', seat[0], seat[1] + 40, dict(ngoi=True, bc='gian', tay_kieu='buong', tay={-1: (120, 20)},
                                                chan={-1: 0.5}, nhin=-0.6), non=True)
    T5.muc_ngang(c, 760, 1500, 0.8, huong=-1, pha=0.3, chay=True)
    t = nv(c, 'bao', 1010, 1380, dict(bc='so', nhin=0.4))
    ra(c)
    bb(c, '[la] **Mực! Đi chỗ khác!**', 620, 420, S(*m['dau']), size=44, rong=640)
    hu.tuong_thanh(c, 'DẬM!', 820, 1560, size=80, goc=-8)
    mui_ten(c, [S(760, 1430), (200, 1350), (40, 1300)])
    hu.chu_dan(c, 'MỰC CỤP TAI CHẠY', None, y=1800)


def k04(c):
    """2b · Rộng · cam lia PHẢI theo xe: Má nổ máy chạy ra khỏi khung phải."""
    cam(c, cx=1250, cy=960, z=1.0)
    nong(c)
    seat = xe(c, x=1520)
    m = nv(c, 'ma', seat[0], seat[1] + 40, dict(ngoi=True, bc='thuong', tay_kieu='buong', tay={1: (70, 30), -1: (60, 20)},
                                                nhin=0.5), non=True)
    t = nv(c, 'bao', 1060, 1400, dict(bc='vui', nhin=0.7))
    ra(c)
    cam_lia(c, 'CAM LIA PHẢI → theo xe')
    bb(c, 'Mai **mối lấy mười con nguyên con** đó. **Mười phút** Má về!', 540, 420, S(*m['dau']), size=40, rong=900)
    mui_ten(c, [S(1600, 1300), (1000, 1260), (1070, 1200)])
    hu.tuong_thanh(c, 'BRỪM', 860, 1560, size=70, goc=6)


def k05(c):
    """3 · RỘNG CỐ ĐỊNH dàn chiều sâu: tiền cảnh nong · hậu cảnh dì Bảy + Thanh trong tiệm (quay lưng) · Mực rón rén mép phải."""
    cam(c, cx=760, cy=960, z=1.0)
    keo_moc(c)
    d = nv(c, 'di_nam', 330, G_TRONG, dict(tay={1: (160, 20)}), sau=True)
    t = nv(c, 'bao', 470, G_TRONG + 6, dict(tay={-1: (150, 20)}), sau=True)
    nong(c)
    T5.muc_ngang(c, 1180, 1505, 0.85, huong=-1, pha=0.25, ron=True, nuoc_mieng=True)
    ra(c)
    cam_lia(c, 'CAM ĐỨNG YÊN – rộng')
    bb(c, 'Thanh ơi, bán chai **nước mắm** coi!', 470, 330, S(*d['dau']), size=40, rong=720)
    bb(c, 'Dạ **có liền**!', 760, 560, S(*t['dau']), size=40, rong=420)
    kx, ky = S(*TR.MOC_KEO)
    mui_ten(c, [(kx + 200, ky - 240), (kx + 180, ky - 60), (kx + 40, ky - 10)], col=0xDDD8352B)
    hu.chu_dan(c, 'CÂY KÉO TRÊN MÓC', None, y=1800)


def k06(c):
    """4 · Rộng cố định · Thanh nói giá – ĐÚNG LÚC ĐÓ Mực chồm ngoạm 1 con, chạy biến ra phải. PHỐC!"""
    cam(c, cx=760, cy=960, z=1.0)
    keo_moc(c)
    d = nv(c, 'di_nam', 330, G_TRONG, dict(tay={1: (80, 30)}), sau=True)
    t = nv(c, 'bao', 450, G_TRONG + 6, dict(tay={-1: (80, 30)}), sau=True)
    T5.chai_nuoc_mam(c, 390, G_TRONG - 170, 0.6)
    y = nong(c, O_MAT)
    T5.muc_ngang(c, 1150, 1520, 0.85, huong=1, pha=0.4, chay=True, ngam='nguyen')
    ra(c)
    bb(c, '**Ba lăm ngàn** nghen dì Bảy!', 520, 330, S(*t['dau']), size=40, rong=640)
    hu.tuong_thanh(c, 'PHỐC!', 560, 1250, size=110, goc=-8)
    hu.vach_rung(c, *S(NONG[0], y - 10), r=90)
    mui_ten(c, [S(1150, 1440), (1000, 1420), (1075, 1400)])


def k07(c):
    """5a · Trung · Thanh đi ra quẹt mồ hôi, liếc nong… khựng."""
    cam(c, cx=860, cy=1150, z=1.45)
    nong(c, O_MAT)
    t = nv(c, 'bao', 700, 1360, dict(bc='ngac_nhien', nhin=0.6, tay={-1: (150, 60)}))
    ra(c)
    hu.icon(c, '!', *S(t['dau'][0] + 10, t['dau'][1] - 40), 1.3)
    mat_nhin(c, S(*t['mat']), S(NONG[0], NONG[1] - 130))
    hu.chu_dan(c, '(dì Bảy đã đi)', None, y=1760)


def k08(c):
    """5b · Cận nong · 9 con, một ô trống hàng dưới · ngón Thanh đếm."""
    o = can_nong(c, O_MAT)
    x, y = o[7]
    T5.tay_vao(c, -40, 1960, x - 10, y + 100, w=62, L=6)
    T5.so_dem(c, 9, x - 120, y - 60, 140)
    ex, ey = o[8]
    c.drawPath(oval(ex, ey, 62, 92), net(8, 0xFFD8352B))
    bb(c, '…bảy, tám, **chín**?', 540, 300, (x - 40, y - 160), size=44, rong=600)
    bb(c, '[thì thầm] **Chết rồi!**', 540, 1700, (x - 20, y + 220), size=48, rong=620)


def k09(c):
    """6a · Rộng 2s · cam theo Thanh chạy vô giật kéo trên móc, chạy ra (KHÔNG THOẠI)."""
    cam(c, cx=720, cy=1000, z=1.2)
    t = nv(c, 'bao', 640, G_TRONG + 6, dict(bc='so', tay={1: (165, 10)}, nhin=0.3))
    hx, hy = t[1]
    T5.keo(c, hx + 4, hy - 10, 0.5, goc=-80)
    nong(c, O_MAT)
    ra(c)
    cam_lia(c, 'CAM THEO NGƯỜI ← →')
    mui_ten(c, [S(860, 1380), S(760, 1250), S(650, 1220)])
    mui_ten(c, [S(700, 1260), S(820, 1420), S(900, 1440)], col=0xDD2E86DE)
    hu.chu_dan(c, 'GIẬT CÂY KÉO', '(không thoại)', y=1720)


def k10(c):
    """6b · Cận nong từ trên · XOẸT: cắt con TO NHẤT ngay tại ô của nó."""
    o = can_nong(c, O_DU[:8] + [None, 'nguyen'])
    x, y = o[2]
    T5.keo(c, x - 10, y + 6, 1.5, goc=180, mo=0.5)
    T5.tay_vao(c, 1120, 700, x + 140, y + 40, w=62, L=6)
    T5.tay_vao(c, -60, 520, x - 160, y - 80, w=62, L=6)
    hu.tuong_thanh(c, 'XOẸT!', 760, 360, size=120, goc=-10)
    hu.chu_dan(c, 'CON TO NHẤT', '(không thoại)', y=1720)


def k11(c):
    """6c · Cận nong · nửa đầu NẰM YÊN, nửa đuôi dời qua ô trống → lại đủ 2 × 5. Tiếng xe Wave xa → xếp lẹ."""
    o = can_nong(c, O_XEP)
    a, b = o[2], o[8]
    mui_ten(c, [(a[0] + 40, a[1] + 120), (a[0] + 340, a[1] + 220), (b[0] + 10, b[1] - 60)])
    T5.tay_vao(c, 1120, 1960, b[0] + 40, b[1] + 70, w=62, L=6)
    for i in range(10):
        T5.so_dem(c, i + 1, o[i][0], o[i][1] + 150 if i >= 5 else o[i][1] - 120, 52, 0xFFFFFFFF)
    hu.tuong_thanh(c, 'BRỪM… (xa)', 760, 320, size=66, goc=6, col=0xFFFFFFFF)
    hu.chu_dan(c, 'LẠI ĐỦ 10', 'nhạc gấp', y=1720)


def k12(c):
    """6d · Rộng 1s · Thanh bỏ kéo cán đỏ trên ghế nhựa – LỘ SUỐT tới khung 16 (#31)."""
    cam(c, cx=900, cy=1000, z=1.15)
    nong(c, O_XEP, keo_tren_ghe=True)
    t = nv(c, 'bao', 760, 1400, dict(bc='vui', nhin=0.3, tay={1: (40, 10)}))
    ra(c)
    kx, ky = S(GHE[0], GHE[1] - 90)
    mui_ten(c, [(kx + 30, ky - 330), (kx + 60, ky - 160), (kx + 10, ky - 30)], col=0xDDD8352B)
    hu.chu_dan(c, 'KÉO CÁN ĐỎ – LỘ SUỐT', 'điểm mù #31', y=330)


def k13(c):
    """7 · Cận mặt Thanh (nền phẳng) · cười gian, vuốt chỏm tóc."""
    CAM['co'] = False
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xFFF2D27A))
    ve_nv(c, 'bao', 540, 2350, scale=2.6, L=7, tt=dict(bc='vui', nhin=0.3, tay_kieu='gai_gay', cam_dt=False))
    bb(c, 'Mười. **Chuyện nhỏ!**', 540, 300, (540, 560), size=52, rong=640)


def k14(c):
    """8a · Rộng · cam lia TRÁI đón xe Má chạy vô từ phải, Má xuống xe."""
    cam(c, cx=1150, cy=960, z=1.0)
    nong(c, O_XEP, keo_tren_ghe=True)
    xe(c, x=1420, gao=False)
    m = nv(c, 'ma', 1200, 1440, dict(bc='thuong', nhin=-0.6, tay_kieu='buong'), non=True)
    t = nv(c, 'bao', 780, 1390, dict(bc='vui', nhin=0.5))
    ra(c)
    cam_lia(c, '← CAM LIA TRÁI đón xe')
    mui_ten(c, [(1060, 1250), (900, 1200), (760, 1230)])
    hu.tuong_thanh(c, 'KÉT', 900, 1660, size=70, goc=-6)


def k15(c):
    """8b · Cận nong · Má đếm 8, 9, 10 – ngón tay DỪNG ở vết cắt thẳng băng."""
    o = can_nong(c, O_XEP)
    x, y = o[8]
    T5.tay_vao(c, 1000, 1960, x + 10, y + 40, w=64, ao=0xFFA65A4C, L=6)
    for i, n in ((6, 8), (7, 9), (8, 10)):
        T5.so_dem(c, n, o[i][0], o[i][1] + 170, 72)
    c.drawLine(o[8][0] - 70, o[8][1] - 60, o[8][0] + 70, o[8][1] - 60, net(10, 0xFFD8352B))
    c.drawLine(o[2][0] - 70, o[2][1] + 60, o[2][0] + 70, o[2][1] + 60, net(10, 0xFFD8352B))
    bb(c, '…tám, chín, mười. Ờ, đủ. **Ủa?** Khô gì mà **đứt ngang thẳng băng** dị?', 540, 300, (x, y - 100),
       size=40, rong=900)


def k16(c):
    """9 · Trung · Thanh gãi đầu nói xạo; mắt TRƯỢT QUA cây kéo trên ghế mà không thấy."""
    cam(c, cx=960, cy=1150, z=1.5)
    nong(c, O_XEP, keo_tren_ghe=True)
    m = nv(c, 'ma', 800, 1400, dict(bc='lau_ca', nhin=0.6, tay_kieu='chong_nanh'), non=True)
    t = nv(c, 'bao', 1180, 1410, dict(bc='so', nhin=-0.8, tay_kieu='gai_gay'))
    ra(c)
    a = S(*t['mat'])
    mat_nhin(c, a, S(GHE[0] - 20, GHE[1] - 200))
    mat_nhin(c, a, S(GHE[0] - 260, GHE[1] - 330))
    bb(c, 'Dạ… **nắng gắt** quá… khô nó **nứt** ra hai đó Má.', 540, 330, S(*t['dau']), size=40, rong=860)
    hu.chu_dan(c, 'MẮT TRƯỢT QUA KÉO', None, y=1800)


def k17(c):
    """10 · Trung → cận · Má nhặt kéo giơ ngang mặt Thanh, lườm nửa mi."""
    cam(c, cx=980, cy=1040, z=1.9)
    nong(c, O_XEP)
    m = nv(c, 'ma', 880, 1400, dict(bc='lau_ca', nhin=0.7, tay={1: (150, 30)}), non=True)
    hx, hy = m[1]
    T5.keo(c, hx + 6, hy - 4, 0.75, goc=-60)
    t = nv(c, 'bao', 1120, 1410, dict(bc='so', nhin=-0.6))
    ra(c)
    bb(c, '**Trời đất quỷ thần ơi.** Nắng gắt… mà nắng **xài kéo** hả con?', 540, 300, S(*m['dau']), size=40, rong=900)


def k18(c):
    """11 · Rộng → trung · Mực lon ton từ phải vô, thả khô gặm dở dưới chân Má, vẫy đuôi."""
    cam(c, cx=1060, cy=1100, z=1.3)
    nong(c, O_XEP)
    m = nv(c, 'ma', 860, 1400, dict(bc='ngac_nhien', nhin=0.6, tay={1: (60, 20)}), non=True)
    hx, hy = m[1]
    T5.keo(c, hx, hy, 0.55, goc=-80)
    t = nv(c, 'bao', 1110, 1400, dict(bc='so', nhin=0.4))
    T5.kho_ca(c, 960, 1470, 0.32, 'gam', goc=80, L=3)
    T5.muc_ngoi(c, 1020, 1480, 0.48, L=3.5, nuoc_mieng=False)
    ra(c)
    mui_ten(c, [(1060, 1720), (1000, 1600), S(1060, 1470)])
    hu.tuong_thanh(c, 'BỘP · vẫy vẫy', 760, 1760, size=56, goc=-4)
    bb(c, 'Còn con này… **nắng tha** đi hả?', 540, 330, S(*m['dau']), size=42, rong=760)


def k19(c):
    """12 · Trung · Má cầm hai nửa khô thả cho Mực; Thanh há hốc với tay theo."""
    cam(c, cx=980, cy=1120, z=1.45)
    nong(c, ['nguyen', 'nguyen', None] + ['nguyen'] * 5 + [None, 'nguyen'])
    m = nv(c, 'ma', 860, 1400, dict(bc='vui', nhin=0.5, tay={1: (60, 30)}), non=True)
    hx, hy = m[1]
    T5.kho_ca(c, hx + 10, hy + 20, 0.30, 'dau', goc=20, L=3); T5.kho_ca(c, hx + 40, hy + 40, 0.30, 'duoi', goc=-30, L=3)
    T5.muc_ngoi(c, 1000, 1500, 0.48, L=3.5)
    t = nv(c, 'bao', 1170, 1410, dict(bc='khoc_nen', nhin=-0.7, tay={-1: (110, 10)}))
    ra(c)
    bb(c, 'Mối lấy nguyên con, con này **cắt hai** rồi ai lấy? [cười] **Cho Mực luôn.**', 540, 270, S(*m['dau']), size=36, rong=900)
    bb(c, 'Một con Mực ăn, một con con cắt. **Hai con, hai tháng** nghen.', 540, 520, S(*m['dau']), size=36, rong=900)
    bb(c, '**Má ơiii…**', 820, 1700, S(*t['cam']), size=44, rong=420)


def k20(c):
    """13 · Rộng · cam lia phải lùi ra: Thanh đội nón ngồi canh nong ngoài nắng · Mực nằm bóng dù gặm khô, liếc nong."""
    cam(c, cx=1250, cy=960, z=1.0)
    y = nong(c, ['nguyen', 'nguyen', None] + ['nguyen'] * 5 + [None, 'nguyen'])
    ym = GHE[1] - 86
    t = nv(c, 'bao', GHE[0], ym, dict(ngoi=True, bc='gian', nhin=0.8), non=True)
    T5.muc_nam(c, 1500, 1450, 0.75, gam=True, huong=-1)
    ra(c)
    hu.icon(c, 'mo_hoi', *S(t['dau'][0] + 70, t['dau'][1] + 40), 1.2)
    mat_nhin(c, S(1440, 1400), S(NONG[0] + 60, y))
    bb(c, '[thì thầm] **Mày dám hông?**', 520, 420, S(*t['dau']), size=44, rong=640)
    bb(c, 'Ư…', 900, 820, S(1430, 1400), size=44, rong=200)
    hu.chu_dan(c, 'NẮNG GẮT · BÓNG DÙ', None, y=1800)


def k21(c):
    CAM['co'] = False
    hu.end_card(c)


KHUNG = [
    (k01, '1 · Cận nong · Hook 0–2s', '10 con khô · ngón Má chỉ con cuối · "Mất một con là khỏi tiền tiêu vặt!"'),
    (k02, '1b · Trung · lùi ra', 'Má chống nạnh · Thanh gật · Mực dưới gầm ghế nhỏ dãi'),
    (k03, '2a · Trung · đuổi Mực', 'Má trên xe dậm chân "Mực! Đi chỗ khác!" · Mực chạy'),
    (k04, '2b · Rộng · LIA PHẢI', 'Theo xe ra · "mối lấy mười con nguyên con… Mười phút Má về!"'),
    (k05, '3 · Rộng cố định · chiều sâu', 'Tiền cảnh nong · hậu cảnh 2 người quay lưng · kéo trên móc · Mực rón rén'),
    (k06, '4 · PHỐC!', '"Ba lăm ngàn…" đúng lúc Mực ngoạm 1 con chạy ra phải'),
    (k07, '5a · Trung · khựng', 'Thanh ra quẹt mồ hôi, liếc nong'),
    (k08, '5b · Cận nong · 9', '"…bảy, tám, chín?" · "Chết rồi!"'),
    (k09, '6a · Rộng 2s · CAM THEO', 'Chạy vô giật kéo trên móc, chạy ra (không thoại)'),
    (k10, '6b · Cận · XOẸT', 'Cắt con to nhất tại ô của nó'),
    (k11, '6c · Cận · lại đủ 10', 'Nửa đuôi dời qua ô trống · xe Wave xa · nhạc gấp'),
    (k12, '6d · Rộng 1s · kéo trên ghế', 'Kéo cán đỏ lộ suốt tới khung 16 (#31)'),
    (k13, '7 · Cận mặt nền phẳng', '"Mười. Chuyện nhỏ!"'),
    (k14, '8a · Rộng · LIA TRÁI', 'Xe Má vô từ phải, Má xuống xe'),
    (k15, '8b · Cận nong · Má đếm', '8, 9, 10… "đứt ngang thẳng băng dị?"'),
    (k16, '9 · Trung · nói xạo', 'Gãi đầu · mắt trượt qua cây kéo'),
    (k17, '10 · Trung → cận kéo', '"Trời đất quỷ thần ơi… nắng xài kéo hả con?"'),
    (k18, '11 · Mực trả tang vật', 'Khô gặm dở dưới chân Má · "nắng tha đi hả?"'),
    (k19, '12 · Phạt êm', 'Hai nửa cho Mực · "Hai con, hai tháng" · "Má ơiii…"'),
    (k20, '13 · Rộng · nắng / bóng dù', 'Thanh canh nong ngoài nắng · Mực gặm trong bóng · "Mày dám hông?"'),
    (k21, 'End card', 'GIA ĐÌNH MIỀN TÂY · ĐĂNG KÝ'),
]


def main():
    od = os.path.join(DIR, 'khung-tap05'); os.makedirs(od, exist_ok=True)
    s = skia.Surface(W, H); anh, cams = [], []
    for i, (fn, *_r) in enumerate(KHUNG):
        CAM['co'] = False
        c = s.getCanvas(); c.clear(0xFFFFFFFF); c.save(); fn(c); c.restore()
        cams.append(dict(CAM) if CAM['co'] else None)
        im = s.makeImageSnapshot(); im.save(os.path.join(od, f'k{i + 1:02d}.png'), skia.kPNG); anh.append(im)
    tw, th, cap_, cot = 300, 533, 90, 7
    hang = (len(anh) + cot - 1) // cot
    SW = 40 + cot * (tw + 26)
    pw = SW - 80; ph = pw * H / PW
    top = 150 + ph + 60
    SH = int(top + hang * (th + cap_ + 26))
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    c.drawString('Tập 05 – Mười con khô  (TOÀN CẢNH RỘNG + CAM DI CHUYỂN)', 40, 70, skia.Font(FB, 40), to(0xFF3B2A22))
    c.drawString('Dải trên: toàn cảnh trước tiệm, ô màu = khung cam (số = khung) · vạch vàng đứt = hướng mắt · mũi tên cam = đường đi'
                 ' · nhãn xanh = cam lia', 40, 110, skia.Font(skia.Typeface('Segoe UI'), 24), to(0xFF2E86DE))
    # dải toàn cảnh + ô cam
    pr = skia.Rect.MakeXYWH(40, 140, pw, ph)
    c.drawImageRect(NEN, pr, LOC); c.drawRect(pr, net(4))
    k_ = pw / PW
    mau = [0xFFD8352B, 0xFF2E86DE, 0xFF2E9A5A, 0xFFE08A1E, 0xFF8E44AD]
    fo = skia.Font(FB, 30)
    for i, cm in enumerate(cams):
        if not cm:
            continue
        col = mau[i % len(mau)]
        r = skia.Rect.MakeXYWH(40 + cm['x0'] * k_, 140 + cm['y0'] * k_, W / cm['z'] * k_, H / cm['z'] * k_)
        r.inset(i % 3 * 3, i % 3 * 3)
        c.drawRect(r, net(4, col))
        c.drawCircle(r.left() + 22, r.top() + 22 + (i % 4) * 40, 20, to(col))
        lb = str(i + 1); c.drawString(lb, r.left() + 22 - fo.measureText(lb) / 2, r.top() + 33 + (i % 4) * 40, fo, to(0xFFFFFFFF))
    fn_ = skia.Font(FB, 21); fr = skia.Font(skia.Typeface('Segoe UI'), 19)
    for i, im in enumerate(anh):
        x = 40 + (i % cot) * (tw + 26); y = top + (i // cot) * (th + cap_ + 26)
        r = skia.Rect.MakeXYWH(x, y, tw, th)
        c.drawImageRect(im, r, LOC); c.drawRect(r, net(4))
        c.drawCircle(x + 26, y + 26, 22, to(mau[i % len(mau)] if cams[i] else 0xFF6B5E52))
        lb = str(i + 1); c.drawString(lb, x + 26 - fo.measureText(lb) / 2, y + 37, fo, to(0xFFFFFFFF))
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
    out = os.path.join(DIR, 'storyboard-tap05.png')
    t.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
