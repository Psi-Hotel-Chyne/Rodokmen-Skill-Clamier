// Lives on a time axis, shared by the build (timeline rows, era pages' "who was alive")
// and the browser (year cursor, phone sheet "V roce X žili"). Pure TypeScript, no DOM.
// Honest dates: a bar is drawn only for what the records say. Exact = solid, square end; approximate = the end
// fades over ±5 years; "mezi A a B" = solid to A, hatched to B; "před/po" = hatched to the bound or a fade after
// it; unknown death = solid to the last attested year, then a 15-year fade, never a guessed end; unknown birth =
// fade in from the first attested year; no dates at all = a dotted line between attested years.
export const Y1 = 2000, NOW = new Date().getFullYear();
const FIRST = 1740, FLOOR = 1600;

/** The axis starts at the earliest attested year (years up to 1600 are ignored as typos), floored to a decade, and
 *  never later than 1740, so a tree that starts later keeps the axis it always had. */
export const startYear = (years: Iterable<number>): number => {
  let m = FIRST;
  for (const y of years) if (y > FLOOR && y < m) m = y;
  return Math.floor(m / 10) * 10;
};
/** The map's decades start on a half-century (its scale labels are every 50 years); 1750 for the default start. */
export const firstDecade = (y0: number) => (y0 < FIRST ? Math.floor(y0 / 50) * 50 : 1750);
export const decadesFrom = (d0: number) => Array.from({ length: (Y1 - d0) / 10 + 1 }, (_, i) => d0 + i * 10);
export const decadeOf = (y: number, d0: number) => Math.min(Y1, Math.max(d0, Math.floor(y / 10) * 10));
/** Axis labels every `step` years between a and b. */
export const yearsEvery = (a: number, b: number, step: number) => Array.from({ length: Math.floor(b / step) - Math.ceil(a / step) + 1 }, (_, i) => (Math.ceil(a / step) + i) * step);
const FADE = 15, AP = 5, MAX_AGE = 75;

export interface End { kind: 'exact' | 'approx' | 'range' | 'before' | 'after'; y: number; lo?: number; hi?: number }
export interface TPerson {
  slug: string; name: string; sex: 'M' | 'F'; c: number;   // c = colour slot (0 neutral, 1..8 line, 9 accent)
  b?: End; d?: End; att: number[]; liv?: 1;
}
export interface Seg { t: 'in' | 'solid' | 'out' | 'hatch' | 'dots'; a: number; b: number }
export interface Plan { p: TPerson; segs: Seg[]; start: number | null; solidEnd: number; extent: number; arrow: boolean; kind: 'bar' | 'dots' }

/** From a life to bar segments in years. Never invents an end. */
export function makePlan(p: TPerson): Plan {
  const b = p.b, d = p.d, att = p.att;
  const pl: Plan = { p, segs: [], start: b ? b.y : null, solidEnd: 0, extent: 0, arrow: false, kind: 'bar' };
  const first = att[0];
  if (!b && !d && !p.liv) {
    if (att.length) pl.segs.push({ t: 'dots', a: att[0], b: att[att.length - 1] });
    pl.kind = 'dots';
    pl.solidEnd = att[att.length - 1] ?? 0; pl.extent = pl.solidEnd;
    return pl;
  }
  let s0: number, s: number;
  if (b) {
    s0 = b.y;
    if (b.kind === 'approx') { pl.segs.push({ t: 'in', a: b.y - AP, b: b.y + AP }); s = b.y + AP; } else s = b.y;
  } else if (first != null) {
    s0 = first; pl.segs.push({ t: 'in', a: first - FADE, b: first }); s = first;
  } else {
    s0 = (d!.lo ?? d!.y) - FADE; pl.segs.push({ t: 'in', a: s0, b: s0 + FADE }); s = s0 + FADE;
  }
  const lastAtt = (limit: number) => { const c = att.filter((y) => y >= s0 && y <= limit); return c.length ? Math.max(...c) : s0; };
  let se: number, ext: number, tail: Seg | null = null;
  if (p.liv) { se = Y1; ext = NOW; pl.arrow = true; }
  else if (!d) { const la = lastAtt(Infinity); se = la; ext = la + FADE; tail = { t: 'out', a: la, b: la + FADE }; }
  else if (d.kind === 'exact') { se = d.y; ext = d.y; if (d.y > Y1) pl.arrow = true; }
  else if (d.kind === 'approx') { se = d.y - AP; ext = d.y; tail = { t: 'out', a: d.y - AP, b: d.y + AP }; }
  else if (d.kind === 'range') { se = d.lo!; ext = d.hi!; tail = { t: 'hatch', a: d.lo!, b: d.hi! }; }
  else if (d.kind === 'before') { se = Math.min(lastAtt(d.y), d.y); ext = d.y; tail = { t: 'hatch', a: se, b: d.y }; }
  else { se = d.y; ext = d.y + FADE; tail = { t: 'out', a: d.y, b: d.y + FADE }; }
  if (s > se) s = se;
  pl.segs.push({ t: 'solid', a: s, b: se });
  if (tail) pl.segs.push(tail);
  pl.solidEnd = se; pl.extent = ext;
  return pl;
}

