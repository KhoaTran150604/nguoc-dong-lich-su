"""THỬ ĐÁNH NHAU ~30s — Ngộ Không vs Trư Bát Giới (16:9).

Nhân vật NHỎ (nền chiếm khung, đúng phong cách tham chiếu). Đánh nhau KHÔNG vẽ từng khung:
dash-clash (flash+sao+rung màn+zoom-punch) · cuộn khói ẩu đả (onomatopoeia) · vung vũ khí (xoay)
· phân thân (nhân bản sprite) · bụi/mảnh.
Chạy:  python scripts/hoathinh/but/thu_danh_khi_heo.py
Ra:    du-an/tay-du-ky/output/long/thu-danh-khi-heo.mp4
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
M = 90                         # lề cho rung/zoom
MW, MH = W + 2 * M, H + 2 * M
FPS = 24
DUR = 30.0
NFR = int(DUR * FPS)
GY = int(MH * 0.80)            # mặt đất (toạ độ canvas lớn)
CXm = M + W / 2
OUT = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'long', 'thu-danh-khi-heo.mp4')
WORK = os.path.join(ROOT, 'build', 'thu-hoathinh', 'danh-khi-heo')
FONT = os.path.join(ROOT, 'fonts', 'BeVietnamPro-SemiBold.ttf')


def lerp(a, b, t):
    return a + (b - a) * t


def sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(s, a, b):
    return sm((s - a) / (b - a)) if b > a else (1.0 if s >= b else 0.0)


def pulse(s, a, b):
    """0→1→0 trong [a,b]."""
    if s < a or s > b:
        return 0.0
    return math.sin((s - a) / (b - a) * math.pi)


# ───────── NỀN (painterly, bản thật = ảnh AI) ─────────
def make_bg():
    img = Image.new('RGB', (MW, MH))
    px = img.load()
    top, mid, bot = (224, 196, 150), (236, 214, 168), (210, 190, 150)
    water = int(GY * 0.78)
    for y in range(GY):
        t = y / GY
        c0, c1, u = (top, mid, t / 0.6) if t < 0.6 else (mid, bot, (t - 0.6) / 0.4)
        row = tuple(round(lerp(c0[i], c1[i], u)) for i in range(3))
        for x in range(MW):
            px[x, y] = row
    d = ImageDraw.Draw(img, 'RGBA')
    # mây mềm
    cl = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    rnd = random.Random(7)
    for _ in range(6):
        cx, cy, w = rnd.randint(0, MW), rnd.randint(50, 180), rnd.randint(80, 150)
        cd.ellipse([cx - w, cy - w * 0.38, cx + w, cy + w * 0.38], fill=(255, 250, 238, 230))
    img = Image.alpha_composite(img.convert('RGBA'), cl.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img, 'RGBA')
    # thành trì xa (silhouette ấm)
    def wall(dd):
        dd.rectangle([M + 40, int(MH * 0.30), M + 520, water], fill=(176, 150, 110, 255))
        for bx in range(M + 40, M + 520, 46):
            dd.rectangle([bx, int(MH * 0.30), bx + 8, int(MH * 0.30) + 14], fill=(176, 150, 110, 255))
        dd.polygon([(M + 150, int(MH * 0.30)), (M + 410, int(MH * 0.30)),
                    (M + 360, int(MH * 0.20)), (M + 200, int(MH * 0.20))], fill=(150, 92, 64, 255))
    img = Image.alpha_composite(img, _soft(wall, 2))
    d = ImageDraw.Draw(img, 'RGBA')
    # dải nước
    d.rectangle([0, water, MW, GY], fill=(150, 174, 160, 255))
    for _ in range(40):
        rx, ry = random.Random(_).randint(0, MW), random.Random(_ * 3).randint(water + 6, GY - 6)
        d.line([rx, ry, rx + 24, ry], fill=(190, 206, 196, 160), width=2)
    # cây liễu phải
    def tree(dd):
        dd.ellipse([MW - 360, int(MH * 0.12), MW - 120, int(MH * 0.42)], fill=(196, 196, 110, 255))
        dd.ellipse([MW - 260, int(MH * 0.20), MW - 60, int(MH * 0.46)], fill=(180, 184, 100, 255))
    img = Image.alpha_composite(img, _soft(tree, 3))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, GY, MW, MH], fill=(224, 200, 150, 255))
    d.rectangle([0, GY, MW, GY + 5], fill=(196, 168, 120, 255))
    return img


def _soft(fn, blur):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay))
    return lay.filter(ImageFilter.GaussianBlur(blur))


# ───────── sprite (NHỎ) ─────────
_S = {}


def spr(ma, bc, mi, h):
    key = (ma, bc, mi)
    if key not in _S:
        NV = V.nap(ma)
        NV['mat']['bieu_cam'] = bc
        NV['mat']['mieng'] = mi
        tmp = os.path.join(WORK, f'_{ma}_{bc}_{mi}.png')
        V.ve(NV, tmp, canvas=(800, 1000), nen=None)
        im = Image.open(tmp).convert('RGBA')
        im = im.crop(im.getbbox())
        s = h / im.height
        _S[key] = im.resize((max(1, round(im.width * s)), h), Image.LANCZOS)
    return _S[key]


def place(bg, s, cx, feet, ang=0.0, scale=1.0, alpha=255, flip=False):
    im = s
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if ang:
        im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        al = im.split()[3].point(lambda v: int(v * alpha / 255))
        im = im.copy(); im.putalpha(al)
    bg.alpha_composite(im, (int(cx - im.width / 2), int(feet - im.height)))


def shadow(bg, cx, w, a=90):
    sh = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - w, GY - 9, cx + w, GY + 11], fill=(90, 70, 40, a))
    bg.alpha_composite(sh)


def dust_ball(bg, cx, cy, r, t, seed=0):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    for i in range(9):
        a = t * 3 + i * 0.7
        rr = r * (0.7 + 0.3 * rnd.random())
        x = cx + math.cos(a) * r * 0.5
        y = cy + math.sin(a) * r * 0.4
        d.ellipse([x - rr, y - rr * 0.9, x + rr, y + rr * 0.9], fill=(236, 224, 198, 235))
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    # sao + nắm đấm thò ra
    d2 = ImageDraw.Draw(bg, 'RGBA')
    for i in range(3):
        a = t * 5 + i * 2.1
        x = cx + math.cos(a) * r * 1.05
        y = cy + math.sin(a) * r * 0.8
        star(d2, x, y, 16, (255, 214, 70))
    # nắm đấm trắng
    fx = cx + math.cos(t * 7) * r
    fy = cy + math.sin(t * 7) * r * 0.7
    d2.ellipse([fx - 12, fy - 12, fx + 12, fy + 12], fill=(255, 255, 255, 255))
    d2.ellipse([fx - 14, fy - 14, fx + 14, fy + 14], outline=(40, 34, 30, 255), width=3)


def star(d, x, y, r, col):
    pts = []
    for i in range(10):
        ang = math.pi / 5 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    d.polygon(pts, fill=col + (255,), outline=(60, 44, 20, 255))


def flash(bg, cx, cy, r, a):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 240, a))
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))


def streak(bg, x0, x1, y, a):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    ImageDraw.Draw(lay).line([x0, y, x1, y], fill=(255, 255, 255, a), width=10)
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))


def boom(bg, cx, cy, txt, g):
    if g <= 0.02:
        return
    d = ImageDraw.Draw(bg, 'RGBA')
    sz = int(54 * (0.6 + 0.6 * g))
    ft = ImageFont.truetype(FONT, sz)
    for ox in (-3, 3):
        for oy in (-3, 3):
            d.text((cx + ox, cy + oy), txt, font=ft, fill=(40, 20, 10, int(255 * g)), anchor='mm')
    d.text((cx, cy), txt, font=ft, fill=(255, 212, 60, int(255 * g)), anchor='mm')


def caption(cam, txt, a=255):
    d = ImageDraw.Draw(cam, 'RGBA')
    ft = ImageFont.truetype(FONT, 33)
    tb = d.textbbox((0, 0), txt, font=ft); tw = tb[2] - tb[0]
    d.rectangle([W / 2 - tw / 2 - 18, H - 84, W / 2 + tw / 2 + 18, H - 40], fill=(20, 16, 14, int(150 * a / 255)))
    d.text((W / 2, H - 62), txt, font=ft, fill=(245, 236, 214, a), anchor='mm')


def render():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bg0 = make_bg()
    NG = spr('ngo-khong', 'quyet', 'o', 196)       # NHỎ
    BG = spr('bat-gioi', 'quyet', 'o', 210)
    HNG, HBG = 196, 210
    xL, xR = M + W * 0.34, M + W * 0.66

    for f in range(NFR):
        s = f / FPS
        fr = bg0.copy()
        shx = shy = 0.0
        zoom = 1.0
        cap = None

        # vị trí mặc định (bob)
        ngx, bgx = xL, xR
        nga = bga = 0.0
        ng_a = bg_a = 255
        show_ng = show_bg = True
        clones = []

        if s < 3.0:                                   # FACE-OFF
            cap = 'Ngộ Không đại chiến Trư Bát Giới!'
            ngx = xL - 6 * math.sin(s * 2)
            bgx = xR + 6 * math.sin(s * 2)
        elif s < 5.2:                                 # DASH → CLASH
            p = (s - 3.0) / 1.3
            if s < 4.3:
                ngx = lerp(xL, CXm - 60, sm(p)); bgx = lerp(xR, CXm + 60, sm(p))
                if p > 0.2:
                    streak(fr, xL, ngx, GY - HNG * 0.6, 150); streak(fr, xR, bgx, GY - HBG * 0.6, 150)
            else:
                k = pulse(s, 4.3, 5.2)
                ngx = CXm - 60 - 40 * k; bgx = CXm + 60 + 40 * k
            if 4.25 < s < 4.55:
                flash(fr, CXm, GY - 90, 120, int(210 * pulse(s, 4.25, 4.55)))
                shx = random.uniform(-14, 14); shy = random.uniform(-14, 14); zoom = 1.12
                boom(fr, CXm, GY - 150, 'BỐP!', pulse(s, 4.25, 4.7))
        elif s < 9.0:                                 # CUỘN KHÓI ẨU ĐẢ
            cap = 'Trời long đất lở, đánh ba trăm hiệp!'
            show_ng = show_bg = False
            dust_ball(fr, CXm, GY - 80, 92, s, seed=3)
            if int(s * 2) % 2 == 0:
                boom(fr, CXm + 120, GY - 180, random.choice(['BỐP!', 'CHÁT!', 'HỰ!']), 0.9)
            shx = random.uniform(-6, 6); shy = random.uniform(-6, 6)
        elif s < 12.5:                                # BÁT GIỚI VUNG BỪA → NGỘ KHÔNG BẬT
            p = seg(s, 9.0, 9.6)
            bgx = lerp(CXm + 70, CXm + 40, p)
            bga = -26 * pulse(s, 9.6, 10.4)            # vung bừa
            if 9.9 < s < 10.2:
                flash(fr, CXm, GY - 90, 90, int(150 * pulse(s, 9.9, 10.2)))
                shx = random.uniform(-10, 10)
                boom(fr, CXm, GY - 160, 'VÙ!', pulse(s, 9.9, 10.4))
            kb = seg(s, 10.2, 11.4)                     # Ngộ Không văng trái + lảo đảo
            ngx = lerp(CXm - 60, xL - 30, kb); nga = -22 * kb * (1 - seg(s, 11.4, 12.3))
            bgx = CXm + 40
        elif s < 16.0:                                # PHÂN THÂN
            cap = 'Lão Tôn — phân thân!'
            ngx = xL - 30
            g = seg(s, 12.8, 13.8)
            offs = [-150, -40, 90, 200]
            for i, dx in enumerate(offs):
                gg = seg(s, 12.8 + i * 0.18, 13.8 + i * 0.18)
                if gg > 0:
                    cxc = lerp(ngx, CXm + dx, gg)
                    clones.append((cxc, lerp(0.6, 0.94, gg), int(255 * gg), math.sin((s + i) * 3) * 4))
            bgx = CXm + 60
        elif s < 20.0:                                # BẦY KHỈ VÂY → KHÓI
            cap = 'Năm con vây đánh một!'
            show_ng = show_bg = False
            dust_ball(fr, CXm + 40, GY - 80, 100, s, seed=8)
            for i in range(3):
                boom(fr, CXm - 120 + i * 160, GY - 200 + (i % 2) * 40, 'BỐP!', 0.8)
            shx = random.uniform(-7, 7); shy = random.uniform(-5, 5)
        elif s < 23.5:                                # BÁT GIỚI XOAY BỪA PHẢN ĐÒN
            cap = 'Bát Giới xoay bừa phản đòn!'
            bgx = CXm + 30
            bga = (s - 20) * 520 % 360                  # xoay tít
            spin = pulse(s, 20.2, 22.0)
            if spin > 0.1:
                flash(fr, CXm + 30, GY - 90, 130 * spin, int(120 * spin))
            # khỉ văng ra tứ phía rồi poof
            for i, dx in enumerate([-220, -90, 110, 240]):
                gg = 1 - seg(s, 20.3 + i * 0.1, 21.3 + i * 0.1)
                if gg > 0.02:
                    clones.append((CXm + dx * (1 - gg) * 1.4 + 30, 0.9 * gg, int(255 * gg), 0))
            show_ng = False
        elif s < 27.0:                                # CLASH CUỐI
            if s < 24.6:
                ngx = lerp(xL, CXm - 55, seg(s, 23.5, 24.6)); bgx = lerp(CXm + 30, CXm + 55, seg(s, 23.5, 24.6))
                if s > 23.8:
                    streak(fr, xL, ngx, GY - HNG * 0.6, 160)
            else:
                k = pulse(s, 24.6, 27.0)
                ngx = CXm - 55 - 50 * k; bgx = CXm + 55 + 50 * k
            if 24.5 < s < 24.95:
                flash(fr, CXm, GY - 90, 170, int(230 * pulse(s, 24.5, 24.95)))
                shx = random.uniform(-20, 20); shy = random.uniform(-20, 20); zoom = 1.15
                boom(fr, CXm, GY - 150, 'CHAN!', pulse(s, 24.5, 25.3))
        else:                                         # ĐỨNG THỞ
            cap = 'Bất phân thắng bại!'
            ngx = xL + 8 * math.sin(s * 3); bgx = xR - 8 * math.sin(s * 3)

        # vẽ nhân vật
        nbob = math.sin(s * 3.1) * 3
        if show_ng:
            shadow(fr, ngx, 60, ng_a - 20 if ng_a < 255 else 90)
            place(fr, NG, ngx, GY + 4 + nbob, ang=nga, alpha=ng_a)
        for cx, sc, al, cb in clones:
            shadow(fr, cx, 54 * sc, int(al * 0.35))
            place(fr, NG, cx, GY + 4 + cb, scale=sc, alpha=al)
        if show_bg:
            shadow(fr, bgx, 66, 90)
            place(fr, BG, bgx, GY + 4 + math.sin(s * 2.7) * 3, ang=bga)

        # CAMERA: cửa sổ an toàn + rung + zoom-punch
        cw, ch = W / zoom, H / zoom
        cxc = CXm + shx; cyc = M + H / 2 + shy
        box = (int(cxc - cw / 2), int(cyc - ch / 2), int(cxc + cw / 2), int(cyc + ch / 2))
        cam = fr.crop(box).resize((W, H), Image.LANCZOS).convert('RGB')
        if cap:
            caption(cam, cap)
        cam.save(os.path.join(WORK, 'f_%04d.png' % f))

    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, '-y', '-framerate', str(FPS), '-i', os.path.join(WORK, 'f_%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', OUT],
                   check=True, capture_output=True)
    print('XONG:', OUT)


if __name__ == '__main__':
    render()
