// Export the exact localized template ranges for the standalone landing page.
// Run with node tools/management_kit.mjs [en|zh-TW] > /path/to/components/agentcurve/management.json
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const builder = fileURLToPath(new URL('./build_mvp.mjs', import.meta.url));
const spec = JSON.parse(execFileSync(process.execPath, [builder, '--sheets', process.argv[2] ?? 'zh-TW']));
const data = name => spec[name].data;
const kit = {
  rules: data('Rules').slice(9),
  growth: data('Rules')[7][1],
  headers: [4,5,7].map(n => data('Rules')[n-1][0]),
  home: data('Home').slice(8,10).map(row => row[1]),
  jobCheck: data('Jobs')[1][10],
  setup: data('Team')[1][4]
};
console.log(JSON.stringify(kit, null, 2));
