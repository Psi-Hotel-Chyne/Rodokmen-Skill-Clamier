// The entries' scans in full size, copied as they are into public/img/z/ (gitignored) for the scan viewer, which draws
// its own pencil: the export has the red box burned into public/zdroje/. Their sizes go to src/generated/scans.json,
// the marked fields to src/generated/pole_zapisu.json, because the site alone (web/) is built where ../data/ is not.
// `npm run data` runs it; alone: `node scripts/scans.mjs`.
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

/** EXIF orientation 5-8: the browser shows the picture turned, width and height swapped. */
function turned(b, at, end) {
  if (b.toString('latin1', at, at + 6) !== 'Exif\0\0') return false;
  const tiff = at + 6, le = b[tiff] === 0x49;
  const u16 = (o) => (le ? b.readUInt16LE(o) : b.readUInt16BE(o));
  const ifd = tiff + (le ? b.readUInt32LE(tiff + 4) : b.readUInt32BE(tiff + 4));
  if (ifd + 2 > end) return false;
  for (let e = ifd + 2, n = u16(ifd); n > 0 && e + 12 <= end; n--, e += 12) {
    if (u16(e) === 0x0112) return u16(e + 8) >= 5;
  }
  return false;
}

/** [width, height] as shown, from the header of a JPEG (or a PNG saved as .jpg); null when it cannot be read. */
export function imageSize(file) {
  const b = readFileSync(file);
  if (b.length >= 24 && b.readUInt32BE(0) === 0x89504e47) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  if (b[0] !== 0xff || b[1] !== 0xd8) return null;
  let swap = false;
  for (let i = 2; i + 4 <= b.length;) {
    if (b[i] !== 0xff) return null;
    const m = b[i + 1];
    if (m === 0xff) { i++; continue; }                                 // fill byte
    if (m === 0x01 || (m >= 0xd0 && m <= 0xd9)) { i += 2; continue; }  // markers without a length
    const end = i + 2 + b.readUInt16BE(i + 2);
    if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) {
      if (i + 9 > b.length) return null;
      const h = b.readUInt16BE(i + 5), w = b.readUInt16BE(i + 7);
      return w && h ? (swap ? [h, w] : [w, h]) : null;
    }
    if (m === 0xe1 && end <= b.length && end >= i + 18) swap ||= turned(b, i + 4, end);
    i = end;
  }
  return null;
}

/** The full scan; the crop where there is no full scan or it was cut differently, because the red boxes belong to the
 *  crop. { file, size }, size null when a file cannot be measured; null without any scan. */
export function scanOf(project, name) {
  const [full, crop] = ['zdroje', 'vyrezy'].map((dir) => {
    const file = new URL(`${dir}/${name}`, project);
    return existsSync(file) ? { file, size: imageSize(file) } : null;
  });
  if (!full || !crop) return full ?? crop;
  if (!full.size) return full;
  if (!crop.size) return crop;
  const [w, h] = full.size, [cw, ch] = crop.size;
  return Math.abs((cw / ch) / (w / h) - 1) > 0.02 ? crop : full;
}

/** Only entries the viewer can draw: a hand-edited file must not break the build (tools/kontrola.py says what is wrong). */
function readMarks(project) {
  const file = new URL('data/pole_zapisu.json', project);
  if (!existsSync(file)) return {};
  try {
    const all = JSON.parse(readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
    const phrase = (p) => typeof p === 'string' || (Array.isArray(p) && typeof p[0] === 'string' && Number.isInteger(p[1]));
    const box = (b) => Array.isArray(b) && b.length === 4 && b.every(Number.isFinite);
    const usable = (f) => f && [f.cs, f.orig, f.boxes].every(Array.isArray) && [...f.cs, ...f.orig].every(phrase)
      && f.boxes.length > 0 && f.boxes.every(box);
    return Object.fromEntries(Object.entries(all).filter(([, m]) => Array.isArray(m?.fields) && m.fields.every(usable)));
  } catch {
    console.warn('web: data/pole_zapisu.json nejde přečíst (poškozený JSON), zápisy budou bez klikacích slov.');
    return {};
  }
}

export function copyScans(web = new URL('../', import.meta.url)) {
  const project = new URL('../', web), out = new URL('public/img/z/', web), generated = new URL('src/generated/', web);
  const site = JSON.parse(readFileSync(new URL('src/data/site.json', web), 'utf8'));
  const sizes = {};
  mkdirSync(out, { recursive: true });
  mkdirSync(generated, { recursive: true });
  let copied = 0;
  for (const { key } of site.records.filter((r) => r.img)) {
    const from = scanOf(project, `${key}.jpg`), to = new URL(`${key}.jpg`, out);
    if (!from) continue;
    if (!from.size) {
      console.warn(`web: u obrázku ${from.file.pathname.split('/').slice(-2).join('/')} neumím zjistit rozměry `
        + '(poškozený soubor nebo jiný formát než JPEG/PNG), zápis bude bez prohlížeče.');
      continue;
    }
    sizes[key] = from.size;
    if (existsSync(to) && statSync(to).size === statSync(from.file).size && statSync(to).mtimeMs >= statSync(from.file).mtimeMs) continue;
    copyFileSync(from.file, to);
    copied++;
  }
  for (const f of readdirSync(out)) if (!(f.slice(0, -4) in sizes)) rmSync(new URL(f, out));
  writeFileSync(new URL('scans.json', generated), JSON.stringify(sizes));
  writeFileSync(new URL('pole_zapisu.json', generated), JSON.stringify(readMarks(project)));
  console.log(`scans: ${Object.keys(sizes).length} for the viewer (${copied} new or changed)`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) copyScans();
