"""Storyboard tập 02 (bản 3, sửa 30/11) – ĐÔI DÉP CHO MÁ: 14 khung 9:16 ghép 1 tấm để duyệt.
    python sb_04.py → khung-04/kNN.png (1080x1920) + storyboard-04.png

Bản 3: bỏ hook, bỏ sổ nợ, kể theo thời gian; con trai tên THANH (sprite 'bao' / 'bao_hs').
Phim trường: phòng khách (góc 1 x0=0, góc 3 x0=2160) – nen/phong-khach(.png|-dem.png).

LUẬT CHUYỂN ĐỘNG – KHỚP NỀN (máy quay nhìn vào tường hông nhà ống):
  - TRÁI khung = phía tiệm, ra đường  → đi học / chạy ra cửa / tiếng người bán ngoài đường: hướng TRÁI.
  - PHẢI góc 3 = cầu thang lên lầu dựa tường sau → lên lầu: đi sang PHẢI rồi leo, chân đặt ĐÚNG mặt bậc.
  - Người đứng ở chân tường (sát cầu thang, gầm thang) ở xa máy hơn → thu nhỏ theo phối cảnh sàn (k_sau).
  - Lan can cầu thang nằm phía ngoài (gần máy) → vẽ lại lan can ĐÈ lên người đang leo.
  - Mũi tên cam trên khung = hướng di chuyển trong cảnh.
Đạo cụ vẽ theo ảnh mẫu: ui/tap02.py (mẫu ở docs/mau-tap02/)."""
import math
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('nhan-vat', 'ui', 'nen'):
    sys.path.insert(0, os.path.join(GOC, d))
from nhan_vat import ve_nv, net, to, oval, poly, But, NV, VI_TRI_TAY  # noqa: E402
from thuoc import G_DUNG, SCALE_TRONG, SCALE_NGOAI, HN, L_NV, bong_chan, VN, LN, LN_NHO, px  # noqa: E402
from phong_khach import bong_bong, lich_bloc, CT_X0, BAC_R  # noqa: E402
import tap02 as dc  # noqa: E402

W, H = 1080, 1920
NGAY = skia.Image.open(os.path.join(GOC, 'nen', 'phong-khach.png'))
DEM = skia.Image.open(os.path.join(GOC, 'nen', 'phong-khach-dem.png'))
TT_SANG = skia.Image.open(os.path.join(GOC, 'nen', 'truoc-tiem.png'))          # trước tiệm (ngoài trời) – nen/truoc_tiem.py
TT_CHIEU = skia.Image.open(os.path.join(GOC, 'nen', 'truoc-tiem-chieu.png'))
U_NGOAI = HN * SCALE_NGOAI / SCALE_TRONG                                         # người lớn ngoài trời ≈ 392 px
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
FB = skia.Typeface('Segoe UI', skia.FontStyle.Bold())
G1, G3 = 0, 2160
Y_TUONG = 1046                     # chân tường sau / chân cầu thang (y_day trong phong_khach)
BAC_C = px('bac_thang')
VP_Y = -900.0                      # điểm tụ sàn (nen/thuoc.py) → đổi cỡ theo độ sâu


def k_sau(G):
    """hệ số thu nhỏ theo phối cảnh sàn: đứng ở G (xa hơn G_DUNG) thì nhỏ hơn."""
    return (G - VP_Y) / (G_DUNG - VP_Y)


def nen(c, img, x0, y0=0, zoom=1.0):
    c.drawImageRect(img, skia.Rect.MakeXYWH(x0, y0, W / zoom, H / zoom), skia.Rect.MakeWH(W, H), LOC)


def nv(c, ma, X, tt=None, G=G_DUNG, s=None, bong=True):
    s = s or SCALE_TRONG * k_sau(min(G, G_DUNG))
    if bong:
        bong_chan(c, X, G, NV[ma]['T'] * s * 0.22)
    ve_nv(c, ma, X, G, scale=s, L=L_NV, tt=tt or {})
    return VI_TRI_TAY[ma]


