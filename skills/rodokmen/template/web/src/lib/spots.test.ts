// `npm test`: the marked fields (data/pole_zapisu.json) still fit the texts and the scans they point into. A failure
// after correcting data/prepisy.json or cutting a scan again means: mark that entry again (web/RUNBOOK.md).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, sep } from 'node:path';
import { pathToFileURL } from 'node:url';
import { caption, findSpots, fittingFields, markSpots, spotsHtml, type Field, type Marked } from './spots.ts';
import { copyScans, imageSize, scanOf } from '../../scripts/scans.mjs';
import { esc, plainHtml, transcriptRows } from './plain.ts';

const root = new URL('../../../', import.meta.url);
const json = (f: string) => (existsSync(new URL(f, root)) ? JSON.parse(readFileSync(new URL(f, root), 'utf8').replace(/^\uFEFF/, '')) : {});
const marked: Record<string, Marked> = json('data/pole_zapisu.json');
const texts: Record<string, { cs: string; orig: string }> = json('data/prepisy.json');

if (!Object.keys(marked).length) test('marks fit', { skip: 'no marked fields in data/pole_zapisu.json' });

for (const [key, m] of Object.entries(marked)) {
  const scan = scanOf(root, `${key}.jpg`);
  test(`marks fit: ${key}`, { skip: !scan && 'no scan' }, () => {
    assert.ok(scan?.size && fittingFields(m, scan.size).length, 'the scan was cut to another shape');
    for (const col of ['cs', 'orig'] as const) {
      const text = texts[key]?.[col] ?? '';
      const want = m.fields.flatMap((f) => f[col].map((p) => `${f.id}: ${p}`));
      assert.equal(findSpots(text, m.fields, col).length, want.length, `a phrase is missing in ${col}: ${want.join(' | ')}`);
      const marks = markSpots(text, m.fields, col);
      const html = col === 'cs' ? plainHtml(marks, 'cs') : transcriptRows(marks).map(([k, v]) => { assert.doesNotMatch(k, /[\ue000-\uf8ff]/); return esc(v); }).join('');
      const out = spotsHtml(html, m.fields);
      assert.equal(out.split('class="spot"').length - 1, want.length);
      assert.doesNotMatch(out, /[\ue000-\uf8ff]/);
      if (col === 'cs') assert.equal(out.replace(/<[^>]+>/g, ''), plainHtml(text, 'cs').replace(/<[^>]+>/g, ''), 'the marks changed the reading');
    }
  });
}

const field = (id: string, cs: Field['cs'], orig: Field['orig'] = []): Field => ({ id, label: id, cs, orig, boxes: [[0, 0, 1, 1]] });

test('a spot survives the plain-language rewrites; an uncertain word in it is no second button', () => {
  const f = [field('dum', ['z čp. 7']), field('otec', [['Jan (?)', 1]], ['[Jan (?)]'])];
  const html = spotsHtml(plainHtml(markSpots('Jan (?), z čp. 7, a Jan (?).', f, 'cs'), 'cs'), f);
  assert.match(html, /data-f="dum">z domu č.\u00a07<\/span>/);
  assert.match(html, /data-f="otec"><span class="unsure">Jan<\/span><\/span>\.$/);
  assert.deepEqual(caption('x [Jan (?)]', f, 1), { words: 'Jan', unsure: true });
  assert.deepEqual(caption('corrected since', f, 1), { words: '', unsure: false });
});

test('a spot that starts at "čp." does not change how the house number reads', () => {
  for (const text of ['v čp. 7', 'V čp. 7', 'v domě čp. 7', 'Dům čp. 7', 'z čp. 7', 'na čp. 7', 'čp. 7']) {
    const f = [field('dum', ['čp. 7'])];
    const html = spotsHtml(plainHtml(markSpots(text, f, 'cs'), 'cs'), f);
    assert.match(html, /class="spot"/);
    assert.equal(html.replace(/<[^>]+>/g, ''), plainHtml(text, 'cs'));
  }
});

