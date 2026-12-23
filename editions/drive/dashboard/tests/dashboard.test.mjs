// Run from editions/drive: node --test dashboard/tests
import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {outputs} from '../build.mjs';

const require = createRequire(import.meta.url);
const Model = require('../src/model.js');
const Demo = require('../src/demo-data.js');
const Text = require('../src/i18n.js');
const release = JSON.parse(readFileSync(new URL('../../release.json', import.meta.url), 'utf8'));
const sheet = (lang = 'zh-TW', scenario = 'normal') => Demo.sheets(lang, scenario).values;

test('snapshot leaves out every result, reason and report', () => {
  for (const lang of ['zh-TW', 'en']) {
    const raw = sheet(lang), snap = JSON.stringify(Model.snapshot(raw));
    const hidden = [];
    raw.Requests.slice(1).forEach(r => hidden.push(r[3], r[4], r[8]));
    raw.Jobs.slice(1).forEach(r => hidden.push(r[6], r[7], r[8]));
    raw.Fixes.slice(1).forEach(r => hidden.push(r[3], r[5], r[6], r[7]));
    for (const value of hidden.filter(v => v && v.length > 4 && v !== 'None')) {
      assert.ok(!snap.includes(JSON.stringify(value).slice(1, -1)), `${lang} snapshot leaked ${value}`);
    }
  }
});

test('incompatible or wrong sheets are refused, never read as empty', () => {
  assert.throws(() => Model.snapshot(sheet('zh-TW', 'schema')), e => e.code === 'schema' && /schema_version:2/.test(e.reason));
  const raw = sheet();
  const noJobs = {...raw};
  delete noJobs.Jobs;
  assert.throws(() => Model.snapshot(noJobs), e => e.code === 'schema');
  const renamed = {...raw, Jobs: [raw.Jobs[0].map((h, i) => i === 3 ? 'Agent' : h), ...raw.Jobs.slice(1)]};
  assert.throws(() => Model.snapshot(renamed), e => e.code === 'schema');
  const other = {...raw, Settings: raw.Settings.map(r => r[0] === 'product' ? ['product', 'Other'] : r)};
  assert.throws(() => Model.snapshot(other), e => e.code === 'schema');
  const noCheck = {...raw, Settings: raw.Settings.filter(r => r[0] !== 'row_mismatches')};
  assert.throws(() => Model.snapshot(noCheck), e => e.code === 'schema');
});

test('priority order: fixes, blocks, collection, then ready steps', () => {
  const v = Model.derive(Model.snapshot(sheet()));
  assert.deepEqual(v.items.map(i => [i.kind, i.reason, i.jobId || i.requestId]), [
    ['invalid', 'badDelivery', 'R005-1'],
    ['blocked', 'parallelBlocked', 'R003-2'],
    ['collect', 'returned', 'R004'],
    ['ready', 'ready', 'R002-3'],
    ['ready', 'ready', 'R003-3']
  ]);
  assert.equal(v.next.agent, 'PM-01');
  assert.ok(v.items.filter(i => i.copy).every(i => ['collect', 'ready', 'blocked'].includes(i.kind)));
  assert.ok(!v.items.some(i => i.kind === 'invalid' && i.copy), 'no copy button for invalid items');
});

test('a partly blocked parallel request keeps its other steps ready', () => {
  const v = Model.derive(Model.snapshot(sheet()));
  const r3 = v.open.find(f => f.id === 'R003');
  assert.equal(r3.mode, 'Parallel');
  assert.equal(r3.ranks.length, 1);
  assert.deepEqual(r3.jobs.map(j => j.state), ['Returned', 'Blocked', 'Ready']);
  assert.ok(v.items.some(i => i.jobId === 'R003-3' && i.kind === 'ready'));
  const r2 = v.open.find(f => f.id === 'R002');
  assert.equal(r2.ranks.length, 4);
  assert.equal(r2.jobs[1].fixed, 2, 'R002-2 counts Fixes attempt 2');
});

test('any mode other than Parallel runs as Sequence, like the sheet', () => {
  const raw = sheet();
  const row = raw.Requests.find(r => r[0] === 'R003');
  for (const [mode, want] of [['Single', 'Sequence'], ['', 'Sequence'], ['parallel', 'Parallel']]) {
    row[5] = mode;
    const r3 = Model.derive(Model.snapshot(raw)).open.find(f => f.id === 'R003');
    assert.equal(r3.mode, want);
    assert.equal(r3.ranks.length, want === 'Parallel' ? 1 : r3.jobs.length);
  }
});