def _ngat(s, f, rong=900):
    dong, cur = [], ''
    for tu in s.split():
        if cur and f.measureText(cur + ' ' + tu) > rong:
            dong.append(cur); cur = tu
        else:
            cur = (cur + ' ' + tu).strip()
    return dong + [cur]


def bong(c, s, x, y, tail, nhan=None, can='giua'):
    """bong bóng thoại trắng (cùng kiểu phong_khach.bong_bong) nhưng TỰ XUỐNG DÒNG khi câu dài, không tràn mép khung.
    can='giua': x là tâm; 'trai'/'phai': dính mép khung. Trả về đáy bong bóng."""
    f = skia.Font(FB, 40)
    dong = _ngat(s, f)
    w = max(f.measureText(d) for d in dong) + 70
    h = 34 + 54 * len(dong)
    if can == 'trai':
        x = 30
    elif can == 'phai':
        x = W - 30 - w
    else:
        x = max(30, min(W - 30 - w, x - w / 2))
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 26, 26))
    tx = min(max(tail[0], x + 40), x + w - 40) if 0 < tail[0] < W else tail[0]
    t = poly([(tx - 18, y + h - 2), (tx + 18, y + h - 2), tail]) if tail[1] > y + h else poly([(x + 2 if tail[0] <= x else x + w - 2, y + h / 2 - 18), (x + 2 if tail[0] <= x else x + w - 2, y + h / 2 + 18), tail])
    c.drawPath(t, to(0xFFFFFFFF)); c.drawPath(t, net(4, 0xFF3B2A22))
    c.drawPath(p, to(0xFFFFFFFF)); c.drawPath(p, net(4, 0xFF3B2A22))
    for i, d in enumerate(dong):
        cx = x + (w - f.measureText(d)) / 2; yy = y + 64 + i * 54
        if nhan and nhan in d:
            a, b = d.split(nhan, 1)
            for part, col in ((a, 0xFF3B2A22), (nhan, 0xFFD8352B), (b, 0xFF3B2A22)):
                c.drawString(part, cx, yy, f, to(col)); cx += f.measureText(part)
        else:
            c.drawString(d, cx, yy, f, to(0xFF3B2A22))
    return y + h


def thoai(c, s, x, y, tail, nhan=None):
    return bong(c, s, x, y, tail, nhan)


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


def mui_ten(c, pts, col=0xDDF08A24):
    """mũi tên hướng di chuyển (ký hiệu storyboard, không có trong phim)."""
    p = skia.Path(); p.moveTo(*pts[0])
    if len(pts) == 3:
        p.quadTo(*pts[1], *pts[2])
    else:
        p.lineTo(*pts[-1])
    c.drawPath(p, net(14, col))
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    dau = poly([(x2 + math.cos(a) * 30, y2 + math.sin(a) * 30),
                (x2 + math.cos(a + 2.4) * 34, y2 + math.sin(a + 2.4) * 34),
                (x2 + math.cos(a - 2.4) * 34, y2 + math.sin(a - 2.4) * 34)])
    c.drawPath(dau, to(col))


def ngoai_khung(c, s, y, ben=-1, nhan=None):
    """thoại của người KHÔNG có trên hình (cô bánh mì ngoài đường, bên TRÁI): bong bóng sát mép, đuôi chỉ ra ngoài khung."""
    return bong(c, s, 0, y, (-10 if ben < 0 else W + 10, y + 60), nhan, can='trai' if ben < 0 else 'phai')


