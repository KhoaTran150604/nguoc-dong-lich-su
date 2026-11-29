"""Ghép file nghe thử giọng: mỗi nhóm 1 mp3, trước mỗi bản có giọng đọc "Số n".
Mỗi lựa chọn có 2 bản → Whisper chọn bản đọc rõ hơn. Nhóm 'ho' (tiếng hô nhậu) được chồng thêm 3 lớp lệch cao độ cho ra tiếng cả bàn.
    python ghep_thu_giong.py → nghe-thu-giong-ho.mp3, -bao.mp3, -mai.mp3
"""
import difflib
import json
import os
import subprocess
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
import tron_am as TA

DIR = os.path.dirname(os.path.abspath(__file__))
TG = os.path.join(DIR, 'thu-giong')
DS = json.load(open(os.path.join(TG, 'ds.json'), encoding='utf-8'))
SR = TA.SR
m = WhisperModel('small', device='cpu', compute_type='int8')


def gon(s):
    return ''.join(ch for ch in s.lower() if ch.isalnum() or ch == ' ').split()


def diem(y, cau):
    y16 = resample_poly(y, 1, 3).astype(np.float32)
    seg, _ = m.transcribe(np.concatenate([np.zeros(8000, np.float32), y16, np.zeros(8000, np.float32)]), language='vi')
    nghe = ' '.join(s.text for s in seg)
    return difflib.SequenceMatcher(None, gon(nghe), gon(cau)).ratio(), nghe.strip()


def dong_ca(y):
    """cả bàn hô theo: chồng 3 bản lệch cao độ (không kéo giãn thời gian nên không bị đứt tiếng)."""
    out = np.zeros(len(y) + int(0.1 * SR), np.float32)
    for st, tre, vol in [(0, 0.0, 1.0), (-2.5, 0.025, 0.55), (1.5, 0.045, 0.45), (-4.5, 0.06, 0.45)]:
        z = librosa.effects.pitch_shift(y, sr=SR, n_steps=st) if st else y
        i = int(tre * SR); out[i:i + len(z)] += z
    return out


for nhom, ds in DS['nhom'].items():
    cau = DS['cau'][nhom]
    phan, bao_cao = [], []
    for i, ma in enumerate(ds, 1):
        tot = max((diem(TA.doc(os.path.join(TG, f'{ma}_{k}.wav')), cau) + (k,) for k in range(2)), key=lambda x: x[0])
        y = TA.doc(os.path.join(TG, f'{ma}_{tot[2]}.wav'))
        if nhom == 'ho':
            y = dong_ca(y)
        sf.write(os.path.join(TG, f'chon_{ma}.wav'), y, SR)
        phan += [TA.lam_ro(TA.doc(os.path.join(TG, f'nhan_{i}.wav')), 0.12), np.zeros(int(0.35 * SR), np.float32),
                 TA.lam_ro(y), np.zeros(int(1.0 * SR), np.float32)]
        bao_cao.append(f'{i}. {ma:22s} {tot[0]:.2f}  {tot[1]}')
    wav = os.path.join(DIR, f'nghe-thu-giong-{nhom}.wav')
    y = np.concatenate(phan); sf.write(wav, y / np.max(np.abs(y)) * 0.9, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5', '-b:a', '192k',
                    wav[:-4] + '.mp3'], check=True)
    os.remove(wav)
    print(nhom); print('\n'.join(bao_cao))
