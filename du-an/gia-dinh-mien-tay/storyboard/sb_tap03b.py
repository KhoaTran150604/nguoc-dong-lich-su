"""Storyboard tập 03 – "Má mà kiếm ra là biết tay Má!" (kịch bản bản 4 + sửa điểm mù 01/12).
    python sb_tap03b.py → khung-tap03b/kNN.png (1080x1920) + storyboard-tap03b.png

Phim trường: nen/phong_thanh.py – phòng Thanh DỌC 9:16 (phối cảnh 1 điểm tụ). Nhân vật đặt theo mét: dat(x, z).
CAM (luật #28): cam(c, cx, cy, z) = đẩy vào/lia trong khung dọc; khung rộng z=1.
LUẬT #31 ĐIỂM MÙ: cặp + khăn đỏ treo lưng ghế LỘ SUỐT (cảnh 1–4), Thanh luôn nhìn lệch (vạch vàng đứt = hướng mắt)."""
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
import tap03_kiem as K  # noqa: E402
import hieu_ung as hu  # noqa: E402

W, H = 1080, 1920
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
CAM = dict(x0=0, y0=0, z=1.0)
AO = dict(tren_giuong=False)     # áo khoác nằm trên giường (từ cảnh 3 trở đi)
AO_GIUONG = (-0.95, 0.57, 3.42)


def _nen(dh):
    s = skia.Surface(W * 2, H * 2); c = s.getCanvas(); c.scale(2, 2)
    PT.ve_phong_thanh(c, dong_ho_gio=dh)
    return s.makeImageSnapshot()


NEN = {'645': _nen((6, 45)), '658': _nen((6, 58))}

# chỗ đứng (mét)
THANH_TU = (0.55, 2.35)        # trước tủ áo
THANH_GOI = (-0.30, 3.30)      # cạnh đầu giường
THANH_GHE = (0.40, 3.05)       # cạnh ghế (bên phải ghế, khăn ngay hông trái)
MA_CUA = (1.17, 3.85)          # ô cửa phòng
MA_GAN = (0.98, 3.0)           # Má bước vô
MA_VAO = (0.86, 3.32)          # Má đứng TRONG phòng, trước ô cửa (không trùng khung cửa/tủ)


# ------------------------------------------------------------------ máy quay
def cam(c, nen='645', cx=W / 2, cy=H / 2, z=1.0):
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    CAM.update(x0=x0, y0=y0, z=z)
    c.drawImageRect(NEN[nen], skia.Rect.MakeXYWH(x0 * 2, y0 * 2, w * 2, h * 2), skia.Rect.MakeWH(W, H), LOC)
    c.save(); c.scale(z, z); c.translate(-x0, -y0)
    if AO['tren_giuong']:
        ao_giuong(c)


def ao_giuong(c, s=1.0):
    x, y = PT.P(*AO_GIUONG)
    c.save(); c.translate(x, y); c.scale(1, 0.55); c.rotate(-18)
    K.ao_khoac(c, 0, 0, s=0.95 * s, L=3.0)
    c.restore()


def ra(c):
    c.restore()


def S(x, y):
    return ((x - CAM['x0']) * CAM['z'], (y - CAM['y0']) * CAM['z'])


def nv(c, ma, xz, tt=None):
    sx, sy, sc = PT.dat(*xz)
    tt = dict(tt or {})
    if ma == 'bao_hs':
        tt.setdefault('phu', [])
    c.drawPath(oval(sx, sy + 3, NV[ma]['T'] * sc * 0.2, NV[ma]['T'] * sc * 0.035), to(0x302A1A10))
    ve_nv(c, ma, sx, sy, scale=sc, L=4.0, tt=tt)
    return dict(VI_TRI_TAY[ma], sx=sx, sy=sy, sc=sc, dau=(sx, sy - NV[ma]['T'] * sc * 1.12), cam=(sx, sy - NV[ma]['T'] * sc * 0.62),
                mat=(sx, sy - NV[ma]['T'] * sc * 0.70), hong=(sx, sy - NV[ma]['T'] * sc * 0.36))


def ma_va(c, xz, tt=None, goc_va=150, tay_roi=1):
    """Má cầm ROI MÂY một tay, cầm thấp (goc ~150 = chĩa xuống chéo ra ngoài)."""
    t = dict(dict(bc='gian', tay_kieu='chong_nanh'), **(tt or {}))
    r = nv(c, 'ma', xz, t)
    K.roi_may(c, r[tay_roi][0], r[tay_roi][1], s=r['sc'] * 0.95, L=2.5, goc=goc_va)
    return r