def tay_vin(c, x0, dem=False):
    """vẽ lại lan can cầu thang (cùng số đo nen/phong_khach.cau_thang) ĐÈ lên người đang leo."""
    n = int((3240 - CT_X0) / BAC_R) + 2
    tv = 300
    for i in range(n):
        x = CT_X0 + i * BAC_R + BAC_R / 2 - x0; y = Y_TUONG - (i + 1) * BAC_C - 12
        c.drawLine(x, y, x, y - tv + 30, net(5 + 2 * LN_NHO, VN)); c.drawLine(x, y, x, y - tv + 30, net(5, 0xFF2F5A4A))
    xa, ya = CT_X0 + 20 - x0, Y_TUONG - BAC_C - tv + 8
    xb, yb = CT_X0 + n * BAC_R + 40 - x0, ya - (n * BAC_R + 20) * BAC_C / BAC_R
    c.drawLine(xa, ya, xb, yb, net(14 + 2 * LN, VN)); c.drawLine(xa, ya, xb, yb, net(14, 0xFF8E5A3A))
    if dem:                                                    # phủ đêm giống nền
        for i in range(n):
            x = CT_X0 + i * BAC_R + BAC_R / 2 - x0; y = Y_TUONG - (i + 1) * BAC_C - 12
            c.drawLine(x, y, x, y - tv + 30, net(5 + 2 * LN_NHO, 0x55203560))
        c.drawLine(xa, ya, xb, yb, net(14 + 2 * LN, 0x55203560))


def bac(i):
    """(x giữa bậc i trong khung góc 3, y mặt bậc i)."""
    return CT_X0 - G3 + i * BAC_R + BAC_R / 2, Y_TUONG - (i + 1) * BAC_C


def ngoai(c, ma, X, tt=None, G=G_DUNG):
    """nhân vật NGOÀI TRỜI (trước tiệm): cỡ SCALE_NGOAI, gần máy hơn (G lớn) thì to hơn chút theo phối cảnh."""
    tt = tt or {}
    s = SCALE_NGOAI * k_sau(G)
    bong_chan(c, X, G, NV[ma]['T'] * s * 0.22)
    ve_nv(c, ma, X, G, scale=s, L=3.5, tt=tt)
    if ma == 'di_nam':
        dc.non_la(c, X + tt.get('dau_dx', 0) * NV[ma]['T'] * s, G, NV[ma]['T'], NV[ma]['dau'], s, L=3.5,
                  nghieng=tt.get('nghieng', 0))
    return VI_TRI_TAY[ma]


def xe(c, x):
    """xe đẩy bánh mì dì Năm (tay đẩy đầu phải). Trả về x chỗ dì Năm đứng (cạnh tay đẩy)."""
    r = dc.xe_banh_mi(c, x, G_DUNG, U_NGOAI)
    return r['tay_day'][0] + 62


THEM_G = 1210                       # mặt bậc thềm trước cửa tiệm (nen/truoc_tiem.THEM + ~30)
HS = dict(tay_kieu='buong')         # Thanh mặc đồng phục ('bao_hs')
NHA = dict(cam_dt=False, tay_kieu='buong')   # Thanh đồ ở nhà ('bao')


# ------------------------------------------------------------- 12 khung
def k01(c):
    """C1 · sáng thứ Hai, cận chân: quai dép Má sút cái phựt; Thanh nhắc mua dép mới."""
    nen(c, NGAY, 250, 1080, zoom=2.6)
    B = But(c, 6)
    for x, dut in ((380, False), (720, True)):
        c.save(); c.translate(0, 2 * 1180); c.scale(1, -1)    # lật dọc: mũi dép về phía máy
        dc.dep_kep(c, x, 1180, 2.3, dut=dut, L=6)
        c.restore()
        B.ong([(x, -40), (x + 6, 500), (x, 1000)], 150, 0xFFA65A4C, hoa=(0xFFF2C9B0, 40, 'hoa'))
        B.khoi(oval(x, 1130, 66, 150), 0xFFE9B994)
        for i in range(5):
            B.khoi(oval(x - 46 + i * 23, 1270 + abs(i - 2) * 7, 12, 15), 0xFFE9B994)
        if not dut:
            q = skia.Path(); q.moveTo(x - 64, 1160); q.quadTo(x, 1230, x + 64, 1160)
            c.drawPath(q, net(36 + 12)); c.drawPath(q, net(36, dc.DO_DEP))
    no(c, 'PHỰT!', 880, 820, 70, goc=10)
    y = thoai(c, 'Má ơi, dép má đứt rồi, má đi mua dép mới đi!', 540, 150, (900, 60), nhan='mua dép mới')
    thoai(c, 'Còn mang được mà, mua chi cho tốn.', 540, y + 40, (420, 420))


