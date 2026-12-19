// Web app adapter: every call goes to this user's own Apps Script session.
(function () {
  'use strict';
  function call(name, arg) {
    return new Promise(function (resolve, reject) {
      var runner = google.script.run.withSuccessHandler(resolve).withFailureHandler(reject);
      if (arg === undefined) runner[name](); else runner[name](arg);
    });
  }
  var source = {
    config: function () { return call('dashboardConfig'); },
    snapshot: function () { return call('dashboardSnapshot'); },
    detail: function (id, sheetId) { return call('dashboardDetail', {requestId: id, sheetId: sheetId}); },
    bind: function (url) { return call('dashboardBind', url); },
    forget: function () { return call('dashboardForget'); }
  };
  google.script.url.getLocation(function (where) {
    var lang = where && where.parameter && where.parameter.lang;
    AgentCurveUI.start(document.getElementById('app'), source, {lang: lang === 'en' || lang === 'zh-TW' ? lang : ''});
  });
})();
