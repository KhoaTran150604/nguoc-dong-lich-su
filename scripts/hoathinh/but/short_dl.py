# -*- coding: utf-8 -*-
"""ENGINE dựng Short Tây Du theo DỮ LIỆU (khai báo ở shorts_tay_du.py). Dọc 720x1280 @24fps.

Tái dùng helper short02/short03 (sprite, nền, pop_text, halo_flat, vong_sang, walk_tf, giọng VieNeu+ZeroTTS…).
Âm: nhạc nền bản F (nhac_tay_du.ban_f) ducking dưới giọng; CHỈ thud trầm + tone ngân — KHÔNG whoosh, KHÔNG clash.

Chạy (từ gốc repo):
  PYTHONUTF8=1 HF_HUB_DISABLE_XET=1 python scripts/hoathinh/but/short_dl.py 4 5 6     # render đủ
  GIONG=1 …  short_dl.py 4 5 6 7 8     # chỉ tạo giọng (cache)
  CHI_SHOT=1 … short_dl.py 4           # 1 khung/shot → ghép 1 ảnh xem build/thu-hoathinh/short04/xem.jpg
Ra: du-an/tay-du-ky/output/short/short0X-full.mp4
"""
import os, sys, math, random, hashlib, subprocess
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np
from PIL import Image, ImageDraw
import soundfile as sf
import scipy.signal as SG
import short02 as B
from short02 import (W, H, FPS, SR, ROOT, OUTDIR, font, F_TITLE, F_BIG, F_LAB, KEM, sprite, silhouette,
                     paste_mid, soft_shadow, bg_duongxa, bg_toi, bg_thientinh, bg_nuoc, bg_cung, halo_flat, badge,
                     pop_text, chip, ken, shake, walk_tf, thud, tone, put, mouths_for, bubbles)
from short03 import vong_sang, trim
import shorts_tay_du as D

NEN = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'background', 'chot')
B.WORK = os.path.join(ROOT, 'build', 'thu-hoathinh', 'short-dl')
os.makedirs(B.WORK, exist_ok=True)
VANG = (255, 226, 120)
INK = (40, 30, 30, 255)

# ═════════════════════════ NỀN ═════════════════════════
_bgc = {}

def _lib(nn):
    if nn not in _bgc:
        f = [x for x in sorted(os.listdir(NEN)) if x.startswith(nn + '-')][0]
        im = Image.open(os.path.join(NEN, f)).convert('RGBA')
        s = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x = (im.width - W) // 2; y = (im.height - H) // 2
        _bgc[nn] = im.crop((x, y, x + W, y + H))
    return _bgc[nn].copy()

def bg_luusa(off=0.0):
    """Sông Lưu Sa: trời vàng nhạt, đồi cát, dòng nước đục vàng xám có sóng ngang (flat)."""
    im = Image.new('RGBA', (W, H), (246, 222, 170, 255)); d = ImageDraw.Draw(im)
    d.ellipse([W * 0.10, H * 0.08, W * 0.30, H * 0.19], fill=(252, 238, 200, 255))
    for j, (cy, col) in enumerate([(H * 0.36, (222, 186, 126)), (H * 0.40, (204, 164, 104))]):
        ox = (off * (0.2 + 0.2 * j)) % 360
        for hx in range(-360, W + 360, 360):
            d.ellipse([hx - ox, cy - 60, hx - ox + 380, cy + 80], fill=col + (255,), outline=(150, 112, 70, 255), width=4)
    gy = int(H * 0.46)
    d.rectangle([0, gy, W, H], fill=(150, 136, 104, 255))
    d.line([0, gy, W, gy], fill=(96, 84, 62, 255), width=5)
    ox = off % 160
    for k, yy in enumerate(range(gy + 40, H, 70)):
        tt = (yy - gy) / (H - gy)
        for xx in range(-160, W + 160, 160):
            x0 = xx + ox * (1 if k % 2 else -1) * (0.5 + tt)
            d.arc([x0, yy, x0 + 90 + 60 * tt, yy + 26], 200, 340, fill=(116, 104, 80, 255), width=int(3 + 4 * tt))
    return im

def bg_thuycung(off=0.0):
    """Thuỷ cung: nền dưới nước (thư viện 08) + cột đỏ đầu vàng + san hô — flat."""
    im = _lib('08'); d = ImageDraw.Draw(im)
    for cx in (W * 0.12, W * 0.88):
        d.rectangle([cx - 30, 0, cx + 30, H * 0.86], fill=(176, 58, 48, 255), outline=(90, 30, 26, 255), width=5)
        d.rectangle([cx - 40, H * 0.10, cx + 40, H * 0.14], fill=(226, 178, 70, 255), outline=(90, 30, 26, 255), width=4)
    d.rectangle([0, 0, W, H * 0.06], fill=(150, 48, 40, 255))
    d.rectangle([0, H * 0.06, W, H * 0.085], fill=(226, 178, 70, 255))
    for i, (cx, col) in enumerate([(W * 0.26, (232, 110, 96)), (W * 0.74, (240, 150, 120))]):
        for a in (-30, 0, 30):
            r = math.radians(a - 90)
            d.line([cx, H * 0.86, cx + math.cos(r) * 90, H * 0.86 + math.sin(r) * 130], fill=col + (255,), width=16)
    return im

def make_bg(nen, off):
    if nen.startswith('lib:'):
        return _lib(nen[4:])
    if nen in ('luusa', 'thuycung') and not off:
        key = 'code:' + nen
        if key not in _bgc:
            _bgc[key] = {'luusa': bg_luusa, 'thuycung': bg_thuycung}[nen](0)
        return _bgc[key].copy()
    return {'duongxa': bg_duongxa, 'thientinh': bg_thientinh, 'nuoc': bg_nuoc, 'cung': bg_cung,
            'luusa': bg_luusa, 'thuycung': bg_thuycung, 'toi': lambda o: bg_toi()}[nen](off)

