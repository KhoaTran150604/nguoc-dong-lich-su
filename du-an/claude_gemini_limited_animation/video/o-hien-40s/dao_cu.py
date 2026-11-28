# -*- coding: utf-8 -*-
"""Đạo cụ Ở HIỀN vẽ bằng Bộ Bút (phẳng, viền đều, nét rung): bánh đa, rổ, củ khoai,
chùm chìa khoá, tờ hôn thú điểm chỉ, quyển sách cũ, thúng rau."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'hoathinh', 'but'))
import numpy as np  # noqa: E402
import skia  # noqa: E402
from PIL import Image  # noqa: E402
from but import Buc, cong, da_giac, elip, hop, thanh, tron  # noqa: E402

SC = 2


def _buc(w, h):
    b = Buc(w, h, nen=None, D=dict(ngoai=4.5, trong=3.0, ct=2.2), scale=SC)
    b.rung = (5, 0.5)
    b.phang = True
    return b


def _anh(b, w, h):
    arr = np.array(b.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))
    return Image.fromarray(arr, 'RGBA').resize((w, h), Image.LANCZOS)


def banh_da(r=46):
    """Bánh đa vừng nhìn nghiêng nhẹ (elip dẹt) + chấm vừng đen."""
    w, h = int(r * 2 + 16), int(r * 1.2 + 16)
    b = _buc(w, h)
    cx, cy = w / 2, h / 2
    b.khoi(elip(cx, cy, r, r * 0.55), '#DDAE63')
    rng = np.random.default_rng(3)
    for _ in range(16):
        a, d = rng.uniform(0, 2 * np.pi), rng.uniform(0.1, 0.8)
        b.to(elip(cx + np.cos(a) * r * d, cy + np.sin(a) * r * 0.55 * d, 2.4, 1.4, np.degrees(a)), '#2A2018')
    b.chot_vien()
    return _anh(b, w, h)


def ro(r=70, day=True):
    """Rổ tre đi chợ nhìn ngang: miệng elip + lòng rổ cong, nan đan chéo; day=True thì có quà nhô lên."""
    w, h = int(r * 2 + 20), int(r * 1.25 + 20)
    b = _buc(w, h)
    cx, top = w / 2, 10 + r * 0.42          # top = tâm elip miệng rổ
    b.khoi(elip(cx, top, r, r * 0.26), '#8C6534')        # miệng rổ (lòng trong, sẫm hơn)
    if day:  # quà trong rổ, nhô khỏi miệng: bánh đa dựng nghiêng + khoai + lá rau
        b.khoi(elip(cx - r * 0.30, top - r * 0.12, r * 0.42, r * 0.24, 14), '#DDAE63')
        b.khoi(elip(cx + r * 0.42, top - r * 0.02, r * 0.34, r * 0.15, -14), '#9A4A62')
        b.khoi(elip(cx + r * 0.08, top - r * 0.18, r * 0.16, r * 0.30, -25), '#6E8B4A')
    long = cong([(cx - r, top, 0), (cx - r * 0.86, top + r * 0.62), (cx - r * 0.35, top + r * 0.80),
                 (cx + r * 0.35, top + r * 0.80), (cx + r * 0.86, top + r * 0.62), (cx + r, top, 0),
                 (cx, top + r * 0.26)])
    b.khoi(long, '#D9B66A')
    for i in range(-3, 4):                                # nan đan
        x = cx + i * r * 0.26
        b.net([(x - r * 0.10, top + r * 0.22), (x + r * 0.10, top + r * 0.74)], 'ct')
    for k in (0.42, 0.60):
        b.net([(cx - r * 0.92, top + r * k), (cx, top + r * (k + 0.13)), (cx + r * 0.92, top + r * k)], 'ct')
    b.net([(cx - r, top), (cx - r * 0.5, top + r * 0.23), (cx, top + r * 0.27), (cx + r * 0.5, top + r * 0.23), (cx + r, top)], 'ngoai')
    b.chot_vien()
    return _anh(b, w, h)


def cu_khoai(L=64):
    """Củ khoai lang: thân thuôn hai đầu, vỏ tím đỏ, rễ nhỏ."""
    w, h = int(L + 20), int(L * 0.55 + 16)
    b = _buc(w, h)
    cx, cy = w / 2, h / 2
    hl = L / 2
    than = cong([(cx - hl, cy + 2, 0), (cx - hl * 0.5, cy - L * 0.22), (cx + hl * 0.4, cy - L * 0.24),
                 (cx + hl, cy - 2, 0), (cx + hl * 0.4, cy + L * 0.22), (cx - hl * 0.5, cy + L * 0.2)])
    b.khoi(than, '#9A4A62')
    b.net([(cx - hl * 0.3, cy - L * 0.06), (cx - hl * 0.05, cy - L * 0.1)], 'ct')
    b.net([(cx + hl * 0.15, cy + L * 0.08), (cx + hl * 0.4, cy + L * 0.04)], 'ct')
    b.chot_vien()
    return _anh(b, w, h)


def chia_khoa(L=70):
    """Chùm chìa khoá đồng cổ: vòng sắt + 3 chìa thõng xuống, toả nhẹ."""
    w, h = int(L * 1.3 + 20), int(L * 1.15 + 20)
    b = _buc(w, h)
    cx, cy, R = w / 2, 10 + L * 0.20, L * 0.17
    vong = tron(cx, cy, R) - tron(cx, cy, R * 0.62)
    for goc, mau_ in ((-24, '#C89A3A'), (0, '#D9B04A'), (22, '#B98A36')):
        k = elip(cx, cy + R + L * 0.10, L * 0.09, L * 0.10)                          # đầu chìa (tròn có lỗ)
        k = k - tron(cx, cy + R + L * 0.10, L * 0.035)
        k = k + thanh((cx, cy + R + L * 0.18), (cx, cy + R + L * 0.78), L * 0.035, bo=False)  # thân chìa
        k = k + hop(cx, cy + R + L * 0.58, cx + L * 0.13, cy + R + L * 0.66)               # răng 1
        k = k + hop(cx, cy + R + L * 0.70, cx + L * 0.10, cy + R + L * 0.78)               # răng 2
        b.khoi(k.xoay(goc, cx, cy), mau_)
    b.khoi(vong, '#6E6A6E')
    b.chot_vien()
    return _anh(b, w, h)


def hon_thu(W_=110):
    """Tờ giấy hôn thú cũ: giấy vàng, vài dòng chữ mờ (không đọc được), dấu điểm chỉ đỏ góc dưới."""
    H_ = W_ * 1.30
    w, h = int(W_ + 24), int(H_ + 24)
    b = _buc(w, h)
    x0, y0 = 12, 12
    giay = da_giac([(x0 + 2, y0 + 4), (x0 + W_, y0), (x0 + W_ - 3, y0 + H_), (x0, y0 + H_ - 3)])
    b.khoi(giay, '#EAD9AE')
    with b.cat(giay):
        for i in range(7):                                   # dòng chữ mờ
            y = y0 + H_ * (0.14 + i * 0.085)
            dai = W_ * (0.72 if i % 3 else 0.55)
            b.net([(x0 + W_ * 0.14, y), (x0 + W_ * 0.14 + dai, y + 1)], 2.0, '#9C8A6A', thuon=False)
        b.to(elip(x0 + W_ * 0.30, y0 + H_ * 0.82, W_ * 0.085, W_ * 0.11, -12), '#C0342C')   # vân tay đỏ
        for k in (0.055, 0.03):
            b.ke(elip(x0 + W_ * 0.30, y0 + H_ * 0.82, W_ * k, W_ * k * 1.3, -12), 1.4, '#8E1E1A')
        b.to(tron(x0 + W_ * 0.72, y0 + H_ * 0.83, W_ * 0.11), '#C0342C')                  # con dấu tròn
        b.ke(tron(x0 + W_ * 0.72, y0 + H_ * 0.83, W_ * 0.075), 1.6, '#EAD9AE')
    b.chot_vien()
    return _anh(b, w, h)


def sach_cu(W_=96):
    """Quyển sách cũ đóng chỉ kiểu xưa, bìa nâu đỏ sờn, nhãn giấy dọc, nhìn hơi nghiêng."""
    H_ = W_ * 1.35
    w, h = int(W_ + 34), int(H_ + 26)
    b = _buc(w, h)
    x0, y0 = 14, 12
    ruot = da_giac([(x0 + 8, y0 + 6), (x0 + W_ + 10, y0 + 4), (x0 + W_ + 12, y0 + H_ + 4), (x0 + 8, y0 + H_ + 8)])
    b.khoi(ruot, '#F0E2C0')
    for i in range(1, 4):
        b.net([(x0 + W_ + 10 - i * 0.8, y0 + 4 + i * 3), (x0 + W_ + 11 - i * 0.8, y0 + H_ + 4 - i)], 'ct', '#B8A37A', thuon=False)
    bia = da_giac([(x0, y0 + 2), (x0 + W_, y0), (x0 + W_ + 2, y0 + H_), (x0 + 1, y0 + H_ + 3)])
    b.khoi(bia, '#7A3A2E')
    with b.cat(bia):
        b.to(hop(x0 + W_ * 0.60, y0 + H_ * 0.10, x0 + W_ * 0.80, y0 + H_ * 0.62, 2), '#E8D3A8')     # nhãn tên sách
        for i in range(4):
            y = y0 + H_ * (0.18 + i * 0.11)
            b.net([(x0 + W_ * 0.66, y), (x0 + W_ * 0.74, y)], 2.2, '#5A3A28', thuon=False)
        for k in (0.22, 0.42, 0.62, 0.82):                       # lỗ chỉ đóng gáy
            b.to(tron(x0 + W_ * 0.08, y0 + H_ * k, 2.4), '#E8D3A8')
        b.net([(x0 + W_ * 0.08, y0), (x0 + W_ * 0.08, y0 + H_ + 3)], 1.6, '#E8D3A8', thuon=False)
        b.to(da_giac([(x0 + W_, y0 + H_ * 0.80), (x0 + W_ + 2, y0 + H_), (x0 + W_ * 0.82, y0 + H_ + 2)]), '#5E2B22')  # góc sờn
    b.chot_vien()
    return _anh(b, w, h)


def thung_rau(r=70):
    """Thúng hàng rau đặt dưới đất chợ: thúng tre tròn đầy rau muống/cải, vài bó buộc lạt."""
    w, h = int(r * 2 + 24), int(r * 1.35 + 24)
    b = _buc(w, h)
    cx, top = w / 2, 12 + r * 0.55
    rng = np.random.default_rng(5)
    for i in range(9):                                           # ngọn rau nhô khỏi miệng thúng
        x = cx + (i - 4) * r * 0.21 + rng.uniform(-4, 4)
        hh = r * rng.uniform(0.38, 0.55)
        la = elip(x, top - hh * 0.5, r * 0.15, hh * 0.55, rng.uniform(-25, 25))
        b.khoi(la, '#6E8B4A' if i % 2 else '#4C6B3A')
        b.net([(x, top), (x + rng.uniform(-3, 3), top - hh * 0.8)], 'ct', '#3A5230', thuon=True)
    b.khoi(elip(cx - r * 0.45, top - r * 0.08, r * 0.28, r * 0.13, -8), '#9FB86A')    # bó cải
    b.khoi(elip(cx + r * 0.50, top - r * 0.06, r * 0.26, r * 0.12, 10), '#9FB86A')
    for x_ in (cx - r * 0.45, cx + r * 0.50):
        b.net([(x_, top - r * 0.20), (x_ + 2, top + r * 0.04)], 2.6, '#C9A35A', thuon=False)  # lạt buộc
    than = cong([(cx - r, top, 0), (cx - r * 0.92, top + r * 0.55), (cx - r * 0.55, top + r * 0.78),
                 (cx + r * 0.55, top + r * 0.78), (cx + r * 0.92, top + r * 0.55), (cx + r, top, 0),
                 (cx, top + r * 0.22)])
    b.khoi(than, '#D9B66A')
    for i in range(-3, 4):
        x = cx + i * r * 0.26
        b.net([(x - r * 0.08, top + r * 0.20), (x + r * 0.08, top + r * 0.72)], 'ct')
    b.net([(cx - r * 0.95, top + r * 0.45), (cx, top + r * 0.58), (cx + r * 0.95, top + r * 0.45)], 'ct')
    b.net([(cx - r, top), (cx - r * 0.5, top + r * 0.19), (cx, top + r * 0.23), (cx + r * 0.5, top + r * 0.19), (cx + r, top)], 'trong')
    b.chot_vien()
    return _anh(b, w, h)


def qua_oi(r=26):
    """Quả ổi xanh tròn hơi thuôn, núm đít nhỏ, một chiếc lá trên cuống (Nhượng hái ăn – C4)."""
    w, h = int(r * 2.6 + 16), int(r * 2.6 + 16)
    b = _buc(w, h)
    cx, cy = w / 2, h / 2 + r * 0.25
    b.khoi(elip(cx, cy, r, r * 0.92), '#9CC25A')
    b.to(elip(cx - r * 0.35, cy - r * 0.30, r * 0.28, r * 0.16, -30), '#C4DD86')          # mảng sáng phẳng
    b.khoi(tron(cx + r * 0.05, cy + r * 0.86, r * 0.12), '#6E8B3A')                       # núm đít
    b.net([(cx, cy - r * 0.90), (cx + r * 0.10, cy - r * 1.25)], 'trong', '#5A4128', thuon=False)  # cuống
    b.khoi(elip(cx + r * 0.48, cy - r * 1.18, r * 0.42, r * 0.17, -25), '#4C7A34')       # lá
    b.net([(cx + r * 0.14, cy - r * 1.06), (cx + r * 0.82, cy - r * 1.30)], 'ct', '#2F5222', thuon=True)
    b.chot_vien()
    return _anh(b, w, h)
