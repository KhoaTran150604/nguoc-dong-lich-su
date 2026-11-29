"""Storyboard tập 01 (bản 4) – HỘI ĂN LẸ: 10 khung 9:16 ghép 1 tấm để duyệt.
    python sb_02.py → khung-02/kNN.png (1080x1920) + storyboard-02.png
"""
import math
import os
import random
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
from nhan_vat import ve_nv, net, to, oval, poly, But, NET  # noqa: E402
from game import ve_dt_ngang  # noqa: E402
from dam_gio import ban_tron, ghe_nhua, thung_bia  # noqa: E402
from phong_ngu import ve_thanh_giuong  # noqa: E402

W, H = 1080, 1920
SAN = skia.Image.open(os.path.join(GOC, 'nen', 'san-rap.png'))
PHONG = skia.Image.open(os.path.join(GOC, 'nen', 'phong-ngu.png'))
CUA = skia.Image.open(os.path.join(GOC, 'nen', 'cua-phong.png'))
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())


def nen(c, img, x0, y0=0, zoom=1.0, dst=None):
    src = skia.Rect.MakeXYWH(x0, y0, (dst.width() if dst else W) / zoom, (dst.height() if dst else H) / zoom)
    c.drawImageRect(img, src, dst or skia.Rect.MakeWH(W, H), LOC)


def toi(c, a=0x99):
    c.drawRect(skia.Rect.MakeWH(W, H), to((a << 24) | 0x2A221E))


def nhan(c, s, x, y, size=58, col=0xFFFFFBF2, nen_col=0xFFC0392B):
    f = skia.Font(FB, size); w = f.measureText(s)
    r = skia.Rect.MakeXYWH(x - w / 2 - 28, y - size - 8, w + 56, size + 34)
    c.drawRoundRect(r, 22, 22, to(nen_col)); c.drawRoundRect(r, 22, 22, net(5))
    c.drawString(s, x - w / 2, y + 4, f, to(col))


def no(c, s, x, y, size=90, col=0xFFF2C14E, goc=-8):
    """chữ tượng thanh trong ngôi sao nổ (BỐP, CHÁT…)."""
    c.save(); c.rotate(goc, x, y)
    pts = []
    for i in range(24):
        r = size * (1.25 if i % 2 == 0 else 0.85)
        a = i * math.pi / 12
        pts.append((x + math.cos(a) * r * 1.5, y + math.sin(a) * r))
    p = poly(pts); c.drawPath(p, to(col)); c.drawPath(p, net(6))
    f = skia.Font(FB, size * 0.75); w = f.measureText(s)
    c.drawString(s, x - w / 2, y + size * 0.27, f, to(0xFFC0392B))
    c.restore()


def toc_do(c, x0, x1, y0, y1, n=10, seed=1):
    """vạch tốc độ (nét phẳng)."""
    r = random.Random(seed)
    for _ in range(n):
        y = r.uniform(y0, y1); x = r.uniform(x0, x1); d = r.uniform(80, 220)
        c.drawLine(x, y, x + d, y, net(6, 0x99FFFFFF))


