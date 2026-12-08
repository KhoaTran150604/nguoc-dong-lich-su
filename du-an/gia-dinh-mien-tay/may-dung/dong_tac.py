"""THƯ VIỆN ĐỘNG TÁC – viết một lần, duyệt một lần, kịch bản gọi tên là dùng.

Mỗi động tác: ham(ma, st, pt, *tham_so) → dict(dur, f, cuoi, su_kien, loi)
  st      trạng thái lúc bắt đầu: x, g, z, chan, cam (đồ đang cầm), tren (đang đứng trên gì)
  f(t)    tư thế tại giây t (0..dur) – tư thế thế giới, xem rig.py
  cuoi    trạng thái khi xong
  su_kien [(t, việc)] – vd đồ rời tay sang mặt tivi
  loi     lỗi phát hiện TRƯỚC khi vẽ (chưa tới ghế, với không tới, …)

Nguyên tắc chung (luật hoạt hình): lấy đà trước khi làm · chậm dần khi bắt đầu/dừng · chân chạm đất
thì ĐỨNG YÊN (không trượt) · đầu/tay đi trễ một nhịp · sau khi dừng có nhún nhẹ.

Lớp ĐỨNG THỞ (thở + chớp mắt) cộng lên mọi động tác – xem `dung_tho`.
"""
import math

import phim_truong as P
import rig


# =================================================================== tiện ích nội suy
def muot(k):
    k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)


