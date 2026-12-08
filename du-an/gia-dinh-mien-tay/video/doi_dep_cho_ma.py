"""Tập 02 – ĐÔI DÉP CHO MÁ: dựng full video 9:16 có chuyển động (vẽ 100% bằng code skia).
    python doi_dep_cho_ma.py          → doi-dep-cho-ma.mp4 (1080x1920, 24fps)
    python doi_dep_cho_ma.py --thu    → doi-dep-cho-ma-thu.png (vài khung mỗi cảnh, duyệt nhanh)
Hình: tái dùng hàm vẽ của storyboard/sb_03.py. Thoại: am-thanh/thoai-02 (nhép miệng theo âm lượng giọng).
Nhân vật chính đổi tên Bảo → Thanh từ tập này (mã vẽ vẫn là 'bao' / 'bao_hs').
Dòng thời gian tự tính theo độ dài thật của từng câu thoại.
"""
import math
import os
import subprocess
import sys

import numpy as np
import skia
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from scipy.ndimage import uniform_filter1d

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('storyboard', 'am-thanh', 'nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
import sb_03 as SB  # noqa: E402
from sb_03 import nen, thoai, nhan_kem, sfx, no, NGAY, DEM, G1, G3, dc  # noqa: E402
from nhan_vat import ve_nv, net, to, oval, But, NV, VI_TRI_TAY  # noqa: E402
from thuoc import G_DUNG, SCALE_TRONG, L_NV, bong_chan  # noqa: E402
from phong_khach import lich_bloc  # noqa: E402
from mo_mieng import tinh_mo  # noqa: E402

W, H, FPS, SR = 1080, 1920, 24, 48000
AT = os.path.join(GOC, 'am-thanh')
TH0 = os.path.join(AT, 'thoai-02')
TH = os.path.join(TH0, 'dung')                          # bản đã chỉnh nhịp để dựng (tự tạo từ thoai-02/*.wav)
NHIP = {'ma': 'atempo=1.12', 'ut': 'atempo=1.08'}         # Má, Út nói nhanh hơn cho gọn phim


def _chuan_bi():
    os.makedirs(TH, exist_ok=True)
    for ten in os.listdir(TH0):
        if not ten.endswith('.wav'):
            continue
        vao, ra = os.path.join(TH0, ten), os.path.join(TH, ten)
        if os.path.exists(ra) and os.path.getmtime(ra) >= os.path.getmtime(vao):
            continue
        loc_ = NHIP.get(ten[:-4].split('_', 1)[1].rstrip('0123456789'))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vao] + (['-af', loc_] if loc_ else []) + [ra], check=True)


_chuan_bi()
SOUND = os.path.join(GOC, '..', 'claude_gemini_limited_animation', 'voice', 'sound')
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())


def dai(f):
    return sf.info(os.path.join(TH, f + '.wav')).duration


# ------------------------------------------------------------------ dòng thời gian (tự tính theo độ dài câu)
CANH, THOAI, MOC = [], [], {}          # CANH: (tên, bắt đầu, kết thúc) · THOAI: (giây, file) · MOC: mốc riêng từng cảnh


def canh(ten, cau, sau=0.5, toi_thieu=0.0):
    """cau = [(file, trễ so với câu trước kết thúc | ('@', giây trong cảnh))] → thêm cảnh, trả mốc từng câu (giây trong cảnh)."""
    t0 = CANH[-1][2] if CANH else 0.0
    u, m = 0.0, {}
    for f, tre in cau:
        a = tre[1] if isinstance(tre, tuple) else u + tre
        m[f] = (a, a + dai(f)); THOAI.append((t0 + a, f)); u = a + dai(f)
    CANH.append((ten, t0, t0 + max(toi_thieu, u + sau))); MOC[ten] = m
    return m


canh('mo', [('00_ma', ('@', 0.15))], sau=1.25)                                   # + khựng hình "4 ngày trước…"
canh('chan', [('01_ma', ('@', 1.1))], sau=0.4)
canh('so', [('02_ma', ('@', 0.3)), ('02_thanh', 0.3)], sau=1.3)
canh('lich', [], toi_thieu=4.0)
canh('ut', [('04_ut', ('@', 0.7)), ('04_ut2', 0.35)], sau=0.5)
canh('la', [('05_thanh', ('@', 0.8)), ('05_ma', 0.3)], sau=0.4)
canh('len_lau', [], toi_thieu=4.5)
canh('hai_so', [], toi_thieu=7.8)
canh('dep_moi', [('08_thanh', ('@', 0.9))], sau=1.1)
canh('sang', [('09_ma', ('@', 0.3))], sau=0.6)
canh('chan_moi', [], toi_thieu=1.4)
canh('sang2', [('09_ut', ('@', 0.9)), ('09_ma2', 0.35)], sau=1.5)
TONG = CANH[-1][2]
T0 = {ten: a for ten, a, _ in CANH}

