// A picture inside a story chapter: a block that is only a Markdown image, ![caption](/osa/file.jpg "credit"),
// becomes an st-era figure between the paragraphs (newspaper clippings in "Jak se žilo"). Only site paths, so a
// story never hotlinks someone else's server.
export interface StoryFigure { src: string; caption: string; credit: string }

const FIG = /^!\[([^\]]*)\]\((\/[^\s)]+)(?:\s+"([^"]*)")?\)$/;

/** Chapter Markdown split into text runs and figures, in reading order. */
export function splitFigures(md: string): (string | StoryFigure)[] {
  const out: (string | StoryFigure)[] = [];
  let text: string[] = [];
  for (const block of md.split(/\n{2,}/)) {
    const m = block.trim().match(FIG);
    if (!m) { text.push(block); continue; }
    if (text.join('').trim()) out.push(text.join('\n\n'));
    text = [];
    out.push({ src: m[2], caption: m[1].trim(), credit: (m[3] ?? '').trim() });
  }
  if (text.join('').trim()) out.push(text.join('\n\n'));
  return out;
}
