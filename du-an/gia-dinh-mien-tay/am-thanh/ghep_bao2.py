"""Chọn bản rõ nhất mỗi kiểu giọng Bảo (Whisper) rồi ghép file nghe thử 'Số 1..6'.
    python ghep_bao2.py → nghe-thu-giong-bao2.mp3 (+ thu-bao2/chon_<kiểu>_<câu>.wav)
"""
import difflib
import glob
import json
import os
import shutil
import subprocess
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
import tron_am as TA

DIR = os.path.dirname(os.path.abspath(__file__))
TH = os.path.join(DIR, 'thu-bao2')
SR = TA.SR
m = WhisperModel('small', device='cpu', compute_type='int8')
ds = json.load(open(os.path.join(TH, 'ds.json'), encoding='utf-8'))


def gon(s):
    return ''.join(ch for ch in s.lower() if ch.isalnum() or ch == ' ').split()


def diem(f, cau):
    y16 = resample_poly(TA.doc(f), 1, 3).astype(np.float32)
    seg, _ = m.transcribe(np.concatenate([np.zeros(8000, np.float32), y16]), language='vi')
    return difflib.SequenceMatcher(None, gon(' '.join(s.text for s in seg)), gon(cau)).ratio()


phan = []
for i, kk in enumerate(ds['kieu'], 1):
    phan += [TA.lam_ro(TA.doc(os.path.join(DIR, 'thu-ho', f'nhan_{i}.wav')), 0.10), np.zeros(int(0.35 * SR), np.float32)]
    dd = []
    for kc, cau in ds['cau'].items():
        tot = max(glob.glob(os.path.join(glob.escape(TH), f'{kk}_{kc}_*.wav')), key=lambda f: diem(f, cau))
        shutil.copy(tot, os.path.join(TH, f'chon_{kk}_{kc}.wav'))
        dd.append(round(diem(tot, cau), 2))
        phan += [TA.lam_ro(TA.doc(tot)), np.zeros(int(0.5 * SR), np.float32)]
    phan.append(np.zeros(int(0.6 * SR), np.float32))
    print(i, kk, dd)
wav = os.path.join(DIR, 'nghe-thu-giong-bao2.wav')
y = np.concatenate(phan); sf.write(wav, y / np.max(np.abs(y)) * 0.9, SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5', '-b:a', '192k',
                wav[:-4] + '.mp3'], check=True)
os.remove(wav); print('xong')
