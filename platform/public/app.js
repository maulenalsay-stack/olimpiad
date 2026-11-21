// «Туған өлке» — бір беттік қосымша (hash-маршруттау, фреймворксіз)
const $app = document.getElementById('app');
const state = { me: null, config: { grades: [7], ai: false }, catalog: null, topic: null };

// ───────────── Көмекші функциялар ─────────────
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const SUBJ = { til: 'Қазақ тілі', adebiet: 'Қазақ әдебиеті' };
const fmtDate = (s) => {
  if (!s) return '';
  const d = new Date(s.replace(' ', 'T') + 'Z'); // SQLite уақыты UTC-де сақталады
  const p = (n) => String(n).padStart(2, '0');
  return `${p(d.getDate())}.${p(d.getMonth() + 1)}.${d.getFullYear()}, ${p(d.getHours())}:${p(d.getMinutes())}`;
};

async function api(url, opts = {}) {
  const res = await fetch(url, {
    method: opts.method || (opts.body ? 'POST' : 'GET'),
    headers: opts.body ? { 'Content-Type': 'application/json' } : {},
    body: opts.body ? JSON.stringify(opts.body) : undefined,
    credentials: 'same-origin',
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || 'Қате орын алды');
  return data;
}

function formData(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function showError(el, err) {
  el.innerHTML = `<div class="alert">${esc(err.message || err)}</div>`;
}

async function loadMe() {
  const r = await api('/api/me');
  state.me = r.user;
  state.config = r.config;
  renderNav();
}

async function getCatalog() {
  if (!state.catalog) state.catalog = await api('/api/catalog');
  return state.catalog;
}

function renderNav() {
  const nav = document.getElementById('topnav');
  const me = state.me;
  nav.innerHTML = `
    <a class="btn btn-ghost hide-sm" href="#/">Сыныптар</a>
    ${me ? `
      <a class="btn btn-ghost" href="#/${me.role}">${me.role === 'teacher' ? 'Мұғалім панелі' : 'Менің тапсырмаларым'}</a>
      ${me.role === 'teacher' ? '<a class="btn btn-ghost hide-sm" href="#/teacher/daily">Бүгінгі бағалар</a>' : ''}
      <span class="muted small hide-sm">${esc(me.full_name)}</span>
      <button class="btn" id="logout">Шығу</button>`
    : `<a class="btn btn-primary" href="#/login">Кіру</a>`}`;
  nav.querySelector('#logout')?.addEventListener('click', async () => {
    await api('/api/auth/logout', { body: {} });
    await loadMe();
    location.hash = '#/';
  });
}

// ───────────── Маршруттар ─────────────
const routes = [
  [/^\/?$/, viewHome],
  [/^\/grade\/(\d+)$/, viewGrade],
  [/^\/topic\/([\w-]+)$/, viewTopic],
  [/^\/login$/, viewLogin],
  [/^\/teacher$/, viewTeacher],
  [/^\/teacher\/class\/(\d+)$/, viewTeacherClass],
  [/^\/teacher\/assignment\/(\d+)$/, viewTeacherAssignment],
  [/^\/teacher\/ai-log$/, viewAiLog],
  [/^\/teacher\/daily$/, viewTeacherDaily],
  [/^\/teacher\/student\/(\d+)$/, viewTeacherStudent],
  [/^\/student$/, viewStudent],
  [/^\/student\/assignment\/(\d+)$/, viewStudentAssignment],
];

async function router() {
  const path = location.hash.replace(/^#/, '').split('?')[0] || '/';
  state.topic = null;
  for (const [re, view] of routes) {
    const m = path.match(re);
    if (m) {
      $app.innerHTML = '<p class="muted">Жүктелуде…</p>';
      try { await view(...m.slice(1)); } catch (e) { showError($app, e); }
      updateAiContext();
      window.scrollTo(0, 0);
      return;
    }
  }
  $app.innerHTML = '<div class="empty"><h2>Бет табылмады</h2><a href="#/">Басты бетке</a></div>';
}

function needRole(role) {
  if (!state.me) { location.hash = '#/login'; return false; }
  if (state.me.role !== role) { $app.innerHTML = '<div class="alert">Бұл бөлімге рұқсат жоқ</div>'; return false; }
  return true;
}

// ───────────── Басты бет ─────────────
async function viewHome() {
  const cat = await getCatalog();
  $app.innerHTML = `
    <section class="hero">
      <div>
        <h1>Қазақ тілі мен әдебиеті сабағына дайын материалдар</h1>
        <p>5–11 сыныптың әр тақырыбына: теория, дайын слайд, анимациялық видео, тест және сұраққа дауыспен жауап беретін ЖИ көмекші. Мұғалім тапсырма береді — оқушы орындайды — нәтиже бірден мұғалім панеліне түседі.</p>
        <div class="hero-actions">
          ${state.me ? `<a class="btn btn-primary" href="#/${state.me.role}">Панельге өту</a>`
            : `<a class="btn btn-primary" href="#/login?tab=teacher">Мұғалім ретінде тіркелу</a><a class="btn" href="#/login?tab=student">Оқушы ретінде кіру</a>`}
        </div>
      </div>
      <div class="hero-art">
        <h3 style="color:#fff">Платформада не бар?</h3>
        <ul>
          <li>Әр тақырыпқа дайын слайд пен видео</li>
          <li>Автоматты тексерілетін тесттер</li>
          <li>Жазбаша тапсырмалар және мұғалім бағасы</li>
          <li>Дауыспен сұрақ қоюға болатын ЖИ көмекші</li>
        </ul>
      </div>
    </section>
    <h2>Сыныпты таңдаңыз</h2>
    <div class="grid grid-grades">
      ${[5, 6, 7, 8, 9, 10, 11].map((grade) => {
        const g = cat.find((x) => x.grade === grade);
        if (!g) return `<div class="card grade-card off" aria-disabled="true">
          <div class="grade-num">${grade}</div><div><strong>${grade}-сынып</strong></div><div class="muted">Жақында</div></div>`;
        const n = g.subjects.reduce((s, x) => s + x.topics.length, 0);
        return `<a class="card grade-card" href="#/grade/${g.grade}">
          <div class="grade-num">${g.grade}</div>
          <div><strong>${g.grade}-сынып</strong></div>
          <div class="muted">${n ? `${n} тақырып` : 'Дайындалуда'}</div>
        </a>`;
      }).join('')}
    </div>`;
}

// ───────────── Сынып беті ─────────────
function badges(r) {
  return `<span class="badges">
    <span class="badge ${r.slides ? 'on' : ''}">Слайд</span>
    <span class="badge ${r.video ? 'on' : ''}">Видео</span>
    <span class="badge ${r.quiz ? 'on' : ''}">Тест</span>
  </span>`;
}

async function viewGrade(grade, subjectId) {
  const cat = await getCatalog();
  const g = cat.find((x) => x.grade === Number(grade));
  if (!g) throw new Error('Сынып табылмады');
  const params = new URLSearchParams(location.hash.split('?')[1] || '');
  const active = subjectId || params.get('s') || 'til';
  const subj = g.subjects.find((s) => s.id === active) || g.subjects[0];

  const byQuarter = {};
  for (const t of subj.topics) (byQuarter[t.quarter || 0] ||= []).push(t);

  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/">Басты бет</a> / ${g.grade}-сынып</div>
    <h1>${g.grade}-сынып</h1>
    <div class="tabs" role="tablist">
      ${g.subjects.map((s) => `<button class="tab" role="tab" data-s="${s.id}" aria-selected="${s.id === subj.id}">${esc(s.name)} <span class="muted small">(${s.topics.length})</span></button>`).join('')}
    </div>
    ${subj.topics.length ? Object.keys(byQuarter).sort().map((q) => `
      <div class="quarter">
        <h3>${q !== '0' ? `${q}-тоқсан` : 'Тақырыптар'}</h3>
        ${byQuarter[q].map((t) => `
          <a class="topic-row" href="#/topic/${t.id}">
            <div><div class="section">${t.lesson ? `${t.lesson}-сабақ · ` : ''}${esc(t.section || '')}</div><strong>${esc(t.title)}</strong>${t.assessment ? ` <span class="pill warn">${esc(t.assessment)}</span>` : ''}</div>
            ${badges(t.ready)}
          </a>`).join('')}
      </div>`).join('')
    : `<div class="placeholder"><h3>Мазмұн дайындалуда</h3><p>${g.grade}-сыныптың «${esc(subj.name)}» пәні бойынша тақырыптар жақында қосылады.</p></div>`}`;

  $app.querySelectorAll('.tab').forEach((b) => b.addEventListener('click', () => {
    history.replaceState(null, '', `#/grade/${g.grade}?s=${b.dataset.s}`);
    viewGrade(grade, b.dataset.s);
  }));
}

