// ТІЛ CHALLENGE — 35: сервер (Google Apps Script + Google Sheets + Drive). Тегін.
// Орнату: кестеде «Тіл Challenge → 1. Баптау» басыңыз (PIN мен басталу күнін сұрайды),
// сосын Deploy → Web app. Баптаулар кодта емес, Script Properties-те сақталады
// (TEACHER_PIN, SALT — өздігінен, START_DATE).

const SPEAK_DAYS = [5, 7, 13, 14, 18, 21, 25, 28, 32, 35];
const ACTIVE_SHARE = 0.5, WIN_SHARE = 0.8;
const SH = {
  students: ['id', 'token', 'name', 'cls', 'grade', 'league', 'pinHash', 'created'],
  subs: ['id', 'sid', 'name', 'cls', 'day', 'a', 'text', 'transcript', 'purity', 'audioId', 'mime', 'ts', 'crit', 'at'],
  team: ['cls', 'week', 'score', 'at'],
};
const NAMES = { students: 'Оқушылар', subs: 'Жауаптар', team: 'Команда' };

const P = () => PropertiesService.getScriptProperties();
function sheet_(k) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(NAMES[k]);
  if (!sh) { sh = ss.insertSheet(NAMES[k]); sh.appendRow(SH[k]); sh.setFrozenRows(1); }
  return sh;
}
function rows_(k) {
  const sh = sheet_(k), n = sh.getLastRow() - 1;
  if (n < 1) return [];
  return sh.getRange(2, 1, n, SH[k].length).getValues().map((r, i) => {
    const o = { _row: i + 2 }; SH[k].forEach((h, j) => o[h] = r[j]); return o;
  });
}
function clean(v, max) {
  let s = String(v == null ? '' : v).trim().slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}
function hash_(pin) {
  const b = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, (P().getProperty('SALT') || '') + pin);
  return Utilities.base64Encode(b);
}
function league_(g) { return +g <= 7 ? 'junior' : 'senior'; }
function openDays_() {
  const s = P().getProperty('START_DATE');
  if (!s) return 35;
  const n = Math.floor((Date.now() - new Date(s + 'T00:00:00').getTime()) / 864e5) + 1;
  return Math.max(0, Math.min(35, n));
}
function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function isTeacher_(k) { return k && CacheService.getScriptCache().get('t_' + k) === '1'; }
function audioFolder_() {
  let id = P().getProperty('AUDIO_FOLDER');
  if (id) { try { return DriveApp.getFolderById(id); } catch (e) {} }
  const f = DriveApp.createFolder('Тіл Challenge 35 — аудио');
  P().setProperty('AUDIO_FOLDER', f.getId());
  return f;
}

// Кестеде «Тіл Challenge» мәзірі пайда болады
function onOpen() {
  SpreadsheetApp.getUi().createMenu('Тіл Challenge')
    .addItem('1. Баптау (PIN, басталу күні)', 'setup')
    .addItem('2. Күйін тексеру', 'status')
    .addToUi();
}

function setup() {
  const ui = SpreadsheetApp.getUi();
  const pin = ui.prompt('Мұғалім PIN', 'Мұғалім кабинетіне кіретін PIN ойлап табыңыз (кемі 4 сан):', ui.ButtonSet.OK_CANCEL);
  if (pin.getSelectedButton() !== ui.Button.OK) return;
  const p = pin.getResponseText().trim();
  if (!/^\d{4,8}$/.test(p)) { ui.alert('PIN 4–8 саннан тұруы керек.'); return; }
  const day = ui.prompt('Басталу күні', '1-күннің күні, мысалы 2026-12-02 (бос қалдырсаңыз — 35 күн бірден ашық):', ui.ButtonSet.OK_CANCEL);
  if (day.getSelectedButton() !== ui.Button.OK) return;
  const d = day.getResponseText().trim();
  if (d && !/^\d{4}-\d{2}-\d{2}$/.test(d)) { ui.alert('Күнді ЖЖЖЖ-АА-КК түрінде жазыңыз.'); return; }
  const props = P();
  props.setProperty('TEACHER_PIN', p);
  if (!props.getProperty('SALT')) props.setProperty('SALT', Utilities.getUuid() + Utilities.getUuid());
  if (d) props.setProperty('START_DATE', d); else props.deleteProperty('START_DATE');
  ['students', 'subs', 'team'].forEach(sheet_);
  audioFolder_();
  ui.alert('Дайын ✓\n\nЕнді: Deploy → New deployment → Web app\n(Execute as: Me, Who has access: Anyone)\nШыққан /exec сілтемесін Jarvis-ке жіберіңіз.');
}

