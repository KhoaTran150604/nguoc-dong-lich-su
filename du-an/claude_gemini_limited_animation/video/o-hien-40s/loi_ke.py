# -*- coding: utf-8 -*-
"""Lời kể clip ~40s Ở HIỀN: 3 cảnh, mỗi câu một dòng để canh chuyển động theo giọng.

Giọng kể: Edge TTS vi-VN-NamMinhNeural, rate -10%, không hạ tông (chốt 26/11/2026).
Chạy:  python video/o-hien-40s/loi_ke.py   → work/voice.npz + in thời lượng từng câu.
"""
import os
import subprocess
import sys
import tempfile
import time

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'work')
os.makedirs(WORK, exist_ok=True)
CACHE = os.path.join(WORK, 'voice_namminh.npz')
SR = 44100
GIONG = 'vi-VN-NamMinhNeural'
TOC_DO = '-10%'
EDGE_TTS = os.path.join(os.environ.get('USERPROFILE', ''), 'venvs', 'vieneu', 'Scripts', 'edge-tts.exe')

# (cảnh, mã câu, lời)
LINES = [
    ('A', 'a1', 'Ở một làng quê miền Bắc, có một gia đình đông con, nhà chẳng giàu có gì.'),
    ('A', 'a2', 'Trong đám con ấy, có một cô bé tên Nhu.'),
    ('A', 'a3', 'Nhu không khóc, không đòi, nên cả nhà ai cũng bảo: Nhu hiền nhất.'),
    ('H', 'b1', 'Mà đã hiền, thì phải nhường.'),
    ('H', 'b2a', 'Mỗi lần mẹ đi chợ về,'),
    ('B', 'b2b', 'anh em xúm cả vào cái rổ, còn Nhu đứng ngoài.'),
    ('B', 'b3', 'Mẹ bảo: con phải nhường anh. Nhu nhường.'),
    ('B', 'b4', 'Rồi đến phần của em, Nhu cũng nhường nốt.'),
    ('C', 'c1', 'Người ta khen Nhu ngoan.'),
    ('C', 'c2', 'Chỉ có điều, chẳng ai nghĩ xem cái ngoan ấy, Nhu phải trả bằng gì.'),
]


def voices():
    """Giọng từng câu; câu nào đã có trong work/voice.npz thì giữ (chỉ đọc câu mới/đổi)."""
    out = {}
    if os.path.exists(CACHE):
        z = np.load(CACHE)
        out = {k: z[k] for k in z.files}
    thieu = [(k, t) for _, k, t in LINES if k not in out]
    if not thieu:
        return {k: out[k] for _, k, _ in LINES}
    exe = EDGE_TTS if os.path.exists(EDGE_TTS) else 'edge-tts'
    with tempfile.TemporaryDirectory() as tmp:
        for key, text in thieu:
            mp3 = os.path.join(tmp, key + '.mp3')
            for lan in range(5):                      # Edge hay trả NoAudioReceived chập chờn
                r = subprocess.run([exe, '--voice', GIONG, '--rate=' + TOC_DO, '--text', text,
                                    '--write-media', mp3], capture_output=True)
                if r.returncode == 0:
                    break
                time.sleep(4 * (lan + 1))
            else:
                raise RuntimeError('Edge TTS lỗi câu %s: %s' % (key, r.stderr.decode('utf-8', 'replace')[-300:]))
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 'f32le', '-ac', '1',
                                  '-ar', str(SR), '-'], check=True, capture_output=True).stdout
            a = np.frombuffer(raw, np.float32).copy()
            idx = np.where(np.abs(a) > 0.012)[0]
            if idx.size:
                a = a[max(0, idx[0] - int(0.02 * SR)): idx[-1] + int(0.08 * SR)]
            out[key] = a
            np.savez(CACHE, **out)
    return out


if __name__ == '__main__':
    vs = voices()
    tong = 0.0
    for scene, key, text in LINES:
        d = vs[key].size / SR
        tong += d
        print('%s %s %5.2fs  %s' % (scene, key, d, text))
    print('Tổng giọng: %.2fs' % tong)
