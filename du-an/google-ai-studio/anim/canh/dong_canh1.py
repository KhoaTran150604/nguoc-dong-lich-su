"""Cảnh 1: cậu Vàng vẫy đuôi, giật tai, thở; lão Hạc gật và khóc. Tách lớp đuôi/tai bằng tọa độ đã kiểm tra."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import subprocess

W, H = 1344, 756
OW, OH = 1280, 720
FPS = 25
SCENE = 5.4
TAIL_BOX = (948, 560, 1040, 665)
TAIL_PIV = (950, 600)
EAR_BOX = (812, 436, 852, 500)
EAR_PIV = (835, 500)
EYES = [(665, 305), (732, 318)]
HEAD_PIV = (690, 290)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

img = np.asarray(Image.open("canh1.webp").convert("RGB")).astype(int)
lum = img.mean(axis=2)

def box_layer(box):
    x0, y0, x1, y1 = box
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = lum[y0:y1, x0:x1] < 225
    m = ndi.binary_fill_holes(ndi.binary_closing(m, iterations=2))
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = img
    rgba[..., 3] = np.where(m, 255, 0)
    return m, Image.fromarray(rgba, "RGBA")

tail_m, tail_layer = box_layer(TAIL_BOX)
ear_m, ear_layer = box_layer(EAR_BOX)
fill = tail_m | ear_m
idx = ndi.distance_transform_edt(fill, return_distances=False, return_indices=True)
base = img.copy()
base[fill] = img[idx[0][fill], idx[1][fill]]
base_im = Image.fromarray(img.astype(np.uint8)).convert("RGBA")  # giữ nguyên ảnh gốc, không cắt gì

def rot_layer(layer, piv, ang_deg):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(layer)
    return canvas.rotate(ang_deg, center=piv, resample=Image.BICUBIC)

def soft(cx, cy, sx, sy):
    return np.exp(-(((X - cx) / sx) ** 2 + ((Y - cy) / sy) ** 2) / 2)

def warp(arr, t):
    """Thở và nhún: cậu Vàng nhún theo nhịp thở, thân lão Hạc phồng nhẹ, đầu lão Hạc gật."""
    dog_w = soft(880, 560, 190, 120)
    torso_w = soft(560, 440, 140, 190)
    dy = 2.6 * np.sin(2 * np.pi * t / 2.4) * dog_w + 1.4 * np.sin(2 * np.pi * t / 3.0 + 0.8) * torso_w
    th = 0.018 * np.sin(2 * np.pi * t / 3.6)
    hx, hy = HEAD_PIV
    rx, ry = X - hx, Y - hy
    f = np.exp(-(rx ** 2 + ry ** 2) / (2 * 110.0 ** 2))
    Rx = hx + np.cos(th) * rx - np.sin(th) * ry
    Ry = hy + np.sin(th) * rx + np.cos(th) * ry
    Xs = X + f * (Rx - X)
    Ys = Y + f * (Ry - Y) - dy
    out = np.empty_like(arr)
    for c in range(3):
        out[..., c] = ndi.map_coordinates(arr[..., c], [Ys, Xs], order=1, mode="nearest")
    return out

def tear(draw, x, y):
    draw.polygon([(x, y - 10), (x - 4, y - 1), (x + 4, y - 1)], fill=(159, 220, 247), outline=(34, 34, 34))
    draw.ellipse([x - 5, y - 2, x + 5, y + 8], fill=(159, 220, 247), outline=(34, 34, 34))

def frame(t, k):
    fr = base_im.copy()
    ear_ang = 6.0 * np.sin(2 * np.pi * 1.1 * t) + 3.0 * np.sin(2 * np.pi * 2.9 * t)
    tail_ang = -(10.0 * np.sin(2 * np.pi * 1.7 * t) + 3.0 * np.sin(2 * np.pi * 3.4 * t))
    # không xoay lớp đuôi/tai nữa: chỉ làm mềm toàn cảnh, tránh vết cắt
    arr = warp(np.asarray(fr.convert("RGB")), t)
    fr2 = Image.fromarray(arr)
    fr2 = fr2
    d = ImageDraw.Draw(fr2)
    # vệt vẫy đuôi: nét cong vẽ thêm bên cạnh, nhấp nháy theo nhịp
    vis = np.sin(2 * np.pi * 1.7 * t) > 0.2
    if vis:
        for dx, dy in [(0, 0), (14, -12)]:
            d.arc([1000 + dx, 590 + dy, 1040 + dx, 630 + dy], start=200, end=260, fill=(34, 34, 34), width=3)
    PERIOD = 2.2
    for i, (ex, ey) in enumerate(EYES):
        for off in (0.0, 1.1):
            p = ((t + off + i * 0.3) % PERIOD) / PERIOD
            if 0.08 < p < 0.88:
                tear(d, ex + (-1 if i == 0 else 1) * p * 3, ey + 12 + p * 55)
    z = 1.0 + 0.04 * (k / int(SCENE * FPS))
    cw, ch = W / z, H / z
    x0, y0 = (W - cw) / 2, (H - ch) / 2
    return np.asarray(fr2.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((OW, OH), Image.BILINEAR))

n = int(SCENE * FPS)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                       "-crf", "20", "canh1_dong.mp4"], stdin=subprocess.PIPE)
for k in range(n):
    ff.stdin.write(frame(k / FPS, k).tobytes())
ff.stdin.close(); ff.wait()
print("xong canh1_dong.mp4")