def cap(c, khan=True, dua=0.0, goc=0, xy=None, s=1.0):
    x, y = xy or PT.CAP_XY
    K.cap_sach(c, x, y, s=PT.CAP_S * s, L=2.5, khan=khan, dua=dua, goc=goc)


def mat_nhin(c, a, b):
    """ký hiệu storyboard: vạch vàng đứt = hướng mắt Thanh."""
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
    return S(*PT.P(1.07, 1.6, PT.ZB))


# ------------------------------------------------------------------ khung
def k01(c):
    """1 · Rộng · Hook: Thanh trước tủ áo mở, ném đồ qua vai."""
    cam(c)
    cap(c)
    r = nv(c, 'bao_hs', THANH_TU, dict(bc='so', tay={1: (150, 10), -1: (40, 30)}, nhin=0.4))
    x0, y0 = r[1]
    for k_, (t, x1, y1) in enumerate(((0.35, 250, 1180), (0.6, 160, 1250), (0.8, 330, 1290), (0.5, 420, 1160))):
        K.do_bay(c, k_, t, x0, y0, x1, y1, s=0.55, L=2.5, cao=420)
    ra(c)
    hu.chu_dan(c, '6:45', 'CÒN 15 PHÚT VÔ HỌC', y=230)
    bb(c, 'Má ơiii! **Khăn quàng** con đâu rồi?!', 540, 420, S(*r['dau']), size=42)
    hu.tuong_thanh(c, 'LỘP ĐỘP', 260, 1420, size=80)


def k02(c):
    """1b · Cận cổ áo trống (không khăn, không bảng tên) + đồng hồ 6:45."""
    sx, sy = PT.P(*THANH_TU[:1], 1.15, THANH_TU[1])
    cam(c, cx=sx, cy=sy, z=3.0)
    nv(c, 'bao_hs', THANH_TU, dict(bc='so', nhin=-0.3))
    ra(c)
    # inset đồng hồ
    c.drawCircle(860, 330, 190, to(0xFFF1E4C0)); c.drawCircle(860, 330, 190, net(8))
    K.dong_ho(c, 860, 330, r=150, L=5, gio=6, phut=45)
    hu.icon(c, '?', 300, 1150, 1.4)
    hu.tuong_thanh(c, 'TÍCH TẮC', 760, 620, size=64, goc=6)


def k03(c):
    """2a · Rộng · Lật gối 1 giây; Má vọng lên từ cầu thang (xèo xèo)."""
    cam(c)
    cap(c)
    r = nv(c, 'bao_hs', THANH_GOI, dict(bc='thuong', tay={-1: (120, 40)}, nhin=-0.6))
    mat_nhin(c, r['mat'], PT.P(-0.95, 0.6, 3.75))
    ra(c)
    bb(c, '**Thanh**, kiếm **kỹ** chưa?', 640, 380, cua(c), size=40, rong=760)
    hu.tuong_thanh(c, 'XÈO XÈO', 900, 760, size=60, goc=8)
    hu.chu_dan(c, 'LẬT GỐI 1 GIÂY', None, y=1500)


def k04(c):
    """2b · Cận · Nhấc cặp ngang mặt ngó gầm ghế – khăn đỏ đung đưa cách mũi 1 gang tay."""
    sx, sy = PT.P(0.4, 0.9, 3.05)
    cam(c, cx=sx, cy=sy, z=2.4)
    r = nv(c, 'bao_hs', THANH_GHE, dict(bc='thuong', tay={-1: (120, 25)}, nhin=-0.8, dau_dy=0.03, nghieng=-14))
    hx, hy = r[-1]
    cap(c, dua=22, xy=(hx - 8, hy - 6), s=1.0)
    mat_nhin(c, r['mat'], PT.P(0.22, 0.0, 3.30))
    ra(c)
    hu.chu_dan(c, 'NGÓ GẦM GHẾ…', None, y=300)
    hu.tuong_thanh(c, 'KHĂN NGAY ĐÂY NÈ!', 540, 1560, size=58, goc=-4, col=0xFFF26B5B)


def k05(c):
    """2c · Rộng · Quét mắt cả phòng, tay vịn quai có khăn."""
    cam(c)
    cap(c, dua=-10)
    r = nv(c, 'bao_hs', THANH_GHE, dict(bc='thuong', tay={-1: (60, 50)}, nhin=0.9, nghieng=8))
    for dich in (PT.P(-1.2, 1.9, 3.4), PT.P(1.25, 1.2, 2.4), PT.P(-0.6, 0.1, 3.0)):
        mat_nhin(c, r['mat'], dich)
    ra(c)
    bb(c, 'Kiếm **hết trơn** rồi, hổng có!', 520, 380, S(*r['dau']), size=40)


