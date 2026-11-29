"""Câu hô bản số 5 (Minh Triết, temperature 1.0), tạo TỪNG VẾ riêng để ngắt nhịp rõ (venv vieneu):
    Anh em ơiii! | Một, hai, ba, dô! | Hai, ba, dô! | Hai, ba, uống!
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe thu_ho5.py → thu-ho5/<vế>_<k>.wav
Sau đó: python ghep_ho5.py
"""
import os
import numpy as np
import soundfile as sf
import librosa
from vieneu import Vieneu

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thu-ho5')
os.makedirs(OUT, exist_ok=True)
VE = {'v0': 'Anh em ơi!', 'v1': 'Một, hai, ba, dô!', 'v2': 'Hai, ba, dô!', 'v3': 'Hai, ba, uống!'}
SO = 5

t = Vieneu()
for k, cau in VE.items():
    for i in range(SO):
        y = np.asarray(t.infer(cau, voice='Minh Triết', temperature=1.0), dtype=np.float32).flatten()
        y, _ = librosa.effects.trim(y, top_db=38)
        sf.write(os.path.join(OUT, f'{k}_{i}.wav'), y, t.sample_rate)
        print('ok', k, i, flush=True)
print('xong')
