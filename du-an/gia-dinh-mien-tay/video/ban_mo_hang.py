"""Tập 03 – BÁN MỞ HÀNG – video THÔ (chưa thoại): chuyển động + cam đi theo người + nhạc nền đổi theo nhịp + SFX.
    python ban_mo_hang.py --thu   → ban-mo-hang-thu.png (2–3 khung mỗi cảnh, duyệt nhanh)
    python ban_mo_hang.py         → ban-mo-hang-tho.mp4

Hình: storyboard/sb_tap03.py (phim trường nen/trong_tiem.py). Cảnh có người đi lại được viết lại ở đây cho chuyển động.
Thoại: chưa có giọng → bong bóng hiện lần lượt theo câu, người nói nhép miệng tạm.
Nhạc (luật #27, Audio Library "Attribution not required", am-thanh/nhac/audio-library/): chạy suốt, đổi bài theo nhịp."""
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
import sb_tap03 as S  # noqa: E402
from nhan_vat import ve_nv, NV, VI_TRI_TAY, oval, to, net  # noqa: E402
from thuoc import G_DUNG, SCALE_TRONG, TUONG_SAN, bong_chan  # noqa: E402
import hieu_ung as hu  # noqa: E402

W, H, FPS, SR = 1080, 1920, 24, 44100
NHAC = os.path.join(GOC, 'am-thanh', 'nhac', 'audio-library')
d2, d3 = S.d2, S.d3


