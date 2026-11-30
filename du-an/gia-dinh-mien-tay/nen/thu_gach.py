"""Bảng so sánh 6 mẫu gạch: mỗi mẫu = góc 2 phòng khách có người + 1 mảng gạch phẳng 3×3. → docs/mau-gach.png"""
import os
import skia
from PIL import Image, ImageDraw, ImageFont
import phong_khach as pk
import gach
from thuoc import W, H

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'mau-gach.png')
PW, PH, SW = 400, 711, 120
font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 26)
tam = Image.new('RGB', (3 * (PW + 20) + 20, 2 * (PH + SW + 70) + 20), 'white')
d = ImageDraw.Draw(tam)
for n, kieu in enumerate(gach.KIEU):
    pk.san_gach_bong = lambda c, kieu=kieu: gach.san_gach(c, kieu)
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFFFFFFF)
    pk.ve_phong_khach(c, 'trua'); pk.ve_ca_nha(c)
    s.makeImageSnapshot().save('_tam.png', skia.kPNG)
    im = Image.open('_tam.png').convert('RGB').crop((1080, 0, 2160, 1920)).resize((PW, PH))
    # mảng phẳng
    sw = skia.Surface(360, 360); cs = sw.getCanvas()
    for i in range(3):
        for j in range(3):
            cs.save(); cs.translate(i * 120, j * 120); cs.scale(120 / 150, 120 / 150); gach._vien(cs, kieu, i, j, 150); cs.restore()
    sw.makeImageSnapshot().save('_sw.png', skia.kPNG)
    sp = Image.open('_sw.png').convert('RGB').resize((SW, SW))
    x0 = 20 + (n % 3) * (PW + 20); y0 = 20 + (n // 3) * (PH + SW + 70)
    tam.paste(im, (x0, y0)); tam.paste(sp, (x0, y0 + PH + 10))
    d.text((x0 + SW + 14, y0 + PH + 40), gach.TEN[kieu], fill=(40, 30, 25), font=font)
os.remove('_tam.png'); os.remove('_sw.png')
tam.save(OUT)
print('xong', OUT)
