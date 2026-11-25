#!/usr/bin/env python3
"""Gemini TTS (Kore) — әр кадрдың дикторы бөлек: assets/vo/NN.wav"""
import json, os, base64, sys, time, urllib.request, wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KEY = os.environ['GEMINI_API_KEY']; MODEL = 'gemini-3.8-flash-tts'; VOICE = 'Kore'
STYLE = ''  # стиль нұсқауы сөйлеуді қатты баяулатады — бос қалдыр
only = set(sys.argv[1:])
for i, line in enumerate(json.load(open('lines.json')), 1):
    out = f'assets/vo/{i:02d}.wav'
    if (only and str(i) not in only) or (not only and os.path.exists(out)): continue
    body = {"contents": [{"parts": [{"text": STYLE + line}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    d = None
    for attempt in range(6):
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
            data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=180)); break
        except urllib.error.HTTPError as e:
            print(i, 'HTTP', e.code); time.sleep(30)
    if d is None: sys.exit(f'{i}: генерация сәтсіз')
    pcm = base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
    if pcm[:4] == b'RIFF': open(out, 'wb').write(pcm)
    else:
        with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    time.sleep(25)
    print(i, out, d.get('usageMetadata', {}).get('candidatesTokenCount'), 'tokens')