VAI = {'ma': 'ma', 'thanh': 'thanh', 'ut': 'ut', 'ut2': 'ut', 'ma2': 'ma'}
MO = {f: tinh_mo(os.path.join(TH, f + '.wav'), FPS, bu=0.04) for _, f in THOAI}


def vai_cua(f):
    return VAI[f.split('_', 1)[1]]


def mo(vai, t):
    """độ mở miệng của vai ở giây t (None = không nói). Câu lồng tiếng 08 không nhép."""
    for t0, f in THOAI:
        if f != '08_thanh' and vai_cua(f) == vai and t0 <= t:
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
    return 1 if ((t + lech) % 2.9) < 0.10 else 0


def di(t, toc=1.3, lech=0.0, manh=1.0):
    p = (t + lech) * 2 * math.pi * toc; lac = math.sin(p)
    tay = {-1: (22 + 10 * lac, 80), 1: (22 - 10 * lac, 80)} if manh > 1.2 else {-1: (7 + 5 * lac, 14), 1: (7 - 5 * lac, 14)}
    return dict(chan={-1: max(0, lac) * 0.8 * manh, 1: max(0, -lac) * 0.8 * manh},
                nhun=-0.010 * manh * abs(lac), nghieng=2.5 * lac, tay=tay)


def nay(u, a, d=0.35, cao=1.0):
    k = (u - a) / d
    return math.sin(math.pi * k) * cao if 0 <= k <= 1 else 0.0


def rung_canh(c, u, a, d=0.3, bien=14):
    if a <= u < a + d:
        k = 1 - (u - a) / d
        c.translate(bien * k * math.sin(u * 90), bien * k * math.cos(u * 70))


def bat_ra(c, u, a, fn, tam=(W / 2, H / 2)):
    if u < a:
        return
    k = min(1.0, (u - a) / 0.16)
    s = 0.5 + 0.62 * k - 0.12 * max(0, min(1, (u - a - 0.16) / 0.1))
    c.save(); c.translate(*tam); c.scale(s, s); c.translate(-tam[0], -tam[1]); fn(); c.restore()


def nv(c, ma, X, t, vai=None, lech=0.0, G=G_DUNG, bong=True, **tt):
    """vẽ nhân vật + chớp mắt + nhép miệng (vai = ai đang nói: 'ma' / 'thanh' / 'ut')."""
    tt.setdefault('chop', chop(t, lech))
    tt.setdefault('cam_dt', False)
    m = mo(vai or ma, t)
    if m is not None:
        tt['mo'] = m
    if bong:
        bong_chan(c, X, G, NV[ma]['T'] * SCALE_TRONG * 0.22)
    ve_nv(c, ma, X, G, scale=SCALE_TRONG, L=L_NV, tt=tt)
    return VI_TRI_TAY[ma]


def bb(c, ten, u, f, s, x, y, tail, nhan=None, them=0.5):
    """bong bóng thoại hiện trong lúc câu `f` đang nói (+ `them` giây), bật ra lúc đầu."""
    a, b = MOC[ten][f]
    if a - 0.05 <= u < b + them:
        bat_ra(c, u, a - 0.05, lambda: thoai(c, s, x, y, tail, nhan=nhan), tam=(x, y + 48))


def tron(c, a, col=0x1A1410):
    if a > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), to((int(255 * min(1, a)) << 24) | col))


