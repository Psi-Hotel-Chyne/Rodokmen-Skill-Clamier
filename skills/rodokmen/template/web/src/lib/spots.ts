// The marked fields of a register entry (data/pole_zapisu.json, made by tools/pole_zapisu.py): which words of the
// Czech reading and of the transcription belong to which place on the scan. The words become clickable spots; the
// places are drawn by scripts/scan-viewer.ts.
import { esc } from './plain.ts';

export type Phrase = string | [string, number];   // [phrase, n] = its n-th repeat in the text (0 = the first)
export interface Field { id: string; label: string; cs: Phrase[]; orig: Phrase[]; boxes: [number, number, number, number][] }
export interface Marked { w: number; h: number; fields: Field[] }

/** The fields, or none when the scan was since cut to another shape: the marks would point at wrong places. */
export const fittingFields = (m: Marked | undefined, [w, h]: [number, number]): Field[] =>
  m && Math.abs((m.w / m.h) / (w / h) - 1) <= 0.02 ? m.fields : [];

/** Where each phrase stands in the text. A phrase that a later correction changed is left out: no spot, no caption. */
export function findSpots(text: string, fields: Field[], col: 'cs' | 'orig') {
  const found: { at: number; end: number; f: number }[] = [];
  fields.forEach((field, f) => field[col].forEach((p) => {
    const [words, n] = typeof p === 'string' ? [p, 0] : p;
    let at = text.indexOf(words);
    for (let i = 0; i < n && at >= 0; i++) at = text.indexOf(words, at + words.length);
    if (at >= 0) found.push({ at, end: at + words.length, f });
  }));
  return found.sort((a, b) => a.at - b.at).filter((s, i, all) => !i || s.at >= all[i - 1].end);
}

// Private-use characters stand for the spots while the text goes through plainHtml or transcriptRows.
const OPEN = 0xe000, CLOSE = '\uf8ff';

export function markSpots(text: string, fields: Field[], col: 'cs' | 'orig'): string {
  let out = '', at = 0;
  for (const s of findSpots(text, fields, col)) {
    out += text.slice(at, s.at) + String.fromCharCode(OPEN + s.f) + text.slice(s.at, s.end) + CLOSE;
    at = s.end;
  }
  return out + text.slice(at);
}

/** The marked HTML with its spots as buttons. An uncertain word inside one keeps its dotted line, not its own button. */
export const spotsHtml = (html: string, fields: Field[]) =>
  html.replace(/([\ue000-\uefff])([^\uf8ff]*)\uf8ff/g, (all, c: string, inner: string) => {
    const field = fields[c.charCodeAt(0) - OPEN];
    if (!field) return all;   // a private-use character of the text itself
    return `<span class="spot" role="button" tabindex="0" aria-pressed="false" data-f="${esc(field.id)}">`
      + inner.replace(/<abbr class="unsure"[^>]*>(.*?)<\/abbr>/g, '<span class="unsure">$1</span>') + '</span>';
  });

/** The words shown under the scan: the transcription as written, with "(?)" told in words instead. */
export function caption(orig: string, fields: Field[], f: number) {
  const s = findSpots(orig, fields, 'orig').find((x) => x.f === f);
  const words = s ? orig.slice(s.at, s.end) : '';
  return { words: words.replace(/^\[([^[\]]*)\]$/, '$1').replace(/\s*\(\?\)/g, ''), unsure: words.includes('(?)') };
}
