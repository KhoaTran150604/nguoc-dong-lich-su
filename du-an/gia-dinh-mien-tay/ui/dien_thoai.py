"""Màn hình điện thoại cho cảnh chèn (insert shot) – cùng phong cách phẳng, viền nâu.

    ve_dien_thoai(c, cx, cy, rong, st, ngon_cai=None)
        st = dict(man='wifi' | 'nhap' | 'sai' | 'ok',
                  chon=chỉ số dòng wifi đang nhấn (None),
                  mk='chuỗi đã gõ', con_tro=True/False, rung=độ lắc ngang (px),
                  phim=ký tự đang bấm trên bàn phím (sáng phím))
        ngon_cai = (x, y) toạ độ đầu ngón cái trên KHUNG LỚN (None = không vẽ tay)

    python dien_thoai.py  → bang-man-hinh.png (4 trạng thái)
"""
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import to, net, oval, NET  # noqa: E402

SW, SH = 600, 1240                 # hệ toạ độ màn hình nội bộ
NEN_MH = 0xFFF7F4EE
XANH = 0xFF2F7FD0
DO = 0xFFD8443A
XAM = 0xFF8A8580
CHU = 0xFF2B2622

WIFI = [('NHA CHU SAU', True, 4), ('SuaXe_SauNho', True, 3), ('Viettel_8F2A', True, 2),
        ('TP-LINK_C3D1', True, 2), ('Tra Sua Co Mai', True, 1), ('HUAWEI-5G-77', True, 1)]


def _f(size, dam=False):
    return skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold() if dam else skia.FontStyle.Normal()), size)


def _chu(c, s, x, y, size, col=CHU, dam=False, giua=False):
    f = _f(size, dam)
    if giua:
        x -= f.measureText(s) / 2
    c.drawString(s, x, y, f, to(col))
    return f.measureText(s)


def _song_wifi(c, x, y, muc, col=CHU, r=34):
    """biểu tượng wifi: 3 cung + chấm, muc 0..4 (cung tô đậm theo mức)."""
    for i in range(3):
        rr = r * (i + 1) / 3
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - rr, y - rr, x + rr, y + rr), 225, 90)
        c.drawPath(p, net(5, col if muc > i + 1 else 0xFFCFCAC2))
    c.drawCircle(x, y - 2, 5, to(col if muc > 0 else 0xFFCFCAC2))


def _khoa(c, x, y, s=1.0, col=XAM):
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - 7 * s, y - 20 * s, x + 7 * s, y - 4 * s), 180, 180)
    c.drawPath(p, net(3.5 * s, col))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 10 * s, y - 11 * s, 20 * s, 15 * s), 3, 3, to(col))


def _thanh_trang_thai(c):
    _chu(c, '10:47', 36, 52, 30, dam=True)
    # 4G 0 vạch (cột trống) – nỗi đau của Bảo
    x0 = SW - 230
    for i in range(4):
        h = 10 + i * 7
        c.drawRect(skia.Rect.MakeXYWH(x0 + i * 13, 50 - h, 9, h), net(2.5, 0xFFB9B3AA))
    _chu(c, '4G', x0 + 58, 50, 24, 0xFFB9B3AA, dam=True)
    c.drawLine(x0 - 4, 22, x0 + 90, 52, net(3.5, DO))                    # gạch chéo: mất sóng
    # pin 12% đỏ
    bx = SW - 105
    c.drawRoundRect(skia.Rect.MakeXYWH(bx, 28, 56, 26), 6, 6, net(3, CHU))
    c.drawRect(skia.Rect.MakeXYWH(bx + 58, 35, 5, 12), to(CHU))
    c.drawRect(skia.Rect.MakeXYWH(bx + 4, 32, 8, 18), to(DO))
    _chu(c, '12%', bx - 2, 82, 20, DO, dam=True)


def _danh_sach(c, st, da_ket_noi=False):
    _chu(c, '‹', 30, 150, 56, CHU)
    _chu(c, 'Wi-Fi', 80, 148, 46, dam=True)
    c.drawRoundRect(skia.Rect.MakeXYWH(SW - 120, 112, 84, 46), 23, 23, to(XANH))
    c.drawCircle(SW - 59, 135, 18, to(0xFFFFFFFF))
    y = 200
    if da_ket_noi:
        c.drawRoundRect(skia.Rect.MakeXYWH(24, y, SW - 48, 120), 22, 22, to(0xFFE3F0FB))
        _song_wifi(c, 74, y + 78, 4, XANH)
        _chu(c, 'NHA CHU SAU', 120, y + 58, 34, XANH, dam=True)
        _chu(c, 'Đã kết nối', 120, y + 96, 26, XANH)
        c.drawPath(_dau_tick(SW - 80, y + 62, 1.0), net(8, XANH))
        y += 150
        ds = WIFI[1:]
    else:
        _chu(c, 'MẠNG KHẢ DỤNG', 40, y + 30, 22, XAM, dam=True)
        y += 50
        ds = WIFI
    for i, (ten, khoa, muc) in enumerate(ds):
        r = skia.Rect.MakeXYWH(24, y, SW - 48, 104)
        if st.get('chon') == i and not da_ket_noi:
            c.drawRoundRect(r, 18, 18, to(0xFFE6E0D6))
        _song_wifi(c, 74, y + 70, muc)
        _chu(c, ten, 120, y + 64, 32, dam=(i == 0 and not da_ket_noi))
        if khoa:
            _khoa(c, SW - 70, y + 62)
        c.drawLine(120, y + 103, SW - 30, y + 103, net(1.5, 0xFFE2DCD2))
        y += 104


