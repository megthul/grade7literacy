/**
 * Lakeshore Grade 7 Literacy Support: Google Apps Script back end.
 *
 * One web app link for everyone. The signed-in Google account decides the view:
 *  - the teacher (the account that deployed the script, plus any emails in the
 *    TEACHER_EMAILS script property) gets the full dashboard for every student;
 *  - anyone else gets the student view, and the server only ever sends or accepts
 *    that student's own records.
 * All data lives in one Google Sheet in the teacher's Drive (created by setup()).
 */

var TABS = {
  students: ['id', 'email', 'label', 'json', 'updated'],
  records: ['id', 'sid', 'date', 'lesson', 'strand', 'attempt', 'item', 'target', 'response', 'correct', 'hints', 'error_tag', 'fresh', 'json'],
  oral: ['id', 'sid', 'date', 'lesson', 'correct', 'total', 'note', 'json'],
  obs: ['id', 'sid', 'date', 'text', 'json'],
  ext: ['id', 'sid', 'date', 'measure', 'score', 'accuracy', 'note', 'json'],
  over: ['key', 'json'],
  settings: ['key', 'json']
};

/**
 * Auto-update: the page is loaded fresh from GitHub each time, so new versions reach
 * students without pasting. If GitHub can't be reached, the copy pasted into this
 * project (the Index file) is used instead.
 */
var APP_URL = 'https://raw.githubusercontent.com/megthul/grade7literacy/main/classroom/Index.html';

function doGet() {
  var html = latestPage_();
  var out = html ? HtmlService.createHtmlOutput(html) : HtmlService.createHtmlOutputFromFile('Index');
  return out.setTitle('Lakeshore Grade 7 Literacy Support')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

function latestPage_() {
  try {
    var r = UrlFetchApp.fetch(APP_URL, { muteHttpExceptions: true, followRedirects: true });
    var t = r.getResponseCode() === 200 ? r.getContentText() : '';
    return t.indexOf('Lakeshore Grade 7 Literacy Support') >= 0 && t.indexOf('function bootApp') >= 0 ? t : null;
  } catch (e) { return null; }
}

/** Run once from the editor: authorizes the script and creates the data Sheet. */
function setup() {
  var ss = book_();
  Logger.log('Lakeshore data sheet: ' + ss.getUrl());
  Logger.log(latestPage_() ? 'Auto-update: ON (newest version loads from GitHub).' : 'Auto-update: GitHub not reachable, using the pasted Index file.');
}

function book_() {
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty('SHEET_ID');
  var ss = null;
  if (id) { try { ss = SpreadsheetApp.openById(id); } catch (e) { ss = null; } }
  if (!ss) {
    ss = SpreadsheetApp.create('Lakeshore Grade 7 Literacy data (private: student progress)');
    props.setProperty('SHEET_ID', ss.getId());
  }
  Object.keys(TABS).forEach(function (n) {
    var sh = ss.getSheetByName(n);
    if (!sh) { sh = ss.insertSheet(n); sh.appendRow(TABS[n]); sh.setFrozenRows(1); }
  });
  var first = ss.getSheetByName('Sheet1');
  if (first && ss.getSheets().length > 1) ss.deleteSheet(first);
  return ss;
}

function who_() {
  var email = String(Session.getActiveUser().getEmail() || '').toLowerCase();
  if (!email) throw new Error('SIGN_IN');
  var owner = String(Session.getEffectiveUser().getEmail() || '').toLowerCase();
  var extra = String(PropertiesService.getScriptProperties().getProperty('TEACHER_EMAILS') || '')
    .toLowerCase().split(',').map(function (s) { return s.trim(); }).filter(String);
  return { email: email, teacher: email === owner || extra.indexOf(email) >= 0, sid: sidFor_(email) };
}

function sidFor_(email) {
  var d = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, email);
  return 's' + d.slice(0, 5).map(function (b) { var x = (b + 256) % 256; return (x < 16 ? '0' : '') + x.toString(16); }).join('');
}

function rows_(ss, name) {
  var v = ss.getSheetByName(name).getDataRange().getValues();
  var h = v.shift();
  return v.map(function (r, i) { var o = { _row: i + 2 }; h.forEach(function (k, j) { o[k] = r[j]; }); return o; });
}

function parse_(s) { try { return JSON.parse(s); } catch (e) { return null; } }

/** Stops a typed answer such as "=IMPORTXML(...)" from becoming a Sheet formula. */
function safe_(v) { return (typeof v === 'string' && /^[=+\-@]/.test(v)) ? "'" + v : v; }

function withLock_(fn) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try { return fn(); } finally { lock.releaseLock(); }
}

