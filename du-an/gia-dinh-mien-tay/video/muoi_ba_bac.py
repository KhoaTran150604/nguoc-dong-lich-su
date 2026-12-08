"""Tập 04 – "13 bậc thang" – dựng phim (nhạc nền + SFX + thoại).
    python muoi_ba_bac.py --thu   → muoi-ba-bac-thu.png (2–3 khung mỗi cảnh, duyệt nhanh)
    python muoi_ba_bac.py --tho   → muoi-ba-bac-tho.mp4 (giọng TẠM VieNeu am-thanh/thoai-04-tam/)
    python muoi_ba_bac.py         → muoi-ba-bac.mp4 (giọng thật am-thanh/thoai-04/, thiếu thì lấy bản tạm)

Hình: storyboard/sb_tap04.py (phòng Thanh màu bình thường). Cảnh có hành động viết lại ở đây.
Số bậc còn lại (13 → 0, rồi 0 → 13 khi Má đi xuống) vẽ CHUNG ở khung(), theo mốc dép BUOC trên dòng thời gian gốc.
Cảnh tự giãn theo độ dài câu thoại. Nhạc: 2 bài gốc (vui + rình rập), chỉ lên/xuống. SFX cho mọi hành động."""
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
import sb_tap04 as S  # noqa: E402
from nhan_vat import to, net, oval, ve_nv, VI_TRI_TAY  # noqa: E402
import hieu_ung as hu  # noqa: E402
import tap03 as T3  # noqa: E402
from mo_mieng import tinh_mo  # noqa: E402

PT, T4 = S.PT, S.T4
DIA_BAN = (0.40, 0.80, 3.62)      # chỗ Má đặt dĩa xoài: mép phải bàn, gần Má
W, H, FPS, SR = 1080, 1920, 24, 44100
NHAC = os.path.join(GOC, 'am-thanh', 'nhac', 'audio-library')
THO = '--tho' in sys.argv


