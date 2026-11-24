# -*- coding: utf-8 -*-
"""Lời kể clip ~40s Ở HIỀN: 3 cảnh, mỗi câu một dòng để canh chuyển động theo giọng.

Chạy:  python video/o-hien-40s/loi_ke.py   → work/voice.npz + in thời lượng từng câu.
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'work')
os.makedirs(WORK, exist_ok=True)
CACHE = os.path.join(WORK, 'voice.npz')
SR = 44100

# (cảnh, mã câu, lời)
LINES = [
    ('A', 'a1', 'Ở một làng quê miền Bắc, có một gia đình đông con, nhà chẳng giàu có gì.'),
    ('A', 'a2', 'Trong đám con ấy, có một cô bé tên Nhu.'),
    ('A', 'a3', 'Nhu không khóc, không đòi, nên cả nhà ai cũng bảo: Nhu hiền nhất.'),
    ('B', 'b1', 'Mà đã hiền, thì phải nhường.'),
    ('B', 'b2', 'Mỗi lần mẹ đi chợ về, anh em xúm cả vào cái thúng, còn Nhu đứng ngoài.'),
    ('B', 'b3', 'Mẹ bảo: con phải nhường anh. Nhu nhường.'),
    ('B', 'b4', 'Rồi đến phần của em, Nhu cũng nhường nốt.'),
    ('C', 'c1', 'Người ta khen Nhu ngoan.'),
    ('C', 'c2', 'Chỉ có điều, chẳng ai nghĩ xem cái ngoan ấy, Nhu phải trả bằng gì.'),
]


def voices():
    if os.path.exists(CACHE):
        z = np.load(CACHE)
        if all(k in z for _, k, _ in LINES):
            return {k: z[k] for _, k, _ in LINES}
    from zerotts import ZeroTTS, normalize_vi_text
    tts = ZeroTTS.from_pretrained('zeroweight-ai/ZeroTTS')
    sr = tts.sample_rate
    out = {}
    for _, key, text in LINES:
        np.random.seed(11)
        a = tts.synthesize(normalize_vi_text(text), voice='huuduc', cfg_scale=1.0).reshape(-1).astype(np.float32)
        idx = np.where(np.abs(a) > 0.012)[0]
        if idx.size:
            a = a[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.08 * sr)]
        out[key] = signal.resample_poly(a, SR, sr).astype(np.float32)
    np.savez(CACHE, **out)
    return out


if __name__ == '__main__':
    vs = voices()
    tong = 0.0
    for scene, key, text in LINES:
        d = vs[key].size / SR
        tong += d
        print('%s %s %5.2fs  %s' % (scene, key, d, text))
    print('Tổng giọng: %.2fs' % tong)
