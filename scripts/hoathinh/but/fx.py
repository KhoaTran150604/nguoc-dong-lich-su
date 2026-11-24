# -*- coding: utf-8 -*-
"""TẦNG 1 — KHO HIỆU ỨNG DÙNG CHUNG (gom từ thu_*.py + short0x.py).

Mọi thứ "vẽ lên khung" + tiện ích thời gian + nạp sprite Bộ Bút + camera + phụ đề nằm ở đây,
để dong_tac.py và dung.py gọi lại — KHÔNG chép tay vào từng file video nữa.

Toạ độ: renderer vẽ trên KHUNG LỚN (MW x MH) = khung thật (W x H) + lề M mỗi bên (cho rung/zoom).
Mốc chung: GY = mặt đất, CX = tâm ngang (toạ độ khung lớn).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

import ve as V

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FD = os.path.join(ROOT, 'fonts')

# renderer đặt WORK = thư mục build tạm trước khi render (nơi cache sprite PNG)
WORK = os.path.join(ROOT, 'build', 'dung', '_tmp')


def set_work(d):
    global WORK
    WORK = d
    os.makedirs(d, exist_ok=True)


# ───────────────────────── THỜI GIAN / EASING ─────────────────────────
def lerp(a, b, t):
    return a + (b - a) * t


def sm(t):
    """smoothstep 0..1."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(s, a, b):
    """0→1 mượt trong [a,b] (theo thời gian tuyệt đối)."""
    return sm((s - a) / (b - a)) if b > a else (1.0 if s >= b else 0.0)


def pulse(s, a, b):
    """0→1→0 (nửa sin) trong [a,b]; ngoài = 0. Dùng cho flash/giật/nảy."""
    if s < a or s > b:
        return 0.0
    return math.sin((s - a) / (b - a) * math.pi)


def font(sz, bold=True):
    return ImageFont.truetype(os.path.join(FD, 'BeVietnamPro-%s.ttf' % ('SemiBold' if bold else 'Medium')), sz)


# ───────────────────────── SPRITE (nhân vật Bộ Bút, cache) ─────────────────────────
_SPR = {}


