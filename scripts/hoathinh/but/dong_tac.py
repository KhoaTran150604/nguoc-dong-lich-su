# -*- coding: utf-8 -*-
"""TẦNG 2 — KHO ĐỘNG TÁC (gom từ thu_*.py).

Mỗi động tác là 1 hàm  fn(st, s, dur, p)  với:
  st  = trạng thái khung hiện tại (nhân vật + camera + danh sách FX chờ vẽ)
  s   = thời gian CỤC BỘ tính từ lúc động tác bắt đầu (giây)
  dur = độ dài động tác (giây)
  p   = tham số (dict) lấy từ timeline JSON

Động tác CHỈ sửa trạng thái/đẩy FX — KHÔNG vẽ nhân vật (renderer vẽ). Thêm chiêu mới =
viết 1 hàm rồi ghi vào DONG_TAC, timeline dùng được ngay, không đụng renderer.

Triết lý (như kênh tham chiếu): KHÔNG vẽ từng khung — tạo cảm giác động bằng
xoay/scale/trượt sprite + vệt + flash + rung + chữ tượng thanh + nhân bản sprite.
"""
import math
import random

import fx


def _as_list(x):
    if x is None:
        return []
    return x if isinstance(x, (list, tuple)) else [x]


def _sign(huong):
    return -1 if str(huong).startswith('tr') else 1   # 'trai' → -1, 'phai' → +1


# ───────────────────────── IDLE / THỞ ─────────────────────────
def idle(st, s, dur, p):
    """Đứng thở: lắc ngang nhẹ + nhún lên xuống + (tuỳ chọn) nháy miệng."""
    lac = p.get('lac', 6)
    bob = p.get('bob', 3)
    for i, ma in enumerate(_as_list(p.get('nv'))):
        n = st.nv.get(ma)
        if not n:
            continue
        ph = i * 1.3 + p.get('pha', 0)
        n['x'] += lac * math.sin(s * 2 + ph)
        n['feet'] += bob * math.sin(s * 3.1 + ph)


# ───────────────────────── LAO VÀO + VA CHẠM ─────────────────────────
def dash_clash(st, s, dur, p):
    """Hai nhân vật lao vào giữa → chớp sáng + rung màn + zoom-punch + 'BỐP!' → bật ngược."""
    a, b = p['a'], p['b']
    na, nb = st.nv.get(a), st.nv.get(b)
    if not na or not nb:
        return
    cx = st.CX
    d = p.get('cach', 60)
    keo = p.get('keo', min(1.3, dur * 0.55))
    xa0 = st.base[a]['x']
    xb0 = st.base[b]['x']
    if s < keo:
        t = fx.sm(s / keo)
        na['x'] = fx.lerp(xa0, cx - d, t)
        nb['x'] = fx.lerp(xb0, cx + d, t)
        if t > 0.2:
            ya = st.GY - na['h'] * 0.6
            yb = st.GY - nb['h'] * 0.6
            xa, xb = na['x'], nb['x']
            st.fx_truoc.append(lambda c: (fx.streak(c, xa0, xa, ya, 150), fx.streak(c, xb0, xb, yb, 150)))
    else:
        k = fx.pulse(s, keo, dur)
        na['x'] = cx - d - 40 * k
        nb['x'] = cx + d + 40 * k
    # cú chạm
    i0, i1 = keo - 0.05, keo + 0.30
    if i0 < s < i1:
        g = fx.pulse(s, i0, i1)
        st.cam['shx'] += random.uniform(-16, 16) * g
        st.cam['shy'] += random.uniform(-16, 16) * g
        st.cam['zoom'] = max(st.cam['zoom'], 1.0 + 0.13 * g)
        cy = st.GY - 90
        txt = p.get('chu', 'BỐP!')
        st.fx_sau.append(lambda c: (fx.flash(c, cx, cy, 130, 210 * g),
                                    fx.boom(c, cx, st.GY - 150, txt, g)))


# ───────────────────────── CUỘN KHÓI ẨU ĐẢ ─────────────────────────
def cuon_khoi(st, s, dur, p):
    """Che nhân vật, thay bằng bông khói xoay + sao + nắm đấm + 'BỐP/CHÁT'. Rung nhẹ liên tục."""
    for ma in _as_list(p.get('nv')):
        if st.nv.get(ma):
            st.nv[ma]['show'] = False
    cx = st.CX + p.get('dx', 0)
    cy = st.GY - p.get('cao', 80)
    r = p.get('r', 92)
    seed = p.get('seed', 3)
    st.fx_sau.append(lambda c: fx.dust_ball(c, cx, cy, r, s, seed=seed))
    st.cam['shx'] += random.uniform(-6, 6)
    st.cam['shy'] += random.uniform(-6, 6)
    if int(s * 2) % 2 == 0:
        txt = random.choice(p.get('chu', ['BỐP!', 'CHÁT!', 'HỰ!']))
        bx = cx + 120
        st.fx_sau.append(lambda c: fx.boom(c, bx, st.GY - 180, txt, 0.9))


