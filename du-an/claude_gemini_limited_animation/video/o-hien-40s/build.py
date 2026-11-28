# -*- coding: utf-8 -*-
"""Clip ~40s Ở HIỀN (Nam Cao) — bản 3: nhân vật v2 + biểu cảm, bàn tay mẫu, cảnh MẸ VỀ NHÀ.

  Cảnh A  sân nhà        : cả nhà lần lượt qua cổng ra sân, Nhu ra sau cùng, đứng tách riêng; bàn tay chỉ Nhu.
  Cảnh H  hiên nhà       : chỉ có mẹ, xách rổ đi chợ về, bước dọc hiên.
  Cảnh B  sân nhà        : mẹ vào qua cổng, đặt rổ giữa sân; anh, em chạy xúm vào; Nhu đứng ngoài.
                           Bàn tay lấy phần cho Nhu → chuyển bánh đa sang anh → khoai sang em.
  Cảnh C  hiên nhà (tối) : Nhu một mình, trời tắt nắng dần.
Đổi cảnh chỉ dùng fade. Lời kể + thời lượng: loi_ke.py. Nền đã xoá logo: chuyen-dong/xoa_logo.py.

Chạy (từ thư mục claude_gemini_limited_animation):
  python video/o-hien-40s/build.py storyboard   → work/storyboard.png
  python video/o-hien-40s/build.py              → o-hien-40s.mp4
"""
import os
import subprocess
import sys
from functools import lru_cache

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(DU, 'chuyen-dong'))
from loi_ke import LINES, SR, voices  # noqa: E402
from ban_tay import tay  # noqa: E402
from xoa_logo import xoa_logo  # noqa: E402
import dao_cu  # noqa: E402

FFMPEG = r'C:\Users\khoa.tran5\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
WORK = os.path.join(HERE, 'work')
OUT = os.path.join(HERE, 'o-hien-40s.mp4')
W, H, FPS = 1280, 720, 24
FONT = r'C:\Windows\Fonts\arial.ttf'
FONT_B = r'C:\Windows\Fonts\arialbd.ttf'
BIEU_CAM = os.path.join(DU, 'nhan-vat', 'bieu-cam')
LAND = os.path.join(DU, 'ref', 'landscape')

TITLE, SUB_END = 'Ở HIỀN', 'Nam Cao · Ở hiền'
T_TITLE = 2.4          # tựa đầu
FADE = 0.5             # mờ khi đổi cảnh
GAP = 0.6              # nghỉ giữa hai câu
GAP_SAU = {'a3': 1.6, 'b2a': 0.9, 'b2b': 2.2, 'b3': 1.6, 'b4': 1.6, 'c2': 1.2}
LEAD = {'B': 1.4}      # chừa trước câu đầu cảnh B cho mẹ bước vào cổng
END_HOLD = 2.2
THU_TU = ['A', 'H', 'B', 'C']

# nhân vật: thư mục biểu cảm + chiều cao (tỉ lệ khung)
MA = {'nhu': 'nhu_ver2', 'me': 'me_nhu_ver2', 'bo': 'bo_nhu_v2', 'anh': 'anh_trai_nhu_v2',
      'nhuong': 'nhuong_v2', 'em': 'em_nho_v2'}
CAO = {'nhu': 0.36, 'me': 0.40, 'bo': 0.41, 'anh': 0.40, 'nhuong': 0.36, 'em': 0.28}
LABEL = {'nhu': 'Nhu', 'me': 'Mẹ', 'anh': 'Anh', 'em': 'Em', 'bo': 'Bố', 'nhuong': 'Nhường'}
NEN = {'A': 'san_nha', 'H': 'hien_nha', 'B': 'san_nha', 'C': 'hien_nha'}
# cột hiên đứng TRƯỚC nhân vật (x0, x1 tỉ lệ) → vẽ đè lại sau nhân vật
COT_TRUOC = {'hien_nha': [(0.158, 0.212), (0.728, 0.782)]}