def muot(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def di(T, toc=1.8):
    p = math.sin(T * 2 * math.pi * toc)
    return dict(chan={-1: max(0, p) * 0.7, 1: max(0, -p) * 0.7}, nhun=-0.012 * abs(p))


# ------------------------------------------------------------------ số bậc (dòng thời gian GỐC)
BUOC0, BUOC_NHIP = 7.2, 1.55          # tiếng dép đầu ở 7,2s, mỗi bậc 1,55s → bậc 13 ở 25,8s
XUONG0, XUONG_NHIP = 45.4, 0.32       # Má đi xuống: 13 bậc nhanh
BUOC = [BUOC0 + i * BUOC_NHIP for i in range(13)]
XUONG = [XUONG0 + i * XUONG_NHIP for i in range(13)]


def con_lai(tb):
    """số bậc còn lại (thực, cho Má nhô lên mượt)."""
    return 13 - max(0.0, min(13.0, (tb - BUOC0) / BUOC_NHIP + 1)) if tb >= BUOC0 else 13.0


_so_bac = T4.so_bac
T4.so_bac = lambda *a, **k: None       # số vẽ chung ở khung()


def ve_so(c, tb):
    if 6.3 <= tb < 27.2:
        n = int(math.ceil(con_lai(tb) - 1e-6))
        moc = BUOC[12 - n] if n < 13 else 6.3
    elif tb >= XUONG0 - 0.3 and tb < 50.0:
        n = sum(1 for x in XUONG if tb >= x)
        moc = XUONG[n - 1] if n else XUONG0 - 0.3
    else:
        return
    k = hu.nay(tb - moc, 0.18)
    c.save(); c.translate(900, 250); c.scale(k, k); c.translate(-900, -250)
    _so_bac(c, n, 900, 300)
    c.restore()


# ------------------------------------------------------------------ nhân vật sống + bong bóng theo câu
V = dict(T=0.0, u=0.0, tb=0.0, mode='ve', rec=0, i=0, win=[], noi=None, mo=0.0)
VAI = dict(thanh='bao', ma='ma', ti='ti_dt')
_nv_goc, _bt_goc = S.nv, hu.bong_thoai
_cd_goc, _tt_goc = hu.chu_dan, hu.tuong_thanh
GHI_CHU_SB = ('MÀN HÌNH VẪN SÁNG', 'LỘ SUỐT TỚI HẾT PHIM', 'KẸP CÀNG CUA LÓ LÊN', 'DĨA XOÀI CÁT', 'NHẠC NGƯNG',
              'MẮT LƯỚT QUA MÁY', '(Thanh gãi đầu)', 'ĐIỆN THOẠI LÓ RA NÈ!', '0 → 13')


def nv_dong(c, ma, xz, tt=None, y=0.0):
    tt = dict(tt or {})
    T = V['T']; lech = (xz[0] * 7.3) % 1
    tt.setdefault('chop', 1 if ((T + lech * 2.3) % 3.1) < 0.11 else 0)
    tt['nhun'] = tt.get('nhun', 0.0) + 0.008 * math.sin(T * 2 * math.pi / 1.8 + lech * 6)
    if V['noi'] == ma:
        tt['mo'] = V['mo']
    return _nv_goc(c, ma, xz, tt, y)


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
hu.chu_dan = lambda c, d1, d2=None, **k: None if d1 in GHI_CHU_SB else _cd_goc(c, d1, d2, **k)
hu.tuong_thanh = lambda c, s, *a, **k: None if s in GHI_CHU_SB else _tt_goc(c, s, *a, **k)
S.mat_nhin = lambda *a, **k: None       # ký hiệu storyboard
S.mui_ten = lambda *a, **k: None


def tinh(fn, z1=1.05, cy=0.47):
    def g(c):
        k = 1 + (z1 - 1) * V['u']
        c.save(); c.translate(W / 2, H * cy); c.scale(k, k); c.translate(-W / 2, -H * cy)
        fn(c); c.restore()
    return g


def lac(c, T, t0, d=0.35, bien=7):
    """rung màn 1 nhịp (va chạm)."""
    if t0 <= T < t0 + d:
        c.translate(bien * math.sin((T - t0) * 60) * (1 - (T - t0) / d), 0)


# ------------------------------------------------------------------ cảnh có chuyển động
def a01(c):
    """Hook: cận mặt xanh lè, ngón bấm lia lịa (tay nhún), đẩy cam."""
    T = V['T']
    x, y = PT.P(S.TH_GIUONG[0], 1.0, S.TH_GIUONG[1])
    S.cam(c, cx=x + 40, cy=y - 30, z=lerp(2.4, 2.7, V['u']))
    bam = 4 * math.sin(T * 2 * math.pi * 5)
    r = S.nv(c, 'bao', S.TH_GIUONG, dict(ngoi=True, tay_kieu='dien_thoai', cam_dt=True, bc='vui', nhin=0.2,
                                          dau_dy=0.004 * math.sin(T * 9)), y=S.NEM)
    c.save(); c.translate(0, bam); S.dt_tay(c, r); c.restore()
    S.ra(c)
    hu.chu_dan(c, '8 GIỜ TỐI', 'GIỜ HỌC BÀI', y=230)
    S.bb(c, '(loa ngoài) Lẹ lên **mậy**!', 760, 560, S.S(*r[1]), size=36, rong=520)
    S.bb(c, '**Chờ tao xíu!**', 360, 1500, S.S(*r['cam']), size=46, rong=560)
    _tt_goc(c, 'PẰNG PẰNG', 790, 1250, size=64, goc=8, col=0xFF5FE0F0, t=T)


def a02(c):
    """Lùi ra rộng; Má vọng lên (cộp cộp); Thanh đứng hình → gãi đầu la đáp."""
    T = V['T']
    S.cam(c, z=lerp(1.12, 1.0, muot(T / 0.8)))
    gai = T > 1.6
    r = S.nv(c, 'bao', S.TH_GIUONG, dict(ngoi=True, tay_kieu='gai_gay' if gai else 'dien_thoai', cam_dt=not gai,
                                          bc='so' if gai else 'ngac_nhien', nhin=0.9), y=S.NEM)
    if not gai:
        S.dt_tay(c, r)
    S.ra(c)
    S.bb(c, '**Thanh!** Má cắt xoài nè… **học bài chưa** con?', 600, 330, S.cua(c), size=38, rong=820)
    S.bb(c, 'Dạ **đang học** nè Má!', 420, 1560, S.S(*r['cam']), size=42, rong=620)
    if T < 1.2:
        _tt_goc(c, 'CỘP CỘP', 880, 1180, size=58, goc=8, t=T)
    if T > 1.0:
        hu.icon(c, '!', *S.S(r['dau'][0] + 70, r['dau'][1] - 30), 1.0, t=T - 1.0)


def a03(c):
    """CẠCH (đặt dao) → số 13 bật · dép đầu → Thanh trợn mắt thì thầm."""
    T = V['T']
    S.cam(c, z=lerp(1.0, 1.08, V['u']))
    r = S.nv(c, 'bao', S.TH_GIUONG, dict(ngoi=True, tay_kieu='dien_thoai', cam_dt=True, bc='ngac_nhien', nhin=0.9,
                                          nghieng=-6 * muot(T / 0.4)), y=S.NEM)
    S.dt_tay(c, r)
    S.ra(c)
    if T < 1.0:
        _tt_goc(c, 'CẠCH', 820, 640, size=62, goc=-6, t=T)
    if T > 1.1:
        _tt_goc(c, 'LẠCH BẠCH', 800, 1180, size=58, goc=6, t=T - 1.1)
    S.bb(c, '(thì thầm) **Mười ba bậc**… kịp!', 460, 1560, S.S(*r['cam']), size=40, rong=760)
    hu.icon(c, 'mo_hoi', *S.S(r['dau'][0] + 60, r['dau'][1] + 30), 1.1)


def a04(c):
    """Cận: tay nhét điện thoại CÒN SÁNG xuống dưới gối."""
    T, u = V['T'], V['u']
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xFFF2D27A))
    k = muot((T - 0.5) / 0.9)
    py = lerp(820, 1180, k)
    T4.dt_game(c, 540 + 6 * math.sin(T * 30) * (1 - k), py, 720, L=6)
    c.drawPath(oval(170, py + 80, 90, 70), to(0xFFE9B994)); c.drawPath(oval(170, py + 80, 90, 70), net(6))
    c.drawPath(oval(540, 1430, 600, 260), to(0xFFF8ECDD)); c.drawPath(oval(540, 1430, 600, 260), net(6))   # gối đè lên
    for i, (dx, dy) in enumerate(((-260, -40), (0, -80), (250, -30), (-120, 60), (140, 50))):
        c.drawCircle(540 + dx, 1430 + dy, 22, to(0xFFF2A9A0))
    if T > 1.4:
        _tt_goc(c, 'SỘT!', 800, 760, size=90, goc=-6, t=T - 1.4)


