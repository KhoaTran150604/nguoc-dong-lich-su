"""Tập 05 – "Mười con khô" – dựng phim (nhạc nền + SFX + thoại).  CÁCH DỰNG MỚI: toàn cảnh rộng + cam lia/zoom theo người.
    python muoi_con_kho.py --thu   → muoi-con-kho-thu.png (2–3 khung mỗi cảnh, duyệt nhanh)
    python muoi_con_kho.py --tho   → muoi-con-kho-tho.mp4 (giọng TẠM VieNeu am-thanh/thoai-05-tam/)
    python muoi_con_kho.py         → muoi-con-kho.mp4 (giọng thật am-thanh/thoai-05/, thiếu thì lấy bản tạm)

Hình: storyboard/sb_tap05.py (toàn cảnh nen/truoc_tiem_rong.py, đạo cụ ui/tap05.py).
Cảnh tự giãn theo độ dài câu thoại (khuôn video/muoi_ba_bac.py). Nhạc: Silly Snickerdoodle (vui) + Stealth (rình rập)."""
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
import sb_tap05 as S  # noqa: E402
from nhan_vat import to, net, oval, ve_nv  # noqa: E402
import hieu_ung as hu  # noqa: E402
from mo_mieng import tinh_mo  # noqa: E402

T5, TR = S.T5, S.TR
W, H, FPS, SR = 1080, 1920, 24, 44100
NHAC = os.path.join(GOC, 'am-thanh', 'nhac', 'audio-library')
THO = '--tho' in sys.argv


