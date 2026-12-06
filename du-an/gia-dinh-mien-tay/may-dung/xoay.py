"""THỬ: vẽ nhân vật ở góc ¾ và góc NGHIÊNG (profile) – để đi ngang không còn "cua bò".
Dùng chung số đo NV + mặt (ve_mat) + tóc (TOC) của nhan_vat.py, chỉ đổi cách xếp khối.

ve_xoay(c, ma, X, G, h, goc, chu_ky, v, scale, L, tt)
  h       hướng đi: 1 = sang phải, -1 = sang trái
  goc     '34' (¾) | 'ng' (nghiêng hẳn)
  chu_ky  pha bước 0..1 (1 chu kỳ = 2 bước) · v = độ "đang đi" 0..1 (0 = đứng)
"""
import math
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
import skia  # noqa: E402
from nhan_vat import (NV, BIEU_CAM, But, TOC, NET, TRANG, to, net, toi, oval, poly, doan,  # noqa: E402
                      than_qua_le, ve_mat, tui_bao_tu)

CAU_HINH = {
    #       bề ngang thân  hông cách   vai gần / xa (×a, phía sau = -h)   mặt dời  mặt bóp
    '34': dict(tw=0.88, hong=0.28, vai_gan=-0.78, vai_xa=0.50, mat_doi=0.15, mat_bop=0.80, fx=0.88),
    'ng': dict(tw=0.72, hong=0.06, vai_gan=-0.05, vai_xa=0.08, mat_doi=0.0, mat_bop=1.0, fx=1.0),
}


def buoc(u, S, nhac):
    """1 bàn chân trong chu kỳ u∈[0,1): nửa đầu chạm đất (lùi đều so với thân = đứng yên so với sàn),
    nửa sau vung tới trước + nhấc lên. Trả (dx dọc hướng đi, dy nhấc, góc mũi chân)."""
    u %= 1.0
    if u < 0.5:
        k = u / 0.5
        return S / 2 - S * k, 0.0, -10 * max(0.0, (k - 0.75) / 0.25)        # cuối nhịp: nhón gót
    w = (u - 0.5) / 0.5
    m = w * w * (3 - 2 * w)
    return -S / 2 + S * m, -nhac * math.sin(math.pi * w), 14 * math.sin(math.pi * w) - 6 * (1 - w)


def chan_2doan(hip, ank, l, h):
    dx, dy = ank[0] - hip[0], ank[1] - hip[1]
    d = math.hypot(dx, dy) or 1e-6
    if d > 2 * l * 0.999:
        k = 2 * l * 0.999 / d; ank = (hip[0] + dx * k, hip[1] + dy * k); d = 2 * l * 0.999
    half = math.acos(d / (2 * l)); phi = math.atan2(dx, dy)
    goi = (hip[0] + l * math.sin(phi + h * half), hip[1] + l * math.cos(phi + h * half))
    return goi, ank