function status() {
  const props = P();
  SpreadsheetApp.getUi().alert('PIN: ' + (props.getProperty('TEACHER_PIN') ? 'қойылған ✓' : 'ЖОҚ ✗') +
    '\nБасталу күні: ' + (props.getProperty('START_DATE') || 'жоқ (35 күн ашық)') +
    '\nАшық күн: ' + openDays_() + '/35' +
    '\nОқушы: ' + rows_('students').length + ', жауап: ' + rows_('subs').length);
}

function doGet() { return out({ ok: true, service: 'til35', open: openDays_() }); }

function doPost(e) {
  let d;
  try { d = JSON.parse((e && e.postData && e.postData.contents) || '{}'); } catch (err) { return out({ ok: false, error: 'BAD_JSON' }); }
  const lock = LockService.getScriptLock();
  try {
    if (/^(register|submit|t_grade|t_team)$/.test(d.action)) lock.waitLock(20000);
    return out(handle_(d));
  } catch (err) {
    return out({ ok: false, error: String(err) });
  } finally { try { lock.releaseLock(); } catch (e) {} }
}

function handle_(d) {
  switch (d.action) {
    case 'register': {
      const name = clean(d.name, 40), letter = clean(d.letter, 2).toUpperCase(), grade = +d.grade;
      if (name.length < 2 || !(grade >= 5 && grade <= 9) || !letter || !/^\d{4}$/.test(d.pin)) return { ok: false, error: 'Деректер толық емес.' };
      const cls = grade + letter;
      if (rows_('students').some(s => String(s.name).toLowerCase() === name.toLowerCase() && s.cls === cls))
        return { ok: false, error: 'Бұл сыныпта осындай есім бар. Тегіңнің бірінші әрпін қос (мысалы: Аружан С.).' };
      const token = Utilities.getUuid();
      sheet_('students').appendRow(['s' + Date.now() + Math.floor(Math.random() * 1000), token, name, cls, grade, league_(grade), hash_(d.pin), new Date()]);
      return { ok: true, token: token };
    }
    case 'login': {
      const st = rows_('students').find(s => String(s.name).toLowerCase() === String(d.name || '').toLowerCase() && s.cls === String(d.cls || '').toUpperCase() && s.pinHash === hash_(String(d.pin || '')));
      return st ? { ok: true, token: st.token } : { ok: false, error: 'Аты, сыныбы немесе PIN қате.' };
    }
    case 'me': {
      const students = rows_('students'), st = students.find(s => s.token === d.token);
      if (!st) return { ok: false, error: 'AUTH' };
      const subs = rows_('subs');
      const mine = subs.filter(s => s.sid === st.id).map(s => ({ id: s.id, day: +s.day, a: +s.a || 0, text: s.text, purity: s.purity === '' ? null : +s.purity, ts: s.ts === '' ? null : +s.ts }));
      const classmates = students.filter(s => s.cls === st.cls);
      const tot = {}; subs.forEach(s => tot[s.sid] = (tot[s.sid] || 0) + (+s.a || 0) + (+s.ts || 0));
      const order = classmates.map(s => ({ id: s.id, t: tot[s.id] || 0 })).sort((a, b) => b.t - a.t);
      const team = rows_('team').filter(t => t.cls === st.cls).reduce((a, t) => a + (+t.score || 0), 0);
      return { ok: true, me: { name: st.name, cls: st.cls, league: st.league, subs: mine, team: team, rank: order.findIndex(x => x.id === st.id) + 1, classSize: classmates.length } };
    }
    case 'submit': {
      const st = rows_('students').find(s => s.token === d.token);
      if (!st) return { ok: false, error: 'AUTH' };
      const day = +d.day;
      if (!(day >= 1 && day <= openDays_())) return { ok: false, error: 'Бұл күн әлі ашылған жоқ.' };
      const speak = SPEAK_DAYS.indexOf(day) >= 0;
      const old = rows_('subs').find(s => s.sid === st.id && +s.day === day);
      if (old && old.ts !== '') return { ok: false, error: 'Мұғалім бағалап қойған, қайта жіберуге болмайды.' };
      const answers = Array.isArray(d.answers) ? d.answers.slice(0, 3) : [];
      const a = speak ? 0 : Math.round(answers.filter(x => x === 0).length / 3 * 10); // data.js-те дұрыс жауап әрқашан 0-индекс
      let audioId = '', mime = '';
      if (d.audio) {
        if (String(d.audio).length > 8e6) return { ok: false, error: 'Аудио тым үлкен.' };
        mime = clean(d.mime, 40) || 'audio/webm';
        const ext = /mp4/.test(mime) ? 'm4a' : 'webm';
        const blob = Utilities.newBlob(Utilities.base64Decode(d.audio), mime.split(';')[0], st.cls + '_' + st.name + '_' + day + 'күн.' + ext);
        audioId = audioFolder_().createFile(blob).getId(); // файл мұғалімнің Drive-ында, жеке (ешкімге ашылмайды)
      }
      const row = [old ? old.id : 'x' + Date.now(), st.id, st.name, st.cls, day, a, clean(d.text, 1500), clean(d.transcript, 3000),
        d.purity == null ? '' : +d.purity, audioId, mime, '', '', new Date()];
      const sh = sheet_('subs');
      if (old) sh.getRange(old._row, 1, 1, row.length).setValues([row]); else sh.appendRow(row);
      CacheService.getScriptCache().remove('rating');
      return { ok: true, a: a };
    }
    case 'rating': {
      const c = CacheService.getScriptCache(), hit = c.get('rating');
      if (hit) return JSON.parse(hit);
      const r = rating_(); c.put('rating', JSON.stringify(r), 60);
      return r;
    }
    case 't_login': {
      const pin = P().getProperty('TEACHER_PIN');
      if (!pin || String(d.pin) !== pin) { Utilities.sleep(800); return { ok: false, error: 'PIN қате.' }; }
      const k = Utilities.getUuid(); CacheService.getScriptCache().put('t_' + k, '1', 6 * 3600);
      return { ok: true, tkey: k };
    }
    case 't_queue': {
      if (!isTeacher_(d.tkey)) return { ok: false, error: 'AUTH' };
      return { ok: true, items: rows_('subs').filter(s => s.ts === '').map(s => ({ id: s.id, name: s.name, cls: s.cls, day: +s.day, a: +s.a || 0, text: s.text, transcript: s.transcript, purity: s.purity, hasAudio: !!s.audioId })) };
    }
    case 't_audio': {
      if (!isTeacher_(d.tkey)) return { ok: false, error: 'AUTH' };
      const s = rows_('subs').find(x => x.id === d.id);
      if (!s || !s.audioId) return { ok: false };
      const f = DriveApp.getFileById(s.audioId);
      return { ok: true, b64: Utilities.base64Encode(f.getBlob().getBytes()), mime: s.mime || 'audio/webm' };
    }
    case 't_grade': {
      if (!isTeacher_(d.tkey)) return { ok: false, error: 'AUTH' };
      const s = rows_('subs').find(x => x.id === d.id);
      if (!s) return { ok: false };
      const max = SPEAK_DAYS.indexOf(+s.day) >= 0 ? [8, 7, 5, 5] : [5, 5];
      const crit = max.map((m, i) => Math.max(0, Math.min(m, +((d.crit || [])[i]) || 0)));
      const sh = sheet_('subs');
      sh.getRange(s._row, SH.subs.indexOf('ts') + 1, 1, 2).setValues([[crit.reduce((a, b) => a + b, 0), crit.join('+')]]);
      CacheService.getScriptCache().remove('rating');
      return { ok: true };
    }
    case 't_team': {
      if (!isTeacher_(d.tkey)) return { ok: false, error: 'AUTH' };
      const cls = clean(d.cls, 4), week = +d.week, score = Math.max(0, Math.min(50, +d.score || 0));
      if (!(week >= 1 && week <= 5)) return { ok: false };
      const old = rows_('team').find(t => t.cls === cls && +t.week === week), sh = sheet_('team');
      if (old) sh.getRange(old._row, 1, 1, 4).setValues([[cls, week, score, new Date()]]); else sh.appendRow([cls, week, score, new Date()]);
      CacheService.getScriptCache().remove('rating');
      return { ok: true };
    }
    case 't_classes': {
      if (!isTeacher_(d.tkey)) return { ok: false, error: 'AUTH' };
      const classes = [...new Set(rows_('students').map(s => s.cls))].sort();
      return { ok: true, classes: classes, team: rows_('team').map(t => ({ cls: t.cls, week: +t.week, score: +t.score })) };
    }
  }
  return { ok: false, error: 'UNKNOWN' };
}

