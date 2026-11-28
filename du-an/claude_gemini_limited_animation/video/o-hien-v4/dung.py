# -*- coding: utf-8 -*-
"""Dựng video "Ở hiền" thẳng từ kich-ban/o_hien_<OHIEN_BAN>.py (mặc định v5) (cùng dữ liệu & code ghép hình với storyboard).

Chuyển động tự suy từ khác biệt giữa hai khung liền nhau – hầu hết khung không cần khai báo thêm:
  nhân vật mới → hiện dần · cùng nhân vật đổi chỗ → đi tới · đổi biểu cảm → đổi ngay · chớp mắt khi mặt thường
  ảnh dán mới → thả xuống · ảnh cũ đổi chỗ → trượt · ảnh cũ bị bỏ → trượt ra ngoài
  thẻ chữ mới → gõ dần theo giọng · icon/nút → bật ra · bàn tay → đưa ra gần nhân vật rồi rút
  zoom → camera đẩy chậm suốt khung · đổi nền → mờ chéo · khung bình luận (nền 'be') → cắt thẳng
Khai báo thêm (trong tuỳ chọn vai): {'vao': 'trai'} = đi vào từ cổng của nền (CONG), người vào trước đi xa nhất.
  {'nhip': [('cụm từ', 'bieu_cam'), ...]} = đổi biểu cảm khi giọng đọc tới cụm từ đó (khung bình luận).
Khai báo thêm (trong khung): giay_im=1.0 = nghỉ thêm sau giọng. tay_di=[(mốc, x, y), ...] = bàn tay chuyền đạo cụ; mốc là 0 (đầu khung) hoặc cụm từ
  trong lời (tới cụm đó thì tay vừa tới điểm). Khung sau giữ cùng tay + đạo cụ thì tay đi tiếp, không tắt/hiện lại.
  thoai=[(vai, 'lời', mốc)] = mây thoại có chữ bật ra trên đầu nhân vật khi giọng tới mốc.
Khóc ('khoc'): lệ tự chảy từ khoé mắt xuống má.
Chủ kênh tự nhép miệng theo âm lượng giọng (giữ mắt/mày của biểu cảm: <bc>__mo / <bc>__nua).

  python video/o-hien-v4/dung.py mau          → bản mẫu Hook + Mở bài + Cảnh 1
  python video/o-hien-v4/dung.py              → cả phim
  python video/o-hien-v4/dung.py soi mau      → ảnh soi nhiều thời điểm (work/soi.jpg), không render
"""
import math
import os
import subprocess
import sys
from functools import lru_cache

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(DU, 'chuyen-dong'))
sys.path.insert(0, HERE)
import storyboard as sb  # noqa: E402
from ban_tay import tay  # noqa: E402
import giong  # noqa: E402

W, H, FPS = sb.W, sb.H, 30
SR = giong.SR
WORK = os.path.join(HERE, 'work')
LEAD, TAIL = 0.35, 0.6           # nghỉ trước / sau giọng trong một khung
FADE = 0.5                       # mờ chéo khi đổi nền
DAU_PHIM, CUOI_PHIM = 0.7, 1.6   # hiện từ đen / giữ rồi tắt về đen
TOC_DI = 0.30                    # tốc độ đi (bề ngang khung / giây) – mọi người đi cùng tốc độ
CONG = {'n1_san_nha': (0.11, 0.90, 0.85),   # cổng: x, y chân, co lúc vừa bước qua
        'n6_cong_cay_da': (0.11, 0.90, 0.85),
        'n3_san_thung': (0.13, 0.86, 0.85)}       # cổng tre bên trái
MAU = ('HOOK', 'M', 'C1')
ICON_BC = {'?': ('ngac_nhien',), 'gian': ('gian',), 'mo_hoi': ('nguong', 'so'), '!': ('ngac_nhien',), 'sao': ('vui',),
          'nuoc_mat': ('khoc', 'buon'), 'may_den': ('buon', 'cam_nin', 'so')}