test('row mismatch holds every ready step and names no next person', () => {
  const v = Model.derive(Model.snapshot(sheet('en', 'held')));
  assert.equal(v.items[0].kind, 'rowcheck');
  assert.equal(v.items[0].count, 2);
  assert.ok(!v.items.some(i => i.kind === 'ready'));
  assert.equal(v.next, null);
  assert.ok(v.team.every(m => m.ready === 0));
});

test('empty sheet has empty lists and unconnected members', () => {
  const v = Model.derive(Model.snapshot(sheet('zh-TW', 'empty')));
  assert.equal(v.items.length, 0);
  assert.equal(v.open.length + v.closed.length, 0);
  assert.ok(v.team.length === 4 && v.team.every(m => !m.connected && m.time === null));
});

test('team shows unknown time when a check has none', () => {
  const v = Model.derive(Model.snapshot(sheet()));
  const muse = v.team.find(m => m.id === 'Muse-03');
  assert.equal(muse.time, null);
  assert.equal(v.team[0].time, '2026-12-19 09:42');
  assert.ok(v.team[0].lead);
});

test('detail reads the counted version and hides undelivered steps', () => {
  const raw = sheet();
  const d = Model.detail(raw, 'R002');
  const fixed = d.jobs.find(j => j.id === 'R002-2');
  assert.equal(fixed.output, raw.Fixes[1][5]);
  assert.equal(fixed.attempt, '2');
  assert.equal(fixed.reason, raw.Fixes[1][3]);
  assert.equal(d.jobs.find(j => j.id === 'R002-3').output, undefined);
  assert.equal(d.report, '', 'no lead report before Done or Stopped');
  const done = Model.detail(raw, 'R001');
  assert.match(done.report, /docs\.example\.com/);
  assert.deepEqual(Model.detail(raw, 'R999'), {ok: false, code: 'gone'});
  // A Fixes pointer that no longer matches the job is never shown as its result.
  const moved = {...raw, Fixes: [raw.Fixes[0], ['R009-9', ...raw.Fixes[1].slice(1)]]};
  assert.equal(Model.detail(moved, 'R002').jobs[1].output, undefined);
});

test('only plain https links without credentials are linked', () => {
  const found = Model.links('see https://docs.example.com/a?b=1。 and javascript:alert(1) http://x.example https://u:p@evil.example/x https://ok.example/p),');
  assert.deepEqual(found, [{href: 'https://docs.example.com/a?b=1', host: 'docs.example.com'}, {href: 'https://ok.example/p', host: 'ok.example'}]);
  assert.deepEqual(Model.links('<img src=x onerror=alert(1)>'), []);
});

test('sheet IDs come only from Google Sheets URLs or bare IDs', () => {
  assert.equal(Model.sheetId('https://docs.google.com/spreadsheets/d/1AbcdefghijklmnopqrstuvwxYZ_-/edit#gid=0'), '1AbcdefghijklmnopqrstuvwxYZ_-');
  assert.equal(Model.sheetId('1AbcdefghijklmnopqrstuvwxYZ'), '1AbcdefghijklmnopqrstuvwxYZ');
  assert.equal(Model.sheetId('https://evil.example/spreadsheets/d/1Abcdefghijklmnopqrstuvwx'), '');
  assert.equal(Model.sheetId('javascript:alert(1)'), '');
});

test('both languages define the same text keys', () => {
  const keys = o => Object.entries(o).flatMap(([k, v]) => typeof v === 'object' && !Array.isArray(v) ? keys(v).map(x => k + '.' + x) : [k]);
  assert.deepEqual(keys(Text.pick('en')).sort(), keys(Text.pick('zh-TW')).sort());
  for (const lang of ['en', 'zh-TW']) {
    const T = Text.pick(lang);
    for (const r of Object.values(T.reasons)) assert.equal(r.length, 2);
  }
});

