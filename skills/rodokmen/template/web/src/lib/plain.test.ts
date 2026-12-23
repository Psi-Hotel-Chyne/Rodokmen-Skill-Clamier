// `npm test`: an uncertain reading marks the word itself (dotted, with the tap tip), never a raised "?" (art review item 8).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { memoryQuote, plainHtml, transcriptRows } from './plain.ts';

const mark = (w: string) => `<abbr class="unsure" tabindex="0" role="button" title="nejisté čtení" data-tip="nejisté čtení">${w}</abbr>`;

test('"word (?)" becomes the word, dotted', () => {
  assert.equal(plainHtml('syn domkáře (?) z Holic', 'cs'), `syn ${mark('domkáře')} z Holic`);
  assert.equal(plainHtml('dcera Antonína Loha…ka (?), čtvrtníka', 'cs'), `dcera Antonína ${mark('Loha…ka')}, čtvrtníka`);
  assert.equal(memoryQuote('a Jana (?) u nás', true, 'cs', 'cs'), `„a ${mark('Jana')} u nás“`);
  assert.doesNotMatch(plainHtml('Wáclawa Nowaka (?) z Holitz (?)', 'cs'), />\?</);
});

test('"dům čp." reads "dům č." in either case, never "Dům dům č."', () => {
  assert.equal(plainHtml('Dům čp. 38', 'cs'), 'Dům č.\u00a038');
  assert.equal(plainHtml('v domě čp. 7, čp. 8', 'cs'), 'v domě č.\u00a07, dům č.\u00a08');
});

test('a transcription keeps every line: under its column, or in a row of its own before the first one', () => {
  assert.deepEqual(transcriptRows('Tom. II\n[Otec] Jan\nčtvrtník\n[Kmotři]\nJosef\n[Farář]'),
    [['', 'Tom. II'], ['Otec', 'Jan\nčtvrtník'], ['Kmotři', 'Josef'], ['Farář', '']]);
  assert.deepEqual(transcriptRows('a | b\nc'), [['', 'a | b\nc']]);
  assert.deepEqual(transcriptRows(undefined), []);
});

test('monogram initials: first and last capitalised word', async () => {
  const { initials } = await import('./plain.ts');
  assert.equal(initials('Jana (Johana) Nováková'), 'JN');
  assert.equal(initials('Josef Kovář'), 'JK');
  assert.equal(initials('Ondřej'), 'O');
});
