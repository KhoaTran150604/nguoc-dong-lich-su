"""MÁY DỰNG – đọc kịch bản máy (.txt ngắn) → kiểm lỗi bố cục → vẽ video.

    python dung.py kich-ban/thu-10s.txt            → kiểm lỗi + render ra/<tên>.mp4
    python dung.py kich-ban/thu-10s.txt --kiem     → chỉ kiểm lỗi (không vẽ)
    python dung.py kich-ban/thu-10s.txt --so-do    → ra/<tên>-so-do.png  (sơ đồ mặt bằng + đường đi)
    python dung.py kich-ban/thu-10s.txt --thu      → ra/<tên>-thu.png    (8 khung trích)
    python dung.py --duyet                         → ra/duyet-dong-tac.mp4 + .png (trang duyệt động tác)

Cú pháp kịch bản (mỗi dòng một lệnh, # là ghi chú):
    may <x> <y> <zoom>              khung máy 9:16 (tâm + phóng)
    dat <id> <loai> <x> <z>         đặt đồ di động lên sàn (ghe_dau, thau…)
    vat <id> <loai>                 khai đồ cầm tay (to…)
    vao <ten> <ma_nv> <x> <z> [cam=<vat>]   nhân vật có mặt từ đầu
    <giây> <ten> di <diem>          diem = "ghe.trai" | "ghe.phai" | "x,z"
                                    <giây> ghi "+0.3" = 0,3s SAU KHI dòng trước xong
    <giây> <ten> len <ghe>
    <giây> <ten> xuong <trai|phai>
    <giây> <ten> dat <vat> <mat>    mat = tivi | <id ghế>
    <giây> <ten> bc <bieu_cam>
    <giây> ghi "ma+0.2" = 0,2s SAU KHI Má xong động tác (mỗi lúc chỉ MỘT người diễn – máy báo ⚠️ nếu trùng)
    <giây> <ten> ngoi <ghe> · day <trai|phai> · chi <ten|x,y> · chong_nanh · giat
    het <giây>

  PHẦN DỰNG CẢ TẬP (thoại, cắt cảnh, hiệu ứng, âm thanh):
    khung <ten> <x> <y> <zoom>      đặt tên một góc máy;  may <ten>  = góc mở đầu
    thoai <thư mục>                 thư mục file giọng (tính từ gốc dự án), vd am-thanh/thoai-06
    nhac <file audio-library> [vol] nhạc nền (tự hạ khi có người nói)
    <giây> cat <ten khung>          cắt sang góc máy khác
    <giây> rung [giây]              rung máy
    <giây> chu "<chữ>" [x y cỡ]     chữ tượng thanh (vàng viền đen) ~1s
    <giây> dem "<chữ>"              số đếm đỏ góc trên (giữ tới khi đổi)
    <giây> sfx <tên> [vol]          tiếng động: ram tach tong xet sam gio dep cach ding pop bat
    <giây> <ten> noi <mã câu> "<chữ, **từ khoá**>"   bong bóng thoại + giọng + nhép miệng (dài = file giọng)
    <giây> <ten> icon <! ? mo_hoi gan tim sao hon>  icon bật trên đầu
  "+0.2" ở lệnh chung (cat, chu, sfx…) = 0,2s sau khi DÒNG TRƯỚC xong.
  Tự có: tiếng dép mỗi bước đi ¾, tiếng "cạch" khi đặt đồ, "pop" khi bật icon, "boing" khi giật mình.
"""
import math
import os
import shlex
import subprocess
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import skia  # noqa: E402
import phim_truong as P  # noqa: E402
import dong_tac as DT  # noqa: E402
import rig  # noqa: E402
from nhan_vat import to, net  # noqa: E402
import am  # noqa: E402
sys.path.insert(0, os.path.join(DIR, '..', 'ui')); sys.path.insert(0, os.path.join(DIR, '..', 'am-thanh'))
import hieu_ung as HU  # noqa: E402
from mo_mieng import tinh_mo  # noqa: E402
GOC = os.path.join(DIR, '..')
CHUNG = ('cat', 'rung', 'chu', 'dem', 'sfx')

W, H, FPS = 1080, 1920, 24
# thứ tự byte của skia khác theo máy (Windows: BGRA, Linux: RGBA) → báo đúng cho ffmpeg, không thì màu bị đảo
PIX = 'bgra' if skia.Surface(1, 1).makeImageSnapshot().colorType() == skia.ColorType.kBGRA_8888_ColorType else 'rgba'
RA = os.path.join(DIR, 'ra')
LOC = skia.SamplingOptions(skia.FilterMode.kLinear)
FONT = skia.Typeface('Segoe UI', skia.FontStyle.Bold())


