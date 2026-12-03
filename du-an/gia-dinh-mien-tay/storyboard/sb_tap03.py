"""Storyboard tập 03 (kịch bản bản 5) – BÁN MỞ HÀNG – bản 2 (01/12): phim trường TRONG TIỆM + CAM ĐI THEO NGƯỜI.
    python sb_tap03.py → khung-tap03/kNN.png (1080x1920) + storyboard-tap03.png

Phim trường: nen/trong_tiem.py (3240×1920, 3 góc). TRÁI = cửa ra đường (khách vô lối đi này), giữa = kệ + tủ mát,
PHẢI = quầy kính sát tường + nhà sau. Không đồ nào chắn lối đi (luật #26). Người đứng trong tiệm nói chuyện.
CAM (luật #28): mỗi khung có vị trí máy (x0, zoom); mũi tên XANH dưới khung = máy lia theo người, mũi tên CAM = người đi.
Mọi thứ vẽ theo toạ độ NỀN; cam() đổi sang toạ độ màn hình. Hiệu ứng / bong bóng vẽ sau theo toạ độ màn hình."""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
from nhan_vat import ve_nv, net, to, oval, poly, But, NV, VI_TRI_TAY  # noqa: E402
from thuoc import G_DUNG, SCALE_TRONG, TUONG_SAN, HN, bong_chan  # noqa: E402
import trong_tiem as TT  # noqa: E402
import tap02 as d2  # noqa: E402
import tap03 as d3  # noqa: E402
import hieu_ung as hu  # noqa: E402

W, H = 1080, 1920
NEN = {g: skia.Image.open(os.path.join(GOC, 'nen', f'trong-tiem-{g}.png')) for g in ('sang', 'trua', 'dem')}
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
MAT_QUAY = TUONG_SAN - 0.62 * HN            # mặt quầy kính (y nền)
NHA = dict(cam_dt=False, tay_kieu='buong')
CAM = dict(x0=0, y0=0, z=1.0)
MO_CUA = 0.45                               # cửa sắt kéo lên bao nhiêu (video đổi theo thời gian)


# ------------------------------------------------------------------ máy quay
def cam(c, gio, x0, z=1.0, cy=None):
    """đặt máy: vẽ nền rồi để canvas ở toạ độ NỀN. x0 = mép trái khung (toạ độ nền), z = zoom, cy = tâm dọc."""
    w, h = W / z, H / z
    x0 = min(max(x0, 0), 3240 - w)
    cy = cy if cy is not None else H / 2
    y0 = min(max(cy - h / 2, 0), H - h)
    CAM.update(x0=x0, y0=y0, z=z)
    c.drawImageRect(NEN[gio], skia.Rect.MakeXYWH(x0, y0, w, h), skia.Rect.MakeWH(W, H), LOC)
    c.save(); c.scale(z, z); c.translate(-x0, -y0)


def ra(c):
    c.restore()


def S(x, y):
    """toạ độ nền → toạ độ màn hình (cho đuôi bong bóng, icon)."""
    return ((x - CAM['x0']) * CAM['z'], (y - CAM['y0']) * CAM['z'])


def dau(ma, X, G=G_DUNG):
    """vị trí đỉnh đầu nhân vật trên màn hình (đuôi bong bóng chỉ vào)."""
    return S(X, G - NV[ma]['T'] * SCALE_TRONG * 0.86)


def cam_lia(c, x_tu, x_den, chu='CAM LIA THEO'):
    """ký hiệu storyboard: máy lia ngang (mũi tên xanh dưới đáy khung)."""
    y = 1800
    c.drawLine(x_tu, y, x_den, y, net(16, 0xDD2E86DE))
    a = 1 if x_den > x_tu else -1
    c.drawPath(poly([(x_den + a * 36, y), (x_den - a * 6, y - 30), (x_den - a * 6, y + 30)]), to(0xDD2E86DE))
    f = skia.Font(FB, 34); c.drawString(chu, (x_tu + x_den) / 2 - f.measureText(chu) / 2, y - 30, f, to(0xFF2E86DE))


