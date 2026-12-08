# -*- coding: utf-8 -*-
"""Xoá dấu Gemini khỏi ảnh nền: sao ✦ trắng mờ (mọi ảnh) + nhãn "AI" hình viên thuốc (thỉnh thoảng có).

Sao ✦ là lớp TRẮNG TRONG MỜ đè lên ảnh: thấy = nền·(1−α) + 255·α. Nên lấy lại nền thật bằng
TRỪ NGƯỢC: nền = (thấy − 255·α) / (1 − α). Nét vẽ nằm dưới sao (chân ghế, mép gạch) được giữ nguyên.
- Hình sao đo từ 11 nền 2K (2752×1536) ngày 27/11: `logo_gemini_2k.png`, đặt ở góc (SAO_X0, SAO_Y0).
- Độ đậm α khác nhau theo ảnh (0.30–0.53) → đo riêng từng ảnh: lấp vùng sao bằng nội suy Laplace
  (đoán nền trơn), α = trung vị (thấy − đoán)/(255 − đoán) trong lòng sao.
- Viền sao còn sót 1–2px → làm mịn riêng dải viền bằng lọc trung vị.
Nhãn "AI": viên thuốc trắng mờ chữ đen ở dưới phải. Trừ ngược viên thuốc, rồi lấp chữ bằng Laplace.
Ảnh kích thước khác 2K: co giãn mặt nạ theo chiều ngang (giả định Gemini co logo theo ảnh).

  python chuyen-dong/xoa_logo.py            → mọi ảnh N<mã>_… trong ref/landscape → ref/landscape-sach/n<mã>_<tên>.png
  python chuyen-dong/xoa_logo.py --soat     → thêm ảnh soát góc logo trước/sau: ref/landscape-sach/_soat_logo.png
  from xoa_logo import xoa_logo             → xoa_logo(PIL.Image) → ảnh sạch
"""
import os
import re
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.abspath(os.path.join(HERE, '..'))
VAO = os.path.join(DU, 'ref', 'landscape')
RA = os.path.join(DU, 'ref', 'landscape-sach')

W2K, H2K = 2752, 1536
SAO_X0, SAO_Y0 = 2406, 1194                    # góc trên trái ô 180×180 chứa mặt nạ sao (ảnh 2K)
NHAN_AI = (2560, 1380, 2730, 1490)              # ô tìm nhãn "AI" (ảnh 2K)

# Mã nền → tên file (theo nen/bang-nen-o-hien.md)
TEN = {
    '1': 'san_nha', '2': 'giuong_tre', '3': 'san_thung', '4': 'vuon_rau', '5': 'hom_go',
    '6': 'cong_cay_da', '6b': 'phong_khach', '7': 'nha_chong', '8': 'gian_me_de',
    '9': 'cua_hep', '10': 'cua_so_chieu', '11': 'cho_que',
}


def _laplace(g, m, lan=2500):
    """Lấp vùng m bằng nội suy trơn từ viền (Jacobi)."""
    b = g.copy()
    b[m] = g[~m].mean()
    for _ in range(lan):
        n = (np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)) / 4
        b[m] = n[m]
    return b


def _mat_na_sao(w, h):
    B = np.asarray(Image.open(os.path.join(HERE, 'logo_gemini_2k.png'))) > 127
    k = w / W2K
    x0, y0 = int(round(SAO_X0 * k)), int(round(SAO_Y0 * h / H2K))
    if abs(k - 1) > 1e-3:
        n = max(8, int(round(B.shape[0] * k)))
        B = np.asarray(Image.fromarray((B * 255).astype(np.uint8)).resize((n, n), Image.BILINEAR)) > 127
    return B, x0, y0


def _tru_nguoc(p, B, mem=1.0):
    """p: ô ảnh float RGB; B: mặt nạ hình logo. Trả ô đã trừ ngược + α đo được."""
    g = p.mean(2)
    vung = nd.binary_dilation(B, iterations=3)
    long_ = nd.binary_erosion(B, iterations=4)
    doan = _laplace(g, vung)
    a0 = float(np.median(((g - doan) / np.maximum(255 - doan, 20))[long_]))
    if a0 < 0.08:                               # không có logo
        return p, 0.0
    M = (nd.gaussian_filter(B.astype(float), mem) * a0)[..., None]
    q = np.clip((p - 255 * M) / (1 - M), 0, 255)
    vien = nd.binary_dilation(B, iterations=2) & ~nd.binary_erosion(B, iterations=2)
    for c in range(3):
        mf = nd.median_filter(q[..., c], 5)
        q[..., c][vien] = mf[vien]
    return q, a0


