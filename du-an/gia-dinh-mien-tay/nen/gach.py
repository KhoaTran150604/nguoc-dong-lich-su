"""Mẫu gạch lát sàn miền Tây (thay hoa 4 cánh giống Hẻm Chibi). Mỗi kiểu vẽ 1 viên phẳng (nhìn từ trên) cỡ s×s,
rồi san_gach() lát cả nền bằng phép chiếu phối cảnh thật (skia perspective matrix) – không blur, màu phẳng.

  tau       gạch tàu đỏ 30×30 (nhà xưa, hiên, nhà sau)
  sao8      gạch bông ngôi sao 8 cánh (gạch bông xi măng nhà phố cũ)
  vong_goc  gạch bông 1/4 vòng ở góc – ghép 4 viên ra vòng tròn + thoi giữa
  caro      gạch bàn cờ 2 màu xen kẽ
  men_trang gạch men 40×40 trắng sữa vân đá (nhà ống xây đời 2000)
  da_mai    gạch đá mài (granito) chấm li ti, viền chỉ đồng
"""
import math
import random
import skia
from thuoc import W, H, TUONG_SAN, VN, LN, LN_NHO
from nhan_vat import to, net, poly, oval

KIEU = ('tau', 'sao8', 'vong_goc', 'caro', 'men_trang', 'da_mai')
TEN = {'tau': 'A. Gạch tàu đỏ', 'sao8': 'B. Bông sao 8 cánh', 'vong_goc': 'C. Bông vòng tròn',
       'caro': 'D. Gạch bàn cờ', 'men_trang': 'E. Men trắng vân đá', 'da_mai': 'F. Gạch đá mài'}


def _vien(c, kieu, i, j, s):
    """vẽ viên (i, j) tại gốc (0,0) cỡ s."""
    r = skia.Rect.MakeWH(s, s)
    if kieu == 'tau':
        rnd = random.Random(i * 31 + j * 7)
        col = (0xFFC0714E, 0xFFB86A48, 0xFFC87A55, 0xFFB5633F)[rnd.randrange(4)]
        c.drawRect(r, to(col))
        for _ in range(3):                                               # đốm nung đậm nhạt
            c.drawPath(oval(rnd.uniform(20, s - 20), rnd.uniform(20, s - 20), rnd.uniform(10, 26), rnd.uniform(6, 14)), to(0x18602010))
        c.drawRect(r, net(6, 0xFFA9A096))                                # ron vữa
    elif kieu == 'sao8':
        nen, sao, tam, goc = 0xFFE9DFC8, 0xFF6E8E7A, 0xFFB5503E, 0xFFD9B98A
        c.drawRect(r, to(nen))
        m = s / 2
        pts = []
        for t in range(16):
            a = math.radians(t * 22.5 - 90); rr = s * (0.42 if t % 2 == 0 else 0.22)
            pts.append((m + math.cos(a) * rr, m + math.sin(a) * rr))
        c.drawPath(poly(pts), to(sao))
        pts2 = [(m + math.cos(math.radians(t * 45 + 22.5)) * s * 0.13, m + math.sin(math.radians(t * 45 + 22.5)) * s * 0.13) for t in range(8)]
        c.drawPath(poly(pts2), to(tam))
        for cx, cy in ((0, 0), (s, 0), (0, s), (s, s)):                  # 1/4 hình thoi ở góc
            c.drawPath(poly([(cx, cy - s * 0.16), (cx + s * 0.16, cy), (cx, cy + s * 0.16), (cx - s * 0.16, cy)]), to(goc))
        c.drawRect(r, net(2.5, 0xFFCDBFA4))
    elif kieu == 'vong_goc':
        nen, vong, thoi, cham = 0xFFEDE3CC, 0xFF3F7C86, 0xFFB5503E, 0xFFD9A441
        c.drawRect(r, to(nen))
        c.save(); c.clipRect(r)
        for cx, cy in ((0, 0), (s, 0), (0, s), (s, s)):
            c.drawCircle(cx, cy, s * 0.40, net(s * 0.07, vong))
            c.drawCircle(cx, cy, s * 0.16, to(cham))
        c.restore()
        m = s / 2
        c.drawPath(poly([(m, m - s * 0.20), (m + s * 0.20, m), (m, m + s * 0.20), (m - s * 0.20, m)]), to(thoi))
        c.drawCircle(m, m, s * 0.06, to(nen))
        c.drawRect(r, net(2.5, 0xFFD3C5A8))
    elif kieu == 'caro':
        c.drawRect(r, to(0xFFB5503E if (i + j) % 2 else 0xFFEDE3CC))
        c.drawRect(r, net(2.5, 0xFFB8A88E))
    elif kieu == 'men_trang':
        rnd = random.Random(i * 13 + j * 17)
        c.drawRect(r, to(0xFFF1ECE2))
        for _ in range(2):                                               # vân đá xám mảnh
            p = skia.Path(); x0, y0 = rnd.uniform(0, s), rnd.uniform(0, s * 0.3); p.moveTo(x0, y0)
            for _ in range(3):
                x0 += rnd.uniform(-60, 60); y0 += rnd.uniform(40, 90); p.lineTo(x0, y0)
            c.drawPath(p, net(2, 0x30807870))
        c.drawRect(r, net(2.5, 0xFFD6CEC0))
    elif kieu == 'da_mai':
        rnd = random.Random(i * 7 + j * 29)
        c.drawRect(r, to(0xFFD9D2C4))
        for _ in range(int(s * s / 260)):
            col = (0xFF8C8478, 0xFFF4F0E8, 0xFFA4704E, 0xFF5E6A64)[rnd.randrange(4)]
            c.drawCircle(rnd.uniform(0, s), rnd.uniform(0, s), rnd.uniform(1.8, 4.2), to(col))
        c.drawRect(r, net(3, 0xFFB08A50))                                # chỉ đồng


def san_gach(c, kieu='sao8', s=150, sau=7):
    """lát sàn từ chân tường TUONG_SAN tới đáy khung, điểm tụ giữa trên cao như cũ (vp=(W/2,-900))."""
    vp_x, vp_y = W / 2, -900.0
    x_tai = lambda x0, y: vp_x + (x0 - vp_x) * (y - vp_y) / (TUONG_SAN - vp_y)
    xa, xb = -2200, W + 2200                                             # mép sau rộng hơn khung để đáy phủ kín
    n_ngang = int((xb - xa) / s)
    xb = xa + n_ngang * s
    Wf, Hf = n_ngang * s, sau * s
    m = skia.Matrix()
    src = [skia.Point(0, 0), skia.Point(Wf, 0), skia.Point(Wf, Hf), skia.Point(0, Hf)]
    dst = [skia.Point(xa, TUONG_SAN), skia.Point(xb, TUONG_SAN), skia.Point(x_tai(xb, H), H), skia.Point(x_tai(xa, H), H)]
    m.setPolyToPoly(src, dst)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, TUONG_SAN, W, H))
    c.concat(m)
    for j in range(sau):
        for i in range(n_ngang):
            c.save(); c.translate(i * s, j * s); _vien(c, kieu, i, j, s); c.restore()
    c.restore()
    c.drawLine(0, TUONG_SAN, W, TUONG_SAN, net(LN, VN))