def k06(c):
    """3a · Rộng · LẸP XẸP – Má lên thang; Thanh quăng đống đồ lên giường (khăn vẫn treo y chỗ)."""
    cam(c)
    cap(c)
    r = nv(c, 'bao_hs', (-0.05, 2.75), dict(bc='so', tay={-1: (130, 20), 1: (120, 30)}, nhin=-0.7))
    gx, gy = PT.P(*AO_GIUONG)
    for k_ in range(4):
        K.do_bay(c, k_, 0.45 + k_ * 0.15, r[-1][0], r[-1][1], gx - 60 + k_ * 30, gy, s=0.45, L=2.5, cao=200)
    ra(c)
    mui_ten(c, [S(*r[-1]), (300, 900), S(gx + 40, gy - 30)])
    hu.tuong_thanh(c, 'LẸP XẸP', 900, 900, size=62, goc=6)
    bb(c, 'Má mà lên **kiếm ra** là **biết tay Má** nghen!', 540, 360, cua(c), size=40)


def k07(c):
    """3b · Trung · Thanh chạy về đứng sát ghế, ưỡn ngực – khăn lủng lẳng ngay hông."""
    sx, sy = PT.P(0.45, 0.9, 3.05)
    cam(c, cx=sx, cy=sy, z=1.7)
    cap(c, dua=8)
    r = nv(c, 'bao_hs', THANH_GHE, dict(bc='so', nhin=0.2))
    ra(c)
    bb(c, '(thì thầm) Chết, chết, chết…', 540, 330, S(*r['dau']), size=40)
    hu.icon(c, 'mo_hoi', *S(r['dau'][0] + 40, r['dau'][1] + 20), 1.2)


def k08(c):
    """4a · Rộng · Má ở cửa cầm vá chống nạnh; Thanh ưỡn ngực ngó trần."""
    cam(c)
    m = ma_va(c, MA_VAO)
    cap(c)
    r = nv(c, 'bao_hs', THANH_GHE, dict(bc='vui', nhin=0.3, dau_dy=-0.02, nghieng=-6))
    mat_nhin(c, r['mat'], PT.P(0.4, 2.8, 3.2))
    ra(c)
    bb(c, 'Má kiếm đi! Con kiếm **hết** rồi á!', 520, 360, S(*r['dau']), size=40)


def k09(c):
    """4b · Đẩy vào 1,5× · Má nhìn thẳng: chéo khăn đỏ ngay hông Thanh – Má nheo mắt."""
    sx, sy = PT.P(0.6, 1.0, 3.3)
    cam(c, cx=sx, cy=sy, z=1.6)
    m = ma_va(c, MA_VAO, dict(bc='lau_ca', nhin=-0.6))
    cap(c, dua=6)
    r = nv(c, 'bao_hs', THANH_GHE, dict(bc='vui', nhin=0.3, dau_dy=-0.02, nghieng=-6))
    ra(c)
    bb(c, '**Tránh** ra coi!', 700, 330, S(*m['dau']), size=44, rong=600)
    hu.icon(c, '!', *S(*PT.CAP_XY), 1.0)


def k10(c):
    """5 · Rộng · Thanh né – Má rút khăn khỏi quai trong 1 giây. VÙUT!"""
    cam(c)
    cap(c, khan=False, goc=-12)
    r = nv(c, 'bao_hs', (0.95, 2.75), dict(bc='so', nhin=-0.6))
    m = ma_va(c, (0.55, 3.25), dict(bc='ngac_nhien', tay_kieu='buong', tay={-1: (150, 10)}))
    K.khan_roi(c, m[-1][0], m[-1][1], s=m['sc'] * 0.8, L=2.5)
    ra(c)
    hu.tuong_thanh(c, 'VÙUT!', 330, 760, size=110, goc=-10)
    bb(c, '**Trời đất quỷ thần ơi!**', 540, 330, S(*m['dau']), size=44, rong=700)
    hu.chu_dan(c, 'NHẠC KHỰNG 1 NHỊP', None, y=1560)


