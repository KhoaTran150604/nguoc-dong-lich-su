# -*- coding: utf-8 -*-
"""Clip ~40s Ở HIỀN (Nam Cao) — bản 2: kể theo CẢNH, không theo câu.

  Cảnh A  sân nhà (n6)        : cả nhà lần lượt ra sân, Nhu ra sau cùng, đứng tách riêng; tay ảo chỉ Nhu.
  Cảnh B  sân có thúng (n3)   : mẹ về, anh em xúm vào thúng, Nhu đứng ngoài; tay ảo chia phần cho Nhu,
                                rồi chuyển bánh đa sang anh, củ khoai sang em → trước mặt Nhu trống.
  Cảnh C  phòng cửa sổ (n10)  : Nhu một mình, nắng tắt dần.
Đổi cảnh chỉ dùng fade. Lời kể + thời lượng: loi_ke.py.

Chạy (từ thư mục claude_gemini_limited_animation):
  python video/o-hien-40s/build.py storyboard   → work/storyboard.png
  python video/o-hien-40s/build.py              → o-hien-40s.mp4
"""
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(DU, 'chuyen-dong'))
from loi_ke import LINES, SR, voices  # noqa: E402
from ban_tay import ve_tay  # noqa: E402
import dao_cu  # noqa: E402

FFMPEG = r'C:\Users\khoa.tran5\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
WORK = os.path.join(HERE, 'work')
OUT = os.path.join(HERE, 'o-hien-40s.mp4')
W, H, FPS = 1280, 720, 24
FONT = r'C:\Windows\Fonts\arial.ttf'
FONT_B = r'C:\Windows\Fonts\arialbd.ttf'
CHAR_DIR = os.path.join(DU, 'ref', 'character')
LAND = os.path.join(DU, 'ref', 'landscape')

TITLE, SUB_END = 'Ở HIỀN', 'Nam Cao · Ở hiền'
T_TITLE = 2.4          # tựa đầu
FADE = 0.5             # mờ khi đổi cảnh
GAP = 0.6              # nghỉ giữa hai câu
GAP_SAU = {'a3': 1.2, 'b2': 1.9, 'b3': 1.3, 'b4': 1.2, 'c2': 1.2}   # nghỉ dài: chừa chỗ cho tay ảo / cảnh lắng
END_HOLD = 2.2         # màn đen tên truyện cuối


# ═════════════════════ THỜI GIAN (theo giọng thật) ═════════════════════
def lich(vs):
    """start/end từng câu + mốc đầu/cuối từng cảnh."""
    t = T_TITLE + FADE + 0.4
    L, canh, truoc = {}, {}, None
    for sc, key, _ in LINES:
        if sc != truoc:
            if truoc:
                t += FADE + 0.4
            canh.setdefault(sc, [t - 0.4, None])
            truoc = sc
        d = vs[key].size / SR
        L[key] = (t, t + d)
        canh[sc][1] = t + d + GAP_SAU.get(key, GAP)
        t = t + d + GAP_SAU.get(key, GAP)
    canh['A'][0] = T_TITLE
    dur = canh['C'][1] + 1.0 + END_HOLD
    return L, canh, dur


def make_audio(vs, L, dur):
    n = int(dur * SR)
    narr = np.zeros(n, np.float32)
    for key, (s, _) in L.items():
        i = int(s * SR)
        narr[i:i + vs[key].size] += vs[key]
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    pad = np.zeros(n, np.float32)
    seg = n // len(chords)
    tt = np.arange(seg) / SR
    for k, ch in enumerate(chords):
        w = sum(np.sin(2 * np.pi * f * tt) for f in ch) / len(ch)
        env = np.minimum(1, tt / 1.5) * np.minimum(1, (seg / SR - tt) / 1.8)
        pad[k * seg:(k + 1) * seg] += (0.20 * w * env).astype(np.float32)
    fade = np.minimum(1, np.arange(n) / (1.0 * SR)) * np.minimum(1, (n - np.arange(n)) / (2.0 * SR))
    mix = np.clip((narr + pad * 0.45) * fade, -0.98, 0.98)
    path = os.path.join(WORK, 'audio.wav')
    sf.write(path, mix, SR, subtype='PCM_16')
    return path