def muot(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def di(T, toc=1.8, bien=0.7):
    p = math.sin(T * 2 * math.pi * toc)
    return dict(chan={-1: max(0, p) * bien, 1: max(0, -p) * bien}, nhun=-0.012 * abs(p))


def di_toi(T, t0, t1, a, b):
    """vị trí đi từ a → b trong [t0, t1] (đều, đầu/cuối êm) + cờ đang đi."""
    k = (T - t0) / max(1e-6, t1 - t0)
    return lerp(a, b, muot(k) * 0.3 + max(0, min(1, k)) * 0.7), t0 <= T < t1


# ------------------------------------------------------------------ nhân vật sống + bong bóng theo câu
V = dict(T=0.0, u=0.0, mode='ve', rec=0, i=0, win=[], noi=None, mo=0.0)
VAI = dict(thanh='bao', ma='ma', di_bay='di_nam')
_nv_goc, _bt_goc = S.nv, hu.bong_thoai
_tt_goc = hu.tuong_thanh


def nv_dong(c, ma, X, G, tt=None, non=False, sau=False, bong=True):
    tt = dict(tt or {})
    T = V['T']; lech = (X * 0.0073) % 1
    tt.setdefault('chop', 1 if ((T + lech * 2.3) % 3.1) < 0.11 else 0)
    tt['nhun'] = tt.get('nhun', 0.0) + 0.008 * math.sin(T * 2 * math.pi / 1.8 + lech * 6)
    if V['noi'] == ma:
        tt['mo'] = V['mo']
    return _nv_goc(c, ma, X, G, tt, non, sau, bong)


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


S.nv = nv_dong
bb = bt_dong
tt_ = lambda c, s, x, y, t, **k: _tt_goc(c, s, x, y, t=t, **k)  # noqa: E731


def lac(c, T, t0, d=0.35, bien=8):
    if t0 <= T < t0 + d:
        c.translate(bien * math.sin((T - t0) * 60) * (1 - (T - t0) / d), 0)


def so_nay(c, n, x, y, size, t, col=0xFFFFD43B):
    k = hu.nay(t, 0.18)
    c.save(); c.translate(x, y); c.scale(k, k); T5.so_dem(c, n, 0, 0, size, col); c.restore()


def keo_moc_neu(c, co):
    if co:
        S.keo_moc(c)


# ------------------------------------------------------------------ cảnh
def a01(c):
    """Hook: cận nong từ trên, ngón Má đếm 7 → 10, số nảy; cam đẩy nhẹ."""
    T = V['T']
    c.save(); k = lerp(1.0, 1.06, V['u']); c.translate(540, 1000); c.scale(k, k); c.translate(-540, -1000)
    o = S.can_nong(c, S.O_DU)
    j = min(9, 6 + int(T / 0.38))                     # ô đang chỉ
    tj = 6 + T / 0.38 - j
    x, y = o[j]
    xa, ya = o[max(6, j - 1)]
    kk = muot(min(1, (6 + T / 0.38 - (j)) * 2.5)) if j > 6 else 1
    hx, hy = lerp(xa, x, kk), lerp(ya, y, kk)
    T5.tay_vao(c, 1000, 1960, hx + 20, hy + 100 - 18 * math.sin(min(1, tj) * math.pi), w=64, ao=0xFFA65A4C, L=6)
    c.restore()
    so_nay(c, j + 1, hx + 110, hy - 40, 150, (6 + T / 0.38 - j) * 0.38)
    bb(c, '…chín, **mười**! **Mất một con** là tháng này **khỏi tiền tiêu vặt**!', 540, 330, (540, 760), size=40, rong=900)


def a02(c):
    """Trung: Má chống nạnh dặn, Thanh gật lia lịa; Mực dưới gầm ghế nhỏ dãi."""
    T = V['T']
    S.cam(c, cx=900, cy=1150, z=lerp(1.6, 1.45, muot(T / 0.8)))
    S.nong(c)
    T5.muc_ngoi(c, S.NONG[0] - 4, S.NONG[1] - 2, 0.45, L=3.5, nuoc_mieng=(T % 1.2) < 0.9)
    S.nv(c, 'ma', 740, 1400, dict(tay_kieu='chong_nanh', bc='gian', nhin=0.4))
    gat = 0.012 * abs(math.sin(T * 9)) if T < 2.2 else 0
    t = S.nv(c, 'bao', 1130, 1420, dict(bc='so', nhin=-0.5, dau_dy=gat))
    S.ra(c)
    bb(c, '**Dạ con biết rồi Má!**', 760, 430, S.S(*t['cam']), size=42, rong=600)


def a03(c):
    """Má lên xe đậu sẵn, ngồi dậm chân đuổi; Mực cụp tai chạy ra trái."""
    T = V['T']
    S.cam(c, cx=lerp(1000, 1080, muot(T / 1.0)), cy=1150, z=1.35)
    S.nong(c)
    seat = S.xe(c)
    dam = T > 0.4 and (T % 0.5) < 0.18
    m = S.ma_chay_xe(c, seat, 1, dict(bc='gian', tay={-1: (120, 20), 1: (58, 18)}, chan={-1: 0.6 if dam else 0.15, 1: 0.25},
                                        nhin=-0.6))
    if T < 0.5:
        T5.muc_ngoi(c, S.NONG[0] - 4, S.NONG[1] - 2, 0.45, L=3.5)
    else:
        x = lerp(S.NONG[0] - 60, 300, muot((T - 0.5) / 1.4))
        T5.muc_ngang(c, x, 1500, 0.8, huong=-1, pha=T * 3, chay=True)
    S.nv(c, 'bao', 1010, 1380, dict(bc='so', nhin=0.4))
    S.ra(c)
    bb(c, '[la] **Mực! Đi chỗ khác!**', 620, 420, S.S(*m['dau']), size=44, rong=640)
    if 0.4 < T < 1.6:
        tt_(c, 'DẬM!', 820, 1560, T - 0.4, size=80, goc=-8)


def a04(c):
    """Rộng, cam lia PHẢI theo xe: Má dặn rồi nổ máy chạy ra khỏi khung phải."""
    T, u = V['T'], V['u']
    k = muot((u - 0.72) / 0.28)
    xx = lerp(1520, 2500, k)
    S.cam(c, cx=lerp(1080, 1300, muot(u / 0.6)) + 120 * k, cy=960, z=1.0)
    S.nong(c)
    c.save()
    if k > 0:
        c.translate(0, -2 * abs(math.sin(T * 25)))
    seat = S.xe(c, x=xx)
    m = S.ma_chay_xe(c, seat, 1, dict(bc='thuong', nhin=0.5))
    c.restore()
    S.nv(c, 'bao', 1060, 1400, dict(bc='vui', nhin=0.7, tay={1: (150, 20)} if k > 0.2 else {}))
    S.ra(c)
    bb(c, 'Mai **mối lấy mười con nguyên con** đó. **Mười phút** Má về!', 540, 420, S.S(*m['dau']), size=40, rong=900)
    if 0 < k < 0.6:
        tt_(c, 'BRỪM', 860, 1560, (u - 0.72) * 6, size=70, goc=6)


def a05(c):
    """RỘNG CỐ ĐỊNH dàn chiều sâu: dì Bảy đi vô tiệm, Thanh chạy vô theo (quay lưng); Mực rón rén vô từ mép phải."""
    T, u = V['T'], V['u']
    S.cam(c, cx=760, cy=960, z=1.0)
    S.keo_moc(c)
    xd, dd = di_toi(T, 0.0, 1.6, 60, 330)
    d = S.nv(c, 'di_nam', xd, S.G_TRONG, dict(tay={1: (160, 20)} if not dd else {}, **(di(T) if dd else {})), sau=True)
    tc = 0.3 + 0.55 * u                                   # Thanh chạy vô sau câu gọi
    if T < tc:
        t = S.nv(c, 'bao', 1060, 1400, dict(bc='vui', nhin=-0.6))
    else:
        k = muot((T - tc) / 0.9)
        xt = lerp(1060, 470, k); gt = lerp(1400, S.G_TRONG + 6, k)
        t = S.nv(c, 'bao', xt, gt, dict(tay={-1: (150, 20)} if k >= 1 else {}, **(di(T, 2.6) if k < 1 else {})),
                 sau=k > 0.15)
    S.nong(c)
    if u > 0.45:
        xm = lerp(1330, 1180, muot((u - 0.45) / 0.55))
        T5.muc_ngang(c, xm, 1505, 0.85, huong=-1, pha=T * 1.2, ron=True, nuoc_mieng=True)
    S.ra(c)
    bb(c, 'Thanh ơi, bán chai **nước mắm** coi!', 470, 330, S.S(*d['dau']), size=40, rong=720)
    bb(c, 'Dạ **có liền**!', 760, 560, S.S(*t['dau']), size=40, rong=420)


def a06(c):
    """Thanh nói giá – ĐÚNG LÚC ĐÓ Mực chồm ngoạm 1 con, chạy biến ra phải. PHỐC!"""
    T = V['T']
    lac(c, T, 0.6)
    S.cam(c, cx=760, cy=960, z=1.0)
    S.keo_moc(c)
    d = S.nv(c, 'di_nam', 330, S.G_TRONG, dict(tay={1: (80, 30)}), sau=True)
    t = S.nv(c, 'bao', 450, S.G_TRONG + 6, dict(tay={-1: (80, 30)}), sau=True)
    T5.chai_nuoc_mam(c, 390, S.G_TRONG - 170, 0.6)
    lay = T > 0.65
    c.save()
    if 0.6 < T < 1.0:
        c.translate(4 * math.sin(T * 70), 0)
    y = S.nong(c, S.O_MAT if lay else S.O_DU)
    c.restore()
    if T < 0.45:
        T5.muc_ngang(c, 1180, 1505, 0.85, huong=-1, pha=0.2, ron=True, nuoc_mieng=True)
    elif T < 0.75:
        k = (T - 0.45) / 0.3
        T5.muc_ngang(c, lerp(1180, 1050, k), 1505 - 110 * math.sin(k * math.pi), 0.85, huong=-1, pha=0.25, chay=True,
                     ngam='nguyen' if k > 0.7 else None)
    else:
        k = muot((T - 0.75) / 1.1)
        T5.muc_ngang(c, lerp(1050, 1500, k), 1505, 0.85, huong=1, pha=T * 3.5, chay=True, ngam='nguyen')
    S.ra(c)
    bb(c, '**Ba lăm ngàn** nghen dì Bảy!', 520, 330, S.S(*t['dau']), size=40, rong=640)
    if T > 0.6:
        tt_(c, 'PHỐC!', 560, 1250, T - 0.6, size=110, goc=-8)
        if T < 1.2:
            hu.vach_rung(c, *S.S(S.NONG[0], y - 10), r=90)
    if 0.8 < T < 1.6:
        hu.vet_toc_do(c, 700, 1430, 400, 1430)


def a07(c):
    """Trung: dì Bảy đi ra (trái), Thanh ra quẹt mồ hôi, liếc nong… khựng (!)."""
    T = V['T']
    S.cam(c, cx=860, cy=1150, z=1.45)
    xd, dd = di_toi(T, 0.0, 1.2, 420, 80)
    S.nv(c, 'di_nam', xd, S.G_TRONG + 40, dict(bc='vui', nhin=-0.5, **(di(T) if dd else {})))
    S.nong(c, S.O_MAT)
    xt, dt_ = di_toi(T, 0.0, 1.0, 560, 700)
    khung_ = T > 1.5
    t = S.nv(c, 'bao', xt, 1360, dict(bc='ngac_nhien' if khung_ else 'vui', nhin=0.6 if T > 1.1 else -0.3,
                                       tay={-1: (150, 60)} if 0.9 < T < 1.5 else {}, **(di(T) if dt_ else {})))
    S.ra(c)
    if T > 1.5:
        hu.icon(c, '!', *S.S(t['dau'][0] + 10, t['dau'][1] - 40), 1.3, t=T - 1.5)
    elif T > 0.9:
        hu.icon(c, 'mo_hoi', *S.S(t['dau'][0] + 60, t['dau'][1] + 30), 1.1, t=T - 0.9)


def a08(c):
    """Cận nong: ngón Thanh đếm 7, 8, 9 – khựng ở ô trống."""
    T = V['T']
    lac(c, T, 2.4, 0.4, 10)
    o = S.can_nong(c, S.O_MAT)
    seq = [5, 6, 7, 9]
    j = min(len(seq) - 1, int(T / 0.5))
    x, y = o[seq[j]]
    T5.tay_vao(c, -40, 1960, x - 10, y + 100 - 15 * math.sin(min(1, T / 0.5 - j) * math.pi), w=62, L=6)
    so_nay(c, (6, 7, 8, 9)[j], x - 120, y - 60, 140, T - j * 0.5)
    if T > 2.0:
        ex, ey = o[8]
        c.drawPath(oval(ex, ey, 62, 92), net(8, 0xFFD8352B))
    bb(c, '…bảy, tám, **chín**?', 540, 300, (x - 40, y - 160), size=44, rong=600)
    bb(c, '[thì thầm] **Chết rồi!**', 540, 1700, (x - 20, y + 220), size=48, rong=620)


def a09(c):
    """Rộng, cam theo người: Thanh chạy vô giật kéo trên móc, chạy ra lại nong."""
    T = V['T']
    if T < 0.8:
        k = muot(T / 0.8); xt, gt = lerp(760, 610, k), lerp(1380, S.G_TRONG + 6, k)
    elif T < 1.2:
        xt, gt = 610, S.G_TRONG + 6
    else:
        k = muot((T - 1.2) / 0.8); xt, gt = lerp(610, 800, k), lerp(S.G_TRONG + 6, 1390, k)
    S.cam(c, cx=xt + 90, cy=1000, z=1.2)
    co_keo = T < 1.0
    keo_moc_neu(c, co_keo)
    dang = T < 0.8 or T > 1.2
    t = S.nv(c, 'bao', xt, gt, dict(bc='so', tay={1: (165, 10)} if 0.8 <= T < 1.3 else {}, nhin=0.3,
                                     **(di(T, 2.8) if dang else {})), sau=T < 1.1)
    if not co_keo:
        hx, hy = t[1]
        T5.keo(c, hx + 4, hy - 10, 0.5, goc=-80)
    S.nong(c, S.O_MAT)
    S.ra(c)
    if 0.95 < T < 1.6:
        tt_(c, 'GIẬT!', 700, 700, T - 0.95, size=70, goc=-6)


def a10(c):
    """Cận: kéo cắt con to nhất tại ô của nó – XOẸT."""
    T = V['T']
    cat = T > 1.2
    o = S.can_nong(c, S.O_CAT if cat else S.O_DU[:8] + [None, 'nguyen'])
    x, y = o[2]
    if cat:                                            # nửa đuôi nằm lệch xuống chút (vừa cắt)
        T5.kho_ca(c, x + 4, y + 14, 470 / 420 * 0.82 * S.CO[2], 'duoi', goc=-2, L=3.75)
    mo = 0.55 if T < 0.9 else max(0.0, 0.55 - (T - 0.9) / 0.3 * 0.55)
    kx = lerp(x + 260, x - 10, muot(T / 0.8))
    T5.keo(c, kx, y + 6, 1.5, goc=180, mo=mo)
    T5.tay_vao(c, 1120, 700, kx + 150, y + 40, w=62, L=6)
    T5.tay_vao(c, -60, 520, x - 160, y - 80, w=62, L=6)
    if T > 1.15:
        tt_(c, 'XOẸT!', 760, 360, T - 1.15, size=120, goc=-10)


def a11(c):
    """Cận: nửa đuôi dời qua ô trống; tiếng xe Wave xa → tay xếp lẹ hơn."""
    T = V['T']
    o = S.can_nong(c, S.O_CAT[:2] + ['dau'] + S.O_CAT[3:])
    a, b = o[2], o[8]
    k = muot(T / 1.1)
    px, py = lerp(a[0] + 4, b[0], k), lerp(a[1] + 14, b[1], k) - 60 * math.sin(k * math.pi)
    T5.kho_ca(c, px, py, 470 / 420 * 0.82 * S.CO[2], 'duoi', goc=lerp(-2, 3, k), L=3.75)
    T5.tay_vao(c, 1120, 1960, px + 40, py + 70, w=62, L=6)
    if T > 1.3:                                        # kéo giãn lẹ cho đều + đếm thầm
        for i in range(10):
            if T > 1.3 + i * 0.12:
                so_nay(c, i + 1, o[i][0], o[i][1] + 150 if i >= 5 else o[i][1] - 120, 52, T - 1.3 - i * 0.12, 0xFFFFFFFF)
    if T > 1.0:
        tt_(c, 'BRỪM… (xa)', 760, 320, T - 1.0, size=66, goc=6, col=0xFFFFFFFF)


def a12(c):
    """Rộng: Thanh đặt cây kéo cán đỏ lên ghế nhựa, phủi tay."""
    T = V['T']
    S.cam(c, cx=900, cy=1000, z=lerp(1.15, 1.1, V['u']))
    dat = T > 0.6
    S.nong(c, S.O_XEP, keo_tren_ghe=dat)
    t = S.nv(c, 'bao', 960, 1400, dict(bc='vui', nhin=0.5, tay={1: (lerp(60, 30, muot(T / 0.6)), 10)}))
    if not dat:
        hx, hy = t[1]
        T5.keo(c, hx + 4, hy, 0.55, goc=-12)
    S.ra(c)


def a13(c):
    """Cận mặt Thanh nền phẳng: cười gian, vuốt chỏm tóc."""
    T = V['T']
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xFFF2D27A))
    k = lerp(1.0, 1.04, V['u'])
    c.save(); c.translate(540, 1200); c.scale(k, k); c.translate(-540, -1200)
    ve_nv(c, 'bao', 540, 2350, scale=2.6, L=7, tt=dict(bc='vui', nhin=0.3, tay_kieu='gai_gay', cam_dt=False,
                                                         mo=V['mo'] if V['noi'] == 'bao' else 0,
                                                         nghieng=3 * math.sin(T * 3)))
    c.restore()
    if T > 0.3:
        hu.icon(c, 'sao', 820, 520, 1.3, t=T - 0.3)
    bb(c, 'Mười. **Chuyện nhỏ!**', 540, 300, (540, 560), size=52, rong=640)


