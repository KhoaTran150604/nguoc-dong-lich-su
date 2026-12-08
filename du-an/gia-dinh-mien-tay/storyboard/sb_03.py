"""Storyboard tập 02 (bản 2.1) – ĐÔI DÉP CHO MÁ: 11 khung 9:16 ghép 1 tấm để duyệt.
    python sb_03.py → khung-03/kNN.png (1080x1920) + storyboard-03.png
Phim trường: phòng khách (góc 1 x0=0, góc 3 x0=2160) – nen/phong-khach(.png|-dem.png)."""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
from nhan_vat import ve_nv, net, to, oval, poly, But, NET, NV, VI_TRI_TAY  # noqa: E402
from thuoc import G_DUNG, SCALE_TRONG, L_NV, bong_chan, TUONG_SAN  # noqa: E402
from phong_khach import bong_bong, lich_bloc  # noqa: E402
import tap02 as dc  # noqa: E402

W, H = 1080, 1920
NGAY = skia.Image.open(os.path.join(GOC, 'nen', 'phong-khach.png'))
DEM = skia.Image.open(os.path.join(GOC, 'nen', 'phong-khach-dem.png'))
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
G1, G3 = 0, 2160


def nen(c, img, x0, y0=0, zoom=1.0):
    c.drawImageRect(img, skia.Rect.MakeXYWH(x0, y0, W / zoom, H / zoom), skia.Rect.MakeWH(W, H), LOC)


def nv(c, ma, X, tt=None, G=G_DUNG, s=SCALE_TRONG):
    bong_chan(c, X, G, NV[ma]['T'] * s * 0.22)
    ve_nv(c, ma, X, G, scale=s, L=L_NV, tt=tt or {})
    return VI_TRI_TAY[ma]


def thoai(c, s, x, y, tail, nhan=None):
    f = skia.Font(FB, 40)
    w = f.measureText(s) + 70
    x = max(30, min(W - 30 - w, x - w / 2))
    bong_bong(c, s, x, y, w, tail, nhan=nhan)


def nhan_kem(c, s, x, y, size=54):
    """chữ nền kem (không dùng nhãn đen) – rule tập 01."""
    f = skia.Font(FB, size); w = f.measureText(s)
    r = skia.Rect.MakeXYWH(x - w / 2 - 26, y - size - 6, w + 52, size + 30)
    c.drawRoundRect(r, 20, 20, to(0xFFF6EBD2)); c.drawRoundRect(r, 20, 20, net(5))
    c.drawString(s, x - w / 2, y + 4, f, to(0xFF3B2A22))


def sfx(c, s, x, y, size=46, goc=-6, col=0xFF6B5E52):
    c.save(); c.rotate(goc, x, y)
    f = skia.Font(FB, size); c.drawString(s, x - f.measureText(s) / 2, y, f, to(col)); c.restore()


def no(c, s, x, y, size=80, col=0xFFF2C14E, goc=-8):
    c.save(); c.rotate(goc, x, y)
    pts = []
    for i in range(24):
        r = size * (1.25 if i % 2 == 0 else 0.85); a = i * math.pi / 12
        pts.append((x + math.cos(a) * r * 1.5, y + math.sin(a) * r))
    p = poly(pts); c.drawPath(p, to(col)); c.drawPath(p, net(6))
    f = skia.Font(FB, size * 0.7); w = f.measureText(s)
    c.drawString(s, x - w / 2, y + size * 0.25, f, to(0xFFC0392B))
    c.restore()


BAO = dict(cam_dt=False, tay_kieu='buong')


# ------------------------------------------------------------- 11 khung
def k01(c):
    """mở bằng cao trào: Má bắt quả tang, Bảo giấu bịch sau lưng."""
    nen(c, DEM, G3)
    dc.bich_den(c, 700, 1215, 0.62)                       # bịch ló ra sau hông Bảo
    nv(c, 'bao', 630, dict(BAO, bc='so', nghieng=4))
    nv(c, 'ma', 300, dict(bc='gian', mo=1.0))
    thoai(c, 'Nguyễn Gia Bảo! Mày giấu cái gì đó?', 520, 150, (330, 600), nhan='Nguyễn Gia Bảo!')
    nhan_kem(c, '4 ngày trước…', 540, 1520, 56)