# =================================================================== đọc kịch bản
def doc(duong):
    lines = []
    for i, ln in enumerate(open(duong, encoding='utf-8'), 1):
        ln = ln.split(' #')[0].strip()
        if ln and not ln.startswith('#'):
            lines.append((i, shlex.split(ln)))
    return lines


class Phim:
    def __init__(self, dong, pt=None):
        self.pt = dict(pt or P.nap())        # bản riêng: đồ đặt/vật của kịch bản này
        self.pt['dat'] = {}; self.pt['mat'] = {k: v for k, v in self.pt['mat'].items() if k == 'tivi'}
        self.pt['vat'] = {}
        self.may = (2250, 1230, 1.12)
        self.nv = {}          # ten -> dict(ma, st0, doan=[(t0, t1, dong_tac)], bc=[(t, bc)])
        self.vat_tt = {}      # vat -> [(t, trạng thái)]  ('tay', ten) | ('mat', id)
        self.het = 10.0
        self.loi = []
        self.khung, self.cat, self.rung, self.chu, self.dem = {}, [], [], [], []
        self.sfx, self.noi, self.icon = [], [], []
        self.thoai_dir, self.nhac = None, None
        lenh = []
        for i, w in dong:
            if w[0] == 'khung':
                self.khung[w[1]] = tuple(float(v) for v in w[2:5])
            elif w[0] == 'thoai':
                self.thoai_dir = os.path.join(GOC, w[1])
            elif w[0] == 'nhac':
                self.nhac = (w[1], float(w[2]) if len(w) > 2 else 0.5)
            elif w[0] == 'may':
                self.may = self.khung[w[1]] if w[1] in self.khung else tuple(float(v) for v in w[1:4])
            elif w[0] == 'dat':
                P.dat(self.pt, w[1], w[2], float(w[3]), float(w[4]))
            elif w[0] == 'vat':
                self.pt['vat'][w[1]] = dict(loai=w[2])
            elif w[0] == 'vao':
                ten, ma = w[1], w[2]
                if '.' in w[3] and not w[3].replace('.', '').isdigit():      # vao thanh bao ghe.trai
                    x, z = P.diem(self.pt, w[3], rig.hinh(ma, 0, 0)['nua_rong']); w = w[:4] + [''] + w[4:]
                else:
                    x, z = float(w[3]), float(w[4])
                cam = next((a.split('=')[1] for a in w[5:] if a.startswith('cam=')), None)
                st = dict(x=x, g=z, z=z, chan=DT.chan_tu_nhien(ma, x, z), cam=cam, tren=None)
                self.nv[ten] = dict(ma=ma, st0=st, doan=[], bc=[(0, 'thuong')], hat=len(self.nv) * 0.77)
                if cam:
                    self.vat_tt.setdefault(cam, []).append((0.0, ('tay', ten)))
            elif w[0] == 'het':
                self.het = float(w[1])
            else:
                lenh.append((w[0], i, w[1:]))
        self.loi += P.kiem_bo_tri(self.pt)
        self._dung(lenh)

    # ---------------------------------------------------------------- dựng dòng thời gian
    def _dung(self, lenh):
        st = {k: dict(v['st0']) for k, v in self.nv.items()}
        ban = {k: 0.0 for k in self.nv}
        truoc = 0.0                                  # lúc dòng trước xong (cho "+" ở lệnh chung)
        for t, i, (ten, *ts_) in lenh:              # theo thứ tự dòng trong file
            if ten in CHUNG:
                t = truoc + float(t[1:]) if t.startswith('+') else (
                    ban[t.split('+')[0]] + float(t.split('+')[1]) if '+' in t else float(t))
                a = ts_
                if ten == 'cat':
                    if a[0] not in self.khung:
                        self.loi.append(f'❌ dòng {i}: chưa khai "khung {a[0]} x y zoom"'); continue
                    self.cat.append((t, self.khung[a[0]]))
                elif ten == 'rung':
                    self.rung.append((t, float(a[0]) if a else 0.5))
                elif ten == 'chu':
                    x, y, co = (float(a[1]), float(a[2]), float(a[3])) if len(a) >= 4 else (540, 520, 120)
                    self.chu.append((t, a[0], x, y, co)); truoc = t + 1.0; continue
                elif ten == 'dem':
                    self.dem.append((t, a[0]))
                elif ten == 'sfx':
                    if a[0] not in am.SFX:
                        self.loi.append(f'❌ dòng {i}: không có tiếng "{a[0]}" (có: {" ".join(am.SFX)})'); continue
                    self.sfx.append((t, a[0], float(a[1]) if len(a) > 1 else None))
                truoc = t; continue
            dt, ts = ts_[0], ts_[1:]
            if ten not in self.nv:
                self.loi.append(f'❌ dòng {i}: không có nhân vật "{ten}"'); continue
            nv = self.nv[ten]
            if t.startswith('+'):                  # +0.2 = sau khi DÒNG TRƯỚC xong
                t = truoc + float(t[1:])
            elif '+' in t:                          # ma+0.2 = 0,2s SAU KHI Má xong động tác đang làm
                ai, off = t.split('+')
                if ai not in self.nv:
                    self.loi.append(f'❌ dòng {i}: không có nhân vật "{ai}" để đợi'); continue
                t = max(ban[ai] + float(off), ban[ten])
            else:
                t = float(t)
            if dt == 'bc':
                nv['bc'].append((t, ts[0])); truoc = t; continue
            if dt == 'icon':
                self.icon.append((t, ten, ts[0])); self.sfx.append((t, 'pop', None)); truoc = t; continue
            if dt == 'noi':
                if t < ban[ten] - 1e-6:
                    self.loi.append(f'❌ dòng {i}: {ten} còn đang làm động tác tới {ban[ten]:.2f}s – nói sau'); continue
                f = os.path.join(self.thoai_dir or '', ts[0] + '.wav')
                if not os.path.exists(f):
                    self.loi.append(f'❌ dòng {i}: không thấy file giọng {f}'); continue
                mo = tinh_mo(f, FPS, bu=0.04)
                dur = len(mo) / FPS
                self.noi.append((t, ten, f, ts[1] if len(ts) > 1 else '', dur, mo))
                ban[ten] = t + dur; truoc = t + dur; continue
            if t < ban[ten] - 1e-6:
                self.loi.append(f'❌ dòng {i} ({t}s): {ten} còn đang làm động tác trước tới {ban[ten]:.2f}s – dời lệnh "{dt}" ra sau')
                continue
            if dt == 'di':
                ts = [P.diem(self.pt, ts[0], rig.hinh(nv['ma'], 0, 0)['nua_rong'])]
            if dt == 'chi':                        # chi <tên nhân vật> | x,y  → điểm thế giới (mặt người kia)
                if ts[0] in self.nv:
                    o = st[ts[0]]; hb = rig.hinh(self.nv[ts[0]]['ma'], o['x'], o['g'])
                    ts = [(o['x'], hb['dau'][1] + hb['hh'] * 0.1)]
                else:
                    ts = [tuple(float(v) for v in ts[0].split(','))]
            if dt in ('chong_nanh', 'giat') and ts:
                ts = [float(ts[0])]
            if dt not in DT.THU_VIEN:
                self.loi.append(f'❌ dòng {i}: chưa có động tác "{dt}" trong thư viện'); continue
            kq = DT.THU_VIEN[dt](nv['ma'], st[ten], self.pt, *ts)
            self.loi += [f'{m}  (dòng {i}, {t:.1f}s)'.replace(f' {nv["ma"]} ', f' {ten} ', 1) for m in kq['loi']]
            nv['doan'].append((t, t + kq['dur'], kq['f'], st[ten], kq.get('giu', {})))
            for ts_, (viec, vat, (id_mat, x_mat)) in kq['su_kien']:
                self.vat_tt.setdefault(vat, []).append((t + ts_, ('mat', id_mat, x_mat)))
            for ts_, (viec, vat, (id_mat, x_mat)) in kq['su_kien']:
                self.sfx.append((t + ts_, 'cach', None))             # đồ chạm mặt đỡ → "cạch"
            if dt == 'giat':
                self.sfx.append((t + 0.1, 'bat', None))
            st[ten] = kq['cuoi']; ban[ten] = t + kq['dur']; truoc = ban[ten]
            if ban[ten] > self.het:
                self.loi.append(f'⚠️ {ten} "{dt}" xong lúc {ban[ten]:.1f}s – quá "het {self.het}"')
        self.st_cuoi = st
        # MỘT LÚC MỘT NGƯỜI DIỄN: 2 người làm động tác chồng giờ → khán giả không biết nhìn ai
        ds = [(t0, t1, ten) for ten, nv in self.nv.items() for (t0, t1, *_) in nv['doan']]
        for a_ in ds:
            for b_ in ds:
                if a_[2] < b_[2] and a_[0] < b_[1] - 0.05 and b_[0] < a_[1] - 0.05:
                    self.loi.append(f'⚠️ {a_[2]} ({a_[0]:.1f}–{a_[1]:.1f}s) và {b_[2]} ({b_[0]:.1f}–{b_[1]:.1f}s) diễn CÙNG LÚC'
                                    f' – cho người sau đợi: "{a_[2]}+0.1 {b_[2]} …"')

    # ---------------------------------------------------------------- truy vấn tại giây T
    def tt_vat(self, vat, T):
        v = None
        for t, s in self.vat_tt.get(vat, []):
            if T >= t:
                v = s
        return v

    def tu_the(self, ten, T):
        nv = self.nv[ten]
        st = nv['st0']
        p = None
        for t0, t1, f, st_dau, _ in nv['doan']:
            if T < t0:
                break
            if T < t1:
                p = dict(f(T - t0))
                if 'x' not in p:                   # động tác bị lỗi (đã báo ❌) → đứng yên tại chỗ
                    p = {k: st_dau[k] for k in ('x', 'g', 'z', 'chan')}
                break
            st = None
        if p is None:
            # đứng yên: trạng thái cuối của đoạn gần nhất đã xong
            xong = [d for d in nv['doan'] if d[1] <= T]
            if xong:
                t0, t1, f, _, giu = xong[-1]
                q = f(t1 - t0)
                if 'x' not in q:
                    q = xong[-1][3]
                p = {k: q[k] for k in ('x', 'g', 'z', 'chan') if k in q}
                p.update(giu)                      # tư thế GIỮ sau động tác (ngồi, chống nạnh…)
            else:
                s0 = nv['st0']; p = dict(x=s0['x'], g=s0['g'], z=s0['z'], chan=s0['chan'])
        p.setdefault('bc', DT.bac(nv['bc'], T))
        for t0, ai, f, chu_, dur, mo in self.noi:             # đang nói → miệng nhép theo giọng
            if ai == ten and t0 <= T < t0 + dur:
                m = mo[min(len(mo) - 1, int((T - t0) * FPS))]
                if m > 0:
                    p['mo'] = float(m)
        p = DT.dung_tho(p, T, nv['hat'])
        # đang cầm đồ mà động tác không lo tay → 2 tay ôm đồ trước ngực
        cam = [v for v in self.pt['vat'] if self.tt_vat(v, T) == ('tay', ten)]
        if cam and 'tay' not in p:
            L_ = P.LOAI[self.pt['vat'][cam[0]]['loai']]
            h = rig.hinh(nv['ma'], p['x'], p['g'], p.get('nhun', 0))
            nua = L_['rong'] / 2 - 6
            p.pop('tay_goc', None)
            if p.get('goc'):                      # xoay ¾: ôm đồ phía trước bụng, lệch về hướng đi
                cxo = p['x'] + p['huong'] * h['b'] * 0.55
                p['tay'] = {s: (cxo + s * nua * 0.8, h['nguc'][1] + 8) for s in (-1, 1)}
            else:
                p['tay'] = {s: (p['x'] + s * nua, h['nguc'][1]) for s in (-1, 1)}
        if cam and 'cam_o' not in p:
            p['cam_o'] = tuple((p['tay'][-1][i] + p['tay'][1][i]) / 2 for i in (0, 1))
        p['_cam'] = cam[0] if cam else None
        return p

    # ---------------------------------------------------------------- kiểm lỗi theo thời gian
    def kiem(self):
        loi = list(self.loi)
        da = set()

        def bao(msg):
            if msg.split(' lúc ')[0] not in da:
                da.add(msg.split(' lúc ')[0]); loi.append(msg)
        for i in range(int(self.het * 12) + 1):
            T = i / 12
            cx, cy, z = self.may_luc(T)
            kw = 1080 / z
            for ten, nv in self.nv.items():
                p = self.tu_the(ten, T)
                h = rig.hinh(nv['ma'], p['x'], p['g'])
                # bàn chân đang chạm SÀN thì không được giẫm lên đồ
                for s, q in (p.get('chan') or {}).items():
                    day = q[1] + h['cw'] * 0.8
                    if p.get('z', p['g']) == p['g'] and abs(day - p['g']) < 8:
                        ra_, vo_ = q[0] + s * h['cw'] * 2.9, q[0] - s * h['cw'] * 1.1     # dép chĩa ra ngoài
                        o = (min(ra_, vo_), max(ra_, vo_), p['g'] - 18, p['g'])
                        for (k, x0, x1, z0, z1, cd) in P.tat_ca_cho(self.pt):
                            if P.chong(o, (x0, x1, z0, z1)):
                                bao(f'❌ chân {ten} GIẪM LÊN "{k}" lúc {T:.2f}s')
                        s_ = self.pt['san']
                        if not (s_['x0'] < q[0] < s_['x1'] and s_['z0'] < p['g'] < s_['z1']):
                            bao(f'❌ {ten} bước RA NGOÀI sàn lúc {T:.2f}s')
                if z < self.may[2] * 1.5 and abs(p['x'] - cx) > kw / 2 - 40:      # cận cảnh cố ý chừa người: bỏ qua
                    bao(f'⚠️ {ten} ra NGOÀI khung máy lúc {T:.2f}s')
            dem = {}
            for v in self.pt['vat']:
                s = self.tt_vat(v, T)
                if s is None:
                    bao(f'❌ "{v}" LƠ LỬNG (không ai cầm, không nằm trên mặt nào) lúc {T:.2f}s')
                elif s[0] == 'mat':
                    dem[s[1]] = dem.get(s[1], 0) + 1
            for m, n in dem.items():
                if n > self.pt['mat'][m]['suc_chua']:
                    bao(f'❌ mặt "{m}" chứa {n} món – quá sức chứa {self.pt["mat"][m]["suc_chua"]} lúc {T:.2f}s')
        return loi

    # ---------------------------------------------------------------- vẽ 1 khung
    def may_luc(self, T):
        m = self.may
        for t, k in self.cat:
            if T >= t:
                m = k
        return m

    def ve(self, c, T, may=None, Wc=W, Hc=H, phu=True):
        cx, cy, z = may or self.may_luc(T)
        rx = 0.0
        for t, d in self.rung:
            if t <= T < t + d:
                rx = 14 * math.sin((T - t) * 60) * (1 - (T - t) / d)
        c.save(); c.translate(rx * Wc / W, 0)
        h = 1920 / z; w = h * Wc / Hc            # ô hẹp hơn 9:16 thì cắt hẹp, không bóp méo
        x0 = min(max(cx - w / 2, 0), self.pt['W'] - w); y0 = min(max(cy - h / 2, 0), self.pt['H'] - h)
        c.drawImageRect(self.pt['nen'], skia.Rect.MakeXYWH(x0, y0, w, h), skia.Rect.MakeWH(Wc, Hc), LOC)
        c.save(); c.scale(Wc / w, Hc / h); c.translate(-x0, -y0)
        lop = []
        for o in self.pt['dat'].values():
            lop.append((o['z'], 0, lambda o=o: P.LOAI[o['loai']]['ve'](c, o)))
        for v, info in self.pt['vat'].items():
            s = self.tt_vat(v, T)
            if s and s[0] == 'mat':
                m = self.pt['mat'][s[1]]
                lop.append((m['z'] + 0.5, 1, lambda m=m, info=info, x_=s[2]: P.LOAI[info['loai']]['ve_cam'](c, x_, m['y'])))
        for ten, nv in self.nv.items():
            p = self.tu_the(ten, T)
            zz = p.get('z', p['g'])
            lop.append((zz, 2, lambda p=p, nv=nv: rig.ve(c, nv['ma'], p)))
            if p['_cam']:
                L_ = P.LOAI[self.pt['vat'][p['_cam']]['loai']]
                x_, y_ = p['cam_o']
                lop.append((zz + (-0.01 if p.get('sau') else 0.01), 2,
                            lambda L_=L_, x_=x_, y_=y_: L_['ve_cam'](c, x_, y_ + L_['cao'] * 0.55)))
        for _, _, f in sorted(lop, key=lambda a: (a[0], a[1])):
            f()
        c.restore()
        c.restore()
        if phu:
            self._phu(c, T, x0, y0, Wc / w, Wc)

    def _phu(self, c, T, x0, y0, k, Wc):
        """lớp phủ (toạ độ màn hình 1080): bong bóng thoại, icon, chữ tượng thanh, số đếm."""
        c.save(); c.scale(Wc / W, Wc / W)
        k = k * W / Wc

        def man(x, y):
            return ((x - x0) * k, (y - y0) * k)

        def dau(ten):
            p = self.tu_the(ten, T); h = rig.hinh(self.nv[ten]['ma'], p['x'], p['g'], p.get('nhun', 0))
            return man(h['dau'][0], h['dau'][1] - h['hh'] * 0.5), h['hh'] * k
        for t0, s, x, y, co in self.chu:
            if t0 <= T < t0 + 1.1:
                HU.tuong_thanh(c, s, x, y, size=co, goc=-8, t=T - t0)
        dem = [d for d in self.dem if d[0] <= T]
        if dem:
            HU.tuong_thanh(c, dem[-1][1], 880, 360, size=110, goc=-6, col=0xFFFF5A4A, t=T - dem[-1][0])
        for t0, ten, kieu in self.icon:
            if t0 <= T < t0 + 1.0:
                (hx, hy), hh = dau(ten)
                HU.icon(c, kieu, hx + hh * 0.55, hy - hh * 0.15, s=max(0.6, min(1.3, hh / 260)), t=T - t0)
        for t0, ten, f, chu_, dur, mo in self.noi:
            if chu_ and t0 <= T < t0 + dur + 0.3:
                (hx, hy), hh = dau(ten)
                HU.bong_thoai(c, chu_, hx, max(110, hy - 300), (hx, hy - 24), size=46, rong=560, t=T - t0)
        c.restore()


