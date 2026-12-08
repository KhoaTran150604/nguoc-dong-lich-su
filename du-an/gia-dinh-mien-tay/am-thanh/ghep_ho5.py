"""Ghép câu hô bản số 5 từ từng vế (thu-ho5/): chọn bản đọc đúng nhất mỗi vế, kéo dài 'ơiii',
ngắt nhịp giữa các vế, nhấn 'dô'/'uống', to dần, khàn nhẹ + vang ngắn (không đổi cao độ).
    python ghep_ho5.py → thu-ho5/ho5.wav + ho5.json (mốc dô, dô, uống) + nghe-thu-ho5.mp3
"""
import difflib
import glob
import json
import os
import subprocess
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import resample_poly, fftconvolve
from faster_whisper import WhisperModel
import tron_am as TA

DIR = os.path.dirname(os.path.abspath(__file__))
TH = os.path.join(DIR, 'thu-ho5')
SR = TA.SR
VE = [('v0', 'Anh em ơi'), ('v1', 'Một hai ba dô'), ('v2', 'Hai ba dô'), ('v3', 'Hai ba uống')]
NGHI = [0.50, 0.32, 0.32]            # khoảng nghỉ sau mỗi vế (giây)
TO = [0.80, 0.85, 0.93, 1.0]          # to dần
KEO_OI = 2.4                          # 'ơi' dài gấp 2.4 lần
m = WhisperModel('small', device='cpu', compute_type='int8')


def gon(s):
    return ''.join(ch for ch in s.lower() if ch.isalnum() or ch == ' ').split()


def nghe(y):
    pad = 0.5
    y16 = np.concatenate([np.zeros(int(16000 * pad), np.float32), resample_poly(y, 1, 3).astype(np.float32)])
    seg, _ = m.transcribe(y16, language='vi', word_timestamps=True)
    return [(w.word, w.start - pad, w.end - pad) for s in seg for w in s.words]


def chon(k, cau):
    tot = None
    for f in sorted(glob.glob(os.path.join(glob.escape(TH), f'{k}_*.wav'))):
        y = TA.doc(f); tu = nghe(y)
        d = difflib.SequenceMatcher(None, gon(' '.join(w for w, _, _ in tu)), gon(cau)).ratio()
        if tot is None or d > tot[0]:
            tot = (d, f, y, tu)
    print(f'{k}: {os.path.basename(tot[1])} {tot[0]:.2f}  {" ".join(w.strip() for w, _, _ in tot[3])}')
    return tot[2], tot[3]


def tu_cuoi(y, tu, du_phong=0.6):
    a = tu[-1][1] if tu and len(tu) >= 2 else len(y) / SR * du_phong
    return max(0.0, min(a, len(y) / SR - 0.1))


phan, moc, t = [], [], 0.0
for i, (k, cau) in enumerate(VE):
    y, tu = chon(k, cau)
    y = TA.loc(y, 'highpass', 90)
    a = tu_cuoi(y, tu)
    if k == 'v0':                     # kéo dài nguyên âm 'ơi' (từ giữa chữ tới cuối)
        i0 = int((a + 0.08) * SR)
        duoi = librosa.effects.time_stretch(y[i0:], rate=1 / KEO_OI)
        n = len(duoi); f = int(0.25 * n)
        duoi[-f:] *= np.linspace(1, 0.3, f)
        y = np.concatenate([y[:i0], duoi])
    else:                             # nhấn chữ cuối (dô / uống) +4 dB
        g = np.ones(len(y)); i0 = int(max(0, a - 0.02) * SR); f = int(0.02 * SR)
        g[i0:] = 1.6; g[i0:i0 + f] = np.linspace(1, 1.6, f)
        y = y * g
        moc.append(t + a)
    y = y / (np.max(np.abs(y)) + 1e-9) * TO[i]
    phan.append(y); t += len(y) / SR
    if i < len(NGHI):
        phan.append(np.zeros(int(NGHI[i] * SR), np.float32)); t += NGHI[i]

y = np.concatenate(phan)
y = y + 0.3 * TA.loc(y, 'bandpass', [2000, 5000])
y = y / (np.max(np.abs(y)) + 1e-9)
y = np.tanh(2.0 * y) / np.tanh(2.0)                               # khàn nhẹ kiểu hô
ir = np.random.default_rng(1).standard_normal(int(0.12 * SR)) * np.exp(-np.arange(int(0.12 * SR)) / (0.03 * SR))
y = y + 0.12 * fftconvolve(y, ir / np.sqrt(np.sum(ir ** 2)), mode='full')[:len(y)]
y = (y / np.max(np.abs(y)) * 0.9).astype(np.float32)
sf.write(os.path.join(TH, 'ho5.wav'), y, SR)
json.dump(moc, open(os.path.join(TH, 'ho5.json'), 'w'))
print('mốc dô/dô/uống:', [round(x, 2) for x in moc], 'dài', round(len(y) / SR, 2))
mp3 = os.path.join(DIR, 'nghe-thu-ho5.mp3')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(TH, 'ho5.wav'), '-af', 'loudnorm=I=-14:TP=-1.5',
                '-b:a', '192k', mp3], check=True)
print(mp3)