def cuc_bui(c, cx, cy, R, t=0.0):
    """cục bụi quýnh nhau: mây tròn + tay chân, dép, sao ló ra."""
    B = But(c, 6)
    r = random.Random(int(t * 10) + 3)
    # tay chân ló ra (vẽ trước để mây đè gốc)
    chi = [(-160, 0xFFE9B994, 'tay'), (-60, 0xFFD9A57E, 'chan'), (20, 0xFFF0C29B, 'tay'), (95, 0xFFE2AE88, 'chan'),
           (150, 0xFFD9A57E, 'tay'), (-110, 0xFFE9B994, 'chan'), (200, 0xFFF0C29B, 'tay'), (250, 0xFFE2AE88, 'tay')]
    for i, (a, da, loai) in enumerate(chi):
        an = math.radians(a + r.uniform(-12, 12))
        a0 = (cx + math.cos(an) * R * 0.6, cy + math.sin(an) * R * 0.45)
        a1 = (cx + math.cos(an) * R * 1.25, cy + math.sin(an) * R * 0.95)
        mid = ((a0[0] + a1[0]) / 2 + r.uniform(-30, 30), (a0[1] + a1[1]) / 2 + r.uniform(-30, 30))
        B.ong([a0, mid, a1], 22, da)
        if loai == 'tay':
            B.ban_tay(a1[0], a1[1], 26, da, 1 if math.cos(an) > 0 else -1)
        else:
            B.khoi(oval(a1[0], a1[1], 40, 18), [0xFF4BAF6A, 0xFF3E7CC4, 0xFFE8B83A][i % 3])
    for i in range(14):                                         # mây bụi
        an = i / 14 * 2 * math.pi
        rr = R * r.uniform(0.32, 0.45)
        B.khoi(oval(cx + math.cos(an) * R * 0.62, cy + math.sin(an) * R * 0.42, rr, rr * 0.85), 0xFFEFE3CB if i % 2 else 0xFFE4D5B8)
    B.khoi(oval(cx, cy, R * 0.75, R * 0.55), 0xFFF3E9D4)
    for i in range(5):                                          # sao + xoắn
        x, y = cx + r.uniform(-R, R), cy + r.uniform(-R * 0.8, R * 0.5)
        pts = [(x + math.cos(k * math.pi / 5 - math.pi / 2) * (26 if k % 2 == 0 else 11),
                y + math.sin(k * math.pi / 5 - math.pi / 2) * (26 if k % 2 == 0 else 11)) for k in range(10)]
        B.khoi(poly(pts), 0xFFF2C14E)
    # một cái đầu Bảo ló ra (chỏm tóc vểnh) – biết ai đang bị quýnh
    B.khoi(oval(cx + R * 0.1, cy - R * 0.55, 70, 60), 0xFF231C1A)
    p = skia.Path(); p.moveTo(cx + R * 0.1, cy - R * 0.62); p.quadTo(cx + R * 0.18, cy - R * 0.95, cx + R * 0.28, cy - R * 0.80)
    c.drawPath(p, net(14, NET)); c.drawPath(p, net(8, 0xFF231C1A))


def dien_thoai_bay(c, x, y, goc):
    c.save(); c.rotate(goc, x, y)
    r = skia.Rect.MakeXYWH(x - 70, y - 36, 140, 72)
    c.drawRoundRect(r, 14, 14, to(0xFF2C3440)); c.drawRoundRect(r, 14, 14, net(5))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 58, y - 26, 116, 52), 6, 6, to(0xFF3A4E78))
    c.restore()


# ------------------------------------------------------------- 10 khung
def k01(c):
    # nửa trên: hội nhậu · nửa dưới: hội ăn lẹ
    tren = skia.Rect.MakeXYWH(0, 0, W, H / 2)
    c.save(); c.clipRect(tren)
    nen(c, SAN, 1500, 500, zoom=1.0, dst=tren)
    for m, x, g in [('ba', 330, 980), ('bac_hai', 740, 990)]:
        ve_nv(c, m, x, g, 1.05, tt=dict(bc='vui', mo=0.7, tay={1: (165, 15)} if m == 'ba' else {-1: (165, 15)}, cam_dt=False))
    thung_bia(c, 418, 948, 0.78)                  # thùng bia dưới gầm bàn
    ban_tron(c, 540, 700, 400, lon='bia')
    nhan(c, 'HỘI NHẬU', 540, 130, 50, nen_col=0xFF8E5A3A)
    c.restore()
    duoi = skia.Rect.MakeXYWH(0, H / 2, W, H / 2)
    c.save(); c.clipRect(duoi)
    nen(c, SAN, 700, 500, dst=duoi)
    for m, x, g, s in [('mai', 200, 1940, 1.0), ('ti', 400, 1930, 1.0), ('cu', 690, 1940, 1.0), ('teo', 880, 1950, 1.0)]:
        ve_nv(c, m, x, g, s, tt=dict(bc='lau_ca', nhin=0.0))
    ve_nv(c, 'bao', 540, 2000, 1.1, tt=dict(bc='lau_ca', chop=0, nghieng=-6, cam_dt=False))
    ban_tron(c, 540, 1820, 470)
    nhan(c, 'HỘI ĂN LẸ', 540, 1100, 50, nen_col=0xFF2F7FD0)
    c.restore()
    c.drawLine(0, H / 2, W, H / 2, net(10))


def k02(c):
    nen(c, SAN, 700, 300)
    ve_nv(c, 'ngoai', 120, 1450, 1.0, tt=dict(bc='so', mo=0.6, nghieng=4))
    for m, x, g, sc in [('cu', 300, 1700, 1.2), ('mai', 820, 1690, 1.2)]:
        ve_nv(c, m, x, g, sc, tt=dict(bc='vui', mo=0.9, nghieng=8 if x < 540 else -8, tay={1 if x < 540 else -1: (120, 60)}))
    ve_nv(c, 'bao', 560, 1820, 1.4, tt=dict(bc='vui', mo=1.0, nghieng=-4, tay={1: (110, 70)}, cam_dt=False))
    ban_tron(c, 540, 1620, 520, lon='trai')
    for i in range(5):                                          # chồng chén sạch: mép phải, ngoài vòng dĩa
        c.drawPath(oval(965, 1625 - i * 26, 62, 20), to(0xFFF7F4EC)); c.drawPath(oval(965, 1625 - i * 26, 62, 20), net(4))
    toc_do(c, 300, 800, 900, 1400, 12)
    nhan(c, 'ăn lia lịa', 760, 300, 54, nen_col=0xFFE8913A)


