// The own-server gate (brana/server.mjs, brana/schranka.mjs): a real HTTP server over a small dist/ and a real inbox
// folder, then the download script over the same folder. Run with `npm test`.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { request as raw } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import worker, { _reset } from './worker.js';
import { answerHash, deployed } from './spolecne.js';
import { address, settings, site } from './server.mjs';
import { Schranka } from './schranka.mjs';

const PNG = new Uint8Array([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 0, 1, 2, 255]);
async function start(t, extra = {}) {
  _reset();
  const dir = mkdtempSync(join(tmpdir(), 'brana-'));
  for (const d of ['dist/osoba/petr', 'dist/_astro']) mkdirSync(join(dir, d), { recursive: true });
  for (const [f, v] of Object.entries({ 'dist/index.html': '<h1>Domů</h1>', 'dist/osoba/petr/index.html': '<h1>Petr</h1>', 'dist/404.html': 'nenalezeno',
    'dist/.htaccess': 'otisk', 'dist/_astro/a.css': 'a{}', 'dist/favicon.svg': '<svg/>', 'tajne.txt': 'mimo web' })) writeFileSync(join(dir, f), v);
  const s = await settings({ ADRESA: 'https://rodokmen.example', WEB: join(dir, 'dist'), SCHRANKA: join(dir, 'schranka'),
    RODINA_OTAZKA: 'Jak se jmenoval pes?', RODINA_OTISK: await answerHash('Alík'), ...extra }, join(dir, 'neni.json'));
  const errors = [];
  const server = site({ ...s, log: { error: (m) => errors.push(m) } });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  t.after(() => { server.closeAllConnections(); server.close(); rmSync(dir, { recursive: true, force: true }); });
  const base = `http://127.0.0.1:${server.address().port}`;
  const go = (path, init = {}) => fetch(base + path, { redirect: 'manual', ...init });
  const login = (answer) => go('/prihlaseni', { method: 'POST', body: new URLSearchParams({ odpoved: answer, zpet: '/' }) });
  return { dir, base, go, login, inbox: s.inbox, errors, cookie: async () => (await login('alik')).headers.get('set-cookie').split(';')[0] };
}
/** A path exactly as written: fetch() would tidy up "..". */
const literal = (base, path, cookie) => new Promise((ok, fail) => {
  const u = new URL(base);
  raw({ host: u.hostname, port: u.port, path, headers: { cookie } }, (r) => { let b = ''; r.on('data', (d) => { b += d; }).on('end', () => ok({ status: r.statusCode, body: b })); }).on('error', fail).end();
});

test('own server: nothing without the login, the whole site with it, never a file outside dist/ or a hidden one', async (t) => {
  const w = await start(t);
  const shut = await w.go('/osoba/petr/');
  assert.equal(shut.status, 401);
  assert.doesNotMatch(await shut.text(), /Petr/);
  assert.equal((await w.go('/favicon.svg')).status, 200);
  const noPicture = await w.go('/dvere/pohlednice.webp');   // open to everyone, but missing: not the site's own 404 page
  assert.deepEqual([noPicture.status, await noPicture.text(), noPicture.headers.get('cache-control')], [404, 'Not found', 'no-store']);
  const c = await w.cookie();
  const page = await w.go('/osoba/petr/', { headers: { cookie: c } });
  assert.equal(page.status, 200);
  assert.match(await page.text(), /Petr/);
  assert.match(page.headers.get('cache-control'), /private/);
  assert.equal((await w.go('/osoba/petr/', { headers: { cookie: c, 'if-none-match': `W/${page.headers.get('etag')}` } })).status, 304);
  assert.equal((await w.go('/osoba/petr', { headers: { cookie: c } })).headers.get('location'), '/osoba/petr/');
  const part = await w.go('/_astro/a.css', { headers: { cookie: c, range: 'bytes=1-' } });
  assert.deepEqual([part.status, await part.text(), part.headers.get('content-range')], [206, '{}', 'bytes 1-2/3']);
  for (const p of ['/.htaccess', '/../tajne.txt', '/%2e%2e/tajne.txt', '/%2e%2e%2ftajne.txt', '/..%5ctajne.txt', '/%2ehtaccess', '/index.html/']) {
    const r = await literal(w.base, p, c);
    assert.deepEqual([p, r.status, r.body], [p, 404, 'nenalezeno']);
  }
  assert.equal((await w.go('//cizi.example/x', { headers: { cookie: c } })).status, 404);
});

