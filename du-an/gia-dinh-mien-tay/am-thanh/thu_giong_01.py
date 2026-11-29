"""Nghe thử giọng tập 01: tiếng hô nhậu + các lựa chọn giọng cho Bảo và Mai (venv vieneu).
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe thu_giong_01.py → thu-giong/*.wav
Sau đó: python ghep_thu_giong.py → nghe-thu-giong-*.mp3 (có giọng đọc số thứ tự trước mỗi bản)
"""
import json
import os
import numpy as np
import soundfile as sf
import librosa
from vieneu import Vieneu

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thu-giong')
os.makedirs(OUT, exist_ok=True)

HO = 'Một, hai, ba, dô! Hai, ba, dô! Hai, ba, uống!'
CAU_BAO = 'Vô vô! Leo rank Tinh Anh nghen, đi gank cho đàng hoàng!'
CAU_MAI = 'Trời ơi, lại En su nữa hả? Quýnh nó đi!'

NHOM = {   # nhóm → [(mã, giọng, nửa cung)]; câu theo nhóm
    'ho': [('ho_minhtriet', 'Minh Triết', 0), ('ho_ductri', 'Đức Trí', 0), ('ho_thaison', 'Thái Sơn', 0), ('ho_adam', 'Adam', -1)],
    'bao': [('bao_adam', 'Adam', 0), ('bao_adam_cao', 'Adam', 2), ('bao_thaison_cao', 'Thái Sơn', 3),
            ('bao_minhtriet_cao', 'Minh Triết', 3), ('bao_kimthanh_tram', 'Kim Thanh', -2), ('bao_thuydung_tram', 'Thùy Dung', -2)],
    'mai': [('mai_myduyen', 'Mỹ Duyên', 0), ('mai_myduyen_cao', 'Mỹ Duyên', 1.5), ('mai_kimthanh', 'Kim Thanh', 0),
            ('mai_kimthanh_cao', 'Kim Thanh', 1.5), ('mai_thuydung', 'Thùy Dung', 0), ('mai_thuydung_cao', 'Thùy Dung', 1.5)],
}
CAU = {'ho': HO, 'bao': CAU_BAO, 'mai': CAU_MAI}

t = Vieneu()
SR = t.sample_rate
for nhom, ds in NHOM.items():
    for ma, giong, st in ds:
        for k in range(2):
            y = np.asarray(t.infer(CAU[nhom], voice=giong, temperature=0.7), dtype=np.float32).flatten()
            if st:
                y = librosa.effects.pitch_shift(y, sr=SR, n_steps=st)
            y, _ = librosa.effects.trim(y, top_db=38)
            sf.write(os.path.join(OUT, f'{ma}_{k}.wav'), y, SR)
        print('ok', ma, flush=True)
for i in range(1, 7):   # nhãn đọc số thứ tự
    y = np.asarray(t.infer(f'Số {i}.', voice='Đức Trí'), dtype=np.float32).flatten()
    sf.write(os.path.join(OUT, f'nhan_{i}.wav'), librosa.effects.trim(y, top_db=38)[0], SR)
json.dump({'nhom': {n: [m for m, _, _ in d] for n, d in NHOM.items()}, 'cau': CAU},
          open(os.path.join(OUT, 'ds.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('xong')
