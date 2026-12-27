import { test } from 'node:test';
import assert from 'node:assert/strict';
import { pickPage } from './pick-page.ts';

test('a shared village name keeps the page the form was opened from and never picks the other one', () => {
  const known: [string, string][] = [['Lhota', '/misto/lhota-a/'], ['Lhota', '/misto/lhota-b/'], ['Holice', '/misto/holice/']];
  assert.equal(pickPage(known, 'Lhota', '/misto/lhota-a/'), '/misto/lhota-a/');
  assert.equal(pickPage(known, 'Lhota', '/misto/holice/'), '');
  assert.equal(pickPage(known, 'Holice', '/misto/lhota-a/'), '/misto/holice/');
  assert.equal(pickPage(known, '', '/misto/lhota-a/'), '');
});
