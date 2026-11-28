# -*- coding: utf-8 -*-
"""Storyboard từ kịch bản dữ liệu (kich-ban/o_hien_<BAN>.py, BAN mặc định v5; đổi: set OHIEN_BAN=v4).

Mỗi dòng kịch bản = 1 khung: ghép nền thật + nhân vật (biểu cảm) + bàn tay ảo + icon + thẻ chữ.
Tài nguyên chưa có → ô xám ghi "chờ …". Ra:
  storyboard/o-hien-<BAN>/khung/<id>.jpg   (640×360)
  storyboard/o-hien-<BAN>/khung.json       (dữ liệu cho trang storyboard)
  kich-ban/o-hien-<BAN>.md                 (kịch bản bảng 2 cột)

  python chuyen-dong/storyboard.py
"""
import importlib.util
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(DU, 'video', 'o-hien-40s'))
from ban_tay import tay  # noqa: E402
import dao_cu  # noqa: E402

W, H = 1280, 720
BAN = os.environ.get('OHIEN_BAN', 'v5')               # bản kịch bản đang dựng
RA = os.path.join(DU, 'storyboard', 'o-hien-' + BAN)
FONTS = os.path.abspath(os.path.join(DU, '..', '..', 'fonts'))
COUR = 'C:/Windows/Fonts/courbd.ttf'
SANS = os.path.join(FONTS, 'BeVietnamPro-SemiBold.ttf')

MA = {'nhu': 'nhu_ver2', 'me': 'me_nhu_ver2', 'bo': 'bo_nhu_v2', 'anh': 'anh_trai_nhu_v2', 'nhuong': 'nhuong_v2',
      'em': 'em_nho_v2', 'chong': 'chong_nhu_v2', 'vo_hai': 'vo_hai_v2', 'anh_be': 'anh_trai_be_v2',
      'chu_kenh': 'chu_kenh_v2'}
CAO = {'nhu': 0.36, 'me': 0.40, 'bo': 0.41, 'anh': 0.40, 'nhuong': 0.36, 'em': 0.28, 'chong': 0.41, 'vo_hai': 0.37,
       'anh_be': 0.24, 'nhu_nho': 0.26, 'nguoi_o': 0.36, 'nhuong_dep': 0.37, 'chu_kenh': 0.82}
NEN_BE = (241, 232, 214)                               # nền trơn khung bình luận chủ kênh
# nhân vật chỉ có 1 ảnh (chưa làm bộ biểu cảm): lấy thẳng bản tách nền
ANH_DON = {'nhu_nho': 'nhu_nho_v2', 'nguoi_o': 'nguoi_o_v2', 'nhuong_dep': 'nhuong_co_chong_v2'}
CHAN = 0.955


def nap_kich_ban():
    spec = importlib.util.spec_from_file_location('kb', os.path.join(DU, 'kich-ban', 'o_hien_%s.py' % BAN))
    kb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kb)
    return kb


def font(p, s):
    return ImageFont.truetype(p, s)


# ─────────────── nền ───────────────
def nen_giay():
    rnd = random.Random(7)
    im = Image.new('RGB', (W, H), (236, 223, 190))
    d = ImageDraw.Draw(im)
    for _ in range(2600):                                   # lốm đốm giấy
        x, y = rnd.randrange(W), rnd.randrange(H)
        c = rnd.randint(-14, 8)
        d.point((x, y), fill=(236 + c, 223 + c, 190 + c))
    for y in range(70, H - 40, 34):                         # dòng chữ báo mờ
        x = 40
        while x < W - 60:
            w = rnd.randint(30, 110)
            d.line((x, y, x + w, y), fill=(214, 199, 165), width=3)
            x += w + rnd.randint(8, 18)
    v = Image.new('L', (W, H), 0)
    ImageDraw.Draw(v).ellipse((-W * 0.2, -H * 0.3, W * 1.2, H * 1.3), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(120))
    toi = Image.new('RGB', (W, H), (170, 140, 95))
    return Image.composite(im, toi, v)


