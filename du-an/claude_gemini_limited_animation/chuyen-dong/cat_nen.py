# -*- coding: utf-8 -*-
"""Cắt tấm ghép nhiều nền của Gemini thành từng nền + xoá chữ nhãn ở góc trên trái mỗi ô.

Ô được tách theo đường kẻ tối giữa các ô. Chữ nhãn (đen, đậm) bị xoá bằng cách kéo dài hàng điểm ảnh
ngay dưới nhãn lên trên (giữ được nét dọc như song cửa, cột). Ra ref/landscape-sach/<ma>_<ten>.png 1920×1080.

  python chuyen-dong/cat_nen.py
"""
import os

import numpy as np
from PIL import Image

DU = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VAO = os.path.join(DU, 'ref', 'landscape')
RA = os.path.join(DU, 'ref', 'landscape-sach')
CO = (1920, 1080)

# (tấm, hàng, cột trong hàng, mã, tên) – mã theo nội dung thật, không theo nhãn Gemini ghi
O = [
    ('n1_n2_n4_n7.png', 0, 0, 'n1', 'san_nha_sang'),
    ('n1_n2_n4_n7.png', 0, 1, 'n2', 'giuong_tre'),
    ('n1_n2_n4_n7.png', 1, 0, 'n4', 'vuon_rau'),
    ('n1_n2_n4_n7.png', 1, 1, 'n7', 'nha_chong'),
    ('các_canh_con_lai.png', 0, 0, 'n3', 'san_thung'),
    ('các_canh_con_lai.png', 0, 1, 'n6', 'san_cong_mo'),
]


def _vach(a, truc):
    """Vị trí các đường kẻ tối chạy suốt ảnh theo trục (0 = hàng ngang, 1 = cột dọc)."""
    sang = a.mean(2).mean(1 - truc)
    n = sang.size
    giua = [i for i in range(int(n * 0.2), int(n * 0.8)) if sang[i] < 60]
    if not giua:
        return []
    nhom, cur = [], [giua[0]]
    for i in giua[1:]:
        if i - cur[-1] <= 2:
            cur.append(i)
        else:
            nhom.append(cur)
            cur = [i]
    nhom.append(cur)
    return [(g[0], g[-1]) for g in nhom]


def _o(a, hang, cot):
    h, w = a.shape[:2]
    vh = _vach(a, 0)
    ngang = [(0, vh[0][0])] + [(vh[0][1] + 1, h)] if vh else [(0, h)]
    y0, y1 = ngang[hang]
    dai = a[y0:y1]
    vc = _vach(dai, 1)
    doc, x = [], 0
    for c0, c1 in vc:
        doc.append((x, c0))
        x = c1 + 1
    doc.append((x, w))
    x0, x1 = doc[cot]
    return a[y0:y1, x0:x1].copy()


def _xoa_nhan(o):
    """Nhãn chữ đen nằm trong ~11% chiều cao trên cùng, bắt đầu từ mép trái."""
    h, w = o.shape[:2]
    y1 = int(h * 0.115)
    den = (o[:y1, :, :].max(2) < 70)
    cot = np.where(den.any(0))[0]
    if cot.size == 0:
        return o
    x1, i = cot[0], 0
    for c in cot:                                     # chữ liền nhau, khoảng trống giữa chữ < 30px
        if c - x1 > 30:
            break
        x1 = c
    x1 = min(w, x1 + 8)
    mau = o[y1 + 2:y1 + 3, :x1].astype(float)
    o[:y1 + 2, :x1] = np.repeat(mau, y1 + 2, axis=0).astype(o.dtype)
    return o


def main():
    os.makedirs(RA, exist_ok=True)
    cache = {}
    for tam, hang, cot, ma, ten in O:
        if tam not in cache:
            cache[tam] = np.asarray(Image.open(os.path.join(VAO, tam)).convert('RGB'))
        o = _xoa_nhan(_o(cache[tam], hang, cot))
        o = o[3:-3, 3:-3]                              # bỏ vệt viền kẻ còn sót
        ra = os.path.join(RA, f'{ma}_{ten}.png')
        Image.fromarray(o).resize(CO, Image.LANCZOS).save(ra)
        print(ma, ten, o.shape[1], 'x', o.shape[0], '→', ra)


if __name__ == '__main__':
    main()
