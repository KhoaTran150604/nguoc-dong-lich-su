"""THỬ HÀNH TRÌNH ĐA CẢNH (~30s, 16:9) — Ngộ Không: HANG → bay MÂY → THIÊN ĐÌNH.

Chứng minh pipeline "cách mới": nhiều NỀN painterly + CHUYỂN CẢNH cross-dissolve +
camera + nhân vật Bộ Bút tái dùng + overlay (mây/tia sáng/sparkle) + lời dẫn.
(Nền ở đây vẽ nhanh bằng code làm mẫu; bản thật thay bằng ẢNH AI, rẻ hơn nữa.)

Chạy:  python scripts/hoathinh/but/thu_hanh_trinh.py
Ra:    du-an/tay-du-ky/output/long/thu-hanh-trinh.mp4
"""
import math
import os
import random
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import ve as V

W, H = 1280, 720
SS = 1.18
BW, BH = int(W * SS), int(H * SS)
FPS = 24
GY = int(BH * 0.82)
OUT = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'long', 'thu-hanh-trinh.mp4')
WORK = os.path.join(ROOT, 'build', 'thu-hoathinh', 'hanh-trinh')
FONT = os.path.join(ROOT, 'fonts', 'BeVietnamPro-SemiBold.ttf')

SCENES = [
    dict(kind='cave', dur=9.5, cap='Từ Thủy Liêm Động, Tôn Ngộ Không bước ra...'),
    dict(kind='sky', dur=10.0, cap='Cân đẩu vân — một cái vút mười vạn tám nghìn dặm.'),
    dict(kind='heaven', dur=10.0, cap='...thẳng tới Nam Thiên Môn, cổng trời.'),
]
DIS = 0.7   # thời lượng cross-dissolve


def lerp(a, b, t):
    return a + (b - a) * t


def sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def vgrad(a, b, c, split=0.55):
    img = Image.new('RGB', (BW, BH))
    px = img.load()
    for y in range(GY):
        t = y / GY
        if t < split:
            u, c0, c1 = t / split, a, b
        else:
            u, c0, c1 = (t - split) / (1 - split), b, c
        col = tuple(round(lerp(c0[i], c1[i], u)) for i in range(3))
        for x in range(BW):
            px[x, y] = col
    return img.convert('RGBA')


def soft(draw_fn, blur):
    lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(lay))
    return lay.filter(ImageFilter.GaussianBlur(blur))


def glow(img, x, y, rings):
    g = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for r, a, col in rings:
        gd.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    return Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(44)))


def mountains(img, ybase, col, blur, seed):
    rnd = random.Random(seed)
    def fn(d):
        pts = [(0, BH)]
        x = 0
        y0 = int(BH * ybase)
        while x <= BW:
            pts.append((x, y0 - rnd.randint(0, 80)))
            x += rnd.randint(90, 180)
        pts += [(BW, BH)]
        d.polygon(pts, fill=col + (255,))
    return Image.alpha_composite(img, soft(fn, blur))


def clouds(img, band, n, col, blur, seed, scale=1.0):
    rnd = random.Random(seed)
    def fn(d):
        for _ in range(n):
            cx = rnd.randint(-100, BW + 100)
            cy = int(BH * band) + rnd.randint(-40, 40)
            w = rnd.randint(90, 190) * scale
            d.ellipse([cx - w, cy - w * 0.4, cx + w, cy + w * 0.4], fill=col + (235,))
    return Image.alpha_composite(img, soft(fn, blur))


# ───────── 3 kiểu nền (bản thật = ảnh AI) ─────────
def bg_cave():
    img = vgrad((20, 26, 34), (34, 40, 46), (46, 42, 40))
    # miệng hang sáng (bên phải) — đích đi tới
    img = glow(img, int(BW * 0.78), int(GY * 0.5), [(240, 70, (250, 232, 180)), (150, 90, (255, 240, 200))])
    # thạch nhũ rủ xuống + vách đá
    def stal(d):
        for x in range(60, BW, 150):
            h = random.Random(x).randint(60, 150)
            d.polygon([(x - 26, 0), (x + 26, 0), (x, h)], fill=(18, 22, 28, 255))
        d.polygon([(0, 0), (190, 0), (120, BH), (0, BH)], fill=(16, 20, 26, 255))
    img = Image.alpha_composite(img, soft(stal, 3))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, GY, BW, BH], fill=(40, 36, 34, 255))
    d.rectangle([0, GY, BW, GY + 6], fill=(22, 20, 20, 255))
    return img