def k02(c):
    """cận chân: quai dép Má sút cái phựt."""
    nen(c, NGAY, 250, 1080, zoom=2.6)
    B = But(c, 6)
    for x, dut in ((380, False), (720, True)):
        c.save(); c.translate(0, 2 * 1180); c.scale(1, -1)   # lật dọc: mũi dép quay về phía máy, quai sút văng ra ngoài
        dc.dep_kep(c, x, 1180, 2.3, dut=dut, L=6)
        c.restore()
        B.ong([(x, -40), (x + 6, 500), (x, 1000)], 150, 0xFFA65A4C, hoa=(0xFFF2C9B0, 40, 'hoa'))
        B.khoi(oval(x, 1130, 66, 150), 0xFFE9B994)          # mu bàn chân chúi về phía máy
        for i in range(5):                                   # 5 ngón ở đầu bàn chân (phía dưới)
            B.khoi(oval(x - 46 + i * 23, 1270 + abs(i - 2) * 7, 12, 15), 0xFFE9B994)
        if not dut:                                          # quai kẹp vắt qua mu chân (chiếc còn lành)
            q = skia.Path(); q.moveTo(x - 64, 1160); q.quadTo(x, 1230, x + 64, 1160)
            c.drawPath(q, net(36 + 12)); c.drawPath(q, net(36, dc.DO_DEP))
    no(c, 'PHỰT!', 880, 820, 70, goc=10)
    thoai(c, 'Còn mang được mà, mua chi cho tốn.', 540, 150, (420, 420))


def k03(c):
    """Má ghi sổ nợ, đưa tiền ăn sáng; Bảo liếc sổ rồi liếc dép."""
    nen(c, NGAY, G1)
    tay = nv(c, 'ma', 330, dict(bc='thuong', mo=0.6, tay_kieu='buong', tay={-1: (35, 95), 1: (75, 15)}))
    c.save(); c.translate(178, 990); c.scale(0.3, 0.3); c.rotate(-6); dc.so_no_ma(c, 0, 0, 440, 600, L=8); c.restore()
    dc.tien_20k(c, tay[1][0] + 40, tay[1][1] - 6, 0.55, L=3, goc=-6)
    nv(c, 'bao_hs', 780, dict(bc='thuong', nhin=-0.8, tay_kieu='buong', tay={-1: (60, 20)}))
    thoai(c, 'Sáu Bé thiếu hai chục… Nè, tiền ăn sáng!', 540, 150, (330, 640), nhan='tiền ăn sáng')
    sfx(c, '(liếc đôi dép…)', 820, 1560, 34, 0)


def k04(c):
    """cận lịch bloc lật 4 tờ + bụng réo."""
    nen(c, NGAY, 700, 200, zoom=2.4)
    c.drawRect(skia.Rect.MakeWH(W, H), to(0x22000000))
    for i, (so, thu, gx, gy, g) in enumerate((('30', 'THỨ HAI', 120, 1450, -25), ('1', 'THỨ BA', 700, 1550, 18), ('2', 'THỨ TƯ', 260, 1700, 34))):
        c.save(); c.rotate(g, gx + 120, gy + 80)
        r = skia.Rect.MakeXYWH(gx, gy, 240, 170); c.drawRect(r, to(0xFFFDFBF4)); c.drawRect(r, net(4))
        f = skia.Font(FB, 80); c.drawString(so, gx + 120 - f.measureText(so) / 2, gy + 140, f, to(0xFF2A2A2E))
        c.restore()
    c.save(); c.translate(540 - 85 * 3, 300); c.scale(3, 3); lich_bloc(c, 0, 0, '3', 'THỨ NĂM'); c.restore()
    for i, (x, y, s) in enumerate(((180, 470, 40), (820, 560, 52), (240, 1270, 66), (840, 1330, 80))):
        sfx(c, 'ọttt…', x, y, s, -8 + i * 6, 0xFFC0392B)


