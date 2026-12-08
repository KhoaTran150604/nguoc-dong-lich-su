"""Đạo cụ tập 02 – Đôi dép cho Má: dép kẹp (lành / đứt quai), sổ nợ của Má, tập của Bảo, bịch ni lông đen,
bánh mì bọc giấy, tờ 20 ngàn, máy tính bấm tay, cục kẹo. Vẽ bằng skia, màu phẳng, có nét viền.
Chữ viết tay: Segoe Print (font Windows, có dấu tiếng Việt)."""
import math
import os
import unicodedata
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, poly, oval, toi, But, NET  # noqa: E402

TAY = skia.Typeface.MakeFromFile('C:/Windows/Fonts/segoepr.ttf')
TAY_DAM = skia.Typeface.MakeFromFile('C:/Windows/Fonts/segoeprb.ttf')
DO_DEP = 0xFFC0463E


DAU_THANH = {'̀': 'huyen', '́': 'sac', '̉': 'hoi', '̃': 'nga', '̣': 'nang'}


def _tach(ch):
    """tách 1 ký tự tiếng Việt thành (chữ gốc có mũ/móc, dấu thanh) – font viết tay thiếu chữ có 2 dấu."""
    d = unicodedata.normalize('NFD', ch)
    thanh = None
    goc = ''
    for k in d:
        if k in DAU_THANH:
            thanh = DAU_THANH[k]
        else:
            goc += k
    return unicodedata.normalize('NFC', goc), thanh


def _ve_thanh(c, thanh, cx, top, bot, size, col):
    """vẽ dấu thanh bằng nét tay. top = đỉnh chữ gốc, bot = chân chữ."""
    w = max(2.0, size * 0.075)
    p = net(w, col); p.setStrokeCap(skia.Paint.kRound_Cap)
    y = top - size * 0.10
    if thanh == 'sac':
        c.drawLine(cx - size * 0.04, y, cx + size * 0.08, y - size * 0.16, p)
    elif thanh == 'huyen':
        c.drawLine(cx - size * 0.08, y - size * 0.16, cx + size * 0.04, y, p)
    elif thanh == 'hoi':
        q = skia.Path(); q.moveTo(cx - size * 0.06, y - size * 0.15)
        q.quadTo(cx + size * 0.10, y - size * 0.20, cx + size * 0.02, y - size * 0.06); q.lineTo(cx + size * 0.01, y)
        c.drawPath(q, p)
    elif thanh == 'nga':
        q = skia.Path(); q.moveTo(cx - size * 0.11, y - size * 0.04)
        q.quadTo(cx - size * 0.05, y - size * 0.16, cx, y - size * 0.08); q.quadTo(cx + size * 0.05, y, cx + size * 0.11, y - size * 0.12)
        c.drawPath(q, p)
    elif thanh == 'nang':
        c.drawCircle(cx, bot + size * 0.13, w * 0.75, to(col))


def viet(c, s, x, y, size, col=0xFF2A3A6A, dam=False, giua=False):
    """viết chữ tay có dấu tiếng Việt: chữ font không có sẵn thì vẽ chữ gốc rồi tự vẽ dấu thanh."""
    tf = TAY_DAM if dam else TAY
    f = skia.Font(tf, size)
    s = unicodedata.normalize('NFC', s)
    phan = []
    for ch in s:
        if f.textToGlyphs(ch)[0] != 0:
            phan.append((ch, None))
        else:
            phan.append(_tach(ch))
    rong = sum(f.measureText(g) for g, _ in phan)
    if giua:
        x -= rong / 2
    for g, thanh in phan:
        c.drawString(g, x, y, f, to(col))
        wg = f.measureText(g)
        if thanh:
            b = f.getBounds(f.textToGlyphs(g))[0]
            _ve_thanh(c, thanh, x + b.centerX() + size * 0.04, y + b.top(), y + b.bottom(), size, col)
        x += wg
    return rong