# ------------------------------------------------------------------ các cảnh
def mo_canh(c, u, t, lap=False):
    """mở bằng cao trào: Má bắt quả tang, Thanh giấu bịch sau lưng. lap=True: lặp nhanh ở cảnh 'la'."""
    a, b = MOC['mo']['00_ma']
    c.save(); rung_canh(c, u, a + 0.05, 0.3, 12)
    nen(c, DEM, G3)
    giat = nay(u, a + 0.1, 0.3, 0.012)
    dc.bich_den(c, 700, 1215, 0.62)
    nv(c, 'bao', 630, t, vai='thanh', bc='so', nghieng=4 + 3 * math.sin(t * 9) * (u > a), nhun=-giat, tay_kieu='buong')
    nv(c, 'ma', 300, t, bc='gian', tay_kieu='chong_nanh', nghieng=-3 * doan(u, a, a + 0.25), **({'mo': 1.0} if lap else {}))
    c.restore()
    if lap or a - 0.05 <= u:
        thoai(c, 'Nguyễn Gia Thanh! Mày giấu cái gì đó?', 520, 150, (330, 600), nhan='Nguyễn Gia Thanh!')
    if not lap and u > b + 0.25:                                  # khựng hình → "4 ngày trước…"
        k = doan(u, b + 0.25, b + 0.5)
        c.drawRect(skia.Rect.MakeWH(W, H), to((int(120 * k) << 24) | 0x5A4632))
        bat_ra(c, u, b + 0.35, lambda: nhan_kem(c, '4 ngày trước…', 540, 1520, 60), tam=(540, 1500))


def chan_ma(c, u, dut_luc=None, moi=False, bob=0.0):
    """cận 2 bàn chân Má mang dép kẹp (code từ k02). dut_luc: giây quai sút; moi=True: đôi dép mới."""
    nen(c, NGAY, 250, 1080, zoom=2.6)
    B = But(c, 6)
    for i, x in enumerate((380, 720)):
        dut = (dut_luc is not None and u >= dut_luc and i == 1)
        dy = -bob if i == 1 else 0
        c.save(); c.translate(0, dy)
        c.save(); c.translate(0, 2 * 1180); c.scale(1, -1)
        dc.dep_kep(c, x, 1180, 2.3, dut=dut, L=6)
        c.restore()
        B.ong([(x, -40), (x + 6, 500), (x, 1000)], 150, 0xFFA65A4C, hoa=(0xFFF2C9B0, 40, 'hoa'))
        B.khoi(oval(x, 1130, 66, 150), 0xFFE9B994)
        for k in range(5):
            B.khoi(oval(x - 46 + k * 23, 1270 + abs(k - 2) * 7, 12, 15), 0xFFE9B994)
        if not dut:
            q = skia.Path(); q.moveTo(x - 64, 1160); q.quadTo(x, 1230, x + 64, 1160)
            c.drawPath(q, net(36 + 12)); c.drawPath(q, net(36, dc.DO_DEP))
        c.restore()
    if moi:                                                       # dép mới: bóng loáng + lấp lánh
        for k, (x, y) in enumerate(((300, 1330), (800, 1300), (560, 1420))):
            s = 18 + 10 * math.sin(u * 8 + k * 2)
            c.drawLine(x - s, y, x + s, y, net(5, 0xFFFFF4C0)); c.drawLine(x, y - s, x, y + s, net(5, 0xFFFFF4C0))


def mo_(c, u, t):
    mo_canh(c, u, t)


def chan(c, u, t):
    dut = 0.55
    c.save(); rung_canh(c, u, dut, 0.25, 16)
    bob = 30 * max(0.0, math.sin((u - 2.2) * 5)) if u > 2.2 else 0.0       # ráng xỏ lại, nhón thử
    chan_ma(c, u, dut_luc=dut, bob=bob)
    c.restore()
    if dut <= u < dut + 0.9:
        bat_ra(c, u, dut, lambda: no(c, 'PHỰT!', 880, 820, 70, goc=10), tam=(880, 820))
    bb(c, 'chan', u, '01_ma', 'Còn mang được mà, mua chi cho tốn.', 540, 150, (420, 420))


