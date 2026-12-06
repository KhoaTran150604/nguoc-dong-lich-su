"""ÂM THANH máy dựng: tiếng động (tự tổng hợp – không lo bản quyền) + nhạc thư viện + thoại → 1 file wav.
Nhạc tự HẠ khi có người nói (né thoại). Tiếng động gọi tên: `sfx ram`, `sfx tach 0.4`…
(Các hàm tiếng động chép từ video/mai_ton_dot.py – tập 06 – để mọi tập dùng chung.)
"""
import os

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt

SR = 44100
R = np.random.default_rng(6)
GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NHAC = os.path.join(GOC, 'am-thanh', 'nhac', 'audio-library')


def doc(f):
    y, sr = sf.read(f, dtype='float32')
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR); y = resample_poly(y, SR // g, sr // g).astype(np.float32)
    return y


def loc(y, kieu, f):
    return sosfilt(butter(4, f, kieu, fs=SR, output='sos'), y).astype(np.float32)


def env(n, a=0.005, tau=0.1):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / tau)


def on(n, lo, hi):
    return loc(R.standard_normal(n), 'bandpass', [lo, hi])


# ------------------------------------------------------------------ tiếng động (gọi tên trong kịch bản)
def sam(vol=0.8):
    n = int(3.0 * SR); t = np.arange(n) / SR
    y = loc(R.standard_normal(n), 'lowpass', 180) * (np.exp(-t / 0.9) * (1 + 0.5 * np.sin(t * 9)))
    y += on(n, 60, 600) * env(n, 0.005, 0.15) * 1.5
    return (y / (np.max(np.abs(y)) + 1e-9) * vol).astype(np.float32)


def tach(vol=0.35, f0=1800):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = f0 + 1600 * np.exp(-t / 0.01)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.0005, 0.025) * vol).astype(np.float32)


def tong(vol=0.35, f0=820):
    n = int(0.6 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 2.76 * t) + 0.3 * np.sin(2 * np.pi * f0 * 5.4 * t)
    return (y * env(n, 0.001, 0.18) * vol).astype(np.float32)


def xet(vol=0.3, d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 1000, 9000) * (0.6 + 0.4 * np.sign(np.sin(t * 90))) * np.minimum(1, (d - t) / 0.1) * vol).astype(np.float32)


def ram(vol=0.7):
    n = int(1.4 * SR); t = np.arange(n) / SR
    y = on(n, 300, 4000) * np.exp(-t / 0.4) * (0.6 + 0.4 * np.sin(t * 70))
    y += loc(R.standard_normal(n), 'lowpass', 200) * env(n, 0.003, 0.2) * 2
    return (y / (np.max(np.abs(y)) + 1e-9) * vol).astype(np.float32)


def gio(vol=0.3, d=2.0):
    n = int(d * SR); t = np.arange(n) / SR
    return (on(n, 200, 1200) * np.sin(np.pi * t / d) ** 2 * (0.7 + 0.3 * np.sin(t * 5)) * vol).astype(np.float32)


def dep(vol=0.22):
    n = int(0.14 * SR)
    return ((on(n, 200, 1500) * env(n, 0.002, 0.035) + on(n, 1500, 5000) * env(n, 0.001, 0.012) * 0.7) * vol).astype(np.float32)


def cach(vol=0.4):
    n = int(0.1 * SR)
    return ((on(n, 1500, 6000) * env(n, 0.0005, 0.015) + on(n, 300, 1200) * env(n, 0.001, 0.03)) * vol).astype(np.float32)


def ding(vol=0.2, f0=1500):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f0 * t) + 0.4 * np.sin(2 * np.pi * f0 * 2 * t)) * env(n, 0.002, 0.12) * vol).astype(np.float32)


def pop(vol=0.25):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 300 + 900 * t / 0.12
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.04) * vol).astype(np.float32)


def bat(vol=0.3):
    """'boing' giật mình: tiếng trượt cao nhanh."""
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = 500 + 1400 * (t / 0.25) ** 0.5
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.09) * vol).astype(np.float32)


SFX = dict(sam=sam, tach=tach, tong=tong, xet=xet, ram=ram, gio=gio, dep=dep, cach=cach, ding=ding, pop=pop, bat=bat)


# ------------------------------------------------------------------ trộn
def tron(het, sfx, thoai, nhac=None, wav='out.wav'):
    """sfx = [(giây, tên, vol|None)] · thoai = [(giây, file)] · nhac = (file trong audio-library, vol) hoặc None."""
    N = int(het * SR)
    kenh_sfx, kenh_thoai, kenh_nhac = (np.zeros(N, np.float32) for _ in range(3))

    def dat(buf, y, t0, vol=1.0):
        i = int(t0 * SR)
        if i >= N:
            return
        y = y[:N - i]; buf[i:i + len(y)] += y * vol
    for t0, ten, vol in sfx:
        f = SFX[ten]
        dat(kenh_sfx, f(vol) if vol is not None else f(), t0)
    for t0, f in thoai:
        dat(kenh_thoai, doc(f), t0)
    if nhac:
        y = doc(os.path.join(NHAC, nhac[0]))
        rms = np.sqrt(np.mean(y[:int(30 * SR)] ** 2)) + 1e-9
        y = y * min(10 ** (-16 / 20) / rms, 0.98 / (np.max(np.abs(y)) + 1e-9))
        kenh_nhac[:] = np.resize(y, N) * nhac[1]
        kenh_nhac[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR))
    co = (np.abs(kenh_thoai) > 0.02).astype(np.float32)                  # có người nói → hạ nhạc
    k = int(0.15 * SR); co = np.convolve(co, np.ones(k) / k, 'same').clip(0, 1)
    mix = kenh_nhac * (1 - 0.6 * np.minimum(1, co * 3)) + kenh_sfx * 0.8 + kenh_thoai * 1.15
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    sf.write(wav, mix, SR)
    return wav