def dep_kep(c, x, y, s=1.0, mau=DO_DEP, dut=False, L=4.0):
    """1 chiếc dép kẹp kiểu Thái Lan nhìn từ trên (mũi hướng lên). Theo ảnh mẫu (docs/mau-tap02):
    đế bằng có eo, 2 lớp (mặt màu + mép đáy trắng), quai chữ V tròn, 3 chốt (kẽ ngón + 2 hông).
    (x, y) = giữa đế. dut=True: quai bên phải sút chốt, văng lên."""
    B = But(c, L)

    def de_(dy, k):
        p = skia.Path()
        p.moveTo(x, y - 122 * s * k + dy)
        p.cubicTo(x + 50 * s * k, y - 122 * s * k + dy, x + 52 * s * k, y - 50 * s * k + dy, x + 40 * s * k, y + 10 * s * k + dy)
        p.cubicTo(x + 34 * s * k, y + 50 * s * k + dy, x + 46 * s * k, y + 118 * s * k + dy, x, y + 120 * s * k + dy)
        p.cubicTo(x - 46 * s * k, y + 118 * s * k + dy, x - 34 * s * k, y + 50 * s * k + dy, x - 40 * s * k, y + 10 * s * k + dy)
        p.cubicTo(x - 52 * s * k, y - 50 * s * k + dy, x - 50 * s * k, y - 122 * s * k + dy, x, y - 122 * s * k + dy)
        p.close(); return p
    B.khoi(de_(6 * s, 1.0), 0xFFF2EEE4)                                # mép đáy trắng ló ra
    mat = de_(0, 0.94)
    B.khoi(mat, mau)
    c.save(); c.clipPath(mat, doAntiAlias=True)                         # vân đế (phẳng)
    for i in range(-6, 7):
        c.drawLine(x - 60 * s, y + i * 18 * s, x + 60 * s, y + i * 18 * s + 10 * s, net(1.6 * s, toi(mau, 0.9)))
    c.restore()
    nut = (x, y - 66 * s)
    trai, phai = (x - 40 * s, y + 18 * s), (x + 40 * s, y + 18 * s)
    for diem, sut, sx in ((trai, False, -1), (phai, dut, 1)):
        if sut:
            q = skia.Path(); q.moveTo(*nut); q.quadTo(x + 70 * s, y - 130 * s, x + 112 * s, y - 70 * s)
            c.drawPath(q, net(15 * s + 2 * L)); c.drawPath(q, net(15 * s, mau))
            B.khoi(oval(x + 114 * s, y - 66 * s, 11 * s, 9 * s), toi(mau, 0.75))   # chốt quai sút ra
            B.khoi(oval(phai[0], phai[1], 7 * s, 6 * s), toi(mau, 0.55))          # lỗ chốt trống trên đế
        else:
            q = skia.Path(); q.moveTo(*nut); q.quadTo(x + sx * 46 * s, y - 40 * s, *diem)
            c.drawPath(q, net(15 * s + 2 * L)); c.drawPath(q, net(15 * s, mau))
            B.khoi(oval(diem[0], diem[1], 8 * s, 7 * s), toi(mau, 0.75))
    B.khoi(oval(nut[0], nut[1], 9 * s, 9 * s), toi(mau, 0.75))


def doi_dep_moi(c, x, y, s=1.0, L=4.0):
    """đôi dép kẹp đỏ mới mua ở chợ (không hộp): 2 chiếc cột dây nhựa trắng + mác giấy ghi giá."""
    dep_kep(c, x - 52 * s, y, s, L=L)
    dep_kep(c, x + 52 * s, y + 8 * s, s, L=L)
    a, b = (x - 100 * s, y + 52 * s), (x + 100 * s, y + 60 * s)
    c.drawLine(*a, *b, net(6 * s + 2 * L, NET)); c.drawLine(*a, *b, net(6 * s, 0xFFF6F6F0))
    B = But(c, L)
    mac = poly([(x + 98 * s, y + 58 * s), (x + 156 * s, y + 40 * s), (x + 176 * s, y + 92 * s), (x + 118 * s, y + 110 * s)])
    B.khoi(mac, 0xFFF6F2E6)
    c.drawCircle(x + 110 * s, y + 66 * s, 4 * s, to(NET))
    viet(c, '70k', x + 124 * s, y + 92 * s, 28 * s, 0xFFC0392B, dam=True)


