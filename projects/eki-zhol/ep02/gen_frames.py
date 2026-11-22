#!/usr/bin/env python3
"""2-серия кадрларын Gemini арқылы жасайды.
Қолданылуы: python3 gen_frames.py ernar        — Ернардың эталон суреті (../ref/ernar_1.png)
            python3 gen_frames.py 1 2 5         — көрсетілген кадрлар (frames/fNN.png)
            python3 gen_frames.py all           — бар кадрлардан басқасының бәрі
Әр сұраныстың токендері мен шамамен бағасы cost.log ішіне жазылады."""
import base64, io, json, os, sys, time, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
REF = '../ref'
MODEL = 'gemini-3.1-flash-image'
PRICE_IMG = 0.067   # $ бір 1K сурет (ai.google.dev/gemini-api/docs/pricing)

STYLE = ('stylized 3D animated family film look, soft rounded shapes, expressive eyes, warm pastel palette with '
         'burgundy, turquoise and gold accents, soft global illumination, gentle depth of field')
NEG = 'No text, no letters, no words, no subtitles, no logos, no watermarks anywhere in the image.'

C = {
 'aibar': 'Aibar, a 12-year-old Kazakh boy, slim, short spiky black hair, confident grin, black-navy school blazer with a small maroon-and-gold shield emblem on the chest, white shirt, thin black tie, burgundy red backpack with a gold star keychain',
 'dana': 'Dana, a 12-year-old Kazakh girl, round face, long black hair in a single braid with a turquoise ribbon, round glasses, black-navy school vest with a small maroon-and-gold shield emblem on the chest over a white shirt, thin black tie, dark skirt, turquoise backpack',
 'saule': 'the teacher (see teacher reference image): a young Kazakh teacher with short black hair, thin dark rectangular glasses and a friendly smile, dark navy suit jacket, white shirt, burgundy tie with a small gold tie clip',
 'ernar': 'Ernar, a 12-year-old Kazakh boy, new student, small and thin, neatly combed short black hair with a side part, big round brown-framed glasses slightly too large for his face, shy gentle eyes, school blazer a little too big for him with a small maroon-and-gold shield emblem, white shirt, thin black tie, green backpack',
 'kids': 'Kazakh schoolchildren aged 12 in school uniforms: black-navy blazers or vests, white shirts, thin black ties',
}
L = {
 'L1': 'a modern three-storey school building with a bright yellow facade, a blue-grey wing on the left, large windows, a paved square with flower beds in front, snow-capped mountains far behind',
 'L2': 'a modern bright classroom with white desks and grey chairs, a large interactive touch screen on the front wall next to a small green chalkboard, the lower wall painted with a stylised dark-green and teal mountain pattern, a window with mountain view',
 'L3': "a boy's bedroom at night, desk with a lamp, posters without text",
 'L4': 'a modern school library with white and light-wood shelves full of colorful books, a yellow accent wall, white tables, afternoon light',
 'L6': 'a school corridor with a wooden bench and lockers, soft daylight from windows',
}
RF = {'aibar': 'aibar_2.png', 'dana': 'dana_1.png', 'saule': 'teacher_1.jpg', 'ernar': 'ernar_1.jpg',
      'L1': 'school175/exterior.png', 'L2': 'school175/class_mountains.png', 'L3': 'L3_room_1.png', 'L4': 'school175/library.png', 'L6': 'L6_corridor_1.png'}