def mui_ten(c, pts, col=0xDDF08A24):
    p = skia.Path(); p.moveTo(*pts[0])
    p.quadTo(*pts[1], *pts[2]) if len(pts) == 3 else p.lineTo(*pts[-1])
    c.drawPath(p, net(14, col))
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    c.drawPath(poly([(x2 + math.cos(a) * 30, y2 + math.sin(a) * 30), (x2 + math.cos(a + 2.4) * 34, y2 + math.sin(a + 2.4) * 34),
                     (x2 + math.cos(a - 2.4) * 34, y2 + math.sin(a - 2.4) * 34)]), to(col))


# ------------------------------------------------------------------ đồ + người (toạ độ nền)
def do_quay(c, hop_mo=0.0, so=True, ong=True):
    """đồ trên mặt quầy kính: hộp thiếc, sổ nợ, máy tính, ống tre."""
    d3.hop_thiec(c, 2330, MAT_QUAY + 8, r=62, L=3, mo=hop_mo)
    if so:
        c.save(); c.translate(2410, MAT_QUAY - 30); c.scale(0.30, 0.07); d2.so_no_ma(c, 0, 0, L=8); c.restore()
    d2.may_tinh(c, 2560, MAT_QUAY - 30, 0.30, L=3)
    if ong:
        d3.ong_tre(c, 2620, MAT_QUAY + 4, h=120, L=3)


def treo(c, ho=(), ca_phe=5):
    TT.thanh_treo(c, ho=ho, ca_phe=ca_phe)


def nv(c, ma, X, tt=None, G=G_DUNG):
    tt = dict(NHA, **(tt or {}))
    bong_chan(c, X, G, NV[ma]['T'] * SCALE_TRONG * 0.22)
    ve_nv(c, ma, X, G, scale=SCALE_TRONG, L=4.0, tt=tt)
    return VI_TRI_TAY[ma]


def ma(c, X, tt=None, non=True, gio=True, G=G_DUNG):
    tt = dict(dict(bc='thuong', tay_kieu='buong'), **(tt or {}))
    tay = nv(c, 'ma', X, tt, G)
    if non:
        d2.non_la(c, X + tt.get('dau_dx', 0) * NV['ma']['T'] * SCALE_TRONG, G, NV['ma']['T'], NV['ma']['dau'], SCALE_TRONG,
                  L=4, nghieng=tt.get('nghieng', 0))
    if gio and tay.get(-1):
        d3.gio_cho(c, tay[-1][0], tay[-1][1] + 95, w=120, L=3)
    return tay


def phang(c, col=0xFFF3D9A6):
    c.drawRect(skia.Rect.MakeWH(W, H), to(col))
    for i in range(0, W + H, 160):
        c.drawLine(i, 0, i - H, H, net(50, (col & 0xFFFFFF) | 0x18000000))


def tay(c, x, y, r=70, huong=1, col=0xFFE9B994, ao=0xFF3A6EA5, goc_ao=(0, 1)):
    B = But(c, 6)
    dx, dy = goc_ao
    B.ong([(x + dx * 900, y + dy * 900), (x + dx * r * 1.2, y + dy * r * 1.2)], r * 1.6, ao)
    B.ban_tay(x, y, r, col, huong)


def bb(c, s, x, y, ai, X, G=G_DUNG, **kw):
    """bong bóng có đuôi chỉ vào đầu nhân vật `ai` đứng ở X (toạ độ nền)."""
    hx, hy = dau(ai, X, G)
    return hu.bong_thoai(c, s, x, y, (hx, hy - 20), **kw)


