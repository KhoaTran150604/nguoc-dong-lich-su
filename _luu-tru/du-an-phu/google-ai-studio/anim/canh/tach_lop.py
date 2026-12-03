"""Tách lớp cho từng ảnh: cậu Vàng (màu vàng cam) và thân áo lão Hạc (màu nâu) để chuyển động nhẹ."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import sys, os

def masks_for(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(axis=2)
    dark = lum < 90
    orange = (r > 150) & (r - b > 90) & (r - g > 25) & (g > 90)
    brown = (r - b > 25) & (r >= g) & (g > b) & (lum < 175) & (lum > 55)
    def biggest(m, minsz):
        lab, n = ndi.label(m)
        if n == 0: return np.zeros_like(m)
        sz = ndi.sum(m, lab, range(1, n + 1))
        keep = [i + 1 for i, s in enumerate(sz) if s >= minsz]
        return np.isin(lab, keep)
    dog = biggest(ndi.binary_closing(orange, iterations=2), 1500)
    dog = ndi.binary_fill_holes(dog)
    dog = dog | (ndi.binary_dilation(dog, iterations=3) & dark)  # thêm viền đen quanh cậu Vàng
    dog = ndi.binary_fill_holes(dog)
    torso = biggest(ndi.binary_closing(brown, iterations=2), 3000)
    torso = ndi.binary_fill_holes(torso)
    torso = torso | (ndi.binary_dilation(torso, iterations=2) & dark)
    torso = ndi.binary_fill_holes(torso) & ~dog
    return dog, torso

def layer(a, m):
    rgba = np.zeros(a.shape[:2] + (4,), np.uint8)
    rgba[..., :3] = a
    rgba[..., 3] = np.where(m, 255, 0)
    return Image.fromarray(rgba, "RGBA")

def main(i):
    im = Image.open(f"canh{i}.webp").convert("RGB")
    a = np.asarray(im).astype(int)
    dog, torso = masks_for(a)
    fillm = dog | torso
    idx = ndi.distance_transform_edt(fillm, return_distances=False, return_indices=True)
    base = a.copy()
    base[fillm] = a[idx[0][fillm], idx[1][fillm]]
    Image.fromarray(base.astype(np.uint8)).save(f"lop{i}_nen.png")
    layer(a.astype(np.uint8), dog).save(f"lop{i}_cauvang.png")
    layer(a.astype(np.uint8), torso).save(f"lop{i}_than.png")
    return dog, torso

if __name__ == "__main__":
    tiles = []
    for i in range(1, 7):
        dog, torso = main(i)
        im = Image.open(f"canh{i}.webp").convert("RGB")
        arr = np.asarray(im).copy()
        arr[dog] = [255, 0, 255]
        arr[torso] = [0, 200, 255]
        tiles.append(Image.fromarray(arr).resize((448, 252)))
        print(i, int(dog.sum()), int(torso.sum()))
    W = Image.new("RGB", (448 * 3, 252 * 2), "white")
    for k, t in enumerate(tiles):
        W.paste(t, ((k % 3) * 448, (k // 3) * 252))
    W.save("kiem_tra_lop.png")
