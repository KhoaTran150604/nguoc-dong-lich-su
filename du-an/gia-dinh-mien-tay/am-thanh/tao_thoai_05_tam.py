"""Thoại TẠM tập 05 "Mười con khô" (VieNeu-TTS, offline) – chỉ để canh nhịp bản thô, chưa tốn credit ElevenLabs.
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe tao_thoai_05_tam.py
→ thoai-05-tam/NN_<vai>.wav (1 bản mỗi câu). Giọng thật ElevenLabs sau khi duyệt bản thô → thoai-05/ cùng tên file.
Dì Bảy = giọng Kim Thanh hạ cao độ (giọng bà lớn tuổi) – tạm.
"""
import os
import subprocess
import numpy as np
import soundfile as sf
import librosa

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thoai-05-tam')

VAI = {
    'ma': ('Kim Thanh', 'atempo=0.95', 0.7),
    'thanh': ('Thanh', 'atempo=0.9', 0.8),
    'di_bay': ('Kim Thanh', 'rubberband=pitch=0.88:pitchq=quality:formant=preserved,atempo=0.95', 0.7),
}

CAU = [
    ('01_ma', 'Chín, mười! Mất một con là tháng này khỏi tiền tiêu vặt!'),
    ('02_thanh', 'Dạ con biết rồi Má!'),
    ('03_ma', 'Mực! Đi chỗ khác!'),
    ('04_ma', 'Mai mối lấy mười con nguyên con đó. Mười phút Má về!'),
    ('05_di_bay', 'Thanh ơi, bán chai nước mắm coi!'),
    ('06_thanh', 'Dạ có liền!'),
    ('07_thanh', 'Ba lăm ngàn nghen dì Bảy!'),
    ('08_thanh', 'Bảy, tám, chín?'),
    ('09_thanh', 'Chết rồi!'),
    ('10_thanh', 'Mười. Chuyện nhỏ!'),
    ('11_ma', 'Tám, chín, mười. Ờ, đủ. Ủa? Khô gì mà đứt ngang thẳng băng dị?'),
    ('12_thanh', 'Dạ... nắng gắt quá... khô nó nứt ra hai đó Má.'),
    ('13_ma', 'Trời đất quỷ thần ơi. Nắng gắt... mà nắng xài kéo hả con?'),
    ('14_ma', 'Còn con này... nắng tha đi hả?'),
    ('15_ma', 'Mối lấy nguyên con, con này cắt hai rồi ai lấy? Cho Mực luôn.'),
    ('16_ma', 'Một con Mực ăn, một con con cắt. Hai con, hai tháng nghen.'),
    ('17_thanh', 'Má ơiii...'),
    ('18_thanh', 'Mày dám hông?'),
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
