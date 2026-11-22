// aibar_butterfly.js: «Айбар мен көбелек», 15 s test. See STORYBOARD_aibar.md.
// Aibar: a 12-year-old Kazakh boy, spiky black hair, navy school blazer, red backpack. Drawn here with the kit's tools.
(() => {
  const SKIN = '#E8B58C', SKIN_DK = '#C98F67', HAIR = '#2A2320', NAVY = '#2F3B66', NAVY_DK = '#232C4E',
        TROUS = '#2A2C38', RED = '#B8443A', SHIRT = '#F3EBDD', SKY = '#BFD9E8', SKY2 = '#E9DDC6',
        GRASS = '#C8BE78', GRASS_DK = '#A89A56', HILLS = '#8FA7B5', WING = '#F2A63B', WING2 = '#E2603F';

  // ---------- Aibar ----------
  // (x, y) = ground point between the feet; u = size unit (he is ~13u tall). o: view 'front'|'side', flip, walk, dy, sq, rot,
  // aL/aR (arm angle from straight down, radians; + = forward/up), eyes, mouth, lookX, lookY, squint, blush, emote...
  function armTip(o, u, s) {
    const a = s < 0 ? (o.aL ?? .15) : (o.aR ?? .15), L = 3.1 * u;
    const sx = (o.view === 'side' ? .3 : 2.05) * s * u, sy = -6.6 * u;
    const dirX = (o.view === 'side' ? 1 : s);
    return [sx + Math.sin(a) * L * dirX, sy + Math.cos(a) * L];
  }
  function handWorld(x, y, u, o, s = 1) {   // world position of a hand tip (for props that must touch it)
    const [hx, hy] = armTip(o, u, s), f = o.flip ? -1 : 1, sq = o.sq || 0;
    return [x + hx * f * (1 + sq * .3), y + (o.dy || 0) * u + hy * (1 - sq * .3)];
  }
  function aibar(x, y, u, o = {}) {
    const sw = clamp(u / 22, .45, 2.2), side = o.view === 'side', f = o.flip ? -1 : 1, sq = o.sq || 0;
    boilSeed('aibar-shadow' + (o.boilKey || ''));
    paint(ellPts(x, y + .2 * u, 3.4 * u * (1 - (o.dy || 0) * -.04), .55 * u, 18), { wash: '#000000', washOp: 40, ink: null });
    push(); translate(x, y + (o.dy || 0) * u); rotate(o.rot || 0); scale(f * (1 + sq * .3), 1 - sq * .3);
    boilSeed('aibar' + (o.boilKey || ''));
    // legs
    const w = o.walk || 0;
    for (const s of side ? [1, -1] : [-1, 1]) {
      const sw2 = side ? Math.sin(w * Math.PI + (s > 0 ? 0 : Math.PI)) * .55 : (o.walk ? Math.sin(w * Math.PI) * .12 * s : 0);
      const hip = [(side ? 0 : s * .85) * u, -3.4 * u], foot = [hip[0] + Math.sin(sw2) * 3.3 * u, -Math.max(0, Math.sin(sw2 * 2) * .3) * u];
      paint(ribbon([hip, [lerp(hip[0], foot[0], .5), -1.7 * u], foot], 1.05 * u, .9 * u), { wash: s < 0 && side ? mixCol(TROUS, '#000000', .2) : TROUS, ink: PAL.ink, sw: sw * .8 });
      paint(ellPts(foot[0] + (side ? .45 : s * .2) * u, foot[1] - .25 * u, .85 * u, .42 * u, 12), { wash: '#3B2A22', ink: PAL.ink, sw: sw * .7 });
    }
    // backpack (behind the body)
    if (side) paint(rrPts(-3.3 * u, -7.4 * u, 1.9 * u, 3.6 * u, .5 * u), { wash: RED, ink: PAL.ink, sw });
    // far arm
    const arm = s => {
      const [tx, ty] = armTip(o, u, s), sx = (side ? .3 : 2.05) * s * u, sy = -6.6 * u;
      paint(ribbon([[sx, sy], [lerp(sx, tx, .5), lerp(sy, ty, .5)], [tx, ty]], .95 * u, .8 * u), { wash: s < 0 && side ? NAVY_DK : NAVY, ink: PAL.ink, sw: sw * .8 });
      paint(ellPts(tx, ty, .52 * u, .52 * u, 10), { wash: SKIN, ink: PAL.ink, sw: sw * .6 });
    };
    if (side) arm(-1);
    // body: blazer, shirt, tie
    paint(rrPts(-2.15 * u, -7.4 * u, 4.3 * u, 4.4 * u, 1 * u), { wash: NAVY, ink: PAL.ink, sw });
    const nx = side ? .7 * u : 0;
    paint([[nx - .8 * u, -7.35 * u], [nx + .8 * u, -7.35 * u], [nx, -5.6 * u]], { wash: SHIRT, ink: PAL.ink, sw: sw * .6 });
    inkLine([[nx, -7.1 * u], [nx, -5.4 * u]], sw * 1.4, PAL.ink, 'ink', 0);
    if (!side) for (const s of [-1, 1]) inkLine([[s * 1.35 * u, -7.3 * u], [s * 1.6 * u, -4.2 * u]], sw * 1.6, RED, 'ink', .2);   // backpack straps
    paint(ellPts(-1.2 * u + nx * .3, -5.4 * u, .32 * u, .28 * u, 8), { wash: '#C9A23A', ink: PAL.ink, sw: sw * .4 });             // small emblem
    // head
    const hx = side ? .35 * u : 0, hy = -10.1 * u;
    paint(ellPts(hx, hy, 2.55 * u, 2.45 * u, 26), { wash: SKIN, ink: PAL.ink, sw });
    if (side) paint(ellPts(hx - 1.6 * u, hy + .1 * u, .45 * u, .6 * u, 10), { wash: SKIN_DK, ink: PAL.ink, sw: sw * .6 });   // ear
    else for (const s of [-1, 1]) paint(ellPts(hx + s * 2.5 * u, hy + .2 * u, .42 * u, .6 * u, 10), { wash: SKIN_DK, ink: PAL.ink, sw: sw * .6 });
    // hair: a cap of spikes
    const H = [], R0 = 2.6 * u;
    for (let k = 0; k <= 16; k++) {
      const a = Math.PI * (1.02 + k / 16 * .96), r = R0 * (k % 2 ? 1.32 + .1 * hash(k + 7) : 1.02);
      H.push([hx + Math.cos(a) * r * (k % 2 ? 1 : 1.02), hy - .35 * u + Math.sin(a) * r]);
    }
    H.push([hx + 2.3 * u, hy - .9 * u], [hx + 1.2 * u, hy - 1.6 * u], [hx - .2 * u, hy - 1.35 * u], [hx - 1.5 * u, hy - 1.7 * u], [hx - 2.5 * u, hy - .7 * u]);
    paint(H, { wash: HAIR, ink: PAL.ink, sw });
    // face
    const fx = hx + (side ? 1.1 * u : 0), ue = .5 * u, kinds = Array.isArray(o.eyes) ? o.eyes : [o.eyes || 'normal', o.eyes || 'normal'];
    const sqz = clamp(o.squint || 0);
    for (const s of side ? [1] : [-1, 1]) {
      push(); translate(fx + (side ? .2 : s * 1.05) * u, hy + .05 * u);
      if (sqz > .8) inkLine([[-.8 * ue, 0], [.8 * ue, 0]], sw, PAL.ink, 'ink', 0);
      else { scale(1, 1 - sqz * .9); eye(kinds[s < 0 ? 0 : 1], s, ue, o, sw * .8); }
      pop();
    }
    if (o.blush) for (const s of side ? [1] : [-1, 1]) paint(ellPts(fx + (side ? .5 : s * 1.7) * u, hy + 1.1 * u, .5 * u, .28 * u, 10), { fill: PAL.rose, fillOp: 120 * o.blush, ink: null });
    push(); translate(fx + (side ? .35 * u : 0), hy + 1.35 * u + 4.3 * ue); mouth(ue, o.mouth, sw * .8); pop();
    // near arm
    if (side) arm(1); else { arm(-1); arm(1); }
    pop();
    if (o.emote) emote(o.emote, x + 3.2 * u * f, y + (o.dy || 0) * u - 13.4 * u, u * .75, o.emoteK ?? 1, o.emoteAge ?? T);
  }

  // ---------- butterfly ----------
  function butterfly(x, y, s, t, o = {}) {
    boilSeed('bfly' + (o.key || ''));
    const flap = o.rest ? .55 + .2 * Math.sin(t * 3) : Math.abs(Math.sin(t * 15 + (o.ph || 0)));
    push(); translate(x, y); rotate(o.rot || 0); if (o.flip) scale(-1, 1);
    for (const sd of [-1, 1]) {
      push(); scale(sd * (.25 + .75 * flap), 1);
      paint(ellPts(s * .9, -s * .55, s * .95, s * .75, 14, 0, -.5), { wash: WING, ink: PAL.ink, sw: clamp(s / 30, .3, 1) });
      paint(ellPts(s * .7, s * .55, s * .6, s * .5, 12, 0, .5), { wash: WING2, ink: PAL.ink, sw: clamp(s / 30, .3, 1) });
      paint(ellPts(s * 1.1, -s * .6, s * .22, s * .22, 8), { wash: PAL.cream, ink: null });
      pop();
    }
    inkLine([[0, -s * .9], [0, s * .9]], clamp(s / 14, .5, 2.4), PAL.ink, 'ink', 0);
    for (const sd of [-1, 1]) inkLine([[0, -s * .85], [sd * s * .45, -s * 1.5]], clamp(s / 40, .3, .8), PAL.ink, 'inkfine', .5);
    pop();
  }

  // ---------- world ----------
  function steppe(t, horizonY = 640, sunK = 0) {
    boilSeed('sky');
    paint(rectPts(-700, -500, W + 1400, H + 1000), { wash: SKY, ink: null });
    paint(ellPts(W * .5, horizonY + 40, W * 1.1, 260, 30, 8), { fill: SKY2, fillOp: 120, bleed: .25, tex: .4, ink: null });
    boilSeed('sun');
    glow(1520, 230, 230 + 120 * sunK, '#FFD27A', .55 + .45 * sunK);
    paint(ellPts(1520, 230, 62, 62, 22, 1), { wash: '#FFE6A3', ink: PAL.ink, sw: .7 });
    boilSeed('hills');
    paint(ellPts(480, horizonY + 60, 760, 150, 30, 6), { wash: HILLS, ink: PAL.ink, sw: .8 });
    paint(ellPts(1500, horizonY + 70, 820, 120, 30, 6), { wash: mixCol(HILLS, SKY, .35), ink: PAL.ink, sw: .8 });
    boilSeed('ground');
    paint(rectPts(-700, horizonY + 20, W + 1400, H + 600), { wash: GRASS, ink: null });
    inkLine([[-700, horizonY + 22], [W + 700, horizonY + 22]], 1, PAL.ink, 'ink', 0);
    for (let i = 0; i < 34; i++) {   // grass tufts, each with its own seed so they don't re-boil when something moves
      boilSeed('tuft' + i);
      const gx = hash(i) * (W + 1000) - 500, gy = horizonY + 60 + hash(i + 50) * (H - horizonY + 200), sc = .6 + (gy - horizonY) / 500;
      const sway = wob(t, .4, hash(i) * 3) * 6 * sc;
      for (const k of [-1, 0, 1]) inkLine([[gx + k * 8 * sc, gy], [gx + k * 12 * sc + sway, gy - (22 + 10 * hash(i + k)) * sc]], .8, GRASS_DK, 'inkfine', .4);
    }
  }

  // ---------- shot A: the butterfly appears (0–5.5) ----------
  function shotA(t, lt, dur) {
    const u = 32, gy = 930;
    const walkEnd = 2.7, st = stroll(lt, 0, walkEnd, 380, 860, u);
    const camX = lerp(820, 980, ease(seg(lt, 0, dur)));
    camBegin(camX, 560, 1.04 + .02 * lt);
    steppe(t, 640, 0);
    const mood = emotions(lt, [[0, 'neutral'], [2.95, 'surprised', { lookX: .9, lookY: -.8 }], [3.75, 'excited', { lookY: -.9 }]]);
    const run = lt > 5.0 ? stroll(lt, 5.0, 6.2, 860, 1500, u) : null;
    const pose = { ...mood, view: lt < walkEnd || run ? 'side' : 'front', walk: run ? run.walk * 1.6 : st.walk,
      dy: (mood.dy || 0) + (lt < walkEnd ? st.dy * 1.2 : 0) + (run ? run.dy * 1.6 : 0),
      aL: lt < walkEnd ? .25 * Math.sin(st.walk * Math.PI) : run ? -.6 : (mood.aL ?? .15) + (lt > 3.75 ? .9 : 0),
      aR: lt < walkEnd ? -.25 * Math.sin(st.walk * Math.PI) : run ? 1.1 : (mood.aR ?? .15) + (lt > 3.75 ? 1.2 : 0) };
    if (lt < walkEnd) { pose.eyes = 'normal'; pose.mouth = 'smile'; }
    const bx0 = run ? run.x : st.x;
    aibar(bx0, gy, u, pose);
    // butterfly: in from the right, circles his head, then off to the right
    let bp;
    if (lt < 3.0) { const k = ease(seg(lt, 1.6, 3.0)); bp = [lerp(1500, st.x + 60, k), lerp(330, gy - 15 * u, k) + 25 * Math.sin(lt * 5)]; }
    else if (lt < 4.8) { const a = (lt - 3.0) * 4.2; bp = [st.x + Math.cos(a) * 4.2 * u, gy - 15.5 * u + Math.sin(a) * 1.6 * u]; }
    else { const k = easeIn(seg(lt, 4.8, 5.6)); bp = [lerp(st.x + 4 * u, st.x + 900, k), gy - 15 * u - 160 * k + 20 * Math.sin(lt * 6)]; }
    if (lt > 1.55) butterfly(bp[0], bp[1], 20, t, { key: 'a' });
    const at = toScreen(st.x, gy - 7 * u);
    camEnd();
    if (lt < .6) iris(...at, lerp(0, 1700, easeIn(lt / .6)));
    if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, [GRASS, SKY]);
  }

  // ---------- shot B: the chase and the fall (5.5–10.5) ----------
  function shotB(t, lt, dur) {
    const u = 27, gy = 940;
    if (lt < .3) { /* the wipe's second half is drawn on top below */ }
    const run = stroll(lt, 0, 1.9, 200, 900, u);
    const hop = jump(lt, 1.95, 2.75, 4.2);
    camBegin(lerp(700, 980, ease(seg(lt, 0, 2.4))), 560, 1.0 + .03 * ease(seg(lt, 2.8, dur)));
    steppe(t, 650, 0);
    const mood = emotions(lt, [[0, 'determined', { lookX: 1, lookY: -.6 }], [2.0, 'excited', { lookY: -1 }], [2.85, 'surprised'],
                               [3.15, 'sad', { lookY: .3 }], [4.05, 'surprised', { lookX: .6, lookY: -.4 }], [4.45, 'starstruck', { lookX: .7, lookY: -.5 }]]);
    // falls and sits from 2.8: drop lower, tilt back
    const sit = ease(seg(lt, 2.8, 3.1));
    const x = lt < 1.9 ? run.x : 900;
    const reach = lt > 1.8 && lt < 2.9;
    const landHand = lt > 3.6;
    const pose = { ...mood, view: lt < 2.8 ? 'side' : 'front', walk: run.walk * 1.7,
      dy: (mood.dy || 0) + (lt < 1.9 ? run.dy * 1.7 : 0) + hop.dy + sit * 2.6, sq: (mood.sq || 0) + hop.sq + sit * .18,
      rot: lt > 2.8 ? -.08 * sit + .05 * ring(lt, [2.95]) : 0,
      aL: reach ? 2.6 : lt < 1.9 ? -.6 * Math.sin(run.walk * Math.PI) : -.2,
      aR: reach ? 2.9 : lt < 1.9 ? .6 * Math.sin(run.walk * Math.PI) : landHand ? lerp(.2, 1.7, backOut(seg(lt, 3.6, 4.1))) : .25 };
    aibar(x, gy, u, pose);
    if (lt > 2.82 && lt < 3.4) emote('sweat', x - 3 * u, gy - 12 * u, u * .7, seg(lt, 2.85, 3.0), lt - 2.85);
    // butterfly: always just out of reach, then comes back and lands on his raised hand
    const hand = handWorld(x, gy, u, pose, 1);
    let bp, rest = false;
    if (lt < 2.6) bp = [lerp(700, 1080, ease(seg(lt, 0, 2.6))), gy - 18 * u - 30 * ease(seg(lt, 1.9, 2.5)) + 18 * Math.sin(lt * 6)];
    else if (lt < 4.1) { const k = ease(seg(lt, 2.6, 4.1)); bp = [lerp(1080, 1250, Math.sin(k * Math.PI)), lerp(gy - 19 * u, gy - 21 * u, k) + 22 * Math.sin(lt * 5)]; }
    else { const k = easeOut(seg(lt, 4.1, 4.6)); bp = [lerp(1110, hand[0], k), lerp(gy - 20 * u, hand[1] - .9 * u, k)]; rest = lt > 4.55; }
    butterfly(bp[0], bp[1], 17, t, { key: 'b', rest, flip: lt > 2.6 && lt < 4.1 });
    camEnd();
    if (lt < .3) brushWipe(.5 + lt / .6, [GRASS, SKY]);
    if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, [SKY, '#FFE6A3']);
  }

  // ---------- shot C: letting it go (10.5–15) ----------
  function shotC(t, lt, dur) {
    const u = 48, gy = 1230, x = 820;
    camBegin(960, 560, 1.0 + .015 * lt);
    steppe(t, 760, ease(seg(lt, 1.6, 3.4)));
    const mood = emotions(lt, [[0, 'love', { lookX: .6, lookY: -.3 }], [1.3, 'happy', { lookX: .5, lookY: -.6 }],
                               [3.0, 'happy', { lookX: .8, lookY: -1, emote: 'music' }]]);
    const lift = backOut(seg(lt, 1.4, 1.9)), wave = lt > 2.95 ? Math.sin((lt - 2.95) * 9) * .35 * seg(lt, 2.95, 3.2) : 0;
    const pose = { ...mood, aL: .1, aR: 1.65 + lift * .9 + wave, blush: .6 };
    aibar(x, gy, u, pose);
    const hand = handWorld(x, gy, u, pose, 1);
    let bp, rest = lt < 1.75;
    if (rest) bp = [hand[0], hand[1] - .7 * u];
    else { const k = ease(seg(lt, 1.75, 3.4)); bp = arcPt([hand[0], hand[1] - .7 * u], [1520, 240], 260, k); bp[0] += 30 * Math.sin(lt * 4) * (1 - k); }
    const sz = lerp(26, 9, ease(seg(lt, 1.75, 3.4)));
    if (lt < 3.6) butterfly(bp[0], bp[1], sz, t, { key: 'c', rest });
    else if (lt < 3.9) paint(starPts(1520, 240, 40 * backOut(seg(lt, 3.6, 3.75)) * (1 - seg(lt, 3.75, 3.9)), .25, 4), { wash: PAL.cream, ink: null });
    const at = toScreen(x, gy - 10 * u);
    camEnd();
    if (lt < .3) brushWipe(.5 + lt / .6, [SKY, '#FFE6A3']);
    if (lt > dur - .8) iris(...at, lerp(1600, 0, easeIn(seg(lt, dur - .8, dur - .15))));
  }

  shots([[0, shotA], [5.5, shotB], [10.5, shotC]]);
})();