def ve_xoay(c, ma, X, G, h=1, goc='34', chu_ky=0.0, v=1.0, scale=0.73, L=4.5, tt=None, an_chan=False, tay_dat=None):
    """tay_dat = {'gan'/'xa': (x, y)} – đặt bàn tay (vd ôm đồ) thay cho vung tay."""
    tt = tt or {}
    K = CAU_HINH[goc]
    S = dict(NV[ma])
    M = dict(S['mat']); M.update(BIEU_CAM.get(tt.get('bc', 'thuong'), {}))
    if 'chop' in tt:
        M['chop'] = tt['chop']
    M['nhin'] = 0.55 * h if goc == '34' else 0.0
    S['mat'] = M
    B = But(c, L)
    T = S['T'] * scale
    hh = T / S['dau']; hw = hh * S['hw']
    chan_dai = T * S['chan']
    a, b = hw * S['a'], hw * S['b']
    cw = T * S['chi_w']; tr = cw * 1.12
    da, ao, quan = S['da'], S['ao'], S['quan']

    def hoa(d):
        return (d['hoa'], cw * 1.6, 'cham' if d.get('cham') else 'hoa') if 'hoa' in d else None
    rong_quan = {'short': 1.0, 'dai': 1.55, 'xan_ong': 1.35}[quan['kieu']]

    # ---- nhịp đi: thân thấp nhất lúc 2 chân chạm đất (u=0, 0.5), cao nhất lúc chân lướt ngang
    ph = chu_ky % 1.0
    bob = (0.010 * math.cos(4 * math.pi * ph) - 0.002) * T * v
    hcx, hcy = X, G - T + hh / 2 + bob
    hong_y = G - chan_dai + bob
    than_top = hcy + hh / 2 - hh * 0.10
    day = hong_y + cw * 0.6
    vy = than_top + (day - than_top) * 0.15
    nghieng = 4.0 * v * h                                       # đi thì người đổ nhẹ tới trước

    # ---- chân: gần (phía máy) & xa; chân gần pha 0, chân xa lệch nửa chu kỳ
    Sb = chan_dai * 0.55 * v                                   # sải bước
    l = chan_dai * 0.515
    chan = []
    for ten, du, lech in (('xa', 0.5, +1), ('gan', 0.0, -1)):
        dx, dy, mui = buoc(ph + du, Sb, chan_dai * 0.12 * v)
        hip = (X + lech * h * b * K['hong'], hong_y - cw * 0.5)
        ank0 = (X + lech * h * b * K['hong'] * 0.9 + h * dx * K['fx'], G - cw * 0.8 + dy + (0 if ten == 'gan' else -cw * 0.4))
        goi, ank = chan_2doan(hip, ank0, l, h)
        chan.append((ten, hip, goi, ank, mui))

    def ve_chan(ten, hip, goi, ank, mui, toi_k):
        if an_chan:
            return
        mid = ((hip[0] + ank[0]) / 2, (hip[1] + ank[1]) / 2)
        ctrl = (mid[0] + (goi[0] - mid[0]) * 1.35, mid[1] + (goi[1] - mid[1]) * 1.35)   # gối mềm, không gập gắt
        if quan['kieu'] == 'short':
            B.ong([hip, ctrl, ank], cw, toi(da, toi_k))
        else:                                       # quần dài: cả ống chân màu quần
            B.ong([hip, ctrl, ank], cw * rong_quan, toi(quan['mau'], toi_k), hoa=hoa(quan))
        Gc = ank[1] + cw * 0.8
        kieu_dep, mau_dep = S['dep']
        c.save(); c.rotate(mui * h, ank[0], ank[1])
        fx = ank[0] + h * cw * 0.95
        dai = 2.0 if goc == 'ng' else 1.75
        if kieu_dep != 'chan_dat':
            B.khoi(oval(fx, Gc - cw * 0.22, cw * dai, cw * 0.46), toi(mau_dep, toi_k))
        B.khoi(oval(fx - h * cw * 0.15, Gc - cw * 0.76, cw * (dai - 0.45), cw * 0.62), toi(da, toi_k))
        if kieu_dep == 'to_ong':
            c.drawLine(fx - cw * 0.9, Gc - cw * 0.80, fx + cw * 0.7, Gc - cw * 0.80, net(cw * 0.5, mau_dep))
        c.restore()
        if quan['kieu'] == 'short':             # ống quần short
            B.ong([hip, doan(hip, goi, 0.62)], cw * 2.5, toi(quan['mau'], toi_k))

    # ---- tay: vung NGƯỢC chân cùng bên, trễ 1 nhịp; vung tới thì khuỷu gập, bàn tay ngửa
    bien = 26 * v
    tay = []
    for ten, k_vai, dau_ in (('xa', K['vai_xa'], +1), ('gan', K['vai_gan'], -1)):
        th = dau_ * bien * math.cos(2 * math.pi * (ph - 0.06))   # chân gần tới trước (pha 0) → tay gần ra sau
        vai = (X + h * a * k_vai, vy)
        dai = (day - vy) + cw * 1.2
        gap = 8 + 30 * max(0.0, th / 26) if v > 0.05 else 6
        t1, t2 = math.radians(th), math.radians(th + gap)
        kh = (vai[0] + h * math.sin(t1) * dai * 0.5 * K['fx'], vai[1] + math.cos(t1) * dai * 0.5)
        bt = (kh[0] + h * math.sin(t2) * dai * 0.5 * K['fx'], kh[1] + math.cos(t2) * dai * 0.5)
        if tay_dat and ten in tay_dat:            # IK: khuỷu chĩa ra SAU lưng
            kh, bt = chan_2doan(vai, tay_dat[ten], dai * 0.5, -h)
        tay.append((ten, vai, kh, bt))

    mau_tay = da if ao['kieu'] in ('thun', 'ba_lo', 'do_bo') else ao['mau']

    def ve_tay(ten, vai, kh, bt, toi_k):
        ctrl = (2 * kh[0] - (vai[0] + bt[0]) / 2, 2 * kh[1] - (vai[1] + bt[1]) / 2)
        B.ong([vai, ctrl, bt], cw, toi(mau_tay, toi_k))
        if ao['kieu'] in ('thun', 'do_bo'):
            o = skia.Path(); o.moveTo(*vai); o.quadTo(*doan(vai, kh, 0.35), *doan(vai, kh, 0.5))
            c.drawPath(o, net(cw * 1.9 + 2 * L)); c.drawPath(o, net(cw * 1.9, toi(ao['mau'], toi_k)))
        B.ban_tay(bt[0], bt[1], tr, toi(da, toi_k), h)

    # ===== thứ tự vẽ: tay xa → chân xa → quần → chân gần → thân → tay gần → đầu
    c.save(); c.rotate(nghieng, X, hong_y)
    ve_tay(*tay[0], 0.86)
    c.restore()
    ve_chan(*chan[0], 0.86)
    if not an_chan:
        q = poly([(X - b * K['tw'] * 0.92, hong_y - cw * 1.6), (X + b * K['tw'] * 0.92, hong_y - cw * 1.6),
                  (X + b * K['tw'] * 1.0, hong_y + cw * 2.2), (X - b * K['tw'] * 1.0, hong_y + cw * 2.2)])
        B.khoi(q, quan['mau'], corner=6, hoa=hoa(quan))
    ve_chan(*chan[1], 1.0)
    c.save(); c.rotate(nghieng, X, hong_y)
    than = than_qua_le(X, than_top, day, a * K['tw'], b * K['tw'], S['bung'])
    B.khoi(than, ao['mau'], corner=hw * 0.05, hoa=hoa(ao),
           bong=oval(X - h * b * K['tw'] * 1.15, (than_top + day) / 2, b * 0.40, (day - than_top) * 0.8))
    if ao.get('in_ca') and goc == '34':
        fy = than_top + (day - than_top) * 0.58; fxc = X + h * b * 0.22; s_ = 0.75
        f = skia.Path(); f.moveTo(fxc - b * 0.35 * s_, fy); f.quadTo(fxc - b * 0.05 * s_, fy - b * 0.24, fxc + b * 0.25 * s_, fy)
        f.quadTo(fxc - b * 0.05 * s_, fy + b * 0.24, fxc - b * 0.35 * s_, fy); f.close()
        c.drawPath(f, to(0xFFF4E9D0))
        c.drawPath(poly([(fxc + b * 0.20 * s_, fy), (fxc + b * 0.45 * s_, fy - b * 0.16), (fxc + b * 0.45 * s_, fy + b * 0.16)]), to(0xFFF4E9D0))
    if 'tui_bao_tu' in S.get('phu', []):
        tui_bao_tu(B, X + h * b * 0.12, day - (day - than_top) * 0.10, b * 1.3 * K['tw'])
    ve_tay(*tay[1], 1.0)
    # ---- đầu
    c.translate(h * T * 0.012 * v, 0)
    c.rotate(tt.get('nghieng', 0.0), hcx, hcy + hh * 0.42)
    if goc == '34':
        _dau_34(B, S, hcx, hcy, hw, hh, h, K)
    else:
        _dau_ng(B, S, hcx, hcy, hw, hh, h)
    c.restore()
    return dict(hong_y=hong_y, T=T)


