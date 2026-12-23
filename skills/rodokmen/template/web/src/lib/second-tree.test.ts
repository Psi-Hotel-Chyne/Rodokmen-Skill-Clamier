// The second fan's numbering (lib/second-tree.ts): sides by sex, a repeated ancestor, a loop in the data.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { buildGraph } from './graph.ts';
import { numbered } from './second-tree.ts';

const l = (slug: string, sex: 'M' | 'F', ...parents: string[]) => [slug, { slug, sex, parents: parents.map((s) => ({ s })) }];
const graphOf = (...rows: ReturnType<typeof l>[]) => buildGraph({ people: { dada: { slug: 'dada', sex: 'M', father: 'pradeda' }, pradeda: { slug: 'pradeda', sex: 'M' } },
  living: Object.fromEntries(rows) } as Parameters<typeof buildGraph>[0]);

test('second tree: fathers get 2k, mothers 2k + 1 whatever their order, and the first tree continues in it', () => {
  const g = graphOf(l('ona', 'F', 'matka', 'otec'), l('matka', 'F'), l('otec', 'M', 'dada', 'baba'), l('baba', 'F'));
  assert.deepEqual(numbered(g, 'ona').people.sort((a, b) => a[0] - b[0]), [[1, 'ona'], [2, 'otec'], [3, 'matka'], [4, 'dada'], [5, 'baba'], [8, 'pradeda']]);
  assert.deepEqual(numbered(g, 'nikdo'), { people: [], also: [] });
});

test('second tree: cousins who married share one person in two slots; a loop ends', () => {
  const g = graphOf(l('x', 'M', 'o', 'm'), l('o', 'M', 'd'), l('m', 'F', 'd'), l('d', 'M', 'p'), l('p', 'M', 'x'));
  const t = numbered(g, 'x');
  assert.deepEqual(t.also, [[6, 4], [12, 8]]);
  assert.equal(new Set(t.people.map(([, s]) => s)).size, t.people.length);
});
