# -*- coding: utf-8 -*-
"""Ghep full video dai 16:9 tu cac Short da chot.
Moi tap: [title card (giong Ma + nhac chuyen tap Spring In My Step) -> video tap (cat outro)].
Thu tu phat 02 -> 03 -> 04 -> 05, so tap = so Short.
    python ghep_full.py
-> video-dai/gia-dinh-mien-tay-tong-hop.mp4
"""
import os
import subprocess
import json

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
VIDEO = os.path.join(GOC, 'video')
CT = os.path.join(DIR, 'chuyen-tap')
SEG = os.path.join(CT, '_seg')
os.makedirs(SEG, exist_ok=True)
MUSIC = os.path.join(GOC, 'am-thanh', 'nhac', 'audio-library', 'happy', 'Silent Partner - Spring In My Step.mp3')
OUT = os.path.join(DIR, 'gia-dinh-mien-tay-tong-hop.mp4')

# Thu tu phat theo view cao nhat = Tap 1. (so Short, file video, giay cat outro o cuoi)
# So tap moi da nam trong PNG title/nen va cau giong (render voi --so tuong ung).
EP = [
    (5, 'muoi-con-kho.mp4', 1.6),       # Tap 01 (22K view)
    (4, 'muoi-ba-bac.mp4', 1.8),        # Tap 02 (12K)
    (3, 'ma-kiem-ra.mp4', 2.0),         # Tap 03 (5.1K)
    (2, 'doi-dep-cho-ma-v3.mp4', 0.0),  # Tap 04 (3.5K, khong co outro)
    (6, 'mai-ton-dot.mp4', 1.5),        # Tap 05 (moi, chua co view -> de cuoi)
]

VENC = ['-r', '24', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
        '-preset', 'slow', '-video_track_timescale', '12288']
AENC = ['-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '192k']


def dur(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'json', path], capture_output=True, text=True)
    return float(json.loads(r.stdout)['format']['duration'])


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        print('LOI:', ' '.join(str(a) for a in args[:6]), '...')
        print(p.stderr[-1500:])
        raise SystemExit(1)


segs = []
for tap, vid, trim in EP:
    title = os.path.join(DIR, 'title-noi-tap%02d.png' % tap)
    nen = os.path.join(DIR, 'nen-tap%02d.png' % tap)
    voi = os.path.join(CT, 'tap%02d-ten.mp3' % tap)
    ep = os.path.join(VIDEO, vid)
    vd = dur(voi)
    cardD = max(3.9, round(0.52 + vd + 0.7, 2))     # du dai de khong cut giong
    keep = round(dur(ep) - trim, 3)
    fo = round(cardD - 0.5, 2)

    # --- Title segment ---
    ts = os.path.join(SEG, 'title%02d.mp4' % tap)
    fc_t = (
        "[0:v]scale=1920:1080,setsar=1,fps=24,trim=0:%s,setpts=PTS-STARTPTS[v];"
        "[1:a]atrim=0:%s,asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
        "afade=t=in:st=0:d=0.15,afade=t=out:st=%s:d=0.5,volume=0.4[m];"
        "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=520|520,volume=1.35[vo];"
        "[m][vo]amix=inputs=2:normalize=0:duration=longest,"
        "atrim=0:%s,asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[a]"
        % (cardD, cardD, fo, cardD)
    )
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', title, '-i', MUSIC, '-i', voi,
         '-filter_complex', fc_t, '-map', '[v]', '-map', '[a]', *VENC, *AENC, ts])

    # --- Episode segment (Short 9:16 vao giua nen nhoe) ---
    es = os.path.join(SEG, 'ep%02d.mp4' % tap)
    fc_e = (
        "[1:v]scale=608:1080,setsar=1[c];[0:v]scale=1920:1080,setsar=1[bg];"
        "[bg][c]overlay=656:0,fps=24,trim=0:%s,setpts=PTS-STARTPTS[v];"
        "[1:a]atrim=0:%s,asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[a]"
        % (keep, keep)
    )
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', nen, '-i', ep,
         '-filter_complex', fc_e, '-map', '[v]', '-map', '[a]', *VENC, *AENC, es])

    segs += [ts, es]
    print('Short %02d: card %.2fs  video %.2fs (cat %.1fs)' % (tap, cardD, keep, trim), flush=True)

# --- Concat ---
lst = os.path.join(SEG, 'list.txt')
with open(lst, 'w', encoding='utf-8') as f:
    for s in segs:
        f.write("file '%s'\n" % s.replace('\\', '/'))
run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
     '-c', 'copy', '-movflags', '+faststart', OUT])
print('TONG:', round(dur(OUT), 1), 's ->', OUT)