def so(c, u, t):
    nen(c, NGAY, G1)
    a1, b1 = MOC['so']['02_ma']; a2, b2 = MOC['so']['02_thanh']
    dua = a1 + (b1 - a1) * 0.5                                    # "Nè, tiền ăn sáng" → đưa tiền
    ghi = u < dua - 0.3
    tay_p = (75 + 6 * math.sin(t * 22), 15) if ghi else (75 + 20 * doan(u, dua - 0.3, dua), 15 - 5 * doan(u, dua - 0.3, dua))
    tay = nv(c, 'ma', 330, t, bc='thuong', tay_kieu='buong', tay={-1: (35, 95), 1: tay_p},
             nhin=0.6 if u > dua - 0.3 else 0.0)
    c.save(); c.translate(178, 990); c.scale(0.3, 0.3); c.rotate(-6); dc.so_no_ma(c, 0, 0, 440, 600, L=8); c.restore()
    lien = b2 < u                                                 # sau khi dạ → liếc sổ, liếc dép
    nhin = -0.8 if u < b2 + 0.5 else -0.4
    tay_b = {-1: (60 + 10 * doan(u, dua, dua + 0.4), 20)}
    tb = nv(c, 'bao_hs', 780, t, vai='thanh', bc='vui' if a2 <= u < b2 + 0.2 else 'thuong', nhin=nhin,
            tay_kieu='buong', tay=tay_b, dau_dy=0.015 * doan(u, b2 + 0.5, b2 + 0.8))
    if u < dua + 0.5:                                             # tờ 20 ngàn từ tay Má → tay Thanh
        k = doan(u, dua, dua + 0.5)
        x = tay[1][0] + 40 + (tb[-1][0] - tay[1][0] - 40) * k; y = tay[1][1] - 6 + (tb[-1][1] - tay[1][1] + 6) * k
        if u >= dua - 0.6:
            dc.tien_20k(c, x, y - 60 * math.sin(math.pi * k), 0.55, L=3, goc=-6 + 12 * k)
    else:
        dc.tien_20k(c, tb[-1][0], tb[-1][1], 0.5, L=3, goc=8)
    bb(c, 'so', u, '02_ma', 'Sáu Bé thiếu hai chục… Nè, tiền ăn sáng!', 540, 150, (330, 640), nhan='tiền ăn sáng')
    bb(c, 'so', u, '02_thanh', 'Dạ, con biết rồi má!', 760, 290, (780, 640))
    if lien and u > b2 + 0.5:                                     # bong bóng nghĩ: chiếc dép đứt quai
        k = doan(u, b2 + 0.5, b2 + 0.8)
        for i, (x, y, r) in enumerate(((760, 700, 14), (720, 640, 22))):
            c.drawPath(oval(x, y, r * k, r * k), to(0xFFFFFFFF)); c.drawPath(oval(x, y, r * k, r * k), net(4))
        c.save(); c.translate(640, 470); c.scale(k, k)
        c.drawPath(oval(0, 0, 150, 120), to(0xFFFFFFFF)); c.drawPath(oval(0, 0, 150, 120), net(5))
        dc.dep_kep(c, 0, 0, 0.75, dut=True, L=3)
        c.restore()


THU = [('30', 'THỨ HAI'), ('1', 'THỨ BA'), ('2', 'THỨ TƯ'), ('3', 'THỨ NĂM')]
LAT = [0.8, 1.7, 2.6]                                              # giây xé tờ
RE = [0.25, 1.15, 2.05, 2.95]                                         # giây bụng réo


def lich(c, u, t):
    nen(c, NGAY, 700, 200, zoom=2.4)
    c.drawRect(skia.Rect.MakeWH(W, H), to(0x22000000))
    so_xe = sum(u >= x for x in LAT)
    c.save(); c.translate(540 - 85 * 3, 300); c.scale(3, 3)
    lich_bloc(c, 0, 0, *THU[min(so_xe, 3)])
    c.restore()
    for i, x in enumerate(LAT):                                   # tờ vừa xé rơi xuống, xoay
        if x <= u < x + 1.2:
            k = (u - x) / 1.2
            ngay, thu = THU[i]
            c.save(); c.translate(540 - 85 * 3 + 40 * k * (1 if i % 2 else -1) * 6, 300 + 1400 * k * k)
            c.rotate((25 if i % 2 else -25) * k * 2, 85 * 3, 100 * 3); c.scale(3, 3)
            lich_bloc(c, 0, 0, ngay, thu)
            c.restore()
    for i, x in enumerate(RE):
        if x <= u < x + 0.9:
            px, py = ((180, 1350), (850, 1420), (240, 1560), (800, 1600))[i]
            bat_ra(c, u, x, lambda: sfx(c, 'ọttt…', px, py, 40 + 14 * i, -8 + i * 6, 0xFFC0392B), tam=(px, py))