def ease(p):
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def ease_io(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def mo(im, a):
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0.0, a))))
    return im


def co_gian(im, k):
    if abs(k - 1) < 0.004:
        return im
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)


def dan_tam(nen, im, cx, cy):
    nen.paste(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))), im)


# ─────────────── tài nguyên (đệm) ───────────────
@lru_cache(None)
def nen(ten):
    return sb.lam_nen({'nen': ten}).convert('RGBA')


@lru_cache(None)
def sprite(key, bc, h, lat):
    sp = sb.sprite(key, bc)
    sp = sp.resize((max(1, int(sp.width * h / sp.height)), h), Image.LANCZOS)
    return sp.transpose(Image.FLIP_LEFT_RIGHT) if lat else sp


def co_bc(key, bc):
    if key in sb.ANH_DON:
        return False
    return os.path.exists(os.path.join(DU, 'nhan-vat', 'bieu-cam', sb.MA[key], bc + '.png'))


@lru_cache(None)
def anh(nhan, file, rong, xoay):
    return sb.the_anh(nhan, file, rong, xoay)


@lru_cache(None)
def ban_tay(kieu, huong, vat):
    ti, mui, long_ = tay(kieu, 118, huong, -12 if kieu == 'chi' else 0)
    if not vat:
        return ti, mui
    # nới khung để đồ vật trên lòng bàn tay không bị cắt
    v = sb.vat_anh(vat)
    vx, vy = int(long_[0] - v.width / 2), int(long_[1] - v.height + 8)
    l, t = min(0, vx), min(0, vy)
    out = Image.new('RGBA', (max(ti.width, vx + v.width) - l, max(ti.height, vy + v.height) - t), (0, 0, 0, 0))
    out.paste(ti, (-l, -t), ti)
    out.paste(v, (vx - l, vy - t), v)
    return out, (mui[0] - l, mui[1] - t)


