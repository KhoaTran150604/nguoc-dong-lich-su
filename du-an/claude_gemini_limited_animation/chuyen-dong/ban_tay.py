# -*- coding: utf-8 -*-
"""Bàn tay ảo – lấy THẲNG từ ảnh mẫu người dùng `phong-cach/mau/ban-tay-mau.png` (chốt 24/11/2026).

Chỉ có bàn tay ngắn đến cổ tay, không cánh tay. Tay hiện dần ngay cạnh nhân vật rồi rút đi (mờ dần),
không thò từ mép khung vào.

  'chi' : tay trái mẫu, lòng bàn tay mở, ngón duỗi → dùng để CHỈ / giới thiệu nhân vật (ngón = mũi tên).
  'do'  : tay phải mẫu, ngửa lòng → dùng để ĐỠ đạo cụ (đặt vật lên lòng bàn tay rồi chuyển).
  'tro' : tay CHỈ TRỎ (ngón trỏ duỗi) vẽ bằng code `ve_tay_tro.py` → chỉ ra cửa, chỉ đồ vật, chỉ chỗ cụ thể.

  tay(kieu, rong, huong)  → (ảnh RGBA, điểm mũi (x, y), điểm lòng (x, y))
      rong  : bề ngang bàn tay (px)
      huong : 'phai' | 'trai' – chiều ngón tay chỉ tới (mẫu gốc: 'chi' chỉ sang phải, 'do' chỉ sang trái)
      xoay  : độ, quay thêm (dương = ngược chiều kim đồng hồ), vd chỉ chéo xuống
"""
import os
from functools import lru_cache

import numpy as np
from PIL import Image
from scipy import ndimage

DU = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MAU = os.path.join(DU, 'phong-cach', 'mau', 'ban-tay-mau.png')


@lru_cache(None)
def _cat():
    """Tách 2 bàn tay khỏi nền đen: mảng da sáng → lấp lỗ (nét chỉ tay) → nới thêm viền đen."""
    a = np.asarray(Image.open(MAU).convert('RGB')).astype(int)
    da = ndimage.binary_fill_holes(ndimage.binary_closing(a.sum(2) > 360, iterations=3))
    lab, n = ndimage.label(da)
    to = sorted(range(1, n + 1), key=lambda i: -(lab == i).sum())[:2]
    ra = {}
    for i in to:
        m = ndimage.binary_dilation(lab == i, iterations=7)      # viền đen dày ~6px quanh tay
        ys, xs = np.where(m)
        im = Image.fromarray(np.dstack([a, m * 255]).astype('uint8'), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
        ra['chi' if xs.mean() < a.shape[1] / 2 else 'do'] = im
    tro = os.path.join(DU, 'phong-cach', 'mau', 'ban-tay-tro.png')
    if os.path.exists(tro):
        ra['tro'] = Image.open(tro).convert('RGBA')
    return ra


# điểm mũi ngón và điểm giữa lòng, theo tỉ lệ khung đã cắt (đo trên ảnh mẫu)
DIEM = {
    'chi': dict(mui=(1.0, 0.30), long=(0.62, 0.50), huong='phai'),
    'do': dict(mui=(0.0, 0.62), long=(0.50, 0.42), huong='trai'),
    'tro': dict(mui=(0.984, 0.289), long=(0.367, 0.532), huong='phai'),     # số in ra từ ve_tay_tro.py
}


def tay(kieu='chi', rong=120, huong=None, xoay=0.0):
    im = _cat()[kieu]
    d = DIEM[kieu]
    k = rong / im.width
    im = im.resize((rong, max(1, int(im.height * k))), Image.LANCZOS)
    mui = [d['mui'][0] * im.width, d['mui'][1] * im.height]
    lg = [d['long'][0] * im.width, d['long'][1] * im.height]
    if huong and huong != d['huong']:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        mui[0], lg[0] = im.width - mui[0], im.width - lg[0]
    if xoay:
        w0, h0 = im.size
        im = im.rotate(xoay, resample=Image.BICUBIC, expand=True)
        c, s = np.cos(np.radians(xoay)), np.sin(np.radians(xoay))

        def q(p):
            x, y = p[0] - w0 / 2, p[1] - h0 / 2
            return [x * c + y * s + im.width / 2, -x * s + y * c + im.height / 2]
        mui, lg = q(mui), q(lg)
    return im, tuple(mui), tuple(lg)


if __name__ == '__main__':
    bang = Image.new('RGBA', (900, 300), (245, 240, 228, 255))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(bang)
    for j, (k, h, x) in enumerate([('chi', 'phai', 0), ('chi', 'trai', 0), ('chi', 'phai', -35), ('do', 'trai', 0), ('do', 'phai', 0)]):
        im, m, lg = tay(k, 150, h, x)
        ox, oy = 20 + j * 175, 60
        bang.alpha_composite(im, (ox, oy))
        for p, c in ((m, 'red'), (lg, 'blue')):
            dr.ellipse((ox + p[0] - 5, oy + p[1] - 5, ox + p[0] + 5, oy + p[1] + 5), fill=c)
        dr.text((ox, 20), f'{k} {h} {x}', fill='black')
    p = os.path.join(DU, 'video', 'o-hien-40s', 'work', 'ban_tay_thu.png')
    bang.convert('RGB').save(p)
    print(p)
