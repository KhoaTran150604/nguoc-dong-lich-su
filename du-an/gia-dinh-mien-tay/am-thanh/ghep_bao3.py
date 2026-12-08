"""Bước 2: chọn bản gốc rõ nhất (Whisper) mỗi câu, rồi làm trẻ + nhanh theo 3 cách để so độ rõ:
  Số 1: cách cũ (librosa đổi cao độ + tốc độ) – hay bị nhoè chữ
  Số 2: rubberband (ffmpeg) chất lượng cao, nâng cao độ + nhanh
  Số 3: rubberband giữ âm sắc (formant) – chữ chắc nhất, nghe ít "con nít" hơn
    python ghep_bao3.py → nghe-thu-bao3.mp3 (+ thu-bao3/s<n>_<câu>.wav)
"""
import difflib
import glob
import os
import subprocess
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
import tron_am as TA

DIR = os.path.dirname(os.path.abspath(__file__))
TH = os.path.join(DIR, 'thu-bao3')
SR = TA.SR
ST, TOC = 2.0, 1.18
CAU = {'a': 'vô vô leo rank tinh anh nghen đi gank cho đàng hoàng',
       'b': 'lỗi kỹ thuật hai ván đó nháp thôi tao chấp tụi bây cho vui á'}
m = WhisperModel('small', device='cpu', compute_type='int8')


def gon(s):
    return ''.join(ch for ch in s.lower() if ch.isalnum() or ch == ' ').split()


def diem(y, cau):
    y16 = resample_poly(y, 1, 3).astype(np.float32)
    seg, _ = m.transcribe(np.concatenate([np.zeros(8000, np.float32), y16]), language='vi', beam_size=5)
    return difflib.SequenceMatcher(None, gon(' '.join(s.text for s in seg)), gon(cau)).ratio()


def rubber(f_in, f_out, formant):
    af = f'rubberband=tempo={TOC}:pitch={2 ** (ST / 12):.5f}:pitchq=quality:transients=crisp:formant={formant}'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f_in, '-af', af, '-ar', str(SR), '-ac', '1', f_out], check=True)
    return TA.doc(f_out)


phan = {1: [], 2: [], 3: []}
for kc, cau in CAU.items():
    ds = [(diem(TA.doc(f), cau), f) for f in glob.glob(os.path.join(glob.escape(TH), f'raw_{kc}_*.wav'))]
    d0, f = max(ds)
    print(kc, 'bản gốc tốt nhất', os.path.basename(f), round(d0, 2))
    y = TA.doc(f)
    s1 = librosa.effects.time_stretch(librosa.effects.pitch_shift(y, sr=SR, n_steps=ST), rate=TOC)
    sf.write(os.path.join(TH, f's1_{kc}.wav'), s1, SR)
    s2 = rubber(f, os.path.join(TH, f's2_{kc}.wav'), 'shifted')
    s3 = rubber(f, os.path.join(TH, f's3_{kc}.wav'), 'preserved')
    for n, yy in ((1, s1), (2, s2), (3, s3)):
        print(f'  số {n}: {diem(yy, cau):.2f}')
        phan[n] += [TA.lam_ro(yy), np.zeros(int(0.5 * SR), np.float32)]
out = []
for n in (1, 2, 3):
    out += [TA.lam_ro(TA.doc(os.path.join(DIR, 'thu-ho', f'nhan_{n}.wav')), 0.10), np.zeros(int(0.35 * SR), np.float32)]
    out += phan[n] + [np.zeros(int(0.6 * SR), np.float32)]
wav = os.path.join(DIR, 'nghe-thu-bao3.wav')
y = np.concatenate(out); sf.write(wav, y / np.max(np.abs(y)) * 0.9, SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5', '-b:a', '192k',
                wav[:-4] + '.mp3'], check=True)
os.remove(wav); print('xong')
