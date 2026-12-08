# -*- coding: utf-8 -*-
"""Tách nền ảnh nhân vật Gemini ver2 (nền giấy) theo VIỀN ĐEN ngoài cùng.

ngưỡng tối → lấp vùng sáng chạm mép ảnh = nền → giữ khối lớn nhất (bỏ logo, nhãn "AI").
  python chuyen-dong/tach_nen.py        → nhan-vat/tach-nen/<ten>.png (RGBA cắt sát) + _bang.png
"""
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

DU = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VAO = os.path.join(DU, 'ref', 'character')
RA = os.path.join(DU, 'nhan-vat', 'tach-nen')


def ten_chuan(f):
    """bo_nhu_v2_f38eb323_2K.png → bo_nhu_v2"""
    return re.sub(r'_[0-9a-f]{8}_2K$', '', os.path.splitext(f)[0])


def chan_mep_duoi(a):
    """Thân nhân vật chạm mép dưới (hay gặp ở ảnh Flow) → kẻ thêm 6 hàng: đen dưới thân, màu giấy hai bên,
    để lòng thân không bị coi là nền. Trả mảng cao hơn 6 hàng (cắt bỏ sau khi tách)."""
    giay = np.median(np.r_[a[-1, :40], a[-1, -40:]], axis=0)
    khac = ndimage.binary_opening(np.abs(a[-1] - giay).sum(1) > 60, iterations=3)
    them = np.tile(giay.astype(a.dtype), (6, a.shape[1], 1))
    if khac.sum() > a.shape[1] * 0.04:
        x0, x1 = np.where(khac)[0][[0, -1]]
        them[:, x0:x1 + 1] = 5
    return np.concatenate([a, them], 0)


def tach_mask(a):
    """Mặt nạ nhân vật (bool) của mảng RGB."""
    h = a.shape[0]
    return _tach_mask(chan_mep_duoi(a))[:h]


def _tach_mask(a):
    toi = ndimage.binary_closing(a.sum(2) < 200, iterations=2)
    lab, _ = ndimage.label(~toi)
    mep = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    nv = ndimage.binary_opening(~np.isin(lab, list(mep)), iterations=2)
    lab2, n = ndimage.label(nv)
    lon = np.argmax(ndimage.sum(nv, lab2, range(1, n + 1))) + 1
    return ndimage.binary_fill_holes(lab2 == lon)


def cat(a, mask):
    """Ghép alpha theo mặt nạ rồi cắt sát."""
    im = Image.fromarray(np.dstack([a, mask * 255]).astype('uint8'), 'RGBA')
    return im.crop(im.getbbox())


def tach(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    return cat(a, tach_mask(a))


def chay():
    os.makedirs(RA, exist_ok=True)
    tep = sorted(f for f in os.listdir(VAO) if re.search(r'_v(er)?2', f) and f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')))
    ra = []
    for f in tep:
        im = tach(os.path.join(VAO, f))
        t = ten_chuan(f)
        im.save(os.path.join(RA, t + '.png'))
        ra.append((t, im))
        print('%-18s %4dx%-4d  ← %s' % (t, im.width, im.height, f))
    # bảng xem: cùng chiều cao chuẩn để so tỉ lệ, nền xanh để lộ chỗ tách sót
    H = 420
    cot = 5
    o = 300
    hang = (len(ra) + cot - 1) // cot
    bang = Image.new('RGB', (cot * (o + 10) + 10, hang * (H + 50) + 10), (245, 240, 228))
    d = ImageDraw.Draw(bang)
    f = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 20)
    for i, (t, im) in enumerate(ra):
        x, y = 10 + (i % cot) * (o + 10), 10 + (i // cot) * (H + 50)
        d.rectangle((x, y, x + o, y + H), fill=(40, 170, 90))
        k = min((H - 20) / im.height, (o - 20) / im.width)
        s = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        bang.paste(s, (x + (o - s.width) // 2, y + H - s.height - 10), s)
        d.text((x + 4, y + H + 10), t, font=f, fill=(40, 30, 24))
    p = os.path.join(RA, '_bang.png')
    bang.save(p)
    print(p)


if __name__ == '__main__':
    chay()
