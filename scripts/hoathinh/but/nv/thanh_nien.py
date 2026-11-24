"""Anh thanh niên – ★ NHÂN VẬT GỐC (người dùng chốt 25/11/2026) ★ của dự án limited animation văn học VN.
Mọi nhân vật mới chép spec này rồi chỉ đổi màu, tóc, mặt, phụ kiện; GIỮ khung đầu (dau_hinh), thân (K từ nhu.py),
vị trí mắt/mày/mũi/miệng, độ dày nét, rung=(5, 0.5), phang=True.
Nguồn: vẽ lại nhân vật mẫu người dùng gửi 24/11/2026 (hoạt hình Chí Phèo).

THÂN giữ nguyên bản Nhu đã chốt (không sửa). Đầu theo mẫu, số đo lấy từ ảnh gốc (R≈163px, tâm đầu (213,189)):
đầu tròn thon dần xuống cằm · da #FEE5DD · tóc nâu nhạt #876B56 rối: mái nhọn chĩa xuống tới mày, mai trái
phủ ngang má, chỏm tóc vểnh nhọn về phía trên-phải · tai trái nằm trên mảng tóc mai · mắt vòng đen tâm trắng
· mày cong · mũi móc nhỏ · miệng cười mỉm · khăn quàng caro tách đầu với thân (không vẽ cổ).
Vòng chuốt 25/11 theo góp ý Gemini: thêm miệng + mũi, mày cong hạ sát mắt, mắt to + gần tâm mặt hơn,
đầu bớt bè thon về cằm, chỏm phải nhọn hơn, khăn caro ở cổ.
"""
from nv.nhu import NV as _NHU

NV = dict(
    ten='Anh thanh niên', ma='thanh-nien', dang='chuan',
    R=_NHU['R'], head_c=_NHU['head_c'],
    # đầu tròn, thon dần xuống cằm (đo gốc: mép phải 0.97R ở y+0.2, 0.83R ở y+0.61, 0.67R ở y+0.79)
    K=dict(_NHU['K'], dau_hinh=[(0.0, -1.0), (0.55, -0.88), (0.88, -0.52), (0.99, 0.0), (0.96, 0.30),
                               (0.88, 0.52), (0.74, 0.74), (0.48, 0.93), (0.0, 1.01)]),
    rung=(5, 0.5), phang=True,
    mau=dict(_NHU['mau'], toc='#876B56'),
    toc=dict(
        # chân tóc (đo lưới R ảnh gốc 25/11): mai trái phủ tới y+0.6, tóc mai nhọn trước tai (−0.47, 0.30),
        # mái 4 lọn nhọn chĩa xuống ở y≈−0.15…−0.18, khe giữa lọn lên tới y≈−0.45…−0.58, lọn phải phủ mép đầu
        chan=[(-0.99, 0.62), (-0.86, 0.60, 0), (-0.74, 0.42), (-0.47, 0.30, 0), (-0.40, -0.45, 0),
              (-0.21, -0.18, 0), (0.01, -0.58, 0), (0.16, -0.18, 0), (0.25, -0.42, 0), (0.48, -0.15, 0),
              (0.55, -0.48, 0), (0.77, -0.11, 0), (0.88, -0.30, 0), (1.06, -0.17, 0), (1.06, -0.30)],
        # vòm tóc: đỉnh thấp (−1.07), dốc nhẹ lên phải; 2 chỏm VUỐT NGANG sang phải (không dựng đứng)
        vom=[(-0.86, 0.62), (-1.00, 0.30), (-1.00, -0.20), (-0.92, -0.55), (-0.74, -0.78), (-0.46, -0.90),
             (-0.12, -1.00), (0.20, -1.06), (0.50, -1.08), (0.72, -1.06), (0.90, -1.02, 0), (0.56, -0.90, 0),
             (0.86, -0.76), (1.13, -0.58, 0), (0.97, -0.52, 0), (1.02, -0.35), (1.05, -0.17, 0),
             (0.98, 0.10), (0.80, 0.70)],
        # sợi tóc mảnh, thuôn: chữ W ở mảng tóc mai trái + 1 sợi tách chỏm dưới
        soi=[[(-0.84, -0.58), (-0.82, -0.10)], [(-0.82, -0.10), (-0.60, -0.60)], [(-0.60, -0.60), (-0.65, -0.10)],
             [(-0.65, -0.10), (-0.44, -0.48)], [(0.70, -0.72), (0.92, -0.66), (1.10, -0.59)]],
        mau_soi='#0A0807', soi_day=0.06,
    ),
    tai=dict(trai=(0.0, 0.0, 0.01, 0.01, 0), phai=(0.0, 0.0, 0.01, 0.01, 0)),     # tai thường giấu – dùng tai_noi
    # tai nhỏ chữ C nằm GỌN trong mảng tóc mai (gốc: tâm (−0.62, 0.23), cao ~0.30R), không lồi ra viền
    tai_noi=dict(vt=(-0.64, 0.24), rx=0.13, ry=0.16, xoay=0, kieu='C'),
    mat_ct=dict(
        bieu_cam='hien', ep=dict(may=(0.03, 0.03), mieng='nho'),
        vt=[(-0.03, 0.09), (0.61, 0.09)], rx=0.095, ry=0.105, mat_xa=1.0, nguoi=0.0,
        mui=True, mui_vt=(0.33, 0.30), mau_mui='#0A0807', ma_k=0, mat_vien=0.067,
        mau_may='#0A0807', may_day=0.062, may_rong=0.38, may_cao=0.235, may_cong=0.05,
        mieng_vt=(0.27, 0.60), mieng_rong=0.40,
    ),
    ao_cuc=dict(gau=1.55, chan=False, tay=False, nep_x=0.12,
                cuc=(0.30, 0.62, 0.94, 1.26), nep=[[(-0.40, 0.60), (-0.36, 0.95)]]),
    # khăn quàng caro: vòng ôm dưới cằm + 1 tà buông trước ngực bên trái (đo gốc: vòng x ±0.55R, y 0.95–1.42R;
    # tà x −0.39…−0.02R, xuống tới y 2.05R)
    khan_caro=dict(
        o=0.14,
        vong=[(-0.60, 0.90), (0.0, 0.96), (0.60, 0.90), (0.62, 1.12), (0.30, 1.40), (0.0, 1.43), (-0.36, 1.38),
              (-0.63, 1.14)],
        ta=[(-0.42, 1.20), (-0.04, 1.24), (-0.03, 2.05, 0), (-0.40, 2.05, 0)],
        tua=[(-0.36, 2.05), (-0.28, 2.05), (-0.20, 2.05), (-0.12, 2.05), (-0.05, 2.05)],
        nep=[[(0.10, 1.04), (0.20, 1.24), (0.16, 1.42)]],
    ),
)
