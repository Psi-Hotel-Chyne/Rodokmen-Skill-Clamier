import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spaced } from '../../integrations/spaced.mjs';

test('words in neighbouring elements get a space between the tags', () => {
  assert.equal(spaced('<span>1742</span><span>Vzniká</span>'), '<span>1742</span> <span>Vzniká</span>');
  assert.equal(spaced('<p>dožil se <b>48 let</b></p><section><p>V zápisech</p></section>'), '<p>dožil se <b>48 let</b></p> <section><p>V zápisech</p></section>');
});
test('one word split by a tag, punctuation and existing spaces stay as they are', () => {
  for (const s of ['<b>S</b>lovo', 'Nov<b>ák</b>', '<a>Jan</a><span>, sedlák</span>', '<a>Jan</a> <a>Anna</a>', '<a>Jan</a><svg></svg>']) assert.equal(spaced(s), s);
});
