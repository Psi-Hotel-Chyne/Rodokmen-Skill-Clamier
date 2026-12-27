// Links written in the data (stories, sources, records) may come from a relative's message or a foreign tree: only web
// pages, e-mail and addresses on this site become links; "javascript:" and the like come back as ''.
export function safeUrl(url: string | null | undefined): string {
  const u = String(url ?? '');
  // Browsers ignore control characters and spaces inside a scheme ("java\nscript:"), so they are ignored here too.
  const scheme = u.replace(/[\u0000-\u0020]+/g, '').match(/^([^/?#]*?):/)?.[1];
  return !scheme || /^(https?|mailto)$/i.test(scheme) ? u : '';
}