def a05(c):
    """Ném vỏ bánh về thùng rác – TRƯỢT (BỘP) → chạy lại lượm bỏ vô (PHỤP)."""
    T = V['T']
    S.TT['vo_banh'] = False
    tx, ty = PT.P(0.64, 0.0, 3.62)
    c.save(); lac(c, T, 0.9)
    S.cam(c)
    if T < 1.0:                                       # ném
        r = S.nv(c, 'bao', S.TH_GIUA, dict(bc='so', tay={1: (lerp(40, 160, muot(T / 0.35)), 20)}, nhin=0.6))
        x0, y0 = r[1]
        for i in range(3):
            k = muot((T - 0.3 - i * 0.05) / 0.6)
            if k > 0:
                x = lerp(x0, tx + 40 + i * 25, k); y = lerp(y0, ty + 10, k) - math.sin(k * math.pi) * 260
                T3.bich_snack(c, x, y, s=0.30, L=2.0, mau=(0xFFF2A23A, 0xFFE5484D, 0xFF4FA3D8)[i], rach=True, goc=k * 300)
    else:
        k = muot((T - 1.1) / 1.1)
        xz = (lerp(S.TH_GIUA[0], 0.42, k), lerp(S.TH_GIUA[1], 3.20, k))
        cui = muot((T - 2.2) / 0.3) * (1 - muot((T - 2.8) / 0.3))
        S.nv(c, 'bao', xz, dict(bc='so', nhin=0.5, dau_dy=0.03 * cui, nghieng=10 * cui,
                                **(di(T, 3) if 0 < k < 1 else {}), **({'tay': {1: (lerp(20, 60, cui), 20)}} if cui else {})))
        if T < 2.5:
            for i in range(3):
                T3.bich_snack(c, tx + 40 + i * 25, ty + 10 + i * 6, s=0.30, L=2.0, mau=(0xFFF2A23A, 0xFFE5484D, 0xFF4FA3D8)[i],
                              rach=True, goc=i * 40 - 30)
    S.ra(c)
    c.restore()
    if 0.9 < T < 2.2:
        _tt_goc(c, 'BỘP!', 820, 1300, size=100, goc=-8, t=T - 0.9)
    if T > 2.5:
        _tt_goc(c, 'PHỤP', 760, 1250, size=80, goc=6, t=T - 2.5)