# ───────────────────────── PHÂN THÂN ─────────────────────────
def phan_than(st, s, dur, p):
    """Nhân bản 1 sprite ra nhiều vị trí + phụt (khói ẩn trong scale). 0 art mới."""
    nv = p['nv']
    n = st.nv.get(nv)
    if not n:
        return
    so = p.get('so', 4)
    rong = p.get('rong', 180)
    offs = [(-0.5 + i / max(1, so - 1)) * 2 * rong for i in range(so)]
    moc = p.get('moc', 0.0)
    g_all = fx.seg(s, moc, moc + 1.0)
    for i, dx in enumerate(offs):
        gg = fx.seg(s, moc + i * 0.18, moc + 1.0 + i * 0.18)
        if gg > 0:
            cxc = fx.lerp(n['x'], st.CX + dx, gg)
            n['clones'].append((cxc, fx.lerp(0.6, n['scale'] * 0.98, gg),
                                int(255 * gg), math.sin((s + i) * 3) * 4))
    # bản gốc mờ đi chút khi bầy hiện (gợi phân thân)
    n['alpha'] = int(n['alpha'] * (1 - 0.0 * g_all))


# ───────────────────────── VUNG / XOAY VŨ KHÍ ─────────────────────────
def vung_vu_khi(st, s, dur, p):
    """Vung vũ khí: nghiêng sprite theo nửa-sin (hoặc xoay tít) + vệt + flash chạm."""
    nv = p['nv']
    n = st.nv.get(nv)
    if not n:
        return
    if p.get('xoay_tit'):
        n['ang'] += (s * p.get('toc', 520)) % 360
    else:
        n['ang'] += p.get('goc', -26) * fx.pulse(s, 0, dur)
    cham = p.get('cham')
    if cham is not None:
        g = fx.pulse(s, cham - 0.15, cham + 0.25)
        if g > 0.05:
            cx = st.CX + p.get('dx', 0)
            st.cam['shx'] += random.uniform(-10, 10) * g
            st.fx_sau.append(lambda c: (fx.flash(c, cx, st.GY - 90, 90, 150 * g),
                                        fx.boom(c, cx, st.GY - 160, p.get('chu', 'VÙ!'), g)))


# ───────────────────────── VUNG CÓ SMEAR (đòn đánh mượt: lấy đà → bung nhoè → chạm) ─────────────────────────
def vung_bong(st, s, dur, p):
    """Vung vũ khí 'xịn': LẤY ĐÀ ngả ngược → BUNG cực nhanh có SMEAR (bóng mờ nhiều lớp) + vệt → CHẠM.

    smear = cường độ nhoè (0..1); renderer đọc 'smear' để vẽ vài bản mờ lệch góc → cảm giác tốc độ.
    Tham số: goc (độ bung, âm=ra trước), lay_da (tỉ lệ thời gian lấy đà), cham (giây chạm), dx, chu.
    """
    nv = p['nv']
    n = st.nv.get(nv)
    if not n:
        return
    t = s / dur if dur else 0.0
    wind = p.get('lay_da', 0.38)
    goc = p.get('goc', -52)
    if t < wind:                                   # LẤY ĐÀ: ngả ngược lại
        k = fx.sm(t / wind)
        n['ang'] += -goc * 0.34 * k
    else:                                          # BUNG: quét tới nhanh + smear
        k = fx.sm((t - wind) / (1 - wind))
        n['ang'] += fx.lerp(-goc * 0.34, goc, k)
        g = math.sin(math.pi * k)                  # đỉnh nhoè ở giữa cú vung
        n['smear'] = max(n.get('smear', 0.0), g)
        if 0.08 < k < 0.82:                        # vệt tốc độ ngang tầm gậy
            xx, yy = n['x'], st.GY - n['h'] * 0.62
            st.fx_truoc.append(lambda c, xx=xx, yy=yy, g=g: fx.streak(c, xx - 150 * g, xx + 150 * g, yy, int(150 * g), w=16))
    cham = p.get('cham')
    if cham is not None:
        gg = fx.pulse(s, cham - 0.12, cham + 0.22)
        if gg > 0.05:
            cx = st.CX + p.get('dx', 0)
            st.cam['shx'] += random.uniform(-15, 15) * gg
            st.cam['shy'] += random.uniform(-11, 11) * gg
            st.cam['zoom'] = max(st.cam['zoom'], 1.0 + 0.13 * gg)
            st.fx_sau.append(lambda c, cx=cx, gg=gg: (fx.flash(c, cx, st.GY - 90, 115, 190 * gg),
                                                      fx.boom(c, cx, st.GY - 160, p.get('chu', 'BỐP!'), gg)))