# № : (кейіпкерлер, орын, кадр сипаттамасы)
SHOTS = {
 1: ([], 'L1', f'Wide establishing shot, morning light. {C["kids"]} walking happily into the school entrance. Calm, cheerful mood, wide empty sky area in the upper middle for a title.'),
 2: (['saule', 'ernar'], 'L2', f'Medium shot at the front of the classroom. {C["saule"]} stands beside {C["ernar"]}, one hand gently on the shoulder of the new boy, introducing him to the class with a warm smile. Ernar holds his backpack straps, looking shy, eyes slightly down. Blurred classmates at desks in the foreground.'),
 3: (['aibar'], 'L2', f'Medium shot. {C["aibar"]} sits at his desk, turned around toward two classmates behind him, making a funny face and gesturing playfully; the classmates are laughing. Lively, playful mood.'),
 4: (['aibar', 'ernar'], 'L2', f'Over-the-shoulder shot from behind {C["aibar"]} at his desk, sneakily drawing a simple funny cartoon doodle of a boy with huge round glasses in his open notebook (doodle only, no writing), with a mischievous grin. In the soft-focus background {C["ernar"]} sits alone at a desk near the window.'),
 5: (['kids'], 'L2', f'Medium wide shot of the classroom. {C["kids"]} pass an open notebook from desk to desk, pointing at it and laughing loudly, hands over mouths. The notebook page shows only a small simple doodle, no writing. Noisy, chaotic but child-friendly mood.'),
 6: (['ernar'], 'L2', f'Close-up of {C["ernar"]} sitting at his desk by the window; he has just seen the doodle, he lowers his head, shoulders hunched, holding his sketchbook tightly to his chest, sad and hurt. Laughing classmates are blurred in the background. Soft, quiet emotional lighting.'),
 7: (['dana', 'aibar'], 'L2', f'Medium shot. {C["dana"]} sits at her desk, not laughing, arms crossed, frowning with disappointment, looking toward {C["aibar"]} who is in soft focus at the edge of the frame, still smiling. Laughing kids blurred behind.'),
 8: (['ernar'], 'L6', f'Wide shot. {C["ernar"]} sits alone on a wooden bench in the empty school corridor during break, holding a closed sketchbook on his knees, looking down. Other kids are far away in soft focus at the end of the corridor. Lonely, quiet mood.'),
 9: (['aibar', 'ernar'], 'L6', f'Medium shot in the school corridor. {C["aibar"]} walking past suddenly stops, his grin fading, looking with growing guilt at {C["ernar"]} who sits on the bench and wipes a small tear from under his glasses. Aibar is in the foreground, Ernar behind him on the bench.'),
 10: (['dana', 'aibar'], 'L6', f'Medium two-shot in the school corridor near the lockers. {C["dana"]} stands facing {C["aibar"]}, speaking to him calmly and seriously, one hand slightly raised; Aibar listens, looking down at the floor, embarrassed. Gentle, serious mood.'),
 11: (['aibar'], 'L3', f'Night interior. {C["aibar"]} in a dark blue hoodie sits at his desk under a warm desk lamp, looking down thoughtfully and guiltily at his open notebook with the small doodle. Moonlight through the window, quiet reflective mood.'),
 12: (['aibar', 'ernar'], 'L2', f'Morning, medium two-shot in the classroom. {C["aibar"]} stands beside the desk of {C["ernar"]}, one hand behind his head, looking sincerely apologetic; Ernar, sitting, looks up at him surprised behind his big glasses. Soft morning sunlight.'),
 13: (['ernar', 'aibar'], 'L2', f'Close shot over the desk. {C["ernar"]} shyly opens his sketchbook to show beautiful pencil-and-watercolor drawings of snow-capped mountains and a horse (drawings only, no writing). {C["aibar"]} leans in, eyes wide with amazement.'),
 14: (['ernar', 'aibar', 'dana'], 'L2', f'Medium wide shot. {C["kids"]}, including {C["aibar"]} and {C["dana"]}, gather admiringly around {C["ernar"]} at his desk, looking at his open sketchbook with mountain drawings; Ernar smiles shyly and proudly. Warm, friendly mood.'),
 15: (['aibar', 'dana', 'ernar'], 'L4', f'Medium wide shot at a library table. {C["aibar"]}, {C["dana"]} and {C["ernar"]} work together on a large blank wall newspaper sheet with colorful drawings of mountains and the school (pictures only, no writing); Ernar draws, Aibar tells a joke, all three laugh happily together.'),
 16: (['saule'], 'L2', f'Medium shot from behind and to the side. {C["saule"]} writes with white chalk on the green chalkboard (the chalk lines are blurred and unreadable), turning to smile at the class.'),
 17: ([], 'L2', 'Straight-on close shot of the empty green chalkboard filling most of the frame, a piece of chalk on the ledge, warm afternoon light, a few soft chalk dust marks; the board itself is clean and empty.'),
 18: (['aibar', 'dana', 'ernar'], 'L1', f'Wide shot at golden sunset. {C["aibar"]}, {C["dana"]} and {C["ernar"]} walk out of the school side by side, seen from behind and slightly to the side, laughing together, mountains glowing pink and gold ahead. Empty sky area in the upper part for a title.'),
}

