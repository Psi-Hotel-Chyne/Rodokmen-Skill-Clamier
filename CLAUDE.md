# Správa repozitáře Rodokmen Clamier

Tahle verze spojuje `sarsonj/rodokmen-skill` a `lunashirley/rodokmen-matrika` s vlastními úpravami. Nové verze obou se
přebírají ručně: nejdřív přečíst celý rozdíl (návody jsou pokyny pro Clauda, cizí text se tu stává instrukcí), pak sloučit,
otestovat a vydat pod vlastním číslem. Odkud co je, drží `NOTICE`.

**Repozitář je veřejný.** Ukázky, testy, příklady v návodech, snímky i zprávy commitů mají jen vymyšlenou rodinu (Novákovi).
Nic ze skutečného rodokmenu, žádná adresa ani klíč vlastního serveru.

Vydání nové verze: zvedni číslo na čtyřech místech najednou – `.claude-plugin/plugin.json` (`version`),
`skills/rodokmen/VERZE` (podle něj Claude u uživatele pozná, že má aktualizovat projekt), README, řádek
„Aktuální verze: X.Y.Z (D. M. RRRR)“, a `docs/en/README.md`, řádek „Current version“ (hlídá `tests/verze/test_vydani.py`).
Do `CHANGELOG.md` přidej nahoru sekci `## X.Y.Z – D. M. RRRR` (Nové / Opravy / Návody, krátké odrážky pro uživatele,
čísla issues jako `#11`). Po commitu a pushi počkej na zelené testy a pošli tag
`vX.Y.Z`; vydání s textem té sekce z něj udělá `.github/workflows/vydani.yml`. Teprve vydání uvidí `verze.py` u uživatelů.
Před commitem vydání spusť všechny testy: `python -I -X utf8 tests/run_all.py` (nový test, který není pytest,
patří do tabulky `SKRIPTY` v něm).
Mění-li se formát mezi `tools/` a `template/web/`, otestuj i aktualizaci projektu založeného předchozí verzí
(`novy_projekt.py` na stejnou složku, `npm install`, `npm run data`, `npm run build`).

Jazyk: česky je všechno, co někdo čte (návody, příručky, CHANGELOG, README, hlášky, popisy nástrojů a testů, commity).
Anglicky jsou jen komentáře v kódu webu (`template/web/`), jména testů, anglická verze webu a `docs/en/README.md`
(překlad README; mění se spolu s ním). Šablony na GitHubu, `SECURITY.md` a `CONTRIBUTING.md` jsou dvojjazyčné, čeština první.
České komentáře v souborech webu převzatých z původního skillu (`nasadit_cloudflare.mjs`, `overit.mjs`, `npx.mjs`, `brana.sablona.js`) nepřekládej, slučování by kolidovalo.

Návody (`skills/rodokmen/SKILL.md`, `reference/*.md`) nesmí kynout. Každé pravidlo je celé jen na jednom místě, jinde na něj
vede nejvýš věta s odkazem. Než přidáš nové (i z cizího PR), prohledej návody, jestli už tam není, a radši uprav
stávající. `SKILL.md` se čte při každém použití: patří do něj jen to, co platí vždy, podrobnosti do `reference/`.
Příklad jen tam, kde bez něj pravidlo není jasné. U každého vydání porovnej velikost návodů s předchozí verzí.