# ───────────────────────── VĂNG RA (TRÚNG ĐÒN) ─────────────────────────
def vang_ra(st, s, dur, p):
    """Bị hất văng về 1 hướng + lảo đảo rồi gượng dậy."""
    nv = p['nv']
    n = st.nv.get(nv)
    if not n:
        return
    huong = _sign(p.get('huong', 'trai'))
    xa = p.get('xa', 90)
    kb = fx.seg(s, 0, dur * 0.5)
    g4 = fx.seg(s, dur * 0.5, dur * 0.9)          # gượng lại
    n['x'] = st.base[nv]['x'] + huong * xa * kb
    n['ang'] += huong * -22 * kb * (1 - g4)


# ───────────────────────── NGÃ NGỬA (trúng đòn nặng: mắt X + ngã bật ngửa, nằm luôn) ─────────────────────────
def nga_ngua(st, s, dur, p):
    """Trúng đòn: mắt hoa dấu X (choang) + NGÃ NGỬA ra sau rồi ngồi bệt, KHÔNG gượng dậy. Bụi tung lúc chạm đất."""
    nv = p['nv']
    n = st.nv.get(nv)
    if not n:
        return
    huong = _sign(p.get('huong', 'phai'))
    xa = p.get('xa', 120)
    goc = p.get('goc', 80)
    t = s / dur if dur else 1.0
    k = fx.sm(min(1.0, t / 0.55))                   # ngã trong ~nửa đầu rồi nằm yên
    n['x'] = st.base[nv]['x'] + huong * xa * k
    n['ang'] += huong * -goc * k                    # bật ngửa về hướng trúng đòn
    n['feet'] += p.get('tut', 40) * k               # tụt thấp (ngồi bệt)
    if t > 0.55:                                    # nảy nhẹ 1 cái khi đập đất rồi tắt dần
        n['feet'] -= 13 * math.exp(-(t - 0.55) * 7) * abs(math.sin((t - 0.55) * 20))
    n['bc'] = p.get('mat', 'choang')                # mắt dấu X
    n['mi'] = p.get('mieng', 'o')
    if 0.42 < t < 0.64:                             # bụi tung lúc đập đất
        g = 1 - abs(t - 0.53) / 0.11
        xx = n['x']
        st.fx_sau.append(lambda c, xx=xx, g=g: fx.dust_ball(c, xx, st.GY - 28, int(74 * g), s, seed=4, fist=False))


# ───────────────────────── ĐỠ ĐÒN (chiêu MỚI mẫu — chứng minh dễ thêm) ─────────────────────────
def do_don(st, s, dur, p):
    """Đỡ đòn: ngả nhẹ ra sau + lùi chút + tia va chạm kim loại + 'KENG!' (không glow)."""
    nv = p['nv']
    n = st.nv.get(nv)
    if not n:
        return
    huong = _sign(p.get('huong', 'phai'))          # hướng đòn tới
    g = fx.pulse(s, 0, dur)
    n['x'] += huong * 14 * g                        # bị đẩy lùi theo hướng đòn
    n['ang'] += huong * -12 * g                     # ngả ra sau
    cx = n['x'] - huong * 40
    cy = st.GY - n['h'] * 0.62
    st.cam['shx'] += random.uniform(-7, 7) * g
    st.fx_sau.append(lambda c: (fx.spark(c, cx, cy, g), fx.boom(c, cx, cy - 40, p.get('chu', 'KENG!'), g * 0.9)))


# ───────────────────────── NÓI (nháy miệng — khớp giọng ở renderer) ─────────────────────────
def noi(st, s, dur, p):
    """Diễn lúc NÓI: nhún nhẹ + đung đưa. Miệng do renderer ghi đè theo sóng giọng (lip-sync).

    Chỉ đánh dấu nhân vật nào đang nói; renderer lấy nv này + giọng cảnh để nháy miệng.
    """
    for ma in _as_list(p.get('nv')):
        n = st.nv.get(ma)
        if not n:
            continue
        n['feet'] += 2.0 * math.sin(s * 4.2)
        n['x'] += 1.5 * math.sin(s * 1.7)