# ═════════════════════ TÀI NGUYÊN ═════════════════════
CAST_FILE = {'nhu': 'nhu_final', 'me': 'me_nhu', 'cha': 'ong_gia', 'anh': 'anh_trai_khi_lon',
             'nhuong': 'nhuong_emgai', 'em': 'em_nh'}
BLUE_BG = {'nhu'}
LABEL = {'nhu': 'Nhu', 'me': 'Mẹ', 'anh': 'Anh', 'em': 'Em'}
# nền: tệp, ô logo sao Gemini (x0, y0, x1, y1 theo tỉ lệ), dịch nguồn vá (dx, dy theo tỉ lệ)
NEN = {
    'A': ('n6_29ad6e2b_2K.png', (0.88, 0.78, 0.95, 0.88), (0.0, 0.10)),
    'B': ('n3_565dd6bd_2K.png', (0.87, 0.78, 0.94, 0.89), (-0.08, 0.0)),
    'C': ('n10_70dbf2f6_2K.png', (0.87, 0.88, 0.94, 0.98), (-0.08, 0.0)),
}


def find_char(key):
    pref = CAST_FILE[key]
    for n in sorted(os.listdir(CHAR_DIR)):
        if n.lower().startswith(pref.lower()) and n.lower().endswith('.png'):
            return os.path.join(CHAR_DIR, n)
    raise FileNotFoundError(key)


def load_char(key, hf):
    """Ảnh nhân vật Gemini → tách nền xanh, xoá logo, cắt sát, co theo chiều cao hf·H."""
    im = Image.open(find_char(key)).convert('RGBA')
    px = np.asarray(im).astype(np.int16)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    if key in BLUE_BG:
        mask = (b - r > 90) & (b > 140) & (g < 150)
    else:
        mask = (g - np.maximum(r, b) > 60)
    alpha = np.where(mask, 0, 255).astype(np.uint8)
    nw, nh = im.size
    alpha[int(nh * 0.85):, int(nw * 0.78):] = 0
    im.putalpha(Image.fromarray(alpha))
    im = im.crop(im.getbbox())
    th = int(H * hf)
    return im.resize((int(im.width * th / im.height), th), Image.LANCZOS)


def load_bg(sc):
    f, (x0, y0, x1, y1), (dx, dy) = NEN[sc]
    bg = Image.open(os.path.join(LAND, f)).convert('RGB').resize((W, H), Image.LANCZOS)
    box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
    src = (box[0] + int(dx * W), box[1] + int(dy * H), box[2] + int(dx * W), box[3] + int(dy * H))
    bg.paste(bg.crop(src), box[:2])
    return bg