// Apps Script simulation: two accounts, revoked access, wrong and public sheets.
function appsScript(files) {
  const store = {}, calls = [];
  let user = 'a';
  const ctx = {
    console: undefined,
    PropertiesService: {getUserProperties: () => ({
      getProperty: k => (store[user] || {})[k] || null,
      setProperty: (k, v) => { (store[user] = store[user] || {})[k] = v; },
      deleteProperty: k => { delete (store[user] || {})[k]; }
    })},
    ScriptApp: {getService: () => ({getUrl: () => 'https://script.google.com/macros/s/TEST/exec'})},
    HtmlService: {},
    Sheets: {Spreadsheets: {
      get: (id) => {
        calls.push([user, 'get', id]);
        const f = files[id];
        if (!f) throw new Error('Requested entity was not found.');
        if (!f.readers.includes(user)) throw new Error('The caller does not have permission');
        return {properties: {title: f.title}, sheets: Object.keys(f.values).map(t => ({properties: {title: t, gridProperties: {columnCount: f.values[t][0].length}}}))};
      },
      Values: {batchGet: (id, opts) => {
        calls.push([user, 'batchGet', id, opts.valueRenderOption, opts.ranges.join()]);
        const f = files[id];
        if (!f.readers.includes(user)) throw new Error('The caller does not have permission');
        return {valueRanges: opts.ranges.map(r => {
          const [name, area] = r.split('!'), [from, to] = area.split(':').map(c => c.charCodeAt(0) - 64);
          if (to > f.values[name][0].length) throw new Error('Range exceeds grid limits');
          return {values: f.values[name].map(row => row.slice(from - 1, to))};
        })};
      }}
    }}
  };
  vm.createContext(ctx);
  vm.runInContext(outputs['apps-script/Code.gs'], ctx);
  return {ctx, calls, as: u => { user = u; }};
}
const ID_A = 'A'.repeat(30), ID_B = 'B'.repeat(30), ID_BAD = 'C'.repeat(30);

test('each account binds and reads only its own copy', () => {
  const zh = Demo.sheets('zh-TW'), en = Demo.sheets('en');
  const gs = appsScript({
    [ID_A]: {title: zh.title, values: zh.values, readers: ['a']},
    [ID_B]: {title: en.title, values: en.values, readers: ['b']},
    [ID_BAD]: {title: 'x', values: Demo.sheets('zh-TW', 'schema').values, readers: ['a']}
  });
  const {ctx} = gs;
  gs.as('a');
  assert.equal(ctx.dashboardSnapshot().code, 'unbound');
  assert.equal(ctx.dashboardBind('https://docs.google.com/spreadsheets/d/' + ID_B + '/edit').code, 'denied');
  assert.equal(ctx.dashboardSnapshot().code, 'unbound', 'a refused copy is not remembered');
  assert.equal(ctx.dashboardBind(ID_BAD).code, 'schema');
  assert.equal(ctx.dashboardSnapshot().code, 'unbound');
  assert.equal(ctx.dashboardBind(release.templates['zh-TW']).code, 'master');
  assert.equal(ctx.dashboardBind('not a url').code, 'invalidUrl');
  const a = ctx.dashboardBind(ID_A);
  assert.ok(a.ok && a.locale === 'zh-TW');
  gs.as('b');
  assert.equal(ctx.dashboardSnapshot().code, 'unbound', 'account b never sees account a binding');
  assert.equal(ctx.dashboardBind(ID_B).locale, 'en');
  assert.equal(ctx.dashboardDetail({requestId: 'R001', sheetId: ID_A}).code, 'unbound');
  gs.as('a');
  assert.equal(ctx.dashboardSnapshot().title, zh.title);
  assert.equal(ctx.dashboardDetail({requestId: 'R002', sheetId: ID_A}).ok, true);
  assert.equal(ctx.dashboardDetail({requestId: 'R002"); x', sheetId: ID_A}).code, 'gone');
  assert.ok(gs.calls.filter(c => c[1] === 'batchGet').every(c => c[3] === 'FORMATTED_VALUE'));
  assert.ok(gs.calls.every(c => c[2] === ID_A ? c[0] === 'a' : true));
});

test('revoked access and deleted copies read as failures, not empty queues', () => {
  const zh = Demo.sheets('zh-TW');
  const files = {[ID_A]: {title: zh.title, values: zh.values, readers: ['a']}};
  const gs = appsScript(files);
  gs.as('a');
  assert.ok(gs.ctx.dashboardBind(ID_A).ok);
  files[ID_A].readers = [];
  assert.deepEqual(JSON.parse(JSON.stringify(gs.ctx.dashboardSnapshot())), {ok: false, code: 'denied'});
  assert.equal(gs.ctx.dashboardDetail({requestId: 'R001', sheetId: ID_A}).code, 'denied');
  delete files[ID_A];
  assert.equal(gs.ctx.dashboardSnapshot().code, 'notfound');
  gs.ctx.dashboardForget();
  assert.equal(gs.ctx.dashboardSnapshot().code, 'unbound');
});

