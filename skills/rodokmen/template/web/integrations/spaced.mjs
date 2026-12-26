// The indexed copy of a page (integrations/pagefind.mjs): words that only CSS keeps apart, a date and a title in two
// neighbouring spans, get a space, or a search result would read "1742Vzniká". The page itself stays as built.
// The space goes after the last closing tag: inside a paragraph it would cost the full stop Pagefind puts at its end.
export const spaced = (html) => html.replace(/(?<=[\p{L}\p{N}.,:;!?)“"%])((?:<[^<>]+>)+)(?=[\p{L}\p{N}„(])/gu,
  (tags) => tags.replace(/^(.*<\/[^<>]+>)(<\w)/s, '$1 $2'));