def ut(c, u, t):
    nen(c, NGAY, G1)
    a1, b1 = MOC['ut']['04_ut']; a2, b2 = MOC['ut']['04_ut2']
    nv(c, 'ma', 720, t, bc='lau_ca' if u > a1 + 1.0 else 'thuong', nhin=-0.5, tay_kieu='chong_nanh' if u > b1 else 'buong')
    vao = doan(u, 0.0, 0.75)
    x = -120 + 540 * vao
    tt = di(t, 2.4, manh=1.5) if vao < 1 else dict(nghieng=-6 + 3 * math.sin(t * 6))
    if vao >= 1:
        tt['tay'] = {1: (115, 40)} if u < a2 else {1: (80, 0)}    # kéo áo Má → chìa tay xin kẹo
    nv(c, 'ut', x, t, bc='vui' if u > a2 - 0.1 else 'lau_ca', **tt)
    bb(c, 'ut', u, '04_ut', 'Tối nào anh Hai cũng chui gầm cầu thang á!', 540, 150, (440, 900), nhan='gầm cầu thang')
    if a1 + (b1 - a1) * 0.55 <= u < b1 + 0.5:
        thoai(c, '…Mà ảnh hổng có ăn bánh mì nữa!', 540, 280, (420, 900), nhan='hổng có ăn bánh mì')
    bb(c, 'ut', u, '04_ut2', 'Má cho em cục kẹo nghen!', 540, 280, (420, 900), nhan='cục kẹo')


def la(c, u, t):
    if u < 0.5:                                                   # lặp nhanh khung mở đầu để nối mạch
        mo_canh(c, MOC['mo']['00_ma'][0] + 0.5, t, lap=True)
        return
    a1, b1 = MOC['la']['05_thanh']; a2, b2 = MOC['la']['05_ma']
    len_lau = a2 + (b2 - a2) * 0.45
    c.save(); rung_canh(c, u, len_lau, 0.3, 14)
    nen(c, DEM, G3)
    dc.bich_den(c, 700, 1215, 0.62)
    gai = 0.04 * math.sin(t * 14)
    nv(c, 'bao', 630, t, vai='thanh', bc='cuoi_guong' if u < b1 + 0.3 else 'so', tay_kieu='gai_gay', nghieng=-6 + 30 * gai)
    tay_m = {1: (110 + 40 * doan(u, len_lau - 0.2, len_lau), 10)} if u > a2 else {}
    nv(c, 'ma', 300, t, bc='gian' if u > a2 - 0.2 else 'lau_ca', tay_kieu='chong_nanh' if u < a2 else 'buong', tay=tay_m or None)
    c.restore()
    bb(c, 'la', u, '05_thanh', 'Dạ… dạ đồ chơi…', 700, 150, (640, 620))
    bb(c, 'la', u, '05_ma', 'Tiền ăn sáng mà đem mua đồ chơi hả?', 540, 150, (330, 600))
    if len_lau <= u:
        bat_ra(c, u, len_lau, lambda: thoai(c, 'Lên lầu! Mai hổng có tiền ăn sáng luôn!', 540, 280, (330, 600),
                                            nhan='hổng có tiền ăn sáng'), tam=(540, 330))


BUOC = [0.5, 0.85, 1.2, 1.55, 1.9, 2.25, 3.35, 3.65, 3.95, 4.25]   # tiếng dép (2.25→3.35: dừng một nhịp)


def len_lau(c, u, t):
    nen(c, DEM, G3)
    dat_bich = 1.0
    if u < dat_bich:                                              # bịch theo tay Thanh rồi đặt lên bậc thang
        k = doan(u, 0.3, dat_bich)
        dc.bich_den(c, 700 + 60 * k, 1215 - 253 * k, 0.62 - 0.12 * k)
    else:
        dc.bich_den(c, 760, 962, 0.5)
    nv(c, 'ma', 300, t, bc='gian' if u < 1.6 else 'cui_dau', tay_kieu='buong' if u < 1.3 else 'chong_nanh',
       tay={1: (85, 10)} if u < 1.3 else None)
    di_ = doan(u, 1.0, 2.25)
    x = 630 + 520 * di_
    tt = di(t, 1.2, manh=0.9) if 1.0 < u < 2.25 else {}
    tt.update(bc='cui_dau', dau_dy=0.02, nghieng=tt.get('nghieng', 0) + 6)
    if x < 1180:
        nv(c, 'bao', x, t, vai='thanh', tay_kieu='buong', **tt)
    for x_ in BUOC:
        if x_ <= u < x_ + 0.45 and x_ > 2.0:
            sfx(c, 'lẹp xẹp…', 820, 330 if x_ < 3 else 420, 40, -10)


HIEN = (2.5, 3.7, 4.7, 5.9)                                         # giây hiện từng dòng tập (dòng cuối = '0 đồng')


