// Fictional sheets for the local demo and the tests. No real people, sheets or links.
var AgentCurveDemo = (function () {
  'use strict';
  var H = {
    Team: ['Agent ID', 'Platform', 'Pickup', 'Last check'],
    Requests: ['Request ID', 'Progress', 'Original request', 'Source and version', 'Constraints', 'Mode', 'Dispatch',
      'Reply ID', 'Lead report', 'Plan', 'Handoff', 'Job count', 'Stamp', 'Fingerprint', 'Assigned by'],
    Jobs: ['Job ID', 'Request ID', 'Inbox', 'Agent ID', 'Assignment', 'Reply ID', 'Output or link', 'Rationale',
      'Open questions', 'Report', 'Reply check', 'Counted'],
    Fixes: ['Job ID', 'Attempt', 'Agent ID', 'Reason', 'Reply ID', 'Output or link', 'Rationale', 'Open questions',
      'Status', 'Record check', 'Key'],
    Settings: ['Key', 'Value']
  };
  var T = {
    'zh-TW': {
      title: '週五共讀會工作表（示範）',
      team: [
        ['PM-01', 'Claude Duet', 'Manual', '2026-12-19 09:42 R004 收件中，回讀 Returned'],
        ['Dots-02', 'ChatGPT Dots', 'Scheduled', '2026-12-19 09:40 Idle'],
        ['Muse-03', 'Muse', 'Manual', 'R003-2 Blocked，回讀 Blocked'],
        ['Grok-04', 'Grok Bot', '', ''],
        ['Review-05', '寫作助手', 'Manual', '2026-12-18 17:05 R002-2 Fixes 第 2 次已讀']
      ],
      r: [
        ['替週五午休共讀會取一個新名稱，寫一句邀請，再請 Muse 逐字沿用名稱審稿。', '使用者口述，第 1 版', '不要寄出', 'Sequence', 'Done',
          '新名稱「午後二十頁」。邀請：「週五 12:30，一起讀二十頁再回去上班。」Muse 確認名稱逐字沿用，草稿在 https://docs.example.com/d/reading-invite 。'],
        ['為共讀會設計一頁活動網站文案：大綱、初稿、審稿、定稿。', '活動說明 v2', '日期與報名連結待定，只給草稿', 'Sequence', 'Active', ''],
        ['同時準備三份素材：海報文案、報名表題目、提醒訊息。', '使用者口述', '互相獨立，可同時進行', 'Parallel', 'Active', ''],
        ['整理十二月共讀書單並附一句推薦。', '書單草稿 v1', '只列五本', 'Sequence', 'Returned', ''],
        ['把活動名稱翻成英文版本。', '使用者口述', '保留原意', 'Sequence', 'Invalid', ''],
        ['向場地方確認可否借用會議室。', '使用者口述', '不要代為寄信', 'Sequence', 'Stopped',
          '已停止：Dots 沒有寄信權限，草稿留在 Jobs。請本人寄出後再開新委託。'],
        ['規劃一月份主題。', '', '', 'Sequence', '', '']
      ],
      j: {
        'R001': [['Dots-02', '取活動名並寫一句邀請', 'Returned', '名稱：午後二十頁。邀請：週五 12:30，一起讀二十頁再回去上班。', '短、好記，強調時間', '無'],
          ['Muse-03', '審稿並逐字沿用 Dots 的名稱', 'Returned', '已審，名稱沿用「午後二十頁」，邀請改為兩行。', '確認名稱未改動', '無']],
        'R002': [['Dots-02', '擬一頁網站大綱', 'Returned', '大綱五段：開場、時間、怎麼參加、本月書目、常見問題。', '依活動說明 v2', '無'],
          ['Muse-03', '依大綱寫初稿', 'Returned', '初稿（回覆編號填成 R002-3）', '', '無', 'Fixes row 2'],
          ['Review-05', '審稿並標出不清楚的句子', 'Ready'],
          ['Dots-02', '依審稿意見定稿', 'Waiting']],
        'R003': [['Dots-02', '寫海報文案', 'Returned', '海報：「午後二十頁，週五見。」附三行說明。', '保持短句', '無'],
          ['Muse-03', '擬報名表題目', 'Blocked', '', '', '無法開啟報名表範本，需要本人提供可讀副本。'],
          ['Review-05', '寫活動前一天的提醒訊息', 'Ready']],
        'R004': [['Dots-02', '列出五本候選書', 'Returned', '五本：《慢讀》《小日子》《散步的科學》《午後》《二十頁》', '篇幅適合午休', '無'],
          ['Muse-03', '各寫一句推薦', 'Returned', '五句推薦已完成，詳見 https://docs.example.com/d/december-list', '每句不超過二十字', '第三本是否換成新書？']],
        'R005': [['Dots-02', '翻譯活動名稱', 'Invalid', 'Twenty Pages After Lunch', '', '']],
        'R006': [['Dots-02', '草擬借場地的信', 'Blocked', '', '', '沒有寄信權限，草稿已寫好但未寄出。']]
      },
      fix: ['R002-2', '2', 'Muse-03', '原交付的回覆編號填錯', 'R002-2', '初稿：午後二十頁，每週五 12:30 在三樓小會議室……（共五段）', '依大綱五段撰寫', '報名連結待定']
    },
    en: {
      title: 'Friday reading group sheet (demo)',
      team: [
        ['PM-01', 'Claude Duet', 'Manual', '2026-12-19 09:42 collecting R004, read back Returned'],
        ['Dots-02', 'ChatGPT Dots', 'Scheduled', '2026-12-19 09:40 Idle'],
        ['Muse-03', 'Muse', 'Manual', 'R003-2 Blocked, read back Blocked'],
        ['Grok-04', 'Grok Bot', '', ''],
        ['Review-05', 'Writing assistant', 'Manual', '2026-12-18 17:05 read R002-2 Fixes attempt 2']
      ],
      r: [
        ['Name our Friday lunchtime reading group and write a one-line invitation, then have Muse review it and keep the exact name.', 'Owner, version 1', 'Do not send', 'Sequence', 'Done',
          'New name “Twenty Pages After Lunch”. Invitation: “Fridays 12:30, read twenty pages, back to work.” Muse kept the name. Draft at https://docs.example.com/d/reading-invite .'],
        ['Write copy for a one-page event site: outline, draft, review, final.', 'Event brief v2', 'Date and sign-up link undecided. Drafts only.', 'Sequence', 'Active', ''],
        ['Prepare three pieces at once: poster copy, sign-up questions, reminder message.', 'Owner', 'Independent, may run together', 'Parallel', 'Active', ''],
        ['Compile the December reading list with a one-line pitch each.', 'List draft v1', 'Five books only', 'Sequence', 'Returned', ''],
        ['Translate the group name into Chinese.', 'Owner', 'Keep the meaning', 'Sequence', 'Invalid', ''],
        ['Ask the venue whether we can book the meeting room.', 'Owner', 'Do not send email for me', 'Sequence', 'Stopped',
          'Stopped: Dots has no email permission. The draft is in Jobs. Send it yourself, then open a new request.'],
        ['Plan January themes.', '', '', 'Sequence', '', '']
      ],
      j: {
        'R001': [['Dots-02', 'Name the group and write an invitation', 'Returned', 'Name: Twenty Pages After Lunch. Invitation: Fridays 12:30, read twenty pages, back to work.', 'Short and memorable', 'None'],
          ['Muse-03', 'Review and keep the exact name', 'Returned', 'Reviewed. Name kept as “Twenty Pages After Lunch”, invitation in two lines.', 'Name unchanged', 'None']],
        'R002': [['Dots-02', 'Outline the one-page site', 'Returned', 'Five sections: intro, time, how to join, this month’s book, FAQ.', 'Based on brief v2', 'None'],
          ['Muse-03', 'Write the draft from the outline', 'Returned', 'Draft (reply ID entered as R002-3)', '', 'None', 'Fixes row 2'],
          ['Review-05', 'Review and flag unclear sentences', 'Ready'],
          ['Dots-02', 'Finalise from the review', 'Waiting']],
        'R003': [['Dots-02', 'Write the poster copy', 'Returned', 'Poster: “Twenty pages after lunch. See you Friday.” plus three lines.', 'Short sentences', 'None'],
          ['Muse-03', 'Draft sign-up questions', 'Blocked', '', '', 'Cannot open the sign-up template. Needs a readable copy from the owner.'],
          ['Review-05', 'Write the day-before reminder', 'Ready']],
        'R004': [['Dots-02', 'List five candidate books', 'Returned', 'Five books: Slow Reading, Small Days, The Science of Walking, Afternoon, Twenty Pages', 'Fits a lunch break', 'None'],
          ['Muse-03', 'Write one pitch per book', 'Returned', 'Five pitches done, see https://docs.example.com/d/december-list', 'Under fifteen words each', 'Swap the third book for a new release?']],
        'R005': [['Dots-02', 'Translate the group name', 'Invalid', '午後二十頁', '', '']],
        'R006': [['Dots-02', 'Draft the venue email', 'Blocked', '', '', 'No email permission. Draft written, not sent.']]
      },
      fix: ['R002-2', '2', 'Muse-03', 'Original reply ID was wrong', 'R002-2', 'Draft: Twenty Pages After Lunch meets Fridays 12:30 in the third-floor room… (five sections)', 'Five sections from the outline', 'Sign-up link undecided']
    }
  };
  var LONG = {
    'zh-TW': '這是一段刻意很長的委託，用來檢查換行與截斷：請整理過去三個月共讀會的出席紀錄、每次討論的書目、參加者留下的回饋、下一季想讀的主題，並把所有內容整理成一份可以在午休時間五分鐘內讀完的摘要，保留每位參加者的原話但不要列出姓名，也不要寄給任何人。https://docs.example.com/d/a-very-long-path/that-keeps-going/and-going/without-any-breaks-at-all-0123456789',
    en: 'This request is deliberately long to test wrapping and clamping: summarise three months of reading group attendance, every book discussed, all feedback left by participants and the themes people want next season, into a digest that can be read in five minutes over lunch, keeping each participant’s own words but never their names, and do not send it to anyone. https://docs.example.com/d/a-very-long-path/that-keeps-going/and-going/without-any-breaks-at-all-0123456789'
  };

  // Two requests were opened in another member's chat. The rest came through the lead.
  var OPENERS = {R002: 'Dots-02', R003: 'Muse-03'};
  function sheets(lang, scenario) {
    var D = T[lang] || T['zh-TW'];
    var team = [H.Team].concat(D.team.map(function (r) { return r.slice(); }));
    var requests = [H.Requests], jobs = [H.Jobs], fixes = [H.Fixes];
    var mismatches = scenario === 'held' ? 2 : 0;
    if (scenario !== 'empty') {
      D.r.forEach(function (r, i) {
        var id = 'R' + ('00' + (i + 1)).slice(-3), list = D.j[id] || [];
        var request = scenario === 'long' && i === 1 ? LONG[lang] || LONG['zh-TW'] : r[0];
        var sent = r[4] !== '';
        var closed = r[4] === 'Done' || r[4] === 'Stopped';
        requests.push([id, sent ? r[4] : 'Draft', request, r[1], r[2], r[3], sent ? 'Sent' : '', closed ? id : '', r[5],
          sent ? (r[4] === 'Invalid' ? 'Valid' : 'Valid') : '', sent ? 'Valid' : '', sent ? String(list.length) : '', '', '', OPENERS[id] || 'PM-01']);
        list.forEach(function (j, k) {
          var jid = id + '-' + (k + 1), st = j[2], delivered = j.length > 3;
          if (scenario === 'held' && st === 'Ready') st = 'Waiting';
          var output = j[3] || '';
          if (scenario === 'long' && jid === 'R004-2') output = LONG[lang] || LONG['zh-TW'];
          var report = st === 'Blocked' ? 'Blocked' : delivered ? 'Submitted' : '';
          jobs.push([jid, id, st, j[0], j[1], delivered ? (jid === 'R002-2' ? 'R002-3' : jid) : '', output, j[4] || '', j[5] || '', report,
            '', j[6] || (delivered ? 'Jobs' : 'Jobs')]);
        });
      });
      fixes.push(D.fix.concat(['Submitted', 'Returned', 'R002-2#2']));
    }
    if (scenario === 'long') {
      team[2][3] = LONG[lang] || LONG['zh-TW'];
    }
    var settings = [H.Settings, ['product', 'AgentCurve'], ['edition', 'drive'], ['version', '0.6.0'],
      ['schema_version', scenario === 'schema' ? '2' : '3'], ['locale', lang], ['release_date', '2026-12-19'],
      ['latest_template', ''], ['copy_template', ''], ['release_notes', ''], ['row_mismatches', String(mismatches)]];
    if (scenario === 'empty') team = [H.Team].concat(D.team.slice(0, 4).map(function (r) { return [r[0], r[1], '', '']; }));
    return {title: D.title, values: {Team: team, Requests: requests, Jobs: jobs, Fixes: fixes, Settings: settings}};
  }
  return {sheets: sheets, scenarios: ['normal', 'empty', 'held', 'long', 'failure', 'offline', 'schema', 'unbound']};
})();
if (typeof module !== 'undefined') module.exports = AgentCurveDemo;
