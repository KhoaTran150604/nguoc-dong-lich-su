"""Bộ phận cho dự án LIMITED ANIMATION VĂN HỌC VN (đầu to giữa thân, không tay, không chân).

Mặt `mat_ct` vẽ bám bảng biểu cảm mẫu người dùng gửi 24/11/2026 (ông nông dân khăn trán):
mắt bầu dục trắng viền đậm + ngươi đen, mày ngắn dày, mũi móc, nếp chân chim, râu lún phún, mồ hôi, nước mắt.
Biểu cảm là PRESET (BIEU_CAM) – mỗi preset = kiểu mắt + mày + miệng + phụ kiện, dùng lại khi làm hoạt hình.
"""
import math

from but import cong, da_giac, duong, elip, hop, net_thuon, sang, toi, tron
from bo_phan import _pts, _pts_b, _tron_mau

# ─────────────────────────── BIỂU CẢM ───────────────────────────
# mat: mo | to | sao | cung_tren (^) | cung_duoi (∪ ngủ) | nua (mệt) | gian | buon
# may: (lệch đầu TRONG, lệch đầu NGOÀI) theo R, âm = nâng lên; may_lech: mày phải khác mày trái (bối rối)
# mieng: cuoi | cuoi_to | cuoi_mo | o | buon | meo | rang | ngap | nho
BIEU_CAM = dict(
    hien=dict(mat='mo', may=(0.0, 0.0), mieng='cuoi', nep_cuoi=True),
    cuoi=dict(mat='cung_tren', may=(-0.04, -0.02), mieng='cuoi_to', ma=1.4, nep_cuoi=True),
    ngac=dict(mat='to', may=(-0.10, -0.10), mieng='o', mo_hoi=1),
    gian=dict(mat='gian', may=(0.09, -0.05), mieng='buon', nep_tran=True),
    buon=dict(mat='buon', may=(-0.09, 0.05), mieng='buon', nuoc_mat=True),
    met=dict(mat='nua', may=(-0.02, 0.05), mieng='ngap', mo_hoi=1),
    boi_roi=dict(mat='mo', may=(0.0, 0.0), may_lech=(-0.10, 0.06), mieng='meo', nhin=(0.5, -0.4)),
    hung_khoi=dict(mat='sao', may=(-0.06, -0.06), mieng='cuoi_mo', ma=1.4),
    so=dict(mat='to', may=(-0.10, 0.04), mieng='rang', mo_hoi=2),
    ngu=dict(mat='cung_duoi', may=(0.0, 0.03), mieng='nho'),
)


