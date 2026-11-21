// «Туған өлке» — бір беттік қосымша (hash-маршруттау, фреймворксіз)
const $app = document.getElementById('app');
const state = { me: null, catalog: null, topic: null };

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
  state.me = (await api('/api/me')).user;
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
      ${cat.map((g) => {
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
            <div><div class="section">${esc(t.section || '')}</div><strong>${esc(t.title)}</strong></div>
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
    <div class="muted small">${esc(t.section || '')}${t.quarter ? ` · ${t.quarter}-тоқсан` : ''}</div>
    <h1>${esc(t.title)}</h1>
    ${t.summary ? `<p class="muted">${esc(t.summary)}</p>` : ''}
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

function renderQuiz(container, quiz, { onSubmit, submitLabel = 'Тексеру', result = null, locked = false }) {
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
    try { paint(await onSubmit(answers)); } catch (err) { showError(form.querySelector('#quiz-msg'), err); }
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

// ───────────── Мұғалім панелі ─────────────
async function viewTeacher() {
  if (!needRole('teacher')) return;
  const classes = await api('/api/teacher/classes');
  $app.innerHTML = `
    <h1>Мұғалім панелі</h1>
    <div class="grid grid-2">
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
              <label>Атауы <input name="name" required placeholder="5 «Ә»"></label>
              <label>Сынып <select name="grade">${[5, 6, 7, 8, 9, 10, 11].map((g) => `<option>${g}</option>`).join('')}</select></label>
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
      </div>
    </div>`;
  const form = $app.querySelector('#new-class');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    try { await api('/api/teacher/classes', { body: formData(form) }); viewTeacher(); }
    catch (err) { showError(form.querySelector('#msg'), err); }
  });
}

async function viewTeacherClass(id) {
  if (!needRole('teacher')) return;
  const [data, cat] = await Promise.all([api(`/api/teacher/classes/${id}`), getCatalog()]);
  const c = data.class;
  const g = cat.find((x) => x.grade === c.grade);
  const topicOptions = g.subjects.map((s) => `<optgroup label="${esc(s.name)}">${s.topics.map((t) =>
    `<option value="${t.id}" data-quiz="${t.ready.quiz}">${esc(t.title)}${t.ready.quiz ? ' ✓тест' : ''}</option>`).join('')}</optgroup>`).join('');

  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/teacher">Мұғалім панелі</a> / ${esc(c.name)}</div>
    <h1>${esc(c.name)} <span class="muted" style="font-size:1rem">${c.grade}-сынып</span></h1>
    <p>Оқушыларды тіркеу коды: <span class="code">${esc(c.join_code)}</span></p>
    <div class="grid grid-2">
      <div class="card">
        <h2>Тапсырма беру</h2>
        <form class="form" id="new-asg" style="max-width:none">
          <label>Тақырып <select name="topic_id" required>${topicOptions}</select></label>
          <label>Түрі
            <select name="kind"><option value="quiz">Тест (автоматты тексеріледі)</option><option value="written">Жазбаша жауап (мұғалім бағалайды)</option></select>
          </label>
          <label>Атауы (міндетті емес) <input name="title" placeholder="Автоматты түрде тақырып атымен аталады"></label>
          <label>Нұсқаулық <textarea name="instructions" style="min-height:90px" placeholder="Мысалы: «Ер Төстік» ертегісінен ұнаған үзіндіні тауып, неге ұнағанын 5–7 сөйлеммен жаз."></textarea></label>
          <label>Мерзімі <input name="due_date" type="date"></label>
          <button class="btn btn-primary">Тапсырманы жіберу</button>
          <div id="msg"></div>
        </form>
      </div>
      <div class="card">
        <h2>Оқушылар (${data.students.length})</h2>
        ${data.students.length ? data.students.map((s) => `<div class="list-item"><span>${esc(s.full_name)}</span><span class="muted small">${esc(s.login)}</span></div>`).join('')
          : '<p class="muted">Әзірге оқушы тіркелмеген. Кодты оқушыларға беріңіз.</p>'}
      </div>
    </div>
    <div class="card" style="margin-top:16px">
      <h2>Берілген тапсырмалар</h2>
      ${data.assignments.length ? `<div class="table-wrap"><table>
        <thead><tr><th>Тапсырма</th><th>Түрі</th><th>Мерзімі</th><th>Орындады</th><th></th></tr></thead>
        <tbody>${data.assignments.map((a) => `<tr>
          <td><a href="#/teacher/assignment/${a.id}">${esc(a.title)}</a></td>
          <td>${a.kind === 'quiz' ? 'Тест' : 'Жазбаша'}</td>
          <td>${esc(a.due_date || '—')}</td>
          <td>${a.done} / ${data.students.length}</td>
          <td><button class="btn btn-ghost btn-danger small" data-del="${a.id}">Жою</button></td>
        </tr>`).join('')}</tbody></table></div>` : '<p class="muted">Әзірге тапсырма берілмеген.</p>'}
    </div>`;

  const form = $app.querySelector('#new-asg');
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
  const { assignment: a, topic: t, rows } = await api(`/api/teacher/assignments/${id}`);
  const done = rows.filter((r) => r.submission_id);
  const avg = a.kind === 'quiz' && done.length ? (done.reduce((s, r) => s + r.auto_score / r.max_score, 0) / done.length * 100).toFixed(0) : null;

  const quizDetail = (r) => {
    if (!t?.quiz?.length || !Array.isArray(r.answers)) return '';
    return t.quiz.map((q) => {
      const g = r.answers[q.n];
      const ok = g === q.answer;
      return `<div class="small">${q.n + 1}. ${ok ? '✅' : '❌'} ${esc(g == null ? 'жауап жоқ' : q.options[g])}${ok ? '' : ` <span class="muted">(дұрысы: ${esc(q.options[q.answer])})</span>`}</div>`;
    }).join('');
  };

  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/teacher">Мұғалім панелі</a> / <a href="#/teacher/class/${a.class_id}">Сынып</a> / Тапсырма</div>
    <h1>${esc(a.title)}</h1>
    <p class="muted">${a.kind === 'quiz' ? 'Тест' : 'Жазбаша жұмыс'} · ${t ? `<a href="#/topic/${t.id}">${esc(t.title)}</a>` : ''}${a.due_date ? ` · мерзімі: ${esc(a.due_date)}` : ''}</p>
    ${a.instructions ? `<div class="card" style="margin-bottom:16px"><strong>Нұсқаулық:</strong> ${esc(a.instructions)}</div>` : ''}
    <p><strong>${done.length}</strong> / ${rows.length} оқушы орындады${avg !== null ? ` · орташа нәтиже: <strong>${avg}%</strong>` : ''}</p>
    <div class="table-wrap"><table>
      <thead><tr><th>Оқушы</th><th>Күйі</th><th>Жауабы</th><th>Баға / пікір</th></tr></thead>
      <tbody>${rows.map((r) => `<tr>
        <td><strong>${esc(r.full_name)}</strong>${r.created_at ? `<div class="muted small">${fmtDate(r.created_at)}</div>` : ''}</td>
        <td>${r.submission_id ? '<span class="pill done">Орындады</span>' : '<span class="pill todo">Күтілуде</span>'}</td>
        <td>${!r.submission_id ? '—' : a.kind === 'quiz'
          ? `<details><summary><strong>${r.auto_score} / ${r.max_score}</strong></summary>${quizDetail(r)}</details>`
          : `<div class="answer-text">${esc(r.answers?.text)}</div>`}</td>
        <td>${r.submission_id ? `<form class="mark" data-id="${r.submission_id}" style="display:grid;gap:6px;min-width:180px">
            <input name="mark" type="number" min="0" max="100" placeholder="Балл" value="${r.teacher_mark ?? ''}">
            <input name="comment" placeholder="Пікір" value="${esc(r.teacher_comment || '')}">
            <button class="btn small">Сақтау</button><span class="small saved"></span></form>` : ''}</td>
      </tr>`).join('')}</tbody>
    </table></div>`;

  $app.querySelectorAll('form.mark').forEach((f) => f.addEventListener('submit', async (e) => {
    e.preventDefault();
    const out = f.querySelector('.saved');
    try { await api(`/api/teacher/submissions/${f.dataset.id}/mark`, { body: formData(f) }); out.textContent = 'Сақталды ✓'; out.style.color = 'var(--ok)'; }
    catch (err) { out.textContent = err.message; out.style.color = 'var(--bad)'; }
  }));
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
        <td><strong>${esc(r.full_name)}</strong><div class="muted small">${esc(r.class_name)} · ${fmtDate(r.created_at)}</div></td>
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
  $app.innerHTML = `
    <h1>Сәлем, ${esc(state.me.full_name.split(' ')[0])}!</h1>
    <p class="muted">${cls ? `${esc(cls.name)} сыныбы · ` : ''}<a href="#/grade/${cls?.grade || 5}">Сабақ материалдарын қарау</a></p>
    <div class="card">
      <h2>Менің тапсырмаларым</h2>
      ${list.length ? list.map((a) => `
        <div class="list-item">
          <div>
            <a href="#/student/assignment/${a.id}"><strong>${esc(a.title)}</strong></a>
            <div class="muted small">${a.kind === 'quiz' ? 'Тест' : 'Жазбаша'}${a.due_date ? ` · мерзімі: ${esc(a.due_date)}` : ''}</div>
          </div>
          <div>${a.submission_id
            ? `<span class="pill done">Орындалды${a.kind === 'quiz' ? `: ${a.auto_score}/${a.max_score}` : ''}</span>${a.teacher_mark != null ? ` <span class="pill">Баға: ${a.teacher_mark}</span>` : ''}`
            : `<a class="btn btn-primary" href="#/student/assignment/${a.id}">Орындау</a>`}</div>
        </div>`).join('') : '<p class="muted">Әзірге тапсырма жоқ. Мұғалімің тапсырма бергенде осы жерде пайда болады.</p>'}
    </div>`;
}

async function viewStudentAssignment(id) {
  if (!needRole('student')) return;
  const { assignment: a, topic: t, submission: s, result } = await api(`/api/student/assignments/${id}`);
  state.topic = t;
  $app.innerHTML = `
    <div class="breadcrumbs"><a href="#/student">Менің тапсырмаларым</a></div>
    <h1>${esc(a.title)}</h1>
    <p class="muted">${t ? `Тақырып: <a href="#/topic/${t.id}">${esc(t.title)}</a>` : ''}${a.due_date ? ` · мерзімі: ${esc(a.due_date)}` : ''}</p>
    ${a.instructions ? `<div class="card" style="margin-bottom:16px">${esc(a.instructions)}</div>` : ''}
    ${s && (s.teacher_mark != null || s.teacher_comment) ? `<div class="alert ok" style="margin-bottom:16px">Мұғалім бағасы: <strong>${s.teacher_mark ?? '—'}</strong>${s.teacher_comment ? ` · ${esc(s.teacher_comment)}` : ''}</div>` : ''}
    <div id="work"></div>`;
  const work = $app.querySelector('#work');
  if (a.kind === 'quiz') {
    renderQuiz(work, t.quiz, {
      submitLabel: 'Жауапты жіберу',
      result,
      locked: Boolean(s),
      onSubmit: async (answers) => (await api(`/api/student/assignments/${a.id}/submit`, { body: { answers } })).result,
    });
  } else if (s) {
    work.innerHTML = `<h3>Сенің жауабың</h3><div class="answer-text">${esc(s.answers.text)}</div>`;
  } else {
    work.innerHTML = `<form class="form" style="max-width:none" id="wr">
      <label>Жауабың <textarea name="text" required></textarea></label>
      <button class="btn btn-primary" style="justify-self:start">Мұғалімге жіберу</button><div id="msg"></div></form>`;
    const f = work.querySelector('#wr');
    f.addEventListener('submit', async (e) => {
      e.preventDefault();
      try { await api(`/api/student/assignments/${a.id}/submit`, { body: formData(f) }); viewStudentAssignment(id); }
      catch (err) { showError(f.querySelector('#msg'), err); }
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