# ═════════════════════════ ĐẠO CỤ (flat, viền đều) ═════════════════════════
def _sk(d, x, y, s, a=255):
    """1 đầu lâu nhỏ."""
    d.ellipse([x - s, y - s, x + s, y + s * 0.9], fill=(246, 240, 226, a), outline=INK[:3] + (a,), width=max(2, int(s * 0.14)))
    d.rounded_rectangle([x - s * 0.55, y + s * 0.5, x + s * 0.55, y + s * 1.15], radius=int(s * 0.2), fill=(246, 240, 226, a),
                        outline=INK[:3] + (a,), width=max(2, int(s * 0.12)))
    for ex in (-0.38, 0.38):
        d.ellipse([x + ex * s - s * 0.24, y - s * 0.05, x + ex * s + s * 0.24, y + s * 0.42], fill=(40, 30, 36, a))
    d.polygon([(x, y + s * 0.45), (x - s * 0.1, y + s * 0.62), (x + s * 0.1, y + s * 0.62)], fill=(40, 30, 36, a))

def p_dau_lau(bg, t, x=0.5, y=0.5, r=250, n=9, **_):
    d = ImageDraw.Draw(bg, 'RGBA')
    cx, cy = W * x, H * y
    d.ellipse([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], outline=(120, 86, 60, 200), width=6)
    for i in range(n):
        a = 2 * math.pi * i / n + t * 0.8
        _sk(d, cx + math.cos(a) * r, cy + math.sin(a) * r * 0.5, 30 + 8 * math.sin(a))