def mat_ct(b, k, S):
    M = S['mat_ct']
    P = dict(BIEU_CAM[M.get('bieu_cam', 'hien')])
    P.update(M.get('ep', {}))                      # ép riêng từng thành phần
    ink = b.muc
    da = S['mau']['da']
    mt = M.get('mau_net', _tron_mau(da, '#5A3A30', 0.55))       # màu nếp nhăn
    vt = M.get('vt', [(-0.38, 0.05), (0.38, 0.05)])
    rx, ry = k.r(M.get('rx', 0.115)), k.r(M.get('ry', 0.155))
    # má hồng
    ma = M.get('mau_ma', '#F4A7A0')
    km = P.get('ma', 1.0) * M.get('ma_k', 1.0)
    for i, (dx, dy) in enumerate(vt):
        x, y = k.H(dx + (-0.14 if i == 0 else 0.14), dy + 0.30)
        if km > 0:
            b.to(elip(x, y, k.r(0.13 * km), k.r(0.075 * km)), ma, 200)
    # râu lún phún quanh cằm
    if M.get('rau_cham'):
        for a in range(52, 129, 8):
            for j, d in enumerate((0.84, 0.74)):
                g = math.radians(a + (4 if j else 0))
                x, y = k.H(math.cos(g) * d * 1.02, math.sin(g) * d * 0.98)
                b.to(tron(x, y, k.r(0.016)), M.get('mau_rau', '#6A5A55'))
    # nếp mũi–má (người già)
    for seg in M.get('nep', []):
        b.net(_pts(k, seg), 'ct', mt)
    if P.get('nep_tran') or M.get('nep_tran'):
        for dy in (-0.42, -0.34):
            b.net([k.H(-0.20, dy), k.H(0.0, dy - 0.03), k.H(0.20, dy)], 'ct', mt)
    nhin = P.get('nhin', M.get('nhin', (0.0, 0.0)))
    for i, (dx, dy) in enumerate(vt):
        x, y = k.H(dx, dy)
        s = -1 if i == 0 else 1                                    # s = phía NGOÀI của mắt này
        fx = M.get('mat_xa', 1.0) if i == 1 else 1.0         # mắt phía xa hẹp hơn (mặt 3/4)
        _mat(b, k, P['mat'], x, y, rx * fx, ry, s, nhin, da, ink, M)
        # nếp chân chim + nếp cười dưới mắt (người già)
        if M.get('gia'):
            for j in range(2):
                b.net([(x + s * rx * 1.45, y - ry * 0.25 + j * ry * 0.50),
                       (x + s * rx * 1.95, y - ry * 0.35 + j * ry * 0.70)], 'ct', mt)
            if P.get('nep_cuoi'):
                b.net([(x - rx * 0.7, y + ry * 1.45), (x, y + ry * 1.65), (x + rx * 0.7, y + ry * 1.45)], 'ct', mt)
        # lông mày ngắn dày
        tr, ng = P['may']
        if P.get('may_lech') and i == 1:
            tr, ng = P['may_lech']
        w = k.r(M.get('may_rong', 0.24))
        y0 = y - k.r(M.get('may_cao', 0.27))
        xi, xo = x - s * w / 2, x + s * w / 2
        pts = [(xi, y0 + k.r(tr)), (x, y0 + k.r(min(tr, ng)) - k.r(M.get('may_cong', 0.025))), (xo, y0 + k.r(ng))]
        b.to(net_thuon(pts, k.r(0.045), k.r(M.get('may_day', 0.065)), k.r(0.04)), M.get('mau_may', ink))
    # mũi móc
    x, y = k.H(*M.get('mui_vt', (0.03, 0.24)))
    if M.get('mui', True):
        b.net([(x - k.r(0.01), y - k.r(0.09)), (x + k.r(0.06), y + k.r(0.03)), (x - k.r(0.03), y + k.r(0.06))],
              'ct', M.get('mau_mui', _tron_mau(da, '#6A3A30', 0.75)))
    _mieng(b, k, P['mieng'], k.H(*M.get('mieng_vt', (0.0, 0.47))), k.r(M.get('mieng_rong', 0.26)), ink)
    # ăn trầu + nhuộm răng đen (phụ nữ đầu XX): môi đỏ nhẹ, răng đen lộ khi cười
    mx, my = k.H(*M.get('mieng_vt', (0.0, 0.47)))
    mw = k.r(M.get('mieng_rong', 0.26))
    if M.get('moi_trau'):
        b.to(elip(mx, my + k.r(0.025), mw * 0.50, k.r(0.040)), M.get('mau_moi_trau', '#B3302B'))
    if M.get('rang_den'):
        b.to(elip(mx, my + k.r(0.012), mw * 0.36, k.r(0.030)), M.get('mau_rang', '#1B1714'))
    # phụ kiện cảm xúc
    for j in range(P.get('mo_hoi', 0)):
        _giot(b, k, k.H(0.80 + 0.10 * j, -0.10 + 0.22 * j), k.r(0.09 - 0.02 * j))
    if P.get('nuoc_mat'):
        x, y = k.H(vt[0][0] + 0.02, vt[0][1] + 0.30)
        _giot(b, k, (x, y), k.r(0.07))


