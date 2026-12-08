# -*- coding: utf-8 -*-
"""Thử Hyperframes: xuất tài nguyên cảnh A của "Ở hiền" (ảnh, giọng, mốc thời gian) cho canh-a/index.html.

Mốc thời gian lấy thẳng từ build.py (theo giọng thật) → canh-a/data.js. HTML chỉ đọc data.js để dựng GSAP.
Chạy (từ thư mục claude_gemini_limited_animation):
  python video/o-hien-hyperframes/xuat_canh_a.py
"""
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(DU, 'video', 'o-hien-40s'))
import build  # noqa: E402
from ban_tay import tay  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.join(HERE, 'canh-a')
ASSETS = os.path.join(OUT, 'assets')


def giong_da_co():
    """Chỉ dùng giọng đã lưu; câu chưa có (cảnh khác) thay bằng 2s im lặng – cảnh A không cần."""
    import numpy as np
    z = np.load(os.path.join(DU, 'video', 'o-hien-40s', 'work', 'voice_namminh.npz'))
    out = {k: z[k] for k in z.files}
    for _, k, _ in build.LINES:
        out.setdefault(k, np.zeros(2 * build.SR, np.float32))
    return out


# Nền N1 2K sạch (27/11): cổng tre bên TRÁI → đặt lại chỗ đứng, giữ mốc lúc bắt đầu đi (theo giọng)
NEN_MOI = os.path.join(DU, 'ref', 'landscape-sach', 'n1_san_nha.png')
CONG = (0.11, 0.90, 0.85)                       # x, y chân, co lúc vừa qua cổng
CHAN = 0.955
# LUẬT ĐI VÀO (CLAUDE.md "Chuyển động hợp cảnh"): ai vào trước đứng XA cổng nhất, ai vào sau đứng gần cổng.
# Thứ tự vào: bố → mẹ → anh → Nhường → em → (sau một nhịp) Nhu  ⇒  bố xa nhất, Nhu sát cổng.
DUNG = {'bo': 0.85, 'me': 0.74, 'anh': 0.635, 'nhuong': 0.53, 'em': 0.435, 'nhu': 0.26}
TOC = 0.27                                      # cùng một tốc độ đi (bề ngang khung / giây) → xa thì đi lâu hơn
NHU_CU = (0.86, 0.93)                           # chỗ Nhu trong build.py, để dời bàn tay theo


def dat_lai(ph):
    vao = sorted(ph.A, key=lambda v: v.moc[0][0])
    xa = [DUNG[v.key] for v in vao]
    assert xa == sorted(xa, reverse=True), 'vào trước phải đứng xa cổng hơn'
    for v in ph.A:
        t0 = v.moc[0][0]
        d = abs(DUNG[v.key] - CONG[0]) / TOC
        v.moc = [(t0, *CONG), (t0 + d, DUNG[v.key], CHAN, 1.0)]
    dx, dy = (DUNG['nhu'] - NHU_CU[0]) * build.W, (CHAN - NHU_CU[1]) * build.H
    ph.tayA.moc = [(m[0], m[1] + dx, m[2] + dy, *m[3:]) for m in ph.tayA.moc]


def main():
    os.makedirs(ASSETS, exist_ok=True)
    build.voices = giong_da_co
    ph = build.Phim()
    dat_lai(ph)
    s, e = ph.C['A']
    dur = e - s

    Image.open(NEN_MOI).convert('RGB').resize((build.W, build.H), Image.LANCZOS).save(os.path.join(ASSETS, 'san_nha.png'))

    vai = []
    for v in ph.A:
        bcs = sorted({k for _, k in v.bc})
        src = {}
        for bc in bcs:
            im = build.sprite(v.key, bc, v.h)
            ten = f'{v.key}_{bc}.png'
            im.save(os.path.join(ASSETS, ten))
            src[bc] = ten
        w = build.sprite(v.key, 'goc', v.h).width
        nhan = ph.nhan_A.get(v.key)
        vai.append(dict(
            key=v.key, label=build.LABEL[v.key], src=src, w=w, h=v.h,
            moc=[[round(t - s, 3), x, y, co] for t, x, y, co in v.moc],
            bc=[[round(max(0.0, t - s), 3), k] for t, k in v.bc],
            nhan=[round(nhan[0] - s, 3), round(nhan[1] - s, 3)] if nhan else None,
        ))

    t_ = ph.tayA
    im, mui, _ = tay('chi', 118, 'phai', -12)
    im.save(os.path.join(ASSETS, 'tay_chi.png'))
    tay_data = dict(src='tay_chi.png', w=im.width, h=im.height, neo=[round(mui[0], 1), round(mui[1], 1)],
                    moc=[[round(m[0] - s, 3), round(m[1], 1), round(m[2], 1), m[3]] for m in t_.moc])

    build.WORK = ASSETS
    full = build.make_audio(ph.vs, ph.L, ph.dur)
    wav = os.path.join(ASSETS, 'loi_ke.wav')
    subprocess.run([build.FFMPEG, '-y', '-v', 'error', '-ss', f'{s:.3f}', '-t', f'{dur:.3f}', '-i', full,
                    '-af', f'afade=t=out:st={dur - 0.6:.3f}:d=0.6', wav], check=True)
    os.remove(full)

    loi = [dict(t=round(ph.L[k][0] - s, 3), het=round(ph.L[k][1] - s, 3), text=txt)
           for sc, k, txt in build.LINES if sc == 'A']
    data = dict(W=build.W, H=build.H, dur=round(dur, 3), fade=build.FADE,
                cam=dict(z1=1.05, fx=0.58, fy=0.66), vai=vai, tay=tay_data, loi=loi)
    with open(os.path.join(OUT, 'data.js'), 'w', encoding='utf-8') as f:
        f.write('window.CANH = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
    print('xong:', OUT, '· cảnh A dài %.2fs' % dur)


if __name__ == '__main__':
    main()
