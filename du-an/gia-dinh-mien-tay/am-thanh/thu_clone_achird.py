"""Nhân bản giọng Achird (Gemini) vào VieNeu để tạo câu mới offline, không tốn lượt API.
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe thu_clone_achird.py → thu-gemini/clone_*.wav
"""
import os
import numpy as np
import soundfile as sf
from vieneu import Vieneu

DIR = os.path.dirname(os.path.abspath(__file__))
TG = os.path.join(DIR, 'thu-gemini')
t = Vieneu()
t.add_voice('Achird', os.path.join(TG, 'thuong_Achird.wav'), denoise=False)

CAU = [
    ('clone_cau_cu', 'Dạ, con no rồi Ngoại! Để con vô phòng chơi một ván thôi, xíu con ra liền hà.'),  # câu gốc để so
    ('clone_cau_moi', 'Vô, vô! Leo rank Tinh Anh nghen, đi gank cho đàng hoàng!'),
    ('clone_la', 'Á! Bớ người ta! Con lỡ tay mà!'),
]
for ma, cau in CAU:
    for k, nt in enumerate((0.8, 1.0)):
        y = np.asarray(t.infer(cau, voice='Achird', temperature=nt), dtype=np.float32).flatten()
        sf.write(os.path.join(TG, f'{ma}_t{k}.wav'), y, t.sample_rate)
        print('ok', ma, nt)
