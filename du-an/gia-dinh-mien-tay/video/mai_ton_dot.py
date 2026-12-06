"""Tập 06 – "Mái tôn dột" – dựng phim.  BỐI CẢNH TO (nen/tang_tret.py) + KHUNG 9:16 TRƯỢT, 7 đoạn liền, 1 lần cắt.
    python mai_ton_dot.py --thu   → mai-ton-dot-thu.png (2–3 khung mỗi cảnh, duyệt nhanh)
    python mai_ton_dot.py --tho   → mai-ton-dot-tho.mp4 (giọng TẠM VieNeu am-thanh/thoai-06-tam/)
    python mai_ton_dot.py         → mai-ton-dot.mp4 (giọng thật am-thanh/thoai-06/, thiếu thì lấy bản tạm)

Hình: storyboard/sb_tap06.py (helper người, đồ, hiệu ứng). Cảnh tự giãn theo độ dài câu thoại (khuôn muoi_con_kho.py).
Nhạc (#53, không lặp tập 04–05): A–B Sugar Zone · C Final Boss · D The Drive · E–F Inescapable · G Spring In My Step.
"""
import math
import os
import subprocess
import sys

import numpy as np
import skia
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('storyboard', 'nhan-vat', 'ui', 'nen', 'am-thanh'):
    sys.path.insert(0, os.path.join(GOC, d))
import sb_tap06 as S  # noqa: E402
from nhan_vat import to, net, oval, poly, ve_nv, ve_con_muc  # noqa: E402
import hieu_ung as hu  # noqa: E402
from mo_mieng import tinh_mo  # noqa: E402
from dam_gio import xe_wave, chu as chu_xe  # noqa: E402

TT, PK, T5 = S.TT, S.PK, S.T5
W, H, FPS, SR = 1080, 1920, 24, 44100
G = TT.G_DUNG
NHAC = os.path.join(GOC, 'am-thanh', 'nhac', 'audio-library')
THO = '--tho' in sys.argv
D = TT.DOT
NOC = S.NOC
MAT = S.MAT_SALON
GAP_XE = TT.TUONG_SAN + 230