def o_cho(im, box, chu, mau=(150, 150, 150)):
    d = ImageDraw.Draw(im)
    d.rectangle(box, fill=mau, outline=(90, 90, 90), width=3)
    x0, y0, x1, y1 = box
    f = font(SANS, max(14, int((x1 - x0) / 16)))
    dong = boc_chu('chờ: ' + chu, f, (x1 - x0) * 0.86)
    hh = sum(f.getbbox(t)[3] + 6 for t in dong)
    y = (y0 + y1) / 2 - hh / 2
    for t in dong:
        tw = f.getlength(t)
        d.text(((x0 + x1) / 2 - tw / 2, y), t, font=f, fill=(255, 255, 255))
        y += f.getbbox(t)[3] + 6


def lam_nen(r):
    n = r.get('nen', 'giay')
    if n == 'giay':
        return nen_giay()
    if n == 'be':
        return Image.new('RGB', (W, H), NEN_BE)
    if n.startswith('cho:'):
        im = Image.new('RGB', (W, H), (175, 175, 175))
        o_cho(im, (0, 0, W, H), 'nền ' + n[4:])
        return im
    return Image.open(os.path.join(DU, 'ref', 'landscape-sach', n + '.png')).convert('RGB').resize((W, H), Image.LANCZOS)


# ─────────────── nhân vật ───────────────
def sprite(key, bc):
    if key in ANH_DON:
        return Image.open(os.path.join(DU, 'nhan-vat', 'tach-nen', ANH_DON[key] + '.png')).convert('RGBA')
    f = os.path.join(DU, 'nhan-vat', 'bieu-cam', MA[key], bc + '.png')
    if not os.path.exists(f):
        f = os.path.join(DU, 'nhan-vat', 'bieu-cam', MA[key], 'goc.png')
    return Image.open(f).convert('RGBA')


def dat_vai(im, r):
    dau = {}
    for key, bc, x, tc in r.get('vai', []):
        sp = sprite(key, bc)
        h = int(CAO[key] * H * tc.get('co', 1.0))
        sp = sp.resize((max(1, int(sp.width * h / sp.height)), h), Image.LANCZOS)
        if tc.get('lat'):
            sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        if tc.get('xoay'):
            sp = sp.rotate(tc['xoay'], resample=Image.BICUBIC, expand=True)
        yc = tc.get('y', CHAN) * H
        px, py = int(x * W - sp.width / 2), int(yc - sp.height)
        im.paste(sp, (px, py), sp)
        dau[key] = (x * W, py, sp.width)               # tâm x, đỉnh đầu y, bề ngang
    return dau


