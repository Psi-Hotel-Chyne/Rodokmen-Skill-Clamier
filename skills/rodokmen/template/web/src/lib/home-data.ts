// Facts the home page picks from the export. Pure functions of site.json, no authored text.
import { isLifeRecord, site, type Person, type RecordEntry } from './site';
import { knownAncestors, who } from './people';
import { STORY_KEYS, type StoryKey } from './story-keys';
import { mapData } from './map-data';
import { CLIPS } from './clips';
import { STORY_IMAGES } from './stories';
import { dobyImage } from './eras';
import dnes from '../data/dnes_domy.json';
import dobyData from '../data/doby.json';

/** The village of a person for short cards: birth place, else death place, else the first event with a place. */
export const homePlace = (p: Person) => p.birth?.place ?? p.death?.place ?? p.events.find((e) => e.place)?.place ?? null;

/** Ancestors in a family line (k 8..15), the line's head included. */
export const lineCount = (k: number) => knownAncestors().filter((p) => p.line === k).length;

/** Register entries with a full day and month: candidates for "Dnes před N lety". */
export const dated = (): (RecordEntry & { when: { y: number; m: number; d: number } })[] =>
  site.records.filter((r): r is RecordEntry & { when: { y: number; m: number; d: number } } =>
    !!(r.when && r.when.q === 'exact' && r.when.d && r.when.m && r.img && isLifeRecord(r.kind)) && r.people.some((s) => who(s)));

/** Distance in days from a day of the year to a record's day, preferring today and the days to come. */
export function annivScore(m: number, d: number, today: Date): number {
  const a = Date.UTC(2001, today.getMonth(), today.getDate());
  let diff = Math.round((Date.UTC(2001, m - 1, d) - a) / 864e5);
  if (diff < -182) diff += 365;
  if (diff > 182) diff -= 365;
  return diff >= 0 ? diff : 10 - diff * 2;
}

/** "Víte, že…?": the first zajímavost the home config names, else the first one. */
export function featuredFact() {
  const picks = site.config.zajimavosti_na_uvodu ?? [];
  for (const z of picks) {
    const hit = site.zajimavosti.find((x) => x.title.startsWith(z.nadpis));
    if (hit) return hit;
  }
  return site.zajimavosti[0] ?? null;
}

/* ---------- the hero, true for each viewer */
type Anchors = { k: number; depth: number }[];
/** Is Kekulé number k in the subtree of anchor a (a itself only when the viewer is `depth` > 0 generations below it)? */
export const under = (k: number, a: { k: number; depth: number }) => {
  let kk = k;
  while (kk > a.k) kk = Math.floor(kk / 2);
  return kk === a.k && (k !== a.k || a.depth > 0);
};
export interface HeroSet { n: number; documented: number; places: number; wide: boolean; oldest: { p: Person; year: number; approx: boolean; seen: boolean } | null }
const clusterOf = (() => {
  let m: Map<string, string> | null = null;
  return (slug: string) => (m ??= new Map(mapData('cs').places.map((p) => [p.slug, p.cluster]))).get(slug) ?? 'X';
})();
const heroCache = new Map<string, HeroSet>();
/** Ancestors of one viewer (their anchors; none = everyone, the "Našich" version): how many, how many have a
 *  register entry, in how many places they lived, whether any is outside the home region, and the oldest one we can date
 *  (a `doc` person by exact or approximate birth year; without one, by the year of their earliest record, `seen`;
 *  never a generation estimate). */
export function heroSet(anchors: Anchors): HeroSet {
  const use = anchors.length ? anchors : [{ k: 1, depth: 0 }];
  const key = use.map((a) => `${a.k}.${a.depth}`).sort().join(',');
  const hit = heroCache.get(key);
  if (hit) return hit;
  const set = knownAncestors().filter((p) => use.some((a) => under(p.k, a)));
  const places = new Set<string>();
  for (const p of set) for (const x of [p.birth?.place, p.death?.place, ...p.events.map((e) => e.place)]) if (x) places.add(x);
  let oldest: HeroSet['oldest'] = null;
  for (const p of set) {
    if (p.st !== 'doc' || p.living) continue;   // of the living the site says only name and year
    const b = p.birth?.date;
    const born = !!b?.y && (b.q === 'exact' || b.q === 'approx');
    const seenY = (p.attested ?? []).reduce((m, a) => Math.min(m, a.y), Infinity);
    const year = born ? b!.y! : seenY;
    if (!Number.isFinite(year)) continue;
    if (!oldest || year < oldest.year) oldest = { p, year, approx: born && b!.q !== 'exact', seen: !born };
  }
  const out = { n: set.length, documented: set.filter((p) => p.st === 'doc').length, places: places.size,
    wide: [...places].some((x) => clusterOf(x) !== 'B'), oldest };
  heroCache.set(key, out);
  return out;
}

