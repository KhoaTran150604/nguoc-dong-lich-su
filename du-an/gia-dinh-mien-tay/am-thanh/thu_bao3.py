"""Giọng Bảo = số 4 (Minh Triết) nhưng RÕ CHỮ hơn – bước 1 (venv vieneu): đọc giọng gốc (chưa đổi cao độ/tốc độ),
temperature thấp (0.5–0.7 = đọc chắc chữ hơn), nhiều bản để chọn.
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe thu_bao3.py → thu-bao3/raw_<câu>_<nhiệt>_<k>.wav
Bước 2: python ghep_bao3.py
"""
import os
import numpy as np
import soundfile as sf
import librosa
from vieneu import Vieneu

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thu-bao3')
os.makedirs(OUT, exist_ok=True)
CAU = {'a': 'Vô, vô! Leo rank Tinh Anh nghen, đi gank cho đàng hoàng!',
       'b': 'Lỗi kỹ thuật! Hai ván đó, nháp thôi! Tao chấp tụi bây, cho vui á!'}
t = Vieneu()
for kc, cau in CAU.items():
    for nt in (0.5, 0.6, 0.7):
        for k in range(4):
            y = np.asarray(t.infer(cau, voice='Minh Triết', temperature=nt), dtype=np.float32).flatten()
            sf.write(os.path.join(OUT, f'raw_{kc}_{int(nt * 10)}_{k}.wav'), librosa.effects.trim(y, top_db=38)[0], t.sample_rate)
        print('ok', kc, nt, flush=True)
print('xong')
