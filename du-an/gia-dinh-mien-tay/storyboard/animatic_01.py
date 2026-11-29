"""Animatic tập 01 – Hội ăn lẹ: khung storyboard (khung-02/kNN.png) + nhạc (Hãy vâng lời + Dog Park) + thoại + vài SFX tự tạo.
    python animatic_01.py → animatic-01.mp4
"""
import os
import subprocess
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

DIR = os.path.dirname(os.path.abspath(__file__))
AT = os.path.join(DIR, '..', 'am-thanh')
TH = os.path.join(AT, 'thoai-01')
SR = 48000

# (ảnh khung, bắt đầu, kết thúc)
KHUNG = [(1, 0.0, 5.0), (2, 5.0, 10.0), (3, 10.0, 11.5), (4, 11.5, 13.0), (5, 13.0, 16.5), (6, 16.5, 19.0),
         (7, 19.0, 21.0), (8, 21.0, 23.3), (9, 23.3, 27.0), (10, 27.0, 30.0), (11, 30.0, 34.0), (12, 34.0, 37.0),
         (13, 37.0, 41.5)]
TONG = KHUNG[-1][2]

# (giây, file thoại, âm lượng)
THOAI = [(2.0, '01_ba_do', 1.0), (2.05, '01_bachai_do', 0.9),
         (5.5, '02_ngoai', 1.0), (8.3, '02_bao', 1.0),
         (11.7, '03_bao', 1.0), (13.3, '04_bao', 1.0),
         (21.3, '07_cu', 0.9), (21.32, '07_ti', 0.9), (21.35, '07_mai', 0.9), (21.3, '07_teo', 0.9),
         (27.9, '09_cu', 1.0), (34.8, '11_teo', 1.0), (36.1, '11_cu', 0.9), (36.12, '11_mai', 0.9),
         (37.9, '12_bao', 1.0)]


def doc(f):
    y, sr = sf.read(f, dtype='float32')
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR); y = resample_poly(y, SR // g, sr // g).astype(np.float32)
    return y


def chuan(y, rms=0.12):
    r = np.sqrt(np.mean(y ** 2)) + 1e-9
    return np.clip(y * rms / r, -0.95, 0.95)


def tach():                       # tiếng khóa tướng tự tạo
    t = np.arange(int(0.12 * SR)) / SR
    return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.015) + 0.5 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.03)) * 0.5


def thua():                       # nhạc thua trận tự tạo: 3 nốt đi xuống, trầm
    out = []
    for f, d in ((392, 0.35), (349, 0.35), (262, 1.2)):
        t = np.arange(int(d * SR)) / SR
        y = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in [(1, 1), (2, 0.5), (3, 0.3), (0.5, 0.6)])
        out.append(y * np.minimum(1, t / 0.02) * np.exp(-t / (d * 0.8)) * 0.18)
    return np.concatenate(out)


def _loc(y, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(4, [lo, hi], 'bandpass', fs=SR, output='sos'), y).astype(np.float32)


def bop(seed):                    # cú đấm hoạt hình: "thụp" trầm tụt tần số + tiếng chát giòn ngắn
    r = np.random.default_rng(seed); n = int(0.28 * SR); t = np.arange(n) / SR
    f0 = r.uniform(130, 190)
    f = f0 * np.exp(-t / 0.05) + 45                       # tụt từ ~f0+45 xuống 45 Hz
    thup = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)
    chat = _loc(r.standard_normal(n), 1500, 5000) * np.exp(-t / 0.012) * (0.5 if seed % 2 else 0.9)
    return ((thup * 1.0 + chat * 0.8) * np.minimum(1, t / 0.002) * 0.7).astype(np.float32)


def vut(seed):                    # tiếng vút tay trước cú đấm
    r = np.random.default_rng(seed + 50); n = int(0.16 * SR); t = np.arange(n) / SR
    y = _loc(r.standard_normal(n), 600, 2500) * np.sin(np.pi * t / t[-1]) ** 2
    return (y * 0.25).astype(np.float32)


def dat(mix, y, t0, vol=1.0):
    i = int(t0 * SR); y = y[:max(0, len(mix) - i)]
    mix[i:i + len(y)] += y * vol


