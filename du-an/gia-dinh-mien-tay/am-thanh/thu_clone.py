"""Clone một giọng mẫu (người đã đồng ý) vào VieNeu rồi đọc vài câu thử.
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe thu_clone.py <mẫu.wav> <thư mục ra> [--luu Tên]
--luu Tên: lưu giọng vĩnh viễn vào file giọng của VieNeu (dùng lại bằng voice='Tên').
"""
import os
import sys
import numpy as np
import soundfile as sf
from vieneu import Vieneu

mau, out = sys.argv[1], sys.argv[2]
luu = sys.argv[sys.argv.index('--luu') + 1] if '--luu' in sys.argv else None
os.makedirs(out, exist_ok=True)
t = Vieneu()
ten = luu or 'mau_thu'
t.add_voice(ten, mau, denoise=True, save=bool(luu))

CAU = [
    ('1_thuong', 'Dạ, con no rồi Ngoại! Để con vô phòng chơi một ván thôi, xíu con ra liền hà.'),
    ('2_la', 'Á! Bớ người ta! Con lỡ tay mà!'),
    ('3_nan_ni', 'Má ơi, cho con chơi thêm một ván nữa thôi mà, ván này con thắng chắc luôn á!'),
]
for ma, cau in CAU:
    for k, nt in enumerate((0.8, 1.0)):
        y = np.asarray(t.infer(cau, voice=ten, temperature=nt), dtype=np.float32).flatten()
        sf.write(os.path.join(out, f'{ma}_t{k}.wav'), y, t.sample_rate)
        print('ok', ma, nt)
