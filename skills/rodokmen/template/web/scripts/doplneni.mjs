// Downloads new Doplnit submissions into ../dokumenty/<date>_doplneni/<id>/ (zprava.txt + photos) and marks them fetched.
// They wait in the private Cloudflare KV namespace (binding DOPLNENI in wrangler.jsonc), or with "hosting": "node" in the
// folder of an own server (brana/schranka.mjs), read over ssh ("server" in ../data/web.json: ssh, cesta, schranka).
// Nothing goes on the site from here: a later session integrates them by hand. RUNBOOK "Schránka Doplnit".
// A submission stays on the site's waiting list ("Čeká na zpracování", titles only) until it is marked sorted.
//   npm run doplneni                  new submissions only, then how many still wait to be sorted
//   npm run doplneni -- --zpracovano <id> …   mark these sorted (off the waiting list); "vse" = all of them
//   npm run doplneni -- --smazat      then delete from the inbox those already downloaded (their folder exists)
//   npm run doplneni -- --local --persist-to <dir> --kam <dir>   for testing: `wrangler dev`'s local storage, another folder
//   npm run doplneni -- --schranka <dir>   the inbox folder of an own server is on this computer
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Schranka } from '../brana/schranka.mjs';
import { RECORD_KINDS, oneLine } from '../brana/spolecne.js';

const WEB = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (name) => (args.includes(name) ? args[args.indexOf(name) + 1] : null);
const DOKUMENTY = opt('--kam') ?? join(WEB, '..', 'dokumenty');
const where = args.includes('--local') ? ['--local', ...(opt('--persist-to') ? ['--persist-to', opt('--persist-to')] : [])] : ['--remote'];
const ID = /^\d{8}-\d{6}-[0-9a-f]{6}$/;
const FILE_KEY = /^soubor:\d{8}-\d{6}-[0-9a-f]{6}:\d{1,2}$/;
const win = process.platform === 'win32';

const webJson = join(WEB, '..', 'data', 'web.json');
const web = existsSync(webJson) ? JSON.parse(readFileSync(webJson, 'utf8').replace(/^\uFEFF/, '')) : {};

function wrangler(cmd, { binary = false } = {}) {
  const all = ['--yes', 'wrangler@4', 'kv', 'key', ...cmd, '--binding', 'DOPLNENI', ...where];
  // Windows runs npx through cmd: one command line, arguments quoted where cmd would split them.
  const how = { cwd: WEB, maxBuffer: 64 * 1024 * 1024 };
  const r = win
    ? spawnSync(['npx', ...all.map((a) => (/[\s&|<>^]/.test(a) ? `"${a}"` : a))].join(' '), { ...how, shell: true })
    : spawnSync('npx', all, how);
  if (r.status !== 0) {
    console.error(`wrangler kv key ${cmd[0]} selhal:\n${r.stderr?.toString() ?? r.error}`);
    process.exit(1);
  }
  return binary ? r.stdout : r.stdout.toString('utf8');
}
const cloudflare = {
  name: 'z Cloudflare',
  list: (prefix) => {
    const out = wrangler(['list', '--prefix', prefix]);
    return JSON.parse(out.slice(out.indexOf('[')));
  },
  text: (key) => wrangler(['get', key, '--text']),
  bytes: (key) => wrangler(['get', key], { binary: true }),
  put: (key, value) => wrangler(['put', key, value]),
  delete: (key) => wrangler(['delete', key]),
};

