import { test } from 'node:test';
import assert from 'node:assert/strict';
import { safeUrl } from './safe-url.ts';

test('web pages, e-mail and addresses on this site stay links', () => {
  for (const u of ['https://aron.example/apu/1?a=b:c', 'http://x.cz', 'HTTPS://x.cz', 'mailto:a@b.cz', '/osoba/jan-novak-1890/', '#pramen', '?rok=1890', 'kap/2:3']) assert.equal(safeUrl(u), u);
});

test('anything that could run is dropped', () => {
  for (const u of ['javascript:alert`1`', 'JavaScript:x', ' javascript:x', 'java\nscript:x', '\u0001javascript:x', 'data:text/html,<script>', 'vbscript:x', 'file:///c:/x', '', null, undefined]) assert.equal(safeUrl(u), '');
});