def lop_rieng(ve):
    """Vẽ một thứ lên lớp trong suốt rồi cắt sát → (ảnh, tâm x, tâm y)."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ve(im)
    bb = im.getbbox()
    if not bb:
        return None
    return im.crop(bb), (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2


# ─────────────── lịch theo giọng ───────────────
class Khung:
    def __init__(self, r, truoc):
        self.r, self.truoc = r, truoc
        self.giong = giong.doc(r)
        self.tg = self.giong.size / SR
        self.cung_nen = truoc is not None and truoc.r.get('nen') == r.get('nen') and r.get('nen') != 'be'
        self.mo_cheo = truoc is not None and not self.cung_nen and 'be' not in (truoc.r.get('nen'), r.get('nen'))
        self.lead = LEAD + (FADE if self.mo_cheo else 0)
        self.dur = self.lead + self.tg + TAIL + r.get('giay_im', 0)
        self.dung_vai()
        self.dung_tay()

    def luc(self, moc):
        """Mốc → giây trong khung: số = giây, chuỗi = lúc giọng đọc tới cụm từ đó (ước theo tỉ lệ ký tự)."""
        if not isinstance(moc, str):
            return float(moc)
        loi = giong.loi_doc(self.r)
        i = loi.find(moc)
        if i < 0:
            raise ValueError('%s: không thấy cụm "%s" trong lời' % (self.r['id'], moc))
        return self.lead + self.tg * i / len(loi)

    # bàn tay: giữ tiếp từ khung trước nếu cùng nền + cùng kiểu tay + cùng đạo cụ
    def dung_tay(self):
        t, tr = self.r.get('tay'), self.truoc
        self.tay_giu = bool(t and tr and self.cung_nen and tr.r.get('tay')
                            and tr.r['tay'][0] == t[0] and tr.r['tay'][4] == t[4])
        if not t:
            self.tay_moc = []
            return
        diem = [(self.luc(m), x, y) for m, x, y in self.r.get('tay_di', [])] or [(0.0, t[1], t[2])]
        if self.tay_giu:
            x0, y0 = tr.tay_moc[-1][1:]
            if abs(x0 - diem[0][1]) + abs(y0 - diem[0][2]) > 0.005:       # tay từ chỗ cũ quay lại điểm đầu
                diem = [(0.0, x0, y0), (max(diem[0][0], 1.0), diem[0][1], diem[0][2])] + diem[1:]
        # mỗi đoạn: giữ ở điểm trước, đi 0.9s, tới điểm sau đúng mốc
        moc = [diem[0]]
        for t1, x, y in diem[1:]:
            moc += [(max(moc[-1][0], t1 - 0.9), *moc[-1][1:]), (max(moc[-1][0] + 0.3, t1), x, y)]
        self.tay_moc = moc

    # nhân vật: mốc đi, biểu cảm, lúc hiện
    def dung_vai(self):
        r, tr = self.r, self.truoc
        cu = {k: (x, tc) for k, _, x, tc in tr.r.get('vai', [])} if (tr and self.cung_nen) else {}
        self.vai, so_vao = [], 0
        for key, bc, x, tc in r.get('vai', []):
            h = int(sb.CAO[key] * H * tc.get('co', 1.0))
            y = tc.get('y', sb.CHAN)
            a = dict(key=key, bc=bc, h=h, lat=tc.get('lat', False), xoay=tc.get('xoay', 0), x=x, y=y)
            if tc.get('vao') and r.get('nen') in CONG:
                gx, gy, gco = CONG[r['nen']]
                t0 = 0.25 + so_vao * 0.75
                so_vao += 1
                a.update(moc=[(t0, gx, gy, gco), (t0 + abs(x - gx) / TOC_DI, x, y, 1.0)], hien=t0, hien_dai=0.35,
                         bc_truoc=bc)
            elif key in cu:
                x0 = cu[key][0]
                d = abs(x - x0)
                a.update(moc=[(0.15, x0, y, 1.0), (0.15 + d / TOC_DI, x, y, 1.0)] if d > 0.01 else [(0, x, y, 1.0)],
                         hien=-1, hien_dai=0,
                         bc_truoc=next(b for k, b, _, _ in tr.r['vai'] if k == key))
            else:
                a.update(moc=[(0, x, y, 1.0)], hien=0.15 if tr else 0, hien_dai=0.35, bc_truoc=bc)
            a['toi'] = a['moc'][-1][0]                  # lúc đứng yên tại chỗ
            a['nhip'] = [(self.luc(m), b) for m, b in tc.get('nhip', [])]
            self.vai.append(a)
        moi = {k for k, _, _, _ in r.get('vai', [])}
        self.vai_ra = [dict(key=k, bc=b, h=int(sb.CAO[k] * H * tc.get('co', 1.0)), lat=tc.get('lat', False),
                            xoay=tc.get('xoay', 0), x=x, y=tc.get('y', sb.CHAN))
                       for k, b, x, tc in (tr.r.get('vai', []) if (tr and self.cung_nen) else []) if k not in moi]
        # đầu nhân vật (vị trí đứng cuối) cho icon
        self.dau = {}
        for a in self.vai:
            sp = sprite(a['key'], a['bc'], a['h'], a['lat'])
            self.dau[a['key']] = (a['x'] * W, a['y'] * H - sp.height, sp.width)


def lap_lich(rows):
    ks, t, truoc = [], DAU_PHIM, None
    for r in rows:
        k = Khung(r, truoc)
        k.bd = t
        t += k.dur
        ks.append(k)
        truoc = k
    return ks, t + CUOI_PHIM


# ─────────────── vẽ một khung tại thời điểm u (giây tính từ đầu khung) ───────────────
def vi_tri(moc, u):
    if u <= moc[0][0]:
        return moc[0][1:], False
    for a, b in zip(moc, moc[1:]):
        if a[0] <= u <= b[0]:
            e = ease_io((u - a[0]) / max(1e-6, b[0] - a[0]))
            return tuple(p + (q - p) * e for p, q in zip(a[1:], b[1:])), 0 < e < 1
    return moc[-1][1:], False


def am_luong(k, u):
    i = int((u - k.lead) * SR)
    if i < 0 or i >= k.giong.size:
        return 0.0
    return float(np.sqrt(np.mean(k.giong[i:i + int(SR / FPS)] ** 2) + 1e-12))


@lru_cache(None)
def le_khoc(key):
    """Giọt lệ vẽ sẵn trong biểu cảm 'khoc' → [(x, y, bán kính)] theo tỉ lệ sprite; giọt chảy bắt đầu từ đó."""
    from scipy import ndimage
    if not co_bc(key, 'khoc'):
        return ()
    sp = sb.sprite(key, 'khoc')
    v = np.asarray(sp.convert('RGBA')).astype(int)
    m = (abs(v[..., 0] - 143) < 30) & (abs(v[..., 1] - 211) < 30) & (abs(v[..., 2] - 244) < 30) & (v[..., 3] > 200)
    lab, n = ndimage.label(m)
    ra = []
    for i, (cy, cx) in enumerate(ndimage.center_of_mass(m, lab, range(1, n + 1))):
        dt = (lab == i + 1).sum()
        if dt > 20:
            ra.append((cx / sp.width, cy / sp.height, math.sqrt(dt / math.pi) / sp.height))
    return tuple(ra)


def ve_le_chay(im, key, lat, x0, y0, sp, u):
    """Khóc: mỗi bên má 2 giọt lệ nối nhau chảy từ khoé mắt xuống cằm rồi mờ đi (lặp)."""
    lop = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lop)
    for j, (lx, ly, lr) in enumerate(le_khoc(key)):
        lx = 1 - lx if lat else lx
        for pha in (0.0, 0.5):
            p = (u * 0.75 + pha + j * 0.27) % 1.0
            r = lr * sp.height * (0.75 + 0.25 * p)
            cx = x0 + lx * sp.width
            cy = y0 + (ly + 0.012 + 0.10 * p * p) * sp.height          # rơi nhanh dần
            a = int(255 * min(1.0, p / 0.12) * (1 - max(0.0, (p - 0.7) / 0.3)))
            vien, mau = (30, 22, 18, a), (143, 211, 244, a)
            for rr, c in ((r + 2, vien), (r, mau)):
                d.polygon([(cx - rr * 0.92, cy - rr * 0.2), (cx, cy - rr * 2.2), (cx + rr * 0.92, cy - rr * 0.2)], fill=c)
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=c)
    im.alpha_composite(lop)


def ve_vai(im, k, a, u, alpha=1.0):
    (x, y, co), di = vi_tri(a['moc'], u) if 'moc' in a else ((a['x'], a['y'], 1.0), False)
    bc = a['bc'] if u >= 0.15 else a.get('bc_truoc', a['bc'])
    for t_nhip, b in a.get('nhip', []):                 # đổi biểu cảm theo nhịp lời
        if u >= t_nhip:
            bc = b
    ph = (hash(a['key']) % 97) / 97 * 6.28
    if a['key'] == 'chu_kenh':                          # nhép miệng theo giọng, giữ mắt/mày của biểu cảm
        v = am_luong(k, u)
        if v > 0.06:
            mieng = 'mo' if v > 0.12 else 'nua'
            bc = bc + '__' + mieng if co_bc('chu_kenh', bc + '__' + mieng) else 'noi_' + mieng
    elif bc == 'goc' and co_bc(a['key'], 'chop') and (u * 0.27 + ph) % 1.0 < 0.035:
        bc = 'chop'                                     # chớp mắt
    sp = sprite(a['key'], bc, a['h'], a['lat'])
    if co < 0.995:
        sp = co_gian(sp, co)
    if a['xoay']:
        sp = sp.rotate(a['xoay'] * math.sin(u * 2 * math.pi * 1.2), resample=Image.BICUBIC, expand=True)
    bob = 5 * abs(math.sin(math.pi * 2.4 * u + ph)) if di else 2 * math.sin(2 * math.pi * 0.7 * u + ph)
    hien = a.get('hien', -1)
    if hien >= 0:
        if u < hien:
            return
        alpha *= min(1.0, (u - hien) / max(0.01, a['hien_dai']))
    sp = mo(sp, alpha)
    x0, y0 = int(round(x * W - sp.width / 2)), int(round(y * H - sp.height - bob))
    im.paste(sp, (x0, y0), sp)
    if bc == 'khoc' and alpha > 0.5:                    # khóc: lệ chảy
        ve_le_chay(im, a['key'], a['lat'], x0, y0, sp, u)


def ve_anh(im, k, u):
    r, tr = k.r, k.truoc
    cu = {a[1] or a[0]: a for a in tr.r.get('anh', [])} if (tr and k.cung_nen) else {}
    moi_keys = {a[1] or a[0] for a in r.get('anh', [])}
    for a in cu.values():                               # ảnh cũ bị bỏ → trượt ra trái
        if (a[1] or a[0]) not in moi_keys:
            e = ease_io(u / 0.6)
            if e < 1:
                sp = anh(a[0], a[1], a[4], a[5])
                dan_tam(im, sp, (a[2] - e * (a[2] + 0.4)) * W, a[3] * H)
    stt = 0
    for a in r.get('anh', []):
        key = a[1] or a[0]
        if key in cu:
            b = cu[key]
            e = ease_io((u - 0.1) / 0.7)
            rong = round(b[4] + (a[4] - b[4]) * e, 3)
            xoay = round(b[5] + (a[5] - b[5]) * e, 1)
            sp = anh(a[0], a[1], rong, xoay)
            dan_tam(im, sp, (b[2] + (a[2] - b[2]) * e) * W, (b[3] + (a[3] - b[3]) * e) * H)
        else:
            t0 = 0.3 + 0.45 * stt
            stt += 1
            if u < t0:
                continue
            p = (u - t0) / 0.45
            sp = anh(a[0], a[1], a[4], a[5])
            if p < 1:
                sp = mo(co_gian(sp, 1.18 - 0.18 * ease(p)), min(1.0, p * 1.6))
            dan_tam(im, sp, a[2] * W, a[3] * H - 18 * (1 - ease(p)))


def ve_tay(im, k, u):
    t = k.r.get('tay')
    if not t:
        return
    kieu, _, _, huong, vat = t
    (x, y), _ = vi_tri(k.tay_moc, u)
    ti, mui = ban_tay(kieu, huong, vat)
    giu = k.tay_giu
    sau = k.sau is not None and k.sau.tay_giu
    a = 1.0 if giu else min(1.0, max(0.0, (u - 0.3) / 0.35))
    if not sau:
        a = min(a, max(0.0, (k.dur - u) / 0.35))
    if a <= 0:
        return
    dy = 0 if giu else 40 * (1 - ease((u - 0.3) / 0.45))
    dx = 6 * math.sin(u * 2 * math.pi * 1.6) if kieu in ('chi', 'tro') and a >= 1 else 0
    sp = mo(ti, a)
    im.paste(sp, (int(x * W - mui[0] + dx), int(y * H - mui[1] + dy)), sp)


@lru_cache(None)
def lop_icon(kid, i):
    k = KHUNG_THEO_ID[kid]
    ic = k.r['icon'][i]
    return lop_rieng(lambda im: sb.dat_icon(im, {'icon': [ic]}, k.dau))


def ve_icon(im, k, u):
    cu = set(k.truoc.r.get('icon', [])) if (k.truoc and k.cung_nen) else set()
    for i, ic in enumerate(k.r.get('icon', [])):
        lop = lop_icon(k.r['id'], i)
        if not lop:
            continue
        sp, cx, cy = lop
        ai = ic[1]
        vai = next((a for a in k.vai if a['key'] == ai), None) if isinstance(ai, str) else None
        toi = vai['toi'] if vai else 0
        t0 = -1 if ic in cu else max(0.6, toi + 0.25)
        # có nhịp biểu cảm: icon bật đúng lúc nhân vật chuyển sang biểu cảm hợp với icon
        hop = [t for t, b in (vai or {}).get('nhip', []) if b in ICON_BC.get(ic[0], ())]
        if hop and t0 >= 0:
            t0 = hop[0] + 0.15
        if u < t0:
            continue
        p = (u - t0) / 0.35 if t0 >= 0 else 9
        s = 0.3 + 0.82 * ease(p / 0.7) if p < 0.7 else (1.12 - 0.12 * ease((p - 0.7) / 0.3) if p < 1 else 1.0)
        loai = ic[0]
        if p >= 1:
            if loai == 'sao':
                s = 1 + 0.08 * math.sin(u * 2 * math.pi * 2)
            elif loai == 'gian':
                s = 1 + 0.10 * abs(math.sin(u * 2 * math.pi * 1.5))
        dx = 0
        if loai == 'mo_hoi' and p >= 1:
            cy += 5 * ((u * 0.8) % 1.0)
        if loai == 'nuoc_mat' and p >= 1:              # lệ rơi xuống rồi lặp lại
            cy += 10 * ((u * 0.9) % 1.0)
        if loai == 'may_den' and p >= 1:               # mây trôi nhẹ
            dx = 6 * math.sin(u * 2 * math.pi * 0.5)
        if loai == '!':                                 # chấm than to: rung mạnh lúc bật, rồi rung nhẹ
            dx = (9 if p < 2.5 else 2) * math.sin(u * 2 * math.pi * 9)
        if loai == '?' and p >= 1:
            cy += 3 * math.sin(u * 2 * math.pi)
        dan_tam(im, co_gian(sp, s), cx + dx, cy)


@lru_cache(None)
def lop_thoai(kid, i):
    k = KHUNG_THEO_ID[kid]
    ai, chu, _ = k.r['thoai'][i]
    cx, top, _w = k.dau[ai]
    return lop_rieng(lambda im: sb.ve_may_thoai(im, chu, cx, top))


def ve_thoai(im, k, u):
    """Mây thoại bật ra khi giọng đọc tới câu đó; có câu sau thì mây trước tắt."""
    ds = k.r.get('thoai', [])
    moc = [max(0.6, k.luc(m)) if m else 0.6 for _, _, m in ds]
    for i in range(len(ds)):
        t0, t1 = moc[i], (moc[i + 1] if i + 1 < len(ds) else k.dur + 1)
        if u < t0 or u > t1 + 0.25:
            continue
        lop = lop_thoai(k.r['id'], i)
        if not lop:
            continue
        sp, cx, cy = lop
        p = (u - t0) / 0.3
        s = 0.4 + 0.72 * ease(p / 0.7) if p < 0.7 else (1.12 - 0.12 * ease((p - 0.7) / 0.3) if p < 1 else 1.0)
        a = 1.0 if u <= t1 else 1 - (u - t1) / 0.25
        dan_tam(im, mo(co_gian(sp, s), a), cx, cy)


@lru_cache(None)
def lop_nut(kid, i):
    k = KHUNG_THEO_ID[kid]
    return lop_rieng(lambda im: sb.dat_nut(im, {'nut': [k.r['nut'][i]]}))


def ve_nut(im, k, u):
    for i in range(len(k.r.get('nut', []))):
        lop = lop_nut(k.r['id'], i)
        t0 = 0.8 + 0.55 * i
        if not lop or u < t0:
            continue
        sp, cx, cy = lop
        p = (u - t0) / 0.4
        s = 0.3 + 0.82 * ease(p / 0.7) if p < 0.7 else (1.12 - 0.12 * ease((p - 0.7) / 0.3) if p < 1 else 1.0)
        dan_tam(im, co_gian(sp, s), cx, cy)


def zoom_cua(k):
    """(z, fx, fy) đầu và cuối khung."""
    dau = zoom_cua(k.truoc)[1] if (k.truoc and k.cung_nen) else (1.0, 0.5, 0.5)
    if k.r.get('zoom'):
        fx, fy, z = k.r['zoom']
        return dau, (z, fx, fy)
    return dau, (1.0, dau[1], dau[2])


def camera(im, k, u):
    (z0, x0, y0), (z1, x1, y1) = zoom_cua(k)
    e = ease_io(u / k.dur) if k.r.get('zoom') else ease_io(u / 0.8)
    z, fx, fy = z0 + (z1 - z0) * e, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    if z <= 1.0005:
        return im
    cw, ch = W / z, H / z
    bx = min(max(fx * W - cw / 2, 0), W - cw)
    by = min(max(fy * H - ch / 2, 0), H - ch)
    return im.resize((W, H), Image.BICUBIC, box=(bx, by, bx + cw, by + ch))


def ve_chu(im, k, u):
    r, tr = k.r, (k.truoc if (k.truoc and k.cung_nen) else None)
    for truong, ve in (('tieu_de', lambda im_, c, n: sb.the_giay(im_, c[0], c[1] * W, c[2] * H, 64 if len(c[0]) < 12 else 34, W * (0.40 if len(c[0]) < 40 else 0.72), n)),
                       ('the', lambda im_, c, n: sb.the_giay(im_, c, W / 2, H * 0.13, 30, W * 0.74, n))):
        c = r.get(truong)
        c_cu = tr.r.get(truong) if tr else None
        if c_cu and c_cu != c and u < 0.4:              # thẻ cũ mờ dần
            lop = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ve(lop, c_cu, None)
            im.alpha_composite(mo(lop, 1 - u / 0.4))
        if not c:
            continue
        chu = c[0] if truong == 'tieu_de' else c
        if c == c_cu:
            ve(im, c, None)
            continue
        t0 = 0.3 + (FADE if k.mo_cheo else 0)
        if u < t0:
            continue
        cps = max(14.0, len(chu) / max(0.8, 0.8 * k.tg)) if truong == 'the' else max(8.0, len(chu) / max(0.6, 0.5 * k.tg))
        n = int((u - t0) * cps)
        lop = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ve(lop, c, n)
        xong = t0 + len(chu) / cps
        if truong == 'tieu_de' and len(chu) < 12 and 0 < u - xong < 0.25:   # tựa lớn: giấy rung khi gõ xong
            lop = lop.transform(lop.size, Image.AFFINE, (1, 0, 3 * math.sin((u - xong) * 60), 0, 1, 0))
        a = min(1.0, (u - t0) / 0.15)
        im.alpha_composite(mo(lop, a))


def ve_khung(k, u):
    r = k.r
    im = nen(r.get('nen', 'giay')).copy()
    ve_anh(im, k, u)
    for ten, x, y in r.get('vat', []):
        v = sb.vat_anh(ten)
        im.paste(v, (int(x * W - v.width / 2), int(y * H - v.height)), v)
    for a in k.vai_ra:
        if u < 0.3:
            ve_vai(im, k, a, u, alpha=1 - u / 0.3)
    for a in k.vai:
        ve_vai(im, k, a, u)
    ve_tay(im, k, u)
    ve_icon(im, k, u)
    ve_thoai(im, k, u)
    ve_nut(im, k, u)
    if r.get('dem'):
        a = 1.0 if (k.truoc and k.cung_nen and k.truoc.r.get('dem')) else min(1.0, u / 0.6)
        im.alpha_composite(Image.new('RGBA', (W, H), (20, 24, 60, int(120 * a))))
    im = camera(im, k, u)
    ve_chu(im, k, u)
    return im.convert('RGB')


# ─────────────── cả phim ───────────────
KHUNG_THEO_ID = {}


class Phim:
    def __init__(self, phan=None):
        kb = sb.nap_kich_ban()
        rows = [r for r in kb.ROWS if not phan or r['phan'] in phan]
        self.ks, self.dur = lap_lich(rows)
        for i, k in enumerate(self.ks):
            k.sau = self.ks[i + 1] if i + 1 < len(self.ks) else None
            KHUNG_THEO_ID[k.r['id']] = k
        self._cuoi = {}

    def cuoi_khung(self, i):
        if i not in self._cuoi:
            self._cuoi[i] = ve_khung(self.ks[i], self.ks[i].dur - 1e-3)
        return self._cuoi[i]

    def frame(self, t):
        i = max(0, min(len(self.ks) - 1, int(np.searchsorted([k.bd for k in self.ks], t, side='right')) - 1))
        k = self.ks[i]
        u = t - k.bd
        if u >= k.dur:                                  # giữ hình cuối phim
            im = self.cuoi_khung(i)
        else:
            im = ve_khung(k, max(0.0, u))
            if k.mo_cheo and u < FADE:
                im = Image.blend(self.cuoi_khung(i - 1), im, ease_io(u / FADE))
        den = min(1.0, t / DAU_PHIM, max(0.0, (self.dur - t) / (CUOI_PHIM * 0.7)))
        if den < 1:
            im = Image.blend(Image.new('RGB', (W, H)), im, ease_io(den))
        return im

    def am_thanh(self, path):
        n = int(self.dur * SR) + SR
        a = np.zeros(n, np.float32)
        for k in self.ks:
            i = int((k.bd + k.lead) * SR)
            a[i:i + k.giong.size] += k.giong
        sf.write(path, np.clip(a, -0.98, 0.98), SR, subtype='PCM_16')


def render(ph, out):
    os.makedirs(WORK, exist_ok=True)
    wav = os.path.join(WORK, 'giong_full.wav')
    ph.am_thanh(wav)
    ff = [giong.FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
          '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium',
          '-crf', '19', '-c:a', 'aac', '-b:a', '160k', '-t', '%.2f' % ph.dur, '-shortest', out]
    p = subprocess.Popen(ff, stdin=subprocess.PIPE)
    n = int(ph.dur * FPS)
    for f in range(n):
        p.stdin.write(np.asarray(ph.frame(f / FPS), dtype=np.uint8).tobytes())
        if f % (FPS * 10) == 0:
            print('  %3.0f%%  %5.1fs / %.1fs' % (100 * f / n, f / FPS, ph.dur), flush=True)
    p.stdin.close()
    p.wait()
    print('xong:', out, '· %.1fs' % ph.dur)


def soi(ph):
    """Ảnh soi: mỗi khung 3 thời điểm (vừa vào, giữa, cuối)."""
    o = 320
    cot = 3
    hang = len(ph.ks)
    sheet = Image.new('RGB', (cot * (o + 6) + 90, hang * (o * 9 // 16 + 6)), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for j, k in enumerate(ph.ks):
        d.text((4, j * (o * 9 // 16 + 6) + 4), k.r['id'], fill=(255, 255, 255))
        for c, f in enumerate((0.12, 0.5, 0.97)):
            t = k.bd + k.dur * f
            sheet.paste(ph.frame(t).resize((o, o * 9 // 16)), (90 + c * (o + 6), j * (o * 9 // 16 + 6)))
    p = os.path.join(WORK, 'soi.jpg')
    sheet.save(p, quality=85)
    print(p)


if __name__ == '__main__':
    arg = sys.argv[1:]
    mau = 'mau' in arg
    ph = Phim(MAU if mau else None)
    print('%d khung · %.1fs' % (len(ph.ks), ph.dur))
    if 'soi' in arg:
        soi(ph)
    else:
        ten = 'o-hien' + ('' if sb.BAN == 'v4' else '-' + sb.BAN)
        render(ph, os.path.join(HERE, ten + ('-mau.mp4' if mau else '.mp4')))
