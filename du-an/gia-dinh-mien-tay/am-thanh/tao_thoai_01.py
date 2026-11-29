"""Thoại tập 01 – Hội ăn lẹ (VieNeu-TTS, giọng miền Nam).
Bước 1 (venv vieneu): tạo N bản mỗi câu → thoai-01/takes/<mã>_<k>.wav
    %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe tao_thoai_01.py [mã ...]
Bước 2 (python thường, có faster-whisper): chấm độ rõ, chọn bản tốt nhất → thoai-01/<mã>.wav
    python chon_thoai.py
Con nít lồng bằng giọng NỮ miền Nam nâng nhẹ 1–2 nửa cung (nâng 5–6 nửa cung làm méo, nghe không ra chữ).
"""
import json
import subprocess
import os
import sys
import numpy as np
import soundfile as sf
import librosa

DIR = os.path.dirname(os.path.abspath(__file__))
TAKES = os.path.join(DIR, 'thoai-01', 'takes')

# vai → (giọng gốc, nửa cung, tốc độ)  |  hoặc (giọng, 'bộ lọc ffmpeg', temperature)
VAI = {
    'ba': ('Minh Triết', 0, 1.05),
    'bac_hai': ('Đức Trí', -1, 1.0),
    'sau': ('Thái Sơn', -1, 1.05),
    'khach': ('Adam', -1, 1.05),
    'ngoai': ('Thục Đoan', -1, 0.95),
    'bao': ('Minh Triết', 'atempo=1.12,rubberband=pitch=1.0595:pitchq=quality:formant=preserved', 0.6),  # số 5: nhanh 12% + cao 1 nửa cung, giữ âm sắc (rõ chữ)
    'cu': ('Kim Thanh', 2, 1.05),
    'ti': ('Mỹ Duyên', 2, 1.05),
    'mai': ('Thùy Dung', 1.5, 1.05),               # Số 6 người dùng chọn
    'teo': ('Thục Đoan', 1.5, 1.05),
}

# (mã file, vai, câu đọc cho TTS, câu chuẩn để chấm)
CAU = [
    ('01_dem', 'ba', 'Nào anh em! Một, hai, ba!', 'nào anh em một hai ba'),
    ('01_do_ba', 'ba', 'Dô!', 'dô'), ('01_do_bachai', 'bac_hai', 'Dô!', 'dô'),
    ('01_do_sau', 'sau', 'Dô!', 'dô'), ('01_do_khach', 'khach', 'Dô!', 'dô'),
    ('02_ngoai', 'ngoai', 'Từ từ mấy đứa, mắc nghẹn bây giờ!', 'từ từ mấy đứa mắc nghẹn bây giờ'),
    ('02_bao', 'bao', 'Dạ, con no rồi Ngoại!', 'dạ con no rồi ngoại'),
    ('03_bao', 'bao', 'Vô phòng! Vô phòng!', 'vô phòng vô phòng'),
    ('04_bao', 'bao', 'Vô, vô! Leo rank Tinh Anh nghen, đi gank cho đàng hoàng!', 'vô vô leo rank tinh anh nghen đi gank cho đàng hoàng'),
    ('07_cu', 'cu', 'En su hả?!', 'en su hả'), ('07_ti', 'ti', 'En su hả?!', 'en su hả'),
    ('07_mai', 'mai', 'En su hả?!', 'en su hả'), ('07_teo', 'teo', 'En su hả?!', 'en su hả'),
    ('09_cu', 'cu', 'Trời ơi, lại En su nữa hả?', 'trời ơi lại en su nữa hả'),
    ('10b_bao', 'bao', 'Lỗi kỹ thuật! Hai ván đó, nháp thôi! Tao chấp tụi bây, cho vui á!',
     'lỗi kỹ thuật hai ván đó nháp thôi tao chấp tụi bây cho vui á'),
    ('11_teo', 'teo', 'Trời đất, En su lần thứ ba hả?!', 'trời đất en su lần thứ ba hả'),
    ('11_cu', 'cu', 'Quýnh nó đi tụi bây!', 'quýnh nó đi tụi bây'), ('11_mai', 'mai', 'Quýnh nó đi!', 'quýnh nó đi'),
    ('12_bao', 'bao', 'Á! Bớ người ta! Con lỡ tay mà!', 'á bớ người ta con lỡ tay mà'),
]
N = int(os.environ.get('SO_BAN', 3))

if __name__ == '__main__':
    from vieneu import Vieneu
    os.makedirs(TAKES, exist_ok=True)
    chi = set(sys.argv[1:])
    t = Vieneu()
    SR = getattr(t, 'sample_rate', None) or 24000
    for ma, vai, cau, _ in CAU:
        if chi and ma not in chi:
            continue
        giong, st, r = VAI[vai]
        for k in range(N):
            if isinstance(st, str):   # vai xử lý bằng bộ lọc ffmpeg (rubberband: đổi cao độ ít nhoè chữ hơn librosa)
                y = np.asarray(t.infer(cau, voice=giong, temperature=r), dtype=np.float32).flatten()
                tmp, f = os.path.join(TAKES, '_tmp.wav'), os.path.join(TAKES, f'{ma}_{k}.wav')
                sf.write(tmp, librosa.effects.trim(y, top_db=38)[0], SR)
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', st, f], check=True)
                os.remove(tmp)
                continue
            y = np.asarray(t.infer(cau, voice=giong, temperature=0.7), dtype=np.float32).flatten()
            if st:
                y = librosa.effects.pitch_shift(y, sr=SR, n_steps=st)
            if r != 1.0:
                y = librosa.effects.time_stretch(y, rate=r)
            y, _ = librosa.effects.trim(y, top_db=38)
            sf.write(os.path.join(TAKES, f'{ma}_{k}.wav'), y, SR)
        print('ok', ma, flush=True)
    json.dump({m: c for m, _, _, c in CAU}, open(os.path.join(TAKES, 'chuan.json'), 'w', encoding='utf-8'), ensure_ascii=False)