test('own server: Doplnit lands in the folder, outlives a restart and npm run doplneni sorts it out', async (t) => {
  const w = await start(t);
  const c = await w.cookie();
  const send = (headers, text = 'Strýc hrál na harmoniku.') => {
    const fd = new FormData();
    for (const [k, v] of Object.entries({ stranka: '/osoba/petr/', tyka_se: 'Petr', od: '', text })) fd.append(k, v);
    fd.append('soubory', new File([PNG], 'fotka.png'));
    return w.go('/doplnit/', { method: 'POST', body: fd, headers });
  };
  assert.equal((await send({})).status, 401);
  assert.equal((await send({ cookie: c, origin: 'https://cizi.example' })).status, 403);
  assert.deepEqual((await w.inbox.list()).keys, []);
  assert.equal((await send({ cookie: c, origin: 'https://rodokmen.example' })).status, 303);

  const again = await new Schranka(w.inbox.folder).open();
  assert.ok(!JSON.stringify((await again.list({ prefix: 'cek:' })).keys[0].metadata).includes('Petr'));   // the list shows nothing the sender typed
  const waiting = await (await w.go('/doplnit/cekaji.json', { headers: { cookie: c } })).json();
  assert.deepEqual([waiting.length, waiting[0].tyka_se, waiting[0].zaznam, waiting[0].soubory], [1, undefined, false, 1]);

  const script = fileURLToPath(new URL('../scripts/doplneni.mjs', import.meta.url));
  const run = (...a) => spawnSync(process.execPath, [script, '--schranka', w.inbox.folder, '--kam', join(w.dir, 'dokumenty'), ...a], { encoding: 'utf8' });
  await w.inbox.put('zprava:20250101-000000-000000', 'null');   // a damaged message must not stop the others
  const first = run();
  assert.match(first.stderr, /20250101-000000-000000 je poškozená/);
  await w.inbox.delete('zprava:20250101-000000-000000');
  assert.match(first.stdout, /Staženo nových doplnění: 1\./, first.stderr);
  const day = join(w.dir, 'dokumenty', readdirSync(join(w.dir, 'dokumenty'))[0]);
  const got = join(day, readdirSync(day)[0]);
  assert.deepEqual([...readFileSync(join(got, 'foto-1.png'))], [...PNG]);
  assert.match(readFileSync(join(got, 'zprava.txt'), 'utf8'), /Strýc hrál na harmoniku\./);
  assert.match(run('--zpracovano', 'vse', '--smazat').stdout, /Smazáno ze schránky: 1/);
  assert.deepEqual((await w.inbox.list()).keys.filter((k) => !k.name.startsWith('limit:')), []);
  const wrong = spawnSync(process.execPath, [script, '--schranka', w.inbox.kv], { encoding: 'utf8' });   // one level too deep
  assert.deepEqual([wrong.status, existsSync(join(w.inbox.kv, 'kv'))], [1, false]);
  assert.match(wrong.stderr, /není schránka/);
});

