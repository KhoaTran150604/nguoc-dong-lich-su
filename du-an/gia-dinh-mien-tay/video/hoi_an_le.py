"""Tập 01 – HỘI ĂN LẸ: dựng full video 9:16 có chuyển động (vẽ 100% bằng code skia).
    python hoi_an_le.py            → hoi-an-le.mp4 (1080x1920, 24fps)
    python hoi_an_le.py --thu      → hoi-an-le-thu.png (1 khung giữa mỗi cảnh, để duyệt nhanh)
Hình: tái dùng nền + hàm vẽ của storyboard/sb_02.py. Thoại: am-thanh/thoai-01 (nhép miệng theo âm lượng giọng).
"""
import math
import os
import random
import subprocess
import sys

import numpy as np
import skia
import soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('storyboard', 'am-thanh', 'nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
import sb_02 as SB  # noqa: E402
from sb_02 import nen, toi, nhan, no, toc_do, cuc_bui, dien_thoai_bay, SAN, PHONG, CUA, GOC_PHONG  # noqa: E402
from nhan_vat import ve_nv, NV, VI_TRI_TAY  # noqa: E402
from game import ve_dt_ngang  # noqa: E402
from dam_gio import ban_tron, ghe_nhua, thung_bia  # noqa: E402
from phong_ngu import ve_thanh_giuong  # noqa: E402
from mo_mieng import tinh_mo  # noqa: E402

W, H, FPS, SR = 1080, 1920, 24, 48000
AT = os.path.join(GOC, 'am-thanh')
TH = os.path.join(AT, 'thoai-01')
SOUND = os.path.join(GOC, '..', 'claude_gemini_limited_animation', 'voice', 'sound')

# ------------------------------------------------------------------ dòng thời gian
CANH = [  # (tên hàm, bắt đầu, kết thúc)
    ('vao_tiec', 0.0, 6.0), ('nhau', 6.0, 11.0), ('an_le', 11.0, 15.5), ('chay', 15.5, 17.3),
    ('cua', 17.3, 19.0), ('giuong', 19.0, 23.0), ('pick4', 23.0, 26.5), ('elsu1', 26.5, 29.0),
    ('ca_dam', 29.0, 31.3), ('defeat1', 31.3, 35.0), ('elsu2', 35.0, 38.0), ('defeat2', 38.0, 41.7),
    ('chua_then', 41.7, 46.0), ('elsu3', 46.0, 49.5), ('quynh', 49.5, 55.0)]
TONG = CANH[-1][2]

THOAI = [  # (giây, file, âm lượng)
    (6.4, '01_ho', 1.0),
    (11.8, '02_ngoai', 1.0), (14.15, '02_bao', 1.0),
    (15.6, '03_bao', 1.0), (19.4, '04_bao', 1.0),
    (29.3, '07_cu', 0.9), (29.32, '07_ti', 0.9), (29.35, '07_mai', 0.9), (29.3, '07_teo', 0.9),
    (35.7, '09_cu', 1.0), (42.0, '10b_bao', 1.0),
    (46.8, '11_teo', 1.0), (48.85, '11_cu', 0.9), (48.9, '11_mai', 0.9),
    (50.4, '12_bao', 1.0)]
TICK = [23.6, 24.2, 24.8, 25.4, 26.9, 35.4, 46.4]           # tiếng khóa tướng
DEFEAT = [(31.35, 3.6), (38.05, 3.6)]


def _moc_ho():
    """mốc 2 tiếng 'dô' + tiếng 'uống' trong câu hô (Whisper tách từ, lưu cache)."""
    import json
    f = os.path.join(TH, '01_ho.wav'); cache = os.path.join(DIR, 'moc-ho.json')
    if os.path.exists(f[:-4] + '.json'):                        # mốc đã tính sẵn lúc ghép câu hô (ghep_ho5.py)
        return json.load(open(f[:-4] + '.json', encoding='utf-8'))
    mt = os.path.getmtime(f)
    try:
        d = json.load(open(cache, encoding='utf-8'))
        if d['mt'] == mt:
            return d['moc']
    except Exception:
        pass
    y, sr = sf.read(f, dtype='float32'); y = y if y.ndim == 1 else y.mean(1)
    dai = len(y) / sr
    moc = [dai * 0.30, dai * 0.60, dai * 0.88]
    try:
        from faster_whisper import WhisperModel
        y16 = resample_poly(y, 16000, sr).astype(np.float32)
        seg, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(y16, language='vi', word_timestamps=True)
        tu = [w for s_ in seg for w in s_.words]
        if len(tu) == 10:
            moc = [tu[3].start, tu[6].start, tu[9].start]
    except Exception:
        pass
    json.dump({'mt': mt, 'moc': moc}, open(cache, 'w', encoding='utf-8'))
    return moc


_m = _moc_ho()
DO_LIST = [6.4 + _m[0], 6.4 + _m[1]]                         # 2 lần "dô" → cụng ly
UONG = 6.4 + _m[2]                                          # "uống" → đưa ly lên miệng
DAM = [49.7 + i * 0.37 + (0.06 if i % 3 == 1 else 0) for i in range(13)]   # nhịp đấm trong cục bụi


def vai_cua(f):
    return {'01_ho': 'ba', '02_ngoai': 'ngoai'}.get(f, f.split('_', 1)[1])


MO = {f: tinh_mo(os.path.join(TH, f + '.wav'), FPS, bu=0.04) for _, f, _ in THOAI}


def mo(ma, t):
    """độ mở miệng của nhân vật `ma` ở giây t (None = không nói)."""
    for t0, f, _ in THOAI:
        if vai_cua(f) == ma and t0 <= t:
            i = int((t - t0) * FPS)
            if i < len(MO[f]) and MO[f][i] > 0:
                return MO[f][i]
    return None


# ------------------------------------------------------------------ tiện ích chuyển động
def muot(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def doan(u, a, b):
    return muot((u - a) / (b - a))


def chop(t, lech=0.0):
    return 1 if ((t + lech) % 2.7) < 0.10 else 0


def di(t, toc=1.3, lech=0.0, manh=1.0):
    """dáng đi / chạy nhìn chính diện: toc = bước mỗi giây (đi ~1.3, chạy ~2.4).
    Đi: tay buông sát người, lắc nhẹ. Chạy (manh > 1.2): tay co khuỷu, đánh nhỏ trước ngực."""
    p = (t + lech) * 2 * math.pi * toc
    lac = math.sin(p)
    if manh > 1.2:
        tay = {-1: (22 + 10 * lac, 80), 1: (22 - 10 * lac, 80)}
    else:
        tay = {-1: (7 + 5 * lac, 14), 1: (7 - 5 * lac, 14)}
    return dict(chan={-1: max(0, lac) * 0.8 * manh, 1: max(0, -lac) * 0.8 * manh},
                nhun=-0.010 * manh * abs(lac), nghieng=2.5 * lac, tay=tay)


def nv(c, ma, x, g, s, t, lech=0.0, **tt):
    """vẽ nhân vật kèm chớp mắt + nhép miệng tự động."""
    tt.setdefault('chop', chop(t, lech))
    m = mo(ma, t)
    if m is not None:
        tt['mo'] = m
    ve_nv(c, ma, x, g, s, tt=tt)


def nay(u, a, d=0.35, cao=1.0):
    """bật lên rồi rơi (0..1..0) – nhảy giường, bật lên khi nói."""
    k = (u - a) / d
    return math.sin(math.pi * k) * cao if 0 <= k <= 1 else 0.0


def rung_canh(c, u, a, d=0.3, bien=14):
    if a <= u < a + d:
        k = 1 - (u - a) / d
        c.translate(bien * k * math.sin(u * 90), bien * k * math.cos(u * 70))


def bat_ra(c, u, a, fn, tam=(W / 2, H / 2)):
    """hiện chữ kiểu bật ra (phóng to nhanh rồi về cỡ thường) quanh điểm `tam`."""
    if u < a:
        return
    k = min(1.0, (u - a) / 0.18)
    s = 0.4 + 0.75 * k - 0.15 * max(0, min(1, (u - a - 0.18) / 0.12))
    c.save(); c.translate(*tam); c.scale(s, s); c.translate(-tam[0], -tam[1]); fn(); c.restore()


# ------------------------------------------------------------------ dò góc tay
_NHAP = skia.Surface(64, 64)
_GOC_FILE = os.path.join(DIR, 'goc-tay.json')
try:
    import json as _js
    _GOC = {tuple(_js.loads(k)): tuple(v) for k, v in _js.load(open(_GOC_FILE, encoding='utf-8')).items()}
except Exception:
    _GOC = {}


def goc_toi(ma, X, G, sc, side, dich, ngoi=False):
    """góc (vai, khuỷu) để bàn tay `side` của nhân vật chạm điểm `dich` (dò lưới, có cache file)."""
    import json
    key = (ma, round(X), round(G), round(sc, 3), side, round(dich[0]), round(dich[1]), bool(ngoi))
    if key not in _GOC:
        c = _NHAP.getCanvas(); best = None
        for va in range(0, 181, 5):
            for kh in range(0, 161, 6):
                ve_nv(c, ma, X, G, sc, tt=dict(tay={side: (va, kh)}, cam_dt=False, ngoi=ngoi))
                x, y = VI_TRI_TAY[ma][side]
                d = (x - dich[0]) ** 2 + (y - dich[1]) ** 2
                if best is None or d < best[0]:
                    best = (d, (va, kh))
        _GOC[key] = best[1]
        json.dump({json.dumps(list(k), ensure_ascii=False): v for k, v in _GOC.items()},
                  open(_GOC_FILE, 'w', encoding='utf-8'), ensure_ascii=False)
    return _GOC[key]


def dau(ma, X, G, sc, ngoi=False):
    """(tâm đầu y, cao đầu, cao người, bán kính bàn tay) theo đúng hình học trong ve_nv."""
    S = NV[ma]; T = S['T'] * sc; hh = T / S['dau']
    if ngoi:
        G += T * S['chan'] * 0.92
    return G - T + hh / 2, hh, T, T * S['chi_w'] * 1.12


def tron_goc(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


# ------------------------------------------------------------------ 15 cảnh
KHACH = [  # (bàn x, bàn y, r, [(mã, lệch x)])
    (800, 1430, 230, [('sau', -110), ('co_ba', 110)]),
    (1700, 1460, 250, [('ba', -120), ('bac_hai', 120)]),
    (2400, 1520, 230, [('ma', -100), ('ngoai', 110)])]


def vao_tiec(c, u, t):
    """bước vào: lia ngang thấy nguyên tiệc (khách cụng ly, la dô), 5 đứa đi ở tiền cảnh rồi phóng vô bàn."""
    x0 = 2160 * doan(u, 0.2, 4.8)
    c.save(); c.translate(-x0, 0)
    c.drawImage(SAN, 0, 0)
    for i, (bx, by, r, ds) in enumerate(KHACH):
        for j, (ma, dx) in enumerate(ds):
            p = t * 2 * math.pi * 1.3 + i * 1.7 + j * 2.1
            nang = 140 + 25 * math.sin(p)
            nv(c, ma, bx + dx, by + 40, 0.55, t, lech=i + j * 0.6, bc='vui', mo=0.5 + 0.4 * abs(math.sin(p * 1.5)),
               tay={1 if dx < 0 else -1: (nang, 15)}, nghieng=4 * math.sin(p), cam_dt=False)
        ban_tron(c, bx, by, r, rnd=random.Random(i))
    # 5 đứa đi theo khung hình, cuối cảnh thấy bàn → phóng lên chạy vô
    chay = doan(u, 4.7, 6.0)
    for k, (ma, sx, g, sc) in enumerate([('teo', 120, 1860, 0.9), ('mai', 300, 1840, 0.88), ('ti', 480, 1850, 0.92),
                                         ('cu', 640, 1845, 0.9), ('bao', 830, 1880, 1.0)]):
        x = x0 + sx + 900 * chay ** 1.6
        bay = nay(u, 4.6 + k * 0.05, 0.4, 70)
        tt = di(t, 1.3 + 1.1 * chay, lech=k * 0.17, manh=1.0 + 0.4 * chay)
        if ma == 'bao' and 4.0 < u < 4.8:                     # chỉ tay về bàn tiệc
            tt.update(bc='lau_ca', tay={1: (120, 0), -1: (10, 10)})
        else:
            tt.update(bc='vui')
        nv(c, ma, x, g - bay, sc, t, lech=k * 0.4, cam_dt=False, **tt)
    c.restore()
    bat_ra(c, u, 1.0, lambda: nhan(c, 'ĐÁM GIỖ NHÀ CHÚ SÁU', 540, 260, 54, nen_col=0xFF8E5A3A))


def nhau(c, u, t):
    """HỘI NHẬU full màn hình: '1,2,3 dô – 2,3 dô – 2,3 uống': cụng ly ở mỗi 'dô', 'uống' thì đưa ly lên miệng."""
    nen(c, SAN, 1380, 0)
    td = [x - 6.0 for x in DO_LIST]; tu_ = UONG - 6.0
    noi = mo('ba', t)
    for m, X, G, side in [('ba', 300, 1560, 1), ('bac_hai', 790, 1570, -1)]:
        sc = 1.45
        hcy, hh, T, r = dau(m, X, G, sc)
        A = goc_toi(m, X, G, sc, side, (X + side * hh * 0.45, hcy + hh * 1.05))                  # cầm ly trước ngực
        B_ = goc_toi(m, X, G, sc, side, (540 - side * 2.85 * r, hcy + hh * 0.70))              # cụng giữa bàn
        U = goc_toi(m, X, G, sc, side, (X + side * hh * 0.35 - side * 1.7 * r, hcy + hh * 0.30))  # ly lên miệng
        goc = A
        for d in td:
            if d - 0.18 <= u < d:
                goc = tron_goc(A, B_, doan(u, d - 0.18, d))
            elif d <= u < d + 0.15:
                goc = B_
            elif d + 0.15 <= u < d + 0.4:
                goc = tron_goc(B_, A, doan(u, d + 0.15, d + 0.4))
        if u >= tu_ - 0.1:
            goc = tron_goc(A, U, doan(u, tu_ - 0.1, tu_ + 0.3))
        uong = u >= tu_ + 0.3
        nv(c, m, X, G, sc, t, lech=0.3 if m == 'ba' else 1.1, bc='vui', mo=None if uong else noi,
           chop=1 if uong else chop(t, 0.3 if m == 'ba' else 1.1), tay={side: goc}, cam_ly={side: True},
           nghieng=(-side * 10 * doan(u, tu_ + 0.2, tu_ + 0.6)) if uong else -side * 3 * math.sin(t * 5), cam_dt=False)
    for d in td:                                              # tia sáng mỗi lần cụng
        if d <= u < d + 0.3:
            k = (u - d) / 0.3
            for i in range(8):
                an = i * math.pi / 4
                c.drawLine(540 + math.cos(an) * 50, 1010 + math.sin(an) * 50, 540 + math.cos(an) * (50 + 80 * k),
                           1010 + math.sin(an) * (50 + 80 * k), SB.net(8, 0xFFF2C14E))
    thung_bia(c, 430, 1840, 1.15)
    ban_tron(c, 540, 1400, 600, lon='bia', rnd=random.Random(2))
    nhan(c, 'HỘI NHẬU', 540, 170, 64, nen_col=0xFF8E5A3A)
    for i, d in enumerate(td):
        if d <= u < d + 0.9:
            bat_ra(c, u, d, lambda: no(c, 'DÔ!', 860 if i == 0 else 220, 420, 75, goc=8 if i == 0 else -8),
                   tam=(860 if i == 0 else 220, 420))
    if u >= tu_:
        bat_ra(c, u, tu_, lambda: no(c, 'UỐNG!', 540, 420, 80, 0xFFF08A5D, goc=-4), tam=(540, 420))


def an_le(c, u, t):
    """HỘI ĂN LẸ full màn hình: bốc đồ ăn từ dĩa đưa lên miệng, nhai, lặp lại – nhịp đều, không quơ tay."""
    nen(c, SAN, 700 + 20 * u, 300)
    nv(c, 'ngoai', 120, 1450, 1.0, t, bc='so', nghieng=4 + 3 * math.sin(t * 3), cam_dt=False)
    an = [('cu', 300, 1700, 1.2, 1, 0.0), ('mai', 820, 1690, 1.2, -1, 0.45), ('bao', 560, 1820, 1.4, 1, 0.8)]
    for m, X, G, sc, side, lech in an:
        hcy, hh, T, r = dau(m, X, G, sc)
        P = goc_toi(m, X, G, sc, side, (X + side * hh * 0.55, 1545))              # tay chạm dĩa
        M = goc_toi(m, X, G, sc, side, (X + side * hh * 0.14, hcy + hh * 0.36))   # tay tới miệng
        noi = mo(m, t)
        k = ((t + lech) % 1.3) / 1.3                                               # 1 nhịp 1.3s
        if noi is not None:
            goc, len_, mo_ = P, False, noi
        elif k < 0.35:
            goc, len_, mo_ = tron_goc(P, M, muot(k / 0.35)), True, 0.8 * muot(k / 0.35)
        elif k < 0.55:
            goc, len_, mo_ = M, False, 0.3 + 0.3 * abs(math.sin(t * 14))           # nhai
        else:
            goc, len_, mo_ = tron_goc(M, P, muot((k - 0.55) / 0.45)), False, 0.3 * abs(math.sin(t * 14))
        nv(c, m, X, G, sc, t, lech=lech, bc='vui', mo=mo_, tay={side: goc}, nghieng=side * 3 * (1 - k), cam_dt=False)
        if len_:                                                                   # miếng ăn trên tay
            x, y = VI_TRI_TAY[m][side]
            c.drawCircle(x, y - r * 0.9, r * 0.55, SB.to(0xFFD9733A)); c.drawCircle(x, y - r * 0.9, r * 0.55, SB.net(4))
    ban_tron(c, 540, 1620, 520, lon='trai', rnd=random.Random(5))
    n_chen = 2 + min(5, int(u * 1.2))                                              # chồng chén sạch cao dần
    for i in range(n_chen):
        c.drawPath(SB.oval(965, 1625 - i * 26, 62, 20), SB.to(0xFFF7F4EC)); c.drawPath(SB.oval(965, 1625 - i * 26, 62, 20), SB.net(4))
    nhan(c, 'HỘI ĂN LẸ', 540, 170, 64, nen_col=0xFF2F7FD0)
    bat_ra(c, u, 1.0, lambda: nhan(c, 'ăn lia lịa', 780, 330, 50, nen_col=0xFFE8913A), tam=(780, 300))


def chay(c, u, t):
    nen(c, SAN, 1350 + 260 * u, 0)
    for k, (x, g, goc) in enumerate([(260, 1640, -70), (860, 1720, 80)]):
        a = goc * doan(u, 0.2 + k * 0.35, 0.5 + k * 0.35)
        c.save(); c.rotate(a, x, g); ghe_nhua(c, x, g, 1.8); c.restore()
    for k, (m, x0, g) in enumerate([('teo', -200, 1700), ('mai', -60, 1660), ('cu', 120, 1690), ('ti', 280, 1650), ('bao', 470, 1740)]):
        x = x0 + 700 * u
        tt = di(t, 2.4, lech=k * 0.13, manh=1.4)
        tt.update(nghieng=10, nhun=-0.03 + tt['nhun'])
        nv(c, m, x, g, 1.05, t, lech=k * 0.3, bc='vui', cam_dt=False, **tt)
    toc_do(c, 0, 600, 1000, 1600, 14, seed=int(t * 10))
    bat_ra(c, u, 0.1, lambda: nhan(c, 'Vô phòng!!', 540, 300, 60))


def cua(c, u, t):
    c.save(); rung_canh(c, u, 0.0, 0.35, 18)
    nen(c, CUA, 1080)
    ds = [('ti', 330, 1330, 0.85, -8), ('mai', 700, 1330, 0.85, 8), ('cu', 230, 1560, 0.95, -12), ('teo', 860, 1570, 0.95, 12),
          ('bao', 520, 1760, 1.12, -6)]
    for k, (m, x, g, sc, ng) in enumerate(ds):
        v = doan(u, 0.05 + k * 0.08, 0.9 + k * 0.08)         # từ ô cửa ùa ra phía trước
        xx = 540 + (x - 540) * v
        gg = 1240 + (g - 1240) * v
        ss = sc * (0.55 + 0.45 * v)
        tt = di(t, 2.4, lech=k * 0.2, manh=1.3)
        tt.update(nghieng=ng, tay={-1 if x < 540 else 1: (150, 20)})
        nv(c, m, xx, gg, ss, t, lech=k * 0.3, bc='vui', mo=0.8 if m != 'bao' else None, cam_dt=False, **tt)
    toc_do(c, 0, 400, 700, 1500, 10, seed=5)
    c.restore()
    if u < 0.9:
        bat_ra(c, u, 0.0, lambda: no(c, 'RẦM!', 240, 420, 90, goc=-10), tam=(240, 420))


Z_PH, X0_PH, Y0_PH = 1.1, 1139, 150                           # khung phóng to vào giường (nền kín khung)
NGOI = [('ti', 1445, 1235, 1.05), ('mai', 1815, 1235, 1.05),    # 2 đứa ngồi lùi sau, cao hơn, xen giữa
        ('cu', 1260, 1300, 1.15), ('bao', 1630, 1300, 1.15), ('teo', 2000, 1300, 1.15)]


def phong(c, t, tt_rieng, roi=None):
    """5 đứa ngồi xếp bằng chụm lại trên giường, cầm ngang điện thoại bằng 2 tay.
    tt_rieng(ma, X) → tư thế riêng (có thể có 'tay' để bỏ tư thế cầm máy); roi(ma) = độ cao đang rơi xuống (px)."""
    c.save(); c.scale(Z_PH, Z_PH); c.translate(-X0_PH, -Y0_PH)
    c.drawImage(PHONG, 0, 0)
    for k, (m, X, G, sc) in enumerate(NGOI):
        hcy, hh, T, r = dau(m, X, G, sc, ngoi=True)
        tt = dict(bc='lau_ca', nghieng=3 if X < 1630 else -3, cam_dt=False, ngoi=True)
        tt.update(tt_rieng(m, X))
        cam_may = 'tay' not in tt
        if cam_may:
            y_tay = hcy + hh * 0.74                           # 2 tay đưa máy lên gần mắt (dưới cằm), cách nhau vừa ngang máy
            tt['tay'] = {s_: goc_toi(m, X, G, sc, s_, (X + s_ * hh * 0.30, y_tay), ngoi=True) for s_ in (-1, 1)}
        dy = roi(m) if roi else 0
        nv(c, m, X, G - dy, sc, t, lech=k * 0.5, **tt)
        if cam_may:                                           # máy cầm ngang: 2 bàn tay nắm 2 đầu, ngón cái trên màn
            (xl, yl), (xr, yr) = VI_TRI_TAY[m][-1], VI_TRI_TAY[m][1]
            if xl > xr:
                (xl, yl), (xr, yr) = (xr, yr), (xl, yl)
            cy = (yl + yr) / 2 - r * 0.35
            w = (xr - xl) + r * 0.9; h = w * 0.48
            rr = skia.Rect.MakeXYWH((xl + xr) / 2 - w / 2, cy - h / 2, w, h)
            op = [0xFFE86A8E, 0xFF7A5BC8, 0xFF3A3F4A, 0xFF2FA37A, 0xFFF0A030][k % 5]   # ốp lưng mỗi đứa 1 màu
            c.drawRoundRect(rr, h * 0.2, h * 0.2, SB.to(op)); c.drawRoundRect(rr, h * 0.2, h * 0.2, SB.net(4))
            cam = skia.Rect.MakeXYWH(rr.left() + w * 0.08, rr.top() + h * 0.14, h * 0.42, h * 0.42)   # cụm camera sau
            c.drawRoundRect(cam, h * 0.1, h * 0.1, SB.to(0xFF2C3440)); c.drawRoundRect(cam, h * 0.1, h * 0.1, SB.net(3))
            for ox, oy in ((0.3, 0.3), (0.7, 0.3), (0.3, 0.72)):
                c.drawCircle(cam.left() + h * 0.42 * ox, cam.top() + h * 0.42 * oy, h * 0.075, SB.to(0xFF8FA6C0))
            c.drawCircle((xl + xr) / 2, cy, h * 0.12, SB.to(0x33FFFFFF))                          # logo mờ giữa ốp
            da = NV[m]['da']
            for hx, hy, sx in ((xl, yl, -1), (xr, yr, 1)):
                c.drawPath(SB.oval(hx, cy + h * 0.05, r * 0.75, r * 1.0), SB.to(da))            # lòng bàn tay ôm đầu máy
                c.drawPath(SB.oval(hx, cy + h * 0.05, r * 0.75, r * 1.0), SB.net(4))
                for j in (-1, 0, 1):                                                          # 3 ngón ôm ra sau lưng máy
                    fx, fy = hx - sx * r * 0.65, cy + j * r * 0.42
                    c.drawPath(SB.oval(fx, fy, r * 0.36, r * 0.2), SB.to(da)); c.drawPath(SB.oval(fx, fy, r * 0.36, r * 0.2), SB.net(3))
    c.restore()


def giuong(c, u, t):
    """nhảy phốc lên giường, ngồi chụm lại, Bảo hô leo rank."""
    lech = dict(ti=0.0, mai=0.12, cu=0.24, teo=0.36, bao=0.18)
    roi = lambda m: 380 * (1 - doan(u, lech[m], lech[m] + 0.45)) + nay(u, lech[m] + 0.45, 0.3, 30)

    def rieng(m, X):
        if m == 'bao' and mo('bao', t) is not None:
            return dict(bc='vui', tay={-1: (150, 20), 1: (20, 140)})
        return dict(bc='vui', nhun=-0.01 * abs(math.sin(t * 5 + X)))
    phong(c, t, rieng, roi)
    bat_ra(c, u, 0.6, lambda: nhan(c, 'Leo rank Tinh Anh!', 540, 300, 58, nen_col=0xFF2F7FD0), tam=(540, 270))


def game(c, u, st, van, vao=0.0, rung=0.0):
    nen(c, PHONG, 1000); toi(c, 0xBB)
    dy = 900 * (1 - doan(u, vao, vao + 0.35)) if vao is not None else 0
    ve_dt_ngang(c, W / 2, H / 2 + dy, 1040, st, rung=rung)
    nhan(c, f'VÁN {van}', 540, 560, 60, nen_col=0xFF3B2A22)


def pick4(c, u, t):
    khoa = sum(1 for x in TICK[:4] if t >= x)
    game(c, u, dict(khoa=khoa, dang=min(4, khoa)), 1)
    if u > 0.5:
        nhan(c, '4 đứa pick đàng hoàng', 540, 1460, 48, nen_col=0xFF2F7FD0)


def elsu(c, u, t, van, chu_, vao_chu):
    soc = t >= TICK[[4, 5, 6][van - 1]] + 0.05
    game(c, u, dict(khoa=5, soc=True) if soc else dict(khoa=4, dang=4), van, vao=None if van == 1 else 0.0,
         rung=8 * math.sin(t * 80) if soc and u < 1.2 else 0)
    if chu_:
        bat_ra(c, u, vao_chu, lambda: nhan(c, chu_, 540, 1470, 56))


def elsu1(c, u, t):
    elsu(c, u, t, 1, 'Bảo: … tạch.', 0.9)


def elsu2(c, u, t):
    elsu(c, u, t, 2, 'Lại Elsu…', 0.9)


def elsu3(c, u, t):
    elsu(c, u, t, 3, 'ELSU… LẦN 3?!', 1.0)


def ca_dam(c, u, t):
    quay = doan(u, 0.0, 0.25)
    nhay = nay(u, 0.25, 0.3, 40)

    def rieng(m, X):
        if m == 'bao':
            return dict(bc='cuoi_guong', nghieng=8, tay={-1: (150, 100 + 15 * math.sin(t * 20)), 1: (20, 140)})
        return dict(bc='gian', nhin=(0.8 if X < 1630 else -0.8) * quay, nghieng=(-8 if X < 1630 else 8) * quay)
    phong(c, t, rieng, lambda m: 0 if m == 'bao' else nhay)
    bat_ra(c, u, 0.25, lambda: nhan(c, 'ELSU?!', 540, 330, 96), tam=(540, 290))


def defeat(c, u, t, van):
    game(c, u, dict(man='defeat'), van, vao=None)


def defeat1(c, u, t):
    defeat(c, u, t, 1)


def defeat2(c, u, t):
    defeat(c, u, t, 2)


def chua_then(c, u, t):
    """Bảo chữa thẹn: 'lỗi kỹ thuật, ván nháp, tao chấp tụi bây' – cả đám liếc khinh."""
    noi = mo('bao', t) is not None
    p = t * 2 * math.pi * 1.2

    def rieng(m, X):
        if m == 'bao':
            return dict(bc='cuoi_guong' if u < 2.2 else 'vui', nghieng=5 * math.sin(p * 0.5),
                        tay={1: (110 + 20 * math.sin(p), 40 + 15 * math.cos(p)) if noi else (20, 140), -1: (20, 140)})
        return dict(bc='lau_ca', nhin=0.8 if X < 1630 else -0.8, nghieng=-6 if X < 1630 else 6)
    phong(c, t, rieng)
    bat_ra(c, u, 0.4, lambda: nhan(c, 'Lỗi kỹ thuật!', 540, 300, 64, nen_col=0xFF2F7FD0), tam=(540, 270))
    bat_ra(c, u, 2.2, lambda: nhan(c, 'ván nháp thôi mà…', 540, 430, 46, nen_col=0xFF8E5A3A), tam=(540, 410))


def quynh(c, u, t):
    nen(c, PHONG, 1000)
    c.save(); rung_canh(c, u, 0.0, 0.4, 20)
    for k, (x0, y0, x1, y1, g0) in enumerate([(200, 1500, 140, 420, 30), (880, 1500, 930, 380, -40), (560, 1500, 600, 260, 70)]):
        v = doan(u, k * 0.12, 0.6 + k * 0.12)
        dien_thoai_bay(c, x0 + (x1 - x0) * v, y0 + (y1 - y0) * v - 200 * math.sin(math.pi * v), g0 + 540 * v)
    lac = 1 + 0.05 * math.sin(t * 30)
    cuc_bui(c, 540 + 25 * math.sin(t * 17), 1260 + 20 * math.sin(t * 23), 340 * lac, t=round(t * 8) / 8 * 1.3)
    c.restore()
    pops = [('BỐP!', 230, 760, 85, 0xFFF2C14E, -12), ('CHÁT!', 850, 860, 80, 0xFFF08A5D, 10), ('Á!', 300, 1620, 70, 0xFFA8E07A, 6),
            ('BỤP!', 820, 1560, 75, 0xFFF2C14E, -6)]
    for i, d in enumerate(DAM):
        if d <= t < d + 0.30:
            s_, x, y, sz, col, g = pops[i % 4]
            bat_ra(c, t, d, lambda: no(c, s_, x, y, sz, col, goc=g), tam=(x, y))
    if u > TONG - 49.5 - 0.6:                                  # tắt dần cuối phim
        a = int(255 * doan(u, TONG - 49.5 - 0.6, TONG - 49.5))
        c.drawRect(skia.Rect.MakeWH(W, H), SB.to((a << 24) | 0x1A1410))


def khung(c, t):
    for ten, a, b in CANH:
        if a <= t < b:
            c.clear(0xFFFFFFFF)
            c.save(); globals()[ten](c, t - a, t); c.restore()
            if t - a < 0.12 and a > 0:                         # chớp trắng nhẹ khi đổi cảnh
                c.drawRect(skia.Rect.MakeWH(W, H), SB.to(int(255 * 0.5 * (1 - (t - a) / 0.12)) << 24 | 0xFFFFFF))
            return


# ------------------------------------------------------------------ âm thanh
def doc(f):
    y, sr = sf.read(f, dtype='float32')
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR); y = resample_poly(y, SR // g, sr // g).astype(np.float32)
    return y


def chuan(y, rms=0.12):
    return np.clip(y * rms / (np.sqrt(np.mean(y ** 2)) + 1e-9), -0.95, 0.95)


def _loc(y, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(4, [lo, hi], 'bandpass', fs=SR, output='sos'), y).astype(np.float32)


def bop(seed):
    r = np.random.default_rng(seed); n = int(0.28 * SR); t = np.arange(n) / SR
    f = r.uniform(130, 190) * np.exp(-t / 0.05) + 45
    thup = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)
    chat = _loc(r.standard_normal(n), 1500, 5000) * np.exp(-t / 0.012) * (0.5 if seed % 2 else 0.9)
    return ((thup + chat * 0.8) * np.minimum(1, t / 0.002) * 0.7).astype(np.float32)


def vut(seed):
    r = np.random.default_rng(seed + 50); n = int(0.16 * SR); t = np.arange(n) / SR
    return (_loc(r.standard_normal(n), 600, 2500) * np.sin(np.pi * t / t[-1]) ** 2 * 0.25).astype(np.float32)


def tach():
    t = np.arange(int(0.12 * SR)) / SR
    return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.015) + 0.5 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.03)) * 0.5