def a06(c):
    """Chạy về giường, kéo mền trải phủ gối (PHẠCH) – góc điện thoại ló ra mép mền."""
    T = V['T']
    S.TT['vo_banh'] = False
    k = muot(T / 0.9)
    trai = T > 1.4
    S.TT['men_phu'] = trai
    S.cam(c)
    xz = (lerp(0.42, S.TH_MEN[0], k), lerp(3.20, S.TH_MEN[1], k))
    keo = muot((T - 0.9) / 0.5)
    S.nv(c, 'bao', xz, dict(bc='so', nhin=-0.8, tay={-1: (lerp(40, 130, keo), 30), 1: (lerp(40, 120, keo), 30)},
                            **(di(T, 3) if k < 1 else {})))
    if trai:
        S.vet_xanh(c)
    S.ra(c)
    if trai:
        _tt_goc(c, 'PHẠCH!', 560, 1560, size=80, goc=-4, t=T - 1.4)


def a07(c):
    """Cận góc điện thoại ló ra mép mền – màn còn chạy (chấm game nhấp nháy)."""
    S.TT['men_phu'] = True
    x, y = PT.P(-0.54, 0.65, 3.72)
    S.cam(c, cx=x, cy=y + 80, z=lerp(2.8, 3.3, V['u']))
    S.vet_xanh(c)
    S.ra(c)


def a08(c):
    """Cận ô cửa: kẹp càng cua Má nhô dần theo từng bậc (5 → 4)."""
    x, y = PT.P(1.07, 1.3, PT.ZB)
    S.cam(c, cx=x, cy=y, z=1.9)
    S.ma_cau_thang(c, con_lai(V['tb']), xoai=False)
    S.ra(c)
    _tt_goc(c, 'LẠCH BẠCH', 540, 420, size=62, goc=6, t=V['T'])


def a09(c):
    """Thanh trượt vào ghế từ hông trái → bật đèn bàn (TÁCH) → mở tập (PHẠCH)."""
    T = V['T']
    S.TT['den'] = T > 1.5
    S.cam(c, 'mo' if T > 2.2 else 'dong')
    if T < 1.0:
        k = muot(T / 1.0)
        S.nv(c, 'bao', (lerp(S.TH_MEN[0], -0.05, k), lerp(S.TH_MEN[1], 3.25, k)), dict(bc='so', nhin=0.4, **di(T, 3)))
    else:
        S.thanh_ghe(c, dict(tay={1: (150, 20)} if 1.3 < T < 1.7 or 2.0 < T < 2.4 else {}))
    S.vet_xanh(c)
    S.ra(c)
    if T > 1.5:
        _tt_goc(c, 'TÁCH!', 700, 760, size=96, goc=-6, t=T - 1.5)
    if T > 2.2:
        _tt_goc(c, 'PHẠCH', 330, 820, size=60, goc=6, t=T - 2.2)


def a10(c):
    """Cận ô cửa: nửa mặt Má + dĩa xoài nhô lên (3 → 1)."""
    S.TT['den'] = True
    x, y = PT.P(1.07, 1.3, PT.ZB)
    S.cam(c, 'mo', cx=x, cy=y, z=lerp(1.8, 2.0, V['u']))
    S.ma_cau_thang(c, con_lai(V['tb']))
    S.ra(c)


def a11(c):
    """Cận mặt nền phẳng: cắn bút, nhíu mày, mồ hôi – tim đập (đẩy cam nhẹ theo nhịp)."""
    T = V['T']
    k = 1 + 0.025 * max(0, math.sin(T * 2 * math.pi * 1.4)) ** 8
    c.save(); c.translate(W / 2, H / 2); c.scale(k, k); c.translate(-W / 2, -H / 2)
    S.k11(c)
    c.restore()


