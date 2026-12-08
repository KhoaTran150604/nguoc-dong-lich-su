"""VIDEO DÀI 16:9 – TITLE/CHUYỂN CẢNH + KHUNG CHIẾU cho bản ghép Short.

DÙNG LẠI NỀN THẬT CỦA PHIM:
  - Backdrop: nen/truoc-tiem-rong.png (2160x1920, toàn cảnh khu phố).
  - Panel Short 9:16 ở giữa: Short thật (1080x1920) – ffmpeg overlay vào giữa nen-tapNN.png.

Bố cục:
  - TITLE/CHUYỂN CẢNH (giữa 2 tập): nền khu phố NHÒE + băng rôn xanh "GIA ĐÌNH MIỀN TÂY",
    gia đình (Thanh/Má/Ba/Ngoại) ĐỨNG TRÊN băng rôn, số tập theo thứ tự phát.
  - KHUNG CHIẾU (khi phát tập): hai bên nền NHÒE, giữa Short sắc nét, số tập góc trái, watermark kênh.

ĐÁNH SỐ: theo thứ tự phát trong video dài (`so`), KHÔNG theo số Short gốc (`tap`).
  Vd 13 bậc thang (tap 4) phát đầu  ->  so = 1  ->  "TẬP 01".

Kênh: Song Tử Kể Chuyện. Style tranh: màu phẳng, viền mảnh. Blur chỉ cho nền.

    python khung_16_9.py --tap 4 --so 1
"""
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
NEN = os.path.join(GOC, 'nen')
sys.path.insert(0, os.path.join(GOC, 'nhan-vat'))
sys.path.insert(0, NEN)
from nhan_vat import to, net, oval, ve_nv    # noqa: E402
from thuoc import k, hcn, chu                 # noqa: E402

W, H = 1920, 1080
PW = round(H * 9 / 16)
PX0 = (W - PW) // 2
PX1 = PX0 + PW
SMP = skia.SamplingOptions(skia.FilterMode.kLinear)

KENH = 'Song Tử Kể Chuyện'
SERIES = 'GIA ĐÌNH MIỀN TÂY'
TAP = {
    2: 'Đôi dép cho Má',
    3: 'Má mà kiếm ra là biết tay Má!',
    4: '13 bậc thang',
    5: 'Mười con khô',
    6: 'Mái tôn dột',
}

XANH_BIEN = 0xFF3C7A47
VANG_NEP = 0xFFEFC94A
MAI_XANH = 0xFF3F72B0
MAI_TRANG = 0xFFF2F2EC
DO = 0xFFC0392B
KEM = 0xFFF6ECD6
NAU = 0xFF5A4433


def load(ten):
    return skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(os.path.join(NEN, ten)))


def ve_backdrop(c, blur=0.0):
    bg = load('truoc-tiem-rong.png')
    sc = W / bg.width()
    c.save(); c.clipRect(skia.Rect.MakeWH(W, H))
    if blur:
        p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
        c.saveLayer(skia.Rect.MakeWH(W, H), p)
    c.scale(sc, sc); c.drawImage(bg, 0, 0, SMP)
    if blur:
        c.restore()
    c.restore()


def chu_bong(c, s, x, y, size, col, do_bong=0xAA000000, giua=True):
    chu(c, s, x + 2, y + 3, size, do_bong, giua=giua)
    chu(c, s, x, y, size, col, giua=giua)


def mai_hien(c, x0, x1, top, h):
    n = 14; bw = (x1 - x0) / n
    for i in range(n):
        col = MAI_XANH if i % 2 == 0 else MAI_TRANG
        c.drawRect(skia.Rect.MakeLTRB(x0 + i * bw, top, x0 + (i + 1) * bw, top + h), to(col))
    c.drawRect(skia.Rect.MakeLTRB(x0, top, x1, top + h), net(3, NAU))
    for i in range(n):
        cx = x0 + (i + 0.5) * bw
        c.drawPath(oval(cx, top + h, bw * 0.5, bw * 0.42), to(MAI_TRANG))
        c.drawPath(oval(cx, top + h, bw * 0.5, bw * 0.42), net(2.5, NAU))