// ───────────── Тақырып беті ─────────────
async function viewTopic(id) {
  const t = await api(`/api/topics/${id}`);
  state.topic = t;
  const tabs = [
    ['theory', 'Теория'],
    ['slides', 'Слайд'],
    ['video', 'Видео'],
    ['quiz', 'Тест'],
  ];
  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/">Басты бет</a> / <a href="#/grade/${t.grade}?s=${t.subject}">${t.grade}-сынып, ${SUBJ[t.subject]}</a></div>
    <div class="muted small">${t.lesson ? `${t.lesson}-сабақ · ` : ''}${esc(t.section || '')}${t.quarter ? ` · ${t.quarter}-тоқсан` : ''}</div>
    <h1>${esc(t.title)}</h1>
    ${t.summary ? `<p class="muted">${esc(t.summary)}</p>` : ''}
    ${t.assessment ? `<p><span class="pill warn">${esc(t.assessment)}</span> Бұл сабақта жиынтық бағалау өткізіледі</p>` : ''}
    ${t.objectives?.length ? `<div class="objectives"><strong>Оқу мақсаты:</strong>${t.objectives.map((o) => `<div>${esc(o)}</div>`).join('')}</div>` : ''}
    <div class="tabs" role="tablist">
      ${tabs.map(([k, label]) => `<button class="tab" role="tab" data-k="${k}">${label}</button>`).join('')}
      <button class="tab" id="ask-ai">ЖИ-ге сұрақ қою</button>
    </div>
    <div id="pane"></div>`;

  const pane = $app.querySelector('#pane');
  const show = (k) => {
    $app.querySelectorAll('.tab[data-k]').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.k === k)));
    ({ theory: paneTheory, slides: paneSlides, video: paneVideo, quiz: paneQuiz })[k](pane, t);
  };
  $app.querySelectorAll('.tab[data-k]').forEach((b) => b.addEventListener('click', () => show(b.dataset.k)));
  $app.querySelector('#ask-ai').addEventListener('click', openAi);
  show('theory');
}

const notReady = (what) => `<div class="placeholder"><h3>${what} дайындалуда</h3><p>Бұл тақырыптың материалы жақында қосылады.</p></div>`;

function paneTheory(pane, t) {
  pane.innerHTML = t.theory?.length
    ? `<article class="card theory">${t.theory.map((p) => `<p>${esc(p)}</p>`).join('')}</article>`
    : notReady('Теориялық материал');
}

function paneSlides(pane, t) {
  if (!t.slides?.length) { pane.innerHTML = notReady('Слайд'); return; }
  let i = 0;
  pane.innerHTML = `
    <div class="slides" id="slides" tabindex="0"></div>
    <div class="slide-controls">
      <button class="btn" id="prev">← Алдыңғы</button>
      <button class="btn" id="full">Толық экран</button>
      <button class="btn" id="next">Келесі →</button>
    </div>
    <p class="muted small" style="text-align:center">Пернетақтадағы ← → батырмаларымен ауыстыруға болады.</p>`;
  const box = pane.querySelector('#slides');
  const draw = () => {
    const s = t.slides[i];
    box.innerHTML = `<h2>${esc(s.title)}</h2>${s.points?.length ? `<ul>${s.points.map((p) => `<li>${esc(p)}</li>`).join('')}</ul>` : ''}
      <div class="slide-num">${i + 1} / ${t.slides.length}</div>`;
  };
  const go = (d) => { i = Math.max(0, Math.min(t.slides.length - 1, i + d)); draw(); };
  pane.querySelector('#prev').onclick = () => go(-1);
  pane.querySelector('#next').onclick = () => go(1);
  pane.querySelector('#full').onclick = () => (document.fullscreenElement ? document.exitFullscreen() : box.requestFullscreen?.());
  box.addEventListener('click', () => go(1));
  box.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') go(1); if (e.key === 'ArrowLeft') go(-1); });
  draw();
}

function videoEmbed(url) {
  const yt = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|embed\/|shorts\/))([\w-]{11})/);
  if (yt) return `<iframe src="https://www.youtube-nocookie.com/embed/${yt[1]}" allowfullscreen title="Видео"></iframe>`;
  return `<video src="${esc(url)}" controls preload="metadata"></video>`;
}

function paneVideo(pane, t) {
  pane.innerHTML = t.video?.url
    ? `<div class="video-wrap">${videoEmbed(t.video.url)}</div>`
    : notReady(t.video?.note?.includes('мультфильм') ? 'Анимациялық мультфильм' : 'Анимациялық видео');
}

function renderQuiz(container, quiz, { onSubmit, submitLabel = 'Тексеру', result = null, locked = false, confirmText = null }) {
  container.innerHTML = `
    <form id="quiz">
      ${quiz.map((q) => `
        <div class="q" data-n="${q.n}">
          <div class="q-title">${q.n + 1}. ${esc(q.question)}</div>
          ${q.options.map((o, j) => `<label class="opt"><input type="radio" name="q${q.n}" value="${j}" ${locked ? 'disabled' : ''}> <span>${esc(o)}</span></label>`).join('')}
          <div class="explain" hidden></div>
        </div>`).join('')}
      <div class="row" style="margin-top:16px">
        ${locked ? '' : `<button class="btn btn-primary" type="submit" style="flex:0 0 auto">${submitLabel}</button>`}
        <div id="quiz-msg" style="flex:1 1 auto"></div>
      </div>
    </form>`;
  const form = container.querySelector('#quiz');
  const paint = (res) => {
    for (const d of res.details) {
      const box = form.querySelector(`.q[data-n="${d.n}"]`);
      box.querySelectorAll('.opt').forEach((el, j) => {
        el.querySelector('input').disabled = true;
        if (j === d.given) el.querySelector('input').checked = true;
        if (j === d.correct) el.classList.add('correct');
        else if (j === d.given) el.classList.add('wrong');
      });
      if (d.explain) { const ex = box.querySelector('.explain'); ex.hidden = false; ex.textContent = d.explain; }
    }
    form.querySelector('[type=submit]')?.remove();
    form.querySelector('#quiz-msg').innerHTML = `<span class="score">${res.score} / ${res.max}</span> <span class="muted">дұрыс жауап</span>`;
  };
  if (result) paint(result);
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const answers = quiz.map((q) => {
      const v = form.querySelector(`input[name="q${q.n}"]:checked`);
      return v ? Number(v.value) : null;
    });
    if (answers.includes(null) && !confirm('Барлық сұраққа жауап берілген жоқ. Сонда да жіберу керек пе?')) return;
    if (confirmText && !answers.includes(null) && !confirm(confirmText)) return;
    const btn = form.querySelector('[type=submit]');
    if (btn) btn.disabled = true; // екі рет басылып кетпеуі үшін
    try { paint(await onSubmit(answers)); } catch (err) { if (btn) btn.disabled = false; showError(form.querySelector('#quiz-msg'), err); }
  });
}

function paneQuiz(pane, t) {
  if (!t.quiz?.length) { pane.innerHTML = notReady('Тест'); return; }
  pane.innerHTML = `<p class="muted">Өзіңді тексер: бұл жаттығу тесті, нәтиже сақталмайды.</p><div id="qz"></div>`;
  renderQuiz(pane.querySelector('#qz'), t.quiz, {
    onSubmit: (answers) => api(`/api/topics/${t.id}/check`, { body: { answers } }),
  });
}

// ───────────── Кіру / тіркелу ─────────────
async function viewLogin() {
  if (state.me) { location.hash = `#/${state.me.role}`; return; }
  const params = new URLSearchParams(location.hash.split('?')[1] || '');
  let tab = params.get('tab') || 'login';
  const forms = {
    login: `<form class="form" data-url="/api/auth/login">
      <label>Логин <input name="login" required autocomplete="username"></label>
      <label>Құпиясөз <input name="password" type="password" required autocomplete="current-password"></label>
      <button class="btn btn-primary">Кіру</button></form>`,
    student: `<form class="form" data-url="/api/auth/register-student">
      <label>Сынып коды <input name="join_code" required placeholder="Мысалы: K7M2QX" style="text-transform:uppercase"></label>
      <label>Аты-жөнің <input name="full_name" required></label>
      <label>Логин ойлап тап <input name="login" required autocomplete="username"></label>
      <label>Құпиясөз (кемінде 6 таңба) <input name="password" type="password" minlength="6" required autocomplete="new-password"></label>
      <button class="btn btn-primary">Тіркелу</button>
      <p class="muted small">Сынып кодын мұғаліміңнен ал.</p></form>`,
    teacher: `<form class="form" data-url="/api/auth/register-teacher">
      <label>Аты-жөніңіз <input name="full_name" required></label>
      <label>Логин <input name="login" required autocomplete="username"></label>
      <label>Құпиясөз (кемінде 6 таңба) <input name="password" type="password" minlength="6" required autocomplete="new-password"></label>
      <button class="btn btn-primary">Мұғалім ретінде тіркелу</button></form>`,
  };
  const draw = () => {
    $app.innerHTML = `
      <div class="card" style="max-width:520px;margin:20px auto">
        <h1 style="font-size:1.8rem">Жүйеге кіру</h1>
        <div class="tabs">
          <button class="tab" data-t="login" aria-selected="${tab === 'login'}">Кіру</button>
          <button class="tab" data-t="student" aria-selected="${tab === 'student'}">Оқушы тіркелуі</button>
          <button class="tab" data-t="teacher" aria-selected="${tab === 'teacher'}">Мұғалім тіркелуі</button>
        </div>
        ${forms[tab]}
        <div id="msg" style="margin-top:12px"></div>
      </div>`;
    $app.querySelectorAll('.tab').forEach((b) => b.addEventListener('click', () => { tab = b.dataset.t; draw(); }));
    const form = $app.querySelector('form');
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      try {
        await api(form.dataset.url, { body: formData(form) });
        await loadMe();
        location.hash = `#/${state.me.role}`;
      } catch (err) { showError($app.querySelector('#msg'), err); }
    });
  };
  draw();
}