def k05(c):
    """Út mách Má, đòi kẹo."""
    nen(c, NGAY, G1)
    nv(c, 'ma', 720, dict(bc='lau_ca', nhin=-0.5, tay_kieu='chong_nanh'))
    tay = nv(c, 'ut', 420, dict(bc='vui', mo=0.9, nghieng=-6, tay={1: (115, 40)}))
    thoai(c, 'Tối nào anh Hai cũng chui gầm cầu thang á!', 540, 150, (440, 900), nhan='gầm cầu thang')
    thoai(c, '…Má cho em cục kẹo nghen!', 540, 280, (420, 900))


def k06(c):
    """bị la: Bảo gãi đầu nói xạo."""
    nen(c, DEM, G3)
    dc.bich_den(c, 700, 1215, 0.62)
    nv(c, 'bao', 630, dict(BAO, bc='cuoi_guong', tay_kieu='gai_gay', nghieng=-6))
    nv(c, 'ma', 300, dict(bc='gian', mo=0.8, tay={1: (110, 10)}))
    thoai(c, 'Dạ… dạ đồ chơi…', 700, 150, (640, 620))
    thoai(c, 'Lên lầu! Mai hổng có tiền ăn sáng luôn!', 540, 280, (330, 600), nhan='hổng có tiền ăn sáng')


def k07(c):
    """Bảo đặt bịch lên bậc thang, cúi đầu đi ra mép phải, không cãi."""
    nen(c, DEM, G3)
    dc.bich_den(c, 760, 962, 0.5)
    nv(c, 'ma', 300, dict(bc='gian', tay_kieu='chong_nanh'))
    nv(c, 'bao', 900, dict(BAO, bc='cui_dau', dau_dy=0.02, nghieng=8, chan={1: 0.6}))
    sfx(c, 'lẹp xẹp… lẹp xẹp…', 760, 330, 44, -10)
    sfx(c, '(dừng một nhịp)', 760, 420, 34, -10)


def k08(c):
    """chèn: sổ nợ của Má cạnh tập của Bảo, cùng khung kẻ cột."""
    nen(c, DEM, G3)
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xB02A221E))
    c.save(); c.rotate(-5, 250, 900); dc.so_no_ma(c, 40, 560, 420, 600); c.restore()
    c.save(); c.rotate(3, 760, 900); dc.tap_bao(c, 500, 500, 540, 700); c.restore()
    nhan_kem(c, 'Má thiếu con: 0 đồng', 540, 1380, 50)


def k09(c):
    """Má ôm đôi dép mới, khóc nén – Bảo đọc lồng tiếng."""
    nen(c, DEM, G3)
    tay = nv(c, 'ma', 520, dict(bc='khoc_nen', nghieng=-4, tay_kieu='om_gau'))
    dc.doi_dep_moi(c, 520, 1050, 0.48, L=3)                    # ôm đôi dép trước ngực
    thoai(c, '(Bảo) Má mang đi, hổng sợ đứt quai nữa.', 540, 150, (760, 300))


def k10(c):
    """sáng thứ Sáu: Má mang dép mới, dúi 2 ổ bánh mì."""
    nen(c, NGAY, G1)
    nv(c, 'ut', 150, dict(bc='vui'))
    dc.keo(c, 200, 1150, 0.9)
    tay = nv(c, 'ma', 440, dict(bc='vui', mo=0.7, tay_kieu='buong', tay={1: (78, 10)}))
    dc.banh_mi(c, tay[1][0] + 60, tay[1][1] - 10, 0.75, L=3, goc=-6)
    dc.banh_mi(c, tay[1][0] + 70, tay[1][1] + 24, 0.75, L=3, goc=4)
    nv(c, 'bao_hs', 820, dict(bc='vui', nhin=-0.7, tay_kieu='buong', tay={-1: (70, 15)}))
    thoai(c, 'Ăn sáng hết hai ổ cho Má, nghe hông!', 540, 150, (440, 640), nhan='hai ổ')