def _dau_tick(x, y, s):
    p = skia.Path(); p.moveTo(x - 22 * s, y); p.lineTo(x - 6 * s, y + 16 * s); p.lineTo(x + 24 * s, y - 18 * s)
    return p


BAN_PHIM = ['1234567890', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm']


def _ban_phim(c, phim=None):
    y0 = SH - 500
    c.drawRect(skia.Rect.MakeXYWH(0, y0, SW, 500), to(0xFFDCD6CC))
    kw, kh = (SW - 22) / 10, 80
    for r, hang in enumerate(BAN_PHIM):
        lech = (10 - len(hang)) * kw / 2
        for j, ch in enumerate(hang):
            x = 11 + lech + j * kw
            y = y0 + 14 + r * (kh + 12)
            rect = skia.Rect.MakeXYWH(x + 3, y, kw - 6, kh)
            sang = phim is not None and ch == phim
            c.drawRoundRect(rect, 10, 10, to(0xFFB9DAF5 if sang else 0xFFFFFFFF))
            c.drawRoundRect(rect, 10, 10, net(1.5, 0xFFC2BAAE))
            _chu(c, ch, x + kw / 2, y + 52, 34, giua=True)
    # hàng số + space + enter
    y = y0 + 14 + 4 * (kh + 12)
    for x, w, s, col in [(14, 110, '123', 0xFFC9C1B4), (134, SW - 300, 'dấu cách', 0xFFFFFFFF), (SW - 156, 142, 'Xong', XANH)]:
        rect = skia.Rect.MakeXYWH(x, y, w, kh)
        sang = phim == ' ' and s == 'dấu cách'
        c.drawRoundRect(rect, 10, 10, to(0xFFB9DAF5 if sang else col))
        _chu(c, s, x + w / 2, y + 52, 28, 0xFFFFFFFF if col == XANH else CHU, dam=(col == XANH), giua=True)


def _hop_mat_khau(c, st, sai=False):
    _danh_sach(c, {})
    c.drawRect(skia.Rect.MakeXYWH(0, 0, SW, SH), to(0x88302A26))          # nền tối phía sau hộp thoại
    dx = st.get('rung', 0)
    hx, hy, hw, hh = 34 + dx, 200, SW - 68, 400
    c.drawRoundRect(skia.Rect.MakeXYWH(hx, hy, hw, hh), 30, 30, to(0xFFFFFFFF))
    c.drawRoundRect(skia.Rect.MakeXYWH(hx, hy, hw, hh), 30, 30, net(3, NET))
    _chu(c, 'NHA CHU SAU', hx + hw / 2, hy + 70, 38, dam=True, giua=True)
    _chu(c, 'Mật khẩu', hx + 36, hy + 130, 24, XAM)
    o = skia.Rect.MakeXYWH(hx + 30, hy + 146, hw - 60, 84)
    c.drawRoundRect(o, 14, 14, to(0xFFFDECEA if sai else 0xFFF4F1EC))
    c.drawRoundRect(o, 14, 14, net(4, DO if sai else XANH))
    mk = st.get('mk', '')
    rong = _chu(c, mk, o.left() + 22, o.top() + 56, 38, CHU)
    if st.get('con_tro', True) and not sai:
        cx = o.left() + 26 + rong
        c.drawLine(cx, o.top() + 18, cx, o.bottom() - 18, net(4, XANH))
    if sai:
        c.drawCircle(hx + 52, hy + 262, 16, to(DO)); _chu(c, '!', hx + 52, hy + 273, 26, 0xFFFFFFFF, dam=True, giua=True)
        _chu(c, 'Sai mật khẩu', hx + 80, hy + 272, 28, DO, dam=True)
    else:
        c.drawRoundRect(skia.Rect.MakeXYWH(hx + 36, hy + 252, 26, 26), 6, 6, net(3, XAM))
        _chu(c, 'Hiện mật khẩu', hx + 76, hy + 274, 26, XAM)
    for x, s, col in [(hx + hw * 0.27, 'Hủy', XAM), (hx + hw * 0.73, 'Kết nối', XANH)]:
        _chu(c, s, x, hy + 360, 32, col, dam=True, giua=True)
    c.drawLine(hx, hy + 310, hx + hw, hy + 310, net(1.5, 0xFFE2DCD2))
    c.drawLine(hx + hw / 2, hy + 310, hx + hw / 2, hy + hh, net(1.5, 0xFFE2DCD2))
    _ban_phim(c, st.get('phim'))


def _man_hinh(c, st):
    c.drawRect(skia.Rect.MakeXYWH(0, 0, SW, SH), to(NEN_MH))
    man = st.get('man', 'wifi')
    if man == 'wifi':
        _danh_sach(c, st)
    elif man in ('nhap', 'sai'):
        _hop_mat_khau(c, st, sai=(man == 'sai'))
    elif man == 'ok':
        _danh_sach(c, st, da_ket_noi=True)
    _thanh_trang_thai(c)


def ve_dien_thoai(c, cx, cy, rong, st, ngon_cai=None, da=0xFFE9B994):
    """Vẽ điện thoại cầm tay cỡ lớn (cảnh chèn). rong = bề rộng thân máy (px)."""
    k = rong / (SW + 60)
    cao = (SH + 120) * k
    x0, y0 = cx - rong / 2, cy - cao / 2
    # bàn tay đỡ phía sau (4 ngón ló mép phải, lòng bàn tay dưới đáy)
    L = 6
    for i in range(4):
        r = skia.Rect.MakeXYWH(x0 + rong - 30 * k, y0 + cao * (0.42 + i * 0.11), 120 * k, 92 * k)
        c.drawRoundRect(r, 46 * k, 46 * k, to(da)); c.drawRoundRect(r, 46 * k, 46 * k, net(L))
    c.drawPath(oval(cx + rong * 0.12, y0 + cao * 1.02, rong * 0.55, cao * 0.16), to(da))
    c.drawPath(oval(cx + rong * 0.12, y0 + cao * 1.02, rong * 0.55, cao * 0.16), net(L))
    # thân máy
    than = skia.Rect.MakeXYWH(x0, y0, rong, cao)
    c.drawRoundRect(than, 70 * k, 70 * k, to(0xFF2C3440)); c.drawRoundRect(than, 70 * k, 70 * k, net(L))
    c.save()
    c.translate(x0 + 30 * k, y0 + 60 * k); c.scale(k, k)
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(SW, SH), 36, 36), doAntiAlias=True)
    _man_hinh(c, st)
    c.restore()
    c.drawRoundRect(skia.Rect.MakeXYWH(cx - 60 * k, y0 + 22 * k, 120 * k, 22 * k), 11 * k, 11 * k, to(0xFF11161C))
    # ngón cái (ống mềm từ mép trái-dưới tới điểm chạm)
    if ngon_cai:
        tx, ty = ngon_cai
        goc = (x0 - rong * 0.22, y0 + cao * 0.80)
        p = skia.Path(); p.moveTo(*goc); p.quadTo(goc[0] + (tx - goc[0]) * 0.25, ty + (goc[1] - ty) * 0.25, tx, ty)
        w = 78 * k
        c.drawPath(p, net(w + 2 * L, NET, 0)); c.drawPath(p, net(w, da))
        c.drawPath(oval(tx, ty, w * 0.42, w * 0.36), to(0xFFF6D9C2))      # móng tay
        c.drawPath(oval(tx, ty, w * 0.42, w * 0.36), net(L * 0.6))
    return (x0 + 30 * k, y0 + 60 * k, k)       # gốc + hệ số, để quy đổi toạ độ màn hình → khung