def bg_sky():
    img = vgrad((86, 150, 214), (150, 196, 234), (224, 238, 248))
    img = glow(img, int(BW * 0.72), int(GY * 0.28), [(260, 60, (255, 244, 210)), (140, 90, (255, 250, 230))])
    img = clouds(img, 0.30, 7, (255, 255, 255), 16, 11, 1.1)
    img = clouds(img, 0.62, 6, (240, 246, 252), 20, 12, 1.4)
    return img


def bg_heaven():
    img = vgrad((196, 130, 120), (236, 186, 140), (250, 224, 176))
    img = glow(img, int(BW * 0.5), int(GY * 0.34), [(300, 70, (255, 232, 180)), (180, 95, (255, 244, 210))])
    # cổng trời: 2 trụ + mái xa, mờ
    def gate(d):
        for cx in (int(BW * 0.34), int(BW * 0.66)):
            d.rounded_rectangle([cx - 30, int(BH * 0.30), cx + 30, GY], radius=14, fill=(196, 92, 70, 230))
        d.polygon([(int(BW * 0.28), int(BH * 0.30)), (int(BW * 0.72), int(BH * 0.30)),
                   (int(BW * 0.64), int(BH * 0.18)), (int(BW * 0.36), int(BH * 0.18))], fill=(176, 72, 58, 230))
    img = Image.alpha_composite(img, soft(gate, 4))
    img = clouds(img, 0.70, 7, (255, 246, 226), 20, 21, 1.5)
    # tia sáng
    def ray(d):
        sx = int(BW * 0.5)
        for dx, w, a in ((-240, 70, 30), (-40, 54, 34), (200, 80, 26)):
            d.polygon([(sx + dx, int(GY * 0.15)), (sx + dx + w, int(GY * 0.15)),
                       (sx + dx + w * 3, GY), (sx + dx - w * 2, GY)], fill=(255, 238, 196, a))
    img = Image.alpha_composite(img, soft(ray, 16))
    return img


# ───────── nhân vật + mây đạp chân ─────────
_SPR = {}


def sprite(bc, mi):
    key = (bc, mi)
    if key not in _SPR:
        NV = V.nap('ngo-khong')
        NV['mat']['bieu_cam'] = bc
        NV['mat']['mieng'] = mi
        tmp = os.path.join(WORK, f'_s_{bc}_{mi}.png')
        V.ve(NV, tmp, canvas=(800, 1000), nen=None)
        im = Image.open(tmp).convert('RGBA')
        im = im.crop(im.getbbox())
        s = 320 / im.height
        _SPR[key] = im.resize((max(1, round(im.width * s)), 320), Image.LANCZOS)
    return _SPR[key]


def cloud_feet(bg, cx, cy):
    lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for dx, dy, w in ((0, 0, 120), (-70, 10, 70), (70, 8, 72), (-30, -8, 60), (40, -6, 58)):
        d.ellipse([cx + dx - w, cy + dy - w * 0.42, cx + dx + w, cy + dy + w * 0.42], fill=(255, 255, 255, 240))
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))


def drift_clouds(bg, s, band, speed, col, n, seed, blur=10):
    lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    for i in range(n):
        base = rnd.random()
        x = ((base - s * speed) % 1.3) * (BW + 300) - 150
        y = int(BH * band) + rnd.randint(-30, 30)
        w = rnd.randint(80, 150)
        d.ellipse([x - w, y - w * 0.4, x + w, y + w * 0.4], fill=col + (230,))
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))


def sparkle(bg, s, seed=5, n=22):
    lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    for _ in range(n):
        x0, ph = rnd.random(), rnd.random()
        yy = (rnd.random() - s * 0.05 - ph) % 1.0
        px_, py_ = x0 * BW, yy * GY
        a = int(190 * math.sin(yy * math.pi))
        r = 2 + 1.4 * math.sin((s + ph) * 6)
        d.ellipse([px_ - r, py_ - r, px_ + r, py_ + r], fill=(255, 246, 206, max(0, a)))
    bg.alpha_composite(lay)


def shadow(bg, cx, w):
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - w, GY - 10, cx + w, GY + 14], fill=(20, 16, 14, 95))
    bg.alpha_composite(sh)


def caption(cam, txt, a):
    if a <= 3:
        return
    d = ImageDraw.Draw(cam, 'RGBA')
    ft = ImageFont.truetype(FONT, 33)
    tb = d.textbbox((0, 0), txt, font=ft)
    tw = tb[2] - tb[0]
    d.rectangle([W / 2 - tw / 2 - 18, H - 92, W / 2 + tw / 2 + 18, H - 44], fill=(20, 16, 14, int(150 * a / 255)))
    d.text((W / 2, H - 68), txt, font=ft, fill=(245, 236, 214, a), anchor='mm')