# ------------------------------------------------------------------ khung
def k01(c, t=None):
    """C · Hook (từ trong tiệm nhìn ra): cửa sắt kéo xếp đẩy lên, RẸT RẸT."""
    phang(c, 0xFFE9C9B4)
    mo = MO_CUA
    day = H * (1 - mo)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, day), to(0xFF5E6E6A))
    for i in range(-2, 24):
        x = i * 60
        for y in range(0, int(day), 90):
            for a, b in (((x, y), (x + 30, y + 45)), ((x + 30, y + 45), (x, y + 90)), ((x + 60, y), (x + 30, y + 45)), ((x + 30, y + 45), (x + 60, y + 90))):
                c.drawLine(*a, *b, net(9, 0xFF8A9A96))
    c.drawRect(skia.Rect.MakeLTRB(0, day - 40, W, day), to(0xFF4A5654)); c.drawLine(0, day, W, day, net(6))
    tay(c, 330, day + 30, 80, 1, ao=0xFF2E9A5A); tay(c, 750, day + 30, 80, -1, ao=0xFF2E9A5A)
    hu.vach_rung(c, 540, day, 300, goc0=-150, n=5)
    hu.tuong_thanh(c, 'RẸT RẸT!', 540, day - 260, 130)
    hu.chu_dan(c, '6 GIỜ SÁNG', 'MỞ HÀNG CẤM BÁN THIẾU!')


def k01b(c, t=None):
    phang(c, 0xFFCFE3EA)
    d3.tui_quan_lon(c, 540, 1050, s=2.6, L=7)
    hu.icon(c, 'ruoi', 700, 760, 2.2); hu.icon(c, '?', 820, 640, 2.0)
    hu.chu_dan(c, '…VẬY MÀ:')


def k02(c, t=None):
    """TR góc 3 · Má (nón, giỏ) chỉ mặt Thanh ngái ngủ đứng cạnh quầy."""
    cam(c, 'sang', 2180, 1.25, 1050)
    do_quay(c); treo(c)
    nv(c, 'bao', 2780, dict(bc='cuoi_guong', nghieng=6, dau_dy=0.02))
    ma(c, 2450, dict(bc='gian', mo=0.8, nhin=0.8, tay={1: (-75, -10)}))
    hx, hy = S(2780, 820); ra(c)
    hu.icon(c, 'mo_hoi', hx + 60, hy - 60, 1.0)
    bb(c, '**Mở hàng** mà **bán thiếu** là xui nguyên ngày!', 540, 260, 'ma', 2450)


def k03(c, t=None):
    """T góc 2 · Má quẹt tờ tiền lên kệ hàng làm mẫu ✨, rồi đi ra cửa (TRÁI). Cam lia theo Má sang góc 1."""
    cam(c, 'sang', 1180, 1.0)
    treo(c)
    tay_ = ma(c, 1620, dict(bc='vui', nhin=-0.6, tay={-1: (150, 10)}))
    nv(c, 'bao', 2120, dict(bc='vui', dau_dy=0.03))
    h = tay_.get(-1); ra(c)
    if h:
        hx, hy = S(*h)
        d2.tien_20k(c, hx - 20, hy - 10, 0.45, L=3, goc=-20)
        hu.vet_toc_do(c, hx + 110, hy + 20, hx + 10, hy - 10, n=3, rong=40)
        hu.icon(c, 'sao', hx - 50, hy - 70, 1.0)
    y = bb(c, 'Tiền **mở hàng** thì **quẹt lên hàng** vầy nè, cho **đắt** cả ngày!', 480, 240, 'ma', 1620)
    bb(c, 'Dạ con biết rồi Má!', 760, y + 30, 'bao', 2120)
    mui_ten(c, [(420, 1560), (260, 1540), (100, 1560)])
    cam_lia(c, 700, 200)


def k04(c, t=None):
    """TR → C · Thanh lắc ống tre MUA BANH, LỐC CỐC (cam đẩy vào)."""
    cam(c, 'sang', 2300, 1.8, 900)
    do_quay(c, ong=False); treo(c)
    tay_ = nv(c, 'bao', 2700, dict(bc='vui', tay={-1: (60, 50)}))
    h = tay_.get(-1)
    if h:
        d3.ong_tre(c, h[0], h[1] + 50, h=130, L=3, lac=-12)
    ra(c)
    hu.tuong_thanh(c, 'LỐC CỐC', 300, 760, 90, goc=-10)
    bb(c, 'Ba bữa nữa **mua trái banh**.', 560, 230, 'bao', 2700)
    cam_lia(c, 380, 700, 'CAM ĐẨY VÀO')


