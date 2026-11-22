# «Қыпшақ Сейітқұл» — Google Flow пакеті

Ыбырай Алтынсариннің әңгімесі бойынша шағын фильм. Ұзақтығы ~2 мин 10 с, 20 клип, 16:9.
Стиль — шынайы тарихи кино (1830-жылдар, Торғай даласы). Клиптер **дыбыссыз**, диктор мен музыка монтажда қосылады.

## ⭐ 1 минуттық нұсқа (НЕГІЗГІ — осыны жасаңыз)

10 клип, **әрқайсысы 6 с** (≈ 1 мин). Эталон суреттер (R1–R5) және промпттар — төмендегідей, тек мына 10 кадрды жасаңыз.
Файл атауы — **жаңа нөмір** бойынша (01.mp4 … 10.mp4). Flow шығыны ≈ 10 клип × 10 кредит = ~100 кредит.

| Жаңа № | Промпт (төмендегі №) | Ingredients | Диктор |
|---|---|---|---|
| 01 | 02 — Сейітқұл ойланады | R1, R3 | Барымта заманында Қыпшақ Сейітқұл отыз үйлі кедей ағайынын қалай байытамын деп ойға қалды. |
| 02 | 04 — Қабырға өзені | R1, R4 | Ол Торғайдағы Қабырға өзенінің бойын жаңа мекен етіп таңдады. |
| 03 | 06 — Ағасы қалады | R2 | Барымтаны әдет еткен ағасы інісінің ақылына көнбей, ескі орнында қалды. |
| 04 | 08 — Арық қазу | R1, R3, R4 | Сейітқұл кедейлерге кетпен беріп, жер тегістеп, арық қазып, егін екті. |
| 05 | 10 — Орақ | R1, R3 | Астықтың артығын көшпелі елге малға айырбастап, бай болды. |
| 06 | 13 — Ел өседі | R5 | Мұны көрген жарлы-жақыбай қосылып, ел төрт жүз үйге таянды. |
| 07 | 16 — Қорған | R1, R5 | Адал еңбекпен тапқан дәулетті сақтау үшін шымнан қорған салдырып, қарауыл қойды. |
| 08 | 18 — Жәрмеңке | R1, R5 | Жыл сайын қорғанда жәрмеңке болып, Сейітқұлдың елі жұрттан асқан бай болды. |
| 09 | 19 — Ағасының тағдыры | R2 | Ал барымтамен бай боламын деген ағасы жат жерде қаза тапты. |
| 10 | 20 — Финал | R1, R5 | Ерінбей азаптанған адам бірнеше жылда түзеліп, халық қатарына қосылады. |

Бас титр 01-кадрда: «Ыбырай Алтынсарин. Қыпшақ Сейітқұл». Соңғы титр 10-кадрда: «Ерінбей еңбек еткен — халық қатарына қосылады».

Төмендегі 20 кадрлық кесте — толық (2 мин) нұсқа, қажет болса кейін.

---

## Flow-да қалай жасау керек

1. **Эталон суреттер (5 дана).** Flow-да жаңа жоба ашып, сурет жасау (Nano Banana) арқылы төмендегі R1–R5 промпттарын жасаңыз.
   Ұнаған нұсқасын сақтаңыз. Бұлар — **Ingredients** (кейіпкер мен орын барлық кадрда бірдей болуы үшін).
2. **Клиптер (20 дана).** Әр кадр үшін:
   - режим: **Ingredients to Video** (жоқ болса — Text to Video);
   - модель: **Veo 3.1 Lite** (ең арзан; 10 кредит). Ingredients Lite-та болмаса — Veo 3.1 Fast;
   - ұзақтығы: кестедегідей (6 немесе 8 с), формат 16:9;
   - «Ingredients» бағанындағы эталондарды қосыңыз;
   - промптты көшіріп қойыңыз.
3. Клипті жүктеп алып, **01.mp4, 02.mp4 … 20.mp4** деп атаңыз (кадр нөмірі бойынша).
4. Барлық клипті Google Drive-та **«Kypshak Seitkul clips»** деген папкаға салып, маған айтыңыз.

Кеңес: кадр ұнамаса, сол промптпен қайта жасаңыз (тағы 10 кредит). Pro жазылымындағы 1 000 кредит ~100 клипке жетеді.

