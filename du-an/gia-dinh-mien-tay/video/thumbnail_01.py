"""Thumbnail tập 01 Hội ăn lẹ (1080x1920): cảnh phòng – Bảo cười đắc ý, 4 đứa quay qua lườm;
chữ to "PICK ELSU / 3 VÁN LIỀN?!", thẻ Elsu x3, con dấu DEFEAT x2.
    python thumbnail_01.py → thumbnail-01.png (+ thumbnail-01.jpg < 2 MB để tải lên YouTube)
"""
import os
import sys
import skia
from PIL import Image

sys.argv = sys.argv[:1]
import hoi_an_le as V  # noqa: E402

DIR = os.path.dirname(os.path.abspath(__file__))
ANH = os.path.join(DIR, '..', 'ui', 'anh')
W, H = 1080, 1920
NAU = 0xFF2B1D14


def anh(f):
    return skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(os.path.join(ANH, f)))


def chu_vien(c, s, x, y, size, col, vien=NAU, w=None, nghieng=0):
    tf = skia.Typeface('Segoe UI', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))
    f = skia.Font(tf, size)
    dai = f.measureText(s)
    if w and dai > w:
        f = skia.Font(tf, size * w / dai); dai = w
    c.save(); c.translate(x, y); c.rotate(nghieng)
    p = skia.Paint(AntiAlias=True, Color=vien, Style=skia.Paint.kStroke_Style, StrokeWidth=size * 0.2,
                   StrokeJoin=skia.Paint.kRound_Join)
    c.drawString(s, -dai / 2, 0, f, p)
    c.drawString(s, -dai / 2, 0, f, skia.Paint(AntiAlias=True, Color=col))
    c.restore()


s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
c = s.getCanvas()
t = 30.6


def rieng(m, X):
    if m == 'bao':
        return dict(bc='cuoi_guong', nghieng=8, tay={-1: (150, 100), 1: (20, 140)})
    return dict(bc='gian', nhin=(0.8 if X < 1630 else -0.8), nghieng=(-8 if X < 1630 else 8))


V.Z_PH, V.X0_PH, V.Y0_PH = 1.5, 1270, 440      # cận hơn video cho mặt to, đọc rõ trên điện thoại
V.phong(c, t, rieng)

# dải chữ trên cùng
c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 520), skia.Paint(Color=0xE6FFF4D6))
chu_vien(c, 'PICK ELSU', 540, 225, 190, 0xFFFFFFFF, w=980)
c.save(); c.rotate(-3, 540, 400)
c.drawRoundRect(skia.Rect.MakeXYWH(70, 300, 940, 170), 30, 30, skia.Paint(AntiAlias=True, Color=0xFFD7262E))
c.drawRoundRect(skia.Rect.MakeXYWH(70, 300, 940, 170), 30, 30,
                skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
c.restore()
chu_vien(c, '3 VÁN LIỀN?!', 540, 440, 140, 0xFFFFD43B, w=880, nghieng=-3)

# thẻ Elsu x3 góc phải
el = anh('elsu-splash.webp')
the = skia.Rect.MakeXYWH(690, 1440, 330, 330)
c.save(); c.rotate(6, the.centerX(), the.centerY())
c.clipRRect(skia.RRect.MakeRectXY(the, 28, 28), doAntiAlias=True)
sw, sh = el.width(), el.height(); k = max(330 / sw, 330 / sh)
c.drawImageRect(el, skia.Rect.MakeXYWH(the.centerX() - sw * k / 2, the.centerY() - sh * k / 2, sw * k, sh * k),
                skia.SamplingOptions(skia.FilterMode.kLinear))
c.restore()
c.save(); c.rotate(6, the.centerX(), the.centerY())
c.drawRoundRect(the, 28, 28, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF, Style=skia.Paint.kStroke_Style, StrokeWidth=14))
c.drawRoundRect(the, 28, 28, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=4))
c.restore()
c.drawCircle(990, 1450, 78, skia.Paint(AntiAlias=True, Color=0xFFD7262E))
c.drawCircle(990, 1450, 78, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=8))
chu_vien(c, 'x3', 990, 1480, 84, 0xFFFFFFFF)

# con dấu DEFEAT x2 đóng xéo góc trái dưới
c.save(); c.rotate(-12, 330, 1620)
r = skia.Rect.MakeXYWH(40, 1530, 580, 180)
c.drawRoundRect(r, 24, 24, skia.Paint(AntiAlias=True, Color=0xF2FFF8EE))
c.drawRoundRect(r, 24, 24, skia.Paint(AntiAlias=True, Color=0xFFD7262E, Style=skia.Paint.kStroke_Style, StrokeWidth=16))
c.drawRoundRect(r.makeInset(22, 22), 14, 14, skia.Paint(AntiAlias=True, Color=0xFFD7262E, Style=skia.Paint.kStroke_Style, StrokeWidth=5))
c.restore()
chu_vien(c, 'DEFEAT x2', 330, 1660, 120, 0xFFD7262E, vien=0xFFFFF8EE, w=500, nghieng=-12)

out = os.path.join(DIR, 'thumbnail-01.png')
s.makeImageSnapshot().save(out, skia.kPNG)
Image.open(out).convert('RGB').save(out[:-4] + '.jpg', quality=90)
print(out)
