// Lineage stories: export key (web/src/generated/<key>.md) to URL slug. The slug is the slug of the family line the
// story follows (front matter "rod:", else config.pribeh.rod), so /pribeh/novakovi/ reads as the line's name.
// Kept apart from stories.ts so links.ts can use it without loading the Markdown renderer.
import { site } from './site';

const files = import.meta.glob('../generated/pribeh*.md', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;
const livedFiles = import.meta.glob('../generated/jak_se_zilo_*.md', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;
const defaultRod = Number(site.config?.pribeh?.rod ?? 8);

/** kind 'lived' = a "Jak se žilo" topic story (about one generation, the rody in front matter "rody: 12, 9"). */
export interface StoryKey { key: string; slug: string; rod: number; md: string; kind: 'line' | 'lived'; rody: number[] }

const hasText = (md: string) => !!md.replace(/^\s*---[\s\S]*?\n---/, '').trim();   // a project without data/pribeh.md exports only the front matter

export const STORY_KEYS: StoryKey[] = Object.entries(files).filter(([, md]) => hasText(md)).map(([file, md]) => {
  const key = file.split('/').pop()!.replace(/\.md$/, '');
  const rod = Number(md.match(/^rod:\s*(\d+)/m)?.[1]) || (key === 'pribeh' ? defaultRod : 0);
  const line = Object.values(site.lines).find((l) => l.k === rod);
  return { key, slug: line?.slug ?? key, rod, md, kind: 'line' as const, rody: rod ? [rod] : [] };
}).sort((a, b) => order(a.slug) - order(b.slug) || a.rod - b.rod);

/** Order of the stories everywhere (Příběhy, home door, "another story"): keys listed here
 *  first, in this order. Stories not listed follow by line number. */
function order(slug: string) {
  const i = ([] as string[]).indexOf(slug);
  return i < 0 ? 99 : i;
}

/** "Jak se žilo" stories (/pribehy/jak-se-zilo/<slug>/, slug from data/jak_se_zilo_<slug>.md), by their first year.
 *  Kept apart from STORY_KEYS so person, place and era pages never link to them: a topic is read as its own story,
 *  not as a footnote to one person. */
export const LIVED_KEYS: StoryKey[] = Object.entries(livedFiles).map(([file, md]) => {
  const key = file.split('/').pop()!.replace(/\.md$/, '');
  const rody = (md.match(/^rody:\s*(.*)$/m)?.[1] ?? '').split(/[,\s]+/).map(Number).filter((n) => n > 0);
  return { key, slug: key.replace(/^jak_se_zilo_/, ''), rod: rody[0] ?? 0, md, kind: 'lived' as const, rody };
}).sort((a, b) => firstYear(a.md) - firstYear(b.md));

function firstYear(md: string) {
  return Number(md.match(/^roky:\D*(\d{3,4})/m)?.[1]) || 9999;
}

export const storySlug = (key: string) => STORY_KEYS.find((x) => x.key === key)?.slug ?? key;