def bich_den(c, x, y, s=1.0, L=4.0, cot=True):
    """bịch ni lông đen (túi xốp quai xé, theo ảnh mẫu): thân phồng nhăn nếp, 2 quai cột nút. (x, y) = đáy giữa."""
    B = But(c, L)
    p = skia.Path(); p.moveTo(x - 72 * s, y)
    p.quadTo(x - 96 * s, y - 70 * s, x - 70 * s, y - 128 * s); p.lineTo(x - 46 * s, y - 150 * s)
    p.lineTo(x - 20 * s, y - 138 * s); p.lineTo(x, y - 150 * s); p.lineTo(x + 22 * s, y - 136 * s)
    p.lineTo(x + 46 * s, y - 150 * s); p.lineTo(x + 70 * s, y - 128 * s)
    p.quadTo(x + 96 * s, y - 70 * s, x + 72 * s, y); p.quadTo(x, y + 10 * s, x - 72 * s, y); p.close()
    B.khoi(p, 0xFF2A2A30)
    if cot:
        for sx in (-1, 1):                                               # 2 quai túi xốp, cột vô nhau
            q = skia.Path(); q.moveTo(x + sx * 46 * s, y - 150 * s); q.quadTo(x + sx * 40 * s, y - 206 * s, x + sx * 6 * s, y - 182 * s)
            c.drawPath(q, net(16 * s + 2 * L)); c.drawPath(q, net(16 * s, 0xFF2A2A30))
        B.khoi(oval(x, y - 182 * s, 12 * s, 10 * s), 0xFF2A2A30)        # nút cột
    nep = net(2.2 * s, 0xFF55555E)                                      # nếp nhăn ni lông
    for (a, b2, c2) in (((-50, -110), (-34, -80), (-44, -40)), ((10, -120), (24, -90), (14, -60)),
                        ((40, -60), (54, -36), (46, -12)), ((-20, -50), (-4, -30), (-14, -8))):
        q = skia.Path(); q.moveTo(x + a[0] * s, y + a[1] * s); q.quadTo(x + b2[0] * s, y + b2[1] * s, x + c2[0] * s, y + c2[1] * s)
        c.drawPath(q, nep)
    c.drawLine(x - 54 * s, y - 112 * s, x - 64 * s, y - 50 * s, net(6 * s, 0x50FFFFFF))   # vệt bóng phẳng


def banh_mi(c, x, y, s=1.0, L=4.0, goc=0, giay=True):
    """ổ bánh mì thịt (theo ảnh mẫu): ổ dài thon 2 đầu, vỏ vàng nâu, xẻ dọc lộ dưa leo/ngò/chả/đồ chua,
    tờ giấy trắng quấn băng ngang giữa ổ. (x, y) = giữa ổ, ổ nằm ngang dài ~260*s."""
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    o = skia.Path(); o.moveTo(x - 140 * s, y)                         # ổ thon dài, 2 đầu bo tròn
    o.cubicTo(x - 140 * s, y - 24 * s, x - 112 * s, y - 38 * s, x - 70 * s, y - 40 * s)
    o.lineTo(x + 70 * s, y - 40 * s)
    o.cubicTo(x + 112 * s, y - 38 * s, x + 140 * s, y - 24 * s, x + 140 * s, y)
    o.cubicTo(x + 140 * s, y + 22 * s, x + 110 * s, y + 32 * s, x + 70 * s, y + 32 * s)
    o.lineTo(x - 70 * s, y + 32 * s)
    o.cubicTo(x - 110 * s, y + 32 * s, x - 140 * s, y + 22 * s, x - 140 * s, y); o.close()
    B.khoi(o, 0xFFE2A24E)
    c.save(); c.clipPath(o, doAntiAlias=True)
    c.drawPath(oval(x, y + 34 * s, 150 * s, 14 * s), to(0xFFC98336))     # bụng ổ sẫm hơn (bóng phẳng)
    c.restore()
    xe = skia.Path(); xe.moveTo(x - 110 * s, y - 14 * s); xe.quadTo(x, y - 46 * s, x + 110 * s, y - 14 * s)
    xe.quadTo(x, y - 20 * s, x - 110 * s, y - 14 * s); xe.close()          # đường xẻ dọc mặt trên
    c.drawPath(xe, to(0xFFF4E3C0))
    c.save(); c.clipPath(xe, doAntiAlias=True)
    for i, col in enumerate((0xFF7DB54A, 0xFFE58A8A, 0xFFE8963A, 0xFF5E9A3E, 0xFFE58A8A, 0xFF7DB54A, 0xFFE8963A)):
        cx = x - 96 * s + i * 32 * s
        c.drawPath(oval(cx, y - 30 * s, 17 * s, 12 * s), to(col))         # dưa leo, chả, đồ chua, ngò
    c.restore()
    c.drawPath(xe, net(L * 0.7))
    if giay:                                                            # băng giấy quấn ngang giữa
        g = poly([(x - 34 * s, y - 44 * s), (x + 30 * s, y - 46 * s), (x + 36 * s, y + 36 * s), (x - 28 * s, y + 38 * s)])
        B.khoi(g, 0xFFF7F4EA, corner=4)
        c.save(); c.clipPath(g, doAntiAlias=True)
        for i in range(3):
            c.drawLine(x - 22 * s, y - 20 * s + i * 16 * s, x + 22 * s, y - 21 * s + i * 16 * s, net(3 * s, 0x66C0392B))
        c.restore()
    c.restore()