def a14(c):
    """Rộng, cam lia TRÁI đón xe Má vô từ phải; Má xuống xe."""
    T = V['T']
    k = muot(T / 1.4)
    xx = lerp(2450, 1420, k)
    S.cam(c, cx=lerp(1500, 1150, muot(T / 1.8)), cy=960, z=1.0)
    S.nong(c, S.O_XEP, keo_tren_ghe=True)
    if T < 1.6:
        seat = S.xe(c, x=xx, gao=False, huong=-1)
        S.ma_chay_xe(c, seat, -1, dict(bc='thuong', nhin=-0.5))
    else:
        S.xe(c, x=1420, gao=False, huong=-1)
        xm, dm = di_toi(T, 1.6, 2.4, 1330, 1200)
        S.nv(c, 'ma', xm, 1440, dict(bc='thuong', nhin=-0.6, tay_kieu='buong', **(di(T) if dm else {})), non=True)
    S.nv(c, 'bao', 780, 1390, dict(bc='vui', nhin=0.5, tay={1: (150, 20)} if T > 1.2 else {}))
    S.ra(c)
    if 1.3 < T < 2.0:
        tt_(c, 'KÉT', 900, 1660, T - 1.3, size=70, goc=-6)


def a15(c):
    """Cận nong: ngón Má đếm 8, 9, 10 – DỪNG ở vết cắt thẳng băng."""
    T = V['T']
    o = S.can_nong(c, S.O_XEP)
    seq = [6, 7, 8]
    j = min(2, int(T / 0.45))
    x, y = o[seq[j]]
    dung = T > 1.4
    if dung:
        x, y = o[8][0] + 10, o[8][1] - 60
    T5.tay_vao(c, 1000, 1960, x + 10, y + 70, w=64, ao=0xFFA65A4C, L=6)
    for i, n in enumerate((8, 9, 10)):
        if T > i * 0.45:
            so_nay(c, n, o[seq[i]][0], o[seq[i]][1] + 170, 72, T - i * 0.45)
    if dung:
        tt = T - 1.4
        a_ = min(1, tt / 0.3)
        c.drawLine(o[8][0] - 70 * a_, o[8][1] - 60, o[8][0] + 70 * a_, o[8][1] - 60, net(10, 0xFFD8352B))
        c.drawLine(o[2][0] - 70 * a_, o[2][1] + 60, o[2][0] + 70 * a_, o[2][1] + 60, net(10, 0xFFD8352B))
        hu.icon(c, '?', 860, 760, 1.4, t=tt)
    bb(c, '…tám, chín, mười. Ờ, đủ. **Ủa?** Khô gì mà **đứt ngang thẳng băng** dị?', 540, 300, (x, y - 100),
       size=40, rong=900)


