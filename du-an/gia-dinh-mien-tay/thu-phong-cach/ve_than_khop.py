"""Bảng chọn: 6 HÌNH THÂN + 6 KIỂU NỐI ĐẦU–THÂN (mỗi kiểu vẽ đầu thẳng và đầu nghiêng
để thấy khớp cổ chạy ra sao khi làm chuyển động).
Tỉ lệ: đầu to (~2,9 đầu) nhưng thân – chân cân đối.
Chạy:  python ve_than_khop.py  → bang-than-khop.png
"""
import os
import skia
from ve_thu import p_to, p_net, poly, oval, doan, chu, DIR
from ve_thu_c import BIEN_THE, But, duong_dau, ve_mat, toc_bao

V = dict(BIEN_THE['C5'])
V.update(L=5.5, dau=2.9)
AO, QUAN, DEP = V['ao_bao'], V['quan_bao'], 0xFF4BAF6A
DA = V['da']


# ------------------------------------------------------------------ hình thân
def duong_than(kieu, X, top, bot, w):
    h = bot - top
    p = skia.Path()
    if kieu == 'tron':
        p.addOval(skia.Rect.MakeLTRB(X - w * 0.52, top - h * 0.05, X + w * 0.52, bot + h * 0.04))
    elif kieu == 'vuong':
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(X - w / 2, top, X + w / 2, bot), w * 0.16, w * 0.16))
    elif kieu == 'qua_le':
        p.moveTo(X - w * 0.30, top)
        p.lineTo(X + w * 0.30, top)
        p.cubicTo(X + w * 0.42, top + h * 0.25, X + w * 0.58, top + h * 0.6, X + w * 0.52, bot - h * 0.06)
        p.quadTo(X + w * 0.50, bot, X + w * 0.40, bot)
        p.lineTo(X - w * 0.40, bot)
        p.quadTo(X - w * 0.50, bot, X - w * 0.52, bot - h * 0.06)
        p.cubicTo(X - w * 0.58, top + h * 0.6, X - w * 0.42, top + h * 0.25, X - w * 0.30, top)
        p.close()
    elif kieu == 'tam_giac':
        p = poly([(X - w * 0.60, top), (X + w * 0.60, top), (X + w * 0.32, bot), (X - w * 0.32, bot)])
    elif kieu == 'nhong':
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(X - w * 0.40, top - h * 0.08, X + w * 0.40, bot), w * 0.40, w * 0.40))
    elif kieu == 'giot':
        p.moveTo(X, top - h * 0.30)
        p.cubicTo(X + w * 0.18, top, X + w * 0.60, top + h * 0.45, X + w * 0.52, bot - h * 0.10)
        p.quadTo(X + w * 0.48, bot, X + w * 0.36, bot)
        p.lineTo(X - w * 0.36, bot)
        p.quadTo(X - w * 0.48, bot, X - w * 0.52, bot - h * 0.10)
        p.cubicTo(X - w * 0.60, top + h * 0.45, X - w * 0.18, top, X, top - h * 0.30)
        p.close()
    return p


def vai_x(kieu, w):
    """khoảng cách từ giữa ra khớp vai, theo hình thân"""
    return {'tron': 0.40, 'vuong': 0.44, 'qua_le': 0.30, 'tam_giac': 0.52, 'nhong': 0.36, 'giot': 0.24}[kieu] * w


