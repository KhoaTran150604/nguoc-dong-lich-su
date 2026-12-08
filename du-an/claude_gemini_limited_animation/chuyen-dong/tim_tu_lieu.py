# -*- coding: utf-8 -*-
"""Tìm + tải ảnh tư liệu HẾT BẢN QUYỀN từ Wikimedia Commons (skill `tim-tu-lieu`).

  python chuyen-dong/tim_tu_lieu.py tim "Nam Cao"                 # 12 file, kèm giấy phép/tác giả/năm
  python chuyen-dong/tim_tu_lieu.py tim "Léon Busy village" -n 20
  python chuyen-dong/tim_tu_lieu.py tai "File:Portrait of Nam Cao.jpg" nam_cao.jpg
  python chuyen-dong/tim_tu_lieu.py tai "File:Doi lua xung doi.pdf" bia.jpg --trang 1 --rong 1280

`tai` từ chối file không phải PD/CC0/CC BY/CC BY-SA, lưu vào ref/tu-lieu/ và ghi thêm 1 dòng vào ref/tu-lieu/NGUON.md.
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
DU = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TL = os.path.join(DU, 'ref', 'tu-lieu')
API = 'https://commons.wikimedia.org/w/api.php'
UA = 'ref-image-collector/1.0 (educational use)'
PHEP_OK = re.compile(r'public domain|^pd|cc0|cc by(-sa)? ?\d', re.I)


def goi(**q):
    q.update(format='json')
    req = urllib.request.Request(API + '?' + urllib.parse.urlencode(q), headers={'User-Agent': UA})
    return json.load(urllib.request.urlopen(req, timeout=60))


def sach(m, k, n=140):
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', m.get(k, {}).get('value', ''))).strip()[:n]


def thong_tin(pages):
    for p in pages:
        if 'imageinfo' not in p:
            continue
        i = p['imageinfo'][0]
        m = i['extmetadata']
        yield dict(ten=p['title'], rong=i['width'], cao=i['height'], kb=i['size'] // 1024,
                   phep=sach(m, 'LicenseShortName', 40), tac_gia=sach(m, 'Artist', 60),
                   nam=sach(m, 'DateTimeOriginal', 30).split('date QS')[0],
                   mo_ta=sach(m, 'ImageDescription'), trang=i['descriptionurl'],
                   url=i.get('thumburl') or i['url'])


def tim(a):
    d = goi(action='query', generator='search', gsrnamespace=6, gsrlimit=a.n, gsrsearch=a.tu,
            prop='imageinfo', iiprop='url|size|extmetadata')
    ps = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0))
    for t in thong_tin(ps):
        ok = '✓' if PHEP_OK.search(t['phep']) else '✗'
        print(f"{ok} {t['ten']}  [{t['rong']}x{t['cao']}, {t['kb']} KB]")
        print(f"    {t['phep']} | {t['tac_gia']} | {t['nam']}")
        if t['mo_ta']:
            print(f"    {t['mo_ta']}")


def tai(a):
    q = dict(action='query', titles=a.file, prop='imageinfo', iiprop='url|size|extmetadata')
    if a.rong:
        q['iiurlwidth'] = a.rong
    if a.trang:
        q['iiurlparam'] = f'page{a.trang}-{a.rong or 1280}px'
        q.setdefault('iiurlwidth', 1280)
    ts = list(thong_tin(goi(**q)['query']['pages'].values()))
    if not ts:
        sys.exit('Không thấy file: ' + a.file)
    t = ts[0]
    if not PHEP_OK.search(t['phep']) and not a.ep:
        sys.exit(f"DỪNG: giấy phép '{t['phep']}' không phải PD/CC0/CC BY – không dùng.")
    os.makedirs(TL, exist_ok=True)
    ra = os.path.join(TL, a.ra)
    req = urllib.request.Request(t['url'], headers={'User-Agent': UA})
    with open(ra, 'wb') as f:
        f.write(urllib.request.urlopen(req, timeout=120).read())
    print(f"xong {ra} ({os.path.getsize(ra) // 1024} KB) – {t['phep']}")
    ng = os.path.join(TL, 'NGUON.md')
    dong = f"| `{a.ra}` | {a.noi_dung or t['mo_ta'][:80]} | [Commons: {t['ten'][5:]}]({t['trang']}) | {t['phep']} |\n"
    if not os.path.exists(ng):
        open(ng, 'w', encoding='utf-8').write(
            '# Nguồn tư liệu ảnh thật (ghi vào mô tả video)\n\n| File | Nội dung | Nguồn | Giấy phép |\n|---|---|---|---|\n')
    cu = open(ng, encoding='utf-8').read()
    if f'`{a.ra}`' not in cu:
        open(ng, 'a', encoding='utf-8').write(dong)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='lenh', required=True)
    s = sp.add_parser('tim'); s.add_argument('tu'); s.add_argument('-n', type=int, default=12); s.set_defaults(f=tim)
    s = sp.add_parser('tai'); s.add_argument('file'); s.add_argument('ra')
    s.add_argument('--trang', type=int, help='trang PDF/DjVu (bìa = 1)')
    s.add_argument('--rong', type=int, help='bề rộng ảnh thu nhỏ (bỏ trống = bản gốc)')
    s.add_argument('--noi-dung', help='mô tả ngắn cho NGUON.md')
    s.add_argument('--ep', action='store_true', help='bỏ qua kiểm giấy phép (đừng dùng)')
    s.set_defaults(f=tai)
    a = ap.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
