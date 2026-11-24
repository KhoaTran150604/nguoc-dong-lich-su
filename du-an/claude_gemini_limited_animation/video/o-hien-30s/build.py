# -*- coding: utf-8 -*-
"""Video thử 30 giây — Ở HIỀN (Nam Cao).

Mỗi câu thoại = một khung hình minh họa đúng câu đó:
  câu 1: Nhu một mình      câu 2: cả gia đình (cha, mẹ, anh, Nhu, Nhượng, em)
  câu 3: Nhu nhỏ bên trái, cả nhà bên phải      câu 4: mẹ khen, Nhu nhịn
Nền: ref/landscape/N1.png (Gemini, đã xoá logo). Nhân vật: ref/character/*.png (đã tách nền).
Giọng: ZeroTTS (huuduc). Nhạc: pad tổng hợp numpy.

Chạy:  python video/o-hien-30s/build.py   (từ thư mục claude_gemini_limited_animation)
Ra:    video/o-hien-30s/o-hien-30s.mp4
"""
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
DU = os.path.dirname(os.path.dirname(HERE))
FFMPEG = r'C:\Users\khoa.tran5\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
WORK = os.path.join(HERE, 'work')
os.makedirs(WORK, exist_ok=True)
OUT = os.path.join(HERE, 'o-hien-30s.mp4')

W, H, FPS = 1280, 720, 24
SR = 44100
DUR = 30.0
GY = int(H * 0.90)                  # mặt đất sân: chân nhân vật đặt ở đây
FONT = r'C:\Windows\Fonts\arial.ttf'
FONT_B = r'C:\Windows\Fonts\arialbd.ttf'
CHAR_DIR = os.path.join(DU, 'ref', 'character')

# ── Lời kể: mỗi câu = một khung minh họa ──
NARR = [
    'Đây là Nhu. Một đứa trẻ sinh ra đã biết nhịn.',
    'Nhu là con gái một gia đình đông con. Nhưng trong nhà ấy, Nhu là đứa được coi là hiền nhất.',
    'Mẹ bảo phải nhường anh, nhường em. Và Nhu lại nhường.',
    'Người ta khen là ngoan, và không ai nghĩ đến việc cái ngoan ấy được trả giá bằng gì.',
]
TITLE = 'Ở HIỀN'
SUB_END = 'Nam Cao · Ở hiền'

# ── Cảnh cho từng câu: (nhân vật, tâm x theo khung, chiều cao theo khung) ──
SCENES = [
    [('nhu', 0.50, 0.50)],                                                     # câu 1: Nhu một mình
    [('cha', 0.10, 0.46), ('me', 0.24, 0.46), ('anh', 0.38, 0.44),
     ('nhu', 0.52, 0.50), ('nhuong', 0.66, 0.44), ('em', 0.82, 0.34)],         # câu 2: cả gia đình
    [('nhu', 0.18, 0.50), ('me', 0.42, 0.46), ('anh', 0.62, 0.44),
     ('nhuong', 0.82, 0.44)],                                                  # câu 3: Nhu bên trái, cả nhà liệt kê bên phải
    [('me', 0.36, 0.46), ('nhu', 0.62, 0.50)],                                 # câu 4: mẹ khen, Nhu nhịn
]
# file trong ref/character (tên có dấu, lấy theo tiền tố để tránh lỗi unicode)
CAST_FILE = {'nhu': 'nhu_final', 'me': 'me_nhu', 'cha': 'ong_gia', 'anh': 'anh_trai_khi_lon',
             'nhuong': 'nhuong_emgai', 'em': 'em_nh'}
# nhãn trên đầu nhân vật
LABEL = {'nhu': 'Nhu', 'me': 'Mẹ', 'cha': 'Bố', 'anh': 'Anh trai', 'nhuong': 'Em gái', 'em': 'Em trai'}
# ảnh Nhu nền xanh dương, các ảnh còn lại nền xanh lá
BLUE_BG = {'nhu'}


def find_char(key):
    pref = CAST_FILE[key]
    for n in sorted(os.listdir(CHAR_DIR)):
        if n.lower().startswith(pref.lower()) and n.lower().endswith('.png'):
            return os.path.join(CHAR_DIR, n)
    raise FileNotFoundError(key)