# =================================================================== xuất
def render(phim, out, may=None):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    s = skia.Surface(W, H)
    tieng = []
    if phim.sfx or phim.noi or phim.nhac or any(nv['doan'] for nv in phim.nv.values()):
        wav = out[:-4] + '.wav'
        am.tron(phim.het, phim.sfx + buoc_chan(phim), [(t, f) for t, _, f, *_ in phim.noi], phim.nhac, wav)
        tieng = ['-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', PIX, '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-'] + tieng + ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out],
                          stdin=subprocess.PIPE)
    n = int(phim.het * FPS)
    for i in range(n):
        phim.ve(s.getCanvas(), i / FPS, may)
        ff.stdin.write(s.makeImageSnapshot().tobytes())
        if i % 48 == 0:
            print(f'  {i}/{n}', flush=True)
    ff.stdin.close(); ff.wait()


def buoc_chan(phim):
    """tiếng dép tự động: mỗi lần bàn chân chạm sàn khi đi ¾."""
    out = []
    for ten, nv in phim.nv.items():
        truoc = None
        for i in range(int(phim.het * 100)):
            p = phim.tu_the(ten, i / 100)
            if p.get('goc') and p.get('v', 0) > 0.15:
                k = int(p['chu_ky'] * 2)
                if truoc is not None and k != truoc:
                    out.append((i / 100, 'dep', None))
                truoc = k
            else:
                truoc = None
    return out


