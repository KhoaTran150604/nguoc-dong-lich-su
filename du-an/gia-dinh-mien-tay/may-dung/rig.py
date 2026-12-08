"""BỘ RỐI – đổi tư thế "thế giới" (bàn chân, bàn tay đặt ở toạ độ phim trường) → tham số ve_nv.
Nhân vật vẫn vẽ bằng nhan_vat.ve_nv (không vẽ lại); rối chỉ tính khớp: vai/khuỷu (IK tay), hông/gối (IK chân).

Tư thế (dict), khoá nào cũng tuỳ chọn:
  x, g        chỗ đứng: tâm ngang + đường chân (y màn hình). Đứng trên ghế thì g = mặt ghế
  z           độ sâu để xếp lớp (đứng sàn: z = g; trên ghế: z = z của ghế + 1)
  chan        {-1/1: (x, y)} bàn chân (thế giới). Không có = đứng tự nhiên
  tay         {-1/1: (x, y)} bàn tay (thế giới). Không có = buông
  tay_goc     {-1/1: (góc vai, góc khuỷu)} – đặt thẳng góc (dùng cho vung tay khi đi)
  nhun, sau, bc, nhin, chop, nghieng, dau_dx, mo   như ve_nv
"""
import math
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import NV, ve_nv, oval, to, net, But, VI_TRI_TAY  # noqa: E402

SCALE = 0.73          # = thuoc.SCALE_TRONG (người lớn 540 px)
KEO_MAX = 1.22        # tay được duỗi dài thêm tối đa 22% khi với (luật co giãn) – quá nữa là "với không tới"
L = 4.5               # nét nhân vật trong cảnh


def hinh(ma, X, G, nhun=0.0, scale=SCALE):
    """hình học khung xương – CÙNG công thức với ve_nv (vai, hông, đầu, tầm tay)."""
    S = NV[ma]
    T = S['T'] * scale
    hh = T / S['dau']; hw = hh * S['hw']
    hcy = G - T + hh / 2
    chan_dai = T * S['chan']; hong_y = G - chan_dai
    than_top = hcy + hh / 2 - hh * 0.10
    a, b = hw * S['a'], hw * S['b']
    cw = T * S['chi_w']
    day = hong_y + cw * 0.6
    nh = nhun * T
    hcy += nh; hong_y += nh; than_top += nh; day += nh
    vx, vy = a * 0.95, than_top + (day - than_top) * 0.15
    tw = b * 1.3
    return dict(T=T, hh=hh, b=b, cw=cw, chan_dai=chan_dai, hong=hong_y, ma=ma,
                vai={s: (X + s * vx, vy) for s in (-1, 1)},
                tay_dai=(day - vy) + cw * 1.2,
                tay_buong={s: (X + s * (vx + tw * 0.14), day + cw * 1.2) for s in (-1, 1)},
                nguc=(X, vy + (day - vy) * 0.45),
                dau=(X, hcy),
                chan0={s: (X + s * b * 0.50, G - cw * 0.8) for s in (-1, 1)},
                nua_rong=b * 0.5 + cw * 2.9 + 4)   # tâm người → mũi dép ngoài cùng: điểm đứng sát đồ vật


def tay_goc(vai, tay, dai, s):
    """IK tay 2 đoạn → (góc vai, góc khuỷu) theo quy ước tu_the. Khuỷu luôn chĩa ra ngoài."""
    Lh = dai / 2
    u, v = s * (tay[0] - vai[0]), tay[1] - vai[1]
    d = min(math.hypot(u, v), 2 * Lh * 0.999) or 1e-6
    phi = math.atan2(u, v)
    half = math.acos(d / (2 * Lh))
    t1 = phi + half if math.sin(phi + half) >= math.sin(phi - half) else phi - half
    t2 = 2 * (phi - t1)
    return math.degrees(t1), math.degrees(t2)


