"""Tập 03 – "Má mà kiếm ra là biết tay Má!" – video CÓ GIỌNG + nhạc nền + SFX.
    python ma_kiem_ra.py --thu   → ma-kiem-ra-thu.png (2–3 khung mỗi cảnh, duyệt nhanh)
    python ma_kiem_ra.py         → ma-kiem-ra.mp4

Hình: storyboard/sb_tap03b.py (phòng Thanh dọc nen/phong_thanh.py). Cảnh có hành động viết lại ở đây cho chuyển động.
Thoại: am-thanh/thoai-03b/NN_<vai>.wav (ElevenLabs flow NTIE6s2LmNk5qLnJ6IEg, cắt lặng + tăng tốc), nhép miệng mo_mieng.
Cảnh tự giãn theo độ dài câu. Nhạc (luật #27): 2 bài gốc chạy suốt, chỉ lên/xuống, không im. SFX cho mọi hành động."""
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
import sb_tap03b as S  # noqa: E402
from nhan_vat import to  # noqa: E402
import hieu_ung as hu  # noqa: E402
from mo_mieng import tinh_mo  # noqa: E402

PT, K = S.PT, S.K
W, H, FPS, SR = 1080, 1920, 24, 44100
NHAC = os.path.join(GOC, 'am-thanh', 'nhac', 'audio-library')