def voices():
    cache = os.path.join(WORK, 'voice5.npz')
    if os.path.exists(cache):
        z = np.load(cache)
        return [z['v%d' % i] for i in range(len(NARR))]
    from zerotts import ZeroTTS, normalize_vi_text
    tts = ZeroTTS.from_pretrained('zeroweight-ai/ZeroTTS')
    sr = tts.sample_rate
    outs = []
    for i, text in enumerate(NARR):
        np.random.seed(11)
        a = tts.synthesize(normalize_vi_text(text), voice='huuduc', cfg_scale=1.0).reshape(-1).astype(np.float32)
        idx = np.where(np.abs(a) > 0.012)[0]
        if idx.size:
            a = a[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.08 * sr)]
        a = signal.resample_poly(a, SR, sr).astype(np.float32)
        outs.append(a)
        print('  câu %d: %.2fs' % (i + 1, a.size / SR), flush=True)
    np.savez(cache, **{'v%d' % i: v for i, v in enumerate(outs)})
    return outs


def make_audio(vs):
    n = int(DUR * SR)
    narr = np.zeros(n, np.float32)
    starts = []
    t = 4.2
    for v in vs:
        s = int(t * SR)
        narr[s:s + v.size] += v
        starts.append(t)
        t += v.size / SR + 0.6
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    pad = np.zeros(n, np.float32)
    seg = n // len(chords)
    tt = np.arange(seg) / SR
    for k, ch in enumerate(chords):
        w = sum(np.sin(2 * np.pi * f * tt) for f in ch) / len(ch)
        env = np.minimum(1, tt / 1.2) * np.minimum(1, (seg / SR - tt) / 1.5)
        pad[k * seg:(k + 1) * seg] += (0.22 * w * env).astype(np.float32)
    fade = np.minimum(1, np.arange(n) / (1.0 * SR)) * np.minimum(1, (n - np.arange(n)) / (2.0 * SR))
    mix = np.clip((narr + pad * 0.5) * fade, -0.98, 0.98)
    path = os.path.join(WORK, 'audio.wav')
    sf.write(path, mix, SR, subtype='PCM_16')
    return path, starts


def load_char(key):
    """Đọc ảnh nhân vật, tách nền xanh lá / xanh dương, xoá bóng xanh và logo sao Gemini."""
    im = Image.open(find_char(key)).convert('RGBA')
    px = np.asarray(im).astype(np.int16)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    if key in BLUE_BG:
        # nền xanh dương đậm (g thấp) — không đụng tới áo xanh nhạt
        mask = (b - r > 90) & (b > 140) & (g < 150)
    else:
        mask = (g - np.maximum(r, b) > 60)       # nền xanh lá và bóng xanh dưới chân
    alpha = np.where(mask, 0, 255).astype(np.uint8)
    nw, nhh = im.size
    alpha[int(nhh * 0.85):, int(nw * 0.78):] = 0  # logo sao Gemini
    im.putalpha(Image.fromarray(alpha))
    return im.crop(im.getbbox())


def prep_art():
    bg = Image.open(os.path.join(DU, 'ref', 'landscape', 'N1.png')).convert('RGB')
    bw, bh = bg.size
    box = (int(bw * 0.87), int(bh * 0.77), bw, bh)   # xoá logo sao Gemini góc phải dưới
    dx = int(bw * 0.12)
    bg.paste(bg.crop((box[0] - dx, box[1], box[2] - dx, box[3])), box[:2])
    bg = bg.resize((W, H), Image.LANCZOS)
    sprites = {}
    for scene in SCENES:
        for key, _, hf in scene:
            if (key, hf) not in sprites:
                im = load_char(key)
                th = int(H * hf)
                sprites[(key, hf)] = im.resize((int(im.width * th / im.height), th), Image.LANCZOS)
    return bg, sprites


def label(img, text, cx, ybottom):
    """Nhãn tên nằm trên đầu nhân vật."""
    d = ImageDraw.Draw(img, 'RGBA')
    f = ImageFont.truetype(FONT_B, 24)
    tw = d.textlength(text, font=f)
    x0, y0 = cx - tw / 2 - 12, ybottom - 40
    d.rounded_rectangle((x0, y0, x0 + tw + 24, ybottom), radius=10, fill=(255, 250, 235, 235), outline=(60, 40, 30, 255), width=2)
    d.text((cx - tw / 2, y0 + 5), text, font=f, fill=(40, 28, 22, 255))


