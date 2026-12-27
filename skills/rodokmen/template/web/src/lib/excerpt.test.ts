import { test } from 'node:test';
import assert from 'node:assert/strict';
import { excerptOf } from './excerpt.ts';

const C = 'Jan Novák. 1861–1910, dožil se 48 let. V zápisech stojí jako zahradník. Manželkou byla Anna Malá.';

test('the title at the start goes, marks included', () => {
  assert.equal(excerptOf('Jan <mark>Novák.</mark> 1861–1910, dožil se 48 let. V zápisech', C, 'Jan Novák'), '1861–1910, dožil se 48 let. V zápisech …');
});
test('an excerpt from the middle says so on both sides', () => {
  assert.equal(excerptOf('let. V zápisech stojí jako <mark>zahradník.</mark>', C, 'Jan Novák'), '… let. V zápisech stojí jako <mark>zahradník.</mark> …');
});
test('an excerpt that reaches the end has no ellipsis after it', () => {
  assert.equal(excerptOf(C, C, 'Jiný název'), C);
});
test('a title with brackets, and a page that is little more than its title', () => {
  assert.equal(excerptOf('Anna (?) Malá. narozena roku 1801 ve Lhotě.', 'Anna (?) Malá. narozena roku 1801 ve Lhotě.', 'Anna (?) Malá'), 'narozena roku 1801 ve Lhotě.');
  assert.equal(excerptOf('Jan Novák. 1861.', 'Jan Novák. 1861.', 'Jan Novák'), 'Jan Novák. 1861.');
});
test('escaped text still counts as the start of the page', () => {
  assert.equal(excerptOf('Hrábě & syn &lt;1900&gt;. Obchod se železem v Horní Lhotě', 'Hrábě & syn <1900>. Obchod se železem v Horní Lhotě od roku 1900', 'Hrábě & syn <1900>'), 'Obchod se železem v Horní Lhotě …');
});
