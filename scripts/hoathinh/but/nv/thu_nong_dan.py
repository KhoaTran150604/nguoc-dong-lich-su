"""Ông nông dân (THỬ) – vẽ bám mẫu người dùng gửi 24/11/2026: đầu tròn to, khăn trán nâu đỏ thắt nút,
tóc bạc xoăn lún phún, mặt mat_ct (mắt bầu dục + ngươi, mày ngắn dày, chân chim, râu lún phún),
áo gi-lê nâu đỏ + khăn vắt vai, quần xanh đen. Không tay, không chân."""
NV = dict(
    ten='Ông nông dân (thử)', ma='thu-nong-dan', dang='chuan',
    R=155, head_c=(400, 330),
    K=dict(dau_hinh=[(0.0, -1.00), (0.62, -0.80), (0.98, -0.36), (1.06, 0.10), (0.96, 0.54), (0.66, 0.86),
                     (0.0, 1.00)],
           than_lech_x=0.0, than_tren_y=0.92, than_cao=1.70, than_rong_tren=1.10, than_rong_duoi=1.36,
           than_bo_tren=0.14, than_bo_duoi=0.28),
    mau=dict(da='#FCE0D6', toc='#7E7C80', tai_trong='#F0B4A8', khan='#7A3A36', ao='#6E2F2C',
             ao_trong='#34303A', quan='#2A2C3A', khan_vai='#C8D2D8'),
    toc=dict(
        chan=[(-1.10, 0.34), (-0.86, 0.22), (-0.84, -0.26), (-0.50, -0.62), (0.0, -0.70), (0.50, -0.62),
              (0.84, -0.26), (0.86, 0.22), (1.10, 0.34)],
        bup=list(range(-172, -6, 12)), bup_r=0.10, bup_d=1.0,
        mau_soi='#5A585C',
        soi=[[(-0.98, -0.10), (-0.94, 0.12)], [(0.98, -0.10), (0.94, 0.12)]],
    ),
    khan_tran=dict(tren=-0.70, duoi=-0.38, nut=(0.90, -0.46)),
    tai=dict(trai=(-1.03, 0.20, 0.14, 0.19, 10), phai=(1.03, 0.20, 0.14, 0.19, -10)),
    mat_ct=dict(
        bieu_cam='hien', vt=[(-0.36, 0.04), (0.36, 0.04)], gia=True, rau_cham=True,
        mau_may='#55535A', nep=[[(-0.22, 0.36), (-0.28, 0.50)], [(0.24, 0.36), (0.30, 0.50)]],
    ),
    ao_gile=dict(gau=1.22, khan_vai=True, tui_y=0.92),
)
