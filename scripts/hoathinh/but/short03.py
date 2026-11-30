# -*- coding: utf-8 -*-
"""SHORT 03 — "Tề Thiên Đại Thánh: anh hùng tự do hay con khỉ bị thuần hoá?" — dọc 9:16 (720x1280), 24fps.

Tái dùng helper của short02.py (sprite, nền, chữ, SFX). Trục: vòng kim cô.
Giọng: dẫn = Đức Trí (VieNeu) · Ngộ Không = Hải Đăng (VieNeu) · Đường Tăng = tiendat, Bát Giới = quangminh (ZeroTTS).
Nền mới Ngũ Hành Sơn: du-an/tay-du-ky/background/chot/06-ngu-hanh-son.png (Flow); thiếu file thì vẽ code.

Chạy:  PYTHONUTF8=1 HF_HUB_DISABLE_XET=1 python scripts/hoathinh/but/short03.py
Ra:    du-an/tay-du-ky/output/short/short03-full.mp4
"""
import os, sys, math, random, glob, hashlib, subprocess
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np
from PIL import Image, ImageDraw
import soundfile as sf
import scipy.signal as S
import short02 as B
from short02 import (W, H, FPS, SR, ROOT, OUTDIR, font, F_TITLE, F_BIG, F_LAB, KEM, sprite, silhouette,
                     paste_mid, soft_shadow, bg_duongxa, bg_toi, bg_thientinh, bg_cung, halo_flat, badge,
                     pop_text, chip, ken, shake, walk_tf, whoosh, thud, clash, tone, put, mouths_for)

WORK = os.path.join(ROOT, 'build', 'thu-hoathinh', 'short03')
B.WORK = WORK                      # sprite() của short02 ghi file tạm vào WORK
NEN = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'background', 'chot')

# ───────────────────────── KỊCH BẢN (chốt v2 + sửa vòng 2, TB 84) ─────────────────────────
LINES = [
    ('dan', 'Đại náo Thiên Cung, không ai trị nổi. Vậy mà bị một nhà sư không biết võ hạ gục, chỉ bằng… một câu.', 'hook'),
    ('tang', 'Còn dám hỗn nữa không?', 'niemchu'),
    ('ngo', 'Đau! Đau quá sư phụ ơi! Con biết lỗi rồi!', 'omdau'),
    ('dan', 'Ngày trước, Thiên Đình phong hắn chức Bật Mã Ôn. Nghe oai chưa? Là chăn ngựa. Biết chức nhỏ, hắn bỏ về!', 'batmaon'),
    ('ngo', 'Lão Tôn là Tề Thiên Đại Thánh, ngang hàng với trời!', 'daina'),
    ('dan', 'Mười vạn thiên binh vây mà không bắt nổi. Cho tới khi Phật Như Lai chìa ra một bàn tay.', 'bantay'),
    ('dan', 'Hắn lộn tới năm cột trụ cuối trời, tự hào viết chữ đánh dấu… lên ngón tay Phật.', 'cotru'),
    ('dan', 'Ngũ Hành Sơn đè xuống. Năm trăm năm, đói ăn viên sắt, khát uống nước đồng.', 'nguhanh'),
    ('dan', 'Được cứu ra, hắn bị lừa đội chiếc mũ hoa. Mũ hoá thành vòng, ăn chặt vào đầu.', 'kimco'),
    ('dan', 'Từ đó, hết đại náo. Chỉ còn một con khỉ đi trước mở đường, suốt mười bốn năm.', 'moduong'),
    ('bat', 'Hầu ca dạo này ngoan quá, lão Trư thấy lạ ghê!', 'batgioi'),
    ('dan', 'Thành Đấu Chiến Thắng Phật, hắn đòi tháo vòng. Sư phụ bảo: sờ thử xem. Vòng đã biến mất.', 'thanhphat'),
    ('dan', 'Vì hắn đã tự do? Hay ngoan tới mức, chẳng cần xích nữa?', 'chot'),
    ('dan', 'Anh hùng tự do, hay con khỉ bị thuần hoá? Gõ phe của bạn đi, kẻo sư phụ niệm chú!', 'cta'),
]