def sprite(ma, bc='quyet', mi='mim', h=460, flip=False, drop=()):
    """Render 1 sprite Bộ Bút trong suốt rồi crop+resize về cao h px. Có cache."""
    key = (ma, bc, mi, h, flip, tuple(drop))
    if key in _SPR:
        return _SPR[key]
    NV = V.nap(ma)
    NV['mat']['bieu_cam'] = bc
    NV['mat']['mieng'] = mi
    for dk in drop:
        NV.pop(dk, None)
    os.makedirs(WORK, exist_ok=True)
    tmp = os.path.join(WORK, '_spr_%s_%s_%s.png' % (ma.replace('-', '_'), bc, mi))
    V.ve(NV, tmp, canvas=(800, 1000), nen=None)
    im = Image.open(tmp).convert('RGBA')
    im = im.crop(im.getbbox())
    s = h / im.height
    im = im.resize((max(1, round(im.width * s)), h), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    try:
        os.remove(tmp)
    except OSError:
        pass
    _SPR[key] = im
    return im


_ANH = {}


def _xoa_nen(im, nguong=42):
    """Xoá nền phẳng: bỏ vùng gần màu NỀN VÀ nối liền với viền ảnh (giữ vùng sáng BÊN TRONG)."""
    import numpy as np
    from scipy import ndimage
    rgb = np.asarray(im.convert('RGB')).astype(int)
    goc = rgb[1, 1]
    d = np.abs(rgb - goc).sum(2)
    nen = d < nguong
    lbl, _ = ndimage.label(nen)
    vien = set(lbl[0, :]) | set(lbl[-1, :]) | set(lbl[:, 0]) | set(lbl[:, -1])
    vien.discard(0)
    bo = np.isin(lbl, list(vien))
    out = np.asarray(im.convert('RGBA')).copy()
    out[..., 3] = np.where(bo, 0, out[..., 3])
    return Image.fromarray(out, 'RGBA')


def sprite_anh(path, h=210, flip=False, nguong=42):
    """Nạp 1 ẢNH NGOÀI (AI/vẽ tay) làm sprite nhân vật: xoá nền + crop + scale về cao h px.
    KHÔNG vector hoá — bê thẳng ảnh vào video. Dùng y như sprite Bộ Bút trong renderer."""
    key = (path, h, flip)
    if key in _ANH:
        return _ANH[key]
    p = path if os.path.isabs(path) else os.path.join(ROOT, path)
    im = _xoa_nen(Image.open(p).convert('RGBA'), nguong)
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    if h and im.height:
        s = h / im.height
        im = im.resize((max(1, round(im.width * s)), h), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    _ANH[key] = im
    return im


_ANHM = {}


def _mau_da(im, cx, cy, rw):
    """Lấy màu da quanh miệng (trung bình vài điểm mờ=đục ở trên miệng) để vá miệng cười cũ."""
    import numpy as np
    arr = np.asarray(im)
    pts, h, w = [], im.height, im.width
    for dx, dy in [(0, -1.1), (-1.0, -0.2), (1.0, -0.2), (0, 0.2)]:
        x = int(cx + dx * rw)
        y = int(cy + dy * rw)
        if 0 <= x < w and 0 <= y < h and arr[y, x, 3] > 200:
            pts.append(arr[y, x, :3])
    if not pts:
        return (247, 212, 206)
    return tuple(int(v) for v in np.mean(pts, axis=0))


def sprite_anh_mieng(path, h, vis='mim', mx=0.50, my=0.52, mw=0.115, flip=False):
    """Bản sprite ảnh ĐÃ RIG MIỆNG: vá miệng cười gốc bằng màu da rồi vẽ KHẨU HÌNH `vis`
    ('mim'/'o'/'noi'/'cuoi_mo'). Khớp giọng = đổi vis mỗi khung. 4 bản → cache, rẻ."""
    key = (path, h, vis, mx, my, mw, flip)
    if key in _ANHM:
        return _ANHM[key]
    base = sprite_anh(path, h).copy()                 # chưa flip (flip ở cuối)
    w, hh = base.size
    cx, cy, rw = mx * w, my * hh, mw * w
    rh = rw * 0.72
    da = _mau_da(base, cx, cy, rw)
    toi = (74, 44, 44, 255)
    luoi = (214, 120, 120, 255)
    d = ImageDraw.Draw(base, 'RGBA')
    d.ellipse([cx - rw * 1.15, cy - rh * 1.2, cx + rw * 1.15, cy + rh * 1.5], fill=da + (255,))  # vá cười cũ
    if vis == 'mim':                                  # ngậm — cười mảnh
        d.arc([cx - rw * 0.8, cy - rh * 0.8, cx + rw * 0.8, cy + rh * 1.2], 20, 160, fill=toi, width=max(3, int(rw * 0.18)))
    elif vis == 'o':                                  # hé nhỏ
        d.ellipse([cx - rw * 0.45, cy - rh * 0.4, cx + rw * 0.45, cy + rh * 0.6], fill=toi)
    elif vis == 'noi':                                # mở vừa
        d.ellipse([cx - rw * 0.7, cy - rh * 0.55, cx + rw * 0.7, cy + rh * 0.95], fill=toi)
        d.ellipse([cx - rw * 0.4, cy + rh * 0.25, cx + rw * 0.4, cy + rh * 0.9], fill=luoi)
    else:                                             # 'cuoi_mo' mở to
        d.ellipse([cx - rw * 0.9, cy - rh * 0.7, cx + rw * 0.9, cy + rh * 1.4], fill=toi)
        d.ellipse([cx - rw * 0.55, cy + rh * 0.35, cx + rw * 0.55, cy + rh * 1.25], fill=luoi)
    if flip:
        base = base.transpose(Image.FLIP_LEFT_RIGHT)
    _ANHM[key] = base
    return base


def silhouette(im, col=(26, 22, 34)):
    """Tô đặc 1 màu theo alpha (bóng dáng / tiền kiếp)."""
    solid = Image.new('RGBA', im.size, col + (255,))
    solid.putalpha(im.split()[-1])
    return solid


_PROP = {}


def tach_dao_cu(ma, bc='quyet', mi='o', khoa='vu_khi', h=200):
    """TÁCH đạo cụ (vũ khí) thành SPRITE RỜI từ nhân vật Bộ Bút: render ảnh CÓ và KHÔNG
    phần `khoa` trên cùng canvas, lấy phần dôi ra (vũ khí + bàn tay cầm). → object độc lập
    để giật/ném/thả/nằm lại. (Chứng minh ở thu_doat_gay.py — nay tổng quát hoá.)"""
    import copy
    import numpy as np
    key = (ma, bc, mi, khoa, h)
    if key in _PROP:
        return _PROP[key]
    os.makedirs(WORK, exist_ok=True)
    NVf = V.nap(ma)
    NVf['mat']['bieu_cam'] = bc
    NVf['mat']['mieng'] = mi
    NVd = copy.deepcopy(NVf)
    NVd.pop(khoa, None)
    pf = os.path.join(WORK, '_full_%s.png' % ma.replace('-', '_'))
    pd = os.path.join(WORK, '_drop_%s.png' % ma.replace('-', '_'))
    V.ve(NVf, pf, canvas=(800, 1000), nen=None)
    V.ve(NVd, pd, canvas=(800, 1000), nen=None)
    full = Image.open(pf).convert('RGBA')
    drop = Image.open(pd).convert('RGBA')
    fa = np.array(full.split()[3])
    da = np.array(drop.split()[3])
    mask = (fa > 20) & (da < 20)                      # chỉ phần vũ khí + tay cầm
    out = np.array(full)
    out[..., 3] = np.where(mask, out[..., 3], 0)
    prop = Image.fromarray(out, 'RGBA')
    bb = prop.getbbox()
    if bb:
        prop = prop.crop(bb)
    if h and prop.height:
        s = h / prop.height
        prop = prop.resize((max(1, round(prop.width * s)), h), Image.LANCZOS)
    for p in (pf, pd):
        try:
            os.remove(p)
        except OSError:
            pass
    _PROP[key] = prop
    return prop


def ve_may(w=220):
    """Cụm mây cưỡi (flat, không glow) — object độc lập đặt dưới chân nhân vật."""
    h = int(w * 0.5)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    white, shade, vien = (255, 255, 255, 255), (214, 226, 240, 255), (150, 168, 196, 255)
    puffs = [(0.22, 0.60, 0.22), (0.44, 0.44, 0.28), (0.68, 0.52, 0.26), (0.86, 0.64, 0.18)]
    for cx, cy, r in puffs:                             # lớp bóng dưới (viền)
        x, y, rr = cx * w, cy * h, r * w
        d.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=shade, outline=vien, width=3)
    d.ellipse([w * 0.10, h * 0.55, w * 0.92, h * 0.96], fill=shade, outline=vien, width=3)
    for cx, cy, r in puffs:                             # lớp trắng trên
        x, y, rr = cx * w, cy * h - 5, r * w * 0.86
        d.ellipse([x - rr, y - rr * 0.78, x + rr, y + rr * 0.78], fill=white)
    return im


def place(canvas, spr, cx, feet, ang=0.0, scale=1.0, alpha=255, flip=False):
    """Dán sprite: tâm ngang cx, chân chạm feet (toạ độ khung lớn)."""
    im = spr
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if ang:
        im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        al = im.split()[3].point(lambda v: int(v * alpha / 255))
        im = im.copy()
        im.putalpha(al)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(feet - im.height)))