def k11(c):
    """6 · Trung · Má giơ khăn ngay mặt Thanh; Thanh gãi đầu (tật nói xạo)."""
    sx, sy = PT.P(0.75, 1.0, 2.9)
    cam(c, cx=sx, cy=sy, z=1.6)
    cap(c, khan=False)
    m = ma_va(c, (0.30, 3.0), dict(bc='gian', tay_kieu='buong', tay={1: (62, 15)}), goc_va=-150, tay_roi=-1)
    r = nv(c, 'bao_hs', (1.08, 2.8), dict(bc='cuoi_guong', tay_kieu='gai_gay', nhin=-0.3))
    K.khan_roi(c, m[1][0], m[1][1] - 10, s=m['sc'] * 0.9, L=2.5, goc=-20)
    ra(c)
    bb(c, 'Vậy chớ **cái gì** đây nè?', 540, 300, S(*m['dau']), size=40, rong=760)
    bb(c, 'Dạ… chỗ đó con kiếm rồi mà… chắc nó mới **chui vô**…', 540, 1500, S(*r['cam']), size=36, rong=900)


def k12(c):
    """7a · Trung · Má vòng ra sau lưng Thanh, quàng khăn hờ lên cổ."""
    sx, sy = PT.P(0.5, 1.0, 2.9)
    cam(c, cx=sx, cy=sy, z=1.7)
    cap(c, khan=False)
    m = ma_va(c, (0.84, 3.25), dict(bc='gian', tay_kieu='buong', tay={-1: (25, 10), 1: (120, 40)}), goc_va=-155, tay_roi=-1)
    r = nv(c, 'bao_hs', (0.48, 2.75), dict(bc='so', phu=['khan_hoi'], nhin=0.0))
    ra(c)
    bb(c, '**Biết tay Má** chưa?', 540, 300, S(*m['dau']), size=44, rong=640)


def k13(c):
    """7b · Cận tay kéo nút XOẸT → khăn đã thắt, Má siết mạnh, Thanh trợn mắt mồ hôi văng."""
    sx, sy = PT.P(0.60, 1.2, 2.75)
    cam(c, cx=sx, cy=sy, z=2.4)
    m = ma_va(c, (0.84, 3.25), dict(bc='gian', tay_kieu='buong', tay={-1: (25, 10), 1: (120, 40)}), goc_va=-155, tay_roi=-1)
    r = nv(c, 'bao_hs', (0.48, 2.75), dict(bc='ngac_nhien', phu=['khan_quang'], nhin=0.0, dau_dy=-0.03))
    ra(c)
    hu.tuong_thanh(c, 'XOẸT!', 760, 1200, size=110, goc=8, col=0xFFF26B5B)
    for a in (-0.8, -0.3, 0.3, 0.8):
        hu.icon(c, 'mo_hoi', 540 + math.sin(a) * 330, 520 - math.cos(a) * 160, 1.3)
    bb(c, '(nghẹn) **Dạaa** con biết rồi Má!', 540, 1560, (540, 1250), size=42, rong=860)


def k14(c):
    """8a · Rộng · Má tới cửa khựng: Thanh chỉ mặc sơ mi. Thanh ngó quanh – mắt lướt qua giường mà không thấy áo khoác."""
    cam(c)
    cap(c, khan=False)
    m = ma_va(c, MA_VAO, dict(bc='lau_ca', nhin=-0.7))
    r = nv(c, 'bao_hs', (0.35, 2.75), dict(bc='so', phu=['khan_quang'], tay={1: (40, 20)}, nhin=0.8))
    for dich in (PT.P(1.25, 1.3, 2.4), PT.P(0.1, 2.6, 3.6)):
        mat_nhin(c, r['mat'], dich)
    ra(c)
    bb(c, '**Áo khoác** đâu?', 720, 330, S(*m['dau']), size=44, rong=560)
    bb(c, '…Má ơi, **áo khoác** con đâu?', 480, 1480, S(*r['cam']), size=40, rong=800)


def k14b(c):
    """8b · Má chĩa vá thẳng vô giường → cận áo khoác xanh đậm nằm chình ình (chính cái Thanh quăng)."""
    x, y = PT.P(*AO_GIUONG)
    cam(c, cx=x + 60, cy=y - 40, z=2.2)
    m = ma_va(c, (0.15, 3.0), dict(bc='gian', tay_kieu='buong', tay={-1: (95, 0)}), goc_va=-95, tay_roi=-1)
    ra(c)
    hu.tuong_thanh(c, 'CHÌNH ÌNH!', 540, 1450, size=80, goc=-6, col=0xFFF26B5B)
    hu.icon(c, '!', *S(x, y - 120), 1.3)