# ------------------------------------------------------------------ tiện ích
def muot(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def di(T, toc=1.7):
    p = math.sin(T * 2 * math.pi * toc)
    return dict(chan={-1: max(0, p) * 0.7, 1: max(0, -p) * 0.7}, nhun=-0.012 * abs(p), nghieng=2.0 * p)


# ------------------------------------------------------------------ trạng thái khung (đọc bởi nv / bong bóng)
V = dict(T=0.0, u=0.0, ten=None, mode='ve', rec=[], i=0, win=[], noi=None)
_nv_goc = S.nv
_bt_goc = hu.bong_thoai
_bb_goc = S.bb


def nv_dong(c, ma, X, tt=None, G=G_DUNG):
    """nhân vật sống: thở, chớp mắt, nhép miệng khi đang tới câu của mình."""
    tt = dict(tt or {})
    T = V['T']
    lech = (X % 97) / 97
    tt.setdefault('chop', 1 if ((T + lech * 2.3) % 3.1) < 0.11 else 0)
    tt['nhun'] = tt.get('nhun', 0.0) + 0.008 * math.sin(T * 2 * math.pi / 1.8 + lech * 6)
    if V['noi'] == ma:
        tt['mo'] = V.get('mo', 0.0)
    else:
        tt.pop('mo', None)
    return _nv_goc(c, ma, X, tt, G)


def bb_dong(c, s, x, y, ai, X, G=G_DUNG, **kw):
    V['ai'] = ai
    return _bb_goc(c, s, x, y, ai, X, G, **kw)


def bt_dong(c, s, x, y, duoi, **kw):
    ai = V.pop('ai', None)
    if V['mode'] == 'dem':
        V['rec'].append(ai)
        return _bt_goc(c, s, x, y, duoi, **kw)
    i = V['i']; V['i'] += 1
    if i >= len(V['win']):
        return y
    a, b = V['win'][i]
    if a <= V['T'] < b:
        kw['t'] = V['T'] - a
        return _bt_goc(c, s, x, y, duoi, **kw)
    return y


S.nv, S.bb, hu.bong_thoai = nv_dong, bb_dong, bt_dong


# ------------------------------------------------------------------ cảnh có chuyển động (viết lại từ storyboard)
def a01(c):
    S.MO_CUA = 0.06 + 0.5 * muot(V['T'] / 1.0)
    S.k01(c)


def a03(c):
    """Má quẹt tiền lên kệ (nửa đầu) rồi đi ra cửa TRÁI; cam lia theo Má."""
    T, u = V['T'], V['u']
    if u < 0.55:
        X, tt = 1620, dict(bc='vui', nhin=-0.6, tay={-1: (150 + 22 * math.sin(T * 12), 10)})
    else:
        k = muot((u - 0.55) / 0.45)
        X, tt = lerp(1620, 380, k), dict(bc='thuong', nhin=-0.9, **di(T))
    x0 = min(1180, X - 460)
    S.cam(c, 'sang', x0, 1.0)
    S.treo(c)
    tay_ = S.ma(c, X, tt)
    S.nv(c, 'bao', 2120, dict(bc='vui', dau_dy=0.02 + 0.02 * abs(math.sin(T * 6))))
    h = tay_.get(-1); S.ra(c)
    if u < 0.55 and h:
        hx, hy = S.S(*h)
        d2.tien_20k(c, hx - 20, hy - 10, 0.45, L=3, goc=-20)
        hu.vet_toc_do(c, hx + 110, hy + 20, hx + 10, hy - 10, n=3, rong=40)
        hu.icon(c, 'sao', hx - 50, hy - 70, 1.0)
    y = S.bb(c, 'Tiền **mở hàng** thì **quẹt lên hàng** vầy nè, cho **đắt** cả ngày!', 480, 240, 'ma', X)
    S.bb(c, 'Dạ con biết rồi Má!', 760, y + 30, 'bao', 2120)


def a04(c):
    """cam đẩy vào Thanh lắc ống tre."""
    T, u = V['T'], V['u']
    k = muot(u / 0.5)
    S.cam(c, 'sang', lerp(2180, 2300, k), lerp(1.25, 1.8, k), lerp(1050, 900, k))
    S.do_quay(c, ong=False); S.treo(c)
    tay_ = S.nv(c, 'bao', 2700, dict(bc='vui', tay={-1: (60 + 10 * math.sin(T * 14), 50)}))
    h = tay_.get(-1)
    if h:
        d3.ong_tre(c, h[0], h[1] + 50, h=130, L=3, lac=-12 + 14 * math.sin(T * 14))
    S.ra(c)
    if u > 0.3:
        hu.tuong_thanh(c, 'LỐC CỐC', 300, 760, 90, goc=-10, t=V['T'] - 0.75)
    S.bb(c, 'Ba bữa nữa **mua trái banh**.', 560, 230, 'bao', 2700)


def a05(c):
    """chú Sáu dựng xe ngoài cửa, bước qua cửa vô lối đi; cam lia theo."""
    T, u = V['T'], V['u']
    k = muot(u / 0.75)
    X, G = lerp(380, 760, k), lerp(TUONG_SAN + 90, G_DUNG, k)
    S.cam(c, 'sang', lerp(0, 260, k), 1.0)
    S.treo(c)
    from dam_gio import xe_wave
    xe_wave(c, 560, TUONG_SAN - 10, s=0.85)
    tt = dict(bc='vui', nhin=0.6, tay={1: (40, 30)}, **(di(T) if k < 1 else {}))
    S.nv(c, 'sau', X, tt, G=G)
    S.ra(c)
    if u < 0.35:
        hu.tuong_thanh(c, 'BÌN BỊCH', 560, 640, 70, goc=-6)
    y = S.bb(c, 'Ê Thanh! Má mày đâu?', 540, 250, 'sau', X, G)
    hu.bong_thoai(c, 'Má **đi chợ** rồi.', 0, y + 30, (W + 10, y + 80), can='phai')


def chai_tay(c, h, dai, goc, lech=0.0, **kw):
    """chai cầm GIỮA thân: tay ở giữa chai, xoay quanh tay (goc âm = nghiêng cổ chai về phía mặt bên trái)."""
    r = math.radians(goc)
    k_ = 0.5 * dai - lech      # tay cách đáy chai k_ (lech > 0: tay nắm gần đáy, cổ chai vươn xa hơn)
    d3.chai_nuoc(c, h[0] - k_ * math.sin(r), h[1] + k_ * math.cos(r), h=dai, L=3, goc=goc, **kw)


def a06(c):
    """chú Sáu khui chai, ngửa cổ uống (tay đưa lên dần); Thanh bấm máy tính."""
    T, u = V['T'], V['u']
    S.cam(c, 'sang', lerp(1560, 1640, u), 1.0)
    S.treo(c, ca_phe=0); S.do_quay(c)
    nang = muot((u - 0.2) / 0.3)
    tay_ = S.nv(c, 'sau', 1950, dict(bc='vui', nhin=0.4, dau_dy=-0.015 * nang,
                                      tay={1: (lerp(60, 105, nang), lerp(10, 120, nang)), -1: (30, 40)}))
    if tay_.get(1):
        chai_tay(c, tay_[1], 110, lerp(0, -115, nang), lech=20 * nang, muc=lerp(1.0, 0.5, nang), co_nap=u < 0.2)
    if tay_.get(-1):
        d3.day_ca_phe(c, tay_[-1][0], tay_[-1][1], n=5, s=0.42, L=2.5)
    S.nv(c, 'bao', 2450, dict(bc='vui', nhin=-0.6, tay={-1: (60 + 8 * math.sin(T * 18), 60)}))
    S.ra(c)
    if 0.18 < u:
        hu.tuong_thanh(c, 'KHỰC!', 640, 540, 90, goc=12, t=T - 0.75)
    if 0.4 < u:
        hu.tuong_thanh(c, 'ỰC ỰC', 560, 720, 70, goc=-6, t=T - 1.6)
    S.bb(c, 'Dạ **hai lăm ngàn** chú!', 760, 260, 'bao', 2450)


def a11(c):
    """Thanh chạy từ quầy qua kệ, quẹt tiền y chang Má; cam theo Thanh."""
    T, u = V['T'], V['u']
    k = muot(u / 0.3)
    X = lerp(2400, 1640, k)
    S.cam(c, 'sang', min(max(X - 460, 1180), 2160), 1.0)
    S.treo(c, ca_phe=0)
    if k < 1:
        tt = dict(bc='lau_ca', nhin=-0.8, **di(T, 2.6))
    else:
        tt = dict(bc='lau_ca', nhin=-0.6, tay={-1: (150 + 22 * math.sin(T * 12), 10)})
    tay_ = S.nv(c, 'bao', X, tt)
    S.nv(c, 'sau', 2060, dict(bc='ngac_nhien', nhin=-0.8, tay={-1: (40, 30)}))
    h = tay_.get(-1); S.ra(c)
    if k < 1:
        hu.vet_toc_do(c, *S.S(X + 160, 900), *S.S(X + 40, 900), n=3, rong=50)
    elif h:
        hx, hy = S.S(*h)
        d3.tien_cuon(c, hx - 10, hy, 5000, s=0.6, L=3)
        hu.vet_toc_do(c, hx + 110, hy + 20, hx + 10, hy, n=3, rong=40)
        hu.icon(c, 'sao', hx - 50, hy - 70, 1.0)
    y = S.bb(c, 'Chú **trả con** đi!', 420, 220, 'bao', X)
    S.bb(c, 'Ờ… nè.', 840, y + 30, 'sau', 2060)
    hu.bong_thoai(c, '**Đắt hàng!**', 360, y + 170, (320, 900))


def a13(c):
    """Thanh rón rén gỡ bịch snack trên thanh treo, ăn lia lịa."""
    T, u = V['T'], V['u']
    S.cam(c, 'sang', lerp(1250, 1330, u), 1.4, 900)
    ho = () if u < 0.25 else ((3,) if u < 0.45 else (3, 5))
    S.treo(c, ho=ho, ca_phe=4)
    if u < 0.25:
        tt = dict(bc='lau_ca', nhin=lerp(-0.8, 0.8, (T * 1.5) % 1), tay={1: (lerp(20, 165, u / 0.25), 10)})
    else:
        tt = dict(bc='lau_ca', mo=0.5, tay={1: (150 - 25 * abs(math.sin(T * 9)), 20)})
    tay_ = S.nv(c, 'bao', 1560, tt)
    h = tay_.get(1)
    if h and u >= 0.25:
        d3.bich_snack(c, h[0] + 10, h[1] - 10, s=0.5, L=2.5, rach=True)
    S.ra(c)
    hu.tuong_thanh(c, 'ỌT ỌT', 220, 1100, 70, goc=-8)
    if u > 0.3:
        hu.tuong_thanh(c, 'RỘT RỘT', 820, 1020, 80, goc=10, t=T - 1.05)
        hu.icon(c, 'sao', 180, 820, 1.0, t=T - 1.1)


def a14(c):
    """12 GIỜ TRƯA: Má đi chợ về vô cửa, cam lia theo Má về phía quầy."""
    T, u = V['T'], V['u']
    k = muot(u)
    X, G = lerp(420, 1500, k), lerp(TUONG_SAN + 90, G_DUNG, min(1, k * 2.5))
    S.cam(c, 'trua', max(0, X - 420), 1.0)
    S.treo(c, ho=(3, 5), ca_phe=4)
    S.do_quay(c)
    S.ma(c, X, dict(bc='lau_ca', nhin=0.8, **di(T)), G=G)
    S.ra(c)
    hu.chu_dan(c, '12 GIỜ TRƯA')
    hu.bong_thoai(c, '(Thanh, ngoài khung PHẢI) **Hai lăm ngàn** nha Má!', 0, 440, (W + 10, 520), can='phai', size=34)


def a15(c):
    """chú Sáu chìa 25 ngàn (20k + 5k) bằng tay PHẢI về phía Má; Má đưa tay TRÁI ra nhận; Thanh nhào tới giành."""
    T, u = V['T'], V['u']
    S.cam(c, 'trua', 1720, 1.0)
    S.do_quay(c); S.treo(c, ho=(3, 5), ca_phe=4)
    chia = muot(u / 0.25)                       # Sáu chìa tiền ra
    nhan = muot((u - 0.3) / 0.2)                # Má đưa tay nhận
    xong = nhan > 0.95                          # tiền đã qua tay Má
    tay_s = S.nv(c, 'sau', 1950, dict(bc='vui', nhin=0.6,
                                       tay={1: ((lerp(30, 60, chia), lerp(40, 50, chia)) if not xong else (30, 40))}))
    tay_m = S.ma(c, 2330, dict(bc='lau_ca', nhin=-0.8, tay={-1: (lerp(25, 65, nhan), lerp(30, 50, nhan))}), gio=False)
    S.nv(c, 'bao', lerp(2660, 2560, nhan), dict(bc='ngac_nhien', nghieng=-14 * nhan, tay={-1: (lerp(30, 120, nhan), 10)}))
    if not xong and tay_s.get(1):
        d3.tien_xap(c, *tay_s[1], s=0.4, huong=1)
    elif xong and tay_m.get(-1):
        d3.tien_xap(c, *tay_m[-1], s=0.4, huong=-1)
    S.ra(c)
    if 0.3 < u < 0.6:
        hu.vet_toc_do(c, *S.S(2760, 900), *S.S(2620, 900), n=3, rong=40)
    if u > 0.45:
        hu.tuong_thanh(c, 'RỤP!', *S.S(2150, 860), 90, goc=8, t=T - 0.45 * 4.5)
    y = S.bb(c, 'Chị Tư, **trả nè**.', 300, 300, 'sau', 1950)
    S.bb(c, 'Tiền **của con** mà!', 780, y + 30, 'bao', 2560)


def a16(c):
    """Má giơ 2 vỏ bánh ngang NGỰC (tay nắm mép trên vỏ), Thanh cúi đầu."""
    T, u = V['T'], V['u']
    S.cam(c, 'trua', 2160, lerp(1.25, 1.4, u), 1000)
    S.do_quay(c)
    cui = muot(u / 0.2) * (1 - muot((u - 0.25) / 0.15))
    gio_len = muot((u - 0.3) / 0.15)
    tay_ = S.ma(c, 2420, dict(bc='lau_ca', nhin=0.8, nhun=0.10 * cui, dau_dx=0.03 * cui,
                               tay={1: (lerp(15, 75, gio_len), lerp(10, 60, gio_len))}), gio=False)
    gu = muot((u - 0.5) / 0.2)
    S.nv(c, 'bao', 2780, dict(bc='cui_dau' if gu > 0.5 else 'ngac_nhien', dau_dy=0.05 * gu, nghieng=10 * gu))
    h = tay_.get(1)
    if h and gio_len > 0.3:
        d3.bich_snack(c, h[0] - 18, h[1] + 32, s=0.45, L=3, rach=True, goc=-8)
        d3.bich_snack(c, h[0] + 20, h[1] + 36, s=0.45, L=3, rach=True, mau=0xFF3FA65A, goc=10)
    S.ra(c)
    if gu > 0.5:
        hx, hy = S.dau('bao', 2780)
        hu.icon(c, 'hon', hx, hy - 60 - 120 * (gu - 0.5), 1.6, t=T - 0.6 * 4.5)
    y = S.bb(c, 'Hai bịch bánh hồi sáng, **hai lăm ngàn**. **Huề!**', 540, 160, 'ma', 2420)
    S.bb(c, 'Thôi xong…', 780, y + 30, 'bao', 2780)


def tinh(fn, z1=1.05):
    """cảnh tĩnh: đẩy cam chậm (zoom 1 → z1) cho khung không đứng im."""
    def g(c):
        k = 1 + (z1 - 1) * V['u']
        c.save(); c.translate(W / 2, H * 0.47); c.scale(k, k); c.translate(-W / 2, -H * 0.47)
        fn(c); c.restore()
    return g


# (tên, bắt đầu, kết thúc, hàm vẽ) – mốc theo kịch bản bản 5
CANH = [
    ('01', 0.0, 1.5, a01), ('01b', 1.5, 2.5, tinh(S.k01b, 1.1)), ('02', 2.5, 6.0, tinh(S.k02)), ('03', 6.0, 9.5, a03),
    ('04', 9.5, 12.0, a04), ('05', 12.0, 15.0, a05), ('06', 15.0, 19.0, a06), ('07', 19.0, 20.5, tinh(S.k07, 1.1)),
    ('08', 20.5, 24.0, tinh(S.k08)), ('09', 24.0, 29.0, tinh(S.k09)), ('10', 29.0, 33.5, tinh(S.k10, 1.12)),
    ('11', 33.5, 38.5, a11), ('12', 38.5, 42.5, tinh(S.k12, 1.08)), ('13', 42.5, 46.0, a13), ('14', 46.0, 49.5, a14),
    ('14b', 49.5, 51.5, tinh(S.k14b, 1.1)), ('14c', 51.5, 53.0, tinh(S.k14c, 1.04)), ('15', 53.0, 57.5, a15),
    ('16', 57.5, 62.0, a16), ('17', 62.0, 64.5, tinh(S.k17, 1.1)), ('18', 64.5, 66.0, S.k18),
]
TONG = CANH[-1][2]
NHIP = {}       # tên cảnh -> list cửa sổ bong bóng (giây trong cảnh) + người nói


THOAI_DIR = os.path.join(GOC, 'am-thanh', 'thoai-03')
VAI = dict(thanh='bao', ma='ma', sau='sau')
from mo_mieng import tinh_mo  # noqa: E402
CAU = []        # (file, vai, độ dài, dãy mở miệng)
for f in sorted(os.listdir(THOAI_DIR)):
    if f.endswith('.wav'):
        y_, sr_ = sf.read(os.path.join(THOAI_DIR, f))
        CAU.append((f, VAI[f[3:-4]], len(y_) / sr_, tinh_mo(os.path.join(THOAI_DIR, f), FPS, bu=0.04)))
GIAN = [(0.0, 0.0)]   # mốc (t cũ, t mới) để dời nhạc/SFX theo cảnh đã giãn
DAT = []        # (t bắt đầu tuyệt đối, chỉ số câu)


def doi(t):
    xs, ys = zip(*GIAN)
    return float(np.interp(t, xs, ys, right=ys[-1] + t - xs[-1]))


def dem_bong():
    global CANH, TONG
    s = skia.Surface(W, H)
    k = 0; moi = []; t_moi = 0.0
    for ten, a, b, fn in CANH:
        V.update(mode='dem', rec=[], T=99.0, u=0.5, noi=None)
        fn(s.getCanvas())
        n = len(V['rec'])
        cau = list(range(k, min(k + n, len(CAU)))); k += n
        bd, t = [], 0.12
        for i in cau:
            bd.append(t); t += CAU[i][2] + 0.12
        d = max((b - a) * (0.75 if cau else 1.0), t + 0.1)      # cảnh có thoại: ôm theo câu, không ngắn hơn 75%
        win = [(bd[j], (bd[j + 1] if j + 1 < len(bd) else d - 0.05)) for j in range(len(bd))]
        NHIP[ten] = (win, [CAU[i][1] for i in cau])
        DAT.extend((t_moi + bd[j], i) for j, i in enumerate(cau))
        moi.append((ten, t_moi, t_moi + d, fn))
        t_moi += d; GIAN.append((b, t_moi))
    CANH = moi; TONG = CANH[-1][2]
    V['mode'] = 've'


def khung(c, t):
    c.clear(0xFFFFFFFF)
    for ten, a, b, fn in CANH:
        if a <= t < b or ten == CANH[-1][0]:
            T = t - a
            win, rec = NHIP[ten]
            noi, mo = None, 0.0
            for t0, i in DAT:
                f_, vai, dd, mm = CAU[i]
                if t0 <= t < t0 + dd:
                    noi, mo = vai, float(mm[min(len(mm) - 1, int((t - t0) * FPS))])
            V.update(T=T, u=T / (b - a), ten=ten, i=0, win=win, noi=noi, mo=mo)
            hu.T_MAC = T
            c.save(); fn(c); c.restore()
            return


# ------------------------------------------------------------------ âm thanh
R = np.random.default_rng(3)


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


def cua_sat(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR
    y = on(n, 700, 4500) * (0.5 + 0.5 * (np.sin(2 * np.pi * 22 * t) > 0)) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.15)
    return (y * 0.5).astype(np.float32)


def phet():
    n = int(0.22 * SR); return (on(n, 200, 1500) * env(n, 0.003, 0.05) * 0.8).astype(np.float32)


def ruoi(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    f = 230 + 25 * np.sin(2 * np.pi * 7 * t)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.03 * np.sin(np.pi * t / d)).astype(np.float32)


def loc_coc():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 820 * t) + 0.5 * np.sin(2 * np.pi * 1340 * t)) * env(n, 0.002, 0.025) * 0.45).astype(np.float32)


