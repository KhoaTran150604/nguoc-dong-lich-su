# -*- coding: utf-8 -*-
"""Thumbnail dọc 1080x1920 cho Short 04–08 — MỖI TẬP MỘT KIỂU RIÊNG (khác 01 chia đôi+?, 02 hào quang, 03 bàn tay Phật):
04 vòng 9 đầu lâu vây Sa Tăng · 05 ngựa trắng + bóng RỒNG · 06 poster đối đầu VS · 07 ba bóng biến hình · 08 trái tim vỡ.
Góc dưới-trái chip #Du Ký n + tên NV (tránh góc trên-trái bị UI Short che).
Chạy: PYTHONUTF8=1 python scripts/hoathinh/but/thumb_short04_08.py [4 5 6 7 8]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
import short_dl as E
from short02 import W, H, ROOT, font, sprite, silhouette, paste_mid, soft_shadow, bg_duongxa, bg_toi

OUT = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'banner')

def nv(bg, ma, bc, mi, x, h, y=0.9, flip=False, drop=()):
    soft_shadow(bg, int(W * x), int(H * y), w=int(h * 0.22), a=90)
    paste_mid(bg, sprite(ma, bc, mi, h=h, flip=flip, drop=drop), int(W * x), int(H * y))

def t04():
    bg = bg_toi()
    E.p_dau_lau(bg, 0.0, x=0.5, y=0.50, r=320, n=9)
    nv(bg, 'sa-tang', 'quyet', 'mim', 0.5, 700, y=0.92)
    return bg, ('9 CÁI', 'ĐẦU LÂU?'), 'SA TĂNG'

def t05():
    bg = bg_duongxa(off=120)
    E.p_rong(bg, 0.15, x=0.62, y=0.40, s=1.5, bong=True)
    nv(bg, 'bach-long-ma', 'hien', 'mim', 0.5, 600, y=0.92)
    return bg, ('THÁI TỬ', 'RỒNG?'), 'BẠCH LONG MÃ'

def t06():
    bg = Image.new('RGBA', (W, H), (40, 96, 150, 255)); d = ImageDraw.Draw(bg)
    d.polygon([(W * 0.62, 0), (W, 0), (W, H), (W * 0.38, H)], fill=(214, 112, 48, 255))
    d.line([(W * 0.62, 0), (W * 0.38, H)], fill=(255, 240, 205, 255), width=14)
    E.p_bot(bg, 0.3)
    nv(bg, 'long-vuong', 'ngac', 'o', 0.27, 520, y=0.92)
    nv(bg, 'ngo-khong', 'cuoi_nham', 'cuoi_to', 0.75, 500, y=0.92, flip=True)
    f = font(150); d = ImageDraw.Draw(bg)
    tw = d.textlength('VS', font=f)
    d.text(((W - tw) / 2, H * 0.33), 'VS', font=f, fill=(255, 226, 110), stroke_width=10, stroke_fill=(24, 16, 20))
    return bg, ('VUA BIỂN CẢ', 'BỊ BẮT NẠT?'), 'LONG VƯƠNG'

def t07():
    bg = E.make_bg('lib:01', 0)
    d = ImageDraw.Draw(bg, 'RGBA')
    for i, (x, col, ten) in enumerate([(0.18, (176, 136, 206), 'CÔ GÁI'), (0.50, (140, 110, 180), 'BÀ LÃO'), (0.82, (110, 86, 150), 'ÔNG LÃO')]):
        s = silhouette(sprite('bach-cot-tinh', h=360, flip=i == 2, drop=('vu_khi',)), col=col)
        paste_mid(bg, s, int(W * x), int(H * 0.62))
        f = font(70); lab = str(i + 1); tw = d.textlength(lab, font=f)
        d.text((W * x - tw / 2, H * 0.62 - 250), lab, font=f, fill=(255, 240, 205), stroke_width=6, stroke_fill=(24, 16, 20))
        f2 = font(28); tw = d.textlength(ten, font=f2)
        d.rounded_rectangle([W * x - tw / 2 - 10, H * 0.62 - 60, W * x + tw / 2 + 10, H * 0.62 - 20], radius=8, fill=(40, 26, 50, 230))
        d.text((W * x - tw / 2, H * 0.62 - 56), ten, font=f2, fill=(255, 240, 205))
    nv(bg, 'bach-cot-tinh', 'cuoi_nham', 'cuoi', 0.5, 470, y=0.95)
    return bg, ('3 LẦN', 'LỪA'), 'BẠCH CỐT TINH'

def t08():
    bg = E.make_bg('lib:03', 0)
    E.p_tim(bg, 0.75, x=0.5, y=0.38, vo=True)
    nv(bg, 'nu-vuong', 'buon', 'buon', 0.26, 450, y=0.93)
    nv(bg, 'duong-tang', 'hien', 'mim', 0.77, 420, y=0.93, flip=True)
    return bg, ('CÓ ĐỘNG', 'LÒNG?'), 'NỮ VƯƠNG'

def lam(so):
    bg, (l1, l2), ten = {4: t04, 5: t05, 6: t06, 7: t07, 8: t08}[so]()
    im = bg.convert('RGB').resize((1080, 1920), Image.LANCZOS).convert('RGBA')
    d = ImageDraw.Draw(im)

    def chu(text, cy, sz, col, vien=10):
        f = font(sz); tw = d.textlength(text, font=f)
        while tw > 1000:
            sz -= 8; f = font(sz); tw = d.textlength(text, font=f)
        d.text(((1080 - tw) / 2, cy), text, font=f, fill=col, stroke_width=vien, stroke_fill=(24, 16, 20))
    chu(l1, 230, 150, (255, 226, 110))
    chu(l2, 400, 170, (255, 255, 255))
    f = font(54); tag = '#Du Ký %d' % so
    tw = d.textlength(tag, font=f)
    d.rounded_rectangle([50, 1680, 50 + tw + 50, 1790], radius=24, fill=(150, 40, 36, 245))
    d.text((75, 1700), tag, font=f, fill=(255, 240, 205))
    d.text((50 + tw + 80, 1700), ten, font=f, fill=(255, 240, 205), stroke_width=6, stroke_fill=(24, 16, 20))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'short%02d-thumbnail-doc.png' % so)
    im.convert('RGB').save(p); print('XONG →', p)
    return p

if __name__ == '__main__':
    ps = [lam(int(a)) for a in (sys.argv[1:] or [4, 5, 6, 7, 8])]
    th = [Image.open(p).resize((270, 480)) for p in ps]
    g = Image.new('RGB', (270 * len(th), 480)); [g.paste(t, (i * 270, 0)) for i, t in enumerate(th)]
    g.save(os.path.join(ROOT, 'build', 'thu-hoathinh', 'xem-thumb.jpg'), quality=75)
