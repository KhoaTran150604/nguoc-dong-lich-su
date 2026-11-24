# -*- coding: utf-8 -*-
"""Bàn tay ảo (người kể) vẽ bằng Bộ Bút: màu phẳng, viền đều, nét rung tay.

Dáng chuẩn: tay CHỈ XUỐNG, cánh tay đi vào từ mép trên. Khi dựng cảnh thì xoay ảnh theo hướng cần.
  ve_tay('chi') → bàn tay chỉ (ngón trỏ duỗi)
  ve_tay('cam') → bàn tay cầm (ngón trỏ + ngón cái chụm lại để nhón vật)
Trả (ảnh PIL RGBA, điểm mũi (x, y) theo px ảnh) — điểm mũi là đầu ngón chỉ / chỗ nhón vật.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'hoathinh', 'but'))
import skia  # noqa: E402
from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402
from but import Buc, hop, tron, elip, thanh, gop  # noqa: E402

DA = '#F3CDA6'      # da tay
AO = '#4E5D7A'      # tay áo người kể (chàm nhạt)
CO_TAY = '#EDE3CC'  # cổ tay áo
W, H, SC = 320, 600, 2


def _buc(dai):
    b = Buc(W, H + dai, nen=None, D=dict(ngoai=7.0, trong=4.5, ct=3.2), scale=SC)
    b.rung = (5, 0.5)
    b.phang = True
    return b


def _anh(b, dai):
    img = b.sf.makeImageSnapshot()
    arr = np.array(img.toarray(colorType=skia.kRGBA_8888_ColorType))
    return Image.fromarray(arr, 'RGBA').resize((W, H + dai), Image.LANCZOS)


def ve_tay(kieu='chi', dai=0):
    """dai: nối thêm tay áo phía trên (px) để cánh tay luôn chạm mép trên khung."""
    b = _buc(dai)
    b.c.translate(0, dai)
    ao = hop(98, -30 - dai, 222, 245, 16)
    co = hop(92, 212, 228, 262, 14)
    b.khoi(ao, AO)
    if kieu == 'chi':
        long = hop(104, 250, 216, 380, 40)
        gap = [tron(126, 382, 20), tron(154, 388, 20)]
        tro = thanh((190, 350), (190, 500), 22)
        cai = elip(104, 322, 15, 30, -8)
        b.khoi(gop(long, cai, tro, *gap), DA)
        b.net([(140, 370), (141, 396)], 'ct')
        b.net([(176, 486), (190, 494), (204, 486)], 'ct', thuon=False)
        mui = (190, 522)
    else:
        long = hop(104, 250, 216, 372, 40)
        gap = [tron(x, 380, 21) for x in (124, 150, 176, 198)]
        b.khoi(gop(long, *gap), DA)
        for x in (137, 163, 188):
            b.net([(x, 366), (x, 392)], 'ct')
        b.khoi(elip(150, 338, 44, 14, 6), DA, vien='ct', dang=False)
        mui = (160, 400)
    b.khoi(co, CO_TAY)
    b.chot_vien()
    return _anh(b, dai), (mui[0], mui[1] + dai)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'ban_tay_thu.png'
    a, _ = ve_tay('chi')
    c, _ = ve_tay('cam')
    sheet = Image.new('RGBA', (W * 2 + 40, H), (60, 110, 170, 255))
    sheet.alpha_composite(a, (0, 0))
    sheet.alpha_composite(c, (W + 40, 0))
    sheet.save(out)
    print(out)