def muot(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def di(T, toc=1.8):
    p = math.sin(T * 2 * math.pi * toc)
    return dict(chan={-1: max(0, p) * 0.7, 1: max(0, -p) * 0.7}, nhun=-0.012 * abs(p))


# ------------------------------------------------------------------ nhân vật sống + bong bóng theo câu
V = dict(T=0.0, u=0.0, mode='ve', rec=0, i=0, win=[], noi=None, mo=0.0)
VAI = dict(thanh='bao_hs', ma='ma')
_nv_goc, _bt_goc = S.nv, hu.bong_thoai


def nv_dong(c, ma, xz, tt=None):
    tt = dict(tt or {})
    T = V['T']; lech = (xz[0] * 7.3) % 1
    tt.setdefault('chop', 1 if ((T + lech * 2.3) % 3.1) < 0.11 else 0)
    tt['nhun'] = tt.get('nhun', 0.0) + 0.008 * math.sin(T * 2 * math.pi / 1.8 + lech * 6)
    if V['noi'] == ma:
        tt['mo'] = V['mo']
    return _nv_goc(c, ma, xz, tt)


def bt_dong(c, s, x, y, duoi, **kw):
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


S.nv, hu.bong_thoai = nv_dong, bt_dong
S.mat_nhin = lambda *a, **k: None   # vạch mắt chỉ dùng trong storyboard


def tinh(fn, z1=1.05, cy=0.47):
    """cảnh tĩnh: đẩy cam chậm (zoom 1 → z1)."""
    def g(c):
        k = 1 + (z1 - 1) * V['u']
        c.save(); c.translate(W / 2, H * cy); c.scale(k, k); c.translate(-W / 2, -H * cy)
        fn(c); c.restore()
    return g


# ------------------------------------------------------------------ cảnh có chuyển động
def a01(c):
    """Hook: Thanh trước tủ áo ném 4 món đồ qua vai, lần lượt."""
    T = V['T']
    S.cam(c, z=lerp(1.0, 1.06, V['u']))
    S.cap(c)
    vung = math.sin(T * 2 * math.pi * 1.6)
    r = S.nv(c, 'bao_hs', S.THANH_TU, dict(bc='so', tay={1: (120 + 40 * vung, 20), -1: (40, 30)}, nhin=0.4))
    x0, y0 = r[1]
    for k_, (t0, x1, y1) in enumerate(((0.1, 250, 1180), (0.6, 160, 1250), (1.1, 330, 1290), (1.6, 420, 1160))):
        K.do_bay(c, k_, (T - t0) / 0.7, x0, y0, x1, y1, s=0.55, L=2.5, cao=420) if T > t0 else None
    S.ra(c)
    hu.chu_dan(c, '6:45', 'CÒN 15 PHÚT VÔ HỌC', y=230)
    S.bb(c, 'Má ơiii! **Khăn quàng** con đâu rồi?!', 540, 420, S.S(*r['dau']), size=42)
    if T > 0.8:
        hu.tuong_thanh(c, 'LỘP ĐỘP', 260, 1420, size=80, t=T - 0.8)


def a03(c):
    """Lật gối 1 giây (gối nhấc lên rồi bỏ xuống) – Má vọng lên, xèo xèo."""
    T = V['T']
    S.cam(c)
    S.cap(c)
    nhac = muot(min(T, 1.2 - T if T < 1.2 else 0) / 0.35) if T < 1.2 else 0
    r = S.nv(c, 'bao_hs', S.THANH_GOI, dict(bc='thuong', tay={-1: (60 + 80 * nhac, 40)}, nhin=-0.6))
    if nhac > 0.05:
        hx, hy = r[-1]
        c.drawPath(S.oval(hx - 30, hy + 10, 60, 26), to(0xFFF8ECDD)); c.drawPath(S.oval(hx - 30, hy + 10, 60, 26), S.net(3))
    S.mat_nhin(c, r['mat'], PT.P(-0.95, 0.6, 3.75))
    S.ra(c)
    S.bb(c, '**Thanh**, kiếm **kỹ** chưa?', 640, 380, S.cua(c), size=40, rong=760)
    hu.tuong_thanh(c, 'XÈO XÈO', 900, 760, size=60, goc=8)


def a04(c):
    """ĐIỂM MÙ: nhấc cặp ngang mặt ngó gầm ghế – khăn đung đưa sát mũi."""
    T, u = V['T'], V['u']
    sx, sy = PT.P(0.4, 0.9, 3.05)
    S.cam(c, cx=sx, cy=sy, z=lerp(2.0, 2.5, muot(u)))
    len_ = muot(T / 0.6) * (1 - muot((u - 0.85) / 0.15))
    r = S.nv(c, 'bao_hs', S.THANH_GHE, dict(bc='thuong', tay={-1: (lerp(30, 120, len_), lerp(10, 25, len_))},
                                             nhin=-0.8, dau_dy=0.03 * len_, nghieng=-14 * len_))
    hx, hy = r[-1]
    if len_ < 0.1:
        S.cap(c)
    else:
        S.cap(c, dua=22 * math.sin(T * 7), xy=(hx - 8, hy - 6))
    S.mat_nhin(c, r['mat'], PT.P(0.22, 0.0, 3.30))
    S.ra(c)


def a05(c):
    """quét mắt cả phòng (đầu quay trái–phải), tay vịn quai có khăn."""
    T = V['T']
    S.cam(c)
    S.cap(c, dua=-10 * math.sin(T * 3))
    q = math.sin(T * 2 * math.pi * 0.7)
    r = S.nv(c, 'bao_hs', S.THANH_GHE, dict(bc='thuong', tay={-1: (60, 50)}, nhin=0.9 * q, nghieng=8 * q))
    dich = PT.P(-1.2, 1.9, 3.4) if q < -0.3 else (PT.P(1.25, 1.2, 2.4) if q > 0.3 else PT.P(-0.6, 0.1, 3.0))
    S.mat_nhin(c, r['mat'], dich)
    S.ra(c)
    S.bb(c, 'Kiếm **hết trơn** rồi, hổng có!', 520, 380, S.S(*r['dau']), size=40)


def a06(c):
    """LẸP XẸP: Thanh ôm đồ dưới sàn quăng lên giường (áo khoác nằm lại trên giường); khăn vẫn treo y chỗ."""
    T, u = V['T'], V['u']
    S.AO['tren_giuong'] = u > 0.7
    S.cam(c)
    S.cap(c)
    vung = math.sin(T * 2 * math.pi * 1.4)
    r = S.nv(c, 'bao_hs', (-0.05, 2.75), dict(bc='so', tay={-1: (110 + 30 * vung, 20), 1: (110 - 30 * vung, 30)}, nhin=-0.7))
    gx, gy = PT.P(*S.AO_GIUONG)
    for k_ in range(4):
        t0 = 0.3 + k_ * 0.45
        if T > t0 and (T - t0) < 0.7:
            K.do_bay(c, k_, (T - t0) / 0.7, r[-1][0], r[-1][1], gx - 60 + k_ * 30, gy, s=0.45, L=2.5, cao=200)
    S.ra(c)
    hu.tuong_thanh(c, 'LẸP XẸP', 900, 900, size=lerp(44, 74, u), goc=6)
    S.bb(c, 'Má mà lên **kiếm ra** là **biết tay Má** nghen!', 540, 360, S.cua(c), size=40)


def a07(c):
    """Thanh chạy về đứng sát ghế, ưỡn ngực."""
    T = V['T']
    k = muot(T / 0.6)
    x = lerp(-0.05, S.THANH_GHE[0], k); z = lerp(2.75, S.THANH_GHE[1], k)
    sx, sy = PT.P(0.45, 0.9, 3.05)
    S.cam(c, cx=sx, cy=sy, z=lerp(1.3, 1.7, k))
    S.cap(c, dua=8 * math.sin(T * 5))
    r = S.nv(c, 'bao_hs', (x, z), dict(bc='so', nhin=0.2, **(di(T, 3) if k < 1 else {})))
    S.ra(c)
    S.bb(c, '(thì thầm) Chết, chết, chết…', 540, 330, S.S(*r['dau']), size=40)
    hu.icon(c, 'mo_hoi', *S.S(r['dau'][0] + 40, r['dau'][1] + 20), 1.2)


def a08(c):
    """Má LEO CẦU THANG: đầu ló lên sau ô cửa (từ bậc thang bên phải), bước lên chiếu nghỉ, đi vô phòng
    đứng trước ô cửa (MA_VAO) – roi mây cầm thấp. Thanh ưỡn ngực ngó trần. Thanh nói khi Má đã vô (TRE)."""
    T = V['T']
    S.cam(c, z=lerp(1.0, 1.05, V['u']))
    len_ = muot(T / 0.8); vo = muot((T - 0.8) / 0.6)
    x = lerp(lerp(1.38, 1.10, len_), S.MA_VAO[0], vo); z = lerp(4.35, S.MA_VAO[1], vo)
    tt = dict(bc='gian', **(di(T, 2.2) if T < 1.4 else {}))
    if z > PT.ZB - 0.05:          # còn ngoài ô cửa: cắt theo ô cửa, hạ thấp theo bậc thang
        a, b = PT.P(0.72, 2.1, PT.ZB), PT.P(1.42, 0, PT.ZB)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(a[0], a[1], b[0], b[1]))
        c.translate(0, (1 - len_) * PT.F * 1.1 / z)
        S.ma_va(c, (x, z), tt)
        c.restore()
    else:
        S.ma_va(c, (x, z), tt)
    S.cap(c)
    r = S.nv(c, 'bao_hs', S.THANH_GHE, dict(bc='vui' if T > 1.3 else 'so', nhin=0.3, dau_dy=-0.02, nghieng=-6))
    S.ra(c)
    S.bb(c, 'Má kiếm đi! Con kiếm **hết** rồi á!', 520, 360, S.S(*r['dau']), size=40)


