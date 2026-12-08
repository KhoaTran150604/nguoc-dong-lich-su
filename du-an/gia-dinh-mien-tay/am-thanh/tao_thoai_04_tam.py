"""Thoại TẠM tập 04 "13 bậc thang" (VieNeu-TTS, offline) – chỉ để canh nhịp bản thô, chưa tốn credit ElevenLabs.
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe tao_thoai_04_tam.py
→ thoai-04-tam/NN_<vai>.wav (1 bản mỗi câu). Giọng thật ElevenLabs sau khi duyệt bản thô → thoai-04/ cùng tên file.
Tí = giọng Thanh nâng cao độ + lọc loa điện thoại 300–3400 Hz.
"""
import os
import subprocess
import numpy as np
import soundfile as sf
import librosa

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thoai-04-tam')

VAI = {
    'ma': ('Kim Thanh', 'atempo=0.95', 0.7),
    'thanh': ('Thanh', 'atempo=0.9', 0.8),
    'ti': ('Thanh', 'rubberband=pitch=1.18:pitchq=quality:formant=preserved,highpass=f=300,lowpass=f=3400,volume=1.3', 0.8),
}

CAU = [
    ('01_ti', 'Lẹ lên mậy!'),
    ('02_thanh', 'Chờ tao xíu!'),
    ('03_ma', 'Thanh! Má cắt xoài nè... học bài chưa con?'),
    ('04_thanh', 'Dạ, đang học nè Má!'),
    ('05_thanh', 'Mười ba bậc... kịp!'),
    ('06_ma', 'Ờ... học dị mới ngoan chớ.'),
    ('07_ma', 'Xoài cát nè, ăn rồi học tiếp nghen.'),
    ('08_thanh', 'Dạ, con cám ơn Má!'),
    ('09_ti', 'Thanh ơi vô lẹ! Tụi nó gánh hông nổi!'),
    ('10_ma', 'Má đẻ ra mày mà...'),
    ('11_ma', 'Để Má vô gánh giùm cho.'),
    ('12_thanh', 'Thôi xong...'),
    ('13_ma', 'Ủa... bắn cái nào dị?'),
]

if __name__ == '__main__':
    from vieneu import Vieneu
    os.makedirs(OUT, exist_ok=True)
    t = Vieneu()
    SR = getattr(t, 'sample_rate', None) or 24000
    for ma, cau in CAU:
        f = os.path.join(OUT, f'{ma}.wav')
        if os.path.exists(f):
            continue
        giong, loc, temp = VAI[ma.split('_', 1)[1]]
        y = np.asarray(t.infer(cau, voice=giong, temperature=temp), dtype=np.float32).flatten()
        tmp = os.path.join(OUT, '_tmp.wav')
        sf.write(tmp, librosa.effects.trim(y, top_db=38)[0], SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', loc, f], check=True)
        print(ma, 'xong', flush=True)
    os.remove(os.path.join(OUT, '_tmp.wav'))
