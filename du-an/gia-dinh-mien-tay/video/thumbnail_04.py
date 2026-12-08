"""Thumbnail tập 04 "13 bậc thang" (1080x1920) – KIỂU STICKER như tập 02 (người dùng chọn 02/12, bỏ màn hình điện thoại):
nền vàng chấm bi · chữ GIẢ BỘ HỌC sticker + nhãn đỏ MÁ CÒN 13 BẬC · Má bưng dĩa xoài nheo mắt · Thanh liếc ngang giả ngoan
· dĩa xoài sticker + nhãn xanh KỊP GIẤU KHÔNG?!
    python thumbnail_04.py → thumbnail-04.png (+ .jpg)
"""
import os
import sys
import skia
from PIL import Image

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'storyboard'))
import sb_tap04 as S  # noqa: E402
from thumbnail_02 import sticker, chu, nen, NAU  # noqa: E402  (import chạy lại file 02 → ra lại thumbnail-02, vô hại)

T4, ve_nv, NV, VI = S.T4, S.ve_nv, S.NV, S.VI_TRI_TAY
W, H = 1080, 1920


def nguoi(ma, x, chan, cao, tt, sau=None):
    def ve(c):
        ve_nv(c, ma, x, chan, scale=cao / NV[ma]['T'], L=5.0, tt=tt)
        if sau:
            sau(c)
    return ve


def dia_tren_tay(c):
    hx, hy = VI['ma'][1]
    T4.dia_xoai(c, hx + 30, hy - 10, s=1.25, L=4)


s = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
c = s.getCanvas()
nen(c)

sticker(c, lambda k: chu(k, 'GIẢ BỘ HỌC', 540, 300, 210, 0xFFFFFFFF, w=960), goc=-4, tam=(540, 240), vien=18)


def nhan_13(k):
    r = skia.Rect.MakeXYWH(150, 350, 780, 200)
    k.drawRoundRect(r, 40, 40, skia.Paint(AntiAlias=True, Color=0xFFD7262E))
    k.drawRoundRect(r, 40, 40, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
    chu(k, 'MÁ CÒN 13 BẬC', 540, 498, 130, 0xFFFFD43B, w=700)


sticker(c, nhan_13, goc=3, tam=(540, 450), vien=18)

# Má bưng dĩa xoài, nheo mắt (trái) · Thanh liếc ngang giả ngoan (phải)
sticker(c, nguoi('ma', 290, 1640, 900, dict(bc='lau_ca', tay_kieu='buong', tay={1: (70, 20)}, nhin=0.6), dia_tren_tay),
        goc=-5, tam=(290, 1200))
sticker(c, nguoi('bao', 820, 1640, 860, dict(bc='lau_ca', tay_kieu='buong', cam_dt=False, nhin=-0.6, nghieng=4)),
        goc=5, tam=(820, 1200))


def nhan_kip(k):
    r = skia.Rect.MakeXYWH(250, 1700, 580, 150)
    k.drawRoundRect(r, 30, 30, skia.Paint(AntiAlias=True, Color=0xFF2F7FD0))
    k.drawRoundRect(r, 30, 30, skia.Paint(AntiAlias=True, Color=NAU, Style=skia.Paint.kStroke_Style, StrokeWidth=8))
    chu(k, 'KỊP GIẤU KHÔNG?!', 540, 1800, 80, 0xFFFFFFFF, w=520)


sticker(c, nhan_kip, goc=-4, tam=(540, 1775), vien=16)

out = os.path.join(DIR, 'thumbnail-04.png')
s.makeImageSnapshot().save(out, skia.kPNG)
Image.open(out).convert('RGB').save(out[:-4] + '.jpg', quality=90)
print(out)