def tien_20k(c, x, y, s=1.0, L=4.0, goc=0):
    """tờ 20.000 đồng polymer (theo ảnh mẫu): xanh dương nhạt, cửa sổ trong bầu dục, số 20000 – cách điệu."""
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    r = skia.Path(); r.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 92 * s, y - 44 * s, 184 * s, 88 * s), 8 * s, 8 * s))
    B.khoi(r, 0xFF8DB8E6)
    c.drawPath(oval(x + 54 * s, y - 4 * s, 22 * s, 28 * s), to(0xFFDDEBF6))   # cửa sổ trong
    c.drawPath(oval(x - 34 * s, y - 6 * s, 30 * s, 26 * s), to(0xFF6E9ED6))   # hình in cách điệu
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 24 * s)
    c.drawString('20000', x - 4 * s, y + 36 * s, f, to(0xFF1F3F7A))
    c.restore()


def keo(c, x, y, s=1.0, L=4.0, mau=0xFFF7F4EA, soc=0xFFD8352B):
    """cục kẹo dừa gói giấy sáp trắng, xoắn hai đầu, in vạch đỏ (theo ảnh mẫu)."""
    B = But(c, L)
    for sx in (-1, 1):
        B.khoi(poly([(x + sx * 18 * s, y), (x + sx * 36 * s, y - 15 * s), (x + sx * 32 * s, y), (x + sx * 36 * s, y + 15 * s)]), mau)
    B.khoi(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 22 * s, y - 14 * s, 44 * s, 28 * s), 10 * s, 10 * s)), mau)
    for dx in (-6, 6):
        c.drawLine(x + dx * s, y - 12 * s, x + dx * s, y + 12 * s, net(4 * s, soc))


def thung_giay(c, x, y, w=220, h=150, L=4.0, chu='MÌ'):
    """thùng carton nâu kraft, nắp gấp + băng keo, chữ in 1 màu. (x, y) = đáy giữa."""
    B = But(c, L)
    sau = h * 0.22
    B.khoi(poly([(x - w / 2, y - h), (x - w / 2 + sau * 0.6, y - h - sau), (x + w / 2 + sau * 0.6, y - h - sau), (x + w / 2, y - h)]), 0xFFD8B07A)
    B.khoi(poly([(x + w / 2, y), (x + w / 2, y - h), (x + w / 2 + sau * 0.6, y - h - sau), (x + w / 2 + sau * 0.6, y - sau)]), 0xFFB08350)
    B.khoi(poly([(x - w / 2, y), (x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y)]), 0xFFC99A60)
    c.drawLine(x - w / 2 + sau * 0.3, y - h - sau / 2, x + w / 2 + sau * 0.3, y - h - sau / 2, net(10, 0xC0E9DCC0))   # băng keo
    c.drawLine(x, y - h, x, y - h * 0.72, net(10, 0xC0E9DCC0))
    if chu:
        f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), h * 0.26)
        c.drawString(chu, x - f.measureText(chu) / 2, y - h * 0.32, f, to(0xFF8A3A2A))


def to_giay_xep(c, x, y, s=1.0, L=4.0, goc=0):
    """tờ giấy xé từ tập, xếp tư (theo ảnh mẫu vở kẻ ngang cấp 2): kẻ dòng xanh, mép răng cưa chỗ xé. (x, y) = tâm."""
    B = But(c, L)
    c.save(); c.rotate(goc, x, y)
    w, h = 120 * s, 150 * s
    p = skia.Path(); p.moveTo(x - w / 2, y - h / 2); p.lineTo(x + w / 2, y - h / 2)
    n = 8
    for i in range(1, n + 1):                                           # mép răng cưa bên phải (chỗ xé)
        p.lineTo(x + w / 2 + (7 * s if i % 2 else 0), y - h / 2 + h * i / n)
    p.lineTo(x - w / 2, y + h / 2); p.close()
    B.khoi(p, 0xFFFDFBF2)
    c.save(); c.clipPath(p, doAntiAlias=True)
    for i in range(1, 6):
        c.drawLine(x - w / 2, y - h / 2 + i * h / 6, x + w / 2 + 8 * s, y - h / 2 + i * h / 6, net(1.8 * s, 0xFFB9CFE0))
    c.drawLine(x - w / 2 + 6 * s, y - h / 2 + 10 * s, x + w / 2, y - h / 2 + 10 * s, net(2.4 * s, 0xFFDCD6C6))   # mép lớp gấp
    c.restore()
    c.drawPath(p, net(L))
    c.restore()