def diem(goc, x, y):
    """đổi toạ độ màn hình nội bộ (x, y) ra toạ độ khung lớn."""
    ox, oy, k = goc
    return ox + x * k, oy + y * k


def toa_do_phim(ch):
    """tâm phím ch trên màn hình nội bộ (để ngón cái gõ đúng phím)."""
    y0 = SH - 430; kw, kh = (SW - 22) / 10, 80
    for r, hang in enumerate(BAN_PHIM):
        if ch in hang:
            lech = (10 - len(hang)) * kw / 2
            return 11 + lech + hang.index(ch) * kw + kw / 2, y0 + 14 + r * (kh + 12) + kh / 2
    return SW / 2, y0 + 14 + 4 * (kh + 12) + kh / 2


def toa_do_wifi(i):
    return SW / 2, 250 + i * 104 + 52


def main():
    W, H = 4 * 540, 1100
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFEFE6D6)
    cac = [dict(man='wifi', chon=0), dict(man='nhap', mk='8888888', phim='8'),
           dict(man='sai', mk='88888888'), dict(man='ok')]
    for i, st in enumerate(cac):
        goc = ve_dien_thoai(c, 270 + i * 540, 520, 400, st)
        if i == 0:
            x, y = diem(goc, *toa_do_wifi(0))
            ve_dien_thoai(c, 270, 520, 400, st, ngon_cai=(x + 60, y + 10))
    out = os.path.join(DIR, 'bang-man-hinh.png')
    s.makeImageSnapshot().save(out, skia.kPNG)
    print(out)


if __name__ == '__main__':
    main()
