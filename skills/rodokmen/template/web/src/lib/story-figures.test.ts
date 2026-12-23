// `npm test`: a picture line inside a story chapter becomes a figure between the text runs ("Jak se žilo").
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { splitFigures } from './story-figures.ts';

test('an image block splits the chapter, caption and credit kept', () => {
  const md = 'První odstavec.\n\n![Duch času, 1900: mzdy.](/osa/a.jpg "Kramerius, volné dílo")\n\nDruhý odstavec.';
  assert.deepEqual(splitFigures(md), [
    'První odstavec.',
    { src: '/osa/a.jpg', caption: 'Duch času, 1900: mzdy.', credit: 'Kramerius, volné dílo' },
    'Druhý odstavec.',
  ]);
});

test('no credit, figure first, two figures in a row', () => {
  const parts = splitFigures('![A](/osa/a.jpg)\n\n![B](/osa/b.jpg "x")');
  assert.deepEqual(parts, [{ src: '/osa/a.jpg', caption: 'A', credit: '' }, { src: '/osa/b.jpg', caption: 'B', credit: 'x' }]);
});

test('outside images and images inside a paragraph stay text', () => {
  assert.deepEqual(splitFigures('![A](https://example.org/a.jpg)'), ['![A](https://example.org/a.jpg)']);
  assert.deepEqual(splitFigures('Text ![A](/osa/a.jpg) dál.'), ['Text ![A](/osa/a.jpg) dál.']);
});