def p_chen_vo(bg, t, x=0.6, y=0.6, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx, cy = W * x, H * y
    k = min(1, t * 2)
    for i, (dx, dy, rot) in enumerate([(-1, -0.6, 20), (1, -0.8, -30), (-0.4, 1, 50), (0.9, 0.5, 80), (0, -1, 10)]):
        px, py = cx + dx * 80 * k, cy + dy * 60 * k + 120 * k * k
        pts = [(px + 26 * math.cos(math.radians(rot + a)), py + 20 * math.sin(math.radians(rot + a))) for a in (0, 120, 250)]
        d.polygon(pts, fill=(150, 214, 214, 230), outline=(40, 90, 96, 255))

def p_phi_kiem(bg, t, x=0.62, y=0.55, **_):
    d = ImageDraw.Draw(bg, 'RGBA')
    k = min(1, t * 2.2)
    tx, ty = W * x, H * y
    sx, sy = tx + 260 * (1 - k), ty - 520 * (1 - k)
    ang = math.atan2(ty - sy + 1e-3, tx - sx - 260 * 0.0 - 0.5) if k < 1 else math.atan2(520, -260)
    ux, uy = -260 / 580, 520 / 580
    nx, ny = -uy, ux
    tip = (sx, sy); L = 200
    base = (sx - ux * L, sy - uy * L)
    d.polygon([tip, (base[0] + nx * 14, base[1] + ny * 14), (base[0] - nx * 14, base[1] - ny * 14)], fill=(220, 228, 236, 255), outline=INK)
    d.line([base[0] + nx * 36, base[1] + ny * 36, base[0] - nx * 36, base[1] - ny * 36], fill=(226, 178, 70, 255), width=12)
    d.line([base, (base[0] - ux * 60, base[1] - uy * 60)], fill=(120, 70, 40, 255), width=14)
    for j in range(3):
        d.line([sx - ux * (240 + j * 50) + nx * (j - 1) * 30, sy - uy * (240 + j * 50) + ny * (j - 1) * 30,
                sx - ux * (330 + j * 50) + nx * (j - 1) * 30, sy - uy * (330 + j * 50) + ny * (j - 1) * 30], fill=(255, 255, 255, 170), width=5)

def p_long_ngong(bg, t, x=0.5, y=0.45, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx = W * x + 30 * math.sin(t * 6); cy = H * y + 220 * t
    d.ellipse([cx - 18, cy - 60, cx + 18, cy + 60], fill=(255, 255, 255, int(255 * (1 - t * 0.7))), outline=(90, 80, 70, 255), width=3)
    d.line([cx, cy - 60, cx, cy + 75], fill=(90, 80, 70, 255), width=3)
    for k in range(3):
        rr = 40 + 50 * ((t * 2 + k / 3) % 1)
        d.ellipse([W * x - rr, H * 0.62 - rr * 0.25, W * x + rr, H * 0.62 + rr * 0.25], outline=(220, 210, 180, 160), width=3)

def _ho_lo(d, cx, cy, s):
    d.ellipse([cx - s * 0.7, cy - s * 0.2, cx + s * 0.7, cy + s * 1.1], fill=(226, 178, 70, 255), outline=INK, width=5)
    d.ellipse([cx - s * 0.45, cy - s * 0.95, cx + s * 0.45, cy - s * 0.05], fill=(226, 178, 70, 255), outline=INK, width=5)
    d.rectangle([cx - s * 0.12, cy - s * 1.2, cx + s * 0.12, cy - s * 0.9], fill=(120, 80, 40, 255), outline=INK, width=4)
    d.line([cx - s * 0.5, cy - s * 0.12, cx + s * 0.5, cy - s * 0.12], fill=(200, 60, 50, 255), width=8)

def p_be_dau_lau(bg, t, x=0.5, y=0.7, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx, cy = W * x, H * y + 8 * math.sin(t * 6)
    d.ellipse([cx - 300, cy - 70, cx + 300, cy + 90], fill=(110, 96, 72, 255), outline=INK, width=5)
    for i in range(3):
        for j in range(3):
            if i == 1 and j == 1:
                continue
            _sk(d, cx + (j - 1) * 170, cy - 30 + (i - 1) * 50, 30)
    _ho_lo(d, cx, cy - 50, 60)

def p_halo(bg, t, x=0.5, y=0.4, r=140, **_):
    halo_flat(bg, int(W * x), int(H * y), int(r), t)

def _rong_pts(cx, cy, s, t, n=16):
    return [(cx + (-260 + 520 * i / (n - 1)) * s, cy + 70 * s * math.sin(i * 0.75 - t * 5)) for i in range(n)]

def p_rong(bg, t, x=0.5, y=0.5, s=1.0, bong=False, buon=False, ha_mieng=False, mo=None, **_):
    """Rồng trắng flat: thân chuỗi khúc tròn, bờm lục, đầu có sừng + râu. bong=True: bóng mờ lam phía sau."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = _rong_pts(W * x, H * y, s, t)
    body, line, mane = ((190, 214, 236), (190, 214, 236), (190, 214, 236)) if bong else ((246, 248, 250), (40, 40, 52), (98, 196, 184))
    for i, (px, py) in enumerate(pts):
        r = (34 - i * 1.2) * s
        d.polygon([(px - r * 0.4, py - r * 0.8), (px, py - r * 1.7), (px + r * 0.4, py - r * 0.8)], fill=mane + (255,), outline=line + (255,))
    for i, (px, py) in enumerate(pts[::-1]):
        r = (34 - (len(pts) - 1 - i) * 1.2) * s
        d.ellipse([px - r, py - r, px + r, py + r], fill=body + (255,), outline=line + (255,), width=4)
    hx, hy = pts[0]; hy += (30 * s if buon else 0)
    hs = 62 * s
    for sg in (-1, 1):                                               # sừng
        d.line([hx + 10 * s, hy - hs * 0.5, hx + 40 * s + sg * 14 * s, hy - hs * 1.5], fill=(226, 178, 70, 255) if not bong else body + (255,), width=int(12 * s))
    d.ellipse([hx - hs * 1.2, hy - hs * 0.7, hx + hs * 0.6, hy + hs * 0.7], fill=body + (255,), outline=line + (255,), width=5)
    mo_m = 0.5 if ha_mieng else 0.18
    d.polygon([(hx - hs * 0.9, hy - hs * 0.2), (hx - hs * 2.0, hy - hs * 0.05), (hx - hs * 2.0, hy + hs * mo_m), (hx - hs * 0.9, hy + hs * 0.3)],
              fill=body + (255,), outline=line + (255,))
    if ha_mieng:
        d.polygon([(hx - hs * 0.95, hy + hs * 0.0), (hx - hs * 1.95, hy + hs * 0.08), (hx - hs * 1.95, hy + hs * 0.4)], fill=(150, 40, 50, 255))
    if not bong:
        d.ellipse([hx - hs * 0.55, hy - hs * 0.35, hx - hs * 0.2, hy], fill=(30, 26, 30, 255))
        for sg in (-1, 1):                                           # râu rồng
            d.line([(hx - hs * 1.6, hy), (hx - hs * 2.2, hy + sg * hs * 0.6 + 20 * math.sin(t * 8)), (hx - hs * 2.6, hy + sg * hs * 0.3)],
                   fill=(226, 178, 70, 255), width=int(7 * s), joint='curve')
    a = 0.55 if bong else 1.0
    if mo is not None:
        a *= max(0.0, 1 - (t - mo) / 0.2) if t > mo else 1.0
    if a < 1:
        lay.putalpha(lay.split()[-1].point(lambda p: int(p * a)))
    bg.alpha_composite(lay)

def p_minh_chau(bg, t, x=0.5, y=0.3, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx, cy = W * x, H * y
    for i in range(9):
        a = 2 * math.pi * i / 9
        h = 70 + 20 * math.sin(t * 14 + i)
        d.polygon([(cx + math.cos(a - 0.25) * 70, cy + math.sin(a - 0.25) * 70), (cx + math.cos(a) * (70 + h), cy + math.sin(a) * (70 + h)),
                   (cx + math.cos(a + 0.25) * 70, cy + math.sin(a + 0.25) * 70)], fill=(240, 120, 50, 255), outline=(150, 50, 30, 255))
    d.ellipse([cx - 72, cy - 72, cx + 72, cy + 72], fill=(250, 240, 210, 255), outline=(150, 110, 60, 255), width=6)
    d.ellipse([cx - 40, cy - 48, cx - 10, cy - 18], fill=(255, 255, 255, 255))

def p_kiem_mua(bg, t, x=0.5, y=0.5, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx, cy = W * x, H * y
    for k in range(2):
        a = t * 9 + k * math.pi
        ex, ey = cx + math.cos(a) * 230, cy + math.sin(a) * 120
        d.arc([cx - 230, cy - 120, cx + 230, cy + 120], math.degrees(a) - 50, math.degrees(a), fill=(255, 255, 255, 180), width=8)
        d.line([ex, ey, ex + math.cos(a + 1.6) * 110, ey + math.sin(a + 1.6) * 110], fill=(220, 228, 236, 255), width=10)

def p_cot_rong(bg, t, x=0.5, **_):
    """Cột trụ đỏ + rồng trắng cuộn xoắn: nửa sau thân vẽ trước cột, nửa trước vẽ sau cột; đầu rồng trên đỉnh."""
    d = ImageDraw.Draw(bg, 'RGBA'); cx = W * x
    halo_flat(bg, int(cx), int(H * 0.20), 70, t)
    n = 70; segs = []
    for i in range(n):
        yy = H * 0.82 - i * (H * 0.56 / n)
        ph = i * 0.30 + t * 1.5
        segs.append((cx + 105 * math.sin(ph), yy, math.cos(ph) > 0, 30 - i * 0.18))
    def ve(front):
        for xx, yy, f, r in segs:
            if f == front:
                d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(246, 248, 250, 255), outline=(40, 40, 52, 255), width=3)
                d.polygon([(xx - 6, yy - r + 2), (xx, yy - r - 14), (xx + 6, yy - r + 2)], fill=(98, 196, 184, 255))
    ve(False)
    d.rectangle([cx - 70, H * 0.12, cx + 70, H * 0.88], fill=(186, 62, 50, 255), outline=INK, width=6)
    d.rectangle([cx - 90, H * 0.10, cx + 90, H * 0.15], fill=(226, 178, 70, 255), outline=INK, width=5)
    ve(True)
    hx, hy = segs[-1][0], segs[-1][1] - 30
    hs = 46
    d.ellipse([hx - hs, hy - hs * 0.7, hx + hs, hy + hs * 0.7], fill=(246, 248, 250, 255), outline=INK, width=5)
    d.polygon([(hx - hs * 0.6, hy - hs * 0.1), (hx - hs * 1.7, hy), (hx - hs * 1.7, hy + hs * 0.4), (hx - hs * 0.6, hy + hs * 0.5)],
              fill=(246, 248, 250, 255), outline=INK)
    d.ellipse([hx - hs * 0.4, hy - hs * 0.3, hx - hs * 0.1, hy], fill=(30, 26, 30, 255))
    for sg in (-1, 1):
        d.line([hx, hy - hs * 0.5, hx + 20 + sg * 14, hy - hs * 1.5], fill=(226, 178, 70, 255), width=10)

def p_bot(bg, t, **_):
    bubbles(bg, t)

def p_cot_vang(bg, t, x=0.5, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx = W * x
    w = 60
    d.rectangle([cx - w, -10, cx + w, H * 0.92], fill=(232, 180, 64, 255), outline=INK, width=6)
    for yy in (H * 0.10, H * 0.84):
        d.rectangle([cx - w - 6, yy - 30, cx + w + 6, yy + 30], fill=(196, 140, 40, 255), outline=INK, width=5)
    d.rectangle([cx - w + 14, 0, cx - w + 30, H * 0.9], fill=(250, 214, 120, 255))

def p_ba_mon(bg, t, y=0.32, **_):
    d = ImageDraw.Draw(bg, 'RGBA')
    labs = ['giày Bộ Vân', 'giáp Hoàng Kim', 'mũ Phượng Sí']
    for i, lab in enumerate(labs):
        if t < 0.08 + i * 0.25:
            continue
        cx, cy = W * (0.2 + 0.3 * i), H * y
        d.rounded_rectangle([cx - 95, cy - 95, cx + 95, cy + 125], radius=20, fill=(255, 240, 205, 240), outline=INK, width=5)
        g = (226, 178, 70, 255)
        if i == 0:
            d.polygon([(cx - 30, cy - 60), (cx + 10, cy - 60), (cx + 10, cy + 20), (cx + 60, cy + 30), (cx + 60, cy + 55), (cx - 40, cy + 55)], fill=(80, 140, 200, 255), outline=INK)
        elif i == 1:
            d.polygon([(cx - 55, cy - 60), (cx + 55, cy - 60), (cx + 45, cy + 55), (cx - 45, cy + 55)], fill=g, outline=INK)
            for yy in range(-40, 50, 22):
                d.arc([cx - 45, cy + yy - 10, cx + 45, cy + yy + 14], 0, 180, fill=(150, 100, 30, 255), width=3)
        else:
            d.polygon([(cx - 50, cy + 50), (cx - 50, cy - 10), (cx, cy - 50), (cx + 50, cy - 10), (cx + 50, cy + 50)], fill=g, outline=INK)
            for sg in (-1, 1):
                d.polygon([(cx + sg * 50, cy), (cx + sg * 85, cy - 55), (cx + sg * 60, cy + 20)], fill=(200, 60, 50, 255), outline=INK)
        tw = d.textlength(lab, font=B.F_SMALL)
        d.text((cx - tw / 2, cy + 78), lab, font=B.F_SMALL, fill=(60, 40, 30))

def p_so(bg, t, x=0.78, y=0.6, chu=None, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx, cy = W * x, H * y
    k = min(1, t * 2.5); hh = 170 * k
    d.rectangle([cx - 70, cy - hh, cx + 70, cy + hh], fill=(250, 238, 206, 255), outline=INK, width=5)
    for yy in (cy - hh, cy + hh):
        d.rounded_rectangle([cx - 86, yy - 14, cx + 86, yy + 14], radius=10, fill=(150, 60, 46, 255), outline=INK, width=4)
    if chu and k > 0.9:
        f = font(26)
        for i, ch in enumerate(chu.split()):
            tw = d.textlength(ch, font=f); d.text((cx - tw / 2, cy - 50 + i * 40), ch, font=f, fill=(150, 40, 36))
    else:
        for i in range(4):
            d.line([cx - 40 + i * 26, cy - hh + 30, cx - 40 + i * 26, cy + hh - 30], fill=(90, 70, 60, 200), width=4)

def p_mua(bg, t, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); random.seed(3)
    for _ in range(70):
        x0 = random.randint(-100, W); y0 = (random.randint(0, H) + t * 1400) % (H + 100) - 100
        d.line([x0, y0, x0 + 18, y0 + 50], fill=(220, 236, 250, 170), width=4)

def p_chem(bg, t, **_):
    if t < 0.35 or t > 0.75:
        return
    d = ImageDraw.Draw(bg, 'RGBA'); k = (t - 0.35) / 0.4
    a0 = -150 + 120 * k
    d.pieslice([W * 0.5 - 520, H * 0.5 - 520, W * 0.5 + 520, H * 0.5 + 520], a0 - 25, a0, fill=(236, 240, 246, 200))
    d.arc([W * 0.5 - 520, H * 0.5 - 520, W * 0.5 + 520, H * 0.5 + 520], a0 - 25, a0, fill=(40, 40, 52, 255), width=8)

def p_ba_bong(bg, t, **_):
    for x, fl, col in [(0.15, False, (150, 110, 180)), (0.85, True, (120, 90, 160))]:
        s = silhouette(sprite('bach-cot-tinh', h=360, flip=fl, drop=('vu_khi',)), col=col)
        s.putalpha(s.split()[-1].point(lambda p: int(p * 0.75)))
        paste_mid(bg, s, int(W * x), int(H * 0.72))

def p_gio_com(bg, t, x=0.66, y=0.78, gioi=False, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx, cy = W * x, H * y
    bad = gioi and t > 0.4
    d.ellipse([cx - 60, cy - 60, cx + 60, cy - 5], fill=(240, 236, 226, 255) if not bad else (180, 190, 140, 255), outline=INK, width=4)
    d.polygon([(cx - 75, cy - 30), (cx + 75, cy - 30), (cx + 55, cy + 40), (cx - 55, cy + 40)], fill=(176, 120, 64, 255), outline=INK)
    for xx in range(-50, 60, 25):
        d.line([cx + xx, cy - 28, cx + xx * 0.75, cy + 38], fill=(130, 84, 44, 255), width=3)
    d.arc([cx - 60, cy - 110, cx + 60, cy - 10], 180, 360, fill=(130, 84, 44, 255), width=8)
    if bad:
        random.seed(5)
        for i in range(9):
            gx, gy = cx + random.randint(-55, 55), cy - 30 - random.randint(0, 40)
            w = 6 * math.sin(t * 30 + i)
            d.line([gx - 12, gy + w, gx, gy - w, gx + 12, gy + w], fill=(240, 230, 200, 255), width=6)
        for sg in (-1, 1):
            fx = cx + sg * (110 + 60 * (t - 0.4)); fy = cy + 30 - 40 * abs(math.sin(t * 12))
            d.ellipse([fx - 22, fy - 16, fx + 22, fy + 16], fill=(110, 160, 70, 255), outline=INK, width=3)
            d.ellipse([fx - 12, fy - 22, fx - 2, fy - 12], fill=(255, 255, 255, 255), outline=INK, width=2)

def p_vong_sang(bg, t, x=0.5, y=0.5, r=90, **_):
    vong_sang(bg, int(W * x), int(H * y), r, t)

def p_bo_xuong(bg, t, x=0.5, y=0.6, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx, cy = W * x, H * y
    bone = (244, 240, 228, 255)
    _sk(d, cx - 230, cy - 10, 55)
    for i in range(9):                                                # sống lưng
        vx = cx - 160 + i * 38
        d.rounded_rectangle([vx - 15, cy - 12, vx + 15, cy + 12], radius=6, fill=bone, outline=INK, width=3)
        if 1 <= i <= 5:
            d.arc([vx - 30, cy - 70, vx + 30, cy - 4], 180, 360, fill=INK, width=9)
            d.arc([vx - 30, cy - 70, vx + 30, cy - 4], 180, 360, fill=bone, width=5)
    for (x0, y0, x1, y1) in [(cx + 180, cy, cx + 300, cy + 70), (cx + 180, cy, cx + 310, cy - 40), (cx - 100, cy + 10, cx - 60, cy + 110)]:
        d.line([x0, y0, x1, y1], fill=INK, width=18); d.line([x0, y0, x1, y1], fill=bone, width=11)
    if t > 0.45:
        f = font(30); s_ = 'Bạch Cốt Phu Nhân'
        tw = d.textlength(s_, font=f)
        al = int(255 * min(1, (t - 0.45) * 4))
        d.rounded_rectangle([cx - tw / 2 - 14, cy + 40, cx + tw / 2 + 14, cy + 88], radius=10, fill=(120, 30, 40, al))
        d.text((cx - tw / 2, cy + 46), s_, font=f, fill=(255, 240, 205, al))

def _tim(d, cx, cy, s, col):
    d.ellipse([cx - s, cy - s * 0.6, cx, cy + s * 0.35], fill=col, outline=INK, width=6)
    d.ellipse([cx, cy - s * 0.6, cx + s, cy + s * 0.35], fill=col, outline=INK, width=6)
    d.polygon([(cx - s * 0.95, cy), (cx + s * 0.95, cy), (cx, cy + s * 1.05)], fill=col, outline=INK)
    d.rectangle([cx - s * 0.9, cy - s * 0.1, cx + s * 0.9, cy + s * 0.1], fill=col)

def p_tim(bg, t, x=0.5, y=0.3, vo=False, **_):
    cx, cy = W * x, H * y
    s = 90 * (1 + 0.06 * math.sin(t * 12))
    if not vo:
        _tim(ImageDraw.Draw(bg, 'RGBA'), cx, cy, s, (220, 70, 80, 255)); return
    k = max(0, (t - 0.3) / 0.4) * 40
    for sg in (-1, 1):
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        _tim(dl, cx, cy, s, (220, 70, 80, 255))
        m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
        zig = [(cx, cy - s), (cx - 15, cy - 30), (cx + 15, cy + 10), (cx - 10, cy + 50), (cx, cy + s * 1.2)]
        dm.polygon(zig + ([(0, H), (0, 0)] if sg < 0 else [(W, H), (W, 0)]), fill=255)
        part = Image.new('RGBA', (W, H), (0, 0, 0, 0)); part.paste(lay, (0, 0), m)
        bg.alpha_composite(part.rotate(-sg * k * 0.3, center=(cx, cy + s), translate=(sg * k, 0)))

def p_dam_dong(bg, t, **_):
    for i, (x, ma) in enumerate([(0.10, 'bach-cot-tinh'), (0.26, 'nu-vuong'), (0.74, 'bach-cot-tinh'), (0.90, 'nu-vuong')]):
        s = silhouette(sprite(ma, h=230, flip=x > 0.5, drop=('vu_khi',)), col=(236, 170, 176))
        s.putalpha(s.split()[-1].point(lambda p: int(p * 0.55)))
        paste_mid(bg, s, int(W * x), int(H * 0.74 + 4 * math.sin(t * 6 + i)))

def p_vuong_mien(bg, t, x=0.72, y=0.40, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx = W * x; cy = H * y - 80 * (1 - min(1, t * 1.8))
    d.polygon([(cx - 70, cy + 40), (cx - 80, cy - 30), (cx - 40, cy), (cx, cy - 50), (cx + 40, cy), (cx + 80, cy - 30), (cx + 70, cy + 40)],
              fill=(232, 182, 60, 255), outline=INK)
    for xx in (-40, 0, 40):
        d.ellipse([cx + xx - 9, cy + 10, cx + xx + 9, cy + 28], fill=(200, 50, 60, 255))

def p_an(bg, t, x=0.5, y=0.3, **_):
    k = min(1, t * 2.5); s = 1 + 1.5 * (1 - k)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy, r = W * x, H * y, 90 * s
    d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=int(14 * s), fill=(200, 46, 46, int(230 * k)), outline=(120, 20, 20, int(255 * k)), width=6)
    f = font(int(40 * s))
    for i, ln in enumerate(['THÔNG', 'QUAN']):
        tw = d.textlength(ln, font=f); d.text((cx - tw / 2, cy - r * 0.62 + i * r * 0.65), ln, font=f, fill=(255, 240, 205, int(255 * k)))
    bg.alpha_composite(lay.rotate(-8, center=(cx, cy)))

def p_gio(bg, t, **_):
    d = ImageDraw.Draw(bg, 'RGBA')
    for k in range(6):
        r = 120 + k * 60
        a0 = (t * 400 + k * 50) % 360
        d.arc([W / 2 - r, H * 0.55 - r * 0.6, W / 2 + r, H * 0.55 + r * 0.6], a0, a0 + 110, fill=(90, 80, 110, 200), width=10)

def p_bo_cap(bg, t, x=0.5, y=0.88, **_):
    d = ImageDraw.Draw(bg, 'RGBA'); cx = W * x + 80 * math.sin(t * 3); cy = H * y
    c = (90, 50, 110, 255)
    for i in range(6):                                                # đuôi cong lên
        a = math.radians(-20 - i * 32)
        px, py = cx + 140 + math.cos(a) * 110, cy - 110 + math.sin(a) * 110 + 60
        d.ellipse([px - 26 + i * 2, py - 26 + i * 2, px + 26 - i * 2, py + 26 - i * 2], fill=c, outline=INK, width=4)
    d.polygon([(cx + 120, cy - 250), (cx + 90, cy - 205), (cx + 140, cy - 215)], fill=(230, 210, 120, 255), outline=INK)
    d.ellipse([cx - 120, cy - 70, cx + 160, cy + 10], fill=c, outline=INK, width=5)
    for sg in (-1, 1):
        d.line([cx - 110, cy - 40, cx - 200, cy - 60 + sg * 50], fill=c, width=18)
        d.ellipse([cx - 240, cy - 80 + sg * 50, cx - 180, cy - 40 + sg * 50], fill=c, outline=INK, width=4)
    for i in range(4):
        d.line([cx - 40 + i * 50, cy - 10, cx - 60 + i * 50, cy + 30], fill=INK, width=8)
    d.ellipse([cx - 110, cy - 60, cx - 90, cy - 40], fill=(250, 220, 90, 255))

def p_ban_tay(bg, t, **_):
    pass

PROPS = {k[2:]: v for k, v in globals().items() if k.startswith('p_')}
SAU_MAC_DINH = {'cot_vang', 'cot_rong', 'gio', 'ba_bong', 'dam_dong'}

# ═════════════════════════ KHUNG HÌNH ═════════════════════════
def ve_nv(bg, n, t, mouth, fr):
    mi = mouth if mouth else n.get('mi', 'mim')
    spr = sprite(n['ma'], n.get('bc', 'hien'), mi, h=n.get('h', 560), flip=bool(n.get('flip')), drop=tuple(n.get('drop', ())))
    if n.get('bong'):
        col = n['bong']
        spr2 = silhouette(spr, col=col)
        if n.get('van_ho'):                                            # sọc hổ trên bóng cam
            dd = ImageDraw.Draw(spr2)
            for yy in range(int(spr2.height * 0.15), spr2.height, 46):
                dd.line([(0, yy), (spr2.width * 0.35, yy + 18), (spr2.width * 0.65, yy - 8), (spr2.width, yy + 14)], fill=(50, 30, 20, 255), width=12)
            spr2.putalpha(spr.split()[-1])
        spr = spr2
    an = n.get('an')
    if an is not None:
        a = max(0.0, min(1.0, (t - an) / 0.2))
        if a <= 0:
            return
        spr = spr.copy(); spr.putalpha(spr.split()[-1].point(lambda p: int(p * a)))
    if n.get('ma_do'):                                                 # má đỏ (ngượng)
        spr = spr.copy(); dd = ImageDraw.Draw(spr, 'RGBA'); w_, h_ = spr.size
        for fx in (0.30, 0.62):
            dd.ellipse([w_ * fx - w_ * 0.08, h_ * 0.30, w_ * fx + w_ * 0.08, h_ * 0.36], fill=(230, 70, 70, 120))
    gy = H * n.get('y', 0.88)
    x = W * n.get('x', 0.5)
    lift = 0
    if n.get('di'):
        spr, lift = walk_tf(spr, (t * 2.2) % 1.0)
    if n.get('xoay'):
        spr = spr.rotate(n['xoay'] * math.sin(2 * math.pi * t * 1.6), expand=True, resample=Image.BICUBIC)
    if n.get('nhun'):
        gy += 5 * math.sin(2 * math.pi * t * 1.3)
    if n.get('rung'):
        random.seed(fr * 7 + int(x)); sx, sy = shake(n['rung']); x += sx; gy += sy
    if not n.get('bong') and n.get('y', 0.88) >= 0.8:
        soft_shadow(bg, int(x), int(H * n.get('y', 0.88)), w=int(n.get('h', 560) * 0.22), a=80)
    bg.alpha_composite(spr, (int(x - spr.width / 2), int(gy - lift - spr.height)))

def ve_dao_cu(bg, sh, t, sau):
    for ten, kw in sh.get('dao_cu', []):
        s_ = kw.get('sau', ten in SAU_MAC_DINH)
        if s_ == sau:
            PROPS[ten](bg, t, **{k: v for k, v in kw.items() if k != 'sau'})

def ve_chu(bg, sh, t):
    col = lambda c: KEM if c == 'kem' else (c or VANG)
    if sh.get('chu'):
        fnt = F_TITLE if sh.get('chu_co') == 'title' else F_BIG
        pop_text(bg, sh['chu'], int(H * sh.get('chu_y', 0.14)), min(1, t * 2.2), color=col(sh.get('chu_mau')), fnt=fnt)
    if sh.get('chu_phu'):
        pop_text(bg, sh['chu_phu'], int(H * sh.get('chu_phu_y', 0.225)), min(1, (t - 0.45) * 3), color=col(sh.get('chu_phu_mau', 'kem')), fnt=font(32))
    if sh.get('chip') and t > 0.25:
        chip(bg, sh['chip'], int(W * 0.5), int(H * (0.29 if sh.get('chu_phu') else 0.205)), col=(150, 58, 44))

DOAN = [('sa-tang', 'hien', 'mim', 262), ('bach-long-ma', 'hien', 'mim', 236), ('duong-tang', 'hien', 'mim', 272),
        ('bat-gioi', 'cuoi_nham', 'mim', 258), ('ngo-khong', 'quyet', 'mim', 270)]

def render_frame(T, sh, t, mouths, fr):
    """mouths: {ma: khẩu hình} cho nhân vật đang nói."""
    if sh['id'] == 'doan':
        bg = bg_duongxa(off=300 + t * 300); gy2 = int(H * 0.90)
        base, step = W * 0.11, W * 0.195
        for i in sorted(range(5), key=lambda i: DOAN[i][3]):
            ma, bc, mi, hh = DOAN[i]
            s, lift = walk_tf(sprite(ma, bc, mi, h=hh), (t * 2.0 + i * 0.42) % 1.0)
            x = int(base + i * step)
            soft_shadow(bg, x, gy2, w=max(30, int(56 - lift * 0.3)), a=78)
            bg.alpha_composite(s, (x - s.width // 2, gy2 - lift - s.height))
        pop_text(bg, sh.get('chu', ''), int(H * 0.14), min(1, t * 1.5), color=KEM, fnt=font(36))
        return bg.convert('RGB')
    if sh['id'] == 'cta':
        bg = bg_toi()
        n = dict(T['cta_nv']); n.setdefault('y', 0.62)
        ve_nv(bg, n, t, None, fr)
        d = ImageDraw.Draw(bg, 'RGBA')
        for i, (lab, c) in enumerate(zip(T['phe'], [(46, 125, 107), (150, 60, 55)])):
            if t < 0.18 + i * 0.18:
                continue
            hy = int(H * 0.70) + i * 96
            d.rounded_rectangle([int(W * 0.08), hy, int(W * 0.92), hy + 76], radius=18, fill=c + (240,))
            tw = d.textlength(lab, font=F_LAB)
            d.text(((W - tw) / 2, hy + 22), lab, font=F_LAB, fill=(255, 255, 255))
        pop_text(bg, 'Bạn chọn phe nào?', int(H * 0.15), min(1, t * 1.8), color=(248, 224, 150), fnt=F_BIG)
        return bg.convert('RGB')
    bg = make_bg(sh.get('nen', 'duongxa'), sh.get('cuon', 0) * t + sh.get('cuon', 0) * 2)
    ve_dao_cu(bg, sh, t, True)
    for n in sh.get('nv', []):
        ve_nv(bg, n, t, mouths.get(n['ma']), fr)
    ve_dao_cu(bg, sh, t, False)
    ve_chu(bg, sh, t)
    z0, z1 = sh.get('ken', (1.0, 1.03))
    return ken(bg.convert('RGB'), z0 + (z1 - z0) * t)

# ═════════════════════════ GIỌNG ═════════════════════════
_eng = {}

def gen_voices(T, work):
    cache = os.path.join(work, 'voices.npz')
    G = dict(D.GIONG_CHUNG)
    sig = hashlib.md5('|'.join(G[s['ai']][1] + s['loi'] for s in T['shots']).encode('utf-8')).hexdigest()
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=True)
        if z['sig'].item() == sig:
            return [z['a%d' % i].astype(np.float32) for i in range(len(T['shots']))]
    outs = []
    for i, s in enumerate(T['shots']):
        kind, voice, _ = G[s['ai']]
        text = s['loi'].replace('…', ',')
        if kind == 'vn':
            if 'vn' not in _eng:
                from vieneu import Vieneu
                _eng['vn'] = Vieneu()
            a = np.asarray(_eng['vn'].infer(text, voice=voice), dtype=np.float32).reshape(-1)
            a44 = SG.resample_poly(trim(a, 48000), 147, 160).astype(np.float32)
        else:
            if 'zt' not in _eng:
                from zerotts import ZeroTTS, normalize_vi_text
                _eng['zt'] = (ZeroTTS.from_pretrained('zeroweight-ai/ZeroTTS'), normalize_vi_text)
            tts, norm = _eng['zt']
            np.random.seed(11)
            a = tts.synthesize(norm(text), voice=voice, cfg_scale=1.0).reshape(-1).astype(np.float32)
            a44 = SG.resample_poly(trim(a, tts.sample_rate), SR, tts.sample_rate).astype(np.float32)
        outs.append(0.9 * a44 / (np.max(np.abs(a44)) or 1))
        print('  %s câu %d [%s] %.2fs' % (T['ma'], i + 1, s['ai'], a44.size / SR), flush=True)
    np.savez(cache, sig=sig, **{'a%d' % i: a for i, a in enumerate(outs)})
    return outs

def build_audio(T, voices, starts, total_s):
    buf = np.zeros(int(total_s * SR) + SR)
    import nhac_tay_du as NH
    nh = NH.ban_f(L=total_s + 1, tra_ve=True)
    nh = 0.10 * nh / (np.max(np.abs(nh)) or 1)
    n = int(total_s * SR); fo = int(1.5 * SR); nh = nh[:n].copy(); nh[n - fo:n] *= np.linspace(1, 0, fo)
    put(buf, 0.0, nh)
    for st, sh in zip(starts, T['shots']):
        if sh.get('tieng') == 'tone':
            put(buf, st + 0.08, tone(293.66, 1.0, amp=0.06, r=0.7))
        elif sh.get('tieng') == 'thud':
            put(buf, st + 0.12, thud(0.55))
    for st, v in zip(starts, voices):
        i0 = int(st * SR); i1 = min(len(buf), i0 + v.size)
        buf[i0:i1] *= 0.4
        put(buf, st, v, g=0.98)
    return 0.92 * buf / (np.max(np.abs(buf)) or 1)

# ═════════════════════════ DỰNG 1 TẬP ═════════════════════════
def dung(so):
    T = D.TAP[so]
    work = os.path.join(ROOT, 'build', 'thu-hoathinh', T['ma']); os.makedirs(work, exist_ok=True)
    os.makedirs(OUTDIR, exist_ok=True)
    voices = gen_voices(T, work)
    if os.environ.get('GIONG'):
        return
    noi = sum(v.size for v in voices) / SR
    GAP = max(0.3, min(0.8, (76.0 - noi) / len(voices)))     # giãn nhịp để đạt ~76s (nhịp chậm rõ)
    nfs = [int(round((v.size / SR + GAP + (1.0 if i == len(voices) - 1 else 0)) * FPS)) for i, v in enumerate(voices)]
    starts, acc = [], 0.0
    for nf in nfs:
        starts.append(acc); acc += nf / FPS
    total_s = sum(nfs) / FPS
    print('• %s: %.1fs · %d khung' % (T['ma'], total_s, sum(nfs)), flush=True)
    G = D.GIONG_CHUNG
    if os.environ.get('CHI_SHOT'):
        ims = []
        for i, sh in enumerate(T['shots']):
            ma = G[sh['ai']][2]
            im = render_frame(T, sh, 0.7, {ma: 'noi'} if ma else {}, i).convert('RGBA')
            badge(im, '%s · Short %02d' % (T['nv_chinh'], so))
            ims.append(im.convert('RGB').resize((216, 384)))
        grid = Image.new('RGB', (216 * 7, 384 * 2), 'white')
        for i, im in enumerate(ims):
            grid.paste(im, ((i % 7) * 216, (i // 7) * 384))
        p = os.path.join(work, 'xem.jpg'); grid.save(p, quality=72); print('xem →', p); return
    mouth_seq = {i: mouths_for(v) for i, v in enumerate(voices) if G[T['shots'][i]['ai']][2]}
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    silent = os.path.join(work, 'silent.mp4')
    pr = subprocess.Popen([ff, '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', silent],
                          stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fr = 0
    for li, (nf, sh) in enumerate(zip(nfs, T['shots'])):
        ma = G[sh['ai']][2]
        for k in range(nf):
            t = k / max(1, nf - 1)
            mouths = {}
            if li in mouth_seq:
                ms = mouth_seq[li]; mouths[ma] = ms[min(len(ms) - 1, int(t * len(ms)))]
            bg = render_frame(T, sh, t, mouths, fr).convert('RGBA')
            badge(bg, '%s · Short %02d' % (T['nv_chinh'], so))
            fade = (k + 1) / 4 if k < 3 else (nf - k) / 4 if k > nf - 4 else 1.0
            if fade < 1.0:
                bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - fade)))))
            pr.stdin.write(bg.convert('RGB').tobytes()); fr += 1
        print('\r  %s shot %d/%d (%s)      ' % (T['ma'], li + 1, len(nfs), sh['id']), end='', flush=True)
    pr.stdin.close(); pr.wait(); print()
    wav = os.path.join(work, 'tieng.wav')
    sf.write(wav, build_audio(T, voices, starts, total_s).astype(np.float32), SR)
    out = os.path.join(OUTDIR, '%s-full.mp4' % T['ma'])
    subprocess.run([ff, '-y', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out],
                   check=True, capture_output=True)
    print('XONG →', out, '| %.1fs' % total_s, flush=True)

def luu_nen():
    """Lưu nền code mới vào thư viện chung."""
    for nn, fn in (('10-luu-sa-ha', bg_luusa), ('11-thuy-cung', bg_thuycung)):
        p = os.path.join(NEN, nn + '.png')
        if not os.path.exists(p):
            fn(0).convert('RGB').save(p)

if __name__ == '__main__':
    luu_nen()
    for a in sys.argv[1:]:
        dung(int(a))
