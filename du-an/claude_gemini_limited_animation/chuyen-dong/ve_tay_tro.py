# -*- coding: utf-8 -*-
"""Vẽ bàn tay CHỈ TRỎ (ngón trỏ duỗi, 3 ngón co, ngón cái ôm) bằng code, cùng màu da + viền đen với
`phong-cach/mau/ban-tay-mau.png`. Ra `phong-cach/mau/ban-tay-tro.png` (nền trong, ngón chỉ sang PHẢI).
ban_tay.tay('tro', ...) đọc file này.

  python chuyen-dong/ve_tay_tro.py
"""
import os

from PIL import Image, ImageDraw

DU = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RA = os.path.join(DU, 'phong-cach', 'mau', 'ban-tay-tro.png')
S = 4                                   # vẽ to gấp 4 rồi thu nhỏ cho mượt
DA = (247, 226, 222)                    # màu da lấy từ tay mẫu
VIEN = (16, 12, 12)
NET = 7                                 # viền ngoài (px ở cỡ 1x)

# khối: ('hop', x0, y0, x1, y1, bo góc) | ('ngon', (xa, ya), (xb, yb), bán kính)
KHOI = [
    ('hop', -10, 112, 96, 200, 10),                     # cổ tay (mép trái cắt thẳng như tay mẫu)
    ('hop', 58, 76, 226, 224, 48),                      # lòng bàn tay
    ('ngon', (220, 104), (408, 98), 21),                # ngón trỏ duỗi
    ('ngon', (214, 144), (290, 148), 19),               # 3 ngón co, lồi thành 3 đốt
    ('ngon', (208, 178), (280, 182), 18),
    ('ngon', (198, 210), (262, 212), 16),
    ('ngon', (150, 96), (262, 76), 17),                 # ngón cái nằm trên ngón trỏ
]
NET_TRONG = [
    [(160, 112), (206, 106), (250, 94)],                # dưới ngón cái
    [(236, 163), (268, 165), (294, 164)],               # kẽ ngón co
    [(228, 196), (256, 198), (278, 197)],
    [(140, 190), (160, 174)],                           # nếp lòng bàn tay
]
X0, Y0, X1, Y1 = -10 - NET, 50 - NET, 429 + NET, 226 + NET


def ve():
    w, h = (X1 - X0) * S, (Y1 - Y0) * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = lambda x, y: ((x - X0) * S, (y - Y0) * S)

    def to(k, them, mau):
        if k[0] == 'hop':
            _, a, b, c, e, r = k
            d.rounded_rectangle((*q(a - them, b - them), *q(c + them, e + them)), (r + them) * S, fill=mau)
        else:
            _, A, B, r = k
            rr = (r + them) * S
            d.line((*q(*A), *q(*B)), fill=mau, width=int(2 * rr))
            for P in (A, B):
                x, y = q(*P)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=mau)

    for k in KHOI:
        to(k, NET, VIEN)
    for k in KHOI:
        to(k, 0, DA)
    lw = int(4.2 * S)
    for pts in NET_TRONG:
        d.line([q(*p) for p in pts], fill=VIEN, width=lw, joint='curve')
        for p in (pts[0], pts[-1]):
            x, y = q(*p)
            d.ellipse((x - lw / 2, y - lw / 2, x + lw / 2, y + lw / 2), fill=VIEN)
    # cắt thẳng mép cổ tay bên trái (như tay mẫu): xoá phần viền thừa
    d.rectangle((0, 0, (0 - X0) * S, h), fill=(0, 0, 0, 0))
    im = im.resize((w // S, h // S), Image.LANCZOS).crop(((0 - X0), 0, w // S, h // S))
    W_, H_ = im.size
    mui = ((429 - 0) / W_, (98 - Y0) / H_)
    long_ = ((160 - 0) / W_, (144 - Y0) / H_)
    return im, mui, long_


if __name__ == '__main__':
    im, mui, long_ = ve()
    im.save(RA)
    print(RA, im.size, 'mui=(%.3f, %.3f) long=(%.3f, %.3f)' % (*mui, *long_))
