import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { safeUrl } from './safe-url.ts';

test('web pages, e-mail and addresses on this site stay links', () => {
  for (const u of ['https://aron.example/apu/1?a=b:c', 'http://x.cz', 'HTTPS://x.cz', 'mailto:a@b.cz', '/osoba/jan-novak-1890/', '#pramen', '?rok=1890', 'kap/2:3']) assert.equal(safeUrl(u), u);
});

test('anything that could run is dropped', () => {
  for (const u of ['javascript:alert`1`', 'JavaScript:x', ' javascript:x', 'java\nscript:x', '\u0001javascript:x', 'data:text/html,<script>', 'vbscript:x', 'file:///c:/x', '', null, undefined]) assert.equal(safeUrl(u), '');
});

test('every link whose address comes from the data goes through safeUrl', () => {
  const src = new URL('../', import.meta.url);
  const files = (readdirSync(src, { recursive: true }) as string[]).filter((f) => /\.(astro|ts)$/.test(f) && !/\.test\.ts$/.test(f));
  assert.ok(files.length > 50);
  for (const f of files) {
    const lines = readFileSync(new URL(f.replace(/\\/g, '/'), src), 'utf8').split('\n');
    lines.forEach((line, i) => {
      // `d.url`, `D.url` are the page's own addresses; the guard may stand on the line or up to two lines above it.
      if (/href=(\{|"\$\{(esc\()?)[^>]*\b(?![dD]\.url)\w+\.(url|odkaz|obrazek)\b/.test(line)) assert.match(lines.slice(Math.max(0, i - 2), i + 1).join('\n'), /safeUrl\(/, `${f}:${i + 1}`);
    });
  }
});
