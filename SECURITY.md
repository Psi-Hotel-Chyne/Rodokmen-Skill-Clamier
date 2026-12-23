# Bezpečnost / Security

[Česky](#česky) · [English](#english)

## Česky
**Jak nahlásit zranitelnost.** V repozitáři otevřete **Security → Report a vulnerability**. Když tam tlačítko není, založte
issue jen s větou, že máte bezpečnostní nález, bez podrobností. Domluvíme se, kam je poslat.

Do hlášení nepište skutečné rodinné údaje, odpověď na rodinnou otázku ani klíče. Stačí ukázka s Novákovými.

**Co nás zajímá nejvíc:**
- obejití rodinné otázky nebo podvržení přihlášení (`template/web/brana/`),
- schránka Doplnit: čtení cizích příspěvků, zápis mimo schránku, zahlcení serveru (`brana/server.mjs`, `brana/schranka.mjs`),
- údaje o žijících lidech, které se dostanou na web nebo do exportu proti pravidlům,
- text z archivu nebo ze schránky, který by Claude přiměl udělat něco, co uživatel nechtěl,
- stahování z archivu mimo brzdu.

**Která verze se opravuje:** jen nejnovější vydání. Na hlášení odpovídáme, jak čas dovolí, termín neslibujeme.

**Čemu rodinná otázka nebrání:** kdo zná odpověď, vidí celý web. Je to ochrana proti náhodným návštěvníkům, ne trezor.

## English
**How to report a vulnerability.** Open **Security → Report a vulnerability** in this repository. If the button is not there,
open an issue that says only that you have a security finding, without details, and we will agree where to send them.

Do not send real family data, the answer to a family question or keys. The sample Novák family is enough.

**What matters most:** a bypass of the family question or a forged login, the contribution inbox (reading, writing outside it,
flooding the server), data of living people that reach the website or an export against the rules, text from an archive or
the inbox that makes Claude do something the user did not want, and downloads that avoid the brake.

**Supported version:** only the latest release. We answer as time allows and promise no date.

**What the family question does not stop:** whoever knows the answer sees the whole website.