// ───────────── Баға көрсету көмекшілері ─────────────
const SRC = { teacher: 'Мұғалім', ai: 'ЖИ', auto: 'Авто' };
function markBadge(percent, mark5) {
  if (percent == null) return '<span class="mark mark-none">—</span>';
  return `<span class="mark mark-${mark5}" title="${percent}%">${mark5}</span> <span class="muted small">${percent}%</span>`;
}
function statusCell(r) {
  if (r.ai_status === 'pending') return '<span class="pill todo">ЖИ тексеруде…</span>';
  const parts = [markBadge(r.percent, r.mark5)];
  if (r.graded_by) parts.push(`<span class="src src-${r.graded_by}">${SRC[r.graded_by]}</span>`);
  if (r.needs_review && r.teacher_mark == null) parts.push('<span class="pill warn" title="ЖИ бұл жауапты мұғалімнің қарағанын сұрайды">⚠ Қараңыз</span>');
  if (r.ai_status === 'error') parts.push('<span class="pill warn">ЖИ тексере алмады</span>');
  return parts.join(' ');
}
function aiBlock(ai) {
  if (!ai) return '';
  return `<div class="ai-review">
    ${ai.criteria?.length ? `<div class="crit">${ai.criteria.map((c) => `<div><strong>${esc(c.name)}:</strong> ${c.points}/${c.max}${c.comment ? ` <span class="muted">— ${esc(c.comment)}</span>` : ''}</div>`).join('')}</div>` : ''}
    ${ai.feedback ? `<div><strong>Пікір:</strong> ${esc(ai.feedback)}</div>` : ''}
    ${ai.teacher_note ? `<div class="muted small"><strong>Мұғалімге:</strong> ${esc(ai.teacher_note)}</div>` : ''}
  </div>`;
}
// Жауапты қарау + бағаны өзгерту панелі (бүгінгі бағалар, тапсырма, оқушы беттерінде ортақ)
function answerDetails(r, qs) {
  let body = '';
  if (r.kind === 'quiz' || Array.isArray(r.answers)) {
    body = qs?.length ? qs.map((q) => {
      const g = r.answers?.[q.n];
      const ok = g === q.answer;
      return `<div class="small">${q.n + 1}. ${ok ? '✅' : '❌'} ${esc(g == null ? 'жауап жоқ' : q.options[g])}${ok ? '' : ` <span class="muted">(дұрысы: ${esc(q.options[q.answer])})</span>`}</div>`;
    }).join('') : `<div class="small">Дұрыс жауап: ${r.auto_score} / ${r.max_score}</div>`;
  } else {
    body = `<div class="answer-text">${esc(r.answers?.text)}</div>${aiBlock(r.ai_result)}`;
  }
  return `<details class="ans"><summary>Жауапты көру</summary>${body}
    <form class="mark-form" data-id="${r.id ?? r.submission_id}">
      <input name="mark" type="number" min="0" max="100" placeholder="Балл %" value="${r.teacher_mark ?? ''}" title="Бос қалдырсаңыз, ЖИ/автоматты баға қолданылады">
      <input name="comment" placeholder="Мұғалім пікірі" value="${esc(r.teacher_comment || '')}">
      <button class="btn small">Бағаны сақтау</button>
      ${r.needs_review && r.teacher_mark == null ? '<button type="button" class="btn small" data-approve>ЖИ бағасы дұрыс ✓</button>' : ''}
      ${!Array.isArray(r.answers) && state.config?.ai ? '<button type="button" class="btn btn-ghost small" data-regrade>ЖИ қайта тексерсін</button>' : ''}
      <span class="small saved"></span>
    </form></details>`;
}
function bindMarkForms(root, reload) {
  root.querySelectorAll('form.mark-form').forEach((f) => {
    const out = f.querySelector('.saved');
    const done = (msg, ok = true) => { out.textContent = msg; out.style.color = ok ? 'var(--ok)' : 'var(--bad)'; };
    f.addEventListener('submit', async (e) => {
      e.preventDefault();
      try { await api(`/api/teacher/submissions/${f.dataset.id}/mark`, { body: formData(f) }); done('Сақталды ✓'); const h = location.hash; setTimeout(() => { if (location.hash === h) reload(); }, 600); }
      catch (err) { done(err.message, false); }
    });
    f.querySelector('[data-approve]')?.addEventListener('click', async () => {
      try { await api(`/api/teacher/submissions/${f.dataset.id}/approve`, { body: {} }); reload(); } catch (err) { done(err.message, false); }
    });
    f.querySelector('[data-regrade]')?.addEventListener('click', async () => {
      try { await api(`/api/teacher/submissions/${f.dataset.id}/regrade`, { body: {} }); done('ЖИ қайта тексеруде…'); const h = location.hash; setTimeout(() => { if (location.hash === h) reload(); }, 4000); } catch (err) { done(err.message, false); }
    });
  });
}
function autoRefreshWhilePending(rows, reload) {
  if (rows.some((r) => r.ai_status === 'pending')) {
    const hash = location.hash;
    setTimeout(() => { if (location.hash === hash) reload(); }, 5000);
  }
}

