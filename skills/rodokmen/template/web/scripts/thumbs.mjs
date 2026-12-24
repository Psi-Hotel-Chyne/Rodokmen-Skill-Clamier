// Small WebP copies of the pictures (art review item 7): the family photos (public/img, for prints, cameos and the
// gallery; the photo viewer still opens the full JPG) and the era pictures (public/doby, for the Domů postcard and
// the story plates). `npm run data` makes them after the export (run alone: `node scripts/thumbs.mjs`), only for
// pictures that are new or changed, into public/img/s/ (gitignored like the rest of public/img), and lists them in
// src/generated/thumbs.json, which lib/thumbs.ts reads. A picture without copies keeps its file. Needs ImageMagick 7,
// like the export.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { scanOf } from './scans.mjs';

const WEB = fileURLToPath(new URL('..', import.meta.url));
const WIDTHS = [480, 960];   // the file names; lib/thumbs.ts reads the real widths from the list
const CROP = 768;   // Zápisy row crops, 6:1: twice a phone's window

/** ImageMagick geometry of a 6:1 window on the record's first box, always inside the picture, so it has no gaps. */
export function cropRegion([x0, y0, x1, y1], w, h) {
  const rw = Math.round(Math.min(Math.max((x1 - x0) * w, 480), w, h * 6)), rh = Math.round(rw / 6);
  const inside = (v, max) => Math.round(Math.min(Math.max(v, 0), max));
  const left = (x1 - x0) * w > rw ? x0 * w : ((x0 + x1) * w - rw) / 2;
  const top = y0 * h + Math.min((y1 - y0) * h, rh) / 2 - rh / 2;
  return `${rw}x${rh}+${inside(left, w - rw)}+${inside(top, h - rh)}`;
}

function magick() {
  if (spawnSync('magick', ['-version'], { stdio: 'ignore' }).status === 0) return 'magick';
  const pf = 'C:/Program Files';
  const dir = existsSync(pf) && readdirSync(pf).find((d) => d.startsWith('ImageMagick-7'));
  return dir ? join(pf, dir, 'magick.exe') : null;
}

/** key → source file: photos by their export key, era pictures as doby/<name>. */
function sources() {
  const site = JSON.parse(readFileSync(join(WEB, 'src/data/site.json'), 'utf8'));
  const out = new Map((site.docs ?? []).map((d) => [d.img, join(WEB, 'public/img', `${d.img}.jpg`)]));
  for (const f of readdirSync(join(WEB, 'public/doby'))) {
    const m = f.match(/^(.+)\.(jpe?g|png)$/i);
    if (m) out.set(`doby/${m[1]}`, join(WEB, 'public/doby', f));
  }
  return out;
}

export function makeThumbs() {
  const out = join(WEB, 'public/img/s');
  mkdirSync(out, { recursive: true });
  const manifest = join(WEB, 'src/generated/thumbs.json');
  const old = existsSync(manifest) ? JSON.parse(readFileSync(manifest, 'utf8')) : {};
  const bin = magick();
  const width = (f) => +spawnSync(bin ?? 'magick', ['identify', '-format', '%w', `${f}[0]`], { encoding: 'utf8' }).stdout;
  const list = {}, keep = new Set();
  let made = 0, missing = 0;
  for (const [key, src] of sources()) {
    if (!existsSync(src)) { missing++; continue; }
    const files = WIDTHS.map((w) => join(out, `${key}-${w}.webp`));
    files.forEach((f) => keep.add(relative(out, f)));
    const fresh = files.every((f) => existsSync(f) && statSync(f).mtimeMs >= statSync(src).mtimeMs);
    if (!fresh) {
      if (!bin) { console.warn('thumbs: ImageMagick 7 (magick) not found, pictures keep their full files'); return; }
      mkdirSync(dirname(files[0]), { recursive: true });
      const args = [src, '-auto-orient', '-strip', '-quality', '72',
        '(', '+clone', '-resize', `${WIDTHS[1]}x>`, '-write', files[1], '+delete', ')', '-resize', `${WIDTHS[0]}x>`, files[0]];
      if (spawnSync(bin, args, { stdio: 'inherit' }).status !== 0) { console.warn(`thumbs: ${key} failed, keeps its file`); continue; }
      made++;
    }
    list[key] = fresh && old[key]?.w ? old[key] : { w: files.map(width), full: width(src) };
  }
  const project = new URL('../', pathToFileURL(WEB));
  const { records = [] } = JSON.parse(readFileSync(join(WEB, 'src/data/site.json'), 'utf8'));
  let crops = 0, told = false;
  for (const rec of records.filter((x) => x.img)) {
    const name = `r/${rec.key}`, file = join(out, 'r', `${rec.key}.webp`);
    const from = scanOf(project, `${rec.key}.jpg`);
    if (!from?.size) continue;
    const at = cropRegion(rec.boxes?.[0] ?? [0, 0, 1, 1], ...from.size);
    keep.add(relative(out, file));
    if (old[name]?.at !== at || !existsSync(file) || statSync(file).mtimeMs < statSync(from.file).mtimeMs) {
      if (!bin) {   // go on: crops made earlier stay in `keep` and in the list
        if (!told) console.warn('thumbs: ImageMagick 7 (magick) not found, new records keep the word instead of crops');
        told = true;
        continue;
      }
      mkdirSync(dirname(file), { recursive: true });
      const args = [fileURLToPath(from.file), '-auto-orient', '-crop', at, '+repage', '-resize', `${CROP}x>`, '-strip', '-quality', '65', file];
      if (spawnSync(bin, args, { stdio: 'inherit' }).status !== 0) { console.warn(`thumbs: ${name} failed`); continue; }
      crops++;
    }
    list[name] = { at };
  }
  const sweep = (dir) => { for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) sweep(p); else if (!keep.has(relative(out, p))) rmSync(p);
  } };
  sweep(out);
  mkdirSync(dirname(manifest), { recursive: true });
  writeFileSync(manifest, JSON.stringify(list));
  console.log(`thumbs: ${Object.values(list).filter((x) => x.w).length} pictures, ${Object.values(list).filter((x) => x.at).length} record crops (${made + crops} new or changed${missing ? `, ${missing} without a file` : ''})`);
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) makeThumbs();
