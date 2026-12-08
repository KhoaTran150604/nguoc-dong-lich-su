"""Thử giọng Gemini TTS (cách C) – gọi REST, key lấy như scripts/hoathinh/gemini_nv.py.
    python thu_gemini_tts.py <mã> "<câu>" "<lời mô tả giọng>" [voice=Puck] [model]
→ thu-gemini/<mã>.wav (24 kHz mono)
"""
import base64, json, os, sys, urllib.error, urllib.request, wave

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..', '..', 'scripts', 'hoathinh'))
from gemini_nv import lay_key  # noqa: E402

API = 'https://generativelanguage.googleapis.com/v1beta'
MODELS = ['gemini-2.5-flash-preview-tts', 'gemini-3.1-flash-tts-preview', 'gemini-2.5-pro-preview-tts']


def tao(ma, cau, mo_ta, voice='Puck', model=None):
    body = {'contents': [{'parts': [{'text': f'{mo_ta}\n\n{cau}'}]}],
            'generationConfig': {'responseModalities': ['AUDIO'],
                                 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    for m in ([model] if model else MODELS):
        req = urllib.request.Request(f'{API}/models/{m}:generateContent', data=json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json', 'x-goog-api-key': lay_key()})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            print(f'{m}: HTTP {e.code} {e.read().decode()[:300]}'); continue
        pcm = base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
        os.makedirs(os.path.join(DIR, 'thu-gemini'), exist_ok=True)
        out = os.path.join(DIR, 'thu-gemini', ma + '.wav')
        with wave.open(out, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
        print(f'OK {m} → {out}'); return out
    sys.exit('Không model nào chạy được.')


if __name__ == '__main__':
    a = sys.argv[1:]
    tao(a[0], a[1], a[2], *(a[3:5]))