---

## Стиль паспорты (әр промптта бар)
```
cinematic historical drama, Kazakh steppe in the 1830s, shot on 35mm film, natural daylight, muted earthy palette, natural skin texture, weathered faces, worn felt and wool clothing, dust in the air, subtle handheld camera, natural film grain
```
Негатив (әр промптта бар): `no text, no subtitles, no logos, no modern objects, no power lines, no fences, no cars, no dialogue, no speech, ambient sound only`

## Кейіпкерлер
| Кейіпкер | Паспорт |
|---|---|
| **Сейітқұл** | `Seyitkul, a 40-year-old Kazakh man, lean and sun-tanned, calm wise eyes, short black beard with a few grey hairs, dark brown quilted chapan robe with a wide leather belt, white felt kalpak hat with a black upturned brim` |
| **Ағасы** | `Seyitkul's elder brother, a 45-year-old Kazakh man, stocky, harsh weathered face, thick black moustache, black chapan, fox-fur tymak hat` |
| **Кедей ағайын** | `poor Kazakh families of the 1830s: men in patched faded chapans, women in white kimeshek headdresses, barefoot children, a few thin camels, old grey yurts with torn felt` |

## Орындар
| | Орын | Сипаттама |
|---|---|---|
| L1 | Ескі қоныс (Түркістан жағы) | `dry yellow steppe near Turkestan, cracked earth, scattered saxaul bushes, distant hazy mountains` |
| L2 | Қабырға өзені | `the Kabyrga river in the Torgai steppe: a small winding river with reeds and willow bushes, green meadows, wide open sky, low hills` |
| L3 | Егістік | `irrigated fields along the river: hand-dug ditches, a wooden water wheel (chigir) lifting water, plots of wheat, millet and barley` |
| L4 | Қорған-қоныс | `a settlement of many white yurts and a few mud-brick houses inside a high wall built of cut turf sods, beside the river` |

---

## Эталон суреттер (Flow → сурет жасау, 16:9)

**R1 — Сейітқұл** (кейіпкер парағы)
```
Character reference sheet, three full-body views side by side (front, three-quarter, side) on a plain light-grey background: Seyitkul, a 40-year-old Kazakh man, lean and sun-tanned, calm wise eyes, short black beard with a few grey hairs, dark brown quilted chapan robe with a wide leather belt, white felt kalpak hat with a black upturned brim, leather boots. Realistic 1830s Kazakh clothing, photographic, natural soft light, natural skin texture. No text, no logos.
```
**R2 — Ағасы**
```
Character reference sheet, three full-body views side by side (front, three-quarter, side) on a plain light-grey background: a 45-year-old Kazakh man, stocky, harsh weathered face, thick black moustache, black chapan with a leather belt, fox-fur tymak hat, leather boots, holding a horse whip. Realistic 1830s Kazakh clothing, photographic, natural soft light. No text, no logos.
```
**R3 — Кедей ағайын**
```
Group portrait of poor Kazakh families of the 1830s standing in front of old grey yurts with torn felt on a dry steppe: men in patched faded chapans, women in white kimeshek headdresses, barefoot children, an old man with a staff, two thin camels. Realistic, documentary feel, overcast soft daylight, muted earthy palette, 35mm film look. No text, no logos.
```
**R4 — Қабырға өзені**
```
Wide landscape: the Kabyrga river in the Torgai steppe of Kazakhstan, a small winding river with reeds and willow bushes, green meadows, low rolling hills, wide open sky with soft clouds, late spring, golden morning light, no people, no buildings. Realistic, 35mm film look, muted natural colors. No text.
```
**R5 — Қорған-қоныс**
```
Wide establishing view of a prosperous 1830s Kazakh farming settlement beside a small steppe river: many white yurts and a few flat-roofed mud-brick houses inside a high defensive wall built of cut turf sods with one wooden gate, irrigated wheat fields and a wooden water wheel outside the wall, herds of sheep and horses on the meadow, golden afternoon light. Realistic, 35mm film look, muted earthy palette. No text, no modern objects.
```

---

## Кадр кестесі және диктор мәтіні

