"""Nhu (Ở hiền – Nam Cao) – spec Bộ Bút, vẽ lại 23/11/2026.

PHONG CÁCH NHU (chốt trước khi vẽ, KHÔNG chép chi tiết của anh thanh niên):
- Cô gái hiền, nhỏ nhắn. Tóc đen nâu BÚI THẤP sau gáy; mái ngang mềm, không răng cưa, không chỏm vuốt.
- Mắt tròn nhỏ hiền, mày mảnh; miệng cười nhẹ kín. Không khăn quàng, không tai chữ C.
- Áo cánh nâu cúc giữa, quần đen ở đáy thân.
Luật chung giữ lại (bắt buộc cho mọi nhân vật): không vẽ cổ, đầu đặt thẳng lên thân, nét rung=(5, 0.5), phang=True.
"""
NV = dict(
    ten='Nhu', ma='nhu', dang='chuan',
    R=130, head_c=(400, 300),
    # thân 'bia mộ' của Nhu (đo theo R đầu), đầu tròn thon nhẹ xuống cằm
    K=dict(than_lech_x=0.0, than_tren_y=0.85, than_cao=2.20, than_rong_tren=1.10, than_rong_duoi=1.52,
           than_phinh=0.07, than_bo_tren=0.40, than_bo_duoi=0.30,
           dau_hinh=[(0.0, -1.0), (0.80, -0.82), (0.97, -0.30), (0.98, 0.10), (0.92, 0.45),
                     (0.72, 0.76), (0.40, 0.95), (0.0, 1.00)]),
    rung=(5, 0.5), phang=True,
    mau=dict(da='#FEE5DD', toc='#3E2A22', tai_trong='#F2B9AE', ao='#8E3B2E', quan='#444448', cuc='#4A3026',
             vay='#2A2A30', yem='#B5474C', khan='#7A5A48'),
    # khăn vấn trán nâu (theo ảnh mẫu): dải ôm đầu ngang trán, nút buộc bên phải, tóc vẫn búi sau gáy
    khan_tran=dict(tren=-0.66, duoi=-0.36, nut=(0.92, -0.42)),
    # búi tóc thấp sau gáy (đặc trưng của Nhu)
    bui=dict(vt=(-0.86, 0.62), r=0.28, xoay=-25),
    toc=dict(
        # mái ngang mềm: đường chân tóc gợn nhẹ, không nhọn như răng cưa
        chan=[(-0.98, 0.20), (-0.80, -0.22, 0), (-0.56, -0.34), (-0.30, -0.28), (-0.10, -0.40),
              (0.12, -0.30), (0.34, -0.38), (0.56, -0.26), (0.78, -0.34), (0.98, -0.12)],
        vom=[(-0.86, 0.50), (-1.00, 0.10), (-0.96, -0.40), (-0.78, -0.76), (-0.42, -0.96),
             (0.00, -1.04), (0.42, -0.98), (0.76, -0.80), (0.96, -0.44), (1.02, -0.10), (0.92, 0.36)],
        soi=[],
        mau_soi='#0A0807', soi_day=0.05,
    ),
    tai=dict(trai=(-0.97, 0.14, 0.15, 0.20, 10), phai=(0.97, 0.12, 0.06, 0.12, -10)),
    # mắt tròn nhỏ hiền, miệng cười nhẹ (không dùng mắt/mũi chuẩn của anh thanh niên)
    mat_ct=dict(
        bieu_cam='hien', vt=[(-0.04, 0.08), (0.55, 0.08)], rx=0.105, ry=0.12, mat_xa=0.92, nguoi=0.42, nguoi_tron=True,
        mieng_vt=(0.30, 0.50), mieng_rong=0.20, mui=False, ma_k=0,
        mau_may='#2A1E1A', may_day=0.04, may_rong=0.18, may_cao=0.25, mat_vien=0.042,
        moi_trau=False, rang_den=False,
    ),
    # áo lá đỏ không tay + thắt lưng nâu + váy đen (theo ảnh mẫu anh gửi): không cúc, không yếm, không nẹp
    ao_vay=dict(gau=1.55, yem=False, nep_x=None, cuc=(), that_lung=True, mau_that_lung='#6B4A36'),
)
