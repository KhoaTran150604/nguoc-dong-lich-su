"""THỬ 4 KIỂU ĐI (thay "đi ngang như cua"):  python thu_di.py → ra/thu-4-kieu-di.mp4 + .png
  1. ¾        người xoay 35° về hướng đi
  2. Nghiêng  profile hẳn
  3. Chéo     đi về phía máy, mặt chính diện (không cần vẽ thêm)
  4. Cắt cảnh né cảnh đi: lấy đà → cắt cận nửa người → cắt về toàn cảnh đã tới nơi
Mọi kiểu: tay vung NGƯỢC chân, chân chạm đất đứng yên (không trượt), thân nhấp nhô.
"""
import math
import os
import subprocess
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import skia  # noqa: E402
import phim_truong as P  # noqa: E402
import dong_tac as DT  # noqa: E402
import rig  # noqa: E402
import xoay  # noqa: E402
from nhan_vat import NV, ve_nv, to, net, oval  # noqa: E402
from dung import PIX, LOC, chu  # noqa: E402

W, H, FPS = 1080, 1920, 24
CW, CH = 540, 960
RA = os.path.join(DIR, 'ra')
MA = 'bao'
T_ = NV[MA]['T'] * rig.SCALE
CHAN = T_ * NV[MA]['chan']
CHU_KY = 0.84                      # 2 bước / 0,84s


def quang(t, dur, ta=0.45):
    """tăng tốc – đều – giảm tốc: trả (0..1 quãng, 0..1 tốc độ)."""
    t = max(0.0, min(dur, t)); vmax = 1.0 / (dur - ta)
    if t < ta:
        return 0.5 * vmax * t * t / ta, t / ta
    if t < dur - ta:
        return vmax * (ta / 2 + t - ta), 1.0
    return 1 - 0.5 * vmax * (dur - t) ** 2 / ta, (dur - t) / ta


def bong(c, X, G, k=1.0):
    c.drawPath(oval(X, G + 4, T_ * 0.21 * k, T_ * 0.21 * 0.18 * k), to(0x302A1A10))


def nen(c, pt, cx, cy, z):
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), pt['W'] - w); y0 = min(max(cy - h / 2, 0), pt['H'] - h)
    c.drawImageRect(pt['nen'], skia.Rect.MakeXYWH(x0, y0, w, h), skia.Rect.MakeWH(CW, CH), LOC)
    c.save(); c.scale(CW / w, CH / h); c.translate(-x0, -y0)


# =================================================================== 1–2: đi ngang ¾ / nghiêng (máy lia theo)
def ngang(goc):
    fx = xoay.CAU_HINH[goc]['fx']
    sai = CHAN * 0.55 * fx                       # sải (px sàn) – chân trụ lùi đúng bằng thân tiến → không trượt
    vmax = 2 * sai / CHU_KY
    x0, x1, G = 1750, 2450, 1600
    dur = (x1 - x0) / vmax + 0.45
    het = dur + 0.9

    def ve(c, pt, t):
        k, v = quang(t, dur)
        X = x0 + (x1 - x0) * k
        # pha bước theo quãng đã đi (đứng thì pha dừng)
        dist = (x1 - x0) * k
        pha = dist / (2 * sai)
        nen(c, pt, X + 50, 1440, 2.0)
        bong(c, X, G)
        p = DT.dung_tho(dict(x=X, g=G), t)
        xoay.ve_xoay(c, MA, X, G, 1, goc, pha, v, tt=dict(nghieng=p['nghieng'] * (1 - v), chop=p['chop']))
        c.restore()
    return het, ve


# =================================================================== 3: đi chéo về phía máy – chính diện
def cheo():
    a, b = (2020, 1420), (2330, 1790)
    L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
    sai = 52.0
    vmax = 2 * sai / CHU_KY
    dur = L_ / vmax + 0.45
    het = dur + 0.9

    def ve(c, pt, t):
        k, v = quang(t, dur)
        X, G = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        sc = rig.SCALE * (1 + (G - 1500) * 0.0005)        # lại gần máy thì to dần
        pha = L_ * k / (2 * sai)
        nen(c, pt, 2190, 1470, 1.55)
        bong(c, X, G, sc / rig.SCALE)
        cd, tay, keo = {}, {}, {}
        for s in (-1, 1):
            d, nh, _ = xoay.buoc(pha + (0 if s == 1 else 0.5), sai * v, CHAN * 0.10 * v)
            cd[s] = (d * ux * 0.5, d * uy + nh)
            f = -math.cos(2 * math.pi * (pha - 0.06)) * (1 if s == 1 else -1) * v   # >0: tay vung ra trước
            keo[s] = 1 - 0.20 * max(f, 0) - 0.06 * max(-f, 0)                     # vung trước/sau: tay ngắn lại (phối cảnh)
            tay[s] = (7 + 5 * max(-f, 0), 4 - 30 * max(f, 0))                      # ra trước: cẳng tay gập vô bụng
        ph = 2 * math.pi * pha
        p = DT.dung_tho(dict(x=X, g=G), t)
        ve_nv(c, MA, X, G, scale=sc, L=rig.L,
              tt=dict(cam_dt=False, tay_kieu='buong', chan_dat=cd, tay=tay, tay_keo=keo,
                      nhun=(-0.010 * abs(math.sin(ph)) + 0.004) * v + (p['nhun'] if v < 0.05 else 0),
                      nghieng=2.0 * math.sin(ph) * v + p['nghieng'] * (1 - v), chop=p['chop'], nhin=0.25))
        c.restore()
    return het, ve