def hai_so(c, u, t):
    nen(c, DEM, G3)
    tron(c, 0.69 * doan(u, 0.0, 0.4), 0x2A221E)
    vao = doan(u, 0.2, 0.7)
    zoom = doan(u, 1.5, 2.2)
    # sổ nợ của Má: trượt ra trái khi zoom
    c.save(); c.translate(-700 * zoom, 300 * (1 - vao)); c.rotate(-5, 250, 900)
    dc.so_no_ma(c, 40, 560, 420, 600); c.restore()
    # tập của Thanh: phóng to ra giữa
    s = 1 + 0.65 * zoom
    x = 500 + (540 - 260 * s - 500) * zoom; y = 500 + (330 - 500) * zoom
    hien = sum(u >= a for a in HIEN)
    c.save(); c.translate(0, 300 * (1 - vao)); c.translate(x, y); c.rotate(3 * (1 - zoom)); c.scale(s, s)
    dc.tap_bao(c, 0, 0, 520, 660, hien=hien); c.restore()


def dep_moi(c, u, t):
    z = 1 + 0.10 * doan(u, 0.0, MOC['dep_moi']['08_thanh'][1] + 1.0)
    c.save(); c.translate(540, 1050); c.scale(z, z); c.translate(-540, -1050)
    nen(c, DEM, G3)
    run = 1.6 * math.sin(t * 13) * (u > 1.5)                      # vai run run
    nv(c, 'ma', 520, t, bc='khoc_nen', nghieng=-4 + run, tay_kieu='om_gau')
    len_ = doan(u, 0.0, 0.8)
    dc.doi_dep_moi(c, 520, 1250 - 200 * len_, 0.48, L=3)
    c.restore()
    bb(c, 'dep_moi', u, '08_thanh', '(Thanh) Má mang đi, hổng sợ đứt quai nữa.', 540, 150, (760, 300), them=1.0)


def sang(c, u, t):
    nen(c, NGAY, G1)
    a, b = MOC['sang']['09_ma']
    nv(c, 'ut', 150, t, bc='vui', nghieng=2 * math.sin(t * 3))
    dc.keo(c, 200, 1150, 0.9)
    dua = doan(u, b - 0.3, b + 0.2)
    tay = nv(c, 'ma', 440, t, bc='vui', tay_kieu='buong', tay={1: (78 + 30 * dua, 10)})
    nhan_ = doan(u, b, b + 0.3)
    tb = nv(c, 'bao_hs', 820, t, vai='thanh', bc='vui', nhin=-0.7, tay_kieu='buong', tay={-1: (70 + 30 * nhan_, 15)})
    if u < b + 0.15:
        dc.banh_mi(c, tay[1][0] + 60, tay[1][1] - 10, 0.75, L=3, goc=-6)
        dc.banh_mi(c, tay[1][0] + 70, tay[1][1] + 24, 0.75, L=3, goc=4)
    else:
        dc.banh_mi(c, tb[-1][0] - 20, tb[-1][1] - 10, 0.75, L=3, goc=-170)
        dc.banh_mi(c, tb[-1][0] - 30, tb[-1][1] + 24, 0.75, L=3, goc=176)
    bb(c, 'sang', u, '09_ma', 'Ăn sáng hết hai ổ cho Má, nghe hông!', 540, 150, (440, 640), nhan='hai ổ')


def chan_moi(c, u, t):
    chan_ma(c, u, moi=True)
    bat_ra(c, u, 0.15, lambda: nhan_kem(c, 'Dép mới của Má', 540, 420, 52), tam=(540, 400))


def sang2(c, u, t):
    nen(c, NGAY, G1)
    a1, b1 = MOC['sang2']['09_ut']; a2, b2 = MOC['sang2']['09_ma2']
    chay = doan(u, 0.0, 0.9)                                      # Thanh cười nhe răng, chạy ra khỏi khung
    if chay < 1:
        tt = di(t, 2.4, manh=1.6)
        nv(c, 'bao_hs', 820 + 450 * chay, t, vai='thanh', bc='vui', tay_kieu='buong', **tt)
    quay = doan(u, a1 + 0.3, b1 + 0.2)
    nv(c, 'ut', 330, t, bc='ngac_nhien' if u > a1 - 0.2 else 'vui', nghieng=6 * quay)
    dc.keo(c, 380, 1150, 0.9)
    nv(c, 'ma', 640, t, bc='khoc_nen' if u > 0.6 else 'vui', nghieng=8 * quay, tay_kieu='buong',
       tay={-1: (150, 150)} if u > b1 else None)
    bb(c, 'sang2', u, '09_ut', 'Sao Má khóc dị?', 330, 150, (330, 1000), them=1.2)
    bb(c, 'sang2', u, '09_ma2', 'Bụi… bụi vô mắt!', 700, 290, (640, 620), nhan='bụi vô mắt', them=2.0)
    het = TONG - T0['sang2']
    tron(c, doan(u, het - 0.6, het), 0x1A1410)