def k05(c, t=None):
    """T góc 1 · ngoài cửa chú Sáu dựng xe; chú bước qua cửa VÔ LỐI ĐI, gọi vọng vô."""
    cam(c, 'sang', 0, 1.0)
    treo(c)
    from dam_gio import xe_wave
    xe_wave(c, 560, TUONG_SAN - 10, s=0.85)
    nv(c, 'sau', 300, dict(bc='vui', mo=0.8, nhin=0.6, tay={1: (40, 30)}, chan={1: 0.6}), G=G_DUNG - 80)
    ra(c)
    hu.tuong_thanh(c, 'BÌN BỊCH', 560, 640, 70, goc=-6)
    y = bb(c, 'Ê Thanh! Má mày đâu?', 540, 250, 'sau', 300, G_DUNG - 80)
    hu.bong_thoai(c, 'Má **đi chợ** rồi.', 0, y + 30, (W + 10, y + 80), can='phai')
    mui_ten(c, [(250, 1500), (420, 1530), (620, 1500)])
    cam_lia(c, 500, 950)


def k06(c, t=None):
    """T góc 2→3 · chú Sáu gỡ dây cà phê ở thanh treo, lấy chai trong tủ mát, khui uống; Thanh bấm máy tính."""
    cam(c, 'sang', 1560, 1.0)
    treo(c, ca_phe=0); do_quay(c)
    tay_ = nv(c, 'sau', 1950, dict(bc='vui', nhin=0.4, tay={1: (160, 10), -1: (30, 40)}))
    if tay_.get(1):
        d3.chai_nuoc(c, tay_[1][0], tay_[1][1] + 30, h=110, L=3, muc=0.6, co_nap=False, goc=150)
    if tay_.get(-1):
        d3.day_ca_phe(c, tay_[-1][0], tay_[-1][1], n=5, s=0.42, L=2.5)
    nv(c, 'bao', 2450, dict(bc='vui', nhin=-0.6, tay={-1: (60, 60)}))
    ra(c)
    hu.tuong_thanh(c, 'KHỰC!', 640, 540, 90, goc=12); hu.tuong_thanh(c, 'ỰC ỰC', 560, 720, 70, goc=-6)
    bb(c, 'Dạ **hai lăm ngàn** chú!', 760, 260, 'bao', 2450)


def k07(c, t=None):
    phang(c, 0xFFCFE3EA)
    d3.tui_quan_lon(c, 540, 1050, s=2.6, L=7)
    tay(c, 620, 1230, 90, -1, ao=0xFF4A5A72, goc_ao=(0.3, 1))
    hu.icon(c, 'ruoi', 700, 760, 2.2); hu.icon(c, '?', 820, 640, 2.0)
    hu.tuong_thanh(c, 'PHẸT', 300, 600, 90, goc=-10)


def k08(c, t=None):
    """TR · chú Sáu gãi đầu cười trừ; Thanh trợn mắt."""
    cam(c, 'sang', 1900, 1.4, 980)
    do_quay(c); treo(c)
    nv(c, 'sau', 2050, dict(bc='cuoi_guong', tay_kieu='gai_gay', nghieng=-5))
    nv(c, 'bao', 2450, dict(bc='ngac_nhien'))
    ra(c)
    hx, hy = dau('bao', 2450); hu.icon(c, '!', hx + 70, hy - 40, 1.4)
    bb(c, 'Chết, **quên bóp**! **Ghi sổ** nghen, trưa chú trả.', 540, 230, 'sau', 2050)


def k09(c, t=None):
    """TR · Thanh đứng chắn trước quầy, dang 2 tay che cuốn sổ; chú Sáu giơ chai cạn nửa, nhún vai."""
    cam(c, 'sang', 1900, 1.4, 980)
    do_quay(c); treo(c)
    tay_ = nv(c, 'sau', 2050, dict(bc='thuong', mo=0.7, tay={-1: (160, 0)}))
    if tay_.get(-1):
        d3.chai_nuoc(c, tay_[-1][0], tay_[-1][1] + 20, h=110, L=3, muc=0.45, co_nap=False)
    nv(c, 'bao', 2450, dict(bc='so', tay={1: (110, 20), -1: (110, 20)}))
    ra(c)
    hx, hy = dau('bao', 2450); hu.icon(c, 'mo_hoi', hx + 80, hy + 20, 1.2)
    y = bb(c, 'Hổng được! **Mở hàng** mà bán thiếu là xui!', 600, 200, 'bao', 2450)
    bb(c, '**Uống rồi**, sao trả lại?', 360, y + 30, 'sau', 2050)