# ═════════════════════ THỜI GIAN (theo giọng thật) ═════════════════════
def lich(vs):
    t = T_TITLE + FADE + 0.4
    L, canh, truoc = {}, {}, None
    for sc, key, _ in LINES:
        if sc != truoc:
            if truoc:
                t += FADE + 0.4
            canh[sc] = [t - 0.4, None]
            t += LEAD.get(sc, 0.0)
            truoc = sc
        d = vs[key].size / SR
        L[key] = (t, t + d)
        t = t + d + GAP_SAU.get(key, GAP)
        canh[sc][1] = t
    canh['A'][0] = T_TITLE
    dur = canh['C'][1] + 1.0 + END_HOLD
    return L, canh, dur


def make_audio(vs, L, dur):
    n = int(dur * SR)
    narr = np.zeros(n, np.float32)
    for key, (s, _) in L.items():
        i = int(s * SR)
        narr[i:i + vs[key].size] += vs[key]
    # CHỈ GIỌNG ĐỌC – không nhạc nền (chốt 27/11/2026)
    fade = np.minimum(1, np.arange(n) / (1.0 * SR)) * np.minimum(1, (n - np.arange(n)) / (2.0 * SR))
    mix = np.clip(narr * fade, -0.98, 0.98)
    path = os.path.join(WORK, 'audio.wav')
    sf.write(path, mix, SR, subtype='PCM_16')
    return path


# ═════════════════════ TÀI NGUYÊN ═════════════════════
@lru_cache(None)
def sprite(key, bc, h_px):
    im = Image.open(os.path.join(BIEU_CAM, MA[key], bc + '.png')).convert('RGBA')
    return im.resize((max(1, int(im.width * h_px / im.height)), h_px), Image.LANCZOS)


@lru_cache(None)
def nen(ten):
    sach = os.path.join(DU, 'ref', 'landscape-sach', ten + '.png')
    if os.path.exists(sach):
        im = Image.open(sach)
    else:
        f = [x for x in os.listdir(LAND) if x.startswith(ten)][0]
        im = xoa_logo(Image.open(os.path.join(LAND, f)))
    return im.convert('RGB').resize((W, H), Image.LANCZOS)


def cot_truoc(img, ten):
    for x0, x1 in COT_TRUOC.get(ten, []):
        box = (int(x0 * W), 0, int(x1 * W), H)
        img.paste(nen(ten).crop(box), box[:2])