def xe_may(d=1.6, vol=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'lowpass', 300) * (0.4 + 0.6 * (np.sin(2 * np.pi * 9 * t) > 0.2))
    y += 0.4 * np.sin(2 * np.pi * 55 * t)
    return (y * vol * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.4)).astype(np.float32)


def khuc():
    n = int(0.15 * SR); return (on(n, 1500, 6000) * env(n, 0.001, 0.02) * 0.7).astype(np.float32)


def uc():
    n = int(0.3 * SR); t = np.arange(n) / SR
    f = 260 - 140 * t / 0.3
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.3) * 0.35).astype(np.float32)


def keng(vol=0.4):
    n = int(0.9 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2100, 1), (2100 * 2.76, 0.5), (2100 * 5.4, 0.25)))
    return (y * env(n, 0.001, 0.18) * vol).astype(np.float32)


def vut(d=0.25, vol=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 800, 5000) * np.sin(np.pi * t / d) ** 2 * vol).astype(np.float32)


def soat(d=0.35, vol=0.22):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 1500, 7000) * np.sin(np.pi * t / d) ** 2 * vol).astype(np.float32)


def but(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 2500, 8000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t))) * 0.07 * np.sin(np.pi * t / d)).astype(np.float32)


def bung(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    f = 90 + 60 * np.sin(2 * np.pi * 1.5 * t)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.35).astype(np.float32)


