"""Nhạc hiệu "Gia đình miền Tây" v1 – giai điệu TỰ SÁNG TÁC (ngũ cung Sol), tổng hợp 100% bằng numpy.
Nhạc cụ giả lập: đàn tranh (gảy, nhấn), sáo trúc (luyến), bass, song lang + mõ.
Không dùng mẫu thu âm của ai → không dính bản quyền.

Chạy:  python lam_nhac.py   → nhac-hieu-v1.wav (48 kHz stereo, ~60s)
"""
import os
import numpy as np
import soundfile as sf

SR = 48000
BPM = 112
E8 = 60 / BPM / 2          # 1 móc đơn (giây)
BAR = E8 * 8
rng = np.random.default_rng(7)
DIR = os.path.dirname(os.path.abspath(__file__))


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ---------- nhạc cụ ----------
def dan_tranh(m, dai, to=0.5):
    """Gảy dây: nhiều hoạ âm tắt dần, hoạ âm cao tắt nhanh; nhấn nhẹ lên đầu nốt, rung cuối nốt."""
    n = int(SR * (dai + 0.9))
    t = np.arange(n) / SR
    f0 = hz(m)
    # nhấn: bắt đầu thấp ~0.4 cung rồi trượt lên đúng nốt (đặc trưng tranh)
    bend = 1 - 0.025 * np.exp(-t / 0.05)
    rung = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    pha = 2 * np.pi * np.cumsum(f0 * bend * rung) / SR
    y = np.zeros(n)
    for k, a in enumerate([1, .55, .35, .22, .14, .09, .05], start=1):
        y += a * np.sin(k * pha) * np.exp(-t * (2.2 + 1.6 * k))
    y += 0.15 * rng.standard_normal(n) * np.exp(-t / 0.004)   # tiếng móng gảy
    y *= np.minimum(1, t / 0.002)
    return to * y / 2.4


def sao_truc(m, dai, to=0.35):
    """Sáo: luyến từ dưới lên, rung tăng dần, có hơi thổi."""
    n = int(SR * (dai + 0.08))
    t = np.arange(n) / SR
    f0 = hz(m)
    luyen = 2 ** ((-1.0 * np.exp(-t / 0.035)) / 12)
    rung = 1 + 0.012 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.15) / 0.4, 0, 1)
    pha = 2 * np.pi * np.cumsum(f0 * luyen * rung) / SR
    y = np.sin(pha) + 0.25 * np.sin(2 * pha) + 0.08 * np.sin(3 * pha)
    hoi = np.convolve(rng.standard_normal(n), np.ones(6) / 6, 'same') * 0.06
    env = np.minimum(1, t / 0.04) * np.clip((dai + 0.08 - t) / 0.08, 0, 1)
    return to * (y + hoi) * env / 1.3


def bass(m, dai, to=0.5):
    n = int(SR * dai)
    t = np.arange(n) / SR
    pha = 2 * np.pi * hz(m) * t
    y = np.sin(pha) + 0.3 * np.sin(2 * pha)
    env = np.minimum(1, t / 0.005) * np.exp(-t * 3.0) * np.clip((dai - t) / 0.03, 0, 1)
    return to * y * env / 1.3


def song_lang(to=0.45):
    t = np.arange(int(SR * 0.09)) / SR
    y = np.sin(2 * np.pi * 1900 * t) * 0.7 + np.sin(2 * np.pi * 2700 * t) * 0.3
    y += 0.3 * rng.standard_normal(len(t)) * np.exp(-t / 0.002)
    return to * y * np.exp(-t / 0.018)


def mo(to=0.4):
    t = np.arange(int(SR * 0.15)) / SR
    return to * np.sin(2 * np.pi * 820 * t) * np.exp(-t / 0.035)


def trong(to=0.55):
    t = np.arange(int(SR * 0.3)) / SR
    f = 55 + 90 * np.exp(-t / 0.03)
    return to * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)


# ---------- giai điệu (nốt MIDI, số móc đơn) ----------
A = [(74,1),(76,1),(74,1),(71,1),(69,2),(67,2), (69,1),(71,1),(74,2),(71,1),(69,1),(67,2),
     (64,1),(67,1),(69,2),(71,1),(74,1),(71,1),(69,1), (67,4),(None,2),(62,1),(64,1),
     (67,1),(69,1),(71,1),(74,1),(76,2),(74,1),(76,1), (79,2),(76,1),(74,1),(71,2),(74,2),
     (76,1),(74,1),(71,1),(69,1),(67,1),(64,1),(67,2), (67,6),(None,2)]
