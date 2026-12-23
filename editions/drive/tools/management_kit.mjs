// Export the exact localized template ranges for the standalone landing page.
// Run with node tools/management_kit.mjs [en|zh-TW] > /path/to/components/agentcurve/management.json
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {readFileSync} from 'node:fs';
import {release} from './release.mjs';
const builder = fileURLToPath(new URL('./build_mvp.mjs', import.meta.url));
const locale = process.argv[2] ?? 'zh-TW';
const spec = JSON.parse(execFileSync(process.execPath, [builder, '--sheets', locale]));
const data = name => spec[name].data;
// Fragments that existing copies of the versions in `from` still hold. An array in
// `old` lists the alternatives, one per version. Each fragment must lead to the
// current template, or the update file would install something else. `add` fills
// blank cells, first extending the tab to `columns` when it is narrower.
const updates = JSON.parse(readFileSync(new URL('./updates.json', import.meta.url), 'utf8'));
for (const {cell, old, new: next} of updates[locale]) {
  const [name, ref] = cell.split('!');
  const value = data(name)[Number(ref.slice(1)) - 1][ref.charCodeAt(0) - 65];
  if (value.split(next).length !== 2 || [old].flat().some(text => value.replace(next, '').includes(text))) {
    throw new Error(`updates.json does not match ${locale} ${cell}`);
  }
}
for (const {cell, columns, value} of updates.add) {
  const [name, ref] = cell.split('!');
  const row = data(name)[Number(ref.slice(1)) - 1];
  if (row.length !== columns || row[ref.charCodeAt(0) - 65] !== value) throw new Error(`updates.json does not match ${cell}`);
}
const kit = {
  rules: data('Rules').slice(9),
  growth: data('Rules')[7][1],
  headers: [4,5,7].map(n => data('Rules')[n-1][0]),
  home: data('Home').slice(8,10).map(row => row[1]),
  jobCheck: data('Jobs')[1][10],
  setup: data('Team')[1][4],
  update: {
    from: updates.from,
    add: updates.add,
    cells: updates[locale],
    settings: {B4: release.version, B7: release.release_date, B10: release.notes[locale]}
  }
};
console.log(JSON.stringify(kit, null, 2));
