// Local demo adapter: the same model and UI over fictional sheets, no network.
(function () {
  'use strict';
  var params = new URLSearchParams(location.search);
  var scenario = AgentCurveDemo.scenarios.indexOf(params.get('scenario')) >= 0 ? params.get('scenario') : 'normal';
  var lang = params.get('lang') === 'en' ? 'en' : params.get('lang') === 'zh-TW' ? 'zh-TW' : '';
  var theme = ['dark', 'light'].indexOf(params.get('theme')) >= 0 ? params.get('theme') : '';
  var calls = 0, bound = scenario !== 'unbound';
  function later(value, fail) {
    return new Promise(function (resolve, reject) {
      setTimeout(function () { if (fail) reject(new Error('offline')); else resolve(value); }, 220);
    });
  }
  function data() { return AgentCurveDemo.sheets(ui ? (ui.state.lang || 'zh-TW') : (lang || 'zh-TW'), scenario); }
  var ui = null;
  var source = {
    config: function () { return later({bound: bound, appUrl: 'https://script.google.com/macros/s/DEMO/exec'}); },
    snapshot: function () {
      calls += 1;
      if (!bound) return later({ok: false, code: 'unbound'});
      if (scenario === 'failure') return later({ok: false, code: 'denied'});
      if (scenario === 'schema') {
        try { AgentCurveModel.snapshot(data().values); } catch (e) { return later({ok: false, code: 'schema', why: e.reason}); }
      }
      if (scenario === 'offline' && calls > 1) return later(null, true);
      var d = data();
      return later(AgentCurveModel.snapshot(d.values, {title: d.title}));
    },
    detail: function (id) {
      if (scenario === 'offline') return later(null, true);
      return later(AgentCurveModel.detail(data().values, id));
    },
    bind: function (url) {
      bound = true;
      scenario = 'normal';
      var d = data();
      return later(AgentCurveModel.snapshot(d.values, {title: d.title}));
    },
    forget: function () { bound = false; return later({ok: true}); }
  };
  function chrome(T) {
    var select = document.createElement('select');
    select.id = 'scenario';
    AgentCurveDemo.scenarios.forEach(function (s) {
      var o = document.createElement('option');
      o.value = s;
      o.textContent = T.scenarios[s];
      if (s === scenario) o.selected = true;
      select.appendChild(o);
    });
    select.addEventListener('change', function () {
      var q = new URLSearchParams(location.search);
      q.set('scenario', select.value);
      if (ui && ui.state.lang) q.set('lang', ui.state.lang);
      location.search = q.toString();
    });
    var label = document.createElement('label');
    label.setAttribute('for', 'scenario');
    label.textContent = T.demo.scenario;
    var note = document.createElement('span');
    note.className = 'demo-note';
    note.textContent = T.demo.label;
    var bar = document.createElement('div');
    bar.className = 'demo';
    bar.appendChild(note);
    bar.appendChild(label);
    bar.appendChild(select);
    return bar;
  }
  ui = AgentCurveUI.start(document.getElementById('app'), source, {lang: lang, theme: theme, chrome: chrome, ignoreOnline: true, onLang: function () { ui.refresh(); }});
  if (scenario === 'offline') setTimeout(function () { ui.refresh(); }, 700);
})();
