// The family gate on an own server (web.json "hosting": "node"): plain Node, no packages. It runs the same worker.js as
// Cloudflare and gives it what Cloudflare would: the built site (ASSETS = files of dist/), the Doplnit inbox
// (DOPLNENI = brana/schranka.mjs) and the settings. It listens on 127.0.0.1 only; https is the job of the web server in
// front of it (brana-nginx.sablona.conf). `npm run pripravit-server` packs everything; RUNBOOK "Vlastní server s Doplnit".
//
// Settings: nastaveni.json next to this file ({adresa, otazka, otisk}, written by the packing script), or the
// environment, which wins: ADRESA, RODINA_OTAZKA, RODINA_OTISK, RODINA_VSTUP, RODINA_KLIC, PORT (8080), HOST, WEB (dist/),
// SCHRANKA (folder of the inbox), SCHRANKA_MB (2048: a fuller inbox takes nothing more), ZA_PROXY=1 (the visitor's
// address is in X-Real-IP; only behind a proxy that always sets it). The key that signs the cookies is made on the first
// start and kept in SCHRANKA/klic; deleting that file and restarting logs everyone out.
import { randomBytes } from 'node:crypto';
import { createReadStream, existsSync, readFileSync, realpathSync, watchFile } from 'node:fs';
import { readFile, stat, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { dirname, extname, join, resolve, sep } from 'node:path';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { fileURLToPath } from 'node:url';
import worker, { visitor } from './worker.js';
import { LIMITS } from './spolecne.js';
import { Schranka } from './schranka.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const MB = 1024 * 1024;
const TYPES = { html: 'text/html; charset=utf-8', css: 'text/css; charset=utf-8', js: 'text/javascript; charset=utf-8',
  mjs: 'text/javascript; charset=utf-8', json: 'application/json; charset=utf-8', webmanifest: 'application/manifest+json',
  txt: 'text/plain; charset=utf-8', xml: 'application/xml; charset=utf-8', svg: 'image/svg+xml', jpg: 'image/jpeg', jpeg: 'image/jpeg',
  png: 'image/png', webp: 'image/webp', avif: 'image/avif', gif: 'image/gif', ico: 'image/x-icon', woff2: 'font/woff2',
  mp4: 'video/mp4', webm: 'video/webm', mp3: 'audio/mpeg', pdf: 'application/pdf', wasm: 'application/wasm' };

/* ---------------------------------------------------------------- ASSETS: files of dist/ */
export function assets(root) {
  const base = realpathSync(resolve(root));
  const file = async (path) => {
    const s = await stat(path).catch(() => null);
    return s && { path, s };
  };
  async function answer(request, found, status = 200) {
    const { path, s } = found;
    const etag = `"${s.size.toString(16)}-${Math.trunc(s.mtimeMs).toString(16)}"`;
    const headers = new Headers({
      'content-type': TYPES[extname(path).slice(1).toLowerCase()] ?? 'application/octet-stream',
      'content-length': String(s.size), etag, 'x-content-type-options': 'nosniff',
      'cache-control': path.startsWith(join(base, '_astro') + sep) ? 'public, max-age=31536000, immutable' : 'public, max-age=0, must-revalidate',
    });
    if (status === 200) {
      headers.set('accept-ranges', 'bytes');
      // nginx weakens the tag (W/) when it compresses the answer
      const known = (request.headers.get('if-none-match') ?? '').split(',').map((t) => t.trim().replace(/^W\//, ''));
      if (known.includes(etag)) { headers.delete('content-length'); return new Response(null, { status: 304, headers }); }
    }
    let part = {};
    const range = status === 200 && !request.headers.has('if-range') && /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range') ?? '');
    if (range && (range[1] || range[2])) {
      const start = range[1] ? Number(range[1]) : Math.max(0, s.size - Number(range[2]));
      const end = range[1] && range[2] ? Math.min(Number(range[2]), s.size - 1) : s.size - 1;
      if (start > end) return new Response(null, { status: 416, headers: { 'content-range': `bytes */${s.size}` } });
      part = { start, end };
      status = 206;
      headers.set('content-range', `bytes ${start}-${end}/${s.size}`);
      headers.set('content-length', String(end - start + 1));
    }
    const body = request.method === 'HEAD' || !s.size ? null : Readable.toWeb(createReadStream(path, part));
    return new Response(body, { status, headers });
  }
  return {
    async fetch(request) {
      const url = new URL(request.url);
      const notFound = async () => {
        const f = await file(join(base, '404.html'));
        return f ? answer(request, f, 404) : new Response('404', { status: 404 });
      };
      if (request.method !== 'GET' && request.method !== 'HEAD') return new Response('Method not allowed', { status: 405, headers: { allow: 'GET, HEAD' } });
      let path;
      try { path = decodeURIComponent(url.pathname); } catch { return notFound(); }
      const parts = path.split('/').filter(Boolean);
      // no hidden files (dist/.htaccess holds the answer's fingerprint), no way out of dist/, no Windows drive or stream
      if (/[\\:\0]/.test(path) || parts.some((p) => p.startsWith('.'))) return notFound();
      let f = await file(join(base, ...parts));
      if (f?.s.isDirectory()) {
        if (!path.endsWith('/')) return new Response(null, { status: 307, headers: { location: `/${url.pathname.replace(/^\/+/, '')}/${url.search}` } });
        f = await file(join(f.path, 'index.html'));
      } else if (path.endsWith('/')) f = null;
      if (!f?.s.isFile()) return notFound();
      const real = realpathSync(f.path);   // a symlink must not lead out of dist/ either
      return real.startsWith(base + sep) ? answer(request, f) : notFound();
    },
  };
}

/* ---------------------------------------------------------------- guessing the answer: 10 tries a minute per address */
export function counter({ max = 10, ms = 60_000, size = 10_000 } = {}) {
  const seen = new Map();
  return (who, now = Date.now()) => {
    let r = seen.get(who);
    if (!r || r.end <= now) {
      if (seen.size >= size) for (const [k, v] of seen) if (v.end <= now || seen.size >= size) seen.delete(k);
      seen.delete(who);
      seen.set(who, r = { n: 0, end: now + ms });
    }
    return ++r.n <= max;
  };
}
/** One home = one IPv4 address, or one /64 of IPv6. */
export function address(req, behindProxy) {
  const ip = String((behindProxy && req.headers['x-real-ip']) || req.socket.remoteAddress || '').trim().replace(/^::ffff:(?=\d+\.)/i, '');
  if (!ip.includes(':')) return ip;
  const [a, b] = ip.toLowerCase().split('::');
  const head = a ? a.split(':') : [];
  const tail = b ? b.split(':') : [];
  const full = b === undefined ? head : [...head, ...Array(Math.max(0, 8 - head.length - tail.length)).fill('0'), ...tail];
  return full.slice(0, 4).map((x) => x.replace(/^0+(?=.)/, '')).join(':');
}

/* ---------------------------------------------------------------- the server */
const PASS = ['accept', 'accept-language', 'content-type', 'content-length', 'cookie', 'if-none-match', 'if-range', 'origin', 'range', 'user-agent'];
const text = (status, message, headers = {}) => new Response(message, { status, headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store', ...headers } });

export function site({ origin, env, inbox, maxBytes = 2048 * MB, behindProxy = false, log = console }) {
  const mayTry = counter();
  async function handle(req) {
    if (!req.url.startsWith('/')) return text(400, 'Bad request');
    if (!['GET', 'HEAD', 'POST'].includes(req.method)) return text(405, 'Method not allowed', { allow: 'GET, HEAD, POST' });
    const post = req.method === 'POST';
    const url = new URL(origin + req.url);   // joined as text: "//other.site" stays a path here
    const login = url.pathname === '/prihlaseni';
    if (post) {
      const size = Number(req.headers['content-length']);
      if (!Number.isInteger(size)) return text(411, 'Length required');
      if (size > (login ? 16 * 1024 : LIMITS.totalBytes + 2 * MB)) return text(413, 'Odeslaná data jsou moc velká.');
      if (login && !mayTry(address(req, behindProxy))) return text(429, 'Příliš mnoho pokusů. Zkuste to za minutu.', { 'retry-after': '60' });
    }
    const headers = new Headers();
    for (const h of PASS) if (req.headers[h] !== undefined) headers.set(h, req.headers[h]);
    if (post && /^(\/(sk|en))?\/doplnit\/$/.test(url.pathname) && await visitor(new Request(url, { headers }), env)) return contribution(req, url, headers);
    return worker.fetch(new Request(url, { method: req.method, headers, ...(login && post ? { body: Readable.toWeb(req), duplex: 'half' } : {}) }), env);
  }
  // Doplnit from a logged-in device: at most three bodies in memory, and the worker takes them one by one, so parallel
  // uploads can neither slip past its hourly and daily limits nor past the ceiling of the inbox.
  let bodies = 0;
  let last = Promise.resolve();
  async function contribution(req, url, headers) {
    if (bodies >= 3) return text(503, 'Právě se ukládají jiné příspěvky. Zkuste to prosím za minutu znovu.', { 'retry-after': '60' });
    bodies += 1;
    try {
      const parts = [];
      for await (const part of req) parts.push(part);
      const turn = last.then(async () => {
        const full = await inbox.sweep() > maxBytes - LIMITS.totalBytes;
        if (full) log.error('Schránka Doplnit je plná (SCHRANKA_MB): stáhni ji a spusť npm run doplneni -- --smazat.');
        return worker.fetch(new Request(url, { method: 'POST', headers, body: Buffer.concat(parts) }), full ? { ...env, DOPLNENI: undefined } : env);
      });
      last = turn.catch(() => {});
      return await turn;
    } finally { bodies -= 1; }
  }
  async function answer(req, res) {
    let r;
    try { r = await handle(req); } catch (e) {
      log.error(`Chyba brány: ${e.stack ?? e}`);   // never the address: /vstup/<code> would end up in the log
      r = text(500, 'Něco se nepovedlo. Zkuste to prosím znovu.');
    }
    const headers = {};
    for (const [k, v] of r.headers) if (k !== 'set-cookie') headers[k] = v;
    const cookies = r.headers.getSetCookie();
    if (cookies.length) headers['set-cookie'] = cookies;
    // Refused before its body was read: let an ordinary body run out unread, so the visitor sees the answer and not a cut line.
    if (!req.complete) { if (Number(req.headers['content-length']) <= LIMITS.totalBytes + 2 * MB) req.resume(); else headers.connection = 'close'; }
    res.writeHead(r.status, headers);
    if (!r.body || req.method === 'HEAD') { await r.body?.cancel().catch(() => {}); res.end(); return; }
    await pipeline(Readable.fromWeb(r.body), res).catch(() => res.destroy());   // the visitor left in the middle
  }
  // An answer that cannot be sent ends its own connection, never the gate.
  return createServer((req, res) => { answer(req, res).catch((e) => { log.error(`Chyba brány: ${e.stack ?? e}`); res.destroy(); }); });
}

/** Settings from the environment and nastaveni.json; throws with a Czech message when the gate could not work. */
export async function settings(environment = process.env, file = join(HERE, 'nastaveni.json')) {
  const saved = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8').replace(/^\uFEFF/, '')) : {};
  const adresa = environment.ADRESA || saved.adresa;
  let origin;
  try { origin = new URL(adresa); } catch { throw new Error('Chybí adresa webu (web.json "server": {"adresa": "https://…"} nebo ADRESA).'); }
  // The login cookie is Secure: over plain http the browser would drop it and nobody would get in.
  if (origin.protocol !== 'https:' && !['localhost', '127.0.0.1'].includes(origin.hostname)) throw new Error(`Adresa ${origin.origin} musí být https.`);
  const inbox = await new Schranka(environment.SCHRANKA || join(HERE, '..', 'schranka')).open();
  let klic = environment.RODINA_KLIC;
  if (!klic) {
    const path = join(inbox.folder, 'klic');
    if (!existsSync(path)) await writeFile(path, randomBytes(48).toString('base64url'), { mode: 0o600, flag: 'wx' });
    klic = (await readFile(path, 'utf8')).trim();
  }
  if (klic.length < 32) throw new Error('RODINA_KLIC je moc krátký (nejméně 32 znaků).');
  const root = environment.WEB || join(HERE, '..', 'dist');
  if (!existsSync(join(root, 'index.html'))) throw new Error(`Ve složce ${root} není sestavený web.`);
  return {
    port: Number(environment.PORT || 8080), host: environment.HOST || '127.0.0.1',
    origin: origin.origin, inbox, behindProxy: environment.ZA_PROXY === '1', maxBytes: Number(environment.SCHRANKA_MB || 2048) * MB,
    env: { ASSETS: assets(root), DOPLNENI: inbox, RODINA_OTAZKA: environment.RODINA_OTAZKA || saved.otazka,
      RODINA_OTISK: environment.RODINA_OTISK || saved.otisk, RODINA_VSTUP: environment.RODINA_VSTUP || saved.vstup, RODINA_KLIC: klic },
  };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  let s;
  try { s = await settings(); } catch (e) { console.error(`CHYBA: ${e.message}`); process.exit(1); }
  await s.inbox.sweep();
  const server = site(s);
  server.on('error', (e) => { console.error(`CHYBA: ${e.message}`); process.exit(1); });
  server.listen(s.port, s.host, () => console.log(`Rodokmen běží na http://${s.host}:${server.address().port} pro ${s.origin}`));
  const stop = () => { server.close(() => process.exit(0)); setTimeout(() => process.exit(0), 5000).unref(); };
  for (const sig of ['SIGTERM', 'SIGINT']) process.on(sig, stop);
  // `npm run nasadit-server` writes this file last; systemd (Restart=always) then starts the gate with the new site.
  // A missing file is reported once at the start, with no time.
  watchFile(join(HERE, '..', 'nasazeno'), { interval: 5000 }, (now, before) => { if (now.mtimeMs && now.mtimeMs !== before.mtimeMs) stop(); });
}
