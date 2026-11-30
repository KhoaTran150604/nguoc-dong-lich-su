"""Nhạc cảm động tập 02 – Đôi dép cho Má: giai điệu TỰ SÁNG TÁC, tổng hợp 100% bằng numpy.
Đàn tranh rải chậm + sáo trúc + nền dây êm (pad), ngũ cung Mi thứ, 66 BPM, ~22s.
Dùng lại nhạc cụ của lam_nhac.py (chỉ lấy phần định nghĩa nhạc cụ).
    python nhac_cam_dong.py → nhac-cam-dong.wav
"""
import os
import numpy as np
import soundfile as sf

DIR = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(DIR, 'lam_nhac.py'), encoding='utf-8').read().split('# ---------- giai điệu')[0]
exec(_src)                                                    # SR, hz, dan_tranh, sao_truc, bass, rng …

BPM_ = 66
Q = 60 / BPM_                                                 # 1 phách (giây)


def pad(ms, dai, to=0.10):
    """nền dây êm: vài sóng lệch nhẹ, vào chậm, ra chậm."""
    n = int(SR * dai); t = np.arange(n) / SR
    y = np.zeros(n)
    for m in ms:
        for lech in (-0.12, 0.0, 0.12):
            f = hz(m) * 2 ** (lech / 12)
            y += np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)
    env = np.clip(t / 1.2, 0, 1) * np.clip((dai - t) / 1.2, 0, 1)
    return to * y * env / (len(ms) * 3)


HOP = [  # (gốc bass, hợp âm pad) – mỗi hợp âm 4 phách
    (40, (52, 59, 64, 67)), (36, (52, 55, 60, 64)), (43, (55, 59, 62, 67)), (38, (50, 57, 62, 66)),
    (40, (52, 59, 64, 67)), (36, (52, 55, 60, 64)), (38, (50, 57, 62, 66)), (40, (52, 59, 64, 71))]
SAO = [  # (nốt, số phách) – giai điệu sáo, vào từ ô 2
    (None, 4),
    (71, 1.5), (69, 0.5), (67, 2), (64, 3), (67, 1),
    (69, 1.5), (71, 0.5), (74, 2), (71, 2), (69, 2),
    (67, 1.5), (64, 0.5), (62, 2), (64, 4),
    (69, 1.5), (71, 0.5), (67, 2), (64, 6)]

so_phach = 4 * len(HOP) + 4
tranh = np.zeros(int(SR * (so_phach * Q + 3))); sao = np.zeros_like(tranh); nen = np.zeros_like(tranh)


def dat(buf, x, giay):
    a = int(giay * SR); b = min(len(buf), a + len(x)); buf[a:b] += x[:b - a]


for i, (r, hop) in enumerate(HOP):
    t0 = i * 4 * Q
    dat(nen, pad(hop, 4 * Q + 1.2), t0)
    dat(nen, bass(r, 4 * Q, 0.35), t0)
    for j, m in enumerate((hop[0] + 12, hop[1] + 12, hop[2] + 12, hop[3] + 12, hop[2] + 12, hop[1] + 12, hop[2] + 12, hop[3] + 12)):
        dat(tranh, dan_tranh(m, Q, 0.16 if j else 0.22), t0 + j * Q / 2)
t = 0.0
for m, d in SAO:
    if m is not None:
        dat(sao, sao_truc(m, d * Q, 0.30), t)
    t += d * Q
cuoi = len(HOP) * 4 * Q                                       # kết: tranh gảy hợp âm Mi thứ
for k, m in enumerate((52, 59, 64, 67, 71)):
    dat(tranh, dan_tranh(m, 3.0, 0.22), cuoi + k * 0.09)
dat(nen, pad((52, 59, 64, 67), 4.0), cuoi)


def vang(x, dai=2.2, uot=0.30):
    n = int(SR * dai)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (dai / 5)); ir /= np.sqrt(np.sum(ir ** 2))
    nfft = 1 << (len(x) + n - 1).bit_length()
    return x + uot * np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]


trai = vang(tranh * 1.0 + sao * 0.75 + nen)
phai = vang(tranh * 0.8 + sao * 1.0 + nen)
st = np.stack([trai, phai], axis=1)[:int((cuoi + 3.2) * SR)]
st[-int(SR * 1.5):] *= np.linspace(1, 0, int(SR * 1.5))[:, None]
st = 0.89 * st / np.max(np.abs(st))
out = os.path.join(DIR, 'nhac-cam-dong.wav')
sf.write(out, st.astype(np.float32), SR)
print('xong', out, round(len(st) / SR, 1), 's')