def chu(c, s, x, y, size, col=0xFF333333, giua=False):
    f = skia.Font(FONT, size)
    c.drawString(s, x - (f.measureText(s) / 2 if giua else 0), y, f, to(col))


def thu(phim, out, n=8):
    cw, ch = 270, 480
    o = skia.Surface(cw * 4 + 50, (ch + 50) * 2 + 20); c = o.getCanvas(); c.clear(0xFFFFFFFF)
    s = skia.Surface(W, H)
    for i in range(n):
        T = phim.het * i / (n - 1) * 0.999
        phim.ve(s.getCanvas(), T)
        x, y = 10 + (i % 4) * (cw + 10), 40 + (i // 4) * (ch + 50)
        c.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH(x, y, cw, ch), LOC)
        chu(c, f'{T:.1f}s', x + cw / 2, y - 8, 22, giua=True)
    o.makeImageSnapshot().save(out, skia.kPNG)


def so_do(phim, out, loi):
    """sơ đồ mặt bằng nhìn từ trên: đồ cố định (xám), đồ đặt (cam), điểm đứng, đường đi theo giây, lỗi (đỏ)."""
    pt = phim.pt
    X0, X1, Z0, Z1 = 1350, 2850, pt['tuong_z'] - 20, 1720
    OW, OH = 1600, 1000
    kx = (OW - 120) / (X1 - X0); kz = kx * 2.2          # kéo giãn chiều sâu cho dễ nhìn

    def M(x, z):
        return 60 + (x - X0) * kx, 150 + (z - Z0) * kz
    o = skia.Surface(OW, OH); c = o.getCanvas(); c.clear(0xFFFFFFFF)
    chu(c, f'SƠ ĐỒ MẶT BẰNG – {pt["ten"]} (nhìn từ trên xuống, máy quay ở dưới)', 40, 50, 30)
    chu(c, 'xám = đồ cố định · cam = đồ đặt theo kịch bản · chấm xanh = điểm đứng · đường xanh = Thanh đi (nhãn = giây)', 40, 88, 20, 0xFF666666)
    s_ = pt['san']
    a, b = M(max(s_['x0'], X0), s_['z0']), M(min(s_['x1'], X1), min(s_['z1'], Z1))
    c.drawRect(skia.Rect.MakeLTRB(*a, *b), to(0xFFF3EBDD))
    c.drawLine(*M(X0, pt['tuong_z']), *M(X1, pt['tuong_z']), net(8, 0xFF8A7A66))
    chu(c, 'TƯỜNG SAU', *M(X0 + 10, pt['tuong_z'] - 8), 18, 0xFF8A7A66)
    cx, cy, z = phim.may; kw = 1080 / z
    for xx in (cx - kw / 2, cx + kw / 2):
        p0 = M(xx, Z0); p1 = M(xx, Z1)
        for k in range(0, int(p1[1] - p0[1]), 24):
            c.drawLine(p0[0], p0[1] + k, p0[0], p0[1] + k + 12, net(3, 0xFF4A7FC0))
    chu(c, '← mép khung máy →', M(cx, Z1)[0] - 90, M(cx, Z1)[1] + 30, 20, 0xFF4A7FC0)
    for k_, v in pt['co_dinh'].items():
        r = skia.Rect.MakeLTRB(*M(v['x0'], v['z0']), *M(v['x1'], v['z1']))
        c.drawRect(r, to(0xFFC9C3BA)); c.drawRect(r, net(2, 0xFF6E665C))
        chu(c, k_, r.centerX(), r.centerY() + 7, 20, 0xFF3E3830, True)
    for k_, v in pt['mat'].items():
        if k_ in pt['dat']:
            continue
        r = skia.Rect.MakeLTRB(M(v['x0'], 0)[0], M(0, v['z'] - 10)[1], M(v['x1'], 0)[0], M(0, v['z'] + 4)[1])
        c.drawRect(r, to(0xFF7FB2D8))
        chu(c, f'mặt "{k_}" (chứa {v["suc_chua"]})', r.centerX(), r.top() - 6, 18, 0xFF2E6A9A, True)
    for k_, v in pt['dat'].items():
        r = skia.Rect.MakeLTRB(*M(v['x0'], v['z0']), *M(v['x1'], v['z1']))
        c.drawRect(r, to(0xFFF2A65A)); c.drawRect(r, net(2, 0xFF9A5A1A))
        chu(c, k_, r.centerX(), r.centerY() + 7, 20, 0xFF5A3010, True)
        if 'mat_y' in v:
            for ben in ('trai', 'phai'):
                d = P.diem(pt, f'{k_}.{ben}', 60)
                q = M(*d); c.drawCircle(*q, 9, to(0xFF2E9A5A))
                chu(c, f'{k_}.{ben}', q[0], q[1] + 32, 17, 0xFF2E7A4A, True)
    for ten, nv in phim.nv.items():
        prev = None
        for i in range(int(phim.het * 12) + 1):
            T = i / 12
            p = phim.tu_the(ten, T)
            zz = p.get('z', p['g'])
            q = M(p['x'], zz if zz == p['g'] else zz - 1)
            if prev:
                c.drawLine(*prev, *q, net(5, 0xCC2E8BC0))
            prev = q
        for k_doan, (t0, t1, f, *_) in enumerate(nv['doan']):
            p = phim.tu_the(ten, t0 + 0.01); zz = p.get('z', p['g'])
            q = M(p['x'], zz if zz == p['g'] else zz - 1)
            c.drawCircle(*q, 8, to(0xFF1F5F8A)); chu(c, f'{t0:.1f}s', q[0] + 10, q[1] - 12 - 22 * (k_doan % 2), 18, 0xFF1F5F8A)
    y = OH - 30 - 30 * max(0, len(loi) - 1)
    if loi:
        for m in loi:
            chu(c, m.replace('❌', 'LỖI:').replace('⚠️', 'LƯU Ý:'), 40, y, 22, 0xFFC0392B if m.startswith('❌') else 0xFFB9770E); y += 30
    else:
        chu(c, 'ĐẠT: không có lỗi bố cục', 40, OH - 30, 24, 0xFF2E9A5A)
    o.makeImageSnapshot().save(out, skia.kPNG)