def _op(a_, b_, op):
    return skia.Op(a_, b_, op)


def _dau_34(B, S, cx, cy, w, h_, h, K):
    c = B.c
    da, (kieu_toc, mau_toc) = S['da'], S['toc']
    c.save(); c.translate(-h * w * 0.14, 0)
    TOC[kieu_toc](B, cx, cy, w, h_, mau_toc, truoc=False)       # búi/kẹp phía sau (Má)
    c.restore()
    dau = oval(cx, cy, w / 2, h_ / 2)
    B.khoi(dau, da)
    # mặt: dời về hướng nhìn + bóp ngang
    c.save()
    px = cx + h * w * K['mat_doi']
    c.translate(px, 0); c.scale(K['mat_bop'], 1); c.translate(-cx, 0)
    S2 = dict(S); S2['mat'] = dict(S['mat'], bong_tai=False)
    ve_mat(B, S2, cx, cy, w, h_)
    c.restore()
    # tóc trước dời nhẹ theo hướng
    c.save(); c.clipPath(oval(cx, cy - h_ * 0.02, w * 0.57, h_ * 0.56), doAntiAlias=True)
    c.clipRect(skia.Rect.MakeLTRB(cx - w, cy - h_, cx + w, cy - h_ * 0.01))      # bỏ tóc mai (lòi cạnh mắt khi xoay)
    c.translate(h * w * 0.05, 0)
    TOC[kieu_toc](B, cx, cy, w, h_, mau_toc, truoc=True)
    c.restore()
    # khối tóc phía sau (bên khuất) – vẽ SAU tóc trước cho khỏi lộ nét răng cưa
    sau = poly([(cx + h * u * w, cy + v * h_) for u, v in
                ((-0.7, -0.7), (0.05, -0.7), (0.0, -0.34), (-0.14, -0.26), (-0.22, -0.08), (-0.23, 0.22), (-0.7, 0.26))])
    sau = _op(sau, oval(cx, cy - h_ * 0.01, w * 0.535, h_ * 0.525), skia.PathOp.kIntersect_PathOp)
    B.khoi(sau, mau_toc)
    # tai phía gần
    B.khoi(oval(cx - h * w * 0.29, cy + h_ * 0.11, w * 0.07, h_ * 0.10), da)
    c.drawLine(cx - h * w * 0.30, cy + h_ * 0.07, cx - h * w * 0.27, cy + h_ * 0.14, net(B.L * 0.6, toi(da, 0.7)))


