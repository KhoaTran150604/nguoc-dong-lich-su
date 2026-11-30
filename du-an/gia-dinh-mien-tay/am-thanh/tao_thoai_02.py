"""Thoại tập 02 – Đôi dép cho Má (VieNeu-TTS).
Nhân vật chính dùng giọng clone 'Thanh' (giọng người dùng, đổi tên Bảo → Thanh từ tập 02).
Bước 1 (venv vieneu): tạo N bản mỗi câu → thoai-02/takes/<mã>_<k>.wav
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe tao_thoai_02.py [mã ...]
Bước 2: python chon_thoai.py thoai-02
"""
import json
import os
import subprocess
import sys
import numpy as np
import soundfile as sf
import librosa

DIR = os.path.dirname(os.path.abspath(__file__))
TAKES = os.path.join(DIR, 'thoai-02', 'takes')

# vai → (giọng, bộ lọc ffmpeg, temperature)
VAI = {
    'ma': ('Kim Thanh', 'atempo=0.95', 0.7),
    'thanh': ('Thanh', 'atempo=0.9', 0.8),                       # clone nói nhanh → chậm 10%
    'thanh_vo': ('Thanh', 'atempo=0.82,volume=0.8', 0.8),        # lồng tiếng: chậm, nhỏ
    'ut': ('Mỹ Duyên', 'rubberband=pitch=1.12:pitchq=quality:formant=preserved,atempo=1.0', 0.7),
}

# (mã, vai, câu đọc, câu chuẩn để chấm)
CAU = [
    ('00_ma', 'ma', 'Nguyễn Gia Thanh! Mày giấu cái gì đó?', 'nguyễn gia thanh mày giấu cái gì đó'),
    ('01_ma', 'ma', 'Còn mang được mà, mua chi cho tốn.', 'còn mang được mà mua chi cho tốn'),
    ('02_ma', 'ma', 'Sáu Bé thiếu hai chục... Nè, tiền ăn sáng, ăn cho no nghen.',
     'sáu bé thiếu hai chục nè tiền ăn sáng ăn cho no nghen'),
    ('02_thanh', 'thanh', 'Dạ, con biết rồi má!', 'dạ con biết rồi má'),
    ('04_ut', 'ut', 'Má ơi, tối nào anh Hai cũng lén chui vô gầm cầu thang á! Mà ảnh hổng có ăn bánh mì nữa!',
     'má ơi tối nào anh hai cũng lén chui vô gầm cầu thang á mà ảnh hổng có ăn bánh mì nữa'),
    ('04_ut2', 'ut', 'Má cho em cục kẹo nghen!', 'má cho em cục kẹo nghen'),
    ('05_thanh', 'thanh', 'Dạ... dạ, đồ chơi...', 'dạ dạ đồ chơi'),
    ('05_ma', 'ma', 'Tiền ăn sáng mà đem mua đồ chơi hả? Lên lầu! Mai hổng có tiền ăn sáng luôn!',
     'tiền ăn sáng mà đem mua đồ chơi hả lên lầu mai hổng có tiền ăn sáng luôn'),
    ('08_thanh', 'thanh_vo', 'Má mang đi, hổng sợ đứt quai nữa.', 'má mang đi hổng sợ đứt quai nữa'),
    ('09_ma', 'ma', 'Ăn sáng hết hai ổ cho Má, nghe hông!', 'ăn sáng hết hai ổ cho má nghe hông'),
    ('09_ut', 'ut', 'Sao Má khóc dị?', 'sao má khóc dị'),
    ('09_ma2', 'ma', 'Bụi... bụi vô mắt!', 'bụi bụi vô mắt'),
]
N = int(os.environ.get('SO_BAN', 4))

if __name__ == '__main__':
    from vieneu import Vieneu
    os.makedirs(TAKES, exist_ok=True)
    chi = set(sys.argv[1:])
    t = Vieneu()
    SR = getattr(t, 'sample_rate', None) or 24000
    for ma, vai, cau, _ in CAU:
        if chi and ma not in chi:
            continue
        giong, loc, temp = VAI[vai]
        for k in range(N):
            y = np.asarray(t.infer(cau, voice=giong, temperature=temp), dtype=np.float32).flatten()
            tmp, f = os.path.join(TAKES, '_tmp.wav'), os.path.join(TAKES, f'{ma}_{k}.wav')
            sf.write(tmp, librosa.effects.trim(y, top_db=38)[0], SR)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', loc, f], check=True)
            os.remove(tmp)
        print('ok', ma, flush=True)
    json.dump({m: c for m, _, _, c in CAU}, open(os.path.join(TAKES, 'chuan.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)
