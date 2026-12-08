"""Storyboard tập 01 – Mò pass wifi ở đám giỗ: 10 khung 9:16 ghép 1 tấm để duyệt.
    python sb_01.py → khung/kNN.png (1080x1920) + storyboard-01.png
"""
import os
import sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
sys.path.insert(0, os.path.join(GOC, 'nhan-vat'))
sys.path.insert(0, os.path.join(GOC, 'ui'))
from nhan_vat import ve_nv, net, to  # noqa: E402
from dien_thoai import ve_dien_thoai, diem, toa_do_wifi, toa_do_phim  # noqa: E402

W, H = 1080, 1920
SC = 1.45
SAN = skia.Image.open(os.path.join(GOC, 'nen', 'san-rap.png'))
NHA = skia.Image.open(os.path.join(GOC, 'nen', 'ban-tho.png'))
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)


def nen(c, img, x0, y0=0, zoom=1.0):
    src = skia.Rect.MakeXYWH(x0, y0, W / zoom, H / zoom)
    c.drawImageRect(img, src, skia.Rect.MakeWH(W, H), LOC)


def toi(c, a=0x99):
    c.drawRect(skia.Rect.MakeWH(W, H), to((a << 24) | 0x2A221E))


def nhan(c, s, x, y, size=58, col=0xFFFFFBF2, nen_col=0xFFC0392B):
    f = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), size)
    w = f.measureText(s)
    r = skia.Rect.MakeXYWH(x - w / 2 - 28, y - size - 8, w + 56, size + 34)
    c.drawRoundRect(r, 22, 22, to(nen_col)); c.drawRoundRect(r, 22, 22, net(5))
    c.drawString(s, x - w / 2, y + 4, f, to(col))


def dt_chen(c, img, x0, st, cham=None):
    nen(c, img, x0); toi(c)
    goc = ve_dien_thoai(c, W / 2, H / 2 - 40, 760, st)
    if cham:
        ve_dien_thoai(c, W / 2, H / 2 - 40, 760, st, ngon_cai=diem(goc, *cham))


# ------------------------------------------------------------- 10 khung
def k01(c):
    nen(c, SAN, 1080)
    ve_nv(c, 'bao', 540, 1700, SC, tt=dict(bc='ngac_nhien', nghieng=-6, tay={-1: (24, 10)}))
    nhan(c, '4G: MẤT SÓNG · pin 12%', 540, 260)


def k02(c):
    dt_chen(c, SAN, 1080, dict(man='wifi', chon=0), cham=toa_do_wifi(0))


def k03(c):
    dt_chen(c, SAN, 1080, dict(man='sai', mk='88888888', rung=8))
    nhan(c, 'Sai lần 3', 540, 1830, 50)


def k04(c):
    nen(c, NHA, 2160)
    ve_nv(c, 'bao', 640, 1760, SC, tt=dict(bc='lau_ca', nghieng=8, chan={1: 0.4}, tay={-1: (150, 30)}))


def k05(c):
    nen(c, NHA, 1900)
    ve_nv(c, 'bao', 680, 1780, SC, tt=dict(bc='so', nghieng=-10, nhun=-0.02, tay={-1: (20, 10), 1: (40, 30)}, cam_dt=False))
    ve_nv(c, 'ma', 300, 1800, SC, tt=dict(bc='gian', mo=0.8, nghieng=6, tay={1: (82, 0)}))


def k06(c):
    nen(c, SAN, 300)
    ve_nv(c, 'bac_hai', 260, 1720, SC * 0.95, tt=dict(bc='vui', tay={1: (60, 40)}))
    ve_nv(c, 'co_ba', 840, 1740, SC * 0.95, tt=dict(bc='vui', nghieng=-5))
    ve_nv(c, 'bao', 550, 1800, SC, tt=dict(bc='cuoi_guong', nghieng=10, tay={-1: (30, 70), 1: (30, 70)}, cam_dt=False))


def k07(c):
    nen(c, SAN, 1900)
    ve_nv(c, 'bao', 380, 1760, SC, tt=dict(bc='vui', nghieng=10, nhin=0.4))
    ve_nv(c, 'cu', 760, 1780, SC, tt=dict(bc='lau_ca', nghieng=-10, tay={-1: (120, 60)}))
    nhan(c, '1 cái đùi gà 🍗'.replace(' 🍗', ''), 760, 820, 52, nen_col=0xFFE8913A)


