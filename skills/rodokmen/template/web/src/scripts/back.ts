// Back closes what is open. Opening a panel adds one history entry and Back closes the panel instead of leaving the
// page; closing it any other way steps back over that entry, without moving the page. A link followed from a panel
// takes the entry's place, so no dead step is left over, unless the panel is in the URL (`inUrl`): then Back returns
// to it. Call opened() only for what the reader opened. A panel shown on load calls restored(): it adds no entry,
// also because the page may be prerendered.
interface Panel { close: () => void; inUrl: boolean }
const open: Panel[] = [];
let returning = false;   // our own history.back() is on its way

function push() {
  history.scrollRestoration = 'manual';   // for the entry we come back to: the page stays where the reader is
  history.pushState({ ...history.state, panel: true }, '');
  history.scrollRestoration = 'auto';
}

export function opened(close: () => void, inUrl = false) {
  if (open.some((p) => p.close === close)) return;
  open.push({ close, inUrl });
  if (!returning) push();
}

/** A panel the URL opened: on an entry of ours (Back from a followed link, a reload) Back closes it again. */
export function restored(close: () => void) {
  if (history.state?.panel) open.push({ close, inUrl: true });
}

export function closed(close: () => void) {
  if (open[open.length - 1]?.close !== close) return;
  open.pop();
  returning = true;
  history.back();
}

addEventListener('popstate', () => {
  history.scrollRestoration = 'auto';
  if (returning) { returning = false; if (open.length) push(); return; }
  open.pop()?.close();
});

// on window: whoever handles the click itself has called preventDefault by now
addEventListener('click', (e) => {
  const a = (e.target as Element).closest('a[href]');
  if (!open.length || open.every((p) => p.inUrl)) return;
  if (!(a instanceof HTMLAnchorElement) || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (a.target || a.hasAttribute('download') || a.origin !== location.origin) return;
  e.preventDefault();
  while (open.length) open.pop()!.close();
  location.replace(a.href);
});
