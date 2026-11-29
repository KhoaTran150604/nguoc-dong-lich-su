"""Hàm trộn âm dùng chung cho tập 01: làm rõ giọng, tiếng hô "DÔ!" nhiều người, tiếng cụng ly.
    python tron_am.py   → nghe-dau.mp3 (đoạn âm thanh 0–17s để nghe thử)
"""
import os
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import resample_poly, butter, sosfilt

DIR = os.path.dirname(os.path.abspath(__file__))
TH = os.path.join(DIR, 'thoai-01')
SOUND = os.path.join(DIR, '..', '..', 'claude_gemini_limited_animation', 'voice', 'sound')
SR = 48000


def doc(f):
    y, sr = sf.read(f, dtype='float32')
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR); y = resample_poly(y, SR // g, sr // g).astype(np.float32)
    return y


def loc(y, kieu, f):
    return sosfilt(butter(4, f, kieu, fs=SR, output='sos'), y).astype(np.float32)


def lam_ro(y, rms=0.20):
    """giọng rõ hơn: bỏ ù dưới 110 Hz, đẩy dải 2–5 kHz (độ rõ phụ âm), nén nhẹ cho đều, chuẩn độ lớn."""
    y = loc(y, 'highpass', 100)
    y = y + 0.3 * loc(y, 'bandpass', [2500, 5000])            # đẩy nhẹ độ rõ (đẩy mạnh nghe gắt, rè)
    y = y / (np.max(np.abs(y)) + 1e-9)
    y = np.tanh(1.5 * y) / np.tanh(1.5)                       # nén mềm vừa phải
    return (y * rms / (np.sqrt(np.mean(y ** 2)) + 1e-9)).astype(np.float32)


def ho_do():
    """'DÔ!' cả bàn: kéo dài tiếng 'Dô' của Ba rồi chồng 5 bản lệch cao độ + lệch thời gian."""
    goc = doc(os.path.join(TH, '01_do_ba.wav'))
    goc = librosa.effects.time_stretch(goc, rate=0.5)          # 'Dôôô' dài gấp đôi
    out = np.zeros(int(1.2 * SR), np.float32)
    for st, tre, vol in [(0, 0.0, 1.0), (-3, 0.03, 0.9), (-1.5, 0.05, 0.8), (2, 0.02, 0.7), (-5, 0.07, 0.7)]:
        y = librosa.effects.pitch_shift(goc, sr=SR, n_steps=st) if st else goc
        i = int(tre * SR); out[i:i + len(y)] += y[:len(out) - i] * vol
    return lam_ro(out, 0.30)


def cung_ly():
    """tiếng 2 ly thủy tinh cụng nhau: vài hoạ âm cao tắt nhanh + tiếng 'cách' ngắn."""
    t = np.arange(int(0.9 * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in
            [(2350, 1.0, 0.25), (3480, 0.6, 0.18), (5120, 0.4, 0.10), (6900, 0.25, 0.06)])
    r = np.random.default_rng(3)
    y[:int(0.006 * SR)] += r.standard_normal(int(0.006 * SR)) * 0.8
    return (y * 0.22).astype(np.float32)


def nhac(mix, ten, tu, t0, t1, vol, vol_nho, ducks, mo=0.05, tat=1.0):
    """chèn nhạc vào [t0,t1], nhỏ lại (vol_nho) trong các khoảng ducks=[(a,b)]."""
    from scipy.ndimage import uniform_filter1d
    y = doc(os.path.join(SOUND, ten))[int(tu * SR):][:int((t1 - t0) * SR)]
    g = np.full(len(y), vol, np.float32)
    for a, b in ducks:
        g[max(0, int((a - t0) * SR)):max(0, int((b - t0) * SR))] = vol_nho
    g = uniform_filter1d(g, int(0.2 * SR))
    g[:int(mo * SR)] *= np.linspace(0, 1, int(mo * SR))
    g[-int(tat * SR):] *= np.linspace(1, 0, int(tat * SR))
    i = int(t0 * SR); mix[i:i + len(y)] += y * g


HAY_VANG_LOI = 'markub - hãy vâng lời.mp3'

# đoạn đầu: (giây, file thoại) – cảnh vào tiệc 0–6s, ngồi vào bàn 6s (tắt nhạc), "Một hai ba DÔ" ~6.4s
DEM, DO = 6.4, 8.15
DAU = [(DEM, '01_dem'), (11.0, '02_ngoai'), (13.7, '02_bao'), (15.6, '03_bao')]


def tron_dau(mix):
    nhac(mix, HAY_VANG_LOI, 92.0, 0.0, 6.6, 0.42, 0.42, [], mo=0.05, tat=0.9)   # tắt hẳn khi ngồi vào bàn
    for t0, f in DAU:
        y = lam_ro(doc(os.path.join(TH, f + '.wav')))
        i = int(t0 * SR); mix[i:i + len(y)] += y
    y = ho_do(); i = int(DO * SR); mix[i:i + len(y)] += y
    y = cung_ly(); i = int((DO + 0.12) * SR); mix[i:i + len(y)] += y


if __name__ == '__main__':
    mix = np.zeros(17 * SR, np.float32)
    tron_dau(mix)
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.95
    wav = os.path.join(DIR, 'nghe-dau.wav'); sf.write(wav, mix, SR)
    import subprocess
    out = os.path.join(DIR, 'nghe-dau.mp3')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5', '-b:a', '192k', out], check=True)
    os.remove(wav); print(out)