test('a changed phrase loses only its own spot; markup in a phrase stays text', () => {
  const f = [field('a', ['<b>Jan</b>']), field('b', ['Holice'])];
  assert.equal(findSpots('<b>Jan</b> z Holic', f, 'cs').length, 1);
  const html = spotsHtml(plainHtml(markSpots('<b>Jan</b> z Holic', f, 'cs'), 'cs'), f);
  assert.match(html, /data-f="a">&lt;b&gt;Jan&lt;\/b&gt;<\/span> z Holic$/);
  assert.equal(spotsHtml('\ue005x\uf8ff', []), '\ue005x\uf8ff');
});

const sof = (w: number, h: number, marker = 0xc0) => [0xff, marker, 0, 11, 8, h >> 8, h & 255, w >> 8, w & 255, 1, 1, 0x11, 0];
const jpeg = (...parts: number[][]) => Buffer.from([0xff, 0xd8, ...parts.flat()]);
const exif = (orientation: number) => [0xff, 0xe1, 0, 34, ...Buffer.from('Exif\0\0MM\0*\0\0\0\x08', 'latin1'),
  0, 1, 0x01, 0x12, 0, 3, 0, 0, 0, 1, 0, orientation, 0, 0, 0, 0, 0, 0];

test('image size: any JPEG frame, fill bytes, turned by EXIF, PNG named .jpg; a broken file is null', () => {
  const dir = mkdtempSync(join(tmpdir(), 'scans-'));
  const size = (b: Buffer) => { writeFileSync(join(dir, 'x.jpg'), b); return imageSize(pathToFileURL(join(dir, 'x.jpg'))); };
  assert.deepEqual(size(jpeg([0xff, 0xff], sof(300, 200, 0xc9))), [300, 200]);
  assert.deepEqual(size(jpeg(exif(6), sof(300, 200))), [200, 300]);
  assert.deepEqual(size(Buffer.from('89504e470d0a1a0a0000000d494844520000012c000000c8', 'hex')), [300, 200]);
  for (const bad of [jpeg(sof(300, 200)).subarray(0, 7), jpeg([0xff, 0xe0, 0, 99]), Buffer.from('nic'), Buffer.alloc(0)]) assert.equal(size(bad), null);
  rmSync(dir, { recursive: true });
});

test('copyScans: no marks file, a full scan cut differently, a missing crop, an unreadable scan', () => {
  const dir = mkdtempSync(join(tmpdir(), 'scans-'));
  for (const d of ['web/src/data', 'vyrezy', 'zdroje']) mkdirSync(join(dir, d), { recursive: true });
  const put = (f: string, b: Buffer | string) => writeFileSync(join(dir, f), b);
  put('web/src/data/site.json', JSON.stringify({ records: ['a', 'b', 'c', 'd'].map((key) => ({ key, img: true })) }));
  put('vyrezy/a.jpg', jpeg(sof(300, 100))); put('zdroje/a.jpg', jpeg(sof(900, 900)));
  put('zdroje/b.jpg', jpeg(sof(600, 200)));
  put('vyrezy/c.jpg', 'nic');
  const warned: string[] = [], { warn, log } = console;
  console.warn = (m: string) => { warned.push(m); }; console.log = () => {};
  try { copyScans(pathToFileURL(join(dir, 'web') + sep)); } finally { console.warn = warn; console.log = log; }
  const read = (f: string) => JSON.parse(readFileSync(join(dir, 'web/src/generated', f), 'utf8'));
  assert.deepEqual(read('scans.json'), { a: [300, 100], b: [600, 200] });
  assert.deepEqual(read('pole_zapisu.json'), {});
  const entry = (cs: unknown) => ({ w: 300, h: 100, fields: [{ id: 'x', label: 'X', cs, orig: [], boxes: [[0, 0, 1, 1]] }] });
  mkdirSync(join(dir, 'data'));
  put('data/pole_zapisu.json', JSON.stringify({ a: entry(['Jan', ['Jan', 1]]), b: entry([null]), c: entry([1]), d: entry([['Jan']]) }));
  console.log = () => {}; console.warn = () => {};
  try { copyScans(pathToFileURL(join(dir, 'web') + sep)); } finally { console.warn = warn; console.log = log; }
  assert.deepEqual(Object.keys(read('pole_zapisu.json')), ['a']);
  assert.equal(warned.length, 1);
  assert.match(warned[0], /vyrezy\/c\.jpg/);
  rmSync(dir, { recursive: true });
});
