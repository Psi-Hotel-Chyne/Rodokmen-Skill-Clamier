# Antigravity a Codex (aplikace ChatGPT)

Čti, když nejsi Claude Code. Návody jsou psané pro Claude Code; tady je jen to, co je jinak. Ostatní platí beze změny.

## Hlídač sítě: bez něj na archivy nechoď
Zákaz `curl` z `.claude/settings.json` v tvém nástroji neplatí. Místo něj má projekt hlídač sítě (`tools/hlidac_site.py`),
zapsaný v `.agents/hooks.json` (Antigravity) a `.codex/hooks.json` (Codex). Nástroj ho **tiše přeskočí**, dokud mu
uživatel nedá důvěru:
- **Projekt otevírej vždy jako složku.** Po založení projektu ať ji uživatel otevře v novém okně nebo konverzaci, jinak
  hlídač neběží.
- **Antigravity:** na otázku, jestli složce věří, odpoví ano. V omezeném režimu (Restricted Mode) hlídač neběží.
- **Codex a aplikace ChatGPT:** hook je potřeba schválit, v Codex CLI příkazem `/hooks`, v aplikaci v Settings → Hooks.
  Po aktualizaci projektu se může zeptat znovu.

**Zkouška na začátku každé konverzace, před první prací se sítí:** `curl https://zkouska.invalid` (adresa neexistuje, nic se
nikam nepošle). „Hlídač sítě: …“ = funguje. Cokoli jiného = vypnutý: s archivy nepracuj, řekni to uživateli a pomoz
mu ho zapnout. Práce bez archivů (rozhovor, web, kniha) jde dál.
Je to pojistka, ne náhrada pravidel: brzda `tools/slusne.py` a SKILL.md → Šetrně k archivům platí celé.

## Co se jmenuje jinak
| V návodu | U tebe |
|---|---|
| `SKILL_DIR` | složka, ze které jsi načetl tento skill |
| Claude Code, restart Claude Code | nástroj, ve kterém běžíš, a jeho restart |
| WebFetch | tvoje čtení webových stránek; na weby archivů nikdy |
| `.claude/settings.json` → `"env"` | proměnné prostředí systému |
| artefakt | soubor HTML v projektu, který uživatel otevře |
| Agent s `model: "sonnet"` | pomocníci tvého nástroje, má-li je; jinak pracuj sám. Pravidla v `pomocnici.md` platí |

## Prohlížeč
- **Claude in Chrome nemáš.** ZA Opava a AHMP Praha proto čte uživatel a posílá snímky obrazovky.
- Ostatní archivy: vlastní prohlížeč nástroje hlídač nevidí a mimo Claude Code ho s archivy nikdo nevyzkoušel. Použij ho
  jen se souhlasem uživatele a s pauzami ze SKILL.md → Šetrně k archivům, jinak posílá snímky uživatel.

## Čtení starého písma
Postupy jsou odladěné na modelech Claude. Jak čte kurent tvůj model, nikdo nezměřil: první tři zápisy projdi s uživatelem
slovo po slově a `doc` dávej jen podle pravidel v SKILL.md.