def k03(c):
    nen(c, SAN, 1500, 0)
    c.save(); c.rotate(-70, 260, 1640); ghe_nhua(c, 260, 1640, 1.8); c.restore()
    c.save(); c.rotate(80, 860, 1720); ghe_nhua(c, 860, 1720, 1.8); c.restore()
    for i, (m, x, g) in enumerate([('teo', 140, 1700), ('mai', 330, 1660), ('cu', 560, 1690), ('ti', 760, 1650), ('bao', 960, 1740)]):
        p = i * 1.3
        ve_nv(c, m, x, g, 1.05, tt=dict(bc='vui', nghieng=10, nhun=-0.03,
                                       chan={-1: max(0, math.sin(p)), 1: max(0, -math.sin(p))},
                                       tay={-1: (40, 60), 1: (-10, 60)}, cam_dt=False))
    toc_do(c, 0, 600, 1000, 1600, 14, 3)
    nhan(c, 'Vô phòng!!', 540, 300, 60)


def k03b(c):
    """5 đứa xô cửa ùa vô phòng."""
    nen(c, CUA, 1080)
    for m, x, g, sc, ng in [('ti', 330, 1330, 0.85, -8), ('mai', 700, 1330, 0.85, 8), ('cu', 230, 1560, 0.95, -12),
                            ('teo', 860, 1570, 0.95, 12)]:
        ve_nv(c, m, x, g, sc, tt=dict(bc='vui', nghieng=ng, nhun=-0.03, mo=0.8,
                                     tay={-1 if x < 540 else 1: (150, 20)}, cam_dt=False))
    ve_nv(c, 'bao', 520, 1760, 1.12, tt=dict(bc='vui', mo=1.0, nghieng=-6, nhun=-0.04,
                                             chan={1: 0.8}, tay={-1: (120, 10), 1: (150, 20)}, cam_dt=False))
    toc_do(c, 0, 400, 700, 1500, 10, 5)
    no(c, 'RẦM!', 240, 420, 90, goc=-10)


GOC_PHONG = 1000                      # cắt nền phòng ngủ từ x = 1000


def nhom_phong(c, tt_rieng, bao=None):
    """5 đứa đứng nhún trên giường; vẽ lại thành giường đè lên chân."""
    nen(c, PHONG, GOC_PHONG)
    vt = [('ti', 230, 1290, 0.88), ('mai', 850, 1290, 0.88), ('cu', 110, 1320, 0.92), ('teo', 980, 1320, 0.92)]
    for m, x, g, s_ in vt:
        ve_nv(c, m, x, g, s_, tt=tt_rieng(m, x))
    ve_nv(c, 'bao', 540, 1330, 1.0, tt=bao or {})
    c.save(); c.translate(-GOC_PHONG, 0); ve_thanh_giuong(c); c.restore()


def k04(c):
    nhom_phong(c, lambda m, x: dict(bc='vui', tay={1 if x < 540 else -1: (165, 10)}, mo=0.6),
               dict(bc='vui', mo=0.9, tay={-1: (160, 20)}))
    nhan(c, 'Leo rank Tinh Anh!', 540, 300, 58, nen_col=0xFF2F7FD0)


def chen_game(c, st, van=None, a=0xBB):
    nen(c, PHONG, 1000); toi(c, a)
    ve_dt_ngang(c, W / 2, H / 2, 1040, st)
    if van:
        nhan(c, f'VÁN {van}', 540, 560, 60, nen_col=0xFF3B2A22)


def k05(c):
    chen_game(c, dict(khoa=4, dang=4), 1)
    nhan(c, '4 đứa pick đàng hoàng', 540, 1460, 48, nen_col=0xFF2F7FD0)


def k06(c):
    chen_game(c, dict(khoa=5, soc=True), 1)
    nhan(c, 'Bảo: … tạch.', 540, 1460, 52)


def k07(c):
    nhom_phong(c, lambda m, x: dict(bc='gian', nhin=0.8 if x < 540 else -0.8, nghieng=-8 if x < 540 else 8),
               dict(bc='cuoi_guong', nghieng=8, tay={-1: (150, 100)}))
    nhan(c, 'ELSU?!', 540, 330, 96)