# =================================================================== trang duyệt động tác
DUYET = [   # (tên, giây bắt đầu xem, dài, khung máy, kịch bản mini)
    ('Đứng thở', 0.0, 3.0, (2290, 1430, 2.0), ['vao thanh bao 2290 1600', 'het 3']),
    ('Đi', 0.0, 3.0, (2250, 1440, 1.4), ['vao thanh bao 1990 1600', '0.2 thanh di 2510,1600', 'het 3.0']),
    ('Lên ghế · xuống ghế', 0.0, 3.6, (2390, 1300, 1.7), ['dat ghe ghe_dau 2400 1480', 'vao thanh bao ghe.trai',
                                                          '0.2 thanh len ghe', '1.9 thanh xuong trai', 'het 3.6']),
    ('Đặt đồ (tô → nóc tivi)', 1.45, 2.3, (2470, 1150, 1.7), ['dat ghe ghe_dau 2560 1480', 'vat to to', 'vao thanh bao ghe.trai cam=to',
                                                               '0 thanh len ghe', '1.5 thanh dat to tivi', 'het 3.8']),
]


DUYET2 = [
    ('Má đi ¾', 0.0, 3.0, (2250, 1400, 2.1), ['vao ma ma 2510 1600', '0.2 ma di 1990,1600', 'het 3.0']),
    ('Ngồi · đứng dậy', 0.0, 3.6, (2400, 1380, 2.6), ['dat ghe ghe_dau 2400 1480', 'vao thanh bao ghe.trai',
                                                    '0.2 thanh ngoi ghe', '+0.8 thanh day trai', 'het 3.6']),
    ('Chỉ tay (Má → Thanh)', 0.0, 2.6, (2250, 1400, 2.1), ['vao ma ma 2050 1600', 'vao thanh bao 2450 1600',
                                                           '0.3 ma chi thanh', 'het 2.6']),
    ('Chống nạnh', 0.0, 2.4, (2290, 1380, 2.6), ['vao thanh bao 2290 1600', '0.4 thanh chong_nanh', 'het 2.4']),
    ('Giật mình', 0.0, 2.2, (2290, 1380, 2.6), ['vao thanh bao 2290 1600', '0.4 thanh giat', 'het 2.2']),
    ('Ghép: Má chỉ – Thanh giật mình', 0.0, 4.1, (2250, 1400, 2.1),
     ['vao ma ma 2050 1600', 'vao thanh bao 2450 1600', '0.3 ma chi thanh', 'ma+0.05 thanh giat', '+0.15 thanh chong_nanh',
      'het 4.1']),
]