def k02(c):
    """C2 · Má đưa 20 ngàn tiền ăn sáng như mọi ngày; Thanh cầm tiền, liếc đôi dép đứt quai."""
    nen(c, NGAY, G1)
    nv(c, 'ma', 400, dict(bc='thuong', mo=0.6, tay_kieu='buong', tay={1: (75, 15)}))
    tay = VI_TRI_TAY['ma']
    dc.tien_20k(c, tay[1][0] + 46, tay[1][1] - 8, 0.55, L=3, goc=-6)
    nv(c, 'bao_hs', 760, dict(HS, bc='thuong', nhin=-0.8, nghieng=-6, dau_dy=0.01, tay={-1: (60, 20)}))
    thoai(c, 'Nè, tiền ăn sáng, ăn cho no nghen.', 540, 150, (400, 640), nhan='tiền ăn sáng')
    thoai(c, 'Dạ con biết rồi má!', 760, 290, (760, 660))
    sfx(c, '(liếc xuống đôi dép đứt quai…)', 560, 1440, 32, 0)
    c.drawPath(oval(372, G_DUNG - 6, 70, 22), net(5, 0xCCC0392B))   # khoanh chỗ dép Má


def k03(c):
    """C3 · cận lịch bloc lật thứ Hai → thứ Năm, bụng réo to dần."""
    nen(c, NGAY, 700, 200, zoom=2.4)
    c.drawRect(skia.Rect.MakeWH(W, H), to(0x22000000))
    for so, thu, gx, gy, g in (('30', 'THỨ HAI', 120, 1450, -25), ('1', 'THỨ BA', 700, 1550, 18), ('2', 'THỨ TƯ', 260, 1700, 34)):
        c.save(); c.rotate(g, gx + 120, gy + 80)
        r = skia.Rect.MakeXYWH(gx, gy, 240, 170); c.drawRect(r, to(0xFFFDFBF4)); c.drawRect(r, net(4))
        f = skia.Font(FB, 80); c.drawString(so, gx + 120 - f.measureText(so) / 2, gy + 140, f, to(0xFF2A2A2E))
        c.restore()
    c.save(); c.translate(540 - 85 * 3, 300); c.scale(3, 3); lich_bloc(c, 0, 0, '3', 'THỨ NĂM'); c.restore()
    for i, (x, y, s) in enumerate(((180, 470, 40), (820, 560, 52), (240, 1270, 66), (840, 1330, 80))):
        sfx(c, 'ọttt…', x, y, s, -8 + i * 6, 0xFFC0392B)


def k04(c):
    """C4a · chiều thứ Năm, TRƯỚC TIỆM: xe bánh mì dì Năm đẩy từ PHẢI đi ngang, dì rao; Má trong tiệm nghe, bước ra cửa vẫy."""
    nen(c, TT_CHIEU, 0)
    xd = xe(c, 420)
    ngoai(c, 'di_nam', xd, dict(bc='vui', mo=0.9, tay={-1: (60, 40)}))
    mui_ten(c, [(560, 1420), (470, 1405), (380, 1420)])
    ngoai(c, 'ma', 170, dict(bc='thuong', mo=0.8, nhin=0.8, tay={1: (150, 20)}))
    y = thoai(c, 'Bánh mì đây! Bánh mì nóng giòn đây!', 700, 140, (xd, 900), nhan='Bánh mì đây!')
    thoai(c, 'Dì Năm ơi, bán con một ổ!', 330, y + 30, (180, 900))


