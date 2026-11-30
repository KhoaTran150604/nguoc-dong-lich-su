# -*- coding: utf-8 -*-
"""Nhạc nền cổ phong Tây Du TỰ TỔNG HỢP bằng code (không dùng bản thu của ai → không dính bản quyền).

3 bản nghe thử (~25s), nhạc cụ giả lập: đàn tranh (Karplus-Strong), sáo (sine + rung), mõ, trống, chiêng.
  A  hau-vuong   – nhịp nhanh tinh nghịch (giai điệu tự sáng tác, ngũ cung)
  B  duong-xa    – chậm, êm, đi đường (giai điệu tự sáng tác)
  C  hoa-nhai    – dân ca "Mạt Lị Hoa" (Hoa nhài, dân gian TQ – giai điệu thuộc phạm vi công cộng), phối lại

Chạy: PYTHONUTF8=1 python scripts/hoathinh/but/nhac_tay_du.py   → du-an/tay-du-ky/output/nhac-thu/*.mp3
"""
import os, sys, subprocess
import numpy as np
import scipy.signal as S
import soundfile as sf

SR = 44100
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'nhac-thu')
rng = np.random.default_rng(3)

def hz(n):                       # n: số nửa cung so với A4
    return 440.0 * 2 ** (n / 12)

def tranh(f, dur, amp=0.5, bright=0.5):
    """đàn tranh: Karplus-Strong (lfilter) + tiếng gảy."""
    n = int(dur * SR); N = max(2, int(SR / f))
    x = np.zeros(n); x[:N] = rng.uniform(-1, 1, N) * (0.6 + 0.4 * bright)
    d = 0.996
    a = np.zeros(N + 2); a[0] = 1; a[N] = -d / 2; a[N + 1] = -d / 2
    y = S.lfilter([1], a, x)
    y += 0.15 * np.sin(2 * np.pi * f * 2 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 6)
    return amp * y / (np.max(np.abs(y)) or 1)

def sao(f, dur, amp=0.25):
    """sáo trúc: sine + bội âm nhẹ + rung + hơi thở."""
    n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.25, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    w = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    w += 0.04 * rng.standard_normal(n) * np.exp(-t * 8)
    env = np.minimum(1, t / 0.06) * np.minimum(1, (dur - t) / 0.12).clip(0, 1)
    return amp * w * env

def mo(amp=0.35):
    n = int(0.12 * SR); t = np.arange(n) / SR
    return amp * (np.sin(2 * np.pi * 1250 * t) + 0.5 * np.sin(2 * np.pi * 2100 * t)) * np.exp(-t * 55)

def trong(amp=0.6):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 95 * np.exp(-t * 3) + 55
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)

def chieng(amp=0.25, dur=3.0):
    n = int(dur * SR); t = np.arange(n) / SR
    w = sum(np.sin(2 * np.pi * f * t + p) * np.exp(-t * k) for f, p, k in
            [(180, 0, 1.0), (271, 1, 1.4), (397, 2, 1.8), (522, 3, 2.4), (689, 1, 3.0)])
    return amp * w / 3 * np.minimum(1, t / 0.01)

def put(buf, t0, w):
    i = int(t0 * SR); j = min(len(buf), i + len(w))
    if i < len(buf): buf[i:j] += w[:j - i]

def doc(spec, base):
    """spec: chuỗi 'độ:phách' — độ ngũ cung 1 2 3 5 6, dấu ' lên quãng 8, , xuống; 0 = nghỉ."""
    step = {'1': 0, '2': 2, '3': 4, '4': 5, '5': 7, '6': 9, '7': 11}
    out = []
    for tok in spec.split():
        d, b = tok.split(':')
        if d == '0':
            out.append((None, float(b))); continue
        oc = d.count("'") - d.count(',')
        out.append((base + step[d.strip("',")] + 12 * oc, float(b)))
    return out

def phoi(notes, bpm, buf, t0, inst, amp):
    beat = 60 / bpm; t = t0
    for n, b in notes:
        if n is not None:
            put(buf, t, inst(hz(n), b * beat * (1.0 if inst is sao else 2.2), amp))
        t += b * beat
    return t

