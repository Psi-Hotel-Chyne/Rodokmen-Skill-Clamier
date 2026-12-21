// An ancestor can sit in the tree twice (SAME in data/osoby.py: distant cousins who married). The export keeps one
// person at the main Kekulé number and lists the other numbers in `also`. Views that draw by number need every slot
// such a person and their ancestors fill. Pure, no Astro imports.
export interface Slotted { k: number; also?: { k: number }[] }

/** Repeated slots as [slot, main number]. A slot with its own person keeps that person. */
export function repeatedSlots(people: Slotted[]): [number, number][] {
  const own = new Set(people.map((p) => p.k));
  const main = new Map<number, number>();
  for (const p of people) for (const a of p.also ?? []) if (!own.has(a.k)) main.set(a.k, p.k);
  const slots = new Map(main);
  const at = (k: number) => (own.has(k) ? k : main.get(k));
  const walk = (slot: number, k: number, path: number[]) => {
    for (const side of [0, 1]) {
      const s = 2 * slot + side, parent = at(2 * k + side);
      // `path` stops data where someone is their own ancestor (kontrola.py reports it); 2 ** 30 is the bit-shift limit.
      if (parent === undefined || path.includes(parent) || s >= 2 ** 30 || own.has(s) || main.has(s)) continue;
      slots.set(s, parent);
      walk(s, parent, [...path, parent]);
    }
  };
  for (const [slot, k] of main) walk(slot, k, [k]);
  return [...slots].sort((a, b) => a[0] - b[0]);
}