test('own server: nginx lets photos through in every language', () => {
  const conf = readFileSync(new URL('../brana-nginx.sablona.conf', import.meta.url), 'utf8');
  const photos = new RegExp(conf.match(/location ~ (\S+) \{ client_max_body_size 27m/)[1]);
  assert.deepEqual(['/doplnit/', '/sk/doplnit/', '/en/doplnit/', '/de/doplnit/'].map((p) => photos.test(p)), [true, true, true, false]);
});

test('own server: a missing open file leaves nothing open', async () => {
  _reset();
  let cancelled = 0;
  const ASSETS = { fetch: async () => new Response(new ReadableStream({ cancel() { cancelled += 1; } }), { status: 404 }) };
  assert.equal((await worker.fetch(new Request('https://rodokmen.example/dvere/pohlednice.webp'), { ASSETS })).status, 404);
  assert.equal(cancelled, 1);
});

test('own server: the inbox command answers through a linked folder too', async (t) => {
  const w = await start(t);
  symlinkSync(fileURLToPath(new URL('.', import.meta.url)), join(w.dir, 'odkaz'), 'junction');
  const r = spawnSync(process.execPath, [join(w.dir, 'odkaz', 'schranka.mjs'), w.inbox.folder, 'list', 'cek:'], { encoding: 'utf8' });
  assert.deepEqual([r.status, r.stdout.trim()], [0, '[]'], r.stderr);
});

test('own server: the form of every language is saved', async (t) => {
  const w = await start(t);
  const c = await w.cookie();
  for (const path of ['/sk/doplnit/', '/en/doplnit/']) {
    assert.equal((await w.go(path, { method: 'POST', headers: { cookie: c }, body: new URLSearchParams({ text: 'x' }) })).status, 303, path);
  }
  assert.equal((await w.inbox.list({ prefix: 'cek:' })).keys.length, 2);
});

test('own server: parallel contributions keep the hourly limit and a crowd is turned away', async (t) => {
  const w = await start(t);
  const c = await w.cookie();
  const send = () => w.go('/doplnit/', { method: 'POST', headers: { cookie: c }, body: new URLSearchParams({ text: 'x' }) });
  const seen = [];
  for (let i = 0; i < 3; i++) seen.push(...(await Promise.all([send(), send(), send()])).map((r) => r.status));
  assert.deepEqual([seen.filter((s) => s === 303).length, seen.filter((s) => s === 429).length], [5, 4]);
  // three announced bodies that never come, then one more
  const u = new URL(w.base);
  const open = [1, 2, 3].map(() => { const r = raw({ host: u.hostname, port: u.port, path: '/doplnit/', method: 'POST', headers: { cookie: c, 'content-length': 100 } }); r.on('error', () => {}); r.flushHeaders(); return r; });
  await new Promise((ok) => setTimeout(ok, 300));
  assert.equal((await send()).status, 503);
  open.forEach((r) => r.destroy());
  await new Promise((ok) => setTimeout(ok, 300));
  assert.equal((await send()).status, 429);
});

test('own server: guessing is stopped per address, the inbox has a ceiling, expired keys go, the settings are checked', async (t) => {
  const w = await start(t, { SCHRANKA_MB: '1', ZA_PROXY: '1' });
  const c = await w.cookie();
  const from = (ip) => w.go('/prihlaseni', { method: 'POST', headers: { 'x-real-ip': ip, 'content-type': 'application/x-www-form-urlencoded' }, body: 'odpoved=alik' });
  for (let i = 0; i < 10; i++) assert.equal((await from('203.0.113.7')).status, 303);
  assert.equal((await from('203.0.113.7')).status, 429);
  assert.equal((await from('203.0.113.8')).status, 303);
  for (const zpet of ['/%01', '/%C4%8D', '/%7F']) {   // a control character in the address must not end the gate
    const r = await w.go('/prihlaseni', { method: 'POST', headers: { 'x-real-ip': '203.0.113.9', 'content-type': 'application/x-www-form-urlencoded' }, body: `odpoved=alik&zpet=${zpet}` });
    assert.deepEqual([r.status, r.headers.get('location')], [303, '/']);
  }
  assert.equal((await w.go('/doplnit/', { method: 'POST', body: new URLSearchParams({ text: 'x' }) })).status, 401);
  assert.equal(w.errors.length, 0);   // nobody walks the inbox without a login
  assert.equal(address({ headers: { 'x-real-ip': '1.2.3.4' }, socket: { remoteAddress: '::ffff:10.0.0.1' } }, false), '10.0.0.1');
  assert.equal(address({ headers: { 'x-real-ip': '2001:db8::1' } }, true), address({ headers: { 'x-real-ip': '2001:db8:0:0:5::9' } }, true));

  const full = await w.go('/doplnit/', { method: 'POST', headers: { cookie: c }, body: new URLSearchParams({ text: 'x' }) });
  assert.equal(full.status, 503);
  assert.equal(w.errors.length, 1);
  await w.inbox.put('limit:a', '1', { expirationTtl: -1 });
  assert.equal(await w.inbox.get('limit:a'), null);
  await w.inbox.sweep();
  assert.deepEqual(readdirSync(w.inbox.kv), []);
  await assert.rejects(() => w.inbox.get('../klic'), /neplatný/);
  await assert.rejects(() => settings({ ADRESA: 'http://rodokmen.example' }, 'neni.json'), /https/);
});

test('own server: the program as deployed keeps running, keeps its cookie key and ends after a new deployment', async (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'brana-'));
  for (const d of ['brana', 'dist']) mkdirSync(join(dir, d));
  for (const f of readdirSync(new URL('.', import.meta.url)).filter(deployed)) cpSync(fileURLToPath(new URL(f, import.meta.url)), join(dir, 'brana', f));
  writeFileSync(join(dir, 'package.json'), '{"type":"module"}');
  writeFileSync(join(dir, 'dist', 'index.html'), '<h1>Domů</h1>');
  writeFileSync(join(dir, 'brana', 'nastaveni.json'), JSON.stringify({ adresa: 'https://rodokmen.example', otazka: 'Pes?', otisk: await answerHash('Alík') }));
  const p = spawn(process.execPath, [join(dir, 'brana', 'server.mjs')], { env: { ...process.env, PORT: '0' }, stdio: ['ignore', 'pipe', 'inherit'] });
  t.after(() => { p.kill(); rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); });
  const ended = new Promise((ok) => p.on('exit', ok));
  const url = (await new Promise((ok) => p.stdout.once('data', (d) => ok(String(d))))).match(/http:\S+/)[0];
  await new Promise((ok) => setTimeout(ok, 700));
  assert.equal((await fetch(url)).status, 401);
  assert.equal(readFileSync(join(dir, 'schranka', 'klic'), 'utf8').length, 64);
  writeFileSync(join(dir, 'nasazeno'), 'ted');
  assert.equal(await ended, 0);
});