def k10(c, t=None):
    phang(c, 0xFFE9D9B8)
    d3.ong_tre(c, 540, 1400, h=900, L=8, lac=-6)
    d3.que_tre(c, 760, 380, 600, 620, L=7)
    for i, m in enumerate((5000, 5000, 5000, 10000)):
        d3.tien_cuon(c, 260 + (i % 2) * 520, 1500 + (i // 2) * 130, m, s=2.0, L=6, goc=-12 + i * 9)
    tay(c, 820, 360, 80, -1, ao=0xFF2E9A5A, goc_ao=(1, -0.3))
    hu.icon(c, 'mo_hoi', 200, 360, 1.4)
    hu.bong_thoai(c, '(thì thầm) Năm… mười… mười lăm… **hai lăm**.', 540, 120, (700, 420), size=36)


def k11(c, t=None):
    """T góc 2 · Thanh chạy qua kệ, quẹt tiền lên kệ Y CHANG Má ✨ (cam lia theo), rồi về bỏ hộp thiếc KENG."""
    cam(c, 'sang', 1180, 1.0)
    treo(c, ca_phe=0)
    tay_ = nv(c, 'bao', 1640, dict(bc='lau_ca', nhin=-0.6, tay={-1: (150, 10)}))
    nv(c, 'sau', 2060, dict(bc='ngac_nhien', nhin=-0.8, tay={-1: (40, 30)}))
    h = tay_.get(-1); ra(c)
    if h:
        hx, hy = S(*h)
        d3.tien_cuon(c, hx - 10, hy, 5000, s=0.6, L=3)
        hu.vet_toc_do(c, hx + 110, hy + 20, hx + 10, hy, n=3, rong=40)
        hu.icon(c, 'sao', hx - 50, hy - 70, 1.0)
    y = bb(c, 'Chú **trả con** đi!', 420, 220, 'bao', 1640)
    bb(c, 'Ờ… nè.', 840, y + 30, 'sau', 2060)
    hu.bong_thoai(c, '**Đắt hàng!**', 360, y + 170, (320, 900))
    cam_lia(c, 300, 700, 'CAM THEO THANH')


def k12(c, t=None):
    phang(c, 0xFFD9C9A8)
    x, y, w, h = 190, 420, 700, 1000
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), to(0xFFFDFBF4)); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), net(6))
    for i in range(10):
        c.drawLine(x + 20, y + 230 + i * 74, x + w - 20, y + 230 + i * 74, net(2, 0xFF9CC3E8))
    c.drawLine(x + 90, y, x + 90, y + h, net(2, 0xFFE08A8A))
    f = skia.Font(FB, 60); s = 'SỔ NỢ CỦA TIỆM'
    c.drawString(s, x + (w - f.measureText(s)) / 2, y + 120, f, to(0xFF2A3A6A))
    fh = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.BoldItalic()), 66)
    fh2 = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.BoldItalic()), 84)
    c.drawString('Chú Sáu nợ', x + 120, y + 360, fh, to(0xFF2A3A6A))
    c.drawString('THANH', x + 120, y + 480, fh2, to(0xFFD8352B))
    c.drawString('25 ngàn', x + 120, y + 600, fh, to(0xFF2A3A6A))
    c.drawPath(oval(x + 250, y + 450, 160, 64), net(6, 0xCCD8352B))
    tay(c, 780, 1080, 80, -1, ao=0xFF2E9A5A, goc_ao=(1, 0.6))
    hu.bong_thoai(c, 'Trưa chú ghé trả nghen!', 0, 160, (-10, 220), can='trai')
    hu.tuong_thanh(c, 'BÌN BỊCH…', 280, 1600, 60, goc=-4, col=0xFFE8E0D0)