def _mat(b, k, kieu, x, y, rx, ry, s, nhin, da, ink, M):
    vien = k.r(M.get('mat_vien', 0.032))
    if kieu in ('cung_tren', 'cung_duoi'):
        c = -0.75 if kieu == 'cung_tren' else 0.55
        b.to(net_thuon([(x - rx * 1.05, y + ry * 0.25), (x, y + ry * c), (x + rx * 1.05, y + ry * 0.25)],
                       k.r(0.03), k.r(0.05), k.r(0.03)), ink)
        return
    f = 1.28 if kieu == 'to' else 1.0
    oval = elip(x, y, rx * f, ry * f)
    xi, xo = x - s * rx * 1.6, x + s * rx * 1.6
    mi = None                                                      # đường mí cắt mắt (trong → ngoài)
    if kieu == 'nua':
        mi = ((xi, y - ry * 0.05), (xo, y - ry * 0.05))
    elif kieu == 'gian':
        mi = ((xi, y + ry * 0.10), (xo, y - ry * 0.75))
    elif kieu == 'buon':
        mi = ((xi, y - ry * 0.80), (xo, y + ry * 0.05))
    eye = oval
    if mi:
        (ax, ay), (bx_, by_) = mi
        eye = oval & da_giac([(ax, ay), (bx_, by_), (bx_, y + ry * 3), (ax, y + ry * 3)])
    b.to(eye, '#FFFFFF')
    n0 = M.get('nguoi', 0.66)                                     # cỡ ngươi (0.30 = chấm nhỏ kiểu Chí Phèo)
    nr = {'to': n0 * 0.64, 'sao': 0.80}.get(kieu, n0)
    px, py = x + nhin[0] * rx * 0.35, y + nhin[1] * ry * 0.30 + (ry * 0.18 if mi else 0)
    with b.cat(eye):
        if nr > 0.02:                                              # nguoi=0 → mắt vòng đen dày, lòng trắng, không ngươi
            b.to(elip(px, py, rx * nr, ry * nr * (1.0 if M.get('nguoi_tron') else 0.92)), ink)
        if kieu == 'sao':
            b.to(tron(px - rx * 0.28, py - ry * 0.30, rx * 0.26), '#FFFFFF')
            b.to(tron(px + rx * 0.25, py + ry * 0.28, rx * 0.12), '#FFFFFF')
    b.ke(eye, vien)
    if mi:                                                         # mí dày đè lên mép cắt
        (ax, ay), (bx_, by_) = mi
        b.to(net_thuon([(ax + (bx_ - ax) * 0.2, ay + (by_ - ay) * 0.2), (bx_ - (bx_ - ax) * 0.2, by_ - (by_ - ay) * 0.2)],
                       k.r(0.03), k.r(0.05), k.r(0.03)), ink)


def _mieng(b, k, kieu, p, w, ink):
    if not kieu:                                                   # mặt lạnh: không vẽ miệng (kiểu mẫu Chí Phèo)
        return
    x, y = p
    r = k.r
    do, luoi = '#8A2A26', '#E8837A'
    if kieu == 'cuoi':
        b.to(net_thuon([(x - w / 2, y - r(0.02)), (x, y + r(0.07)), (x + w / 2, y - r(0.02))], r(0.015), r(0.04), r(0.015)), ink)
    elif kieu in ('cuoi_to', 'cuoi_mo'):
        h = r(0.20 if kieu == 'cuoi_to' else 0.13)
        ww = w * (1.15 if kieu == 'cuoi_to' else 0.85)
        mo = cong([(x - ww / 2, y - r(0.02), 0), (x + ww / 2, y - r(0.02), 0), (x + ww * 0.30, y + h * 0.85),
                   (x, y + h), (x - ww * 0.30, y + h * 0.85)])
        b.to(mo, do)
        with b.cat(mo):
            b.to(elip(x, y + h * 1.05, ww * 0.30, h * 0.45), luoi)
        b.ke(mo, b.D['ct'] * 1.2)
    elif kieu == 'o':
        o = elip(x, y + r(0.04), r(0.06), r(0.08))
        b.to(o, do)
        b.ke(o, b.D['ct'] * 1.2)
    elif kieu == 'buon':
        b.to(net_thuon([(x - w * 0.42, y + r(0.06)), (x, y - r(0.02)), (x + w * 0.42, y + r(0.06))], r(0.015), r(0.04), r(0.015)), ink)
    elif kieu == 'meo':
        b.to(net_thuon([(x - w * 0.42, y + r(0.02)), (x - w * 0.15, y - r(0.03)), (x + w * 0.12, y + r(0.04)),
                        (x + w * 0.42, y - r(0.01))], r(0.015), r(0.035), r(0.015)), ink)
    elif kieu == 'rang':
        hr = cong([(x - w * 0.50, y - r(0.05)), (x + w * 0.50, y - r(0.05)), (x + w * 0.48, y + r(0.08)),
                   (x - w * 0.48, y + r(0.08))], 0.6)
        b.to(hr, '#FFFFFF')
        with b.cat(hr):
            b.ke(cong([(x - w, y + r(0.015), 0), (x + w, y + r(0.015), 0), (x + w, y + r(0.02), 0), (x - w, y + r(0.02), 0)]), r(0.012))
            for t in (-0.25, 0.0, 0.25):
                b.ke(cong([(x + w * t, y - r(0.1), 0), (x + w * t, y + r(0.1), 0), (x + w * t + 1, y + r(0.1), 0)]), r(0.012))
        b.ke(hr, b.D['ct'] * 1.2)
    elif kieu == 'ngap':
        o = elip(x, y + r(0.03), r(0.07), r(0.05), -10)
        b.to(o, do)
        b.ke(o, b.D['ct'] * 1.2)
    else:   # nho
        b.to(net_thuon([(x - w * 0.22, y), (x, y + r(0.015)), (x + w * 0.22, y)], r(0.012), r(0.03), r(0.012)), ink)