// ───────────── Мұғалім панелі ─────────────
async function viewTeacher() {
  if (!needRole('teacher')) return;
  const [classes, daily, usage] = await Promise.all([
    api('/api/teacher/classes'), api('/api/teacher/daily'),
    state.config.ai ? api('/api/teacher/ai-usage') : Promise.resolve(null),
  ]);
  // Аз сомалар $0.00 болып көрінбеуі үшін 1 центтен азын «< $0.01» деп көрсетеміз
  const usd = (n) => (n > 0 && n < 0.01 ? '< $0.01' : '$' + n.toFixed(2));
  const sm = daily.summary;
  $app.innerHTML = `
    <h1>Мұғалім панелі</h1>
    ${!state.config.ai ? '<div class="alert" style="margin-bottom:16px">ЖИ қосылмаған: жазбаша жұмыстарды ЖИ тексермейді, оларды өзіңіз бағалайсыз. Қосу үшін серверде ANTHROPIC_API_KEY орнатыңыз.</div>' : ''}
    <a class="card today-card" href="#/teacher/daily">
      <div>
        <h2 style="margin:0">Бүгінгі бағалар</h2>
        <div class="muted">${sm.total ? `${sm.total} жұмыс тапсырылды${sm.avg != null ? ` · орташа ${sm.avg}%` : ''}` : 'Бүгін әзірге жұмыс тапсырылған жоқ'}</div>
      </div>
      <div class="today-stats">
        ${[5, 4, 3, 2].map((m) => `<div><span class="mark mark-${m}">${m}</span><div class="small">${sm.dist[m]}</div></div>`).join('')}
        ${sm.to_review ? `<div><span class="pill warn">⚠ ${sm.to_review}</span><div class="small">қарау</div></div>` : ''}
      </div>
    </a>
    <div class="grid grid-2" style="margin-top:16px;align-items:start">
      <div class="card">
        <h2>Менің сыныптарым</h2>
        ${classes.length ? classes.map((c) => `
          <div class="list-item">
            <div><a href="#/teacher/class/${c.id}"><strong>${esc(c.name)}</strong></a>
              <div class="muted small">${c.grade}-сынып · ${c.students} оқушы</div></div>
            <div class="small">Код: <span class="code">${esc(c.join_code)}</span></div>
          </div>`).join('') : '<p class="muted">Әзірге сынып жоқ. Оң жақта жаңа сынып қосыңыз.</p>'}
      </div>
      <div class="stack">
        <div class="card">
          <h2>Жаңа сынып</h2>
          <form class="form" id="new-class">
            <div class="row">
              <label>Атауы <input name="name" required placeholder="7 «А»"></label>
              <label>Сынып <select name="grade">${state.config.grades.map((g) => `<option>${g}</option>`).join('')}</select></label>
            </div>
            <button class="btn btn-primary">Қосу</button>
            <div id="msg"></div>
          </form>
          <p class="muted small">Сынып құрылғаннан кейін берілетін кодты оқушыларға таратыңыз — олар сол кодпен тіркеледі.</p>
        </div>
        <div class="card">
          <h2>ЖИ көмекшіге қойылған сұрақтар</h2>
          <p class="muted small">Оқушылар қандай тақырыпта қиналатынын көріңіз.</p>
          <a class="btn" href="#/teacher/ai-log">Сұрақтар журналын ашу</a>
        </div>
        ${usage ? `<div class="card">
          <h2>ЖИ шығыны (осы ай)</h2>
          <div class="stat-num">≈ ${usd(usage.month_cost)}</div>
          <div class="list-item small"><span>Оқушы сұрақтары · ${usage.ask.calls}</span><span>${usd(usage.ask.cost)}</span></div>
          <div class="list-item small"><span>Жазба жұмыс тексеру · ${usage.grade.calls}</span><span>${usd(usage.grade.cost)}</span></div>
          <p class="muted small">Шамалап есептелген. Нақты сома — console.anthropic.com сайтында. Бір оқушыға күніне ${usage.daily_limit} сұрақ.</p>
        </div>` : ''}
      </div>
    </div>`;
  const form = $app.querySelector('#new-class');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    try { await api('/api/teacher/classes', { body: formData(form) }); viewTeacher(); }
    catch (err) { showError(form.querySelector('#msg'), err); }
  });
}