def shadow(canvas, cx, gy, w=110, a=90):
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - w, gy - 12, cx + w, gy + 14], fill=(10, 8, 6, a))
    canvas.alpha_composite(sh)


# ───────────────────────── FX MÀN HÌNH (flash / vệt / sao / chữ động / khói) ─────────────────────────
def flash(canvas, cx, cy, r, a):
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 240, int(a)))
    canvas.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))


def streak(canvas, x0, x1, y, a, w=10):
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).line([x0, y, x1, y], fill=(255, 255, 255, int(a)), width=w)
    canvas.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))


def star(d, x, y, r, col=(255, 214, 70)):
    pts = []
    for i in range(10):
        ang = math.pi / 5 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    d.polygon(pts, fill=col + (255,), outline=(60, 44, 20, 255))


def boom(canvas, cx, cy, txt, g, col=(255, 212, 60)):
    """Chữ tượng thanh BỐP/CHÁT... g=0..1 độ hiện."""
    if g <= 0.02:
        return
    d = ImageDraw.Draw(canvas, 'RGBA')
    sz = int(54 * (0.6 + 0.6 * g))
    ft = font(sz)
    for ox in (-3, 3):
        for oy in (-3, 3):
            d.text((cx + ox, cy + oy), txt, font=ft, fill=(40, 20, 10, int(255 * g)), anchor='mm')
    d.text((cx, cy), txt, font=ft, fill=col + (int(255 * g),), anchor='mm')


