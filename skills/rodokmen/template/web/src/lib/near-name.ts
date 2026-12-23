// Search (scripts/search.ts): when a typed name belongs to nobody, the family's surname one typo away.
export const fold = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
export const words = (s: string): string[] => fold(s).match(/\p{L}+/gu) ?? [];

/** Every typed word starts one of the name's words, as the search itself matches. */
export const named = (query: string, name: string) => {
  const parts = words(name), typed = words(query);
  return typed.length > 0 && typed.every((w) => parts.some((p) => p.startsWith(w)));
};

/** One letter added, dropped or changed, or two neighbours swapped. */
export function oneEdit(a: string, b: string): boolean {
  if (a === b || Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  while (a[i] === b[i]) i++;
  if (a.length !== b.length) return a.length > b.length ? a.slice(i + 1) === b.slice(i) : b.slice(i + 1) === a.slice(i);
  return a.slice(i + 1) === b.slice(i + 1) || (a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2));
}

/** The query with each word that starts no surname swapped for the most common surname one edit away, or null.
 *  Words under four letters stay (one edit turns them into almost anything), and so do words the site itself uses:
 *  "kovář" is a smith, not a mistyped Kolář, and "kovárn" is on its way to "kovárna". */
export function nearQuery(query: string, surnames: Record<string, number>, used = new Set<string>()): string | null {
  const known = [...used];
  const all = Object.entries(surnames).sort((a, b) => b[1] - a[1]).map(([name]) => ({ name, bare: fold(name) }));
  let swapped = false;
  const out = query.trim().split(/\s+/).map((typed) => {
    const w = fold(typed);
    if (w.length < 4 || known.some((u) => u.startsWith(w)) || all.some((s) => s.bare.startsWith(w))) return typed;
    const hit = all.find((s) => oneEdit(w, s.bare));
    swapped ||= !!hit;
    return hit?.name ?? typed;
  });
  return swapped ? out.join(' ') : null;
}
