// Back closes what is open. Opening a panel adds one history entry and Back closes the panel instead of leaving the
// page; closing it any other way steps back over that entry, and a link followed from a panel takes its place, so no
// dead step is left over. Call opened() only for what the reader opened: a panel shown on load (from the URL) must
// not add an entry, also because the page may be prerendered.
const open: (() => void)[] = [];
let returning = false;   // our own history.back() is on its way

const push = () => history.pushState({ ...history.state, panel: true }, '');

export function opened(close: () => void) {
  if (open.includes(close)) return;
  open.push(close);
  if (!returning) push();
}

export function closed(close: () => void) {
  if (open[open.length - 1] !== close) return;
  open.pop();
  returning = true;
  history.back();
}

addEventListener('popstate', () => {
  if (returning) { returning = false; if (open.length) push(); return; }
  open.pop()?.();
});

// on window: whoever handles the click itself has called preventDefault by now
addEventListener('click', (e) => {
  const a = (e.target as Element).closest('a[href]');
  if (!open.length || !(a instanceof HTMLAnchorElement) || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (a.target || a.hasAttribute('download') || a.origin !== location.origin) return;
  e.preventDefault();
  while (open.length) open.pop()!();
  location.replace(a.href);
});