def rot_rot(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 2000, 9000) * (np.sin(2 * np.pi * 11 * t) > 0.3) * 0.2 * np.sin(np.pi * t / d)).astype(np.float32)


def scratch():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 1800 * np.exp(-t / 0.08) + 200
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + on(n, 500, 4000) * 0.3
    return (y * np.exp(-t / 0.15)).astype(np.float32)


def bum():
    n = int(0.7 * SR); t = np.arange(n) / SR
    f = 90 * np.exp(-t / 0.3) + 40
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.25) * 0.8 + on(n, 100, 800) * env(n, 0.001, 0.03) * 0.5).astype(np.float32)


def hon():
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 500 + 900 * t / 0.9
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.9) * 0.15).astype(np.float32)


def ding(f0=1500, vol=0.2):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f0 * t) + 0.4 * np.sin(2 * np.pi * f0 * 2 * t)) * env(n, 0.002, 0.12) * vol).astype(np.float32)


def pop(vol=0.25):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 300 + 900 * t / 0.12
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.04) * vol).astype(np.float32)


def buoc(vol=0.25):
    """tiếng bước dép trên gạch."""
    n = int(0.09 * SR); return (on(n, 150, 1200) * env(n, 0.002, 0.025) * vol).astype(np.float32)


def bam():
    """bấm máy tính: tít."""
    n = int(0.07 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) * env(n, 0.001, 0.02) * 0.12).astype(np.float32)