def a16(c):
    """Trung: Thanh gãi đầu nói xạo; mắt trượt qua cây kéo mà không thấy."""
    T = V['T']
    S.cam(c, cx=960, cy=1150, z=lerp(1.45, 1.55, V['u']))
    S.nong(c, S.O_XEP, keo_tren_ghe=True)
    S.nv(c, 'ma', 800, 1400, dict(bc='lau_ca', nhin=0.6, tay_kieu='chong_nanh'), non=True)
    nhin = lerp(-0.9, 0.4, muot((T % 2.6) / 1.3)) if (T % 2.6) < 1.3 else lerp(0.4, -0.9, muot((T % 2.6 - 1.3) / 1.3))
    t = S.nv(c, 'bao', 1180, 1410, dict(bc='so', nhin=nhin, tay_kieu='gai_gay'))
    S.ra(c)
    hu.icon(c, 'mo_hoi', *S.S(t['dau'][0] + 70, t['dau'][1] + 40), 1.2)
    bb(c, 'Dạ… **nắng gắt** quá… khô nó **nứt** ra hai đó Má.', 540, 330, S.S(*t['dau']), size=40, rong=860)


def a17(c):
    """Má cúi nhặt cây kéo trên ghế, giơ ngang mặt Thanh, lườm nửa mi; cam đẩy vào."""
    T = V['T']
    S.cam(c, cx=980, cy=lerp(1100, 1040, muot(T / 1.5)), z=lerp(1.45, 1.9, muot((T - 0.6) / 1.0)))
    cam_keo = T > 0.7
    S.nong(c, S.O_XEP, keo_tren_ghe=not cam_keo)
    xm, dm = di_toi(T, 0.0, 0.6, 800, 880)
    giot = muot((T - 0.7) / 0.5)
    m = S.nv(c, 'ma', xm, 1400, dict(bc='lau_ca', nhin=0.7, tay={1: (lerp(20, 150, giot), lerp(0, 30, giot))},
                                       nghieng=4 * (1 - giot) if T > 0.4 else 0, **(di(T) if dm else {})), non=True)
    if cam_keo:
        hx, hy = m[1]
        T5.keo(c, hx + 6, hy - 4, lerp(0.55, 0.75, giot), goc=lerp(-12, -60, giot))
    S.nv(c, 'bao', 1120, 1410, dict(bc='so', nhin=-0.6))
    S.ra(c)
    if T > 1.2:
        hu.icon(c, 'gan', *S.S(m['dau'][0] + 60, m['dau'][1] + 20), 1.1, t=T - 1.2)
    bb(c, '**Trời đất quỷ thần ơi.** Nắng gắt… mà nắng **xài kéo** hả con?', 540, 300, S.S(*m['dau']), size=40, rong=900)