def k04b(c):
    """C4b · Má đứng ở xe mua bánh; dì Năm vừa kẹp bánh vừa hỏi thăm → lộ chuyện. Má khựng."""
    nen(c, TT_CHIEU, 0)
    xd = xe(c, 300)
    ngoai(c, 'di_nam', xd, dict(bc='thuong', mo=0.8, nhin=-0.8, tay={-1: (95, 20)}))
    tay = VI_TRI_TAY['di_nam']
    dc.banh_mi(c, tay[-1][0] - 40, tay[-1][1] - 6, 0.35, L=3, goc=-4)
    ngoai(c, 'ma', 170, dict(bc='ngac_nhien', nhin=0.9, nghieng=6, tay={1: (90, 10)}))
    y = thoai(c, 'Nè con. Ủa, mà cháu Thanh tuần nay sao hổng ghé mua bánh mì vậy con?', 600, 140, (xd, 900),
              nhan='hổng ghé mua bánh mì')
    thoai(c, '…Hả?', 260, y + 30, (180, 900))


def k05(c):
    """C5 · tối thứ Năm, góc 3: bụng Thanh réo; Má la; Thanh gãi đầu nói xạo."""
    nen(c, DEM, G3)
    nv(c, 'bao', 640, dict(NHA, bc='cuoi_guong', tay_kieu='gai_gay', nghieng=-6))
    nv(c, 'ma', 300, dict(bc='gian', mo=0.9, tay_kieu='chong_nanh'))
    sfx(c, 'ọttt…', 760, 1080, 44, -10, 0xFFC0392B)
    y = thoai(c, 'Nguyễn Gia Thanh! Tiền ăn sáng mày đem đi đâu?', 540, 130, (330, 640), nhan='Nguyễn Gia Thanh!')
    y = thoai(c, 'Dạ… dạ con mua đồ chơi…', 700, y + 30, (640, 660))
    thoai(c, 'Lên lầu! Mai hổng có tiền ăn sáng luôn!', 460, y + 30, (330, 640), nhan='hổng có tiền ăn sáng')


def k06(c):
    """C6 · Thanh cúi đầu leo cầu thang (PHẢI) – chân đặt đúng mặt bậc, đứng sau lan can; Má đứng dưới nhìn theo."""
    nen(c, DEM, G3)
    nv(c, 'ma', 280, dict(bc='gian', nhin=0.8, tay_kieu='chong_nanh'))
    i = 2
    xb, yb = bac(i)
    s = SCALE_TRONG * k_sau(Y_TUONG)                            # đứng sát tường sau → nhỏ hơn
    ve_nv(c, 'bao', xb + 10, yb, scale=s, L=L_NV, tt=dict(NHA, bc='cui_dau', dau_dy=0.02, nghieng=8, chan={1: 1.0}))
    tay_vin(c, G3, dem=True)
    x2, y2 = bac(6)
    mui_ten(c, [(xb - 120, yb - 300), (xb - 40, yb - 420), (xb + 90, yb - 480)])
    sfx(c, 'lẹp xẹp… lẹp xẹp…', 760, 1200, 44, -10)
    sfx(c, '(dừng một nhịp…)', 760, 1270, 34, -10)


