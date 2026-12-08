"""Beat bolero "karaoke đám giỗ" – giai điệu TỰ SÁNG TÁC, tổng hợp bằng numpy (không dùng bài/beat của ai).
Nhạc cụ giả lập: đàn organ (kiểu keyboard Yamaha), guitar rải, bass, trống bolero + maracas.
Hợp âm La thứ: Am – Dm – E7 – Am (vòng hợp âm phổ thông, không thuộc bản quyền ai).

Chạy: python beat_bolero.py → beat-bolero-goc.wav
Rồi cho qua loa karaoke bằng ffmpeg (lệnh trong docs/am-thanh.md).
"""
import os
import numpy as np
import soundfile as sf

SR = 48000
BPM = 74
Q = 60 / BPM            # 1 nốt đen
BAR = 4 * Q
rng = np.random.default_rng(3)
DIR = os.path.dirname(os.path.abspath(__file__))


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def organ(m, dai, to=0.3):
    n = int(SR * (dai + 0.1)); t = np.arange(n) / SR
    rung = 1 + 0.008 * np.sin(2 * np.pi * 6 * t) * np.clip((t - 0.2) / 0.3, 0, 1)
    pha = 2 * np.pi * np.cumsum(hz(m) * rung) / SR
    y = sum(a * np.sin(k * pha) for k, a in [(1, 1), (2, .5), (3, .35), (4, .2), (5, .12), (6, .08)])
    env = np.minimum(1, t / 0.02) * np.clip((dai + 0.1 - t) / 0.1, 0, 1)
    return to * y * env / 2.2


def guitar(m, dai, to=0.22):
    n = int(SR * (dai + 0.6)); t = np.arange(n) / SR
    pha = 2 * np.pi * hz(m) * t
    y = sum(a * np.sin(k * pha) * np.exp(-t * (3 + 2 * k)) for k, a in enumerate([1, .6, .4, .25, .15], 1))
    return to * y * np.minimum(1, t / 0.003) / 2


def bass(m, dai, to=0.45):
    n = int(SR * dai); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * hz(m) * t) + 0.25 * np.sin(4 * np.pi * hz(m) * t)
    return to * y * np.minimum(1, t / 0.005) * np.exp(-t * 1.5) * np.clip((dai - t) / 0.03, 0, 1)


def kick(to=0.5):
    t = np.arange(int(SR * 0.3)) / SR
    return to * np.sin(2 * np.pi * np.cumsum(50 + 80 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.15)


def conga(f=330, to=0.3):
    t = np.arange(int(SR * 0.2)) / SR
    return to * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.06)


def maracas(to=0.08):
    t = np.arange(int(SR * 0.06)) / SR
    x = rng.standard_normal(len(t)); x = x - np.convolve(x, np.ones(4) / 4, 'same')
    return to * x * np.exp(-t / 0.015)


# 16 ô nhịp: vòng hợp âm (gốc bass MIDI, các nốt hợp âm)
HOP = {'Am': (45, [57, 60, 64]), 'Dm': (50, [57, 62, 65]), 'E7': (52, [56, 59, 62, 64]),
       'C': (48, [55, 60, 64]), 'G': (43, [55, 59, 62]), 'F': (41, [57, 60, 65])}
VONG = ['Am', 'Am', 'Dm', 'Am', 'F', 'G', 'E7', 'E7',
        'Am', 'Dm', 'G', 'C', 'F', 'Dm', 'E7', 'Am']
# giai điệu organ tự sáng tác (nốt MIDI, số phách) – mỗi ô 4 phách
GIAI = [(76,1.5),(74,.5),(72,1),(71,1), (69,3),(None,1),
        (74,1.5),(72,.5),(71,1),(69,1), (72,3),(None,1),
        (72,1),(74,1),(76,2), (79,1.5),(76,.5),(74,2),
        (71,1),(72,1),(74,1),(71,1), (68,3),(None,1),
        (69,1.5),(71,.5),(72,1),(74,1), (77,2),(76,1),(74,1),
        (71,2),(74,1),(79,1), (76,3),(None,1),
        (77,1.5),(76,.5),(74,1),(72,1), (74,1.5),(72,.5),(71,2),
        (68,1),(71,1),(74,1),(71,1), (69,4)]

so_o = len(VONG) + 1
y = np.zeros(int(SR * (so_o * BAR + 2)))


def dat(x, giay, to=1.0):
    a = int(giay * SR); b = min(len(y), a + len(x)); y[a:b] += to * x[:b - a]


for i, ten in enumerate(VONG):
    t0 = (i + 1) * BAR
    goc, not_ = HOP[ten]
    # bass bolero: phách 1 và "3-và" ... 4
    dat(bass(goc, 1.5 * Q), t0); dat(bass(goc + 7, 0.5 * Q), t0 + 1.5 * Q)
    dat(bass(goc + 12, Q), t0 + 2 * Q); dat(bass(goc + 7, Q), t0 + 3 * Q)
    # guitar rải móc đơn
    for j in range(8):
        dat(guitar(not_[[0, 1, 2, 1, -1, 1, 2, 1][j] % len(not_)] , Q / 2), t0 + j * Q / 2)
    # trống bolero: kick 1, conga "tum ... ta-tum"
    dat(kick(), t0)
    dat(conga(330), t0 + Q); dat(conga(250), t0 + 2.5 * Q); dat(conga(330), t0 + 3 * Q); dat(conga(250), t0 + 3.5 * Q)
    for j in range(8):
        dat(maracas(0.1 if j % 2 else 0.06), t0 + j * Q / 2)

# vào bài: guitar rải Am 1 ô
for j in range(8):
    dat(guitar([57, 60, 64, 69, 64, 60, 57, 52][j], Q / 2), j * Q / 2)
t = BAR
for m, d in GIAI:
    if m is not None:
        dat(organ(m, d * Q), t)
    t += d * Q
dat(guitar(45, 2), so_o * BAR); dat(bass(45, 2), so_o * BAR)

y = y[:int(SR * (so_o * BAR + 1.8))]
y[-SR // 2:] *= np.linspace(1, 0, SR // 2)
y = 0.89 * y / np.max(np.abs(y))
out = os.path.join(DIR, 'beat-bolero-goc.wav')
sf.write(out, y.astype(np.float32), SR)
print('xong', out, round(len(y) / SR, 1), 's')