def nep_gap(c, x, y, w, h):
    """nếp gấp chữ thập trên tờ giấy đã mở (xếp tư rồi mở ra)."""
    c.drawLine(x + w / 2, y + 6, x + w / 2, y + h - 6, net(3, 0x40806A50))
    c.drawLine(x + 6, y + h / 2, x + w - 6, y + h / 2, net(3, 0x40806A50))


def mep_xe(c, x, y, h, buoc=24, L=4.0):
    """mép răng cưa dọc (chỗ giấy xé khỏi gáy tập) vẽ đè lên cạnh trái tại x, từ y tới y+h."""
    p = skia.Path(); p.moveTo(x, y)
    n = max(2, int(h / buoc))
    for i in range(1, n + 1):
        p.lineTo(x - (9 if i % 2 else 0), y + h * i / n)
    p.lineTo(x + 14, y + h); p.lineTo(x + 14, y); p.close()
    c.drawPath(p, to(0xFFFDFBF2)); c.drawPath(p, net(L))



def banh_xe(c, x, y, r, L=4.0):
    """bánh căm xe đạp: vỏ đen, vành bạc, căm mảnh."""
    B = But(c, L)
    B.khoi(oval(x, y, r, r), 0xFF2E2E34)
    c.drawPath(oval(x, y, r * 0.80, r * 0.80), to(0xFFC9CDD2))
    c.drawPath(oval(x, y, r * 0.70, r * 0.70), to(0xFF8A8F96))
    for i in range(12):
        a = i * math.pi / 6
        c.drawLine(x, y, x + math.cos(a) * r * 0.70, y + math.sin(a) * r * 0.70, net(1.6, 0xFFE4E6E8))
    B.khoi(oval(x, y, r * 0.14, r * 0.14), 0xFFB8BCC2)