def k11(c):
    """Má quay mặt lau mắt – 'bụi vô mắt'."""
    nen(c, NGAY, G1)
    nv(c, 'ut', 330, dict(bc='ngac_nhien', mo=0.7, nghieng=6))
    nv(c, 'ma', 640, dict(bc='khoc_nen', nghieng=8, tay_kieu='buong', tay={-1: (150, 150)}))
    thoai(c, 'Sao Má khóc dị?', 330, 150, (330, 1000))
    thoai(c, 'Bụi… bụi vô mắt!', 700, 290, (640, 620), nhan='bụi vô mắt')


KHUNG = [
    (k01, 'Mở bằng cao trào', 'Má: "Nguyễn Gia Bảo!" · chữ "4 ngày trước…"'),
    (k02, 'Cận chân: quai sút', 'PHỰT! · Má: "Còn mang được mà…"'),
    (k03, 'Ghi sổ nợ, đưa tiền', 'Má ghi sổ, đưa 20 ngàn · Bảo liếc đôi dép'),
    (k04, 'Lịch lật 4 ngày', 'Thứ Hai → thứ Năm · bụng réo to dần'),
    (k05, 'Út mách, đòi kẹo', '"Tối nào anh Hai cũng chui gầm cầu thang…"'),
    (k06, 'Bị la oan', 'Bảo gãi đầu: "Dạ… đồ chơi…" · Má phạt'),
    (k07, 'Lặng lẽ lên lầu', 'Đặt bịch lên bậc · tiếng dép, dừng một nhịp'),
    (k08, 'Hai cuốn sổ', 'Sổ nợ của Má cạnh tập của Bảo · tắt nhạc'),
    (k09, 'Đôi dép mới', 'Má khóc nén · Bảo lồng tiếng'),
    (k10, 'Sáng thứ Sáu', 'Má mang dép mới, dúi 2 ổ bánh mì'),
    (k11, 'Bụi vô mắt', 'Út: "Sao Má khóc dị?" → hết'),
]


def main():
    od = os.path.join(DIR, 'khung-03'); os.makedirs(od, exist_ok=True)
    s = skia.Surface(W, H); anh = []
    for i, (fn, *_r) in enumerate(KHUNG):
        c = s.getCanvas(); c.clear(0xFFFFFFFF); fn(c)
        im = s.makeImageSnapshot(); im.save(os.path.join(od, f'k{i + 1:02d}.png'), skia.kPNG); anh.append(im)
    tw, th, cap, cot = 360, 640, 110, 6
    SW, SH = 40 + cot * (tw + 30), 140 + 2 * (th + cap + 30)
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    c.drawString('Tập 02 – Đôi dép cho Má  (storyboard, 9:16)', 40, 85, skia.Font(FB, 46), to(0xFF3B2A22))
    fn_ = skia.Font(FB, 24); fr = skia.Font(skia.Typeface('Segoe UI'), 22)
    for i, im in enumerate(anh):
        x = 40 + (i % cot) * (tw + 30); y = 130 + (i // cot) * (th + cap + 30)
        r = skia.Rect.MakeXYWH(x, y, tw, th)
        c.drawImageRect(im, r, LOC); c.drawRect(r, net(4))
        _, mo_ta, ghi = KHUNG[i]
        c.drawString(f'{i + 1}. {mo_ta}', x, y + th + 36, fn_, to(0xFFC0392B))
        dong, cur = [], ''
        for tu in ghi.split():
            if fr.measureText(cur + ' ' + tu) > tw and cur:
                dong.append(cur); cur = tu
            else:
                cur = (cur + ' ' + tu).strip()
        dong.append(cur)
        for j, d in enumerate(dong[:2]):
            c.drawString(d, x, y + th + 66 + j * 28, fr, to(0xFF6B5E52))
    out = os.path.join(DIR, 'storyboard-03.png')
    t.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