async function viewTeacherDaily() {
  if (!needRole('teacher')) return;
  const params = new URLSearchParams(location.hash.split('?')[1] || '');
  const q = new URLSearchParams();
  if (params.get('date')) q.set('date', params.get('date'));
  if (params.get('class')) q.set('class_id', params.get('class'));
  const [d, classes] = await Promise.all([api(`/api/teacher/daily?${q}`), api('/api/teacher/classes')]);
  const sm = d.summary;
  const reload = () => viewTeacherDaily();
  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/teacher">Мұғалім панелі</a> / Күнделікті бағалар</div>
    <h1>${d.date === d.today ? 'Бүгінгі бағалар' : `${d.date.split('-').reverse().join('.')} күнгі бағалар`}</h1>
    <form class="row" id="filter" style="max-width:560px;margin-bottom:16px">
      <label class="small">Күні <input type="date" name="date" value="${d.date}" max="${d.today}"></label>
      <label class="small">Сынып <select name="class"><option value="">Барлық сынып</option>${classes.map((c) => `<option value="${c.id}" ${String(c.id) === params.get('class') ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}</select></label>
    </form>
    <div class="stats">
      <div class="stat"><div class="stat-num">${sm.total}</div><div class="muted small">жұмыс тапсырылды</div></div>
      <div class="stat"><div class="stat-num">${sm.avg ?? '—'}${sm.avg != null ? '%' : ''}</div><div class="muted small">орташа нәтиже</div></div>
      <div class="stat">${[5, 4, 3, 2].map((m) => `<span class="mark mark-${m}">${m}</span>×${sm.dist[m]}`).join(' ')}<div class="muted small">бағалар</div></div>
      <div class="stat"><div class="stat-num">${sm.to_review}</div><div class="muted small">қарауды қажет етеді</div></div>
    </div>
    ${sm.pending ? `<p class="muted">ЖИ ${sm.pending} жұмысты тексеріп жатыр, бет өзі жаңарады…</p>` : ''}
    ${d.rows.length ? `<div class="table-wrap"><table>
      <thead><tr><th>Оқушы</th><th>Тапсырма</th><th>Баға</th><th>Жауабы</th></tr></thead>
      <tbody>${d.rows.map((r) => `<tr class="${r.needs_review && r.teacher_mark == null ? 'row-warn' : ''}">
        <td><a href="#/teacher/student/${r.student_id}"><strong>${esc(r.full_name)}</strong></a><div class="muted small">${esc(r.class_name)} · ${fmtDate(r.created_at).split(', ')[1]}</div></td>
        <td><a href="#/teacher/assignment/${r.assignment_id}">${esc(r.title)}</a><div class="muted small">${r.kind === 'quiz' ? 'Тест' : 'Жазбаша'}</div></td>
        <td style="white-space:nowrap">${statusCell(r)}</td>
        <td>${answerDetails(r)}</td>
      </tr>`).join('')}</tbody></table></div>` : '<div class="placeholder">Бұл күні жұмыс тапсырылған жоқ.</div>'}`;
  const f = $app.querySelector('#filter');
  f.addEventListener('change', () => {
    const v = formData(f);
    const p = new URLSearchParams();
    if (v.date && v.date !== d.today) p.set('date', v.date);
    if (v.class) p.set('class', v.class);
    location.hash = `#/teacher/daily${p.toString() ? `?${p}` : ''}`;
  });
  bindMarkForms($app, reload);
  autoRefreshWhilePending(d.rows, reload);
}

async function viewTeacherClass(id) {
  if (!needRole('teacher')) return;
  const [data, cat] = await Promise.all([api(`/api/teacher/classes/${id}`), getCatalog()]);
  const c = data.class;
  const g = cat.find((x) => x.grade === c.grade);
  const topicOptions = (g?.subjects || []).map((s) => `<optgroup label="${esc(s.name)}">${s.topics.map((t) =>
    `<option value="${t.id}">${t.lesson ? `${t.lesson}. ` : ''}${esc(t.title)}${t.ready.test ? ' ✓тест' : ''}${t.assessment ? ` (${esc(t.assessment)})` : ''}</option>`).join('')}</optgroup>`).join('');
  const topicById = Object.fromEntries((g?.subjects || []).flatMap((s) => s.topics).map((t) => [t.id, t]));

  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/teacher">Мұғалім панелі</a> / ${esc(c.name)}</div>
    <h1>${esc(c.name)} <span class="muted" style="font-size:1rem">${c.grade}-сынып</span></h1>
    <p>Оқушыларды тіркеу коды: <span class="code">${esc(c.join_code)}</span> · <a href="#/teacher/daily?class=${c.id}">Сыныптың бүгінгі бағалары</a></p>
    <div class="card">
      <h2>Оқушылар (${data.students.length})</h2>
      ${data.students.length ? `<div class="table-wrap"><table>
        <thead><tr><th>Оқушы</th><th>Орташа баға</th><th>Білім деңгейі</th><th>Орындады</th><th>Соңғы жұмыс</th></tr></thead>
        <tbody>${data.students.map((s) => `<tr>
          <td><a href="#/teacher/student/${s.id}"><strong>${esc(s.full_name)}</strong></a>${s.to_review ? ` <span class="pill warn">⚠ ${s.to_review}</span>` : ''}</td>
          <td>${markBadge(s.percent, s.mark5)}</td>
          <td>${s.percent != null ? `<span class="level level-${s.mark5}">${esc(s.level)}</span>` : '<span class="muted">—</span>'}</td>
          <td>${s.done} / ${s.total}</td>
          <td class="muted small">${s.last_at ? fmtDate(s.last_at) : '—'}</td>
        </tr>`).join('')}</tbody></table></div>`
      : '<p class="muted">Әзірге оқушы тіркелмеген. Кодты оқушыларға беріңіз.</p>'}
    </div>
    <div class="grid grid-2" style="margin-top:16px">
      <div class="card">
        <h2>Тапсырма беру</h2>
        <form class="form" id="new-asg" style="max-width:none">
          <label>Тақырып <select name="topic_id" required>${topicOptions}</select></label>
          <label>Түрі
            <select name="kind"><option value="quiz">Бақылау тесті (автоматты тексеріледі)</option><option value="written">Жазбаша жауап (ЖИ тексереді)</option></select>
          </label>
          <label>Атауы (міндетті емес) <input name="title" placeholder="Автоматты түрде тақырып атымен аталады"></label>
          <label>Нұсқаулық <textarea name="instructions" style="min-height:90px" placeholder="Жазбаша тапсырмаға міндетті. Мысалы: «Көксерек» әңгімесіндегі Құрмаштың қателігі неде? 5–7 сөйлеммен дәлелдеп жаз."></textarea></label>
          <label>Мерзімі <input name="due_date" type="date"></label>
          <button class="btn btn-primary">Тапсырманы жіберу</button>
          <div id="msg"></div>
        </form>
        <p class="muted small">Оқушы әр тапсырманы тек бір рет орындай алады.</p>
      </div>
      <div class="card">
        <h2>Берілген тапсырмалар</h2>
        ${data.assignments.length ? data.assignments.map((a) => `
          <div class="list-item">
            <div><a href="#/teacher/assignment/${a.id}"><strong>${esc(a.title)}</strong></a>
              <div class="muted small">${a.kind === 'quiz' ? 'Тест' : 'Жазбаша'}${a.due_date ? ` · мерзімі ${esc(a.due_date)}` : ''} · ${a.done}/${data.students.length} орындады</div></div>
            <button class="btn btn-ghost btn-danger small" data-del="${a.id}">Жою</button>
          </div>`).join('') : '<p class="muted">Әзірге тапсырма берілмеген.</p>'}
      </div>
    </div>`;

  const form = $app.querySelector('#new-asg');
  // Жазбаша түр таңдалса, тақырыптың дайын тапсырмасын нұсқаулыққа қоямыз (мұғалім өзгерте алады)
  const instr = form.querySelector('[name=instructions]');
  let autoFilled = '';
  const suggest = () => {
    const t = topicById[form.topic_id.value];
    if (form.kind.value === 'written' && t?.task && (!instr.value || instr.value === autoFilled)) { instr.value = t.task; autoFilled = t.task; }
    if (form.kind.value === 'quiz' && instr.value === autoFilled) { instr.value = ''; autoFilled = ''; }
  };
  form.topic_id.addEventListener('change', () => { if (instr.value === autoFilled) { instr.value = ''; autoFilled = ''; } suggest(); });
  form.kind.addEventListener('change', suggest);
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    try { await api('/api/teacher/assignments', { body: { ...formData(form), class_id: c.id } }); viewTeacherClass(id); }
    catch (err) { showError(form.querySelector('#msg'), err); }
  });
  $app.querySelectorAll('[data-del]').forEach((b) => b.addEventListener('click', async () => {
    if (!confirm('Тапсырма мен оған берілген барлық жауап өшіріледі. Жалғастыру керек пе?')) return;
    await api(`/api/teacher/assignments/${b.dataset.del}`, { method: 'DELETE' });
    viewTeacherClass(id);
  }));
}

async function viewTeacherAssignment(id) {
  if (!needRole('teacher')) return;
  const { assignment: a, topic: t, questions: qs, rows } = await api(`/api/teacher/assignments/${id}`);
  const done = rows.filter((r) => r.submission_id);
  const graded = done.filter((r) => r.percent != null);
  const avg = graded.length ? Math.round(graded.reduce((s, r) => s + r.percent, 0) / graded.length) : null;
  const reload = () => viewTeacherAssignment(id);
  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/teacher">Мұғалім панелі</a> / <a href="#/teacher/class/${a.class_id}">Сынып</a> / Тапсырма</div>
    <h1>${esc(a.title)}</h1>
    <p class="muted">${a.kind === 'quiz' ? 'Бақылау тесті' : 'Жазбаша жұмыс · ЖИ тексереді'} · ${t ? `<a href="#/topic/${t.id}">${esc(t.title)}</a>` : ''}${a.due_date ? ` · мерзімі: ${esc(a.due_date)}` : ''}</p>
    ${a.instructions ? `<div class="card" style="margin-bottom:16px"><strong>Нұсқаулық:</strong> ${esc(a.instructions)}</div>` : ''}
    <p><strong>${done.length}</strong> / ${rows.length} оқушы орындады${avg !== null ? ` · орташа нәтиже: <strong>${avg}%</strong>` : ''}</p>
    <div class="table-wrap"><table>
      <thead><tr><th>Оқушы</th><th>Баға</th><th>Жауабы</th></tr></thead>
      <tbody>${rows.map((r) => `<tr class="${r.needs_review && r.teacher_mark == null ? 'row-warn' : ''}">
        <td><a href="#/teacher/student/${r.student_id}"><strong>${esc(r.full_name)}</strong></a>${r.created_at ? `<div class="muted small">${fmtDate(r.created_at)}</div>` : ''}</td>
        <td style="white-space:nowrap">${r.submission_id ? statusCell(r) : '<span class="pill todo">Орындамады</span>'}</td>
        <td>${r.submission_id ? answerDetails({ ...r, kind: a.kind }, qs) : '—'}</td>
      </tr>`).join('')}</tbody>
    </table></div>`;
  bindMarkForms($app, reload);
  autoRefreshWhilePending(rows, reload);
}

function progressChart(days) {
  if (!days.length) return '<div class="placeholder">Әзірге бағаланған жұмыс жоқ.</div>';
  const list = days.slice(-30);
  const W = 640, H = 200, P = 28;
  const step = list.length > 1 ? (W - P * 2) / (list.length - 1) : 0;
  const y = (p) => H - P - (p / 100) * (H - P * 2);
  const pts = list.map((d, i) => [P + i * step + (list.length === 1 ? (W - P * 2) / 2 : 0), y(d.percent)]);
  const bands = [[85, 100, 'var(--m5)'], [65, 85, 'var(--m4)'], [40, 65, 'var(--m3)'], [0, 40, 'var(--m2)']];
  return `<svg viewBox="0 0 ${W} ${H}" class="chart" role="img" aria-label="Күнделікті орташа нәтиже">
    ${bands.map(([a, b, c]) => `<rect x="${P}" y="${y(b)}" width="${W - P * 2}" height="${y(a) - y(b)}" fill="${c}" opacity=".12"/>`).join('')}
    ${[0, 40, 65, 85, 100].map((v) => `<text x="${P - 6}" y="${y(v) + 4}" text-anchor="end" class="axis">${v}</text>`).join('')}
    <polyline points="${pts.map((p) => p.join(',')).join(' ')}" fill="none" stroke="var(--primary)" stroke-width="2.5"/>
    ${pts.map(([px, py], i) => `<circle cx="${px}" cy="${py}" r="5" fill="var(--primary)"><title>${list[i].day.split('-').reverse().join('.')}: ${list[i].percent}% (${list[i].mark5})</title></circle>`).join('')}
  </svg>`;
}

async function viewTeacherStudent(id) {
  if (!needRole('teacher')) return;
  const d = await api(`/api/teacher/students/${id}`);
  const st = d.student, sm = d.summary;
  const reload = () => viewTeacherStudent(id);
  const trend = sm.trend == null ? '' : sm.trend > 3 ? `<span class="trend up">▲ ${sm.trend}%</span>` : sm.trend < -3 ? `<span class="trend down">▼ ${Math.abs(sm.trend)}%</span>` : '<span class="trend">тұрақты</span>';
  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/teacher">Мұғалім панелі</a> / <a href="#/teacher/class/${st.class_id}">${esc(st.class_name)}</a> / Оқушы</div>
    <h1>${esc(st.full_name)}</h1>
    <div class="stats">
      <div class="stat"><div class="stat-num">${sm.mark5 ? `<span class="mark mark-${sm.mark5} big">${sm.mark5}</span>` : '—'}</div><div class="muted small">орташа баға${sm.percent != null ? ` (${sm.percent}%)` : ''}</div></div>
      <div class="stat"><div class="stat-num">${sm.percent != null ? `<span class="level level-${sm.mark5}">${esc(sm.level)}</span>` : '—'}</div><div class="muted small">білім деңгейі ${trend}</div></div>
      <div class="stat"><div class="stat-num">${sm.done}</div><div class="muted small">орындаған жұмыс</div></div>
      <div class="stat"><div class="stat-num ${sm.missing ? 'bad' : ''}">${sm.missing}</div><div class="muted small">орындалмаған</div></div>
      <div class="stat"><div class="stat-num">${sm.ai_questions}</div><div class="muted small">ЖИ-ге сұрақ</div></div>
    </div>
    <div class="grid grid-2" style="align-items:start">
      <div class="card"><h2>Күн сайынғы нәтиже</h2>${progressChart(d.days)}</div>
      <div class="card">
        <h2>Пәндер бойынша</h2>
        ${Object.keys(d.subjects).length ? Object.entries(d.subjects).map(([k, v]) => `<div class="list-item"><span>${SUBJ[k] || k}</span><span>${markBadge(v.percent, v.mark5)} <span class="muted small">· ${v.count} жұмыс</span></span></div>`).join('') : '<p class="muted">Дерек жоқ</p>'}
        <h3 style="margin-top:16px">Күнделік</h3>
        ${d.days.length ? [...d.days].reverse().slice(0, 10).map((x) => `<div class="list-item"><span>${x.day.split('-').reverse().join('.')}</span><span>${markBadge(x.percent, x.mark5)} <span class="muted small">· ${x.count} жұмыс</span></span></div>`).join('') : '<p class="muted">Дерек жоқ</p>'}
      </div>
    </div>
    ${d.missing.length ? `<div class="card" style="margin-top:16px"><h2>Орындалмаған тапсырмалар</h2>${d.missing.map((m) => `<div class="list-item"><a href="#/teacher/assignment/${m.id}">${esc(m.title)}</a><span class="muted small">${m.due_date ? `мерзімі ${esc(m.due_date)}` : fmtDate(m.created_at)}</span></div>`).join('')}</div>` : ''}
    <div class="card" style="margin-top:16px">
      <h2>Барлық жұмыстары</h2>
      ${d.submissions.length ? `<div class="table-wrap"><table>
        <thead><tr><th>Күні</th><th>Тапсырма</th><th>Баға</th><th>Жауабы</th></tr></thead>
        <tbody>${d.submissions.map((r) => `<tr class="${r.needs_review && r.teacher_mark == null ? 'row-warn' : ''}">
          <td class="small">${fmtDate(r.created_at)}</td>
          <td><a href="#/teacher/assignment/${r.assignment_id}">${esc(r.title)}</a></td>
          <td style="white-space:nowrap">${statusCell(r)}</td>
          <td>${answerDetails(r)}</td>
        </tr>`).join('')}</tbody></table></div>` : '<p class="muted">Әзірге жұмыс жоқ.</p>'}
    </div>`;
  bindMarkForms($app, reload);
  autoRefreshWhilePending(d.submissions, reload);
}

async function viewAiLog() {
  if (!needRole('teacher')) return;
  const rows = await api('/api/teacher/ai-log');
  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/teacher">Мұғалім панелі</a> / ЖИ сұрақтары</div>
    <h1>Оқушылардың ЖИ көмекшіге сұрақтары</h1>
    ${rows.length ? `<div class="table-wrap"><table>
      <thead><tr><th>Оқушы</th><th>Тақырып</th><th>Сұрақ</th><th>Жауап</th></tr></thead>
      <tbody>${rows.map((r) => `<tr>
        <td><a href="#/teacher/student/${r.student_id}"><strong>${esc(r.full_name)}</strong></a><div class="muted small">${esc(r.class_name)} · ${fmtDate(r.created_at)}</div></td>
        <td>${r.topic_title ? `<a href="#/topic/${r.topic_id}">${esc(r.topic_title)}</a>` : '—'}</td>
        <td>${r.via_voice ? '🎤 ' : ''}${esc(r.question)}</td>
        <td><details><summary class="small">Көрсету</summary><div class="answer-text">${esc(r.answer)}</div></details></td>
      </tr>`).join('')}</tbody></table></div>` : '<p class="muted">Әзірге сұрақ жоқ.</p>'}`;
}

// ───────────── Оқушы панелі ─────────────
async function viewStudent() {
  if (!needRole('student')) return;
  const list = await api('/api/student/assignments');
  const cls = state.me.class;
  const todo = list.filter((a) => !a.submission_id), done = list.filter((a) => a.submission_id);
  const item = (a) => `
    <div class="list-item">
      <div>
        <a href="#/student/assignment/${a.id}"><strong>${esc(a.title)}</strong></a>
        <div class="muted small">${a.kind === 'quiz' ? 'Тест' : 'Жазбаша'}${a.due_date ? ` · мерзімі: ${esc(a.due_date)}` : ''}</div>
      </div>
      <div>${a.submission_id
        ? (a.ai_status === 'pending' ? '<span class="pill todo">Тексерілуде…</span>' : markBadge(a.percent, a.mark5))
        : `<a class="btn btn-primary" href="#/student/assignment/${a.id}">Орындау</a>`}</div>
    </div>`;
  $app.innerHTML = `
    <h1>Сәлем, ${esc(state.me.full_name.split(' ')[0])}!</h1>
    <p class="muted">${cls ? `${esc(cls.name)} сыныбы · ` : ''}<a href="#/grade/${cls?.grade || state.config.grades[0]}">Сабақ материалдарын қарау</a></p>
    <div class="card">
      <h2>Орындалатын тапсырмалар (${todo.length})</h2>
      ${todo.length ? todo.map(item).join('') : '<p class="muted">Барлық тапсырма орындалған. Жарайсың!</p>'}
    </div>
    ${done.length ? `<div class="card" style="margin-top:16px"><h2>Орындалғандар</h2>${done.map(item).join('')}</div>` : ''}`;
}

async function viewStudentAssignment(id) {
  if (!needRole('student')) return;
  const { assignment: a, topic: t, questions: qs, submission: s, result } = await api(`/api/student/assignments/${id}`);
  state.topic = t;
  const reload = () => viewStudentAssignment(id);
  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/student">Менің тапсырмаларым</a></div>
    <h1>${esc(a.title)}</h1>
    <p class="muted">${t ? `Тақырып: <a href="#/topic/${t.id}">${esc(t.title)}</a>` : ''}${a.due_date ? ` · мерзімі: ${esc(a.due_date)}` : ''}</p>
    ${a.instructions ? `<div class="card" style="margin-bottom:16px">${esc(a.instructions)}</div>` : ''}
    ${!s ? '<div class="alert warn-box" style="margin-bottom:16px">⚠ Бұл тапсырманы <strong>тек бір рет</strong> орындауға болады. Жібергеннен кейін жауапты өзгерту мүмкін емес.</div>' : ''}
    ${s ? `<div class="card result-card">
      ${s.ai_status === 'pending' ? '<strong>Жұмысың тексерілуде…</strong> <span class="muted">Бірнеше секундтан кейін баға шығады.</span>'
        : s.percent != null ? `Бағаң: ${markBadge(s.percent, s.mark5)} ${s.graded_by === 'teacher' ? '<span class="muted small">(мұғалім қойды)</span>' : s.graded_by === 'ai' ? '<span class="muted small">(ЖИ тексерді, мұғалім өзгертуі мүмкін)</span>' : ''}`
        : '<strong>Жұмысың қабылданды.</strong> <span class="muted">Мұғалім бағалайды.</span>'}
      ${s.ai_result ? aiBlock(s.ai_result) : ''}
      ${s.teacher_comment ? `<div style="margin-top:8px"><strong>Мұғалім пікірі:</strong> ${esc(s.teacher_comment)}</div>` : ''}
    </div>` : ''}
    <div id="work" style="margin-top:16px"></div>`;
  const work = $app.querySelector('#work');
  if (a.kind === 'quiz') {
    renderQuiz(work, qs, {
      submitLabel: 'Жауапты жіберу',
      result,
      locked: Boolean(s),
      confirmText: 'Жауапты жібергеннен кейін өзгерту мүмкін емес. Жіберу керек пе?',
      onSubmit: async (answers) => { const r = (await api(`/api/student/assignments/${a.id}/submit`, { body: { answers } })).result; const h = location.hash; setTimeout(() => { if (location.hash === h) reload(); }, 1500); return r; },
    });
  } else if (s) {
    work.innerHTML = `<h3>Сенің жауабың</h3><div class="answer-text">${esc(s.answers.text)}</div>`;
    if (s.ai_status === 'pending') setTimeout(() => { if (location.hash === `#/student/assignment/${id}`) reload(); }, 4000);
  } else {
    work.innerHTML = `<form class="form" style="max-width:none" id="wr">
      <label>Жауабың <textarea name="text" required></textarea></label>
      <button class="btn btn-primary" style="justify-self:start">Мұғалімге жіберу</button><div id="msg"></div></form>`;
    const f = work.querySelector('#wr');
    f.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!confirm('Жауапты жібергеннен кейін өзгерту мүмкін емес. Жіберу керек пе?')) return;
      f.querySelector('button').disabled = true;
      try { await api(`/api/student/assignments/${a.id}/submit`, { body: formData(f) }); reload(); }
      catch (err) { f.querySelector('button').disabled = false; showError(f.querySelector('#msg'), err); }
    });
  }
}

