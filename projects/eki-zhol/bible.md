# «Екі жол» — мультфильм библиясы

Абайдың «Ғылым таппай мақтанба» өлеңі бойынша тәрбиелік мультфильм.
Аудитория: 10–14 жас. Ұзақтығы: ~2 мин 10 с (22 клип × ~6 с). Формат: 16:9, 1920×1080. Тілі: қазақша (диктор).

## Идея
Бір сыныптағы екі дос — Айбар мен Дана — олимпиадаға дайындалады. Айбар бес дұшпанның жолына түседі
(мақтан, жалқаулық, ысырап, өсек, өтірік), Дана бес асыл істің жолымен жүреді (талап, еңбек, терең ой,
қанағат, рахым). Жеңген Дана досын кешіреді, оған көмек қолын созады. Соңында мұғалім Абайдың өлеңін оқиды.
Қорытынды сұрақ: «Сен қай жолды таңдайсың?»

## Стиль паспорты (әр промптқа сөзбе-сөз)
```
stylized 3D animated family film look, soft rounded shapes, expressive eyes, warm pastel palette with burgundy, turquoise and gold accents, soft global illumination, gentle depth of field
```
Негатив (әр промптқа):
```
no text, no letters, no subtitles, no logos, no dialogue, no lip movement, ambient sound only
```
Ескерту: белгілі студиялардың, мультфильмдердің, кейіпкерлердің атын промптқа жазбаймыз — тек жалпы стиль.

## Кейіпкер паспорттары (әр промптқа сөзбе-сөз)
| Кейіпкер | Паспорт (EN) |
|---|---|
| **Айбар** | `Aibar, a 12-year-old Kazakh boy, slim, short spiky black hair, confident grin, dark blue school blazer over a white shirt, red backpack with a gold star keychain` |
| **Дана** | `Dana, a 12-year-old Kazakh girl, round face, long black hair in a single braid with a turquoise ribbon, round glasses, dark blue school blazer and skirt, turquoise backpack` |
| **Сәуле апай** (мұғалім) | `Saule apai, a 40-year-old Kazakh woman teacher, kind eyes, black hair in a low bun, burgundy cardigan with a small gold ornament brooch` |
| Сыныптастар (фон) | `Kazakh schoolchildren aged 12 in dark blue school uniforms` |

Түс кілті: **Айбар — қызыл**, **Дана — көгілдір**, мұғалім — бордо. «Бес дұшпан» белгілері қара киіз, «бес асыл іс» — көгілдір киіз (анимациялық нұсқамен бірдей стиль).

## Орындар
| № | Орын | Сипаттама (EN) |
|---|---|---|
| L1 | Мектеп сырты | `a modern Kazakh school building in Almaty with large windows, snow-capped mountains behind, autumn trees, morning light` |
| L2 | Сынып | `a bright classroom with wooden desks, a green chalkboard, a window with mountain view, small Kazakh ornament border on the wall` |
| L3 | Айбардың бөлмесі | `a boy's bedroom at night, desk with closed textbooks, a tablet glowing, posters without text` |
| L4 | Кітапхана | `a cozy school library with tall wooden shelves, warm table lamps, afternoon light` |
| L5 | Олимпиада залы | `a large school hall with rows of single desks, a wall clock, quiet tense atmosphere` |
| L6 | Дәліз / аула | `a school corridor with a bench and lockers; a schoolyard with trees` |

## Өндіріс жоспары
1. **Эталон суреттер** (image model): 3 кейіпкер толық бойымен (алды/бүйірі) + 6 орын. Кейіпкерлер бір кадрдан
   екіншісіне өзгермеуі үшін әр клип осы суреттерден жасалады (image-to-video).
2. **Клиптер**: Veo 3.1 (басты), қиын қимылға Kling. Әр клип 6–8 с, `no dialogue`.
3. **Диктор**: ElevenLabs (Азхар немесе басқа қазақша дауыс), кейіпкер сөздері диктор арқылы цитата.
4. **Белгілер**: «МАҚТАНШАҚ», «ЕҢБЕК»… — HyperFrames-те киіз-жапсырма стилінде үстінен қойылады (ЖИ мәтінді бұзады).
5. **Музыка**: ElevenLabs Music, домбыра + жеңіл оркестр; дыбыс эффектілері.
6. **Монтаж**: HyperFrames (белгілер, титр, субтитр) немесе `video-montage/scripts/assemble.py`.
7. **Тексеру**: кадр коллажымен кейіпкерлердің бет-киімі бірдей ме, балаларға лайық па.