# =================================================================== 4: cắt cảnh
def cat_canh():
    A, B_, G = 1950, 2560, 1600
    t1, t2, het = 1.3, 2.7, 4.2
    sai = CHAN * 0.55 * 0.88; vmax = 2 * sai / CHU_KY

    def ve(c, pt, t):
        if t < t1:                                  # toàn: đứng → liếc phải → nhún lấy đà
            nen(c, pt, A + 120, 1440, 1.6)
            bong(c, A, G)
            nh = 0.022 * DT.muot((t - 0.75) / 0.4) if t > 0.75 else 0.0
            p = DT.dung_tho(dict(x=A, g=G, nhun=nh, nhin=0.9 if t > 0.35 else -0.15,
                                 dau_dx=0.008 if t > 0.35 else 0.0, bc='thuong'), t)
            rig.ve(c, MA, p, bong=False)
            c.restore(); return 'TOÀN'
        if t < t2:                                  # cận nửa người, máy lia theo, đi chậm lại rồi dừng
            u = t - t1
            dur = 1.15
            k, v = quang(u + 0.6, dur + 0.6)            # vào hình khi đã đang đi
            dist = vmax * 1.3 * k
            X = B_ - 260 + dist
            nen(c, pt, min(X + 40, B_ + 30), 1140, 3.0)
            xoay.ve_xoay(c, MA, X, G, 1, '34', dist / (2 * sai), v, an_chan=True,
                         tt=dict(chop=0, nghieng=0))
            c.restore(); return 'CẬN'
        nen(c, pt, B_ - 60, 1440, 1.6)                # toàn: đã tới nơi, quay ra máy
        bong(c, B_, G)
        p = DT.dung_tho(dict(x=B_, g=G, bc='vui', nhun=-0.012 * math.exp(-(t - t2) * 6) * math.sin((t - t2) * 18)), t)
        rig.ve(c, MA, p, bong=False)
        c.restore(); return 'TOÀN'
    return het, ve


O = [('1. Đi ¾', ngang('34')), ('2. Đi nghiêng', ngang('ng')), ('3. Đi chéo về máy', cheo()), ('4. Cắt cảnh', cat_canh())]


def khung(c, pt, o, T, lap=True):
    for i, (ten, (het, ve)) in enumerate(O):
        t = T % (het + 0.4) if lap else T
        o.getCanvas().clear(0xFFFFFFFF)
        nhan = ve(o.getCanvas(), pt, min(t, het))
        x, y = (i % 2) * CW, (i // 2) * CH
        c.drawImage(o.makeImageSnapshot(), x, y)
        c.drawRect(skia.Rect.MakeXYWH(x, y, CW, 64), to(0xCCFFFFFF))
        chu(c, ten + (f'  · {nhan}' if nhan else ''), x + 20, y + 44, 34, 0xFF222222)
        c.drawRect(skia.Rect.MakeXYWH(x, y, CW, CH), net(3, 0xFF888888))


def main():
    os.makedirs(RA, exist_ok=True)
    pt = P.nap()
    s = skia.Surface(W, H); c = s.getCanvas(); o = skia.Surface(CW, CH)
    if '--png' not in sys.argv:
        out = os.path.join(RA, 'thu-4-kieu-di.mp4')
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', PIX, '-s', f'{W}x{H}',
                               '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out],
                              stdin=subprocess.PIPE)
        for i in range(int(10 * FPS)):
            c.clear(0xFFFFFFFF); khung(c, pt, o, i / FPS)
            ff.stdin.write(s.makeImageSnapshot().tobytes())
        ff.stdin.close(); ff.wait(); print('ok', out)
    # khung tĩnh: mỗi kiểu 6 khung
    fw, fh = 240, 427
    o2 = skia.Surface(fw * 6 + 70, (fh + 60) * 4 + 20); c2 = o2.getCanvas(); c2.clear(0xFFFFFFFF)
    for r, (ten, (het, ve)) in enumerate(O):
        chu(c2, ten, 10, 38 + r * (fh + 60), 30)
        for j in range(6):
            t = het * (0.15 + 0.7 * j / 5) if r < 3 else [0.3, 1.0, 1.5, 2.0, 2.6, 3.4][j]
            o.getCanvas().clear(0xFFFFFFFF); ve(o.getCanvas(), pt, t)
            c2.drawImageRect(o.makeImageSnapshot(), skia.Rect.MakeXYWH(10 + j * (fw + 10), 50 + r * (fh + 60), fw, fh), LOC)
    o2.makeImageSnapshot().save(os.path.join(RA, 'thu-4-kieu-di.png'), skia.kPNG)
    print('ok png')


if __name__ == '__main__':
    main()
