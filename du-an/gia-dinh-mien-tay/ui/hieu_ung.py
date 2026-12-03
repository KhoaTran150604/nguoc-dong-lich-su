"""HIỆU ỨNG DỰNG DÙNG CHUNG – mọi tập Gia đình miền Tây (từ tập 03). Học từ Hẻm Chibi (thu-vien/doi-thu/hem-chibi-cach-dung.md).
Màu phẳng + viền, không gradient/blur/glow. Mọi hàm nhận t (giây kể từ lúc hiệu ứng bắt đầu) để bật nảy khi dựng video;
storyboard gọi với t mặc định (= trạng thái đứng yên).

    bong_thoai(c, '**Mở hàng** mà bán thiếu…', x, y, duoi)   bong bóng trắng, từ khoá **…** chữ đỏ nền vàng nhạt
    chu_dan(c, '6 GIỜ SÁNG', 'MỞ HÀNG CẤM BÁN THIẾU!')         chữ dẫn vàng viền đen ở 1/6 trên khung
    tuong_thanh(c, 'RẸT RẸT!', x, y)                         chữ tượng thanh vàng viền đen, nghiêng, bật nảy
    vach_rung(c, x, y, r)                                    3–4 vạch rung quanh vật
    vet_toc_do(c, x0, y0, x1, y1)                            vệt tốc độ sau vật đang lao
    icon(c, '!', x, y)   '!' '?' 'mo_hoi' 'gan' 'tim' 'sao' 'hon'
    end_card(c, t)                                           1s cuối: GIA ĐÌNH MIỀN TÂY + nút ĐĂNG KÝ
    python hieu_ung.py → bang-hieu-ung.png
"""
import math
import os
import re
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, poly, oval  # noqa: E402

W, H = 1080, 1920
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
FBLACK = skia.Typeface('Segoe UI Black') or FB
VIEN = 0xFF2A1E18
VANG = 0xFFFFD43B
DO = 0xFFD8352B
NEN_TU_KHOA = 0xFFFFF0A8


T_MAC = None      # video đặt = số giây từ đầu cảnh → mọi hiệu ứng không truyền t tự bật nảy đầu cảnh


def nay(t, dai=0.22):
    """hệ số scale bật nảy: 0 → 1.18 → 1.0 trong `dai` giây (t=None → dùng T_MAC; cả hai None → 1)."""
    if t is None:
        t = T_MAC
    if t is None or t >= dai:
        return 1.0
    if t <= 0:
        return 0.0
    u = t / dai
    return 1.18 * math.sin(u * math.pi / 2) if u < 0.7 else 1.18 - 0.18 * (u - 0.7) / 0.3


def _chu_vien(c, s, x, y, f, col, vien=VIEN, w=10):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=vien,
                   StrokeJoin=skia.Paint.kRound_Join)
    c.drawString(s, x, y, f, p)
    c.drawString(s, x, y, f, to(col))


# ------------------------------------------------------------------ bong bóng thoại
def _tach(s):
    """'a **b** c' → [(từ, có_tô)]"""
    out = []
    for i, phan in enumerate(re.split(r'\*\*', s)):
        for tu in phan.split():
            out.append((tu, i % 2 == 1))
    return out


def bong_thoai(c, s, x, y, duoi, size=40, rong=860, can='giua', t=None):
    """bong bóng trắng bo tròn viền đen, đuôi chỉ `duoi` (x, y) – người nói. Từ khoá trong **…**: chữ đỏ trên nền vàng nhạt.
    x = tâm (can='giua') hoặc dính mép trái/phải. Tự xuống dòng. Trả về đáy bong bóng."""
    f = skia.Font(FB, size); sp = f.measureText(' ')
    tu = _tach(s)
    dong, cur, cw = [], [], 0
    for w_, k in tu:
        ww = f.measureText(w_)
        if cur and cw + sp + ww > rong:
            dong.append(cur); cur, cw = [], 0
        cur.append((w_, k, ww)); cw += (sp if cw else 0) + ww
    dong.append(cur)
    rong_d = [sum(ww for _, _, ww in d) + sp * (len(d) - 1) for d in dong]
    w = max(rong_d) + 70; lh = size * 1.36; h = 30 + lh * len(dong)
    if can == 'trai':
        x0 = 28
    elif can == 'phai':
        x0 = W - 28 - w
    else:
        x0 = max(28, min(W - 28 - w, x - w / 2))
    k = nay(t)
    if k <= 0:
        return y
    c.save()
    cx_, cy_ = min(max(duoi[0], x0 + 40), x0 + w - 40), y + h
    c.translate(cx_, cy_); c.scale(k, k); c.translate(-cx_, -cy_)
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y, w, h), 30, 30))
    if duoi[1] > y + h:
        tx = cx_
        d = poly([(tx - 20, y + h - 3), (tx + 20, y + h - 3), duoi])
    else:
        ben = x0 + 3 if duoi[0] <= x0 + w / 2 else x0 + w - 3
        d = poly([(ben, y + h / 2 - 20), (ben, y + h / 2 + 20), duoi])
    for path in (d, p):
        c.drawPath(path, to(0xFFFFFFFF)); c.drawPath(path, net(5, VIEN))
    c.drawRect(skia.Rect.MakeXYWH(x0 + 22, y + h - 10, w - 44, 4), to(0xFFFFFFFF))   # che chỗ đuôi nối
    if duoi[1] > y + h:
        c.drawRect(skia.Rect.MakeXYWH(cx_ - 17, y + h - 8, 34, 8), to(0xFFFFFFFF))
    for i, d_ in enumerate(dong):
        xx = x0 + (w - rong_d[i]) / 2; yy = y + 15 + lh * i + size * 1.02
        for j, (w_, kh, ww) in enumerate(d_):
            if kh:
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx - 6, yy - size * 0.92, ww + 12, size * 1.18), 8, 8), to(NEN_TU_KHOA))
                c.drawString(w_, xx, yy, f, to(DO))
            else:
                c.drawString(w_, xx, yy, f, to(0xFF2A1E18))
            xx += ww + sp
    c.restore()
    return y + h