// ───────────── ЖИ көмекші (мәтін + дауыс) ─────────────
const ai = {
  panel: document.getElementById('ai-panel'),
  log: document.getElementById('ai-log'),
  input: document.getElementById('ai-input'),
  mic: document.getElementById('ai-mic'),
  speak: document.getElementById('ai-speak'),
  history: [],
  viaVoice: false,
};

function openAi() {
  ai.panel.hidden = false;
  document.getElementById('ai-fab').hidden = true;
  if (!ai.log.children.length) {
    addMsg('bot', state.me
      ? 'Сәлем! Мен ЖИ көмекшімін. Қазақ тілі мен әдебиеті бойынша сұрағыңды жаз немесе 🎤 батырмасын басып, дауыспен сұра.'
      : 'Сәлем! Маған сұрақ қою үшін алдымен жүйеге кір.');
  }
  ai.input.focus();
}
function closeAi() {
  ai.panel.hidden = true;
  document.getElementById('ai-fab').hidden = false;
  speechSynthesis?.cancel();
}
document.getElementById('ai-fab').addEventListener('click', openAi);
document.getElementById('ai-close').addEventListener('click', closeAi);

function updateAiContext() {
  document.getElementById('ai-context').textContent = state.topic ? `Тақырып: ${state.topic.title}` : 'Жалпы сұрақтар';
}

