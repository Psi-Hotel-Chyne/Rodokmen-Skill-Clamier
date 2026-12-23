// `npm test`: the search only steps in for a typo, never for a name the family has (lib/near-name.ts).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { named, nearQuery } from './near-name.ts';

const names = { Novák: 12, Nováková: 9, Dvořák: 4 };

test('one typo, diacritics ignored, finds the surname', () => {
  for (const [q, want] of [['nowak', 'Novák'], ['novka', 'Novák'], ['dvrak', 'Dvořák'], ['dvoraak', 'Dvořák'], ['Jan Nvoak', 'Jan Novák']]) {
    assert.equal(nearQuery(q, names), want, q);
  }
});

test('a correct or unrelated query is left alone', () => {
  for (const q of ['novak', 'Nová', 'holice', '1890', 'jan', 'nwk']) assert.equal(nearQuery(q, names), null, q);
  assert.equal(nearQuery('kovář', { Kolář: 3 }, new Set(['kovar'])), null);
  assert.equal(nearQuery('kovárn', { Kovář: 3 }, new Set(['kovarna'])), null);
  assert.ok(named('josef nov 1890', 'Josef Novák'));
  assert.ok(!named('nowak', 'Josef Novák'));
});