# ------------------------------------------------------------------ chữ dẫn, tượng thanh
def chu_dan(c, dong1, dong2=None, y=250, t=None):
    """chữ dẫn vàng viền đen ở 1/6 trên khung; dòng 2 (nếu có) đỏ cam, nhỏ hơn."""
    k = nay(t)
    if k <= 0:
        return
    c.save(); c.translate(W / 2, y); c.scale(k, k); c.translate(-W / 2, -y)
    f1 = skia.Font(FBLACK, 96); w1 = f1.measureText(dong1)
    _chu_vien(c, dong1, (W - w1) / 2, y, f1, VANG, w=16)
    if dong2:
        sz = 72
        while skia.Font(FBLACK, sz).measureText(dong2) > W - 80:
            sz -= 4
        f2 = skia.Font(FBLACK, sz); w2 = f2.measureText(dong2)
        _chu_vien(c, dong2, (W - w2) / 2, y + sz * 1.25, f2, 0xFFFF6A2A, w=14)
    c.restore()


def tuong_thanh(c, s, x, y, size=110, goc=-8, col=VANG, t=None):
    k = nay(t)
    if k <= 0:
        return
    c.save(); c.translate(x, y); c.rotate(goc); c.scale(k, k)
    f = skia.Font(FBLACK, size); w = f.measureText(s)
    _chu_vien(c, s, -w / 2, size * 0.35, f, col, w=size * 0.16)
    c.restore()


def vach_rung(c, x, y, r=120, n=4, goc0=-60, col=VIEN):
    """vạch rung ngắn toả quanh vật (1 bên), kiểu manga."""
    for i in range(n):
        a = math.radians(goc0 + i * 30)
        x1, y1 = x + math.cos(a) * r, y + math.sin(a) * r
        x2, y2 = x + math.cos(a) * (r + 60), y + math.sin(a) * (r + 60)
        c.drawLine(x1, y1, x2, y2, net(9, col))


def vet_toc_do(c, x0, y0, x1, y1, n=4, rong=70, col=0xCCFFFFFF):
    """vệt tốc độ: n vạch song song phía sau vật đi từ (x0,y0) → (x1,y1)."""
    a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a), math.cos(a)
    for i in range(n):
        o = (i - (n - 1) / 2) * rong / max(1, n - 1)
        dd = 0.25 + 0.75 * ((i * 37) % 10) / 10
        xa, ya = x0 + nx * o, y0 + ny * o
        xb, yb = xa + (x1 - x0) * dd, ya + (y1 - y0) * dd
        c.drawLine(xa, ya, xb, yb, net(12, VIEN)); c.drawLine(xa, ya, xb, yb, net(6, col))


