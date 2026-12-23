// `npm test`: an ancestor recorded twice (SAME) fills both places in the Strom, with their ancestors.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { repeatedSlots } from './repeats.ts';
import { createFan, type FanData, type FanPerson } from './fan-core.ts';

const ks = (...n: number[]) => n.map((k) => ({ k }));

test('the repeated ancestor and everyone above them get the second place too', () => {
  const people = [...ks(1, 2, 3, 4, 6, 16, 17, 33), { k: 8, also: [{ k: 12 }] }];
  assert.deepEqual(repeatedSlots(people), [[12, 8], [24, 16], [25, 17], [49, 33]]);
  assert.deepEqual(repeatedSlots(ks(1, 2, 3)), []);
});

test('a person recorded above the second place stays there', () => {
  assert.deepEqual(repeatedSlots([...ks(1, 2, 3, 4, 6, 16, 17, 25), { k: 8, also: [{ k: 12 }] }]), [[12, 8], [24, 16]]);
});

test('a repeat above a repeat is followed; someone who is their own ancestor does not loop', () => {
  assert.deepEqual(repeatedSlots([...ks(1, 2, 3, 4, 6), { k: 8, also: [{ k: 12 }] }, { k: 10, also: [{ k: 16 }] }, { k: 20 }]),
    [[12, 8], [16, 10], [24, 10], [32, 20], [48, 20]]);
  assert.ok(repeatedSlots([...ks(1, 2), { k: 4, also: [{ k: 16 }] }, { k: 8 }]).length < 10);
});

test('the fan draws both places, search finds the person once', () => {
  const person = (k: number, name: string): FanPerson => ({ k, slug: `p${k}`, given: name, surname: 'Novák', sex: k % 2 ? 'F' : 'M', st: 'doc', line: k >= 8 ? k >> (31 - Math.clz32(k) - 3) : null, yrs: '' });
  const people = [1, 2, 3, 4, 6, 8, 16].map((k) => person(k, `Jan${k}`));
  const data: FanData = { lang: 'cs', people, also: [[12, 8], [24, 16]], lines: [{ k: 8, name: 'A', root: null }, { k: 12, name: 'B', root: null }],
    words: ['prapra'], rel: { nobody: people.map((p) => (p.k === 8 ? 0 : -1)) }, urls: { person: '/osoba/', tree: '/strom/', card: '/' }, s: {}, genUp: [], more: [] };
  const F = createFan(data);
  const items = F.itemsFor(F.makeFrame(1, 500));
  const known = items.filter((i) => i.kind === 'known').map((i) => i.k);
  assert.deepEqual(known.filter((k) => [8, 12, 16, 24].includes(k)).sort((a, b) => a - b), [8, 12, 16, 24]);
  const twice = F.byK.get(12)!;
  assert.equal(twice.slug, 'p8');
  assert.equal(twice.line, 12);
  assert.equal(F.rel(twice), 'prapra');
  assert.equal(F.bySlug.get('p8')!.k, 8);
  assert.equal(F.search('Jan8').length, 1);
});