def main():
    mix = np.zeros(int(TONG * SR) + SR, dtype=np.float32)
    SOUND = os.path.join(DIR, '..', '..', 'claude_gemini_limited_animation', 'voice', 'sound')

    def nhac(ten, tu, t0, t1, vol, vol_nho, mo=0.3, tat=1.2, tranh=()):
        """chèn nhạc (từ giây `tu` của bài) vào [t0, t1]; nhỏ lại khi có thoại; tắt hẳn trong các khoảng `tranh`."""
        y = doc(os.path.join(SOUND, ten))[int(tu * SR):][:int((t1 - t0) * SR)]
        g = np.full(len(y), vol, dtype=np.float32)
        for a0, _, _ in THOAI:
            if t0 - 2.6 < a0 < t1:
                a, b = int((a0 - t0 - 0.2) * SR), int((a0 - t0 + 2.4) * SR)
                g[max(0, a):max(0, b)] = vol_nho
        for a0, a1 in tranh:
            g[max(0, int((a0 - t0) * SR)):max(0, int((a1 - t0) * SR))] = 0
        from scipy.ndimage import uniform_filter1d
        g = uniform_filter1d(g, int(0.25 * SR))           # lên xuống mượt
        g[:int(mo * SR)] *= np.linspace(0, 1, int(mo * SR))
        g[-int(tat * SR):] *= np.linspace(1, 0, int(tat * SR))
        dat(mix, y * g, t0)

    # đầu video (đám giỗ): "Hãy vâng lời" – lấy đoạn sung nhất của bài
    nhac('markub - hãy vâng lời.mp3', 92.0, 0.0, 10.8, 0.55, 0.20, mo=0.05, tat=1.0)
    # đoạn chạy / vô phòng / chọn tướng / quýnh: Silent Partner – Dog Park, nền nhỏ, tắt lúc nhạc thua trận
    nhac('Silent Partner - Dog Park.mp3', 0.0, 10.2, TONG, 0.38, 0.14, mo=0.4, tat=1.5,
         tranh=((23.3, 27.0), (30.0, 34.0)))
    dat(mix, bop(99) * 1.6, 11.5)   # RẦM cửa bật
    for t0, f, v in THOAI:
        dat(mix, chuan(doc(os.path.join(TH, f + '.wav'))), t0, v)
    for t0 in (16.9, 17.4, 17.9, 18.4, 19.8, 27.4, 34.3):
        dat(mix, tach(), t0, 0.8)
    dfx = doc(os.path.join(AT, 'sfx', 'defeat.wav'))      # tiếng "DEFEAT" thật trong game (clip người dùng đưa)
    for t0, dai in ((23.35, 3.6), (30.05, 3.9)):
        y = chuan(dfx[:int(dai * SR)].copy(), 0.14); m = int(0.6 * SR)
        y[-m:] *= np.linspace(1, 0, m)
        dat(mix, y, t0, 1.0)
    rr = np.random.default_rng(7); t0 = 37.2
    for k in range(11):                                   # loạt đấm nhịp không đều cho tự nhiên
        dat(mix, vut(k), t0 - 0.12, 1.0); dat(mix, bop(k), t0, 0.75)
        t0 += rr.uniform(0.26, 0.42)
    mix = mix[:int(TONG * SR)]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    wav = os.path.join(DIR, 'animatic-01.wav'); sf.write(wav, mix, SR)

    # video: ảnh tĩnh theo thời lượng (concat demuxer)
    ds = os.path.join(DIR, 'animatic-01.txt')
    with open(ds, 'w', encoding='utf-8') as fh:
        for n, a, b in KHUNG:
            fh.write(f"file 'khung-02/k{n:02d}.png'\nduration {b - a:.2f}\n")
        fh.write(f"file 'khung-02/k{KHUNG[-1][0]:02d}.png'\n")
    out = os.path.join(DIR, 'animatic-01.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', ds, '-i', wav,
                    '-vf', 'fps=24,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', out], check=True, cwd=DIR)
    print(out)


if __name__ == '__main__':
    main()