# ------------------------------------------------------------------ icon manga
def icon(c, kieu, x, y, s=1.0, t=None):
    k = nay(t)
    if k <= 0:
        return
    c.save(); c.translate(x, y); c.scale(s * k, s * k)
    if kieu in ('!', '?'):
        f = skia.Font(FBLACK, 120)
        col = DO if kieu == '!' else 0xFF3E7CC4
        _chu_vien(c, kieu, -f.measureText(kieu) / 2, 40, f, col, vien=0xFFFFFFFF, w=22)
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, Color=VIEN)
        c.drawString(kieu, -f.measureText(kieu) / 2, 40, f, p)
        c.drawString(kieu, -f.measureText(kieu) / 2, 40, f, to(col))
    elif kieu == 'mo_hoi':
        p = skia.Path(); p.moveTo(0, -40); p.cubicTo(30, 0, 26, 34, 0, 34); p.cubicTo(-26, 34, -30, 0, 0, -40)
        c.drawPath(p, to(0xFF8FD0F2)); c.drawPath(p, net(5, VIEN))
        c.drawPath(oval(-8, 14, 6, 9), to(0xFFFFFFFF))
    elif kieu == 'gan':     # gân giận chữ thập đỏ
        for g in (0, 90, 180, 270):
            c.save(); c.rotate(g)
            q = skia.Path(); q.moveTo(8, -30); q.quadTo(12, -10, 30, -8)
            c.drawPath(q, net(16, VIEN)); c.drawPath(q, net(9, DO)); c.restore()
    elif kieu == 'tim':
        p = skia.Path(); p.moveTo(0, 30); p.cubicTo(-50, -6, -30, -46, 0, -20); p.cubicTo(30, -46, 50, -6, 0, 30)
        c.drawPath(p, to(0xFFE84A6A)); c.drawPath(p, net(5, VIEN))
    elif kieu == 'sao':     # ✨ lấp lánh
        for dx, dy, r in ((0, 0, 34), (40, -30, 18), (-34, 26, 14)):
            pts = []
            for i in range(8):
                rr = r if i % 2 == 0 else r * 0.3
                a = i * math.pi / 4
                pts.append((dx + math.cos(a) * rr, dy + math.sin(a) * rr))
            pp = poly(pts); c.drawPath(pp, to(0xFFFFE066)); c.drawPath(pp, net(4, VIEN))
    elif kieu == 'hon':     # hồn bay ra
        p = skia.Path(); p.moveTo(-30, 0); p.cubicTo(-34, -60, 34, -60, 30, 0)
        p.quadTo(20, 30, 10, 20); p.quadTo(0, 44, -10, 22); p.quadTo(-22, 34, -30, 0); p.close()
        c.drawPath(p, to(0xE6FFFFFF)); c.drawPath(p, net(5, VIEN))
        for dx in (-11, 11):
            c.drawPath(oval(dx, -20, 4, 7), to(VIEN))
    elif kieu == 'ruoi':
        c.drawPath(oval(0, 0, 10, 8), to(VIEN))
        for dx in (-9, 9):
            c.drawPath(oval(dx, -10, 9, 6), to(0xCCDDEEFF)); c.drawPath(oval(dx, -10, 9, 6), net(2.5, VIEN))
    c.restore()


# ------------------------------------------------------------------ end card
def end_card(c, t=None):
    c.save(); c.clipRect(skia.Rect.MakeWH(W, H))
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xFFFFF3D6))
    for i in range(0, W + H, 120):          # sọc chéo phẳng
        c.drawLine(i, 0, i - H, H, net(36, 0xFFFFE7B0))
    c.restore()
    k = nay(t, 0.3)
    c.save(); c.translate(W / 2, 820); c.scale(k, k); c.translate(-W / 2, -820)
    fs = skia.Font(FBLACK, 64); ss = 'SERIES'
    _chu_vien(c, ss, (W - fs.measureText(ss)) / 2, 630, fs, 0xFFFFFFFF, w=12)
    f = skia.Font(FBLACK, 110)
    for i, s in enumerate(('GIA ĐÌNH', 'MIỀN TÂY')):
        _chu_vien(c, s, (W - f.measureText(s)) / 2, 760 + i * 140, f, 0xFF2E8A5A if i else 0xFFFF8A2A, w=18)
    c.restore()
    nut = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(270, 1080, 540, 140), 70, 70)
    c.drawRRect(nut, to(DO)); c.drawRRect(nut, net(8, VIEN))
    f2 = skia.Font(FBLACK, 64); s = 'ĐĂNG KÝ'
    c.drawString(s, (W - f2.measureText(s)) / 2, 1172, f2, to(0xFFFFFFFF))
    f3 = skia.Font(FB, 40); s3 = 'Tập mới mỗi ngày'
    c.drawString(s3, (W - f3.measureText(s3)) / 2, 1290, f3, to(0xFF6B4A3A))


def main():
    s = skia.Surface(W * 2, H); c = s.getCanvas(); c.clear(0xFF9BB7C4)
    chu_dan(c, '6 GIỜ SÁNG', 'MỞ HÀNG CẤM BÁN THIẾU!')
    tuong_thanh(c, 'RẸT RẸT!', 540, 600)
    vach_rung(c, 300, 700)
    y = bong_thoai(c, '**Mở hàng** mà **bán thiếu** là xui nguyên ngày!', 540, 820, (300, 1150))
    bong_thoai(c, 'Chú **trả con** đi!', 540, y + 40, (900, 1300))
    vet_toc_do(c, 100, 1500, 500, 1500)
    for i, k in enumerate(('!', '?', 'mo_hoi', 'gan', 'tim', 'sao', 'hon', 'ruoi')):
        icon(c, k, 90 + i * 125, 1750)
    c.save(); c.translate(W, 0); end_card(c); c.restore()
    out = os.path.join(DIR, 'bang-hieu-ung.png'); s.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
