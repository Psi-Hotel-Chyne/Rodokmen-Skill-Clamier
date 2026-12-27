// The fan's own JSON slice: only what the fan, the ladder and search need, per language,
// embedded once in the Strom page. Relationship words come per viewer as indexes into one word list, so 24 viewers
// cost about 3 KB instead of repeating the words. The person card under the fan is fetched separately
// (src/pages/strom/karta/), so record text and life rows never travel with the fan.
import { site } from './site';
import { joinNames, relationWord } from '../i18n/relations';
import { ROOTS, VIEWER_IDS, graph, knownAncestors, relationText, rootsWord, secondTree, who, yearsOf } from './people';
import { createFan, genOf, lineOfK, type FanData, type FanPerson } from './fan-core';
import { link } from './links';
import { lineIn } from './translations';
import { repeatedSlots } from './repeats';
import { href, useT, type Key, type Lang } from '../i18n';

const cache = new Map<string, FanData>();
/** 2 = the second fan, /strom/druhy/ (second-tree.ts). */
export type TreeNo = 1 | 2;

export function fanData(lang: Lang, tree: TreeNo = 1): FanData {
  const hit = cache.get(lang + tree);
  if (hit) return hit;
  const data = tree === 2 ? secondFan(lang) : firstFan(lang);
  cache.set(lang + tree, data);
  return data;
}

/** The second fan is the first one's data with other people, numbers, line names and root. */
function secondFan(lang: Lang): FanData {
  const t = useT(lang), two = site.secondTree!;
  const people: FanPerson[] = [...secondTree.people].sort((a, b) => a[0] - b[0]).map(([k, slug]) => {
    const w = who(slug)!;
    return { k, slug, given: w.called, surname: w.person?.surname ?? w.liv?.surname ?? '', sex: w.sex, st: w.person?.st ?? w.liv?.st ?? 'fam',
      line: lineOfK(k), yrs: yearsOf(w, lang, false), ...(w.person?.fatherUnknown ? { fu: 1 as const } : {}),
      ...(w.person?.motherUnknown ? { mu: 1 as const } : {}), ...(w.living ? { liv: 1 as const } : {}) };
  });
  const { words, rel } = relationWords(people, lang, two.root);
  const root = people[0], anc = people.slice(1), name = [root.given, root.surname].filter(Boolean).join(' ');
  const self = Object.fromEntries(site.viewers.flatMap((v) => { const p = people.find((x) => x.slug === v.slug); return p ? [[v.id, p.k]] : []; }));
  const first = firstFan(lang);
  return { ...first, people, words, rel, me: self, self, also: secondTree.also,
    lines: Object.entries(two.lines).map(([k, n]) => ({ k: Number(k), name: n, root: people.find((p) => p.k === Number(k))?.slug ?? null }))
      .filter((l) => l.root).sort((a, b) => a.k - b.k),
    urls: { ...first.urls, tree: href(lang, '/strom/druhy/') },
    s: { ...first.s, title: two.title, phone_title: two.title, us: name, us_short: root.given, us_life: root.yrs, us_stats: rootStats(t, anc.map((p) => ({ gen: genOf(p.k), st: p.st }))) } };
}

const rootStats = (t: ReturnType<typeof useT>, anc: { gen: number; st: string }[]) => (!anc.length ? '' : t('strom.us_stats', {
  ancestors: t.n('n.ancestors_acc', anc.length),
  generations: t.n('n.generations_in', Math.max(...anc.map((p) => p.gen))),
  documented: t.num(anc.filter((p) => p.st === 'doc').length),
}));

/** Relationship words of `people` per viewer, as indexes into one word list. `from` = whose relatives they are when nobody
 *  is picked (the second fan: its root); without it the root siblings'. */
function relationWords(people: FanPerson[], lang: Lang, from?: string) {
  const words: string[] = [];
  const wordIx = new Map<string, number>();
  const rel: Record<string, number[]> = {};
  for (const id of VIEWER_IDS) {
    rel[id] = people.map((p) => {
      const rooted = id === 'nobody' && from && p.slug !== from ? graph.relate(from, p.slug) : null;
      const r = rooted ? relationWord(rooted, p.sex, lang) : relationText(id, p.slug, lang)?.[0];
      if (!r) return -1;
      if (!wordIx.has(r)) { wordIx.set(r, words.length); words.push(r); }
      return wordIx.get(r)!;
    });
  }
  return { words, rel };
}

