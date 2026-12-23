// Person page behaviour:
// - [data-record] opens the record drawer from its <template id="rec-<key>">; the scan in it, and on the record's own
//   page, is scan-viewer.ts.
// - [data-photo] opens the photo lightbox (arrow keys, swipe, Esc via <dialog>): the print grows into the viewer and
//   shrinks back into it on close (art review item 4).
// - "…" in a folded "Cesta k tobě" unfolds it; [data-jump] opens and scrolls to "Jak to víme".
// Motion reads its timing from the CSS tokens and skips itself under prefers-reduced-motion.

import { closed, opened } from './back';
import { scanViewer } from './scan-viewer';

const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const ms = (name: string) => {                              // the build shortens 720ms to .72s
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return (parseFloat(v) || 0) * (/[\d.]s$/.test(v) ? 1000 : 1);
};

/** Give each crop its aspect ratio (--ar) once the image is known; the windows and the stage size from it. */
export function measure(root: ParentNode) {
  root.querySelectorAll<HTMLImageElement>('img[data-ar]').forEach((im) => {
    const set = () => {
      if (!im.naturalWidth) return;
      const ar = (im.naturalWidth / im.naturalHeight).toFixed(4);
      for (const el of [im.parentElement, im.closest<HTMLElement>('.scan-fill')]) el?.style.setProperty('--ar', ar);
    };
    if (im.complete) set(); else im.addEventListener('load', set, { once: true });
  });
}
measure(document);

/** Close a dialog with its exit animation (.is-closing in components.css), or at once under reduced motion. */
function closeSoftly(d: HTMLDialogElement) {
  if (!d.open || d.classList.contains('is-closing')) return;
  if (reduced()) { d.close(); return; }
  const done = () => { clearTimeout(t); d.removeEventListener('animationend', ended); d.classList.remove('is-closing'); d.close(); };
  const ended = (e: Event) => { if (e.target === d) done(); };
  const t = setTimeout(done, ms('--dur-exit') + 80);
  d.classList.add('is-closing');
  d.addEventListener('animationend', ended);
}

/** A same-document view transition typed "photo" (base.css), or the plain change where that is not supported. */
function photoMorph(update: () => void, done: () => void) {
  const can = !!document.startViewTransition && typeof ViewTransition !== 'undefined' && 'types' in ViewTransition.prototype && !reduced();
  if (!can) { update(); done(); return false; }
  const html = document.documentElement;
  html.classList.add('vt-local');
  const vt = document.startViewTransition({ update, types: ['photo'] });
  const end = () => { html.classList.remove('vt-local'); done(); };
  vt.finished.then(end, end);
  return true;
}

/* ---------------------------------------------------------------- record drawer */
const drawer = document.getElementById('record-drawer') as HTMLDialogElement | null;

/* A record's own page (/zapis/<key>/) shows the same content in the page. */
const recPage = document.querySelector<HTMLElement>('.rec-page');
if (recPage) scanViewer(recPage, ms);

/** A record whose <template> is not on this page (home, records index, search) is fetched from its own page
 *  /zapis/<key>/, which carries the same template; a failed fetch falls back to opening that page. */
async function fetchTemplate(key: string, url: string): Promise<HTMLTemplateElement | null> {
  try {
    const res = await fetch(url);
    if (!res.ok) return null;
    const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
    const tpl = doc.getElementById(`rec-${key}`) as HTMLTemplateElement | null;
    if (!tpl) return null;
    const own = document.importNode(tpl, true);
    document.body.append(own);
    return own;
  } catch { return null; }
}

async function openRecord(key: string, url?: string | null) {
  let tpl = document.getElementById(`rec-${key}`) as HTMLTemplateElement | null;
  if (!tpl && url) {
    tpl = await fetchTemplate(key, url);
    if (!tpl) { location.href = url; return; }
  }
  if (!drawer || !tpl) return;
  drawer.replaceChildren(tpl.content.cloneNode(true));
  scanViewer(drawer, ms);
  drawer.showModal();
  opened(closeRecord);
}
function closeRecord() { if (drawer) closeSoftly(drawer); }
drawer?.addEventListener('close', () => closed(closeRecord));

drawer?.addEventListener('click', (e) => {
  const el = e.target as HTMLElement;
  if (el === drawer || el.closest('[data-close]')) { closeSoftly(drawer); return; }   // backdrop or ×
});
drawer?.addEventListener('cancel', (e) => { e.preventDefault(); closeSoftly(drawer); });