def k07(c):
    """C7 · sáng thứ Sáu: Thanh (đồng phục) lặng lẽ đi ra cửa (TRÁI), không xin tiền; Út chạy lại kéo áo Má."""
    nen(c, NGAY, G1)
    nv(c, 'bao_hs', 170, dict(HS, bc='cui_dau', nghieng=-6, chan={-1: 0.8}))
    mui_ten(c, [(300, 1400), (170, 1390), (50, 1410)])
    nv(c, 'ma', 600, dict(bc='thuong', nhin=-0.7, tay_kieu='buong'))
    nv(c, 'ut', 830, dict(bc='vui', mo=0.9, nghieng=-8, tay={-1: (120, 30)}))
    y = thoai(c, 'Má ơi, tối nào anh Hai cũng lén chui vô gầm cầu thang á!', 540, 150, (820, 900), nhan='gầm cầu thang')
    thoai(c, '…Má cho em cục kẹo nghen!', 680, y + 30, (820, 900))


def k08(c):
    """C8 · Má khom người ở gầm cầu thang (PHẢI góc 3), lôi bịch ni lông đen giấu sau thùng giấy."""
    nen(c, NGAY, G3)
    G = Y_TUONG + 60                                            # đứng sát gầm thang → nhỏ theo độ sâu
    dc.bich_den(c, 905, Y_TUONG, 0.62, L=3)                    # bịch ló ra một nửa sau thùng
    dc.thung_giay(c, 995, Y_TUONG + 2, 140, 116, L=3, chu='')  # thùng giấy đè lên bịch (che phân nửa)
    nv(c, 'ma', 700, dict(bc='ngac_nhien', nhin=0.9, nghieng=14, dau_dx=0.04, nhun=0.10, tay={1: (85, 0)}), G=G)
    mui_ten(c, [(930, 1170), (850, 1190), (770, 1170)])
    sfx(c, 'sột soạt…', 560, 560, 44, -8)


def k09(c):
    """C9 · chèn cận: trong bịch là đôi dép mới + tờ giấy xé từ tập xếp tư; Má mở tờ giấy, hiện từng dòng. Tắt nhạc ở dòng cuối."""
    nen(c, NGAY, G3)
    c.drawRect(skia.Rect.MakeWH(W, H), to(0xB02A221E))
    dc.bich_den(c, 300, 1440, 1.4, cot=False)                   # né vùng nút YouTube (y > 1460)
    dc.doi_dep_moi(c, 330, 1270, 0.75, L=4)
    x, y, w, h = 300, 260, 600, 760
    c.save(); c.rotate(3, x + w / 2, y + h / 2)
    dc.trang_ke(c, x, y, w, h); dc.nep_gap(c, x, y, w, h); dc.mep_xe(c, x, y, h)
    dc.tap_bao(c, x, y, w, h, hien=4, nen=False)
    c.restore()
    B = But(c, 5)                                               # 2 bàn tay Má cầm 2 mép giấy
    for hx, hy in ((300, 700), (905, 740)):
        B.ban_tay(hx, hy, 42, 0xFFE9B994, 1 if hx < 540 else -1)
    sfx(c, '(tắt nhạc một nhịp ở dòng "0 đồng")', 720, 1130, 32, 0, 0xFFF6EBD2)


def k10(c):
    """C10 · Má ôm đôi dép kẹp đỏ mới (còn mác) trước ngực, mím môi, mắt đỏ hoe; Thanh lồng tiếng."""
    nen(c, NGAY, G3)
    nv(c, 'ma', 540, dict(bc='khoc_nen', nghieng=-4, tay_kieu='om_gau'))
    dc.doi_dep_moi(c, 520, 1060, 0.48, L=3)
    thoai(c, '(Thanh) Má mang đi, hổng sợ đứt quai nữa.', 540, 150, (900, 60))
    sfx(c, '(nhạc nhẹ vào)', 540, 1440, 32, 0)