def k13(c, t=None):
    """TR góc 2 · Thanh chán, bụng réo; liếc trước sau, lén gỡ 2 bịch snack trên thanh treo, xé ăn, vụn dính mép."""
    cam(c, 'sang', 1300, 1.4, 900)
    treo(c, ho=(3, 5), ca_phe=4)
    tay_ = nv(c, 'bao', 1560, dict(bc='lau_ca', mo=0.5, tay={1: (150, 20)}))
    h = tay_.get(1)
    if h:
        d3.bich_snack(c, h[0] + 10, h[1] - 10, s=0.5, L=2.5, rach=True)
    ra(c)
    hu.tuong_thanh(c, 'ỌT ỌT', 220, 1100, 70, goc=-8)
    hu.tuong_thanh(c, 'RỘT RỘT', 820, 1020, 80, goc=10)
    hu.icon(c, 'sao', 180, 820, 1.0)
    mui_ten(c, [(420, 1560), (640, 1520), (860, 1560)])
    hu.bong_thoai(c, '(sau đó về quầy, nhét 2 vỏ xuống gầm)', 540, 1640, (540, 1600), size=30)


def k14(c, t=None):
    """T góc 1 · 12 GIỜ TRƯA: Má (giỏ đầy rau) vô cửa, nắng chói ngoài; cam lia theo Má sang quầy."""
    cam(c, 'trua', 0, 1.0)
    treo(c, ho=(3, 5), ca_phe=4)
    ma(c, 520, dict(bc='lau_ca', nhin=0.8, chan={1: 0.5}), G=G_DUNG - 40)
    ra(c)
    hu.chu_dan(c, '12 GIỜ TRƯA')
    hu.bong_thoai(c, '(Thanh, ngoài khung PHẢI) **Hai lăm ngàn** nha Má!', 0, 440, (W + 10, 520), can='phai', size=34)
    mui_ten(c, [(380, 1520), (600, 1500), (820, 1520)])
    cam_lia(c, 400, 900)


def k14b(c, t=None):
    phang(c, 0xFFCFE0F0)
    d3.hop_thiec(c, 540, 1300, r=380, L=8, mo=1.0)
    for i, m in enumerate((5000, 5000, 5000, 10000)):
        d3.tien_cuon(c, 380 + i * 105, 1110 + (i % 2) * 40, m, s=1.3, L=5, goc=-15 + i * 10)
    hu.icon(c, '?', 860, 640, 1.8)
    hu.bong_thoai(c, '**Trời đất quỷ thần ơi!**', 0, 180, (-10, 260), can='trai', size=48)


def k14c(c, t=None):
    """C chia đôi · trên: thanh treo hở 2 móc · dưới: vụn bánh dính mép Thanh. Má liếc."""
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 960))
    cam(c, 'trua', 1250, 2.6, 330)
    treo(c, ho=(3, 5), ca_phe=4)
    p1, p2 = S(*TT.vi_tri_ho(3)), S(*TT.vi_tri_ho(5))
    ra(c); c.restore()
    for p in (p1, p2):
        c.drawPath(oval(p[0], p[1], 95, 120), net(10, 0xCCD8352B))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 960, W, H))
    phang(c, 0xFFF3D9A6)
    ve_nv(c, 'bao', 540, 2250, scale=1.6, L=7, tt=dict(NHA, bc='cuoi_guong'))
    for dx, dy in ((-40, 1500), (30, 1510), (70, 1560), (-80, 1600)):
        c.drawPath(oval(540 + dx, dy, 12, 9), to(0xFFE0A13A)); c.drawPath(oval(540 + dx, dy, 12, 9), net(3))
    c.restore()
    c.drawLine(0, 960, W, 960, net(10))
    hu.icon(c, '!', 900, 1150, 1.2)
    hu.bong_thoai(c, 'Để Má **tính**.', 0, 120, (-10, 160), can='trai')


