"""Clip thử chuyển động 8s (9:16): Bảo vừa đi vừa coi điện thoại → đụng Má → bị la → gãi đầu cười gượng.
    python thu_chuyen_dong.py   → thu-chuyen-dong.mp4 (+ thu-chuyen-dong-khung.png: 6 khung trích)
"""
import math, os, subprocess, sys
import skia

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', 'nhan-vat'))
from nhan_vat import ve_nv, to, net  # noqa: E402

W, H, FPS, DUR = 1080, 1920, 24, 8.0
G = 1640                      # mặt đất
SC = 1.45


def muot(x):                  # smoothstep 0..1
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def doan_t(t, a, b):          # tiến độ 0..1 trong khoảng [a, b]
    return muot((t - a) / (b - a))


def tron(a, b, k):
    return a + (b - a) * k


def chop_mat(t, lech=0.0):    # chớp mắt ~ mỗi 2,6s, nhắm 0,1s
    return 1 if ((t + lech) % 2.6) < 0.10 else 0


def nep_mieng(t, toc=11.0):   # nhép miệng giả lời thoại
    v = abs(math.sin(t * toc)) * (0.55 + 0.45 * abs(math.sin(t * 3.7)))
    return v


def nen(c):
    c.clear(0xFFF3E2C2)
    c.drawRect(skia.Rect.MakeLTRB(0, G - 90, W, H), to(0xFFD8B98C))           # nền gạch
    for k in range(-2, 12):
        x = k * 150
        c.drawLine(x, G - 90, x - 220, H, net(3, 0xFFC9A877))
    c.drawLine(0, G - 90, W, G - 90, net(4, 0xFFB9966A))
    # cửa sổ + lịch treo tường (nền phẳng, đơn giản)
    c.drawRect(skia.Rect.MakeXYWH(640, 380, 300, 260), to(0xFFBFE3EC))
    c.drawRect(skia.Rect.MakeXYWH(640, 380, 300, 260), net(10, 0xFF8A5A34))
    c.drawLine(790, 380, 790, 640, net(8, 0xFF8A5A34))
    c.drawRect(skia.Rect.MakeXYWH(140, 420, 170, 220), to(0xFFFFFBF2))
    c.drawRect(skia.Rect.MakeXYWH(140, 420, 170, 60), to(0xFFC0463E))
    c.drawRect(skia.Rect.MakeXYWH(140, 420, 170, 220), net(5, 0xFF3B2A22))


def khung(c, t):
    nen(c)
    # ------------------------------------------------ MÁ (đứng sẵn bên phải)
    ma = dict(chop=chop_mat(t, 0.7), bc='thuong', nghieng=0)
    if t < 2.6:
        ma.update(bc='lau_ca', nghieng=-4 * math.sin(t * 1.5))
    elif t < 5.6:                                  # la
        k = doan_t(t, 2.6, 2.9)
        ma.update(bc='gian', mo=nep_mieng(t), nghieng=6 * math.sin(t * 9) * k,
                  nhun=-0.006 * abs(math.sin(t * 9)),
                  tay={-1: (tron(20, 38, k) if k < 1 else 38 + 4 * math.sin(t * 9), tron(10, 95, k))})
    else:                                          # nhếch mép đắc thắng
        k = doan_t(t, 5.6, 6.0)
        ma.update(bc='lau_ca', nghieng=tron(0, -9, k), mo=None)
    ve_nv(c, 'ma', 820, G, scale=SC, tt=ma)

    # ------------------------------------------------ BẢO
    x_dung = 290
    if t < 2.5:                                    # đi vào, mắt dán điện thoại
        x = tron(-180, x_dung, t / 2.5)
        p = t * 2 * math.pi * 2.0                  # 2 bước / giây
        bao = dict(bc='vui', nhin=0.3, chop=chop_mat(t),
                   chan={-1: max(0, math.sin(p)), 1: max(0, -math.sin(p))},
                   nhun=-0.014 * abs(math.sin(p)),
                   nghieng=3 * math.sin(p),
                   tay={-1: (10 + 16 * math.sin(p), 8)})
    elif t < 3.0:                                  # khựng lại, ngạc nhiên, ngửa người
        x = x_dung
        k = doan_t(t, 2.5, 2.65)
        bao = dict(bc='ngac_nhien', nghieng=tron(0, -8, k), nhun=tron(0, -0.02, k), dau_dy=-0.01 * k,
                   tay={-1: (tron(10, 24, k), 10)})
    elif t < 5.6:                                  # bị la: sợ, run nhẹ, giấu điện thoại
        x = x_dung + 3 * math.sin(t * 40)
        k = doan_t(t, 3.0, 3.3)
        bao = dict(bc='so', chop=chop_mat(t), nghieng=-8 + 6 * k, nhun=-0.02 + 0.03 * k,
                   tay={-1: (8, 4), 1: (tron(40, 10, k), tron(40, 4, k))}, cam_dt=k < 0.5)
    else:                                          # gãi đầu, cười gượng
        x = x_dung
        k = doan_t(t, 5.6, 6.0)
        gai = 4 * math.sin(t * 22) * k             # tay gãi qua lại
        bao = dict(bc='cuoi_guong', nghieng=tron(2, 9, k), cam_dt=False,
                   tay={-1: (8, 4), 1: (tron(10, 150, k), tron(4, 100, k) + gai)})
    ve_nv(c, 'bao', x, G, scale=SC, tt=bao)


def main():
    out = os.path.join(DIR, 'thu-chuyen-dong.mp4')
    info = skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    surf = skia.Surface.MakeRaster(info)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba',
                           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', out], stdin=subprocess.PIPE)
    trich = []
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        c = surf.getCanvas()
        khung(c, t)
        img = surf.makeImageSnapshot()
        ff.stdin.write(img.tobytes())
        if i in (24, 62, 70, 100, 130, 170):
            trich.append(img)
    ff.stdin.close(); ff.wait()
    # tấm trích 6 khung
    tw, th = W // 3, H // 3
    s2 = skia.Surface(tw * 6, th); c2 = s2.getCanvas()
    for j, im in enumerate(trich):
        c2.drawImageRect(im, skia.Rect.MakeXYWH(j * tw, 0, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear))
        c2.drawLine(j * tw, 0, j * tw, th, net(3, 0xFF3B2A22))
    s2.makeImageSnapshot().save(os.path.join(DIR, 'thu-chuyen-dong-khung.png'), skia.kPNG)
    print(out)


if __name__ == '__main__':
    main()