def a10(c):
    """Thanh né qua – Má bước 2 bước rút khăn khỏi quai trong 1 giây. VÙUT!"""
    T = V['T']
    kt = muot(T / 0.5); km = muot((T - 0.3) / 0.7); rut = T > 1.1
    S.cam(c)
    S.cap(c, khan=not rut, goc=-12 * muot((T - 1.1) / 0.2) if rut else 0)
    mx, mz = lerp(S.MA_VAO[0], 0.55, km), lerp(S.MA_VAO[1], 3.25, km)
    tay_len = muot((T - 1.0) / 0.25)
    m = S.ma_va(c, (mx, mz), dict(bc='ngac_nhien' if rut else 'gian', tay_kieu='buong', tay={-1: (lerp(20, 150, tay_len), 10)},
                                  **(di(T) if 0 < km < 1 else {})))
    if rut:
        K.khan_roi(c, m[-1][0], m[-1][1], s=m['sc'] * 0.8, L=2.5)
    S.nv(c, 'bao_hs', (lerp(S.THANH_GHE[0], 0.95, kt), lerp(S.THANH_GHE[1], 2.75, kt)), dict(bc='so', nhin=-0.6))
    S.ra(c)
    if rut:
        hu.tuong_thanh(c, 'VÙUT!', 330, 760, size=110, goc=-10, t=T - 1.1)
    S.bb(c, '**Trời đất quỷ thần ơi!**', 540, 330, S.S(*m['dau']), size=44, rong=700)


def a13(c):
    """XOẸT: siết nút – rung nhẹ."""
    T = V['T']
    d = 6 * math.sin(T * 40) * max(0, 1 - T / 0.5)
    c.save(); c.translate(d, 0); S.k13(c); c.restore()


def a14b(c):
    """Má chĩa vá vô giường → cận áo khoác chình ình."""
    S.AO['tren_giuong'] = True
    tinh(S.k14b, 1.08)(c)


