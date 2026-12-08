"""THỬ "CẢNH KIỂU MỚI" (15s, 16:9) — học kỹ thuật kênh tham chiếu, giữ nhân vật Bộ Bút.

Khác cách cũ (code từng nền phẳng + animate từng khung):
  - NỀN painterly có chiều sâu (gradient + lớp silhouette + sương + tia sáng) — ở bản thật thay bằng ẢNH AI.
  - NHÂN VẬT: tái dùng sprite Bộ Bút (KHÔNG vẽ mới).
  - CAMERA: zoom-in chậm (Ken Burns) → động mà không cần animate nhân vật.
  - FX tái dùng: sương trôi, tia sáng, sparkle, idle bob + nháy miệng, phụ đề.

Chạy:  python scripts/hoathinh/but/thu_canh_moi.py
Ra:    du-an/tay-du-ky/output/long/thu-canh-moi.mp4
"""
import math
import os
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
SS = 1.16                      # canvas lớn hơn để zoom (Ken Burns)
BW, BH = int(W * SS), int(H * SS)
FPS = 24
DUR = 15.0
NFR = int(DUR * FPS)
GY = int(BH * 0.82)
OUT = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'long', 'thu-canh-moi.mp4')
WORK = os.path.join(ROOT, 'build', 'thu-hoathinh', 'canh-moi')
FONT = os.path.join(ROOT, 'fonts', 'BeVietnamPro-SemiBold.ttf')


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ───────── NỀN painterly (bản thật = ảnh AI) ─────────
def make_bg():
    img = Image.new('RGB', (BW, BH))
    px = img.load()
    top, mid, bot = (44, 28, 64), (196, 104, 92), (246, 206, 150)   # hoàng hôn thiên cung
    for y in range(GY):
        t = y / GY
        if t < 0.55:
            u = t / 0.55
            c = tuple(round(lerp(top[i], mid[i], u)) for i in range(3))
        else:
            u = (t - 0.55) / 0.45
            c = tuple(round(lerp(mid[i], bot[i], u)) for i in range(3))
        for x in range(BW):
            px[x, y] = c
    d = ImageDraw.Draw(img, 'RGBA')

    # vầng sáng mặt trời (mềm)
    glow = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    sx, sy = int(BW * 0.5), int(GY * 0.52)
    for r, a in ((240, 40), (160, 55), (90, 80)):
        gd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 226, 170, a))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    img = Image.alpha_composite(img.convert('RGBA'), glow).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')

    # lớp núi silhouette (xa→gần), mờ dần tạo chiều sâu
    layers = [((120, 92, 120), 0.60, 7), ((96, 70, 104), 0.70, 5), ((64, 48, 80), 0.80, 3)]
    for col, ybase, blur in layers:
        lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        y0 = int(BH * ybase)
        pts = [(0, BH)]
        x = 0
        import random
        rnd = random.Random(int(ybase * 100))
        while x <= BW:
            pts.append((x, y0 - rnd.randint(0, 70)))
            x += rnd.randint(90, 180)
        pts += [(BW, BH)]
        ld.polygon(pts, fill=col + (255,))
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
        img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')

    # cột cung điện mờ 2 bên (gợi bối cảnh)
    d = ImageDraw.Draw(img, 'RGBA')
    for cx in (int(BW * 0.1), int(BW * 0.9)):
        col = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
        cd = ImageDraw.Draw(col)
        cd.rounded_rectangle([cx - 34, int(BH * 0.18), cx + 34, GY], radius=18, fill=(150, 60, 54, 150))
        col = col.filter(ImageFilter.GaussianBlur(6))
        img = Image.alpha_composite(img.convert('RGBA'), col).convert('RGB')

    # mặt đất
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, GY, BW, BH], fill=(150, 120, 92, 255))
    d.rectangle([0, GY, BW, GY + 6], fill=(120, 94, 70, 255))
    return img.convert('RGBA')


def sprite_ngo(mieng='mim'):
    NV = V.nap('ngo-khong')
    NV['mat']['bieu_cam'] = 'quyet'
    NV['mat']['mieng'] = mieng
    tmp = os.path.join(WORK, f'_s_{mieng}.png')
    V.ve(NV, tmp, canvas=(800, 1000), nen=None)
    im = Image.open(tmp).convert('RGBA')
    im = im.crop(im.getbbox())
    s = 360 / im.height
    return im.resize((max(1, round(im.width * s)), 360), Image.LANCZOS)