/* ---------------------------------------------------------------- photo lightbox */
interface Clip { src: string; group: string; orig: string; anim: string; label: string }
interface Photo { src: string; caption: string; people: { href: string; name: string }[]; clip?: Clip }
const lb = document.getElementById('lightbox') as HTMLDialogElement | null;
let photos: Photo[] = [];
let index = 0;
let printSet: HTMLElement | null = null;   // the [data-photos] block the viewer was opened from

/** AI-animated photo: the original shows first; the viewer switches to the clip, which loops until they switch back
 *  to the original or close the photo. */
function clipPlayer(media: HTMLElement, clip: Clip): HTMLElement {
  const video = document.createElement('video');
  video.className = 'lb-video';
  video.src = clip.src; video.muted = true; video.playsInline = true; video.preload = 'none'; video.loop = true;
  video.setAttribute('aria-label', clip.anim);
  media.append(video);
  const seg = document.createElement('div');
  seg.className = 'seg lb-seg'; seg.setAttribute('role', 'group'); seg.setAttribute('aria-label', clip.group);
  const choice = (label: string, on: boolean) => {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', String(on));
    return b;
  };
  const origBtn = choice(clip.orig, true), animBtn = choice(clip.anim, false);
  seg.append(origBtn, animBtn);
  const show = (anim: boolean) => {
    media.classList.toggle('is-anim', anim);
    origBtn.setAttribute('aria-pressed', String(!anim)); animBtn.setAttribute('aria-pressed', String(anim));
    if (anim) { video.currentTime = 0; void video.play(); } else video.pause();
  };
  origBtn.addEventListener('click', () => show(false));
  animBtn.addEventListener('click', () => show(true));
  return seg;
}

function fillLightbox(dir = 0) {
  if (!lb) return;
  const ph = photos[index];
  const drift = dir > 0 ? 'lb-drift-r' : dir < 0 ? 'lb-drift-l' : '';
  const stage = document.createElement('div');
  stage.className = 'lb-stage';
  const im = document.createElement('img');
  im.src = ph.src; im.alt = ph.caption; if (drift) im.className = drift;
  if (ph.clip) {
    const media = document.createElement('div');
    media.className = 'lb-media';
    media.append(im);
    stage.classList.add('has-clip');
    stage.append(media, clipPlayer(media, ph.clip));
  } else stage.append(im);
  const side = document.createElement('aside');
  side.className = 'lb-side';
  const count = document.createElement('div');
  count.className = 'lb-count'; count.textContent = `${index + 1} / ${photos.length}`;
  const cap = document.createElement('p');
  cap.lang = 'cs'; cap.textContent = ph.caption;
  side.append(count, cap);
  if (ph.clip) {
    const ai = document.createElement('p');
    ai.className = 'lb-ai'; ai.textContent = ph.clip.label;
    side.append(ai);
  }
  if (ph.people.length) {
    const ppl = document.createElement('div');
    ppl.className = 'lb-people';
    ph.people.forEach((p) => { const a = document.createElement('a'); a.href = p.href; a.textContent = p.name; ppl.append(a); });
    side.append(ppl);
  }
  const btn = (cls: string, label: string, text: string) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = `lb-btn ${cls}`; b.setAttribute('aria-label', label); b.textContent = text;
    return b;
  };
  const parts: Node[] = [stage, side, btn('lb-x', lb.dataset.close ?? '', '×')];
  if (photos.length > 1) parts.push(btn('lb-prev', lb.dataset.prev ?? '', '‹'), btn('lb-next', lb.dataset.next ?? '', '›'));
  lb.replaceChildren(...parts);
}
/** The large pictures, kept once asked for. An unloaded one has no size: the print would shrink to a dot, then jump to
 *  full size when the file arrives, so the viewer waits for it, though never longer than 1.5 s. */
