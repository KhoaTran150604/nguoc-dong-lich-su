# -*- coding: utf-8 -*-
"""Trang storyboard (HTML) từ storyboard/o-hien-<BAN>/khung.json → storyboard/o-hien-<BAN>/index.html (BAN mặc định v5).
Ảnh khung nằm cạnh trang: khung/<id>.jpg. Chạy sau chuyen-dong/storyboard.py.
"""
import base64
import html
import json
import os
import re

DU = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BAN = os.environ.get('OHIEN_BAN', 'v5')
RA = os.path.join(DU, 'storyboard', 'o-hien-' + BAN)

KHAC_V4 = '''
          <li>Hook bằng câu nguyên văn của bà mẹ, rồi mở bài slide ảnh thật (Nam Cao, bìa 1941, báo 1943).</li>
          <li><b>Nhà Nhu khá giả</b> theo nguyên tác → bỏ bóng nghĩ "tiền + dấu X" ở cảnh 1.</li>
          <li><b>Truyện không có người bố</b> → bỏ bố khỏi cảnh 1.</li>
          <li>Sửa theo nguyên văn: in ngón tay vào hôn thú, cái thúng, bánh đa sống, câu Nhượng cãi.</li>
          <li>Câu hỏi chủ đề «Tại sao ở hiền không phải bao giờ cũng gặp lành?» ở cảnh 3 và lặp ở kết.</li>
          <li><b>Mới 27/11:</b> 3 khung <b>bình luận chủ kênh</b> (C3-BL, C4-BL, C6-BL) – lời bình là bản nháp, chờ duyệt.</li>
        '''


