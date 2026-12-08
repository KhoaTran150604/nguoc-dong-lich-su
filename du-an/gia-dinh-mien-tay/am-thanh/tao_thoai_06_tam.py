"""Thoại TẠM tập 06 "Mái tôn dột" (VieNeu-TTS, offline) – chỉ để canh nhịp bản thô, chưa tốn credit ElevenLabs.
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe tao_thoai_06_tam.py
→ thoai-06-tam/NN_<vai>.wav (1 bản mỗi câu). Giọng thật ElevenLabs sau khi duyệt bản thô → thoai-06/ cùng tên file.
"""
import os
import subprocess
import numpy as np
import soundfile as sf
import librosa

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, 'thoai-06-tam')

VAI = {
    'ma': ('Kim Thanh', 'atempo=0.95', 0.7),
    'thanh': ('Thanh', 'atempo=0.9', 0.8),
    'di_bay': ('Kim Thanh', 'rubberband=pitch=0.88:pitchq=quality:formant=preserved,atempo=0.95', 0.7),
}

CAU = [
    ('01_ma', 'Dột ba chỗ, ba cái thau. Ướt một giọt, tối lau nguyên nhà!'),
    ('02_ma', 'Gạo vo rồi, tới giờ bấm nồi nghen!'),
    ('03_thanh', 'Dạ con biết rồi Má!'),
    ('04_thanh', 'Ba chỗ ba thau. Dễ ợt!'),
    ('05_thanh', 'Thôi xong...'),
    ('06_thanh', 'Lát đổ...'),
    ('07_thanh', 'Năm chỗ... mà sàn khô re!'),
    ('08_ma', 'Sàn khô. Giỏi!'),
    ('09_ma', 'Trời đất quỷ thần ơi! Cơm gì mà nhão như cháo dị?'),
    ('10_thanh', 'Dạ... gạo mùa mưa nó... hút nước đó Má.'),
    ('11_ma', 'Hút nước... mà gạo leo lên nóc tivi hút hả con?'),
    ('12_thanh', 'Dạ... nhưng sàn khô re mà Má! Con đâu có phạm luật!'),
    ('13_thanh', 'Để... để con cất cho Má!'),
    ('14_ma', 'Ừ. Giờ thì ướt rồi đó.'),
    ('15_ma', 'Lau xong rồi thì... con hứng thế nồi nghen.'),
    ('16_thanh', 'Má ơiii...'),
    ('17_ma', 'Nhà hay vựa thau vậy con?'),
    ('18_thanh', 'Dạ... tại con chó phá!'),
    ('19_ma', 'Luật là luật. Lau cả nhà.'),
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
