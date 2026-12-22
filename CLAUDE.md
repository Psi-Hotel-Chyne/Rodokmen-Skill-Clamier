# Správa repozitáře rodokmen-skill

Vydání nové verze: zvedni číslo ve třech místech najednou – `.claude-plugin/plugin.json` (`version`),
`skills/rodokmen/VERZE` (podle něj Claude u uživatele pozná, že má aktualizovat projekt) a README, řádek „Aktuální verze: X.Y.Z (D. M. RRRR)“.
Do `CHANGELOG.md` přidej nahoru sekci `## X.Y.Z – D. M. RRRR` (Nové / Opravy / Návody, krátké odrážky pro uživatele,
čísla issues jako `#11`). Po commitu a pushi vytvoř tag a vydání na GitHubu s textem té sekce:
`awk '/^## X.Y.Z /{f=1;next} /^## /{f=0} f' CHANGELOG.md > /tmp/notes.md && gh release create vX.Y.Z --target main --title "X.Y.Z" --notes-file /tmp/notes.md`.
Před commitem vydání spusť všechny testy: `python -I -X utf8 tests/run_all.py` (nový test, který není pytest,
patří do tabulky `SKRIPTY` v něm).
Mění-li se formát mezi `tools/` a `template/web/`, otestuj i aktualizaci projektu založeného předchozí verzí
(`novy_projekt.py` na stejnou složku, `npm install`, `npm run data`, `npm run build`).

Jazyk: česky je všechno, co někdo čte (návody, příručky, CHANGELOG, README, hlášky, popisy nástrojů a testů, commity).
Anglicky jsou jen komentáře v kódu webu (`template/web/`), jména testů a anglická verze webu. České komentáře v souborech webu převzatých
z původního skillu (`nasadit_cloudflare.mjs`, `overit.mjs`, `npx.mjs`, `brana.sablona.js`) nepřekládej, slučování by kolidovalo.

Návody (`skills/rodokmen/SKILL.md`, `reference/*.md`) nesmí kynout. Každé pravidlo je celé jen na jednom místě, jinde na něj
vede nejvýš věta s odkazem. Než přidáš nové (i z cizího PR), prohledej návody, jestli už tam není, a radši uprav
stávající. `SKILL.md` se čte při každém použití: patří do něj jen to, co platí vždy, podrobnosti do `reference/`.
Příklad jen tam, kde bez něj pravidlo není jasné. U každého vydání porovnej velikost návodů s předchozí verzí.