function addMsg(who, text) {
  const el = document.createElement('div');
  el.className = `msg ${who}`;
  el.textContent = text;
  ai.log.appendChild(el);
  ai.log.scrollTop = ai.log.scrollHeight;
  return el;
}

function speakText(text) {
  if (!ai.speak.checked || !('speechSynthesis' in window)) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  const voices = speechSynthesis.getVoices();
  // Қазақ дауысы болса — соны, болмаса орыс дауысын (кирилл әріптерін оқи алады) таңдаймыз
  const v = voices.find((x) => x.lang?.toLowerCase().startsWith('kk')) || voices.find((x) => x.lang?.toLowerCase().startsWith('ru'));
  if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'kk-KZ';
  speechSynthesis.speak(u);
}

async function ask(question) {
  if (!state.me) { addMsg('bot', 'Сұрақ қою үшін жүйеге кір: жоғарыдағы «Кіру» батырмасы.'); return; }
  addMsg('user', question);
  const wait = addMsg('bot', 'Ойланып жатырмын…');
  wait.classList.add('typing');
  try {
    const r = await api('/api/ai/ask', { body: { question, topic_id: state.topic?.id || null, history: ai.history, via_voice: ai.viaVoice } });
    wait.classList.remove('typing');
    wait.textContent = r.answer;
    if (!r.demo) ai.history.push({ q: question, a: r.answer });
    speakText(r.answer);
  } catch (err) {
    wait.classList.remove('typing');
    wait.textContent = err.message;
  } finally {
    ai.viaVoice = false;
    ai.log.scrollTop = ai.log.scrollHeight;
  }
}

