// Which part of the world the map of places shows. Kept apart from map-core.ts so map-view.test.ts can run it in plain Node.
export interface Pt { lon: number; lat: number }
export interface View { lon: number; lat: number; s: number }   // s = pixels per km
export interface Bounds { west: number; east: number; south: number; north: number }

const inside = (b: Bounds) => (p: Pt) => p.lon >= b.west && p.lon <= b.east && p.lat >= b.south && p.lat <= b.north;

/** The view that fits these places into W x H with padding, at most maxS and at least minS px per km. When a place
 *  overseas would push the others out of sight at minS, the view stays with the places on the relief. */
export function fitView(b: Bounds, kx: number, ky: number, pts: Pt[], W: number, H: number, padX: number, padY: number, maxS: number, minS: number): View {
  const lo = Math.min(...pts.map((p) => p.lon)), hi = Math.max(...pts.map((p) => p.lon));
  const la = Math.min(...pts.map((p) => p.lat)), lb = Math.max(...pts.map((p) => p.lat));
  const w = (hi - lo) * kx, h = (lb - la) * ky;
  const s = Math.max(Math.min((W - 2 * padX) / Math.max(w, 0.5), (H - 2 * padY) / Math.max(h, 0.5), maxS), minS);
  const home = pts.filter(inside(b));
  if (home.length < pts.length && (w * s > W || h * s > H)) {
    if (home.length) return fitView(b, kx, ky, home, W, H, padX, padY, maxS, minS);
    const mid = (xs: number[]) => xs.sort((x, y) => x - y)[Math.floor(xs.length / 2)];
    const cx = mid(pts.map((p) => p.lon)), cy = mid(pts.map((p) => p.lat));
    const d = pts.map((p) => Math.hypot((p.lon - cx) * kx, (p.lat - cy) * ky));
    const far = d.indexOf(Math.max(...d));
    return fitView(b, kx, ky, pts.filter((_, i) => i !== far), W, H, padX, padY, maxS, minS);
  }
  return clampTo(b, kx, ky, { lon: (lo + hi) / 2, lat: (la + lb) / 2, s }, pts, W, H);
}

/** Keeps the relief under the whole view where it can; not with a place outside the relief, which would go out of sight. */
export function clampTo(b: Bounds, kx: number, ky: number, v: View, pts: Pt[], W: number, H: number): View {
  if (!pts.every(inside(b))) return v;
  const hl = W / 2 / (kx * v.s), ha = H / 2 / (ky * v.s);
  return {
    s: v.s,
    lon: hl * 2 < b.east - b.west ? Math.min(b.east - hl, Math.max(b.west + hl, v.lon)) : (b.east + b.west) / 2,
    lat: ha * 2 < b.north - b.south ? Math.min(b.north - ha, Math.max(b.south + ha, v.lat)) : (b.north + b.south) / 2,
  };
}

/** Moves a label to its new spot. Which labels are crowded depends on the size and zoom, so the class moves with it. */
export function moveLabel(e: Pick<Element, 'setAttribute' | 'classList'>, l: { x: number; y: number; anchor: string; crowd?: boolean }): void {
  e.setAttribute('x', l.x.toFixed(1));
  e.setAttribute('y', l.y.toFixed(1));
  e.setAttribute('text-anchor', l.anchor);
  e.classList.toggle('is-crowded', !!l.crowd);
}