function firstFan(lang: Lang): FanData {
  const t = useT(lang);
  const ppl = Object.values(site.people).filter((p) => p.k).sort((a, b) => a.k - b.k);
  const people: FanPerson[] = ppl.map((p) => {
    const w = who(p.slug)!;
    const fp: FanPerson = { k: p.k, slug: p.slug, given: w.called, surname: p.surname ?? '', sex: p.sex, st: p.st, line: p.line, yrs: yearsOf(w, lang, false) };
    if (p.fatherUnknown) fp.fu = 1;
    if (p.motherUnknown) fp.mu = 1;
    if (p.living) fp.liv = 1;
    return fp;
  });

  const { words, rel } = relationWords(people, lang);

  // The root siblings' names and birth years, from the export's sibling list.
  const three = ROOTS.map((slug) => who(slug)!);
  const firstName = (g: string) => g.split(' ')[0];
  const born = ROOTS.map((slug) => {
    const w = who(slug)!;
    return w.person?.birth?.date.y ?? w.liv?.years.match(/\d{4}/)?.[0] ?? '?';
  });
  const anc = knownAncestors();

  const S: Record<string, string> = {};
  const keys = ['title', 'phone_title', 'fan', 'list', 'view', 'back', 'start', 'search_label', 'search', 'no_hit', 'us_short', 'us_rel',
    'open', 'tip_focus', 'tip_hub', 'rel_1', 'rel_2', 'rel_3', 'unk_f', 'unk_m', 'closed_f', 'closed_m',
    'chip_unk_f', 'chip_unk_m', 'chip_closed_f', 'chip_closed_m', 'both_unknown', 'legend', 'leg_prob', 'leg_unk', 'leg_closed', 'stem',
    'compass', 'aria', 'list_head', 'in_fan', 'show_unk', 'of_n', 'ladder', 'list_me', 'list_kids', 'now', 'loading', 'card_failed'];
  for (const k of keys) S[k] = t(`strom.${k}` as Key);
  S.us = joinNames(three.map((w) => firstName(w.given)), lang);
  const years = joinNames(born.map(String), lang);
  S.us_life = three.length === 1 ? t.g('strom.us_life', three[0].sex, { years }) : t('strom.us_life', { years });
  if (ROOTS.length === 1) S.us_short = S.us;
  else S.us_short = t('strom.us_short', { n: rootsWord(lang) });
  S.us_stats = rootStats(t, anc);
  for (const st of ['doc', 'fam', 'prob', 'mh']) S[`st_${st}`] = t(`badge.${st}` as Key);
  S.close = t('picker.close');

  const data: FanData = {
    lang,
    people,
    also: repeatedSlots(ppl),
    lines: Object.values(site.lines).sort((a, b) => a.k - b.k).map((l) => ({ k: l.k, name: lineIn(l, lang).name, root: l.root ?? null })),
    words,
    rel,
    // Whose ancestors are the viewer's own: their k when they are in the fan (depth 0), else the sibling whose
    // parents are their parents (depth-1 anchors 2f and 2f + 1): a sibling of 1 -> 1, a sister of 3 -> 3.
    me: Object.fromEntries(site.viewers.flatMap((v) => {
      const at = (k: number, d: number) => v.anchors.some((a) => a.k === k && a.depth === d);
      const self = v.anchors.find((a) => a.depth === 0)?.k;
      const sib = v.anchors.find((a) => a.depth === 1 && a.k % 2 === 0 && at(a.k + 1, 1))?.k;
      const me = self ?? (sib ? sib / 2 : 0);
      return me ? [[v.id, me]] : [];
    })),
    self: Object.fromEntries(site.viewers.flatMap((v) => { const k = v.anchors.find((a) => a.depth === 0)?.k; return k ? [[v.id, k]] : []; })),
    urls: { person: link.person(lang, 'x').replace(/x\/$/, ''), tree: href(lang, '/strom/'), card: href(lang, '/strom/karta/') },
    s: S,
    genUp: Array.from({ length: 24 }, (_, n) => (n ? t.n('strom.gen_up', n) : '')),
    more: Array.from({ length: 13 }, (_, n) => (n ? t.n('strom.more', n) : '')),
  };
  return data;
}

/** The fan for the build: same code the browser runs, viewer "Jen se dívám". */
export const fanFor = (lang: Lang, tree: TreeNo = 1) => createFan(fanData(lang, tree));