def a18(c):
    """Mực lon ton từ phải vô ngậm khô gặm dở, thả dưới chân Má, ngồi vẫy đuôi."""
    T = V['T']
    S.cam(c, cx=lerp(1150, 1060, muot(T / 1.5)), cy=1100, z=1.3)
    S.nong(c, S.O_XEP)
    m = S.nv(c, 'ma', 860, 1400, dict(bc='ngac_nhien' if T > 1.3 else 'lau_ca', nhin=0.6, tay={1: (60, 20)}), non=True)
    hx, hy = m[1]
    T5.keo(c, hx, hy, 0.55, goc=-80)
    S.nv(c, 'bao', 1110, 1400, dict(bc='so', nhin=0.4))
    if T < 1.2:
        xm = lerp(1500, 1000, muot(T / 1.2))
        T5.muc_ngang(c, xm, 1480, 0.8, huong=-1, pha=T * 2.4, ngam='gam')
    else:
        T5.kho_ca(c, 960, 1470, 0.32, 'gam', goc=80, L=3)
        T5.muc_ngoi(c, 1020, 1480, 0.48, L=3.5, nuoc_mieng=False)
        if (T * 4) % 1 < 0.5:                         # vẫy đuôi (mảng đuôi phụ)
            c.drawPath(oval(1020 + 60, 1480 - 14, 26, 9), to(0xFF2E2826))
    S.ra(c)
    if 1.2 < T < 2.0:
        tt_(c, 'BỘP', 760, 1700, T - 1.2, size=60, goc=-4)
    bb(c, 'Còn con này… **nắng tha** đi hả?', 540, 330, S.S(*m['dau']), size=42, rong=760)


def _moc(j, mac):
    w = V['win']
    return w[j][0] if len(w) > j else mac


