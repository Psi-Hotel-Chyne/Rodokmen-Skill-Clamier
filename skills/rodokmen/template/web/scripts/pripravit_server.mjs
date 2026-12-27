// Připraví web pro vlastní server s Node.js: `npm run pripravit-server` (po exportu a buildu) složí do web/na-server/
// sestavený web, bránu, její nastavení a vyplněné ukázky pro systemd a nginx. `npm run nasadit-server` totéž i nahraje
// přes ssh na server z data/web.json a zkontroluje. Postup a první založení serveru: RUNBOOK „Vlastní server s Doplnit“.
//
// data/web.json: "hosting": "node", "server": {"adresa": "https://rodokmen.example.cz", "ssh": "rodokmen@example.cz",
//   "cesta": "/opt/rodokmen", "schranka": "/var/lib/rodokmen", "port": 8080}; cesta, schranka a port mají tyhle výchozí
//   hodnoty, ssh je potřeba jen k nahrání a ke stahování schránky (npm run doplneni).
// Odpověď na rodinnou otázku se nikam neukládá, jen její otisk. Klíč cookie si brána vyrobí sama až na serveru.
import { spawnSync } from "node:child_process";
import { closeSync, cpSync, existsSync, mkdirSync, openSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { answerHash, deployed, normalise } from "../brana/spolecne.js";

const VEN = "na-server";
const chyba = (...radky) => { console.error(`CHYBA: ${radky.join("\n")}`); process.exit(1); };

let web = {};
try {
  web = JSON.parse(readFileSync("../data/web.json", "utf8").replace(/^\uFEFF/, ""));
} catch (e) {
  chyba(`data/web.json nejde přečíst (${e.message}).`);
}
const { adresa, ssh, cesta = "/opt/rodokmen", schranka = "/var/lib/rodokmen", port = 8080 } = web.server ?? {};
if (web.hosting !== "node") chyba('v data/web.json nastav "hosting": "node" (jinak web tlačítko Doplnit skryje) a spusť znovu.');
if (!/^https:\/\/[a-z0-9.-]+(:\d+)?\/?$/i.test(adresa ?? "")) {
  chyba('v data/web.json chybí "server": {"adresa": "https://rodokmen.example.cz"} – jen https, v kořeni domény, bez diakritiky.');
}
for (const p of [cesta, schranka]) if (!/^(\/[A-Za-z0-9_-][A-Za-z0-9_.-]*)+$/.test(p)) chyba(`"server": cesta „${p}“ musí začínat / a být bez mezer.`);
if (!Number.isInteger(port) || port < 1024 || port > 65535) chyba('"server": "port" musí být číslo 1024 až 65535.');
const { otazka, odpoved } = web.prihlaseni ?? {};
const otisky = [];
for (const o of [odpoved].flat()) if (normalise(o)) otisky.push(await answerHash(o));
if (!otazka || !otisky.length) chyba('v data/web.json chybí "prihlaseni": {"otazka": "…", "odpoved": "…"}. Web je vždy za rodinnou otázkou.');
if (!existsSync("dist/index.html")) chyba("chybí sestavený web (dist/). Spusť celé: npm run pripravit-server");

rmSync(VEN, { recursive: true, force: true });
mkdirSync(join(VEN, "brana"), { recursive: true });
// .htaccess a prihlaseni.html patří starší bráně, tady by jen ukazovaly otisk odpovědi
cpSync("dist", join(VEN, "dist"), { recursive: true, filter: (z) => !/[\\/](\.htaccess|prihlaseni\.html)$/.test(z) });
// celá brána kromě testů, ať na serveru nechybí soubor, který si worker.js nově načítá
for (const f of readdirSync("brana")) if (deployed(f)) cpSync(join("brana", f), join(VEN, "brana", f));
writeFileSync(join(VEN, "package.json"), '{ "name": "rodokmen-server", "private": true, "type": "module" }\n');
writeFileSync(join(VEN, "brana", "nastaveni.json"), `${JSON.stringify({ adresa: new URL(adresa).origin, otazka, otisk: otisky.join(",") }, null, 1)}\n`);
for (const [z, do_] of [["rodokmen.sablona.service", "rodokmen.service"], ["brana-nginx.sablona.conf", "nginx.conf"]]) {
  const hodnoty = { CESTA: cesta, SCHRANKA: schranka, PORT: port, JMENO: new URL(adresa).hostname };
  writeFileSync(join(VEN, do_), readFileSync(z, "utf8").replace(/\r\n/g, "\n").replace(/\{\{(\w+)\}\}/g, (_, k) => hodnoty[k]));
}
console.log(`Web pro ${new URL(adresa).origin} je ve web/${VEN}/ (dist, brana, rodokmen.service, nginx.conf).`);

if (process.argv.includes("--nahrat")) {
  if (!/^[A-Za-z0-9_][A-Za-z0-9_.@-]*$/.test(ssh ?? "")) chyba('v data/web.json chybí "server": {"ssh": "rodokmen@server"}.');
  // Nahraje se vedle a teprve celé se prohodí; předchozí verze zůstane v <cesta>/stary. Soubor „nasazeno“ řekne bráně,
  // ať se spustí znovu.
  const naServeru = `set -e; cd ${cesta}; rm -rf novy; mkdir novy; tar -xzf - -C novy; test -f novy/dist/index.html; test -f novy/brana/server.mjs; `
    + "rm -rf stary; mkdir stary; for x in dist brana package.json; do if [ -e $x ]; then mv $x stary/; fi; mv novy/$x $x; done; rm -rf novy; date > nasazeno";
  // Balík vznikne celý napřed: neúplný se na server vůbec nepošle.
  const balik = join(VEN, "web.tar.gz");
  if (spawnSync("tar", ["-czf", "web.tar.gz", "dist", "brana", "package.json"], { cwd: VEN, stdio: "inherit" }).status !== 0) {
    chyba("web se nepodařilo zabalit, na server se nic neposlalo.");
  }
  const soubor = openSync(balik, "r");
  const poslano = spawnSync("ssh", ["-T", ssh, naServeru], { stdio: [soubor, "inherit", "inherit"] }).status === 0;
  closeSync(soubor);
  rmSync(balik, { force: true });
  if (!poslano) {
    chyba(`nahrání se nepovedlo nebo se spojení přerušilo. Zkontroluj ${adresa}: běží buď předchozí, nebo už nový web.`,
      `Když neběží žádný, spusť nahrání znovu; předchozí web je na serveru v ${cesta}/stary.`);
  }
  console.log("Nahráno, brána se do pár sekund spustí s novým webem.");
  await new Promise((ok) => setTimeout(ok, 13000));
  process.exitCode = spawnSync(process.execPath, ["scripts/overit.mjs", "--url", adresa], { stdio: "inherit" }).status ?? 1;
}
