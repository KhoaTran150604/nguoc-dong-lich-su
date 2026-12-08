"""Tiếng hô "Một, hai, ba… DÔ!" của bàn nhậu – đọc khí thế, nhiều giọng đàn ông chồng lên nhau.
Chạy bằng python của venv vieneu:
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe tao_thoai_do.py  → thoai-01/do_*.wav
"""
import os
import numpy as np
import soundfile as sf
import librosa
from vieneu import Vieneu

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thoai-01')

# (mã, giọng, nửa cung, tốc độ, câu)
CAU = [
    ('do_dem_ba', 'Minh Triết', -1, 1.15, 'Nào! Một! Hai! Ba!'),       # Ba hô đếm
    ('do_ba', 'Minh Triết', -1, 1.1, 'DÔ!'),
    ('do_bachai', 'Đức Trí', -2, 1.1, 'DÔ!'),
    ('do_sau', 'Thái Sơn', -2, 1.1, 'DÔ!'),
    ('do_khach', 'Adam', -3, 1.1, 'DÔ!'),
    ('do_khach2', 'Minh Triết', 1, 1.1, 'DÔ!'),
]

t = Vieneu()
SR = getattr(t, 'sample_rate', None) or 24000
for ma, giong, st, r, cau in CAU:
    y = np.asarray(t.infer(cau, voice=giong), dtype=np.float32).flatten()
    if st:
        y = librosa.effects.pitch_shift(y, sr=SR, n_steps=st)
    if r != 1.0:
        y = librosa.effects.time_stretch(y, rate=r)
    y, _ = librosa.effects.trim(y, top_db=35)
    sf.write(os.path.join(OUT, ma + '.wav'), y, SR)
    print('ok', ma, round(len(y) / SR, 2))