# ═════════════════════ HOẠT CẢNH CƠ BẢN ═════════════════════
def ease(p):
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def ease_io(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def lerp(a, b, e):
    return a + (b - a) * e


def doan(moc, t):
    """Tìm đoạn chứa t trong chuỗi mốc (t, ...): trả (mốc a, mốc b, e 0..1)."""
    if t <= moc[0][0]:
        return moc[0], moc[0], 1.0
    for a, b in zip(moc, moc[1:]):
        if a[0] <= t <= b[0]:
            return a, b, (t - a[0]) / max(1e-6, b[0] - a[0])
    return moc[-1], moc[-1], 1.0


class Vai:
    """Nhân vật: mốc (t, x, y, co) — x, y tỉ lệ khung (y = chân); bc: [(t, biểu cảm)], 'noi' = nhép miệng."""

    def __init__(self, key, moc, bc=((0, 'goc'),), chay=False):
        self.key, self.moc, self.bc, self.chay = key, moc, sorted(bc), chay
        self.h = int(CAO[key] * H)

    def vi_tri(self, t):
        a, b, e = doan(self.moc, t)
        e = ease_io(e)
        di = a is not b and (a[1], a[2]) != (b[1], b[2]) and 0 < e < 1
        return lerp(a[1], b[1], e) * W, lerp(a[2], b[2], e) * H, lerp(a[3], b[3], e), di

    def bieu_cam(self, t):
        cur = 'goc'
        for tb, k in self.bc:
            if t >= tb:
                cur = k
        if cur == 'noi':
            return ('noi_dong', 'noi_nua', 'noi_mo', 'noi_nua')[int(t * 9) % 4]
        return cur

    def sp(self, t):
        return sprite(self.key, self.bieu_cam(t), self.h)

    def ve(self, img, t, nhan=None):
        if t < self.moc[0][0]:
            return
        x, y, co, di = self.vi_tri(t)
        sp = self.sp(t)
        if co < 0.995:
            sp = sp.resize((max(1, int(sp.width * co)), max(1, int(sp.height * co))), Image.LANCZOS)
        hz, amp = ((4.0, 7) if self.chay else (2.4, 5)) if di else (0.7, 2)
        ph = hash(self.key) % 7
        bob = int(amp * abs(np.sin(np.pi * hz * t + ph))) if di else int(amp * np.sin(2 * np.pi * hz * t + ph))
        top = int(y - sp.height - bob)
        p = t - self.moc[0][0]
        if self.moc[0][3] < 0.8 and p < 0.35:            # vừa bước qua cổng: hiện dần
            sp = sp.copy()
            sp.putalpha(sp.getchannel('A').point(lambda v: int(v * p / 0.35)))
        img.paste(sp, (int(x - sp.width / 2), top), sp)
        if nhan and nhan[0] <= t < nhan[1]:
            label(img, LABEL[self.key], int(x), top - 8)

    def chan_y(self, t):
        return self.vi_tri(t)[1]


def label(img, text, cx, ybottom):
    d = ImageDraw.Draw(img, 'RGBA')
    f = ImageFont.truetype(FONT_B, 24)
    tw = d.textlength(text, font=f)
    x0, y0 = cx - tw / 2 - 12, ybottom - 40
    d.rounded_rectangle((x0, y0, x0 + tw + 24, ybottom), radius=10, fill=(255, 250, 235, 240), outline=(30, 22, 18, 255), width=3)
    d.text((cx - tw / 2, y0 + 6), text, font=f, fill=(30, 22, 18, 255))


def mo(im, a):
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0.0, a))))
    return im


class Tay:
    """Bàn tay mẫu (ngắn đến cổ tay). Mốc (t, x, y, độ hiện, vật): (x, y) px là MŨI ngón ('chi')
    hoặc GIỮA LÒNG ('do'); độ hiện 0→1 = hiện dần ngay cạnh nhân vật, không thò từ mép khung."""

    def __init__(self, kieu, huong, moc, xoay=0.0, rong=118):
        self.kieu, self.moc = kieu, moc
        self.im, mui, lg = tay(kieu, rong, huong, xoay)
        self.neo = mui if kieu == 'chi' else lg

    def ve(self, img, t, vat_anh):
        if t < self.moc[0][0] or t > self.moc[-1][0]:
            return
        a, b, e = doan(self.moc, t)
        e = ease_io(e)
        x, y, al = lerp(a[1], b[1], e), lerp(a[2], b[2], e), lerp(a[3], b[3], e)
        if al <= 0.01:
            return
        img.paste(mo(self.im, al), (int(x - self.neo[0]), int(y - self.neo[1])), mo(self.im, al))
        for i, v in enumerate(a[4] or ()):
            vi = mo(vat_anh[v], al)
            img.paste(vi, (int(x - vi.width / 2 + (i - (len(a[4]) - 1) / 2) * 34), int(y - vi.height * 0.85)), vi)


def may_quay(img, z, fx, fy):
    if z <= 1.0005:
        return img
    cw, ch = W / z, H / z
    x0 = min(max(fx * W - cw / 2, 0), W - cw)
    y0 = min(max(fy * H - ch / 2, 0), H - ch)
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def dat(img, vi, x, y):
    """Đặt vật có đáy tại (x, y) px."""
    img.paste(vi, (int(x - vi.width / 2), int(y - vi.height)), vi)