def muot(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def di(T, toc=1.8, bien=0.7):
    p = math.sin(T * 2 * math.pi * toc)
    return dict(chan={-1: max(0, p) * bien, 1: max(0, -p) * bien}, nhun=-0.012 * abs(p))


def di_toi(T, t0, t1, a, b):
    k = (T - t0) / max(1e-6, t1 - t0)
    return lerp(a, b, muot(k) * 0.3 + max(0, min(1, k)) * 0.7), t0 <= T < t1


def kf(T, ds):
    """nội suy khoá hình [(t, giá trị…)] – êm giữa các khoá."""
    if T <= ds[0][0]:
        return ds[0][1:]
    for a, b in zip(ds, ds[1:]):
        if T < b[0]:
            k = muot((T - a[0]) / (b[0] - a[0]))
            return tuple(lerp(x, y, k) for x, y in zip(a[1:], b[1:]))
    return ds[-1][1:]


# ------------------------------------------------------------------ nền (cache theo trạng thái)
_NEN = {}


def nen(gio='chieu', uot=(), non=True, cua=None, xe=True, long_noi=False):
    key = (gio, tuple(uot), non, cua, xe, long_noi)
    if key not in _NEN:
        _NEN[key] = TT.ve(gio, dot=(1, 2, 3), uot=uot, non_tren_moc=non, cua=cua, xe=xe, co_long_noi=long_noi).makeImageSnapshot()
    return _NEN[key]


def cam(c, T, ds, n):
    cx, cy, z = kf(T, ds)
    S.cam(c, cx, cy, z, n)


# ------------------------------------------------------------------ nhân vật sống + bong bóng theo câu
V = dict(T=0.0, u=0.0, mode='ve', rec=0, i=0, win=[], noi=None, mo=0.0)
VAI = dict(thanh='bao', ma='ma')
_nv_goc, _bt_goc, _tt_goc = S.nv, hu.bong_thoai, hu.tuong_thanh


def song(ma, X, tt):
    T = V['T']; lech = (X * 0.0073) % 1
    tt.setdefault('chop', 1 if ((T + lech * 2.3) % 3.1) < 0.11 else 0)
    tt['nhun'] = tt.get('nhun', 0.0) + 0.008 * math.sin(T * 2 * math.pi / 1.8 + lech * 6)
    if V['noi'] == ma:
        tt['mo'] = V['mo']
    return tt


def nv(c, ma, X, Gc=G, tt=None, bong=True):
    return _nv_goc(c, ma, X, Gc, song(ma, X, dict(tt or {})), bong)


def nam(c, x=1530, tt=None):
    return S.nam_salon(c, 'bao', x, song('bao', x, dict(tt or {})))


def bb(c, s, x, y, duoi, **kw):
    if V['mode'] == 'dem':
        V['rec'] += 1
        return _bt_goc(c, s, x, y, duoi, **kw)
    i = V['i']; V['i'] += 1
    if i >= len(V['win']):
        return y
    a, b = V['win'][i]
    if a <= V['T'] < b:
        kw['t'] = V['T'] - a
        return _bt_goc(c, s, x, y, duoi, **kw)
    return y


def tt_(c, s, x, y, t, **k):
    return _tt_goc(c, s, x, y, t=t, **k)


def moc(j, mac):
    w = V['win']
    return w[j][0] if len(w) > j else mac


def lac(c, T, t0, d=0.35, bien=8):
    if t0 <= T < t0 + d:
        c.translate(bien * math.sin((T - t0) * 60) * (1 - (T - t0) / d), 0)


# ------------------------------------------------------------------ đồ động
def giot(c, x, y0, y1, T, chu_ky=0.9, lech=0.0):
    """một giọt rơi tuần hoàn từ vệt dột xuống (rơi nhanh dần)."""
    k = ((T + lech) % chu_ky) / chu_ky
    y = lerp(y0, y1, k * k)
    p = skia.Path(); p.moveTo(x, y - 20); p.cubicTo(x + 10, y, x + 9, y + 13, x, y + 13); p.cubicTo(x - 9, y + 13, x - 10, y, x, y - 20)
    c.drawPath(p, to(0xEE7FB8E0)); c.drawPath(p, net(2.5, 0xFF3E6E9A))
    if k > 0.9:                                       # tóe
        for dx in (-22, 22):
            c.drawPath(oval(x + dx * (k - 0.9) * 10, y1 - 8, 5, 4), to(0xCC9CC8E8))


def thau3(c, T, co=(1, 2, 3), roi=True):
    for d in co:
        S.thau(c, D[d])
        if roi:
            giot(c, D[d], TT.DOT_Y + 40, G - 44, T, 0.9 + d * 0.13, d * 0.37)


def cua_sat(c, top, khoa=False):
    """cửa sắt kéo đang hạ (top = mép dưới lá cửa), vẽ đè lên nền cua='khong'."""
    ox0, ox1, oy0 = 0, 150, 470
    if top > oy0:
        khoi = TT.k
        khoi(c, TT.hcn(ox0, oy0 - 30, ox1 + 20, top - oy0 + 30), 0xFF5E6E6A)
        for yy in range(oy0, int(top) - 10, 30):
            c.drawLine(ox0, yy, ox1 + 20, yy + 15, net(3, 0xFF8A9A96)); c.drawLine(ox1 + 20, yy, ox0, yy + 15, net(3, 0xFF8A9A96))
    if khoa:
        TT.k(c, TT.hcn(70, TT.TUONG_SAN - 120, 34, 46, 6), 0xFFC9A441, TT.LN_NHO)


def mua_cua(c, T, manh=1.0):
    for i in range(int(30 * manh)):
        x = (i * 41) % 150; y = 480 + ((i * 67) + T * 900) % 800
        c.drawLine(x, y, x - 12, y + 60, net(3, 0xCCE8F0F6))


def tivi_bat(c, T):
    S.tivi_bat(c)
    x, y, w, h = S.MAN
    c.drawPath(oval(x + w * 0.5 + 6 * math.sin(T * 3), y + h * 0.3, 26, 26), to(0xFFF2C9A0))


def ri_roi(c, T, x0=1650, x1=2100, y0=230):
    for i in range(16):
        x = x0 + (i * 53) % (x1 - x0) + 10 * math.sin(T * 4 + i)
        y = y0 + ((i * 97) + T * 500) % 900
        c.drawPath(oval(x, y, 7, 4), to(TT.RI_DAM))


def non_tay(c, hx, hy, day=True, huong=1, nghieng=0):
    c.save(); c.rotate(nghieng, hx, hy)
    PK.non_bao_hiem(c, hx, hy - 30, 0xFFD8352B, huong, 62)
    if day:
        c.drawPath(oval(hx, hy - 30 + 62 * 1.4, 62 * 0.8, 11), to(S.NUOC))
    c.restore()


def to_hung(c, x, y, s=1.0, day=True):
    """cái tô sứ hứng nước – đáy ở (x, y), miệng loe, chỉ xanh miền Tây."""
    w, h = 62 * s, 30 * s
    p = poly([(x - w, y - h), (x + w, y - h), (x + w * 0.6, y), (x - w * 0.6, y)])
    c.drawPath(p, to(0xFFF2EFE8)); c.drawPath(p, net(3))
    c.drawPath(oval(x, y - h, w, 11 * s), to(0xFFE6DFD2)); c.drawPath(oval(x, y - h, w, 11 * s), net(3, 0xFF3E6E9A))
    if day:
        c.drawPath(oval(x, y - h, w * 0.78, 8 * s), to(S.NUOC))


def ca_hung(c, x, y, s=1.0):
    """cái ca nhựa hứng nước – trụ xanh, quai bên phải; đáy ở (x, y)."""
    w, h = 26 * s, 54 * s
    c.drawRect(skia.Rect.MakeXYWH(x - w, y - h, 2 * w, h), to(0xFF6FA8D8)); c.drawRect(skia.Rect.MakeXYWH(x - w, y - h, 2 * w, h), net(3))
    c.drawPath(oval(x, y - h, w, 8 * s), to(0xFF4E86B8)); c.drawPath(oval(x, y - h, w, 8 * s), net(3))
    c.drawPath(oval(x, y - h, w * 0.7, 6 * s), to(S.NUOC))
    q = skia.Path(); q.moveTo(x + w, y - h + 10 * s); q.quadTo(x + w + 24 * s, y - h * 0.5, x + w, y - 12 * s)
    c.drawPath(q, net(6 * s, 0xFF6FA8D8))


def xe_di(c, x, y, s=1.0):
    """xe Wave quay ĐẦU SANG TRÁI (hướng đi ra cửa) – lật ngang xe_wave quanh trục x."""
    c.save(); c.translate(2 * x, 0); c.scale(-1, 1); xe_wave(c, x, y, s); c.restore()
    # chữ 'Wave' bị lật thành 'evaW' → vẽ lại dải cam + chữ xuôi (toạ độ = dải gốc lật quanh x)
    c.drawPath(poly([(x + 120 * s, y - 102 * s), (x + 20 * s, y - 102 * s), (x + 27 * s, y - 94 * s), (x + 118 * s, y - 94 * s)]), to(0xFFF2A33A))
    k = 0xFFE5532D
    c.drawRect(skia.Rect.MakeLTRB(x + 30 * s, y - 121 * s, x + 112 * s, y - 103 * s), to(k))
    chu_xe(c, 'Wave', x + 70 * s, y - 106 * s, 17 * s, 0xFFFFFFFF)


XM_DX = 10                                               # Má so với tâm xe (đứng ngang yếm/đầu yên)
GRIP = (-55, -197)                                      # đầu ghi-đông phía yên (toạ độ xe_wave gốc, trước khi lật)


def tay_dat_xe(c, m, xx, y, s):
    """tay áo mưa ngắn từ vai trước của Má với tới, bàn tay màu da NẮM đầu ghi-đông (vẽ SAU xe)."""
    gx, gy = xx + GRIP[0] * s, y + GRIP[1] * s
    x, yc = m['hc']; hh = m['hh']
    vx, vy = x - hh * 0.42, yc + hh * 0.52                 # vai trước (Má nhìn trái)
    p = skia.Path(); p.moveTo(vx, vy); p.quadTo((vx + gx) / 2, max(vy, gy) + hh * 0.12, gx + 14, gy)
    c.drawPath(p, net(hh * 0.30, 0xFF2E5A3A)); c.drawPath(p, net(hh * 0.30 - 6, 0xFF6FB57E))   # tay áo mưa
    c.drawPath(oval(gx, gy, hh * 0.15, hh * 0.13), to(0xFFF0C9A0)); c.drawPath(oval(gx, gy, hh * 0.15, hh * 0.13), net(3))


def thau_do(c, x, Gc, k):
    """thau bị tông LẬT NGHIÊNG + nước ĐỔ loang ra sàn (k=0..1)."""
    c.save(); c.rotate(-52, x, Gc); S.thau(c, x - 10, Gc, nuoc=False); c.restore()
    S.vung_nuoc(c, x - 70 * k, Gc + 22, 44 + 230 * k, 16 + 34 * k)
    if k < 0.6:
        c.drawPath(poly([(x - 30, Gc - 60), (x + 20, Gc - 60), (x - 90 * k - 40, Gc + 10), (x - 90 * k - 120, Gc + 20)]), to(0xB08FC4E6))


def cho(c, x, y, s=0.62, lean=0, chay=False):
    """con Mực: ngồi (lean=0) hoặc phóng chạy (lean nghiêng + vạch tốc độ phía sau phải)."""
    c.save(); c.rotate(lean, x, y); ve_con_muc(c, x, y, s, 3.5); c.restore()
    if chay:
        for i in range(3):
            c.drawLine(x + 70 + i * 24, y - 70 - i * 12, x + 120 + i * 24, y - 70 - i * 12, net(5, 0xFF9AA0A4))


def toi_phu(c, a=0x48203560):
    c.drawRect(skia.Rect.MakeWH(W, H), to(a))


def chop_trang(c, T, t0, d=0.25):
    if t0 <= T < t0 + d:
        c.drawRect(skia.Rect.MakeWH(W, H), to(0xCCFFFFFF if T < t0 + d / 2 else 0x66FFFFFF))


def ao_mua(c, r, uot=False):
    S.ao_mua(c, dict(r, T=r['T']), uot)


CZ1 = (2025, 1010, 1.0)
Y14 = 1376


# ================================================================== A · Luật
def a01(c):
    """0s ĐÙNG + giọt D2 'tách'; Má áo mưa chỉ lần lượt 3 vệt ố (số 1-2-3 nảy); Thanh gật."""
    T = V['T']
    lac(c, T, 0.0, 0.4, 12)
    cam(c, T, [(0, 2025, 1060, 1.06), (2.5, *CZ1)], nen())
    giot(c, D[2], TT.DOT_Y + 40, G - 30, T, 1.1, 0.3)
    s = moc(0, 0.6)
    chi = [s + 0.3, s + 0.9, s + 1.5]                  # mốc chỉ D1, D2, D3
    j = sum(T > t for t in chi) - 1
    tay = {}
    if j == 0:
        tay = {-1: (165, 10)}
    elif j >= 1:
        tay = {1: (160 if j == 1 else 150, 10)}
    m = nv(c, 'ma', 1720, G + 20, dict(bc='gian', tay=tay, nhin=-0.4 if j == 0 else 0.3))
    ao_mua(c, m)
    gat = 0.012 * abs(math.sin(T * 8)) if T > s + 2.2 else 0
    nv(c, 'bao', 2380, G + 40, dict(bc='so', nhin=-0.5, dau_dy=gat))
    S.ra(c)
    for i, d in enumerate((1, 2, 3)):
        if T > chi[i]:
            tt_(c, str(i + 1), *S.S(D[d], TT.DOT_Y + 130), T - chi[i], size=90, goc=0)
    chop_trang(c, T, 0.0)
    if T < 1.2:
        tt_(c, 'ĐÙNG!', 300, 430, T, size=110, goc=-8, col=0xFFFFFFFF)
    if 0.75 < T < 1.6:
        tt_(c, 'tách', *S.S(D[2] + 90, G - 60), T - 0.75, size=56, goc=6)
    bb(c, 'Dột **ba chỗ**, **ba cái thau**. **Ướt một giọt**, tối lau nguyên nhà!', 540, 1700, S.S(*m['dau']),
       size=40, rong=900)


def a02(c):
    """Má chỉ về gầm cầu thang (chồng 3 thau) rồi quay ra – lia nhẹ, KHÔNG qua bếp."""
    T = V['T']
    cam(c, T, [(0, *CZ1), (1.2, 3150, Y14, 1.4), (2.4, 3150, Y14, 1.4), (3.8, 1600, 1250, 1.2)], nen())
    xm, dm = di_toi(T, 2.4, 4.2, 1720, 1200)
    m = nv(c, 'ma', xm, G + 20, dict(bc='thuong', tay={1: (110, -10)} if T < 1.6 else {}, nhin=0.6 if T < 2.4 else -0.6,
                                      **(di(T) if dm else {})))
    ao_mua(c, m)
    nv(c, 'bao', 2380, G + 40, dict(bc='so', nhin=0.6 if T < 2.4 else -0.6))
    S.ra(c)
    if 1.2 < T < 2.6:
        x, y = S.S(TT.THAU_X, TT.TUONG_SAN - 40)
        S.mui_ten(c, [(x + 140, y - 300), (x + 120, y - 160), (x + 10, y - 70)], col=0xDDD8352B)


# ================================================================== B · Má đi, 3 thau
def a03(c):
    """Má (áo mưa có mũ) DẮT XE (đầu xe quay TRÁI – hướng đi) tay cầm ghi-đông, ra cửa rồi khuất. Xe + Má rời khung, tiệm trống."""
    T = V['T']
    n = nen(cua='mo', xe=False, non=False)
    cam(c, T, [(0, 560, 1250, 1.1), (3.0, 500, 1200, 1.1)], n)
    t_di = 0.6
    xx, dx = di_toi(T, t_di, t_di + 3.2, 560, -420)
    # Má đứng PHÍA SAU xe (vẽ trước xe): xe che thân dưới → hết lỗi yếm kem thò sau vai.
    m = nv(c, 'ma', xx + XM_DX, GAP_XE - 20, dict(bc='thuong', tay_kieu='buong', nhin=-0.5, **(di(T, 1.6) if dx else {})))
    ao_mua(c, m)
    xe_di(c, xx, GAP_XE, 1.7)
    tay_dat_xe(c, m, xx, GAP_XE, 1.7)
    nv(c, 'bao', 1000, G + 10, dict(bc='vui', nhin=-0.6))
    S.ra(c)
    mua_cua_s(c, T)


def mua_cua_s(c, T):
    """mưa trong ô cửa – vẽ theo toạ độ màn hình."""
    x0, y0 = S.S(0, 470); x1, y1 = S.S(150, TT.TUONG_SAN)
    if x1 <= 0:
        return
    c.save(); c.clipRect(skia.Rect.MakeLTRB(max(0, x0), y0, x1, y1))
    for i in range(26):
        x = x0 + (i * 37) % max(1, int(x1 - x0)); y = y0 + ((i * 53) + T * 1100) % max(1, int(y1 - y0))
        c.drawLine(x, y, x - 12, y + 50, net(3, 0xCCE8F0F6))
    c.restore()


def a04(c):
    """Cận cửa sắt: (Má ngoài mưa) kéo cửa xuống 'rẹt rẹt', bấm ổ khoá 'CẠCH'. Thanh: "Dạ con biết rồi Má!"."""
    T = V['T']
    n = nen(cua='khong', xe=False)
    cam(c, T, [(0, 420, 1150, 1.5), (2.4, 330, 1150, 1.7)], n)
    top = lerp(470, 760, muot(T / 1.4))
    cua_sat(c, top, khoa=T > 1.9)
    t = nv(c, 'bao', 640, G, dict(bc='vui', tay={-1: (60, 20)} if T > 0.5 else {}, nhin=-0.6))
    S.ra(c)
    mua_cua_s(c, T)
    if T < 1.5:
        tt_(c, 'RẸT RẸT', 360, 380, T, size=70, goc=4, col=0xFFFFFFFF)
    if T > 1.9:
        lx, ly = S.S(87, TT.TUONG_SAN - 97)
        tt_(c, 'CẠCH', lx + 170, ly - 130, T - 1.9, size=90, goc=-6)
    bb(c, 'Dạ con biết rồi Má!', 720, 620, S.S(*t['dau']), size=42, rong=520)


def a05(c):
    """Mưa ào: D1–D3 nhỏ giọt. Thanh chạy phải ra khỏi khung, ôm 3 thau về, đặt D3 → D2 → D1. Số 3/3."""
    T = V['T']
    cam(c, T, [(0, *CZ1)], nen())
    t_dat = [2.6, 3.2, 3.8]                           # đặt D3, D2, D1
    da = [d for d, t in zip((3, 2, 1), t_dat) if T > t]
    for d in (1, 2, 3):
        if d in da:
            S.thau(c, D[d])
        giot(c, D[d], TT.DOT_Y + 40, G - (44 if d in da else 10), T, 0.8 + d * 0.11, d * 0.3)
    S.muc_salon(c)
    # Thanh: chạy ra (phải) 0–0.9 · khuất 0.9–1.7 · ôm thau chạy vô 1.7–2.6 · đặt lần lượt
    if T < 0.9:
        x, dang = di_toi(T, 0, 0.9, 1500, 2700)
    elif T < 1.7:
        x, dang = 2800, False
    elif T < 2.6:
        x, dang = di_toi(T, 1.7, 2.6, 2700, D[3])
    elif T < 3.2:
        x, dang = di_toi(T, 2.6, 3.2, D[3], D[2])
    else:
        x, dang = di_toi(T, 3.2, 3.8, D[2], D[1])
    om = 3 - len(da) if T > 1.7 else 0
    cui = any(t - 0.15 < T < t + 0.15 for t in t_dat)
    t = nv(c, 'bao', x + (60 if om else 0), G + 30, dict(bc='vui' if T > 3.8 else 'so', tay={-1: (40, 20), 1: (40, 20)} if om else {},
                                                       **(di(T, 2.8) if dang else dict(nhun=0.05 if cui else 0))))
    if om:
        hx, hy = t[1]
        TT.thau_chong(c, (hx + t[-1][0]) / 2, hy + 30, om)
    S.ra(c)
    for t0 in t_dat:
        if t0 < T < t0 + 0.6:
            tt_(c, 'tong', 540, 1650, T - t0, size=70, goc=-4)
    if T > 3.9:
        S.so(c, '3/3 ĐỦ', col=0xFF6BD08A) if T > 4.0 else None
    if T < 1.5:
        tt_(c, 'ÀOOO', 300, 420, T, size=80, goc=-6, col=0xFFFFFFFF)


def a06(c):
    """Thanh bật tivi (cải lương), nằm dài trên salon cạnh con Mực, gác chân: "Ba chỗ ba thau. Dễ ợt!"."""
    T = V['T']
    cam(c, T, [(0, 2050, 1298, 1.2), (1.6, 1920, 1298, 1.2)], nen())
    thau3(c, T)
    bat = T > 0.6
    if bat:
        tivi_bat(c, T)
    if T < 1.4:
        x, dang = di_toi(T, 0.7, 1.4, 2250, 1700)
        nv(c, 'bao', x, G + 20, dict(bc='vui', tay={1: (90, 10)} if T < 0.7 else {}, nhin=0.6 if T < 0.7 else -0.6,
                                     **(di(T) if dang else {})))
        S.muc_salon(c, 1990, 0.45)
    else:
        r = nam(c, 1530, dict(bc='vui', chan={1: 0.5} if (T % 1.6) < 0.8 else {}))
        S.muc_salon(c, 1990, 0.45)
    S.ra(c)
    bb(c, 'Ba chỗ ba thau. **Dễ ợt!**', 480, 420, S.S(1600, MAT - 60), size=46, rong=620)


# ================================================================== C · Dột 4, dột 5 (không thoại)
def a07(c):
    """Gió 'RẦM' – khung tilt lên trần: tấm tôn rỉ xê dịch, vụn rỉ rơi; vệt ố D4 hiện ra."""
    T = V['T']
    lac(c, T, 0.2, 0.6, 14)
    cam(c, T, [(0, *CZ1), (0.6, *CZ1), (1.6, 1950, 680, 1.5), (3.0, 1950, 700, 1.5)], nen(uot=(4,) if T > 1.8 else ()))
    thau3(c, T)
    if T > 0.4:
        ri_roi(c, T)
    nam(c, 1530, dict(bc='ngac_nhien' if T > 0.3 else 'vui'))
    S.muc_salon(c, 1990, 0.45)
    S.ra(c)
    if 0.2 < T < 1.6:
        tt_(c, 'RẦM!', 540, 520, T - 0.2, size=130, goc=-8)
    if T > 1.8:
        hu.vach_rung(c, *S.S(D[4], TT.DOT_Y + 40), r=110)


def a08(c):
    """D4 'tách' trúng mũi Mực → Mực nhảy xuống chạy; nệm loang, nhỏ 'tong' xuống sàn; Thanh bật dậy, quỳ chùi bằng vạt áo."""
    T = V['T']
    cam(c, T, [(0, 1950, 700, 1.5), (0.9, 1850, Y14, 1.4)], nen(uot=(4,)))
    thau3(c, T)
    giot(c, D[4], TT.DOT_Y + 40, MAT - 70, T, 1.0, 0.0)
    if T > 1.2:
        S.nem_loang(c)
    if T > 1.8:
        giot(c, D[4] + 40, MAT + 10, G, T, 0.7, 0.2)
    if T > 2.2 and T < 3.4:
        S.vung_nuoc(c, D[4] + 40, G + 10, 30)
    if T < 1.0:
        S.muc_salon(c, 1990, 0.45)
    elif T < 2.4:
        k = muot((T - 1.0) / 1.4)
        T5.muc_ngang(c, lerp(1990, 2500, k), lerp(MAT, G + 30, min(1, k * 2)), 0.8, huong=1, pha=T * 3, chay=True)
    if T < 1.3:
        nam(c, 1530, dict(bc='ngac_nhien'))
    elif T < 2.3:
        nv(c, 'bao', 1650, MAT, dict(ngoi=True, bc='ngac_nhien', nhin=0.6))
    else:
        quet = 30 * math.sin(T * 14)
        t = nv(c, 'bao', 1850 + quet * 0.3, G - 120, dict(ngoi=True, bc='so', tay={-1: (20, 10), 1: (30 + quet * 0.3, 0)},
                                                         nhin=-0.8 if (T % 1.2) < 0.6 else 0.8))
    S.ra(c)
    if 0.9 < T < 1.7:
        tt_(c, 'TÁCH!', *S.S(1990, MAT - 260), T - 0.9, size=90, goc=-8)
    if 2.0 < T < 2.8:
        tt_(c, 'tong', *S.S(1980, G - 40), T - 2.0, size=60, goc=6)
    if T > 2.4:
        tt_(c, 'chùi chùi', 540, 1700, T - 2.4, size=60, goc=-4)


def a09(c):
    """Ánh mắt lướt qua nón đỏ trên móc → khung lia trái, Thanh chạy giật nón, chạy về đặt lên nệm hứng. Số 4/3."""
    T = V['T']
    co_non = T < 2.0
    cam(c, T, [(0, 1850, Y14, 1.4), (0.6, 1850, Y14, 1.4), (1.5, 1000, Y14, 1.4), (2.3, 1000, Y14, 1.4), (3.4, 1850, Y14, 1.4)],
        nen(uot=(4,), non=co_non))
    thau3(c, T)
    S.nem_loang(c)
    if T < 3.4:
        giot(c, D[4], TT.DOT_Y + 40, MAT - 70, T, 1.0, 0.0)
    else:
        giot(c, D[4], TT.DOT_Y + 40, MAT - 150, T, 1.0, 0.0)
        PK.non_bao_hiem(c, D[4], MAT - 130, 0xFFD8352B, 1, 62)
    if T < 0.6:
        t = nv(c, 'bao', 1850, G - 120, dict(ngoi=True, bc='ngac_nhien', nhin=-0.9))
    elif T < 2.0:
        x, dang = di_toi(T, 0.6, 1.8, 1850, 900)
        t = nv(c, 'bao', x, G + 10, dict(bc='so', tay={-1: (150, 30)} if T > 1.7 else {}, nhin=-0.8, **(di(T, 2.8) if dang else {})))
    else:
        x, dang = di_toi(T, 2.1, 3.3, 900, 1700)
        t = nv(c, 'bao', x, G + 10, dict(bc='so' if T < 3.4 else 'vui', tay={1: (60, 20)} if T < 3.4 else {}, nhin=0.6,
                                          **(di(T, 2.8) if dang else {})))
        if T < 3.4:
            hx, hy = t[1]
            non_tay(c, hx + 20, hy, day=False)
    S.ra(c)
    if 0.2 < T < 1.0:
        S.mat_nhin(c, S.S(*t['mat']), S.S(TT.MOC_NON[0], TT.MOC_NON[1] + 60))
        hu.icon(c, '!', *S.S(t['dau'][0] + 40, t['dau'][1] - 50), 1.2, t=T - 0.2)
    if 1.7 < T < 2.3:
        tt_(c, 'GIẬT!', 700, 620, T - 1.7, size=70, goc=-6)
    if T > 3.4:
        tt_(c, '4/3', 880, 360, T - 3.4, size=110, goc=-6, col=0xFFFF5A4A)
        if T > 3.8:
            tt_(c, 'phù…', *S.S(t['dau'][0] + 60, t['dau'][1] - 60), T - 3.8, size=56, goc=6)


def a10(c):
    """D5 'tách' nóc tivi, màn hình nhiễu 'XẸT'. Thanh hoảng, chộp cái TÔ đặt lên nóc tivi hứng. 5/3. '[thì thầm] Thôi xong…'."""
    T = V['T']
    cam(c, T, [(0, 1850, Y14, 1.4), (0.6, 2350, 1250, 1.5), (2.4, 2350, 1250, 1.5), (3.6, 2100, 1120, 1.12)],
        nen(uot=(4, 5) if T > 0.5 else (4,), non=False))
    thau3(c, T)
    S.nem_loang(c)
    PK.non_bao_hiem(c, D[4], MAT - 130, 0xFFD8352B, 1, 62)
    giot(c, D[4], TT.DOT_Y + 40, MAT - 150, T, 1.0, 0.0)
    if T > 0.5:
        giot(c, D[5], TT.DOT_Y + 40, NOC - 10, T, 0.8, 0.3)
    co_to = T > 2.3
    if 0.7 < T < 2.3:
        S.nhieu_tivi(c)
    else:
        tivi_bat(c, T)
    if co_to:
        to_hung(c, TT.TIVI_X, NOC - 6, 1.0)
    if T < 0.9:
        t = nv(c, 'bao', 2150, G + 20, dict(bc='so', tay={-1: (160, 60), 1: (160, 60)} if T > 0.4 else {}, nhin=0.6))
    elif T < 2.3:
        x, dang = di_toi(T, 0.9, 2.0, 2150, 2520)
        t = nv(c, 'bao', x, G + 20, dict(bc='so', tay={1: (120, 20)} if T > 1.6 else {}, nhin=0.6, **(di(T, 2.8) if dang else {})))
    else:
        t = nv(c, 'bao', 2560, G + 20, dict(bc='so', nhin=0.2))
    S.ra(c)
    if 0.6 < T < 1.6:
        tt_(c, 'XẸT!', *S.S(TT.TIVI_X + 60, NOC + 120), T - 0.6, size=100, goc=-8)
    if T > 0.8:
        tt_(c, '5/3', 880, 360, T - 0.8, size=110, goc=-6, col=0xFFFF5A4A)
    bb(c, '**Thôi xong…**', 540, 1700, S.S(*t['dau']), size=44, rong=560)


def a11(c):
    """CHUYÊN GIA (GIỮ KHUNG RỘNG, máy đứng yên, ~10s KHÔNG THOẠI): Thanh canh nhịp giọt, đẩy–kéo thau qua lại,
    chạy giữa cụm thau và tivi (nhấc tô đổ), mặt quyết tâm. Số 5/3."""
    T = V['T']
    cam(c, T, [(0, 2100, 1080, 1.1)], nen(uot=(4, 5), non=False))   # MÁY ĐỨNG YÊN – chỉ Thanh động
    sw = math.sin(T * 2.2)
    for d in (1, 2, 3):
        dx = int(26 * sw) if d == 2 else int(-16 * sw) if d == 1 else int(12 * sw)
        S.thau(c, D[d] + dx)
        giot(c, D[d] + dx, TT.DOT_Y + 40, G - 44, T, 0.9 + d * 0.13, d * 0.37)
    S.nem_loang(c)
    PK.non_bao_hiem(c, D[4], MAT - 130, 0xFFD8352B, 1, 62)
    giot(c, D[4], TT.DOT_Y + 40, MAT - 150, T, 1.0, 0.0)
    tivi_bat(c, T)
    o_tivi = (T % 3.4) < 1.4                       # pha đứng ở tivi nhấc tô đổ
    to_hung(c, TT.TIVI_X, NOC - 6, 1.0, day=not o_tivi)
    giot(c, D[5], TT.DOT_Y + 40, NOC - 60, T, 0.8, 0.3)
    xr = lerp(2000, 2500, math.sin(T * 1.85) * 0.5 + 0.5)
    quet = 24 * math.sin(T * 11)
    nv(c, 'bao', xr, G + 20, dict(bc='gian', tay={-1: (40 + quet, 20), 1: (40 - quet, 24)},
                                   nhin=0.6 if math.sin(T * 1.85) > 0 else -0.5, nhun=0.02 * abs(math.sin(T * 9))))
    S.ra(c)
    tt_(c, '5/3', 880, 360, 1.0, size=110, goc=-6, col=0xFFFF5A4A)
    if (T % 3.4) < 0.5:
        tt_(c, 'đổ!', *S.S(TT.TIVI_X - 10, NOC + 160), (T % 3.4), size=56, goc=-6)
    elif 1.8 < (T % 3.4) < 2.3:
        tt_(c, 'đẩy!', 540, 1680, (T % 3.4) - 1.8, size=56, goc=-4)


# ================================================================== D · Vo gạo, cái nón
def a13(c):
    """Cận lòng nồi: nước đục ngầu, vụn rỉ nổi trên gạo. Mưa nhỏ dần."""
    T = V['T']
    cam(c, T, [(0, 2400, 900, 2.4), (2.0, 2400, 890, 2.6)], nen(uot=(4, 5), non=False, long_noi=False))
    tivi_bat(c, T)
    S.long_noi_tivi(c, 'duc'); S.hot_gao(c)
    S.ra(c)
    bb(c, '**Thôi xong…**', 540, 1700, (540, 1080), size=46, rong=600)


def a14(c):
    """Bếp: vo gạo dưới vòi – đang hứng vòi lần hai thì 'TÁCH–XẸT' ngoài kia → giật mình vặn vòi hết cỡ, nước ào; bấm nồi 'tạch'."""
    T = V['T']
    cam(c, T, [(0, 2400, 1300, 1.4), (1.2, 3900, Y14, 1.4), (5.4, 3900, Y14, 1.4)], nen(uot=(4, 5), non=False, long_noi=False))
    if T < 1.2:
        x, dang = di_toi(T, 0, 1.2, 2450, 4020)
    else:
        x, dang = 4020, False
    giat = 3.0 < T < 3.5
    t = nv(c, 'bao', x, G + 10, dict(bc='ngac_nhien' if 3.0 < T < 4.2 else 'so', nhin=-0.8 if giat else 0.7,
                                      tay={-1: (70, 40), 1: (60, 50)} if 1.2 < T < 4.6 else {},
                                      **(di(T, 2.8) if dang else dict(nhun=-0.04 if giat else 0))))
    hx, hy = t[-1]
    if T < 4.6:
        lx = TT.BON_RUA_X + 10 if T > 1.2 else hx
        TT.long_noi(c, lx, (TT.TUONG_SAN + 40 - 0.56 * 540 - 30) if T > 1.2 else hy + 20, 'duc' if T < 2.2 else 'sach')
    vx, vy = TT.BON_RUA_X + 30, TT.TUONG_SAN + 40 - 0.56 * 540 - 104
    if 1.4 < T < 2.6 or 2.8 < T < 4.4:
        w = 26 if T > 3.2 else 10
        c.drawRect(skia.Rect.MakeXYWH(vx - w / 2, vy, w, 70), to(0xCC8FC4E6))
    if T > 4.6:
        k_ = TT.k
        k_(c, TT.hcn(TT.NOI_COM_X - 18, TT.TUONG_SAN + 40 - 0.56 * 540 - 8 - 24, 36, 14, 4), 0xFFE84A3A, TT.LN_NHO)
    S.ra(c)
    if 1.5 < T < 2.7:
        tt_(c, 'xào xạc', 300, 1650, T - 1.5, size=60, goc=-4)
    if 2.9 < T < 3.8:
        tt_(c, 'TÁCH–XẸT!', 280, 420, T - 2.9, size=80, goc=-8)
        S.mat_nhin(c, S.S(*t['mat']), (40, 700))
    if 3.2 < T < 4.2:
        tt_(c, 'ÀO!', *S.S(vx + 70, vy + 30), T - 3.2, size=80, goc=8)
    if 4.6 < T < 5.4:
        tt_(c, 'tạch', *S.S(TT.NOI_COM_X, TT.TUONG_SAN - 420), T - 4.6, size=60, goc=-4)


def a15(c):
    """Mưa ngớt. Thanh bưng nón đầy nước khép nép ra cửa → cửa khoá ngoài kẹt cứng → treo tạm nón lên móc: "Lát đổ…"."""
    T = V['T']
    t_treo = moc(0, 4.3) - 0.3
    co_non_moc = T > t_treo
    cam(c, T, [(0, 1850, Y14, 1.4), (0.6, 1850, Y14, 1.4), (2.6, 800, 1250, 1.2)],
        nen(uot=(4, 5), non=co_non_moc))
    thau3(c, T, roi=T < 1.2)
    S.nem_loang(c)
    if T < 1.0:
        PK.non_bao_hiem(c, D[4], MAT - 130, 0xFFD8352B, 1, 62)
        c.drawPath(oval(D[4], MAT - 130 + 62 * 1.4, 62 * 0.8, 11), to(S.NUOC))
    if T < 1.0:
        t = nv(c, 'bao', 1950, G + 30, dict(bc='so', tay={-1: (60, 20)} if T > 0.5 else {}, nhin=-0.6))
    elif T < t_treo:
        x, dang = di_toi(T, 1.0, t_treo, 1950, 330)
        t = nv(c, 'bao', x, G + 30, dict(bc='so', tay={-1: (50, 20), 1: (50, 20)}, nhin=-0.3, **(di(T, 1.3, 0.35) if dang else {})))
    else:
        t = nv(c, 'bao', lerp(330, 640, muot((T - t_treo) / 0.6)), G + 30,
               dict(bc='so', tay={-1: (110, 20)} if T < t_treo + 0.4 else {}, nhin=-0.7 if T < t_treo + 0.2 else 0.4))
    if 1.0 < T < t_treo:
        hx, hy = t[-1]
        non_tay(c, hx + 30, hy + 10, huong=-1, nghieng=4 * math.sin(T * 6))
    S.ra(c)
    if t_treo - 1.2 < T < t_treo:
        hu.icon(c, '?', *S.S(t['dau'][0] + 60, t['dau'][1] - 40), 1.0, t=T - (t_treo - 1.2))
        tt_(c, 'lạch cạch', 300, 620, T - (t_treo - 1.2), size=60, goc=-6)
    bb(c, 'Lát đổ…', 760, 360, S.S(*t['dau']), size=46, rong=360)


def a16(c):
    """Về salon, nhìn sàn khô, chống nạnh, nằm vật ra ngủ; Mực leo lên nằm cạnh. "Năm chỗ… mà sàn khô re!"."""
    T = V['T']
    cam(c, T, [(0, 800, 1250, 1.2), (1.6, 1750, Y14, 1.4)], nen(uot=(4, 5), long_noi=False))
    thau3(c, T, roi=False)
    S.nem_loang(c)
    t_nam = 2.2
    if T < 1.6:
        x, dang = di_toi(T, 0, 1.6, 700, 1650)
        nv(c, 'bao', x, G + 20, dict(bc='vui', **(di(T) if dang else {})))
    elif T < t_nam:
        nv(c, 'bao', 1650, G + 20, dict(bc='vui', tay_kieu='chong_nanh', nhin=0.0))
    else:
        nam(c, 1530, dict(bc='vui', chop=1 if T > moc(0, 2.5) + 1.6 else 0))
    if T > 3.0:
        S.muc_salon(c, 1990, 0.45)
    elif T > 2.2:
        T5.muc_ngang(c, lerp(2300, 2000, muot((T - 2.2) / 0.8)), lerp(G + 20, MAT, muot((T - 2.2) / 0.8)), 0.7, huong=-1, pha=T * 3)
    S.ra(c)
    bb(c, 'Năm chỗ… mà **sàn khô re!**', 520, 420, S.S(1600, MAT - 60), size=44, rong=640)
    tz = moc(0, 2.5) + 1.8
    if T > tz:
        tt_(c, 'Zzz', *S.S(1500, MAT - 200), T - tz, size=70, goc=-10, col=0xFFFFFFFF)


# ================================================================== CHIỀU → TỐI (cross-dissolve · KHÔNG CẮT)
def a_toi(c):
    """F: Thanh thở phào nằm nghỉ, con Mực leo lên nằm cạnh – nền chiều MỜ DẦN sang TỐI (đèn vàng), KHÔNG cắt cảnh."""
    T = V['T']
    k = muot(min(1.0, T / 2.4))
    S.cam(c, 1700, Y14, 1.4, nen(uot=(4, 5), non=False))      # nền chiều + set transform (toạ độ world)
    if k > 0:
        nt = nen('toi', uot=(4, 5), non=False)
        c.saveLayerAlpha(None, int(255 * k))
        c.drawImageRect(nt, skia.Rect.MakeWH(nt.width(), nt.height()), skia.Rect.MakeWH(TT.W, TT.H), S.LOC)
        c.restore()
    for d in (1, 2, 3):
        S.thau(c, D[d])
    to_hung(c, TT.TIVI_X, NOC - 6, 1.0); ca_hung(c, D[4], G - 36)
    nam(c, 1530, dict(bc='vui', chop=1))
    cho(c, 1770, MAT - 4, 0.56)
    S.ra(c)
    tt_(c, 'Zzz', *S.S(1500, MAT - 220), T, size=64, goc=-10, col=0xFFFFFFFF)


# ================================================================== E · TỐI (liền mạch, không cắt)
def a17(c):
    """CÙNG KHUNG salon, tối, lâm râm: tiếng ổ khoá + cửa sắt kéo lên 'RẸT' → Thanh giật mình ngồi dậy."""
    T = V['T']
    cam(c, T, [(0, 1750, Y14, 1.4)], nen('toi', long_noi=False))
    thau3(c, T * 0.6)
    S.nem_loang(c)
    if T < 1.0:
        nam(c, 1530, dict(bc='vui', chop=1))
    else:
        nv(c, 'bao', 1650, MAT, dict(ngoi=True, bc='ngac_nhien', nhin=-0.9))
    S.muc_salon(c, 1990, 0.45)
    S.ra(c)
    if T < 1.0:
        tt_(c, 'Zzz', *S.S(1500, MAT - 200), 1.0, size=70, goc=-10, col=0xFFFFFFFF)
    if 0.5 < T < 1.6:
        tt_(c, 'RẸT!', 200, 600, T - 0.5, size=110, goc=-8, col=0xFFFFFFFF)
    if T > 1.0:
        hu.icon(c, '!', *S.S(1650, MAT - 380), 1.2, t=T - 1.0)


def a18(c):
    """Lia trái theo tiếng cửa: Má (áo mưa ướt) đi vô, ngó sàn khô, 3 thau tong tong đúng chỗ, gật gù – đi ngang móc không để ý nón."""
    T = V['T']
    cam(c, T, [(0, 1750, Y14, 1.4), (0.8, 900, Y14, 1.4), (2.0, 1000, Y14, 1.4)], nen('toi', long_noi=False))
    thau3(c, T * 0.6, co=(1,))
    xm, dm = di_toi(T, 0.4, 2.2, -150, 1150)
    m = nv(c, 'ma', xm, G + 20, dict(bc='vui' if T > 2.2 else 'thuong', tay_kieu='chong_nanh' if T > 2.4 else 'buong',
                                      nhin=0.6, dau_dy=0.01 * abs(math.sin(T * 6)) if T > 2.6 else 0, **(di(T) if dm else {})))
    ao_mua(c, m, uot=True)
    S.ra(c)
    bb(c, 'Sàn khô. **Giỏi!**', 640, 360, S.S(*m['dau']), size=48, rong=480)


def a19(c):
    """CÚ LẬT 1: Má đi ngang salon, ánh mắt dừng ở VÒNG NƯỚC RỈ loang trên nệm (chỗ con Mực); Thanh gãi đầu chống chế."""
    T = V['T']
    cam(c, T, [(0, 1000, Y14, 1.4), (1.2, 1850, Y14, 1.4), (2.6, 1850, Y14, 1.4)], nen('toi'))
    thau3(c, T * 0.5)
    S.nem_loang(c)
    xm, dm = di_toi(T, 0, 1.4, 1150, 2050)
    m = nv(c, 'ma', xm, G + 20, dict(bc='thuong' if T < 1.8 else 'ngac_nhien', nhin=-0.6, **(di(T) if dm else {})))
    ao_mua(c, m, uot=True)
    nv(c, 'bao', 2450, G + 30, dict(bc='so', tay_kieu='gai_gay' if T > 1.8 else 'buong', nhin=-0.6))
    S.ra(c)
    if T > 1.8:
        S.mat_nhin(c, S.S(*m['mat']), S.S(1850, MAT - 10))
        hu.icon(c, '?', *S.S(m['dau'][0] + 40, m['dau'][1] - 50), 1.0, t=T - 1.8)


def a20(c):
    """Má bưng nồi đi ngang tivi: 'TÁCH' – giọt D5 trúng ngay hột gạo trên nóc tivi. Cận. Má ngước lên vệt ố mới, nhìn xuống Thanh."""
    T = V['T']
    cam(c, T, [(0, 2700, 1300, 1.4), (1.4, 2400, 1300, 1.4), (1.9, 2400, 900, 2.4), (3.4, 2400, 900, 2.4), (4.4, 2400, 700, 1.5)],
        nen('toi', long_noi=False))
    S.hot_gao(c)
    xm, dm = di_toi(T, 0, 1.4, 3200, 2600)
    m = nv(c, 'ma', xm, G + 20, dict(bc='lau_ca' if T > 3.4 else 'thuong', tay={1: (60, 40), -1: (60, 40)},
                                      nhin=-0.4, **(di(T) if dm else {})))
    hx, hy = m[1]
    TT.noi_com(c, (hx + m[-1][0]) / 2, hy + 30, 0.9)
    giot(c, D[5], TT.DOT_Y + 40, NOC - 8, T, 1.6, 0.5)
    if T > 1.6:
        S.vung_nuoc(c, TT.TIVI_X - 120, NOC - 4, 26, 6)
    S.ra(c)
    if 1.5 < T < 2.6:
        tt_(c, 'TÁCH!', 760, 600, T - 1.5, size=110, goc=-8)
    if 1.9 < T < 3.4:
        x, y = S.S(TT.TIVI_X - 120, NOC - 4)
        c.drawCircle(x, y, 60, net(8, 0xFFD8352B))
    bb(c, 'Hút nước… mà gạo **leo lên nóc tivi** hút hả con?', 540, 1650, (540, 1400), size=42, rong=880)


# ================================================================== F · Cái nón
def a21(c):
    """Thanh ưỡn ngực chỉ sàn: "con đâu có phạm luật!" · Má ngước vệt ố 4, nhìn nệm loang tròn đúng cỡ đáy nón."""
    T = V['T']
    cam(c, T, [(0, 2250, Y14, 1.4), (1.0, 2050, Y14, 1.4)], nen('toi', long_noi=False))
    S.nem_loang(c)
    m = nv(c, 'ma', 2350, G + 10, dict(bc='lau_ca', tay_kieu='chong_nanh', nhin=-0.6, nghieng=-6 if T > moc(0, 0.4) + 1.5 else 0))
    ao_mua(c, m, uot=True)
    t = nv(c, 'bao', 1800, G + 40, dict(bc='vui', tay={1: (40, 10)}, nhin=0.6, nhun=-0.02))
    S.ra(c)
    k = moc(0, 0.4) + 1.5
    if T > k:
        S.mat_nhin(c, S.S(*m['mat']), S.S(D[4], TT.DOT_Y + 300))
    if T > k + 1.0:
        S.mat_nhin(c, S.S(*m['mat']), S.S(D[4], MAT - 10))
    bb(c, 'Dạ… nhưng **sàn khô re** mà Má! Con **đâu có phạm luật**!', 540, 300, S.S(*t['dau']), size=40, rong=900)


def a22(c):
    """Rộng: ánh mắt Má trượt sang trái – nón đỏ oằn trên móc. Thanh thấy, mặt tái."""
    T = V['T']
    cam(c, T, [(0, 1700, 1150, 1.15), (2.0, 1200, 1150, 1.0)], nen('toi', long_noi=False))
    S.nem_loang(c)
    m = nv(c, 'ma', 1500, G + 10, dict(bc='lau_ca', nhin=-0.9))
    ao_mua(c, m, uot=True)
    nv(c, 'bao', 1250, G + 40, dict(bc='so' if T > 1.6 else 'vui', nhin=-0.9 if T > 1.2 else 0.5))
    S.ra(c)
    if T > 0.6:
        S.mat_nhin(c, S.S(*m['mat']), S.S(TT.MOC_NON[0], TT.MOC_NON[1] + 70))
    if T > 1.6:
        hu.icon(c, 'mo_hoi', *S.S(1320, G - 470), 1.2, t=T - 1.6)


def a23(c):
    """Thanh phóng lên giành nón: "Để con cất cho Má!" – giật mạnh → nước ĐỔ ÀO lên chân, loang sàn. Má: "Giờ thì ướt rồi đó."."""
    T = V['T']
    t_giat = moc(0, 0.3) + 1.2
    cam(c, T, [(0, 1200, 1150, 1.0), (1.0, 850, Y14, 1.4)], nen('toi', non=T < t_giat, long_noi=False))
    k_do = muot((T - t_giat - 0.1) / 0.5)
    if T > t_giat + 0.2:
        S.vung_nuoc(c, 830, G + 30, 60 + 140 * muot((T - t_giat - 0.2) / 0.8), 14 + 26 * muot((T - t_giat - 0.2) / 0.8))
    xt, dt_ = di_toi(T, 0, 0.9, 1250, 830)
    t = nv(c, 'bao', xt, G + 20, dict(bc='so', tay={-1: (100, 30), 1: (100, 30)} if T > 0.9 else {}, nhin=-0.3,
                                      **(di(T, 2.8) if dt_ else {})))
    if T > t_giat:
        hx, hy = t[1]
        non_tay(c, hx - 30, hy + 10 + 40 * k_do, day=k_do < 0.4, huong=-1, nghieng=-110 * k_do)
        if 0.1 < k_do and T < t_giat + 1.2:
            c.drawPath(poly([(hx - 70, hy - 10), (hx - 20, hy - 10), (830 - 40, G - 20), (830 - 130, G - 10)]), to(0xB08FC4E6))
    m = nv(c, 'ma', 1180, G + 10, dict(bc='lau_ca', tay_kieu='chong_nanh' if T > t_giat + 1.5 else 'buong', nhin=-0.7))
    ao_mua(c, m, uot=True)
    S.ra(c)
    if t_giat < T < t_giat + 1.2:
        tt_(c, 'ÀO!', 300, 1300, T - t_giat, size=120, goc=-8)
    bb(c, 'Để… để con cất cho Má!', 420, 300, S.S(*t['dau']), size=40, rong=600)
    bb(c, 'Ừ. **Giờ thì ướt rồi đó.**', 640, 1700, S.S(*m['dau']), size=44, rong=620)


# ================================================================== G · Phạt êm
def a24(c):
    """Thanh cầm cây lau nhà lau từ cửa vô tới giữa nhà, mồ hôi nhễ nhại; Má ngồi salon ăn cháo, Mực nằm cạnh Má."""
    T = V['T']
    cam(c, T, [(0, 1100, 1300, 1.2), (4.0, 1700, 1300, 1.2)], nen('toi', long_noi=False))
    xt = lerp(900, 2050, muot(T / 4.4))
    S.vung_nuoc(c, max(xt - 60, 830), G + 30, max(10, 150 - (xt - 900) * 0.3), 30)
    m = nv(c, 'ma', 1650, MAT, dict(ngoi=True, bc='vui', tay={1: (60, 60 + 20 * math.sin(T * 3))}, nhin=-0.5))
    hx, hy = m[1]
    c.drawPath(oval(hx + 10, hy - 8, 36, 12), to(0xFFF6F2EA)); c.drawPath(oval(hx + 10, hy - 8, 36, 12), net(3))
    S.muc_salon(c, 1900, 0.5)
    quet = 50 * math.sin(T * 6)
    t = nv(c, 'bao', xt, G + 20, dict(bc='so', tay={-1: (40, 30), 1: (40, 30)}, nhin=-0.4, **di(T, 1.2, 0.3)))
    c.drawLine(xt - 30, t[1][1] - 120, xt - 110 + quet, G + 30, net(12, 0xFF3E7CC4))
    c.drawPath(oval(xt - 110 + quet, G + 34, 40, 10), to(0xFFE9E4D8))
    S.ra(c)
    hu.icon(c, 'mo_hoi', *S.S(xt + 60, G - 470), 1.2, t=T % 1.0)
    tt_(c, 'xoẹt xoẹt', 540, 1700, T % 0.8, size=56, goc=-4)


def a25(c):
    """Lau tới trước kệ tivi: D5 'tách' xuống nóc tivi trống – 'xẹt'. Thanh nhìn Má. Má đưa tô cháo, hất cằm về ghế đẩu."""
    T = V['T']
    cam(c, T, [(0, 2250, Y14, 1.4)], nen('toi', long_noi=False))
    giot(c, D[5], TT.DOT_Y + 40, NOC - 10, T, 1.2, 0.0)
    if 0.9 < T < 1.6:
        S.nhieu_tivi(c)
    m = nv(c, 'ma', 1980, MAT, dict(ngoi=True, bc='lau_ca', tay={1: (90, 10)} if T > moc(0, 1.8) else {}, nhin=0.6))
    if T > moc(0, 1.8):
        hx, hy = m[1]
        c.drawPath(oval(hx + 10, hy - 8, 36, 12), to(0xFFF6F2EA)); c.drawPath(oval(hx + 10, hy - 8, 36, 12), net(3))
    nv(c, 'bao', 2500, G + 40, dict(bc='so', nhin=-0.6 if T > 1.2 else 0.3))
    S.ra(c)
    if 0.9 < T < 1.9:
        tt_(c, 'tách – XẸT', *S.S(TT.TIVI_X + 40, NOC - 120), T - 0.9, size=70, goc=-6)
    bb(c, 'Lau xong rồi thì… **con hứng thế tô** nghen.', 540, 300, S.S(*m['dau']), size=40, rong=880)


def a26(c):
    """Zoom ra: Thanh kéo ghế đẩu sát kệ, đứng lên, giơ tô cháo đúng chỗ lòng nồi hồi chiều, dưới D5 'tách'. Mực ngửa mặt hứng D4."""
    T = V['T']
    cam(c, T, [(0, 2300, 1300, 1.4), (2.4, 2150, 1150, 1.0)], nen('toi', long_noi=False))
    thau3(c, T, roi=True)
    giot(c, D[4], TT.DOT_Y + 40, MAT - 60, T, 1.1, 0.4)
    S.muc_salon(c, 1850, 0.55)
    gx = lerp(2500, TT.TIVI_X, muot(T / 0.8))
    gy = T5.ghe_nhua(c, gx, G + 90, 1.5, 3)
    if T < 1.0:
        t = nv(c, 'bao', gx + 120, G + 40, dict(bc='so', nhin=-0.4, tay={-1: (40, 10)}))
    else:
        len_ = muot((T - 1.0) / 0.4)
        t = nv(c, 'bao', TT.TIVI_X, lerp(G + 40, gy, len_), dict(bc='khoc_nen', tay={-1: (172, 0), 1: (172, 0)} if T > 1.4 else {}, nhin=0.0),
               bong=False)
    if T > 1.4:
        bx, by = TT.TIVI_X, min(t[1][1], t[-1][1]) - 6
        p = poly([(bx - 60, by - 40), (bx + 60, by - 40), (bx + 36, by), (bx - 36, by)])
        c.drawPath(p, to(0xFFF6F2EA)); c.drawPath(p, net(3))
        c.drawPath(oval(bx, by - 40, 60, 12), to(0xFFE9DCC0)); c.drawPath(oval(bx, by - 40, 60, 12), net(3))
        giot(c, D[5], TT.DOT_Y + 40, by - 40, T, 1.0, 0.2)
    nv(c, 'ma', 1720, MAT, dict(ngoi=True, bc='vui', nhin=0.6))
    S.ra(c)
    bb(c, 'Má ơiii…', 820, 380, S.S(*t['dau']), size=48, rong=360)


# ================================================================== D · Dột 4 (nóc tivi) + trèo ghế đặt tô
def aD(c):
    """Gió RẦM, tôn rỉ xê dịch → D5 'tách' NÓC TIVI, màn hình 'XẸT'. Thanh chạy lấy tô, kéo ghế đẩu, TRÈO lên đặt tô. 4/3. '[thì thầm] Thôi xong…'."""
    T = V['T']
    lac(c, T, 0.1, 0.5, 12)
    cam(c, T, [(0, 1980, 1120, 1.12), (0.8, 2150, 900, 1.25), (3.6, 2200, 1060, 1.12)], nen(uot=(5,) if T > 0.8 else (), non=False))
    thau3(c, T)
    if 0.2 < T < 1.3:
        ri_roi(c, T, x0=2250, x1=2560)
    if T > 1.0:
        giot(c, D[5], TT.DOT_Y + 40, NOC - 10, T, 0.8, 0.2)
    co_to = T > 3.0
    if 1.1 < T < 3.0:
        S.nhieu_tivi(c)
    else:
        tivi_bat(c, T)
    gx_ghe = lerp(2700, TT.TIVI_X + 150, muot((T - 1.9) / 0.8)) if T > 1.9 else 2700
    T5.ghe_nhua(c, gx_ghe, G + 70, 1.4, 3)
    if co_to:
        to_hung(c, TT.TIVI_X, NOC - 6, 1.0)
    if T < 0.8:
        nam(c, 1530, dict(bc='ngac_nhien'))
    elif T < 2.0:
        x, dang = di_toi(T, 0.9, 1.9, 1720, TT.TIVI_X + 150)
        nv(c, 'bao', x, G + 20, dict(bc='so', tay={1: (90, 20)} if T > 1.6 else {}, nhin=0.6, **(di(T, 2.6) if dang else {})))
    else:
        ly = lerp(G + 20, G - 96, muot((T - 2.0) / 0.7))          # trèo LÊN ghế (chân ở mặt ghế)
        nv(c, 'bao', TT.TIVI_X + 150, ly, dict(bc='so', tay={-1: (150, -60)} if T > 2.4 else {}, nhin=-0.3))
    S.ra(c)
    if 0.1 < T < 1.2:
        tt_(c, 'RẦM!', 540, 520, T - 0.1, size=120, goc=-8)
    if 1.1 < T < 2.3:
        tt_(c, 'tách–XẸT!', *S.S(TT.TIVI_X + 20, NOC + 130), T - 1.1, size=80, goc=-8)
    if T > 1.2:
        tt_(c, '4/3', 880, 360, T - 1.2, size=110, goc=-6, col=0xFFFF5A4A)
    bb(c, '**Thôi xong…**', 540, 1700, S.S(1760, MAT - 60), size=44, rong=560)


# ================================================================== E · Dột 5 (salon) + CHUYÊN GIA trượt thau + ca
def aE(c):
    """D4 'tách' trước salon (so le D1). Thanh hết thau → TRƯỢT một thau qua lại D1↔D4, rồi chộp CÁI CA đặt nốt → cả 5 chỗ có đồ hứng, SÀN KHÔ. 5/3. 'Năm chỗ… mà sàn khô re!'."""
    T = V['T']
    cam(c, T, [(0, 2050, 1120, 1.08)], nen(uot=(4, 5), non=False))       # MÁY ĐỨNG YÊN – chỉ Thanh động
    tivi_bat(c, T)
    to_hung(c, TT.TIVI_X, NOC - 6, 1.0)
    giot(c, D[5], TT.DOT_Y + 40, NOC - 60, T, 0.9, 0.2)
    for d in (2, 3):
        S.thau(c, D[d]); giot(c, D[d], TT.DOT_Y + 40, G - 44, T, 0.9 + d * 0.1, d * 0.3)
    t_ca = 6.5
    if T < t_ca:
        ph = math.sin(T * 2.3) * 0.5 + 0.5                              # 0..1 trượt qua lại
        xthau = lerp(D[1], D[4], ph)
        S.thau(c, xthau)
        giot(c, D[1], TT.DOT_Y + 40, G - (44 if ph < 0.4 else 8), T, 0.85, 0.0)
        giot(c, D[4], TT.DOT_Y + 40, (G - 44 if ph > 0.6 else G - 8), T, 0.8, 0.3)
        quet = 24 * math.sin(T * 11)
        nv(c, 'bao', xthau + 95, G + 20, dict(bc='gian', tay={-1: (60 + quet, 24), 1: (60 - quet, 24)},
                                              nhin=-0.5 if ph < 0.5 else 0.5, nhun=0.02 * abs(math.sin(T * 9))))
    else:
        S.thau(c, D[1]); giot(c, D[1], TT.DOT_Y + 40, G - 44, T, 0.85, 0.0)
        ca_hung(c, D[4], G - 36)
        giot(c, D[4], TT.DOT_Y + 40, G - 40, T, 0.8, 0.3)
        nv(c, 'bao', 2000, G + 20, dict(bc='vui', tay_kieu='chong_nanh', nhin=0.4))
    S.ra(c)
    tt_(c, '5/3', 880, 360, 1.0, size=110, goc=-6, col=0xFFFF5A4A)
    if T < t_ca and (T % 1.6) < 0.5:
        tt_(c, 'đẩy!', *S.S(D[1] + 130, 1680), (T % 1.6), size=56, goc=-4)
    if T > t_ca + 0.3:
        hu.icon(c, 'mo_hoi', *S.S(2000, G - 470), 1.0, t=T - t_ca - 0.3)
    bb(c, 'Năm chỗ… mà **sàn khô re!**', 520, 420, S.S(1950, MAT - 60), size=44, rong=640)


# ================================================================== G · Má về + CON CHÓ PHÁ
def aG(c):
    """G (TỐI): 'brừm' xe Má về → con Mực mừng PHÓNG ra cửa → TÔNG đổ thau D1, nước ĐỔ ÀO. Má chạy xe tới, BƯỚC XUỐNG, kéo cửa 'RẸT' vô, khựng."""
    T = V['T']
    cua = 'mo' if T > 3.4 else 'khong' if T > 2.9 else None
    cam(c, T, [(0, 1700, Y14, 1.4), (1.6, 1450, 1300, 1.2), (3.6, 1150, 1300, 1.18)],
        nen('toi', uot=(4, 5), non=False, cua=cua, xe=T > 3.1))
    for d in (2, 3):
        S.thau(c, D[d])
    to_hung(c, TT.TIVI_X, NOC - 6, 1.0); ca_hung(c, D[4], G - 36)
    t_tong = 2.4
    if T < t_tong:
        S.thau(c, D[1])
    else:
        thau_do(c, D[1], G, muot((T - t_tong) / 1.1))
    if T < 1.0:
        cho(c, 1850, MAT - 4, 0.58)
    elif T < t_tong:
        cx, _ = di_toi(T, 1.0, t_tong, 1850, 1625)
        cho(c, cx, G - 6, 0.6, lean=-14, chay=True)
    else:
        cho(c, 1580, G - 6, 0.56)
    if T < 1.2:
        nam(c, 1530, dict(bc='vui', chop=1))
    elif T < t_tong:
        nv(c, 'bao', 1560, MAT, dict(ngoi=True, bc='ngac_nhien', nhin=-0.6))
    else:
        nv(c, 'bao', 1560, G + 20, dict(bc='ngac_nhien', tay={-1: (120, -30), 1: (120, -30)}, nhin=-0.7))
    if T > 3.1:
        xm, dm = di_toi(T, 3.4, 5.2, 360, 1020)
        m = nv(c, 'ma', xm, G + 20, dict(bc='ngac_nhien', nhin=0.6, **(di(T) if dm else {})))
        ao_mua(c, m, uot=True)
    S.ra(c)
    if 0.2 < T < 1.5:
        tt_(c, 'brừm brừm', 240, 460, T - 0.2, size=66, goc=-6, col=0xFFFFFFFF)
    if t_tong < T < t_tong + 1.1:
        tt_(c, 'RỔN–ÀO!', *S.S(1560, G - 140), T - t_tong, size=104, goc=-8)
    if 2.9 < T < 3.9:
        tt_(c, 'RẸT!', 200, 600, T - 2.9, size=100, goc=-8, col=0xFFFFFFFF)


# ================================================================== H · Phán xử
def aH(c):
    """Má nhìn trận địa thau + tô + bãi nước. 'Nhà hay vựa thau?' · Thanh chỉ chó 'tại con chó phá!' · Má dúi cây lau 'Luật là luật. Lau cả nhà.'."""
    T = V['T']
    cam(c, T, [(0, 1480, 1300, 1.15), (1.4, 1850, 1250, 1.12)], nen('toi', uot=(4, 5), non=False, cua='mo', xe=True))
    for d in (2, 3):
        S.thau(c, D[d])
    to_hung(c, TT.TIVI_X, NOC - 6, 1.0); ca_hung(c, D[4], G - 36)
    thau_do(c, D[1], G, 1.0)
    cho(c, 1560, G - 6, 0.56)
    dua = T > moc(2, 4.5)
    m = nv(c, 'ma', 1230, G + 10, dict(bc='lau_ca', tay_kieu='buong' if dua else 'chong_nanh', nhin=0.6))
    ao_mua(c, m, uot=True)
    if dua:
        hx, hy = m[-1]
        c.drawLine(hx, hy, hx + 70, hy + 300, net(12, 0xFF3E7CC4))           # đưa cây lau
        c.drawPath(oval(hx + 70, hy + 304, 40, 10), to(0xFFE9E4D8))
    t = nv(c, 'bao', 1950, G + 30, dict(bc='so', tay_kieu='gai_gay' if T < 2.6 else 'buong', nhin=-0.6))
    S.ra(c)
    bb(c, 'Nhà hay **vựa thau** vậy con?', 500, 360, S.S(*m['dau']), size=44, rong=640)
    bb(c, 'Dạ… **tại con chó phá**!', 560, 1650, S.S(*t['dau']), size=44, rong=560)
    bb(c, 'Luật là luật. **Lau cả nhà.**', 500, 360, S.S(*m['dau']), size=44, rong=640)


# ================================================================== I · Lau nhà + kết
def aI(c):
    """Thanh HAI TAY NẮM cán cây lau, lau từ vũng nước; Mực ngoe nguẩy vô tội. Giọt mới 'tách' trúng đầu Thanh. 'Má ơiii…'."""
    T = V['T']
    cam(c, T, [(0, 1700, 1300, 1.2), (3.0, 1620, 1250, 1.15)], nen('toi', uot=(4, 5), non=False))
    for d in (2, 3):
        S.thau(c, D[d])
    to_hung(c, TT.TIVI_X, NOC - 6, 1.0); ca_hung(c, D[4], G - 36); S.thau(c, D[1])
    S.vung_nuoc(c, 1520, G + 30, max(24, 170 - T * 42), 30)
    nv(c, 'ma', 1980, MAT, dict(ngoi=True, bc='vui', nhin=0.6))
    cho(c, 2120, MAT - 4, 0.56)
    quet = 50 * math.sin(T * 6)
    t = nv(c, 'bao', 1600, G + 20, dict(bc='khoc_nen', tay={-1: (50, 24), 1: (50, 24)}, nhin=-0.3, **di(T, 1.2, 0.3)))
    hx, hy = t[1]
    c.drawLine(hx, hy, 1470 + quet, G + 30, net(12, 0xFF3E7CC4))             # cán cây lau trong tay
    c.drawPath(oval(1470 + quet, G + 34, 42, 10), to(0xFFE9E4D8))
    if T > 3.0:
        giot(c, 1600, TT.DOT_Y + 40, t['dau'][1] - 10, T, 1.2, 0.0)
    S.ra(c)
    tt_(c, 'xoẹt xoẹt', 540, 1700, T % 0.8, size=56, goc=-4)
    if T > 3.4:
        tt_(c, 'tách', *S.S(1600, G - 430), T - 3.4, size=60, goc=6)
    bb(c, '**Má ơiii…**', 760, 360, S.S(*t['dau']), size=48, rong=380)


def a_end(c):
    hu.end_card(c, t=V['T'])


# (tên, bắt đầu, kết thúc, hàm) – mốc GỐC; cảnh có thoại tự giãn. BẢN 7: MỘT TAKE, không cắt (chiều→tối qua a_toi); cao trào CON CHÓ.
CANH = [
    ('01', 0.0, 5.0, a01), ('03', 5.0, 10.0, a03), ('04', 10.0, 13.5, a04),
    ('05', 13.5, 18.5, a05), ('06', 18.5, 23.0, a06),
    ('D', 23.0, 29.0, aD), ('E', 29.0, 40.0, aE),
    ('toi', 40.0, 43.5, a_toi),
    ('G', 43.5, 50.5, aG), ('H', 50.5, 57.5, aH), ('I', 57.5, 62.5, aI),
    ('end', 62.5, 64.0, a_end),
]
NHIP = {}
TRE = {'01': 0.5, '04': 0.6, '06': 1.6, 'D': 1.4, 'E': 6.8, 'H': 0.6, 'I': 1.2}
GAP = {}
RUT = {'03': 0.95, '05': 0.92, 'toi': 1.0, 'G': 0.95}          # tăng tốc cảnh không thoại
THOAI_DIR = os.path.join(GOC, 'am-thanh', 'thoai-06' if not THO and os.path.isdir(os.path.join(GOC, 'am-thanh', 'thoai-06'))
                         else 'thoai-06-tam')
MA_CAU = ['01_ma', '03_thanh', '04_thanh', '05_thanh', '07_thanh', '17_ma', '18_thanh', '19_ma', '16_thanh']
SO_AM = [14, 5, 6, 2, 6, 6, 5, 6, 2]
CAU = []
for ma_, sa in zip(MA_CAU, SO_AM):
    f = os.path.join(THOAI_DIR, ma_ + '.wav')
    if not os.path.exists(f):
        f = os.path.join(GOC, 'am-thanh', 'thoai-06-tam', ma_ + '.wav')
    vai = VAI[ma_.split('_', 1)[1]]
    if os.path.exists(f):
        y_, sr_ = sf.read(f)
        CAU.append((f, vai, len(y_) / sr_, tinh_mo(f, FPS, bu=0.04)))
    else:
        d = sa / 3 + 0.4
        CAU.append((None, vai, d, np.abs(np.sin(np.arange(int(d * FPS)) * 1.3)) * 0.8))
GIAN = [(0.0, 0.0)]
DAT = []


def doi(t):
    xs, ys = zip(*GIAN)
    return float(np.interp(t, xs, ys, right=ys[-1] + t - xs[-1]))


def dem_bong():
    global CANH
    s = skia.Surface(W, H)
    k = 0; moi = []; t_moi = 0.0
    for ten, a, b, fn in CANH:
        V.update(mode='dem', rec=0, T=0.5, u=0.5, noi=None, win=[])
        c = s.getCanvas(); c.save(); fn(c); c.restore()
        cau = list(range(k, min(k + V['rec'], len(CAU)))); k += V['rec']
        bd, t = [], TRE.get(ten, 0.25)
        for i in cau:
            t += GAP.get(i, 0)
            bd.append(t); t += CAU[i][2] + 0.18
        d = max((b - a) * 0.85, t + 0.4) if cau else (b - a) * RUT.get(ten, 1.0)
        win = [(bd[j], (bd[j + 1] - GAP.get(cau[j + 1], 0) + (0.8 if GAP.get(cau[j + 1]) else 0) if j + 1 < len(bd) else d - 0.05))
               for j in range(len(bd))]
        NHIP[ten] = win
        DAT.extend((t_moi + bd[j], i) for j, i in enumerate(cau))
        moi.append((ten, t_moi, t_moi + d, fn))
        t_moi += d; GIAN.append((b, t_moi))
    CANH = moi
    V['mode'] = 've'
    print('câu ghép:', k, '/', len(CAU), '· dài', round(CANH[-1][2], 1), 's · thoại:', os.path.basename(THOAI_DIR))


def khung(c, t):
    c.clear(0xFFFFFFFF)
    for ten, a, b, fn in CANH:
        if a <= t < b or ten == CANH[-1][0]:
            T = (t - a) / RUT.get(ten, 1.0)
            noi, mo = None, 0.0
            for t0, i in DAT:
                f_, vai, dd, mm = CAU[i]
                if t0 <= t < t0 + dd:
                    noi, mo = vai, float(mm[min(len(mm) - 1, int((t - t0) * FPS))])
            V.update(T=T, u=(t - a) / (b - a), i=0, win=NHIP[ten], noi=noi, mo=mo)
            c.save(); fn(c); c.restore()
            return


# ------------------------------------------------------------------ âm thanh (SFX tổng hợp bằng code)
R = np.random.default_rng(6)


def doc(f):
    y, sr = sf.read(f, dtype='float32')
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR); y = resample_poly(y, SR // g, sr // g).astype(np.float32)
    return y


def loc(y, kieu, f):
    return sosfilt(butter(4, f, kieu, fs=SR, output='sos'), y).astype(np.float32)


def env(n, a=0.005, tau=0.1):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / tau)


