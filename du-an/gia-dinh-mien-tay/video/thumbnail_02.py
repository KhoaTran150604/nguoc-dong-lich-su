"""Thumbnail tập 02 Đôi dép cho Má (1080x1920) – KIỂU STICKER (người dùng chọn 30/11):
mỗi món là 1 sticker cắt theo dáng: viền trắng dày + nét nâu mỏng ngoài + bóng phẳng lệch (không blur), hơi nghiêng.
Nền phẳng vàng chấm bi. Má khóc nén lau mắt · Thanh cười nhe răng giơ đôi dép mới · 2 ổ bánh mì · chữ ĐÔI DÉP / CHO MÁ.
    python thumbnail_02.py → thumbnail-02.png (+ .jpg < 2 MB)
"""
import os
import sys
import numpy as np
import skia
from PIL import Image
from scipy.ndimage import distance_transform_edt

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'storyboard'))
import sb_04 as S  # noqa: E402
from sb_04 import dc, NV  # noqa: E402

W, H = 1080, 1920
NAU = 0xFF2B1D14
TF = skia.Typeface('Segoe UI', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))


def lop(ve):
    """vẽ 1 món lên lớp trong suốt → ảnh."""
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    s.getCanvas().clear(0)
    ve(s.getCanvas())
    return s.makeImageSnapshot()


def _mau_lop(mask, rgba):
    a = np.zeros((H, W, 4), np.uint8)
    a[mask] = rgba
    return skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)


def sticker(c, ve, goc=0.0, tam=(540, 960), vien=22):
    """viền trắng cắt theo dáng tính bằng khoảng cách (EDT) – nhanh hơn Dilate của skia rất nhiều."""
    img = lop(ve)
    alpha = img.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3] > 8
    d = distance_transform_edt(~alpha)
    trang = _mau_lop(d <= vien, (255, 255, 255, 255))
    nau = _mau_lop(d <= vien + 5, (107, 84, 70, 255))
    bong = _mau_lop(d <= vien + 5, (0, 0, 0, 56))                    # premul: đen 22% (bóng phẳng, không blur)
    c.save(); c.rotate(goc, *tam)
    c.drawImage(bong, 10, 14)
    c.drawImage(nau, 0, 0)
    c.drawImage(trang, 0, 0)
    c.drawImage(img, 0, 0)
    c.restore()


def chu(c, s, x, y, size, col, vien=NAU, w=None):
    f = skia.Font(TF, size)
    dai = f.measureText(s)
    if w and dai > w:
        f = skia.Font(TF, size * w / dai); dai = w
    c.drawString(s, x - dai / 2, y, f, skia.Paint(AntiAlias=True, Color=vien, Style=skia.Paint.kStroke_Style,
                                                  StrokeWidth=size * 0.16, StrokeJoin=skia.Paint.kRound_Join))
    c.drawString(s, x - dai / 2, y, f, skia.Paint(AntiAlias=True, Color=col))


def nen(c):
    c.clear(0xFFFFD86B)
    p = skia.Paint(AntiAlias=True, Color=0xFFFFE79E)
    for j, y in enumerate(range(-40, H + 80, 110)):
        for x in range(-40 + 55 * (j % 2), W + 80, 110):
            c.drawCircle(x, y, 20, p)


def nguoi(ma, X, G, cao, tt):
    s = cao / NV[ma]['T']
    return lambda c: S.nv(c, ma, X, tt, G=G, s=s, bong=False)


def thanh_giu_dep(c):
    s = 860 / NV['bao_hs']['T']
    S.nv(c, 'bao_hs', 830, dict(bc='vui', tay_kieu='buong', tay={-1: (80, 10)}), G=1640, s=s, bong=False)
    dc.doi_dep_moi(c, 560, 1190, 1.0, L=5)                        # chìa đôi dép mới về phía Má (ngang bụng, không che mặt)


s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
c = s.getCanvas()
nen(c)

# tựa: ĐÔI DÉP (chữ sticker) + nhãn đỏ CHO MÁ
sticker(c, lambda k: chu(k, 'ĐÔI DÉP', 540, 300, 230, 0xFFFFFFFF, w=940), goc=-4, tam=(540, 240), vien=18)


def nhan_cho_ma(k):
    r = skia.Rect.MakeXYWH(220, 350, 640, 200)
    k.drawRoundRect(r, 40, 40, skia.Paint(AntiAlias=True, Color=0xFFD7262E))
    k.drawRoundRect(r, 40, 40, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
    chu(k, 'CHO MÁ', 540, 500, 150, 0xFFFFD43B, w=560)


sticker(c, nhan_cho_ma, goc=3, tam=(540, 450), vien=18)

# Má khóc nén lau mắt (trái) · Thanh cười giơ đôi dép mới (phải)
sticker(c, nguoi('ma', 270, 1620, 900, dict(bc='khoc_nen', nghieng=6, tay={-1: (150, 150)})), goc=-5, tam=(270, 1200))
sticker(c, thanh_giu_dep, goc=5, tam=(830, 1200))

# 2 ổ bánh mì + nhãn nhỏ
sticker(c, lambda k: (dc.banh_mi(k, 330, 1740, 1.0, L=5, goc=8), dc.banh_mi(k, 360, 1800, 1.0, L=5, goc=-6)),
        goc=-8, tam=(340, 1770))


def nhan_nhin(k):
    r = skia.Rect.MakeXYWH(560, 1700, 470, 150)
    k.drawRoundRect(r, 30, 30, skia.Paint(AntiAlias=True, Color=0xFF2F7FD0))
    k.drawRoundRect(r, 30, 30, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=8))
    chu(k, 'NHỊN ĂN SÁNG', 795, 1770, 64, 0xFFFFFFFF, w=420)
    chu(k, '4 NGÀY', 795, 1832, 56, 0xFFFFD43B, w=300)


sticker(c, nhan_nhin, goc=-6, tam=(795, 1775), vien=16)

out = os.path.join(DIR, 'thumbnail-02.png')
s.makeImageSnapshot().save(out, skia.kPNG)
Image.open(out).convert('RGB').save(out[:-4] + '.jpg', quality=90)
print(out)