B = [(79,3),(81,1),(79,2),(76,2), (74,2),(76,2),(79,4),
     (81,2),(79,1),(76,1),(74,2),(71,2), (74,6),(None,2),
     (76,1),(79,1),(81,2),(83,2),(81,2), (79,2),(76,2),(74,2),(76,2),
     (74,2),(71,1),(69,1),(67,2),(69,2), (67,8)]
BASS_A = [43, 38, 40, 38, 43, 38, 40, 43]
BASS_B = [43, 40, 45, 38, 40, 43, 38, 43]
NGU_CUNG = [62, 64, 67, 69, 71, 74, 76, 79, 81]

so_o = 2 + 8 + 8 + 8 + 2
tong = np.zeros(int(SR * (so_o * BAR + 2.5)))
tranh = np.zeros_like(tong); sao = np.zeros_like(tong); nen = np.zeros_like(tong)


def dat(buf, x, giay):
    a = int(giay * SR); b = min(len(buf), a + len(x))
    buf[a:b] += x[:b - a]


def choi(buf, giai, bat_dau, cu):
    t = bat_dau
    for m, d in giai:
        if m is not None:
            dat(buf, cu(m, d * E8), t)
        t += d * E8


def nhip(o_dau, so, bass_list, day=False):
    for i in range(so):
        t0 = (o_dau + i) * BAR
        r = bass_list[i % len(bass_list)]
        dat(nen, bass(r, E8 * 3), t0)
        dat(nen, bass(r + 7, E8 * 2), t0 + 4 * E8)
        dat(nen, trong(), t0); dat(nen, trong(0.4), t0 + 4 * E8)
        for b in (2, 6):
            dat(nen, song_lang(), t0 + b * E8)
        if day:
            dat(nen, song_lang(0.25), t0 + 7 * E8)
        dat(nen, mo(0.25), t0 + 3 * E8)


# Mở: tranh vuốt lên + 1 ô nhịp trống
for i, m in enumerate(NGU_CUNG + [83]):
    dat(tranh, dan_tranh(m, 0.6, 0.35), i * BAR / 10)
nhip(1, 1, [43])
# A: tranh chính
choi(tranh, A, 2 * BAR, dan_tranh); nhip(2, 8, BASS_A)
# B: sáo chính + tranh rải hợp âm
choi(sao, B, 10 * BAR, sao_truc); nhip(10, 8, BASS_B, day=True)
for i, r in enumerate(BASS_B):
    for j, k in enumerate([0, 7, 12, 16, 19, 16, 12, 7]):
        nt = r + 24 + k
        nt = min(NGU_CUNG + [83, 86], key=lambda x: abs(x - nt))
        dat(tranh, dan_tranh(nt, E8, 0.18), (10 + i) * BAR + j * E8)
# A': tranh + sáo bè quãng 8 thấp
choi(tranh, A, 18 * BAR, dan_tranh); choi(sao, [(m - 12 if m else None, d) for m, d in A], 18 * BAR,
                                          lambda m, d: sao_truc(m, d, 0.18))
nhip(18, 8, BASS_A, day=True)
# Kết: tranh vuốt xuống + hợp âm Sol + song lang đôi
for i, m in enumerate(reversed(NGU_CUNG)):
    dat(tranh, dan_tranh(m, 0.5, 0.3), 26 * BAR + i * E8 / 2)
for m in (55, 62, 67, 71, 74):
    dat(tranh, dan_tranh(m, 2.0, 0.3), 27 * BAR)
dat(nen, bass(43, 2.0), 27 * BAR); dat(nen, trong(), 27 * BAR)
dat(nen, song_lang(0.5), 27 * BAR + E8 * 0.5); dat(nen, song_lang(0.5), 27 * BAR + E8)

# ---------- trộn stereo + vang ----------
def vang(x, dai=1.0, uot=0.18):
    n = int(SR * dai)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (dai / 5))
    ir /= np.sqrt(np.sum(ir ** 2))
    L = len(x) + n
    nfft = 1 << (L - 1).bit_length()
    w = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return x + uot * w

trai = vang(tranh * 1.0 + sao * 0.7 + nen * 0.9)
phai = vang(tranh * 0.75 + sao * 1.0 + nen * 0.9)
st = np.stack([trai, phai], axis=1)
cuoi = int((28 * BAR + 1.8) * SR)
st = st[:cuoi]
st[-int(SR * 0.6):] *= np.linspace(1, 0, int(SR * 0.6))[:, None]
st = 0.89 * st / np.max(np.abs(st))
out = os.path.join(DIR, 'nhac-hieu-v1.wav')
sf.write(out, st.astype(np.float32), SR)
print('xong', out, round(len(st) / SR, 1), 's')
