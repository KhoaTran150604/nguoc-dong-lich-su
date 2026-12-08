# -*- coding: utf-8 -*-
"""Thumbnail dọc Short 03 (1080x1920): bàn tay Phật khổng lồ, Ngộ Không nhỏ xíu giữa lòng bàn tay, "THOÁT ĐƯỢC KHÔNG?".
Kiểu RIÊNG tập 3 (không chia đôi + ?, không hào quang đổ bóng).  Chạy: PYTHONUTF8=1 python scripts/hoathinh/but/thumb_short03.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
import short03 as T
from short02 import W, H, ROOT, font, sprite, paste_mid, bg_thientinh

os.makedirs(T.WORK, exist_ok=True)
bg = bg_thientinh(off=200)
d = ImageDraw.Draw(bg, 'RGBA')
for k in range(0, 360, 20):                                   # tia toả FLAT sau bàn tay
    import math
    a = math.radians(k); cx, cy = W / 2, H * 0.55
    d.polygon([(cx, cy), (cx + math.cos(a) * 900, cy + math.sin(a) * 900),
               (cx + math.cos(a + 0.1) * 900, cy + math.sin(a + 0.1) * 900)], fill=(252, 214, 120, 40))
top = T.ban_tay(bg, W // 2, int(H * 0.95), 520)
nk = sprite('ngo-khong', 'ngac', 'o', h=170)
paste_mid(bg, nk, W // 2, int(top + 30))

im = bg.convert('RGB').resize((1080, 1920), Image.LANCZOS).convert('RGBA')
d = ImageDraw.Draw(im)

def chu(text, cy, sz, col, vien=10):
    f = font(sz); tw = d.textlength(text, font=f); x = (1080 - tw) / 2
    d.text((x, cy), text, font=f, fill=col, stroke_width=vien, stroke_fill=(24, 16, 20))

chu('THOÁT ĐƯỢC', 230, 150, (255, 226, 110))
chu('KHÔNG?', 400, 170, (255, 255, 255))
d.rounded_rectangle([60, 1660, 1020, 1800], radius=28, fill=(150, 40, 36, 240))
chu('NGỘ KHÔNG · VÒNG KIM CÔ', 1690, 64, (255, 240, 205), vien=4)
out = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'banner', 'short03-thumbnail-doc.png')
im.convert('RGB').save(out); print('XONG →', out)
