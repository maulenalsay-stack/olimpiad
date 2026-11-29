// Олимпиада KZ: сайттағы өтінімдерді Google кестеге жазып, поштаға хабарлама жібереді.
// Кесте: «Олимпиада KZ — өтінімдер» (mnurkatuly@gmail.com Drive-ында).
const SHEET_ID = '1Cphc16MB9jlp_nlEr9f_hMVce7HqvEFaPTmh4X2HomI';
const NOTIFY = 'mnurkatuly@gmail.com';

function clean(v, max) {
  let s = String(v || '').replace(/[\r\n\t]+/g, ' ').trim().slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s; // кестеде формула ретінде орындалмасын
  return s;
}

function doPost(e) {
  try {
    const d = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    const name = clean(d.name, 120);
    const region = clean(d.region, 60);
    const phone = String(d.phone || '').replace(/[^0-9+]/g, '').slice(0, 16);
    const plan = clean(d.plan, 40);
    if (name.length < 2 || phone.length < 10) return out({ ok: false, error: 'BAD_INPUT' });
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      SpreadsheetApp.openById(SHEET_ID).getSheets()[0].appendRow([new Date(), name, region, "'" + phone, plan]);
    } finally { lock.releaseLock(); }
    MailApp.sendEmail(NOTIFY, 'Олимпиада KZ: жаңа өтінім – ' + name,
      'Мұғалімнің аты-жөні: ' + name + '\nРегион: ' + region + '\nТелефон: ' + phone + '\nТариф: ' + plan +
      '\n\nWhatsApp: https://wa.me/' + phone.replace(/\D/g, '') +
      '\nКесте: https://docs.google.com/spreadsheets/d/' + SHEET_ID);
    return out({ ok: true });
  } catch (err) {
    return out({ ok: false, error: String(err) });
  }
}

// Сілтеменің жұмыс істеп тұрғанын браузерден тексеруге
function doGet() { return out({ ok: true, service: 'olimpiada-kz-leads' }); }

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
