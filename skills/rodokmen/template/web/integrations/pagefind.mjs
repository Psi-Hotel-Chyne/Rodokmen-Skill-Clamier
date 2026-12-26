// Search index (ia_ux.md section 3): after `astro build`, Pagefind indexes dist/ and writes dist/pagefind/. It runs
// locally, no service. Pages opt in with data-pagefind-body (person, story, place, era and record pages, the
// zajímavosti and names lists); everything else (home, Strom, card partials) stays out. Pagefind keeps one index
// per <html lang>, so a page finds pages of its own language. Matching ignores diacritics by
// default since Pagefind 1.5 ("novak" finds "Novák"), so no unaccented alias field is needed.
// `npm run dev` has no index: the search box says so and points at `npm run nahled`.
import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as pagefind from 'pagefind';
import { spaced } from './spaced.mjs';

export default function pagefindIndex() {
  return {
    name: 'rodokmen-pagefind',
    hooks: {
      'astro:build:done': async ({ dir, logger }) => {
        const out = fileURLToPath(dir);
        const { index, errors } = await pagefind.createIndex({});
        if (!index) throw new Error(`Pagefind could not start: ${errors.join('; ')}`);
        const files = (await readdir(out, { recursive: true })).filter((f) => f.endsWith('.html'));
        let pages = 0;
        for (let i = 0; i < files.length; i += 50) {
          await Promise.all(files.slice(i, i + 50).map(async (f) => {
            const html = await readFile(join(out, f), 'utf8');
            if (!html.includes('data-pagefind-body')) return;
            const added = await index.addHTMLFile({ sourcePath: f.replaceAll('\\', '/'), content: spaced(html) });
            if (added.errors.length) throw new Error(`Pagefind: ${f}: ${added.errors.join('; ')}`);
            pages += 1;
          }));
        }
        const written = await index.writeFiles({ outputPath: `${out}/pagefind` });
        if (written.errors.length) throw new Error(`Pagefind: ${written.errors.join('; ')}`);
        logger.info(`indexed ${pages} pages into dist/pagefind/`);
        await pagefind.close();
      },
    },
  };
}