def on(n, lo, hi):
    return loc(R.standard_normal(n), 'bandpass', [lo, hi])


def sam(vol=0.8):
    """sấm: nổ trầm + rền dài."""
    n = int(3.0 * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'lowpass', 180) * (np.exp(-t / 0.9) * (1 + 0.5 * np.sin(t * 9)))
    y += on(n, 60, 600) * env(n, 0.005, 0.15) * 1.5
    return (y / (np.max(np.abs(y)) + 1e-9) * vol).astype(np.float32)


def tach(vol=0.35, f0=1800):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = f0 + 1600 * np.exp(-t / 0.01)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.0005, 0.025) * vol).astype(np.float32)


def tong(vol=0.35, f0=820):
    n = int(0.6 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 2.76 * t) + 0.3 * np.sin(2 * np.pi * f0 * 5.4 * t)
    return (y * env(n, 0.001, 0.18) * vol).astype(np.float32)


def xet(d=0.6, vol=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 1000, 9000) * (0.6 + 0.4 * np.sign(np.sin(t * 90))) * np.minimum(1, (d - t) / 0.1) * vol).astype(np.float32)


def ram(vol=0.7):
    """tôn rung 'RẦM': kim loại lạch xạch + nổ."""
    n = int(1.4 * SR); t = np.arange(n) / SR
    y = on(n, 300, 4000) * np.exp(-t / 0.4) * (0.6 + 0.4 * np.sin(t * 70))
    y += loc(R.standard_normal(n), 'lowpass', 200) * env(n, 0.003, 0.2) * 2
    return (y / (np.max(np.abs(y)) + 1e-9) * vol).astype(np.float32)