def master(buf, name):
    buf = S.lfilter([1, -0.6], [1], buf) * 0.0 + buf          # giữ nguyên (chỗ để EQ sau)
    rev = np.zeros_like(buf)                                  # vang phòng đơn giản (3 tiếng dội)
    for dl, g in [(0.071, 0.25), (0.113, 0.18), (0.173, 0.12)]:
        k = int(dl * SR); rev[k:] += g * buf[:-k]
    buf = buf + rev
    n = len(buf); fade = int(1.5 * SR)
    buf[-fade:] *= np.linspace(1, 0, fade)
    buf = 0.89 * buf / (np.max(np.abs(buf)) or 1)
    wav = os.path.join(OUT, name + '.wav'); sf.write(wav, buf.astype(np.float32), SR)
    import imageio_ffmpeg
    mp3 = os.path.join(OUT, name + '.mp3')
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-i', wav, '-b:a', '160k', mp3], check=True, capture_output=True)
    os.remove(wav); print('→', mp3)

def ban_a(L=26, tra_ve=False):
    """Hầu Vương: 150bpm, tranh chạy nhanh + mõ + trống, sáo nhại câu. tra_ve=True → trả mảng (cho video)."""
    bpm = 150; beat = 60 / bpm
    buf = np.zeros(int(L * SR) + SR)
    base = -2                                                  # 1 = G4
    mel = doc("5:.5 6:.5 1':.5 6:.5 5:.5 3:.5 5:1 "
              "6:.5 1':.5 2':.5 1':.5 6:.5 5:.5 6:1 "
              "1':.5 2':.5 3':.5 2':.5 1':.5 6:.5 5:.5 3:.5 "
              "2:.5 3:.5 5:.5 6:.5 5:2", base)
    t = 0.6; put(buf, 0.0, chieng(0.3, 2.5))
    while t < L - 4:
        t = phoi(mel, bpm, buf, t, tranh, 0.45)
    ts = 0.6 + 16 * beat
    while ts < L - 12:
        ts = phoi(doc("5:1 6:1 1':2 6:1 5:1 3:2 5:4 6:1 5:1 3:2 2:4", base + 12), bpm, buf, ts, sao, 0.22) + 16 * beat
    k = 0.6
    while k < L - 2:
        put(buf, k, mo(0.28)); put(buf, k + beat * 1.5, mo(0.2))
        if int((k - 0.6) / beat) % 4 == 0: put(buf, k, trong(0.55))
        k += beat * 2
    bass = doc("1,:4 5,:4 6,:4 5,:4", base - 12)
    t = 0.6
    while t < L - 4: t = phoi(bass, bpm, buf, t, tranh, 0.35)
    if tra_ve:
        return buf
    master(buf, 'A-hau-vuong')

def ban_b():
    """Đường xa: 72bpm, tranh rải hợp âm + sáo giai điệu dài."""
    bpm = 72; beat = 60 / bpm; L = 27
    buf = np.zeros(int(L * SR) + SR)
    base = 0                                                   # 1 = A4
    arp = doc("1,:.5 5,:.5 1:.5 3:.5 5:.5 3:.5 1:.5 5,:.5 "
              "6,,:.5 3,:.5 6,:.5 1:.5 3:.5 1:.5 6,:.5 3,:.5", base)
    t = 0.3
    while t < L - 3: t = phoi(arp, bpm, buf, t, tranh, 0.28)
    mel = doc("3:2 5:1 6:1 5:3 3:1 2:2 3:1 5:1 3:4 "
              "6:2 1':1 6:1 5:3 3:1 2:2 1:1 2:1 3:4", base + 12)
    phoi(mel, bpm, buf, 0.3 + 4 * beat, sao, 0.24)
    put(buf, 0.3, chieng(0.18, 3.0)); put(buf, 0.3 + 20 * beat, chieng(0.14, 3.0))
    master(buf, 'B-duong-xa')

def ban_c():
    """Hoa nhài (dân ca, công cộng): 84bpm, sáo giai điệu + tranh đệm + mõ nhẹ."""
    bpm = 84; beat = 60 / bpm; L = 27
    buf = np.zeros(int(L * SR) + SR)
    base = -7                                                  # 1 = D4
    mel = doc("3:.5 3:.25 5:.25 6:.5 1':.25 1':.25 6:.5 5:.25 6:.25 5:1 "
              "3:.5 3:.25 5:.25 6:.5 1':.25 1':.25 6:.5 5:.25 6:.25 5:1 "
              "5:.5 5:.5 5:.5 3:.25 5:.25 6:.5 6:.5 5:1 "
              "3:.5 2:.25 3:.25 5:.5 3:.25 2:.25 1:.5 1:.25 2:.25 1:1", base + 12)
    end = phoi(mel, bpm, buf, 0.4, sao, 0.26)
    phoi(mel, bpm, buf, end + 0.2, tranh, 0.38)
    acc = doc("1,:1 5,:1 1:1 5,:1 6,,:1 3,:1 5,:1 3,:1", base)
    t = 0.4
    while t < L - 3: t = phoi(acc, bpm, buf, t, tranh, 0.22)
    k = 0.4
    while k < L - 2: put(buf, k, mo(0.15)); k += beat * 2
    master(buf, 'C-hoa-nhai')