/** The inbox of an own server: brana/schranka.mjs run there over ssh. Keys and values are checked, nothing needs quoting. */
function overSsh({ ssh, cesta = '/opt/rodokmen', schranka = '/var/lib/rodokmen' } = {}) {
  if (!/^[A-Za-z0-9_][A-Za-z0-9_.@-]*$/.test(ssh ?? '') || ![cesta, schranka].every((p) => /^\/[A-Za-z0-9_./-]+$/.test(p))) {
    console.error('CHYBA: v data/web.json chybí "server": {"adresa": "https://…", "ssh": "rodokmen@server", "cesta": "/opt/rodokmen", "schranka": "/var/lib/rodokmen"} (cesty bez mezer).');
    process.exit(1);
  }
  const run = (...cmd) => {
    if (!cmd.every((a) => /^[A-Za-z0-9:_-]+$/.test(a))) throw new Error('nečekaný znak v klíči schránky');
    const r = spawnSync('ssh', ['-T', ssh, 'node', `${cesta}/brana/schranka.mjs`, schranka, ...cmd], { maxBuffer: 64 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe'] });
    if (r.status !== 0) {
      console.error(`Schránka na serveru (${ssh}): ${cmd[0]} selhal:\n${r.stderr?.toString() || r.error}`);
      process.exit(1);
    }
    return r.stdout;
  };
  return { name: 'ze serveru', list: (prefix) => JSON.parse(run('list', prefix)), text: (key) => run('get', key).toString('utf8'),
    bytes: (key) => run('get', key), put: (key, value) => run('put', key, value), delete: (key) => run('delete', key) };
}
async function inFolder(dir) {
  if (!existsSync(join(dir, 'kv'))) {   // open() would make it, and a mistyped folder would look like an empty inbox
    console.error(`CHYBA: ve složce ${dir} není schránka (chybí v ní složka kv). Zkontroluj cestu za --schranka.`);
    process.exit(1);
  }
  const s = await new Schranka(dir).open();
  return { name: 'ze schránky', list: async (prefix) => (await s.list({ prefix })).keys, text: (key) => s.get(key),
    bytes: (key) => s.get(key, 'bytes'), put: (key, value) => s.put(key, value), delete: (key) => s.delete(key) };
}
const kv = opt('--schranka') ? await inFolder(opt('--schranka'))
  : web.hosting === 'node' && !args.includes('--local') ? overSsh(web.server) : cloudflare;
const list = async (prefix) => (await kv.list(prefix)).map((k) => k.name).filter((n) => n.startsWith(prefix));

// The sender is the "Kdo jsi?" viewer id; its first name comes from the export (older submissions typed a name).
const SITE = join(WEB, 'src', 'data', 'site.json');
const viewers = new Map(existsSync(SITE) ? JSON.parse(readFileSync(SITE, 'utf8')).viewers.map((v) => [v.id, v.given]) : []);
const sender = (m) => (m.od ? `${viewers.get(m.od) ?? '?'} (${m.od})` : m.jmeno || 'bez jména');

const day = new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Prague' });
const mb = (n) => (n < 1048576 ? `${Math.max(1, Math.round(n / 1024))} kB` : `${(n / 1048576).toLocaleString('cs-CZ', { maximumFractionDigits: 1 })} MB`);
const when = (iso) => new Date(iso).toLocaleString('cs-CZ', { timeZone: 'Europe/Prague', dateStyle: 'medium', timeStyle: 'short' });

function letter(m, saved) {
  const z = m.zaznam;
  const rows = [
    ['Číslo', m.id], ['Přišlo', `${when(m.prislo)} (pražský čas)`], ['Stránka', m.stranka],
    ['Nový záznam', z && (RECORD_KINDS[z.druh] ?? '?')], ['Týká se', m.tyka_se],
    ['Kdy', z?.kdy], ['Kde', z?.kde], ['Kdo další', z?.lide], ['Odkud to ví', z?.pramen],
    ['Od', m.od ? `${sender(m)}, vybráno v „Kdo jsi?“, neověřeno` : sender(m)], ['Čí je', m.vztah], ['Kontakt', m.kontakt],
    ['Soubory', saved.map((s) => `${s.file} (${s.nazev || 'bez názvu'}, ${mb(s.velikost)})`).join('; ')],
    ['Zařízení', `${m.zarizeni} (stejné číslo = stejný telefon nebo počítač)`],
  ].filter(([, v]) => v).map(([k, v]) => [k, oneLine(v)]);
  return `Doplnění z rodinného webu\n\n${rows.map(([k, v]) => `${k}: ${v}`).join('\n')}\n\n---\n\n${m.text || '(bez textu)'}\n`;
}

const done = new Set((await list('stazeno:')).map((k) => k.slice('stazeno:'.length)));
const fresh = (await list('zprava:')).map((k) => k.slice('zprava:'.length)).filter((id) => ID.test(id) && !done.has(id));
const folder = join(DOKUMENTY, `${day}_doplneni`);
let taken = 0;
for (const id of fresh) {
  let m = null;
  try { m = JSON.parse(await kv.text(`zprava:${id}`)); } catch { /* reported below */ }
  if (!m || typeof m !== 'object') {   // one damaged message must not stop the others
    console.warn(`POZOR: zpráva ${id} je poškozená, přeskočena`);
    continue;
  }
  const out = join(folder, id);
  mkdirSync(out, { recursive: true });
  const saved = [];
  for (const [i, f] of (Array.isArray(m.soubory) ? m.soubory : []).entries()) {
    if (!FILE_KEY.test(f.klic)) throw new Error(`neočekávaný klíč souboru: ${f.klic}`);
    const ext = /^(jpg|png|heic|pdf)$/.test(f.pripona) ? f.pripona : 'bin';
    const file = `${ext === 'pdf' ? 'dokument' : 'foto'}-${i + 1}.${ext}`;
    const bytes = await kv.bytes(f.klic);
    if (bytes.length !== f.velikost) console.warn(`POZOR: ${id}/${file} má ${bytes.length} B, čekáno ${f.velikost} B`);
    writeFileSync(join(out, file), bytes);
    saved.push({ ...f, file });
  }
  writeFileSync(join(out, 'zprava.txt'), letter(m, saved), 'utf8');
  await kv.put(`stazeno:${id}`, day);
  taken++;
  console.log(`${relative(join(WEB, '..'), out)}  ${sender(m)}: ${m.zaznam ? 'nový záznam, ' : ''}${oneLine(m.tyka_se) || m.stranka}${saved.length ? `, ${saved.length} soubor(y)` : ''}`);
}
console.log(taken ? `Staženo nových doplnění: ${taken}.` : 'Nic nového.');

if (args.includes('--zpracovano')) {
  const asked = args.slice(args.indexOf('--zpracovano') + 1).filter((a) => !a.startsWith('--'));
  const waiting = (await list('cek:')).map((k) => k.slice('cek:'.length));
  const ids = asked.includes('vse') ? waiting : asked.filter((id) => ID.test(id) && waiting.includes(id));
  for (const id of asked) if (id !== 'vse' && !ids.includes(id)) console.warn(`POZOR: ${id} na seznamu nečeká.`);
  for (const id of ids) await kv.delete(`cek:${id}`);
  console.log(`Označeno jako zpracované: ${ids.length}.`);
}
const still = (await list('cek:')).length;
console.log(still ? `Na webu čeká na zpracování: ${still} (po zařazení: npm run doplneni -- --zpracovano <číslo>).` : 'Na webu nic nečeká na zpracování.');

if (args.includes('--smazat')) {
  const local = new Set(existsSync(DOKUMENTY) ? readdirSync(DOKUMENTY).filter((d) => d.endsWith('_doplneni'))
    .flatMap((d) => readdirSync(join(DOKUMENTY, d)).filter((id) => existsSync(join(DOKUMENTY, d, id, 'zprava.txt')))) : []);
  const gone = [...done, ...fresh].filter((id) => ID.test(id) && local.has(id));
  for (const id of gone) {
    for (const key of [...await list(`soubor:${id}:`), `zprava:${id}`, `stazeno:${id}`]) await kv.delete(key);
  }
  console.log(`Smazáno ${kv.name}: ${gone.length} (kopie zůstávají v dokumenty/).`);
}
