# -*- coding: utf-8 -*-
"""TẦNG 3 — RENDERER CHUNG. Đọc 1 timeline JSON → xuất video (có GIỌNG). VIẾT 1 LẦN, mọi video dùng lại.

Không còn viết tay 700 dòng/video. Làm video mới = soạn 1 file JSON (kịch bản + động tác),
thỉnh thoảng thêm 1 hàm vào dong_tac.py nếu cần chiêu mới.

Chạy:
    python scripts/hoathinh/but/dung.py <timeline.json>
    python scripts/hoathinh/but/dung.py <timeline.json> --im-lang      # không giọng (nhanh, để soát hình)
    python scripts/hoathinh/but/dung.py <timeline.json> --canh 3       # render thử 1 cảnh

Lược đồ JSON — xem kich_ban_giao_chien.json. Mỗi phần tử "canh":
  nen       : {"kieu":"anh","file":"...png","cam":"kenburns"}  hoặc {"kieu":"code","ten":"toi"}
  dur       : giây (tối thiểu; nếu có giọng dài hơn thì cảnh tự giãn theo giọng)
  loi       : phụ đề = lời kể;  nguoi: giọng ai ('dan' người dẫn · 'ngo' · 'bat' · 'tb')
  nhan_vat  : { "ngo-khong": {"x":0.34,"h":196,"bc":"quyet","mi":"o"}, ... }  (x = tỉ lệ 0..1)
  dong_tac  : [ {"lam":"dash_clash","a":"ngo-khong","b":"bat-gioi","tai":0.4,"dur":1.8}, ... ]
              → nếu có {"lam":"noi","nv":"bat-gioi"} thì nhân vật đó NHÁY MIỆNG khớp giọng cảnh.
  tieng     : [ {"am":"clash","tai":1.0,"g":0.4} ]  cue tiếng động (clash/whoosh/thud/am/splash)
  vao       : "mo" để hoà vào cảnh trước (dissolve); mo_dur: giây (mặc định 0.4)
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

import numpy as np
from PIL import Image, ImageDraw

import fx
import am
from dong_tac import DONG_TAC

SR = am.SR
GAP = 0.25                                    # khoảng lặng cuối mỗi câu
VOICE = {'dan': 'giahuy', 'bat': 'quangminh', 'tb': 'huuduc', 'ngo': 'tiendat'}


# ───────────────────────── NỀN bằng CODE (dự phòng) ─────────────────────────
def _bg_toi(MW, MH):
    im = Image.new('RGBA', (MW, MH), (21, 17, 24, 255))
    d = ImageDraw.Draw(im)
    for i in range(0, MH, 48):
        d.line([0, i, MW, i], fill=(26, 21, 29, 255), width=1)
    return im


def _bg_phang(MW, MH, top=(224, 196, 150), bot=(206, 184, 146)):
    im = Image.new('RGBA', (MW, MH))
    px = im.load()
    for y in range(MH):
        t = y / MH
        row = tuple(round(fx.lerp(top[i], bot[i], t)) for i in range(3)) + (255,)
        for x in range(MW):
            px[x, y] = row
    return im


BG_CODE = {'toi': _bg_toi, 'phang': _bg_phang}

# cache nền ảnh (khỏi mở file mỗi khung)
_BGC = {}


def _bg_anh(path, MW, MH):
    key = (path, MW, MH)
    if key not in _BGC:
        p = path if os.path.isabs(path) else os.path.join(ROOT, path)
        _BGC[key] = fx.bg_image_cover(p, MW, MH)
    return _BGC[key]


class TT:
    """Trạng thái 1 khung — renderer dựng mới mỗi khung, động tác sửa lên nó."""
    def __init__(self, W, H, M, GY, CX):
        self.W, self.H, self.M, self.GY, self.CX = W, H, M, GY, CX
        self.nv = {}
        self.base = {}
        self.props = {}
        self.props_base = {}
        self.cam = {'shx': 0.0, 'shy': 0.0, 'zoom': 1.0}
        self.fx_truoc = []
        self.fx_sau = []
        self.sub = None


# ───────────────────────── ĐẠO CỤ (prop) ─────────────────────────
_PROP_SPR = {}


def _prop_sprite(name, spec):
    if name in _PROP_SPR:
        return _PROP_SPR[name]
    k = spec.get('kieu', 'tach')
    if k == 'tach':
        im = fx.tach_dao_cu(spec['ma'], spec.get('bc', 'quyet'), spec.get('mi', 'o'),
                            spec.get('khoa', 'vu_khi'), spec.get('h', 200))
    elif k == 'may':
        im = fx.ve_may(spec.get('w', 240))
    elif k == 'anh':
        p = spec['file'] if os.path.isabs(spec['file']) else os.path.join(ROOT, spec['file'])
        im = Image.open(p).convert('RGBA')
        if spec.get('h'):
            s = spec['h'] / im.height
            im = im.resize((max(1, round(im.width * s)), spec['h']), Image.LANCZOS)
    else:
        im = Image.new('RGBA', (10, 10), (0, 0, 0, 0))
    if spec.get('flip'):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    _PROP_SPR[name] = im
    return im


def _dat_prop(canvas, spr, x, y, scale=1.0, ang=0.0, alpha=255):
    im = spr
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if ang:
        im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        al = im.split()[3].point(lambda v: int(v * alpha / 255))
        im = im.copy()
        im.putalpha(al)
    canvas.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


# ───────────────────────── GIỌNG ─────────────────────────
def gen_voices(scenes, work):
    """Tạo giọng từng cảnh có 'loi' (ZeroTTS), cache theo nội dung. Trả list[np.array|None]."""
    items = [(c.get('loi'), c.get('nguoi', 'dan')) for c in scenes]
    sig = hashlib.md5('|'.join('%s#%s' % (t or '', w) for t, w in items).encode('utf-8')).hexdigest()
    cache = os.path.join(work, 'voices.npz')
    if os.path.exists(cache):
        try:
            z = np.load(cache, allow_pickle=True)
            if z['sig'].item() == sig:
                print('  (giọng lấy từ cache)')
                return [None if z['n%d' % i].item() else z['a%d' % i].astype(np.float32) for i in range(len(items))]
        except Exception as e:
            print('  (cache giọng hỏng, tạo lại:', e, ')')
    import scipy.signal as S
    from zerotts import ZeroTTS, normalize_vi_text
    tts = ZeroTTS.from_pretrained('zeroweight-ai/ZeroTTS')
    sr = tts.sample_rate
    outs = []
    for i, (text, who) in enumerate(items):
        if not text:
            outs.append(None)
            continue
        best = None
        for k in range(2):
            np.random.seed(11 + k)
            a = tts.synthesize(normalize_vi_text(text), voice=VOICE.get(who, 'giahuy'), cfg_scale=1.0).reshape(-1).astype(np.float32)
            idx = np.where(np.abs(a) > 0.012)[0]
            if idx.size:
                a = a[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.05 * sr)]
            if best is None or a.size > best.size:
                best = a
        a44 = S.resample_poly(best, SR, sr).astype(np.float32)
        outs.append(a44)
        print('  câu %d [%s] %.2fs' % (i + 1, who, a44.size / SR))
    try:
        d = {'sig': sig}
        for i, a in enumerate(outs):
            d['n%d' % i] = (a is None)
            d['a%d' % i] = np.zeros(1, np.float32) if a is None else a
        np.savez(cache, **d)
    except Exception as e:
        print('  (không lưu được cache giọng:', e, ')')
    return outs


def mouths_for(v, fps):
    hop = SR // fps
    rms = np.array([np.sqrt(np.mean(v[k:k + hop] ** 2)) for k in range(0, v.size, hop)])
    rms = rms / (rms.max() or 1)
    out = []
    for a in rms:
        out.append('mim' if a < 0.12 else 'o' if a < 0.34 else 'noi' if a < 0.6 else 'cuoi_mo')
    return out


# ───────────────────────── NỀN/CAMERA 1 KHUNG ─────────────────────────
def _nen_khung(nen, MW, MH, s, dur):
    if nen.get('kieu') == 'anh':
        base = _bg_anh(nen['file'], MW, MH).copy()
    else:
        base = BG_CODE.get(nen.get('ten', 'phang'), _bg_phang)(MW, MH)
    shx = shy = 0.0
    zoom = 1.0
    if nen.get('cam') == 'kenburns':
        t = fx.sm(s / dur) if dur else 0.0
        zoom = fx.lerp(1.0, nen.get('zoom', 1.08), t)
        shx = fx.lerp(0, nen.get('panx', 0), t)
        shy = fx.lerp(0, nen.get('pany', -14), t)
    return base, shx, shy, zoom


def render(timeline, outpath, work, chi_canh=None, giong=True):
    tl = timeline
    W, H = tl.get('khung', [720, 1280])
    FPS = tl.get('fps', 24)
    M = tl.get('le', 90)
    MW, MH = W + 2 * M, H + 2 * M
    GY = int(MH * tl.get('dat', 0.80))
    CX = M + W / 2

    fx.set_work(os.path.join(work, '_spr'))
    os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.dirname(outpath), exist_ok=True)
    import glob
    for old in glob.glob(os.path.join(work, 'f_*.png')):
        try:
            os.remove(old)
        except OSError:
            pass

    canhs = tl['canh']
    if chi_canh is not None:
        canhs = [canhs[chi_canh]]

    # giọng + thời lượng theo giọng
    voices = [None] * len(canhs)
    if giong:
        print('• Tạo giọng ZeroTTS…')
        try:
            voices = gen_voices(canhs, work)
        except Exception as e:
            print('  (!) Không tạo được giọng (%s) — render câm.' % e)
            giong = False

    durs = []
    for c, v in zip(canhs, voices):
        base = c['dur']
        durs.append(max(base, v.size / SR + GAP) if v is not None else base)
    nfrs = [int(round(d * FPS)) for d in durs]
    starts_f = [sum(nfrs[:i]) for i in range(len(nfrs))]
    total_f = sum(nfrs)
    total_s = total_f / FPS
    print('• Tổng: %.1fs · %d khung @ %dfps' % (total_s, total_f, FPS))

    gi = 0
    prev_last = None

    for ci, canh in enumerate(canhs):
        dur = durs[ci]
        nfr = nfrs[ci]
        nen = canh.get('nen', {'kieu': 'code', 'ten': 'phang'})
        v = voices[ci]

        base = {}
        for ma, cfg in canh.get('nhan_vat', {}).items():
            h = cfg.get('h', 200)
            drop = tuple(cfg.get('drop', ()))
            fx.sprite(ma, cfg.get('bc', 'quyet'), cfg.get('mi', 'mim'), h, drop=drop)
            base[ma] = {'x': M + cfg.get('x', 0.5) * W, 'feet': GY + cfg.get('dy', 4), 'h': h,
                        'scale': cfg.get('scale', 1.0), 'flip': cfg.get('flip', False),
                        'bc': cfg.get('bc', 'quyet'), 'mi': cfg.get('mi', 'mim'), 'ma': ma, 'drop': drop}

        # đạo cụ rời (prop)
        prop_base = {}
        prop_spr = {}
        prop_scale = {}
        for name, spec in canh.get('dao_cu', {}).items():
            prop_spr[name] = _prop_sprite(name, spec)
            prop_scale[name] = spec.get('scale', 1.0)
            prop_base[name] = {'x': M + spec.get('x', 0.5) * W, 'y': M + spec.get('y', 0.5) * H,
                               'scale': spec.get('scale', 1.0), 'ang': spec.get('ang', 0.0), 'alpha': 255,
                               'theo': spec.get('theo'), 'lech': spec.get('lech', [0, 0]),
                               'truoc': spec.get('truoc', False), 'show': True}

        # ai nháy miệng (có động tác 'noi')
        noi_nv = None
        for act in canh.get('dong_tac', []):
            if act['lam'] == 'noi':
                nv = act.get('nv')
                noi_nv = nv[0] if isinstance(nv, (list, tuple)) else nv
                break
        mseq = mouths_for(v, FPS) if (noi_nv and v is not None) else None

        vao = canh.get('vao')
        mo_fr = int(canh.get('mo_dur', 0.4) * FPS) if vao == 'mo' else 0

        for f in range(nfr):
            s = f / FPS
            st = TT(W, H, M, GY, CX)
            st.base = base
            st.sub = canh.get('loi')
            for ma, b in base.items():
                st.nv[ma] = {**b, 'ang': 0.0, 'alpha': 255, 'show': True, 'clones': []}
            st.props = {name: dict(pb) for name, pb in prop_base.items()}
            st.props_base = prop_scale

            for act in canh.get('dong_tac', []):
                tai = act.get('tai', 0.0)
                adur = act.get('dur', dur - tai)
                if tai - 1e-6 <= s <= tai + adur + 1e-6:
                    fn = DONG_TAC.get(act['lam'])
                    if fn:
                        fn(st, s - tai, adur, act)

            # gắn đạo cụ vào tay nhân vật (prop nào còn 'theo')
            for name, pr in st.props.items():
                tgt = pr.get('theo')
                if tgt and tgt in st.nv:
                    nv = st.nv[tgt]
                    sign = -1 if nv['flip'] else 1
                    dx, dy = pr.get('lech', [0, 0])
                    pr['x'] = nv['x'] + dx * sign
                    pr['y'] = nv['feet'] - nv['h'] * 0.5 + dy

            # lip-sync: ghi đè miệng người nói
            if mseq and noi_nv in st.nv:
                st.nv[noi_nv]['mi'] = mseq[min(len(mseq) - 1, f)] if s < v.size / SR else 'mim'

            bg, bshx, bshy, bzoom = _nen_khung(nen, MW, MH, s, dur)
            fr = bg
            st.cam['zoom'] = max(st.cam['zoom'], bzoom)
            st.cam['shx'] += bshx
            st.cam['shy'] += bshy

            for fn in st.fx_truoc:
                fn(fr)
            for name, pr in st.props.items():               # prop sau lưng (mây)
                if pr['truoc'] and pr['show']:
                    _dat_prop(fr, prop_spr[name], pr['x'], pr['y'], pr['scale'], pr['ang'], pr['alpha'])
            for ma, n in st.nv.items():
                spr = fx.sprite(ma, n['bc'], n['mi'], n['h'], drop=n.get('drop', ()))
                if n['show']:
                    fx.shadow(fr, n['x'], GY, int(60 * n['scale']), 90 if n['alpha'] >= 255 else 60)
                    fx.place(fr, spr, n['x'], n['feet'], ang=n['ang'], scale=n['scale'], alpha=n['alpha'], flip=n['flip'])
                for cxc, sc, al, cb in n['clones']:
                    fx.shadow(fr, cxc, GY, int(54 * sc), int(al * 0.35))
                    fx.place(fr, spr, cxc, GY + 4 + cb, scale=sc, alpha=al, flip=n['flip'])
            for name, pr in st.props.items():               # prop trước (cào trên tay)
                if not pr['truoc'] and pr['show']:
                    _dat_prop(fr, prop_spr[name], pr['x'], pr['y'], pr['scale'], pr['ang'], pr['alpha'])
            for fn in st.fx_sau:
                fn(fr)

            cam = fx.camera(fr, W, H, M, st.cam['shx'], st.cam['shy'], st.cam['zoom'])
            fx.caption(cam, st.sub, W, H)
            if vao == 'mo' and prev_last is not None and f < mo_fr:
                cam = fx.crossfade(prev_last, cam, (f + 1) / (mo_fr + 1))
            cam.save(os.path.join(work, 'f_%05d.png' % gi))
            gi += 1
            if f == nfr - 1:
                prev_last = cam
        print('  cảnh %d/%d xong (%d khung, %.1fs)' % (ci + 1, len(canhs), nfr, dur))

    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    silent = os.path.join(work, 'silent.mp4')
    subprocess.run([ff, '-y', '-framerate', str(FPS), '-i', os.path.join(work, 'f_%05d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', silent],
                   check=True, capture_output=True)

    if giong and any(v is not None for v in voices):
        print('• Tổng hợp tiếng + mux…')
        buf = np.zeros(int(total_s * SR) + SR, np.float32)
        if tl.get('nhac', True):
            am.nhac_nen(buf, total_s)
        for ci, canh in enumerate(canhs):
            st_s = starts_f[ci] / FPS
            for cue in canh.get('tieng', []):
                fn = am.CUE.get(cue.get('am'))
                if fn:
                    am.put(buf, st_s + cue.get('tai', 0.0), fn(), g=cue.get('g', 1.0))
            v = voices[ci]
            if v is not None:
                i0 = int((st_s + 0.08) * SR)
                i1 = min(len(buf), i0 + v.size)
                buf[i0:i1] *= 0.45                       # ducking nền dưới giọng
                am.put(buf, st_s + 0.08, v, g=0.98)
        buf = am.chuan_hoa(buf)
        import soundfile as sf
        wav = os.path.join(work, 'tieng.wav')
        sf.write(wav, buf, SR)
        subprocess.run([ff, '-y', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac',
                        '-b:a', '160k', '-shortest', outpath], check=True, capture_output=True)
    else:
        os.replace(silent, outpath)

    print('XONG:', outpath, '(%d khung · %.1fs)' % (total_f, total_s))
    return outpath


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('timeline')
    ap.add_argument('--ra')
    ap.add_argument('--canh', type=int, default=None)
    ap.add_argument('--im-lang', action='store_true', help='render không giọng (nhanh)')
    a = ap.parse_args()
    with open(a.timeline, encoding='utf-8') as fp:
        tl = json.load(fp)
    ten = tl.get('ten', os.path.splitext(os.path.basename(a.timeline))[0])
    out = a.ra or os.path.join(ROOT, 'du-an', 'tay-du-ky', 'output', 'long', ten + '.mp4')
    work = os.path.join(ROOT, 'build', 'dung', ten)
    render(tl, out, work, chi_canh=a.canh, giong=not a.im_lang)
