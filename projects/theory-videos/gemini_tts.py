"""Gemini TTS: python3 gemini_tts.py elikteu_vo.txt out.wav
Кілт ортадағы GEMINI_API_KEY айнымалысынан оқылады. Бір рет шақырады, қайталамайды."""
import os, sys, json, base64, wave, urllib.request
key = os.environ.get("GEMINI_API_KEY")
if not key: sys.exit("GEMINI_API_KEY жоқ: ортаның баптауларына қосып, жаңа сессия ашыңыз.")
text = open(sys.argv[1], encoding="utf-8").read().strip()
model = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
# Ескерту: мәтін алдына нұсқаулық қоспа — модель оны да дауыстап оқиды (еліктеу сөздер, 2026-11-28).
body = {"contents": [{"parts": [{"text": text}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Kore"}}}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
d = json.load(urllib.request.urlopen(req, timeout=300))
pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
print("ok", sys.argv[2], round(len(pcm) / 48000, 1), "s")