def chuoi(f, t0, t1, nhip):
    return [(t0 + i * nhip, f()) for i in range(int((t1 - t0) / nhip))]


# NHẠC NỀN (luật 01/12): 1–2 bài gốc, chạy liên tục, chỉ lên/xuống âm lượng – KHÔNG bao giờ im.
#   chinh = bài gốc vui chạy suốt phim; hoi = bài hồi hộp đè vào 2 đoạn căng.
#   mỗi bài: (file, giây trong bài ứng với t=0 của phim, [(t, mức)…] – mức nội suy tuyến tính)
BAI = dict(
    chinh=('Kevin MacLeod - If I Had a Chicken.mp3', 0.0, [
        (0, 1.0), (5.8, 1.0), (6.6, 0.55),            # mở đầu mạnh → Má dặn: nhẹ dưới thoại
        (15.0, 0.55), (15.6, 0.85), (18.8, 0.85),    # chú Sáu khui chai uống: lên
        (19.3, 0.35), (23.6, 0.35), (24.3, 0.0),     # quên bóp: lắng xuống (vẫn còn) → nhường hồi hộp
        (33.2, 0.0), (33.8, 1.0), (38.5, 1.0),       # "Đắt hàng!": mạnh
        (39.0, 0.6), (42.1, 0.6), (42.8, 0.0),       # → nhường hồi hộp (lén ăn bánh)
        (52.8, 0.0), (53.3, 1.0), (59.4, 1.0),       # giành tiền: mạnh
        (59.7, 0.35), (61.8, 0.5), (64.5, 0.9), (65.4, 0.9), (66.0, 0.0)]),  # "Huề!" chùng → end card
    hoi=('Biz Baz Studio - Apprehensive at Best.mp3', -23.8, [
        (0, 0.0), (23.7, 0.0), (24.4, 0.8), (33.1, 0.8), (33.7, 0.0),
        (42.2, 0.0), (42.8, 0.65), (49.3, 0.65), (49.6, 1.0), (52.9, 1.0), (53.4, 0.0)]),
)
NEN_NHAC = list(BAI)
SFX = [
    (0.05, cua_sat()), (1.5, phet()), (1.55, ruoi(0.9)),
    (11.0, loc_coc()), (11.25, loc_coc()), (11.5, loc_coc()), (11.75, loc_coc()),
    (12.0, xe_may(1.8)), (15.75, khuc()), (16.6, uc()), (17.1, uc()), (17.6, uc()),
    (19.0, scratch()), (19.35, phet()), (19.45, ruoi(1.0)), (20.5, pop()), (21.0, ding(900, 0.15)),
    (29.4, soat()), (30.3, soat()), (31.2, soat()), (32.1, soat()),
    (34.0, vut(0.4)), (35.2, vut()), (35.5, vut()), (37.4, keng()),
    (38.8, but(1.6)), (41.0, xe_may(1.5, 0.15)),
    (42.6, bung()), (43.6, soat(0.2, 0.15)), (44.0, rot_rot()), (45.2, rot_rot(0.6)),
    (46.0, pop(0.3)), (49.5, keng(0.2)), (49.7, pop()), (51.6, ding(1700, 0.2)),
    (53.0, xe_may(1.0, 0.2)), (54.3, vut(0.3)), (55.0, bum()),
    (58.8, soat(0.3, 0.25)), (59.5, bum()), (60.2, hon()),
    (62.6, loc_coc()), (62.85, loc_coc()), (63.3, ding(1300, 0.12)), (64.5, pop(0.35)),
    (6.4, soat(0.3, 0.2)), (6.9, soat(0.3, 0.2)), (7.4, soat(0.3, 0.2)),          # Má quẹt tiền lên hàng
    (18.1, uc()),                                                               # ực thêm nhịp cuối
] + chuoi(buoc, 8.0, 9.5, 0.3) + chuoi(buoc, 12.3, 14.3, 0.3) \
  + chuoi(lambda: buoc(0.3), 33.5, 35.0, 0.18) + chuoi(buoc, 46.0, 49.3, 0.3) \
  + chuoi(bam, 15.4, 18.6, 0.27)                                             # bước chân / bấm máy tính