def duyet(ds=DUYET, ten_ra='duyet-dong-tac', cot=2):
    pt = P.nap()
    cac = []
    for ten, t0, dai, may, dong in ds:
        ph = Phim([(0, l.split()) for l in dong], pt)
        ph.may = may; ph.ten = ten; ph.t0 = t0; ph.dai = dai
        for m in ph.kiem():
            print('   ', ten, m)
        cac.append(ph)
    hang = (len(cac) + cot - 1) // cot
    cw, ch = W // cot, H // hang
    out = os.path.join(RA, ten_ra + '.mp4')
    s = skia.Surface(W, H); c = s.getCanvas()
    o = skia.Surface(cw, ch)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', PIX, '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out],
                          stdin=subprocess.PIPE)
    co = 34 if cot == 2 else 24
    for i in range(int(8 * FPS)):
        T = i / FPS
        c.clear(0xFFFFFFFF)
        for k, ph in enumerate(cac):
            t = min(ph.t0 + (T % (ph.dai + 0.5)), ph.t0 + ph.dai)
            ph.ve(o.getCanvas(), t, may=(ph.may[0], ph.may[1], ph.may[2]), Wc=cw, Hc=ch)
            x, y = (k % cot) * cw, (k // cot) * ch
            c.drawImage(o.makeImageSnapshot(), x, y)
            c.drawRect(skia.Rect.MakeXYWH(x, y, cw, co * 1.9), to(0xCCFFFFFF))
            chu(c, f'{k + 1}. {ph.ten}', x + 14, y + co * 1.3, co, 0xFF222222)
            c.drawRect(skia.Rect.MakeXYWH(x, y, cw, ch), net(3, 0xFF888888))
        ff.stdin.write(s.makeImageSnapshot().tobytes())
    ff.stdin.close(); ff.wait()
    fw, fh = 240, int(240 * ch / cw)
    o2 = skia.Surface(fw * 6 + 70, (fh + 60) * len(cac) + 20); c2 = o2.getCanvas(); c2.clear(0xFFFFFFFF)
    for r, ph in enumerate(cac):
        chu(c2, f'{r + 1}. {ph.ten}', 10, 38 + r * (fh + 60), 30)
        for j in range(6):
            t = ph.t0 + ph.dai * j / 5 * 0.999
            ph.ve(o.getCanvas(), t, Wc=cw, Hc=ch)
            c2.drawImageRect(o.makeImageSnapshot(), skia.Rect.MakeXYWH(10 + j * (fw + 10), 50 + r * (fh + 60), fw, fh), LOC)
    o2.makeImageSnapshot().save(os.path.join(RA, ten_ra + '.png'), skia.kPNG)
    print('ok', out)


def main():
    os.makedirs(RA, exist_ok=True)
    if '--duyet' in sys.argv:
        duyet(); return
    if '--duyet2' in sys.argv:
        duyet(DUYET2, 'duyet-dong-tac-2', 2); return
    kb = next(a for a in sys.argv[1:] if not a.startswith('--'))
    ten = os.path.splitext(os.path.basename(kb))[0]
    ph = Phim(doc(kb))
    loi = ph.kiem()
    print(f'KIỂM BỐ CỤC – {ten}:')
    for m in loi or ['✅ không có lỗi']:
        print('  ', m)
    if '--so-do' in sys.argv:
        so_do(ph, os.path.join(RA, f'{ten}-so-do.png'), loi); print('ok so-do')
    if '--thu' in sys.argv:
        thu(ph, os.path.join(RA, f'{ten}-thu.png')); print('ok thu')
    if '--kiem' in sys.argv or '--so-do' in sys.argv or '--thu' in sys.argv:
        return
    if any(m.startswith('❌') for m in loi):
        print('⛔ Có lỗi ❌ – KHÔNG render. Sửa kịch bản rồi chạy lại.'); return
    render(ph, os.path.join(RA, f'{ten}.mp4')); print('ok video')


if __name__ == '__main__':
    main()