# ═════════════════════ CẢNH ═════════════════════
class Phim:
    def __init__(self):
        self.vs = voices()
        self.L, self.C, self.dur = lich(self.vs)
        L = self.L
        self.vat = {'banh': dao_cu.banh_da(40), 'khoai': dao_cu.cu_khoai(58)}
        self.ro = dao_cu.ro(62)
        CONG = (0.64, 0.68, 0.5)                           # chỗ cổng tre sân nhà: x, y chân, co

        # ── A: cả nhà qua cổng ra sân ──
        a1, a2, a3 = L['a1'], L['a2'], L['a3']

        def ra(key, x1, t0, d=1.8, **kw):
            return Vai(key, [(t0, *CONG), (t0 + d, x1, 0.93, 1.0)], **kw)
        t_chi = a3[1] - 1.6
        self.A = [ra('bo', 0.10, a1[0] - 0.3), ra('me', 0.21, a1[0] + 0.3), ra('anh', 0.32, a1[0] + 0.9),
                  ra('nhuong', 0.43, a1[0] + 1.5), ra('em', 0.53, a1[0] + 2.1),
                  ra('nhu', 0.86, a2[0] + 0.2, d=2.4, bc=((0, 'goc'), (t_chi, 'cuoi_nhe')))]
        self.nhan_A = {'nhu': (a2[0] + 1.6, t_chi - 0.1)}
        nhu = self.A[-1]
        sw = sprite('nhu', 'goc', nhu.h).width
        tx, ty = 0.86 * W - sw / 2 - 6, 0.93 * H - nhu.h * 0.62   # mũi ngón: sát mép trái Nhu, ngang ngực
        self.tayA = Tay('chi', 'phai', [(t_chi, tx - 70, ty - 18, 0, None), (t_chi + 0.4, tx, ty, 1, None),
                                        (t_chi + 0.7, tx - 16, ty - 4, 1, None), (t_chi + 1.0, tx, ty, 1, None),
                                        (t_chi + 1.3, tx - 16, ty - 4, 1, None), (t_chi + 1.6, tx, ty, 1, None),
                                        (a3[1] + 1.1, tx, ty, 1, None), (a3[1] + 1.5, tx - 40, ty - 10, 0, None)],
                        xoay=-12)

        # ── H: mẹ xách rổ đi dọc hiên ──
        sH = self.C['H'][0]
        self.H_me = Vai('me', [(sH, 0.05, 0.80, 1.0), (sH + 3.6, 0.44, 0.80, 1.0)])

        # ── B: mẹ vào cổng, đặt rổ; anh em xúm vào; bàn tay chia phần ──
        sB, b2, b3, b4 = self.C['B'][0], L['b2b'], L['b3'], L['b4']
        self.t_ro = sB + 2.0                                 # rổ rời tay mẹ xuống đất
        self.cho_ro = (0.50 * W, 0.905 * H)
        t1 = b2[1] + 0.25                                    # sau "còn Nhu đứng ngoài"
        self.t_nhu = t1 + 1.6                                # đặt phần trước mặt Nhu
        t2 = b3[1] - 0.6                                     # "... Nhu nhường" → bánh đa sang anh
        self.t_banh = (t2, t2 + 1.4)
        t3 = b4[0] + 1.1                                     # "phần của em" → khoai sang em
        self.t_khoai = (t3, t3 + 1.4)
        self.B = [
            Vai('me', [(sB + 0.2, *CONG), (sB + 1.9, 0.52, 0.86, 1.0), (self.t_ro + 0.5, 0.52, 0.86, 1.0),
                       (self.t_ro + 1.7, 0.20, 0.91, 1.0)],
                bc=((0, 'goc'), (b3[0] + 0.4, 'noi'), (b3[0] + 2.0, 'goc'))),
            Vai('anh', [(sB, 0.12, 0.93, 1.0), (b2[0] + 0.4, 0.12, 0.93, 1.0), (b2[0] + 1.3, 0.39, 0.95, 1.0)],
                bc=((0, 'goc'), (b2[0] + 0.4, 'vui')), chay=True),
            Vai('em', [(sB, 0.71, 0.93, 1.0), (b2[0] + 0.7, 0.71, 0.93, 1.0), (b2[0] + 1.5, 0.61, 0.95, 1.0)],
                bc=((0, 'goc'), (b2[0] + 0.7, 'vui')), chay=True),
            Vai('nhu', [(sB, 0.87, 0.93, 1.0)],
                bc=((0, 'goc'), (self.t_nhu, 'cuoi_nhe'), (t2 + 0.3, 'cam_nin'), (t3 + 1.6, 'buon'))),
        ]
        self.nhan_B = {'me': (sB + 0.8, sB + 3.2), 'anh': (b2[0] + 1.4, b2[0] + 3.6), 'em': (b2[0] + 1.6, b2[0] + 3.8)}
        self.cho = {'nhu': (0.79 * W, 0.975 * H), 'anh': (0.35 * W, 0.975 * H), 'em': (0.575 * W, 0.975 * H)}
        rx, ry = self.cho_ro[0], self.cho_ro[1] - self.ro.height * 0.75
        n, a_, e_ = self.cho['nhu'], self.cho['anh'], self.cho['em']
        both = ('banh', 'khoai')
        self.tayB = [
            Tay('do', 'phai', [(t1, rx, ry - 10, 0, None), (t1 + 0.35, rx, ry, 1, None), (t1 + 0.45, rx, ry, 1, both),
                               (self.t_nhu, n[0], n[1] - 8, 1, both), (self.t_nhu + 0.05, n[0], n[1] - 8, 1, None),
                               (self.t_nhu + 0.45, n[0] + 20, n[1] - 20, 0, None)]),
            Tay('do', 'trai', [(t2, n[0], n[1] - 18, 0, None), (t2 + 0.3, n[0], n[1] - 8, 1, None),
                               (t2 + 0.35, n[0], n[1] - 8, 1, ('banh',)), (t2 + 1.4, a_[0], a_[1] - 8, 1, ('banh',)),
                               (t2 + 1.45, a_[0], a_[1] - 8, 1, None), (t2 + 1.85, a_[0] - 20, a_[1] - 20, 0, None)]),
            Tay('do', 'trai', [(t3, n[0], n[1] - 18, 0, None), (t3 + 0.3, n[0], n[1] - 8, 1, None),
                               (t3 + 0.35, n[0], n[1] - 8, 1, ('khoai',)), (t3 + 1.4, e_[0], e_[1] - 8, 1, ('khoai',)),
                               (t3 + 1.45, e_[0], e_[1] - 8, 1, None), (t3 + 1.85, e_[0] - 20, e_[1] - 20, 0, None)]),
        ]

        # ── C: Nhu một mình trên hiên, trời tắt nắng ──
        sC = self.C['C'][0]
        self.Cn = Vai('nhu', [(sC, 0.26, 0.80, 1.0), (sC + 2.8, 0.47, 0.80, 1.0)], bc=((0, 'buon'),))

    # ── rổ trên tay mẹ ──
    def ve_ro(self, img, me, t, ben, t_ro=None, cho=None):
        x, y, co, _ = me.vi_tri(t)
        ro = self.ro if co > 0.995 else self.ro.resize((int(self.ro.width * co), int(self.ro.height * co)), Image.LANCZOS)
        cx, cy = x + ben * me.h * 0.17 * co, y - me.h * 0.16 * co
        if t_ro is not None and t >= t_ro:
            e = ease_io((t - t_ro) / 0.45)
            cx, cy = lerp(cx, cho[0], e), lerp(cy, cho[1], e)
        if t >= me.moc[0][0]:
            dat(img, mo(ro, min(1.0, (t - me.moc[0][0]) / 0.35)) if me.moc[0][3] < 0.8 else ro, cx, cy)

    # ── vẽ từng cảnh ──
    def canh_A(self, t):
        img = nen(NEN['A']).copy()
        for v in sorted(self.A, key=lambda v: v.chan_y(t)):
            v.ve(img, t, self.nhan_A.get(v.key))
        self.tayA.ve(img, t, self.vat)
        s, e = self.C['A']
        return may_quay(img, 1.0 + 0.05 * ease_io((t - s) / (e - s)), 0.6, 0.62)

    def canh_H(self, t):
        img = nen(NEN['H']).copy()
        self.H_me.ve(img, t)
        self.ve_ro(img, self.H_me, t, +1)
        cot_truoc(img, NEN['H'])
        s, e = self.C['H']
        return may_quay(img, 1.0 + 0.04 * ease_io((t - s) / (e - s)), 0.42, 0.62)

    def canh_B(self, t):
        img = nen(NEN['B']).copy()
        me = self.B[0]
        if t >= self.t_ro + 0.45:                       # rổ đã nằm dưới đất: vẽ trước người
            dat(img, self.ro, *self.cho_ro)
        for v in sorted(self.B, key=lambda v: v.chan_y(t)):
            v.ve(img, t, self.nhan_B.get(v.key))
            if v is me and t < self.t_ro + 0.45:
                self.ve_ro(img, me, t, -1, self.t_ro, self.cho_ro)
        # phần đã đặt xuống đất
        if t >= self.t_nhu:
            for v, (t0, t1), dich in (('banh', self.t_banh, 'anh'), ('khoai', self.t_khoai, 'em')):
                p = self.cho['nhu'] if t < t0 + 0.35 else (self.cho[dich] if t > t1 + 0.05 else None)
                if p:
                    dat(img, self.vat[v], p[0] + (-26 if v == 'banh' and p == self.cho['nhu'] else 0), p[1])
        for ty in self.tayB:
            ty.ve(img, t, self.vat)
        s, e = self.C['B']
        return may_quay(img, 1.0 + 0.04 * ease_io((t - s) / (e - s)), 0.55, 0.65)

    def canh_C(self, t):
        img = nen(NEN['C']).copy()
        self.Cn.ve(img, t)
        cot_truoc(img, NEN['C'])
        s, e = self.C['C']
        k = ease_io((t - self.L['c2'][0]) / (e - self.L['c2'][0]))
        if k > 0:
            img = Image.blend(img, Image.new('RGB', (W, H), (52, 40, 62)), 0.38 * k)
        return may_quay(img, 1.0 + 0.06 * ease_io((t - s) / (e - s)), 0.47, 0.6)

    def frame(self, t):
        if t < T_TITLE:
            img = Image.new('RGB', (W, H), (14, 12, 16))
            a = max(0.0, min(1.0, (t - 0.2) / 0.8, (T_TITLE - 0.2 - t) / 0.6))
            chu(img, TITLE, 96, H / 2 - 60, a)
            return img
        sc = next((k for k in THU_TU if t < self.C[k][1]), 'C')
        s, e = self.C[sc]
        img = getattr(self, 'canh_' + sc)(t)
        a = min(1.0, (t - s) / FADE)
        a = min(a, (e - t) / FADE) if sc != 'C' else min(a, 1.0 - (t - e) / 1.0)
        a = max(0.0, a)
        if a < 1.0:
            img = Image.blend(Image.new('RGB', (W, H), (14, 12, 16)), img, a)
        if sc == 'C' and t > e + 1.0:
            ae = min(1.0, (t - e - 1.0) / 0.6, (self.dur - t) / 0.6)
            chu(img, SUB_END, 54, H / 2 - 30, max(0.0, ae))
        return img


