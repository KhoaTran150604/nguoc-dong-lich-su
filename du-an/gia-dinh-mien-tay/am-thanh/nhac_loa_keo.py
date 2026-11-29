"""Nhạc nền mở đầu: bolero KHÔNG LỜI kiểu loa kéo đám giỗ – giai điệu TỰ SÁNG TÁC, tổng hợp bằng numpy
(không dùng bài có bản quyền). Đàn organ + guitar nhịp bolero + bass + trống bongo, rồi lọc "loa kéo" rè rè.
    python nhac_loa_keo.py [giây=16]  → nhac/loa-keo-bolero.wav
"""
import os
import sys
import numpy as np
import soundfile as sf

SR = 44100
BPM = 72
BEAT = 60 / BPM
DIR = os.path.dirname(os.path.abspath(__file__))


def hz(n):                       # số nốt MIDI → tần số
    return 440.0 * 2 ** ((n - 69) / 12)


def env(n, a=0.01, r=0.25):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * np.exp(-t / r)
    return e


def organ(f, dur, vib=True):
    n = int(dur * SR); t = np.arange(n) / SR
    v = 1 + (0.006 * np.sin(2 * np.pi * 5.5 * t) if vib else 0)
    y = sum(a * np.sin(2 * np.pi * f * k * v * t) for k, a in [(1, 1), (2, 0.45), (3, 0.25), (4, 0.12)])
    a = np.minimum(1, t / 0.04) * np.minimum(1, (dur - t) / 0.08).clip(0)
    return y * a * 0.25


def guitar(f, dur):
    """dây gảy (Karplus-Strong)."""
    n = int(dur * SR); p = int(SR / f)
    buf = np.random.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n):
        y[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return y * 0.35


def bongo(dur, f=220):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t * (1 - 0.3 * t / dur)) * np.exp(-t / 0.06) * 0.5


def dat(out, y, t0):
    i = int(t0 * SR)
    if i >= len(out):
        return
    y = y[:len(out) - i]; out[i:i + len(y)] += y


# hợp âm (La thứ – Rê thứ – Mi7 – La thứ …) và giai điệu tự sáng tác, mỗi ô nhịp 4 phách
HOP_AM = [[57, 60, 64], [57, 60, 64], [50, 57, 62, 65], [50, 57, 62, 65],
          [52, 56, 59, 62], [52, 56, 59, 62], [57, 60, 64], [57, 60, 64]]
BASS = [45, 45, 38, 38, 40, 40, 45, 45]
# (nốt, số phách)
GIAI_DIEU = [(76, 1.5), (74, 0.5), (72, 1), (71, 1), (69, 3), (None, 1),
             (74, 1.5), (72, 0.5), (69, 1), (65, 1), (69, 3), (None, 1),
             (68, 1.5), (69, 0.5), (71, 1), (74, 1), (72, 1.5), (71, 0.5), (68, 2),
             (69, 1.5), (71, 0.5), (72, 1), (71, 1), (69, 4)]


def tao(giay=16.0):
    out = np.zeros(int(giay * SR) + SR)
    o_nhip = 4 * BEAT
    so_o = int(np.ceil(giay / o_nhip))
    for o in range(so_o):
        t0 = o * o_nhip
        ha, b = HOP_AM[o % 8], BASS[o % 8]
        # bass: phách 1 và 3
        for ph in (0, 2):
            dat(out, organ(hz(b), BEAT * 1.6, vib=False) * 1.4 * env(int(BEAT * 1.6 * SR), r=0.6), t0 + ph * BEAT)
        # guitar nhịp bolero: 1 · 2 & · 3 · 4 &
        for ph in (0, 1, 1.5, 2, 3, 3.5):
            for k, nt in enumerate(ha):
                dat(out, guitar(hz(nt + 12), 0.6) * 0.5, t0 + ph * BEAT + k * 0.012)
        # bongo
        for ph, f in ((0, 200), (1.5, 260), (2, 200), (3, 260), (3.5, 300)):
            dat(out, bongo(0.25, f), t0 + ph * BEAT)
    # giai điệu organ (lặp)
    t = 0.0
    while t < giay:
        for nt, ph in GIAI_DIEU:
            if nt is not None:
                dat(out, organ(hz(nt), ph * BEAT * 0.95), t)
            t += ph * BEAT
            if t >= giay:
                break
    out = out[:int(giay * SR)]
    # "loa kéo": cắt trầm/cao + méo nhẹ + vọng
    spec = np.fft.rfft(out); f = np.fft.rfftfreq(len(out), 1 / SR)
    spec *= ((f > 180) & (f < 4200)).astype(float)
    y = np.fft.irfft(spec, len(out))
    y = np.tanh(y * 2.2) / np.tanh(2.2)
    d = int(0.09 * SR); y[d:] += 0.25 * y[:-d]
    y *= np.minimum(1, np.arange(len(y)) / (0.5 * SR))
    fade = int(1.5 * SR); y[-fade:] *= np.linspace(1, 0, fade)
    return (y / np.max(np.abs(y)) * 0.8).astype(np.float32)


if __name__ == '__main__':
    giay = float(sys.argv[1]) if len(sys.argv) > 1 else 16.0
    os.makedirs(os.path.join(DIR, 'nhac'), exist_ok=True)
    out = os.path.join(DIR, 'nhac', 'loa-keo-bolero.wav')
    sf.write(out, tao(giay), SR); print(out)