def am_thanh(wav):
    mix = np.zeros(int(TONG * SR) + SR, dtype=np.float32)

    def dat(y, t0, vol=1.0):
        i = int(t0 * SR); y = y[:max(0, len(mix) - i)]; mix[i:i + len(y)] += y * vol

    def nhac(ten, tu, t0, t1, vol, vol_nho, mo_=0.3, tat=1.2, tranh=()):
        y = doc(os.path.join(SOUND, ten))[int(tu * SR):][:int((t1 - t0) * SR)]
        g = np.full(len(y), vol, dtype=np.float32)
        for a0, f, _ in THOAI:                              # nhỏ lại suốt câu thoại (theo độ dài thật của câu)
            dai = sf.info(os.path.join(TH, f + '.wav')).duration
            if t0 - dai < a0 < t1:
                g[max(0, int((a0 - t0 - 0.2) * SR)):max(0, int((a0 - t0 + dai + 0.3) * SR))] = vol_nho
        for a0, a1 in tranh:
            g[max(0, int((a0 - t0) * SR)):max(0, int((a1 - t0) * SR))] = 0
        g = uniform_filter1d(g, int(0.25 * SR))
        g[:int(mo_ * SR)] *= np.linspace(0, 1, int(mo_ * SR))
        g[-int(tat * SR):] *= np.linspace(1, 0, int(tat * SR))
        dat(y * g, t0)

    import tron_am as TA
    nhac('markub - hãy vâng lời.mp3', 92.0, 0.0, 6.6, 0.42, 0.42, mo_=0.05, tat=0.9)   # tắt khi ngồi vào bàn
    nhac('Silent Partner - Dog Park.mp3', 0.0, 15.5, TONG, 0.30, 0.08, mo_=0.4, tat=1.5,
         tranh=((31.3, 35.0), (38.0, 41.7)))
    for t0, f, v in THOAI:
        dat(TA.lam_ro(doc(os.path.join(TH, f + '.wav'))), t0, v)
    for d in DO_LIST:
        dat(TA.cung_ly(), d + 0.05)
    for x in TICK:
        dat(tach(), x, 0.8)
    dfx = doc(os.path.join(AT, 'sfx', 'defeat.wav'))
    for t0, dai in DEFEAT:
        y = chuan(dfx[:int(dai * SR)].copy(), 0.14); m = int(0.6 * SR); y[-m:] *= np.linspace(1, 0, m)
        dat(y, t0)
    dat(bop(99) * 1.6, 17.3)                                   # RẦM cửa
    for k, d in enumerate(DAM):
        dat(vut(k), d - 0.12); dat(bop(k), d, 0.75)
    mix = mix[:int(TONG * SR)]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    sf.write(wav, mix, SR)


