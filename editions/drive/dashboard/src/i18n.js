// Interface text. Field, state and ID names stay in English in both languages.
var AgentCurveText = (function () {
  'use strict';
  var zh = {
    lang: '繁體中文', other: 'English', otherShort: 'EN', otherCode: 'en',
    app: 'AgentCurve 交接看板', readOnly: '唯讀', theme: {dark: '切換為深色模式', light: '切換為淺色模式'},
    readAt: '讀取於 {t}', reading: '讀取中', refresh: '重新讀取', refreshing: '讀取中…',
    nav: {queue: '待處理', flow: '交接進度', results: '成果', team: '團隊'},
    summaryNext: '下一步：對 {agent} 說「{phrase}」', summaryHeld: '列序不符，新步驟暫停中',
    summaryNone: '目前沒有人需要你喚醒', summaryCounts: '{a} 件需處理 · {c} 件待收件 · {r} 件可接手 · {d} 筆已有成果',
    phrase: 'AC 開工',
    copy: '複製「{phrase}」', copied: '已複製，貼到 {agent} 的對話', copyFail: '無法自動複製，請選取上方文字',
    sayTo: '對 {agent} 說', notAuto: '只複製文字，不會替你啟動 Agent。',
    queueTitle: '待處理', queueEmpty: '目前沒有受阻、待收件或可接手的步驟。',
    queueEmptyStale: '上次讀取時沒有待處理項目。最新讀取失敗，實際狀態未知。',
    kinds: {rowcheck: '暫停', invalid: '需修正', blocked: '受阻', collect: '待收件', ready: '可接手'},
    reasons: {
      rowcheck: ['{n} 列與戳記不符，所有新步驟暫停', '請本人復原排序、刪列或被改動的原文，或從版本記錄還原。補充請接在原文末尾。復原前不要派工或交付。'],
      badDelivery: ['{job} 的交付不符規則', '請 {agent} 在 Fixes 末尾補第 {n} 次，原稿會保留。'],
      fixRejected: ['{job} 的補件不符或已達上限', '請本人查看 Fixes，確認後另開新委託。'],
      fixConflict: ['{job} 的補件紀錄衝突', 'Fixes 的成員、原因或次數不符。請本人查看，不要再補第 3 次。'],
      notConnected: ['{agent} 尚未連接', '請在 Home 複製 {agent} 的設定文字，貼到該成員的固定對話。'],
      invalidJob: ['{job} 的派工資料不完整', '請 {agent} 查明缺少的欄位，避免重送。'],
      badPlan: ['{req} 的派工資料不完整或戳記不符', '請 {agent} 查明缺少的欄位，避免重送。'],
      badReport: ['{req} 的回報不符規則', '請 {agent} 查明回報欄位，不要重新派工。'],
      blockedRequest: ['{req} 停在 {job}', '請 {agent} 收件並說明受阻原因。'],
      blockedJob: ['{job} 受阻，後續步驟停住', '原因在詳情。開單者收件後會回報，必要時請本人另開新委託。'],
      parallelBlocked: ['{job} 受阻，其他平行步驟照常進行', '全部結束後由開單者一併收件。'],
      returned: ['{req} 全部交回', '請 {agent} 收件並整理成果。'],
      ready: ['{job} 輪到 {agent}', '']
    },
    flowTitle: '交接進度', flowEmpty: '還沒有委託。在任一位已連線成員的對話說出需求，派工後會出現在這裡。',
    flowNoneOpen: '目前沒有進行中的委託，已結案的成果在下方。',
    closedTitle: '已結案的成果 · {n} 筆', openResult: '查看成果', mode: {Sequence: '依序', Parallel: '平行'},
    steps: '{n} 步', open: '查看成果與詳情', close: '收起詳情', openPlan: '查看詳情',
    lead: '總管', assignedBy: '開單者', counted: {Jobs: '原稿', fix: '補件 {n}', Conflict: '補件衝突'},
    original: '原稿不計', noAgent: '未登記成員',
    stateHint: {Ready: '可接手', Waiting: '等前一步', Returned: '已交回', Blocked: '受阻', Invalid: '需修正'},
    progressHint: {Draft: '尚未送出', Invalid: '需修正', Active: '進行中', Blocked: '受阻待收件', Returned: '待收件', Done: '已完成', Stopped: '已停止'},
    detail: {
      loading: '讀取詳情中…', failed: '詳情讀取失敗，請重新讀取。', gone: '這筆委託已不在表中，請重新讀取。',
      request: '原始委託', source: '來源與版本', constraints: '限制', report: '回報', noReport: '尚未回報。',
      output: '成果', rationale: '依據', questions: '未決事項', reason: '補件原因', links: '連結',
      notYet: '尚未交回', linkNote: '只列出 https 連結，開啟前請確認網域。'
    },
    schedule: {overdue: '巡檢逾時'},
    teamTitle: '團隊', pickup: {Manual: 'Manual 手動', Scheduled: 'Scheduled 排程', none: '未連接'},
    lastCheck: '最近回報', timeUnknown: '時間未知', noCheck: '尚無回報',
    readyCount: '{n} 件可接手', waitingCount: '{n} 件等待', readyNote: 'Ready 代表可以接手，不代表對方正在執行或在線。',
    errors: {
      title: '讀取失敗，這不代表沒有待辦', stale: '畫面是 {t} 的資料，最新讀取失敗。',
      network: '無法連線。請確認網路後重新讀取。',
      denied: '你的帳號無法讀取這份副本。可能尚未授權或已被移除權限。',
      notfound: '找不到這份副本。可能已刪除或網址錯誤。',
      schema: '這份試算表不是相容的 AgentCurve for Drive 0.5 或 0.6 副本（{why}）。',
      master: '這是公開母版。請建立私人副本，再填入副本網址。',
      invalidUrl: '請貼上 Google 試算表網址或檔案 ID。',
      unknown: '讀取時發生錯誤。請稍後重新讀取。',
      retry: '重新讀取', rebind: '換一份副本'
    },
    setup: {
      title: '連接你的私人副本', body: '貼上你的 AgentCurve 私人試算表網址。看板只用你的帳號讀取，不會寫入或派工。綁定只存在你的帳號，其他人開啟時看不到。',
      label: '試算表網址', placeholder: 'https://docs.google.com/spreadsheets/d/…', submit: '連接並讀取', busy: '檢查中…',
      linkTitle: '從 Home 一鍵開啟', linkBody: '在 Home 下方空白列的 A 欄填「查看進度」，B 欄貼上這段公式：',
      forget: '解除綁定'
    },
    demo: {label: '示範資料，全為虛構', scenario: '情境', online: '模擬連線'},
    scenarios: {normal: '進行中', empty: '空表', held: '列序暫停', long: '長文字', failure: '讀取失敗', offline: '斷線', schema: '結構不相容', unbound: '尚未連接'}
  };
  var en = {
    lang: 'English', other: '繁體中文', otherShort: '中文', otherCode: 'zh-TW',
    app: 'AgentCurve handoff board', readOnly: 'Read only', theme: {dark: 'Switch to dark mode', light: 'Switch to light mode'},
    readAt: 'Read at {t}', reading: 'Reading', refresh: 'Refresh', refreshing: 'Reading…',
    nav: {queue: 'Needs you', flow: 'Handoffs', results: 'Results', team: 'Team'},
    summaryNext: 'Next: say “{phrase}” to {agent}', summaryHeld: 'Rows out of order. New steps are on hold',
    summaryNone: 'Nobody is waiting for you to wake them', summaryCounts: '{a} need a fix · {c} to collect · {r} ready · {d} with results',
    phrase: 'AC Check in',
    copy: 'Copy “{phrase}”', copied: 'Copied. Paste it into the {agent} chat', copyFail: 'Could not copy. Select the text above.',
    sayTo: 'Say to {agent}', notAuto: 'Copies text only. Nothing starts an agent for you.',
    queueTitle: 'Needs you', queueEmpty: 'No step is blocked, waiting to be collected or ready to pick up.',
    queueEmptyStale: 'Nothing needed you at the last read. The latest read failed, so the current state is unknown.',
    kinds: {rowcheck: 'On hold', invalid: 'Fix', blocked: 'Blocked', collect: 'Collect', ready: 'Ready'},
    reasons: {
      rowcheck: ['{n} rows no longer match their stamps. All new steps are on hold', 'Undo the sort, deletion or edit to original text, or restore a version. Add information at the end of the text instead. Do not dispatch or deliver until then.'],
      badDelivery: ['{job} was delivered in the wrong form', 'Ask {agent} to append attempt {n} in Fixes. The original stays.'],
      fixRejected: ['{job} has a rejected or excess correction', 'Check Fixes yourself, then open a new request.'],
      fixConflict: ['{job} has conflicting corrections', 'A Fixes row has the wrong member, reason or attempt. Check it and do not add attempt 3.'],
      notConnected: ['{agent} is not connected', 'Copy the setup text for {agent} in Home into that member’s chat.'],
      invalidJob: ['{job} is missing dispatch data', 'Ask {agent} to find the missing field without resending.'],
      badPlan: ['{req} has incomplete dispatch data or stamps', 'Ask {agent} to find the missing field without resending.'],
      badReport: ['{req} has a malformed report', 'Ask {agent} to check the report fields without redispatching.'],
      blockedRequest: ['{req} stopped at {job}', 'Ask {agent} to collect it and explain the block.'],
      blockedJob: ['{job} is blocked and later steps wait', 'The reason is in the details. The member who opened the request will report after collecting.'],
      parallelBlocked: ['{job} is blocked. Other parallel steps continue', 'The member who opened the request collects everything once all steps end.'],
      returned: ['{req} is fully returned', 'Ask {agent} to collect and summarise the results.'],
      ready: ['{job} is ready for {agent}', '']
    },
    flowTitle: 'Handoffs', flowEmpty: 'No requests yet. Tell any connected member what you need in chat. Dispatched work appears here.',
    flowNoneOpen: 'No request is in progress. Closed results are below.',
    closedTitle: 'Closed with results · {n}', openResult: 'Open results', mode: {Sequence: 'Sequence', Parallel: 'Parallel'},
    steps: '{n} steps', open: 'Open results and details', close: 'Hide details', openPlan: 'Open details',
    lead: 'Lead', assignedBy: 'Assigned by', counted: {Jobs: 'Original', fix: 'Fix {n}', Conflict: 'Fix conflict'},
    original: 'Original not counted', noAgent: 'Unknown member',
    stateHint: {Ready: 'Can pick up', Waiting: 'Waits for previous', Returned: 'Delivered', Blocked: 'Blocked', Invalid: 'Needs a fix'},
    progressHint: {Draft: 'Not sent yet', Invalid: 'Needs a fix', Active: 'In progress', Blocked: 'Blocked, to collect', Returned: 'To collect', Done: 'Done', Stopped: 'Stopped'},
    detail: {
      loading: 'Reading details…', failed: 'Could not read the details. Refresh and try again.', gone: 'This request is no longer in the sheet. Refresh.',
      request: 'Original request', source: 'Source and version', constraints: 'Constraints', report: 'Report', noReport: 'No report yet.',
      output: 'Result', rationale: 'Rationale', questions: 'Open questions', reason: 'Correction reason', links: 'Links',
      notYet: 'Not delivered yet', linkNote: 'Only https links are listed. Check the domain before opening.'
    },
    schedule: {overdue: 'Check overdue'},
    teamTitle: 'Team', pickup: {Manual: 'Manual', Scheduled: 'Scheduled', none: 'Not connected'},
    lastCheck: 'Last check', timeUnknown: 'Time unknown', noCheck: 'No check yet',
    readyCount: '{n} ready', waitingCount: '{n} waiting', readyNote: 'Ready means a step can be picked up, not that the member is working or online.',
    errors: {
      title: 'Read failed. This does not mean there is nothing to do', stale: 'Showing data from {t}. The latest read failed.',
      network: 'No connection. Check your network and refresh.',
      denied: 'Your account cannot read this copy. Access may not be granted or was removed.',
      notfound: 'This copy cannot be found. It may be deleted or the URL is wrong.',
      schema: 'This sheet is not a compatible AgentCurve for Drive 0.5 or 0.6 copy ({why}).',
      master: 'This is the public template. Make a private copy and enter its URL.',
      invalidUrl: 'Paste a Google Sheets URL or file ID.',
      unknown: 'Something went wrong while reading. Refresh later.',
      retry: 'Refresh', rebind: 'Use another copy'
    },
    setup: {
      title: 'Connect your private copy', body: 'Paste the URL of your private AgentCurve sheet. The board reads it with your account only and never writes or dispatches. The link is stored for your account alone.',
      label: 'Sheet URL', placeholder: 'https://docs.google.com/spreadsheets/d/…', submit: 'Connect and read', busy: 'Checking…',
      linkTitle: 'Open it from Home', linkBody: 'In an empty row below Home, type “Dashboard” in column A and paste this formula in column B:',
      forget: 'Disconnect'
    },
    demo: {label: 'Demo data, all fictional', scenario: 'Scenario', online: 'Simulated connection'},
    scenarios: {normal: 'In progress', empty: 'Empty sheet', held: 'Rows on hold', long: 'Long text', failure: 'Read failure', offline: 'Offline', schema: 'Incompatible', unbound: 'Not connected'}
  };
  var all = {'zh-TW': zh, en: en};
  function pick(lang) { return all[lang] || zh; }
  // Spaces in the Chinese templates separate Chinese from Latin text only;
  // when a filled value is itself Chinese, the space is dropped.
  var CJK = '\u3400-\u9fff\uff00-\uffef\u3000-\u303f';
  var gap = new RegExp('([' + CJK + '])\\s+(?=[' + CJK + '])', 'g');
  function fill(template, values) {
    return String(template).replace(/\{(\w+)\}/g, function (_, k) {
      return values && values[k] !== undefined ? values[k] : '';
    }).replace(gap, '$1');
  }
  return {pick: pick, fill: fill, languages: ['zh-TW', 'en']};
})();
if (typeof module !== 'undefined') module.exports = AgentCurveText;
