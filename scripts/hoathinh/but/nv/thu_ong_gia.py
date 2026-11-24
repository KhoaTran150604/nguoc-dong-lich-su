"""Ông già (THỬ) – kiểm tra bộ mặt nét mat_vn theo mẫu hoạt hình người dùng gửi 24/11/2026.
Tóc bạc chải ngược có sợi sáng, mắt mí trĩu + túi mắt, ria mép rủ, nếp nhăn trán, áo vàng cúc tàu."""
NV = dict(
    ten='Ông già (thử)', ma='thu-ong-gia', dang='chuan',
    R=155, head_c=(400, 330),
    K=dict(dau_hinh=[(0.0, -1.00), (0.55, -0.88), (0.94, -0.56), (1.10, -0.12), (1.12, 0.24), (1.02, 0.58),
                     (0.78, 0.85), (0.40, 0.98), (0.0, 1.00)],
           than_lech_x=0.0, than_tren_y=0.90, than_cao=1.70, than_rong_tren=1.10, than_rong_duoi=1.42,
           than_bo_tren=0.14, than_bo_duoi=0.30),
    mau=dict(da='#FCE3DA', toc='#8E8E92', tai_trong='#F0B8A8', ao='#F2D27A', quan='#F2D27A', cuc='#3A2A20'),
    bui=dict(vt=(-1.02, 0.50), r=0.28, xoay=-30),
    toc=dict(
        chan=[(-1.18, 0.30), (-1.06, -0.10), (-0.80, -0.40), (-0.40, -0.58), (0.10, -0.62), (0.55, -0.56),
              (0.90, -0.34), (1.08, -0.04), (1.18, 0.30)],
        no=0.12, mau_soi='#D2D2D6',
        soi=[[(-0.70, -0.70), (-0.30, -0.86)], [(-0.10, -0.92), (0.35, -0.86)], [(0.50, -0.78), (0.86, -0.56)],
             [(-0.95, -0.30), (-0.70, -0.55)]],
    ),
    tai=dict(trai=(-1.11, 0.32, 0.15, 0.20, 10), phai=(1.11, 0.32, 0.15, 0.20, -10)),
    mat_vn=dict(
        vt=[(-0.42, 0.10), (0.42, 0.10)], bieu_cam='hien', mi='gia', rx=0.14, ry=0.12, tui=2,
        mieng='buon', mieng_vt=(0.0, 0.66), mieng_rong=0.16,
        mau_may='#3A3A3E', may_day=0.08, mui_vt=(0.02, 0.30),
        ria=dict(vt=(0.0, 0.48), mau='#2A2A2E', day=0.07, dai=0.26),
        nep=[[(-0.30, -0.30), (0.0, -0.34), (0.30, -0.30)], [(-0.20, -0.20), (0.02, -0.23), (0.22, -0.20)],
             [(-0.62, 0.42), (-0.70, 0.58)], [(0.62, 0.42), (0.70, 0.58)]],
        mau_ma='#F6C2B8',
    ),
    ao_cuc=dict(gau=1.20, chan=False, tay=False, nep_x=0.0, cuc=(0.25, 0.52, 0.80)),
)