def k15(c, t=None):
    """T góc 2→3 · chú Sáu vô cửa đi thẳng tới quầy chìa 25 ngàn; Thanh chồm tới; Má nhận trước RỤP!"""
    cam(c, 'trua', 1700, 1.0)
    do_quay(c); treo(c, ho=(3, 5), ca_phe=4)
    tay_s = nv(c, 'sau', 1950, dict(bc='vui', nhin=0.6, tay={1: (100, 0)}))
    tay_m = ma(c, 2250, dict(bc='lau_ca', nhin=-0.8, tay={-1: (110, 0)}), gio=False)
    nv(c, 'bao', 2560, dict(bc='ngac_nhien', nghieng=-12, tay={-1: (120, 10)}))
    h = tay_m.get(-1)
    if h:
        d2.tien_20k(c, h[0] - 10, h[1] - 5, 0.4, L=3)
    ra(c)
    hu.vet_toc_do(c, *S(2650, 900), *S(2560, 900), n=3, rong=40)
    hu.tuong_thanh(c, 'RỤP!', *S(2190, 760), 90, goc=8)
    y = bb(c, 'Chị Tư, **trả nè**.', 300, 300, 'sau', 1950)
    bb(c, 'Tiền **của con** mà!', 780, y + 30, 'bao', 2560)
    _ = tay_s


def k16(c, t=None):
    """TR góc 3 · Má cúi xuống gầm quầy lượm 2 vỏ bánh giơ lên; Thanh gục, hồn bay. Huề!"""
    cam(c, 'trua', 2160, 1.35, 1000)
    do_quay(c)
    tay_ = ma(c, 2420, dict(bc='lau_ca', nhin=0.8, tay={1: (-150, 20)}), gio=False)
    nv(c, 'bao', 2780, dict(bc='cui_dau', dau_dy=0.05, nghieng=10))
    h = tay_.get(1)
    if h:
        d3.bich_snack(c, h[0] - 22, h[1] - 30, s=0.5, L=3, rach=True, goc=-10)
        d3.bich_snack(c, h[0] + 26, h[1] - 20, s=0.5, L=3, rach=True, mau=0xFF3FA65A, goc=12)
    ra(c)
    hx, hy = dau('bao', 2780); hu.icon(c, 'hon', hx, hy - 60, 1.6)
    y = bb(c, 'Hai bịch bánh hồi sáng, **hai lăm ngàn**. **Huề!**', 540, 160, 'ma', 2420)
    bb(c, 'Thôi xong…', 780, y + 30, 'bao', 2780)


def k17(c, t=None):
    phang(c, 0xFF1E2A40)
    c.drawPath(poly([(470, 0), (610, 0), (900, 1500), (180, 1500)]), to(0x40FFE9A0))
    d3.ong_tre(c, 540, 1480, h=900, L=8, giay=True)
    d3.tien_to(c, 560, 470, 50000, s=1.6, L=6, goc=80)
    tay(c, 600, 330, 80, -1, ao=0xFFC0566E, goc_ao=(1, -0.5))
    hu.tuong_thanh(c, 'LỐC CỐC', 820, 820, 70, goc=10, col=0xFFFFE9A0)
    hu.icon(c, 'tim', 300, 700, 1.4)


def k18(c, t=None):
    hu.end_card(c, t)