def _xoa_sao(a):
    h, w = a.shape[:2]
    B, x0, y0 = _mat_na_sao(w, h)
    s = B.shape[0]
    p = a[y0:y0 + s, x0:x0 + s]
    q, a0 = _tru_nguoc(p, B)
    a[y0:y0 + s, x0:x0 + s] = q
    return a0


def _xoa_nhan_ai(a):
    h, w = a.shape[:2]
    k = w / W2K
    x0, y0, x1, y1 = [int(round(v * k)) for v in NHAN_AI]
    p = a[y0:y1, x0:x1]
    g = p.mean(2)
    nen = np.median(g)
    sang = g > nen + 15
    lab, n = nd.label(sang)
    if n == 0:
        return False
    sz = nd.sum(sang, lab, range(1, n + 1))
    vien = nd.binary_fill_holes(lab == 1 + int(np.argmax(sz)))
    ys, xs = np.nonzero(vien)
    bw, bh = np.ptp(xs) / k, np.ptp(ys) / k
    day = vien.sum() / ((np.ptp(xs) + 1) * (np.ptp(ys) + 1))   # viên thuốc lấp đầy ~80% khung
    chu = vien & (g < nen - 10)                                 # chữ "AI" tối hơn sàn
    if not (60 < bw < 140 and 35 < bh < 90 and day > 0.72 and chu.sum() > 150 * k * k):
        return False
    # Sàn dưới nhãn phẳng, nét chạy ngang → nội suy THEO HÀNG giữa mép trái/phải của nhãn (giữ được nét ngang)
    m = nd.binary_dilation(vien, iterations=int(4 * k) + 2)
    q = p.copy()
    for y in np.nonzero(m.any(1))[0]:
        cot = np.nonzero(m[y])[0]
        l, r = cot[0] - 1, cot[-1] + 1
        if l < 0 or r >= m.shape[1]:
            continue
        t = ((cot - l) / (r - l))[:, None]
        q[y, cot] = p[y, l] * (1 - t) + p[y, r] * t
    a[y0:y1, x0:x1] = q
    return True


def xoa_logo(im):
    a = np.array(im.convert('RGB')).astype(float)
    _xoa_sao(a)
    _xoa_nhan_ai(a)
    return Image.fromarray(a.astype(np.uint8))


def chay(soat=False):
    os.makedirs(RA, exist_ok=True)
    o_soat = []
    for f in sorted(os.listdir(VAO)):
        m = re.match(r'N(\d+b?)_', f)
        if not m or not f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            continue
        ma = m.group(1)
        goc = Image.open(os.path.join(VAO, f)).convert('RGB')
        a = np.array(goc).astype(float)
        a0 = _xoa_sao(a)
        ai = _xoa_nhan_ai(a)
        sach = Image.fromarray(a.astype(np.uint8))
        ten = f'n{ma}_{TEN.get(ma, "nen")}.png'
        sach.save(os.path.join(RA, ten))
        print(f'{ten:28s} {goc.width}x{goc.height}  sao α={a0:.2f}  nhãn AI={"xoá" if ai else "-"}')
        if soat:
            w, h = goc.size
            hop = (int(w * 0.85), int(h * 0.76), w, h)
            o_soat.append(np.hstack([np.asarray(goc.crop(hop)), np.asarray(sach.crop(hop))]))
    if soat and o_soat:
        hang = [np.hstack(o_soat[i:i + 3] + [np.zeros_like(o_soat[0])] * (3 - len(o_soat[i:i + 3])))
                for i in range(0, len(o_soat), 3)]
        Image.fromarray(np.vstack(hang)).save(os.path.join(RA, '_soat_logo.png'))


if __name__ == '__main__':
    chay('--soat' in sys.argv)