# ─────────────── bàn tay + đạo cụ ───────────────
def vat_anh(ten, k=1.0):
    if ten == 'ro':
        return dao_cu.ro(int(52 * k))
    if ten == 'banh':
        return dao_cu.banh_da(int(34 * k))
    if ten == 'khoai':
        return dao_cu.cu_khoai(int(40 * k))
    if ten == 'chia_khoa':
        return dao_cu.chia_khoa(int(80 * k))
    if ten == 'giay':
        return dao_cu.hon_thu(int(78 * k))
    if ten == 'sach':
        return dao_cu.sach_cu(int(64 * k))
    if ten == 'rau':
        return dao_cu.thung_rau(int(70 * k))
    if ten == 'ro_rong':                    # rổ không, chưa có hàng
        return dao_cu.ro(int(52 * k), day=False)
    if ten == 'qua':
        return dao_cu.qua_oi(int(26 * k))
    if ten == 'be_nhu':                     # Nhu sơ sinh bọc tã (Flow) nằm trên lòng bàn tay
        b = Image.open(os.path.join(DU, 'nhan-vat', 'tach-nen', 'nhu_so_sinh_v2.png')).convert('RGBA')
        return b.resize((int(130 * k), int(130 * k * b.height / b.width)), Image.LANCZOS)
    if ten == 'tien':                       # 3 đồng xu xếp tháp
        r = int(19 * k)
        im = Image.new('RGBA', (r * 5, r * 4 + 8), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for cx, cy in ((r * 1.4, r * 2.9), (r * 3.6, r * 2.9), (r * 2.5, r * 1.2)):
            dong_xu(d, cx, cy, r)
        return im
    raise KeyError(ten)


def dat_chung(im, r):
    """Vật chứng cỡ lớn bên phải khung bình luận chủ kênh: (tên, x tâm, y đáy, hệ số)."""
    if not r.get('chung'):
        return
    ten, x, y, k = r['chung']
    v = vat_anh(ten, k)
    im.paste(v, (int(x * W - v.width / 2), int(y * H - v.height)), v)


def dat_tay(im, r):
    t = r.get('tay')
    if not t:
        return
    kieu, x, y, huong, vat = t
    ti, mui, long_ = tay(kieu, 118, huong, -12 if kieu == 'chi' else 0)
    ox, oy = int(x * W - mui[0]), int(y * H - mui[1])
    im.paste(ti, (ox, oy), ti)
    if vat:
        v = vat_anh(vat)
        lx, ly = ox + long_[0], oy + long_[1]
        im.paste(v, (int(lx - v.width / 2), int(ly - v.height + 8)), v)


# ─────────────── icon ───────────────
def sao4(d, cx, cy, r, mau=(255, 206, 40)):
    p = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.32
        p.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(p, fill=mau, outline=(30, 22, 18), width=3)


def dong_xu(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 190, 50), outline=(30, 22, 18), width=4)
    d.rectangle((cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32), fill=(255, 250, 235), outline=(30, 22, 18), width=3)


def dat_icon(im, r, dau):
    d = ImageDraw.Draw(im)
    for loai, ai, nd in r.get('icon', []):
        if isinstance(ai, tuple):
            cx, top, w = ai[0] * W, ai[1] * H, 80
        elif ai in dau:
            cx, top, w = dau[ai]
        else:
            continue
        if loai == '!':                                  # chấm than to (video: rung)
            f = font(SANS, 92)
            d.text((cx + w * 0.16, top - 96), '!', font=f, fill=(225, 30, 30), stroke_width=6, stroke_fill=(30, 22, 18))
        elif loai == 'nuoc_mat':                         # khóc: dùng biểu cảm 'khoc' (lệ trên má); video cho lệ chảy
            pass
        elif loai == 'may_den':                          # mây đen nhỏ trên đầu + vạch mưa
            mx, my = cx, top - 46
            for dx, dy, rr in ((-30, 6, 22), (0, -6, 28), (30, 6, 22), (-12, 14, 20), (14, 14, 20)):
                d.ellipse((mx + dx - rr - 3, my + dy - rr - 3, mx + dx + rr + 3, my + dy + rr + 3), fill=(30, 22, 18))
            for dx, dy, rr in ((-30, 6, 22), (0, -6, 28), (30, 6, 22), (-12, 14, 20), (14, 14, 20)):
                d.ellipse((mx + dx - rr, my + dy - rr, mx + dx + rr, my + dy + rr), fill=(92, 96, 112))
            for dx in (-24, -4, 16, 34):
                d.line((mx + dx, my + 38, mx + dx - 6, my + 56), fill=(120, 150, 200), width=4)
        elif loai == 'mo_hoi':
            x, y = cx + w * 0.36, top + 30
            d.polygon([(x, y - 22), (x + 13, y + 6), (x - 13, y + 6)], fill=(143, 211, 244))
            d.ellipse((x - 13, y - 6, x + 13, y + 20), fill=(143, 211, 244), outline=(30, 22, 18), width=3)
        elif loai == 'sao':
            for dx, dy, s in ((-0.45, 0.05, 20), (0.48, -0.05, 17), (0.30, -0.28, 12)):
                sao4(d, cx + dx * w * 1.1, top + 40 + dy * 140, s)
        elif loai == 'gian':
            x, y = cx + w * 0.30, top + 6
            for a in range(4):
                ang = math.pi / 2 * a + math.pi / 4
                ex, ey = x + 16 * math.cos(ang), y + 16 * math.sin(ang)
                d.arc((ex - 12, ey - 12, ex + 12, ey + 12), math.degrees(ang) + 100, math.degrees(ang) + 260,
                      fill=(225, 30, 30), width=6)
        elif loai == '?':
            f = font(SANS, 48)
            d.text((cx + w * 0.10, top - 62), '???', font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(30, 22, 18))
        elif loai == 'nghi':
            bx, by = cx + 10, top - 150
            d.ellipse((bx - 70, by - 52, bx + 70, by + 52), fill=(255, 255, 255), outline=(30, 22, 18), width=4)
            d.ellipse((cx - 2, top - 78, cx + 18, top - 58), fill=(255, 255, 255), outline=(30, 22, 18), width=3)
            d.ellipse((cx - 10, top - 46, cx + 2, top - 34), fill=(255, 255, 255), outline=(30, 22, 18), width=3)
            for ddx, ddy in ((-20, 10), (20, 10), (0, -16)):
                dong_xu(d, bx + ddx, by + ddy, 19)
        elif loai == 'nhan':
            f = font(SANS, 22)
            tw = f.getlength(nd)
            d.rounded_rectangle((cx - tw / 2 - 10, top - 44, cx + tw / 2 + 10, top - 12), 8, fill=(255, 248, 225),
                                outline=(30, 22, 18), width=3)
            d.text((cx - tw / 2, top - 42), nd, font=f, fill=(30, 22, 18))


