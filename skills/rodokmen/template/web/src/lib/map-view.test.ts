import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fitView, moveLabel, type Pt } from './map-view.ts';

const relief = JSON.parse(readFileSync(new URL('./relief.json', import.meta.url), 'utf8'));
const KY = 111.195, KX = Math.cos((relief.latC * Math.PI) / 180) * KY;
const mid = { lon: (relief.bounds.west + relief.bounds.east) / 2, lat: (relief.bounds.south + relief.bounds.north) / 2 };
const home = [mid, { lon: mid.lon + 0.1, lat: mid.lat - 0.05 }];
const seen = (pts: Pt[], W: number, H: number) => {
  const v = fitView(relief.bounds, KX, KY, pts, W, H, 20, 20, 26, 1);
  return pts.map((p) => Math.abs(p.lon - v.lon) * KX * v.s <= W / 2 + 0.5 && Math.abs(p.lat - v.lat) * KY * v.s <= H / 2 + 0.5);
};

test('a place overseas never pushes the home villages off the map', () => {
  for (const far of [{ lon: -87.6, lat: 41.9 }, { lon: 17.2, lat: 45.6 }, { lon: 25.3, lat: 50.7 }]) {
    for (const [W, H] of [[1200, 700], [390, 260]]) assert.deepEqual(seen([...home, far], W, H).slice(0, 2), [true, true]);
  }
});

test('a place just outside the relief is on the map with the others', () => {
  assert.deepEqual(seen([...home, { lon: 14.29, lat: 48.31 }], 1200, 700), [true, true, true]);
});

test('places only abroad: the map is never empty', () => {
  assert.ok(seen([{ lon: -87.6, lat: 41.9 }, { lon: -87.9, lat: 41.8 }, { lon: 30, lat: 46 }], 390, 260).filter(Boolean).length >= 2);
  assert.ok(seen([{ lon: -87.6, lat: 41.9 }, { lon: 30, lat: 46 }], 390, 260).some(Boolean));
});

test('a label is hidden when it gets crowded and comes back after a zoom', () => {
  const cls = new Set<string>(), at: Record<string, string> = {};
  const e = { setAttribute: (k: string, v: string) => { at[k] = v; }, classList: { toggle: (c: string, on: boolean) => { on ? cls.add(c) : cls.delete(c); return on; } } } as unknown as Element;
  moveLabel(e, { x: 10, y: 20, anchor: 'start', crowd: true });
  assert.ok(cls.has('is-crowded'));
  moveLabel(e, { x: 11.25, y: 20, anchor: 'end' });
  assert.ok(!cls.has('is-crowded'));
  assert.deepEqual(at, { x: '11.3', y: '20.0', 'text-anchor': 'end' });
});
