// Every known person drawn in the fan carries a name: a coloured tile without one reads as a fault. A made-up family,
// so a project's own data cannot break it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createFan, type FanData, type FanPerson } from './fan-core.ts';

const MEN = [['Jan', 'Novák'], ['Bartoloměj', 'Pospíšil'], ['Josef', 'Král'], ['František', 'Doležal'], ['Václav', 'Šťastný']];
const WOMEN = [['Eliška', 'Nováková'], ['Františka', 'Procházková'], ['Marie', 'Dvořáková'], ['Apolena', 'Vondráčková'], ['Johana', 'Vyskočilová'], ['Rozálie', 'Malá']];

function fan(long: Record<number, [string, string]> = {}) {
  const people = Array.from({ length: 255 }, (_, i): FanPerson => {
    const k = i + 1, [given, surname] = long[k] ?? (k % 2 ? WOMEN[(k >> 1) % WOMEN.length] : MEN[(k >> 1) % MEN.length]);
    return { k, slug: `p${k}`, given, surname, sex: k % 2 ? 'F' : 'M', st: 'doc', line: k >= 8 ? k >> (31 - Math.clz32(k) - 3) : null, yrs: '1801–1869' };
  });
  const data: FanData = { lang: 'cs', people, lines: [], words: [], rel: { nobody: [] }, urls: { person: '', tree: '', card: '' }, s: {}, genUp: [], more: [] };
  return createFan(data);
}
function blank(F: ReturnType<typeof fan>, k: number, R: number) {
  const fr = F.makeFrame(k, R);
  const named = new Set([...F.labelsMarkup(fr, 0).matchAll(/class="lab[^>]*data-k="(\d+)"/g)].map((m) => +m[1]));
  return F.itemsFor(fr).filter((d) => d.kind === 'known' && d.rel > 0 && !named.has(d.k)).map((d) => d.k);
}

test('no blank tiles, in the overview and on any ancestor; a smaller window shows fewer generations', () => {
  const F = fan();
  for (const R of [360, 420, 480, 540, 580, 600]) for (let k = 1; k < 128; k++) assert.deepEqual(blank(F, k, R), [], `radius ${R}, centre ${k}`);
  assert.deepEqual([420, 580, 600].map((R) => F.makeFrame(1, R).D), [5, 6, 6]);   // a laptop; the build (StromView.astro); a large window
});

test('one very long name is shortened, it does not cost everyone a generation', () => {
  const F = fan({ 21: ['Maxmiliána Eleonora', 'Schwarzenbergerová'], 45: ['Maxmiliána Eleonora', 'Schwarzenbergerová'], 101: ['Maxmiliána Eleonora', 'Schwarzenbergerová'] });
  assert.equal(F.makeFrame(1, 600).D, 6);
  for (const R of [420, 600]) assert.deepEqual(blank(F, 1, R), []);
  assert.match(F.labelsMarkup(F.makeFrame(1, 600), 0), /Maxmili[^<]*…/);
});