def gio(d=2.0, vol=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 200, 1200) * np.sin(np.pi * t / d) ** 2 * (0.7 + 0.3 * np.sin(t * 5)) * vol).astype(np.float32)


def dep(vol=0.3):
    n = int(0.14 * SR)
    return ((on(n, 200, 1500) * env(n, 0.002, 0.035) + on(n, 1500, 5000) * env(n, 0.001, 0.012) * 0.7) * vol).astype(np.float32)


def soat(d=0.35, vol=0.22):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 1500, 7000) * np.sin(np.pi * t / d) ** 2 * vol).astype(np.float32)


def cach(vol=0.4):
    n = int(0.1 * SR)
    return ((on(n, 1500, 6000) * env(n, 0.0005, 0.015) + on(n, 300, 1200) * env(n, 0.001, 0.03)) * vol).astype(np.float32)


def cua_keo(d=1.4, vol=0.35):
    """cửa sắt kéo: lạch xạch đều."""
    n = int(d * SR); t = np.arange(n) / SR
    xung = (np.sin(2 * np.pi * 14 * t) > 0.6).astype(np.float32)
    y = on(n, 600, 5000) * (0.35 + xung) * np.minimum(1, (d - t) / 0.15)
    return (y * vol).astype(np.float32)


def nuoc(d=1.0, vol=0.3, lo=300, hi=3000):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, lo, hi) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.2) * vol).astype(np.float32)