def a12(c):
    """0: Má đứng ở cửa, mắt quét: lướt qua góc điện thoại → dừng ở cái mền → lườm nửa mi → gật gù."""
    T = V['T']
    S.cam(c, 'mo', z=lerp(1.0, 1.04, V['u']))
    q = muot(T / 1.6)
    luom = 1.6 < T < 2.4
    m = S.nv(c, 'ma', (1.02, 3.70), dict(bc='lau_ca' if luom else 'thuong', tay_kieu='buong', tay={1: (70, 20)},
                                         nhin=lerp(-0.2, -0.9, q), dau_dy=0.01 * math.sin(T * 6) if T > 2.6 else 0))
    hx, hy = m[1]; T4.dia_xoai(c, hx + 12, hy - 6, s=m['sc'] * 0.95, L=2.5)
    S.thanh_ghe(c)
    S.vet_xanh(c)
    S.ra(c)
    S.bb(c, 'Ờ… học **dị** mới ngoan chớ.', 560, 330, S.S(*m['dau']), size=40, rong=760)


def a13(c):
    """Má đi vô, đặt dĩa xoài lên bàn, xoa đầu – Thanh cám ơn."""
    T = V['T']
    x, y = PT.P(0.45, 1.0, 3.4)
    S.cam(c, 'mo', cx=x, cy=y, z=lerp(1.3, 1.5, muot(T / 1.2)))
    k = muot(T / 1.2); dat = muot((T - 1.3) / 0.5)
    mxz = (lerp(1.02, 0.80, k), lerp(3.70, 3.42, k))
    xoa = T > 2.2
    if dat >= 1:
        T4.dia_xoai(c, *PT.P(*DIA_BAN), s=0.38, L=2.5)
    r = S.thanh_ghe(c, dict(dau_dx=0.006 * math.sin(T * 14) if xoa else 0))
    ha = muot((T - 1.9) / 0.3)
    m = S.nv(c, 'ma', mxz, dict(bc='vui', tay_kieu='buong', nhin=-0.6,
                                 tay={1: (lerp(lerp(70, 100, dat), 25, ha), 20),
                                      -1: (lerp(20, 165, muot((T - 2.0) / 0.3)), lerp(10, 60, muot((T - 2.0) / 0.3)))},
                                 **(di(T, 2) if k < 1 else {})))
    if dat < 1:
        hx, hy = m[1]; T4.dia_xoai(c, hx + 12, hy - 6, s=m['sc'] * 0.95, L=2.5)
    S.vet_xanh(c)
    S.ra(c)
    S.bb(c, '**Xoài cát** nè, ăn rồi học tiếp nghen.', 560, 300, S.S(*m['dau']), size=38, rong=800)
    S.bb(c, 'Dạ, con **cám ơn** Má!', 400, 1560, S.S(*r['hc']), size=40, rong=600)


def a14(c):
    """Má quay ra cửa – dưới mền giọng Tí oang oang. Cả hai đứng hình."""
    T = V['T']
    S.cam(c, 'mo')
    T4.dia_xoai(c, *PT.P(*DIA_BAN), s=0.38, L=2.5)
    k = muot(T / 1.0); dung = T > 1.1
    m = S.nv(c, 'ma', (lerp(0.80, 1.05, k), lerp(3.42, 3.78, k)), dict(bc='ngac_nhien' if dung else 'vui', tay_kieu='buong',
                                                                       nhin=-0.9 if dung else 0.3, **(di(T, 2) if k < 1 else {})))
    r = S.thanh_ghe(c)
    S.vet_xanh(c)
    S.ra(c)
    g = S.S(*PT.P(-0.48, 0.5, 3.75))
    S.bb(c, '(loa ngoài) **Thanh ơi vô lẹ!** Tụi nó gánh **hông nổi**!', 520, 1480, g, size=40, rong=900)
    if dung:
        hu.icon(c, '!', *S.S(m['dau'][0], m['dau'][1] - 30), 1.2, t=T - 1.1)
        hu.icon(c, '!', *S.S(r['dau'][0], r['dau'][1] - 30), 1.2, t=T - 1.25)
        hu.vach_rung(c, *g, r=110)