| № | с | Не болады | Ingredients | Диктор |
|---|---|---|---|---|
| 01 | 8 | Таң, қураған дала, отыз жыртық киіз үй, жел | R3 | Ыбырай Алтынсарин. «Қыпшақ Сейітқұл». |
| 02 | 8 | Сейітқұл киіз үй жанында отырып ойланады | R1, R3 | Жұрттың бәрі барымтаға аттанып жүрген заманда Сейітқұл отыз үйлі кедей ағайынын қалай байытамын деп ойға қалды. |
| 03 | 6 | Сейітқұл жалғыз атпен шексіз дала кезіп келеді | R1 | Барымтамен мал алса, ертең жау да қуып алады. Сондықтан ол әуелі мекен іздеді. |
| 04 | 8 | Өзен басына келіп, аттан түсіп, алқапқа қарайды | R1, R4 | Көп жерді кезіп, ақырында Торғайдағы Қабырға өзенінің бойына тоқтады. |
| 05 | 8 | Жазда кедейлер аз ғана түйемен көшіп келеді | R1, R3, R4 | Қысты өткізіп, жаздың жылы күнінде отыз үй кедейді көшіріп, Қабырға бойына алып келді. |
| 06 | 6 | Ағасы атының басын бұрып, ескі қонысқа қарай кетеді | R2 | Ұрлық пен барымтаны әдет еткен ағасы інісінің ақылына көнбей, ескі орнында қалды. |
| 07 | 6 | Сейітқұл кетпенді алып, жігіттерге кетпен үлестіреді | R1, R3 | Сейітқұл қолына кетпен алып, кедейлеріне де кетпен берді. |
| 08 | 8 | Ел жер тегістеп, өзеннен арық қазып жатыр | R1, R3, R4 | Жер тегістеп, судан арық қазып, егін екті. |
| 09 | 6 | Су арықпен ағып, егістікке жайылады | R4 | Түркістанда көрген үлгісімен егінге су жіберді. |
| 10 | 8 | Алтын бидай, ел орақпен орып жатыр | R1, R3 | Егін піскен соң орып алып, артығын төңіректегі көшпелі елге сатты. |
| 11 | 6 | Ағаш шығыр айналып, су шығарады; Сейітқұл қарап тұр | R1, R5 | Арық басына шығыр салып, егінді жылдан-жылға көбейтті. |
| 12 | 6 | Астықты көшпелілердің қойына айырбастау | R1 | Бидай, тары, арпаны малға айырбастап, малдары көбейіп, бай болды. |
| 13 | 8 | Даладан жаңа көштер келіп, қоныс өсіп жатыр | R5 | Мұны көрген жарлы-жақыбай да қосылып, бес-алты жылда Сейітқұл елі төрт жүз үйге таянды. |
| 14 | 6 | Түн, төбеде қасқырлар; Сейітқұл алаңдап қарайды | R1, R5 | Енді ол адал еңбекпен тапқан дәулетті жаудан, ұрыдан, бөріден қалай сақтаймын деп уайымдады. |
| 15 | 6 | Үлкен киіз үйде ақсақалдар кеңесі | R1 | Жұртын жиып кеңесті. |
| 16 | 8 | Ел шымнан биік қорған соғып жатыр, атты қарауылдар | R1, R5 | Судың қолайлы жеріне шымнан биік қорған салдырып, бақташы мен қарауыл қойды. Бір ауызды елге жау батып келе алмады. |
| 17 | 6 | Түйе керуені Бұхара, Қоқанға қарай шығады | R5 | Сейітқұл Бұхара мен Қоқанға мал айдатып, түрлі тауар алдырды. |
| 18 | 8 | Күз, қорғандағы жәрмеңке: астық, жүн, тері айырбасы | R1, R5 | Жыл сайын егін піскенде қорғанда жәрмеңке болды. Бір жағы егін, бір жағы саудамен Сейітқұлдың елі жұрттан асқан бай болды. |
| 19 | 6 | Ымырт, бос далада иесіз ат жалғыз тұр | R2 | Ал барымтамен бай боламын деген ағасы жат жерде қаза тапты. Сейітқұл оның жамағатын іздетіп тауып, қасына алды. |
| 20 | 8 | Күн батарда өзен бойындағы алтын егістік, Сейітқұл балалармен | R1, R5 | Жарлы болып, бөтен кәсібі жоқ кісі ерінбей азаптанса, бірнеше жылда түзеліп, халық қатарына қосылады. |

