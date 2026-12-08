"""Gemini chấm chéo kịch bản (giám khảo ngoài).  python cham_gemini.py 02-doi-dep-cho-ma.md
Ghi kết quả ra <tên>-gemini.md (UTF-8)."""
import json, os, sys, urllib.error, urllib.request
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..', '..', 'scripts', 'hoathinh'))
from gemini_nv import lay_key  # noqa: E402

API = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent'
ten = sys.argv[1]
kb = open(os.path.join(DIR, ten), encoding='utf-8').read()
persona = open(os.path.join(DIR, '..', 'persona.md'), encoding='utf-8').read()
de = f"""Bạn là giám khảo độc lập chấm kịch bản YouTube Shorts tiếng Việt (hoạt hình 2D sitcom gia đình miền Tây, 9:16, ~60s).
Mô-típ yêu cầu: con có ý tốt → ba mẹ hiểu lầm → phát hiện sự thật → cảm động.
Chấm thang 100 theo 4 trục (mỗi trục /25): (1) cảm xúc & logic, (2) hook & giữ chân Shorts, (3) chất miền Tây & thoại tự nhiên, (4) khả thi sản xuất hoạt hình đơn giản.
Trả lời tiếng Việt, ngắn gọn: điểm từng trục, TỔNG /100, 3 điểm mạnh, tối đa 4 điểm cần sửa (cụ thể, ghi số cảnh). Dưới 350 chữ.

=== PERSONA ===
{persona}

=== KỊCH BẢN ===
{kb}"""
body = {'contents': [{'parts': [{'text': de}]}],
        'generationConfig': {'temperature': 0.3, 'maxOutputTokens': 4096, 'thinkingConfig': {'thinkingBudget': 0}}}
req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'x-goog-api-key': lay_key()})
try:
    with urllib.request.urlopen(req, timeout=180) as r:
        out = json.load(r)['candidates'][0]['content']['parts'][0]['text']
except urllib.error.HTTPError as e:
    out = 'LỖI ' + str(e.code) + ' ' + e.read().decode('utf-8', 'replace')[:500]
dich = os.path.join(DIR, ten.replace('.md', '-gemini.md'))
open(dich, 'w', encoding='utf-8').write(out)
print('ghi', dich)