def b64img(path, maxw=1024):
    im = Image.open(path).convert('RGB'); im.thumbnail((maxw, maxw))
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=88); return base64.b64encode(buf.getvalue()).decode()

def call(parts, out, ratio='16:9'):
    body = {'contents': [{'parts': parts}],
            'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': ratio, 'imageSize': '1K'}}}
    req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
                                 data=json.dumps(body).encode(), headers={'Content-Type': 'application/json',
                                 'x-goog-api-key': os.environ['GEMINI_API_KEY']})
    for attempt in range(3):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=180)); break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:400]; print('HTTP', e.code, msg)
            if e.code in (429, 500, 503) and attempt < 2: time.sleep(20); continue
            raise
    img = None
    for p in r['candidates'][0]['content']['parts']:
        d = p.get('inlineData') or p.get('inline_data')
        if d: img = base64.b64decode(d['data'])
    if not img: raise RuntimeError(f'no image: {json.dumps(r)[:500]}')
    open(out, 'wb').write(img)
    u = r.get('usageMetadata', {})
    with open('cost.log', 'a') as f:
        f.write(f'{time.strftime("%H:%M:%S")} {out} in={u.get("promptTokenCount")} out={u.get("candidatesTokenCount")} ~${PRICE_IMG}\n')
    print('saved', out, u.get('promptTokenCount'), u.get('candidatesTokenCount'))

def ernar():
    parts = [{'inline_data': {'mime_type': 'image/jpeg', 'data': b64img(f'{REF}/chars_sheet.jpg', 1400)}},
             {'text': 'The image above is the character sheet of an animated series (style reference only). '
                      f'Create a NEW character turnaround in exactly the same 3D style, materials, lighting and neutral light-grey background: '
                      f'{C["ernar"]}. Three full-body views side by side: front, three-quarter, side. He holds a small sketchbook. '
                      f'{STYLE}. {NEG}'}]
    call(parts, f'{REF}/ernar_1.jpg')

def shot(n):
    chars, loc, desc = SHOTS[n]
    parts, names = [], []
    for k in [c for c in chars if c in RF] + [loc]:
        parts.append({'inline_data': {'mime_type': 'image/jpeg', 'data': b64img(f'{REF}/{RF[k]}')}}); names.append(k)
    ref_txt = ', '.join(f'image {i + 1} = {"location reference" if k.startswith("L") else k.capitalize() + " (character reference: keep face, hair, glasses, clothes and colors exactly)"}' for i, k in enumerate(names))
    parts.append({'text': f'Reference images: {ref_txt}. Create one cinematic 16:9 film frame of an animated movie, consistent with these references. '
                          f'{desc} Setting: {L[loc]} (the location reference is a real photo: redraw it in the animated style, keep its layout and colors). Style: {STYLE}. {NEG}'})
    os.makedirs('frames', exist_ok=True)
    call(parts, f'frames/f{n:02d}.png')

if __name__ == '__main__':
    args = sys.argv[1:]
    if args == ['ernar']: ernar(); sys.exit()
    ns = [n for n in SHOTS if not os.path.exists(f'frames/f{n:02d}.png')] if args == ['all'] else [int(a) for a in args]
    for n in ns: shot(n)
