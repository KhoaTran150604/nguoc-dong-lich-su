"""Bảng biểu cảm cả nhà: 5 nhân vật × 8 biểu cảm (ảnh bán thân).
    python bieu_cam.py  → bang-bieu-cam.png
"""
import os
import skia
from nhan_vat import ve_nv, NV, BIEU_CAM, TEN_BIEU_CAM, chu, net, DIR

THU_TU = ['ngoai', 'ba', 'ma', 'bao', 'ut']
TEN = dict(ngoai='Ngoại', ba='Ba', ma='Má', bao='Bảo', ut='Bé Út')
BC = list(BIEU_CAM)
NGHIENG = dict(thuong=0, vui=-5, gian=4, so=-3, ngac_nhien=-6, buon=6, lau_ca=-8, cuoi_guong=7)


def main():
    CW, CH, LEFT, TOP = 330, 360, 170, 120
    W, H = LEFT + CW * len(BC) + 20, TOP + CH * len(THU_TU) + 20
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(0xFFF6F1E7)
    for j, bc in enumerate(BC):
        chu(c, TEN_BIEU_CAM[bc], LEFT + CW * j + CW / 2, 80, 36)
    for i, ma in enumerate(THU_TU):
        y0 = TOP + CH * i
        chu(c, TEN[ma], LEFT / 2, y0 + CH / 2 + 12, 36)
        sc = 0.92 * 650 / NV[ma]['T'] * (NV[ma]['dau'] / 2.9)
        T = NV[ma]['T'] * sc
        for j, bc in enumerate(BC):
            x0 = LEFT + CW * j
            r = skia.Rect.MakeXYWH(x0 + 8, y0 + 8, CW - 16, CH - 16)
            c.drawRoundRect(r, 24, 24, skia.Paint(Color=0xFFFFFBF2, AntiAlias=True))
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(r, 24, 24), doAntiAlias=True)
            hh = T / NV[ma]['dau']
            G = y0 + 24 + T          # đỉnh đầu cách mép trên ~24px
            ve_nv(c, ma, x0 + CW / 2, G - hh * 0.05, scale=sc,
                  tt=dict(bc=bc, nghieng=NGHIENG[bc], cam_dt=False))
            c.restore()
            c.drawRoundRect(r, 24, 24, net(2, 0xFFD9CFBF))
    out = os.path.join(DIR, 'bang-bieu-cam.png')
    surf.makeImageSnapshot().save(out, skia.kPNG)
    print(out)


if __name__ == '__main__':
    main()