def _giot(b, k, p, r):
    """Giọt mồ hôi / nước mắt: giọt nhọn đầu, xanh nhạt, viền mảnh, đốm sáng."""
    x, y = p
    g = cong([(x, y - r * 1.6, 0), (x + r * 0.75, y - r * 0.1), (x + r * 0.55, y + r * 0.7), (x, y + r),
              (x - r * 0.55, y + r * 0.7), (x - r * 0.75, y - r * 0.1)])
    b.to(g, '#BFE3F2')
    b.ke(g, b.D['ct'])
    b.to(elip(x - r * 0.25, y + r * 0.1, r * 0.15, r * 0.28), '#FFFFFF')


# ─────────────────────────── TAI NỔI TRÊN TÓC ───────────────────────────
def tai_noi(b, k, S):
    """Tai vẽ ĐÈ lên mảng tóc mai (mặt 3/4: tai phía sau nằm giữa tóc). S['tai_noi'] = dict(vt, rx, ry, xoay)."""
    T = S['tai_noi']
    da = S['mau']['da']
    x, y = k.H(*T.get('vt', (-0.68, 0.18)))
    rx, ry = k.r(T.get('rx', 0.15)), k.r(T.get('ry', 0.20))
    h = elip(x, y, rx, ry, T.get('xoay', 8))
    if T.get('kieu') == 'C':                                       # chữ C hở phía mặt, không xoáy trong
        b.to(h, da)
        pts = [(x + rx * math.cos(math.radians(g)), y + ry * math.sin(math.radians(g))) for g in range(-70, -289, -12)]
        b.ke(duong(pts), b.D['ngoai'] * T.get('vien', 0.85))
        return h
    b.khoi(h, da, 'trong', dang=False)
    b.net([(x + rx * 0.25, y - ry * 0.45), (x - rx * 0.30, y - ry * 0.15), (x - rx * 0.20, y + ry * 0.30),
           (x + rx * 0.20, y + ry * 0.45)], 'ct')
    return h


# ─────────────────────────── KHĂN TRÁN ───────────────────────────
def khan_tran(b, k, S):
    """Khăn quấn trán: dải ôm đầu giữa hai đường cong + nút buộc bên phải ảnh + hai tà buông."""
    Kt = S['khan_tran']
    c = S['mau']['khan']
    y0, y1 = Kt.get('tren', -0.66), Kt.get('duoi', -0.34)
    no = k.r(Kt.get('no', 0.06))
    tren = [k.H(-1.4, y0 + 0.16), k.H(0, y0), k.H(1.4, y0 + 0.10)]
    duoi = [k.H(1.4, y1 + 0.12), k.H(0, y1), k.H(-1.4, y1 + 0.18)]
    dai = cong([p + (0,) if j in (0, 2) else p for j, p in enumerate(tren)] +
               [p + (0,) if j in (0, 2) else p for j, p in enumerate(duoi)], 0.9) & k.dau().phong(no)
    b.khoi(dai, c)
    with b.cat(dai):
        b.bong(dai, toi(c, 0.12), 0, k.r(0.07))
        for t in (-0.45, 0.15):
            b.net([k.H(t - 0.25, (y0 + y1) / 2 + 0.02), k.H(t + 0.25, (y0 + y1) / 2 - 0.03)], 'ct', toi(c, 0.25))
    # nút + 2 tà bên phải
    nx, ny = Kt.get('nut', (0.92, -0.42))
    x, y = k.H(nx, ny)
    for (ex, ey, w) in ((0.50, 0.30, 0.13), (0.40, -0.08, 0.12)):
        ta = net_thuon([(x, y), (x + k.r(ex * 0.55), y + k.r(ey * 0.6)), (x + k.r(ex), y + k.r(ey))],
                       k.r(w), k.r(w * 1.15), k.r(w * 0.7), dau_tron=False)
        b.khoi(ta, c)
        with b.cat(ta):
            b.bong(ta, toi(c, 0.12), k.r(0.03), k.r(0.05))
    nut = elip(x, y, k.r(0.13), k.r(0.11), 20)
    b.khoi(nut, c)
    with b.cat(nut):
        b.bong(nut, toi(c, 0.12), k.r(0.04), k.r(0.04))
    b.net([(x - k.r(0.06), y - k.r(0.04)), (x + k.r(0.05), y + k.r(0.05))], 'ct', toi(c, 0.30))
    return dai