# ───────────────────────── CÂN ĐẨU VÂN GIÁNG (chiêu nhào lộn giáng gậy) ─────────────────────────
def nhao_giang(st, s, dur, p):
    """Bay vọt lên + lộn 1 vòng trên không → giáng xuống giữa: chớp sáng + rung mạnh + zoom + 'ẦM!' + bụi."""
    nv = p['nv']
    n = st.nv.get(nv)
    if not n:
        return
    t = s / dur if dur else 0.0
    tp, tl = 0.45, 0.80                                  # đỉnh / chạm đất
    cx_land = st.CX + p.get('dx', 0)
    base_x = st.base[nv]['x']
    if t < tp:
        hf = fx.sm(t / tp)                               # bay lên
    elif t < tl:
        hf = 1 - fx.sm((t - tp) / (tl - tp))             # rơi xuống
    else:
        hf = 0.0
    n['feet'] -= hf * st.H * p.get('cao', 0.42)
    xt = fx.sm(min(t, tl) / tl)
    n['x'] = fx.lerp(base_x, cx_land, xt)
    n['ang'] = -360 * xt                                 # lộn 1 vòng, tiếp đất thẳng
    if t < tl and hf > 0.05:                             # vệt bay
        yy = st.GY - n['feet'] + n['feet']               # giữ đơn giản: vệt ngang tầm thân
        xx = n['x']
        st.fx_truoc.append(lambda c: fx.streak(c, xx - 40, xx + 40, st.GY - st.H * 0.5, 120))
    # chạm đất
    i0, i1 = tl - 0.03, tl + 0.20
    if i0 < t < i1:
        g = fx.pulse(t, i0, i1)
        st.cam['shx'] += random.uniform(-22, 22) * g
        st.cam['shy'] += random.uniform(-18, 18) * g
        st.cam['zoom'] = max(st.cam['zoom'], 1.0 + 0.16 * g)
        cy = st.GY - 70
        st.fx_sau.append(lambda c: (fx.flash(c, cx_land, cy, 160, 230 * g),
                                    fx.dust_ball(c, cx_land, st.GY - 50, 90 * g, s, seed=5, fist=False),
                                    fx.boom(c, cx_land, st.GY - 150, p.get('chu', 'ẦM!'), g)))


# ───────────────────────── ĐI THEO QUỸ ĐẠO (primitive tổng quát) ─────────────────────────
def theo_path(st, s, dur, p):
    """Di chuyển NHÂN VẬT (nv) hoặc ĐẠO CỤ (vat) qua chuỗi điểm [xf,yf] (tỉ lệ 0..1 khung) theo t.

    Tổng quát hoá mọi "bay xuống / cưỡi mây đi / chạy đuổi / văng ra": chỉ cần đặt điểm.
    Tuỳ chọn: scale_cuoi (xa→nhỏ), nhun (nảy khi chạy/bay), toc (nhịp nảy), nghieng (ngả người).
    """
    pts = p['diem']
    t = max(0.0, min(1.0, s / dur)) if dur else 1.0
    te = fx.sm(t)
    n = len(pts) - 1
    if n <= 0:
        xf, yf = pts[0]
    else:
        seg = te * n
        i = min(n - 1, int(seg))
        u = seg - i
        xf = fx.lerp(pts[i][0], pts[i + 1][0], u)
        yf = fx.lerp(pts[i][1], pts[i + 1][1], u)
    x = st.M + xf * st.W
    y = st.M + yf * st.H
    sc = fx.lerp(1.0, p.get('scale_cuoi', 1.0), te)
    nhun = p.get('nhun', 0) * abs(math.sin(s * p.get('toc', 10)))
    if p.get('vat'):
        pr = st.props.get(p['vat'])
        if pr:
            pr['theo'] = None
            pr['x'], pr['y'] = x, y - nhun
            pr['scale'] = st.props_base.get(p['vat'], 1.0) * sc
            pr['ang'] = p.get('ang', pr.get('ang', 0.0))
    else:
        for ma in _as_list(p.get('nv')):
            nv = st.nv.get(ma)
            if nv:
                nv['x'] = x
                nv['feet'] = y - nhun
                nv['scale'] = sc
                nv['ang'] += p.get('nghieng', 0)