def bien_hieu(c, cx, top, w, h, text, size):
    x = cx - w / 2
    c.drawPath(hcn(x + 10, top + 12, w, h, 10), to(0x33201206))
    k(c, hcn(x, top, w, h, 10), XANH_BIEN, 3.0, 10)
    c.drawRect(skia.Rect.MakeLTRB(x + 16, top + 14, x + w - 16, top + 22), to(VANG_NEP))
    chu(c, text, cx, top + h * 0.5 + size * 0.34, size, 0xFFFFFFFF)


def ve_gia_dinh(c, cx, chan):
    """Gia đình ĐỨNG TRÊN băng rôn (chan = mép trên băng rôn). Trái→phải: Thanh, Má, Ba, Ngoại."""
    nguoi = [('bao', cx - 510, 0.300, 'vui'), ('ma', cx - 175, 0.330, 'vui'),
             ('ba', cx + 175, 0.335, 'vui'), ('ngoai', cx + 500, 0.315, 'thuong')]
    for ma, x, s, bc in nguoi:                       # bóng chân phẳng trên băng rôn
        c.drawPath(oval(x, chan + 6, 70 * s / 0.33, 15 * s / 0.33), to(0x33000000))
    for ma, x, s, bc in nguoi:
        ve_nv(c, ma, x, chan, s, 5.0, {'bc': bc})


def badge_tap(c, so, tap, x, y):
    w, h = 300, 72
    k(c, hcn(x, y, w, h, 14), DO, 3.0, 14)
    k(c, hcn(x + 8, y + 8, w - 16, h - 16, 9), 0xFFD44637, 2.0, 9)
    chu(c, 'TẬP %02d' % so, x + w / 2, y + 48, 40, 0xFFFFFFFF)
    chu_bong(c, TAP[tap], x, y + h + 40, 34, KEM, giua=False)


# ====================================================================== TITLE / CHUYỂN CẢNH
def title_card(tap, so, out):
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(0xFFFFFFFF)
    ve_backdrop(c, blur=20)                          # nền NHÒE để chữ nổi
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), to(0x3A000000))
    cx = W // 2
    BTOP = 372                                       # mép trên băng rôn = chân nhân vật
    ve_gia_dinh(c, cx, BTOP)                          # vẽ gia đình TRƯỚC (đứng sau mép băng rôn)
    bien_hieu(c, cx, BTOP, 1360, 176, SERIES, 100)
    mai_hien(c, cx - 720, cx + 720, BTOP + 176, 50)
    rw, rh = 680, 92
    k(c, hcn(cx - rw / 2, 648, rw, rh, 16), DO, 3.0, 16)
    k(c, hcn(cx - rw / 2 + 10, 658, rw - 20, rh - 20, 10), 0xFFD44637, 2.0, 10)
    chu(c, 'TẬP %02d  —  %s' % (so, TAP[tap]), cx, 708, 42, 0xFFFFFFFF)
    k(c, hcn(cx - 250, 800, 500, 66, 12), XANH_BIEN, 2.5, 12)
    chu(c, KENH, cx, 844, 36, 0xFFFFE9B0)
    surf.makeImageSnapshot().save(out, skia.kPNG)


# ====================================================================== KHUNG CHIẾU (mock tĩnh)
def khung_nen(tap, so, out):
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(0xFFFFFFFF)
    ve_backdrop(c, blur=22)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), to(0x1E000000))
    shop = load('truoc-tiem.png')
    c.drawRect(skia.Rect.MakeLTRB(PX0 - 14, 0, PX0, H), to(0x4D000000))
    c.drawRect(skia.Rect.MakeLTRB(PX1, 0, PX1 + 14, H), to(0x4D000000))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(PX0, 0, PX1, H))
    c.translate(PX0, 0); sc = PW / shop.width(); c.scale(sc, sc)
    c.drawImage(shop, 0, 0, SMP)
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(PX0, 0, PX1, H), net(5, KEM))
    mx = (PX0 + PX1) / 2
    c.drawPath(oval(mx, H * 0.5, 56, 56), to(0x66FFFFFF))
    tam = skia.Path(); tam.moveTo(mx - 16, H * 0.5 - 26); tam.lineTo(mx - 16, H * 0.5 + 26); tam.lineTo(mx + 32, H * 0.5); tam.close()
    c.drawPath(tam, to(0xDDC0392B))
    badge_tap(c, so, tap, 120, 170)
    chu_bong(c, KENH, 60, H - 54, 34, 0xFFFFE9B0, giua=False)
    surf.makeImageSnapshot().save(out, skia.kPNG)


