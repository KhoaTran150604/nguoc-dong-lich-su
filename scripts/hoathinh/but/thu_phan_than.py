"""THỬ "RA CHIÊU + PHÂN THÂN 1→5" (~8s, 16:9) — CHỨNG MINH: không vẽ art mới.

- Ra chiêu: XOAY/scale CÙNG sprite + vệt streak + flash (không vẽ khung mới).
- Phân thân: NHÂN BẢN đúng 1 sprite ra 5 vị trí + phụt khói (0 art mới).
Chạy:  python scripts/hoathinh/but/thu_phan_than.py
Ra:    du-an/tay-du-ky/output/long/thu-phan-than.mp4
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

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import ve as V

W, H = 1280, 720
FPS = 24
DUR = 8.0
NFR = int(DUR * FPS)
GY = 600
OUT = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'long', 'thu-phan-than.mp4')
WORK = os.path.join(ROOT, 'build', 'thu-hoathinh', 'phan-than')
FONT = os.path.join(ROOT, 'fonts', 'BeVietnamPro-SemiBold.ttf')


def lerp(a, b, t):
    return a + (b - a) * t


def sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def make_bg():
    img = Image.new('RGB', (W, H))
    px = img.load()
    top, mid, bot = (120, 170, 214), (170, 206, 234), (224, 238, 248)
    for y in range(GY):
        t = y / GY
        c0, c1, u = (top, mid, t / 0.55) if t < 0.55 else (mid, bot, (t - 0.55) / 0.45)
        px_row = tuple(round(lerp(c0[i], c1[i], u)) for i in range(3))
        for x in range(W):
            px[x, y] = px_row
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, GY, W, H], fill=(206, 214, 196, 255))
    d.rectangle([0, GY, W, GY + 5], fill=(170, 180, 150, 255))
    # vài cụm mây mềm
    cl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    rnd = random.Random(4)
    for _ in range(7):
        cx, cy, w = rnd.randint(0, W), rnd.randint(60, 300), rnd.randint(70, 150)
        cd.ellipse([cx - w, cy - w * 0.4, cx + w, cy + w * 0.4], fill=(255, 255, 255, 220))
    img = Image.alpha_composite(img.convert('RGBA'), cl.filter(ImageFilter.GaussianBlur(14)))
    return img


def sprite(bc, mi, h=330):
    NV = V.nap('ngo-khong')
    NV['mat']['bieu_cam'] = bc
    NV['mat']['mieng'] = mi
    tmp = os.path.join(WORK, f'_s_{bc}_{mi}.png')
    V.ve(NV, tmp, canvas=(800, 1000), nen=None)
    im = Image.open(tmp).convert('RGBA')
    im = im.crop(im.getbbox())
    s = h / im.height
    return im.resize((max(1, round(im.width * s)), h), Image.LANCZOS)


def place(bg, spr, cx, feet, ang=0.0, scale=1.0, alpha=255):
    s = spr
    if scale != 1.0:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.LANCZOS)
    if ang:
        s = s.rotate(ang, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        a = s.split()[3].point(lambda v: int(v * alpha / 255))
        s = s.copy(); s.putalpha(a)
    bg.alpha_composite(s, (int(cx - s.width / 2), int(feet - s.height)))


def shadow(bg, cx, w, a=90):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - w, GY - 10, cx + w, GY + 12], fill=(40, 60, 40, a))
    bg.alpha_composite(sh)


def puff(bg, cx, cy, r, a):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for dx, dy, w in ((0, 0, 1.0), (-0.6, 0.1, 0.7), (0.6, 0.08, 0.72), (-0.3, -0.5, 0.6), (0.35, -0.45, 0.6), (0, 0.4, 0.66)):
        d.ellipse([cx + dx * r - w * r, cy + dy * r - w * r, cx + dx * r + w * r, cy + dy * r + w * r],
                  fill=(255, 255, 255, a))
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))


def caption(bg, txt):
    d = ImageDraw.Draw(bg, 'RGBA')
    ft = ImageFont.truetype(FONT, 34)
    tb = d.textbbox((0, 0), txt, font=ft); tw = tb[2] - tb[0]
    d.rectangle([W / 2 - tw / 2 - 18, H - 86, W / 2 + tw / 2 + 18, H - 40], fill=(20, 16, 14, 150))
    d.text((W / 2, H - 63), txt, font=ft, fill=(245, 236, 214), anchor='mm')


def render():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bg0 = make_bg()
    S_chieu = sprite('quyet', 'o')
    S_vui = sprite('vui', 'cuoi_mo')
    # 5 vị trí phân thân (cùng 1 sprite)
    xs = [W * 0.5, W * 0.26, W * 0.74, W * 0.10, W * 0.90]
    spawn = [0.0, 3.6, 3.6, 4.0, 4.0]      # con gốc + 4 bản mọc sau

    for f in range(NFR):
        s = f / FPS
        bg = bg0.copy()

        # ───── 0–3.2s: RA CHIÊU (xoay + vung gậy + streak + flash) ─────
        if s < 3.3:
            sw = math.sin(min(1.0, s / 1.2) * math.pi) if s < 1.2 else 0.0
            ang = -18 * math.sin(s * 3.2) * (1 if s < 2.4 else max(0, (3.0 - s) / 0.6))
            cx = W * 0.5
            shadow(bg, cx, 95)
            place(bg, S_chieu, cx, GY + 6, ang=ang)
            # vệt streak + flash lúc đỉnh chiêu (~0.9s)
            if 0.6 < s < 1.4:
                la = int(200 * math.sin((s - 0.6) / 0.8 * math.pi))
                fl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                fd = ImageDraw.Draw(fl)
                fd.arc([cx - 40, 150, cx + 220, 420], -60, 60, fill=(255, 255, 255, la), width=10)
                fl = fl.filter(ImageFilter.GaussianBlur(3))
                bg.alpha_composite(fl)
            caption(bg, 'Lão Tôn ra chiêu — nhổ một nhúm lông!')

        # ───── 3.2–4.2s: KHÓI phân thân ─────
        elif s < 4.3:
            cx = W * 0.5
            shadow(bg, cx, 95)
            place(bg, S_vui, cx, GY + 6)
            pa = int(230 * sm((s - 3.2) / 0.5)) if s < 3.7 else int(230 * (1 - sm((s - 3.7) / 0.6)))
            for px_ in xs:
                puff(bg, px_, GY - 150, 120, max(0, pa))
            caption(bg, 'BIẾN!')

        # ───── 4.3–8s: 5 CON (nhân bản cùng sprite) ─────
        else:
            caption(bg, 'Một thành năm — cùng một con khỉ, nhân bản 5 lần!')
            order = sorted(range(5), key=lambda i: xs[i])
            for i in order:
                sp = spawn[i]
                g = sm((s - sp) / 0.5) if i != 0 else 1.0
                if g <= 0:
                    continue
                cx = lerp(W * 0.5, xs[i], g)     # mọc ra từ giữa
                bob = math.sin((s + i) * 2.6) * 5
                shadow(bg, cx, 80 * g, int(90 * g))
                place(bg, S_vui, cx, GY + 6 + bob, scale=lerp(0.6, 1.0, g), alpha=int(255 * g))

        bg.convert('RGB').save(os.path.join(WORK, 'f_%04d.png' % f))

    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, '-y', '-framerate', str(FPS), '-i', os.path.join(WORK, 'f_%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', OUT],
                   check=True, capture_output=True)
    print('XONG:', OUT)


if __name__ == '__main__':
    render()