def dust_ball(canvas, cx, cy, r, t, seed=0, fist=True):
    """Cuộn khói ẩu đả: bông khói xoay + sao + nắm đấm thò ra (che nhân vật đánh nhau)."""
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    for i in range(9):
        a = t * 3 + i * 0.7
        rr = r * (0.7 + 0.3 * rnd.random())
        x = cx + math.cos(a) * r * 0.5
        y = cy + math.sin(a) * r * 0.4
        d.ellipse([x - rr, y - rr * 0.9, x + rr, y + rr * 0.9], fill=(236, 224, 198, 235))
    canvas.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    d2 = ImageDraw.Draw(canvas, 'RGBA')
    for i in range(3):
        a = t * 5 + i * 2.1
        star(d2, cx + math.cos(a) * r * 1.05, cy + math.sin(a) * r * 0.8, 16)
    if fist:
        fx = cx + math.cos(t * 7) * r
        fy = cy + math.sin(t * 7) * r * 0.7
        d2.ellipse([fx - 12, fy - 12, fx + 12, fy + 12], fill=(255, 255, 255, 255))
        d2.ellipse([fx - 14, fy - 14, fx + 14, fy + 14], outline=(40, 34, 30, 255), width=3)


def spark(canvas, cx, cy, g, col=(255, 236, 170)):
    """Tia va chạm (đỡ đòn/kim loại) — không glow, nét phẳng toả ra."""
    if g <= 0.02:
        return
    d = ImageDraw.Draw(canvas, 'RGBA')
    for i in range(8):
        a = i * math.pi / 4
        r0 = 10 + 8 * g
        r1 = r0 + 34 * g
        d.line([cx + math.cos(a) * r0, cy + math.sin(a) * r0,
                cx + math.cos(a) * r1, cy + math.sin(a) * r1],
               fill=col + (int(255 * g),), width=4)


# ───────────────────────── NỀN ẢNH (AI) ─────────────────────────
def bg_image_cover(path, MW, MH):
    """Nạp ảnh nền (AI) + phủ kín khung lớn (cover). Trả RGBA."""
    im = Image.open(path).convert('RGBA')
    s = max(MW / im.width, MH / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    x = (im.width - MW) // 2
    y = (im.height - MH) // 2
    return im.crop((x, y, x + MW, y + MH))


# ───────────────────────── CAMERA + PHỤ ĐỀ + CHUYỂN CẢNH ─────────────────────────
def camera(frame_big, W, H, M, shx=0.0, shy=0.0, zoom=1.0):
    """Cắt cửa sổ an toàn từ khung lớn → RGB W x H (rung + zoom-punch)."""
    cw, ch = W / zoom, H / zoom
    cx = M + W / 2 + shx
    cy = M + H / 2 + shy
    box = (int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))
    return frame_big.crop(box).resize((W, H), Image.LANCZOS).convert('RGB')


def caption(cam_rgb, txt, W, H, a=255, y=None):
    if not txt:
        return
    d = ImageDraw.Draw(cam_rgb, 'RGBA')
    ft = font(33)
    yy = y if y is not None else H - 74
    tb = d.textbbox((0, 0), txt, font=ft)
    tw = tb[2] - tb[0]
    d.rectangle([W / 2 - tw / 2 - 18, yy - 24, W / 2 + tw / 2 + 18, yy + 22],
                fill=(20, 16, 14, int(150 * a / 255)))
    d.text((W / 2, yy), txt, font=ft, fill=(245, 236, 214, int(a)), anchor='mm')


def crossfade(a_rgb, b_rgb, t):
    """Trộn 2 khung RGB (chuyển cảnh mượt)."""
    return Image.blend(a_rgb, b_rgb, max(0.0, min(1.0, t)))