# ====================================================================== NỀN TĨNH cho ghép video thật
def nen_video(tap, so, out):
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(0xFFFFFFFF)
    ve_backdrop(c, blur=22)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), to(0x1E000000))
    c.drawRect(skia.Rect.MakeLTRB(PX0 - 16, 0, PX0, H), to(0x55000000))
    c.drawRect(skia.Rect.MakeLTRB(PX1, 0, PX1 + 16, H), to(0x55000000))
    c.drawRect(skia.Rect.MakeLTRB(PX0 - 5, 0, PX0, H), to(KEM))
    c.drawRect(skia.Rect.MakeLTRB(PX1, 0, PX1 + 5, H), to(KEM))
    badge_tap(c, so, tap, 120, 170)
    chu_bong(c, KENH, 60, H - 54, 34, 0xFFFFE9B0, giua=False)
    surf.makeImageSnapshot().save(out, skia.kPNG)


# ====================================================================== TITLE CHUYỂN TẬP (ảnh Gemini + ruy băng)
def title_noi(so, tap, out, anh='title_card.png'):
    """Title chuyển tập = ảnh Gemini (nen/title_card.png) phủ kín 16:9 + ruy băng 'TẬP 0X — tên' ở trên."""
    g = load(anh)
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(0xFFFFFFFF)
    sc = max(W / g.width(), H / g.height())          # cover
    ox, oy = (W - g.width() * sc) / 2, (H - g.height() * sc) / 2
    c.save(); c.clipRect(skia.Rect.MakeWH(W, H))
    c.translate(ox, oy); c.scale(sc, sc); c.drawImage(g, 0, 0, SMP)
    c.restore()
    rw, rh = 820, 88                                 # ruy băng trên (vùng confetti, không đè nhân vật)
    rx, ry = (W - rw) / 2, 40
    c.drawPath(hcn(rx + 8, ry + 10, rw, rh, 16), to(0x33000000))
    k(c, hcn(rx, ry, rw, rh, 16), DO, 3.0, 16)
    k(c, hcn(rx + 10, ry + 10, rw - 20, rh - 20, 10), 0xFFD44637, 2.0, 10)
    chu(c, 'TẬP %02d  —  %s' % (so, TAP[tap]), W / 2, ry + 60, 42, 0xFFFFFFFF)
    surf.makeImageSnapshot().save(out, skia.kPNG)


if __name__ == '__main__':
    tap, so = 2, None
    if '--tap' in sys.argv:
        tap = int(sys.argv[sys.argv.index('--tap') + 1])
    if '--so' in sys.argv:
        so = int(sys.argv[sys.argv.index('--so') + 1])
    if so is None:
        so = tap
    t = os.path.join(DIR, 'title-tap%02d.png' % tap)
    kn = os.path.join(DIR, 'khung-tap%02d.png' % tap)
    nv = os.path.join(DIR, 'nen-tap%02d.png' % tap)
    tn = os.path.join(DIR, 'title-noi-tap%02d.png' % tap)
    title_card(tap, so, t)
    khung_nen(tap, so, kn)
    nen_video(tap, so, nv)
    title_noi(so, tap, tn)
    print('OK title ->', os.path.basename(t))
    print('OK khung ->', os.path.basename(kn))
    print('OK nen   ->', os.path.basename(nv))
    print('OK noi   ->', os.path.basename(tn))