def a15(c):
    """CỐC: vá giáng xuống đầu Thanh."""
    T = V['T']
    x, y = PT.P(0.6, 1.0, 2.9)
    S.cam(c, cx=x, cy=y, z=1.6)
    vung = muot((T - 0.3) / 0.25)
    m = S.ma_va(c, (1.0, 3.05), dict(bc='gian', tay_kieu='buong', tay={-1: (165, 20)}),
                goc_va=lerp(-20, -75, vung), tay_roi=-1)
    trung = T > 0.55
    S.nv(c, 'bao_hs', (0.45, 2.8), dict(bc='so' if trung else 'cuoi_guong', phu=['khan_quang'], tay_kieu='buong',
                                          dau_dy=0.02 if 0.55 < T < 0.8 else 0,
                                          **({'tay': {-1: (160, 40), 1: (160, 40)}} if trung else {})))
    S.ra(c)
    if trung:
        hu.tuong_thanh(c, 'CỐC!', 480, 560, size=120, goc=-8, t=T - 0.55)
    S.bb(c, '**Nguyễn Gia Thanh!**', 620, 300, S.S(*m['dau']), size=46, rong=700)


# (tên, bắt đầu, kết thúc, hàm vẽ) – mốc gốc; tự giãn theo thoại
CANH = [
    ('01', 0.0, 3.2, a01), ('01b', 3.2, 4.4, tinh(S.k02, 1.08)), ('02a', 4.4, 7.2, a03), ('02b', 7.2, 9.6, a04),
    ('02c', 9.6, 12.2, a05), ('03a', 12.2, 15.6, a06), ('03b', 15.6, 17.6, a07), ('04a', 17.6, 20.6, a08),
    ('04b', 20.6, 22.6, tinh(S.k09, 1.1)), ('05', 22.6, 26.4, a10), ('06', 26.4, 32.8, tinh(S.k11, 1.05)),
    ('07a', 32.8, 35.4, tinh(S.k12, 1.06)), ('07b', 35.4, 38.8, a13), ('08a', 38.8, 43.4, tinh(S.k14, 1.04)),
    ('08b', 43.4, 45.4, a14b), ('08c', 45.4, 48.6, a15), ('08d', 48.6, 51.2, tinh(S.k16, 1.1, 0.4)),
    ('end', 51.2, 53.2, S.k17),
]
NHIP = {}
TRE = {'04a': 1.5}     # câu đầu cảnh nói trễ (chờ Má leo thang vô phòng)
THOAI_DIR = os.path.join(GOC, 'am-thanh', 'thoai-03b')
CAU = []
for f in sorted(os.listdir(THOAI_DIR)):
    if f.endswith('.wav'):
        y_, sr_ = sf.read(os.path.join(THOAI_DIR, f))
        CAU.append((f, VAI[f[3:-4]], len(y_) / sr_, tinh_mo(os.path.join(THOAI_DIR, f), FPS, bu=0.04)))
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
        V.update(mode='dem', rec=0, T=99.0, u=0.5, noi=None)
        S.AO['tren_giuong'] = ten >= '03b'
        fn(s.getCanvas())
        cau = list(range(k, min(k + V['rec'], len(CAU)))); k += V['rec']
        bd, t = [], TRE.get(ten, 0.25)
        for i in cau:
            bd.append(t); t += CAU[i][2] + 0.18
        d = max((b - a) * (0.8 if cau else 1.0), t + 0.25)
        win = [(bd[j], (bd[j + 1] if j + 1 < len(bd) else d - 0.05)) for j in range(len(bd))]
        NHIP[ten] = win
        DAT.extend((t_moi + bd[j], i) for j, i in enumerate(cau))
        moi.append((ten, t_moi, t_moi + d, fn))
        t_moi += d; GIAN.append((b, t_moi))
    CANH = moi
    V['mode'] = 've'
    print('câu ghép:', k, '/', len(CAU), '· dài', round(CANH[-1][2], 1), 's')


def khung(c, t):
    c.clear(0xFFFFFFFF)
    for ten, a, b, fn in CANH:
        if a <= t < b or ten == CANH[-1][0]:
            T = t - a
            noi, mo = None, 0.0
            for t0, i in DAT:
                f_, vai, dd, mm = CAU[i]
                if t0 <= t < t0 + dd:
                    noi, mo = vai, float(mm[min(len(mm) - 1, int((t - t0) * FPS))])
            V.update(T=T, u=T / (b - a), i=0, win=NHIP[ten], noi=noi, mo=mo)
            S.AO['tren_giuong'] = ten >= '03b'
            hu.T_MAC = T
            c.save(); fn(c); c.restore()
            return