def anh_nhung(ma):
    """Ảnh khung nhúng thẳng (data URI) – mở file ở đâu cũng thấy ảnh."""
    with open(os.path.join(RA, 'khung', ma + '.jpg'), 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()


def mmss(s):
    return '%d:%02d' % (s // 60, s % 60)


def loi_html(t):
    t = html.escape(t)
    return re.sub(r'«(.+?)»', r'<q>\1</q>', t)


def main():
    d = json.load(open(os.path.join(RA, 'khung.json'), encoding='utf-8'))
    ten = dict(d['phan'])
    nhom = {}
    for k in d['khung']:
        nhom.setdefault(k['phan'], []).append(k)
    thieu = {}
    tieu_khac = 'Khác bản trước' if d.get('khac') else 'Khác bản 3'
    ds_khac = ''.join('<li>%s</li>' % x for x in d['khac']) if d.get('khac') else KHAC_V4
    for k in d['khung']:
        for c in k['cho']:
            thieu.setdefault(c, []).append(k['id'])

    nav, secs = [], []
    for ma, _ in d['phan']:
        ks = nhom.get(ma, [])
        if not ks:
            continue
        t0, t1 = ks[0]['bat_dau'], ks[-1]['bat_dau'] + ks[-1]['giay']
        nav.append(f'<a href="#{ma}" class="chip"><b>{html.escape(ma)}</b><span>{mmss(t0)}</span></a>')
        cards = []
        for k in ks:
            cho = ''.join(f'<li>{html.escape(c)}</li>' for c in k['cho'])
            cards.append(f'''
      <article class="khung{' co-thieu' if k['cho'] else ''}" id="k-{k['id']}">
        <button class="anh" type="button" aria-label="Phóng to khung {k['id']}">
          <img src="{anh_nhung(k['id'])}" alt="Khung {k['id']}" width="640" height="360">
        </button>
        <div class="dau">
          <span class="ma">{k['id']}</span>
          <span class="tc">{mmss(k['bat_dau'])} · {k['giay']:.0f}s</span>
          {'<span class="sn">suy ngẫm</span>' if k['sn'] else ''}
          {'<span class="sn bl">bình luận chủ kênh</span>' if k.get('bl') else ''}
        </div>
        <p class="loi">{loi_html(k['loi'])}</p>
        <p class="hinh">{html.escape(k['hinh'])}</p>
        {f'<ul class="cho">{cho}</ul>' if cho else ''}
      </article>''')
        secs.append(f'''
  <section class="phan" id="{ma}">
    <header class="phan-dau">
      <h2>{html.escape(ten[ma])}</h2>
      <span class="tc">{mmss(t0)} – {mmss(t1)} · {len(ks)} khung</span>
    </header>
    <div class="luoi">{''.join(cards)}
    </div>
  </section>''')

    ds_thieu = ''.join(
        f'<li><span>{html.escape(c)}</span><span class="ids">{", ".join(v)}</span></li>'
        for c, v in sorted(thieu.items(), key=lambda x: (not x[0].startswith('Ảnh'), x[0])))

    page = f'''<meta charset="utf-8">
<title>Storyboard Ở hiền</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;700&family=JetBrains+Mono:wght@500;700&display=swap">
<style>
/* Bàn duyệt storyboard: dải khung 16:9 theo phần, lời kể là chính, thiếu tài nguyên đánh dấu hổ phách */
:root {{
  --nen: #eef0f3; --mat: #ffffff; --muc: #1d2230; --nhat: #5b6375; --vien: #d5d9e1;
  --mau: #2f4fa8; --mau-nhat: #e3e9f8; --thieu: #a35c00; --thieu-nen: #fff1dc;
  --chu: "Be Vietnam Pro", "Segoe UI", system-ui, sans-serif;
  --so: "JetBrains Mono", Consolas, "Courier New", monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --nen: #141821; --mat: #1d2230; --muc: #e6e9f0; --nhat: #9aa3b5; --vien: #2e3546;
  --mau: #8fa8ee; --mau-nhat: #26314f; --thieu: #ffb648; --thieu-nen: #3a2a12; color-scheme: dark }} }}
:root[data-theme="dark"] {{
  --nen: #141821; --mat: #1d2230; --muc: #e6e9f0; --nhat: #9aa3b5; --vien: #2e3546;
  --mau: #8fa8ee; --mau-nhat: #26314f; --thieu: #ffb648; --thieu-nen: #3a2a12; color-scheme: dark }}
* {{ box-sizing: border-box }}
body {{ background: var(--nen); color: var(--muc); font: 15px/1.55 var(--chu);
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 28px 64px }}
.vo {{ max-width: 1320px; margin: 0 auto; display: grid; gap: 28px }}
h1 {{ font-size: clamp(26px, 4vw, 36px); line-height: 1.15; margin: 0; text-wrap: balance }}
h2 {{ font-size: 19px; margin: 0; text-wrap: balance }}
.meta {{ color: var(--nhat); margin: 6px 0 0; font-family: var(--so); font-size: 13px }}
.dau-trang {{ display: grid; gap: 18px }}
.hop {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px }}
.the {{ background: var(--mat); border: 1px solid var(--vien); border-radius: 10px; padding: 16px 18px; min-width: 0 }}
.the h3 {{ font-size: 13px; text-transform: uppercase; letter-spacing: .06em; color: var(--nhat); margin: 0 0 10px }}
.the ul {{ margin: 0; padding-left: 18px; display: grid; gap: 6px }}
.thieu-ds {{ list-style: none; padding: 0 !important }}
.thieu-ds li {{ display: flex; justify-content: space-between; gap: 12px; border-bottom: 1px dashed var(--vien); padding-bottom: 6px }}
.thieu-ds .ids {{ font-family: var(--so); font-size: 12px; color: var(--thieu); white-space: nowrap }}
nav.muc {{ display: flex; flex-wrap: wrap; gap: 8px; position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5;
  background: var(--nen); padding-block: 10px }}
body::before {{ content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 10; background: var(--nen) }}
.chip {{ display: inline-flex; gap: 8px; align-items: baseline; padding: 6px 11px; border-radius: 999px; text-decoration: none;
  background: var(--mat); color: var(--muc); border: 1px solid var(--vien); font-size: 13px }}
.chip span {{ font-family: var(--so); color: var(--nhat); font-size: 12px }}
.chip:hover, .chip:focus-visible {{ border-color: var(--mau); outline: none }}
.loc {{ margin-left: auto; display: inline-flex; gap: 8px; align-items: center; font-size: 13px; color: var(--nhat) }}
.phan {{ display: grid; gap: 14px; scroll-margin-top: 70px }}
.phan-dau {{ display: flex; flex-wrap: wrap; gap: 6px 14px; align-items: baseline; border-bottom: 2px solid var(--muc); padding-bottom: 6px }}
.tc {{ font-family: var(--so); font-size: 12px; color: var(--nhat); font-variant-numeric: tabular-nums }}
.luoi {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 18px }}
.khung {{ display: grid; gap: 8px; align-content: start; min-width: 0 }}
.anh {{ padding: 0; border: 1px solid var(--vien); border-radius: 6px; overflow: hidden; background: #000; cursor: zoom-in; display: block }}
.anh img {{ display: block; width: 100%; height: auto; aspect-ratio: 16 / 9 }}
.anh:focus-visible {{ outline: 3px solid var(--mau); outline-offset: 2px }}
.co-thieu .anh {{ border-color: var(--thieu) }}
.dau {{ display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap }}
.ma {{ font-family: var(--so); font-weight: 700; font-size: 13px; color: var(--mau) }}
.sn {{ font-size: 11px; text-transform: uppercase; letter-spacing: .06em; background: var(--mau-nhat); color: var(--mau); padding: 1px 7px; border-radius: 4px }}
.bl {{ background: #E9DFC8; color: #6B4A1F }}
.loi {{ margin: 0; font-size: 15px }}
.loi q {{ quotes: "«" "»"; font-weight: 500; color: var(--mau) }}
.hinh {{ margin: 0; font-size: 13px; color: var(--nhat) }}
.cho {{ margin: 0; padding: 7px 10px 7px 26px; background: var(--thieu-nen); color: var(--thieu); border-radius: 6px; font-size: 12.5px; display: grid; gap: 2px }}
.an-du .khung:not(.co-thieu) {{ display: none }}
dialog {{ border: 0; padding: 0; background: transparent; max-width: min(1280px, 96vw) }}
dialog::backdrop {{ background: rgba(10, 12, 18, .82) }}
dialog img {{ width: 100%; height: auto; display: block; border-radius: 6px }}
@media (prefers-reduced-motion: no-preference) {{ html {{ scroll-behavior: smooth }} }}
</style>

<div class="vo">
  <header class="dau-trang">
    <div>
      <h1>Storyboard Ở hiền</h1>
      <p class="meta">Kịch bản bản {BAN[1:]} · {len(d['khung'])} khung · ~{mmss(d['tong'])} · chỉ giọng đọc Đức Trí, không nhạc nền · khung xám/viền cam = còn thiếu tài nguyên</p>
    </div>
    <div class="hop">
      <div class="the">
        <h3>{tieu_khac}</h3>
        <ul>{ds_khac}</ul>
      </div>
      <div class="the">
        <h3>Còn thiếu ({len(thieu)})</h3>
        <ul class="thieu-ds">{ds_thieu}</ul>
      </div>
    </div>
  </header>

  <nav class="muc" aria-label="Các phần">
    {''.join(nav)}
    <label class="loc"><input type="checkbox" id="chi-thieu"> chỉ khung còn thiếu</label>
  </nav>
{''.join(secs)}
</div>
<dialog id="phong"><img alt=""></dialog>
<script>
const dlg = document.getElementById('phong');
document.querySelectorAll('.anh').forEach(b => b.addEventListener('click', () => {{
  dlg.querySelector('img').src = b.querySelector('img').src; dlg.querySelector('img').alt = b.getAttribute('aria-label');
  dlg.showModal();
}}));
dlg.addEventListener('click', () => dlg.close());
const loc = document.getElementById('chi-thieu');
loc.addEventListener('change', () => document.body.classList.toggle('an-du', loc.checked));
</script>
'''
    with open(os.path.join(RA, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    print('xong', os.path.join(RA, 'index.html'))


if __name__ == '__main__':
    main()
