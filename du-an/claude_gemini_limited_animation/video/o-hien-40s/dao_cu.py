# -*- coding: utf-8 -*-
"""Đạo cụ Ở HIỀN vẽ bằng Bộ Bút (phẳng, viền đều, nét rung): bánh đa, củ khoai."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'hoathinh', 'but'))
import numpy as np  # noqa: E402
import skia  # noqa: E402
from PIL import Image  # noqa: E402
from but import Buc, cong, elip  # noqa: E402

SC = 2


def _buc(w, h):
    b = Buc(w, h, nen=None, D=dict(ngoai=4.5, trong=3.0, ct=2.2), scale=SC)
    b.rung = (5, 0.5)
    b.phang = True
    return b


def _anh(b, w, h):
    arr = np.array(b.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))
    return Image.fromarray(arr, 'RGBA').resize((w, h), Image.LANCZOS)


def banh_da(r=46):
    """Bánh đa vừng nhìn nghiêng nhẹ (elip dẹt) + chấm vừng đen."""
    w, h = int(r * 2 + 16), int(r * 1.2 + 16)
    b = _buc(w, h)
    cx, cy = w / 2, h / 2
    b.khoi(elip(cx, cy, r, r * 0.55), '#DDAE63')
    rng = np.random.default_rng(3)
    for _ in range(16):
        a, d = rng.uniform(0, 2 * np.pi), rng.uniform(0.1, 0.8)
        b.to(elip(cx + np.cos(a) * r * d, cy + np.sin(a) * r * 0.55 * d, 2.4, 1.4, np.degrees(a)), '#2A2018')
    b.chot_vien()
    return _anh(b, w, h)


def cu_khoai(L=64):
    """Củ khoai lang: thân thuôn hai đầu, vỏ tím đỏ, rễ nhỏ."""
    w, h = int(L + 20), int(L * 0.55 + 16)
    b = _buc(w, h)
    cx, cy = w / 2, h / 2
    hl = L / 2
    than = cong([(cx - hl, cy + 2, 0), (cx - hl * 0.5, cy - L * 0.22), (cx + hl * 0.4, cy - L * 0.24),
                 (cx + hl, cy - 2, 0), (cx + hl * 0.4, cy + L * 0.22), (cx - hl * 0.5, cy + L * 0.2)])
    b.khoi(than, '#9A4A62')
    b.net([(cx - hl * 0.3, cy - L * 0.06), (cx - hl * 0.05, cy - L * 0.1)], 'ct')
    b.net([(cx + hl * 0.15, cy + L * 0.08), (cx + hl * 0.4, cy + L * 0.04)], 'ct')
    b.chot_vien()
    return _anh(b, w, h)
