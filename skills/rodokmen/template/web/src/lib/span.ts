// Where the timeline (Doby) and the map's decades (Místa) start: the earliest year anyone in the data is attested
// (time-core.ts startYear). The browser islands get it in their page JSON.
import { site, type Person } from './site';
import { firstDecade, startYear } from './time-core';

function* years(): Generator<number> {
  for (const p of Object.values(site.people) as Person[]) {
    if (p.birth?.date?.y) yield p.birth.date.y;
    if (p.death?.date?.y) yield p.death.date.y;
    for (const e of p.events ?? []) {
      if (e.date?.y) yield e.date.y;
      for (const y of e.years ?? []) yield y;
    }
  }
}
export const Y0 = startYear(years());
export const D0 = firstDecade(Y0);