# ─────────────────────────── ÁO GI-LÊ + KHĂN VAI ───────────────────────────
def ao_gile(b, k, S):
    """Thân 'bia mộ': áo trong ở giữa, gi-lê hai vạt + 2 túi, khăn vắt vai buông hai bên, quần ở đáy."""
    A, m = S['ao_gile'], S['mau']
    R = k.R
    body = k.than()
    c, ct, cq = m['ao'], m.get('ao_trong', '#3A3640'), m['quan']
    b.khoi(body, c)
    gy = k.top + k.r(A.get('gau', 1.25))
    with b.cat(body):
        hx = k.r(A.get('mo', 0.20))
        b.to(da_giac([(k.bx - hx * 0.6, k.top - R), (k.bx + hx * 0.6, k.top - R), (k.bx + hx, gy), (k.bx - hx, gy)]), ct)
        for sg in (-1, 1):                                           # mép vạt gi-lê
            b.net([(k.bx + sg * hx * 0.6, k.top), (k.bx + sg * hx, gy)], 'trong', thuon=False)
        b.bong(body, toi(c, 0.10), k.r(0.22), 0)
        b.to(elip(k.hx + k.r(0.1), k.top - k.r(0.02), k.r(0.85), k.r(0.22)), toi(c, 0.14))
        for dx in A.get('tui', (-0.42, 0.42)):                       # túi
            x, y = k.B(dx, A.get('tui_y', 0.85))
            t = hop(x - k.r(0.17), y - k.r(0.04), x + k.r(0.17), y + k.r(0.20))
            b.ke(t, b.D['ct'])
            b.net([(x - k.r(0.17), y + k.r(0.04)), (x + k.r(0.17), y + k.r(0.04))], 'ct')
        quan = body & hop(k.bx - 3 * R, gy, k.bx + 3 * R, k.bot + R)
        b.to(quan, cq)
        b.to(quan - quan.dich(-k.r(0.18), 0), sang(cq, 0.05))
        b.to(hop(k.bx - 3 * R, gy, k.bx + 3 * R, gy + k.r(0.06)), toi(cq, 0.3))
        for seg in A.get('nep', []):
            b.net(_pts_b(k, seg), 'ct', toi(c, 0.22))
        b.ke(cong([(k.bx - 2 * R, gy, 0), (k.bx + 2 * R, gy, 0), (k.bx + 2 * R, gy + 1, 0), (k.bx - 2 * R, gy + 1, 0)]),
             b.D['trong'])
    # khăn vắt vai (vẽ đè, có rìa tua)
    if A.get('khan_vai'):
        cv = m.get('khan_vai', '#C9D3D8')
        for sg in (-1, 1):
            x0 = k.bx + sg * k.r(0.34)
            kh = cong([(x0 - k.r(0.13), k.top - k.r(0.10)), (x0 + k.r(0.13), k.top - k.r(0.10)),
                       (x0 + k.r(0.12 + 0.02 * sg), k.top + k.r(0.62), 0), (x0 - k.r(0.12 - 0.02 * sg), k.top + k.r(0.66), 0)], 0.8)
            b.khoi(kh, cv, 'trong', dang=False)
            with b.cat(kh):
                b.bong(kh, toi(cv, 0.10), k.r(0.06), 0)
            yb = k.top + k.r(0.64)
            for t in (-0.07, 0.0, 0.07):
                b.net([(x0 + k.r(t), yb), (x0 + k.r(t + 0.01), yb + k.r(0.08))], 'ct')
    b.dang.append(body)
    return body


