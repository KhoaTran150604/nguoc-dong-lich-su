"""Cảnh 1: cắt cả nhân vật theo đường viền đa giác, làm đuôi vẫy và đầu gật bên trong lớp, tiếp tục cảnh lão Hạc khóc."""
import json, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

W, H = 1344, 756
OW, OH = 1280, 720
FPS, SCENE = 25, 5.4
img = np.asarray(Image.open("canh1.webp").convert("RGB")).astype(np.float32)
poly = [tuple(p) for p in json.load(open("duong_nhan_vat.json"))]
m_im = Image.new("L", (W, H), 0)
ImageDraw.Draw(m_im).polygon(poly, fill=255)
mask = np.asarray(m_im) > 127
# nền sạch: lấp chỗ nhân vật bằng pixel ngoài gần nhất
idx = ndi.distance_transform_edt(mask, return_distances=False, return_indices=True)
base = img.copy()
base[mask] = img[idx[0][mask], idx[1][mask]]
base_im = Image.fromarray(base.astype(np.uint8)).convert("RGBA")
# lớp nhân vật: RGB + alpha từ đa giác
layer = np.zeros((H, W, 4), np.float32)
layer[..., :3] = img
layer[..., 3] = mask * 255.0
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

def warp_layer(L, t):
    # đuôi: quay quanh gốc đuôi, đầu: gật quanh cổ, cả nhân vật: nhún nhẹ
    th_t = 0.20 * np.sin(2 * np.pi * 1.7 * t) + 0.06 * np.sin(2 * np.pi * 3.3 * t)
    wt = np.exp(-(((X - 990) / 42) ** 2 + ((Y - 610) / 36) ** 2) / 2)
    px, py = 950.0, 600.0
    rx, ry = X - px, Y - py
    Rx = px + np.cos(th_t) * rx - np.sin(th_t) * ry
    Ry = py + np.sin(th_t) * rx + np.cos(th_t) * ry
    Xs = X + wt * (Rx - X)
    Ys = Y + wt * (Ry - Y)
    th_h = 0.0 * np.sin(2 * np.pi * t / 3.6)  # bỏ gật đầu: gây méo mặt và làm nước mắt trôi
    hx, hy = 690.0, 290.0
    hx_r, hy_r = X - hx, Y - hy
    f = np.exp(-(hx_r ** 2 + hy_r ** 2) / (2 * 115.0 ** 2))
    Hx = hx + np.cos(th_h) * hx_r - np.sin(th_h) * hy_r
    Hy = hy + np.sin(th_h) * hx_r + np.cos(th_h) * hy_r
    Xs = Xs + f * (Hx - Xs)
    Ys = Ys + f * (Hy - Ys)
    dy = 1.5 * np.sin(2 * np.pi * t / 2.4)
    Ys = Ys - dy
    out = np.zeros_like(L)
    for c in range(4):
        out[..., c] = ndi.map_coordinates(L[..., c], [Ys, Xs], order=1, mode="constant", cval=0)
    return out

def tear(d, x, y):
    d.polygon([(x, y - 10), (x - 4, y - 1), (x + 4, y - 1)], fill=(159, 220, 247), outline=(34, 34, 34))
    d.ellipse([x - 5, y - 2, x + 5, y + 8], fill=(159, 220, 247), outline=(34, 34, 34))

EYES = [(665, 305), (732, 318)]
def frame(t, k):
    fr = base_im.copy()
    L = warp_layer(layer, t)
    lim = Image.fromarray(np.clip(L, 0, 255).astype(np.uint8), "RGBA")
    fr.alpha_composite(lim)
    d = ImageDraw.Draw(fr)
    for i, (ex, ey) in enumerate(EYES):
        for off in (0.0, 1.1):
            p = ((t + off + i * 0.3) % 2.2) / 2.2
            if 0.08 < p < 0.88:
                tear(d, ex + (-1 if i == 0 else 1) * p * 3, ey + 12 + p * 55)
    z = 1.0 + 0.04 * (k / int(SCENE * FPS))
    cw, ch = W / z, H / z
    x0, y0 = (W - cw) / 2, (H - ch) / 2
    return np.asarray(fr.convert("RGB").crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((OW, OH), Image.BILINEAR))

if __name__ == "__main__":
    import sys
    if "--kiem" in sys.argv:
        for t in (0.0, 0.6):
            Image.fromarray(frame(t, 0)).save(f"kt_cat_{t}.png")
        print("kiem ok")
    else:
        n = int(SCENE * FPS)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                               "-crf", "20", "canh1_cat.mp4"], stdin=subprocess.PIPE)
        for k in range(n):
            ff.stdin.write(frame(k / FPS, k).tobytes())
        ff.stdin.close(); ff.wait()
        print("xong canh1_cat.mp4")