test('server and pages use no write, cache, log, network or HTML injection APIs', () => {
  const code = outputs['apps-script/Code.gs'];
  for (const banned of ['setValue', 'setValues', 'appendRow', 'insertRow', 'deleteRow', '.clear(', 'batchUpdate', 'Values.update',
    'Values.append', 'UrlFetchApp', 'CacheService', 'Logger', 'console.', 'SpreadsheetApp', 'DriveApp', 'MailApp', 'GmailApp',
    'getScriptProperties', 'getDocumentProperties', 'LockService', 'ScriptApp.newTrigger']) {
    assert.ok(!code.includes(banned), 'Code.gs uses ' + banned);
  }
  for (const id of Object.values(release.templates)) assert.ok(code.includes(id));
  for (const name of ['apps-script/Index.html', 'demo/index.html']) {
    const html = outputs[name];
    for (const banned of ['innerHTML', 'outerHTML', 'insertAdjacentHTML', 'document.write', 'eval(', 'new Function', 'fetch(',
      'XMLHttpRequest', 'localStorage', 'sessionStorage', 'sendBeacon', '<link', 'src="http', '@import', 'url(http']) {
      assert.ok(!html.includes(banned), name + ' uses ' + banned);
    }
  }
  assert.ok(!outputs['demo/index.html'].includes('google.script.run'));
});

test('manifest asks for read-only Sheets access as the visiting user', () => {
  const m = JSON.parse(outputs['apps-script/appsscript.json']);
  assert.deepEqual(m.oauthScopes, ['https://www.googleapis.com/auth/spreadsheets.readonly']);
  assert.deepEqual(m.webapp, {executeAs: 'USER_ACCESSING', access: 'MYSELF'});
  assert.equal(m.exceptionLogging, 'NONE');
});

test('committed build matches src', () => {
  for (const [name, content] of Object.entries(outputs)) {
    assert.equal(readFileSync(new URL('../' + name, import.meta.url), 'utf8'), content, name + ' is stale');
  }
});

test('refresh closes old details, ignores late replies and clears data on access loss', async () => {
  const events = {};
  function element() {
    return {style: {setProperty() {}}, appendChild() {}, focus() {},
      setAttribute(k, v) { if (k === 'id') this.id = v; },
      addEventListener(k, fn) { if (this.id) events[this.id + ':' + k] = fn; }};
  }
  const document = {createElement: element, createElementNS: element, createTextNode: element,
    documentElement: {setAttribute() {}}, getElementById: () => null};
  const ctx = {AgentCurveModel: Model, AgentCurveText: Text, document, window: {scrollTo() {}}, setTimeout};
  vm.runInNewContext(readFileSync(new URL('../src/ui.js', import.meta.url), 'utf8'), ctx);
  let response = {...Model.snapshot(sheet()), sheetId: ID_A}, finish;
  const ui = ctx.AgentCurveUI.start(element(), {
    snapshot: async () => response,
    detail: (id, copy) => {
      assert.equal(id, 'R001');
      assert.equal(copy, ID_A);
      return new Promise(resolve => { finish = resolve; });
    }
  });
  await new Promise(resolve => setImmediate(resolve));
  events['d-R001:click']();
  assert.equal(ui.state.openDetail.R001, true);
  response = {...Model.snapshot(sheet('en')), sheetId: ID_B};
  await ui.refresh();
  assert.equal(ui.state.openDetail.R001, undefined);
  finish({ok: true, report: 'old sheet'});
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(ui.state.details.R001, undefined);
  response = {ok: false, code: 'network'};
  await ui.refresh();
  assert.equal(ui.state.snap.sheetId, ID_B);
  response = {ok: false, code: 'denied'};
  await ui.refresh();
  assert.equal(ui.state.snap, null);
  assert.equal(ui.state.view, null);
  assert.equal(ui.state.error.code, 'denied');
});