# ------------------------------------------------------------------ âm thanh (SFX tổng hợp bằng code)
R = np.random.default_rng(5)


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


def vut(d=0.25, vol=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 800, 5000) * np.sin(np.pi * t / d) ** 2 * vol).astype(np.float32)


def soat(d=0.35, vol=0.22):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 1500, 7000) * np.sin(np.pi * t / d) ** 2 * vol).astype(np.float32)


def phich(vol=0.5):
    """đồ vải rơi xuống sàn/giường."""
    n = int(0.18 * SR); return (on(n, 120, 900) * env(n, 0.003, 0.05) * vol).astype(np.float32)


def tick(vol=0.25):
    n = int(0.05 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 3200 * t) + on(n, 2000, 8000) * 0.5) * env(n, 0.0005, 0.008) * vol).astype(np.float32)


def xeo(d=2.0, vol=0.10):
    """xào chảo xèo xèo vọng từ dưới bếp."""
    n = int(d * SR); t = np.arange(n) / SR
    y = on(n, 3000, 9000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3 * t)))
    return (loc(y, 'lowpass', 5000) * vol * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)).astype(np.float32)


def dep(vol=0.3):
    """dép lẹp xẹp trên bậc gạch."""
    n = int(0.12 * SR)
    return ((on(n, 200, 1500) * env(n, 0.002, 0.03) + on(n, 1500, 5000) * env(n, 0.001, 0.012) * 0.6) * vol).astype(np.float32)


def tim(vol=0.45):
    n = int(0.35 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 55 * t) * env(n, 0.004, 0.06) + np.sin(2 * np.pi * 50 * (t - 0.16)) * env(n, 0.004, 0.06) * (t > 0.16)
    return (y * vol).astype(np.float32)


def ding(f0=1500, vol=0.2):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f0 * t) + 0.4 * np.sin(2 * np.pi * f0 * 2 * t)) * env(n, 0.002, 0.12) * vol).astype(np.float32)


def keng(vol=0.35):
    n = int(0.9 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2100, 1), (2100 * 2.76, 0.5), (2100 * 5.4, 0.25)))
    return (y * env(n, 0.001, 0.18) * vol).astype(np.float32)


def coc(vol=0.7):
    n = int(0.25 * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * 700 * t) + 0.6 * np.sin(2 * np.pi * 1150 * t)) * env(n, 0.001, 0.03)
    return ((y + on(n, 100, 600) * env(n, 0.001, 0.04)) * vol).astype(np.float32)


def bum():
    n = int(0.7 * SR); t = np.arange(n) / SR
    f = 90 * np.exp(-t / 0.3) + 40
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.25) * 0.8).astype(np.float32)


def uc():
    n = int(0.3 * SR); t = np.arange(n) / SR
    f = 260 - 140 * t / 0.3
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.3) * 0.3).astype(np.float32)


def hon():
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 500 + 900 * t / 0.9
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.9) * 0.15).astype(np.float32)


def pop(vol=0.25):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 300 + 900 * t / 0.12
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.04) * vol).astype(np.float32)


def chuoi(f, t0, t1, nhip):
    return [(t0 + i * nhip, f()) for i in range(int((t1 - t0) / nhip))]


