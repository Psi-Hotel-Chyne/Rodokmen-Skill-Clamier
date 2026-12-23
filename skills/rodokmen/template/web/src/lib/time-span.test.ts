// `npm test`: where the timeline and the map's decades start (time-core.ts), on made-up years.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { decadeOf, decadesFrom, firstDecade, phonePos, startYear, yearsEvery } from './time-core.ts';

test('a tree that starts in 1740 or later keeps the 1740 axis and 1750 decades', () => {
  for (const ys of [[1740, 1900], [1745], [1812, 1950], []]) {
    assert.equal(startYear(ys), 1740);
    assert.equal(firstDecade(startYear(ys)), 1750);
  }
  assert.deepEqual(decadesFrom(1750), Array.from({ length: 26 }, (_, i) => 1750 + i * 10));
  assert.deepEqual(yearsEvery(1750, 2000, 50), [1750, 1800, 1850, 1900, 1950, 2000]);
  assert.deepEqual(yearsEvery(1740, 2000, 50), [1750, 1800, 1850, 1900, 1950, 2000]);
  assert.deepEqual(yearsEvery(1750, 1990, 10).length, 25);
});

test('older ancestors move the start back: a decade for the timeline, a half-century for the map', () => {
  assert.equal(startYear([1820, 1665, 1702]), 1660);
  assert.equal(firstDecade(1660), 1650);
  assert.equal(startYear([1739]), 1730);
  assert.equal(firstDecade(1730), 1700);
  assert.equal(decadesFrom(1650)[0], 1650);
  assert.equal(decadesFrom(1650).at(-1), 2000);
});

test('years up to 1600 are typos, not the start', () => {
  assert.equal(startYear([1066, 1, 1655]), 1650);
  assert.equal(startYear([1600]), 1740);
});

test('decades clamp to the span', () => {
  assert.equal(decadeOf(1665, 1650), 1660);
  assert.equal(decadeOf(1640, 1650), 1650);
  assert.equal(decadeOf(2015, 1750), 2000);
  assert.equal(decadeOf(1745, 1750), 1750);
});

test('phone positions run from the start to 2000', () => {
  assert.equal(phonePos(1660).pos(1660), '0.000%');
  assert.equal(phonePos(1660).pos(2000), '100.000%');
  assert.equal(phonePos(1740).pos(1870), '50.000%');
});
