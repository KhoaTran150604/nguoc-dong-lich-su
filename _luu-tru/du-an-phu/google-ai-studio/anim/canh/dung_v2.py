"""Video v2: mỗi ảnh có chuyển động nhẹ (nhân vật nhún, lão Hạc gật đầu), máy quay zoom nhẹ,
chuyển cảnh mờ dần, nhạc nền tự tổng hợp, phụ đề."""
import json, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.io import wavfile

W, H = 1344, 756
OW, OH = 1280, 720
FPS = 25
SCENE = 5.4
FADE = 0.5
STEP = SCENE - FADE
LEAD = 0.3
N = 6
# (tâm vùng nhân vật, bán kính x/y, tâm đầu để gật)
REG = {
    1: dict(c=(720, 430), s=(300, 270), head=(670, 270)),
    2: dict(c=(740, 400), s=(300, 260), head=(690, 300)),
    3: dict(c=(640, 470), s=(420, 260), head=(800, 290)),
    4: dict(c=(660, 420), s=(300, 290), head=(700, 300)),
    5: dict(c=(700, 430), s=(440, 280), head=(900, 320)),
    6: dict(c=(800, 420), s=(330, 280), head=(800, 300)),
}
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

def warp_frame(img, r, t):
    cx, cy = r["c"]; sx, sy = r["s"]; hx, hy = r["head"]
    w = np.exp(-(((X - cx) / sx) ** 2 + ((Y - cy) / sy) ** 2) / 2)
    bob = 3.0 * np.sin(2 * np.pi * t / 2.6)          # nhún nhẹ cả nhân vật
    th = 0.025 * np.sin(2 * np.pi * t / 3.2)         # gật đầu nhẹ
    rx, ry = X - hx, Y - hy
    rr = np.sqrt(rx ** 2 + ry ** 2)
    f = np.exp(-(rr ** 2) / (2 * 120.0 ** 2))         # chỉ gật vùng đầu
    Rx = hx + np.cos(th) * rx - np.sin(th) * ry
    Ry = hy + np.sin(th) * rx + np.cos(th) * ry
    Xs = X + f * (Rx - X)
    Ys = Y + f * (Ry - Y) - bob * w
    out = np.empty((H, W, 3), np.uint8)
    for c in range(3):
        out[..., c] = ndi.map_coordinates(img[..., c], [Ys, Xs], order=1, mode="nearest")
    return out

def zoom_crop(arr, k, nframes):
    z = 1.0 + 0.04 * (k / nframes)
    cw, ch = W / z, H / z
    x0, y0 = (W - cw) / 2, (H - ch) / 2
    im = Image.fromarray(arr).crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return np.asarray(im.resize((OW, OH), Image.BILINEAR))

# 1) khung hình
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                       "-pix_fmt", "yuv420p", "-crf", "20", "tam.mp4"], stdin=subprocess.PIPE)
total_frames = 0
for i in range(1, N + 1):
    img = np.asarray(Image.open(f"canh{i}.webp").convert("RGB"))
    nf = int(SCENE * FPS)
    for k in range(nf):
        t = k / FPS
        fr = warp_frame(img, REG[i], t)
        ff.stdin.write(zoom_crop(fr, k, nf).tobytes())
        total_frames += 1
ff.stdin.close(); ff.wait()
TOTAL = round(STEP * (N - 1) + SCENE, 3)
print("frames", total_frames, "total", TOTAL)

# 2) nhạc nền tổng hợp (hợp âm nhẹ, không cần tải gì)
sr = 44100
t = np.arange(int(TOTAL * sr)) / sr
chords = [(130.8, 164.8, 196.0), (110.0, 146.8, 196.0), (174.6, 220.0, 261.6), (146.8, 196.0, 246.9)]
seg = TOTAL / len(chords)
music = np.zeros_like(t)
for n, ch in enumerate(chords):
    m = (t >= n * seg) & (t < (n + 1) * seg)
    for f in ch:
        music[m] += np.sin(2 * np.pi * f * t[m]) * 0.22
music *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t)   # rung nhẹ
env = np.minimum(1, np.minimum(t / 1.5, (TOTAL - t) / 2.0))
music = (music * env * 0.5 * 32767).astype(np.int16)
wavfile.write("nhac.wav", sr, music)

# 3) phụ đề (ASS)
meta = json.load(open("loi.json", encoding="utf-8"))
def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"
lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         "Style: Default,Arial,34,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,3,1,2,60,60,38,1",
         "", "[Events]",
         "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for k, ln in enumerate(meta["lines"]):
    st = STEP * k + LEAD
    en = st + (ln["end"] - ln["start"]) + 0.4
    lines.append(f"Dialogue: 0,{ts(st)},{ts(en)},Default,,0,0,0,,{ln['text']}")
open("phu_de.ass", "w", encoding="utf-8").write("\n".join(lines) + "\n")

# 4) ghép: phụ đề + giọng + nhạc nền
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", "tam.mp4", "-i", "loi.mp3", "-i", "nhac.wav",
       "-filter_complex",
       f"[0:v]subtitles=phu_de.ass[v];[1:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)}[ga];"
       f"[ga][2:a]amix=inputs=2:weights=1 0.45:normalize=0,atrim=duration={TOTAL}[a]",
       "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
       "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), "video_v2.mp4"]
subprocess.run(cmd, check=True)
print("xong video_v2.mp4")
