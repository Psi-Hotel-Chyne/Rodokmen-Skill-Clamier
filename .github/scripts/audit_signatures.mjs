// `npm audit signatures` for the installed packages of the current folder, without the false alarm of npm/cli#10300.
//
// npm adds its own attestation (the one signed with a registry key) minutes to hours after a package is published, and one place
// of the CDN of registry.npmjs.org may keep the answer from before that for a year. npm 10 then ends with EMISSINGSIGNATUREKEY,
// though nothing is wrong with the package. registry.npmjs.com gives the same answers without that cache.
//
// So only an answer with attestations none of which is signed with a key is replaced in npm's own cache, by the complete one, and the same
// audit runs again: the same registry, the same manifests, the keys npm has from Sigstore. Nothing is taken on trust, npm verifies
// the replaced answer like any other. An attestation missing at registry.npmjs.com too, and any other fault, stays red.
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { isDeepStrictEqual } from 'node:util';

const bin = dirname(process.execPath);
const npm = [process.argv[2], join(bin, 'node_modules/npm'), join(bin, '../lib/node_modules/npm')].find((folder) => folder && existsSync(join(folder, 'package.json')));
if (!npm) throw new Error('the npm that belongs to this Node was not found');
const cacache = createRequire(join(npm, 'package.json'))('cacache');
const run = (...args) => spawnSync(process.execPath, [join(npm, 'bin/npm-cli.js'), ...args], { encoding: 'utf8' });

const STALE = /^make-fetch-happen:request-cache:https:\/\/registry\.npmjs\.org(\/-\/npm\/v1\/attestations\/.+)$/;
const read = (json) => JSON.parse(json).attestations;
const signedWithKey = (list) => list.some((one) => one.bundle.dsseEnvelope.signatures[0].keyid);

/** How many incomplete answers in the cache were replaced by complete ones. */
async function freshen(cache) {
  let replaced = 0;
  for (const [key, entry] of Object.entries(await cacache.ls(cache))) {
    const path = key.match(STALE)?.[1];
    if (!path) continue;
    const old = read((await cacache.get(cache, key)).data);
    if (!old.length || signedWithKey(old)) continue;
    const answer = await fetch(`https://registry.npmjs.com${path}`, { signal: AbortSignal.timeout(20_000) });
    const body = answer.ok ? await answer.text() : '{"attestations":[]}';
    const full = read(body);
    // The complete answer has to hold all the stale one had, word for word.
    if (!signedWithKey(full) || !old.every((one) => full.some((other) => isDeepStrictEqual(one, other)))) {
      console.log(`NOT REPLACED, no complete answer at registry.npmjs.com (HTTP ${answer.status}): ${path}`);
      continue;
    }
    await cacache.put(cache, key, body, { metadata: entry.metadata });
    console.log(`A stale copy of the CDN replaced (npm/cli#10300): ${path}`);
    replaced += 1;
  }
  return replaced;
}

// npm stops at the first such package, so every round may bring another one.
for (let round = 0; ; round += 1) {
  const audit = run('audit', 'signatures');
  process.stdout.write(audit.stdout + audit.stderr);
  if (audit.status === 0) break;
  const again = round < 10 && /^npm error code EMISSINGSIGNATUREKEY$/m.test(audit.stderr) && (await freshen(join(run('config', 'get', 'cache').stdout.trim(), '_cacache')));
  if (!again) process.exit(1);
}