def k15(c):
    """8c · Trung · Thanh nhìn theo, cười méo → Má cốc vá. CỐC!"""
    sx, sy = PT.P(0.6, 1.0, 2.9)
    cam(c, cx=sx, cy=sy, z=1.6)
    m = ma_va(c, (1.0, 3.05), dict(bc='gian', tay_kieu='buong', tay={-1: (165, 20)}), goc_va=-75, tay_roi=-1)
    r = nv(c, 'bao_hs', (0.45, 2.8), dict(bc='so', phu=['khan_quang'], tay_kieu='buong', tay={-1: (160, 40), 1: (160, 40)}))
    ra(c)
    hu.tuong_thanh(c, 'CỐC!', 480, 560, size=120, goc=-8)
    bb(c, '**Nguyễn Gia Thanh!**', 620, 300, S(*m['dau']), size=46, rong=700)


def k16(c):
    """8c · Cận đồng hồ 6:58 – tích tắc – "Thôi xong…"."""
    x, y = PT.P(-0.85, 2.05, PT.ZB)
    cam(c, '658', cx=x, cy=y + 60, z=3.2)
    ra(c)
    hu.tuong_thanh(c, 'TÍCH TẮC…', 540, 1250, size=80)
    bb(c, 'Thôi xong…', 540, 1500, (540, 1920), size=44, rong=520)


def k17(c):
    hu.end_card(c)


KHUNG = [
    (k01, '1 · Rộng · Hook', 'Ném đồ qua vai · 6:45 · "Má ơiii! Khăn quàng…"'),
    (k02, '1b · Cận cổ áo', 'Cổ áo trống, không khăn · đồng hồ 6:45'),
    (k03, '2a · Rộng · Lật gối', 'Má vọng lên + xèo xèo · khăn vẫn treo'),
    (k04, '2b · Cận · ĐIỂM MÙ', 'Nhấc cặp ngang mặt, mắt ngó gầm ghế'),
    (k05, '2c · Rộng · Quét mắt', 'Tay vịn quai có khăn · "Kiếm hết trơn rồi"'),
    (k06, '3a · Rộng · LẸP XẸP', 'Quăng đồ lên giường · Má dọa "biết tay Má"'),
    (k07, '3b · Trung · Đứng sát ghế', 'Khăn ngay hông · "Chết, chết, chết…"'),
    (k08, '4a · Rộng · Má ở cửa', 'Cầm vá chống nạnh · Thanh ngó trần'),
    (k09, '4b · Đẩy 1,5× · Má thấy', 'Khăn đỏ ngay hông Thanh · "Tránh ra coi!"'),
    (k10, '5 · Rộng · VÙUT!', 'Rút khăn 1 giây · "Trời đất quỷ thần ơi!"'),
    (k11, '6 · Trung · Gãi đầu', '"Vậy chớ cái gì đây nè?" · chối'),
    (k12, '7a · Trung · Quàng khăn', 'Má sau lưng · "Biết tay Má chưa?"'),
    (k13, '7b · Cận · XOẸT siết nút', 'Trợn mắt, mồ hôi · "Dạaa con biết rồi Má!"'),
    (k14, '8a · Rộng · Áo khoác?', 'Thanh chỉ mặc sơ mi · ngó quanh, lướt qua giường'),
    (k14b, '8b · Cận · CHÌNH ÌNH', 'Má chĩa vá vô giường: áo khoác Thanh vừa quăng'),
    (k15, '8c · Trung · CỐC!', 'Cười méo · "Nguyễn Gia Thanh!"'),
    (k16, '8d · Cận đồng hồ 6:58', 'Tích tắc · "Thôi xong…"'),
    (k17, 'End card', 'GIA ĐÌNH MIỀN TÂY · ĐĂNG KÝ'),
]


def main():
    od = os.path.join(DIR, 'khung-tap03b'); os.makedirs(od, exist_ok=True)
    s = skia.Surface(W, H); anh = []
    for i, (fn, *_r) in enumerate(KHUNG):
        AO['tren_giuong'] = i >= 6
        c = s.getCanvas(); c.clear(0xFFFFFFFF); c.save(); fn(c); c.restore()
        im = s.makeImageSnapshot(); im.save(os.path.join(od, f'k{i + 1:02d}.png'), skia.kPNG); anh.append(im)
    tw, th, cap_, cot = 300, 533, 90, 6
    hang = (len(anh) + cot - 1) // cot
    SW, SH = 40 + cot * (tw + 26), 130 + hang * (th + cap_ + 26)
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    c.drawString('Tập 03 – Má mà kiếm ra là biết tay Má!  (phòng Thanh dọc · điểm mù)', 40, 80, skia.Font(FB, 38), to(0xFF3B2A22))
    c.drawString('vạch vàng đứt = hướng mắt Thanh · mũi tên cam = đồ/người di chuyển', 40, 112,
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
    out = os.path.join(DIR, 'storyboard-tap03b.png')
    t.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