def a19(c):
    """MỘT CẢNH LIỀN (không cắt): Má thả hai nửa cho Mực → Mực ăn tại chỗ → "Má ơiii…" → Má đội nón lá của mình lên đầu
    Thanh rồi đi vô tiệm; Thanh ngồi phịch xuống ghế canh nong; Mực ngậm con khô gặm dở lon ton ra bóng dù nằm gặm
    (cam lia phải + lùi rộng theo Mực) → "Mày dám hông?" · "Ư…"."""
    T = V['T']
    t_tha = _moc(1, 3.5) - 0.7                      # thả cuối câu "Cho Mực luôn"
    B = _moc(3, 12.0) - GAP_SAU                     # bắt đầu đoạn không thoại
    tha = muot((T - t_tha) / 0.6)
    kb = muot((T - B) / 2.8)                         # cam lia
    S.cam(c, cx=lerp(980, 1250, kb), cy=lerp(1120, 960, kb), z=lerp(1.45, 1.0, kb))
    S.nong(c, ['nguyen', 'nguyen', None] + ['nguyen'] * 5 + [None, 'nguyen'])
    MX, MG = 1000, 1500
    # --- Má
    k_non = muot((T - B) / 0.8)
    xm, dm = di_toi(T, B + 1.0, B + 3.0, 860, 260)
    m = S.nv(c, 'ma', xm, 1400, dict(bc='vui', nhin=0.5 if T < B + 1.0 else -0.6,
                                      tay={1: (lerp(60, 20, tha) if T < B else lerp(20, 160, k_non) if T < B + 0.9 else 30, 30)},
                                      **(di(T) if dm else {})), non=T < B)
    hx, hy = m[1]
    T5.keo(c, m[-1][0], m[-1][1], 0.5, goc=-80)                       # kéo vẫn trong tay trái Má
    # --- hai nửa khô bay từ tay Má xuống chỗ Mực, rồi Mực ăn hết dần (trong câu 16)
    an = muot((T - (t_tha + 0.8)) / max(0.5, _moc(2, 7.0) - t_tha - 1.0))
    if tha < 1:
        for dx, kieu, g in ((10, 'dau', 20), (40, 'duoi', -30)):
            px, py = lerp(hx + dx, MX - 40 + dx * 2, tha), lerp(hy + 20, MG - 10, tha) - 120 * math.sin(tha * math.pi)
            T5.kho_ca(c, px, py, 0.30, kieu, goc=g + 300 * tha, L=3)
    elif an < 1:
        c.save(); c.translate(MX - 30, MG - 6); c.scale(1 - an * 0.8, 1 - an * 0.8)
        T5.kho_ca(c, -12, 0, 0.30, 'dau', goc=70, L=3); T5.kho_ca(c, 40, 4, 0.30, 'duoi', goc=-60, L=3)
        c.restore()
    # --- Mực: ngồi (con khô gặm dở nằm sẵn dưới đất) → ăn → ngậm khô ra bóng dù → nằm gặm
    if T < B + 0.6:
        T5.kho_ca(c, MX - 90, MG - 15, 0.32, 'gam', goc=80, L=3)
        nay = -14 * abs(math.sin(T * 8)) if tha >= 1 and an < 1 else 0
        T5.muc_ngoi(c, MX, MG + nay, 0.48, L=3.5, nuoc_mieng=tha < 1)
    elif T < B + 2.6:
        k = muot((T - B - 0.6) / 2.0)
        T5.muc_ngang(c, lerp(MX - 40, 1500, k), lerp(MG, 1450, k), 0.75, huong=1, pha=T * 2.4, ngam='gam')
    else:
        c.save()
        if (T % 0.6) < 0.3:
            c.translate(0, 3)
        T5.muc_nam(c, 1500, 1450, 0.75, gam=True, huong=-1)
        c.restore()
    # --- Thanh: đứng há hốc → với tay → được đội nón → ngồi phịch xuống ghế nhựa
    ngoi = T > B + 1.2
    if not ngoi:
        vo = T > _moc(2, 7.0) - 0.2
        xt = lerp(1170, 1110, muot((T - B - 0.8) / 0.4))
        t = S.nv(c, 'bao', xt, 1410, dict(bc='khoc_nen' if vo else 'ngac_nhien', nhin=-0.7,
                                           tay={-1: (110 if vo and T < B else 30, 10)}), non=T > B + 0.8)
        if B <= T <= B + 0.8:                                          # nón lá bay từ đầu Má sang đầu Thanh
            from tap02 import non_la
            Tm = S.NV['ma']['T'] * m['s']
            non_la(c, lerp(xm, xt, k_non), lerp(1400, 1410, k_non) - 80 * math.sin(k_non * math.pi),
                   S.NV['ma']['T'], S.NV['ma']['dau'], m['s'], L=S.L_NV)
    else:
        t = S.nv(c, 'bao', S.GHE[0], S.GHE[1] - 86 + (6 if T < B + 1.4 else 0),
                 dict(ngoi=True, bc='gian' if T > _moc(3, 12) - 0.3 else 'buon', nhin=0.8 if T > B + 2.6 else 0.3), non=True)
    S.ra(c)
    if tha >= 1 and T < B and an < 1 and (T * 3) % 1 < 0.5:
        tt_(c, 'nhai nhai', 700, 1650, (T * 3) % 1, size=48, goc=-6)
    if B + 1.2 < T < B + 1.9:
        tt_(c, 'PHỊCH', 560, 1650, T - B - 1.2, size=64, goc=6)
    if T > B + 2.6:
        hu.icon(c, 'mo_hoi', *S.S(t['dau'][0] + 70, t['dau'][1] + 40), 1.2)
    bb(c, 'Mối lấy nguyên con, con này **cắt hai** rồi ai lấy? [cười] **Cho Mực luôn.**', 540, 270, S.S(*m['dau']), size=36, rong=900)
    bb(c, 'Một con Mực ăn, một con con cắt. **Hai con, hai tháng** nghen.', 540, 520, S.S(*m['dau']), size=36, rong=900)
    bb(c, '**Má ơiii…**', 820, 1700, S.S(*t['cam']), size=44, rong=420)
    bb(c, '[thì thầm] **Mày dám hông?**', 520, 420, S.S(*t['dau']), size=44, rong=640)
    t_u = _moc(3, 12) + 1.6
    if T > t_u:
        _bt_goc(c, 'Ư…', 900, 820, S.S(1430, 1400), size=44, rong=200, t=T - t_u)


def a_end(c):
    hu.end_card(c, t=V['T'])


# (tên, bắt đầu, kết thúc, hàm vẽ) – mốc GỐC; tự giãn theo thoại
CANH = [
    ('01', 0.0, 3.0, a01), ('02', 3.0, 5.0, a02), ('03', 5.0, 7.2, a03), ('04', 7.2, 10.6, a04),
    ('05', 10.6, 14.0, a05), ('06', 14.0, 16.4, a06), ('07', 16.4, 18.6, a07), ('08', 18.6, 22.0, a08),
    ('09', 22.0, 24.2, a09), ('10', 24.2, 26.6, a10), ('11', 26.6, 29.6, a11), ('12', 29.6, 31.0, a12),
    ('13', 31.0, 33.4, a13), ('14', 33.4, 36.4, a14), ('15', 36.4, 41.0, a15), ('16', 41.0, 44.6, a16),
    ('17', 44.6, 48.6, a17), ('18', 48.6, 52.0, a18), ('19', 52.0, 64.0, a19),
    ('end', 64.0, 65.6, a_end),
]
NHIP = {}
TRE = {'05': 0.2, '06': 0.3, '08': 0.4, '15': 0.2, '17': 0.5, '18': 1.4}
GAP_SAU = 2.9          # đoạn không thoại trước câu 18 (đội nón, Mực ra bóng dù)
GAP = {17: GAP_SAU}
THOAI_DIR = os.path.join(GOC, 'am-thanh', 'thoai-05' if not THO and os.path.isdir(os.path.join(GOC, 'am-thanh', 'thoai-05'))
                         else 'thoai-05-tam')
MA_CAU = ['01_ma', '02_thanh', '03_ma', '04_ma', '05_di_bay', '06_thanh', '07_thanh', '08_thanh', '09_thanh', '10_thanh',
          '11_ma', '12_thanh', '13_ma', '14_ma', '15_ma', '16_ma', '17_thanh', '18_thanh']
SO_AM = [12, 5, 5, 12, 8, 3, 6, 4, 2, 4, 15, 11, 13, 7, 14, 14, 3, 4]
CAU = []
for ma_, sa in zip(MA_CAU, SO_AM):
    f = os.path.join(THOAI_DIR, ma_ + '.wav')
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


def goc_t(t):
    xs, ys = zip(*GIAN)
    return float(np.interp(t, ys, xs, right=xs[-1] + t - ys[-1]))