BGS = {}


def render_scene(kind, lt, dur, cap):
    bg = BGS[kind].copy()
    p = lt / dur
    if kind == 'cave':
        cx = int(lerp(0.30, 0.60, sm(p)) * BW)
        bob = math.sin(lt * 3) * 6
        spr = sprite('quyet', 'mim')
        shadow(bg, cx, 86)
        bg.alpha_composite(spr, (int(cx - spr.width / 2), int(GY + 8 + bob - spr.height)))
        sparkle(bg, lt, 7, 10)
        z = lerp(1.0, SS, sm(p)); ox = (BW - int(W / z * SS)) * 0.62; oy = (BH - int(H / z * SS)) * 0.5
    elif kind == 'sky':
        cx = int(BW * 0.5)
        cy = int(lerp(GY - 20, GY - 150, sm(p)))
        bob = math.sin(lt * 2.6) * 7
        drift_clouds(bg, lt, 0.28, 0.08, (255, 255, 255), 5, 31)
        spr = sprite('vui', 'cuoi_mo')
        cloud_feet(bg, cx, cy + 150 + bob)
        bg.alpha_composite(spr, (int(cx - spr.width / 2), int(cy + bob - spr.height)))
        drift_clouds(bg, lt, 0.60, 0.16, (245, 250, 255), 6, 32, blur=8)
        sparkle(bg, lt, 9, 16)
        z = 1.05; ox = (BW - int(W / z * SS)) * 0.5; oy = lerp((BH - int(H / z * SS)) * 0.1, (BH - int(H / z * SS)) * 0.8, sm(p))
    else:  # heaven
        cx = int(BW * 0.5)
        bob = math.sin(lt * 2.2) * 5
        spr = sprite('ngac', 'o')
        cloud_feet(bg, cx, GY + 40 + bob)
        bg.alpha_composite(spr, (int(cx - spr.width / 2), int(GY + 20 + bob - spr.height)))
        sparkle(bg, lt, 3, 20)
        z = lerp(1.0, SS, sm(p)); ox = (BW - int(W / z * SS)) * 0.5; oy = (BH - int(H / z * SS)) * 0.35

    cw, ch = int(W / z * SS), int(H / z * SS)
    cw, ch = min(cw, BW), min(ch, BH)
    ox, oy = int(max(0, min(ox, BW - cw))), int(max(0, min(oy, BH - ch)))
    cam = bg.crop((ox, oy, ox + cw, oy + ch)).resize((W, H), Image.LANCZOS).convert('RGB')
    cap_a = int(255 * sm((lt - 0.4) / 0.6)) if lt < dur - 0.3 else int(255 * sm((dur - lt) / 0.3))
    caption(cam, cap, min(255, cap_a))
    return cam


def render():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    BGS['cave'], BGS['sky'], BGS['heaven'] = bg_cave(), bg_sky(), bg_heaven()
    starts = []
    t = 0.0
    for sc in SCENES:
        starts.append(t)
        t += sc['dur']
    total = t
    nfr = int(total * FPS)
    gi = 0
    for f in range(nfr):
        s = f / FPS
        i = max(k for k in range(len(SCENES)) if starts[k] <= s)
        lt = s - starts[i]
        frame = render_scene(SCENES[i]['kind'], lt, SCENES[i]['dur'], SCENES[i]['cap'])
        # cross-dissolve với cảnh kế nếu gần ranh giới cuối
        if i + 1 < len(SCENES):
            b = starts[i + 1]
            if s > b - DIS:
                a = sm((s - (b - DIS)) / DIS)
                nxt = render_scene(SCENES[i + 1]['kind'], s - b, SCENES[i + 1]['dur'], SCENES[i + 1]['cap']) \
                    if s >= b else render_scene(SCENES[i + 1]['kind'], 0.0, SCENES[i + 1]['dur'], SCENES[i + 1]['cap'])
                frame = Image.blend(frame, nxt, a)
        frame.save(os.path.join(WORK, 'f_%04d.png' % gi))
        gi += 1
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, '-y', '-framerate', str(FPS), '-i', os.path.join(WORK, 'f_%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', OUT],
                   check=True, capture_output=True)
    print('XONG:', OUT, '| frames:', gi)


if __name__ == '__main__':
    render()