# ------------------------------------------------------------------ một người
def ve_bao(c, X, G, T, than='qua_le', noi='de', nghieng=0):
    B = But(c, V)
    L = B.L
    hh = T / V['dau']; hw = hh * V['hw']
    cw = T * 0.030; tr = T * 0.034
    chan_dai = T * 0.34
    hong_y = G - chan_dai
    # vị trí thân phụ thuộc kiểu nối
    co_cao = {'de': -0.10, 'ong': 0.10, 'non': 0.10, 'co_ao': 0.04, 'lo_lung': 0.07, 'chot': 0.09}[noi] * hh
    head_bot = G - T + hh
    than_top = head_bot + co_cao
    tw = hw * 0.80
    day = hong_y + cw * 0.4

    # chân
    for s in (-1, 1):
        hip = (X + s * tw * 0.20, hong_y - cw * 0.5)
        mid = (X + s * tw * 0.26, hong_y + chan_dai * 0.5)
        ankle = (X + s * tw * 0.24, G - cw * 0.8)
        B.ong([hip, mid, ankle], cw, DA)
        fx = ankle[0] + s * cw * 0.9
        B.khoi(oval(fx, G - cw * 0.22, cw * 2.0, cw * 0.48), DEP)
        B.khoi(oval(fx, G - cw * 0.78, cw * 1.55, cw * 0.66), DA)
        c.drawLine(fx - cw * 1.3, G - cw * 0.78, fx + cw * 1.3, G - cw * 0.78, p_net(cw * 0.5, DEP))
    q = poly([(X - tw * 0.40, hong_y - cw * 1.6), (X + tw * 0.40, hong_y - cw * 1.6),
              (X + tw * 0.46, hong_y + chan_dai * 0.28), (X + tw * 0.05, hong_y + chan_dai * 0.28), (X, hong_y + cw * 0.5),
              (X - tw * 0.05, hong_y + chan_dai * 0.28), (X - tw * 0.46, hong_y + chan_dai * 0.28)])
    B.khoi(q, QUAN, corner=6)

    # cổ phía sau thân (kiểu cổ ống / cổ nón / chốt)
    px, py = X, than_top                      # điểm xoay của đầu
    if noi == 'ong':
        c.drawLine(X, head_bot - hh * 0.15, X, than_top + cw, B.net(hw * 0.26 + 2 * L))
        c.drawLine(X, head_bot - hh * 0.15, X, than_top + cw, p_net(hw * 0.26, DA))
    elif noi == 'non':
        B.khoi(poly([(X - hw * 0.22, than_top + cw), (X, head_bot - hh * 0.35), (X + hw * 0.22, than_top + cw)]), DA, corner=4)

    # thân
    tp = duong_than(than, X, than_top, day, tw)
    B.khoi(tp, AO, corner=tw * 0.06, bong=oval(X + tw * 0.62, (than_top + day) / 2, tw * 0.22, (day - than_top) * 0.8))
    if noi == 'co_ao':   # cổ áo tròn bao lấy chân đầu
        ca = oval(X, than_top + cw * 0.2, hw * 0.30, cw * 1.1)
        B.khoi(ca, 0xFFF0E4CC)
        py = than_top
    if noi == 'chot':
        B.khoi(oval(X, than_top - hh * 0.03, hw * 0.13, hw * 0.13), DA)
        c.drawCircle(X, than_top - hh * 0.03, max(2.5, L * 0.5), p_to(V['net']))

    # tay
    vx = vai_x(than, tw)
    vy = than_top + (day - than_top) * 0.14
    for s in (-1, 1):
        a = (X + s * vx, vy)
        m = (X + s * (vx + tw * 0.32), vy + (day - vy) * 0.55)
        b = (X + s * (vx + tw * 0.16), day + cw * 1.4)
        B.ong([a, m, b], cw, DA)
        ong = skia.Path(); ong.moveTo(*a); ong.quadTo(*doan(a, m, 0.35), *doan(a, m, 0.5))
        c.drawPath(ong, B.net(cw * 1.9 + 2 * L)); c.drawPath(ong, p_net(cw * 1.9, AO))
        B.ban_tay(b[0], b[1], tr, DA, -s)

    # đầu (xoay quanh điểm nối)
    hcx, hcy = X, G - T + hh / 2
    if noi == 'lo_lung':
        hcy -= hh * 0.02
    c.save()
    c.rotate(nghieng, px, py)
    for s in (-1, 1):
        B.khoi(oval(hcx + s * hw * 0.48, hcy + hh * 0.08, hw * 0.10, hh * 0.12), DA)
    B.khoi(duong_dau(V, hcx, hcy, hw, hh), DA)
    toc_bao(B, hcx, hcy, hw, hh)
    ve_mat(B, 'bao', hcx, hcy, hw, hh)
    c.restore()
    # điểm xoay (chấm đỏ nhỏ để thấy khớp)
    c.drawCircle(px, py, 5, p_to(0xFFE23B3B))


THAN = [('tron', '1 · Tròn (quả trứng)', 'mềm, hiền, mũm mĩm'),
        ('vuong', '2 · Vuông bo góc', 'chắc, gọn, dễ mặc áo'),
        ('qua_le', '3 · Quả lê', 'vai hẹp hông nở – cân đối, tự nhiên'),
        ('tam_giac', '4 · Tam giác ngược', 'vai rộng – hợp ba, nhân vật khoẻ'),
        ('nhong', '5 · Viên nhộng', 'thon dài, nhanh nhẹn'),
        ('giot', '6 · Giọt nước (nhọn lên đầu)', 'thân vuốt nhọn nối thẳng vào đầu')]

NOI = [('de', 'a · Đầu đè lên thân', 'không cổ; nghiêng đầu dễ lộ mép'),
       ('ong', 'b · Cổ ống ngắn', 'giống người thật; khớp lộ rõ'),
       ('non', 'c · Cổ nón vuốt nhọn', 'nhọn lại vào đầu; xoay rất mượt'),
       ('co_ao', 'd · Cổ áo che khớp', 'cổ áo giấu chỗ nối – sạch nhất'),
       ('lo_lung', 'e · Đầu lơ lửng', 'có khe hở; xoay tự do, rất "cartoon"'),
       ('chot', 'f · Chốt tròn', 'khớp bi tròn; thấy rõ trục xoay')]


def main():
    CW = 500
    W, H = CW * 6, 2150
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    c.clear(0xFFF6F1E7)

    chu(c, 'PHẦN 1 – HÌNH DẠNG THÂN  (cùng đầu, cùng tay chân, đầu đè thân)', W / 2, 70, 48)
    for i, (k, ten, mo) in enumerate(THAN):
        x0 = i * CW
        chu(c, ten, x0 + CW / 2, 150, 32)
        chu(c, mo, x0 + CW / 2, 192, 24, 0xFF6B5E52, dam=False)
        ve_bao(c, x0 + CW / 2, 960, 640, than=k, noi='de' if k != 'giot' else 'non')
    c.drawLine(40, 1020, W - 40, 1020, p_net(3, 0xFFCFC3B0))

    chu(c, 'PHẦN 2 – KIỂU NỐI ĐẦU–THÂN  (trái: đầu thẳng · phải: nghiêng đầu 18°)', W / 2, 1110, 48)
    chu(c, 'chấm đỏ = điểm xoay của đầu', W / 2, 1290, 26, 0xFFE23B3B, dam=False)
    for i, (k, ten, mo) in enumerate(NOI):
        x0 = i * CW
        chu(c, ten, x0 + CW / 2, 1190, 32)
        chu(c, mo, x0 + CW / 2, 1232, 24, 0xFF6B5E52, dam=False)
        ve_bao(c, x0 + CW * 0.28, 2080, 560, than='qua_le', noi=k, nghieng=0)
        ve_bao(c, x0 + CW * 0.73, 2080, 560, than='qua_le', noi=k, nghieng=18)
    out = os.path.join(DIR, 'bang-than-khop.png')
    surf.makeImageSnapshot().save(out, skia.kPNG)
    print(out)


if __name__ == '__main__':
    main()