def dem_bong():
    global CANH
    s = skia.Surface(W, H)
    k = 0; moi = []; t_moi = 0.0
    for ten, a, b, fn in CANH:
        V.update(mode='dem', rec=0, T=0.5, u=0.5, noi=None)
        c = s.getCanvas(); c.save(); fn(c); c.restore()
        cau = list(range(k, min(k + V['rec'], len(CAU)))); k += V['rec']
        bd, t = [], TRE.get(ten, 0.25)
        for i in cau:
            t += GAP.get(i, 0)
            bd.append(t); t += CAU[i][2] + 0.18
        d = max((b - a) * (0.8 if cau else 1.0), t + (1.6 if ten == '19' else 0.3))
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
            T = t - a
            noi, mo = None, 0.0
            for t0, i in DAT:
                f_, vai, dd, mm = CAU[i]
                if t0 <= t < t0 + dd:
                    noi, mo = vai, float(mm[min(len(mm) - 1, int((t - t0) * FPS))])
            V.update(T=T, u=T / (b - a), i=0, win=NHIP[ten], noi=noi, mo=mo)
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
    n = int(0.18 * SR); return (on(n, 120, 900) * env(n, 0.003, 0.05) * vol).astype(np.float32)


def dep(vol=0.3):
    n = int(0.14 * SR)
    return ((on(n, 200, 1500) * env(n, 0.002, 0.035) + on(n, 1500, 5000) * env(n, 0.001, 0.012) * 0.7) * vol).astype(np.float32)


def mong(vol=0.12):
    """móng chó lạch cạch trên gạch."""
    n = int(0.05 * SR)
    return (on(n, 2500, 8000) * env(n, 0.0005, 0.01) * vol).astype(np.float32)


def ding(f0=1500, vol=0.2):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f0 * t) + 0.4 * np.sin(2 * np.pi * f0 * 2 * t)) * env(n, 0.002, 0.12) * vol).astype(np.float32)


def pop(vol=0.25):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 300 + 900 * t / 0.12
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.04) * vol).astype(np.float32)


def bop(vol=0.5):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = 160 * np.exp(-t / 0.08) + 60
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) + on(n, 200, 1500) * 0.5) * env(n, 0.002, 0.06) * vol).astype(np.float32)


def xoet(vol=0.45):
    """kéo cắt khô: 2 lưỡi miết + tách."""
    n = int(0.35 * SR); t = np.arange(n) / SR
    y = on(n, 2500, 9000) * np.sin(np.pi * t / 0.35) ** 0.5 * 0.7
    y += (on(n, 600, 3000) * env(n, 0.001, 0.02)) * (t > 0.28)
    return (y * vol).astype(np.float32)


def xe_may(d=2.5, vol=0.25, xa=False):
    """tiếng xe số nổ máy (tổng hợp): nhịp pô 35–45 Hz + rền."""
    n = int(d * SR); t = np.arange(n) / SR
    f = 38 + 10 * np.minimum(1, t / 1.0)
    pha = np.cumsum(f) / SR
    y = (np.sign(np.sin(2 * np.pi * pha)) * 0.5 + np.sin(2 * np.pi * pha * 3) * 0.3)
    y = loc(y.astype(np.float32), 'lowpass', 900 if not xa else 500)
    if xa:
        y = y * np.minimum(1, t / 1.0) * 0.5
    return (y * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.4) * vol).astype(np.float32)


def ket_phanh(vol=0.2):
    n = int(0.35 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (2600 + 300 * np.sin(t * 40)) * t) * env(n, 0.01, 0.12) * vol).astype(np.float32)


def u_cho(vol=0.25):
    """chó ư ử."""
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 620 + 180 * np.sin(np.pi * t / 0.6) - 120 * t
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.6) * vol).astype(np.float32)


def gam(vol=0.15):
    n = int(0.08 * SR)
    return (on(n, 800, 4000) * env(n, 0.001, 0.02) * vol).astype(np.float32)


def chuoi(f, t0, t1, nhip):
    return [(t0 + i * nhip, f()) for i in range(int((t1 - t0) / nhip))]


BAI = dict(
    vui=('Silly Snickerdoodle - Joel Cummins.mp3', 0.0, [
        (0, 1.0), (2.8, 0.55), (10.6, 0.55), (11.0, 0.0),                    # tới cảnh rình: nhường "Stealth"
        (31.0, 0.0), (31.3, 0.8), (33.2, 0.8), (33.6, 0.45),                 # "Chuyện nhỏ!" bật vui
        (36.4, 0.0), (44.6, 0.0), (45.0, 0.0),                               # Má đếm → khựng (im, chỉ SFX)
        (52.0, 0.0), (52.6, 0.7), (64.0, 0.9), (65.6, 0.7)]),
    rinh=('Stealth - Aakash Gandhi.mp3', 10.4, [
        (0, 0.0), (10.6, 0.0), (11.2, 0.9), (16.4, 1.0), (18.6, 0.6), (22.0, 1.0), (26.6, 1.0),
        (28.0, 1.0), (30.6, 0.9), (31.0, 0.0),
        (36.4, 0.0), (37.0, 0.6), (44.6, 0.75), (48.6, 0.6), (52.0, 0.0)]),
)
SFX = [
    (0.3, pop(0.25)), (0.68, pop(0.25)), (1.06, pop(0.25)), (1.44, pop(0.3)),                  # số đếm nảy
    (5.5, phich(0.5)), (6.0, phich(0.5)), (5.6, u_cho(0.25)),                                     # dậm chân, Mực ư ử
    (9.8, xe_may(2.2, 0.3)),                                                                      # Má nổ máy chạy
    (10.8, dep(0.25)), (11.2, dep(0.25)), (11.6, dep(0.25)), (12.0, dep(0.25)),                  # dì Bảy dép
    (14.6, bop(0.55)), (14.7, vut(0.25, 0.35)),                                                   # PHỐC
    (19.3, ding(1500, 0.18)), (21.6, ding(900, 0.2)),                                             # "!" · Chết rồi
    (22.3, dep(0.3)), (22.6, dep(0.3)), (22.9, dep(0.3)), (23.1, soat(0.2, 0.35)), (23.5, dep(0.3)), (23.8, dep(0.3)),
    (25.4, xoet()),                                                                               # XOẸT
    (26.9, soat(0.4, 0.2)), (27.6, xe_may(2.4, 0.35, xa=True)), (27.8, phich(0.25)),             # dời nửa đuôi, xe xa
    (30.2, phich(0.3)),                                                                           # đặt kéo lên ghế
    (31.4, ding(2400, 0.12)),                                                                     # sao lấp lánh
    (33.4, xe_may(1.6, 0.3)), (34.9, ket_phanh()),                                                # xe Má về
    (37.0, pop(0.25)), (37.45, pop(0.25)), (37.9, pop(0.25)), (38.6, ding(700, 0.2)),            # Má đếm · khựng
    (45.5, soat(0.25, 0.3)), (46.2, ding(1100, 0.15)),                                            # nhặt kéo · lườm
    (49.7, bop(0.35)), (50.2, u_cho(0.2)),                                                        # Mực thả khô
    (55.2, vut(0.3, 0.3)), (55.6, phich(0.3)),                                                    # thả hai nửa
    (63.0, u_cho(0.3)),
] + chuoi(lambda: mong(0.12), 5.6, 7.0, 0.12) + chuoi(lambda: mong(0.08), 12.6, 14.0, 0.3) \
  + chuoi(lambda: mong(0.14), 14.8, 16.0, 0.1) + chuoi(lambda: mong(0.1), 48.6, 49.8, 0.15) \
  + chuoi(lambda: gam(0.12), 54.8, 57.0, 0.35) + chuoi(lambda: gam(0.12), 61.5, 64.0, 0.6)