def a15(c):
    """Phạt êm: Má tới giường lật mền rút điện thoại → qua bàn bưng dĩa xoài → ra cửa đi xuống."""
    T = V['T']
    S.cam(c, 'mo')
    lay_dt = T > 2.0
    S.TT['men_phu'] = not lay_dt
    co_xoai = T > 3.7
    if not co_xoai:
        T4.dia_xoai(c, *PT.P(*DIA_BAN), s=0.38, L=2.5)
    p = [(0.0, (1.05, 3.78)), (0.8, (0.65, 2.95)), (1.6, (-0.25, 3.05)), (2.3, (-0.25, 3.05)), (3.1, (0.62, 3.30)),
         (3.9, (0.62, 3.30)), (5.0, (1.10, 3.90)), (5.6, (1.30, 4.25))]
    for j in range(len(p) - 1):
        if p[j][0] <= T < p[j + 1][0] or j == len(p) - 2:
            k = muot((T - p[j][0]) / (p[j + 1][0] - p[j][0]))
            xz = (lerp(p[j][1][0], p[j + 1][1][0], k), lerp(p[j][1][1], p[j + 1][1][1], k)); dang_di = p[j][1] != p[j + 1][1]
            break
    tt = dict(bc='vui', tay_kieu='buong', cam_dt=lay_dt, nhin=-0.6 if T < 2.3 else 0.4,
              tay={-1: (lerp(30, 70, muot((T - 3.5) / 0.3)), 20), 1: (lerp(30, 110, muot((T - 1.6) / 0.3)) if T < 2.3 else 60, 20)},
              **(di(T, 2) if dang_di else {}))
    xuong = xz[1] > PT.ZB - 0.05
    if xuong:                                       # ra ô cửa rồi đi xuống thang: cắt theo ô cửa
        a, b = PT.P(0.72, 2.1, PT.ZB), PT.P(1.42, 0, PT.ZB)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(a[0], a[1], b[0], b[1]))
        c.translate(0, muot((T - 5.0) / 0.6) * 160)
    m = S.nv(c, 'ma', xz, tt)
    if co_xoai:
        hx, hy = m[-1]; T4.dia_xoai(c, hx - 14, hy - 6, s=m['sc'] * 0.95, L=2.5)
    if xuong:
        c.restore()
    r = S.thanh_ghe(c, dict(tay={1: (lerp(20, 80, muot((T - 3.5) / 0.4)), 10)} if T > 3.5 else {}))
    if not lay_dt:
        S.vet_xanh(c)
    S.ra(c)
    S.bb(c, '**Má đẻ ra mày** mà…', 560, 300, S.S(*m['dau']), size=40, rong=640)
    S.bb(c, 'Để **Má vô gánh giùm** cho.', 560, 1520, S.S(*m['cam']), size=40, rong=700)
    if 2.0 < T < 3.0:
        hu.icon(c, 'hon', *S.S(r['dau'][0] + 60, r['dau'][1] - 40), 1.2, t=T - 2.0)


def a16(c):
    """Thanh ngồi một mình; dép đi xuống 0 → 13; dưới nhà tiếng game + Má hỏi."""
    S.TT['den'] = True
    T = V['T']
    S.cam(c, 'mo', z=lerp(1.0, 1.08, V['u']))
    r = S.thanh_ghe(c, dict(dau_dy=0.015 * muot(T / 1.0)))
    S.ra(c)
    S.bb(c, 'Thôi xong…', 330, 820, S.S(*r['hc']), size=44, rong=420)
    S.bb(c, '(vọng lên) Ủa… **bắn** cái nào dị?', 560, 1520, S.cua(c), size=40, rong=760)
    if T > 1.8:
        _tt_goc(c, 'PẰNG PẰNG', 820, 1250, size=58, goc=8, col=0xFF5FE0F0, t=T - 1.8)


# (tên, bắt đầu, kết thúc, hàm vẽ) – mốc GỐC; tự giãn theo thoại
CANH = [
    ('01', 0.0, 2.4, a01), ('02a', 2.4, 6.0, a02), ('02b', 6.0, 8.4, a03), ('03', 8.4, 10.4, a04),
    ('04a', 10.4, 13.6, a05), ('04b', 13.6, 16.0, a06), ('04c', 16.0, 17.6, a07), ('05a', 17.6, 19.4, a08),
    ('05b', 19.4, 22.4, a09), ('05c', 22.4, 24.4, a10), ('06', 24.4, 26.2, a11), ('07a', 26.2, 30.0, a12),
    ('07b', 30.0, 35.0, a13), ('08', 35.0, 38.6, a14), ('09', 38.6, 45.4, a15), ('10', 45.4, 50.6, a16),
    ('end', 50.6, 52.4, S.k17),
]
TT_CANH = {'01': dict(vo_banh=True), '02a': dict(vo_banh=True), '02b': dict(vo_banh=True)}
NHIP = {}
TRE = {'07a': 1.0, '08': 0.9, '09': 0.3}
THOAI_DIR = os.path.join(GOC, 'am-thanh', 'thoai-04' if not THO and os.path.isdir(os.path.join(GOC, 'am-thanh', 'thoai-04'))
                         else 'thoai-04-tam')