# ------------------------------------------------------------------ xuất
def main():
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    if '--thu' in sys.argv:                                   # tấm duyệt nhanh: 1 khung giữa mỗi cảnh
        tw, th = 270, 480
        t2 = skia.Surface(tw * 8, th * 2); c2 = t2.getCanvas(); c2.clear(0xFFFFFFFF)
        diem = [a + (b - a) * 0.6 for _, a, b in CANH] + [3.0]
        for i, t in enumerate(diem):
            khung(s.getCanvas(), t)
            c2.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH((i % 8) * tw, (i // 8) * th, tw, th), SB.LOC)
        out = os.path.join(DIR, 'hoi-an-le-thu.png'); t2.makeImageSnapshot().save(out, skia.kPNG); print(out)
        return
    wav = os.path.join(DIR, 'hoi-an-le.wav'); am_thanh(wav)
    out = os.path.join(DIR, 'hoi-an-le.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19',
                           '-preset', 'medium', '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    n = int(TONG * FPS)
    for i in range(n):
        khung(s.getCanvas(), i / FPS)
        ff.stdin.write(s.makeImageSnapshot().tobytes())
        if i % 120 == 0:
            print(f'{i}/{n}', flush=True)
    ff.stdin.close(); ff.wait(); print(out)


if __name__ == '__main__':
    main()
