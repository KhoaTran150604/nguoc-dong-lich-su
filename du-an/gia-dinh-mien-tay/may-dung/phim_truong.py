"""PHIM TRƯỜNG có "giấy tờ": mỗi đồ vật khai báo chỗ chiếm sàn, mặt đỡ, điểm đứng – máy tự kiểm va chạm.

Toạ độ: x = ngang (px nền), z = độ sâu = y màn hình của đường chân (tường sau nhỏ, sát máy lớn).
Chỗ chiếm sàn = hình chữ nhật [x0, x1] × [z0, z1] nhìn từ trên xuống.
"""
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(DIR, '..')
for d in ('nen', 'ui', 'nhan-vat'):
    sys.path.insert(0, os.path.join(GOC, d))
import skia  # noqa: E402
from nhan_vat import to, net, poly, oval  # noqa: E402

TT = None          # nen/tang_tret – nạp chậm (vẽ nền tốn ~1s)


# =================================================================== loại đồ vật (vẽ + giấy tờ)
def _ghe_dau_ve(c, o):
    import tap05 as T5
    T5.ghe_nhua(c, o['x'], o['z'], 1.4, 3)


def _to_ve(c, x, y, s=0.9):
    """tô sứ chỉ xanh – đáy ở (x, y)."""
    w, h = 62 * s, 30 * s
    p = poly([(x - w, y - h), (x + w, y - h), (x + w * 0.6, y), (x - w * 0.6, y)])
    c.drawPath(p, to(0xFFF2EFE8)); c.drawPath(p, net(3))
    c.drawPath(oval(x, y - h, w, 11 * s), to(0xFFE6DFD2)); c.drawPath(oval(x, y - h, w, 11 * s), net(3, 0xFF3E6E9A))


def _thau_ve(c, o):
    x, z = o['x'], o['z']
    c.drawPath(poly([(x - 70, z - 30), (x + 70, z - 30), (x + 54, z), (x - 54, z)]), to(0xFFBFC6CA))
    c.drawPath(poly([(x - 70, z - 30), (x + 70, z - 30), (x + 54, z), (x - 54, z)]), net(3))
    c.drawPath(oval(x, z - 30, 70, 11), to(0xFF9CC0D0)); c.drawPath(oval(x, z - 30, 70, 11), net(2.5))


LOAI = {
    # đồ đặt sàn: rong (ngang), sau (sâu), cao (mặt trên so với đường chân), ve
    'ghe_dau': dict(rong=118, sau=36, cao=120, mat_rong=120, suc_chua=1, ve=_ghe_dau_ve, dung_duoc=True),
    'thau':    dict(rong=140, sau=40, cao=30, ve=_thau_ve),
    # đồ cầm tay: rong, cao, ve(c, x, y_day)
    'to':      dict(rong=112, cao=27, cam_tay=True, ve_cam=_to_ve),
}


# =================================================================== phim trường: TẦNG TRỆT – góc phòng khách
def nap():
    """vẽ nền (không ghế đẩu cố định) + trả bảng giấy tờ phim trường."""
    global TT
    import tang_tret as TT_
    TT = TT_
    nen = TT.ve('chieu', dot=(), uot=(), ghe_dau=False).makeImageSnapshot()
    noc = TT.NOC_TIVI
    pt = dict(
        ten='Tầng trệt – góc phòng khách',
        nen=nen, W=TT.W, H=TT.H,
        san=dict(x0=950, x1=2790, z0=TT.TUONG_SAN, z1=1900),      # vùng sàn đi được (sau cầu thang không tính)
        tuong_z=TT.TUONG_SAN,
        # đồ CỐ ĐỊNH (đã vẽ trong nền) – chỉ khai chỗ chiếm + mặt đỡ
        co_dinh={
            'salon':   dict(x0=TT.SALON[0], x1=TT.SALON[1], z0=TT.TUONG_SAN, z1=TT.SALON_DAY + 5),
            'ke_tivi': dict(x0=TT.KE_TIVI_X, x1=TT.KE_TIVI_X + TT.KE_TIVI_W, z0=TT.TUONG_SAN, z1=TT.TUONG_SAN + 65),
            'cay':     dict(x0=TT.CAY_X - 80, x1=TT.CAY_X + 80, z0=TT.TUONG_SAN, z1=TT.TUONG_SAN + 80),
        },
        # MẶT ĐỠ: chỗ đặt đồ lên được (y = mặt trên), sức chứa
        mat={
            'tivi': dict(x0=TT.TIVI_X - 150, x1=TT.TIVI_X + 150, y=noc, z=TT.TUONG_SAN + 62, suc_chua=1, tam=TT.TIVI_X),
        },
        dat={},          # đồ DI ĐỘNG theo kịch bản: id -> dict(loai, x, z)
    )
    return pt


