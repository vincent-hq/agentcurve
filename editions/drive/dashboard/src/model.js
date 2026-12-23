// AgentCurve Drive dashboard model. Shared by the Apps Script server, the
// browser UI and the Node tests. Plain ES2017, no modules, no DOM.
var AgentCurveModel = (function () {
  'use strict';

  var SCHEMA = '3';
  // Only these columns are used. Setup text (Team E) and stamps (M:N) are ignored.
  // Requests O (Assigned by) exists from 0.6.0 on and is read only when present.
  var HEADERS = {
    Team: ['Agent ID', 'Platform', 'Pickup', 'Last check'],
    Requests: ['Request ID', 'Progress', 'Original request', 'Source and version', 'Constraints', 'Mode',
      'Dispatch', 'Reply ID', 'Lead report', 'Plan', 'Handoff', 'Job count'],
    Jobs: ['Job ID', 'Request ID', 'Inbox', 'Agent ID', 'Assignment', 'Reply ID', 'Output or link',
      'Rationale', 'Open questions', 'Report', 'Reply check', 'Counted'],
    Fixes: ['Job ID', 'Attempt', 'Agent ID', 'Reason', 'Reply ID', 'Output or link', 'Rationale',
      'Open questions', 'Status', 'Record check', 'Key'],
    Settings: ['Key', 'Value']
  };
  var RANGES = {Team: 'Team!A1:D', Requests: 'Requests!A1:L', Jobs: 'Jobs!A1:L', Fixes: 'Fixes!A1:K', Settings: 'Settings!A1:B'};
  var OPENER = {header: 'Assigned by', index: 14, range: 'Requests!O1:O'};
  var SHEETS = ['Team', 'Requests', 'Jobs', 'Fixes', 'Settings'];
  var PROGRESS = ['Empty', 'Draft', 'Invalid', 'Active', 'Blocked', 'Returned', 'Done', 'Stopped'];
  var JOB_STATES = ['Ready', 'Waiting', 'Returned', 'Blocked', 'Invalid'];

  function SchemaError(reason) {
    this.code = 'schema';
    this.reason = reason;
  }

  function text(v) {
    return v === null || v === undefined ? '' : String(v).trim();
  }
  function cell(row, i) {
    return text(row && row[i]);
  }
  function rowsOf(raw, name) {
    var rows = raw[name];
    if (!Array.isArray(rows) || !rows.length) throw new SchemaError('missing:' + name);
    var want = HEADERS[name];
    for (var i = 0; i < want.length; i++) {
      if (cell(rows[0], i) !== want[i]) throw new SchemaError('header:' + name + ':' + want[i]);
    }
    return rows.slice(1);
  }
  // Who opened a request. Blank, or no such column in older copies, means the lead.
  function openerOf(raw, row) {
    return cell(raw.Requests[0], OPENER.index) === OPENER.header ? cell(row, OPENER.index) : '';
  }
  function settingsOf(raw) {
    var out = {}, leadKeys = 0;
    rowsOf(raw, 'Settings').forEach(function (r) {
      var key = cell(r, 0);
      if (!key) return;
      if (key === 'current_lead') leadKeys++;
      out[key] = cell(r, 1);
    });
    if (leadKeys > 1) throw new SchemaError('current_lead');
    if (out.product !== 'AgentCurve' || out.edition !== 'drive') throw new SchemaError('product');
    if (out.schema_version !== SCHEMA) throw new SchemaError('schema_version:' + (out.schema_version || 'none'));
    if (!/^[0-9]+$/.test(out.row_mismatches || '')) throw new SchemaError('row_mismatches');
    return out;
  }

  // Snapshot: everything the lists need, nothing the owner has not opened.
  // Outputs, rationale, open questions, sources, constraints, lead reports and
  // correction reasons are left out here and only returned by detail().
  // Like the sheet, any mode other than Parallel runs as Sequence.
  function modeOf(value) { return text(value).toLowerCase() === 'parallel' ? 'Parallel' : 'Sequence'; }
  function snapshot(raw, meta) {
    var settings = settingsOf(raw);
    var hasLead = Object.prototype.hasOwnProperty.call(settings, 'current_lead');
    var team = rowsOf(raw, 'Team').filter(function (r) { return cell(r, 0); }).map(function (r) {
      var state = settings['member:' + cell(r, 0)] || 'Active';
      return {membership: state.split('|')[0], id: cell(r, 0), platform: cell(r, 1), pickup: cell(r, 2), lastCheck: cell(r, 3)};
    });
    if (hasLead && (!settings.current_lead || team.filter(function (m) { return m.id === settings.current_lead; }).length !== 1)) {
      throw new SchemaError('current_lead');
    }
    var requests = rowsOf(raw, 'Requests').filter(function (r) { return cell(r, 0); }).map(function (r) {
      return {id: cell(r, 0), progress: cell(r, 1), request: cell(r, 2), mode: modeOf(cell(r, 5)),
        dispatch: cell(r, 6), plan: cell(r, 9), jobCount: cell(r, 11), assignedBy: openerOf(raw, r), reported: !!(cell(r, 7) || cell(r, 8))};
    });
    var jobs = rowsOf(raw, 'Jobs').filter(function (r) { return cell(r, 0); }).map(function (r) {
      return {id: cell(r, 0), requestId: cell(r, 1), state: cell(r, 2), agent: cell(r, 3), assignment: cell(r, 4),
        delivered: cell(r, 9) !== '', report: cell(r, 9), counted: cell(r, 11)};
    });
    var fixes = rowsOf(raw, 'Fixes').filter(function (r) { return cell(r, 0); }).map(function (r) {
      return {jobId: cell(r, 0), attempt: cell(r, 1), agent: cell(r, 2), status: cell(r, 8), check: cell(r, 9)};
    });
    meta = meta || {};
    return {
      ok: true,
      readAt: meta.readAt || new Date().toISOString(),
      title: text(meta.title),
      locale: settings.locale === 'en' ? 'en' : 'zh-TW',
      version: settings.version || '',
      rowMismatches: Number(settings.row_mismatches),
      leadId: hasLead ? settings.current_lead : (team[0] && team[0].id), team: team, requests: requests, jobs: jobs, fixes: fixes
    };
  }

  // Full text for one request, from the version each job counts (Jobs L).
  function detail(raw, requestId) {
    settingsOf(raw);
    var req = null;
    rowsOf(raw, 'Requests').forEach(function (r) { if (cell(r, 0) === requestId) req = r; });
    if (!req) return {ok: false, code: 'gone'};
    var fixRows = rowsOf(raw, 'Fixes');
    var jobs = rowsOf(raw, 'Jobs').filter(function (r) { return cell(r, 0) && cell(r, 1) === requestId; }).map(function (r) {
      var counted = cell(r, 11), source = null, m = /^Fixes row ([0-9]+)$/.exec(counted);
      if (counted === 'Jobs') source = {output: cell(r, 6), rationale: cell(r, 7), questions: cell(r, 8)};
      else if (m) {
        var f = fixRows[Number(m[1]) - 2];
        if (f && cell(f, 0) === cell(r, 0)) {
          source = {output: cell(f, 5), rationale: cell(f, 6), questions: cell(f, 7), attempt: cell(f, 1), reason: cell(f, 3)};
        }
      }
      var job = {id: cell(r, 0), agent: cell(r, 3), state: cell(r, 2), assignment: cell(r, 4), counted: counted};
      // Only Returned or Blocked steps have a counted result worth showing.
      if (source && (job.state === 'Returned' || job.state === 'Blocked')) {
        job.output = source.output;
        job.rationale = source.rationale;
        job.questions = source.questions;
        if (source.attempt) { job.attempt = source.attempt; job.reason = source.reason; }
      }
      return job;
    });
    return {
      ok: true, id: requestId, assignedBy: openerOf(raw, req), progress: cell(req, 1), request: cell(req, 2), source: cell(req, 3),
      constraints: cell(req, 4), mode: modeOf(cell(req, 5)),
      report: ['Done', 'Stopped'].indexOf(cell(req, 1)) >= 0 ? cell(req, 8) : '',
      jobs: jobs
    };
  }

  // Safe links: https only, no credentials, shown with their host.
  function links(value) {
    var found = [], seen = {};
    (text(value).match(/https:\/\/[^\s<>"'`]+/g) || []).forEach(function (raw) {
      var url = raw.replace(/[),.;:!?，。；：！？）」』]+$/, '');
      var m = /^https:\/\/([A-Za-z0-9.-]+)(:[0-9]+)?(\/[^\s]*)?$/.exec(url);
      if (!m || url.indexOf('@') >= 0 || seen[url]) return;
      seen[url] = true;
      found.push({href: url, host: m[1].toLowerCase()});
    });
    return found;
  }

  var ORDER = {rowcheck: 0, invalid: 1, blocked: 2, collect: 3, ready: 4};
  function connected(member) {
    return !!member && (member.pickup === 'Manual' || member.pickup === 'Scheduled');
  }
  function attemptLabel(fixes, job) {
    var n = fixes.filter(function (f) { return f.jobId === job.id; }).length;
    return n ? n + 1 : 0;
  }
  var STAMP = /^\s*[0-9]{4}[-/.][0-9]{1,2}[-/.][0-9]{1,2}[ T]+[0-9]{1,2}:[0-9]{2}(:[0-9]{2})?\s*/;
  function stamp(value) {
    var m = /([0-9]{4})[-/.]([0-9]{1,2})[-/.]([0-9]{1,2})[ T]+([0-9]{1,2}):([0-9]{2})/.exec(text(value));
    if (!m) return null;
    var pad = function (s) { return ('0' + s).slice(-2); };
    return m[1] + '-' + pad(m[2]) + '-' + pad(m[3]) + ' ' + pad(m[4]) + ':' + m[5];
  }

  // A manual check can update the report without moving the automatic heartbeat.
  // Warn only when a complete heartbeat proves the check is overdue; say nothing otherwise.
  function checkReport(m, readAt) {
    var parts = m.lastCheck.split(/ *[|] */);
    var structured = parts.length >= 5 && /^(OK|Unknown)$/.test(parts[3]);
    var result = {warning: '', text: structured ? parts.slice(4).join(' | ') : m.lastCheck.replace(STAMP, '').trim()};
    if (m.pickup !== 'Scheduled' || !structured || !/^[1-9][0-9]*$/.test(parts[1])) return result;
    var now = Date.parse(readAt), last = Date.parse(parts[2]);
    if (!isFinite(now) || !isFinite(last) || last > now ||
        new Date(last).toISOString().replace('.000Z', 'Z') !== parts[2]) return result;
    if (now - last > Number(parts[1]) * 120000) result.warning = 'overdue';
    return result;
  }

  // Everything the screen shows, derived from one snapshot.
  function derive(snap) {
    var members = {}, lead = snap.team[0] || null;
    snap.team.forEach(function (m) { members[m.id] = m; });
    if (snap.leadId) lead = members[snap.leadId];
    // The opener collects its own request. The lead steps in when it cannot.
    function collector(r) {
      var m = members[r.assignedBy];
      return m && connected(m) && m.membership !== 'Removed' ? m : lead;
    }
    var jobsBy = {};
    snap.jobs.forEach(function (j) { (jobsBy[j.requestId] = jobsBy[j.requestId] || []).push(j); });
    var held = snap.rowMismatches > 0;
    var items = [];
    if (held) items.push({kind: 'rowcheck', reason: 'rowcheck', count: snap.rowMismatches});
    snap.requests.forEach(function (r) {
      var jobs = jobsBy[r.id] || [];
      var base = {requestId: r.id, request: r.request}, owner = collector(r);
      if (r.progress === 'Invalid') {
        var bad = jobs.filter(function (j) { return j.state === 'Invalid'; });
        bad.forEach(function (j) {
          var reason = 'invalidJob', member = members[j.agent];
          if (j.counted === 'Conflict') reason = 'fixConflict';
          else if (attemptLabel(snap.fixes, j)) reason = 'fixRejected';
          else if (!member || !connected(member)) reason = 'notConnected';
          else if (j.delivered) reason = 'badDelivery';
          items.push(Object.assign({kind: 'invalid', reason: reason, jobId: j.id, agent: j.agent,
            assignment: j.assignment, attempt: attemptLabel(snap.fixes, j) || 2}, base));
        });
        if (!bad.length) items.push(Object.assign({kind: 'invalid', reason: r.plan === 'Invalid' ? 'badPlan' : 'badReport',
          agent: owner && owner.id}, base));
      } else if (r.progress === 'Blocked' || r.progress === 'Returned') {
        var stuck = jobs.filter(function (j) { return j.state === 'Blocked'; });
        items.push(Object.assign({kind: r.progress === 'Blocked' ? 'blocked' : 'collect',
          reason: r.progress === 'Blocked' ? 'blockedRequest' : 'returned', agent: owner && owner.id, copy: !!owner,
          jobId: stuck.length ? stuck[0].id : ''}, base));
      } else if (r.progress === 'Active') {
        jobs.forEach(function (j) {
          if (j.state === 'Blocked') items.push(Object.assign({kind: 'blocked', reason: r.mode === 'Parallel' ? 'parallelBlocked' : 'blockedJob',
            jobId: j.id, agent: j.agent, assignment: j.assignment}, base));
          if (j.state === 'Ready' && !held) items.push(Object.assign({kind: 'ready', reason: 'ready', jobId: j.id, agent: j.agent,
            assignment: j.assignment, copy: true}, base));
        });
      }
    });
    items.sort(function (a, b) {
      return ORDER[a.kind] - ORDER[b.kind] || text(a.requestId).localeCompare(text(b.requestId)) ||
        text(a.jobId).localeCompare(text(b.jobId));
    });

    var flows = snap.requests.filter(function (r) { return r.progress !== 'Empty'; }).map(function (r) {
      var jobs = (jobsBy[r.id] || []).map(function (j) {
        var fixesFor = snap.fixes.filter(function (f) { return f.jobId === j.id; });
        var fix = /^Fixes row ([0-9]+)$/.exec(j.counted);
        return Object.assign({}, j, {member: members[j.agent] || null, fixed: fix ? fixesFor.length + 1 : 0,
          attempts: fixesFor.length, conflict: j.counted === 'Conflict'});
      });
      var ranks = r.mode === 'Parallel' ? (jobs.length ? [jobs] : []) : jobs.map(function (j) { return [j]; });
      var owner = collector(r);
      return {id: r.id, assignedBy: r.assignedBy || (lead ? lead.id : ''), collector: owner ? owner.id : '', progress: r.progress, mode: r.mode, request: r.request, dispatch: r.dispatch,
        jobCount: r.jobCount, jobs: jobs, ranks: ranks, closed: r.progress === 'Done' || r.progress === 'Stopped',
        hasResult: r.progress === 'Done' || r.progress === 'Stopped' || jobs.some(function (j) {
          return j.state === 'Returned' || j.state === 'Blocked';
        })};
    });
    var openFlows = flows.filter(function (f) { return !f.closed; });
    var closedFlows = flows.filter(function (f) { return f.closed; });

    var team = snap.team.map(function (m) {
      var report = checkReport(m, snap.readAt);
      return {id: m.id, platform: m.platform, pickup: m.pickup, connected: connected(m), lead: m === lead, membership: m.membership,
        lastCheck: report.text, warning: report.warning, time: stamp(m.lastCheck),
        ready: snap.jobs.filter(function (j) { return j.agent === m.id && j.state === 'Ready' && !held; }).length,
        waiting: snap.jobs.filter(function (j) { return j.agent === m.id && j.state === 'Waiting'; }).length};
    });
    var next = held ? null : items.filter(function (i) { return i.copy; })[0] || null;
    return {
      items: items, open: openFlows, closed: closedFlows, team: team, held: held, lead: lead,
      next: next, members: members,
      counts: {
        attention: items.filter(function (i) { return i.kind !== 'ready' && i.kind !== 'collect'; }).length,
        ready: items.filter(function (i) { return i.kind === 'ready'; }).length,
        collect: items.filter(function (i) { return i.kind === 'collect' || i.kind === 'blocked' && i.copy; }).length,
        results: flows.filter(function (f) { return f.closed; }).length,
        requests: snap.requests.filter(function (r) { return r.progress !== 'Empty'; }).length
      }
    };
  }

  // Accepts a full Sheets URL or a bare ID. Returns '' when neither.
  function sheetId(value) {
    var v = text(value), m = /^https:\/\/docs\.google\.com\/spreadsheets\/d\/([A-Za-z0-9_-]{20,})(?:[/?#]|$)/.exec(v);
    if (m) return m[1];
    return /^[A-Za-z0-9_-]{20,}$/.test(v) ? v : '';
  }

  return {
    SCHEMA: SCHEMA, HEADERS: HEADERS, RANGES: RANGES, OPENER: OPENER, SHEETS: SHEETS, PROGRESS: PROGRESS, JOB_STATES: JOB_STATES,
    SchemaError: SchemaError, snapshot: snapshot, detail: detail, derive: derive, links: links, sheetId: sheetId, stamp: stamp
  };
})();
if (typeof module !== 'undefined') module.exports = AgentCurveModel;