MA_CAU = ['01_ti', '02_thanh', '03_ma', '04_thanh', '05_thanh', '06_ma', '07_ma', '08_thanh', '09_ti', '10_ma', '11_ma',
          '12_thanh', '13_ma']
SO_AM = [3, 4, 9, 5, 4, 6, 8, 5, 9, 5, 6, 2, 5]
CAU = []
for ma_, sa in zip(MA_CAU, SO_AM):
    f = os.path.join(THOAI_DIR, ma_ + '.wav')
    vai = VAI[ma_.split('_', 1)[1]]
    if os.path.exists(f):
        y_, sr_ = sf.read(f)
        CAU.append((f, vai, len(y_) / sr_, tinh_mo(f, FPS, bu=0.04)))
    else:                                           # chưa có giọng: lặng theo số âm tiết, miệng nhép giả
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


def dat_tt(ten):
    S.TT.update(dict(men_phu=ten >= '04c', den=ten >= '05b', vo_banh=False), **TT_CANH.get(ten, {}))


def dem_bong():
    global CANH
    s = skia.Surface(W, H)
    k = 0; moi = []; t_moi = 0.0
    for ten, a, b, fn in CANH:
        V.update(mode='dem', rec=0, T=99.0, u=0.5, tb=a, noi=None)
        dat_tt(ten)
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
            tb = goc_t(t)
            V.update(T=T, u=T / (b - a), tb=tb, i=0, win=NHIP[ten], noi=noi, mo=mo)
            dat_tt(ten)
            c.save(); fn(c); c.restore()
            if ten != 'end':
                ve_so(c, tb)
            return


# ------------------------------------------------------------------ âm thanh (SFX tổng hợp bằng code)
R = np.random.default_rng(7)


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
    """dép kẹp lạch bạch trên bậc gạch."""
    n = int(0.14 * SR)
    return ((on(n, 200, 1500) * env(n, 0.002, 0.035) + on(n, 1500, 5000) * env(n, 0.001, 0.012) * 0.7) * vol).astype(np.float32)


def tim(vol=0.45):
    n = int(0.35 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 55 * t) * env(n, 0.004, 0.06) + np.sin(2 * np.pi * 50 * (t - 0.16)) * env(n, 0.004, 0.06) * (t > 0.16)
    return (y * vol).astype(np.float32)


def ding(f0=1500, vol=0.2):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f0 * t) + 0.4 * np.sin(2 * np.pi * f0 * 2 * t)) * env(n, 0.002, 0.12) * vol).astype(np.float32)


def cop(vol=0.35):
    """dao chặt thớt."""
    n = int(0.12 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 180 * t) * 0.8 + on(n, 300, 2500)) * env(n, 0.001, 0.025) * vol).astype(np.float32)


def cach(vol=0.4):
    """đặt dao xuống thớt."""
    n = int(0.3 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1900, 1), (3100, 0.5)))
    return ((y * env(n, 0.001, 0.05) + on(n, 400, 3000) * env(n, 0.001, 0.02)) * vol).astype(np.float32)


def tach(vol=0.35):
    n = int(0.05 * SR)
    return ((on(n, 2000, 9000)) * env(n, 0.0005, 0.006) * vol).astype(np.float32)


def bop(vol=0.6):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = 160 * np.exp(-t / 0.08) + 60
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) + on(n, 200, 1500) * 0.5) * env(n, 0.002, 0.06) * vol).astype(np.float32)


def pang(vol=0.12):
    """tiếng súng game chíp chíp."""
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 1400 * np.exp(-t / 0.04) + 200
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + on(n, 1000, 6000) * 0.5) * env(n, 0.001, 0.04) * vol).astype(np.float32)


def ket(vol=0.25):
    """ghế nhựa két."""
    n = int(0.3 * SR); t = np.arange(n) / SR
    f = 500 + 300 * np.sin(2 * np.pi * 9 * t)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.01, 0.12) * vol * 0.4).astype(np.float32)


def ting(vol=0.3):
    n = int(0.6 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 1760 * t) * (t < 0.15) + np.sin(2 * np.pi * 2350 * t) * (t >= 0.15)
    return (y * env(n, 0.002, 0.18) * vol).astype(np.float32)


