"""Tập 02 – ĐÔI DÉP CHO MÁ (bản 3, 30/11): dựng full video 9:16 có chuyển động, vẽ 100% bằng code skia.
    python doi_dep_cho_ma_v3.py          → doi-dep-cho-ma-v3.mp4 (1080x1920, 24fps)
    python doi_dep_cho_ma_v3.py --thu    → doi-dep-cho-ma-v3-thu.png (2 khung mỗi cảnh, duyệt nhanh)
Hình: theo storyboard/sb_04.py (kịch bản kich-ban/02-doi-dep-cho-ma-v3.md).
Thoại: ElevenLabs (am-thanh/elevenlabs/tap02/*.mp3 → đã cắt lặng ở am-thanh/thoai-02v3/*.wav).
  Thanh = "Nam" Bến Tre · Má = Lam Vy · dì Năm = Phương Loan · Út = Thảo.
  Câu nào chưa có file thì tự bỏ qua (dòng thời gian tự co lại) – thêm file vào là render lại.
LUẬT HƯỚNG: trái = ra đường/đi học, phải = cầu thang (góc 3). Xe bánh mì đi từ PHẢI sang TRÁI.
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
import sb_04 as S  # noqa: E402
from sb_04 import nen, thoai, sfx, no, NGAY, DEM, G1, G3, dc, k_sau, bac, tay_vin, Y_TUONG, THEM_G, TT_SANG, TT_CHIEU  # noqa: E402
from nhan_vat import ve_nv, net, to, oval, But, NV, VI_TRI_TAY  # noqa: E402
from thuoc import G_DUNG, SCALE_TRONG, SCALE_NGOAI, L_NV, bong_chan, TUONG_SAN  # noqa: E402
from phong_khach import lich_bloc  # noqa: E402
from mo_mieng import tinh_mo  # noqa: E402

W, H, FPS, SR = 1080, 1920, 24, 48000
AT = os.path.join(GOC, 'am-thanh')
TH = os.path.join(AT, 'thoai-02v3')
SOUND = os.path.join(GOC, '..', 'claude_gemini_limited_animation', 'voice', 'sound')


def co(f):
    return os.path.exists(os.path.join(TH, f + '.wav'))


def dai(f):
    return sf.info(os.path.join(TH, f + '.wav')).duration


# ------------------------------------------------------------------ dòng thời gian (tự tính theo độ dài câu)
CANH, THOAI, MOC = [], [], {}


def canh(ten, cau, sau=0.5, toi_thieu=0.0):
    """cau = [(file, trễ sau câu trước | ('@', giây trong cảnh))]. Câu chưa có file thì bỏ qua."""
    t0 = CANH[-1][2] if CANH else 0.0
    u, m = 0.0, {}
    for f, tre in cau:
        if not co(f):
            continue
        a = tre[1] if isinstance(tre, tuple) else u + tre
        a = max(a, u + 0.15) if isinstance(tre, tuple) and u > 0 else a
        m[f] = (a, a + dai(f)); THOAI.append((t0 + a, f)); u = a + dai(f)
    CANH.append((ten, t0, t0 + max(toi_thieu, u + sau))); MOC[ten] = m
    return m


canh('chan', [('01_thanh', ('@', 0.8)), ('01_ma', 0.25)], sau=0.4)
canh('tien', [('02_ma', ('@', 0.3)), ('02_thanh', 0.25)], sau=1.3)
canh('lich', [], toi_thieu=3.7)
canh('xe', [('04_dinam', ('@', 0.3)), ('04_ma', ('@', 3.2)), ('04_dinam2', 0.3), ('04_ma2', 0.4)], sau=1.1)
canh('la', [('05_ma', ('@', 0.8)), ('05_thanh', 0.25), ('05_ma2', 0.25)], sau=0.6)
canh('len_lau', [], toi_thieu=5.0)
canh('ut', [('07_ut', ('@', 1.9)), ('07_ut2', 0.3)], sau=0.5)
canh('gam', [], toi_thieu=3.5)
canh('giay', [], toi_thieu=6.2)
canh('dep', [('10_thanh', ('@', 0.9))], sau=1.4)
canh('cuoi', [('11_dinam', ('@', 0.2)), ('11_ma', ('@', 3.0)), ('11_ma2', ('@', 5.2)), ('11_ut', ('@', 8.9)), ('11_ma3', 0.25)],
     sau=1.9)
TONG = CANH[-1][2]
T0 = {ten: a for ten, a, _ in CANH}

VAI = {'thanh': 'thanh', 'ma': 'ma', 'dinam': 'di_nam', 'ut': 'ut'}
MO = {f: tinh_mo(os.path.join(TH, f + '.wav'), FPS, bu=0.04) for _, f in THOAI}


def vai_cua(f):
    return VAI[f.split('_', 1)[1].rstrip('0123456789')]


def mo(vai, t):
    """độ mở miệng của vai ở giây t (None = không nói). Câu lồng tiếng 10_thanh và câu Thanh ngoài khung 01 không nhép."""
    for t0, f in THOAI:
        if f in ('10_thanh', '01_thanh') or vai_cua(f) != vai or t0 > t:
            continue
        i = int((t - t0) * FPS)
        if i < len(MO[f]) and MO[f][i] > 0:
            return MO[f][i]
    return None


def moc(ten, f, mac=None):
    """(bắt đầu, kết thúc) câu f trong cảnh; câu thiếu file thì trả mốc dự phòng mac."""
    return MOC[ten].get(f, mac or (-9, -9))


# ------------------------------------------------------------------ tiện ích chuyển động
def muot(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def doan(u, a, b):
    return muot((u - a) / (b - a)) if b > a else float(u >= a)


def lerp(a, b, k):
    return a + (b - a) * k


def chop(t, lech=0.0):
    return 1 if ((t + lech) % 2.9) < 0.10 else 0


def di(t, toc=1.3, lech=0.0, manh=1.0):
    p = (t + lech) * 2 * math.pi * toc; lac = math.sin(p)
    tay = {-1: (22 + 10 * lac, 80), 1: (22 - 10 * lac, 80)} if manh > 1.2 else {-1: (7 + 5 * lac, 14), 1: (7 - 5 * lac, 14)}
    return dict(chan={-1: max(0, lac) * 0.8 * manh, 1: max(0, -lac) * 0.8 * manh},
                nhun=-0.010 * manh * abs(lac), nghieng=2.5 * lac, tay=tay)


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


def _tt(ma, t, vai, lech, tt):
    tt.setdefault('chop', chop(t, lech))
    tt.setdefault('cam_dt', False)
    m = mo(vai or ma, t)
    if m is not None:
        tt['mo'] = m
    return tt


def nv(c, ma, X, t, vai=None, lech=0.0, G=G_DUNG, s=None, **tt):
    """nhân vật trong nhà (cỡ theo độ sâu sàn) + chớp mắt + nhép miệng."""
    return S.nv(c, ma, X, _tt(ma, t, vai, lech, tt), G=G, s=s)


def ngv(c, ma, X, t, vai=None, lech=0.0, G=G_DUNG, **tt):
    """nhân vật ngoài trời trước tiệm (dì Năm tự đội nón lá)."""
    return S.ngoai(c, ma, X, _tt(ma, t, vai, lech, tt), G=G)


HIEN_BONG = False


def bb(c, ten, u, f, s, x, y, tail, nhan=None, them=0.5):
    """bong bóng thoại hiện trong lúc câu f đang nói (+ them giây), bật ra lúc đầu."""
    if not HIEN_BONG or f not in MOC[ten]:                      # 30/11: người dùng bỏ bong bóng thoại
        return
    a, b = MOC[ten][f]
    if a - 0.05 <= u < b + them:
        bat_ra(c, u, a - 0.05, lambda: thoai(c, s, x, y, tail, nhan=nhan), tam=(x, y + 48))


def tron(c, a, col=0x1A1410):
    if a > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), to((int(255 * min(1, a)) << 24) | col))


def lap_lanh(c, u, pts, col=0xFFFFF4C0):
    for k, (x, y) in enumerate(pts):
        s = 14 + 9 * math.sin(u * 8 + k * 2)
        c.drawLine(x - s, y, x + s, y, net(5, col)); c.drawLine(x, y - s, x, y + s, net(5, col))


# ------------------------------------------------------------------ C1 · quai dép sút (cận chân)
DUT = 0.55


def chan(c, u, t):
    c.save(); rung_canh(c, u, DUT, 0.25, 16)
    nen(c, NGAY, 250, 1080, zoom=2.6)
    B = But(c, 6)
    bob = 30 * max(0.0, math.sin((u - 2.4) * 5)) if u > 2.4 else 0.0       # ráng xỏ lại, nhón thử
    for i, x in enumerate((380, 720)):
        dut = (u >= DUT and i == 1)
        c.save(); c.translate(0, -bob if i == 1 else 0)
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
    c.restore()
    if DUT <= u < DUT + 0.9:
        bat_ra(c, u, DUT, lambda: no(c, 'PHỰT!', 880, 820, 70, goc=10), tam=(880, 820))
    bb(c, 'chan', u, '01_thanh', 'Má ơi, dép má đứt rồi, má đi mua dép mới đi!', 540, 150, (900, 60), nhan='mua dép mới')
    bb(c, 'chan', u, '01_ma', 'Còn mang được mà, mua chi cho tốn.', 540, 330, (420, 520))


# ------------------------------------------------------------------ C2 · tiền ăn sáng
def tien(c, u, t):
    nen(c, NGAY, G1)
    a1, b1 = moc('tien', '02_ma'); a2, b2 = moc('tien', '02_thanh')
    dua = a1 + (b1 - a1) * 0.35
    k = doan(u, dua - 0.3, dua)
    tay = nv(c, 'ma', 400, t, bc='thuong', tay_kieu='buong', tay={1: (40 + 35 * k, 15)}, nhin=0.6 * k)
    nhan_ = doan(u, dua, dua + 0.4)
    lien = u > b2 + 0.3
    tb = nv(c, 'bao_hs', 760, t, vai='thanh', bc='vui' if a2 <= u < b2 + 0.2 else ('cui_dau' if lien else 'thuong'),
            nhin=-0.8, tay_kieu='buong', tay={-1: (40 + 25 * nhan_, 20)}, nghieng=-6 * lien, dau_dy=0.012 * lien)
    if u < dua + 0.5:                                           # tờ 20 ngàn từ tay Má → tay Thanh
        kk = doan(u, dua, dua + 0.5)
        if u >= dua - 0.6:
            x = lerp(tay[1][0] + 40, tb[-1][0], kk); y = lerp(tay[1][1] - 6, tb[-1][1], kk)
            dc.tien_20k(c, x, y - 50 * math.sin(math.pi * kk), 0.55, L=3, goc=-6 + 12 * kk)
    else:
        dc.tien_20k(c, tb[-1][0], tb[-1][1], 0.5, L=3, goc=8)
    bb(c, 'tien', u, '02_ma', 'Nè, tiền ăn sáng, ăn cho no nghen.', 540, 150, (400, 640), nhan='tiền ăn sáng')
    bb(c, 'tien', u, '02_thanh', 'Dạ, con biết rồi má!', 760, 300, (760, 660))
    if lien:                                                    # Thanh liếc đôi dép đứt quai → bong bóng nghĩ
        kk = doan(u, b2 + 0.3, b2 + 0.6)
        c.drawPath(oval(372, G_DUNG - 6, 70, 22), net(5, (int(0xCC * kk) << 24) | 0xC0392B))
        for x, y, r in ((730, 720, 14), (690, 660, 22)):
            c.drawPath(oval(x, y, r * kk, r * kk), to(0xFFFFFFFF)); c.drawPath(oval(x, y, r * kk, r * kk), net(4))
        c.save(); c.translate(600, 500); c.scale(kk, kk)
        c.drawPath(oval(0, 0, 150, 120), to(0xFFFFFFFF)); c.drawPath(oval(0, 0, 150, 120), net(5))
        dc.dep_kep(c, 0, 0, 0.75, dut=True, L=3)
        c.restore()


# ------------------------------------------------------------------ C3 · lịch lật 4 ngày
THU = [('30', 'THỨ HAI'), ('1', 'THỨ BA'), ('2', 'THỨ TƯ'), ('3', 'THỨ NĂM')]
LAT = [0.8, 1.7, 2.6]
RE = [0.25, 1.15, 2.05, 2.95]


def lich(c, u, t):
    nen(c, NGAY, 700, 200, zoom=2.4)
    c.drawRect(skia.Rect.MakeWH(W, H), to(0x22000000))
    so_xe = sum(u >= x for x in LAT)
    c.save(); c.translate(540 - 85 * 3, 300); c.scale(3, 3); lich_bloc(c, 0, 0, *THU[min(so_xe, 3)]); c.restore()
    for i, x in enumerate(LAT):
        if x <= u < x + 1.2:
            k = (u - x) / 1.2
            c.save(); c.translate(540 - 85 * 3 + 40 * k * (1 if i % 2 else -1) * 6, 300 + 1400 * k * k)
            c.rotate((25 if i % 2 else -25) * k * 2, 85 * 3, 100 * 3); c.scale(3, 3)
            lich_bloc(c, 0, 0, *THU[i]); c.restore()
    for i, x in enumerate(RE):
        if x <= u < x + 0.9:
            px, py = ((180, 1350), (850, 1420), (240, 1560), (800, 1600))[i]
            bat_ra(c, u, x, lambda: sfx(c, 'ọttt…', px, py, 40 + 14 * i, -8 + i * 6, 0xFFC0392B), tam=(px, py))


# ------------------------------------------------------------------ C4 · xe bánh mì (chiều thứ Năm, trước tiệm)
XE_DEN = 2.6                                                    # giây xe dừng


def xe_vi_tri(u, x_dau, x_cuoi, a, b):
    return lerp(x_dau, x_cuoi, doan(u, a, b))


def xe(c, u, t):
    a2, b2 = moc('xe', '04_dinam2'); a3, b3 = moc('xe', '04_ma2')
    zoom = 1 + 0.35 * doan(u, a3 - 0.05, a3 + 0.25)             # khựng "…Hả?" → đẩy máy vào mặt Má
    c.save(); c.translate(780, 900); c.scale(zoom, zoom); c.translate(-780, -900)
    nen(c, TT_CHIEU, 0)
    x = xe_vi_tri(u, 1150, 60, 0.0, XE_DEN)
    dang_di = u < XE_DEN
    xd = S.xe(c, x)
    # dì Năm: đẩy xe (đi), dừng thì kẹp bánh đưa sang PHẢI cho Má
    dua = doan(u, a2 + 0.6, a2 + 1.2)
    tt = di(t, 1.1) if dang_di else {}
    if not dang_di:
        tt['tay'] = {1: (40 + 60 * dua, 20)}
    tay_d = ngv(c, 'di_nam', xd, t, vai='di_nam', lech=0.7, bc='vui' if u < a2 + 1.5 else 'thuong', nhin=0.7 * (not dang_di), **tt)
    # Má: từ trong tiệm (thềm) bước ra cửa, đứng bên PHẢI dì Năm
    ra = doan(u, 1.8, 2.8)
    gm = lerp(THEM_G, G_DUNG, ra)
    tt_m = di(t, 1.3) if 1.8 < u < 2.8 else {}
    cam = u > a2 + 1.2                                          # Má đã cầm ổ bánh mì
    tt_m['tay'] = {-1: (80, 10)} if u > a2 + 0.8 else ({1: (150, 20)} if 2.8 < u < 4.2 else tt_m.get('tay'))
    bc = 'ngac_nhien' if u > a3 - 0.1 else ('thuong' if u > a2 + 2.0 else 'vui')
    tt_m['nghieng'] = tt_m.get('nghieng', 0) + 6 * (u > a3)
    tay_m = ngv(c, 'ma', lerp(820, 790, ra), t, G=gm, bc=bc, nhin=-0.8 if u > 2.8 else 0.0,
                **{k: v for k, v in tt_m.items() if v is not None})
    if u >= a2 + 0.6:                                           # ổ bánh mì: tay dì → tay Má
        if not cam:
            dc.banh_mi(c, tay_d[1][0] + 30, tay_d[1][1] - 6, 0.35, L=3, goc=4)
        else:
            dc.banh_mi(c, tay_m[-1][0] - 10, tay_m[-1][1] - 6, 0.35, L=3, goc=-8)
    c.restore()
    if dang_di:
        for k in range(2):                                      # leng keng chuông xe
            if (u * 2.5 + k * 0.5) % 1 < 0.35:
                sfx(c, 'leng keng', xd + 40, 1050 - k * 50, 30, -8, 0xFF8A6A3A)
    bb(c, 'xe', u, '04_dinam', 'Bánh mì đây! Bánh mì nóng giòn đây!', 560, 150, (min(xd, 900), 980), nhan='Bánh mì đây!', them=0.3)
    bb(c, 'xe', u, '04_ma', 'Dì Năm ơi, bán con một ổ!', 600, 330, (800, 980))
    bb(c, 'xe', u, '04_dinam2', 'Nè con. Ủa, mà cháu Thanh tuần nay sao hổng ghé mua bánh mì vậy con?', 540, 150,
       (560, 980), nhan='hổng ghé mua bánh mì', them=1.0)
    bb(c, 'xe', u, '04_ma2', '…Hả?', 820, 520, (800, 760), them=1.2)


# ------------------------------------------------------------------ C5 · la oan (tối, góc 3)
def la(c, u, t):
    a1, b1 = moc('la', '05_ma'); a2, b2 = moc('la', '05_thanh'); a3, b3 = moc('la', '05_ma2')
    c.save(); rung_canh(c, u, a3 + 0.05, 0.3, 14)
    nen(c, DEM, G3)
    gai = 0.04 * math.sin(t * 14) * (a2 <= u)
    nv(c, 'bao', 640, t, vai='thanh', bc='cuoi_guong' if a2 <= u < b2 + 0.4 else ('so' if u > a1 else 'thuong'),
       tay_kieu='gai_gay' if u >= a2 else 'buong', nghieng=-6 + 30 * gai)
    nv(c, 'ma', 300, t, bc='gian' if u > a1 - 0.2 else 'thuong', tay_kieu='chong_nanh',
       tay={1: (150, 10)} if u > a3 else None)
    c.restore()
    if 0.3 <= u < 1.2:
        bat_ra(c, u, 0.3, lambda: sfx(c, 'ọttt…', 760, 1080, 46, -10, 0xFFC0392B), tam=(760, 1080))
    bb(c, 'la', u, '05_ma', 'Nguyễn Gia Thanh! Tiền ăn sáng mày đem đi đâu?', 540, 150, (330, 640), nhan='Nguyễn Gia Thanh!')
    bb(c, 'la', u, '05_thanh', 'Dạ… dạ con mua đồ chơi…', 700, 150, (640, 660))
    bb(c, 'la', u, '05_ma2', 'Lên lầu! Mai hổng có tiền ăn sáng luôn!', 540, 150, (330, 640), nhan='hổng có tiền ăn sáng', them=0.8)


# ------------------------------------------------------------------ C6 · lặng lẽ lên lầu (cầu thang PHẢI)
BAC_T = [1.75, 2.1, 2.45, 3.55, 3.9, 4.25, 4.6]                  # giây đặt chân lên bậc 0..6 (2.45→3.55 dừng một nhịp)


def len_lau(c, u, t):
    nen(c, DEM, G3)
    nv(c, 'ma', 280, t, bc='gian' if u < 1.5 else 'cui_dau', nhin=0.8, tay_kieu='chong_nanh' if u < 2.6 else 'buong')
    s_xa = SCALE_TRONG * k_sau(Y_TUONG)
    x0b, _ = bac(0)
    if u < BAC_T[0]:                                            # đi từ giữa phòng vào chân cầu thang (xa máy → nhỏ dần)
        k = doan(u, 0.3, BAC_T[0])
        G = lerp(G_DUNG, Y_TUONG, k)
        tt = di(t, 1.2, manh=0.9) if 0.3 < u else {}
        tt.update(bc='cui_dau', dau_dy=0.02)
        nv(c, 'bao', lerp(640, x0b - 30, k), t, G=G, s=SCALE_TRONG * k_sau(G), tay_kieu='buong', **tt)
    else:
        i = sum(u >= x for x in BAC_T) - 1
        xb, yb = bac(i)
        nhac = 0.0
        if i + 1 < len(BAC_T):                                  # nhấc chân lên bậc kế
            nhac = doan(u, BAC_T[i + 1] - 0.25, BAC_T[i + 1])
            xn, yn = bac(i + 1); xb, yb = lerp(xb, xn, nhac), lerp(yb, yn, nhac)
        dung = BAC_T[2] + 0.2 < u < BAC_T[3] - 0.25
        tt = dict(bc='cui_dau', dau_dy=0.02, nghieng=8 if not dung else -4, chan={1: math.sin(math.pi * nhac)},
                  nhin=-0.9 if dung else 0.0, tay_kieu='buong')
        if xb < W + 120:
            nv(c, 'bao', xb + 10, t, G=yb, s=s_xa, bong=False, **tt)
        tay_vin(c, G3, dem=True)
    for x in BAC_T:
        if x <= u < x + 0.45:
            sfx(c, 'lẹp xẹp…', 760, 1200, 40, -10)
    if BAC_T[2] + 0.3 < u < BAC_T[3] - 0.3:
        sfx(c, '…', 900, 700, 60, 0)


# ------------------------------------------------------------------ C7 · Út mách (sáng thứ Sáu, góc 1)
def ut(c, u, t):
    nen(c, NGAY, G1)
    # Thanh đồng phục đi học: đi LÙI vào ô cửa thông ra tiệm (góc 1, x 90–490, chân cửa y≈1010), thu nhỏ theo
    # độ sâu, bước qua ngưỡng rồi rẽ TRÁI khuất sau khung cửa – không đi ngang ra mép khung. Không xin tiền.
    G_CUA = TUONG_SAN + 14
    if u < 1.3:
        k = doan(u, 0.0, 1.3)
        g = lerp(G_DUNG, G_CUA, k)
        nv(c, 'bao_hs', lerp(380, 300, k), t, vai='thanh', G=g, s=SCALE_TRONG * k_sau(g), bc='cui_dau',
           tay_kieu='buong', **di(t, 1.2, manh=0.9))
    elif u < 2.1:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(90, 150, 490, G_CUA + 40))
        nv(c, 'bao_hs', lerp(300, -40, doan(u, 1.3, 2.1)), t, vai='thanh', G=G_CUA, s=SCALE_TRONG * k_sau(G_CUA),
           bc='cui_dau', tay_kieu='buong', **di(t, 1.2, manh=0.9))
        c.restore()
    nv(c, 'ma', 600, t, bc='thuong' if u < 1.5 else 'lau_ca', nhin=-0.7 if u < 1.5 else 0.6, tay_kieu='buong')
    a1, b1 = moc('ut', '07_ut'); a2, b2 = moc('ut', '07_ut2')
    vao = doan(u, 1.0, 1.8)
    tt = di(t, 2.4, manh=1.5) if vao < 1 else dict(nghieng=-8 + 3 * math.sin(t * 6))
    if vao >= 1:
        tt['tay'] = {-1: (120, 30)} if u < a2 else {-1: (80, 0)}  # kéo áo Má → chìa tay xin kẹo
    nv(c, 'ut', lerp(1250, 830, vao), t, bc='vui', **tt)
    bb(c, 'ut', u, '07_ut', 'Má ơi, tối nào anh Hai cũng lén chui vô gầm cầu thang á!', 540, 150, (820, 900), nhan='gầm cầu thang')
    bb(c, 'ut', u, '07_ut2', '…Má cho em cục kẹo nghen!', 680, 330, (820, 900), nhan='cục kẹo')


# ------------------------------------------------------------------ C8 · gầm cầu thang
def gam(c, u, t):
    nen(c, NGAY, G3)
    G = Y_TUONG + 60
    toi_ = doan(u, 0.0, 1.2)
    keo = doan(u, 1.8, 2.6)
    if keo < 0.01:
        dc.bich_den(c, 905, Y_TUONG, 0.62, L=3)
    dc.thung_giay(c, 995, Y_TUONG + 2, 140, 116, L=3, chu='')
    gm = lerp(G_DUNG, G, toi_)
    tt = di(t, 1.2) if 0 < u < 1.4 else {}
    khom = doan(u, 1.2, 1.6) - doan(u, 2.7, 3.1)
    tt.update(bc='ngac_nhien' if u > 1.6 else 'thuong', nhin=0.9, nghieng=14 * khom, dau_dx=0.04 * khom, nhun=0.10 * khom)
    tt['tay'] = {1: (85 - 40 * keo, 0)} if u > 1.4 else tt.get('tay')
    tay = nv(c, 'ma', lerp(300, 700, toi_), t, G=gm, s=SCALE_TRONG * k_sau(gm), **{k: v for k, v in tt.items() if v is not None})
    if keo >= 0.01:
        dc.bich_den(c, lerp(905, tay[1][0], keo), lerp(Y_TUONG, tay[1][1] + 70, keo), 0.62, L=3)
    if 2.0 <= u < 3.2:
        sfx(c, 'sột soạt…', 560, 560, 44, -8)


# ------------------------------------------------------------------ C9 · tờ giấy xếp tư
HIEN = (1.3, 2.3, 3.3, 4.5)                                      # giây hiện từng dòng (dòng cuối "0 đồng")


def giay(c, u, t):
    nen(c, NGAY, G3)
    tron(c, 0.69 * doan(u, 0.0, 0.4), 0x2A221E)
    dc.bich_den(c, 300, 1440, 1.4, cot=False)
    dc.doi_dep_moi(c, 330, 1270, 0.75, L=4)
    mo_ = doan(u, 0.3, 1.1)                                     # mở tờ giấy xếp tư
    x, y, w, h = 300, 260, 600, 760
    z = 1 + 0.06 * doan(u, 1.2, 7.0)
    c.save(); c.translate(600, 640); c.scale(z * (0.5 + 0.5 * mo_), z * (0.5 + 0.5 * mo_)); c.translate(-600, -640)
    c.rotate(3, x + w / 2, y + h / 2)
    dc.trang_ke(c, x, y, w, h); dc.nep_gap(c, x, y, w, h); dc.mep_xe(c, x, y, h)
    dc.tap_bao(c, x, y, w, h, hien=sum(u >= a for a in HIEN), nen=False)
    c.restore()
    B = But(c, 5)
    for hx, hy in ((lerp(450, 300, mo_), 700), (lerp(750, 905, mo_), 740)):
        B.ban_tay(hx, hy, 42, 0xFFE9B994, 1 if hx < 600 else -1)


# ------------------------------------------------------------------ C10 · Má ôm đôi dép mới
def dep(c, u, t):
    z = 1 + 0.10 * doan(u, 0.0, 4.5)
    c.save(); c.translate(540, 1050); c.scale(z, z); c.translate(-540, -1050)
    nen(c, NGAY, G3)
    run = 1.6 * math.sin(t * 13) * (u > 1.5)
    nv(c, 'ma', 540, t, bc='khoc_nen', nghieng=-4 + run, tay_kieu='om_gau')
    dc.doi_dep_moi(c, 520, lerp(1250, 1060, doan(u, 0.0, 0.8)), 0.48, L=3)
    c.restore()
    bb(c, 'dep', u, '10_thanh', '(Thanh) Má mang đi, hổng sợ đứt quai nữa.', 540, 150, (900, 60), them=1.2)


# ------------------------------------------------------------------ C11 · sáng thứ Sáu, xe bánh mì trước tiệm → hết
XE_X = 430


def cuoi(c, u, t):
    nen(c, TT_SANG, 0)
    a0, b0 = moc('cuoi', '11_ma', (3.5, 4.6)); a1, b1 = moc('cuoi', '11_ma2', (5.5, 8.2))
    a2, b2 = moc('cuoi', '11_ut', (9.3, 10.4)); a3, b3 = moc('cuoi', '11_ma3', (10.6, 11.8))
    # Út ra đứng ở thềm cửa (xa máy hơn → vẽ trước xe), ngậm kẹo
    if u > b1 + 0.6:
        k = doan(u, b1 + 0.6, b1 + 1.2)
        tu = di(t, 2.0) if k < 1 else {}
        tu['nghieng'] = tu.get('nghieng', 0) + 6 * (u > a2)
        ngv(c, 'ut', lerp(300, 230, k), t, G=THEM_G, bc='ngac_nhien' if u > a2 - 0.2 else 'vui', nhin=0.8, **tu)
        dc.keo(c, lerp(300, 230, k) + 20, THEM_G - 150, 0.6, L=3)
    # Má (dép mới): ra cửa ở mép PHẢI xe (sau lưng dì Năm) → bước xuống vỉa hè, vòng ra TRƯỚC xe (gần máy hơn)
    # → mua → chạy theo Thanh. Không đi xuyên thân xe (xe x 430–830, mặt đất xe G_DUNG).
    gt = G_DUNG + 60
    G_TRUOC = G_DUNG + 90                                       # đứng trước mặt xe, chân thấp hơn bánh xe
    X_MUA = 760
    xm = None
    if u > 1.4:
        if u < 2.1:
            k = doan(u, 1.4, 2.1)
            xm, gm, ttm = 870, lerp(THEM_G, G_TRUOC, k), dict(di(t, 1.4), bc='thuong')
        elif u < 2.8:
            xm, gm, ttm = lerp(870, X_MUA, doan(u, 2.1, 2.8)), G_TRUOC, dict(di(t, 1.4), bc='thuong', nhin=-0.6)
        elif u < b0 + 0.6:
            xm, gm, ttm = X_MUA, G_TRUOC, dict(bc='vui', tay={1: (150, 20)} if a0 <= u < b0 else None)
        elif u < a1:
            k = doan(u, b0 + 0.6, a1)
            xm, gm, ttm = lerp(X_MUA, 470, k), lerp(G_TRUOC, gt, k), dict(di(t, 2.0, manh=1.3), bc='vui')
        else:
            xm, gm = 470, gt
            if u < b2:
                ttm = dict(bc='vui', tay={-1: (80, 10)} if u < b1 else None)
            else:
                ttm = dict(bc='khoc_nen', nghieng=10, dau_dx=0.03, tay={-1: (150, 150)})
        ttm.setdefault('nhin', -0.7 if u > b0 else 0.6)
    ma_sau = xm is not None and gm < G_DUNG                     # còn ở thềm → vẽ sau xe + sau dì Năm
    if ma_sau:
        tay_m = ngv(c, 'ma', xm, t, G=gm, **{k: v for k, v in ttm.items() if v is not None})
    xd = S.xe(c, XE_X)
    # dì Năm: rao, rồi kẹp 2 ổ đưa sang TRÁI cho Má
    dua = doan(u, b0, b0 + 0.6)
    tay_d = ngv(c, 'di_nam', xd, t, vai='di_nam', lech=0.7, bc='vui', nhin=-0.7 * (u > 2.6),
                tay={-1: (40 + 60 * dua, 20)} if u > b0 - 0.3 else None)
    # Thanh đồng phục: ra cửa đi sang TRÁI, ngang xe, khựng nhìn xe bánh mì (thèm), lại cúi đầu đi; Má đuổi kịp
    if u < 2.2:
        xt, tt = lerp(700, 330, doan(u, 0.0, 2.2)), dict(di(t, 1.2, manh=0.9), bc='cui_dau')
    elif u < 3.4:
        xt, tt = 330, dict(bc='thuong', nhin=0.9, dau_dy=0.0)
    elif u < a1:
        xt, tt = lerp(330, 250, doan(u, 3.4, a1)), dict(di(t, 0.9, manh=0.7), bc='cui_dau')
    elif u < b1 + 0.7:
        xt = 250
        nhin_chan = b1 - 0.3 < u < b1 + 0.4
        tt = dict(bc='ngac_nhien' if u < a1 + 0.4 else ('vui' if not nhin_chan else 'thuong'), nhin=0.8,
                  dau_dy=0.03 if nhin_chan else 0.0, tay={1: (75, 15)} if u > b1 - 0.6 else None)
    else:
        k = doan(u, b1 + 0.7, b1 + 1.6)
        xt, tt = lerp(250, -200, k), dict(di(t, 2.4, manh=1.6), bc='vui')
    if xt > -180:
        tay_t = ngv(c, 'bao_hs', xt, t, vai='thanh', G=gt, tay_kieu='buong', **{k: v for k, v in tt.items() if v is not None})
    # Má: đã ra trước xe → vẽ đè lên xe
    if xm is not None:
        if not ma_sau:
            tay_m = ngv(c, 'ma', xm, t, G=gm, **{k: v for k, v in ttm.items() if v is not None})
        if b1 - 0.3 < u < b1 + 0.8:                             # lấp lánh đôi dép mới của Má
            lap_lanh(c, u, ((xm - 50, gm - 20), (xm + 50, gm - 30), (xm, gm + 10)))
    # 2 ổ bánh mì: tay dì → tay Má → tay Thanh
    if u > b0:
        if u < b0 + 0.6:
            hx, hy = tay_d[-1]
        elif u < b1:
            hx, hy = tay_m[-1]
        else:
            hx, hy = (tay_t[1] if xt > -180 else (None, None))
        if hx is not None:
            dc.banh_mi(c, hx - 30, hy - 14, 0.32, L=3, goc=6)
            dc.banh_mi(c, hx - 24, hy + 12, 0.32, L=3, goc=-4)
    bb(c, 'cuoi', u, '11_dinam', 'Bánh mì đây, bánh mì đây!', 600, 150, (xd, 980), them=0.2)
    bb(c, 'cuoi', u, '11_ma', 'Dì Năm, cho con hai ổ!', 620, 330, (800, 980))
    bb(c, 'cuoi', u, '11_ma2', 'Ăn sáng hết hai ổ cho Má, nghe hông!', 540, 150, (470, 980), nhan='hai ổ', them=0.6)
    bb(c, 'cuoi', u, '11_ut', 'Sao Má khóc dị?', 300, 150, (230, 1000), them=1.0)
    bb(c, 'cuoi', u, '11_ma3', 'Bụi… bụi vô mắt!', 640, 330, (470, 980), nhan='bụi vô mắt', them=2.0)
    het = TONG - T0['cuoi']
    tron(c, doan(u, het - 0.8, het), 0x1A1410)


HAM = dict(chan=chan, tien=tien, lich=lich, xe=xe, la=la, len_lau=len_lau, ut=ut, gam=gam, giay=giay, dep=dep, cuoi=cuoi)


def khung(c, t):
    for ten, a, b in CANH:
        if a <= t < b or (ten == CANH[-1][0] and t >= a):
            c.clear(0xFFFFFFFF)
            c.save(); HAM[ten](c, t - a, t); c.restore()
            if 0 < a and t - a < 0.25:                          # chỉ mờ chồng nhẹ khi đổi cảnh
                tron(c, 0.5 * (1 - (t - a) / 0.25))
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
    n = int(0.25 * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [300, 2500]) * np.exp(-t / 0.015)
    y += 0.6 * np.sin(2 * np.pi * (220 * np.exp(-t / 0.08) + 90) * t) * np.exp(-t / 0.06)
    return (y * 0.6).astype(np.float32)


def bung_re(manh):
    d = 0.6 + 0.25 * manh; n = int(d * SR); t = np.arange(n) / SR
    f = 90 + 70 * np.sin(2 * np.pi * 1.3 * t) + 40 * manh * t / d
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * t) ** 2)
    y += 0.3 * loc(R.standard_normal(n), 'bandpass', [80, 400])
    return (y * np.sin(np.pi * t / d) ** 0.7 * (0.25 + 0.15 * manh)).astype(np.float32)


def lat_giay(d=0.35, vol=0.25):
    n = int(d * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [1500, 7000]) * np.sin(np.pi * t / t[-1]) ** 2
    return (y * vol).astype(np.float32)


def dep_bac(nhe=1.0):
    n = int(0.16 * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [200, 1800]) * np.exp(-t / 0.02)
    y += 0.5 * np.sin(2 * np.pi * 140 * t) * np.exp(-t / 0.04)
    return (y * 0.45 * nhe).astype(np.float32)


def but_chi(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [2500, 8000]) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t)))
    return (y * 0.06 * np.sin(np.pi * t / d)).astype(np.float32)


def de_dem(d):
    n = int(d * SR); t = np.arange(n) / SR
    nhip = (np.sin(2 * np.pi * 28 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)
    return (np.sin(2 * np.pi * 4600 * t) * nhip * 0.015).astype(np.float32)


def chuong_xe(d):
    """chuông leng keng xe bánh mì: 2 tiếng chuông kim loại lặp lại theo nhịp đẩy xe."""
    n = int(d * SR); y = np.zeros(n, np.float32)
    for k, t0 in enumerate(np.arange(0.1, d - 0.4, 0.4)):
        m = int(0.5 * SR); t = np.arange(m) / SR
        f = 2350 if k % 2 == 0 else 2800
        g = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / 0.09)
        i = int(t0 * SR); y[i:i + m] += g[:max(0, n - i)] * 0.05
    return y


def banh_xe(d):
    """tiếng bánh xe lăn lạch cạch trên vỉa hè (rất nhỏ)."""
    n = int(d * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'bandpass', [120, 900]) * (0.5 + 0.5 * (np.sin(2 * np.pi * 6 * t) > 0.6))
    return (y * 0.03).astype(np.float32)


def duong_pho(d):
    """không khí đường phố buổi sáng/chiều: ồn trầm xa xa (rất nhỏ)."""
    n = int(d * SR)
    return (loc(R.standard_normal(n), 'lowpass', 500) * 0.02).astype(np.float32)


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

    # nhạc: vui nhẹ ban ngày (C1–C4) · im + dế ban đêm · nhạc cảm động tự sáng tác từ tờ giấy → hết
    vui = doc(os.path.join(SOUND, 'Silent Partner - Dog Park.mp3'))
    nhac(vui, 0.0, T0['chan'] + 1.0, T0['la'], 0.15, 0.05, mo_=0.8, tat=0.8)
    # 30/11: nhạc buồn = Moonlight Sonata (bản gốc nhỏ ~-37 dB → chuẩn về RMS như nhạc cũ ~-14 dB, không vỡ đỉnh)
    cd = doc(os.path.join(SOUND, 'Beethoven - Moonlight Sonata (by Beethoven).mp3'))
    cd = cd[int(0.3 * SR):]                                     # bỏ khoảng lặng đầu file
    rms = np.sqrt(np.mean(cd[:int(40 * SR)] ** 2)) + 1e-9
    cd = cd * min(10 ** (-14 / 20) / rms, 0.98 / (np.max(np.abs(cd)) + 1e-9))
    t_0dong = T0['giay'] + HIEN[-1]
    d1 = t_0dong - (T0['gam'] + 1.6)
    nhac(cd, 0.0, T0['gam'] + 1.6, t_0dong, 0.20, 0.20, mo_=1.5, tat=0.15)     # tắt một nhịp ở "0 đồng"
    nhac(cd, d1, t_0dong + 1.3, TONG, 0.26, 0.10, mo_=0.8, tat=1.6)            # chơi tiếp đoạn sau
    for a, b in ((T0['la'], T0['ut']),):                        # dế đêm
        dat(de_dem(b - a), a)
    for ten in ('xe', 'cuoi'):                                  # ngoài đường
        a, b = [(x, y) for n_, x, y in CANH if n_ == ten][0]
        dat(duong_pho(b - a), a)
    dat(chuong_xe(XE_DEN), T0['xe']); dat(banh_xe(XE_DEN), T0['xe'])
    # thoại
    for t0, f in THOAI:
        y = TA.lam_ro(doc(os.path.join(TH, f + '.wav')))
        if f == '10_thanh':
            y = y * 0.75                                        # lồng tiếng: nhỏ, gần
        if f in ('04_dinam', '11_dinam'):
            y = y * 0.85                                        # rao ngoài đường
        dat(y, t0)
    # sfx
    dat(phut(), T0['chan'] + DUT)
    for i, x in enumerate(RE):
        dat(bung_re(i / 3), T0['lich'] + x)
    for x in LAT:
        dat(lat_giay(), T0['lich'] + x - 0.05)
    dat(bung_re(1.0), T0['la'] + 0.3, 1.1)
    for k, x in enumerate(BAC_T):
        dat(dep_bac(1.0 if k < 3 else 0.7), T0['len_lau'] + x)
    dat(lat_giay(1.0, 0.18), T0['gam'] + 2.0)                    # sột soạt bịch ni lông
    dat(lat_giay(0.5, 0.2), T0['giay'] + 0.35)                   # mở tờ giấy
    for a in HIEN:
        dat(but_chi(0.8), T0['giay'] + a - 0.1)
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
            diem += [a + (b - a) * k for k in ((0.25, 0.55, 0.85) if ten in ('xe', 'cuoi', 'len_lau') else (0.3, 0.8))]
        t2 = skia.Surface(tw * cot, th * math.ceil(len(diem) / cot)); c2 = t2.getCanvas(); c2.clear(0xFFFFFFFF)
        for i, t in enumerate(diem):
            khung(s.getCanvas(), t)
            c2.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH((i % cot) * tw, (i // cot) * th, tw, th), S.LOC)
        out = os.path.join(DIR, 'doi-dep-cho-ma-v3-thu.png'); t2.makeImageSnapshot().save(out, skia.kPNG); print(out)
        for ten, a, b in CANH:
            print(f'{ten:10s} {a:5.1f} - {b:5.1f}')
        return
    wav = os.path.join(DIR, 'doi-dep-cho-ma-v3.wav'); am_thanh(wav)
    out = os.path.join(DIR, 'doi-dep-cho-ma-v3.mp4')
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
