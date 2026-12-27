// Search over the local Pagefind index (integrations/pagefind.mjs). The header button opens
// the search dialog (also "/" or Ctrl+K); without JS it is a link to /hledat/. Matching ignores diacritics
// ("novak" finds "Novák"). Results are grouped by the page type each page declares (data-pagefind-meta="typ").
// Person pages declare their surname as a filter, so a typo can be answered from the index itself (lib/near-name.ts).
import { named, nearQuery, words } from '../lib/near-name';
import { excerptOf } from '../lib/excerpt';
interface PFResult { url: string; excerpt: string; content: string; meta: Record<string, string>; sub_results?: { url: string }[] }
interface PF { search: (q: string) => Promise<{ results: { data: () => Promise<PFResult> }[] }>; filters: () => Promise<Record<string, Record<string, number>>>; init?: () => Promise<void> }

let pf: Promise<PF | null> | null = null;
const load = () => (pf ??= import(/* @vite-ignore */ '/pagefind/pagefind.js').then(async (m: PF) => { await m.init?.(); return m; }).catch(() => null));

const ORDER = ['person', 'story', 'place', 'record', 'question'];
const SHOWN = 8, LOADED = 40;
const titleOf = (d: PFResult) => (d.meta.title ?? d.url).replace(/\s*·.*$/, '');
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);

function wire(form: HTMLFormElement) {
  const input = form.querySelector<HTMLInputElement>('input[type="search"]')!;
  const out = form.querySelector<HTMLElement>('.sx-res')!;
  const hint = form.querySelector<HTMLElement>('.sx-hint');
  let seq = 0, timer = 0;
  const run = async () => {
    const q = input.value.trim();
    const my = ++seq;
    if (hint) hint.hidden = !!q;
    if (q.length < 2) { out.replaceChildren(); return; }
    const api = await load();
    if (my !== seq) return;
    if (!api) { out.innerHTML = `<p class="sx-none">${esc(form.dataset.dev ?? '')}</p>`; return; }
    const find = async (text: string) => {
      const res = await api.search(text);
      return { total: res.results.length, data: await Promise.all(res.results.slice(0, LOADED).map((r) => r.data())) };
    };
    let { total, data } = await find(q);
    let note = '';
    if (!data.some((d) => named(q, titleOf(d)))) {   // nobody and nothing is called that
      const near = nearQuery(q, (await api.filters()).prijmeni ?? {}, new Set(data.flatMap((d) => words(d.content))));
      const other = near && await find(near);
      if (near && other && other.data.some((d) => d.meta.typ === 'person' && named(near, titleOf(d)))) {
        ({ total, data } = other);
        note = `<p class="sx-near">${esc((form.dataset.near ?? '').replace('{q}', q).replace('{s}', near))}</p>`;
      }
    }
    if (my !== seq) return;
    if (!data.length) { out.innerHTML = `<p class="sx-none">${esc((form.dataset.none ?? '').replace('{q}', q))}</p>`; return; }
    const groups = new Map<string, PFResult[]>();
    for (const d of data) {
      const k = ORDER.includes(d.meta.typ) ? d.meta.typ : 'story';
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k)!.push(d);
    }
    const cut = total > LOADED ? `<p class="sx-none">${esc((form.dataset.cut ?? '').replace('{n}', String(total)))}</p>` : '';
    out.innerHTML = note + ORDER.filter((k) => groups.has(k)).map((k) => {
      const list = groups.get(k)!;
      const label = form.dataset[`g${k[0].toUpperCase()}${k.slice(1)}`] ?? k;
      return `<section class="sx-g"><h3>${esc(label)} <span class="num">${list.length}</span></h3><ul>${list.map((d, n) => {
        const title = titleOf(d);
        const yrs = d.meta.yrs ? ` <span class="sx-y">${esc(d.meta.yrs)}</span>` : '';
        // A list page (Zajímavosti, Jména, Co hledáme, Vzpomínky): land on the card the excerpt came from.
        const to = k === 'person' ? d.url : (d.sub_results?.[0]?.url ?? d.url);
        return `<li${n < SHOWN ? '' : ' hidden'}><a href="${esc(to)}"><span class="sx-t">${esc(title)}${yrs}</span><span class="sx-x">${excerptOf(d.excerpt, d.content, title)}</span></a></li>`;
      }).join('')}</ul>${list.length > SHOWN ? `<button type="button" class="btn ghost sx-more">${esc((form.dataset.all ?? '').replace('{n}', String(list.length)))}</button>` : ''}</section>`;
    }).join('') + cut;
  };
  input.addEventListener('input', () => { clearTimeout(timer); timer = window.setTimeout(run, 140); });
  input.addEventListener('focus', () => { load(); }, { once: true });
  form.addEventListener('submit', (e) => { e.preventDefault(); clearTimeout(timer); run(); });
  // Arrow down from the field moves into the results; Enter on a result follows it (native link).
  input.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown') { out.querySelector<HTMLElement>('a')?.focus(); e.preventDefault(); } });
  out.addEventListener('keydown', (e) => {
    const links = [...out.querySelectorAll<HTMLElement>('li:not([hidden]) a')], i = links.indexOf(document.activeElement as HTMLElement);
    if (e.key === 'ArrowDown' && i >= 0) { links[i + 1]?.focus(); e.preventDefault(); }
    if (e.key === 'ArrowUp' && i >= 0) { (i ? links[i - 1] : input).focus(); e.preventDefault(); }
  });
  out.addEventListener('click', (e) => {
    const more = (e.target as HTMLElement).closest('.sx-more');
    if (!more) return;
    const rest = [...more.parentElement!.querySelectorAll<HTMLElement>('li[hidden]')];
    rest.forEach((li) => (li.hidden = false));
    rest[0]?.querySelector('a')?.focus();
    more.remove();
  });
  return { input, run };
}

const forms = [...document.querySelectorAll<HTMLFormElement>('form[data-search]')].map((f) => ({ f, ...wire(f) }));

// The /hledat/ page: ?q= from the URL (a no-JS submit lands here too).
const page = forms.find((x) => !x.f.closest('dialog'));
const q0 = new URLSearchParams(location.search).get('q');
if (page && q0) { page.input.value = q0; page.run(); }

// The header dialog.
const dlg = document.getElementById('search') as HTMLDialogElement | null;
const btn = document.getElementById('search-btn');
const inDialog = forms.find((x) => x.f.closest('dialog'));
const open = () => {
  if (!dlg || dlg.open) return;
  dlg.showModal();
  inDialog?.input.focus();
  inDialog?.input.select();
};
btn?.addEventListener('click', (e) => {
  if (page) { e.preventDefault(); page.input.focus(); return; }   // already on /hledat/
  if (!dlg) return;
  e.preventDefault();
  open();
});
dlg?.addEventListener('click', (e) => { if (e.target === dlg || (e.target as HTMLElement).closest('[data-close]')) dlg.close(); });
document.addEventListener('keydown', (e) => {
  const tag = (e.target as HTMLElement).tagName;
  const typing = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (e.target as HTMLElement).isContentEditable;
  if ((e.key === '/' && !typing) || (e.key.toLowerCase() === 'k' && (e.ctrlKey || e.metaKey))) {
    e.preventDefault();
    if (page) page.input.focus(); else open();
  }
});