VIENEU = {'dan': 'Đức Trí', 'ngo': 'Hải Đăng'}
ZERO = {'tang': 'tiendat', 'bat': 'quangminh'}

# ───────────────────────── ĐẠO CỤ ─────────────────────────
DA = (238, 196, 140); DA_TOI = (214, 164, 108); VIEN = (120, 76, 44)

def ban_tay(bg, cx, base_y, s, up=True, prog=1.0):
    """Bàn tay Phật khổng lồ (FLAT): lòng bàn tay + 5 ngón dựng như cột trụ. s = bề ngang lòng bàn tay."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rise = int((1 - prog) * H * 0.6)
    by = base_y + rise
    pw, ph = s, s * 0.75
    fingers = [(-0.40, 0.62, 0.16), (-0.18, 0.86, 0.17), (0.04, 0.92, 0.17), (0.25, 0.80, 0.16), (0.50, 0.42, 0.15)]
    for fx, fl, fw in fingers:                         # ngón
        x0 = cx + fx * pw; w = fw * pw; top = by - ph - fl * pw
        if fx > 0.45:                                  # ngón cái nghiêng ra ngoài
            x0 = cx + 0.46 * pw; top = by - ph * 0.9 - fl * pw
        d.rounded_rectangle([x0 - w / 2, top, x0 + w / 2, by - ph * 0.5], radius=int(w / 2), fill=DA, outline=VIEN, width=6)
        d.rectangle([x0 + w * 0.12, top + w * 0.5, x0 + w / 2 - 6, by - ph * 0.55], fill=DA_TOI)
        d.arc([x0 - w * 0.3, top + fl * pw * 0.45, x0 + w * 0.3, top + fl * pw * 0.45 + w * 0.3], 200, 340, fill=VIEN, width=4)
    d.rounded_rectangle([cx - pw / 2, by - ph, cx + pw / 2, by + ph * 0.6], radius=int(pw * 0.22), fill=DA, outline=VIEN, width=6)
    d.arc([cx - pw * 0.35, by - ph * 0.55, cx + pw * 0.25, by - ph * 0.05], 200, 330, fill=VIEN, width=5)
    bg.alpha_composite(lay)
    return by - ph                                      # đỉnh lòng bàn tay (chỗ đứng)

def vong_sang(bg, cx, cy, r, t, col=(250, 214, 90)):
    """Vòng kim cô 'phát sáng' kiểu FLAT: các vành đồng tâm viền đều, nhấp nháy theo t (không glow/blur)."""
    d = ImageDraw.Draw(bg, 'RGBA')
    for k in range(3):
        rr = r + k * 18 + 10 * math.sin(2 * math.pi * (t * 3 + k * 0.3))
        a = int(200 - 60 * k)
        d.ellipse([cx - rr, cy - rr * 0.38, cx + rr, cy + rr * 0.38], outline=col + (a,), width=6 - k)

def tia_dau(bg, cx, cy, t):
    """vạch đau zigzag quanh đầu."""
    d = ImageDraw.Draw(bg, 'RGBA')
    for k, ang in enumerate([-150, -110, -70, -30]):
        a = math.radians(ang); r0 = 150 + 12 * math.sin(t * 20 + k)
        x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * r0
        pts = [(x0, y0)]
        for j in range(1, 4):
            rr = r0 + j * 22
            off = 10 if j % 2 else -10
            pts.append((cx + math.cos(a) * rr + off, cy + math.sin(a) * rr))
        d.line(pts, fill=(200, 40, 40, 230), width=6)

def bg_nguhanh():
    p = os.path.join(NEN, '06-ngu-hanh-son.png')
    if os.path.exists(p):
        im = Image.open(p).convert('RGBA')
        s = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x = (im.width - W) // 2; y = (im.height - H) // 2
        return im.crop((x, y, x + W, y + H))
    # dự phòng: núi 5 đỉnh vẽ code (flat)
    im = Image.new('RGBA', (W, H), (246, 206, 150, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, int(H * 0.3)], fill=(248, 220, 170, 255))
    d.ellipse([W * 0.6, H * 0.08, W * 0.8, H * 0.19], fill=(252, 236, 196, 255))
    for i, (fx, top) in enumerate([(0.12, 0.42), (0.32, 0.28), (0.52, 0.24), (0.72, 0.30), (0.90, 0.46)]):
        d.rounded_rectangle([W * fx - 80, H * top, W * fx + 80, H * 0.9], radius=70, fill=(150, 130, 100, 255), outline=(96, 80, 60, 255), width=5)
    d.rectangle([0, int(H * 0.62), W, H], fill=(132, 112, 84, 255))
    d.line([0, int(H * 0.62), W, int(H * 0.62)], fill=(96, 80, 60, 255), width=5)
    d.ellipse([W * 0.36, H * 0.60, W * 0.64, H * 0.74], fill=(70, 56, 44, 255))
    return im

def head_only(spr, frac=0.48):
    return spr.crop((0, 0, spr.width, int(spr.height * frac)))

# ───────────────────────── RENDER SHOT ─────────────────────────
def render_frame(shot, t, extra):
    br = math.sin(2 * math.pi * t * 1.3)
    mo = extra.get('mouth', 'noi')
    gy = int(H * 0.88)

    if shot == 'hook':
        bg = bg_thientinh(off=t * 140)
        for px in (0.16, 0.84):
            paste_mid(bg, silhouette(sprite('tieu-yeu', h=230), col=(150, 60, 48)), int(W * px), int(H * 0.80))
        nk = sprite('ngo-khong', 'quyet', 'cuoi', h=640)
        soft_shadow(bg, W // 2, gy, w=160, a=90)
        paste_mid(bg, nk, W // 2, gy + int(4 * br))
        pop_text(bg, '72 PHÉP · 108.000 DẶM', int(H * 0.15), min(1, t * 2.2), color=(255, 226, 120), fnt=F_BIG)
        return ken(bg.convert('RGB'), 1.06 - 0.05 * t)

    if shot == 'niemchu':
        bg = bg_duongxa(off=40)
        dt = sprite('duong-tang', 'quyet', mo, h=560)
        soft_shadow(bg, int(W * 0.32), gy, w=130, a=85)
        paste_mid(bg, dt, int(W * 0.32), gy)
        nk = sprite('ngo-khong', 'ngac', 'o', h=420, flip=True)
        soft_shadow(bg, int(W * 0.76), gy, w=100, a=80)
        paste_mid(bg, nk, int(W * 0.76), gy)
        vong_sang(bg, int(W * 0.76), gy - int(420 * 0.79), 62, t)
        pop_text(bg, 'KHẨN CÔ CHÚ', int(H * 0.15), min(1, t * 2), color=KEM, fnt=F_BIG)
        return bg.convert('RGB')

    if shot == 'omdau':
        bg = bg_duongxa(off=40)
        random.seed(int(t * 200))
        sx, sy = shake(10)
        nk = sprite('ngo-khong', 'buon', mo, h=620)
        nk = nk.rotate(8 * math.sin(t * 2 * math.pi * 3), expand=True, resample=Image.BICUBIC)
        soft_shadow(bg, W // 2, gy, w=150, a=85)
        paste_mid(bg, nk, int(W / 2 + sx), int(gy + sy))
        hy = gy - int(620 * 0.82)
        vong_sang(bg, W // 2, hy, 100, t, col=(255, 200, 70))
        tia_dau(bg, W // 2, hy + 40, t)
        return bg.convert('RGB')

    if shot == 'batmaon':
        bg = bg_thientinh(off=60 + t * 60)
        ng = sprite('bach-long-ma', 'hien', 'mim', h=420)
        soft_shadow(bg, int(W * 0.34), gy, w=140, a=85)
        paste_mid(bg, ng, int(W * 0.34), gy)
        nk = sprite('ngo-khong', 'ngac' if t > 0.55 else 'hien', 'o' if t > 0.55 else 'cuoi', h=440, flip=True)
        soft_shadow(bg, int(W * 0.76), gy, w=100, a=80)
        paste_mid(bg, nk, int(W * 0.76), gy)
        pop_text(bg, 'BẬT MÃ ÔN', int(H * 0.14), min(1, t * 2.2), color=(255, 226, 120), fnt=F_TITLE)
        pop_text(bg, '= CHĂN NGỰA', int(H * 0.235), min(1, (t - 0.45) * 3), color=(255, 160, 120), fnt=F_BIG)
        return ken(bg.convert('RGB'), 1.0 + 0.04 * t)

    if shot == 'daina':
        bg = bg_thientinh(off=t * 220)
        for i, px in enumerate([0.12, 0.30, 0.70, 0.88]):
            sil = silhouette(sprite('tieu-yeu', h=220), col=(150, 60, 48))
            paste_mid(bg, sil.rotate(25 * math.sin(t * 6 + i), expand=True), int(W * px), int(H * 0.82))
        nk = sprite('ngo-khong', 'quyet', mo, h=620)
        soft_shadow(bg, W // 2, gy, w=150, a=90)
        paste_mid(bg, nk, W // 2, gy + int(6 * br))
        pop_text(bg, 'ĐẠI NÁO THIÊN CUNG', int(H * 0.14), min(1, t * 2), color=(255, 226, 120), fnt=F_BIG)
        chip(bg, 'gậy 13.500 cân', int(W * 0.5), int(H * 0.21), col=(150, 58, 44))
        return ken(bg.convert('RGB'), 1.05 - 0.04 * t)

    if shot == 'bantay':
        bg = bg_thientinh(off=300)
        top = ban_tay(bg, W // 2, int(H * 0.86), 430, prog=min(1.0, t * 1.6))
        nk = sprite('ngo-khong', 'ngac', 'o', h=150)
        paste_mid(bg, nk, W // 2, int(top + 20))
        pop_text(bg, 'BÀN TAY NHƯ LAI', int(H * 0.13), min(1, (t - 0.3) * 2.5), color=(255, 226, 120), fnt=F_BIG)
        return ken(bg.convert('RGB'), 1.0 + 0.06 * t, dy=0.3)

    if shot == 'cotru':
        bg = bg_thientinh(off=380)
        z = 1.0 + 0.9 * min(1.0, t * 1.2)                  # zoom ra để lộ: cột trụ = ngón tay
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ban_tay(lay, W // 2, int(H * 0.98), 430)
        nk = sprite('ngo-khong', 'cuoi_nham', 'cuoi', h=120)
        paste_mid(lay, nk, int(W * 0.47), int(H * 0.98 - 430 * 0.75 - 430 * 0.4))
        d = ImageDraw.Draw(lay)
        for k in range(4):                                  # nét chữ nguệch ngoạc trên ngón
            yk = H * 0.98 - 430 * 0.75 - 430 * 0.55 - k * 22
            d.line([W * 0.48 + 6, yk, W * 0.48 + 26, yk - 8], fill=(40, 30, 30, 255), width=4)
        zz = 2.2 - (z - 1.0)                                # từ cận (2.2) → toàn cảnh (1.3)
        lw, lh = int(W * zz), int(H * zz)
        big = lay.resize((lw, lh), Image.LANCZOS)
        fx, fy = W * 0.48 * zz, H * 0.5 * zz
        bg.alpha_composite(big, (int(W * 0.48 - fx), int(H * 0.45 - fy + (zz - 1.3) * 120)))
        if t > 0.55:
            pop_text(bg, '5 CỘT TRỤ = 5 NGÓN TAY', int(H * 0.13), min(1, (t - 0.55) * 3), color=(255, 226, 120), fnt=F_BIG)
        return bg.convert('RGB')

    if shot == 'nguhanh':
        bg = bg_nguhanh()
        nk = head_only(sprite('ngo-khong', 'buon', 'mim', h=230, drop=('vu_khi',)), 0.5)
        hx, hy = int(W * 0.47), int(H * 0.905)
        bob = int(4 * br)
        bg.alpha_composite(nk, (hx - nk.width // 2, hy - nk.height + bob))
        pop_text(bg, '500 NĂM', int(H * 0.13), min(1, t * 2.2), color=(255, 226, 120), fnt=F_TITLE)
        return ken(bg.convert('RGB'), 1.0 + 0.05 * t)

    if shot == 'kimco':
        bg = bg_toi(vign=True)
        nk = sprite('ngo-khong', 'buon', 'mim', h=1500)
        paste_mid(bg, nk, W // 2, int(H * 1.45))
        hy = int(H * 1.45 - 1500 * 0.86)
        vong_sang(bg, W // 2, hy + 140, 230, t)
        pop_text(bg, 'VÒNG KIM CÔ', int(H * 0.13), min(1, t * 2.2), color=(255, 226, 120), fnt=F_TITLE)
        return ken(bg.convert('RGB'), 1.0 + 0.05 * t)

    if shot == 'moduong':
        bg = bg_duongxa(off=t * 320)
        nk = sprite('ngo-khong', 'hien', 'mim', h=520)
        s, lift = walk_tf(nk, (t * 2.2) % 1.0)
        soft_shadow(bg, W // 2, gy, w=110, a=80)
        bg.alpha_composite(s, (W // 2 - s.width // 2, gy - lift - s.height))
        pop_text(bg, 'Mở đường · 14 năm', int(H * 0.15), min(1, t * 1.8), color=KEM, fnt=F_BIG)
        return bg.convert('RGB')

    if shot == 'batgioi':
        bg = bg_duongxa(off=200)
        bgi = sprite('bat-gioi', 'cuoi_nham', mo, h=540)
        soft_shadow(bg, int(W * 0.32), gy, w=140, a=85)
        paste_mid(bg, bgi.rotate(-5, expand=True, resample=Image.BICUBIC), int(W * 0.32), gy)
        nk = sprite('ngo-khong', 'hien', 'mim', h=440, flip=True)
        soft_shadow(bg, int(W * 0.76), gy, w=100, a=80)
        paste_mid(bg, nk, int(W * 0.76), gy + int(3 * br))
        pop_text(bg, '"Hầu ca ngoan quá!"', int(H * 0.15), min(1, t * 1.8), color=KEM, fnt=F_BIG)
        return bg.convert('RGB')

    if shot == 'thanhphat':
        bg = bg_cung()
        halo_flat(bg, int(W * 0.58), int(H * 0.42), int(W * 0.20), t)
        dt = sprite('duong-tang', 'hien', 'cuoi', h=420)
        soft_shadow(bg, int(W * 0.22), int(H * 0.82), w=100, a=80)
        paste_mid(bg, dt, int(W * 0.22), int(H * 0.82))
        a = sprite('ngo-khong', 'ngac', 'o', h=520)
        b = sprite('ngo-khong', 'cuoi_nham', 'cuoi', h=520, drop=('vong_tran',))
        k = max(0.0, min(1.0, (t - 0.55) / 0.2))            # vòng biến mất
        nk = Image.blend(a, b.resize(a.size), k) if a.size != b.size else Image.blend(a, b, k)
        soft_shadow(bg, int(W * 0.58), int(H * 0.82), w=120, a=80)
        paste_mid(bg, nk, int(W * 0.58), int(H * 0.82))
        pop_text(bg, 'ĐẤU CHIẾN THẮNG PHẬT', int(H * 0.13), min(1, t * 2), color=(255, 226, 120), fnt=F_BIG)
        pop_text(bg, 'Vòng mất… hay không cần nữa?', int(H * 0.215), min(1, (t - 0.6) * 3), color=KEM, fnt=font(30))
        return ken(bg.convert('RGB'), 1.0 + 0.03 * t)

    if shot == 'chot':
        bg = bg_duongxa(off=300 + t * 300)
        gy2 = int(H * 0.90)
        team = [('sa-tang', 'hien', 'mim', 262), ('bach-long-ma', 'hien', 'mim', 236),
                ('duong-tang', 'hien', 'mim', 272), ('bat-gioi', 'cuoi_nham', 'mim', 258),
                ('ngo-khong', 'quyet', 'mim', 270)]
        base, step = W * 0.11, W * 0.195; cyc = t * 2.0
        for i in sorted(range(len(team)), key=lambda i: team[i][3]):
            ma, bc, mi, hh = team[i]
            s, lift = walk_tf(sprite(ma, bc, mi, h=hh), (cyc + i * 0.42) % 1.0)
            x = int(base + i * step)
            soft_shadow(bg, x, gy2, w=max(30, int(56 - lift * 0.3)), a=78)
            bg.alpha_composite(s, (x - s.width // 2, gy2 - lift - s.height))
        pop_text(bg, 'Tự do — hay đã thuần?', int(H * 0.14), min(1, t * 1.5), color=KEM, fnt=font(34))
        return bg.convert('RGB')

    if shot == 'cta':
        bg = bg_toi()
        nk = sprite('ngo-khong', 'cuoi_nham', 'cuoi', h=560)
        paste_mid(bg, nk, W // 2, int(H * 0.62))
        d = ImageDraw.Draw(bg, 'RGBA')
        for i, (lab, col) in enumerate([('ANH HÙNG TỰ DO', (46, 125, 107)), ('BỊ THUẦN HOÁ', (150, 60, 55))]):
            if t < 0.18 + i * 0.18:
                continue
            hy = int(H * 0.70) + i * 96
            d.rounded_rectangle([int(W * 0.08), hy, int(W * 0.92), hy + 76], radius=18, fill=col + (240,))
            tw = d.textlength(lab, font=F_LAB)
            d.text(((W - tw) / 2, hy + 22), lab, font=F_LAB, fill=(255, 255, 255))
        pop_text(bg, 'Bạn chọn phe nào?', int(H * 0.15), min(1, t * 1.8), color=(248, 224, 150), fnt=F_BIG)
        return bg.convert('RGB')
    raise ValueError(shot)

# ───────────────────────── GIỌNG (VieNeu + ZeroTTS, có cache) ─────────────────────────
def trim(a, sr):
    idx = np.where(np.abs(a) > 0.012)[0]
    return a[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.06 * sr)] if idx.size else a

def gen_voices():
    cache = os.path.join(WORK, 'voices.npz')
    sig = hashlib.md5('|'.join(w + t for w, t, _ in LINES).encode('utf-8')).hexdigest()
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=True)
        if z['sig'].item() == sig:
            return [z['a%d' % i].astype(np.float32) for i in range(len(LINES))]
    outs = [None] * len(LINES)
    vn = None; zt = None
    for i, (who, text, _) in enumerate(LINES):
        if who in VIENEU:
            if vn is None:
                from vieneu import Vieneu
                vn = Vieneu()
            a = np.asarray(vn.infer(text, voice=VIENEU[who]), dtype=np.float32).reshape(-1)
            a = trim(a, 48000)
            a44 = S.resample_poly(a, 147, 160).astype(np.float32)        # 48k → 44.1k
        else:
            if zt is None:
                from zerotts import ZeroTTS, normalize_vi_text
                zt = (ZeroTTS.from_pretrained('zeroweight-ai/ZeroTTS'), normalize_vi_text)
            tts, norm = zt
            np.random.seed(11)
            a = tts.synthesize(norm(text), voice=ZERO[who], cfg_scale=1.0).reshape(-1).astype(np.float32)
            a = trim(a, tts.sample_rate)
            a44 = S.resample_poly(a, SR, tts.sample_rate).astype(np.float32)
        a44 = 0.9 * a44 / (np.max(np.abs(a44)) or 1)
        outs[i] = a44
        print('  câu %d [%s] %.2fs' % (i + 1, who, a44.size / SR), flush=True)
    np.savez(cache, sig=sig, **{'a%d' % i: a for i, a in enumerate(outs)})
    return outs

def build_audio(voices, seg_starts, seg_shot, total_s):
    buf = np.zeros(int(total_s * SR) + SR)
    # nhạc nền: bản F "Tây Hành 3 – tằng" (CHỐT 28/11) tự tổng hợp (nhac_tay_du.py) — không bản quyền
    import nhac_tay_du as NH
    nh = getattr(NH, 'ban_' + os.environ.get('NHAC', 'f').lower())(L=total_s + 1, tra_ve=True)
    nh = 0.10 * nh / (np.max(np.abs(nh)) or 1)
    fo = int(1.5 * SR); nh[int(total_s * SR) - fo:int(total_s * SR)] *= np.linspace(1, 0, fo)
    put(buf, 0.0, nh[:int(total_s * SR)])
    for st, shot in zip(seg_starts, seg_shot):
        # (bỏ whoosh "xịt khói" đầu mỗi cảnh — người dùng thấy chói tai, 28/11)
        if shot in ('hook', 'bantay', 'thanhphat'):
            put(buf, st + 0.08, tone(293.66, 1.0, amp=0.06, r=0.7))
        if shot in ('omdau', 'nguhanh', 'kimco'):
            put(buf, st + 0.12, thud(0.55))       # bỏ clash (tiếng xì nhiễu) — người dùng nghe chói, 28/11
        if shot == 'daina':
            put(buf, st + 0.3, clash(0.3)); put(buf, st + 0.9, clash(0.25))
    for st, v in zip(seg_starts, voices):
        i0 = int(st * SR); i1 = min(len(buf), i0 + v.size)
        buf[i0:i1] *= 0.4
        put(buf, st, v, g=0.98)
    return 0.92 * buf / (np.max(np.abs(buf)) or 1)

# ───────────────────────── MAIN ─────────────────────────
def main():
    os.makedirs(WORK, exist_ok=True); os.makedirs(OUTDIR, exist_ok=True)
    for old in glob.glob(os.path.join(WORK, 'f_*.png')):
        os.remove(old)
    print('• Tạo giọng…', flush=True)
    voices = gen_voices()
    GAP = 0.25
    seg_frames = [int(round((v.size / SR + GAP) * FPS)) for v in voices]
    seg_starts, acc = [], 0.0
    for v in voices:
        seg_starts.append(acc); acc += v.size / SR + GAP
    total_f = sum(seg_frames); total_s = total_f / FPS
    seg_shot = [s for _, _, s in LINES]
    print('• Tổng: %.1fs · %d khung' % (total_s, total_f), flush=True)
    mouth_seq = {i: mouths_for(voices[i]) for i, (w, _, _) in enumerate(LINES) if w != 'dan'}

    only = os.environ.get('CHI_SHOT')                       # xem nhanh 1 khung giữa mỗi shot
    if only:
        for li, shot in enumerate(seg_shot):
            render_frame(shot, 0.7, {'mouth': 'noi'}).save(os.path.join(WORK, 'xem_%02d_%s.png' % (li + 1, shot)))
        print('xem khung ở', WORK); return

    gi = 0
    for li, (nf, shot) in enumerate(zip(seg_frames, seg_shot)):
        for k in range(nf):
            t = k / max(1, nf - 1)
            extra = {}
            if li in mouth_seq:
                ms = mouth_seq[li]; extra['mouth'] = ms[min(len(ms) - 1, int(t * len(ms)))]
            bg = render_frame(shot, t, extra).convert('RGBA')
            badge(bg, 'NGỘ KHÔNG · Short 03')
            fade = (k + 1) / 4 if k < 3 else (nf - k) / 4 if k > nf - 4 else 1.0
            if fade < 1.0:
                bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - fade)))))
            bg.convert('RGB').save(os.path.join(WORK, 'f_%04d.png' % gi)); gi += 1
        print('\r  shot %d/%d (%s)      ' % (li + 1, len(LINES), shot), end='', flush=True)
    print()
    wav = os.path.join(WORK, 'tieng.wav')
    sf.write(wav, build_audio(voices, seg_starts, seg_shot, total_s).astype(np.float32), SR)
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    silent = os.path.join(WORK, 'silent.mp4')
    subprocess.run([ff, '-y', '-framerate', str(FPS), '-i', os.path.join(WORK, 'f_%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', silent], check=True, capture_output=True)
    out = os.path.join(OUTDIR, 'short03-full.mp4')
    subprocess.run([ff, '-y', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out],
                   check=True, capture_output=True)
    print('XONG →', out, '|', '%.1fs' % total_s)

if __name__ == '__main__':
    main()