def ding(f0=1500, vol=0.2):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f0 * t) + 0.4 * np.sin(2 * np.pi * f0 * 2 * t)) * env(n, 0.002, 0.12) * vol).astype(np.float32)


def pop(vol=0.25):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 300 + 900 * t / 0.12
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.04) * vol).astype(np.float32)


def mong(vol=0.12):
    n = int(0.05 * SR)
    return (on(n, 2500, 8000) * env(n, 0.0005, 0.01) * vol).astype(np.float32)


def xe_may(d=2.5, vol=0.25):
    n = int(d * SR); t = np.arange(n) / SR
    pha = np.cumsum(38 + 6 * np.minimum(1, t)) / SR
    y = loc((np.sign(np.sin(2 * np.pi * pha)) * 0.5 + np.sin(2 * np.pi * pha * 3) * 0.3).astype(np.float32), 'lowpass', 700)
    return (y * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.4) * vol).astype(np.float32)


def chuoi(f, t0, t1, nhip):
    return [(t0 + i * nhip, f()) for i in range(int((t1 - t0) / nhip))]


# ─── nhạc + SFX theo mốc GỐC BẢN 7 (0-64) ───
# A-C vui setup (0-23) → D+E dột leo ghế + CHUYÊN GIA trượt thau Final Boss (23-40)
# → F thở phào/tối The Drive (40-45.9) → G chó tông đổ + H phán xử Inescapable (45.9-57.5)
# → I lau nhà/kết Spring (57.5+)
BAI = dict(
    vui=('happy/Silent Partner - Sugar Zone.mp3', 0.0, [
        (0, 0.0), (0.8, 0.0), (1.4, 0.75), (21.5, 0.7), (23.0, 0.0)]),
    trum=('dramatic/Myuu - Final Boss.mp3', 23.0, [
        (0, 0.0), (23.0, 0.0), (23.4, 1.0), (39.0, 1.0), (40.0, 0.0)]),
    drive=('dramatic/Kevin MacLeod - The Drive.mp3', 40.0, [
        (0, 0.0), (40.0, 0.0), (40.4, 0.55), (45.0, 0.5), (45.9, 0.0)]),
    tra=('dramatic/Ugonna Onyekwe - Inescapable.mp3', 45.9, [
        (0, 0.0), (45.9, 0.0), (46.3, 0.5), (50.5, 0.7), (56.5, 0.85), (57.5, 0.0)]),
    ket=('happy/Silent Partner - Spring In My Step.mp3', 57.5, [
        (0, 0.0), (57.5, 0.0), (58.0, 0.7), (63.5, 0.8), (64.0, 0.6)]),
)
SFX = [
    # A (0-5): mở sấm + giọt nhỏ giọt
    (0.0, sam(0.9)), (0.85, tach(0.4)), (2.8, tach(0.3)), (4.1, tach(0.3)),
    (1.0, pop(0.25)), (1.6, pop(0.25)), (2.2, pop(0.3)),
    # B (5-10): Má dắt xe ra rồi nổ máy chạy
    (6.4, xe_may(2.6, 0.22)),
    # C (10-13.5): cửa sắt kéo + bấm khoá
    (10.0, cua_keo(1.4, 0.4)), (11.9, cach(0.5)),
    # (13.5-18.5): mưa ào + đặt 3 thau
    (13.5, sam(0.35)),
    (16.1, tong(0.4, 760)), (16.7, tong(0.4, 820)), (17.3, tong(0.4, 900)),
    # (18.5-23): bật tivi
    (19.1, ding(1400, 0.14)),
    # D (23-29): gió RẦM + D5 tách nóc tivi (XẸT) + kéo ghế + đặt tô
    (23.0, gio(2.2, 0.35)), (23.1, ram(0.8)),
    (24.1, tach(0.45, 2200)), (24.2, soat(0.35, 0.3)),
    (25.0, cua_keo(0.5, 0.22)), (26.0, cach(0.35)),
    # E (29-40): CHUYÊN GIA trượt thau + chộp ca
    (31.5, tach(0.3)), (33.5, tach(0.3)), (35.6, cach(0.35)), (36.0, ding(1700, 0.14)),
    # F (40-43.5): thở phào, tối – yên
    (41.5, ding(900, 0.1)),
    # G (43.5-50.5): brừm xe Má về + chó TÔNG thau đổ nước + cửa RẸT
    (43.6, xe_may(2.0, 0.24)),
    (45.9, tong(0.5, 700)), (45.95, nuoc(1.3, 0.45, 150, 2600)), (46.0, ding(500, 0.14)),
    (46.4, cua_keo(1.0, 0.42)),
    # H (50.5-57.5): phán xử – dúi cây lau
    (54.5, soat(0.3, 0.18)),
    # I (57.5-62.5): lau nhà xoẹt xoẹt + giọt trúng đầu Thanh
    (61.0, tach(0.35)), (61.1, pop(0.2)),
] + chuoi(lambda: dep(0.22), 6.6, 8.6, 0.34) \
  + chuoi(lambda: soat(0.3, 0.16), 29.0, 35.3, 0.42) \
  + chuoi(lambda: dep(0.2), 47.0, 49.5, 0.4) \
  + chuoi(lambda: soat(0.4, 0.2), 57.8, 62.0, 0.5)