# ─────────────── mây thoại có chữ (lời nhân vật ở đoạn cao trào, chốt 28/11) ───────────────
def chia_dong(chu, f, rong):
    dong, cur = [], ''
    for w in chu.split():
        thu = (cur + ' ' + w).strip()
        if f.getlength(thu) <= rong or not cur:
            cur = thu
        else:
            dong.append(cur)
            cur = w
    return dong + [cur]


def ve_may_thoai(im, chu, cx_dau, top_dau):
    """Mây thoại kiểu E (người dùng chọn 28/11): mây phồng màu giấy cũ, viền đen, chữ đánh máy Courier,
    2 chấm tròn dẫn về đầu nhân vật (cx_dau, top_dau). Vẽ gấp 3 rồi thu nhỏ cho mượt; tự lệch vào trong khung."""
    SS = 3
    f1 = font(COUR, 27)
    dong = chia_dong(chu, f1, 360)
    for he_so in (1.08, 1.15, 1.25, 1.4):         # chia đều các dòng, tránh dòng cuối lẻ một chữ
        deu = chia_dong(chu, f1, f1.getlength(chu) / len(dong) * he_so)
        if len(dong) > 1 and len(deu) == len(dong):
            dong = deu
            break
    lh = 36
    tw = max(f1.getlength(s) for s in dong)
    bw, bh = tw + 70, len(dong) * lh + 46
    cx = min(max(cx_dau + 40, bw / 2 + 40), W - bw / 2 - 40)
    cy = max(bh / 2 + 34, top_dau - 70 - bh / 2)
    hx = cx_dau + 10
    rx, ry = bw / 2, bh / 2
    n = 11
    buou = [(cx + rx * 0.86 * math.cos(2 * math.pi * i / n), cy + ry * 0.80 * math.sin(2 * math.pi * i / n),
             bh * 0.30 * (1 + 0.12 * math.sin(i * 2.3))) for i in range(n)]
    duoi = [(hx + (cx - hx) * 0.42, cy + ry + 16, 13), (hx + (cx - hx) * 0.18, cy + ry + 40, 8)]
    # khung vẽ cục bộ quanh mây
    L = int(min(cx - rx, *(x - r for x, _, r in buou + duoi)) - 12)
    T = int(min(cy - ry, *(y - r for _, y, r in buou)) - 12)
    R = int(max(cx + rx, *(x + r for x, _, r in buou + duoi)) + 12)
    B = int(max(cy + ry, *(y + r for _, y, r in buou + duoi)) + 12)
    lop = Image.new('RGBA', ((R - L) * SS, (B - T) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(lop)
    q = lambda x, y: ((x - L) * SS, (y - T) * SS)
    for vien, mau in ((5, (30, 22, 18, 255)), (0, (250, 240, 214, 255))):
        x0, y0 = q(cx - rx - vien, cy - ry - vien)
        x1, y1 = q(cx + rx + vien, cy + ry + vien)
        d.ellipse((x0, y0, x1, y1), fill=mau)
        for x, y, r in buou + duoi:
            a0, b0 = q(x - r - vien, y - r - vien)
            a1, b1 = q(x + r + vien, y + r + vien)
            d.ellipse((a0, b0, a1, b1), fill=mau)
    f = font(COUR, 27 * SS)
    for i, s in enumerate(dong):
        x, y = q(cx - f1.getlength(s) / 2, cy - len(dong) * lh / 2 + i * lh + 2)
        d.text((x, y), s, font=f, fill=(30, 22, 18))
    lop = lop.resize((R - L, B - T), Image.LANCZOS)
    im.alpha_composite(lop, (L, T)) if L >= 0 and T >= 0 else im.paste(lop, (L, T), lop)


def dat_thoai(im, r, dau):
    for ai, chu, _ in r.get('thoai', []):
        if ai in dau:
            cx, top, w = dau[ai]
            ve_may_thoai(im, chu, cx, top)


# ─────────────── nút like / share / tim (khung kết) ───────────────
VIEN = (30, 22, 18)


def ve_nut(loai, r):
    """Nút tròn kiểu sticker viền đen; vẽ to gấp 4 rồi thu nhỏ cho mượt."""
    s = 4
    R = r * s
    im = Image.new('RGBA', (2 * R + 8 * s, 2 * R + 8 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R + 4 * s
    lw = int(R * 0.10)
    d.ellipse((c - R, c - R, c + R, c + R), fill=(255, 250, 240), outline=VIEN, width=lw)

    def P(x, y):
        return (c + x * R, c + y * R)
    if loai == 'tim':
        pts = []
        for i in range(120):
            t = 2 * math.pi * i / 120
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append(P(x / 30, -y / 30 + 0.05))
        d.polygon(pts, fill=(226, 44, 56), outline=VIEN, width=int(lw * 0.8))
    elif loai == 'like':
        xanh = (56, 120, 222)
        d.rounded_rectangle((*P(-0.58, -0.02), *P(-0.34, 0.56)), int(R * 0.06), fill=xanh, outline=VIEN, width=int(lw * 0.8))
        d.rounded_rectangle((*P(-0.24, -0.56), *P(0.06, 0.12)), int(R * 0.14), fill=xanh, outline=VIEN, width=int(lw * 0.8))
        d.rounded_rectangle((*P(-0.30, -0.06), *P(0.50, 0.56)), int(R * 0.14), fill=xanh, outline=VIEN, width=int(lw * 0.8))
        for y in (0.12, 0.27, 0.42):
            d.line((*P(0.18, y), *P(0.46, y)), fill=VIEN, width=int(lw * 0.6))
    elif loai == 'share':
        xanh_la = (46, 168, 96)
        hop_ = (*P(-0.50, -0.42), *P(0.40, 1.10))
        d.arc(hop_, 175, 272, fill=VIEN, width=int(R * 0.30))
        d.arc(hop_, 177, 270, fill=xanh_la, width=int(R * 0.30) - 2 * int(lw * 0.8))
        d.polygon([P(-0.06, -0.70), P(0.56, -0.28), P(-0.06, 0.14)], fill=xanh_la, outline=VIEN, width=int(lw * 0.8))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)


def ve_nut_dang_ky(chu, h):
    """Nút Đăng ký: viên thuốc đỏ viền đen, chữ trắng (vẽ x4 rồi thu nhỏ)."""
    s = 4
    f = font(SANS, int(h * 0.46 * s))
    pad = int(h * 0.55 * s)
    w = int(f.getlength(chu)) + 2 * pad
    hh = h * s
    lw = int(hh * 0.07)
    im = Image.new('RGBA', (w + 2 * lw + 12 * s, hh + 2 * lw + 12 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((lw + 6 * s, lw + 10 * s, lw + 6 * s + w, lw + 10 * s + hh), hh // 2, fill=VIEN)   # bóng phẳng
    d.rounded_rectangle((lw, lw, lw + w, lw + hh), hh // 2, fill=(222, 38, 38), outline=VIEN, width=lw)
    bb = f.getbbox(chu)
    d.text((lw + pad, lw + hh / 2 - (bb[1] + bb[3]) / 2), chu, font=f, fill=(255, 255, 255))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)


def dat_nut(im, r):
    """r['nut'] = [(loai, x tâm, y tâm, bán kính px, nhãn)] – nhãn chữ dưới nút; loai 'dang_ky' = viên thuốc đỏ, nhãn là chữ trong nút."""
    d = ImageDraw.Draw(im)
    for loai, x, y, rr, nhan in r.get('nut', []):
        if loai == 'dang_ky':
            n = ve_nut_dang_ky(nhan, rr * 2)
            im.paste(n, (int(x * W - n.width / 2), int(y * H - n.height / 2)), n)
            continue
        n = ve_nut(loai, rr)
        im.paste(n, (int(x * W - n.width / 2), int(y * H - n.height / 2)), n)
        if nhan:
            f = font(SANS, int(rr * 0.5))
            d.text((x * W - f.getlength(nhan) / 2, y * H + rr + 8), nhan, font=f, fill=VIEN,
                   stroke_width=3, stroke_fill=(255, 250, 240))


# ─────────────── thẻ chữ & ảnh dán ───────────────
def boc_chu(t, f, rong):
    ra = []
    for doan in t.split('\n'):
        dong = ''
        for tu in doan.split(' '):
            thu = (dong + ' ' + tu).strip()
            if f.getlength(thu) <= rong or not dong:
                dong = thu
            else:
                ra.append(dong)
                dong = tu
        ra.append(dong)
    return ra


def the_giay(im, chu, cx, cy, co, rong_max, n=None):
    """Thẻ giấy đánh máy; n = số ký tự đã gõ (video gõ dần), khung thẻ luôn đủ cỡ."""
    d = ImageDraw.Draw(im)
    f = font(COUR, co)
    dong = boc_chu(chu, f, rong_max)
    lh = int(co * 1.3)
    tw = max(f.getlength(t) for t in dong)
    w, h = tw + 2 * co, lh * len(dong) + co
    x0, y0 = cx - w / 2, cy - h / 2
    d.rectangle((x0 + 6, y0 + 8, x0 + w + 6, y0 + h + 8), fill=(60, 45, 30))
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=(239, 225, 191), outline=(60, 45, 30), width=3)
    d.rectangle((x0 + 7, y0 + 7, x0 + w - 7, y0 + h - 7), outline=(60, 45, 30), width=1)
    y = y0 + co / 2
    con = len(chu) if n is None else n
    for t in dong:
        x = cx - f.getlength(t) / 2
        d.text((x, y), t[:max(0, con)], font=f, fill=(40, 30, 22))
        con -= len(t) + 1
        y += lh


def the_anh(nhan, file, rong, xoay):
    """Tấm ảnh dán (viền trắng + bóng, đã xoay) dạng RGBA."""
    w = int(rong * W)
    p = os.path.join(DU, file) if file else None
    if p and os.path.exists(p):
        a = Image.open(p).convert('RGB')
        a = a.resize((w, int(a.height * w / a.width)), Image.LANCZOS)
        ghi = None
    else:
        a = Image.new('RGB', (w, int(w * 1.25 if 'Chân dung' in nhan or 'Bìa "Đôi' in nhan or 'Lão Hạc' in nhan else w * 0.7)),
                      (160, 160, 160))
        ghi = nhan
    if ghi:
        o_cho(a, (0, 0, a.width - 1, a.height - 1), ghi)
    b = 14
    khung = Image.new('RGBA', (a.width + 2 * b, a.height + 2 * b), (252, 250, 244, 255))
    khung.paste(a, (b, b))
    bong = Image.new('RGBA', (khung.width + 30, khung.height + 30), (0, 0, 0, 0))
    ImageDraw.Draw(bong).rectangle((15, 20, khung.width + 15, khung.height + 20), fill=(40, 25, 10, 120))
    bong = bong.filter(ImageFilter.GaussianBlur(7))
    bong.paste(khung, (15, 15), khung)
    return bong.rotate(xoay, resample=Image.BICUBIC, expand=True)


def anh_dan(im, nhan, file, x, y, rong, xoay):
    bong = the_anh(nhan, file, rong, xoay)
    im.paste(bong, (int(x * W - bong.width / 2), int(y * H - bong.height / 2)), bong)


# ─────────────── một khung ───────────────
def ve_khung(r):
    im = lam_nen(r).convert('RGBA')
    for a in r.get('anh', []):
        anh_dan(im, *a)
    for ten, x, y in r.get('vat', []):          # đạo cụ đặt sẵn trên nền (đáy vật tại x, y)
        v = vat_anh(ten)
        im.paste(v, (int(x * W - v.width / 2), int(y * H - v.height)), v)
    dat_chung(im, r)
    dau = dat_vai(im, r)
    dat_tay(im, r)
    dat_icon(im, r, dau)
    dat_thoai(im, r, dau)
    dat_nut(im, r)
    if r.get('dem'):
        toi = Image.new('RGBA', (W, H), (20, 24, 60, 120))
        im = Image.alpha_composite(im, toi)
    if r.get('zoom'):
        fx, fy, z = r['zoom']
        w, h = W / z, H / z
        x0 = min(max(0, fx * W - w / 2), W - w)
        y0 = min(max(0, fy * H - h / 2), H - h)
        im = im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
    if r.get('tieu_de'):
        chu, x, y = r['tieu_de']
        the_giay(im, chu, x * W, y * H, 64 if len(chu) < 12 else 34, W * (0.40 if len(chu) < 40 else 0.72))
    if r.get('the'):
        the_giay(im, r['the'], W / 2, H * 0.13, 30, W * 0.74)
    return im.convert('RGB')


def main():
    kb = nap_kich_ban()
    os.makedirs(os.path.join(RA, 'khung'), exist_ok=True)
    out, tong = [], 0.0
    for r in kb.ROWS:
        g = kb.giay(r)
        im = ve_khung(r)
        im.resize((640, 360), Image.LANCZOS).save(os.path.join(RA, 'khung', r['id'] + '.jpg'), quality=82)
        cho = [r['cho']] if isinstance(r.get('cho'), str) else list(r.get('cho', []))
        for a in r.get('anh', []):
            if not (a[1] and os.path.exists(os.path.join(DU, a[1]))):
                cho.append('Ảnh: ' + a[0])
        if r.get('nen', '').startswith('cho:'):
            cho.append('Nền: ' + r['nen'][4:])
        out.append(dict(id=r['id'], phan=r['phan'], loi=r['loi'], hinh=r['hinh'], giay=g, bat_dau=round(tong, 1),
                        nen=r.get('nen'), sn=r.get('sn', False), bl=r.get('bl', False), cho=sorted(set(cho))))
        tong += g
        print(f"{r['id']:6s} {g:5.1f}s  {r.get('nen')}")
    with open(os.path.join(RA, 'khung.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(phan=kb.PHAN, khung=out, tong=round(tong, 1), ban=BAN, khac=getattr(kb, 'KHAC', [])), f, ensure_ascii=False, indent=1)
    viet_md(kb, out, tong)
    print('tổng %.0fs (~%d:%02d) · %d khung' % (tong, tong // 60, tong % 60, len(out)))


def mmss(s):
    return '%d:%02d' % (s // 60, s % 60)


def viet_md(kb, out, tong):
    ten = dict(kb.PHAN)
    L = ['# Ở HIỀN – kịch bản bản %s (bảng 2 cột)' % BAN[1:], '',
         '> Sinh tự động từ `kich-ban/o_hien_%s.py` (sửa ở đó, rồi chạy `python chuyen-dong/storyboard.py`).' % BAN,
         '> Nguồn: Nam Cao, *Ở hiền*, Tiểu thuyết thứ Bảy số 483, 16/10/1943. Câu trong «…» là **nguyên văn**.',
         '> Một giọng kể (Đức Trí), xưng "mình – các bạn". **Không nhạc nền.** [SN] = suy ngẫm của người kể.',
         '> [BÌNH LUẬN] = khung chủ kênh chen ngang (nền be, avatar nửa người, giọng nhanh hơn 10%).',
         f'> Tổng ước tính: **{mmss(tong)}**, {len(out)} khung.', '']
    cur = None
    for k in out:
        if k['phan'] != cur:
            cur = k['phan']
            L += ['', f'## {ten[cur]}', '', '| # | Lời kể | Hình & chuyển động | Thời lượng |', '|---|---|---|---|']
        loi = ('**[SN]** ' if k['sn'] else '') + ('**[BÌNH LUẬN]** ' if k['bl'] else '') + k['loi'].replace('|', '/')
        hinh = k['hinh'].replace('|', '/')
        if k['cho']:
            hinh += ' ⏳ *Chờ: ' + '; '.join(k['cho']) + '*'
        L.append(f"| {k['id']} | {loi} | {hinh} | {mmss(k['bat_dau'])} · ~{k['giay']:.0f}s |")
    khac = getattr(kb, 'KHAC', None)
    L += ['', '## Khác bản trước', ''] + ['- ' + x for x in khac] if khac else ['', '## Khác bản 3', '',
          '- Mở bằng câu trích nguyên văn (hook), rồi mở bài slide ảnh thật. Đoạn 1943 dời vào slide.',
          '- **Nhà Nhu khá giả** (nguyên tác: "con nhà khá giả như Nhu", có thóc, người làm) → bỏ ý "nhà chẳng giàu có gì" và bóng nghĩ tiền + dấu X.',
          '- **Không có người bố** trong nguyên tác → bỏ bố khỏi cảnh 1.',
          '- Sửa theo nguyên văn: in ngón tay (không ký tên), "hôn thú", cái thúng, bánh đa *sống*, câu Nhượng cãi.',
          '- Thêm câu hỏi chủ đề «Tại sao ở hiền không phải bao giờ cũng gặp lành?» (cuối cảnh 3, lặp ở kết).',
          '- Bỏ hầu hết [BÊN LỀ] chưa kiểm chứng; chỉ giữ bối cảnh 1943 ở slide.',
          '- **27/11:** thêm 3 khung [BÌNH LUẬN] chủ kênh (C3-BL, C4-BL, C6-BL), lời bình nháp chờ duyệt.']
    with open(os.path.join(DU, 'kich-ban', 'o-hien-%s.md' % BAN), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