// index.html-дегі computeRating() логикасымен бірдей
function rating_() {
  const open = openDays_(), need = Math.max(1, Math.ceil(open * ACTIVE_SHARE));
  const team = {}; rows_('team').forEach(t => team[t.cls] = (team[t.cls] || 0) + (+t.score || 0));
  const by = {};
  rows_('subs').forEach(s => {
    const o = by[s.sid] || (by[s.sid] = { pts: 0, n: 0, d5: null, d35: null });
    o.pts += (+s.a || 0) + (+s.ts || 0); o.n++;
    if (+s.day === 5 && s.ts !== '') o.d5 = +s.ts;
    if (+s.day === 35 && s.ts !== '') o.d35 = +s.ts;
  });
  const classes = {}, students = [];
  const st = rows_('students');
  st.forEach(s => {
    const o = by[s.id] || { pts: 0, n: 0 }, total = o.pts + (team[s.cls] || 0);
    students.push({ name: s.name, cls: s.cls, league: s.league, total: total });
    const c = classes[s.cls] || (classes[s.cls] = { cls: s.cls, league: s.league, n: 0, sum: 0, active: 0, g5: [], g35: [] });
    c.n++; c.sum += total; if (o.n >= need) c.active++;
    if (o.d5 != null && o.d35 != null) { c.g5.push(o.d5); c.g35.push(o.d35); }
  });
  const avg = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null;
  const list = Object.keys(classes).map(k => {
    const c = classes[k], a5 = avg(c.g5), a35 = avg(c.g35);
    return { cls: c.cls, league: c.league, n: c.n, avg: Math.round(c.sum / c.n), part: Math.round(c.active / c.n * 100),
      ok: c.active / c.n >= WIN_SHARE, growth: a5 != null ? Math.round((a35 - a5) / 25 * 100) : null };
  });
  const res = { ok: true, stats: { students: st.length, subs: Object.keys(by).length, open: open } };
  ['junior', 'senior'].forEach(lg => {
    res[lg] = {
      classes: list.filter(c => c.league === lg).sort((a, b) => (b.ok - a.ok) || (b.avg - a.avg)),
      top: students.filter(s => s.league === lg).sort((a, b) => b.total - a.total).slice(0, 10),
    };
  });
  return res;
}