def xe_banh_mi(c, x, y, u=392.0, L=3.5, chu='BÁNH MÌ'):
    """xe đẩy bánh mì nhìn ngang hông (theo ảnh mẫu docs/mau-tap02/mau-xe_banh_mi.jpg).
    x = mép trái thân tủ, y = mặt đất, u = chiều cao người lớn trên hình (HN). Tay đẩy ở đầu PHẢI.
    Trả về dict vị trí: tay_day (x, y), mat_quay (y mặt tủ)."""
    B = But(c, L)
    dai, cao = 0.96 * u, 0.50 * u                     # thân tủ 1,5 m × 0,8 m
    day_tu = y - 0.16 * u                             # đáy thân tủ (gầm hở thấy bánh xe)
    mat = day_tu - cao
    # chân + bánh nhỏ đầu trái, 2 bánh căm lớn đầu phải
    c.drawLine(x + 0.06 * u, day_tu, x + 0.06 * u, y - 0.05 * u, net(8 + 2 * L, NET)); c.drawLine(x + 0.06 * u, day_tu, x + 0.06 * u, y - 0.05 * u, net(8, 0xFFB8BCC2))
    B.khoi(oval(x + 0.06 * u, y - 0.04 * u, 0.04 * u, 0.04 * u), 0xFF2E2E34)
    # thân tủ sơn đỏ, viền inox, cửa tủ + tranh ổ bánh mì
    B.khoi(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, mat, x + dai, day_tu), 8, 8)), 0xFFC8352B)
    c.drawRect(skia.Rect.MakeLTRB(x + 4, mat + 4, x + dai - 4, mat + 0.05 * u), to(0xFFD9DCE0))
    k_cua = skia.Rect.MakeLTRB(x + 0.08 * u, mat + 0.10 * u, x + 0.50 * u, day_tu - 0.06 * u)
    c.drawRoundRect(k_cua, 10, 10, to(0xFFF2C14E)); c.drawRoundRect(k_cua, 10, 10, net(L * 0.8))
    banh_mi(c, k_cua.centerX(), k_cua.centerY() + 6, 0.13 * u / 100, L=2.5, giay=False)
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 0.075 * u)
    c.drawString('NÓNG GIÒN', x + 0.56 * u, mat + 0.22 * u, f, to(0xFFFDF2D0))
    c.drawString('10K', x + 0.62 * u, mat + 0.34 * u, f, to(0xFFF2C14E))
    banh_xe(c, x + dai - 0.20 * u, y - 0.15 * u, 0.15 * u, L)
    # tay đẩy inox đầu phải
    td = skia.Path(); td.moveTo(x + dai - 6, mat + 0.06 * u); td.lineTo(x + dai + 0.16 * u, mat - 0.02 * u); td.lineTo(x + dai + 0.16 * u, mat + 0.06 * u)
    c.drawPath(td, net(9 + 2 * L, NET)); c.drawPath(td, net(9, 0xFFC9CDD2))
    # tủ kính khung inox 2 tầng
    kt = mat - 0.46 * u
    k_kinh = skia.Rect.MakeLTRB(x + 0.02 * u, kt, x + dai - 0.02 * u, mat)
    c.drawRect(k_kinh, to(0xFFE6F2F4))
    tang = mat - 0.22 * u
    for yy in (tang, mat - 4):                         # 2 mặt kệ + bánh mì xếp, chả lụa, hũ đồ chua
        c.drawLine(k_kinh.left(), yy, k_kinh.right(), yy, net(4, 0xFFB8BCC2))
    for i in range(5):
        banh_mi(c, x + 0.14 * u + i * 0.165 * u, tang - 0.03 * u, 0.15 * u / 280, L=2, giay=False)
    B.khoi(oval(x + 0.20 * u, mat - 0.06 * u, 0.09 * u, 0.045 * u), 0xFFE8D2B0)        # đòn chả lụa
    c.drawLine(x + 0.13 * u, mat - 0.06 * u, x + 0.27 * u, mat - 0.06 * u, net(3, 0xFF6E9A4A))
    for i, col in enumerate((0xFFE8963A, 0xFF7DB54A)):                                # 2 hũ đồ chua, dưa leo
        hx = x + 0.48 * u + i * 0.13 * u
        B.khoi(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx, mat - 0.15 * u, hx + 0.10 * u, mat - 6), 6, 6)), 0xFFDCEBEE)
        c.drawRect(skia.Rect.MakeLTRB(hx + 4, mat - 0.10 * u, hx + 0.10 * u - 4, mat - 10), to(col))
    c.drawPath(poly([(k_kinh.left() + 20, kt + 10), (k_kinh.left() + 60, kt + 10), (k_kinh.left() + 24, mat - 20)]), to(0x50FFFFFF))
    for xx in (k_kinh.left(), k_kinh.right()):         # khung inox
        c.drawLine(xx, kt - 0.02 * u, xx, mat, net(7 + 2 * L, NET)); c.drawLine(xx, kt - 0.02 * u, xx, mat, net(7, 0xFFC9CDD2))
    c.drawRect(k_kinh, net(L))
    # bảng chữ BÁNH MÌ
    bh = skia.Rect.MakeLTRB(x + 0.06 * u, kt - 0.135 * u, x + dai - 0.06 * u, kt - 0.01 * u)
    c.drawRoundRect(bh, 8, 8, to(0xFFF2C14E)); c.drawRoundRect(bh, 8, 8, net(L))
    f2 = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 0.085 * u)
    c.drawString(chu, bh.centerX() - f2.measureText(chu) / 2, bh.bottom() - 0.022 * u, f2, to(0xFFC8352B))
    # mái bạt sọc đỏ – vàng
    mt, md = kt - 0.30 * u, kt - 0.17 * u
    for xx in (x + 0.04 * u, x + dai - 0.04 * u):
        c.drawLine(xx, mt, xx, kt - 0.15 * u, net(5 + 2 * L, NET)); c.drawLine(xx, mt, xx, kt - 0.15 * u, net(5, 0xFFC9CDD2))
    mai = poly([(x - 0.06 * u, md), (x + 0.02 * u, mt), (x + dai - 0.02 * u, mt), (x + dai + 0.06 * u, md)])
    c.drawPath(mai, to(0xFFF2C14E))
    c.save(); c.clipPath(mai, doAntiAlias=True)
    n = 8
    for i in range(0, n, 2):
        c.drawRect(skia.Rect.MakeLTRB(x - 0.06 * u + i * (dai + 0.12 * u) / n, mt, x - 0.06 * u + (i + 1) * (dai + 0.12 * u) / n, md), to(0xFFD8352B))
    c.restore(); c.drawPath(mai, net(L))
    for i in range(n):                                 # diềm bạt lượn sóng
        xx = x - 0.06 * u + (i + 0.5) * (dai + 0.12 * u) / n
        B.khoi(oval(xx, md + 4, (dai + 0.12 * u) / n / 2, 0.025 * u), 0xFFD8352B if i % 2 == 0 else 0xFFF2C14E)
    return dict(tay_day=(x + dai + 0.16 * u, mat - 0.02 * u), mat_quay=mat, phai=x + dai, trai=x)


