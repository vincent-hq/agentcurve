// Apps Script server for the optional AgentCurve dashboard.
// Runs as the visiting user (webapp.executeAs USER_ACCESSING) with the
// spreadsheets.readonly scope only. It never writes to a sheet, never caches,
// never logs work content and keeps one copy ID per user in UserProperties.
var BINDING_KEY = 'agentcurve.sheet';
var PUBLIC_TEMPLATES = __PUBLIC_TEMPLATES__;

function doGet() {
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('AgentCurve')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.DEFAULT);
}

function dashboardConfig() {
  var url = '';
  // The optional Home shortcut must not prevent the board from opening.
  try { url = ScriptApp.getService().getUrl() || ''; } catch (e) {}
  return {bound: !!boundId_(), appUrl: url};
}

function dashboardBind(value) {
  var id = AgentCurveModel.sheetId(value);
  if (!id) return {ok: false, code: 'invalidUrl'};
  if (PUBLIC_TEMPLATES.indexOf(id) >= 0) return {ok: false, code: 'master'};
  var result = read_(id);
  // Only a readable, compatible copy is remembered.
  if (result.ok) PropertiesService.getUserProperties().setProperty(BINDING_KEY, id);
  return result;
}

function dashboardForget() {
  PropertiesService.getUserProperties().deleteProperty(BINDING_KEY);
  return {ok: true};
}

function dashboardSnapshot() {
  var id = boundId_();
  return id ? read_(id) : {ok: false, code: 'unbound'};
}

function dashboardDetail(query) {
  var id = boundId_();
  if (!id) return {ok: false, code: 'unbound'};
  if (!query || query.sheetId !== id) return {ok: false, code: 'unbound'};
  var requestId = query.requestId;
  if (!/^R[0-9]{3,}$/.test(String(requestId))) return {ok: false, code: 'gone'};
  var raw = fetch_(id);
  if (!raw.ok) return raw;
  try {
    return AgentCurveModel.detail(raw.values, String(requestId));
  } catch (e) {
    return failure_(e);
  }
}

function boundId_() {
  return PropertiesService.getUserProperties().getProperty(BINDING_KEY) || '';
}

function read_(id) {
  var raw = fetch_(id);
  if (!raw.ok) return raw;
  try {
    var snapshot = AgentCurveModel.snapshot(raw.values, {title: raw.title, readAt: new Date().toISOString()});
    snapshot.sheetId = id;
    return snapshot;
  } catch (e) {
    return failure_(e);
  }
}

// Reads only the ranges the board needs, as displayed values. Stamps (Requests M:N) are never requested.
function fetch_(id) {
  try {
    var book = Sheets.Spreadsheets.get(id, {fields: 'properties.title,sheets.properties(title,gridProperties.columnCount)'});
    var names = (book.sheets || []).map(function (s) { return s.properties.title; });
    var missing = AgentCurveModel.SHEETS.filter(function (n) { return names.indexOf(n) < 0; });
    if (missing.length) return {ok: false, code: 'schema', why: 'missing:' + missing.join(',')};
    // Copies older than 0.6.0 have no Assigned by column, so ask for it only when the tab is wide enough.
    var wide = (book.sheets || []).some(function (s) {
      var p = s.properties;
      return p.title === 'Requests' && p.gridProperties && p.gridProperties.columnCount > AgentCurveModel.OPENER.index;
    });
    var ranges = AgentCurveModel.SHEETS.map(function (n) { return AgentCurveModel.RANGES[n]; });
    if (wide) ranges.push(AgentCurveModel.OPENER.range);
    var res = Sheets.Spreadsheets.Values.batchGet(id, {ranges: ranges, valueRenderOption: 'FORMATTED_VALUE', majorDimension: 'ROWS'});
    var values = {};
    AgentCurveModel.SHEETS.forEach(function (n, i) { values[n] = (res.valueRanges[i] && res.valueRanges[i].values) || []; });
    if (wide) {
      ((res.valueRanges[AgentCurveModel.SHEETS.length] || {}).values || []).forEach(function (r, i) {
        if (values.Requests[i]) values.Requests[i][AgentCurveModel.OPENER.index] = r[0];
      });
    }
    return {ok: true, title: book.properties && book.properties.title, values: values};
  } catch (e) {
    return failure_(e);
  }
}

// Error codes only. Google's message text is matched, never returned.
function failure_(e) {
  if (e && e.code === 'schema') return {ok: false, code: 'schema', why: String(e.reason || '').slice(0, 80)};
  var msg = String((e && e.message) || '');
  if (/permission|forbidden|403|insufficient/i.test(msg)) return {ok: false, code: 'denied'};
  if (/not found|404|requested entity/i.test(msg)) return {ok: false, code: 'notfound'};
  return {ok: false, code: 'unknown'};
}
