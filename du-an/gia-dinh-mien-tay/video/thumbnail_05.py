"""Thumbnail tập 05 "Mười con khô" (1080x1920) – kiểu STICKER (như 02/04), chữ chỉ ở phần trên, từ y ≥ 330 (luật 5c):
MƯỜI CON KHÔ (trắng) + nhãn đỏ "SAO ĐỨT THẲNG BĂNG?" · Má cầm kéo cán đỏ lườm · Thanh gãi đầu · nong khô có con bị cắt
· Mực ngậm khô gặm dở. Không chữ phía dưới.
    python thumbnail_05.py → thumbnail-05.png (+ .jpg)
"""
import os
import sys
import skia
from PIL import Image

DIR = os.path.dirname(os.path.abspath(__file__))
for d in ('storyboard', 'ui', 'nhan-vat'):
    sys.path.insert(0, os.path.join(DIR, '..', d))
from nhan_vat import ve_nv, NV, VI_TRI_TAY as VI  # noqa: E402
import tap05 as T5  # noqa: E402
import tap02 as dc  # noqa: E402
from thumbnail_02 import sticker, chu, nen, NAU  # noqa: E402

W, H = 1080, 1920
s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
c = s.getCanvas()
nen(c)

sticker(c, lambda k: chu(k, 'MƯỜI CON KHÔ', 540, 520, 170, 0xFFFFFFFF, w=980), goc=-4, tam=(540, 460), vien=18)


def nhan(k):
    r = skia.Rect.MakeXYWH(110, 580, 860, 170)
    k.drawRoundRect(r, 40, 40, skia.Paint(AntiAlias=True, Color=0xFFD7262E))
    k.drawRoundRect(r, 40, 40, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
    chu(k, 'SAO ĐỨT THẲNG BĂNG?', 540, 705, 100, 0xFFFFD43B, w=800)


sticker(c, nhan, goc=3, tam=(540, 665), vien=18)


def ma(k):
    sc = 820 / NV['ma']['T']
    ve_nv(k, 'ma', 280, 1760, scale=sc, L=5.0, tt=dict(bc='lau_ca', nhin=0.7))
    dc.non_la(k, 280, 1760, NV['ma']['T'], NV['ma']['dau'], sc, L=5.0)
    T5.keo(k, 185, 1440, 1.5, goc=-100, L=5)


def thanh(k):
    ve_nv(k, 'bao', 810, 1760, scale=780 / NV['bao']['T'], L=5.0,
          tt=dict(bc='so', tay_kieu='gai_gay', cam_dt=False, nhin=-0.7, nghieng=5))


def nong(k):
    o = ['nguyen', 'nguyen', 'dau', 'nguyen', 'nguyen', 'nguyen', 'nguyen', 'nguyen', 'duoi', 'nguyen']
    T5.nong_tren(k, 600, 1620, 200, o, L=4.5, co=[1, 0.95, 1.18, 1, 0.97, 1, 0.96, 1, 1, 0.98])
    x2, y2 = T5.vi_tri_o(600, 1620, 200)[2]
    x8, y8 = T5.vi_tri_o(600, 1620, 200)[8]
    for x, y, dy in ((x2, y2, 5), (x8, y8, 5)):
        k.drawLine(x - 40, y + dy, x + 40, y + dy, skia.Paint(AntiAlias=True, Color=0xFFD7262E, StrokeWidth=10,
                                                            Style=skia.Paint.kStroke_Style))


sticker(c, ma, goc=-5, tam=(280, 1320))
sticker(c, thanh, goc=5, tam=(810, 1320))
sticker(c, nong, goc=-3, tam=(600, 1620))
sticker(c, lambda k: T5.muc_ngang(k, 930, 1760, 1.5, huong=-1, pha=0.3, ngam='gam', L=5), goc=4, tam=(930, 1660))

out = os.path.join(DIR, 'thumbnail-05.png')
s.makeImageSnapshot().save(out, skia.kPNG)
Image.open(out).convert('RGB').save(out[:-4] + '.jpg', quality=90)
print(out)