KHUNG = [
    (k01, '1 · C · Hook cửa sắt', 'RẸT RẸT · 6 GIỜ SÁNG / CẤM BÁN THIẾU'),
    (k01b, '1b · C · Nhá trước', 'Túi quần trống, ruồi bay · …VẬY MÀ:'),
    (k02, '2 · TR góc 3 · Má dặn', 'Má chỉ mặt Thanh cạnh quầy · trời hồng sớm'),
    (k03, '3 · T góc 2 · Quẹt tiền mẫu', 'Má quẹt tiền lên kệ · đi ra cửa · cam lia theo'),
    (k04, '4 · TR→C · Ống tre', 'Thanh lắc ống MUA BANH · cam đẩy vào'),
    (k05, '5 · T góc 1 · Chú Sáu vô', 'Dựng xe ngoài, bước qua cửa vô lối đi · cam theo'),
    (k06, '6 · T góc 2→3 · Khui nước', 'Gỡ dây cà phê, lấy nước tủ mát, uống · "hai lăm ngàn"'),
    (k07, '7 · C · Túi trống', 'Móc túi → trống trơn, ruồi, ?'),
    (k08, '8 · TR · Quên bóp', 'Gãi đầu cười trừ · Thanh "!"'),
    (k09, '9 · TR · Chắn sổ', 'Thanh chắn trước quầy che sổ · "Uống rồi…"'),
    (k10, '10 · C · Moi ống tre', 'POV · que tre rút 4 tờ cuộn · nhạc hồi hộp'),
    (k11, '11 · T góc 2 · Đắt hàng!', 'Thanh quẹt tiền lên kệ y chang Má · cam theo Thanh'),
    (k12, '12 · C · Sổ nợ', '"Chú Sáu nợ THANH 25 ngàn"'),
    (k13, '13 · TR góc 2 · Lén ăn bánh', 'Gỡ 2 bịch trên thanh treo · ỌT ỌT · RỘT RỘT'),
    (k14, '14 · T góc 1 · 12 giờ trưa', 'Má vô cửa, cam lia theo Má sang quầy'),
    (k14b, '14b · C · Hộp thiếc', 'Tiền cuộn tròn · "Trời đất quỷ thần ơi!"'),
    (k14c, '14c · C · Má liếc', 'Thanh treo hở 2 móc + vụn bánh dính mép'),
    (k15, '15 · T góc 2→3 · Má nhận trước', 'Chú Sáu trả · Thanh chồm · RỤP!'),
    (k16, '16 · TR góc 3 · Huề!', 'Má giơ 2 vỏ bánh từ gầm quầy · Thanh hồn bay'),
    (k17, '17 · C · Đêm', 'Tay Má nhét 50 ngàn vô ống tre · tim'),
    (k18, '18 · End card', 'GIA ĐÌNH MIỀN TÂY · ĐĂNG KÝ'),
]


def main():
    od = os.path.join(DIR, 'khung-tap03'); os.makedirs(od, exist_ok=True)
    s = skia.Surface(W, H); anh = []
    for i, (fn, *_r) in enumerate(KHUNG):
        c = s.getCanvas(); c.clear(0xFFFFFFFF); c.save(); fn(c); c.restore()
        im = s.makeImageSnapshot(); im.save(os.path.join(od, f'k{i + 1:02d}.png'), skia.kPNG); anh.append(im)
    tw, th, cap, cot = 300, 533, 90, 7
    hang = (len(anh) + cot - 1) // cot
    SW, SH = 40 + cot * (tw + 26), 130 + hang * (th + cap + 26)
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    c.drawString('Tập 03 – Bán mở hàng  (storyboard bản 2: trong tiệm, cam theo người)', 40, 80, skia.Font(FB, 40), to(0xFF3B2A22))
    c.drawString('mũi tên cam = người đi · mũi tên xanh = máy lia theo', SW - 760, 80, skia.Font(skia.Typeface('Segoe UI'), 26), to(0xFF2E86DE))
    fn_ = skia.Font(FB, 21); fr = skia.Font(skia.Typeface('Segoe UI'), 19)
    for i, im in enumerate(anh):
        x = 40 + (i % cot) * (tw + 26); y = 115 + (i // cot) * (th + cap + 26)
        r = skia.Rect.MakeXYWH(x, y, tw, th)
        c.drawImageRect(im, r, LOC); c.drawRect(r, net(4))
        _, mo_ta, ghi = KHUNG[i]
        c.drawString(mo_ta, x, y + th + 30, fn_, to(0xFFC0392B))
        dong, cur = [], ''
        for tu in ghi.split():
            if fr.measureText(cur + ' ' + tu) > tw and cur:
                dong.append(cur); cur = tu
            else:
                cur = (cur + ' ' + tu).strip()
        dong.append(cur)
        for j, d in enumerate(dong[:2]):
            c.drawString(d, x, y + th + 56 + j * 24, fr, to(0xFF6B5E52))
    out = os.path.join(DIR, 'storyboard-tap03.png')
    t.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