/** First call from the page: returns the role and only the data this account may see. */
function boot() {
  var u = who_();
  var ss = book_();
  var studs = withLock_(function () {
    var list = rows_(ss, 'students');
    if (!u.teacher && !list.some(function (r) { return r.id === u.sid; })) {
      var st = { id: u.sid, label: u.email.split('@')[0], start: null, place: null, assign: null };
      ss.getSheetByName('students').appendRow([u.sid, u.email, st.label, JSON.stringify(st), new Date()]);
      list.push({ id: u.sid, email: u.email, label: st.label, json: JSON.stringify(st) });
    }
    return list;
  });
  var S = { settings: { x: 4, y: 5, min: 3, oral: 90, offset: 0 }, students: {}, records: [], oral: [], obs: [], ext: [], over: {} };
  var mine = function (r) { return u.teacher || r.sid === u.sid; };
  studs.forEach(function (r) {
    if (!u.teacher && r.id !== u.sid) return;
    var st = parse_(r.json) || {};
    st.id = String(r.id);
    st.label = String(r.label || st.label || r.id);
    if (u.teacher) st.email = String(r.email || '');
    S.students[st.id] = st;
  });
  ['records', 'oral'].forEach(function (n) {
    rows_(ss, n).forEach(function (r) { if (mine(r)) { var o = parse_(r.json); if (o) S[n].push(o); } });
  });
  if (u.teacher) {
    ['obs', 'ext'].forEach(function (n) {
      rows_(ss, n).forEach(function (r) { var o = parse_(r.json); if (o) S[n].push(o); });
    });
  }
  rows_(ss, 'over').forEach(function (r) {
    if (u.teacher || String(r.key).indexOf(u.sid + '|') === 0) { var o = parse_(r.json); if (o) S.over[r.key] = o; }
  });
  var rules = rows_(ss, 'settings').filter(function (r) { return r.key === 'rules'; })[0];
  if (rules) { var o = parse_(rules.json); if (o) Object.keys(o).forEach(function (k) { S.settings[k] = o[k]; }); }
  return {
    role: u.teacher ? 'teacher' : 'student',
    sid: u.teacher ? null : u.sid,
    email: u.email,
    sheetUrl: u.teacher ? ss.getUrl() : null,
    state: JSON.parse(JSON.stringify(S))
  };
}

/** A student's bear style: only short text values, nothing else is kept. */
function look_(l) {
  if (!l || typeof l !== 'object') return null;
  var o = {};
  ['bg', 'head', 'face', 'neck', 'pal', 'title'].forEach(function (k) {
    if (l[k] != null) o[k] = String(l[k]).slice(0, 40);
  });
  return o;
}

/** Saves changes sent by the page. Students can only change their own progress. */
function sync(p) {
  var u = who_();
  var ss = book_();
  return withLock_(function () {
    var sh = ss.getSheetByName('students');
    var studs = rows_(ss, 'students');
    Object.keys(p.students || {}).forEach(function (id) {
      var patch = p.students[id] || {};
      var row = studs.filter(function (r) { return r.id === id; })[0];
      var cur = row ? (parse_(row.json) || {}) : {};
      var next = JSON.parse(JSON.stringify(cur));
      if (!u.teacher) {
        if (id !== u.sid || !row) return;
        if ('run' in patch) next.run = patch.run || null;
        if (patch.place && !cur.place) next.place = patch.place;
        if (patch.start && !cur.start) next.start = patch.start;
        if ('assign' in patch && !patch.assign) next.assign = null;
        if ('look' in patch) next.look = look_(patch.look);
      } else {
        Object.keys(patch).forEach(function (k) { if (k !== 'email' && k !== 'id') next[k] = patch[k]; });
      }
      next.id = id;
      var label = String(next.label || (row && row.label) || id);
      next.label = label;
      if (row) sh.getRange(row._row, 3, 1, 3).setValues([[safe_(label), JSON.stringify(next), new Date()]]);
      else if (u.teacher) { sh.appendRow([id, '', safe_(label), JSON.stringify(next), new Date()]); studs.push({ id: id, _row: sh.getLastRow() }); }
    });

    var ownOnly = function (r) { if (!u.teacher) r.sid = u.sid; return r; };
    append_(ss, 'records', p.records, function (r) {
      r = ownOnly(r);
      return [r.id, r.sid, r.date, r.lesson, r.strand, r.attempt, r.item, r.target, r.response, !!r.correct, r.hints || 0, r.tag || '', !!r.fresh];
    });
    if (u.teacher) {
      append_(ss, 'oral', p.oral, function (r) { return [r.id, r.sid, r.date, r.lesson, r.correct, r.total, r.note || '']; });
      append_(ss, 'obs', p.obs, function (r) { return [r.id, r.sid, r.date, r.text || '']; });
      append_(ss, 'ext', p.ext, function (r) { return [r.id, r.sid, r.date, r.measure || '', r.score || '', r.acc || '', r.note || '']; });
      var osh = ss.getSheetByName('over');
      Object.keys(p.over || {}).forEach(function (key) {
        var rows = rows_(ss, 'over');
        var row = rows.filter(function (r) { return r.key === key; })[0];
        if (p.over[key]) {
          if (row) osh.getRange(row._row, 2).setValue(JSON.stringify(p.over[key]));
          else osh.appendRow([key, JSON.stringify(p.over[key])]);
        } else if (row) osh.deleteRow(row._row);
      });
      if (p.settings) {
        var ssh = ss.getSheetByName('settings');
        var srow = rows_(ss, 'settings').filter(function (r) { return r.key === 'rules'; })[0];
        if (srow) ssh.getRange(srow._row, 2).setValue(JSON.stringify(p.settings));
        else ssh.appendRow(['rules', JSON.stringify(p.settings)]);
      }
    }
    return { ok: true };
  });
}

function append_(ss, name, list, cols) {
  if (!list || !list.length) return;
  var sh = ss.getSheetByName(name);
  var have = {};
  rows_(ss, name).forEach(function (r) { have[r.id] = 1; });
  var out = [];
  list.forEach(function (r) {
    if (!r || !r.id || have[r.id]) return;
    have[r.id] = 1;
    var row = cols(r).map(safe_);
    row.push(JSON.stringify(r));
    out.push(row);
  });
  if (out.length) sh.getRange(sh.getLastRow() + 1, 1, out.length, out[0].length).setValues(out);
}
