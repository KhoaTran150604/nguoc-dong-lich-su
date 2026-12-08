"""Lấy độ mở miệng `mo` (0..1) theo từng khung hình từ file giọng thoại.

Cách làm: đo độ lớn (RMS) của giọng theo từng khung → chuẩn hoá → làm mượt
(mở nhanh, khép chậm) → lượng tử về vài mức để miệng "giật" kiểu hoạt hình
thay vì run rẩy.

Dùng:
    python mo_mieng.py giong.wav --fps 30 > mo.json
    python mo_mieng.py giong.wav --fps 30 --bu 0.12   # dời giọng trễ 0.12s so với hình

Ra JSON: {"fps": 30, "mo": [0.0, 0.33, 1.0, ...]}  (mỗi số là 1 khung hình)
Trong code dựng: tt['mo'] = mo[khung]  → nhan_vat.ve_nv(..., tt=tt)
Khung im lặng (mo == 0) thì nên đặt tt['mo'] = None để miệng về biểu cảm thường.
"""
import argparse, json, sys
import numpy as np
import soundfile as sf


def tinh_mo(duong_dan, fps=30, nguong=0.08, muc=(0.0, 0.35, 0.7, 1.0),
            mo_nhanh=0.6, khep_cham=0.35, bu=0.0):
    y, sr = sf.read(duong_dan, always_2d=True)
    y = y.mean(axis=1)
    buoc = sr / fps
    n = int(len(y) / buoc) + 1
    rms = np.zeros(n)
    for i in range(n):
        a, b = int(i * buoc), int((i + 1) * buoc)
        doan = y[a:b]
        rms[i] = np.sqrt(np.mean(doan ** 2)) if len(doan) else 0.0
    # chuẩn hoá theo phân vị 95 để tiếng hét không làm câu thường bị nhỏ
    dinh = np.percentile(rms[rms > 0], 95) if np.any(rms > 0) else 1.0
    v = np.clip(rms / (dinh + 1e-9), 0, 1)
    v[v < nguong] = 0.0
    # làm mượt: mở nhanh, khép chậm
    out, cur = [], 0.0
    for x in v:
        k = mo_nhanh if x > cur else khep_cham
        cur = cur + (x - cur) * k
        out.append(cur)
    out = np.array(out)
    # lượng tử về các mức cố định
    muc = np.array(muc)
    q = muc[np.abs(out[:, None] - muc[None, :]).argmin(axis=1)]
    # bù lệch (giọng đi trước hình 1-2 khung trông tự nhiên hơn)
    lech = int(round(bu * fps))
    if lech > 0:
        q = np.concatenate([np.zeros(lech), q])
    return [round(float(x), 2) for x in q]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('wav')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--nguong', type=float, default=0.08)
    ap.add_argument('--bu', type=float, default=0.0)
    a = ap.parse_args()
    mo = tinh_mo(a.wav, a.fps, a.nguong, bu=a.bu)
    json.dump({'fps': a.fps, 'mo': mo}, sys.stdout)