def tron(a, b, k):
    if isinstance(a, tuple):
        return tuple(tron(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k


def kf(keys, t, em=muot):
    """khoá hình [(t, giá trị)] – giá trị số hoặc tuple; êm giữa các khoá."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t1:
            return tron(v0, v1, em((t - t0) / (t1 - t0)))
    return keys[-1][1]


def bac(keys, t):
    """khoá bật/tắt (không nội suy)."""
    v = keys[0][1]
    for t0, v0 in keys:
        if t >= t0:
            v = v0
    return v


def chan_tu_nhien(ma, x, g):
    return dict(rig.hinh(ma, x, g)['chan0'])


# =================================================================== 0 · ĐỨNG THỞ (lớp nền, luôn bật)
def dung_tho(p, T, hat=0.0):
    """cộng nhịp thở + chớp mắt + đầu đung đưa rất nhẹ lên tư thế p (giây toàn cục T)."""
    p = dict(p)
    p['nhun'] = p.get('nhun', 0.0) + 0.006 * math.sin(2 * math.pi * (T + hat) / 2.3)
    p.setdefault('nghieng', 0.0)
    p['nghieng'] += 1.2 * math.sin(2 * math.pi * (T + hat) / 4.1)
    if 'chop' not in p:
        p['chop'] = 1 if ((T + hat * 1.7) % 3.3) < 0.11 else 0
    return p


# =================================================================== 1 · ĐI
def di(ma, st, pt, toi, toc=240):
    """đi tới điểm `toi` (x, z) trên sàn. Bước–khép (chân không bắt chéo), chân trụ đứng yên, thân nhấp nhô, tay vung."""
    x0, g0 = st['x'], st['g']
    x1, g1 = toi
    loi = []
    if st.get('tren'):
        loi.append(f'❌ {ma} đang đứng trên "{st["tren"]}" – phải "xuong" trước khi đi')
    if st.get('ngoi'):
        loi.append(f'❌ {ma} đang ngồi trên "{st["ngoi"]}" – phải "day" (đứng dậy) trước khi đi')
    dx, dz = x1 - x0, g1 - g0
    dist = math.hypot(dx, dz * 1.5)
    dur = max(0.7, dist / toc + 0.35)
    ta = td = min(0.32, dur / 3)
    vmax = 1.0 / (dur - ta / 2 - td / 2)

    def p_(t):                    # quãng đã đi 0..1 – tăng tốc / đều / giảm tốc
        t = max(0.0, min(dur, t))
        if t < ta:
            return 0.5 * vmax * t * t / ta
        if t < dur - td:
            return vmax * (ta / 2 + (t - ta))
        return 1 - 0.5 * vmax * (dur - t) ** 2 / td

    def v_(t):                    # tốc độ tương đối 0..1
        if t < ta:
            return t / ta
        if t > dur - td:
            return max(0.0, (dur - t) / td)
        return 1.0

    def than(t):
        k = p_(t); return (x0 + dx * k, g0 + dz * k)

    huong = 1 if dx >= 0 else -1
    h0 = rig.hinh(ma, x0, g0)
    if abs(dx) > 1.2 * abs(dz) and abs(dx) > 40:
        return _di_34(ma, st, x0, g0, x1, g1, dur, p_, v_, huong, h0, loi)
    lan = {s: (s * h0['b'] * 0.5, -h0['cw'] * 0.8) for s in (-1, 1)}
    nhac = h0['T'] * 0.045
    N = max(2, round(dur / 0.17))            # bước ngắn, nhịp nhanh: chân không dạng quá rộng
    hb = dur / N
    # lịch bước: mỗi chân [(t_bắt_đầu_vung, từ, tới)]
    lich = {s: [] for s in (-1, 1)}
    cho = {s: (st.get('chan') or chan_tu_nhien(ma, x0, g0))[s] for s in (-1, 1)}
    cuoi_k = {s: max(k for k in range(N) if (k % 2 == 0) == (s == huong)) for s in (-1, 1)}
    for k in range(N):
        s = huong if k % 2 == 0 else -huong
        tb = k * hb
        # nhìn chính diện mà đi ngang → BƯỚC–KHÉP: chân trước bước tới chỗ thân SẼ tới, chân sau chỉ khép lại (không vượt)
        tc = dur if k == cuoi_k[s] else min(dur, tb + hb * (2.0 if s == huong else 1.0))
        bx, bz = than(tc)
        toi_ = (bx + lan[s][0], bz + lan[s][1])
        lich[s].append((tb, cho[s], toi_))
        cho[s] = toi_

    def chan(t):
        out = {}
        for s in (-1, 1):
            q = (lich[s][0][1] if lich[s] else cho[s])
            for tb, a, b in lich[s]:
                if t < tb:
                    break
                if t < tb + hb:
                    u = (t - tb) / hb
                    q = tron(a, b, muot(u)); q = (q[0], q[1] - nhac * math.sin(math.pi * u))
                    break
                q = b
            out[s] = q
        return out

    def f(t):
        bx, bz = than(t)
        v = v_(t)
        ph = math.pi * t / hb                       # nửa chu kỳ = 1 bước
        buoc = abs(math.sin(ph))
        return dict(x=bx, g=bz, z=bz, chan=chan(t),
                    nhun=(-0.011 * buoc + 0.004) * v,
                    tay_goc={s: (10 + 13 * math.sin(ph) * s * huong * v, 8 + 6 * v) for s in (-1, 1)},
                    nghieng=1.8 * math.sin(ph + 0.6) * v, dau_dx=0.006 * huong * v, nhin=0.45 * huong)

    cuoi = dict(st, x=x1, g=g1, z=g1, chan=chan(dur), tren=None)
    return dict(dur=dur, f=f, cuoi=cuoi, su_kien=[], loi=loi)


def _di_34(ma, st, x0, g0, x1, g1, dur, p_, v_, huong, h0, loi):
    """ĐI NGANG = XOAY ¾ về hướng đi (chốt 06/12): 2 chân bước qua nhau, pha bước theo QUÃNG ĐI
    (chân trụ lùi đúng bằng thân tiến → không trượt), tay vung ngược chân. Đầu/cuối: xoay người 1 khung."""
    import xoay
    sai = h0['chan_dai'] * 0.55 * xoay.CAU_HINH['34']['fx']
    L_ = math.hypot(x1 - x0, g1 - g0)
    cw = h0['cw']

    def f(t):
        k = p_(t)
        bx, bz = x0 + (x1 - x0) * k, g0 + (g1 - g0) * k
        v = v_(t)
        # bàn chân gần đúng (cho máy kiểm va chạm)
        chan = {s: (bx + s * cw * 1.5, bz - cw * 0.8) for s in (-1, 1)}
        return dict(x=bx, g=bz, z=bz, goc='34', huong=huong, chu_ky=L_ * k / (2 * sai), v=v, chan=chan,
                    nghieng=0.0)

    cuoi = dict(st, x=x1, g=g1, z=g1, chan=chan_tu_nhien(ma, x1, g1), tren=None)
    return dict(dur=dur, f=f, cuoi=cuoi, su_kien=[], loi=loi)


# =================================================================== 2 · LÊN GHẾ / XUỐNG GHẾ
LEN_DUR = 1.45


def _len(ma, st, ghe, ben):
    """khoá hình leo lên ghế từ bên `ben` (-1 trái / 1 phải). Trả f(t)."""
    q = -ben                                       # hướng đi vào ghế
    cx, z, Sy = ghe['x'], ghe['z'], ghe['mat_y']
    h = rig.hinh(ma, cx, Sy)
    x0 = st['x']
    ch0 = chan_tu_nhien(ma, x0, z)
    tr = -q                                        # chân sau (rời đất sau)
    # trên mặt ghế đứng khép (ghế hẹp): chân trước đặt MÉP GẦN-giữa, chân sau đặt mép gần → thân lệch về phía lên
    xc = cx - q * 10
    tren = {q: (xc + q * 24, h['chan0'][q][1]), tr: (xc - q * 26, h['chan0'][tr][1])}
    k_x = [(0, x0), (0.18, x0), (0.52, x0 + q * 22), (0.98, xc)]
    k_g = [(0, z), (0.52, z), (0.98, Sy)]
    k_nh = [(0, 0.0), (0.16, 0.028), (0.42, 0.012), (0.74, -0.014), (0.98, 0.0), (1.12, 0.02), (LEN_DUR, 0.0)]
    k_truoc = [(0, ch0[q]), (0.20, ch0[q]), (0.36, (tron(ch0[q][0], tren[q][0], 0.55), Sy - 40)), (0.50, tren[q])]
    k_sau = [(0, ch0[tr]), (0.60, ch0[tr]), (0.80, (tron(ch0[tr][0], tren[tr][0], 0.5), Sy - 52)), (0.97, tren[tr])]

    def f(t):
        return dict(x=kf(k_x, t), g=kf(k_g, t), z=z + 1 if t > 0.5 else z,
                    nhun=kf(k_nh, t), chan={q: kf(k_truoc, t), tr: kf(k_sau, t)},
                    nhin=0.35 * q if t < 1.0 else 0.0, dau_dx=0.012 * q * math.sin(math.pi * min(1, t / 1.0)))
    return f


def len_ghe(ma, st, pt, id_ghe):
    ghe = pt['dat'][id_ghe]
    loi = []
    ben = -1 if st['x'] < ghe['x'] else 1
    dd = P.diem(pt, f'{id_ghe}.{"trai" if ben < 0 else "phai"}', rig.hinh(ma, 0, 0)['nua_rong'])
    xa = math.hypot(st['x'] - dd[0], st['g'] - dd[1])
    if xa > 25:
        loi.append(f'❌ {ma} chưa tới sát "{id_ghe}" (còn cách {xa:.0f}px) – thêm dòng "di {id_ghe}.{"trai" if ben < 0 else "phai"}" trước')
    f = _len(ma, st, ghe, ben)
    cuoi = dict(st, x=f(LEN_DUR)['x'], g=ghe['mat_y'], z=ghe['z'] + 1, chan=f(LEN_DUR)['chan'], tren=id_ghe)
    return dict(dur=LEN_DUR, f=f, cuoi=cuoi, su_kien=[], loi=loi)


def xuong_ghe(ma, st, pt, ben='trai'):
    """bước xuống ghế về bên trái/phải = phát ngược khoá hình leo lên (chân phía bên xuống chạm đất trước)."""
    id_ghe = st.get('tren')
    loi = []
    if not id_ghe or id_ghe not in pt['dat']:
        return dict(dur=0.1, f=lambda t: {}, cuoi=st, su_kien=[], loi=[f'❌ {ma} đâu có đứng trên ghế nào'])
    ghe = pt['dat'][id_ghe]
    b = -1 if ben == 'trai' else 1
    dd = P.diem(pt, f'{id_ghe}.{ben}', rig.hinh(ma, 0, 0)['nua_rong'])
    ao = dict(st, x=dd[0], g=dd[1])
    f_len = _len(ma, ao, ghe, b)
    f = lambda t: f_len(LEN_DUR - t)                # noqa: E731
    cuoi = dict(st, x=dd[0], g=dd[1], z=dd[1], chan=chan_tu_nhien(ma, dd[0], dd[1]), tren=None)
    return dict(dur=LEN_DUR, f=f, cuoi=cuoi, su_kien=[], loi=loi)


# =================================================================== 3 · ĐẶT ĐỒ (đang cầm) LÊN MẶT ĐỠ
DAT_DUR = 1.75


def dat_do(ma, st, pt, vat, id_mat, x_dat=None):
    """quay lưng → giơ đồ lên → đặt xuống mặt đỡ → buông tay → quay lại. Đồ rời tay ở giây 0.92."""
    loi = []
    if st.get('cam') != vat:
        loi.append(f'❌ {ma} đâu có cầm "{vat}" (đang cầm: {st.get("cam")})')
    m = pt['mat'].get(id_mat)
    if m is None:
        return dict(dur=0.1, f=lambda t: {}, cuoi=st, su_kien=[], loi=[f'❌ không có mặt đỡ "{id_mat}"'])
    L_ = P.LOAI[pt['vat'][vat]['loai']]
    x, g = st['x'], st['g']
    h = rig.hinh(ma, x, g)
    ty = m['y']
    lo, hi = m['x0'] + L_['rong'] / 2 + 4, m['x1'] - L_['rong'] / 2 - 4
    if lo > hi:
        loi.append(f'❌ "{vat}" rộng hơn mặt "{id_mat}" – rớt'); lo = hi = m['tam']
    # CHỖ ĐẶT: gần người nhất mà MÁY QUAY CÒN THẤY (không nằm sau đầu chính mình) – trừ khi kịch bản chỉ định
    ne = h['hh'] * 1.02 / 2 + L_['rong'] / 2 + 4 if ty < h['dau'][1] + h['hh'] / 2 else 0
    ung = [min(max(x + d * ne, lo), hi) for d in (-1, 1)] if ne else [min(max(x, lo), hi)]
    tx = float(x_dat) if x_dat is not None else min(ung, key=lambda u: abs(u - x) + (0 if abs(u - x) >= ne - 1 else 999))
    huong = -1 if tx < x else 1
    lean = huong * min(28, abs(tx - x) * 0.25)                 # nghiêng người về phía chỗ đặt (chân giữ nguyên)
    nua = L_['rong'] / 2 - 6
    dat_ = {s: (tx + s * nua, ty - L_['cao'] * 0.55) for s in (-1, 1)}
    thieu = max(rig.tam_voi(ma, x + lean, g, dat_[s]) for s in (-1, 1))
    if thieu > 0:
        loi.append(f'❌ {ma} VỚI KHÔNG TỚI mặt "{id_mat}" (thiếu {thieu:.0f}px) – đứng lên ghế hoặc đứng sát hơn')
    nguc = {s: (x + s * nua, h['nguc'][1]) for s in (-1, 1)}
    gio = {s: (dat_[s][0], dat_[s][1] - 18) for s in (-1, 1)}
    buong_ = {s: (dat_[s][0] + s * 14, dat_[s][1] - 4) for s in (-1, 1)}
    h2 = rig.hinh(ma, x + lean, g)
    k_tay = {s: [(0, nguc[s]), (0.24, nguc[s]), (0.62, gio[s]), (0.86, dat_[s]), (0.96, buong_[s]), (1.30, h['tay_buong'][s])] for s in (-1, 1)}
    k_lean = [(0, 0.0), (0.24, 0.0), (0.62, lean), (0.96, lean), (1.30, 0.0)]
    k_nh = [(0, 0.0), (0.09, 0.022), (0.2, 0.0), (0.6, -0.012), (0.86, -0.012), (1.0, 0.0), (1.34, 0.018), (1.5, 0.0)]
    k_sau = [(0, False), (0.14, True), (1.40, False)]
    t_tha = 0.92

    def f(t):
        p = dict(x=x + kf(k_lean, t), g=g, z=st.get('z', g), chan=st.get('chan'), nhun=kf(k_nh, t), sau=bac(k_sau, t),
                 tay={s: kf(k_tay[s], t) for s in (-1, 1)})
        if t < t_tha:
            p['cam_o'] = tuple((p['tay'][-1][i] + p['tay'][1][i]) / 2 for i in (0, 1))
        return p

    cuoi = dict(st, cam=None)
    return dict(dur=DAT_DUR, f=f, cuoi=cuoi, su_kien=[(t_tha, ('len_mat', vat, (id_mat, tx)))], loi=loi)


# =================================================================== 4 · NGỒI GHẾ / ĐỨNG DẬY
NGOI_DUR = 1.2


def _ngoi(ma, st, ghe, ben):
    """khoá hình: đứng cạnh ghế → bước ngang vào giữa → hạ mông (rớt nhẹ "phịch") → ngồi, 2 chân chống sàn trước ghế."""
    q = -ben
    cx, z = ghe['x'], ghe['z']
    h = rig.hinh(ma, cx, z)
    x0 = st['x']
    ch0 = chan_tu_nhien(ma, x0, z)
    tr = -q
    yc = z + 14 - h['cw'] * 0.8                     # bàn chân đặt nhích ra trước mép ghế
    cuoi_ch = {s: (cx + s * (h['b'] * 0.5 + 16), yc) for s in (-1, 1)}
    mat_y = ghe['mat_y']
    nh = (mat_y - h['cw'] * 0.3 - h['hong']) / h['T']           # hạ hông xuống sát mặt ghế
    k_x = [(0, x0), (0.18, x0), (0.75, cx)]
    k_nh = [(0, 0.0), (0.14, 0.012), (0.40, 0.010), (0.78, nh * 0.92), (0.90, nh * 1.06), (1.08, nh)]
    k_truoc = [(0, ch0[q]), (0.20, ch0[q]), (0.50, cuoi_ch[q])]
    k_sau = [(0, ch0[tr]), (0.45, ch0[tr]), (0.76, cuoi_ch[tr])]
    lift = h['T'] * 0.04

    def f(t):
        cq, ct = kf(k_truoc, t), kf(k_sau, t)
        if 0.20 < t < 0.50:
            cq = (cq[0], cq[1] - lift * math.sin(math.pi * (t - 0.20) / 0.30))
        if 0.45 < t < 0.76:
            ct = (ct[0], ct[1] - lift * math.sin(math.pi * (t - 0.45) / 0.31))
        return dict(x=kf(k_x, t), g=z, z=z + 1 if t > 0.2 else z, nhun=kf(k_nh, t), chan={q: cq, tr: ct},
                    nhin=-0.3 * ben if t < 0.7 else 0.0)
    return f, nh, cuoi_ch


def ngoi(ma, st, pt, id_ghe):
    loi = []
    ghe = pt['dat'].get(id_ghe)
    if ghe is None or 'mat_y' not in ghe:
        return dict(dur=0.1, f=lambda t: {}, cuoi=st, su_kien=[], loi=[f'❌ không có ghế "{id_ghe}" để ngồi'])
    ben = -1 if st['x'] < ghe['x'] else 1
    h = rig.hinh(ma, 0, 0)
    dd = P.diem(pt, f'{id_ghe}.{"trai" if ben < 0 else "phai"}', h['nua_rong'])
    if math.hypot(st['x'] - dd[0], st['g'] - dd[1]) > 25:
        loi.append(f'❌ {ma} chưa tới sát "{id_ghe}" – thêm dòng "di {id_ghe}.{"trai" if ben < 0 else "phai"}" trước')
    if ghe['z'] - ghe['mat_y'] > h['chan_dai'] * 0.95:
        loi.append(f'❌ ghế "{id_ghe}" cao quá chân {ma} – không ngồi được')
    f, nh, ch = _ngoi(ma, st, ghe, ben)
    cuoi = dict(st, x=ghe['x'], g=ghe['z'], z=ghe['z'] + 1, chan=ch, ngoi=id_ghe)
    return dict(dur=NGOI_DUR, f=f, cuoi=cuoi, su_kien=[], loi=loi, giu=dict(nhun=nh))


def day(ma, st, pt, ben='trai'):
    """đứng dậy khỏi ghế, bước ra bên trái/phải = phát ngược khoá hình ngồi."""
    id_ghe = st.get('ngoi')
    if not id_ghe:
        return dict(dur=0.1, f=lambda t: {}, cuoi=st, su_kien=[], loi=[f'❌ {ma} đâu có đang ngồi'])
    ghe = pt['dat'][id_ghe]
    b = -1 if ben == 'trai' else 1
    dd = P.diem(pt, f'{id_ghe}.{ben}', rig.hinh(ma, 0, 0)['nua_rong'])
    f_n, _, _ = _ngoi(ma, dict(st, x=dd[0], g=dd[1]), ghe, b)
    cuoi = dict(st, x=dd[0], g=dd[1], z=dd[1], chan=chan_tu_nhien(ma, dd[0], dd[1]), ngoi=None)
    return dict(dur=NGOI_DUR, f=lambda t: f_n(NGOI_DUR - t), cuoi=cuoi, su_kien=[], loi=[])


# =================================================================== 5 · CHỈ TAY
def chi(ma, st, pt, dich, dur=1.3):
    """rụt tay về ngực lấy đà → phóng tay chỉ (vượt đà) → dí dí 2 nhịp → giữ → buông. dich = (x, y) thế giới."""
    x, g = st['x'], st['g']
    h = rig.hinh(ma, x, g)
    s = 1 if dich[0] >= x else -1
    lean = s * 8
    vai = rig.hinh(ma, x + lean, g)['vai'][s]
    ux, uy = dich[0] - vai[0], dich[1] - vai[1]
    d = math.hypot(ux, uy) or 1.0
    ux, uy = ux / d, uy / d
    dai = h['tay_dai']

    def diem_(k):
        return (vai[0] + ux * dai * k, vai[1] + uy * dai * k)
    nguc = (x + s * h['b'] * 0.2, h['nguc'][1] + 6)
    k_tay = [(0, h['tay_buong'][s]), (0.16, nguc), (0.32, diem_(1.12)), (0.42, diem_(1.0)), (0.58, diem_(0.92)),
             (0.70, diem_(1.04)), (0.84, diem_(0.94)), (0.96, diem_(1.02)), (dur - 0.3, diem_(1.0)), (dur, h['tay_buong'][s])]
    k_x = [(0, x), (0.16, x - s * 4), (0.32, x + lean), (dur - 0.3, x + lean), (dur, x)]
    k_nh = [(0, 0.0), (0.16, 0.012), (0.32, -0.006), (0.45, 0.0)]

    def f(t):
        p = dict(x=kf(k_x, t), g=g, z=st.get('z', g), chan=st.get('chan'), nhun=kf(k_nh, t),
                 tay={s: kf(k_tay, t)}, nhin=0.7 * s, dau_dx=0.010 * s if 0.2 < t < dur - 0.2 else 0.0)
        if 0.28 < t < dur - 0.22:
            p['chi'] = (s, (ux, uy))
        return p
    return dict(dur=dur, f=f, cuoi=dict(st), su_kien=[], loi=[])


# =================================================================== 6 · CHỐNG NẠNH
def chong_nanh(ma, st, pt, dur=0.8):
    """hai tay chống hông (vượt đà nhẹ), ưỡn ngực, hất đầu – GIỮ tư thế tới động tác sau."""
    x, g = st['x'], st['g']
    h = rig.hinh(ma, x, g)
    loi = [f'❌ {ma} đang cầm "{st["cam"]}" – không chống nạnh được'] if st.get('cam') else []
    hong = {s: (x + s * h['b'] * 0.92, h['hong'] - h['cw'] * 1.6) for s in (-1, 1)}
    vuot = {s: (hong[s][0] + s * 8, hong[s][1] - 10) for s in (-1, 1)}
    k_tay = {s: [(0, h['tay_buong'][s]), (0.10, (h['tay_buong'][s][0] - s * 6, h['tay_buong'][s][1] + 4)),
                 (0.40, vuot[s]), (0.55, hong[s])] for s in (-1, 1)}
    k_nh = [(0, 0.0), (0.10, 0.008), (0.40, -0.010), (0.60, -0.004)]
    k_ng = [(0, 0.0), (0.40, -5.0), (0.62, 1.5), (0.8, 0.0)]

    def f(t):
        return dict(x=x, g=g, z=st.get('z', g), chan=st.get('chan'), nhun=kf(k_nh, t), nghieng=kf(k_ng, t),
                    tay={s: kf(k_tay[s], t) for s in (-1, 1)})
    return dict(dur=dur, f=f, cuoi=dict(st), su_kien=[], loi=loi, giu=dict(tay=hong, nhun=-0.004))


# =================================================================== 7 · GIẬT MÌNH
def giat(ma, st, pt, dur=1.1):
    """khựng (nén) → bật nhảy, tay văng lên, mắt trợn + vạch giật mình → rơi xuống nhún → tay hạ."""
    x, g = st['x'], st['g']
    h = rig.hinh(ma, x, g)
    loi = [f'❌ {ma} đang đứng trên ghế – giật mình nhảy là té (dời ra sau "xuong")'] if st.get('tren') or st.get('ngoi') else []
    ch = st.get('chan') or chan_tu_nhien(ma, x, g)
    k_nh = [(0, 0.0), (0.07, 0.022), (0.20, -0.075), (0.34, -0.070), (0.46, 0.028), (0.62, -0.004), (0.78, 0.0)]
    k_nhay = [(0, 0.0), (0.07, 0.0), (0.20, 1.0), (0.34, 0.9), (0.46, 0.0)]
    k_tay = [(0, (10.0, 8.0)), (0.07, (6.0, 4.0)), (0.20, (115.0, 35.0)), (0.40, (105.0, 25.0)), (0.62, (40.0, 30.0)),
             (dur, (10.0, 8.0))]
    k_vach = [(0, 0.0), (0.12, 0.0), (0.24, 1.0), (0.55, 1.0), (0.70, 0.0)]

    def f(t):
        nhay = kf(k_nhay, t) * h['T'] * 0.07
        gc = kf(k_tay, t)
        p = dict(x=x, g=g, z=st.get('z', g), nhun=kf(k_nh, t),
                 chan={s: (ch[s][0] + s * 6 * kf(k_nhay, t), ch[s][1] - nhay) for s in (-1, 1)},
                 tay_goc={s: gc for s in (-1, 1)}, nghieng=3.0 * math.sin(t * 40) * kf(k_vach, t))
        if 0.06 < t < 0.85:
            p['bc'] = 'ngac_nhien'
        if kf(k_vach, t) > 0.02:
            p['vach_giat'] = kf(k_vach, t)
        return p
    return dict(dur=dur, f=f, cuoi=dict(st), su_kien=[], loi=loi)


THU_VIEN = dict(di=di, len=len_ghe, xuong=xuong_ghe, dat=dat_do, ngoi=ngoi, day=day, chi=chi,
                chong_nanh=chong_nanh, giat=giat)
TEN = dict(dung='Đứng thở', di='Đi', len='Lên ghế', xuong='Xuống ghế', dat='Đặt đồ', ngoi='Ngồi ghế', day='Đứng dậy',
           chi='Chỉ tay', chong_nanh='Chống nạnh', giat='Giật mình')