def non_la(c, X, G, T, dau, scale=1.0, L=4.0, nghieng=0):
    """nón lá đội trên đầu nhân vật (tính theo công thức đầu của ve_nv: hh = T*scale/dau)."""
    hh = T * scale / dau
    hcx, hcy = X, G - T * scale + hh / 2
    c.save(); c.rotate(nghieng, hcx, hcy + hh * 0.42)
    B = But(c, L)
    dinh = (hcx, hcy - hh * 0.95)
    vanh = hcy - hh * 0.22
    p = poly([dinh, (hcx + hh * 0.82, vanh), (hcx - hh * 0.82, vanh)])
    B.khoi(p, 0xFFE8D29A, corner=8)
    c.save(); c.clipPath(p, doAntiAlias=True)
    for i in range(1, 5):
        yy = dinh[1] + (vanh - dinh[1]) * i / 5
        c.drawLine(hcx - hh, yy, hcx + hh, yy, net(2, 0xFFC4A868))
    c.restore()
    c.drawPath(p, net(L))
    c.restore()

def sang_(col, k=1.12):
    a = (col >> 24) & 255
    r, g, b = [min(255, int(((col >> sh) & 255) * k)) for sh in (16, 8, 0)]
    return (a << 24) | (r << 16) | (g << 8) | b


def trang_ke(c, x, y, w, h, L=4.0, giay=0xFFFDFBF2, ke=0xFFB9CFE0, le=0xFFE89A9A, buoc=64):
    """trang giấy kẻ ngang + lề đỏ (vở học trò / sổ nợ)."""
    B = But(c, L)
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 10, 10))
    B.khoi(p, giay)
    c.save(); c.clipPath(p, doAntiAlias=True)
    yy = y + buoc * 1.4
    while yy < y + h:
        c.drawLine(x, yy, x + w, yy, net(2, ke)); yy += buoc
    c.drawLine(x + 70, y, x + 70, y + h, net(2.5, le))
    c.restore()
    c.drawPath(p, net(L, NET))


def so_no_ma(c, x, y, w=440, h=600, L=4.0):
    """trang sổ ghi nợ của Má: cột Tên | Tiền, chữ người lớn nghiêng nhanh, có gạch ngang món đã trả."""
    trang_ke(c, x, y, w, h, L, giay=0xFFF4ECD6, ke=0xFFC9B99A)
    viet(c, 'SỔ NỢ', x + w / 2, y + 62, 40, 0xFF7A2A20, dam=True, giua=True)
    cx = x + w * 0.66
    c.drawLine(cx, y + 80, cx, y + h - 20, net(2.5, 0xFF9A8A6A))
    dong = [('Sáu Bé', '20.000'), ('Bảy Hên', '15.000'), ('Út Mập', '32.000'), ('cô Tám', '8.000'), ('Năm Lùn', '12.000')]
    for i, (ten, tien) in enumerate(dong):
        yy = y + 150 + i * 64
        viet(c, ten, x + 84, yy, 34, 0xFF2A3A6A)
        viet(c, tien, cx + 14, yy, 32, 0xFF2A3A6A)
        if i in (2, 3):                                               # đã trả: gạch ngang
            c.drawLine(x + 80, yy - 12, x + w - 20, yy - 8, net(3, 0xFFC0392B))


