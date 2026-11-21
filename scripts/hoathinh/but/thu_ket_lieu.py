"""THỬ CẢNH KẾT LIỄU ~19s — Ngộ Không hạ Bát Giới (16:9).

Nền mô phỏng mẫu (biển mây + núi lam mờ + cung điện trên vách + sàn gạch).
Có HOOK nạp ảnh nền ngoài: để file du-an/tay-du-ky/_ref/nen-ket-lieu.png (hoặc .jpg)
thì tự dùng làm nền (ráp ảnh AI bạn tạo); không có thì vẽ nền bằng code.

Sửa theo góp ý:
  1) 2 nhân vật QUAY MẶT VÀO NHAU (vũ khí hướng vào trong: Ngộ Không flip=False, Bát Giới flip=True).
  2) PHÂN THÂN hình SAO rõ 5 con, HẠ độ cao cho vừa khung.
  3) Nền: nạp ảnh AI ngoài nếu có.
  4) Bát Giới ĐỠ một đòn (KENG) trước khi bị kết liễu.

Chạy:  python scripts/hoathinh/but/thu_ket_lieu.py
Ra:    du-an/tay-du-ky/output/long/thu-ket-lieu.mp4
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
M = 100
MW, MH = W + 2 * M, H + 2 * M
FPS = 24
DUR = 19.0
NFR = int(DUR * FPS)
GY = int(MH * 0.84)
CXm = M + W / 2
OUT = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'long', 'thu-ket-lieu.mp4')
WORK = os.path.join(ROOT, 'build', 'thu-hoathinh', 'ket-lieu')
NEN_NGOAI = os.path.join(ROOT, 'du-an', 'tay-du-ky', '_ref', 'nen_danh_nhau')   # .png/.jpg
FONT = os.path.join(ROOT, 'fonts', 'BeVietnamPro-SemiBold.ttf')
ROCK = (M + W * 0.74, GY)
AIRY = int(MH * 0.40)          # độ cao bay (HẠ xuống cho vừa khung)


def lerp(a, b, t):
    return a + (b - a) * t


def sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(s, a, b):
    return sm((s - a) / (b - a)) if b > a else (1.0 if s >= b else 0.0)


def pulse(s, a, b):
    return 0.0 if (s < a or s > b) else math.sin((s - a) / (b - a) * math.pi)


def _soft(fn, blur):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay))
    return lay.filter(ImageFilter.GaussianBlur(blur))


# ───────── NỀN ─────────
def load_bg():
    for ext in ('.png', '.jpg', '.jpeg', '.webp'):
        p = NEN_NGOAI + ext
        if os.path.exists(p):
            im = Image.open(p).convert('RGBA').resize((MW, MH), Image.LANCZOS)
            print('NỀN NGOÀI:', p)
            return im
    return make_bg()


def make_bg():
    img = Image.new('RGB', (MW, MH))
    px = img.load()
    top, mid, bot = (188, 192, 198), (240, 216, 174), (240, 222, 184)
    for y in range(GY):
        t = y / GY
        c0, c1, u = (top, mid, t / 0.66) if t < 0.66 else (mid, bot, (t - 0.66) / 0.34)
        row = tuple(round(lerp(c0[i], c1[i], u)) for i in range(3))
        for x in range(MW):
            px[x, y] = row
    img = img.convert('RGBA')
    g = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    sx, sy = int(MW * 0.44), int(MH * 0.38)
    for r, a in ((330, 46), (200, 60), (110, 86)):
        gd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 240, 196, a))
    img = Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(55)))
    # núi lam NHẠT mờ dần (aerial)
    for col, yb, blur, seed in (((176, 182, 200), 0.50, 8, 1), ((158, 164, 188), 0.55, 5, 2)):
        def mt(d, col=col, yb=yb, seed=seed):
            rnd = random.Random(seed)
            pts = [(0, MH)]; x = 0; y0 = int(MH * yb)
            while x <= int(MW * 0.62):
                pts.append((x, y0 - rnd.randint(0, 120))); x += rnd.randint(80, 150)
            pts += [(int(MW * 0.62), MH), (0, MH)]
            d.polygon(pts, fill=col + (255,))
        img = Image.alpha_composite(img, _soft(mt, blur))
    # chùa xa
    def pagoda(d):
        bx, by = int(MW * 0.09), int(MH * 0.40)
        for k in range(3):
            w = 26 - k * 6
            d.polygon([(bx - w - 8, by - k * 22), (bx + w + 8, by - k * 22),
                       (bx + w, by - k * 22 - 14), (bx - w, by - k * 22 - 14)], fill=(150, 130, 110, 230))
    img = Image.alpha_composite(img, _soft(pagoda, 2))
    # biển mây 3 lớp
    for band, n, col, blur, seed in ((0.50, 10, (255, 251, 242), 10, 11), (0.58, 12, (248, 241, 228), 14, 12),
                                     (0.66, 13, (238, 229, 212), 18, 13)):
        def cl(d, band=band, n=n, col=col, seed=seed):
            rnd = random.Random(seed)
            for _ in range(n):
                cx = rnd.randint(-120, MW + 120); cy = int(MH * band) + rnd.randint(-26, 26)
                w = rnd.randint(110, 230)
                d.ellipse([cx - w, cy - w * 0.32, cx + w, cy + w * 0.32], fill=col + (255,))
        img = Image.alpha_composite(img, _soft(cl, blur))
    # cung điện trên vách (phải)
    def cliff(d):
        d.polygon([(int(MW * 0.82), int(MH * 0.46)), (MW, int(MH * 0.44)), (MW, GY),
                   (int(MW * 0.80), GY), (int(MW * 0.86), int(MH * 0.58))], fill=(150, 120, 92, 255))
    img = Image.alpha_composite(img, _soft(cliff, 2))
    d = ImageDraw.Draw(img, 'RGBA')
    px0, py0 = int(MW * 0.90), int(MH * 0.40)
    d.rectangle([px0 - 70, py0, px0 + 70, py0 + 90], fill=(206, 170, 120, 255), outline=(120, 90, 60, 255), width=3)
    d.polygon([(px0 - 100, py0), (px0 + 100, py0), (px0 + 64, py0 - 48), (px0 - 64, py0 - 48)],
              fill=(214, 164, 70, 255), outline=(120, 80, 40, 255))
    d.polygon([(px0 - 118, py0 - 40), (px0 + 118, py0 - 40), (px0 + 90, py0 - 40),
               (px0 + 60, py0 - 70), (px0 - 60, py0 - 70), (px0 - 90, py0 - 40)], fill=(222, 176, 80, 255))
    # sàn gạch
    d.rectangle([0, GY, MW, MH], fill=(224, 202, 158, 255))
    d.line([0, GY, MW, GY], fill=(196, 170, 120, 255), width=4)
    for i in range(-6, 7):
        d.line([CXm + i * 48, GY, CXm + i * 150, MH], fill=(198, 176, 132, 200), width=2)
    for k in range(1, 6):
        yy = GY + (MH - GY) * (k / 6) ** 1.5
        d.line([0, yy, MW, yy], fill=(198, 176, 132, 180), width=2)
    return img


def draw_rock(bg, alpha=255):
    cx, cy = ROCK
    d = ImageDraw.Draw(bg, 'RGBA')
    pts = [(-60, 0), (-70, -46), (-30, -80), (24, -88), (64, -54), (70, -6), (40, 4)]
    d.polygon([(cx + x, cy + y) for x, y in pts], fill=(150, 146, 140, alpha), outline=(96, 92, 88, alpha))
    d.polygon([(cx - 30, cy - 60), (cx + 10, cy - 70), (cx + 4, cy - 40), (cx - 24, cy - 36)], fill=(168, 164, 158, alpha))


def shards(bg, s0, s):
    g = seg(s, s0, s0 + 0.9)
    if g <= 0 or g >= 1:
        return
    cx, cy = ROCK
    d = ImageDraw.Draw(bg, 'RGBA')
    rnd = random.Random(1)
    for i in range(10):
        a = rnd.uniform(-2.6, -0.5); dist = g * rnd.uniform(60, 200)
        x = cx + math.cos(a) * dist; y = cy + math.sin(a) * dist - 120 * g * rnd.random()
        r = rnd.uniform(6, 16) * (1 - g * 0.5)
        d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)],
                  fill=(150, 146, 140, int(255 * (1 - g))), outline=(96, 92, 88, int(255 * (1 - g))))


# ───────── sprite ─────────
_S = {}


def spr(ma, bc, mi, h):
    key = (ma, bc, mi, h)
    if key not in _S:
        NV = V.nap(ma); NV['mat']['bieu_cam'] = bc; NV['mat']['mieng'] = mi
        tmp = os.path.join(WORK, f'_{ma}_{bc}_{mi}.png')
        V.ve(NV, tmp, canvas=(800, 1000), nen=None)
        im = Image.open(tmp).convert('RGBA'); im = im.crop(im.getbbox())
        sc = h / im.height
        _S[key] = im.resize((max(1, round(im.width * sc)), h), Image.LANCZOS)
    return _S[key]


def place(bg, s, cx, feet, ang=0.0, scale=1.0, alpha=255, flip=False):
    im = s.transpose(Image.FLIP_LEFT_RIGHT) if flip else s
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if ang:
        im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        al = im.split()[3].point(lambda v: int(v * alpha / 255)); im = im.copy(); im.putalpha(al)
    bg.alpha_composite(im, (int(cx - im.width / 2), int(feet - im.height)))


def shadow(bg, cx, w, a=90):
    sh = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - w, GY - 9, cx + w, GY + 11], fill=(120, 96, 56, a))
    bg.alpha_composite(sh)


def cloud_feet(bg, cx, cy, sc=1.0):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for dx, dy, w in ((0, 0, 92), (-56, 8, 56), (56, 6, 58), (-24, -8, 48), (32, -6, 46)):
        d.ellipse([cx + dx * sc - w * sc, cy + dy * sc - w * 0.42 * sc,
                   cx + dx * sc + w * sc, cy + dy * sc + w * 0.42 * sc], fill=(255, 255, 255, 240))
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))


def flash(bg, cx, cy, r, a):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 238, a))
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(12)))


def halo(bg, cx, cy, r, a):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 236, 170, a), width=9)
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))


def streak(bg, x0, y0, x1, y1, a, wd=14):
    lay = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
    ImageDraw.Draw(lay).line([x0, y0, x1, y1], fill=(255, 255, 255, a), width=wd)
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))


def spark(bg, cx, cy, g):
    if g <= 0.03:
        return
    d = ImageDraw.Draw(bg, 'RGBA')
    for i in range(8):
        a = i * math.pi / 4 + 0.3
        r = 70 * g
        d.line([cx, cy, cx + math.cos(a) * r, cy + math.sin(a) * r], fill=(255, 236, 120, int(255 * g)), width=5)
    star(d, cx, cy, 24 * g, (255, 248, 200))


def star(d, x, y, r, col):
    pts = []
    for i in range(10):
        ang = math.pi / 5 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    d.polygon(pts, fill=col + (255,), outline=(60, 44, 20, 255))


def boom(bg, cx, cy, txt, g):
    if g <= 0.02:
        return
    d = ImageDraw.Draw(bg, 'RGBA')
    ft = ImageFont.truetype(FONT, int(56 * (0.6 + 0.6 * g)))
    for ox in (-3, 3):
        for oy in (-3, 3):
            d.text((cx + ox, cy + oy), txt, font=ft, fill=(40, 20, 10, int(255 * g)), anchor='mm')
    d.text((cx, cy), txt, font=ft, fill=(255, 212, 60, int(255 * g)), anchor='mm')


def caption(cam, txt):
    d = ImageDraw.Draw(cam, 'RGBA')
    ft = ImageFont.truetype(FONT, 33)
    tb = d.textbbox((0, 0), txt, font=ft); tw = tb[2] - tb[0]
    d.rectangle([W / 2 - tw / 2 - 18, H - 84, W / 2 + tw / 2 + 18, H - 40], fill=(20, 16, 14, 150))
    d.text((W / 2, H - 62), txt, font=ft, fill=(245, 236, 214), anchor='mm')


def render():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bg0 = load_bg()
    NG = spr('ngo-khong', 'quyet', 'o', 190)
    BG = spr('bat-gioi', 'quyet', 'o', 205)
    xL, xR = M + W * 0.32, M + W * 0.60
    cx0 = M + W * 0.42                         # tâm trên không
    bxg = ROCK[0] - 120                        # chỗ Bát Giới đứng đỡ

    for f in range(NFR):
        s = f / FPS
        fr = bg0.copy()
        shx = shy = 0.0; zoom = 1.0; cap = None

        if s < 4.0:
            draw_rock(fr)
        else:
            shards(fr, 4.0, s)

        if s < 2.5:                                    # GIÁP MẶT (quay mặt vào nhau)
            cap = 'Ngộ Không quyết hạ Bát Giới!'
            shadow(fr, xL, 58); shadow(fr, xR, 66)
            place(fr, NG, xL + 4 * math.sin(s * 2), GY + 4, flip=False)    # gậy hướng PHẢI (vào trong)
            place(fr, BG, xR - 4 * math.sin(s * 2), GY + 4, flip=True)     # bừa hướng TRÁI (vào trong)
        elif s < 4.8:                                  # LAO → VĂNG VỠ ĐÁ
            cap = 'Một gậy trời giáng!'
            p = seg(s, 2.5, 3.5); ngx = lerp(xL, M + W * 0.52, p)
            nga = 20 * pulse(s, 3.3, 3.9)
            if 3.1 < s < 3.6:
                streak(fr, xL, GY - 110, ngx, GY - 110, 150)
            kb = seg(s, 3.7, 4.2)
            bx = lerp(M + W * 0.60, ROCK[0] - 40, kb); bby = GY + 4 - 120 * math.sin(kb * math.pi); bga = -150 * kb
            shadow(fr, ngx, 58)
            place(fr, NG, ngx, GY + 4, ang=nga, flip=False)
            place(fr, BG, bx, bby, ang=bga, flip=True)
            if 3.9 < s < 4.3:
                flash(fr, ROCK[0], GY - 50, 110, int(200 * pulse(s, 3.9, 4.3)))
                shx = random.uniform(-16, 16); shy = random.uniform(-10, 10); zoom = 1.1
                boom(fr, ROCK[0], GY - 150, 'RẦM!', pulse(s, 3.9, 4.5))
        elif s < 8.0:                                  # CƯỠI MÂY LÊN
            cap = 'Cân đẩu vân — lên cao!'
            p = seg(s, 5.0, 7.6); ny = lerp(GY + 4, AIRY, p); bob = math.sin(s * 3) * 4
            shadow(fr, cx0, 58 * (1 - p) + 8, int(90 * (1 - p)))
            cloud_feet(fr, cx0, ny + 36 + bob, sc=lerp(1.0, 1.25, p))
            place(fr, NG, cx0, ny + bob, flip=False, scale=lerp(1.0, 0.92, p))
            place(fr, BG, ROCK[0] - 40, GY + 6, ang=74, flip=True, scale=0.96)   # nằm
        elif s < 11.0:                                 # PHÂN THÂN SAO (rõ 5, hạ thấp)
            cap = 'Phân thân — Tề Thiên trận!'
            cloud_feet(fr, cx0, AIRY + 34, sc=1.25)
            # Bát Giới lồm cồm dậy ở cuối
            getup = seg(s, 10.2, 11.0)
            place(fr, BG, bxg, GY + 6, ang=lerp(74, 0, getup), flip=True, scale=0.96)
            R = 158
            for i in range(5):
                ang = -math.pi / 2 + i * (2 * math.pi / 5)          # 5 đỉnh pentagon/sao
                g = seg(s, 8.0 + i * 0.1, 8.9 + i * 0.1)
                if g <= 0:
                    continue
                tx = cx0 + math.cos(ang) * R * g; ty = AIRY + math.sin(ang) * R * g
                halo(fr, tx, ty - 58, 54 * g, int(150 * g))
                place(fr, NG, tx, ty, scale=0.72, alpha=int(255 * g), flip=(math.cos(ang) < 0))
            place(fr, NG, cx0, AIRY, flip=False, scale=0.8)
        elif s < 12.9:                                 # GOM → BỔ NHÀO 1 → BÁT GIỚI ĐỠ (KENG)
            cap = 'Bát Giới giơ bừa đỡ đòn!'
            gather = seg(s, 11.0, 11.5); R = 158 * (1 - gather)
            if gather < 1:
                for i in range(5):
                    ang = -math.pi / 2 + i * (2 * math.pi / 5)
                    place(fr, NG, cx0 + math.cos(ang) * R, AIRY + math.sin(ang) * R,
                          scale=0.72, alpha=int(255 * (1 - gather)), flip=(math.cos(ang) < 0))
            dive = seg(s, 11.6, 12.2); dx = lerp(cx0, bxg + 30, dive); dy = lerp(AIRY, GY - 150, dive)
            if 0.1 < dive < 1:
                streak(fr, cx0, AIRY, dx, dy, 160, 14)
            recoil = seg(s, 12.2, 12.9)
            # Bát Giới trụ đỡ, lùi nhẹ
            place(fr, BG, lerp(bxg, bxg - 24, pulse(s, 12.2, 12.9)), GY + 6, flip=True)
            # Ngộ Không chạm rồi bật ngược lên
            ny2 = lerp(GY - 150, AIRY + 40, recoil) if recoil > 0 else dy
            place(fr, NG, lerp(dx, cx0, recoil), ny2, flip=False, scale=0.9)
            if 12.1 < s < 12.5:
                spark(fr, bxg + 20, GY - 150, pulse(s, 12.1, 12.5))
                flash(fr, bxg + 20, GY - 150, 70, int(150 * pulse(s, 12.1, 12.5)))
                shx = random.uniform(-10, 10)
                boom(fr, bxg + 20, GY - 250, 'KENG!', pulse(s, 12.1, 12.6))
        elif s < 16.3:                                 # GỒNG → BỔ NHÀO 2 (KẾT LIỄU)
            cap = 'Nhưng gậy thứ hai...'
            place(fr, BG, bxg, GY + 6, flip=True)
            wind = seg(s, 12.9, 13.9)
            ny = lerp(AIRY + 40, AIRY - 20, wind)
            dive = seg(s, 14.0, 14.9); dx = lerp(cx0, bxg + 30, dive); dy = lerp(ny, GY + 2, dive)
            if 0.1 < dive < 1:
                streak(fr, cx0, ny, dx, dy, 180, 18)
            if dive < 1:
                place(fr, NG, dx, dy, flip=False, scale=lerp(0.9, 1.0, dive))
            else:
                place(fr, NG, bxg + 85, GY + 4, flip=True)
            if 14.7 < s < 15.3:
                flash(fr, bxg + 30, GY - 60, 195, int(235 * pulse(s, 14.7, 15.3)))
                shx = random.uniform(-22, 22); shy = random.uniform(-22, 22); zoom = 1.16
                boom(fr, bxg + 30, GY - 170, 'CHAN!', pulse(s, 14.7, 15.6))
            if s > 15.1:
                for i in range(4):
                    flash(fr, bxg - 10 + i * 40, GY - 40 - (s - 15.1) * 20, 26, int(120 * pulse(s, 15.1, 16.3)))
        else:                                          # KẾT
            cap = 'Một gậy, định thắng bại!'
            place(fr, BG, bxg + 30, GY + 6, ang=80, flip=True, scale=0.96)
            shadow(fr, bxg + 85, 58)
            place(fr, NG, bxg + 85, GY + 4 - 2 * math.sin(s * 3), flip=True)

        cw, ch = W / zoom, H / zoom
        cxc, cyc = CXm + shx, M + H / 2 + shy
        cam = fr.crop((int(cxc - cw / 2), int(cyc - ch / 2), int(cxc + cw / 2), int(cyc + ch / 2))).resize((W, H), Image.LANCZOS).convert('RGB')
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
