# -*- coding: utf-8 -*-
"""TẦNG 3 — RENDERER CHUNG. Đọc 1 timeline JSON → xuất video (có GIỌNG). VIẾT 1 LẦN, mọi video dùng lại.

Không còn viết tay 700 dòng/video. Làm video mới = soạn 1 file JSON (kịch bản + động tác),
thỉnh thoảng thêm 1 hàm vào dong_tac.py nếu cần chiêu mới.

Chạy:
    python scripts/hoathinh/but/dung.py <timeline.json>
    python scripts/hoathinh/but/dung.py <timeline.json> --im-lang      # không giọng (nhanh, để soát hình)
    python scripts/hoathinh/but/dung.py <timeline.json> --canh 3       # render thử 1 cảnh

Lược đồ JSON — xem kich_ban_giao_chien.json. Mỗi phần tử "canh":
  nen       : {"kieu":"anh","file":"...png","cam":"kenburns"}  hoặc {"kieu":"code","ten":"toi"}
  dur       : giây (tối thiểu; nếu có giọng dài hơn thì cảnh tự giãn theo giọng)
  loi       : phụ đề = lời kể;  nguoi: giọng ai ('dan' người dẫn · 'ngo' · 'bat' · 'tb')
  nhan_vat  : { "ngo-khong": {"x":0.34,"h":196,"bc":"quyet","mi":"o"}, ... }  (x = tỉ lệ 0..1)
  dong_tac  : [ {"lam":"dash_clash","a":"ngo-khong","b":"bat-gioi","tai":0.4,"dur":1.8}, ... ]
              → nếu có {"lam":"noi","nv":"bat-gioi"} thì nhân vật đó NHÁY MIỆNG khớp giọng cảnh.
  tieng     : [ {"am":"clash","tai":1.0,"g":0.4} ]  cue tiếng động (clash/whoosh/thud/am/splash)
  vao       : "mo" để hoà vào cảnh trước (dissolve); mo_dur: giây (mặc định 0.4)
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

import numpy as np
from PIL import Image, ImageDraw

import fx
import am
from dong_tac import DONG_TAC

SR = am.SR
GAP = 0.25                                    # khoảng lặng cuối mỗi câu
VOICE = {'dan': 'giahuy', 'bat': 'quangminh', 'tb': 'huuduc', 'ngo': 'tiendat'}


# ───────────────────────── NỀN bằng CODE (dự phòng) ─────────────────────────
def _bg_toi(MW, MH):
    im = Image.new('RGBA', (MW, MH), (21, 17, 24, 255))
    d = ImageDraw.Draw(im)
    for i in range(0, MH, 48):
        d.line([0, i, MW, i], fill=(26, 21, 29, 255), width=1)
    return im


def _bg_phang(MW, MH, top=(224, 196, 150), bot=(206, 184, 146)):
    im = Image.new('RGBA', (MW, MH))
    px = im.load()
    for y in range(MH):
        t = y / MH
        row = tuple(round(fx.lerp(top[i], bot[i], t)) for i in range(3)) + (255,)
        for x in range(MW):
            px[x, y] = row
    return im


def _bg_chien(MW, MH):
    """Chiến trường hoàng hôn — cel-shaded phẳng: trời dải màu, vầng dương sau núi, mây & núi bóng, đất đá."""
    im = Image.new('RGBA', (MW, MH), (27, 22, 48, 255))
    d = ImageDraw.Draw(im)
    hz = int(MH * 0.80)
    bands = [(0.00, (24, 19, 44)), (0.32, (58, 35, 82)), (0.54, (124, 56, 66)), (0.70, (198, 96, 50))]
    for i, (ty, col) in enumerate(bands):
        y0 = int(MH * ty)
        y1 = int(MH * bands[i + 1][0]) if i + 1 < len(bands) else hz
        d.rectangle([0, y0, MW, y1], fill=col + (255,))
    sr = int(MH * 0.17)
    d.ellipse([MW // 2 - sr, int(MH * 0.54) - sr, MW // 2 + sr, int(MH * 0.54) + sr], fill=(245, 182, 98, 255))
    for cx, cy, cw in [(int(MW * 0.15), int(MH * 0.20), 300), (int(MW * 0.83), int(MH * 0.15), 360), (int(MW * 0.33), int(MH * 0.10), 210)]:
        d.ellipse([cx - cw, cy - cw // 5, cx + cw, cy + cw // 5], fill=(30, 23, 52, 150))
    for poly in [[(0, hz), (int(MW * 0.22), int(MH * 0.52)), (int(MW * 0.44), hz)],
                 [(int(MW * 0.56), hz), (int(MW * 0.80), int(MH * 0.50)), (MW, hz)]]:
        d.polygon(poly, fill=(46, 34, 66, 255))
    for poly in [[(0, hz), (int(MW * 0.30), int(MH * 0.63)), (int(MW * 0.62), hz)],
                 [(int(MW * 0.50), hz), (int(MW * 0.82), int(MH * 0.60)), (MW, hz)]]:
        d.polygon(poly, fill=(25, 19, 38, 255))
    d.rectangle([0, hz, MW, MH], fill=(46, 35, 56, 255))
    d.line([0, hz, MW, hz], fill=(150, 120, 90), width=5)
    for rx0, rw in [(int(MW * 0.12), 95), (int(MW * 0.86), 125), (int(MW * 0.46), 70)]:
        ry = hz + int(MH * 0.06)
        d.ellipse([rx0 - rw, ry - rw // 2, rx0 + rw, ry + rw // 2], fill=(36, 28, 46, 255))
    return im


def _bg_thien(MW, MH):
    """Thiên Đình hoành tráng (theo mô tả) — cel-shaded phẳng: cổng Nam Thiên Môn, hệ cung điện mái vàng cột đỏ,
    tháp nhiều tầng, biển mây dày, sen & cây, tiên nữ bay, ánh vàng ấm từ trên."""
    im = Image.new('RGBA', (MW, MH), (90, 151, 200, 255))
    d = ImageDraw.Draw(im)
    hz = int(MH * 0.82)
    GOLD, GHI, RIDGE = (232, 184, 74), (242, 206, 110), (150, 104, 36)
    RED, REDD = (176, 58, 46), (138, 42, 34)
    STONE, STOND = (236, 232, 222), (205, 198, 182)

    for ty, col in [(0.00, (54, 104, 160)), (0.26, (82, 150, 196)), (0.52, (150, 198, 228))]:
        d.rectangle([0, int(MH * ty), MW, hz], fill=col + (255,))
    sun_cx, sun_cy, sr = MW // 2, int(MH * 0.23), int(MH * 0.12)
    for rr, al in [(int(sr * 1.8), 36), (int(sr * 1.35), 55)]:
        d.ellipse([sun_cx - rr, sun_cy - rr, sun_cx + rr, sun_cy + rr], fill=(250, 232, 172, al))
    d.ellipse([sun_cx - sr, sun_cy - sr, sun_cx + sr, sun_cy + sr], fill=(250, 226, 150, 255))
    for mx, mw, pk in [(0.22, 0.40, 0.66), (0.62, 0.46, 0.61), (0.92, 0.34, 0.68)]:
        cx0, w2 = int(MW * mx), int(MW * mw)
        d.polygon([(cx0 - w2, hz), (cx0, int(MH * pk)), (cx0 + w2, hz)], fill=(130, 158, 192, 255))

    def roof(x0, x1, yb, yt):
        x0, x1, yb, yt = int(x0), int(x1), int(yb), int(yt)
        ov, inn = int((x1 - x0) * 0.14), int((x1 - x0) * 0.16)
        d.polygon([(x0 - ov, yb), (x0 - ov - 10, yb - 16), (x0 + inn, yt),
                   (x1 - inn, yt), (x1 + ov + 10, yb - 16), (x1 + ov, yb)], fill=GOLD + (255,))
        d.polygon([(x0 + inn, yt), (x1 - inn, yt), (x1 - inn - 8, (yt + yb) // 2), (x0 + inn + 8, (yt + yb) // 2)], fill=GHI + (255,))
        d.line([(x0 - ov, yb), (x1 + ov, yb)], fill=RIDGE + (255,), width=5)

    def hall(cx, w, top, base):
        cx, w, top, base = int(cx), int(w), int(top), int(base)
        bt = top + (base - top) // 3
        d.rectangle([cx - w // 2, bt, cx + w // 2, base], fill=RED + (255,))
        for i in range(5):
            px = int(cx - w // 2 + (i + 0.5) * w / 5)
            d.rectangle([px - 6, bt, px + 6, base], fill=REDD + (255,))
        roof(cx - w // 2, cx + w // 2, bt + 6, top)

    tx = int(MW * 0.80)
    for wf, yb, yt in [(230, 0.60, 0.50), (176, 0.50, 0.42), (122, 0.42, 0.35)]:
        yb, yt = int(MH * yb), int(MH * yt)
        d.rectangle([tx - wf // 2 + 14, yt, tx + wf // 2 - 14, yb], fill=RED + (255,))
        roof(tx - wf // 2, tx + wf // 2, yt + 6, yt - 24)
    hall(MW * 0.20, 270, MH * 0.50, hz - 4)
    hall(MW * 0.50, 320, MH * 0.46, hz - 4)

    for i in range(-80, MW + 80, 150):
        d.ellipse([i - 80, hz - 56, i + 120, hz + 54], fill=(224, 236, 248, 235))
    for i in range(-120, MW + 120, 210):
        d.ellipse([i - 110, hz - 24, i + 150, hz + 86], fill=(244, 249, 254, 255))

    gx0, gx1, gb = int(MW * 0.02), int(MW * 0.26), hz + 24
    d.rectangle([gx0, int(MH * 0.52), gx1, gb], fill=RED + (255,))
    for px in [gx0 + 22, (gx0 + gx1) // 2 - 12, (gx0 + gx1) // 2 + 12, gx1 - 22]:
        d.rectangle([px - 9, int(MH * 0.52), px + 9, gb], fill=REDD + (255,))
    roof(gx0, gx1, int(MH * 0.52) + 6, int(MH * 0.40))
    roof(gx0 + 26, gx1 - 26, int(MH * 0.455) + 6, int(MH * 0.37))
    bcx, bw = (gx0 + gx1) // 2, int((gx1 - gx0) * 0.46)
    d.rectangle([bcx - bw // 2, int(MH * 0.475), bcx + bw // 2, int(MH * 0.515)], fill=(62, 30, 26, 255))
    d.rectangle([bcx - bw // 2 + 5, int(MH * 0.48), bcx + bw // 2 - 5, int(MH * 0.51)], outline=GOLD + (255,), width=3)
    for i in range(3):
        xh = bcx - bw // 4 + i * (bw // 4)
        d.line([xh, int(MH * 0.484), xh, int(MH * 0.506)], fill=GOLD + (255,), width=4)

    d.rectangle([0, hz, MW, MH], fill=STONE + (255,))
    d.line([0, hz, MW, hz], fill=STOND + (255,), width=4)
    ry = hz + int(MH * 0.016)
    d.line([0, ry, MW, ry], fill=STOND + (255,), width=5)
    for bx in range(40, MW, 72):
        d.rectangle([bx - 5, ry, bx + 5, ry + 26], fill=(222, 216, 202, 255))
    for s in range(3):
        yy = hz + int(MH * 0.08) + s * int(MH * 0.035)
        d.rectangle([int(MW * 0.32), yy, int(MW * 0.68), yy + int(MH * 0.03)], fill=(STOND if s % 2 else STONE) + (255,))

    def lotus(cx, cy):
        cx, cy = int(cx), int(cy)
        for dx in (-18, -9, 0, 9, 18):
            d.ellipse([cx + dx - 9, cy - 22, cx + dx + 9, cy + 4], fill=(240, 150, 186, 255))
        d.ellipse([cx - 9, cy - 6, cx + 9, cy + 10], fill=(248, 210, 120, 255))

    def tree(cx, cy):
        cx, cy = int(cx), int(cy)
        d.rectangle([cx - 7, cy, cx + 7, cy + 54], fill=(96, 64, 40, 255))
        d.ellipse([cx - 46, cy - 70, cx + 46, cy + 8], fill=(70, 140, 82, 255))
        d.ellipse([cx - 30, cy - 86, cx + 30, cy - 20], fill=(90, 160, 100, 255))

    tree(MW * 0.07, hz - 44)
    tree(MW * 0.94, hz - 34)
    for lx in (0.03, 0.10, 0.90, 0.97):
        lotus(MW * lx, hz + int(MH * 0.085))

    def tien(cx, cy, s):
        cx, cy = int(cx), int(cy)
        d.ellipse([cx - int(6 * s), cy - int(18 * s), cx + int(6 * s), cy + int(6 * s)], fill=(246, 234, 220, 255))
        d.ellipse([cx - int(5 * s), cy - int(28 * s), cx + int(5 * s), cy - int(18 * s)], fill=(238, 206, 176, 255))
        d.line([(cx + int(6 * s), cy - int(10 * s)), (cx + int(40 * s), cy - int(24 * s)), (cx + int(72 * s), cy - int(4 * s))],
               fill=(250, 216, 232, 230), width=max(2, int(5 * s)))

    tien(MW * 0.17, MH * 0.15, 1.3)
    tien(MW * 0.82, MH * 0.12, 1.0)

    glow = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([int(MW * 0.08), -int(MH * 0.32), int(MW * 0.92), int(MH * 0.5)], fill=(255, 226, 150, 16))
    im.alpha_composite(glow)
    return im


BG_CODE = {'toi': _bg_toi, 'phang': _bg_phang, 'chien': _bg_chien, 'thien': _bg_thien}

# cache nền ảnh (khỏi mở file mỗi khung)
_BGC = {}


def _bg_anh(path, MW, MH):
    key = (path, MW, MH)
    if key not in _BGC:
        p = path if os.path.isabs(path) else os.path.join(ROOT, path)
        _BGC[key] = fx.bg_image_cover(p, MW, MH)
    return _BGC[key]


class TT:
    """Trạng thái 1 khung — renderer dựng mới mỗi khung, động tác sửa lên nó."""
    def __init__(self, W, H, M, GY, CX):
        self.W, self.H, self.M, self.GY, self.CX = W, H, M, GY, CX
        self.nv = {}
        self.base = {}
        self.props = {}
        self.props_base = {}
        self.cam = {'shx': 0.0, 'shy': 0.0, 'zoom': 1.0}
        self.fx_truoc = []
        self.fx_sau = []
        self.sub = None


# ───────────────────────── ĐẠO CỤ (prop) ─────────────────────────
_PROP_SPR = {}


def _prop_sprite(name, spec):
    if name in _PROP_SPR:
        return _PROP_SPR[name]
    k = spec.get('kieu', 'tach')
    if k == 'tach':
        im = fx.tach_dao_cu(spec['ma'], spec.get('bc', 'quyet'), spec.get('mi', 'o'),
                            spec.get('khoa', 'vu_khi'), spec.get('h', 200))
    elif k == 'may':
        im = fx.ve_may(spec.get('w', 240))
    elif k == 'anh':
        p = spec['file'] if os.path.isabs(spec['file']) else os.path.join(ROOT, spec['file'])
        im = Image.open(p).convert('RGBA')
        if spec.get('h'):
            s = spec['h'] / im.height
            im = im.resize((max(1, round(im.width * s)), spec['h']), Image.LANCZOS)
    else:
        im = Image.new('RGBA', (10, 10), (0, 0, 0, 0))
    if spec.get('flip'):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    _PROP_SPR[name] = im
    return im


def _dat_prop(canvas, spr, x, y, scale=1.0, ang=0.0, alpha=255):
    im = spr
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if ang:
        im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        al = im.split()[3].point(lambda v: int(v * alpha / 255))
        im = im.copy()
        im.putalpha(al)
    canvas.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


# ───────────────────────── GIỌNG ─────────────────────────
def gen_voices(scenes, work):
    """Tạo giọng từng cảnh có 'loi' (ZeroTTS), cache theo nội dung. Trả list[np.array|None]."""
    items = [(c.get('loi'), c.get('nguoi', 'dan')) for c in scenes]
    sig = hashlib.md5('|'.join('%s#%s' % (t or '', w) for t, w in items).encode('utf-8')).hexdigest()
    cache = os.path.join(work, 'voices.npz')
    if os.path.exists(cache):
        try:
            z = np.load(cache, allow_pickle=True)
            if z['sig'].item() == sig:
                print('  (giọng lấy từ cache)')
                return [None if z['n%d' % i].item() else z['a%d' % i].astype(np.float32) for i in range(len(items))]
        except Exception as e:
            print('  (cache giọng hỏng, tạo lại:', e, ')')
    import scipy.signal as S
    from zerotts import ZeroTTS, normalize_vi_text
    tts = ZeroTTS.from_pretrained('zeroweight-ai/ZeroTTS')
    sr = tts.sample_rate
    outs = []
    for i, (text, who) in enumerate(items):
        if not text:
            outs.append(None)
            continue
        best = None
        for k in range(2):
            np.random.seed(11 + k)
            a = tts.synthesize(normalize_vi_text(text), voice=VOICE.get(who, 'giahuy'), cfg_scale=1.0).reshape(-1).astype(np.float32)
            idx = np.where(np.abs(a) > 0.012)[0]
            if idx.size:
                a = a[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.05 * sr)]
            if best is None or a.size > best.size:
                best = a
        a44 = S.resample_poly(best, SR, sr).astype(np.float32)
        outs.append(a44)
        print('  câu %d [%s] %.2fs' % (i + 1, who, a44.size / SR))
    try:
        d = {'sig': sig}
        for i, a in enumerate(outs):
            d['n%d' % i] = (a is None)
            d['a%d' % i] = np.zeros(1, np.float32) if a is None else a
        np.savez(cache, **d)
    except Exception as e:
        print('  (không lưu được cache giọng:', e, ')')
    return outs


def mouths_for(v, fps):
    hop = SR // fps
    rms = np.array([np.sqrt(np.mean(v[k:k + hop] ** 2)) for k in range(0, v.size, hop)])
    rms = rms / (rms.max() or 1)
    out = []
    for a in rms:
        out.append('mim' if a < 0.12 else 'o' if a < 0.34 else 'noi' if a < 0.6 else 'cuoi_mo')
    return out


# ───────────────────────── NỀN/CAMERA 1 KHUNG ─────────────────────────
def _nen_khung(nen, MW, MH, s, dur):
    if nen.get('kieu') == 'anh':
        base = _bg_anh(nen['file'], MW, MH).copy()
    else:
        base = BG_CODE.get(nen.get('ten', 'phang'), _bg_phang)(MW, MH)
    shx = shy = 0.0
    zoom = 1.0
    if nen.get('cam') == 'kenburns':
        t = fx.sm(s / dur) if dur else 0.0
        zoom = fx.lerp(1.0, nen.get('zoom', 1.08), t)
        shx = fx.lerp(0, nen.get('panx', 0), t)
        shy = fx.lerp(0, nen.get('pany', -14), t)
    return base, shx, shy, zoom


def render(timeline, outpath, work, chi_canh=None, giong=True):
    tl = timeline
    W, H = tl.get('khung', [720, 1280])
    FPS = tl.get('fps', 24)
    M = tl.get('le', 90)
    MW, MH = W + 2 * M, H + 2 * M
    GY = int(MH * tl.get('dat', 0.80))
    CX = M + W / 2

    fx.set_work(os.path.join(work, '_spr'))
    os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.dirname(outpath), exist_ok=True)
    import glob
    for old in glob.glob(os.path.join(work, 'f_*.png')):
        try:
            os.remove(old)
        except OSError:
            pass

    canhs = tl['canh']
    if chi_canh is not None:
        canhs = [canhs[chi_canh]]

    # giọng + thời lượng theo giọng
    voices = [None] * len(canhs)
    if giong:
        print('• Tạo giọng ZeroTTS…')
        try:
            voices = gen_voices(canhs, work)
        except Exception as e:
            print('  (!) Không tạo được giọng (%s) — render câm.' % e)
            giong = False

    durs = []
    for c, v in zip(canhs, voices):
        base = c['dur']
        durs.append(max(base, v.size / SR + GAP) if v is not None else base)
    nfrs = [int(round(d * FPS)) for d in durs]
    starts_f = [sum(nfrs[:i]) for i in range(len(nfrs))]
    total_f = sum(nfrs)
    total_s = total_f / FPS
    print('• Tổng: %.1fs · %d khung @ %dfps' % (total_s, total_f, FPS))

    gi = 0
    prev_last = None

    for ci, canh in enumerate(canhs):
        dur = durs[ci]
        nfr = nfrs[ci]
        nen = canh.get('nen', {'kieu': 'code', 'ten': 'phang'})
        v = voices[ci]

        base = {}
        for ma, cfg in canh.get('nhan_vat', {}).items():
            h = cfg.get('h', 200)
            drop = tuple(cfg.get('drop', ()))
            anh = cfg.get('anh')                          # nhân vật = ẢNH NGOÀI (không Bộ Bút)
            if anh:
                fx.sprite_anh(anh, h)
            else:
                fx.sprite(ma, cfg.get('bc', 'quyet'), cfg.get('mi', 'mim'), h, drop=drop)
            base[ma] = {'x': M + cfg.get('x', 0.5) * W, 'feet': GY + cfg.get('dy', 4), 'h': h,
                        'scale': cfg.get('scale', 1.0), 'flip': cfg.get('flip', False),
                        'bc': cfg.get('bc', 'quyet'), 'mi': cfg.get('mi', 'mim'), 'ma': ma,
                        'drop': drop, 'anh': anh, 'mieng_anh': cfg.get('mieng_anh')}

        # đạo cụ rời (prop)
        prop_base = {}
        prop_spr = {}
        prop_scale = {}
        for name, spec in canh.get('dao_cu', {}).items():
            prop_spr[name] = _prop_sprite(name, spec)
            prop_scale[name] = spec.get('scale', 1.0)
            prop_base[name] = {'x': M + spec.get('x', 0.5) * W, 'y': M + spec.get('y', 0.5) * H,
                               'scale': spec.get('scale', 1.0), 'ang': spec.get('ang', 0.0), 'alpha': 255,
                               'theo': spec.get('theo'), 'lech': spec.get('lech', [0, 0]),
                               'truoc': spec.get('truoc', False), 'show': True}

        # ai nháy miệng (có động tác 'noi')
        noi_nv = None
        for act in canh.get('dong_tac', []):
            if act['lam'] == 'noi':
                nv = act.get('nv')
                noi_nv = nv[0] if isinstance(nv, (list, tuple)) else nv
                break
        mseq = mouths_for(v, FPS) if (noi_nv and v is not None) else None

        vao = canh.get('vao')
        mo_fr = int(canh.get('mo_dur', 0.4) * FPS) if vao == 'mo' else 0

        for f in range(nfr):
            s = f / FPS
            st = TT(W, H, M, GY, CX)
            st.base = base
            st.sub = canh.get('loi')
            for ma, b in base.items():
                st.nv[ma] = {**b, 'ang': 0.0, 'alpha': 255, 'show': True, 'clones': []}
            st.props = {name: dict(pb) for name, pb in prop_base.items()}
            st.props_base = prop_scale

            for act in canh.get('dong_tac', []):
                tai = act.get('tai', 0.0)
                adur = act.get('dur', dur - tai)
                if tai - 1e-6 <= s <= tai + adur + 1e-6:
                    fn = DONG_TAC.get(act['lam'])
                    if fn:
                        fn(st, s - tai, adur, act)

            # gắn đạo cụ vào tay nhân vật (prop nào còn 'theo')
            for name, pr in st.props.items():
                tgt = pr.get('theo')
                if tgt and tgt in st.nv:
                    nv = st.nv[tgt]
                    sign = -1 if nv['flip'] else 1
                    dx, dy = pr.get('lech', [0, 0])
                    pr['x'] = nv['x'] + dx * sign
                    pr['y'] = nv['feet'] - nv['h'] * 0.5 + dy

            # lip-sync: ghi đè miệng người nói
            if mseq and noi_nv in st.nv:
                st.nv[noi_nv]['mi'] = mseq[min(len(mseq) - 1, f)] if s < v.size / SR else 'mim'

            bg, bshx, bshy, bzoom = _nen_khung(nen, MW, MH, s, dur)
            fr = bg
            st.cam['zoom'] = max(st.cam['zoom'], bzoom)
            st.cam['shx'] += bshx
            st.cam['shy'] += bshy

            for fn in st.fx_truoc:
                fn(fr)
            for name, pr in st.props.items():               # prop sau lưng (mây)
                if pr['truoc'] and pr['show']:
                    _dat_prop(fr, prop_spr[name], pr['x'], pr['y'], pr['scale'], pr['ang'], pr['alpha'])
            for ma, n in st.nv.items():
                if n.get('anh'):
                    mc = n.get('mieng_anh')
                    if mc:
                        spr = fx.sprite_anh_mieng(n['anh'], n['h'], n['mi'],
                                                  mc.get('x', 0.5), mc.get('y', 0.52), mc.get('w', 0.115))
                    else:
                        spr = fx.sprite_anh(n['anh'], n['h'])
                else:
                    spr = fx.sprite(ma, n['bc'], n['mi'], n['h'], drop=n.get('drop', ()))
                if n['show']:
                    fx.shadow(fr, n['x'], GY, int(60 * n['scale']), 90 if n['alpha'] >= 255 else 60)
                    sm = n.get('smear', 0.0)
                    if sm > 0.04:                                 # SMEAR: vài bản mờ lệch góc → cú vung nhoè tốc độ
                        for da, al in ((-30, 95), (30, 95), (-15, 130), (15, 130)):
                            fx.place(fr, spr, n['x'], n['feet'], ang=n['ang'] + da * sm,
                                     scale=n['scale'], alpha=int(al * sm), flip=n['flip'])
                    fx.place(fr, spr, n['x'], n['feet'], ang=n['ang'], scale=n['scale'], alpha=n['alpha'], flip=n['flip'])
                for cxc, sc, al, cb in n['clones']:
                    fx.shadow(fr, cxc, GY, int(54 * sc), int(al * 0.35))
                    fx.place(fr, spr, cxc, GY + 4 + cb, scale=sc, alpha=al, flip=n['flip'])
            for name, pr in st.props.items():               # prop trước (cào trên tay)
                if not pr['truoc'] and pr['show']:
                    _dat_prop(fr, prop_spr[name], pr['x'], pr['y'], pr['scale'], pr['ang'], pr['alpha'])
            for fn in st.fx_sau:
                fn(fr)

            cam = fx.camera(fr, W, H, M, st.cam['shx'], st.cam['shy'], st.cam['zoom'])
            fx.caption(cam, st.sub, W, H)
            if vao == 'mo' and prev_last is not None and f < mo_fr:
                cam = fx.crossfade(prev_last, cam, (f + 1) / (mo_fr + 1))
            cam.save(os.path.join(work, 'f_%05d.png' % gi))
            gi += 1
            if f == nfr - 1:
                prev_last = cam
        print('  cảnh %d/%d xong (%d khung, %.1fs)' % (ci + 1, len(canhs), nfr, dur))

    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    silent = os.path.join(work, 'silent.mp4')
    subprocess.run([ff, '-y', '-framerate', str(FPS), '-i', os.path.join(work, 'f_%05d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', silent],
                   check=True, capture_output=True)

    if giong and any(v is not None for v in voices):
        print('• Tổng hợp tiếng + mux…')
        buf = np.zeros(int(total_s * SR) + SR, np.float32)
        if tl.get('nhac', True):
            am.nhac_nen(buf, total_s)
        for ci, canh in enumerate(canhs):
            st_s = starts_f[ci] / FPS
            for cue in canh.get('tieng', []):
                fn = am.CUE.get(cue.get('am'))
                if fn:
                    am.put(buf, st_s + cue.get('tai', 0.0), fn(), g=cue.get('g', 1.0))
            v = voices[ci]
            if v is not None:
                i0 = int((st_s + 0.08) * SR)
                i1 = min(len(buf), i0 + v.size)
                buf[i0:i1] *= 0.45                       # ducking nền dưới giọng
                am.put(buf, st_s + 0.08, v, g=0.98)
        buf = am.chuan_hoa(buf)
        import soundfile as sf
        wav = os.path.join(work, 'tieng.wav')
        sf.write(wav, buf, SR)
        subprocess.run([ff, '-y', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac',
                        '-b:a', '160k', '-shortest', outpath], check=True, capture_output=True)
    else:
        os.replace(silent, outpath)

    print('XONG:', outpath, '(%d khung · %.1fs)' % (total_f, total_s))
    return outpath


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('timeline')
    ap.add_argument('--ra')
    ap.add_argument('--canh', type=int, default=None)
    ap.add_argument('--im-lang', action='store_true', help='render không giọng (nhanh)')
    a = ap.parse_args()
    with open(a.timeline, encoding='utf-8') as fp:
        tl = json.load(fp)
    ten = tl.get('ten', os.path.splitext(os.path.basename(a.timeline))[0])
    out = a.ra or os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'long', ten + '.mp4')
    work = os.path.join(ROOT, 'build', 'dung', ten)
    render(tl, out, work, chi_canh=a.canh, giong=not a.im_lang)