def chu(img, text, size, y, a):
    f = ImageFont.truetype(FONT_B, size)
    d = ImageDraw.Draw(img)
    tw = d.textlength(text, font=f)
    c = tuple(int(14 + (v - 14) * a) for v in (244, 232, 200))
    d.text(((W - tw) / 2, y), text, font=f, fill=c)


# ═════════════════════ XUẤT ═════════════════════
def storyboard(ph):
    L, C = ph.L, ph.C
    khung = [
        (L['a1'][0] + 2.6, 'A', 'a1', 'Cả nhà lần lượt qua cổng ra sân'),
        (L['a2'][1] + 0.6, 'A', 'a2', 'Nhu ra sau cùng, đứng tách riêng (hiện tên)'),
        (L['a3'][1] + 0.3, 'A', 'a3', 'Bàn tay mở chỉ vào Nhu: "Nhu hiền nhất"'),
        (C['H'][0] + 2.6, 'H', 'b2a', 'Hiên nhà: chỉ có mẹ, xách rổ đi chợ về'),
        (ph.t_ro + 1.4, 'B', 'b2b', 'Mẹ đặt rổ, anh em xúm vào, Nhu đứng ngoài'),
        (ph.t_nhu - 0.5, 'B', 'b2b', 'Bàn tay lấy phần trong rổ đem cho Nhu'),
        (sum(ph.t_banh) / 2 + 0.2, 'B', 'b3', '"Con phải nhường anh": bánh đa sang anh'),
        (ph.t_khoai[1] + 0.9, 'B', 'b4', '"Nhường nốt": khoai sang em, trước mặt Nhu trống'),
        (L['c2'][1] + 0.4, 'C', 'c2', 'Hiên nhà, Nhu một mình, trời tắt nắng'),
    ]
    text = {k: s for _, k, s in LINES}
    tw, th, cap = 640, 360, 96
    sheet = Image.new('RGB', (tw * 3 + 40, (th + cap) * 3 + 40), (245, 240, 228))
    d = ImageDraw.Draw(sheet)
    f, fb = ImageFont.truetype(FONT, 17), ImageFont.truetype(FONT_B, 18)
    for i, (t, sc, key, mo_ta) in enumerate(khung):
        x, y = 10 + (i % 3) * (tw + 10), 10 + (i // 3) * (th + cap + 10)
        sheet.paste(ph.frame(t).resize((tw, th), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + tw, y + th), outline=(40, 30, 24), width=2)
        d.text((x + 4, y + th + 6), '%d. Cảnh %s · %.1fs · %s' % (i + 1, sc, t, mo_ta), font=fb, fill=(40, 30, 24))
        lines, cur = [], ''
        for w_ in ('“' + text[key] + '”').split():
            if d.textlength(cur + ' ' + w_, font=f) > tw - 10:
                lines.append(cur)
                cur = w_
            else:
                cur = (cur + ' ' + w_).strip()
        lines.append(cur)
        for j, ln in enumerate(lines[:3]):
            d.text((x + 4, y + th + 32 + j * 21), ln, font=f, fill=(90, 70, 60))
    out = os.path.join(WORK, 'storyboard.png')
    sheet.save(out)
    print('storyboard:', out, '· tổng %.1fs' % ph.dur)


def render(ph):
    audio = make_audio(ph.vs, ph.L, ph.dur)
    ff = [FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', audio,
          '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20',
          '-c:a', 'aac', '-b:a', '160k', '-t', '%.2f' % ph.dur, '-shortest', OUT]
    p = subprocess.Popen(ff, stdin=subprocess.PIPE)
    for k in range(int(ph.dur * FPS)):
        p.stdin.write(np.asarray(ph.frame(k / FPS), dtype=np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    print('xong:', OUT, '· %.1fs' % ph.dur)


if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    ph = Phim()
    if len(sys.argv) > 1 and sys.argv[1] == 'storyboard':
        storyboard(ph)
    else:
        render(ph)
