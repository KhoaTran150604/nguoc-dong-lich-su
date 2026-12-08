"""Thử lại giọng Bảo: trẻ hơn, nhiều năng lượng, NHANH hơn (venv vieneu).
Đọc 2 câu của Bảo, mỗi kiểu 3 bản, temperature 1.0 (lên xuống giọng nhiều hơn = sôi nổi).
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe thu_giong_bao2.py → thu-bao2/<kiểu>_<câu>_<k>.wav
Sau đó: python ghep_bao2.py
"""
import json
import os
import numpy as np
import soundfile as sf
import librosa
from vieneu import Vieneu

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thu-bao2')
os.makedirs(OUT, exist_ok=True)
KIEU = {   # kiểu → (giọng, nửa cung, tốc độ)
    'adam_2': ('Adam', 2.0, 1.20),
    'adam_3': ('Adam', 3.0, 1.25),
    'thaison_2': ('Thái Sơn', 2.0, 1.20),
    'minhtriet_2': ('Minh Triết', 2.0, 1.20),
    'ductri_3': ('Đức Trí', 3.0, 1.20),
    'myduyen_tram': ('Mỹ Duyên', -1.5, 1.20),
}
CAU = {'a': 'Vô vô! Leo rank Tinh Anh nghen, đi gank cho đàng hoàng!',
       'b': 'Lỗi kỹ thuật! Hai ván đó nháp thôi, tao chấp tụi bây cho vui á!'}

t = Vieneu()
SR = t.sample_rate
for kk, (g, st, r) in KIEU.items():
    for kc, cau in CAU.items():
        for i in range(3):
            y = np.asarray(t.infer(cau, voice=g, temperature=1.0), dtype=np.float32).flatten()
            y = librosa.effects.pitch_shift(y, sr=SR, n_steps=st)
            y = librosa.effects.time_stretch(y, rate=r)
            y, _ = librosa.effects.trim(y, top_db=38)
            sf.write(os.path.join(OUT, f'{kk}_{kc}_{i}.wav'), y, SR)
    print('ok', kk, flush=True)
json.dump({'kieu': list(KIEU), 'cau': CAU}, open(os.path.join(OUT, 'ds.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('xong')