def am_thanh(wav):
    TONG = CANH[-1][2]
    N = int(TONG * SR) + SR
    nhac, sfx, thoai = (np.zeros(N, np.float32) for _ in range(3))

    def dat(buf, y, t0, vol=1.0):
        i = int(t0 * SR); y = y[:max(0, N - i)]; buf[i:i + len(y)] += y * vol
    tt = np.arange(N) / SR
    t_cu = np.interp(tt, [g[1] for g in GIAN], [g[0] for g in GIAN])
    for ten, (f, bat, kf) in BAI.items():
        y = doc(os.path.join(NHAC, f))
        rms = np.sqrt(np.mean(y[:int(30 * SR)] ** 2)) + 1e-9
        y = y * min(10 ** (-16 / 20) / rms, 0.98 / (np.max(np.abs(y)) + 1e-9))
        vi = ((tt - doi(bat)) * SR).astype(int) % len(y)
        ok = tt >= doi(bat)
        g = np.interp(t_cu, [k[0] for k in kf], [k[1] for k in kf]) * 0.55
        nhac[ok] += y[vi[ok]] * g[ok]
    for t0, y in SFX:
        dat(sfx, y, doi(t0))
    for t0, i in DAT:
        if EN:
            dat(thoai, CAU_EN[i], t0)
        elif CAU[i][0]:
            dat(thoai, doc(CAU[i][0]), t0)
    co = (np.abs(thoai) > 0.02).astype(np.float32)
    k_ = int(0.15 * SR); co = np.convolve(co, np.ones(k_) / k_, 'same').clip(0, 1)
    mix = nhac * (1 - 0.55 * np.minimum(1, co * 3)) + sfx * 0.8 + thoai * 1.15
    mix = mix[:int(TONG * SR)]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    sf.write(wav, mix, SR)


# ------------------------------------------------------------------ bản tiếng Anh (audio track phụ + phụ đề)
EN = '--en' in sys.argv
EN_DIR = os.path.join(GOC, 'am-thanh', 'thoai-05-en')
CAU_EN = {}


def chuan_bi_en():
    """câu Anh đặt đúng mốc câu Việt; dài quá chỗ trống tới câu sau thì nén tempo (≤1.35×)."""
    import re
    txt = {}
    for d in open(os.path.join(EN_DIR, 'thoai.md'), encoding='utf8'):
        m = re.match(r'(\d\d) \| \w+\s*\| (.*)', d)
        if m:
            txt[int(m.group(1)) - 1] = re.sub(r'\[[^]]*\]\s*', '', m.group(2)).strip()
    moc = sorted(DAT)
    srt = []
    for k, (t0, i) in enumerate(moc):
        y = doc(os.path.join(EN_DIR, MA_CAU[i] + '.wav'))
        het = moc[k + 1][0] - 0.1 if k + 1 < len(moc) else CANH[-1][2] - 0.1
        cho = max(het - t0, CAU[i][2])
        if len(y) / SR > cho:
            r = min(1.35, len(y) / SR / cho)
            y = _tempo(y, r)
        CAU_EN[i] = y
        srt.append((t0, t0 + max(len(y) / SR, 1.0), txt.get(i, '')))
    return srt


def _tempo(y, r):
    import tempfile
    a = tempfile.mktemp(suffix='.wav'); b = tempfile.mktemp(suffix='.wav')
    sf.write(a, y, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-af', f'atempo={r:.3f}', b], check=True)
    out = doc(b); os.remove(a); os.remove(b); return out


def ghi_srt(srt, f):
    def tc(t):
        ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    with open(f, 'w', encoding='utf8') as o:
        for n, (a, b, t) in enumerate(srt, 1):
            o.write(f'{n}\n{tc(a)} --> {tc(b)}\n{t}\n\n')


# ------------------------------------------------------------------ xuất
def main():
    dem_bong()
    if EN:
        srt = chuan_bi_en()
        wav = os.path.join(DIR, 'muoi-con-kho-en.wav'); am_thanh(wav)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '48000',
                        '-c:a', 'libmp3lame', '-b:a', '192k', wav[:-4] + '.mp3'], check=True)
        ghi_srt(srt, os.path.join(DIR, 'muoi-con-kho-en.srt'))
        print(wav[:-4] + '.mp3', round(CANH[-1][2], 2), 's')
        return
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
        out = os.path.join(DIR, 'muoi-con-kho-thu.png'); t2.makeImageSnapshot().save(out, skia.kPNG); print(out)
        return
    ten = 'muoi-con-kho-tho' if THO else 'muoi-con-kho'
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


if __name__ == '__main__':
    main()
