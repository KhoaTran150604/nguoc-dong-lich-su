"""Đông Hải Long Vương (Ngao Quảng) – spec cho Bộ Bút. Tự thiết kế, chuẩn nét Sa Tăng / Thiên Bồng.

Đặc trưng nhận diện: 2 SỪNG RỒNG vàng có nhánh · 2 sợi RÂU RỒNG dài vươn ngang rủ xuống ·
râu bạc dài (ông vua già) · MIỆN VÀNG thấp · long bào XANH LAM viền vàng · hốt ngọc lục (cầm thấp, một tay).
Dáng 'map' (oai, bệ vệ). Mặt người già hiền, hơi lo. KHÔNG CỔ.
"""
NV = dict(
    ten='Đông Hải Long Vương', ma='long-vuong', dang='map',
    mau=dict(
        da='#EEC9A0', toc='#D9D5CA', rau='#ECE8DC', rau_rong='#E2B13C', vang='#E2B13C', ngoc='#2F8F7A',
        ao='#2F6EA0', ao_trong='#F2E8D2', co='#E2B13C', dai='#E2B13C', gau='#23557E', no='#2F8F7A',
        ngoc_hot='#5FB39C',
    ),
    tai=dict(trai=(-0.97, 0.18, 0.19, 0.24, 12), phai=(0.99, 0.14, 0.09, 0.15, -10)),
    toc=dict(
        chan=[(-1.10, 0.02), (-0.88, -0.40), (-0.45, -0.60), (0.20, -0.64), (0.72, -0.54), (1.10, -0.06)],
        no=0.05,
        soi=[[(-0.55, -0.80), (-0.36, -0.64)], [(0.52, -0.82), (0.60, -0.64)]],
    ),
    sung=[dict(goc=(-0.62, -0.78), dinh=(-1.12, -1.42), nhanh=(-1.06, -1.02), day=0.21, cong=0.14),
          dict(goc=(0.78, -0.72), dinh=(1.28, -1.36), nhanh=(1.22, -0.98), day=0.21, cong=-0.14)],
    mien=dict(
        vanh=[(-1.12, -0.06), (-0.88, -0.44), (-0.45, -0.66), (0.20, -0.70), (0.72, -0.60), (1.12, -0.24)],
        day=0.14, truoc=0.10, no=0.08,
        canh=[(-0.40, 0.22, 0.50), (0.05, 0.28, 0.72), (0.52, 0.22, 0.52)],
        tua=[], hoa_dien=None, ngoc_vanh=[-0.70, 0.75],
    ),
    rau=dict(   # râu bạc dài: dải quanh hàm + chòm dài rủ ngực + ria mép
        mep=[(-0.98, 0.26), (-0.70, 0.46), (-0.30, 0.62), (0.10, 0.68), (0.50, 0.64), (0.80, 0.48), (1.00, 0.28)],
        no=0.05, chom=(0.30, 0.98), chom_dai=0.95,
        ria=(0.34, 0.37),
        soi=[[(0.10, 1.10), (0.18, 1.40)], [(0.46, 1.10), (0.42, 1.38)]],
    ),
    rau_rong=dict(goc=[(-0.30, 0.30), (0.95, 0.30)], dai=1.00, cong=1.10, day=0.16),
    mat=dict(
        vt=[(0.04, -0.03), (0.66, -0.03)], bieu_cam='hien',
        mieng='cuoi', mieng_vt=(0.34, 0.47), mieng_rong=0.24,
        mau_may='#8E8676', may_day=0.12,
    ),
    ao=dict(dai=(1.22, 1.42), v=(0.22, 0.46), gau=1.90, co_day=0.13),
    vu_khi=dict(kieu='hot', ha=0.55, dai=1.45, rong=0.16),
)
