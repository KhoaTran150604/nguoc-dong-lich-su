# -*- coding: utf-8 -*-
"""Sinh file kịch bản .md từ shorts_tay_du.py (để chấm/duyệt). python kb_md.py [diem_json]"""
import os, sys, json
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shorts_tay_du as D
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEN = {'dan': 'dẫn', 'ngo': 'Ngộ Không', 'tang': 'Đường Tăng', 'bat': 'Bát Giới', 'sa': 'Sa Tăng', 'lv': 'Long Vương',
       'lm': 'Long Mã', 'bct': 'Bạch Cốt Tinh', 'nv': 'Nữ Vương'}
diem = json.load(open(sys.argv[1], encoding='utf-8')) if len(sys.argv) > 1 else {}
for so, T in D.TAP.items():
    L = ['# Short %02d — %s' % (so, T['tieu_de']), '',
         '> Dọc 720×1280 @24fps · 14 cảnh · CTA: **%s** / **%s**' % T['phe'], '']
    if str(so) in diem: L += ['> **Chấm:** %s' % diem[str(so)], '']
    L += ['| # | Shot | Nói | Lời | Hình / thẻ chữ |', '|---|---|---|---|---|']
    nchu = 0
    for i, s in enumerate(T['shots']):
        nchu += len(s['loi'].split())
        nv = ', '.join(n['ma'] for n in s.get('nv', [])) or ('cả đoàn' if s['id'] == 'doan' else '')
        dc = ', '.join(d[0] for d in s.get('dao_cu', []))
        the = ' · '.join('**%s**' % s[k] for k in ('chu', 'chu_phu', 'chip') if s.get(k))
        hinh = '; '.join(x for x in (s.get('nen', ''), nv, dc, the) if x)
        L.append('| %d | `%s` | %s | %s | %s |' % (i + 1, s['id'], TEN[s['ai']], s['loi'], hinh))
    L += ['', 'Tổng lời: **%d chữ** (≈ %.0fs ở 3 chữ/giây)' % (nchu, nchu / 3), '', '## Dẫn chứng (nguyên tác)'] + ['- ' + x for x in T['dan_chung']]
    p = os.path.join(ROOT, 'du-an', 'tay-du-ky', 'kich-ban', T['file'] + '.md')
    open(p, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(so, nchu, 'chữ →', os.path.basename(p))
