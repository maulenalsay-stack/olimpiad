#!/usr/bin/env python3
"""ElevenLabs flow-run статус JSON-ынан аяқталған кадрларды frames/fNN.jpg етіп жүктейді."""
import json, sys, os, urllib.request
GEN = dict(enumerate("""kXXPI5sfTpAjrsnpZosd vGQLInXluwOYoKC3zzgU P7NRekOk5ehDnE2ZUUA6 9YzDBr9iHp0B1bX89nZT xmAodC0UHPc2DY1aCtJd
CNNKhfoYTgqPQV3PK0bF MMAcTZTfntXxSeK8iVfv TcH8Wi3RgnbciwndzfZV knMS6ti1DzbFdlpDZq62 xlZMCJAUGmk4FSbXEYib
nbosUsDMJe21wNJtK0HB lrBlrCYIGUejktypYW1c 4lbkKlpHC2vWREPgOzLX RZyurgRfxOUaNO0aTmEz lA7BK5MHgmbq4a80rsxs
MdvZ6xYyosSXEauAkEDc l4lxWNeXb3tLUv7YGPPl YsDaOTglWF5nr4zTi3fF""".split(), 1))
ID2N = {v: k for k, v in GEN.items()}
d = json.load(open(sys.argv[1]))
os.makedirs('frames', exist_ok=True)
print('all_completed', d.get('all_completed'), 'failures', d.get('has_failures'))
for g in d['generations']:
    n = ID2N.get(g['id'])
    if n is None: continue
    if g['status'] != 'completed': print(n, g['status']); continue
    out = f'frames/f{n:02d}.jpg'
    if not os.path.exists(out):
        urllib.request.urlretrieve(g['content_url'], out)
    print(n, 'ok', g.get('price', {}).get('credits'))