def tam_voi(ma, X, G, diem):
    """thiếu bao nhiêu px để với tới `diem` (0 = với tới)."""
    h = hinh(ma, X, G)
    thieu = min(math.dist(h['vai'][s], diem) for s in (-1, 1)) - h['tay_dai'] * 0.98 * KEO_MAX
    return max(0.0, thieu)


def ve(c, ma, p, bong=True):
    """vẽ nhân vật theo tư thế thế giới p. Trả hình học (để gắn đồ cầm tay).
    p['goc'] = '34' → vẽ xoay ¾ (xoay.py) với p['huong'], p['chu_ky'], p['v']."""
    X, G = p['x'], p['g']
    h = hinh(ma, X, G, p.get('nhun', 0.0))
    if p.get('goc') in ('34', 'ng'):
        import xoay
        if bong:
            c.drawPath(oval(X, G + 4, h['T'] * 0.21, h['T'] * 0.21 * 0.18), to(0x302A1A10))
        hg = p.get('huong', 1)
        td = None
        if p.get('tay'):                          # tay theo chiều thế giới (-1/1) → gần/xa máy
            td = {('gan' if s == -hg else 'xa'): q for s, q in p['tay'].items()}
        xoay.ve_xoay(c, ma, X, G, hg, p['goc'], p.get('chu_ky', 0.0), p.get('v', 0.0), scale=SCALE, L=L,
                     tt={k: p[k] for k in ('bc', 'chop', 'nghieng') if k in p}, tay_dat=td)
        return h
    tt = {k: p[k] for k in ('nhun', 'sau', 'bc', 'nhin', 'chop', 'nghieng', 'dau_dx', 'mo') if k in p}
    if ma in ('bao', 'bao_hs'):
        tt.update(cam_dt=False, tay_kieu='buong')
    if p.get('tay_kieu'):
        tt['tay_kieu'] = p['tay_kieu']
    if p.get('chan'):
        tt['chan_dat'] = {s: (q[0] - h['chan0'][s][0], q[1] - h['chan0'][s][1]) for s, q in p['chan'].items()}
    goc = dict(p.get('tay_goc') or {})
    keo = {}
    for s, q in (p.get('tay') or {}).items():
        k_ = min(KEO_MAX, max(1.0, math.dist(h['vai'][s], q) / (h['tay_dai'] * 0.97)))
        if k_ > 1.0:
            keo[s] = k_
        goc[s] = tay_goc(h['vai'][s], q, h['tay_dai'] * k_, s)
    if keo:
        tt['tay_keo'] = keo
    if goc:
        tt['tay'] = goc
    if bong:
        c.drawPath(oval(X, G + 4, h['T'] * 0.21, h['T'] * 0.21 * 0.18), to(0x302A1A10))
    ve_nv(c, ma, X, G, scale=SCALE, L=L, tt=tt)
    if p.get('chi'):                              # ngón trỏ chĩa ra theo hướng chỉ
        s, (ux, uy) = p['chi']
        hp = VI_TRI_TAY[ma][s]
        tr = h['cw'] * 1.12
        But(c, L).ong([(hp[0] + ux * tr * 0.4, hp[1] + uy * tr * 0.4), (hp[0] + ux * tr * 1.9, hp[1] + uy * tr * 1.9)],
                      h['cw'] * 0.55, NV[ma]['da'])
    if p.get('vach_giat'):                        # vạch giật mình quanh đầu (hoạt hình)
        k = p['vach_giat']
        dx_, dy_ = h['dau']
        for g_ in (-60, -90, -120, 60, 90, 120):
            a_ = math.radians(g_ - 90)
            r0, r1 = h['hh'] * 0.62, h['hh'] * (0.62 + 0.22 * k)
            c.drawLine(dx_ + math.cos(a_) * r0, dy_ + math.sin(a_) * r0, dx_ + math.cos(a_) * r1, dy_ + math.sin(a_) * r1,
                       net(L * 1.3))
    return h
