// The second fan (/strom/druhy/): the ancestors of one chosen person, osoby.py DRUHY_STROM. For a half-sibling's other
// parent, a husband or a wife, a cousin's other side: people who are no ancestors of person 1 and so have no Kekulé
// number. Numbers are worked out here from everybody's parents, so the first tree's people can appear in it too.
import type { FamilyGraph } from './relations.ts';

type Nodes = Pick<FamilyGraph, 'nodes'>;

/** Kekulé numbers counted from `root`: [number, slug] of each person once, and the further slots of someone who sits in the
 *  tree twice as [slot, main number] (as repeats.ts does for the first tree). */
export function numbered(graph: Nodes, root: string): { people: [number, string][]; also: [number, number][] } {
  const first = new Map<string, number>();
  const also: [number, number][] = [];
  let ring: [number, string, string[]][] = graph.nodes.has(root) ? [[1, root, []]] : [];
  while (ring.length) {
    const next: typeof ring = [];
    for (const [k, slug, path] of ring) {
      if (first.has(slug)) also.push([k, first.get(slug)!]); else first.set(slug, k);
      for (const p of graph.nodes.get(slug)!.parents) {
        const n = graph.nodes.get(p), up = 2 * k + (n?.sex === 'F' ? 1 : 0);
        // `path` stops data where someone is their own ancestor; 2 ** 30 is the bit-shift limit of the fan.
        if (n && p !== slug && !path.includes(p) && up < 2 ** 30 && !next.some(([x]) => x === up)) next.push([up, p, [...path, slug]]);
      }
    }
    ring = next;
  }
  return { people: [...first].map(([slug, k]) => [k, slug]), also };
}