def fog(layer_w, phase, y, alpha, speed):
    lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    off = (phase * speed) % 1.0
    import random
    rnd = random.Random(int(y))
    for i in range(6):
        cx = (rnd.random() + off + i / 6) % 1.0 * (BW + 400) - 200
        cy = y + rnd.randint(-30, 30)
        d.ellipse([cx - layer_w, cy - 34, cx + layer_w, cy + 34], fill=(255, 250, 240, alpha))
    return lay.filter(ImageFilter.GaussianBlur(22))


def rays():
    lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sx = int(BW * 0.5)
    for dx, w, a in ((-260, 70, 26), (-60, 50, 30), (180, 80, 22), (360, 60, 24)):
        d.polygon([(sx + dx, int(GY * 0.2)), (sx + dx + w, int(GY * 0.2)),
                   (sx + dx + w * 3, GY), (sx + dx - w * 2, GY)], fill=(255, 236, 190, a))
    return lay.filter(ImageFilter.GaussianBlur(18))


def render():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bg0 = make_bg()
    ray = rays()
    S = {m: sprite_ngo(m) for m in ('mim', 'o', 'cuoi_to')}
    ft = ImageFont.truetype(FONT, 34)

    rng = np.random.default_rng(5)
    spk = rng.random((26, 3))        # sparkle: x0,y0,phase

    for f in range(NFR):
        s = f / FPS
        fr = bg0.copy()
        # tia sáng + sương sau
        fr.alpha_composite(ray)
        fr.alpha_composite(fog(150, s, int(GY * 0.5), 26, 0.05))

        # nhân vật Bộ Bút (idle bob + nháy miệng)
        mouth = 'o' if (int(s * 3) % 4 == 0) else ('cuoi_to' if int(s * 3) % 4 == 2 else 'mim')
        spr = S[mouth]
        bob = math.sin(s * 2.4) * 5
        cx = int(BW * 0.5)
        feet = GY + 8 + bob
        fr.alpha_composite(_shadow(cx, 95), (0, 0))
        fr.alpha_composite(spr, (int(cx - spr.width / 2), int(feet - spr.height)))

        # sương trước + sparkle bay lên
        fr.alpha_composite(fog(120, s, int(GY * 0.82), 30, 0.08))
        sl = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sl)
        for x0, y0, ph in spk:
            yy = (y0 - (s * 0.06 + ph)) % 1.0
            px_ = x0 * BW
            py_ = yy * GY
            a = int(200 * math.sin(yy * math.pi))
            r = 2 + 1.6 * math.sin((s + ph) * 6)
            sd.ellipse([px_ - r, py_ - r, px_ + r, py_ + r], fill=(255, 244, 200, max(0, a)))
        fr.alpha_composite(sl)

        # CAMERA zoom-in chậm (Ken Burns): cắt cửa sổ thu nhỏ dần rồi phóng về WxH
        z = lerp(1.0, SS, smooth(s / DUR))     # 1.0 → 1.16
        cw, ch = int(W / z * (BW / W)), int(H / z * (BH / H))
        cw, ch = min(cw, BW), min(ch, BH)
        ox = (BW - cw) // 2
        oy = int((BH - ch) * 0.42)             # hơi thiên lên trên
        cam = fr.crop((ox, oy, ox + cw, oy + ch)).resize((W, H), Image.LANCZOS).convert('RGB')

        # phụ đề cháy (lời dẫn)
        d = ImageDraw.Draw(cam, 'RGBA')
        if s > 0.6:
            txt = 'Giữa chốn thiên đình, Mỹ Hầu Vương ngạo nghễ bước vào...'
            tb = d.textbbox((0, 0), txt, font=ft)
            tw = tb[2] - tb[0]
            d.rectangle([W / 2 - tw / 2 - 18, H - 92, W / 2 + tw / 2 + 18, H - 44], fill=(20, 16, 14, 150))
            d.text((W / 2, H - 68), txt, font=ft, fill=(245, 236, 214), anchor='mm')
        cam.save(os.path.join(WORK, 'f_%04d.png' % f))

    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, '-y', '-framerate', str(FPS), '-i', os.path.join(WORK, 'f_%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', OUT],
                   check=True, capture_output=True)
    print('XONG:', OUT)


def _shadow(cx, w):
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - w, GY - 10, cx + w, GY + 14], fill=(30, 22, 16, 90))
    return sh


if __name__ == '__main__':
    render()
