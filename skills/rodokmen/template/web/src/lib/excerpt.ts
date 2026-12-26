// The line under a search result: Pagefind's excerpt without the page's title at its start (the result's own title says
// it already) and with an ellipsis where it was cut. Pagefind escapes < and > in the text (not &); the only tag in it is <mark>.
const bare = (html: string) => html.replace(/<\/?mark>/g, '');

export function excerptOf(html: string, content: string, title: string): string {
  let out = html.trim();
  const plain = bare(out).replace(/&lt;/g, '<').replace(/&gt;/g, '>');
  const fromStart = content.trimStart().startsWith(plain.slice(0, 40));
  const toEnd = content.trimEnd().endsWith(plain.slice(-40));
  // The title may carry a <mark> around any of its words, and Pagefind closes a heading with a full stop.
  const head = title.split(/\s+/).map((w) => `(?:<mark>)?${w.replace(/[<>]/g, (c) => ({ '<': '&lt;', '>': '&gt;' })[c]!).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\.?(?:</mark>)?`).join('\\s+');
  const rest = fromStart ? out.replace(new RegExp(`^${head}\\.?\\s+`), '') : out;
  if (bare(rest).length >= 20) out = rest;
  return `${fromStart ? '' : '… '}${out}${toEnd ? '' : ' …'}`;
}
