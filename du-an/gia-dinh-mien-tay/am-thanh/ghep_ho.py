"""Chấm các bản hô (Whisper: đọc đúng chữ), thêm CAO TRÀO cho bản tốt rồi ghép file nghe thử.
Cao trào (không đổi cao độ, không chồng lớp → không bị rè robot):
  - nói nhanh hơn 7% · to dần từ vế đầu tới vế cuối · nhấn +4 dB ở mỗi tiếng "dô"/"uống"
  - hơi khàn kiểu hô (bão hoà nhẹ) · đẩy nhẹ độ rõ · chút vang phòng ngắn cho sống
    python ghep_ho.py → nghe-thu-ho.mp3  (+ thu-ho/xl_<mã>.wav, thu-ho/xl_<mã>.json mốc dô/uống)
"""
import difflib
import json
import os
import subprocess
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import resample_poly, fftconvolve
from faster_whisper import WhisperModel
import tron_am as TA

DIR = os.path.dirname(os.path.abspath(__file__))
TH = os.path.join(DIR, 'thu-ho')
SR = TA.SR
TOC = 1.07
m = WhisperModel('small', device='cpu', compute_type='int8')


def gon(s):
    return ''.join(ch for ch in s.lower() if ch.isalnum() or ch == ' ').split()


def nghe(y):
    y16 = resample_poly(y, 1, 3).astype(np.float32)
    pad = 0.5
    seg, _ = m.transcribe(np.concatenate([np.zeros(int(16000 * pad), np.float32), y16]), language='vi', word_timestamps=True)
    return [(w.word, w.start - pad, w.end - pad) for s in seg for w in s.words]


def moc_nhan(cau, tu):
    """mốc (bắt đầu, kết thúc) của các tiếng 'dô'/'uống' – dóng câu chuẩn với chữ Whisper nghe được."""
    chuan = gon(cau); nghe_ = [gon(w)[0] if gon(w) else '' for w, _, _ in tu]
    sm = difflib.SequenceMatcher(None, chuan, nghe_)
    map_ = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            map_[a + k] = b + k
    out = []
    for i, w in enumerate(chuan):
        if w in ('dô', 'uống'):
            j = map_.get(i)
            if j is None:          # không dóng được: lấy chữ gần nhất theo tỉ lệ vị trí
                j = min(len(tu) - 1, round(i / max(1, len(chuan) - 1) * (len(tu) - 1)))
            out.append((tu[j][1], tu[j][2], w))
    return out


def cao_trao(y, nhan):
    y = TA.loc(y, 'highpass', 90)
    y = librosa.effects.time_stretch(y, rate=TOC)
    nhan = [(a / TOC, b / TOC, w) for a, b, w in nhan]
    n = len(y); t = np.arange(n) / SR
    g = 0.72 + 0.28 * t / t[-1]                                  # to dần
    for a, b, _ in nhan:                                          # nhấn tiếng dô / uống
        i0, i1 = int(max(0, a - 0.02) * SR), int(min(t[-1], b + 0.06) * SR)
        w = np.ones(max(1, i1 - i0)); f = min(len(w) // 3, int(0.02 * SR))
        if f > 0:
            w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
        g[i0:i1] *= 1 + 0.6 * w
    y = y * g
    y = y + 0.3 * TA.loc(y, 'bandpass', [2000, 5000])
    y = y / (np.max(np.abs(y)) + 1e-9)
    y = np.tanh(2.0 * y) / np.tanh(2.0)                           # khàn nhẹ kiểu hô
    ir = np.random.default_rng(1).standard_normal(int(0.12 * SR)) * np.exp(-np.arange(int(0.12 * SR)) / (0.03 * SR))
    y = y + 0.12 * fftconvolve(y, ir / np.sqrt(np.sum(ir ** 2)), mode='full')[:len(y)]
    return (y / np.max(np.abs(y)) * 0.9).astype(np.float32), nhan


ds = json.load(open(os.path.join(TH, 'ds.json'), encoding='utf-8'))
cham = []
for ma, cau in ds:
    y = TA.doc(os.path.join(TH, ma + '.wav'))
    tu = nghe(y)
    d = difflib.SequenceMatcher(None, gon(' '.join(w for w, _, _ in tu)), gon(cau)).ratio()
    cham.append((d, ma, cau, tu))
cham.sort(key=lambda x: -x[0])
# chọn 6 bản: ưu tiên điểm cao, mỗi giọng tối đa 2 bản cho đa dạng
chon, dem = [], {}
for d, ma, cau, tu in cham:
    g = ma.split('_')[0]
    if dem.get(g, 0) < 2 and len(chon) < 6:
        chon.append((d, ma, cau, tu)); dem[g] = dem.get(g, 0) + 1
phan = []
for i, (d, ma, cau, tu) in enumerate(chon, 1):
    y, nhan = cao_trao(TA.doc(os.path.join(TH, ma + '.wav')), moc_nhan(cau, tu))
    sf.write(os.path.join(TH, f'xl_{ma}.wav'), y, SR)
    json.dump([[a, b, w] for a, b, w in nhan], open(os.path.join(TH, f'xl_{ma}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    phan += [TA.lam_ro(TA.doc(os.path.join(TH, f'nhan_{i}.wav')), 0.10), np.zeros(int(0.35 * SR), np.float32),
             y * 0.9, np.zeros(int(1.0 * SR), np.float32)]
    print(f'{i}. {ma:18s} {d:.2f}  {" ".join(w.strip() for w, _, _ in tu)}')
wav = os.path.join(DIR, 'nghe-thu-ho.wav')
y = np.concatenate(phan); sf.write(wav, y / np.max(np.abs(y)) * 0.9, SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5', '-b:a', '192k',
                wav[:-4] + '.mp3'], check=True)
os.remove(wav)
json.dump([ma for _, ma, _, _ in chon], open(os.path.join(TH, 'thu-tu.json'), 'w'))
print('xong')