# ═════════════════════ HOẠT CẢNH CƠ BẢN ═════════════════════
def ease(p):
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def ease_io(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def lerp(a, b, e):
    return a + (b - a) * e


class Vai:
    """Một nhân vật trên cảnh: đi từ (x0, y0, co0) tới (x1, y1, 1) trong [t0, t0+d]."""

    def __init__(self, key, sprite, x1, t0, x0=None, y0=None, co0=1.0, d=1.6, y1=0.92, chay=False):
        self.key, self.sp, self.x1, self.y1 = key, sprite, x1, y1
        self.t0, self.d, self.co0, self.chay = t0, d, co0, chay
        self.x0 = x1 if x0 is None else x0
        self.y0 = y1 if y0 is None else y0

    def ve(self, img, t, nhan=None):
        if t < self.t0:
            return
        p = (t - self.t0) / self.d
        e = ease_io(p) if self.co0 != 1.0 else ease(p)
        x = lerp(self.x0, self.x1, e) * W
        y = lerp(self.y0, self.y1, e) * H
        co = lerp(self.co0, 1.0, e)
        sp = self.sp if co > 0.995 else self.sp.resize((max(1, int(self.sp.width * co)), max(1, int(self.sp.height * co))), Image.LANCZOS)
        di = p < 1.0
        hz, amp = ((4.0, 6) if self.chay else (2.4, 4)) if di else (0.8, 2)
        bob = int(amp * abs(np.sin(np.pi * hz * t + hash(self.key) % 7))) if di else int(amp * np.sin(2 * np.pi * hz * t + hash(self.key) % 7))
        top = int(y - sp.height - bob)
        if p < 0.15 and self.co0 != 1.0:            # vừa bước ra khỏi cửa: hiện dần
            a = sp.getchannel('A').point(lambda v: int(v * max(0.0, p / 0.15)))
            sp = sp.copy()
            sp.putalpha(a)
        img.paste(sp, (int(x - sp.width / 2), top), sp)
        if nhan and nhan[0] <= t < nhan[1]:
            label(img, LABEL[self.key], int(x), top - 8)

    def chan(self, t):
        """(x, y) px của điểm giữa chân hiện tại."""
        e = ease(min(1.0, max(0.0, (t - self.t0) / self.d)))
        return lerp(self.x0, self.x1, e) * W, lerp(self.y0, self.y1, e) * H

    def dinh(self, t):
        x, y = self.chan(t)
        return x, y - self.sp.height


def label(img, text, cx, ybottom):
    d = ImageDraw.Draw(img, 'RGBA')
    f = ImageFont.truetype(FONT_B, 24)
    tw = d.textlength(text, font=f)
    x0, y0 = cx - tw / 2 - 12, ybottom - 40
    d.rounded_rectangle((x0, y0, x0 + tw + 24, ybottom), radius=10, fill=(255, 250, 235, 240), outline=(30, 22, 18, 255), width=3)
    d.text((cx - tw / 2, y0 + 6), text, font=f, fill=(30, 22, 18, 255))


class Tay:
    """Bàn tay ảo: chuỗi mốc (t, kiểu, x, y, vật) — giữa hai mốc thì trượt mượt.
    (x, y) là điểm mũi tay theo px; y=None → tay rút lên khỏi khung."""

    def __init__(self, moc, co=0.6):
        self.moc = moc
        self.img = {}
        for k in ('chi', 'cam'):
            im, (mx, my) = ve_tay(k, dai=int(H / co))
            sz = (int(im.width * co), int(im.height * co))
            self.img[k] = (im.resize(sz, Image.LANCZOS), mx * co, my * co)

    def ve(self, img, t, vat_anh):
        if not self.moc or t < self.moc[0][0] or t > self.moc[-1][0]:
            return
        for (ta, ka, xa, ya, va), (tb, kb, xb, yb, vb) in zip(self.moc, self.moc[1:]):
            if ta <= t <= tb:
                break
        e = ease_io((t - ta) / max(1e-6, tb - ta))
        ya_ = -60 if ya is None else ya
        yb_ = -60 if yb is None else yb
        xa_ = xb if xa is None else xa
        xb_ = xa if xb is None else xb
        x, y = lerp(xa_, xb_, e), lerp(ya_, yb_, e)
        kieu = ka if e < 0.5 else kb
        vat = va if va == vb else (va if e < 0.5 else vb)
        im, mx, my = self.img[kieu]
        if vat:
            for v in vat:
                vi, ox, oy = vat_anh[v]
                img.paste(vi, (int(x + ox - vi.width / 2), int(y + oy - vi.height / 2)), vi)
        img.paste(im, (int(x - mx), int(y - my)), im)


def may_quay(img, z, fx, fy):
    """Đẩy máy quay nhẹ vào điểm (fx, fy) tỉ lệ, phóng z (≤1.06)."""
    if z <= 1.0005:
        return img
    cw, ch = W / z, H / z
    x0 = min(max(fx * W - cw / 2, 0), W - cw)
    y0 = min(max(fy * H - ch / 2, 0), H - ch)
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


# ═════════════════════ CẢNH ═════════════════════
class Phim:
    def __init__(self):
        self.vs = voices()
        self.L, self.C, self.dur = lich(self.vs)
        L = self.L
        self.bg = {k: load_bg(k) for k in NEN}
        self.vat = {
            'banh': (dao_cu.banh_da(46), 0, 30),
            'khoai': (dao_cu.cu_khoai(64), 18, 6),
        }
        hA, hB, hC = 0.40, 0.40, 0.46
        sp = lambda k, hf: load_char(k, hf)  # noqa: E731

        # ── A: ra từ cửa (0.565, 0.66), nhỏ dần → lớn ──
        a1, a2, a3 = L['a1'], L['a2'], L['a3']
        cua = dict(x0=0.565, y0=0.66, co0=0.45, d=1.8)
        self.A = [Vai('cha', sp('cha', hA), 0.15, a1[0] - 0.3, **cua),
                  Vai('me', sp('me', hA), 0.27, a1[0] + 0.3, **cua),
                  Vai('anh', sp('anh', hA * 0.98), 0.39, a1[0] + 0.9, **cua),
                  Vai('nhuong', sp('nhuong', hA * 0.92), 0.51, a1[0] + 1.5, **cua),
                  Vai('em', sp('em', hA * 0.78), 0.62, a1[0] + 2.1, **cua),
                  Vai('nhu', sp('nhu', hA * 0.92), 0.84, a2[0] + 0.2, x0=0.565, y0=0.66, co0=0.45, d=2.4)]
        self.nhan_A = {'nhu': (a2[0] + 1.6, a3[1] - 1.7)}      # tắt nhãn trước khi tay ảo chỉ xuống
        nhuA = self.A[-1]
        hx, hy = nhuA.x1 * W, nhuA.y1 * H - nhuA.sp.height - 14
        self.tayA = Tay([(a3[1] - 1.6, 'chi', hx, None, None), (a3[1] - 0.6, 'chi', hx, hy, None),
                         (a3[1] + 0.9, 'chi', hx, hy, None), (a3[1] + 1.5, 'chi', hx, None, None)])

        # ── B: thúng giữa sân (0.50, 0.79) ──
        b1, b2, b3, b4 = L['b1'], L['b2'], L['b3'], L['b4']
        self.B = [Vai('nhu', sp('nhu', hB * 0.92), 0.86, b1[0] - 0.2, x0=1.08, d=2.6),
                  Vai('me', sp('me', hB), 0.20, b2[0] + 0.1, x0=0.10, y0=0.70, co0=0.7, d=1.8),
                  Vai('anh', sp('anh', hB * 0.98), 0.37, b2[0] + 1.4, x0=-0.08, d=1.0, chay=True),
                  Vai('em', sp('em', hB * 0.78), 0.635, b2[0] + 1.7, x0=1.10, d=1.2, chay=True)]
        self.nhan_B = {'me': (b2[0] + 1.4, b2[0] + 4.0), 'anh': (b2[0] + 2.4, b2[0] + 5.0),
                       'em': (b2[0] + 2.9, b2[0] + 5.4)}
        thung = (0.50 * W, 0.78 * H)
        self.cho = {'nhu': (0.78 * W, 0.92 * H), 'anh': (0.445 * W, 0.92 * H), 'em': (0.575 * W, 0.92 * H)}
        t_chia = b2[1] + 0.15            # sau "còn Nhu đứng ngoài": tay chia phần cho Nhu
        n, a, e = self.cho['nhu'], self.cho['anh'], self.cho['em']
        self.t_dat_nhu = t_chia + 1.6
        self.t_banh = (b3[0] + 0.9, b3[0] + 2.1)       # "nhường anh" → bánh đa sang anh
        self.t_khoai = (b4[0] + 1.0, b4[0] + 2.2)      # "nhường nốt" → khoai sang em
        both = ('banh', 'khoai')
        self.tayB = Tay([
            (t_chia, 'cam', thung[0], None, None), (t_chia + 0.7, 'cam', *thung, None),
            (t_chia + 0.8, 'cam', *thung, both), (self.t_dat_nhu, 'cam', *n, both),
            (self.t_dat_nhu + 0.05, 'cam', *n, None), (self.t_dat_nhu + 0.6, 'cam', n[0], None, None),
            (self.t_banh[0] - 0.7, 'cam', n[0], None, None), (self.t_banh[0], 'cam', *n, None),
            (self.t_banh[0] + 0.05, 'cam', *n, ('banh',)), (self.t_banh[1], 'cam', *a, ('banh',)),
            (self.t_banh[1] + 0.05, 'cam', *a, None), (self.t_banh[1] + 0.6, 'cam', a[0], None, None),
            (self.t_khoai[0] - 0.7, 'cam', n[0], None, None), (self.t_khoai[0], 'cam', *n, None),
            (self.t_khoai[0] + 0.05, 'cam', *n, ('khoai',)), (self.t_khoai[1], 'cam', *e, ('khoai',)),
            (self.t_khoai[1] + 0.05, 'cam', *e, None), (self.t_khoai[1] + 0.7, 'cam', e[0], None, None),
        ])

        # ── C: Nhu một mình trong vệt nắng ──
        c1 = L['c1']
        self.Cn = Vai('nhu', sp('nhu', hC * 0.92), 0.40, self.C['C'][0] + 0.2, x0=-0.08, d=2.6, y1=0.93)

    # ── vẽ từng cảnh ──
    def canh_A(self, t):
        img = self.bg['A'].copy()
        for v in sorted(self.A, key=lambda v: v.chan(t)[1]):
            v.ve(img, t, self.nhan_A.get(v.key))
        self.tayA.ve(img, t, self.vat)
        s, e = self.C['A']
        return may_quay(img, 1.0 + 0.05 * ease_io((t - s) / (e - s)), 0.6, 0.62)

    def canh_B(self, t):
        img = self.bg['B'].copy()
        for v in sorted(self.B, key=lambda v: v.chan(t)[1]):
            v.ve(img, t, self.nhan_B.get(v.key))
        # phần đã đặt xuống đất
        cho = []
        if self.t_dat_nhu <= t:
            cho.append(('banh', self.cho['nhu'] if t < self.t_banh[0] else (self.cho['anh'] if t > self.t_banh[1] else None)))
            cho.append(('khoai', self.cho['nhu'] if t < self.t_khoai[0] else (self.cho['em'] if t > self.t_khoai[1] else None)))
        for v, p in cho:
            if p:
                vi, ox, oy = self.vat[v]
                img.paste(vi, (int(p[0] + ox - vi.width / 2), int(p[1] + oy - vi.height / 2)), vi)
        self.tayB.ve(img, t, self.vat)
        s, e = self.C['B']
        return may_quay(img, 1.0 + 0.04 * ease_io((t - s) / (e - s)), 0.6, 0.6)

    def canh_C(self, t):
        img = self.bg['C'].copy()
        self.Cn.ve(img, t)
        s, e = self.C['C']
        k = ease_io((t - self.L['c2'][0]) / (e - self.L['c2'][0]))     # nắng tắt dần trong câu cuối
        if k > 0:
            toi = Image.new('RGB', (W, H), (52, 40, 62))
            img = Image.blend(img, Image.composite(toi, img, Image.new('L', (W, H), 255)), 0.38 * k)
        return may_quay(img, 1.0 + 0.06 * ease_io((t - s) / (e - s)), 0.42, 0.6)

    def frame(self, t):
        if t < T_TITLE:
            img = Image.new('RGB', (W, H), (14, 12, 16))
            a = max(0.0, min(1.0, (t - 0.2) / 0.8, (T_TITLE - 0.2 - t) / 0.6))
            chu(img, TITLE, 96, H / 2 - 60, a)
            return img
        sc = 'A' if t < self.C['A'][1] else ('B' if t < self.C['B'][1] else 'C')
        s, e = self.C[sc]
        img = getattr(self, 'canh_' + sc)(t)
        a = min(1.0, (t - s) / FADE)
        if sc != 'C':
            a = min(a, (e - t) / FADE)
        else:
            a = min(a, 1.0 - (t - e) / 1.0)
        a = max(0.0, a)
        if a < 1.0:
            img = Image.blend(Image.new('RGB', (W, H), (14, 12, 16)), img, a)
        if t > e + 1.0 and sc == 'C':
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
    L = ph.L
    khung = [
        (L['a1'][0] + 2.4, 'A', 'a1', 'Cả nhà lần lượt từ cửa bước ra sân'),
        (L['a2'][1] + 0.6, 'A', 'a2', 'Nhu ra sau cùng, đứng tách riêng (hiện tên)'),
        (L['a3'][1] + 0.2, 'A', 'a3', 'Tay ảo chỉ vào Nhu: "Nhu hiền nhất"'),
        (L['b2'][0] + 3.6, 'B', 'b2', 'Mẹ về; anh, em chạy xúm vào thúng; Nhu đứng ngoài'),
        (ph.t_dat_nhu - 0.5, 'B', 'b2', 'Tay ảo lấy bánh đa + khoai trong thúng, chia phần cho Nhu'),
        (sum(ph.t_banh) / 2, 'B', 'b3', '"Nhường anh": tay ảo chuyển bánh đa sang anh'),
        (ph.t_khoai[1] + 1.0, 'B', 'b4', '"Nhường nốt": khoai sang em, trước mặt Nhu trống'),
        (L['c1'][0] + 0.6, 'C', 'c1', 'Nhu một mình trong vệt nắng'),
        (L['c2'][1] + 0.4, 'C', 'c2', 'Nắng tắt dần, máy quay đẩy chậm vào'),
    ]
    text = {k: s for _, k, s in LINES}
    tw, th = 640, 360
    cap = 96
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