HAM = dict(mo=mo_, chan=chan, so=so, lich=lich, ut=ut, la=la, len_lau=len_lau, hai_so=hai_so, dep_moi=dep_moi,
           sang=sang, chan_moi=chan_moi, sang2=sang2)


def khung(c, t):
    for ten, a, b in CANH:
        if a <= t < b or (ten == CANH[-1][0] and t >= a):
            c.clear(0xFFFFFFFF)
            c.save(); HAM[ten](c, t - a, t); c.restore()
            if 0 < a and t - a < 0.25 and ten not in ('la', 'chan_moi'):     # chỉ mờ chồng nhẹ khi đổi cảnh
                tron(c, 0.5 * (1 - (t - a) / 0.25))
            if ten == 'la' and 0.5 <= t - a < 0.62:              # chớp trắng khi thoát khung lặp
                c.drawRect(skia.Rect.MakeWH(W, H), to(0xA0FFFFFF))
            return


# ------------------------------------------------------------------ âm thanh
def doc(f):
    y, sr = sf.read(f, dtype='float32')
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR); y = resample_poly(y, SR // g, sr // g).astype(np.float32)
    return y


def loc(y, kieu, f):
    return sosfilt(butter(4, f, kieu, fs=SR, output='sos'), y).astype(np.float32)


R = np.random.default_rng(2)


def phut():
    """quai dép sút: tiếng 'bựt' cao su + bật dây."""
    n = int(0.25 * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [300, 2500]) * np.exp(-t / 0.015)
    y += 0.6 * np.sin(2 * np.pi * (220 * np.exp(-t / 0.08) + 90) * t) * np.exp(-t / 0.06)
    return (y * 0.6).astype(np.float32)


def bung_re(manh):
    """bụng réo 'ọttt': tiếng ục ục trầm, cao độ lượn, có nhịp sôi."""
    d = 0.6 + 0.25 * manh; n = int(d * SR); t = np.arange(n) / SR
    f = 90 + 70 * np.sin(2 * np.pi * 1.3 * t) + 40 * manh * t / d
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * t) ** 2)
    y += 0.3 * loc(R.standard_normal(n), 'bandpass', [80, 400])
    env = np.sin(np.pi * t / d) ** 0.7
    return (y * env * (0.25 + 0.15 * manh)).astype(np.float32)


def lat_giay():
    n = int(0.35 * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [1500, 7000]) * np.sin(np.pi * t / t[-1]) ** 2
    return (y * 0.25).astype(np.float32)


def dep_bac(nhe=1.0):
    """dép lẹp xẹp lên bậc: 'bẹp' đế cao su + gõ gỗ."""
    n = int(0.16 * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [200, 1800]) * np.exp(-t / 0.02)
    y += 0.5 * np.sin(2 * np.pi * 140 * t) * np.exp(-t / 0.04)
    return (y * 0.45 * nhe).astype(np.float32)


def but_chi(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [2500, 8000]) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t)))
    return (y * 0.06 * np.sin(np.pi * t / d)).astype(np.float32)


def vut_lui():
    """whoosh tua ngược (quay lại 4 ngày trước / lặp khung)."""
    n = int(0.6 * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [400, 3000]) * (t / t[-1]) ** 2
    return (y * 0.30).astype(np.float32)


