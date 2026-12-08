# -*- coding: utf-8 -*-
"""Thumbnail "Ở hiền" theo style kênh Bảnh Tỏn (phong-cach/thumbnail-banh-ton.md):
nhân vật chibi to ở tiền cảnh + viền trắng sticker, cảm xúc mạnh, tựa đỏ to mép trên, dải giấy câu hỏi,
nền cảnh truyện mờ + sương trắng nửa dưới. 1280×720.

  python video/o-hien-v4/thumbnail.py        → thumbnail-A.png (xung đột), thumbnail-B.png (cái cân)
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(DU, 'chuyen-dong'))
sys.path.insert(0, os.path.join(DU, 'video', 'o-hien-40s'))
sys.path.insert(0, HERE)
import storyboard as sb  # noqa: E402
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location('dung_v4', os.path.join(HERE, 'dung.py'))   # tránh trùng dung.py của o-hien-40s
dung = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dung)

W, H = 1280, 720
DEN = (30, 22, 18)
DO = (200, 18, 42)
BLACK = 'C:/Windows/Fonts/seguibl.ttf'          # Segoe UI Black – có dấu tiếng Việt
DAM = os.path.join(sb.FONTS, 'BeVietnamPro-SemiBold.ttf')


# ─────────────── nền ───────────────
def nen(ten, mo=0.0):
    im = Image.open(os.path.join(DU, 'ref', 'landscape-sach', ten + '.png')).convert('RGB')
    k = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * k + 1), int(im.height * k + 1)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
    im = ImageEnhance.Color(im).enhance(0.8)
    im = ImageEnhance.Contrast(im).enhance(0.85)
    if mo:
        im = im.filter(ImageFilter.GaussianBlur(mo))
    im = im.convert('RGBA')
    # sương trắng dâng từ dưới lên (nửa dưới) để nhân vật nổi
    g = np.zeros((H, W), np.uint8)
    for y in range(H):
        p = (y - H * 0.42) / (H * 0.58)
        g[y] = int(215 * max(0.0, min(1.0, p)) ** 1.3)
    trang = Image.new('RGBA', (W, H), (250, 248, 244, 0))
    trang.putalpha(Image.fromarray(g))
    im.alpha_composite(trang)
    return im


# ─────────────── sticker: viền trắng dày + bóng mờ ───────────────
def sticker(sp, vien=13, bong=True):
    a = sp.getchannel('A')
    pad = vien + 12
    lon = Image.new('L', (sp.width + 2 * pad, sp.height + 2 * pad), 0)
    lon.paste(a, (pad, pad))
    trang = lon.filter(ImageFilter.MaxFilter(vien * 2 + 1)).filter(ImageFilter.GaussianBlur(1))
    out = Image.new('RGBA', lon.size, (0, 0, 0, 0))
    if bong:
        b = Image.new('RGBA', lon.size, (40, 30, 30, 0))
        b.putalpha(trang.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.35)))
        out.alpha_composite(b, (4, 8))
    t = Image.new('RGBA', lon.size, (255, 255, 255, 0))
    t.putalpha(trang)
    out.alpha_composite(t)
    out.alpha_composite(sp, (pad, pad))
    return out, pad


def nhan_vat(key, bc, cao, lat=False):
    sp = sb.sprite(key, bc)
    k = cao / sp.height
    sp = sp.resize((int(sp.width * k), cao), Image.LANCZOS)
    return sp.transpose(Image.FLIP_LEFT_RIGHT) if lat else sp


def le_dai(sp, key, lat=False, dai=0.12):
    """Dòng lệ xanh dài kiểu Bỉ Vỏ: từ chỗ lệ có sẵn trong mặt 'khoc' chảy dài xuống má."""
    d = ImageDraw.Draw(sp)
    for lx, ly, lr in dung.le_khoc(key):
        lx = 1 - lx if lat else lx
        x, y = lx * sp.width, ly * sp.height
        r = max(9, lr * sp.height * 1.5)
        y1 = y + dai * sp.height
        pts = []
        for i in range(21):
            t = i / 20
            pts.append((x + math.sin(t * 5.5) * r * 0.35, y - r * 0.6 + (y1 - y + r * 0.6) * t))
        for wv, mau in ((r * 2 + 7, DEN), (r * 2, (104, 186, 240))):
            d.line(pts, fill=mau, width=int(wv), joint='curve')
            d.ellipse((pts[-1][0] - wv / 2, pts[-1][1] - wv / 2, pts[-1][0] + wv / 2, pts[-1][1] + wv / 2), fill=mau)
            d.ellipse((pts[0][0] - wv / 2, pts[0][1] - wv / 2, pts[0][0] + wv / 2, pts[0][1] + wv / 2), fill=mau)
        d.line([(p[0] - r * 0.35, p[1]) for p in pts[2:12]], fill=(220, 242, 255), width=max(3, int(r * 0.45)))
    return sp


def dat(im, sp, cx, top):
    st, pad = sticker(sp)
    im.alpha_composite(st, (int(cx - st.width / 2), int(top - pad)))


# ─────────────── chữ ───────────────
def tua(im, chu, cx, cy, co=150, xoay=-3):
    f = ImageFont.truetype(BLACK, co)
    bb = f.getbbox(chu)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = 40
    lop = Image.new('RGBA', (tw + 2 * pad, th + 2 * pad + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lop)
    o = (pad - bb[0], pad - bb[1])
    d.text((o[0] + 5, o[1] + 9), chu, font=f, fill=(60, 10, 14, 200), stroke_width=16, stroke_fill=(60, 10, 14, 200))
    d.text(o, chu, font=f, fill=DO, stroke_width=15, stroke_fill=(255, 255, 255))
    d.text(o, chu, font=f, fill=DO)
    lop = lop.rotate(xoay, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(lop, (int(cx - lop.width / 2), int(cy - lop.height / 2)))


def dai_giay(im, chu, cx, cy, co=44, xoay=2):
    """Dải giấy xé màu kem, chữ nâu đậm (như 'Văn chương hay cơm áo?')."""
    f = ImageFont.truetype(DAM, co)
    tw = f.getlength(chu)
    w, h = int(tw + 90), int(co * 1.75)
    lop = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lop)
    rng = np.random.default_rng(3)
    top = [(10 + i * w / 24, 10 + rng.uniform(0, 7)) for i in range(25)]
    bot = [(10 + w - i * w / 24, 10 + h - rng.uniform(0, 7)) for i in range(25)]
    d.polygon([(10, 16)] + top + [(10 + w, h)] + bot + [(10, h)], fill=(236, 214, 170))
    d.line(top, fill=(205, 178, 130), width=2)
    d.text((10 + (w - tw) / 2, 10 + h / 2 - co * 0.62), chu, font=f, fill=(78, 42, 22))
    lop = lop.rotate(xoay, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(lop, (int(cx - lop.width / 2), int(cy - lop.height / 2)))


# ─────────────── phương án A: xung đột ───────────────
def phuong_an_a():
    im = nen('n4_vuon_rau')
    # Nhượng: cười đắc ý, cầm quả ổi (bên phải)
    nhuong = nhan_vat('nhuong', 'cuoi_nhe', 660)
    dat(im, nhuong, W * 0.78, 262)
    oi, _ = sticker(dung_qua(46), vien=8)
    im.alpha_composite(oi, (int(W * 0.60), 560))
    # Nhu: khóc, lệ dài (bên trái)
    nhu = le_dai(nhan_vat('nhu', 'khoc', 660), 'nhu', dai=0.10)
    dat(im, nhu, W * 0.23, 250)
    ro, _ = sticker(dung_ro(), vien=8)
    im.alpha_composite(ro, (int(W * 0.25 - ro.width / 2), H - ro.height + 34))
    tua(im, 'Ở HIỀN', W * 0.5, 118, co=158)
    dai_giay(im, 'Ở hiền có gặp lành?', W * 0.5, 250, co=42, xoay=-2)
    return im


def dung_qua(r):
    import dao_cu
    return dao_cu.qua_oi(r)


def dung_ro():
    import dao_cu
    return dao_cu.ro(98, day=False)


# ─────────────── phương án B: cái cân ───────────────
def tim(d, cx, cy, s, mau):
    d.ellipse((cx - s, cy - s * 0.75, cx, cy + s * 0.25), fill=mau)
    d.ellipse((cx, cy - s * 0.75, cx + s, cy + s * 0.25), fill=mau)
    d.polygon([(cx - s * 0.98, cy - s * 0.12), (cx + s * 0.98, cy - s * 0.12), (cx, cy + s * 1.05)], fill=mau)


def cai_can(nghieng=14):
    """Cân đòn bằng đồng: đĩa trái (tim HIỀN) nặng trĩu xuống, đĩa phải chỉ có dấu hỏi 'LÀNH?' nhẹ bổng."""
    S = 2
    w, h = 640 * S, 560 * S
    lop = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lop)
    dong, dong_toi = (214, 160, 72), (160, 108, 40)
    cx, tru_top = w / 2, 150 * S
    g = math.radians(nghieng)
    L = 230 * S
    ax, ay = cx - L * math.cos(g), tru_top + L * math.sin(g)          # đầu trái (thấp)
    bx, by = cx + L * math.cos(g), tru_top - L * math.sin(g)          # đầu phải (cao)

    def net(xy, wv, mau):
        d.line(xy, fill=DEN, width=int(wv + 7 * S), joint='curve')
        d.line(xy, fill=mau, width=int(wv), joint='curve')

    # chân + trụ
    d.polygon([(cx - 95 * S, h - 20 * S), (cx + 95 * S, h - 20 * S), (cx + 55 * S, h - 62 * S), (cx - 55 * S, h - 62 * S)],
              fill=DEN)
    d.polygon([(cx - 88 * S, h - 25 * S), (cx + 88 * S, h - 25 * S), (cx + 51 * S, h - 58 * S), (cx - 51 * S, h - 58 * S)],
              fill=dong)
    net([(cx, h - 60 * S), (cx, tru_top)], 22 * S, dong)
    # đĩa + dây
    for (px, py), nang in (((ax, ay), True), ((bx, by), False)):
        pr, pdy = 112 * S, 165 * S
        dy = py + pdy
        for sx in (-1, 1):
            net([(px, py), (px + sx * pr * 0.92, dy)], 4 * S, (120, 90, 50))
        d.chord((px - pr - 6 * S, dy - 46 * S, px + pr + 6 * S, dy + 46 * S), 0, 180, fill=DEN)
        d.chord((px - pr, dy - 40 * S, px + pr, dy + 40 * S), 0, 180, fill=dong)
        d.rectangle((px - pr - 6 * S, dy - 4 * S, px + pr + 6 * S, dy + 4 * S), fill=DEN)
        if nang:   # tim đỏ to chữ HIỀN
            tim(d, px, dy - 72 * S, 84 * S, DEN)
            tim(d, px, dy - 72 * S, 76 * S, (222, 40, 58))
            f = ImageFont.truetype(BLACK, 40 * S)
            t = 'HIỀN'
            d.text((px - f.getlength(t) / 2, dy - 118 * S), t, font=f, fill=(255, 255, 255))
        else:      # chỉ một dấu hỏi trên đĩa trống
            f = ImageFont.truetype(BLACK, 92 * S)
            d.text((px - f.getlength('?') / 2, dy - 140 * S), '?', font=f, fill=(255, 255, 255),
                   stroke_width=7 * S, stroke_fill=DEN)
            f2 = ImageFont.truetype(BLACK, 30 * S)
            d.text((px - f2.getlength('LÀNH') / 2, dy - 34 * S), 'LÀNH', font=f2, fill=(255, 255, 255),
                   stroke_width=5 * S, stroke_fill=DEN)
    # đòn cân + núm
    net([(ax, ay), (bx, by)], 16 * S, dong)
    for x, y, r in ((ax, ay, 13), (bx, by, 13), (cx, tru_top, 24)):
        d.ellipse((x - (r + 4) * S, y - (r + 4) * S, x + (r + 4) * S, y + (r + 4) * S), fill=DEN)
        d.ellipse((x - r * S, y - r * S, x + r * S, y + r * S), fill=dong_toi if r > 20 else dong)
    lop = lop.resize((w // S, h // S), Image.LANCZOS)
    return lop.crop(lop.getbbox())


def phuong_an_b():
    im = nen('n7_nha_chong', mo=1.2)
    # chồng + vợ hai cười phía sau, nhỏ, mờ (như người nền trong Bỉ Vỏ)
    for key, bc, x in (('chong', 'vui', 0.415), ('vo_hai', 'vui', 0.50)):
        sp = nhan_vat(key, bc, 300)
        sp = ImageEnhance.Color(sp).enhance(0.6)
        a = sp.getchannel('A').point(lambda v: int(v * 0.78))
        sp.putalpha(a)
        im.alpha_composite(sp, (int(W * x - sp.width / 2), 330))
    nhu = le_dai(nhan_vat('nhu', 'khoc', 680), 'nhu', dai=0.10)
    dat(im, nhu, W * 0.19, 245)
    can = cai_can()
    can = can.resize((int(can.width * 0.88), int(can.height * 0.88)), Image.LANCZOS)
    can, _ = sticker(can, vien=5)
    im.alpha_composite(can, (int(W * 0.745 - can.width / 2), H - can.height + 22))
    tua(im, 'Ở HIỀN', W * 0.58, 112, co=150, xoay=-3)
    dai_giay(im, 'Hiền quá hoá hỏng?', W * 0.62, 238, co=42, xoay=2)
    return im


if __name__ == '__main__':
    for ten, ham in (('A', phuong_an_a), ('B', phuong_an_b)):
        p = os.path.join(HERE, 'thumbnail-%s.png' % ten)
        ham().convert('RGB').save(p)
        print(p)