# ─────────────────────────── KHĂN QUÀNG CỔ CARO ───────────────────────────
def khan_caro(b, k, S):
    """Khăn quàng caro đen–trắng–xám: vòng ôm dưới cằm (tách đầu với thân, KHÔNG vẽ cổ) + 1 tà buông trước ngực.
    S['khan_caro'] = dict(vong=[điểm theo R tâm đầu], ta=[điểm], o=cỡ ô caro)."""
    Kc = S['khan_caro']
    m = S['mau']
    nen, dam, nhat = m.get('khan', '#F4F2EE'), m.get('khan_dam', '#2A2A2C'), m.get('khan_nhat', '#8C8C90')
    o = k.r(Kc.get('o', 0.10))

    def caro(h, lech=0.0):
        b.to(h, nen)
        with b.cat(h):
            x0, y0 = k.H(-1.6, 0.5)
            x0 += lech * o
            for j in range(40):                                    # sọc dọc + ngang xen kẽ đậm / nhạt
                c = dam if j % 2 == 0 else nhat
                w = o * (0.45 if j % 2 == 0 else 0.25)
                x = x0 + j * o
                b.to(hop(x, y0, x + w, y0 + k.r(2.5)), c)
                y = y0 + j * o
                b.to(hop(x0, y, x0 + k.r(3.2), y + w), c)
        b.ke(h, b.D['trong'])

    ta = cong(_pts(k, Kc['ta']), 0.85)
    caro(ta, 0.5)
    for (dx, dy) in Kc.get('tua', []):                             # tua rìa ở mép dưới tà
        x, y = k.H(dx, dy)
        b.net([(x, y), (x, y + k.r(0.07))], 'ct', thuon=False)
    vong = cong(_pts(k, Kc['vong']), 0.9)
    caro(vong)
    for seg in Kc.get('nep', []):                                  # nếp xoắn của khăn
        b.net(_pts(k, seg), 'trong')
    b.dang.append(vong)
    b.dang.append(ta)
    return vong


# ─────────────────────────── ÁO CÁNH + YẾM + VÁY ĐEN (Nhu, miền Bắc đầu XX) ───────────────────────────
def ao_vay(b, k, S):
    """Thân 'áo cánh nâu cúc giữa' + YẾM đỏ mặc trong cổ áo + VÁY đen (váy đụp) từ ngang hông xuống đáy.
    Thay cho quần (ao_cuc). S['ao_vay'] = dict(gau=độ cao gấu áo cánh, yem_sau=độ sâu yếm, nep_x, cuc, nep).
    S['mau'] thêm tuỳ chọn: 'vay' (màu váy), 'yem' (màu yếm)."""
    A, m = S['ao_vay'], S['mau']
    R = k.R
    c = m['ao']
    cv = m.get('vay', '#2A2A30')
    cy = m.get('yem', '#B5474C')
    gy = k.top + k.r(A.get('gau', 1.25))                         # gấu áo cánh: trên đó là áo, dưới là váy
    body = k.than()
    b.khoi(body, c)
    with b.cat(body):
        b.bong(body, toi(c, 0.09), k.r(0.24), 0)
        vay = body & hop(k.bx - 3 * R, gy, k.bx + 3 * R, k.bot + R)
        b.to(vay, cv)                                            # váy đen
        b.ke(duong([(k.bx - 2 * R, gy), (k.bx, gy + k.r(0.04)), (k.bx + 2 * R, gy)]), b.D['trong'])   # gấu áo
        # thắt lưng vải buộc nơ (kiểu áo lá đỏ + dây lưng nâu)
        if A.get('that_lung'):
            tl = body & hop(k.bx - 3 * R, gy - k.r(0.14), k.bx + 3 * R, gy + k.r(0.02))
            b.to(tl, A.get('mau_that_lung', '#6B4A36'))
            b.ke(tl, b.D['trong'])
        # yếm đỏ: hình yếm từ dưới cổ xuống ngực, nằm trong cổ áo cánh
        ys = A.get('yem_sau', 0.80)
        if A.get('yem', True):
            yem = body & da_giac([k.B(-0.30, 0.02), k.B(0.30, 0.02), k.B(0.22, ys),
                                  k.B(0.0, ys + 0.16), k.B(-0.22, ys)])
            b.to(yem, cy)
            # cổ áo cánh: 2 mép áo ôm hai bên yếm
            for sg in (-1, 1):
                b.net([k.B(sg * 0.33, 0.0), k.B(sg * 0.26, ys - 0.02)], 'ct', toi(c, 0.25), thuon=False)
        # nẹp + hàng cúc bên phải (mặt 3/4)
        nx = A.get('nep_x', 0.16)
        if nx is not None:
            b.net([k.B(nx, 0.06), k.B(nx + 0.01, A.get('gau', 1.25) - 0.02)], 'ct', toi(c, 0.25), thuon=False)
        for dy in A.get('cuc', (0.22, 0.48, 0.74, 1.00)):
            x, y = k.B(nx + 0.07, dy)
            b.khoi(tron(x, y, k.r(0.045)), m.get('cuc', toi(c, 0.30)), 'ct', dang=False)
        for seg in A.get('nep', []):
            b.net(_pts_b(k, seg), 'ct', toi(c, 0.20))
    return body