def mua(N):
    """tiếng mưa trên mái tôn theo thời gian GỐC: lớn dần → ào (đặt thau) → giữ to qua CHUYÊN GIA → ngớt khi tối → lâm râm lúc phán xử/lau nhà."""
    tt = np.arange(N) / SR
    t_cu = np.interp(tt, [g[1] for g in GIAN], [g[0] for g in GIAN])
    g = np.interp(t_cu, [0, 13.0, 13.6, 29.0, 40.0, 43.5, 50.0, 57.5, 64.0],
                  [0.35, 0.4, 0.9, 0.9, 0.55, 0.3, 0.22, 0.18, 0.18])
    y = on(N, 1500, 9000) * 0.6 + loc(R.standard_normal(N), 'lowpass', 500) * 0.4
    return (y * g * 0.22).astype(np.float32)


def am_thanh(wav):
    TONG = CANH[-1][2]
    N = int(TONG * SR) + SR
    nhac, sfx, thoai = (np.zeros(N, np.float32) for _ in range(3))

    def dat(buf, y, t0, vol=1.0):
        i = int(t0 * SR); y = y[:max(0, N - i)]; buf[i:i + len(y)] += y * vol
    tt = np.arange(N) / SR
    t_cu = np.interp(tt, [g[1] for g in GIAN], [g[0] for g in GIAN])
    for ten, (f, bat, kf_) in BAI.items():
        y = doc(os.path.join(NHAC, f))
        rms = np.sqrt(np.mean(y[:int(30 * SR)] ** 2)) + 1e-9
        y = y * min(10 ** (-16 / 20) / rms, 0.98 / (np.max(np.abs(y)) + 1e-9))
        vi = ((tt - doi(bat)) * SR).astype(int) % len(y)
        ok = tt >= doi(bat)
        g = np.interp(t_cu, [k[0] for k in kf_], [k[1] for k in kf_]) * 0.5
        nhac[ok] += y[vi[ok]] * g[ok]
    for t0, y in SFX:
        dat(sfx, y, doi(t0))
    sfx += mua(N)
    for t0, i in DAT:
        if CAU[i][0]:
            dat(thoai, doc(CAU[i][0]), t0)
    co = (np.abs(thoai) > 0.02).astype(np.float32)
    k_ = int(0.15 * SR); co = np.convolve(co, np.ones(k_) / k_, 'same').clip(0, 1)
    mix = nhac * (1 - 0.55 * np.minimum(1, co * 3)) + sfx * 0.8 + thoai * 1.15
    mix = mix[:int(TONG * SR)]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    sf.write(wav, mix, SR)