/** Eight lines to stories: a line's own story (its `rod`), or another line's story (SHARED_STORY, e.g. {11: 10}). */
const SHARED_STORY: Record<number, number> = {};
export const storyOfLine = (k: number) => STORY_KEYS.find((s) => s.rod === (SHARED_STORY[k] ?? k)) ?? null;

/** The story the home page's Příběhy door stands for: the first one (story-keys.ts). */
export const mainStory = () => STORY_KEYS[0] as (typeof STORY_KEYS)[number] | undefined;

const doby = (key: string) => { const f = dobyImage(key)?.soubor; return f ? `/doby/${f}` : null; };
/** The story's front matter "obrazek:", a doby.json image key or a /path. */
const ownPicture = (s: StoryKey) => {
  const own = s.md.match(/^obrazek:\s*(.+)$/m)?.[1]?.trim();
  const src = own && (own.startsWith('/') ? own : doby(own));
  return src ? { src } : null;
};
/** The first chapter picture (stories.ts STORY_IMAGES). */
const chapterPicture = (s: StoryKey) => {
  const src = (STORY_IMAGES[s.key] ?? []).map(([, key]) => doby(key)).find(Boolean);
  return src ? { src } : null;
};

type House = { id: string; lidi: { k?: number }[]; mapa?: { obrazek?: string } | null };
const houseCrops = () => (site.houses.domy as unknown as House[]).filter((h) => h.mapa?.obrazek);
const residents = (h: House, rod: number) => h.lidi.filter((l) => !!l.k && under(l.k, { k: rod, depth: 1 })).length;
/** The old map crop of a house, centred on the house. */
const houseCrop = (h: House) => {
  const dum = (dnes.domy as Record<string, { dum?: number[] | null }>)[h.id]?.dum;
  return { src: h.mapa!.obrazek!, pos: dum ? `${(dum[0] * 100).toFixed(0)}% ${(dum[1] * 100).toFixed(0)}%` : undefined };
};

/** A story card's picture: its own, its chapter picture, or the map of the house where its line outnumbers every
 *  other line (one in-law does not make a house theirs). null: the card draws the line's villages. */
export function storyPicture(s: StoryKey): { src: string; pos?: string } | null {
  const given = ownPicture(s) ?? chapterPicture(s);
  if (given || !s.rod) return given;
  const rods = [8, 9, 10, 11, 12, 13, 14, 15].filter((k) => k !== s.rod);
  const house = houseCrops().map((h) => ({ h, n: residents(h, s.rod) }))
    .filter(({ h, n }) => n > 0 && rods.every((k) => residents(h, k) < n)).sort((a, b) => b.n - a.n)[0];
  return house ? houseCrop(house.h) : null;
}

/** The Příběhy door's cover, the first that exists: the main story's own picture, the first chapter picture of the main
 *  story, then of any story, the old map crop of a house of the main story's line (else of any house), then a period
 *  picture other than the hero's. null: the door draws its own cover. */
export function storyCover(): { src: string; pos?: string } | null {
  const main = mainStory();
  const given = (main && ownPicture(main)) ?? STORY_KEYS.map(chapterPicture).find(Boolean);
  if (given) return given;
  const crops = houseCrops();
  const h = crops.find((x) => !!main?.rod && residents(x, main.rod) > 0) ?? crops[0];
  if (h) return houseCrop(h);
  const hero = site.config.obrazek_uvod as string | undefined;
  const era = [...Object.keys((dobyData as { obrazky?: object }).obrazky ?? {}).filter((k) => k !== hero), hero].map((k) => k && doby(k)).find(Boolean);
  return era ? { src: era } : null;
}

/* ---------- picks that change every day: the animated photo and the family memory. The build renders every
   candidate (hidden) and shows the build day's; scripts/home.ts shows the visitor's day with the same dayIndex. */
/** Days since 1970 in local time, the same number at build and in the browser on the same calendar day. */
export const dayIndex = (d = new Date()) => Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5);

/** Gemini clips (the MyHeritage ones are older and stay on person pages only) of people with a page. */
export const homeClips = () => CLIPS.filter((c) => /gemini/i.test(c.tool) && c.people.some((s) => who(s)));

/** Memories the family told in their own words, short enough for a card, about someone with a page. */
export const homeMemories = () => (site.memories ?? []).filter((m) => m.verbatim && m.text.length <= 220 && m.people.some((s) => who(s)));