/** Age in a year, only where the birth is known; approximate when the birth is, or the person may be dead. */
export function ageAt(pl: Plan, y: number): { age: number; approx: boolean } | null {
  const b = pl.p.b;
  if (!b || pl.kind === 'dots' || y < b.y || y > Math.min(pl.extent, pl.p.liv ? NOW : 9999)) return null;
  const age = y - b.y;
  if (age === 0 && b.kind !== 'exact') return null;
  return { age, approx: b.kind !== 'exact' || y > pl.solidEnd };
}

export interface Alive { aged: { i: number; age: number; approx: boolean; nod: boolean }[]; seen: number[] }

/** Who was alive in a year (living relatives are left out): with an age where the birth is known, else
 *  "recorded around then" (an attested year within 8 years). Unknown death counts at most 75 years. */
export function alive(plans: Plan[], year: number, seenFrom = year - 8, seenTo = year + 8): Alive {
  const aged: Alive['aged'] = [], seen: number[] = [];
  plans.forEach((pl, i) => {
    const p = pl.p, b = p.b, d = p.d;
    if (p.liv) return;
    if (b) {
      if (b.y > year) return;
      const age = year - b.y;
      if (age === 0 && b.kind !== 'exact') return;
      let ok: boolean, nod = false;
      if (!d) { nod = true; ok = age <= MAX_AGE; }
      else if (d.kind === 'range') ok = year <= d.lo!;
      else if (d.kind === 'before') ok = year <= pl.solidEnd && age <= MAX_AGE;
      else ok = year <= d.y;
      if (ok) aged.push({ i, age, approx: b.kind !== 'exact', nod });
    } else if (p.att.some((a) => a >= seenFrom && a <= seenTo)) seen.push(i);
  });
  aged.sort((x, y) => y.age - x.age || x.i - y.i);
  return { aged, seen };
}

/** Positions from the axis start y0: desktop rows use calc() on --ppy (pixels per year, set by CSS from the container
 *  width), the phone strip uses percentages, legends fixed pixels. */
export interface Pos { y0: number; pos: (y: number) => string; len: (n: number) => string }
export const desktopPos = (y0: number): Pos => ({ y0, pos: (y) => `calc(var(--ppy) * ${(y - y0).toFixed(2)})`, len: (n) => `calc(var(--ppy) * ${n.toFixed(2)})` });
export const phonePos = (y0: number): Pos => {
  const span = Y1 - y0;
  return { y0, pos: (y) => `${(((y - y0) / span) * 100).toFixed(3)}%`, len: (n) => `${((n / span) * 100).toFixed(3)}%` };
};

/** One life as bar segments (rows, phone strip and legend share it). */
export function barHTML(pl: Plan, P: Pos): string {
  let h = '';
  const cl = (a: number, b: number) => [Math.max(a, P.y0 - 5), Math.min(b, Y1)];
  for (const s of pl.segs) {
    if (s.t === 'dots') {
      const [a, b] = cl(s.a, s.b);
      if (b > a) h += `<i class="seg s-dots" style="left:${P.pos(a)};width:${P.len(b - a)}"></i>`;
      for (const y of new Set([s.a, s.b, ...pl.p.att])) if (y >= P.y0 && y <= Y1) h += `<i class="s-dot" style="left:${P.pos(y)}"></i>`;
      continue;
    }
    const [a, b] = cl(s.a, s.b);
    if (b <= a && s.t !== 'solid') continue;
    h += `<i class="seg s-${s.t}" style="left:${P.pos(a)};width:${P.len(Math.max(b - a, s.t === 'solid' ? 0.4 : 0))}"></i>`;
  }
  if (pl.arrow) h += `<i class="s-arrow" style="left:${P.pos(Y1)}"></i>`;
  return h;
}

export const colorVar = (c: number) => (c === 9 ? 'var(--accent)' : `var(--line-${c})`);