# NHẠC NỀN: chinh = vui chạy suốt; hoi = hồi hộp đè vào đoạn Má lên thang → rút khăn. Mốc theo thời gian GỐC.
BAI = dict(
    chinh=('Kevin MacLeod - If I Had a Chicken.mp3', 0.0, [
        (0, 1.0), (3.0, 1.0), (4.6, 0.6), (11.8, 0.6), (12.6, 0.0),        # hook mạnh → kiếm ẩu nhẹ → nhường hồi hộp
        (24.0, 0.0), (24.4, 1.0), (32.6, 0.8),                               # sau VÙUT: vui trở lại
        (35.4, 0.8), (36.0, 1.0), (43.2, 0.7), (44.0, 1.0), (51.0, 0.8), (53.2, 0.6)]),
    hoi=('Biz Baz Studio - Apprehensive at Best.mp3', -11.0, [
        (0, 0.0), (12.0, 0.0), (12.6, 0.85), (22.6, 0.95), (23.9, 0.95), (24.0, 0.0)]),   # khựng ngay lúc VÙUT
)
SFX = [
    (0.1, vut()), (0.6, vut()), (1.1, vut()), (1.6, vut()),                        # ném đồ qua vai
    (0.8, phich()), (1.3, phich()), (1.8, phich(0.35)), (2.3, phich()),            # LỘP ĐỘP
    (4.4, xeo(7.5)),                                                                # xèo xèo dưới bếp (suốt cảnh 2)
    (4.7, soat(0.3, 0.25)), (5.3, phich(0.4)),                                     # lật gối, bỏ xuống
    (7.4, soat(0.4, 0.2)), (8.0, soat(0.25, 0.12)), (8.5, soat(0.25, 0.12)), (9.3, phich(0.3)),   # nhấc cặp, đung đưa, thả
    (9.9, vut(0.2, 0.15)), (10.6, vut(0.2, 0.15)), (11.3, vut(0.2, 0.15)),         # quay đầu
    (12.5, vut()), (12.95, vut()), (13.4, vut()), (13.85, vut()),                   # quăng đồ lên giường
    (13.0, phich(0.3)), (13.45, phich(0.3)), (13.9, phich(0.3)), (14.35, phich(0.3)),
    (15.6, dep(0.4)), (15.8, dep(0.4)), (16.0, dep(0.4)),                          # Thanh chạy về ghế
    (16.3, tim()), (17.0, tim()),
    (20.7, ding(1800, 0.2)),                                                       # Má thấy khăn "!"
    (23.0, dep(0.35)), (23.35, dep(0.35)), (23.7, vut(0.45, 0.45)), (23.75, bum()),  # rút khăn VÙUT
    (27.0, soat(0.3, 0.15)), (28.6, soat(0.25, 0.12)), (29.4, soat(0.25, 0.12)),  # giơ khăn, gãi đầu
    (33.0, dep(0.25)), (33.3, dep(0.25)), (33.9, soat(0.4, 0.25)),                 # Má vòng ra sau, quàng khăn
    (35.5, soat(0.25, 0.4)), (35.6, uc()), (36.0, pop(0.3)),                       # XOẸT siết nút
    (39.0, dep(0.3)), (39.3, dep(0.3)), (40.2, ding(1100, 0.15)),                 # Má khựng, "?"
    (43.5, keng()),                                                                 # CHÌNH ÌNH
    (45.9, vut(0.2, 0.3)), (46.0, coc()), (46.1, bum()), (46.4, hon()),            # CỐC
    (51.2, pop(0.35)),
] + chuoi(lambda: tick(0.12), 3.2, 4.4, 0.5) + chuoi(tick, 48.6, 51.2, 0.5) \
  + [(12.2 + i * 0.42, dep(0.08 + 0.32 * i / 12)) for i in range(13)] \
  + [(17.6 + i * 0.28, dep(0.35)) for i in range(5)]                               # dép Má lên thang to dần / bước vô cửa


def am_thanh(wav):
    TONG = CANH[-1][2]
    N = int(TONG * SR) + SR
    nhac, sfx, thoai = (np.zeros(N, np.float32) for _ in range(3))

    def dat(buf, y, t0, vol=1.0):
        i = int(t0 * SR); y = y[:max(0, N - i)]; buf[i:i + len(y)] += y * vol
    tt = np.arange(N) / SR
    t_cu = np.interp(tt, [g[1] for g in GIAN], [g[0] for g in GIAN])
    for ten, (f, lech, kf) in BAI.items():
        y = doc(os.path.join(NHAC, f))
        rms = np.sqrt(np.mean(y[:int(30 * SR)] ** 2)) + 1e-9
        y = y * min(10 ** (-16 / 20) / rms, 0.98 / (np.max(np.abs(y)) + 1e-9))
        vi = (tt + max(0.0, -lech) * 0 + (lech if lech > 0 else 0)) * SR
        if lech < 0:
            vi = (tt + lech + 12.0) * SR      # bài hồi hộp vào từ đầu bài ở mốc ~12s
        ok = (vi >= 0) & (vi < len(y) - 1)
        g = np.interp(t_cu, [k[0] for k in kf], [k[1] for k in kf]) * 0.55
        nhac[ok] += y[vi[ok].astype(int)] * g[ok]
    for t0, y in SFX:
        dat(sfx, y, doi(t0))
    for t0, i in DAT:
        dat(thoai, doc(os.path.join(THOAI_DIR, CAU[i][0])), t0)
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
        out = os.path.join(DIR, 'ma-kiem-ra-thu.png'); t2.makeImageSnapshot().save(out, skia.kPNG); print(out)
        return
    wav = os.path.join(DIR, 'ma-kiem-ra.wav'); am_thanh(wav)
    out = os.path.join(DIR, 'ma-kiem-ra.mp4')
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


if __name__ == '__main__':
    main()