def tap_bao(c, x, y, w=520, h=660, L=4.0, hien=4, nen=True):
    """trang tập của Thanh (trước tên Bảo), kẻ cột y như sổ nợ của Má. hien = số dòng hiện (để hoạt ảnh hiện từng dòng)."""
    if nen:
        trang_ke(c, x, y, w, h, L)
    cx = x + w * 0.70
    c.drawLine(cx, y + 80, cx, y + 460, net(2.5, 0xFF8AA0B8))
    viet(c, 'Gom tiền mua dép', x + w / 2, y + 62, 36, 0xFF2A5A2A, dam=True, giua=True)
    xanh = 0xFF1F3FA0
    if hien >= 1:
        viet(c, 'Nhịn bánh mì', x + 84, y + 150, 34, xanh)
        viet(c, '20k', cx + 16, y + 150, 34, xanh)
        for i in range(4):                                            # 4 vạch đếm ngày
            c.drawLine(x + 100 + i * 26, y + 178, x + 96 + i * 26, y + 226, net(6, xanh))
        viet(c, '= 80k', cx + 16, y + 214, 34, xanh, dam=True)
    if hien >= 2:
        rw = viet(c, 'Dép cho Má', x + 84, y + 342, 38, 0xFFC0392B, dam=True)
        viet(c, '70k', cx + 16, y + 342, 38, 0xFFC0392B, dam=True)
        c.drawPath(oval(x + 84 + rw / 2, y + 328, rw / 2 + 22, 34), net(3.5, 0xFFC0392B))   # khoanh tròn
    if hien >= 3:
        viet(c, 'Kẹo Út', x + 84, y + 406, 34, xanh)
        viet(c, '10k', cx + 16, y + 406, 34, xanh)
    if hien >= 4:
        c.drawLine(x + 80, y + 446, x + w - 20, y + 446, net(3.5, xanh))
        viet(c, 'Má thiếu con:', x + 84, y + 526, 40, xanh, dam=True)
        viet(c, '0 đồng', x + w / 2 + 30, y + 606, 56, 0xFFC0392B, dam=True, giua=True)
        hx, hy = x + w - 56, y + 590                                  # trái tim vẽ tay nhỏ
        t = skia.Path(); t.moveTo(hx, hy + 18); t.cubicTo(hx - 34, hy - 6, hx - 14, hy - 30, hx, hy - 12)
        t.cubicTo(hx + 14, hy - 30, hx + 34, hy - 6, hx, hy + 18); t.close()
        c.drawPath(t, to(0xFFE0567A)); c.drawPath(t, net(2.5, NET))


def may_tinh(c, x, y, s=1.0, L=4.0):
    B = But(c, L)
    B.khoi(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 50 * s, y - 70 * s, 100 * s, 140 * s), 12 * s, 12 * s)), 0xFF3A3F48)
    c.drawRect(skia.Rect.MakeXYWH(x - 38 * s, y - 58 * s, 76 * s, 28 * s), to(0xFFB8C8A0))
    for i in range(3):
        for j in range(4):
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 38 * s + i * 27 * s, y - 20 * s + j * 21 * s, 20 * s, 15 * s), 3, 3, to(0xFFE4E4E0))


def main():
    """bảng đạo cụ (vẽ theo ảnh mẫu docs/mau-tap02/) để xem nhanh."""
    W, H = 2000, 1300
    s_ = skia.Surface(W, H); c = s_.getCanvas(); c.clear(0xFFF6F1E7)
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 44)
    fn = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 26)
    c.drawString('Tập 02 – Đôi dép cho Má: đạo cụ (vẽ theo ảnh mẫu)', 40, 70, f, to(0xFF3B2A22))

    def nhan(t, x, y):
        c.drawString(t, x - fn.measureText(t) / 2, y, fn, to(0xFFC0392B))
    dep_kep(c, 140, 300); dep_kep(c, 300, 300, dut=True); nhan('dép kẹp cũ · đứt quai', 220, 470)
    doi_dep_moi(c, 600, 300); nhan('đôi dép mới còn mác', 620, 470)
    bich_den(c, 960, 400, 1.1); nhan('bịch ni lông đen', 960, 470)
    banh_mi(c, 1270, 250); banh_mi(c, 1270, 360, goc=-6); nhan('bánh mì thịt quấn giấy', 1270, 470)
    tien_20k(c, 1620, 250); keo(c, 1560, 380, 1.4); nhan('20 ngàn · kẹo dừa', 1620, 470)
    thung_giay(c, 1850, 420, 200, 140); nhan('thùng giấy', 1860, 470)
    to_giay_xep(c, 160, 700, 1.3, goc=-8); nhan('giấy xếp tư', 160, 860)
    trang_ke(c, 320, 540, 520, 660); nep_gap(c, 320, 540, 520, 660); mep_xe(c, 320, 540, 660)
    tap_bao(c, 320, 540, 520, 660, hien=4, nen=False); nhan('tờ giấy mở ra (xé từ tập)', 580, 1240)
    banh_mi(c, 1200, 800, 2.0); nhan('bánh mì (phóng to)', 1200, 930)
    out = os.path.join(DIR, 'dao-cu-tap02.png')
    s_.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
