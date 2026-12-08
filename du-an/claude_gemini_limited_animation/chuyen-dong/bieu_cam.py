# -*- coding: utf-8 -*-
"""Biểu cảm vẽ đè lên ảnh nhân vật Gemini ver2: xoá nét mặt cũ → vẽ mắt/mày/miệng mới bằng Bộ Bút.

Mỗi nhân vật đo mặt MỘT lần (MAT). Nét vẽ co giãn theo k = khoảng cách 2 mắt / 99 (Nhu = 1).
Xoá có chọn lọc: chỉ các nét nằm trong `xoa_vung` (mắt, mày, miệng); nếp nhăn, râu, khuyên tai giữ nguyên.
  python chuyen-dong/bieu_cam.py            → mọi nhân vật
  python chuyen-dong/bieu_cam.py nhu_ver2   → một nhân vật
Ra: nhan-vat/bieu-cam/<ma>/<biểu cảm>.png (đã tách nền) + bieu_cam.json + _bang.png; nhan-vat/bieu-cam/_tong.png
"""
import json
import os
import sys

DU = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ROOT = os.path.abspath(os.path.join(DU, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'hoathinh', 'but'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import skia  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from scipy import ndimage  # noqa: E402
from but import Buc, elip, tron, cong, hop  # noqa: E402
from tach_nen import tach_mask, cat  # noqa: E402

MUC = '#050404'
NHU_MAY = [[(571, 198), (578, 198), (580, 211), (552, 211), (555, 208), (558, 207), (561, 205), (565, 203), (568, 201)],
           [(657, 200), (684, 197), (696, 198), (712, 199), (713, 210), (658, 213)]]

# ── số đo mặt từng nhân vật (px trên ảnh gốc trong ref/character) ──
#  mat: tâm 2 mắt · may_y: tâm lông mày · mieng: tâm miệng · xoa_vung: hộp chọn nét cần xoá
#  dong_may: (hộp, (x0,x1) tóc mái chừa ra) lấp mày dính tóc · xoa_tay: đa giác tô da · va: hộp vá màu nền quanh (râu)
#  kieu_mat: 'vong' | 'mi' (mí trên phẳng, mi_ha = phần mắt bị mí che) · duoi: kẻ đuôi mắt · may: dày/màu/viền
#  goc: biểu cảm riêng dùng làm khuôn mặt thường của nhân vật
MAT = {
    'nhu_ver2': dict(tep='nhu_ver2.png', mat=[(586, 243), (685, 244)], may_y=203, mieng=(636, 304),
                     ca_mat=True, dong_may=((552, 192, 720, 216), (612, 652)), xoa_tay=NHU_MAY,
                     goc=dict(mieng='dong')),
    'me_nhu_ver2': dict(tep='me_nhu_ver2.png', mat=[(586, 244), (685, 244)], may_y=203, mieng=(636, 304),
                        xoa_vung=[(562, 218, 610, 268), (660, 218, 708, 268)],
                        xoa_tay=[[(555, 215), (555, 205), (575, 198), (608, 197), (610, 215)],
                                 [(657, 198), (690, 197), (712, 200), (716, 215), (657, 215)]],
                        may=dict(mau='#9A969C', vien=MUC), goc=dict(mieng='buon_nhe')),
    'bo_nhu_v2': dict(tep='bo_nhu_v2_f38eb323_2K.png', mat=[(1217, 495), (1422, 495)], may_y=425, mieng=(1328, 649),
                      xoa_vung=[(1138, 390, 1268, 456), (1174, 446, 1265, 572), (1368, 388, 1506, 456),
                                (1372, 446, 1466, 572), (1254, 630, 1403, 671)],
                      may=dict(mau='#BDBBB8', vien=MUC, day=1.5), goc=dict(mieng='cuoi_nhe')),
    'anh_trai_nhu_v2': dict(tep='anh_trai_nhu_v2_f5ffeec3_2K.jpg', mat=[(1237, 511), (1501, 513)], may_y=446,
                            mieng=(1372, 667),
                            xoa_vung=[(1148, 384, 1335, 570), (1385, 384, 1600, 572), (1316, 434, 1406, 498),
                                      (1300, 642, 1445, 692)],
                            kieu_mat='mi', mi_ha=0.3, may=dict(day=2.0), goc=dict(may=(2, -9), mieng='mim')),
    'chong_nhu_v2': dict(tep='chong_nhu_v2_2efb9704_2K.jpg', mat=[(1235, 497), (1440, 495)], may_y=440,
                         mieng=(1350, 668), hat_da=[(1350, 685)],
                         xoa_vung=[(1168, 414, 1298, 552), (1370, 402, 1510, 555), (1288, 434, 1374, 478),
                                   (1285, 645, 1420, 712)],
                         kieu_mat='mi', mi_ha=0.48, may=dict(day=1.4), goc=dict(may=(-2, -4), mieng='mim')),
    'em_nho_v2': dict(tep='em_nho_v2_838d4cb4_2K.jpg', mat=[(1217, 486), (1419, 485)], may_y=410, mieng=(1316, 640),
                      xoa_vung=[(1150, 368, 1266, 540), (1372, 370, 1496, 540), (1232, 586, 1401, 714)],
                      goc=dict(mieng='cuoi_nhe')),
    'nhuong_v2': dict(tep='nhuong_v2_8e15c50e_2K.png', mat=[(1247, 563), (1474, 563)], may_y=480, mieng=(1360, 700),
                      xoa_vung=[(1186, 470, 1322, 608), (1400, 436, 1547, 608)],
                      kieu_mat='mi', mi_ha=0.28, goc=dict(nhin=(6, 0), may=(0, -3), mieng='nhech')),
    'vo_hai_v2': dict(tep='vo_hai_v2.jpg', mat=[(1214, 580), (1414, 580)], may_y=532, mieng=(1316, 722),
                      xoa_vung=[(1146, 508, 1285, 617), (1338, 507, 1490, 618), (1255, 690, 1378, 757)],
                      kieu_mat='mi', mi_ha=0.22, duoi=True, moi='#C8141E', goc=dict(mieng='nhech')),
    # bản mặt thường từ Flow (27/11), ảnh 1344×756, thân chạm mép dưới (tach_mask tự chặn mép)
    'anh_trai_be_v2': dict(tep='anh_trai_be_v2.png', mat=[(596, 272), (709, 272)], may_y=226, mieng=(650, 342),
                           xoa_vung=[(562, 214, 614, 290), (688, 214, 742, 290), (618, 330, 684, 354)],
                           goc=dict(mieng='cuoi_nhe')),
    # avatar chủ kênh (khung bình luận): đeo kính → hat_da lấy da trong 2 tròng; mắt nhỏ, miệng rộng hơn chuẩn Nhu
    'chu_kenh_v2': dict(tep='chu_kenh_v2.png', mat=[(1245, 600), (1490, 600)], may_y=498, mieng=(1370, 745),
                        diem_da=(1367, 720), hat_da=[(1180, 620), (1560, 620)], co_mat=0.68, co_mieng=1.7, cham=True,
                        ma=[(1195, 690), (1540, 690)],
                        xoa_vung=[(1208, 560, 1282, 648), (1453, 560, 1527, 648), (1170, 475, 1305, 522),
                                  (1425, 475, 1565, 522), (1290, 725, 1450, 800)],
                        goc=dict(mieng='cuoi_nhe'),
                        noi_theo=['vui', 'cuoi_nhe', 'gian', 'ngac_nhien', 'nguong', 'buon', 'cam_nin', 'so']),
}

# Biểu cảm chung: mat = kiểu mắt, nhin = (dx, dy) tròng trắng, may = (nâng, nghiêng), mieng, ma, them
BIEU_CAM = {
    'goc':        dict(mat='mo', may=(0, 0), mieng=None),
    'vui':        dict(mat='cuoi', may=(-3, -2), mieng='cuoi', ma=True),
    'cuoi_nhe':   dict(mat='mo', may=(-1, 0), mieng='cuoi_nhe', ma=True),
    'buon':       dict(mat='mo', nhin=(0, 4), may=(1, 11), mieng='buon'),
    'khoc':       dict(mat='khoc', may=(2, 12), mieng='meo', them=['nuoc_mat']),
    'gian':       dict(mat='mo', may=(3, -11), mieng='gian'),
    'ngac_nhien': dict(mat='to', may=(-8, 0), mieng='o'),
    'so':         dict(mat='nho', may=(-4, 6), mieng='meo', them=['mo_hoi']),
    'nguong':     dict(mat='mo', nhin=(0, 5), may=(0, 4), mieng='cuoi_nhe', ma=True, them=['gach_ma']),
    'cam_nin':    dict(mat='nham', may=(1, 6), mieng='mim'),
    'chop':       dict(mat='nham', may=(0, 0), mieng=None),
    'noi_dong':   dict(mat='mo', may=(0, 0), mieng='dong'),
    'noi_nua':    dict(mat='mo', may=(0, 0), mieng='nua'),
    'noi_mo':     dict(mat='mo', may=(0, 0), mieng='mo'),
}
KHONG_DOI_GOC = {'vui', 'buon', 'khoc', 'gian', 'ngac_nhien', 'so', 'nguong', 'cam_nin'}   # biểu cảm tự quyết mày/miệng


# ═════════════ chuẩn bị ═════════════
def chuan_bi(m):
    """Bổ sung số đo suy ra: k, má, màu da."""
    m = dict(m)
    (x1, y1), (x2, y2) = m['mat']
    m['k'] = (x2 - x1) / 99.0
    k = m['k']
    m.setdefault('ma', [(x1 - 24 * k, y1 + 43 * k), (x2 + 24 * k, y2 + 43 * k)])
    m.setdefault('kieu_mat', 'vong')
    m.setdefault('may', {})
    return m


def mau_da(a, m):
    cx = (m['mat'][0][0] + m['mat'][1][0]) / 2
    y = m['mat'][0][1] + 30 * m['k']
    k = m['k']
    vung = a[int(y - 6 * k):int(y + 6 * k), int(cx - 50 * k):int(cx + 50 * k)].reshape(-1, 3)
    return np.median(vung, axis=0)


# ═════════════ xoá nét mặt cũ ═════════════
def xoa_mat(a, m):
    da = m['da']
    S = np.abs(a - da).sum(2) < 60
    lab, _ = ndimage.label(S)
    cx = int((m['mat'][0][0] + m['mat'][1][0]) / 2)
    dx, dy = m.get('diem_da', (cx, int(m['mat'][0][1] + 30 * m['k'])))
    k_lab = lab[dy, dx]
    face = lab == k_lab
    for x, y in m.get('hat_da', []):              # ô da tách rời (vd vùng quanh miệng giữa râu)
        face |= lab == lab[y, x]
    phu = face.copy()
    if 'dong_may' in m:
        (x0, y0, x1, y1), (mx0, mx1) = m['dong_may']
        vung = np.zeros_like(face)
        vung[y0:y1, x0:x1] = True
        vung[:, mx0:mx1] = False
        phu |= ndimage.binary_closing(face, structure=np.ones((3, 3)), iterations=10) & vung
    phu = ndimage.binary_fill_holes(phu)
    out = a.copy()
    if m.get('ca_mat'):
        xoa = ndimage.binary_erosion(phu, iterations=2) | (phu & ~face)
        out[xoa] = da
    else:
        # chọn nét nằm trong xoa_vung → xoá; nét khác (nếp nhăn, râu, khuyên tai) → giữ
        lo = phu & ~face
        lh, n = ndimage.label(lo)
        chon = np.zeros_like(lo)
        giu = np.zeros_like(lo)
        for i, sl in enumerate(ndimage.find_objects(lh), 1):
            ys, xs = sl
            tx, ty = (xs.start + xs.stop) / 2, (ys.start + ys.stop) / 2
            trong = any(x0 <= tx <= x1 and y0 <= ty <= y1 for x0, y0, x1, y1 in m.get('xoa_vung', []))
            (chon if trong else giu)[sl] |= lh[sl] == i
        r = max(2, int(round(2.5 * m['k'])))
        cam = ndimage.binary_dilation(giu, iterations=1)
        xoa = ndimage.binary_dilation(chon, iterations=r) & phu & ~cam
        # tô phẳng cả hộp (xoá vệt nhiễu nén quanh nét) bằng màu da đo TẠI CHỖ
        for x0, y0, x1, y1 in m.get('xoa_vung', []):
            hop_ = np.zeros_like(phu)
            hop_[y0:y1, x0:x1] = True
            vung = (hop_ & phu & ~cam) | (xoa & hop_)
            mau = np.median(a[hop_ & face], axis=0) if (hop_ & face).any() else da
            out[vung] = mau
            xoa &= ~hop_
        out[xoa] = da
    im = Image.fromarray(out.astype('uint8'))
    d = ImageDraw.Draw(im)
    for poly in m.get('xoa_tay', []):
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        quanh = a[max(0, min(ys) - 12):max(ys) + 12, max(0, min(xs) - 12):max(xs) + 12]
        mau = np.median(quanh[np.abs(quanh - da).sum(2) < 60], axis=0)
        d.polygon(poly, fill=tuple(int(v) for v in mau))
    return im


# ═════════════ vẽ nét mặt mới ═════════════
def _net(b, pts, w, m=MUC):
    p = skia.Path()
    p.moveTo(*pts[0])
    if len(pts) == 3:
        p.quadTo(*pts[1], *pts[2])
    else:
        for q in pts[1:]:
            p.lineTo(*q)
    b.ke(p, w, m)


def _giot(b, x, y, r, mau, w):
    h = cong([(x, y - r * 2.1, 0), (x + r, y), (x, y + r), (x - r, y)])
    b.khoi(h, mau, vien=w, dang=False)


def ve_mat(img, m, bc):
    W, H = img.size
    K = m['k']
    da = '#%02X%02X%02X' % tuple(int(v) for v in m['da'])
    b = Buc(W, H, nen=None)
    b.phang = True
    Km = K * m.get('co_mat', 1.0)
    rx, ry = 18.5 * Km, 22.0 * Km
    nx, ny = (v * Km for v in bc.get('nhin', (0, 0)))
    nang, nghieng = (v * K for v in bc.get('may', (0, 0)))
    them = bc.get('them', [])
    may = m['may']
    if bc.get('ma'):
        for cx, cy in m['ma']:
            b.to(elip(cx, cy, 17 * K, 9.5 * K), '#F6B8B0')
            if 'gach_ma' in them:
                for dx in (-8, 0, 8):
                    _net(b, [(cx + (dx + 3) * K, cy - 6 * K), (cx + (dx - 3) * K, cy + 6 * K)], 2.6 * K, '#D9786E')
    for i, (cx, cy) in enumerate(m['mat']):
        s = -1 if i == 0 else 1                       # -1 mắt trái, +1 mắt phải
        kieu = bc['mat']
        if kieu in ('mo', 'to'):
            k = 1.14 if kieu == 'to' else 1.0
            mat = elip(cx, cy, rx * k, ry * k)
            b.to(mat, MUC)
            wr = (6.5 * K, 11.0 * K) if kieu == 'mo' else (9.0 * K, 13.0 * K)
            if m.get('cham'):                         # mắt đen đặc + 1 chấm trắng nhỏ góc trên phải
                b.to(tron(cx + rx * 0.22 + nx, cy - ry * 0.32 + ny, rx * 0.26 * k), '#FFFFFF')
            else:
                wr = tuple(v * Km / K for v in wr)
                b.to(elip(cx + 1 * Km + nx, cy - 2 * Km + ny, *wr), '#FFFFFF')
            if m['kieu_mat'] == 'mi' and kieu == 'mo':
                ym = cy - ry + 2 * ry * m.get('mi_ha', 0.3)
                with b.cat(mat):
                    b.to(hop(cx - rx * 1.2, cy - ry * 1.3, cx + rx * 1.2, ym), da)
                _net(b, [(cx - rx * 1.15, ym + 1 * Km), (cx + rx * 1.15, ym + 1 * Km)], 6.0 * Km)
        elif kieu == 'nho':
            b.to(elip(cx, cy + 2 * Km, rx * 0.55, ry * 0.55), MUC)
            b.to(tron(cx + 2 * Km, cy - 2 * Km, 3.2 * Km), '#FFFFFF')
        elif kieu == 'cuoi':
            _net(b, [(cx - rx, cy + 5 * Km), (cx, cy - 16 * Km), (cx + rx, cy + 5 * Km)], 6.5 * Km)
        elif kieu == 'nham':
            _net(b, [(cx - rx, cy + 1 * Km), (cx, cy + 9 * Km), (cx + rx, cy + 1 * Km)], 6.0 * Km)
        elif kieu == 'khoc':
            _net(b, [(cx - rx, cy - 3 * Km), (cx, cy + 7 * Km), (cx + rx, cy - 3 * Km)], 6.5 * Km)
        if m.get('duoi'):
            yd = cy - ry * 0.25 if kieu in ('mo', 'to') else cy + 2 * K
            _net(b, [(cx + s * rx * 0.85, yd), (cx + s * (rx + 11 * K), yd - 9 * K)], 5.0 * K)
        # lông mày: nghiêng>0 = đầu trong nhướng lên (buồn), <0 = chau xuống (giận)
        L = 23 * K
        y = m['may_y'] - nang
        trong = (cx - s * L, y + 3 * K - nghieng)
        ngoai = (cx + s * L, y + 3 * K + nghieng * 0.4)
        dinh = (cx - s * 2 * K, y - 5 * K - nghieng * 0.3)
        net = [ngoai, dinh, trong] if s < 0 else [trong, dinh, ngoai]
        day = 6.0 * K * may.get('day', 1.0)
        if may.get('vien'):
            _net(b, net, day + 5 * K, may['vien'])
        _net(b, net, day, may.get('mau', '#2A2226'))
        if 'nuoc_mat' in them:
            _giot(b, cx + s * rx * 0.6, cy + ry + 14 * K, 7 * K, '#8FD3F4', 3.2 * K)
    mx, my = m['mieng']
    mi = bc.get('mieng')
    w = 4.5 * K
    K_goc, K = K, K * m.get('co_mieng', 1.0)
    moi = m.get('moi')
    net_moi = '#7A0A12' if moi else MUC
    if mi == 'cuoi':
        b.khoi(cong([(mx - 18 * K, my - 4 * K, 0), (mx + 18 * K, my - 4 * K, 0), (mx, my + 13 * K)]), '#8E3B3B', vien=w, dang=False)
    elif mi == 'cuoi_nhe':
        _net(b, [(mx - 15 * K, my - 2 * K), (mx, my + 8 * K), (mx + 15 * K, my - 2 * K)], w, net_moi)
    elif mi == 'nhech':
        _net(b, [(mx - 13 * K, my + 3 * K), (mx + 4 * K, my + 4 * K), (mx + 15 * K, my - 3 * K)], w, net_moi)
    elif mi == 'buon':
        _net(b, [(mx - 13 * K, my + 7 * K), (mx, my - 1 * K), (mx + 13 * K, my + 7 * K)], w, net_moi)
    elif mi == 'buon_nhe':
        _net(b, [(mx - 11 * K, my + 5 * K), (mx, my + 1 * K), (mx + 11 * K, my + 5 * K)], w * 0.85, net_moi)
    elif mi == 'gian':
        _net(b, [(mx - 15 * K, my + 5 * K), (mx - 6 * K, my + 1 * K), (mx + 6 * K, my + 1 * K), (mx + 15 * K, my + 5 * K)], w, net_moi)
    elif mi == 'meo':
        _net(b, [(mx - 15 * K, my + 4 * K), (mx - 7 * K, my - 1 * K), (mx, my + 4 * K), (mx + 7 * K, my - 1 * K), (mx + 15 * K, my + 4 * K)], w * 0.93, net_moi)
    elif mi == 'mim':
        _net(b, [(mx - 9 * K, my + 2 * K), (mx + 9 * K, my + 2 * K)], w, net_moi)
    elif mi == 'o':
        b.khoi(elip(mx, my + 3 * K, 7.5 * K, 9.5 * K), '#8E3B3B', vien=w, dang=False)
    elif mi == 'dong':
        _net(b, [(mx - 10 * K, my + 2 * K), (mx, my + 4 * K), (mx + 10 * K, my + 2 * K)], w, net_moi)
    elif mi == 'nua':
        b.khoi(elip(mx, my + 3 * K, 10 * K, 5 * K), '#8E3B3B', vien=w, dang=False)
    elif mi == 'mo':
        b.khoi(elip(mx, my + 4 * K, 11 * K, 9.5 * K), '#8E3B3B', vien=w, dang=False)
        b.to(elip(mx, my + 9 * K, 6.5 * K, 3.2 * K), '#E07C7C')
    if moi and mi in (None, 'cuoi_nhe', 'nhech', 'mim', 'dong', 'buon', 'buon_nhe'):
        # môi tô son: thấu kính đỏ dưới nét miệng
        b.khoi(cong([(mx - 16 * K, my + 2 * K, 0), (mx, my - 5 * K), (mx + 16 * K, my + 2 * K, 0), (mx, my + 10 * K)]),
               moi, vien=3.0 * K, dang=False)
        _net(b, [(mx - 15 * K, my + 2 * K), (mx, my + 3 * K), (mx + 15 * K, my + 2 * K)], 2.6 * K, net_moi)
    K = K_goc
    if 'mo_hoi' in them:
        _giot(b, m['mat'][1][0] + 40 * K, m['may_y'] + 14 * K, 7 * K, '#8FD3F4', 3.2 * K)
    arr = np.array(b.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))
    out = img.convert('RGBA')
    out.alpha_composite(Image.fromarray(arr, 'RGBA'))
    return out.convert('RGB')


# ═════════════ chạy ═════════════
def lam(ma):
    m = chuan_bi(MAT[ma])
    goc_im = Image.open(os.path.join(DU, 'ref', 'character', m['tep'])).convert('RGB')
    a = np.asarray(goc_im).astype(int)
    m['da'] = mau_da(a, m)
    mask = tach_mask(a)
    sach = xoa_mat(a, m)
    thu_muc = os.path.join(DU, 'nhan-vat', 'bieu-cam', ma)
    os.makedirs(thu_muc, exist_ok=True)
    cat(np.asarray(sach).astype(int), mask).save(os.path.join(thu_muc, '_mat_trong.png'))
    ra = {}
    for ten, bc in BIEU_CAM.items():
        bc = dict(bc)
        if ten not in KHONG_DOI_GOC:
            # miệng riêng của nhân vật chỉ thay chỗ biểu cảm CHƯA có miệng (goc, chop) – không đè 'cuoi_nhe'
            bc.update({k: v for k, v in m.get('goc', {}).items() if not (k == 'mieng' and bc.get('mieng'))
                       and not (ten.startswith('noi') and k == 'mieng') and not (ten == 'chop' and k == 'nhin')})
        full = ve_mat(sach, m, bc)
        cat(np.asarray(full).astype(int), mask).save(os.path.join(thu_muc, ten + '.png'))
        ra[ten] = full
    # biểu cảm + miệng đang nói (<bc>__mo, <bc>__nua): giữ mắt/mày của biểu cảm, chỉ đổi miệng → nhép môi không mất cảm xúc
    for ten in m.get('noi_theo', []):
        for mieng in ('mo', 'nua'):
            bc = dict(BIEU_CAM[ten], mieng=mieng)
            cat(np.asarray(ve_mat(sach, m, bc)).astype(int), mask).save(os.path.join(thu_muc, '%s__%s.png' % (ten, mieng)))
    luu ={k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in m.items()}
    with open(os.path.join(thu_muc, 'bieu_cam.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(nhan_vat=ma, mat=luu, bieu_cam=BIEU_CAM), f, ensure_ascii=False, indent=1)
    K = m['k']
    cx = (m['mat'][0][0] + m['mat'][1][0]) / 2
    cy = m['mat'][0][1]
    box = tuple(int(v) for v in (cx - 160 * K, cy - 120 * K, cx + 160 * K, cy + 200 * K))
    o = 300
    cells = [('Ảnh gốc Gemini', goc_im)] + [(t, ra[t]) for t in BIEU_CAM]
    cot = 5
    hang = (len(cells) + cot - 1) // cot
    bang = Image.new('RGB', (cot * (o + 10) + 10, hang * (o + 40) + 10), (245, 240, 228))
    d = ImageDraw.Draw(bang)
    f = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 20)
    for i, (t, im) in enumerate(cells):
        x, y = 10 + (i % cot) * (o + 10), 10 + (i // cot) * (o + 40)
        bang.paste(im.crop(box).resize((o, o), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + o, y + o), outline=(40, 30, 24), width=2)
        d.text((x + 6, y + o + 8), t, font=f, fill=(40, 30, 24))
    bang.save(os.path.join(thu_muc, '_bang.png'))
    print(ma, 'k=%.2f' % K, '→', thu_muc)
    return {t: ra[t].crop(box).resize((200, 200), Image.LANCZOS) for t in ('goc', 'vui', 'buon', 'khoc', 'gian', 'ngac_nhien', 'cam_nin')}


def bang_tong(tat_ca):
    ten = list(next(iter(tat_ca.values())).keys())
    o = 200
    bang = Image.new('RGB', (180 + len(ten) * (o + 6), 40 + len(tat_ca) * (o + 6)), (245, 240, 228))
    d = ImageDraw.Draw(bang)
    f = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 18)
    for j, t in enumerate(ten):
        d.text((180 + j * (o + 6) + 6, 10), t, font=f, fill=(40, 30, 24))
    for i, (ma, cells) in enumerate(tat_ca.items()):
        y = 40 + i * (o + 6)
        d.text((8, y + o // 2 - 10), ma, font=f, fill=(40, 30, 24))
        for j, t in enumerate(ten):
            bang.paste(cells[t], (180 + j * (o + 6), y))
    p = os.path.join(DU, 'nhan-vat', 'bieu-cam', '_tong.png')
    bang.save(p)
    print(p)


if __name__ == '__main__':
    ds = sys.argv[1:] or list(MAT)
    tat_ca = {ma: lam(ma) for ma in ds}
    if len(ds) > 1:
        bang_tong(tat_ca)