# ------------------------------------------------------------------ xuất
def main():
    dem_bong()
    TONG = CANH[-1][2]
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    if '--khung' in sys.argv:                            # --khung 6.0 [6.4 ...] → ảnh khung đơn (soi nhanh)
        for a in sys.argv[sys.argv.index('--khung') + 1:]:
            t = float(a); khung(s.getCanvas(), t)
            out = os.path.join(DIR, f'khung-{t:.2f}.png'); s.makeImageSnapshot().save(out, skia.kPNG); print(out)
        return
    if '--thu' in sys.argv:
        diem = []
        for ten, a, b, _ in CANH:
            diem += [a + (b - a) * k for k in ((0.15, 0.55, 0.92) if b - a > 2.5 else (0.6,))]
        tw, th, cot = 216, 384, 10
        t2 = skia.Surface(tw * cot, th * math.ceil(len(diem) / cot)); c2 = t2.getCanvas(); c2.clear(0xFFFFFFFF)
        f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 18)
        for i, t in enumerate(diem):
            khung(s.getCanvas(), t)
            x, y = (i % cot) * tw, (i // cot) * th
            c2.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH(x, y, tw, th), S.LOC)
            c2.drawString(f'{t:.1f}s', x + 6, y + 22, f, to(0xFFD8352B))
        out = os.path.join(DIR, 'mai-ton-dot-thu.png'); t2.makeImageSnapshot().save(out, skia.kPNG); print(out)
        return
    ten = 'mai-ton-dot-tho' if THO else 'mai-ton-dot'
    wav = os.path.join(DIR, ten + '.wav'); am_thanh(wav)
    out = os.path.join(DIR, ten + '.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                           '-preset', 'medium', '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', out],
                          stdin=subprocess.PIPE)
    n = int(TONG * FPS)
    for i in range(n):
        khung(s.getCanvas(), i / FPS)
        ff.stdin.write(s.makeImageSnapshot().tobytes())
        if i % 240 == 0:
            print(f'{i}/{n}', flush=True)
    ff.stdin.close(); ff.wait(); print(out, round(TONG, 1), 's')
    loudnorm_2luot(out)


def loudnorm_2luot(out, I=-14):
    """loudnorm 1 lượt hụt ~2 LU → đo rồi áp lần 2 (chép hình, chỉ mã lại tiếng)."""
    import json, re
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', out, '-af', f'loudnorm=I={I}:TP=-1.5:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='ignore')
    m = json.loads(re.findall(r'\{[^{}]*\}', r.stderr)[-1])
    af = (f"loudnorm=I={I}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    tam = out[:-4] + '-norm.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-af', af, '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '192k', tam], check=True)
    os.replace(tam, out)
    print('loudnorm 2 lượt: đo', m['input_i'], 'LUFS → mục tiêu', I)


if __name__ == '__main__':
    main()
