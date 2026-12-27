// The Doplnit inbox on an own server: a folder that answers like the Cloudflare KV namespace the gate expects
// (get, put, list, delete, metadata, expirationTtl). brana/server.mjs gives it to the unchanged worker.js as DOPLNENI;
// scripts/doplneni.mjs reads it, on the server itself or over ssh through the commands at the end of this file:
//   node schranka.mjs <folder> list <prefix> | get <key> | put <key> <value> | delete <key>
// One key = <key>.data (the value) and, when it has any, <key>.meta (JSON: metadata, konec = expiry in ms). A value is
// written to a temporary file, flushed and renamed, so a reader or a power cut never meets half of it.
import { randomBytes } from 'node:crypto';
import { realpathSync } from 'node:fs';
import { mkdir, open, readFile, readdir, rename, rm, stat } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const KEY = /^[A-Za-z0-9_][A-Za-z0-9:_-]{0,199}$/;
const PREFIX = /^[A-Za-z0-9:_-]{0,200}$/;
const TMP = '.tmp-';
const missing = (e) => { if (e.code !== 'ENOENT') throw e; return null; };

/** Was this file started as the program? Node resolves symlinks in import.meta.url but not in argv[1]. */
export function started(url) {
  try { return realpathSync(process.argv[1]) === realpathSync(fileURLToPath(url)); } catch { return false; }
}

export class Schranka {
  constructor(folder) { this.folder = resolve(folder); this.kv = join(this.folder, 'kv'); }

  async open() { await mkdir(this.kv, { recursive: true, mode: 0o700 }); return this; }

  path(key, ext) {
    if (!KEY.test(key)) throw new Error('neplatný klíč schránky');
    return join(this.kv, `${encodeURIComponent(key)}.${ext}`);
  }

  async write(path, value) {
    const tmp = join(this.kv, `${TMP}${randomBytes(8).toString('hex')}`);
    const f = await open(tmp, 'wx', 0o600);
    try { await f.writeFile(value); await f.sync(); } finally { await f.close(); }
    try { await rename(tmp, path); } catch (e) { await rm(tmp, { force: true }); throw e; }
  }

  async meta(key) {
    const t = await readFile(this.path(key, 'meta'), 'utf8').catch(missing);
    return t ? JSON.parse(t) : {};
  }

  async get(key, type = 'text') {
    if ((await this.meta(key)).konec <= Date.now()) return null;
    const b = await readFile(this.path(key, 'data')).catch(missing);
    return b === null || type === 'bytes' ? b : b.toString('utf8');
  }

  async put(key, value, { metadata, expirationTtl } = {}) {
    // The metadata goes first: a key exists from the moment its .data does.
    if (metadata || expirationTtl) {
      await this.write(this.path(key, 'meta'), JSON.stringify({ metadata, konec: expirationTtl ? Date.now() + expirationTtl * 1000 : undefined }));
    } else await rm(this.path(key, 'meta'), { force: true });
    await this.write(this.path(key, 'data'), value);
  }

  async delete(key) {
    await rm(this.path(key, 'data'), { force: true });
    await rm(this.path(key, 'meta'), { force: true });
  }

  async list({ prefix = '' } = {}) {
    if (!PREFIX.test(prefix)) throw new Error('neplatný začátek klíče');
    const keys = [];
    for (const f of (await readdir(this.kv)).sort()) {
      if (!f.endsWith('.data')) continue;
      const name = decodeURIComponent(f.slice(0, -'.data'.length));
      if (!name.startsWith(prefix)) continue;
      const m = await this.meta(name);
      if (!(m.konec <= Date.now())) keys.push({ name, metadata: m.metadata });
    }
    return { list_complete: true, keys };
  }

  /** Bytes the inbox holds; expired keys and temporary files older than an hour are removed on the way. */
  async sweep() {
    let bytes = 0;
    for (const f of await readdir(this.kv)) {
      const path = join(this.kv, f);
      const s = await stat(path).catch(missing);
      if (!s) continue;
      if (f.startsWith(TMP)) { if (Date.now() - s.mtimeMs > 3600e3) await rm(path, { force: true }); continue; }
      if (f.endsWith('.data')) {
        const key = decodeURIComponent(f.slice(0, -'.data'.length));
        if ((await this.meta(key)).konec <= Date.now()) { await this.delete(key); continue; }
      }
      bytes += s.size;
    }
    return bytes;
  }
}

if (started(import.meta.url)) {
  const [folder, cmd, key = '', value = ''] = process.argv.slice(2);
  if (!folder || !['list', 'get', 'put', 'delete'].includes(cmd)) {
    console.error('Použití: node schranka.mjs <složka> list <začátek> | get <klíč> | put <klíč> <hodnota> | delete <klíč>');
    process.exit(2);
  }
  const s = new Schranka(folder);
  if (cmd === 'list') console.log(JSON.stringify((await s.list({ prefix: key })).keys));
  else if (cmd === 'put') await s.put(key, value);
  else if (cmd === 'delete') await s.delete(key);
  else {
    const b = await s.get(key, 'bytes');
    if (b === null) { console.error(`Klíč ${key} ve schránce není.`); process.exitCode = 1; } else process.stdout.write(b);
  }
}
