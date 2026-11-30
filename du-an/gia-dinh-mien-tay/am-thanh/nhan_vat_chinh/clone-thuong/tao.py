"""Clone giọng mẫu, đọc câu nói thường (chạy bằng python venv vieneu)."""
import os, numpy as np, soundfile as sf
from vieneu import Vieneu
D = os.path.dirname(os.path.abspath(__file__))
t = Vieneu(); t.add_voice('mau', os.path.join(D, '..', 'mau-goc.wav'))
CAU = ['Má ơi, con đi học về rồi nè. Bữa nay cô cho nghỉ sớm á.',
       'Để con dọn chén phụ má, xong rồi con đi tắm luôn.',
       'Ngoại ơi, ngoại ăn cơm chưa? Con mua bánh bò cho ngoại nè.',
       'Mai thứ bảy con được nghỉ, con ở nhà trông em cho má đi chợ.']
for i, c in enumerate(CAU, 1):
    y = np.asarray(t.infer(c, voice='mau', temperature=0.8), dtype=np.float32).flatten()
    sf.write(os.path.join(D, f'cau{i}.wav'), y, t.sample_rate); print('ok', i)