def k11(c):
    """C11a · sáng thứ Sáu, TRƯỚC TIỆM: xe dì Năm đậu bên trái; Thanh (đồng phục) đi ngang xe sang TRÁI, không mua;
    Má mang dép mới chạy từ cửa ra gọi mua."""
    nen(c, TT_SANG, 0)
    xd = xe(c, 40)
    ngoai(c, 'di_nam', xd, dict(bc='vui', mo=0.8))
    ngoai(c, 'bao_hs', 300, dict(HS, bc='cui_dau', nhin=-0.6, chan={-1: 0.8}), G=G_DUNG + 60)   # đi phía trước xe (gần máy)
    mui_ten(c, [(380, 1480), (290, 1470), (200, 1480)])
    ngoai(c, 'ma', 850, dict(bc='thuong', mo=0.9, tay={-1: (140, 20)}, chan={1: 0.7}))
    mui_ten(c, [(900, 1420), (820, 1405), (740, 1420)])
    y = thoai(c, 'Bánh mì đây, bánh mì đây!', 330, 140, (xd, 900))
    thoai(c, 'Dì Năm, cho con hai ổ!', 760, y + 30, (850, 900))


def k12(c):
    """C11b · Má dúi hai ổ bánh mì cho Thanh ngay trước xe; Thanh ngó chân Má (dép mới), cười."""
    nen(c, TT_SANG, 0)
    xd = xe(c, -120)                                           # xe lùi ra mép trái cho 3 người khỏi che nhau
    ngoai(c, 'di_nam', xd, dict(bc='vui'))
    ngoai(c, 'bao_hs', 610, dict(HS, bc='vui', nhin=0.7, tay={1: (70, 15)}), G=G_DUNG + 60)
    ngoai(c, 'ma', 880, dict(bc='vui', mo=0.7, tay={-1: (80, 10)}), G=G_DUNG + 60)
    tay = VI_TRI_TAY['ma']
    dc.banh_mi(c, tay[-1][0] - 40, tay[-1][1] - 14, 0.32, L=3, goc=6)
    dc.banh_mi(c, tay[-1][0] - 34, tay[-1][1] + 12, 0.32, L=3, goc=-4)
    c.drawPath(oval(880, G_DUNG + 56, 56, 18), net(5, 0xCCC0392B))                      # khoanh: dép mới
    thoai(c, 'Ăn sáng hết hai ổ cho Má, nghe hông!', 540, 140, (880, 900), nhan='hai ổ')


def k13(c):
    """C11c · Thanh chạy đi học sang TRÁI (khuất mép); Út đứng ở cửa ngậm kẹo hỏi; Má quay mặt lau mắt. Giữ 1s."""
    nen(c, TT_SANG, 0)
    xd = xe(c, -120)                                           # xe lùi ra mép trái cho 3 người khỏi che nhau
    ngoai(c, 'di_nam', xd, dict(bc='vui'))
    ngoai(c, 'bao_hs', 20, dict(HS, bc='vui', chan={-1: 1.0}, nghieng=-10), G=G_DUNG + 60)
    mui_ten(c, [(150, 1480), (70, 1470), (0, 1480)])
    ngoai(c, 'ut', 880, dict(bc='ngac_nhien', mo=0.7, nghieng=6), G=THEM_G)
    dc.keo(c, 900, THEM_G - 150, 0.6, L=3)
    ngoai(c, 'ma', 640, dict(bc='khoc_nen', nghieng=10, dau_dx=0.03, tay={-1: (150, 150)}), G=G_DUNG + 60)
    y = thoai(c, 'Sao Má khóc dị?', 820, 140, (880, 1000))
    thoai(c, 'Bụi… bụi vô mắt!', 600, y + 30, (640, 900), nhan='bụi vô mắt')