const large = new Map<string, HTMLImageElement>();
function loadPhoto(i: number) {
  const src = photos[(i + photos.length) % photos.length]?.src;
  if (!src) return Promise.resolve();
  let im = large.get(src);
  if (!im) { im = new Image(); im.src = src; large.set(src, im); }
  return Promise.race([im.decode().catch(() => { /* the viewer shows the alt text */ }), new Promise<void>((r) => { setTimeout(r, 1500); })]);
}
let turn = 0;   // a newer click wins over one still waiting for its picture
let wanted = 0;   // where the clicks are heading; index is the photo on show
async function step(n: number) {
  wanted = (wanted + n + photos.length) % photos.length;
  const mine = ++turn;
  await loadPhoto(wanted);
  if (mine !== turn || !lb?.open) return;
  index = wanted;
  fillLightbox(n);
  void loadPhoto(index + n);
  lb?.querySelector<HTMLElement>(n > 0 ? '.lb-next' : '.lb-prev')?.focus();
}
const bigPhoto = () => lb?.querySelector<HTMLElement>('.lb-stage img') ?? null;
/** The print of the photo on show, if it is on screen to shrink back into. */
function printOf(i: number) {
  const im = printSet?.querySelector<HTMLElement>(`[data-photo="${i}"] img`);
  const r = im?.getBoundingClientRect();
  return im && r && r.bottom > 0 && r.top < innerHeight && r.width > 0 ? im : null;
}
async function openLightbox(set: HTMLElement | null, i: number) {
  if (!lb || lb.open) return;
  printSet = set; index = wanted = i;
  photos = JSON.parse(set?.dataset.photos ?? '[]');
  const mine = ++turn;
  await loadPhoto(i);
  if (mine !== turn || lb.open) return;
  const from = printOf(i);
  if (from) from.style.viewTransitionName = 'photo';
  photoMorph(() => {
    if (from) from.style.viewTransitionName = '';
    fillLightbox(); lb.showModal(); opened(closeLightbox);
    if (from) bigPhoto()?.style.setProperty('view-transition-name', 'photo');
  }, () => bigPhoto()?.style.removeProperty('view-transition-name'));
}
function closeLightbox() {
  if (!lb?.open) return;
  turn++;
  const big = bigPhoto(), to = printOf(index);
  if (big && to) big.style.viewTransitionName = 'photo';
  photoMorph(() => {
    if (big) big.style.viewTransitionName = '';
    lb.close();
    if (big && to) to.style.viewTransitionName = 'photo';
  }, () => { if (to) to.style.viewTransitionName = ''; });
}
document.addEventListener('keydown', (e) => { if (e.code === 'Escape' && !lb?.open) turn++; });   // changed their mind while it loads
lb?.addEventListener('cancel', (e) => { e.preventDefault(); closeLightbox(); });
lb?.addEventListener('click', (e) => {
  const el = e.target as HTMLElement;
  if (el.closest('.lb-x') || el.classList.contains('lb-stage')) closeLightbox();
  else if (el.closest('.lb-prev')) step(-1);
  else if (el.closest('.lb-next')) step(1);
});
lb?.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); });
lb?.addEventListener('close', () => { lb.querySelector('video')?.pause(); closed(closeLightbox); });
let x0: number | null = null;
lb?.addEventListener('pointerdown', (e) => { x0 = e.clientX; });
lb?.addEventListener('pointerup', (e) => { if (x0 !== null && Math.abs(e.clientX - x0) > 50) step(e.clientX < x0 ? 1 : -1); x0 = null; });

/* ---------------------------------------------------------------- one listener for the page */
document.addEventListener('click', (e) => {
  const el = e.target as HTMLElement;
  const rec = el.closest<HTMLElement>('[data-record]');
  if (rec && drawer && !drawer.contains(rec) && !(e as MouseEvent).ctrlKey && !(e as MouseEvent).metaKey) {
    e.preventDefault();
    openRecord(rec.dataset.record!, rec.getAttribute('href'));
    return;
  }
  const ph = el.closest<HTMLElement>('[data-photo]');
  if (ph && lb) {
    openLightbox(ph.closest<HTMLElement>('[data-photos]'), Number(ph.dataset.photo) || 0);
    return;
  }
  const more = el.closest('.path-more button');
  if (more) { more.closest('.path')?.classList.remove('collapsed'); return; }
  const jump = el.closest<HTMLElement>('[data-jump]');
  if (jump) {
    e.preventDefault();
    const target = document.getElementById(jump.dataset.jump!);
    const det = target?.querySelector('details');
    if (det) det.open = true;
    target?.scrollIntoView({ behavior: reduced() ? 'auto' : 'smooth' });
  }
});
