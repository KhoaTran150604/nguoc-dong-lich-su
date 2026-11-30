"""Chấm độ rõ các bản thoại bằng Whisper (so chữ nghe được với câu chuẩn), chọn bản tốt nhất → thoai-01/<mã>.wav
    python chon_thoai.py [thoai-02]   (chạy sau tao_thoai_01.py)
"""
import difflib
import glob
import json
import os
import shutil
import sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

DIR = os.path.dirname(os.path.abspath(__file__))
THU = sys.argv[1] if len(sys.argv) > 1 else 'thoai-01'
TAKES = os.path.join(DIR, THU, 'takes')
CHUAN = json.load(open(os.path.join(TAKES, 'chuan.json'), encoding='utf-8'))


def gon(s):
    return ''.join(ch for ch in s.lower() if ch.isalnum() or ch == ' ').split()


m = WhisperModel('small', device='cpu', compute_type='int8')
bao_cao = []
for ma, chuan in CHUAN.items():
    tot = None
    for f in sorted(glob.glob(os.path.join(glob.escape(TAKES), f'{ma}_*.wav'))):
        y, sr = sf.read(f, dtype='float32')
        y = y if y.ndim == 1 else y.mean(1)
        y16 = resample_poly(y, 16000, sr).astype(np.float32)
        y16 = np.concatenate([np.zeros(8000, np.float32), y16, np.zeros(8000, np.float32)])
        seg, _ = m.transcribe(y16, language='vi', beam_size=5)
        nghe = ' '.join(s.text for s in seg)
        diem = difflib.SequenceMatcher(None, gon(nghe), gon(chuan)).ratio()
        if tot is None or diem > tot[0]:
            tot = (diem, f, nghe)
    if tot:
        shutil.copy(tot[1], os.path.join(DIR, THU, ma + '.wav'))
        bao_cao.append(f'{ma:14s} {tot[0]:.2f}  nghe: {tot[2].strip()}')
print('\n'.join(bao_cao))