def caption(img, text, y):
    d = ImageDraw.Draw(img, 'RGBA')
    f = ImageFont.truetype(FONT, 30)
    maxw = W - 160
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        tryline = (cur + ' ' + w_).strip()
        if d.textlength(tryline, font=f) <= maxw:
            cur = tryline
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    bh = 48 * len(lines) + 24
    top = y - bh // 2
    d.rounded_rectangle((60, top, W - 60, top + bh), radius=14, fill=(248, 240, 222, 235), outline=(60, 40, 30, 255), width=3)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, top + 12 + i * 48), ln, font=f, fill=(40, 28, 22, 255))


FIRST = {}                                  # nhân vật xuất hiện lần đầu ở cảnh nào
for _i, _scene in enumerate(SCENES):
    for _key, _, _ in _scene:
        FIRST.setdefault(_key, _i)


def scene_start_time(i, starts):
    return 3.4 if i == 0 else starts[i] - 0.6   # nhân vật bắt đầu đi vào trước khi đọc câu


def scene_index(t, starts):
    idx = 0
    for i in range(len(starts)):
        if t >= scene_start_time(i, starts):
            idx = i
    return idx


def frame(bg, sprites, t, starts, vs, end_alpha):
    if t < 3.4:
        img = Image.new('RGB', (W, H), (14, 12, 16))
        d = ImageDraw.Draw(img)
        f = ImageFont.truetype(FONT_B, 96)
        tw = d.textlength(TITLE, font=f)
        a = max(0.0, min(1.0, min((t - 0.2) / 0.8, (3.2 - t) / 0.6)))
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text(((W - tw) / 2, H / 2 - 60), TITLE, font=f, fill=(244, 232, 200, int(255 * a)))
        img = Image.alpha_composite(img.convert('RGBA'), layer).convert('RGB')
    else:
        img = bg.copy()
        si = scene_index(t, starts)
        t0 = scene_start_time(si, starts)
        for k, (key, cx, hf) in enumerate(SCENES[si]):
            sp = sprites[(key, hf)]
            # đi vào từ mép khung gần nhất, ease-out, lần lượt cách nhau 0.2s
            enter = t0 + 0.2 * k
            p = min(1.0, max(0.0, (t - enter) / 1.4))
            e = 1 - (1 - p) ** 3
            tx = cx * W
            sx = -sp.width / 2 if cx < 0.5 else W + sp.width / 2
            x_c = sx + (tx - sx) * e
            walking = p < 1.0
            bob = int((4 if walking else 2) * np.sin(2 * np.pi * (2.5 if walking else 0.9) * t + k))
            top = GY - sp.height + bob
            img.paste(sp, (int(x_c - sp.width / 2), top), sp)
            # tên chỉ hiện lúc giới thiệu lần đầu, vài giây sau khi nhân vật đứng yên
            if si == FIRST[key] and 1.4 <= t - enter < 6.0:
                label(img, LABEL[key], int(x_c), top - 6)
        # không có phụ đề: lời kể đã có giọng đọc (có thể bật lại bằng caption() nếu cần)
    if end_alpha > 0:
        black = Image.new('RGB', (W, H), (14, 12, 16))
        img = Image.blend(img, black, min(1.0, end_alpha))
        if end_alpha > 0.6:
            d = ImageDraw.Draw(img)
            f = ImageFont.truetype(FONT_B, 54)
            tw = d.textlength(SUB_END, font=f)
            d.text(((W - tw) / 2, H / 2 - 30), SUB_END, font=f, fill=(244, 232, 200))
    return img


def render(bg, sprites, starts, vs):
    ff = [FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
          '-i', os.path.join(WORK, 'audio.wav'),
          '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20',
          '-c:a', 'aac', '-b:a', '160k', '-t', str(DUR), '-shortest', OUT]
    p = subprocess.Popen(ff, stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        t = k / FPS
        end_alpha = (t - 27.0) / 1.0 if t >= 27.0 else 0.0
        img = frame(bg, sprites, t, starts, vs, end_alpha)
        p.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    print('xong:', OUT, flush=True)


if __name__ == '__main__':
    print('• Giọng ZeroTTS…', flush=True)
    vs = voices()
    audio, starts = make_audio(vs)
    print('• Nền + nhân vật…', flush=True)
    bg, sprites = prep_art()
    print('• Dựng khung + ghép…', flush=True)
    render(bg, sprites, starts, vs)
