# -*- coding: utf-8 -*-
"""KHO TIẾNG ĐỘNG dùng chung (gom từ short02.py) — song song với fx.py (hình).

Tất cả tổng hợp bằng numpy, không cần file wav ngoài. Renderer gọi theo "cue" trong timeline.
"""
import numpy as np

SR = 44100


def env(n, a=0.01, r=0.1):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def tone(f, dur, amp=0.3, a=0.01, r=0.1):
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return amp * w * env(n, a, r)


def clash(amp=0.4):
    n = int(0.2 * SR)
    t = np.arange(n) / SR
    w = np.random.randn(n) * np.exp(-t * 26) + np.sin(2 * np.pi * np.linspace(1300, 480, n) * t) * np.exp(-t * 16)
    return amp * w


def whoosh(amp=0.3, dur=0.26):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.linspace(180, 760, n)
    w = np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / dur) + 0.4 * np.random.randn(n) * np.exp(-((t - dur / 2) ** 2) / (2 * 0.02 ** 2))
    return amp * w


def thud(amp=0.5):
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    f = np.linspace(160, 55, n)
    return amp * (np.sin(2 * np.pi * f * t) + 0.4 * np.random.randn(n)) * env(n, 0.002, 0.22)


def boom_tram(amp=0.6):
    """Giáng mạnh (chiêu kết) — trầm + rền."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = np.linspace(200, 40, n)
    return amp * (np.sin(2 * np.pi * f * t) + 0.5 * np.random.randn(n) * np.exp(-t * 8)) * env(n, 0.001, 0.4)


def splash(amp=0.3):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    return amp * np.random.randn(n) * np.exp(-t * 7) * (0.5 + 0.5 * np.sin(2 * np.pi * 600 * t))


CUE = {'clash': clash, 'whoosh': whoosh, 'thud': thud, 'am': boom_tram, 'splash': splash}


def put(buf, start_s, wave, g=1.0):
    i = int(start_s * SR)
    j = min(len(buf), i + len(wave))
    if i < len(buf):
        buf[i:j] += g * wave[:j - i]


def nhac_nen(buf, total_s, amp=0.035):
    """Nền ngũ cung nhẹ + trầm lục — không át giọng."""
    penta = [329.63, 392.0, 440.0, 523.25, 587.33]
    tt, i = 0.0, 0
    while tt < total_s:
        put(buf, tt, tone(penta[i % 5] / 2, 0.9, amp=amp, r=0.6))
        tt += 0.85
        i += 1
    n = int(total_s * SR)
    t = np.arange(n) / SR
    buf[:n] += 0.03 * np.sin(2 * np.pi * 110 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.1 * t))


def chuan_hoa(buf, dinh=0.92):
    return dinh * buf / (np.max(np.abs(buf)) or 1)
