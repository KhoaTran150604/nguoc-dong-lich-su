"""Thumbnail tập 01 Hội ăn lẹ (1080x1920): cảnh đám giỗ – hội ăn lẹ ăn lia lịa, Ngoại đứng sau;
chữ to "ĐÁM GIỖ / NHÀ ÔNG SÁU", nhãn "HỘI ĂN LẸ!" (người dùng: không đưa Elsu lên thumbnail/tiêu đề).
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
t = 13.4                                          # cảnh hội ăn lẹ ăn lia lịa giữa đám giỗ (Ngoại đứng sau)
V.khung(c, t)

# dải chữ trên cùng (che nhãn có sẵn trong khung)
c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 520), skia.Paint(Color=0xEEFFF4D6))
chu_vien(c, 'ĐÁM GIỖ', 540, 235, 210, 0xFFFFFFFF, w=900)
c.save(); c.rotate(-3, 540, 400)
c.drawRoundRect(skia.Rect.MakeXYWH(70, 300, 940, 170), 30, 30, skia.Paint(AntiAlias=True, Color=0xFFD7262E))
c.drawRoundRect(skia.Rect.MakeXYWH(70, 300, 940, 170), 30, 30,
                skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
c.restore()
chu_vien(c, 'NHÀ ÔNG SÁU', 540, 440, 140, 0xFFFFD43B, w=860, nghieng=-3)

# nhãn "HỘI ĂN LẸ" đóng xéo dưới
c.save(); c.rotate(-8, 540, 1740)
r = skia.Rect.MakeXYWH(170, 1650, 740, 170)
c.drawRoundRect(r, 30, 30, skia.Paint(AntiAlias=True, Color=0xFF2F7FD0))
c.drawRoundRect(r, 30, 30, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
c.restore()
chu_vien(c, 'HỘI ĂN LẸ!', 540, 1790, 130, 0xFFFFFFFF, w=640, nghieng=-8)

out = os.path.join(DIR, 'thumbnail-01.png')
s.makeImageSnapshot().save(out, skia.kPNG)
Image.open(out).convert('RGB').save(out[:-4] + '.jpg', quality=90)
print(out)