def k08(c):
    chen_game(c, dict(man='defeat'), 1)


def k09(c):
    chen_game(c, dict(khoa=5, soc=True), 2)
    nhan(c, 'Lại Elsu…', 540, 1460, 52)


def k09b(c):
    chen_game(c, dict(man='defeat'), 2)


def k09c(c):
    chen_game(c, dict(khoa=5, soc=True), 3)
    nhan(c, 'ELSU… LẦN 3?!', 540, 1470, 60)


def k10(c):
    nen(c, PHONG, 1000)
    for x, y, g in [(200, 520, 30), (880, 450, -40), (560, 330, 70)]:
        dien_thoai_bay(c, x, y, g)
    cuc_bui(c, 540, 1260, 340)
    no(c, 'BỐP!', 230, 760, 85, goc=-12)
    no(c, 'CHÁT!', 850, 860, 80, 0xFFF08A5D, goc=10)
    no(c, 'Á!', 300, 1620, 70, 0xFFA8E07A, goc=6)


KHUNG = [
    (k01, 'Đám giỗ có 2 hội', 'Bàn nhậu: "Một hai ba, DÔ!" · Bảo nháy mắt'),
    (k02, 'Ăn lia lịa', 'Ngoại: "Từ từ mấy đứa!" · Bảo: "Dạ con no rồi Ngoại!"'),
    (k03, 'Bật dậy chạy', 'Ghế đổ lăn, chân chạy rầm rập'),
    (k03b, 'Xô cửa ùa vô phòng', 'RẦM! · "Vô phòng! Vô phòng!"'),
    (k04, 'Leo lên giường chú Sáu', 'Bảo: "Leo rank Tinh Anh nghen, đi gank đàng hoàng!"'),
    (k05, 'Ván 1: 4 đứa pick đàng hoàng', 'Raz · Tulen · Krixi · Omen'),
    (k06, 'Ván 1: Bảo khóa Elsu', '…tạch. Ảnh Elsu bung ra'),
    (k07, 'Quay qua nhìn Bảo', 'Cả đám: "ELSU?!" (vẫn vô trận)'),
    (k08, 'Ván 1: DEFEAT', 'Nhạc thua trận'),
    (k09, 'Ván 2: lại Elsu', 'Cả đám thở dài'),
    (k09b, 'Ván 2: DEFEAT', 'Nhạc thua trận lần 2'),
    (k09c, 'Ván 3: Elsu lần 3', 'Im 1 nhịp…'),
    (k10, 'Quăng máy, quýnh Bảo', 'SFX: bốp, chát, la oai oái · hết'),
]


def main():
    od = os.path.join(DIR, 'khung-02'); os.makedirs(od, exist_ok=True)
    s = skia.Surface(W, H); anh = []
    for i, (fn, *_r) in enumerate(KHUNG):
        c = s.getCanvas(); c.clear(0xFFFFFFFF); fn(c)
        im = s.makeImageSnapshot(); im.save(os.path.join(od, f'k{i + 1:02d}.png'), skia.kPNG); anh.append(im)
    tw, th, cap, cot = 360, 640, 130, 7
    SW, SH = 40 + cot * (tw + 30), 140 + 2 * (th + cap + 30)
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    c.drawString('Tập 01 – Hội ăn lẹ  (storyboard, 9:16)', 40, 85, skia.Font(FB, 46), to(0xFF3B2A22))
    fn_ = skia.Font(FB, 24); fr = skia.Font(skia.Typeface('Segoe UI'), 22)
    for i, im in enumerate(anh):
        x = 40 + (i % cot) * (tw + 30); y = 130 + (i // cot) * (th + cap + 30)
        r = skia.Rect.MakeXYWH(x, y, tw, th)
        c.drawImageRect(im, r, LOC); c.drawRect(r, net(4))
        _, mo_ta, thoai = KHUNG[i]
        c.drawString(f'{i + 1}. {mo_ta}', x, y + th + 36, fn_, to(0xFFC0392B))
        dong, cur = [], ''
        for tu in thoai.split():
            if fr.measureText(cur + ' ' + tu) > tw and cur:
                dong.append(cur); cur = tu
            else:
                cur = (cur + ' ' + tu).strip()
        dong.append(cur)
        for j, d in enumerate(dong[:3]):
            c.drawString(d, x, y + th + 68 + j * 28, fr, to(0xFF6B5E52))
    out = os.path.join(DIR, 'storyboard-02.png')
    t.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