def de_dem(d):
    """dế kêu ban đêm (rất nhỏ)."""
    n = int(d * SR); t = np.arange(n) / SR
    nhip = (np.sin(2 * np.pi * 28 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)
    return (np.sin(2 * np.pi * 4600 * t) * nhip * 0.015).astype(np.float32)


def am_thanh(wav):
    import tron_am as TA
    mix = np.zeros(int(TONG * SR) + SR, dtype=np.float32)

    def dat(y, t0, vol=1.0):
        i = int(t0 * SR); y = y[:max(0, len(mix) - i)]; mix[i:i + len(y)] += y * vol

    def nhac(y, tu, t0, t1, vol, vol_nho, mo_=0.3, tat=1.2):
        y = y[int(tu * SR):][:int((t1 - t0) * SR)]
        g = np.full(len(y), vol, dtype=np.float32)
        for a0, f in THOAI:
            d_ = dai(f)
            if t0 - d_ < a0 < t1:
                g[max(0, int((a0 - t0 - 0.2) * SR)):max(0, int((a0 - t0 + d_ + 0.3) * SR))] = vol_nho
        g = uniform_filter1d(g, int(0.25 * SR))
        g[:int(mo_ * SR)] *= np.linspace(0, 1, int(mo_ * SR))
        g[-int(tat * SR):] *= np.linspace(1, 0, int(tat * SR))
        dat(y * g, t0)

    # nhạc: vui nhẹ ban ngày (cảnh 1–4) · im + dế ban đêm · nhạc cảm động tự sáng tác (cảnh 7→hết)
    vui = doc(os.path.join(SOUND, 'Silent Partner - Dog Park.mp3'))
    nhac(vui, 0.0, T0['chan'], T0['la'], 0.16, 0.05, mo_=0.6, tat=0.8)
    cd = doc(os.path.join(AT, 'nhac', 'nhac-cam-dong.wav'))
    t_0dong = T0['hai_so'] + HIEN[-1]
    nhac(cd, 0.0, T0['hai_so'] + 0.3, t_0dong, 0.20, 0.20, mo_=1.5, tat=0.15)      # tắt một nhịp ở "0 đồng"
    nhac(cd, 3.6, t_0dong + 1.3, TONG, 0.26, 0.11, mo_=0.8, tat=1.6)
    for a, b in ((0, T0['chan']), (T0['la'], T0['dep_moi'])):    # dế đêm ở góc 3
        dat(de_dem(b - a), a)
    # thoại
    for t0, f in THOAI:
        y = TA.lam_ro(doc(os.path.join(TH, f + '.wav')))
        if f == '08_thanh':
            y = y * 0.75                                          # lồng tiếng: nhỏ, gần
        dat(y, t0)
    # sfx
    dat(vut_lui(), MOC['mo']['00_ma'][1] + 0.2)
    dat(phut(), T0['chan'] + 0.55)
    for i, x in enumerate(RE):
        dat(bung_re(i / 3), T0['lich'] + x)
    for x in LAT:
        dat(lat_giay(), T0['lich'] + x - 0.05)
    dat(vut_lui(), T0['la'] - 0.15, 0.7)
    for k, x in enumerate(BUOC):
        dat(dep_bac(1.0 if x < 3 else 0.7), T0['len_lau'] + x)
    dat(lat_giay(), T0['hai_so'] + 0.25)
    for a in HIEN:
        dat(but_chi(0.8), T0['hai_so'] + a - 0.1)
    mix = mix[:int(TONG * SR)]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    sf.write(wav, mix, SR)


# ------------------------------------------------------------------ xuất
def main():
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    if '--thu' in sys.argv:
        tw, th, cot = 270, 480, 8
        diem = []
        for ten, a, b in CANH:
            diem += [a + (b - a) * k for k in (0.3, 0.8)]
        t2 = skia.Surface(tw * cot, th * math.ceil(len(diem) / cot)); c2 = t2.getCanvas(); c2.clear(0xFFFFFFFF)
        for i, t in enumerate(diem):
            khung(s.getCanvas(), t)
            c2.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH((i % cot) * tw, (i // cot) * th, tw, th), SB.LOC)
        out = os.path.join(DIR, 'doi-dep-cho-ma-thu.png'); t2.makeImageSnapshot().save(out, skia.kPNG); print(out)
        for ten, a, b in CANH:
            print(f'{ten:10s} {a:5.1f} - {b:5.1f}')
        return
    wav = os.path.join(DIR, 'doi-dep-cho-ma.wav'); am_thanh(wav)
    out = os.path.join(DIR, 'doi-dep-cho-ma.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19',
                           '-preset', 'medium', '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', out],
                          stdin=subprocess.PIPE)
    n = int(TONG * FPS)
    for i in range(n):
        khung(s.getCanvas(), i / FPS)
        ff.stdin.write(s.makeImageSnapshot().tobytes())
        if i % 120 == 0:
            print(f'{i}/{n}', flush=True)
    ff.stdin.close(); ff.wait(); print(out, round(TONG, 1), 's')


if __name__ == '__main__':
    main()
