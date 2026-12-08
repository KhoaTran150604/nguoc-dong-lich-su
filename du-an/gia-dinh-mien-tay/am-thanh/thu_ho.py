"""Tạo nhiều bản tiếng hô nhậu MỘT NGƯỜI (venv vieneu): nhiều cách viết câu × giọng × độ "bay" khi đọc.
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe thu_ho.py  → thu-ho/*.wav
Sau đó: python ghep_ho.py (chấm + thêm cao trào + ghép file nghe thử).
"""
import json
import os
import numpy as np
import soundfile as sf
import librosa
from vieneu import Vieneu

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thu-ho')
os.makedirs(OUT, exist_ok=True)

CAU = {   # các cách viết: dấu câu/chữ hoa ảnh hưởng nhịp + nhấn của máy đọc
    'a': 'Nào! Một, hai, ba, dô! Hai, ba, dô! Hai, ba, uống!',
    'b': 'Một hai ba, dô! Hai ba, dô! Hai ba, uống luôn!',
    'c': 'Anh em ơi! Một, hai, ba, dô! Hai, ba, dô! Hai, ba, uống nè!',
}
GIONG = {'ductri': 'Đức Trí', 'adam': 'Adam', 'thaison': 'Thái Sơn', 'minhtriet': 'Minh Triết'}
NHIET = [0.8, 1.0]          # 1.0 = đọc "bay" hơn, lên xuống giọng nhiều hơn

t = Vieneu()
SR = t.sample_rate
ds = []
for kc, cau in CAU.items():
    for kg, g in GIONG.items():
        for nt in NHIET:
            ma = f'{kg}_{kc}_{int(nt * 10)}'
            y = np.asarray(t.infer(cau, voice=g, temperature=nt), dtype=np.float32).flatten()
            y, _ = librosa.effects.trim(y, top_db=38)
            sf.write(os.path.join(OUT, ma + '.wav'), y, SR)
            ds.append((ma, cau))
            print('ok', ma, flush=True)
json.dump(ds, open(os.path.join(OUT, 'ds.json'), 'w', encoding='utf-8'), ensure_ascii=False)
for i in range(1, 7):
    y = np.asarray(t.infer(f'Số {i}.', voice='Đức Trí'), dtype=np.float32).flatten()
    sf.write(os.path.join(OUT, f'nhan_{i}.wav'), librosa.effects.trim(y, top_db=38)[0], SR)
print('xong')