test('management uses the current lead without changing previous job owners', () => {
  const legacy = Model.derive(Model.snapshot(sheet()));
  assert.equal(legacy.lead.id, 'PM-01');
  const raw = sheet();
  raw.Requests.slice(1).forEach(r => { r[14] = ''; });
  raw.Settings.push(['current_lead', 'Muse-03'], ['member:Dots-02', 'Paused|20']);
  const view = Model.derive(Model.snapshot(raw));
  assert.equal(view.lead.id, 'Muse-03');
  assert.deepEqual(view.team.filter(m => m.lead).map(m => m.id), ['Muse-03']);
  assert.equal(view.team.find(m => m.id === 'Dots-02').membership, 'Paused');
  assert.ok(view.items.some(item => item.kind === 'collect' && item.agent === 'Muse-03'));
  raw.Settings[raw.Settings.length-2][1] = 'Unknown';
  assert.throws(() => Model.snapshot(raw), e => e.code === 'schema');
  raw.Settings[raw.Settings.length-2][1] = '';
  assert.throws(() => Model.snapshot(raw), e => e.code === 'schema');
  raw.Settings[raw.Settings.length-2][1] = 'Muse-03';
  raw.Settings.push(['current_lead', 'Dots-02']);
  assert.throws(() => Model.snapshot(raw), e => e.code === 'schema');
});

// Copies made before 0.6.0 stop at Requests N.
const older = raw => ({...raw, Requests: raw.Requests.map(r => r.slice(0, 14))});

test('the member who opened a request collects it, the lead when that member cannot', () => {
  const raw = sheet(), row = raw.Requests.find(r => r[0] === 'R004');
  const collect = values => {
    const view = Model.derive(Model.snapshot(values));
    const item = view.items.find(i => i.kind === 'collect' && i.requestId === 'R004');
    const flow = view.open.find(f => f.id === 'R004');
    assert.equal(flow.collector, item.agent);
    return [flow.assignedBy, item.agent];
  };
  row[14] = 'Muse-03';
  assert.deepEqual(collect(raw), ['Muse-03', 'Muse-03']);
  assert.equal(Model.detail(raw, 'R004').assignedBy, 'Muse-03');
  const member = state => ({...raw, Settings: [...raw.Settings, ['member:Muse-03', state]]});
  assert.deepEqual(collect(member('Paused|9')), ['Muse-03', 'Muse-03']);
  assert.deepEqual(collect(member('Removed|9')), ['Muse-03', 'PM-01']);
  row[14] = 'Grok-04';
  assert.deepEqual(collect(raw), ['Grok-04', 'PM-01'], 'a disconnected member cannot collect');
  row[14] = '';
  assert.deepEqual(collect(raw), ['PM-01', 'PM-01'], 'blank means the lead');
  row[14] = 'Muse-03';
  assert.deepEqual(collect(older(raw)), ['PM-01', 'PM-01'], 'older copies have no such column');
});

test('the server reads Assigned by only when the tab has that column', () => {
  for (const [values, want] of [[sheet(), 'Dots-02'], [older(sheet()), '']]) {
    const {ctx, calls} = appsScript({[ID_A]: {title: 'x', values, readers: ['a']}});
    const snap = ctx.dashboardBind(ID_A);
    assert.equal(snap.ok, true);
    assert.equal(snap.requests.find(r => r.id === 'R002').assignedBy, want);
    assert.equal(calls.find(c => c[1] === 'batchGet')[4].includes('Requests!O1:O'), want !== '');
  }
});

test('schedule warnings use the automatic heartbeat, not a later manual check', () => {
  function warning(last, minutes = '10', status = 'OK', pickup = 'Scheduled') {
    const raw = sheet();
    raw.Team[1][2] = pickup;
    raw.Team[1][3] = last.includes('Idle') ? last :
      ['2026-12-20T01:20:00Z', minutes, last, status, 'Idle'].join(' | ');
    const row = Model.derive(Model.snapshot(raw, {readAt: '2026-12-20T01:20:00Z'})).team[0];
    assert.equal(row.lastCheck, 'Idle');
    return row.warning;
  }
  assert.equal(warning('2026-12-20T01:00:00Z'), '');
  assert.equal(warning('2026-12-20T00:59:59Z'), 'overdue');
  assert.equal(warning('2026-12-20T00:59:59Z', '60'), '');
  assert.equal(warning('2026-12-20T00:59:59Z', '10', 'Unknown'), 'overdue');
  assert.equal(warning('2026-12-20T01:10:00Z', '10', 'Unknown'), '');
  assert.equal(warning('2026-12-20T01:21:00Z'), '');
  assert.equal(warning('2026-12-20 01:20 Idle'), '');
  assert.equal(warning('-', '-'), '');
  assert.equal(warning('-', '-', 'Unknown', 'Manual'), '');
});
