import {readFileSync} from 'node:fs';

export const release = JSON.parse(readFileSync(new URL('../release.json', import.meta.url), 'utf8'));

export function addReleaseInfo(home, grid, locale) {
  const en = locale === 'en';
  const {version, schema_version, release_date, templates, notes} = release;
  const base = 'https://docs.google.com/spreadsheets/d/' + templates[locale];
  const metadata = [
    ['product', 'AgentCurve'],
    ['edition', 'drive'],
    ['version', version],
    ['schema_version', String(schema_version)],
    ['locale', locale],
    ['release_date', release_date],
    ['latest_template', base + '/edit#gid=0'],
    ['copy_template', base + '/copy'],
    ['release_notes', notes[locale]]
  ];
  const settings = grid('Settings', [28, 96], metadata.length+1, 54, ['Key','Value']);
  settings.splice(1,metadata.length,...metadata);

  // Keep the URL and setup shortcuts at their existing coordinates.
  const lang = en ? 'English' : '繁體中文';
  home[0][1] = `="${home[0][1]}    ·    v"&Settings!B4&"    ·    ${lang}    ·    "&Settings!B7`;
  home.push(
    [en ? '05   Version' : '05   範本版本', '="AgentCurve for Drive   v"&Settings!B4&"    ·    "&Settings!B6&"    ·    "&Settings!B7'],
    [en ? 'What’s new' : '本版更新', '=Settings!B10'],
    [en ? 'Check for updates' : '查詢更新', en
      ? '=HYPERLINK(Settings!B8,"Open the official template and compare the version in Home")'
      : '=HYPERLINK(Settings!B8,"開啟官方範本，比對 Home 頁首的版號")'],
    [en ? 'Latest template' : '取得最新版', en
      ? '=HYPERLINK(Settings!B9,"Make a new private copy")'
      : '=HYPERLINK(Settings!B9,"建立最新版的私人副本")'],
    [en ? 'Before upgrading' : '升級前', en
      ? 'Finish active work, back up your private sheet and stop old schedules. Compare schema_version in Settings before moving data. Keep the original for history.'
      : '完成進行中的工作，備份私人試算表並停用舊排程。搬移資料前先比對 Settings 的 schema_version，保留舊表供查閱。'],
    [en ? 'After copying' : '升級後', en
      ? 'Enter the new URL in B3, restore your roster in Team A:B and reconnect. Test a handoff before resuming schedules. Never paste over formula columns.'
      : '將新副本網址貼到 B3，在 Team 的 A、B 欄補回名冊並重新連接。先測試一次接力，再恢復排程。請勿覆蓋公式欄。']
  );
}