def dat(pt, id_, loai, x, z):
    L_ = LOAI[loai]
    o = dict(id=id_, loai=loai, x=x, z=z,
             x0=x - L_['rong'] / 2, x1=x + L_['rong'] / 2, z0=z - L_['sau'], z1=z)
    if L_.get('dung_duoc'):          # ghế: có mặt đứng/đặt + 2 điểm đứng bên cạnh
        o['mat_y'] = z - L_['cao']
        pt['mat'][id_] = dict(x0=x - L_['mat_rong'] / 2, x1=x + L_['mat_rong'] / 2, y=o['mat_y'], z=z, suc_chua=L_['suc_chua'], tam=x)
    pt['dat'][id_] = o
    return o


def diem(pt, ten, nua_rong=60):
    """điểm đứng có tên: 'ghe.trai' / 'ghe.phai' (sát cạnh, không đụng) hoặc 'x,z'."""
    if '.' in ten:
        id_, ben = ten.split('.')
        o = pt['dat'][id_]
        if ben == 'trai':
            return (o['x0'] - nua_rong - 4, o['z'])
        if ben == 'phai':
            return (o['x1'] + nua_rong + 4, o['z'])
        raise ValueError(f'không có điểm {ten}')
    x, z = ten.split(',')
    return (float(x), float(z))


def tat_ca_cho(pt):
    """mọi chỗ chiếm sàn: (tên, x0, x1, z0, z1, cố định?)"""
    out = [(k, v['x0'], v['x1'], v['z0'], v['z1'], True) for k, v in pt['co_dinh'].items()]
    out += [(k, v['x0'], v['x1'], v['z0'], v['z1'], False) for k, v in pt['dat'].items()]
    return out


def chong(a, b, le=0.0):
    """2 hình chữ nhật (x0, x1, z0, z1) chồng nhau bao nhiêu (px ngang, px sâu); 0 = không chồng."""
    dx = min(a[1], b[1]) - max(a[0], b[0]) - le
    dz = min(a[3], b[3]) - max(a[2], b[2]) - le
    return (dx, dz) if dx > 0 and dz > 0 else None


def kiem_bo_tri(pt):
    """kiểm 1 lần: đồ đặt có đè đồ khác / ra ngoài sàn không."""
    loi = []
    cho = tat_ca_cho(pt)
    for i, a in enumerate(cho):
        for b in cho[i + 1:]:
            if a[5] and b[5]:
                continue
            ch = chong(a[1:5], b[1:5])
            if ch:
                loi.append(f'❌ "{a[0]}" ĐÈ LÊN "{b[0]}" (chồng {ch[0]:.0f}px ngang × {ch[1]:.0f}px sâu)')
    s = pt['san']
    for k, o in pt['dat'].items():
        if o['x0'] < s['x0'] or o['x1'] > s['x1'] or o['z0'] < s['z0'] or o['z1'] > s['z1']:
            loi.append(f'❌ "{k}" nằm NGOÀI sàn')
    return loi
