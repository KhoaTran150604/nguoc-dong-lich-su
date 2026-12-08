# -*- coding: utf-8 -*-
"""Giọng kể cho từng khung của kich-ban/o_hien_<OHIEN_BAN>.py (mặc định v5).

Giọng chốt 28/11: **Đức Trí** (VieNeu-TTS, chạy CPU, xem voice/CHON-GIONG.md). Edge NamMinh giữ làm dự phòng.
Kể chuyện: Đức Trí tốc độ gốc. Khung bình luận chủ kênh (bl): Thiện Minh, tốc độ thường (chốt 28/11).
Đệm ở work/giong-<engine>/<id>.npy; đổi lời/tốc độ thì tự đọc lại.

VieNeu chỉ có trong venv %USERPROFILE%\\venvs\\vieneu → tạo giọng bằng python của venv đó:
  %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe video/o-hien-v4/giong.py            → mọi khung
  %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe video/o-hien-v4/giong.py HOOK M C1  → chỉ các phần này (hoặc mã khung C7-2)
  ... giong.py --lai C7-2   → đọc lại khung bị lỗi (lặp đuôi…); soát bằng python work/quet_lap.py C7-2
dung.py (python thường) chỉ đọc đệm.
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time

import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.dirname(os.path.dirname(HERE))
SR = 44100

ENGINE = 'vieneu'                       # 'vieneu' (Đức Trí, chốt 28/11) | 'edge' (NamMinh, dự phòng)
VIENEU_GIONG = 'Đức Trí'                # giọng kể chuyện
VIENEU_GIONG_BL = 'Thiện Minh'          # giọng chủ kênh (khung bình luận), chốt 28/11
VIENEU_BL = 1.0                         # chủ kênh nói tốc độ thường (28/11 bỏ nhanh 10%)
EDGE_GIONG = 'vi-VN-NamMinhNeural'

WORK = os.path.join(HERE, 'work', 'giong-' + ENGINE)
EDGE_TTS = os.path.join(os.environ.get('USERPROFILE', ''), 'venvs', 'vieneu', 'Scripts', 'edge-tts.exe')
FFMPEG = r'C:\Users\khoa.tran5\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe'


def nap_kich_ban():
    spec = importlib.util.spec_from_file_location('kb', os.path.join(DU, 'kich-ban', 'o_hien_%s.py' % os.environ.get('OHIEN_BAN', 'v5')))
    kb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kb)
    return kb


def giong_cua(r):
    return VIENEU_GIONG_BL if r.get('bl') else VIENEU_GIONG


def toc_do(r):
    if ENGINE == 'vieneu':
        return VIENEU_BL if r.get('bl') else 1.0
    return '+0%' if r.get('bl') else '-10%'


def loi_doc(r):
    """Bỏ ngoặc «» và ký hiệu đọc không được trước khi đưa vào TTS."""
    t = r['loi']
    for a, b in (('«', ''), ('»', ''), ('…', '... '), (':))', '')):
        t = t.replace(a, b)
    return ' '.join(t.split())


def _ma(r):
    khoa = '%s|%s|%s|%s' % (loi_doc(r), toc_do(r), ENGINE, giong_cua(r) if ENGINE == 'vieneu' else EDGE_GIONG)
    return hashlib.md5(khoa.encode('utf-8')).hexdigest()[:10]


# ---------- VieNeu (Đức Trí) ----------
_tts = None


def _vieneu(text, toc, giong=VIENEU_GIONG):
    global _tts
    try:
        from vieneu import Vieneu
        import librosa
    except ImportError:
        raise SystemExit('Thiếu giọng VieNeu trong đệm – chạy giong.py bằng %USERPROFILE%\\venvs\\vieneu\\Scripts\\python.exe')
    if _tts is None:
        _tts = Vieneu()
    a = np.asarray(_tts.infer(text, voice=giong), np.float32)    # 48 kHz
    if toc != 1.0:
        a = librosa.effects.time_stretch(a, rate=toc)
    return librosa.resample(a, orig_sr=48000, target_sr=SR).astype(np.float32)


# ---------- Edge (NamMinh, dự phòng) ----------
def _edge(text, rate, lan_thu):
    exe = EDGE_TTS if os.path.exists(EDGE_TTS) else 'edge-tts'
    with tempfile.TemporaryDirectory() as tmp:
        mp3 = os.path.join(tmp, 'a.mp3')
        for lan in range(lan_thu):                        # Edge hay trả NoAudioReceived chập chờn
            p = subprocess.run([exe, '--voice', EDGE_GIONG, '--rate=' + rate, '--text', text,
                                '--write-media', mp3], capture_output=True)
            if p.returncode == 0:
                break
            time.sleep(3 * (lan + 1))
        else:
            raise RuntimeError('Edge TTS lỗi: %s' % text[:60])
        raw = subprocess.run([FFMPEG, '-v', 'error', '-i', mp3, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                             check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def _doc_edge(r):
    """Trả (mảng, ghep). Đọc NGUYÊN ĐOẠN; bất đắc dĩ mới ghép từng câu (đánh dấu để lần sau đọc lại)."""
    try:
        return _cat(_edge(loi_doc(r), toc_do(r), 7)), False
    except RuntimeError:
        print('  ! %s: Edge từ chối cả đoạn, tạm ghép từng câu' % r['id'])
        cau = [c.strip() + '.' for c in loi_doc(r).replace('!', '.').replace('?', '?.').split('.') if c.strip()]
        cau = [c.replace('?.', '?') for c in cau]
        nghi = np.zeros(int(0.35 * SR), np.float32)
        return np.concatenate(sum([[_cat(_edge(c, toc_do(r), 5)), nghi] for c in cau], [])[:-1]), True


def _cat(a):
    """Cắt lặng đầu/cuối; ngưỡng thấp + chừa 60ms để không cụt phụ âm đầu."""
    idx = np.where(np.abs(a) > 0.006)[0]
    return a[max(0, idx[0] - int(0.06 * SR)): idx[-1] + int(0.12 * SR)] if idx.size else a


def doc(r):
    """Mảng float32 mono SR của khung r (đọc từ đệm, thiếu thì tạo)."""
    os.makedirs(WORK, exist_ok=True)
    npy = os.path.join(WORK, r['id'] + '.npy')
    meta = os.path.join(WORK, r['id'] + '.json')
    if os.path.exists(npy) and os.path.exists(meta):
        m = json.load(open(meta, encoding='utf-8'))
        if m.get('ma') == _ma(r) and not m.get('ghep'):
            return np.load(npy)
    if ENGINE == 'vieneu':
        a, ghep = _cat(_vieneu(loi_doc(r), toc_do(r), giong_cua(r))), False
    else:
        a, ghep = _doc_edge(r)
        time.sleep(1.5)                                             # giãn nhịp gọi để Edge đỡ chặn
    np.save(npy, a)
    json.dump(dict(ma=_ma(r), loi=loi_doc(r), toc_do=toc_do(r), engine=ENGINE, giay=round(a.size / SR, 2), ghep=ghep),
              open(meta, 'w', encoding='utf-8'), ensure_ascii=False)
    return a


if __name__ == '__main__':
    kb = nap_kich_ban()
    lai = '--lai' in sys.argv                  # --lai C7-2 ... : xoá đệm, đọc lại (VieNeu lấy mẫu ngẫu nhiên → bản mới khác)
    phan = set(a for a in sys.argv[1:] if a != '--lai')
    tong = 0.0
    for r in kb.ROWS:
        if phan and r['phan'] not in phan and r['id'] not in phan:
            continue
        if lai:
            for duoi in ('.npy', '.json'):
                f = os.path.join(WORK, r['id'] + duoi)
                if os.path.exists(f):
                    os.remove(f)
        a = doc(r)
        tong += a.size / SR
        print('%-6s %5.2fs  %s' % (r['id'], a.size / SR, loi_doc(r)[:70]))
    print('tổng giọng %.1fs' % tong)