def synth(f, dur, amp=0.22, glide=0.0):
    """synth lead kiểu điện tử thập niên 80: răng cưa nhiều bội âm, sáng ở đầu nốt rồi dịu, rung + trượt nốt."""
    n = int(dur * SR); t = np.arange(n) / SR
    bend = 2 ** ((glide * np.clip(1 - t / 0.12, 0, 1)) / 12)          # trượt từ dưới lên
    vib = 1 + 0.008 * np.sin(2 * np.pi * 6 * t) * np.clip((t - 0.15) / 0.2, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(bend * vib) / SR
    bright = 0.35 + 0.65 * np.exp(-t * 5)
    w = sum((bright ** (k - 1)) * np.sin(k * ph) / k for k in range(1, 10))
    env = np.minimum(1, t / 0.012) * np.clip((dur - t) / 0.06, 0, 1)
    return amp * w * env

def bass(f, dur, amp=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * f * t
    w = np.sin(ph) + 0.35 * np.sin(3 * ph) / 3 + 0.2 * np.sin(5 * ph) / 5
    return amp * w * np.minimum(1, t / 0.005) * np.exp(-t * 4)

def ban_d(L=26, tra_ve=False):
    """Tây Hành: synth điện tử + ngũ cung + bass chạy + chiêng/trống — KHÔNG chép nhạc phim 1986, chỉ cùng 'chất'.
    Motif tự sáng tác theo nhịp 'tèo teo teo TÉO — tèo teo teo TEOOO' (3 nốt ngắn, 1 nốt nhấn, 3 ngắn, 1 nốt ngân)."""
    bpm = 132; beat = 60 / bpm
    buf = np.zeros(int(L * SR) + SR)
    base = -7                                                  # 1 = D4
    cau = ["5:.5 5:.5 6:.5 1':1 6:.5 5:.5 3:.5 5:3.5",
           "3:.5 3:.5 5:.5 6:1 5:.5 3:.5 2:.5 3:3.5",
           "1':.5 1':.5 2':.5 3':1 2':.5 1':.5 6:.5 1':3.5",
           "6:.5 5:.5 3:.5 2:1 3:.5 2:.5 1:.5 1:3.5"]
    beat0 = 2.2                                                 # mở bằng chiêng + bass
    put(buf, 0.0, chieng(0.35, 3.0))
    t = beat0
    while t < L - 4:
        for c in cau:
            for n, b in doc(c, base + 12):
                if n is not None:
                    long_ = b >= 2
                    put(buf, t, synth(hz(n), b * beat * 0.95, 0.20, glide=-1.5 if long_ else 0))
                t += b * beat
            if t >= L - 4: break
    # bass chạy 8 nốt/ô nhịp
    bl = doc("1,:.5 1:.5 5,:.5 1:.5 6,,:.5 6,:.5 3,:.5 6,:.5 4,,:.5 4,:.5 1,:.5 4,:.5 5,,:.5 5,:.5 2,:.5 5,:.5", base - 12)
    t = 0.6
    while t < L - 2:
        for n, b in bl:
            put(buf, t, bass(hz(n), b * beat, 0.26)); t += b * beat
    # trống trầm mỗi phách + mõ phách lẻ (không dùng tiếng nhiễu/xì)
    k = 0.6; i = 0
    while k < L - 2:
        put(buf, k, trong(0.45 if i % 2 == 0 else 0.3))
        if i % 2 == 1: put(buf, k + beat / 2, mo(0.14))
        k += beat; i += 1
    put(buf, beat0 + 16 * beat, chieng(0.22, 2.5))
    if tra_ve:
        return buf
    master(buf, 'D-tay-hanh')

def guitar(f, dur, amp=0.18, glide=0.0):
    """lead méo kiểu guitar điện / synth rock: synth + bão hoà tanh (không nhiễu)."""
    w = synth(f, dur, 1.0, glide)
    return amp * np.tanh(2.8 * w) / np.tanh(2.8)

def pad(f, dur, amp=0.10):
    n = int(dur * SR); t = np.arange(n) / SR
    w = sum(np.sin(2 * np.pi * f * m * t + m) for m in (1, 1.004, 0.996, 2.001)) / 4
    return amp * w * np.minimum(1, t / 0.8) * np.clip((dur - t) / 0.8, 0, 1)

def riser(dur=2.0, amp=0.25):
    """mở màn: âm vút lên (sine trượt) — thay cho tiếng xì nhiễu."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = 110 * 2 ** (3 * t / dur)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / dur) ** 2

def tom(f=140, amp=0.4):
    n = int(0.3 * SR); t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * np.cumsum(f * np.exp(-t * 4) + 40) / SR) * np.exp(-t * 9)

def ban_e(L=26, tra_ve=False):
    """Tây Hành 2 — LẤY CẢM HỨNG phong cách mở đầu phim 1986 (âm vút mở màn, lead điện tử méo, bass chạy,
    trống dồn, pad ngân, chiêng) nhưng GIAI ĐIỆU TỰ VIẾT, không lấy nốt của bản gốc."""
    bpm = 144; beat = 60 / bpm
    buf = np.zeros(int(L * SR) + SR)
    base = -5                                                  # 1 = E4
    put(buf, 0.0, riser(2.0, 0.28))
    t0 = 2.0
    put(buf, t0, chieng(0.4, 3.5)); put(buf, t0, trong(0.7))
    for k in range(6):                                          # trống dồn trước khi vào
        put(buf, t0 + 2 * beat + k * beat / 3, tom(160 - k * 12, 0.35))
    t = t0 + 4 * beat
    cau = ["6,:.5 1:.5 2:.5 5:1 3:.5 2:.5 1:.5 2:3.5",
           "2:.5 3:.5 5:.5 1':1 6:.5 5:.5 3:.5 5:3.5",
           "6:.5 1':.5 2':.5 5':1 3':.5 2':.5 1':.5 2':1.5 3':.5 2':.5 1':.5 6:.5",
           "5:.5 3:.5 2:.5 1:1 2:.5 3:.5 6,:.5 1:3.5"]
    while t < L - 4:
        for c in cau:
            for n, b in doc(c, base + 12):
                if n is not None:
                    put(buf, t, guitar(hz(n), b * beat * 0.95, 0.17, glide=-2 if b >= 2 else 0))
                    if b >= 2: put(buf, t, pad(hz(n + 12), b * beat, 0.06))
                t += b * beat
            if t >= L - 4: break
    bl = doc("6,,:.5 6,:.5 6,,:.5 6,:.5 6,,:.5 6,:.5 5,,:.5 5,:.5 4,,:.5 4,:.5 4,,:.5 4,:.5 5,,:.5 5,:.5 5,,:.5 5,:.5", base - 12)
    t = t0
    while t < L - 2:
        for n, b in bl:
            put(buf, t, bass(hz(n), b * beat, 0.24)); t += b * beat
    k = t0 + 4 * beat; i = 0
    while k < L - 2:
        put(buf, k, trong(0.5 if i % 2 == 0 else 0.32))
        if i % 4 == 3: put(buf, k + beat / 2, tom(180, 0.25))
        k += beat; i += 1
    if tra_ve:
        return buf
    master(buf, 'E-tay-hanh-2')

def tang(f, dur, amp=0.2):
    """'TẰNG': đánh mạnh, tắt nhanh — dây gảy (tranh) chồng synth méo cắt ngắn, không trượt nốt."""
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * f * t
    w = sum((0.75 ** (k - 1)) * np.sin(k * ph) / k for k in range(1, 12))
    w = np.tanh(3.2 * w) / np.tanh(3.2)
    env = np.minimum(1, t / 0.003) * (0.25 + 0.75 * np.exp(-t * 9)) * np.exp(-t * 1.2) * np.clip((dur - t) / 0.03, 0, 1)
    return amp * (0.7 * w * env + 0.5 * tranh(f, dur, 1.0, 0.9))

def ban_f(L=26, tra_ve=False):
    """Tây Hành 3: như bản E nhưng giai điệu đánh 'TẰNG' (dứt khoát) thay vì 'tèo' (trượt)."""
    global guitar
    cu = guitar
    guitar = lambda f, dur, amp=0.17, glide=0.0: tang(f, dur, amp * 1.1)
    try:
        buf = ban_e(L, tra_ve=True)
    finally:
        guitar = cu
    if tra_ve:
        return buf
    master(buf, 'F-tay-hanh-3-tang')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    import sys
    if sys.argv[1:]: [globals()['ban_' + x.lower()]() for x in sys.argv[1:]]
    else: ban_a(); ban_b(); ban_c(); ban_d()