Соңғы титр: «Ерінбей еңбек еткен — халық қатарына қосылады. Ыбырай Алтынсарин».

---

## Клип промпттары (көшіріп қоюға)

### 01 — Ескі қоныс, таң (8 с) · Ingredients: R3
```
Wide establishing shot at dawn: a small poor camp of about thirty old grey yurts with torn felt on a dry yellow steppe near Turkestan, cracked earth, saxaul bushes, distant hazy mountains, smoke rising from one yurt, wind moving the grass and loose felt, a thin camel standing still. Slow push-in. Cinematic historical drama, Kazakh steppe in the 1830s, shot on 35mm film, natural daylight, muted earthy palette, dust in the air, natural film grain. No text, no subtitles, no logos, no modern objects, no power lines, no fences, no cars, no dialogue, no speech, ambient sound only: wind.
```
### 02 — Сейітқұл ойланады (8 с) · R1, R3
```
Medium close-up: Seyitkul, a 40-year-old Kazakh man, lean and sun-tanned, calm wise eyes, short black beard with a few grey hairs, dark brown quilted chapan robe with a wide leather belt, white felt kalpak hat with a black upturned brim, sits on a felt mat beside an old torn yurt at sunset, looking thoughtfully at the poor camp; barefoot children play in the background, out of focus. He slowly lifts his gaze toward the horizon. Static camera with slight handheld drift. Cinematic historical drama, 1830s Kazakh steppe, shot on 35mm film, warm low sunlight, natural skin texture, muted earthy palette, natural film grain. No text, no subtitles, no logos, no modern objects, no dialogue, no speech, ambient sound only.
```
### 03 — Мекен іздеу (6 с) · R1
```
Wide tracking shot: Seyitkul (white felt kalpak with black brim, dark brown chapan, short black beard) rides a bay horse at a steady walk across an endless empty steppe under a huge sky, the camera tracks alongside him from a distance, tall feather grass bending in the wind. Cinematic historical drama, 1830s Kazakhstan, shot on 35mm film, overcast soft daylight, muted earthy palette, natural film grain. No text, no subtitles, no logos, no modern objects, no power lines, no fences, no dialogue, no speech, ambient sound only: wind, hooves.
```
### 04 — Қабырға өзені (8 с) · R1, R4
```
Seyitkul (white felt kalpak with black brim, dark brown chapan, short black beard) rides up a low hill, stops, dismounts and stands holding the reins, looking down at the Kabyrga river valley: a small winding river with reeds and willow bushes, green meadows, low hills. Camera starts behind him and slowly cranes up to reveal the valley. He smiles slightly. Cinematic historical drama, Torgai steppe in the 1830s, shot on 35mm film, golden morning light, muted natural colors, natural film grain. No text, no subtitles, no logos, no modern objects, no power lines, no fences, no dialogue, no speech, ambient sound only.
```
### 05 — Көш (8 с) · R1, R3, R4
```
Wide shot in warm summer: a small migration caravan of poor Kazakh families arrives at the green banks of a small steppe river: men in patched faded chapans leading a few thin camels loaded with rolled grey felt and yurt poles, women in white kimeshek headdresses walking, barefoot children running ahead toward the water; Seyitkul in a white kalpak and brown chapan leads on horseback. Slow lateral tracking. Cinematic historical drama, 1830s Kazakh steppe, shot on 35mm film, bright soft sunlight, dust from the hooves, muted earthy palette. No text, no subtitles, no logos, no modern objects, no fences, no dialogue, no speech, ambient sound only.
```
### 06 — Ағасы қалады (6 с) · R2
```
Medium wide shot on a dry yellow steppe: Seyitkul's elder brother, a 45-year-old stocky Kazakh man with a harsh weathered face, thick black moustache, black chapan and fox-fur tymak hat, sits on a dark horse with three other riders behind him; he shakes his head stubbornly, turns his horse around and rides away toward distant hazy mountains, dust rising. Cinematic historical drama, 1830s Kazakhstan, shot on 35mm film, harsh midday light, muted earthy palette, natural film grain. No text, no subtitles, no logos, no weapons, no modern objects, no dialogue, no speech, ambient sound only: wind, hooves.
```
### 07 — Кетпен (6 с) · R1, R3
```
Medium shot by a river meadow: Seyitkul (white felt kalpak with black brim, dark brown chapan, short black beard) picks up a simple wooden-handled iron hoe (ketpen) from a pile and hands hoes one by one to poor Kazakh men in patched chapans; the men take them hesitantly, then nod. Natural handheld camera. Cinematic historical drama, 1830s Kazakh steppe, shot on 35mm film, soft morning light, weathered hands, worn fabric, muted earthy palette. No text, no subtitles, no logos, no modern tools, no dialogue, no speech, ambient sound only.
```
### 08 — Арық қазу (8 с) · R1, R3, R4
```
Wide shot: Kazakh men in patched chapans and rolled-up sleeves dig a long shallow irrigation ditch with iron hoes from a small steppe river toward a flat field, others level the soil; Seyitkul works among them with a hoe. Women carry water in leather vessels. Slow dolly along the ditch. Cinematic historical drama, 1830s Torgai steppe, shot on 35mm film, bright soft daylight, dust and mud, sweat on faces, muted earthy palette, natural film grain. No text, no subtitles, no logos, no modern tools, no machines, no fences, no dialogue, no speech, ambient sound only.
```
### 09 — Су жіберу (6 с) · R4
```
Close low-angle shot: river water breaks through a small earth dam and rushes along a freshly dug irrigation ditch into a dry, newly leveled field, darkening the soil as it spreads; bare feet step aside in the background. Then tilt up to the wide green river valley. Cinematic historical drama, 1830s steppe, shot on 35mm film, morning sunlight sparkling on water, muted earthy palette. No text, no subtitles, no logos, no modern objects, no dialogue, no speech, ambient sound only: flowing water.
```
### 10 — Орақ (8 с) · R1, R3
```
Wide shot of a ripe golden wheat field by a steppe river: Kazakh men and women in worn traditional clothes harvest with hand sickles and tie sheaves; Seyitkul in a white kalpak lifts a sheaf of wheat and looks at it with quiet satisfaction; children carry sheaves. Slow tracking through the wheat. Cinematic historical drama, 1830s Kazakh steppe, shot on 35mm film, warm late-summer light, dust and chaff in the air, muted golden palette, natural film grain. No text, no subtitles, no logos, no modern machines, no dialogue, no speech, ambient sound only.
```
### 11 — Шығыр (6 с) · R1, R5
```
Medium wide shot: a large wooden water wheel (chigir) with clay buckets turns slowly at the head of an irrigation ditch, lifting river water and pouring it into the channel, a horse walks in a circle turning it; Seyitkul (white kalpak, brown chapan, short beard) stands beside it, watching and touching the wet wood. Cinematic historical drama, 1830s Kazakh farming settlement, shot on 35mm film, soft afternoon light, water spray, muted earthy palette. No text, no subtitles, no logos, no metal machines, no modern objects, no dialogue, no speech, ambient sound only: water, creaking wood.
```
### 12 — Айырбас (6 с) · R1
```
Medium shot on a meadow: Seyitkul (white kalpak, brown chapan, short beard) pours wheat grain from a sack into the hands of a nomad Kazakh herder in a fur hat, who smiles and pushes three sheep forward in exchange; other farmers and nomads trade sacks of millet and barley for sheep behind them. Natural handheld camera. Cinematic historical drama, 1830s Kazakh steppe, shot on 35mm film, golden light, natural skin texture, muted earthy palette. No text, no subtitles, no logos, no coins, no modern objects, no dialogue, no speech, ambient sound only.
```
### 13 — Ел өседі (8 с) · R5
```
Very wide high-angle shot over a growing Kazakh farming settlement by a small steppe river: long lines of new families arrive from the open steppe with camels and carts, white yurts being raised among many others, green irrigated fields, herds of sheep and horses grazing. Slow aerial-like crane movement. Cinematic historical drama, 1830s Torgai steppe, shot on 35mm film, soft afternoon light, muted earthy palette, natural film grain. No text, no subtitles, no logos, no modern buildings, no power lines, no roads, no dialogue, no speech, ambient sound only.
```
### 14 — Түнгі уайым (6 с) · R1, R5
```
Night, moonlight: on a distant hill above the settlement, the silhouettes of two wolves stand and watch; cut-in close-up of Seyitkul (white kalpak, brown chapan, short beard) standing by his yurt with a small oil lamp, looking toward the hill with a worried, thoughtful face. Static camera. Cinematic historical drama, 1830s Kazakh steppe, shot on 35mm film, cold blue moonlight and warm lamp light, natural film grain. No text, no subtitles, no logos, no modern objects, no dialogue, no speech, ambient sound only: wind, distant howl.
```
### 15 — Кеңес (6 с) · R1
```
Interior of a large white yurt lit by a central fire: Seyitkul (white kalpak, brown chapan, short beard) sits in the place of honour and talks calmly with a circle of Kazakh elders with white beards and fur hats, who listen and nod; smoke rises to the roof opening. Slow circular dolly. Cinematic historical drama, 1830s Kazakhstan, shot on 35mm film, warm firelight, felt and carpet textures, natural skin texture. No text, no subtitles, no logos, no modern objects, no dialogue, no speech, ambient sound only: crackling fire.
```
### 16 — Қорған (8 с) · R1, R5
```
Wide shot by the river: many Kazakh men build a high defensive wall from cut turf sods, stacking them layer by layer, a wooden gate frame stands; Seyitkul directs the work; mounted guards with long spears ride slowly along the finished part of the wall, herders drive sheep inside. Slow dolly along the wall. Cinematic historical drama, 1830s Kazakh steppe, shot on 35mm film, soft daylight, dust, muted earthy palette. No text, no subtitles, no logos, no fighting, no modern objects, no dialogue, no speech, ambient sound only.
```
### 17 — Керуен (6 с) · R5
```
Wide shot at sunrise: a long camel caravan loaded with bales of wool and leather leaves the gate of a turf-walled steppe settlement and heads south across the steppe toward distant mountains, drivers on horseback driving herds of sheep beside it. Slow lateral tracking. Cinematic historical drama, 1830s Central Asia, shot on 35mm film, warm golden light, long shadows, dust, muted earthy palette. No text, no subtitles, no logos, no modern objects, no roads, no dialogue, no speech, ambient sound only: camel bells.
```
### 18 — Жәрмеңке (8 с) · R1, R5
```
Wide then medium shot inside a turf-walled settlement in autumn: a lively fair, nomads bring wool, hides and sheep, farmers exchange sacks of wheat and millet, merchants show colourful fabrics and copper kettles from Bukhara, children run between stalls; Seyitkul (white kalpak, brown chapan, short beard) walks through the crowd greeting people warmly. Handheld tracking. Cinematic historical drama, 1830s Kazakh steppe, shot on 35mm film, warm autumn light, dust in the air, rich but natural colors. No text, no signs, no subtitles, no logos, no modern objects, no dialogue, no speech, ambient sound only: crowd murmur, animals.
```
### 19 — Ағасының тағдыры (6 с) · R2
```
Dusk on an empty dry steppe: a saddled dark horse stands alone without a rider, its reins hanging, wind moving its mane; a fox-fur tymak hat lies in the dry grass in the foreground, out of focus. Very slow push-in. Quiet, sad, gentle mood, nothing violent shown. Cinematic historical drama, 1830s Kazakhstan, shot on 35mm film, fading orange dusk light, muted palette, natural film grain. No text, no subtitles, no logos, no people, no blood, no weapons, no modern objects, no dialogue, no speech, ambient sound only: wind.
```
### 20 — Финал (8 с) · R1, R5
```
Wide shot at golden sunset: Seyitkul, now with more grey in his beard (white kalpak, brown chapan), stands at the edge of wide golden wheat fields along a winding steppe river with several children beside him; behind them the prosperous turf-walled settlement with many white yurts and grazing herds; he puts a hand on a boy's shoulder and they look over the fields. Slow crane up and back. Cinematic historical drama, 1830s Torgai steppe, shot on 35mm film, warm golden backlight, gentle lens flare, muted earthy palette, natural film grain. Empty sky in the upper part for a title. No text, no subtitles, no logos, no modern objects, no power lines, no dialogue, no speech, ambient sound only.
```