KHUNG = [
    (k01, 'C1 · Quai dép sút', 'Sáng thứ Hai · PHỰT · Thanh: "mua dép mới đi" · Má: "Còn mang được mà…"'),
    (k02, 'C2 · Tiền ăn sáng', 'Má đưa 20 ngàn như mọi sáng · Thanh liếc đôi dép đứt quai'),
    (k03, 'C3 · Lịch lật 4 ngày', 'Thứ Hai → thứ Năm · bụng réo to dần'),
    (k04, 'C4a · Xe bánh mì', 'Chiều thứ Năm · dì Năm đẩy xe rao ngang tiệm · Má ra cửa gọi mua'),
    (k04b, 'C4b · Dì Năm hỏi thăm', '"Cháu Thanh tuần nay sao hổng ghé mua bánh mì?" · Má: "…Hả?"'),
    (k05, 'C5 · La oan', 'Tối · bụng réo · Thanh gãi đầu nói xạo · Má phạt'),
    (k06, 'C6 · Lặng lẽ lên lầu', 'Leo cầu thang bên phải, sau lan can · tiếng dép, dừng một nhịp'),
    (k07, 'C7 · Út mách', 'Sáng thứ Sáu · Thanh ra cửa bên trái, không xin tiền · Út đòi kẹo'),
    (k08, 'C8 · Gầm cầu thang', 'Má khom, lôi bịch đen sau thùng giấy · sột soạt'),
    (k09, 'C9 · Tờ giấy xếp tư', 'Đôi dép mới + giấy xé từ tập · hiện từng dòng · tắt nhạc ở "0 đồng"'),
    (k10, 'C10 · Đôi dép mới', 'Má ôm dép, mắt đỏ hoe · Thanh lồng tiếng'),
    (k11, 'C11a · Đi ngang xe', 'Thanh đi ngang xe bánh mì, không mua · Má chạy ra: "cho con hai ổ!"'),
    (k12, 'C11b · Hai ổ bánh mì', 'Má dúi 2 ổ cho Thanh · Thanh ngó dép mới, cười'),
    (k13, 'C11c · Bụi vô mắt', 'Thanh chạy đi học · Út: "Sao Má khóc dị?" → hết'),
]


def main():
    od = os.path.join(DIR, 'khung-04'); os.makedirs(od, exist_ok=True)
    s = skia.Surface(W, H); anh = []
    for i, (fn, *_r) in enumerate(KHUNG):
        c = s.getCanvas(); c.clear(0xFFFFFFFF); c.save(); fn(c); c.restore()
        im = s.makeImageSnapshot(); im.save(os.path.join(od, f'k{i + 1:02d}.png'), skia.kPNG); anh.append(im)
    tw, th, cap, cot = 360, 640, 110, 7
    SW, SH = 40 + cot * (tw + 30), 140 + 2 * (th + cap + 30)
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    c.drawString('Tập 02 – Đôi dép cho Má  (storyboard bản 3, 9:16)', 40, 85, skia.Font(FB, 46), to(0xFF3B2A22))
    c.drawString('mũi tên cam = hướng đi · trái = ra tiệm/đường · phải = cầu thang', SW - 1000, 85, skia.Font(skia.Typeface('Segoe UI'), 26), to(0xFFB06A20))
    fn_ = skia.Font(FB, 24); fr = skia.Font(skia.Typeface('Segoe UI'), 22)
    for i, im in enumerate(anh):
        x = 40 + (i % cot) * (tw + 30); y = 130 + (i // cot) * (th + cap + 30)
        r = skia.Rect.MakeXYWH(x, y, tw, th)
        c.drawImageRect(im, r, LOC); c.drawRect(r, net(4))
        _, mo_ta, ghi = KHUNG[i]
        c.drawString(mo_ta, x, y + th + 36, fn_, to(0xFFC0392B))
        dong, cur = [], ''
        for tu in ghi.split():
            if fr.measureText(cur + ' ' + tu) > tw and cur:
                dong.append(cur); cur = tu
            else:
                cur = (cur + ' ' + tu).strip()
        dong.append(cur)
        for j, d in enumerate(dong[:2]):
            c.drawString(d, x, y + th + 66 + j * 28, fr, to(0xFF6B5E52))
    out = os.path.join(DIR, 'storyboard-04.png')
    t.makeImageSnapshot().save(out, skia.kPNG); print(out)


if __name__ == '__main__':
    main()
