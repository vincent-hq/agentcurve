// AgentCurve dashboard UI. Shared by the Apps Script web app and the local demo.
// Every value from the sheet is inserted as a text node; nothing is parsed as HTML.
var AgentCurveUI = (function (Model, Text) {
  'use strict';

  var SVG = 'http://www.w3.org/2000/svg';
  var ICONS = {
    refresh: 'M4 12a8 8 0 0 1 13.7-5.6L20 8.7M20 4v4.7h-4.7M20 12a8 8 0 0 1-13.7 5.6L4 15.3M4 20v-4.7h4.7',
    copy: 'M9 9h10v11H9zM5 15V4h10',
    link: 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1',
    chevron: 'M8 10l4 4 4-4',
    alert: 'M12 4l9 16H3zM12 10v4M12 17v.5',
    lock: 'M7 11V8a5 5 0 0 1 10 0v3M5 11h14v9H5z'
  };

  function h(tag, attrs) {
    var el = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'class') el.className = v;
      else if (k === 'text') el.textContent = v;
      else if (k.slice(0, 2) === 'on') el.addEventListener(k.slice(2), v);
      else if (k === 'style') Object.keys(v).forEach(function (p) { el.style.setProperty(p, v[p]); });
      else el.setAttribute(k, v === true ? '' : v);
    });
    for (var i = 2; i < arguments.length; i++) add(el, arguments[i]);
    return el;
  }
  function add(el, child) {
    if (child === null || child === undefined || child === false) return;
    if (Array.isArray(child)) child.forEach(function (c) { add(el, c); });
    else el.appendChild(typeof child === 'string' || typeof child === 'number' ? document.createTextNode(String(child)) : child);
  }
  function icon(name) {
    var svg = document.createElementNS(SVG, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('class', 'icon');
    svg.setAttribute('aria-hidden', 'true');
    var path = document.createElementNS(SVG, 'path');
    path.setAttribute('d', ICONS[name]);
    svg.appendChild(path);
    return svg;
  }

  function start(root, source, options) {
    options = options || {};
    var state = {lang: options.lang || '', snap: null, view: null, error: null, loading: false,
      bound: true, appUrl: '', openDetail: {}, details: {}, showClosed: false, setupBusy: false, setupError: ''};
    var live = h('div', {class: 'sr', 'aria-live': 'polite'});

    function t() { return Text.pick(state.lang || (state.snap && state.snap.locale) || 'zh-TW'); }
    function f(s, v) { return Text.fill(s, v); }
    function lang() { return state.lang || (state.snap && state.snap.locale) || 'zh-TW'; }
    function say(msg) { live.textContent = ''; setTimeout(function () { live.textContent = msg; }, 30); }
    function time(iso) {
      var d = new Date(iso);
      if (isNaN(d)) return '';
      try {
        return new Intl.DateTimeFormat(lang() === 'en' ? 'en' : 'zh-TW',
          {month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false}).format(d);
      } catch (e) { return d.toISOString().slice(0, 16).replace('T', ' '); }
    }
    function who(id) {
      var m = state.view && state.view.members[id];
      return m && m.platform ? m.platform : (id || t().noAgent);
    }

    function failure(result) {
      return {ok: false, code: (result && result.code) || 'unknown', why: (result && result.why) || ''};
    }
    // A request number is unique only within a single sheet and snapshot.
    // Replacing the detail map also invalidates any pending detail callbacks.
    var generation = 0;
    function clearBoard() {
      generation++;
      state.snap = state.view = state.error = null;
      state.details = {};
      state.openDetail = {};
      state.loading = state.showClosed = false;
    }
    function clearOnFailure(code) {
      if (['denied', 'notfound', 'schema', 'master', 'unbound'].indexOf(code) !== -1) {
        clearBoard();
        return true;
      }
      return false;
    }
    function forget() {
      clearBoard();
      state.loading = true;
      var token = generation;
      render();
      source.forget().then(function () {
        if (token !== generation) return;
        state.bound = state.loading = false;
        render();
      }, function () {
        if (token !== generation) return;
        state.loading = false;
        state.error = failure({code: 'network'});
        render();
      });
    }
    function load(promise) {
      var token = ++generation;
      state.loading = true;
      render();
      return promise.then(function (result) {
        if (token !== generation) return;
        if (result && result.ok) {
          state.snap = result;
          state.view = Model.derive(result);
          state.error = null;
          state.bound = true;
          state.details = {};
          state.openDetail = {};
          say(f(t().readAt, {t: time(result.readAt)}));
        } else if (result && result.code === 'unbound') {
          clearBoard();
          state.bound = false;
        } else {
          clearOnFailure(result && result.code);
          state.error = failure(result);
          say(t().errors.title);
        }
      }, function () {
        if (token !== generation) return;
        state.error = failure({code: 'network'});
        say(t().errors.title);
      }).then(function () {
        if (token !== generation && state.loading) return;
        state.loading = false;
        render();
      });
    }
    function refresh() {
      if (typeof navigator !== 'undefined' && navigator.onLine === false && !options.ignoreOnline) {
        state.error = failure({code: 'network'});
        render();
        return Promise.resolve();
      }
      return load(source.snapshot());
    }

    function copyPhrase(agentId, button) {
      var phrase = t().phrase, done = function (ok) {
        button.classList.toggle('is-done', ok);
        var msg = ok ? f(t().copied, {agent: who(agentId)}) : t().copyFail;
        button.parentNode.querySelector('.copy-note').textContent = msg;
        if (!ok) {
          var range = document.createRange(), sel = window.getSelection();
          range.selectNodeContents(button.parentNode.querySelector('.phrase'));
          sel.removeAllRanges();
          sel.addRange(range);
        }
        say(msg);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(phrase).then(function () { done(true); }, function () { done(fallbackCopy(phrase)); });
      } else done(fallbackCopy(phrase));
    }
    function fallbackCopy(value) {
      var area = h('textarea', {class: 'sr', readonly: true});
      area.value = value;
      document.body.appendChild(area);
      area.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      area.remove();
      return ok;
    }

    // Header: title, read time, refresh and language; then the one sentence that matters.
    function header() {
      var T = t(), v = state.view, snap = state.snap;
      var summary = null, counts = null;
      if (v) {
        if (v.held) summary = h('p', {class: 'summary is-held'}, icon('alert'), h('span', {text: T.summaryHeld}));
        else if (v.next) summary = h('p', {class: 'summary' + (state.error ? ' is-stale' : '')}, h('span', {text: f(T.summaryNext, {agent: who(v.next.agent), phrase: T.phrase})}));
        else summary = h('p', {class: 'summary is-calm'}, h('span', {text: T.summaryNone}));
        counts = h('p', {class: 'counts', text: f(T.summaryCounts, {a: v.counts.attention, c: v.counts.collect, r: v.counts.ready, d: v.counts.results})});
      }
      var stamp = state.loading ? T.reading : snap ? f(T.readAt, {t: time(snap.readAt)}) : '';
      return h('header', {class: 'board'},
        h('div', {class: 'board-bar'},
          h('div', {class: 'brand'},
            h('span', {class: 'mark', 'aria-hidden': 'true'}),
            h('span', {class: 'brand-name', text: 'AgentCurve'}),
            h('span', {class: 'ro'}, icon('lock'), T.readOnly)),
          h('div', {class: 'tools'},
            stamp ? h('span', {class: 'stamp' + (state.error && snap ? ' is-stale' : ''), text: stamp}) : null,
            state.bound ? h('button', {class: 'btn btn-quiet', type: 'button', onclick: refresh, disabled: state.loading,
              'aria-label': T.refresh}, icon('refresh'), h('span', {class: 'btn-text', text: state.loading ? T.refreshing : T.refresh})) : null,
            h('button', {class: 'btn btn-quiet', type: 'button', lang: T.otherCode, 'aria-label': T.other, onclick: function () {
              state.lang = T.otherCode;
              document.documentElement.lang = state.lang;
              render();
              if (options.onLang) options.onLang(state.lang);
            }}, h('span', {class: 'lang-long', text: T.other}), h('span', {class: 'lang-short', text: T.otherShort})))),
        v ? h('div', {class: 'board-head'},
          h('h1', {class: 'title'}, h('span', {text: snap.title || T.app}),
            snap.version ? h('span', {class: 'ver', text: 'v' + snap.version}) : null),
          summary, counts) : h('div', {class: 'board-head'}, h('h1', {class: 'title', text: T.app})),
        v ? h('nav', {class: 'sections', 'aria-label': T.app},
          h('a', {href: '#queue'}, T.nav.queue, h('span', {class: 'n', text: v.items.length})),
          h('a', {href: '#flow'}, T.nav.flow, h('span', {class: 'n', text: v.open.length})),
          v.closed.length ? h('a', {href: '#results'}, T.nav.results, h('span', {class: 'n', text: v.closed.length})) : null,
          h('a', {href: '#team'}, T.nav.team, h('span', {class: 'n', text: v.team.length}))) : null);
    }

    function banner() {
      var T = t(), e = state.error;
      if (!e || !state.snap) return null;
      return h('div', {class: 'banner', role: 'alert'}, icon('alert'),
        h('div', null, h('strong', {text: T.errors.title}),
          h('p', {text: f(T.errors.stale, {t: time(state.snap.readAt)}) + ' ' + message(e)})),
        h('button', {class: 'btn', type: 'button', onclick: refresh, text: T.errors.retry}));
    }
    function message(e) {
      var T = t();
      return f(T.errors[e.code] || T.errors.unknown, {why: e.why || ''});
    }

    // The attention bay: strips that need a person are cocked out of line.
    function queue() {
      var T = t(), v = state.view;
      var list = h('ol', {class: 'strips'});
      v.items.forEach(function (item) {
        var r = T.reasons[item.reason], vals = {job: item.jobId, req: item.requestId, agent: who(item.agent),
          n: item.kind === 'rowcheck' ? item.count : item.attempt};
        var cocked = item.kind !== 'ready' && item.kind !== 'collect';
        var act = null;
        if (item.copy && item.agent && !v.held && !state.error) {
          var btn = h('button', {class: 'btn btn-act', type: 'button'}, icon('copy'), h('span', {text: f(T.copy, {phrase: T.phrase})}));
          btn.addEventListener('click', function () { copyPhrase(item.agent, btn); });
          act = h('div', {class: 'field act'},
            h('span', {class: 'label', text: f(T.sayTo, {agent: who(item.agent)})}),
            h('span', {class: 'phrase', text: T.phrase}), btn,
            h('span', {class: 'copy-note', 'aria-hidden': 'true'}));
        }
        list.appendChild(h('li', {class: 'strip k-' + item.kind + (cocked ? ' is-cocked' : '')},
          h('div', {class: 'holder'},
            h('span', {class: 'id', text: item.jobId || item.requestId || '!'}),
            h('span', {class: 'kind', text: T.kinds[item.kind]})),
          h('div', {class: 'field what'},
            h('p', {class: 'head', text: f(r[0], vals)}),
            r[1] ? h('p', {class: 'next', text: f(r[1], vals)}) : null,
            item.assignment ? h('p', {class: 'assign', text: item.assignment}) : null,
            item.kind === 'ready' ? h('p', {class: 'next quiet', text: T.notAuto}) : null),
          act));
      });
      var empty = state.error ? T.queueEmptyStale : T.queueEmpty;
      return h('section', {id: 'queue', class: 'bay bay-queue', 'aria-labelledby': 'queue-h'},
        h('h2', {id: 'queue-h', text: T.queueTitle}),
        v.items.length ? list : h('p', {class: 'empty' + (state.error ? ' is-stale' : ''), text: empty}));
    }

    // Handoff rail: deterministic geometry so HTML strips and the SVG connectors align.
    var G = {w: 248, h: 104, gx: 44, gy: 14, end: 96};
    function rail(flow) {
      var T = t(), ranks = flow.ranks, rows = Math.max(1, ranks.reduce(function (m, r) { return Math.max(m, r.length); }, 0));
      var height = rows * G.h + (rows - 1) * G.gy, mid = height / 2;
      var width = G.end * 2 + ranks.length * G.w + (ranks.length + 1) * G.gx;
      var svg = document.createElementNS(SVG, 'svg');
      svg.setAttribute('class', 'wires');
      svg.setAttribute('width', width);
      svg.setAttribute('height', height);
      svg.setAttribute('viewBox', '0 0 ' + width + ' ' + height);
      svg.setAttribute('aria-hidden', 'true');
      var canvas = h('div', {class: 'canvas', style: {width: width + 'px', height: height + 'px'}}, svg);
      function wire(x1, y1, x2, y2, done) {
        var p = document.createElementNS(SVG, 'path'), cx = (x1 + x2) / 2;
        p.setAttribute('d', 'M' + x1 + ' ' + y1 + ' C' + cx + ' ' + y1 + ' ' + cx + ' ' + y2 + ' ' + x2 + ' ' + y2);
        p.setAttribute('class', done ? 'wire is-done' : 'wire');
        svg.appendChild(p);
      }
      var lead = state.view.lead, leadName = lead ? who(lead.id) : T.lead;
      canvas.appendChild(h('div', {class: 'node node-end', style: {left: '0px', top: (mid - 28) + 'px'}},
        h('span', {class: 'label', text: T.lead}), h('span', {text: leadName})));
      var prev = [{x: G.end, y: mid, done: flow.dispatch === 'Sent'}], x = G.end + G.gx;
      var list = h('ol', {class: 'steps'});
      ranks.forEach(function (rank) {
        var top = (height - (rank.length * G.h + (rank.length - 1) * G.gy)) / 2, here = [];
        rank.forEach(function (job, i) {
          var y = top + i * (G.h + G.gy);
          prev.forEach(function (p) { wire(p.x, p.y, x, y + G.h / 2, p.done); });
          here.push({x: x + G.w, y: y + G.h / 2, done: job.state === 'Returned'});
          list.appendChild(step(job, {left: x + 'px', top: y + 'px'}));
        });
        prev = flow.mode === 'Parallel' ? here : here.slice(-1);
        x += G.w + G.gx;
      });
      var closed = flow.closed;
      prev.forEach(function (p) { wire(p.x, p.y, x, mid, p.done); });
      canvas.appendChild(list);
      canvas.appendChild(h('div', {class: 'node node-end' + (closed ? ' is-closed' : ''), style: {left: x + 'px', top: (mid - 28) + 'px'}},
        h('span', {class: 'label', text: closed ? flow.progress : T.progressHint.Returned}), h('span', {text: leadName})));
      return h('div', {class: 'rail', tabindex: '0', role: 'group', 'aria-label': flow.id + ' ' + T.flowTitle}, canvas);
    }
    function step(job, pos) {
      var T = t(), counted = job.conflict ? T.counted.Conflict : job.fixed ? f(T.counted.fix, {n: job.fixed}) : job.delivered ? T.counted.Jobs : '';
      return h('li', {class: 'strip step s-' + job.state, style: pos},
        h('div', {class: 'holder'}, h('span', {class: 'id', text: job.id}), h('span', {class: 'kind', text: job.state})),
        h('div', {class: 'field what'},
          h('p', {class: 'who', title: job.agent}, h('span', {text: who(job.agent)})),
          h('p', {class: 'assign clamp', text: job.assignment}),
          h('p', {class: 'meta'}, h('span', {text: T.stateHint[job.state] || job.state}),
            counted ? h('span', {class: 'src' + (job.fixed ? ' is-fix' : ''), text: counted}) : null,
            job.fixed ? h('s', {class: 'struck', text: T.original}) : null)));
    }

    function detailBlock(flow) {
      var T = t(), D = T.detail, d = state.details[flow.id];
      if (!d) return h('div', {class: 'detail', 'aria-busy': 'true'}, h('p', {class: 'quiet', text: D.loading}));
      if (!d.ok) return h('div', {class: 'detail'}, h('p', {class: 'err', text: d.code === 'gone' ? D.gone : D.failed}));
      function para(label, value, cls) {
        if (!value) return null;
        var found = Model.links(value);
        return h('div', {class: 'para ' + (cls || '')}, h('h4', {text: label}), h('p', {class: 'body', text: value}),
          found.length ? h('ul', {class: 'links', 'aria-label': D.links}, found.map(function (l) {
            return h('li', null, h('a', {href: l.href, target: '_blank', rel: 'noopener noreferrer', referrerpolicy: 'no-referrer'},
              icon('link'), h('span', {class: 'host', text: l.host}), h('span', {class: 'path', text: l.href})));
          })) : null);
      }
      var anyLinks = false;
      var jobs = d.jobs.map(function (j) {
        if (Model.links(j.output).length || Model.links(j.questions).length) anyLinks = true;
        return h('section', {class: 'jobd s-' + j.state},
          h('h4', {class: 'jobd-h'}, h('span', {class: 'id', text: j.id}), h('span', {text: who(j.agent)}),
            h('span', {class: 'kind', text: j.state}),
            j.attempt ? h('span', {class: 'src is-fix', text: f(T.counted.fix, {n: j.attempt})}) : null),
          j.output === undefined ? h('p', {class: 'quiet', text: D.notYet}) : [
            para(D.output, j.output), para(D.rationale, j.rationale), para(D.questions, j.questions, 'is-q'),
            para(D.reason, j.reason)]);
      });
      if (Model.links(d.report).length) anyLinks = true;
      return h('div', {class: 'detail'},
        h('div', {class: 'detail-grid'},
          h('div', {class: 'detail-main'},
            ['Done', 'Stopped'].indexOf(d.progress) >= 0
              ? para(D.report, d.report || D.noReport, 'is-report') : h('p', {class: 'quiet', text: D.noReport}),
            jobs),
          h('div', {class: 'detail-side'},
            para(D.request, d.request), para(D.constraints, d.constraints), para(D.source, d.source))),
        anyLinks ? h('p', {class: 'quiet', text: D.linkNote}) : null);
    }
    function toggleDetail(flow) {
      var open = !state.openDetail[flow.id];
      state.openDetail[flow.id] = open;
      if (open && !state.details[flow.id]) {
        var details = state.details;
        source.detail(flow.id, state.snap.sheetId).catch(function () {
          return {ok: false, code: 'network'};
        }).then(function (d) {
          if (details !== state.details) return;
          if (d && !d.ok && clearOnFailure(d.code)) state.error = failure(d);
          else details[flow.id] = d || {ok: false};
          render();
        });
      }
      render();
      var el = document.getElementById('d-' + flow.id);
      if (el) el.focus();
    }
    function bayFor(flow) {
      var T = t(), open = !!state.openDetail[flow.id];
      return h('article', {class: 'req p-' + flow.progress, 'aria-labelledby': 'r-' + flow.id},
        h('header', {class: 'req-h'},
          h('h3', {id: 'r-' + flow.id}, h('span', {class: 'rid', text: flow.id}),
            h('span', {class: 'progress', text: flow.progress}),
            h('span', {class: 'hint', text: T.progressHint[flow.progress] || ''})),
          h('p', {class: 'mode', text: (T.mode[flow.mode] || flow.mode || '') + (flow.jobs.length ? ' · ' + f(T.steps, {n: flow.jobs.length}) : '')}),
          h('p', {class: 'rtext clamp', text: flow.request})),
        flow.jobs.length ? rail(flow) : null,
        h('button', {class: 'btn btn-open', type: 'button', id: 'd-' + flow.id, 'aria-expanded': open ? 'true' : 'false',
          'aria-controls': 'dp-' + flow.id, onclick: function () { toggleDetail(flow); }},
          h('span', {text: open ? T.close : flow.hasResult ? T.open : T.openPlan}), icon('chevron')),
        open ? h('div', {id: 'dp-' + flow.id}, detailBlock(flow)) : null);
    }
    function closedRow(flow) {
      var T = t(), open = !!state.openDetail[flow.id];
      return h('li', {class: 'closed-item p-' + flow.progress},
        h('div', {class: 'closed-row'},
          h('h3', {id: 'r-' + flow.id}, h('span', {class: 'rid', text: flow.id}), ' ', h('span', {class: 'progress', text: flow.progress})),
          h('p', {class: 'rtext clamp', text: flow.request}),
          h('button', {class: 'btn btn-open', type: 'button', id: 'd-' + flow.id, 'aria-expanded': open ? 'true' : 'false',
            'aria-controls': 'dp-' + flow.id, onclick: function () { toggleDetail(flow); }},
            h('span', {text: open ? T.close : T.openResult}), icon('chevron'))),
        open ? h('div', {id: 'dp-' + flow.id}, detailBlock(flow)) : null);
    }
    function flows() {
      var T = t(), v = state.view;
      return [h('section', {id: 'flow', class: 'bay bay-flow', 'aria-labelledby': 'flow-h'},
        h('h2', {id: 'flow-h', text: T.flowTitle}),
        v.open.length || v.closed.length ? null : h('p', {class: 'empty', text: T.flowEmpty}),
        v.open.map(bayFor)),
        v.closed.length ? h('section', {id: 'results', class: 'bay bay-closed', 'aria-labelledby': 'closed-h'},
          h('h2', {id: 'closed-h', text: f(T.closedTitle, {n: v.closed.length})}),
          h('ul', {class: 'closed-list'}, v.closed.slice().reverse().map(closedRow))) : null];
    }

    function team() {
      var T = t(), v = state.view;
      return h('aside', {id: 'team', class: 'bay bay-team', 'aria-labelledby': 'team-h'},
        h('h2', {id: 'team-h', text: T.teamTitle}),
        h('ul', {class: 'members'}, v.team.map(function (m) {
          return h('li', {class: 'member' + (m.connected ? '' : ' is-off')},
            h('div', {class: 'm-top'},
              h('span', {class: 'm-name', text: m.platform || m.id}),
              h('span', {class: 'aid', text: m.id}),
              m.lead ? h('span', {class: 'tag', text: T.lead}) : null,
              h('span', {class: 'pickup', text: T.pickup[m.connected ? m.pickup : 'none']})),
            h('p', {class: 'm-check'},
              h('span', {class: 'label', text: T.lastCheck}),
              h('span', {class: 'm-time', text: m.time || T.timeUnknown}),
              h('span', {class: 'm-text clamp', text: m.lastCheck || T.noCheck})),
            m.ready || m.waiting ? h('p', {class: 'm-load'},
              m.ready ? h('span', {class: 'src is-ready', text: f(T.readyCount, {n: m.ready})}) : null,
              m.waiting ? h('span', {class: 'src', text: f(T.waitingCount, {n: m.waiting})}) : null) : null);
        })),
        h('p', {class: 'note', text: T.readyNote}));
    }

    function setup() {
      var T = t(), S = T.setup;
      var input = h('input', {id: 'sheet-url', type: 'url', inputmode: 'url', autocomplete: 'off', spellcheck: 'false',
        placeholder: S.placeholder, required: true, 'aria-describedby': 'setup-err'});
      var form = h('form', {class: 'setup-form', novalidate: true, onsubmit: function (ev) {
        ev.preventDefault();
        if (!Model.sheetId(input.value)) { state.setupError = T.errors.invalidUrl; render(); return; }
        state.setupBusy = true;
        state.setupError = '';
        render();
        source.bind(input.value).then(function (res) {
          state.setupBusy = false;
          if (res && res.ok) { clearBoard(); state.snap = res; state.view = Model.derive(res); state.bound = true; state.error = null; }
          else state.setupError = message(failure(res));
          render();
        }, function () { state.setupBusy = false; state.setupError = message({code: 'network'}); render(); });
      }},
        h('label', {for: 'sheet-url', text: S.label}), input,
        h('p', {id: 'setup-err', class: 'err', role: 'alert', text: state.setupError}),
        h('button', {class: 'btn btn-act', type: 'submit', disabled: state.setupBusy, text: state.setupBusy ? S.busy : S.submit}));
      return h('section', {class: 'bay setup'}, h('h2', {text: S.title}), h('p', {text: S.body}), form);
    }
    function homeLink() {
      var T = t(), S = T.setup;
      if (!state.view || (!state.appUrl && !source.forget)) return null;
      var formula = '=HYPERLINK("' + state.appUrl + '","' + (lang() === 'en' ? 'Dashboard' : '查看進度') + '")';
      return h('details', {class: 'homelink'}, h('summary', {text: S.linkTitle}),
        state.appUrl ? [h('p', {text: S.linkBody}), h('code', {class: 'formula', text: formula})] : null,
        source.forget ? h('button', {class: 'btn btn-quiet', type: 'button', onclick: forget, text: S.forget}) : null);
    }
    function failed() {
      var T = t(), e = state.error;
      var rebind = ['schema', 'notfound', 'denied', 'master'].indexOf(e.code) >= 0 && source.forget;
      return h('section', {class: 'bay failed', role: 'alert'}, icon('alert'),
        h('h2', {text: T.errors.title}), h('p', {text: message(e)}),
        h('div', {class: 'row'},
          h('button', {class: 'btn btn-act', type: 'button', onclick: refresh, text: T.errors.retry}),
          rebind ? h('button', {class: 'btn btn-quiet', type: 'button', onclick: forget, text: T.errors.rebind}) : null));
    }
    function skeleton() {
      return h('section', {class: 'bay skeleton', 'aria-busy': 'true'}, h('p', {class: 'sr', text: t().reading}),
        [1, 2, 3].map(function () { return h('div', {class: 'bone'}); }));
    }

    function render() {
      var T = t(), y = window.scrollY;
      document.documentElement.lang = lang();
      var main;
      if (!state.bound) main = h('main', {class: 'layout is-single'}, setup());
      else if (state.view) main = h('main', {class: 'layout' + (state.error ? ' is-stale' : '')},
        h('div', {class: 'col-main'}, flows()), h('div', {class: 'col-side'}, team(), homeLink()));
      else if (state.error) main = h('main', {class: 'layout is-single'}, failed());
      else main = h('main', {class: 'layout is-single'}, skeleton());
      var focusId = document.activeElement && document.activeElement.id;
      root.textContent = '';
      var band = state.view && state.bound ? h('div', {class: 'band' + (state.error ? ' is-stale' : '')}, queue()) : null;
      add(root, [options.chrome ? options.chrome(T, state) : null, header(), banner(), band, main, live]);
      if (focusId) { var again = document.getElementById(focusId); if (again) again.focus({preventScroll: true}); }
      window.scrollTo(0, y);
    }

    var api = {
      refresh: refresh, render: render, state: state,
      setLang: function (l) { state.lang = l; render(); },
      reset: function () { clearBoard(); state.bound = true; }
    };
    render();
    Promise.resolve(source.config ? source.config() : {bound: true}).then(function (cfg) {
      state.appUrl = (cfg && cfg.appUrl) || '';
      if (cfg && cfg.bound === false) { state.bound = false; render(); return; }
      return refresh();
    }, function () { state.error = failure({code: 'network'}); render(); });
    return api;
  }

  return {start: start};
})(AgentCurveModel, AgentCurveText);
