"""Thumbnail tập 03 "Má mà kiếm ra là biết tay Má!" (1080x1920) – KIỂU KHUNG HẺM CHIBI (luật #15):
2 dòng chữ trên (dòng 1 trắng IN HOA, dòng 2 đỏ) + toàn cảnh phòng Thanh + VẬT MẤU CHỐT khoanh đỏ + "!".
Gag điểm mù: khăn đỏ treo ngay hông Thanh, Thanh ngó trần gãi đầu; Má đứng cửa cầm roi mây nheo mắt.
    python thumbnail_03.py → thumbnail-03.png (+ .jpg)
"""
import os
import sys
import skia
from PIL import Image

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'storyboard'))
import sb_tap03b as S  # noqa: E402

PT, hu = S.PT, S.hu
W, H = 1080, 1920
NAU = 0xFF2B1D14
TF = skia.Typeface('Segoe UI', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))


def chu(c, s, x, y, size, col, vien=NAU, w=None):
    f = skia.Font(TF, size)
    dai = f.measureText(s)
    if w and dai > w:
        f = skia.Font(TF, size * w / dai); dai = w
    c.drawString(s, x - dai / 2, y, f, skia.Paint(AntiAlias=True, Color=vien, Style=skia.Paint.kStroke_Style,
                                                  StrokeWidth=size * 0.2, StrokeJoin=skia.Paint.kRound_Join))
    c.drawString(s, x - dai / 2, y, f, skia.Paint(AntiAlias=True, Color=col))


s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
c = s.getCanvas()

# cảnh: lia vô vùng ghế – Thanh – cửa, chừa trần nhà phía trên cho chữ
cx, cy = PT.P(0.62, 1.0, 3.25)
S.cam(c, cx=cx, cy=cy - 110, z=1.32)
S.ma_va(c, (1.14, 3.55), dict(bc='lau_ca', nhin=-0.6))
S.cap(c, dua=10)
r = S.nv(c, 'bao_hs', (0.50, 2.90), dict(bc='cuoi_guong', tay_kieu='gai_gay', nhin=0.5, dau_dy=-0.03, nghieng=-8))
kx, ky = PT.P(0.22, 0.72, 3.08)          # chỗ khăn đỏ trên quai cặp
S.ra(c)

# khoanh đỏ quanh khăn + mũi tên + "!"
X, Y = S.S(kx, ky)
vong = skia.Paint(AntiAlias=True, Color=0xFFE02424, Style=skia.Paint.kStroke_Style, StrokeWidth=16)
c.drawOval(skia.Rect.MakeXYWH(X - 120, Y - 150, 240, 280), skia.Paint(AntiAlias=True, Color=0xFFFFFFFF, Style=skia.Paint.kStroke_Style, StrokeWidth=28))
c.drawOval(skia.Rect.MakeXYWH(X - 120, Y - 150, 240, 280), vong)
S.mui_ten(c, [(X - 300, Y + 420), (X - 290, Y + 250), (X - 150, Y + 120)], col=0xFFE02424)
hu.icon(c, '?', *S.S(*r['dau'])[:1], S.S(*r['dau'])[1] - 40, 1.6)

# chữ: dải nền nâu đậm phía trên
c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 430), skia.Paint(AntiAlias=True, Color=0xEE2B1D14))
chu(c, 'KIẾM HOÀI KHÔNG THẤY', 540, 175, 110, 0xFFFFFFFF, w=980)
chu(c, 'Má mà kiếm ra là…', 540, 340, 120, 0xFFFF5A3C, vien=0xFFFFFFFF, w=940)

# nhãn dưới
r2 = skia.Rect.MakeXYWH(140, 1650, 800, 170)
c.drawRoundRect(r2, 40, 40, skia.Paint(AntiAlias=True, Color=0xFFFFD43B))
c.drawRoundRect(r2, 40, 40, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
chu(c, 'BIẾT TAY MÁ!', 540, 1775, 110, 0xFFD7262E, vien=0xFFFFFFFF, w=720)

out = os.path.join(DIR, 'thumbnail-03.png')
s.makeImageSnapshot().save(out, skia.kPNG)
Image.open(out).convert('RGB').save(out[:-4] + '.jpg', quality=90)
print(out)