def k08(c):
    nen(c, NHA, 1000)
    ve_nv(c, 'bao', 360, 1780, SC, tt=dict(bc='ngac_nhien', nghieng=-8, dau_dy=-0.01, cam_dt=True))
    ve_nv(c, 'ma', 800, 1800, SC, tt=dict(bc='gian', mo=0.9, tay_kieu='chong_nanh', nghieng=-6))


def k09(c):
    nen(c, NHA, 1630, 240, zoom=2.6)          # phóng to di ảnh + bài vị
    toi(c, 0x22)
    nhan(c, 'NGUYỄN VĂN PHÁT', 540, 1720, 66, nen_col=0xFF9E2B25, col=0xFFF0C14B)


def k10(c):
    dt_chen(c, NHA, 1000, dict(man='ok'))
    nhan(c, 'Lần đầu biết tên ông cố.', 540, 1745, 52, nen_col=0xFF2F7FD0)
    nhan(c, 'Nhờ wifi.', 540, 1865, 52, nen_col=0xFF2F7FD0)


KHUNG = [
    (k01, '0–5s', 'Bảo tới đám: 4G mất sóng', '"Trời đất… cứu con."'),
    (k02, '5–10s', 'CHÈN: danh sách wifi', '"Nhà chú Sáu có wifi nè!"'),
    (k03, '10–17s', 'CHÈN: 3 lần sai pass', '"…Thôi xong."'),
    (k04, '17–22s', 'Rón rén lại modem', '"Pass hay dán ở cục này…"'),
    (k05, '22–28s', 'Má nắm cổ áo kéo lại', 'Má: "Chưa chào ai mà kiếm wifi hả mậy!"'),
    (k06, '28–34s', 'Montage chào bà con', '"Dạ con chào bác Hai, cô Ba…"'),
    (k07, '34–41s', 'Thằng Cu ra giá', 'Cu: "Pass là tên ông cố."'),
    (k08, '41–47s', 'Bảo đứng hình', 'Má: "Mày không biết ông cố tên gì hả?!"'),
    (k09, '47–53s', 'CHÈN: bài vị', '"Con xin phép ông cố…"'),
    (k10, '53–60s', 'CHÈN: ĐÃ KẾT NỐI', 'CTA: "Pass wifi nhà bà con bạn là gì?"'),
]


def main():
    os.makedirs(os.path.join(DIR, 'khung'), exist_ok=True)
    s = skia.Surface(W, H)
    anh = []
    for i, (fn, *_r) in enumerate(KHUNG):
        c = s.getCanvas(); c.clear(0xFFFFFFFF)
        fn(c)
        im = s.makeImageSnapshot()
        im.save(os.path.join(DIR, 'khung', f'k{i + 1:02d}.png'), skia.kPNG)
        anh.append(im)
    # tấm tổng: 5 cột x 2 hàng
    tw, th, cap = 360, 640, 170
    cot, hang = 5, 2
    SW, SH = 40 + cot * (tw + 30), 140 + hang * (th + cap + 30)
    t = skia.Surface(SW, SH); c = t.getCanvas(); c.clear(0xFFF6F1E7)
    fb = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 46)
    fn_ = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Bold()), 24)
    fr = skia.Font(skia.Typeface('Segoe UI', skia.FontStyle.Normal()), 22)
    c.drawString('Tập 01 – Mò pass wifi ở đám giỗ  (storyboard ~60s, 9:16)', 40, 85, fb, to(0xFF3B2A22))
    for i, im in enumerate(anh):
        x = 40 + (i % cot) * (tw + 30); y = 130 + (i // cot) * (th + cap + 30)
        r = skia.Rect.MakeXYWH(x, y, tw, th)
        c.drawImageRect(im, r, LOC); c.drawRect(r, net(4))
        _, tg, mo_ta, thoai = KHUNG[i]
        c.drawString(f'{i + 1}. {tg}', x, y + th + 36, fn_, to(0xFFC0392B))
        c.drawString(mo_ta, x, y + th + 70, fn_, to(0xFF3B2A22))
        # thoại xuống dòng theo bề rộng
        dong, cur = [], ''
        for tu in thoai.split():
            if fr.measureText(cur + ' ' + tu) > tw and cur:
                dong.append(cur); cur = tu
            else:
                cur = (cur + ' ' + tu).strip()
        dong.append(cur)
        for j, d in enumerate(dong[:3]):
            c.drawString(d, x, y + th + 104 + j * 28, fr, to(0xFF6B5E52))
    out = os.path.join(DIR, 'storyboard-01.png')
    t.makeImageSnapshot().save(out, skia.kPNG)
    print(out)


if __name__ == '__main__':
    main()
