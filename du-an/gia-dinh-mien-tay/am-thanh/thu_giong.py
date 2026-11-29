import os, numpy as np, soundfile as sf, librosa
from vieneu import Vieneu
OUT = r"G:\My Drive\Key Project\[project-ai-film]2d-cartoon-master-file\du-an\gia-dinh-mien-tay\am-thanh\nghe-thu"
os.makedirs(OUT, exist_ok=True)
t = Vieneu()
# (file, giong, cau, pitch_semitone, toc_do)
DS = [
 ("ma_thuy-dung", "Thùy Dung", "Trời đất quỷ thần ơi! Gia Bảo, mày nói thiệt hông?", 0, 1.0),
 ("ma_thuc-doan", "Thục Đoan", "Trời đất quỷ thần ơi! Gia Bảo, mày nói thiệt hông?", 0, 1.0),
 ("ma_my-duyen", "Mỹ Duyên", "Trời đất quỷ thần ơi! Gia Bảo, mày nói thiệt hông?", 0, 1.0),
 ("ma_kim-thanh", "Kim Thanh", "Trời đất quỷ thần ơi! Gia Bảo, mày nói thiệt hông?", 0, 1.0),
 ("bao_adam+3", "Adam", "Dạ con biết rồi má! Chuyện nhỏ mà, để con mò pass wifi cho.", 3, 1.08),
 ("bao_thai-son+4", "Thái Sơn", "Dạ con biết rồi má! Chuyện nhỏ mà, để con mò pass wifi cho.", 4, 1.08),
 ("ba_duc-tri", "Đức Trí", "Nói nhỏ thôi, má bây nghe! Ba có thấy gì đâu.", 0, 1.0),
 ("ba_minh-triet", "Minh Triết", "Nói nhỏ thôi, má bây nghe! Ba có thấy gì đâu.", -1, 1.0),
 ("ut_kim-thanh+5", "Kim Thanh", "Má ơi, anh Hai lén chơi điện thoại! Cho em cục kẹo em hông nói.", 5, 1.05),
 ("ut_my-duyen+5", "Mỹ Duyên", "Má ơi, anh Hai lén chơi điện thoại! Cho em cục kẹo em hông nói.", 5, 1.05),
 ("ngoai_thuc-doan-2", "Thục Đoan", "Để nó ăn, con nít mà! Hồi xưa tao cũng vậy đó.", -2, 0.85),
 ("chu-sau_adam-1", "Adam", "Pass wifi hả? Dễ ợt, tên con chó nhà tao viết hoa chữ đầu, cộng năm sinh.", -1, 1.0),
 ("cu_thai-son+6", "Thái Sơn", "Anh Hai cho em cái đùi gà, em chỉ pass cho.", 6, 1.08),
]
for f, g, c, st, r in DS:
    y = t.infer(c, voice=g)
    sr = 48000
    if st: y = librosa.effects.pitch_shift(y.astype(np.float32), sr=sr, n_steps=st)
    if r != 1.0: y = librosa.effects.time_stretch(y.astype(np.float32), rate=r)
    sf.write(os.path.join(OUT, f + ".wav"), y, sr)
    print("ok", f)