def am_thanh(wav):
    N = int(TONG * SR) + SR
    nhac, sfx, thoai = (np.zeros(N, np.float32) for _ in range(3))

    def dat(buf, y, t0, vol=1.0):
        i = int(t0 * SR); y = y[:max(0, N - i)]; buf[i:i + len(y)] += y * vol
    tt = np.arange(N) / SR
    t_cu = np.interp(tt, [g[1] for g in GIAN], [g[0] for g in GIAN])      # thời gian mới → thời gian bài nhạc gốc
    for ten in NEN_NHAC:
        f, lech, kf = BAI[ten]
        y = doc(os.path.join(NHAC, f))
        rms = np.sqrt(np.mean(y[:int(30 * SR)] ** 2)) + 1e-9
        y = y * min(10 ** (-16 / 20) / rms, 0.98 / (np.max(np.abs(y)) + 1e-9))
        vi = (tt + lech) * SR                                  # bài nhạc chạy liên tục theo thời gian thật
        ok = (vi >= 0) & (vi < len(y) - 1)
        g = np.interp(t_cu, [k[0] for k in kf], [k[1] for k in kf]) * 0.55
        nhac[ok] += y[vi[ok].astype(int)] * g[ok]
    for t0, y in SFX:
        dat(sfx, y, doi(t0))
    for t0, i in DAT:
        dat(thoai, doc(os.path.join(THOAI_DIR, CAU[i][0])), t0)
    # nhạc hạ còn 45% khi có người nói (mượt 0.15s)
    co = (np.abs(thoai) > 0.02).astype(np.float32)
    k_ = int(0.15 * SR); co = np.convolve(co, np.ones(k_) / k_, 'same').clip(0, 1)
    mix = nhac * (1 - 0.55 * np.minimum(1, co * 3)) + sfx * 0.8 + thoai * 1.15
    mix = mix[:int(TONG * SR)]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    sf.write(wav, mix, SR)


# ------------------------------------------------------------------ xuất
def main():
    dem_bong()
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    if '--thu' in sys.argv:
        diem = []
        for ten, a, b, _ in CANH:
            diem += [a + (b - a) * k for k in ((0.2, 0.6, 0.95) if b - a > 3 else (0.5,))]
        tw, th, cot = 216, 384, 10
        t2 = skia.Surface(tw * cot, th * math.ceil(len(diem) / cot)); c2 = t2.getCanvas(); c2.clear(0xFFFFFFFF)
        f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 18)
        for i, t in enumerate(diem):
            khung(s.getCanvas(), t)
            x, y = (i % cot) * tw, (i // cot) * th
            c2.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH(x, y, tw, th), S.LOC)
            c2.drawString(f'{t:.1f}s', x + 6, y + 22, f, to(0xFFD8352B))
        out = os.path.join(DIR, 'ban-mo-hang-thu.png'); t2.makeImageSnapshot().save(out, skia.kPNG); print(out)
        return
    wav = os.path.join(DIR, 'ban-mo-hang-giong.wav'); am_thanh(wav)
    out = os.path.join(DIR, 'ban-mo-hang-giong.mp4')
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