def _dau_ng(B, S, cx, cy, w, h_, h):
    c = B.c
    da, (kieu_toc, mau_toc) = S['da'], S['toc']
    M = S['mat']
    w = w * 0.94
    # mũi nhô + đầu
    dau = oval(cx, cy, w / 2, h_ / 2)
    mui = oval(cx + h * w * 0.47, cy + h_ * 0.20, w * 0.055, h_ * 0.04)
    B.khoi(_op(dau, mui, skia.PathOp.kUnion_PathOp), da)
    # tóc: chỏm + phủ nửa sau, mái lởm chởm phía trước
    pts = [(-0.75, -0.75), (0.75, -0.75), (0.56, -0.24), (0.44, -0.30), (0.36, -0.14), (0.28, -0.30),
           (0.18, -0.16), (0.08, -0.32), (0.0, -0.10), (-0.08, -0.02), (-0.14, 0.12), (-0.12, 0.30), (-0.75, 0.32)]
    toc = poly([(cx + h * u * w, cy + v * h_) for u, v in pts])
    toc = _op(toc, oval(cx - h * w * 0.01, cy - h_ * 0.01, w * 0.535, h_ * 0.525), skia.PathOp.kIntersect_PathOp)
    B.khoi(toc, mau_toc, corner=4)
    if kieu_toc == 'bao':        # chỏm dựng
        pa = skia.Path(); pa.moveTo(cx - h * w * 0.02, cy - h_ * 0.48)
        pa.cubicTo(cx - h * w * 0.02, cy - h_ * 0.70, cx - h * w * 0.20, cy - h_ * 0.72, cx - h * w * 0.20, cy - h_ * 0.62)
        pa.cubicTo(cx - h * w * 0.14, cy - h_ * 0.62, cx - h * w * 0.12, cy - h_ * 0.55, cx - h * w * 0.12, cy - h_ * 0.47); pa.close()
        B.khoi(pa, mau_toc)
    # tai
    B.khoi(oval(cx - h * w * 0.08, cy + h_ * 0.13, w * 0.07, h_ * 0.10), da)
    ta = skia.Path(); ta.moveTo(cx - h * w * 0.06, cy + h_ * 0.09); ta.quadTo(cx - h * w * 0.11, cy + h_ * 0.13, cx - h * w * 0.06, cy + h_ * 0.17)
    c.drawPath(ta, net(B.L * 0.6, toi(da, 0.7)))
    # mắt (1 con) + mày
    ex, ey = cx + h * w * 0.26, cy + h_ * 0.07
    rx, ry = w * 0.12 * 0.70, h_ * 0.12 * 1.08
    if M.get('chop', 0) > 0.5 or M['mat'] == 'hip':
        pa = skia.Path(); pa.moveTo(ex - rx, ey + ry * 0.1); pa.quadTo(ex, ey + ry * 0.55, ex + rx, ey + ry * 0.1)
        c.drawPath(pa, net(B.L * 1.1))
    else:
        c.drawPath(oval(ex, ey, rx, ry), to(TRANG)); c.drawPath(oval(ex, ey, rx, ry), net(B.L * 0.8))
        px = ex + h * rx * 0.38
        c.drawCircle(px, ey + ry * 0.15, rx * 0.55, to(0xFF2A1E1A))
        c.drawCircle(px - h * rx * 0.10, ey - ry * 0.02, rx * 0.17, to(TRANG))
    yb = ey - ry - h_ * 0.05
    pa = skia.Path(); pa.moveTo(ex - h * rx * 0.9, yb + h_ * 0.02); pa.quadTo(ex, yb - h_ * 0.03, ex + h * rx * 1.0, yb + h_ * 0.01)
    c.drawPath(pa, net(B.L * 1.3))
    # má hồng
    c.drawPath(oval(cx + h * w * 0.18, ey + ry + h_ * 0.07, w * 0.07, h_ * 0.035), to(0x55EF6F6F))
    # miệng cười (nửa)
    mx, my = cx + h * w * 0.36, cy + h_ * 0.30
    m = skia.Path(); m.moveTo(mx - h * w * 0.06, my - h_ * 0.02)
    m.quadTo(mx + h * w * 0.02, my + h_ * 0.12, mx + h * w * 0.11, my - h_ * 0.035); m.close()
    c.drawPath(m, to(0xFF8E3434))
    c.save(); c.clipPath(m, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(mx - w * 0.2, my - h_ * 0.05, mx + w * 0.2, my + h_ * 0.005), to(TRANG))
    c.restore()
    c.drawPath(m, net(B.L * 0.85))