document.getElementById('ai-form').addEventListener('submit', (e) => {
  e.preventDefault();
  const q = ai.input.value.trim();
  if (!q) return;
  ai.input.value = '';
  ask(q);
});

// Дауысты тану: браузердің Web Speech API (Chrome, Edge, Safari). Тіл — қазақша.
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
if (!SR) {
  ai.mic.title = 'Бұл браузер дауысты тануды қолдамайды (Chrome немесе Edge қолданыңыз)';
  ai.mic.addEventListener('click', () => addMsg('bot', 'Бұл браузерде дауыспен сұрау қолжетімсіз. Google Chrome немесе Microsoft Edge ашып көр, не сұрағыңды жаз.'));
} else {
  let rec = null;
  ai.mic.addEventListener('click', () => {
    if (rec) { rec.stop(); return; }
    rec = new SR();
    rec.lang = 'kk-KZ';
    rec.interimResults = true;
    rec.maxAlternatives = 1;
    ai.mic.classList.add('listening');
    ai.input.placeholder = 'Тыңдап тұрмын…';
    let finalText = '';
    rec.onresult = (e) => {
      let interim = '';
      for (const r of e.results) (r.isFinal ? (finalText = r[0].transcript) : (interim = r[0].transcript));
      ai.input.value = finalText || interim;
    };
    rec.onerror = (e) => {
      if (e.error === 'not-allowed') addMsg('bot', 'Микрофонға рұқсат берілмеген. Браузердің баптауынан микрофонды қос.');
      else if (e.error !== 'no-speech' && e.error !== 'aborted') addMsg('bot', 'Дауысты тану мүмкін болмады. Қайталап көр немесе сұрағыңды жаз.');
    };
    rec.onend = () => {
      ai.mic.classList.remove('listening');
      ai.input.placeholder = 'Сұрағыңды жаз немесе 🎤 басып айт';
      rec = null;
      const q = ai.input.value.trim();
      if (q) { ai.input.value = ''; ai.viaVoice = true; ask(q); }
    };
    speechSynthesis?.cancel();
    rec.start();
  });
}
if ('speechSynthesis' in window) speechSynthesis.getVoices();

// ───────────── Іске қосу ─────────────
window.addEventListener('hashchange', router);
loadMe().then(router);