# ───────────────────────── TRAO / GIẬT ĐẠO CỤ ─────────────────────────
def trao_dao_cu(st, s, dur, p):
    """Từ thời điểm này, đạo cụ `vat` GẮN sang tay nhân vật `den` (lệch `lech`=[dx,dy]).

    Dùng cho 'giật bồ cào': trước đó cào gắn tay Bát Giới, trao → gắn tay Ngộ Không + vệt giật.
    """
    vat = p['vat']
    pr = st.props.get(vat)
    if not pr:
        return
    pr['theo'] = p['den']
    pr['lech'] = p.get('lech', [0, 0])
    if s < 0.18:                                        # vệt giật loé lên lúc đầu
        g = 1 - s / 0.18
        tnv = st.nv.get(p['den'])
        if tnv:
            xx = tnv['x']
            yy = st.GY - tnv['h'] * 0.5
            st.fx_truoc.append(lambda c: fx.streak(c, xx - 70, xx + 20, yy, int(150 * g)))


# ───────────────────────── HỎA NHÃN KIM TINH (soi lộ nguyên hình yêu quái) ─────────────────────────
def hoa_nhan(st, s, dur, p):
    """Mắt Ngộ Không rực lửa + luồng soi → nguỵ trang 'gia' mờ đi, nguyên hình 'that' hiện ra; hết phép thu lại.

    Tham số: nv (người soi), gia (nv nguỵ trang), that (nv nguyên hình), dx (hướng luồng soi).
    Cả 'gia' và 'that' đặt CÙNG vị trí trong nhan_vat; action này lo việc hiện/ẩn bằng alpha.
    """
    w = st.nv.get(p['nv'])
    if w:
        ex = w['x'] + (8 if not w.get('flip') else -8)
        ey = st.GY - w['h'] * 0.82
        gl = 0.6 + 0.4 * math.sin(s * 16)
        st.fx_sau.append(lambda c, ex=ex, ey=ey, gl=gl: (fx.flash(c, ex - 12, ey, 15, 150 * gl),
                                                          fx.flash(c, ex + 20, ey, 15, 150 * gl)))
        if s > 0.25:
            tx, x0, yb = st.CX + p.get('dx', 150), w['x'], ey
            st.fx_truoc.append(lambda c, x0=x0, tx=tx, yb=yb: fx.streak(c, x0, tx, yb, 95, w=9))
    k = fx.seg(s, 0.3, 0.7) * (1 - fx.seg(s, dur - 0.55, dur - 0.15))
    gia, that = st.nv.get(p.get('gia')), st.nv.get(p.get('that'))
    if gia is not None:
        gia['alpha'] = int(255 * (1 - k))
        gia['show'] = gia['alpha'] > 8
    if that is not None:
        that['alpha'] = int(255 * k)
        that['show'] = that['alpha'] > 8


# ───────────────────────── BIẾN HÌNH (khói phụt → đổi sang hình khác, to hơn) ─────────────────────────
def bien_hinh(st, s, dur, p):
    """Phụt khói che → đổi nhân vật 'tu' (hình cũ) sang 'thanh' (hình mới) ngay giữa làn khói.

    Cả 'tu' và 'thanh' đặt CÙNG vị trí trong nhan_vat ('thanh' thường để h lớn hơn). moc = mốc đổi (0..1).
    """
    tu, thanh = st.nv.get(p['tu']), st.nv.get(p.get('thanh'))
    ref = tu or thanh
    if ref is None:
        return
    t = min(1.0, s / dur) if dur else 1.0
    m = p.get('moc', 0.5)
    cx = ref['x']
    r = int(p.get('r', 170) * math.sin(math.pi * min(1.0, t / 0.85)))
    if r > 4:
        st.fx_sau.append(lambda c, cx=cx, r=r: fx.dust_ball(c, cx, st.GY - 80, r, s, seed=7, fist=False))
    if tu is not None:
        tu['alpha'] = int(255 * max(0.0, 1 - t / m)) if t < m else 0
        tu['show'] = t < m
    if thanh is not None:
        thanh['alpha'] = int(255 * min(1.0, max(0.0, (t - m) / max(0.01, 1 - m)))) if t >= m else 0
        thanh['show'] = t >= m


DONG_TAC = {
    'idle': idle,
    'noi': noi,
    'dash_clash': dash_clash,
    'cuon_khoi': cuon_khoi,
    'phan_than': phan_than,
    'vung_vu_khi': vung_vu_khi,
    'vung_bong': vung_bong,
    'vang_ra': vang_ra,
    'nga_ngua': nga_ngua,
    'do_don': do_don,
    'nhao_giang': nhao_giang,
    'theo_path': theo_path,
    'trao_dao_cu': trao_dao_cu,
    'hoa_nhan': hoa_nhan,
    'bien_hinh': bien_hinh,
}