def bum():
    n = int(0.7 * SR); t = np.arange(n) / SR
    f = 90 * np.exp(-t / 0.3) + 40
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.25) * 0.8).astype(np.float32)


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


# NHẠC NỀN (2 bài gốc, luật nhạc 01/12): vui chạy suốt; "Stealth" rình rập đè vào đoạn đếm bậc.
# (file, mốc GỐC bắt đầu phát, [(mốc gốc, mức)])
BAI = dict(
    vui=('Silly Snickerdoodle - Joel Cummins.mp3', 0.0, [
        (0, 1.0), (2.4, 0.55), (5.6, 0.5), (6.2, 0.0),                       # hook → né thoại → nhường "Stealth"
        (26.2, 0.0), (26.8, 0.7), (34.8, 0.7), (35.0, 0.0), (36.2, 0.0),    # Má khen: vui lại · Tí phản chủ: khựng
        (36.8, 0.75), (50.6, 0.9), (52.4, 0.7)]),
    rinh=('Stealth - Aakash Gandhi.mp3', 6.0, [
        (0, 0.0), (6.0, 0.0), (6.4, 0.95), (24.2, 1.0), (24.4, 0.15), (26.0, 0.15), (26.4, 0.0)]),   # khung 1: nhạc ngưng
)
SFX = [
    (0.2, pang()), (0.6, pang()), (0.9, pang()), (1.4, pang()), (1.7, pang()), (2.1, pang()),   # game hook
    (2.5, cop()), (2.75, cop()), (3.0, cop()), (3.25, cop()),                                  # Má cắt xoài dưới bếp
    (3.6, ding(1500, 0.18)),                                                                     # Thanh giật mình "!"
    (6.1, cach()), (6.3, pop(0.3)),                                                              # đặt dao → số 13 bật
    (9.1, soat(0.4, 0.3)), (9.7, phich(0.3)),                                                   # nhét điện thoại
    (10.6, vut(0.3, 0.35)), (11.3, bop()),                                                       # ném → BỘP
    (12.9, soat(0.3, 0.2)), (13.1, phich(0.3)),                                                 # lượm bỏ vô PHỤP
    (14.4, soat(0.5, 0.3)), (15.0, phich(0.6)),                                                 # kéo mền PHẠCH
    (16.2, ding(2200, 0.08)),                                                                    # góc điện thoại
    (20.0, ket()), (20.9, tach()), (21.6, soat(0.25, 0.35)),                                    # ghế két, đèn TÁCH, tập PHẠCH
    (24.5, tim()), (25.2, tim()), (25.9, tim(0.35)),                                            # tim đập lúc nhạc ngưng
    (27.8, ding(1100, 0.12)),                                                                    # Má lườm
    (31.6, phich(0.25)),                                                                         # đặt dĩa
    (35.0, ting()), (35.2, bum()),                                                               # Tí phản chủ
    (39.2, dep(0.3)), (39.6, dep(0.3)), (40.0, dep(0.3)), (40.6, soat(0.5, 0.35)),              # Má tới giường, lật mền
    (41.0, hon()), (42.2, dep(0.3)), (42.6, dep(0.3)), (43.6, dep(0.3)), (44.0, dep(0.3)),
    (50.6, pop(0.35)),
] + chuoi(lambda: pang(0.06), 0.0, 2.4, 0.33) \
  + [(BUOC[i], dep(0.10 + 0.32 * i / 12)) for i in range(13)] \
  + [(XUONG[i], dep(0.38 - 0.28 * i / 12)) for i in range(13)] \
  + chuoi(lambda: pang(0.07), 47.4, 50.6, 0.4)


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
        vi = ((tt - doi(bat)) * SR).astype(int)
        vi = vi % len(y)                                                    # bài ngắn thì lặp
        ok = tt >= doi(bat)
        g = np.interp(t_cu, [k[0] for k in kf], [k[1] for k in kf]) * 0.55
        nhac[ok] += y[vi[ok]] * g[ok]
    for t0, y in SFX:
        dat(sfx, y, doi(t0))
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
        out = os.path.join(DIR, 'muoi-ba-bac-thu.png'); t2.makeImageSnapshot().save(out, skia.kPNG); print(out)
        return
    ten = 'muoi-ba-bac-tho' if THO else 'muoi-ba-bac'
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
