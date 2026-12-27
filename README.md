<h1 align="center">Rodokmen Clamier</h1>

<p align="center"><b>Česky</b> · <a href="docs/en/README.md">English</a></p>

<p align="center"><b>Rodokmen z českých a slovenských matrik, rodinný web a tištěná kniha.</b><br>
Skill pro Claude Code (zkušebně i Codex): vy znáte rodinu, AI čte matriky.</p>

<p align="center">
  <a href="https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/releases/latest"><img src="https://img.shields.io/github/v/release/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier?label=verze" alt="Nejnovější verze"></a>
  <a href="https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/actions/workflows/test.yml"><img src="https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/actions/workflows/test.yml/badge.svg" alt="Stav testů"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier?label=licence" alt="Licence MIT"></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/python.svg" alt="Python 3.13">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/node.svg" alt="Node.js 22 / 24">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/language.svg" alt="Website languages: Czech / English / Slovak">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/self-hosted.svg" alt="Self-hosted supported">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/claude.svg" alt="Claude Code supported">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/codex.svg" alt="Codex supported (experimental)">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/gemini.svg" alt="Gemini supported (experimental)">
  <a href="https://skills.sh/docs"><img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/skills.svg" alt="Skills.sh CLI documentation"></a>
</p>

<p align="center"><sub>Codex a Gemini: zkušební podpora. V Gemini CLI zatím není ověřená úplná funkčnost.</sub></p>

<p align="center">
  <a href="#jak-začít"><b>Jak začít</b></a> ·
  <a href="#co-přidává-tahle-verze">Co přidává</a> ·
  <a href="#tři-verze-vedle-sebe">Srovnání</a> ·
  <a href="#co-všechno-umí">Co umí</a> ·
  <a href="#soukromí">Soukromí</a> ·
  <a href="#bezpečnost">Bezpečnost</a> ·
  <a href="CHANGELOG.md">Změny</a>
</p>

<p align="center">
  <img src="docs/clamier/tmavy.png" width="880" alt="Vějíř předků v tmavém vzhledu, ukázka s vymyšlenou rodinou Novákových">
</p>

Vy znáte rodinu, Claude čte matriky: najde zápisy v digitalizovaných archivech, přečte kurent i latinu a ke každému
předkovi uloží výřez původního zápisu s přepisem a překladem. Z toho udělá soukromý web, kde si rodina projde vějíř
předků, příběhy rodů, mapu míst a vzpomínky, a knihu k tisku.

**Původ.** Tahle verze spojuje dva skilly pod licencí MIT a přidává k nim vlastní úpravy:

- [**Rodokmen**](https://github.com/sarsonj/rodokmen-skill) napsal **Jindřich Šaršon**. Od něj je postup, nástroje pro
  archivy a první verze webu. Převzatá je verze 0.13.1.
- [**Po předcích**](https://github.com/lunashirley/rodokmen-matrika) (dřív Rodokmen Matrika, tady zkráceně Matrika) od **Luny Shirley** je fork původního skillu. Odtud je
  nový web, tištěná kniha, bohatší data a přísnější pravidla bádání. Převzatá je verze 1.13.1.

Bez práce obou autorů by tahle verze nevznikla. Kdo co napsal, je v [NOTICE](NOTICE).

*Všechny snímky jsou z ukázky s vymyšlenou rodinou Novákových.*

## Co přidává tahle verze
| Novinka | K čemu je |
|---|---|
| **Obě verze v jednom** | web, kniha a pravidla z Matriky spolu s archivy a databázemi, které do původního skillu přibyly ve verzi 0.13 (židovské matriky, sčítání lidu, Arolsen, Mauthausen, holocaust.cz, hroby na cintoriny.sk, Encyklopedie dějin města Brna, společná paměť o farách a knihách, Codex) |
| **Doplnit na vlastním serveru** | příbuzní posílají vzpomínky, opravy a fotky i bez účtu na Cloudflare; všechno zůstane na vašem Linuxu s Node.js |
| **Tmavý vzhled** | tlačítko v hlavičce a patičce, výchozí vzhled určíte ve `web.json` |
| **Druhý strom** | vlastní vějíř pro předky mimo přímou linii: rodina manžela nebo manželky, druhý rodič nevlastního sourozence |

| Druhý strom | Zápis s klikacími slovy |
|---|---|
| ![Vějíř předků dědečka Bohumila ve světlém vzhledu](docs/clamier/druhy-strom.png) | ![Zápis křtu: klik na otce v překladu ukáže jeho jméno na snímku matriky](docs/matrika/zapis.png) |

## Co z toho budete mít
- **Rodokmen, kterému se dá věřit.** U každého údaje je zdroj: snímek z matriky s vyznačeným zápisem, přepis
  a překlad. Klik na slova překladu ukáže místo, kde stojí v matrice. Co je jisté, pravděpodobné, nebo jen
  z vyprávění, je na první pohled vidět.
- **Web, který rodina opravdu čte.** Vějíř předků, příběhy rodů, mapa obcí, domy na starých mapách, „co prožili“
  a vzpomínky. Každý si vybere, kdo je („Kdo jsi?“), a web mu píše „tvůj prapradědeček“.
- **Kniha, která zůstane v rodině.** PDF k tisku a kroužkové vazbě pro ty, kdo web neotevřou.
- **Rodina se může zapojit.** Tlačítkem Doplnit pošle vzpomínku, opravu, nový záznam nebo fotku; Claude vám každý návrh ukáže a zapracuje ho, až když řeknete ano.
- **Nemusíte umět genealogii ani programovat.** Claude se ptá jen na to, co víte vy, a technickou práci dělá sám.

## Jak to probíhá
| Fáze | Co děláte vy | Co dělá Claude |
|---|---|---|
| 0. Příprava | potvrdíte instalaci programů | založí projekt |
| 1. Rozhovor | vyprávíte, dodáte dokumenty a fotky, zeptáte se příbuzných | zapisuje, čte dokumenty, chystá arch otázek pro příbuzné |
| 2. Matriky | rozhodujete sporná místa | hledá od nejmladších k nejstarším, čte zápisy, dělá výřezy, přepisy a překlady |
| 3. Příběhy a souvislosti | doplníte historky, schválíte texty | píše příběhy rodů, hledá domy, kontext obcí a řemesel |
| 4. Web | díváte se a říkáte, co upravit | staví web a ukazuje náhled u vás v počítači |
| 5. Zveřejnění | založíte účet (Cloudflare zdarma) nebo dáte vlastní server, schválíte obsah | nasadí web za rodinnou otázkou |
| 6. Kniha (volitelně) | řeknete, pro koho je | sestaví PDF k tisku u vás v počítači |

Počítejte s několika večery a s placeným tarifem Claude (oddíl [Co budete potřebovat](#co-budete-potřebovat)).
Mladší matriky online nejsou, údaje se žádají na matričním úřadě; Claude řekne, kdy je to potřeba.

## Jak začít
1. Nainstalujte skill (níže) a restartujte Claude Code.
2. Napište „chci začít rodokmen“, nebo `/rodokmen`.
3. Požádejte nejdřív o ukázku: Claude založí vymyšlenou rodinu Novákových a pustí její web, takže za pár minut
   uvidíte, kam to vede. Pak začnete se svou rodinou.
4. Příště otevírejte Claude Code přímo ve složce projektu. Přečte si, kde jste skončili, a naváže.

**Instalace v Claude Code:**
```
/plugin marketplace add Psi-Hotel-Chyne/Rodokmen-Skill-Clamier
/plugin install rodokmen@rodokmen-clamier
```
**Instalace v Codexu (zkušebně):**
```
codex plugin marketplace add Psi-Hotel-Chyne/Rodokmen-Skill-Clamier
codex plugin add rodokmen@rodokmen-clamier
```
Codex standardně blokuje internet, proto se vás zeptá, jestli ho pro složku rodokmenu povolit. Hlídač sítě v něm nefunguje.

**Ručně:** stáhněte repozitář (**Code → Download ZIP**) a složku `skills/rodokmen` zkopírujte do `~/.claude/skills/`
(Windows `C:\Users\<jméno>\.claude\skills\`).

Máte-li nainstalovaný původní skill nebo Matriku, vypněte je. Všechny tři se jmenují `rodokmen` a pletly by se.

### Aktualizace
| Jak je nainstalovaný | Co spustit |
|---|---|
| plugin v Claude Code | `claude plugin marketplace update rodokmen-clamier` a `claude plugin update rodokmen@rodokmen-clamier` |
| plugin v Codexu | `codex plugin marketplace upgrade rodokmen-clamier` |
| ručně | stáhněte novou verzi a složku nahraďte |

Pak aplikaci restartujte. Claude na začátku práce sám řekne, když vyjde nová verze, a rozpracovaný projekt nabídne
aktualizovat; data i vlastní úpravy zůstanou.

### Přechod z původního skillu nebo z Matriky
Formát dat je stejný. Vypněte starý skill, nainstalujte tenhle a otevřete Claude Code ve složce projektu. Projekt si
předtím zálohujte (stačí commit v gitu). Přechod z původního skillu vymění web za nový; máte-li v něm vlastní úpravy,
řekněte to Claudovi předem.

**Aktuální verze: 2.0.10 (27. 12. 2026).** Změny po verzích jsou v [CHANGELOG.md](CHANGELOG.md).

## Tři verze vedle sebe
| Oblast | Původní skill 0.13.1 | Matrika 1.12.5 | Tahle verze |
|---|---|---|---|
| Archivy a databáze | nejširší | bez novinek z 0.13 | všechny z obou |
| Doložený předek | přečteno na snímku, dva znaky v metodice | dva nezávislé znaky jsou podmínkou, hodnotí se i vazba na rodiče | jako Matrika |
| Neúspěšné hledání | v deníku s rozsahem | navíc štítek u každého hledání a devět kontrol | jako Matrika |
| Paměť o farách a knihách pro všechny projekty | ano | není | ano |
| Data navíc (vzpomínky, domy, časová osa, kontext) | není | ano | ano |
| Web | jedna úvodní stránka a podstránky | pět částí, „Kdo jsi?“, angličtina a slovenština | jako Matrika, navíc tmavý vzhled a druhý strom |
| Doplnit a odkaz pro rodinu | není | Cloudflare | Cloudflare i vlastní server s Node.js |
| Tištěná kniha | není | ano | ano |
| Žijící lidé | pravidla v návodu, ochrana při exportu do GEDCOM | hlídá je i kontrola dat a stavba webu | jako Matrika |
| Codex | zkušebně | zkušebně, i Antigravity | zkušebně, i Antigravity |

## Co všechno umí

### Bádání: kdy je předek opravdu náš
Staví na původní metodice, na Matrice a na výzkumných postupech z forku rodokmen v2. Návody: `matriky.md` a `metodika.md`.
- **`doc` potřebuje dvě věci:** zápis přečtený na snímku a dva nezávislé znaky (rodiče, dům, manželka, přesné datum),
  že je to náš člověk. Pravidlo dvou znaků je z původní metodiky, tady bez něj `doc` neplatí. Kandidáti
  stejného jména jdou do tabulky i s tím, čím jsou vyloučení.
- **Hodnotí se i vazba na rodiče, ne jen osoba.** Praděd doložený zápisem, ale napojený jen pravděpodobně, je jen
  pravděpodobný. Než se jde o generaci výš, posílí se nejslabší vazba, nad kterou stojí nejvíc předků.
- **Kdy je „nenalezeno“ opravdu nenalezeno:** druhy výsledků, devět kontrol a stupně prošlé knihy. Záporný výsledek má
  v deníku štítek NENALEZENO-DOKLAD, nebo NENALEZENO-ORIENT.
- **Rejstřík a opis jsou vodítko, ne doklad**, stejně jako v původním skillu. Osobu `doc` jen podle rejstříku
  hlásí `kontrola.py` jako chybu.
- **Věk při úmrtí** nikoho sám nevylučuje. Okno pro křest se počítá nejdřív z věku při sňatku a z rodinné odchylky.
- **Obecné pořadí kroků u zaseknuté větve** a postup pro případ, kdy znáte příjmení, ale ne obec.
- **Čtení:** nejdřív mapa stránky, jméno nedoplňovat podle očekávání, krátká riziková slova (*filius / filia, vidua*)
  a jména, na kterých stojí ztotožnění, číst dvakrát.

### Archivy: co nejméně dotazů
- **Nejdřív vlastní data.** `precteno.py` před otevřením snímku bez sítě zjistí, jestli už ho projekt nemá: v zápisech,
  výřezech, přepisech, deníku a pracovních souborech.
- **Pak práce ostatních.** `sdileni.py` se podívá do Mapy matrik a indexu matrik, kde v knize začíná který rok nebo ves
  a jestli zápis už někdo nepřečetl.
- **Společná paměť.** Do které fary která ves patřila a kde v knize začíná který rok, si Claude pamatuje pro všechny vaše
  rodokmeny naráz (`fary.py`, `knihy.py`). Jména předků tam nepatří.
- **Brzda zastaví všechno naráz.** Když archiv odmítne jeden proces, zastaví se i ty, které už čekají, a chyby spojení se
  počítají i mezi samostatnými příkazy.
- **Limity podle archivu:** ZA Opava asi 24 načtení aplikace za den, FamilySearch asi 90 snímků, rozpočet snímků
  obrazovky na sezení. Pomocník čte nejvýš 9 snímků a zapisuje důkaz čtení.
- **Který archiv:** návod zná okresy, jejichž matriky leží jinde, než by napovídal dnešní kraj (třeba Semily,
  Havlíčkův Brod, Pelhřimov a Prostějov).

### Prameny
Nástroje bez prohlížeče i postupy v prohlížeči. Podrobnosti: `reference/portaly.md` a `reference/scitani.md`.

| Pramen | Co z něj je | Jak |
|---|---|---|
| Matriky SOA Zámrsk, SOA Plzeň | křty, sňatky, úmrtí | nástroje v Pythonu |
| Matriky SOA Praha, SOA Třeboň, MZA Brno, ZA Opava, AHMP | totéž | v prohlížeči, archivy stahovací nástroje odmítají |
| zayt.org | židovské matriky, kontrolní matriky, familiantské knihy | `zayt.py` |
| Sčítání lidu 1857 až 1921, Slovensko 1930 | celé domácnosti s věkem a povoláním | návod podle archivů, západní Čechy nástrojem |
| Pražské policejní přihlášky 1850 až 1914 | adresy, rodina, povolání | prohlížeč, Národní archiv skripty nepouští |
| Oběti 2. světové války: holocaust.cz, Arolsen Archives, Mauthausen | osudy vězňů a obětí | `obeti.py`, `arolsen.py`, `mauthausen.py`; první dva jen s vaším souhlasem s podmínkami |
| Vojáci a padlí: vets.cz, VÚA, seznamy ztrát | osudy mužů z obou válek | postup v návodu |
| Hroby: cintoriny.sk, BillionGraves, hřbitovy Brna | data úmrtí, rodinné hroby | `cintoriny.py`, čtení stránek |
| Encyklopedie dějin města Brna | adresy, povolání, hroby | `brno_encyklopedie.py` |
| Noviny ANNO a Kramerius, knihy z archive.org | kariéra, parte, místní dějiny | `anno.py`, `kramerius.py` |
| Gruntovní knihy, urbáře, indikační skici, RÚIAN | domy, majitelé, čísla popisná | zápis druhu G, postup v návodu |
| Staré mapy (CENIA) a letecké snímky (ČÚZK) | dům předků tehdy a dnes | `stara_mapa.py`, `dnes_domy.py` |
| FamilySearch, PM Genealogie | rejstříky, které vedou k zápisu | postup v návodu |
| MyHeritage, Geni a další | váš dosavadní strom jako plán hledání | GEDCOM (`ged_import.py`), záloha Family Tree Builder |

### Velký projekt a práce s rodinou
- **`reference/provoz.md`:** rodokmen ve víc sezeních naráz: role sezení, kola, předávání, validační a kontextová
  kola, krátký `STAV.md`. Vznikl na skutečném projektu (92 sezení za tři týdny, 230 předků do 9. generace).
- **`mezery.py`:** kolik předků známe v každé generaci a čtvrtině stromu a kde chybí rodič. Podle toho se plánuje další
  kolo.
- **`slabiny.py` a `okoli.py`:** které nedoložené vazby prověřit nejdřív a které události chybí, a kteří kmotři, svědci
  a domy se v zápisech vracejí.
- **`reference/rodina.md`:** kontakt s příbuznými přes vás, arch otázek pro příbuzného, vzpomínky jako data,
  oslovení podle toho, kdo se dívá, rodinné fotky a schránka Doplnit.
- **`reference/soukromi.md`:** rozhodnutí, na která se Claude zeptá včas (kdo uvidí web, žijící lidé, fotky,
  citlivé věci) a zapíše je.

### Data: víc o lidech a místech, všechno volitelné
Web i kniha fungují s původními daty; každý nový soubor jen přidá části, které se jinak skryjí. Popis polí:
`reference/data.md`.

| Soubor nebo pole | Co přidá | Kde se to ukáže |
|---|---|---|
| `vzpominky.json` | vyprávění rodiny s tím, kdo ho vyprávěl a kdy | stránka osoby, Vzpomínky, kniha |
| `domy.json` | domy předků s výřezem staré mapy a řadou majitelů z gruntovní knihy | stránka obce, kapitola rodu v knize |
| `casova_osa.json` | doby a události: velké dějiny, okamžiky ze zápisů, střípky z kronik | Doby a události, kniha |
| `kontext.json` | ověřené pozadí obcí, řemesel a událostí (epidemie, války) se zdroji | úvod obce, „Co prožil“ |
| `koreny.json` | karty příjmení a krajů: nejstarší předek, význam jména jen se zdrojem | Jména |
| `pribeh_<rod>.md` | další rodové příběhy vedle hlavního | Příběhy, kniha |
| `jak_se_zilo_<slug>.md` | téma Jak se žilo: jak se žila jedna stránka života za jedné generace, na dvou rodech | Příběhy |
| `ZIJICI` | žijící příbuzní, jen s povolenými poli (nezletilí jen křestním jménem) | „Kdo jsi?“, Naše rodina dnes |
| `PARTNERI` | zemřelí příbuzní mimo přímou linii (druhý manžel, sourozenec předka) i jejich rodiče | vlastní stránka |
| `DRUHY_STROM` | od koho začíná druhý vějíř a jak se jmenují jeho rody | Strom, `/strom/druhy/` |
| `OSLOVENI` | jak se v rodině skutečně oslovují („táta“ místo „otec“) | „Kdo jsi?“, kniha |
| zápis druhu **G** | gruntovní a pozemkové knihy; opis jiného badatele je jen stopa, doklad až sken | `kontrola.py` to hlídá |

### Web: pět částí místo jedné dlouhé stránky
Původní web dával všechno na úvodní stránku (příběh, zajímavosti, mapa, rody, vějíř) a k tomu seznamy, karty
a výzkumný deník. Tenhle web je z Matriky a je postavený jako kniha k prohlížení: **Domů, Strom, Příběhy, Místa a Archiv**, česky,
anglicky (`/en/`) a na přání slovensky (`/sk/`). Výzkumný deník na web nejde, protože jmenuje i cizí lidi. Návod: `reference/web.md`.

| Část | Co tam je |
|---|---|
| **Domů** | kdo jsme a odkud, dveře do stromu, příběhů, míst a doby, výročí dne, vzpomínka dne |
| **Strom** | vějíř předků (na telefonu žebřík), karta osoby; druhý vějíř, když ho máte; stránka osoby se shrnutím, vzpomínkami, „co prožil“, životní cestou se zdroji a „Jak to víme“ |
| **Příběhy** | rodové příběhy, Vzpomínky, Doby a události, Jak se žilo, Zajímavosti, Jména |
| **Místa** | mapa obcí s rody a sňatky mezi nimi; stránka obce s domy na starých mapách a posuvníkem tehdy/dnes |
| **Archiv** | Co přibylo (z historie gitu), Co hledáme s přehledem pokrytí, Zápisy, Fotky |

Navíc v hlavičce: **Kdo jsi?** (návštěvník si vybere sebe a příbuzenská slova se přepočítají z jeho pohledu)
a **Doplnit** (+): příbuzný pošle vzpomínku, opravu, nový záznam nebo fotku do schránky, odkud ji Claude stáhne
(`npm run doplneni`) a zapracuje.

**Tmavý vzhled** zapne návštěvník tlačítkem a web si to pamatuje. Čím web začne, určuje `rezim` ve `web.json`: `svetly`
(výchozí), `tmavy`, nebo `system` podle zařízení.

| Strom: vějíř předků | Stránka osoby |
|---|---|
| ![Vějíř předků](docs/matrika/strom.png) | ![Stránka osoby Jana Nováka](docs/matrika/osoba.png) |
| **Příběh rodu** | **Doby a události** |
| ![Rodový příběh Nováků](docs/matrika/pribeh.png) | ![Časová osa rodu s dobami](docs/matrika/doby.png) |
| **Místa: mapa obcí** | **Stránka obce s domy** |
| ![Mapa míst s rody a sňatky](docs/matrika/mista.png) | ![Stránka obce Holice](docs/matrika/misto.png) |
| **Domy: tehdy a dnes** | |
| ![Domy v Holicích s posuvníkem mezi starou mapou a leteckým snímkem](docs/matrika/dum.png) | ![Zápis křtu: klik na otce v překladu ukáže jeho jméno na snímku matriky](docs/matrika/zapis.png) |

<img src="docs/matrika/mobil.png" alt="Stránka osoby na telefonu" width="260" align="right">

Na telefonu má web spodní lištu se stejnými pěti částmi a vějíř se mění na žebřík.

Posuvník v kartě domu přepíná mezi výřezem staré mapy a dnešním leteckým snímkem stejného místa. Ve skutečném
projektu výřezy, snímky a reliéf pod mapou obcí připraví `stara_mapa.py`, `dnes_domy.py` a
`web/tools/build_relief.py`; ukázka je má s sebou.

<br clear="right">

### Tištěná rodinná kniha
Kniha vypráví, data jsou až vzadu. Je pro příbuzné, kteří web neotevřou, a jako dárek. Čtyři části:

1. **Tvoji nejbližší:** rodiče a prarodiče jako lidé, vzpomínky, vějíř předků.
2. **Rody:** každou kapitolu otevírá stará mapa domovské obce rodu (II. vojenské mapování, 1836–1852) se zlatým
   kroužkem na domě rodiny. Pak věta, jak k rodu čtenář patří („Tohle je rod tvého pradědečka Jana, tatínka tvého
   dědečka Františka“), vzpomínka rodiny, řada předků ke čtenáři, příběh rodu, dům a jeho majitelé a jeden zápis
   z matriky jako doklad.
3. **Kraj a doba:** mapa s reliéfem a řekami, kde je vidět, které vsi spojily sňatky; časová osa; místa a řemesla.
4. **Teď je řada na tobě:** nejvýš tři věci, které ještě nevíme, otázky pro rodinu podle předků čtenáře, otázky
   k zamyšlení a stránky na jeho vlastní příběh, fotky a jména potomků.

Vzadu jsou rodinné listy po pokoleních, rejstřík jmen podle české abecedy a prameny.

| Obálka | Rod | Mapa kraje | Otázky pro rodinu |
|---|---|---|---|
| ![Obálka knihy](docs/matrika/kniha_obalka.png) | ![Úvod kapitoly rodu](docs/matrika/kniha_rod.png) | ![Mapa kraje](docs/matrika/kniha_mapa.png) | ![Otázky pro rodinu](docs/matrika/kniha_otazky.png) |

Otázky Claude skládá z dat: pozná, kdo z blízkých předků zažil velké události a v kolika letech. Například:

> *V srpnu 1968 přijela vojska Varšavské smlouvy. Babička Anna Šimková tehdy měla 38 let. Kde byla 21. srpna
> a co si z toho dne pamatovala?*

Žijící lidé jsou v knize jen jménem. PDF Claude sestaví u vás v počítači a nikam ho nenahraje. Česká typografie
(pevné mezery, uvozovky) hlídá `sazba.py`, písma jsou Newsreader a Hanken Grotesk (SIL OFL). Návod: `reference/kniha.md`.

### Žijící lidé
Původní skill má pravidla pro žijící v návodu a chrání je při exportu do GEDCOM. Tady je hlídají i nástroje:
- Kdo se narodil v posledních 100 letech a nemá úmrtí, má na webu jen základní údaje, i když u něj chybí poznámka
  „Žijící“. `kontrola.py` ho hlásí jako chybu.
- Import z GEDCOM vezme u žijících jen jméno a rok narození. Dítě do 18 let bez `minor=True` zastaví stavbu webu.
- Žijící příbuzní mimo přímou linii mají vlastní seznam (`ZIJICI`) s povolenými poli. V knize jsou jen jménem.

### Nasazení
| `hosting` | Kde web běží | Doplnit a odkaz pro rodinu |
|---|---|---|
| `cloudflare` (výchozí) | Cloudflare zdarma, `npm run nasadit-cloudflare` | ano |
| `node` | vlastní Linux s Node.js za nginx, `npm run nasadit-server` | ano, data zůstanou na vašem serveru |
| `netlify` | Netlify | ne |
| `server` | Docker nebo CapRover | ne |
| `apache` | běžný hosting s Apache | ne |

Všude je web za rodinnou otázkou. Vlastní server popisuje `skills/rodokmen/template/web/RUNBOOK.md`, část „Vlastní server
s Doplnit“: účet bez práv správce, služba systemd, nginx s https, záloha schránky a co dělat, když se něco nepovede.

## Co je v repozitáři
| Cesta | Co tam je |
|---|---|
| `skills/rodokmen/SKILL.md` | hlavní návod pro Clauda: fáze práce, pravidla kvality, šetrnost k archivům |
| `skills/rodokmen/reference/` | podrobné návody: čtení matrik, archivy, metodika, data, rodina, velký projekt, příběhy, web, kniha, soukromí |
| `skills/rodokmen/tools/` | nástroje v Pythonu: archivy přes brzdu, výřezy, zápis a kontrola dat, mapa mezer, export webu, GEDCOM, kniha |
| `skills/rodokmen/template/web/` | rodinný web (Astro), brána, nasazení; `RUNBOOK.md` pro Clauda |
| `skills/rodokmen/template/ukazka/` | vymyšlená rodina Novákových, na které jde všechno hned vyzkoušet |
| `docs/` | nastavení, měření modelů, anglické README, snímky |
| `tests/` | testy nástrojů, exportu, webu a knihy: `python -I -X utf8 tests/run_all.py` |

Váš rodokmen žije ve vlastní složce projektu (`data/`, `vyrezy/`, `web/`, `kniha/`), ne v tomto repozitáři.

## Co budete potřebovat
- **Claude Code** (aplikace pro Mac a Windows nebo příkazová řádka) a placené předplatné Claude, zkušebně Codex. Rodokmen spotřebuje
  dost kreditů: tarif Pro nejspíš stačí jen na vyzkoušení, na celý rodokmen počítejte aspoň s nejnižším tarifem Max.
  Po dokončení můžete předplatné snížit, web i data vám zůstanou.
- **macOS nebo Windows** (stačí Windows 10, s Pythonem z python.org a Git Bashem). Linux by měl fungovat, vyzkoušený není.
- **Python 3, Node.js 22.23.4 nebo novější, ImageMagick a git.** Nemusíte je instalovat předem: Claude zkontroluje,
  co chybí, a pomůže (na Macu přes [Homebrew](https://brew.sh), na Windows přes winget).
- **Prohlížeč pro Clauda** pro archivy, které stahovací nástroje nepouštějí: doplněk Playwright pro SOA Praha,
  SOA Třeboň a MZA Brno, [Claude in Chrome](https://claude.com/chrome) pro ZA Opava a Prahu (AHMP). Instalace Playwrightu: `/plugin install playwright@claude-plugins-official`, pak restart.
- **Pro knihu:** Chrome nebo Edge a `pdftotext` (na Windows je součástí Git for Windows). Na mapy v knize
  a reliéf pod mapou webu Python balíky `numpy` a `Pillow`; Claude je nainstaluje, až je budete chtít.
- Pokud chcete web zveřejnit: účet na [Cloudflare](https://www.cloudflare.com) (zdarma), nebo vlastní server s Linuxem,
  Node.js 22 a nginx.

## Jaký model použít
Autor původního skillu doporučuje v Claude Code hlavní model **Claude Opus 5.6** a pro pomocníky **Claude Sonnet 5.6**,
v Codexu **GPT-6.3-Astra**. Pomocníci hledají a čtou matriky jako první, hlavní model každý jejich nález ověřuje na snímku.
Se slabším modelem počítejte s víc chybami ve čtení starého písma.

Jak si na našem rodokmenu vedly modely Claude, Codex a Gemini ve čtení kurentu, hledání knih a úpravách nástrojů, je
v [docs/modely.md](docs/modely.md).

My na hledání stabilně používáme **Google, Codex a Claude**. Co najdou, je stopa; do rodokmenu jde až to, co je přečtené
na snímku.

## Nastavení
Nic nastavovat nemusíte. Co změnit jde (třeba velikost mezipaměti snímků), je v [docs/nastaveni.md](docs/nastaveni.md);
stačí o to říct Claudovi.

## Soukromí
Projekt obsahuje osobní údaje vaší rodiny a zůstává na vašem počítači. Web je za rodinnou otázkou a není indexovaný
vyhledávači; bez nastavené otázky ho nástroj nenasadí. Je to ochrana proti náhodným návštěvníkům, ne trezor: kdo zná
odpověď, vidí všechno, co na web dáte. Žijící příbuzní (`ZIJICI`) mají v datech jen jméno, rok narození a vazby, jiná pole `kontrola.py`
odmítne; co dalšího na web půjde, rozhodujete vy. Kniha je soukromý dárek a na web nepatří. Příspěvky z Doplnit leží ve vašem účtu
na Cloudflare, nebo na vašem serveru. Zálohujete-li projekt
na GitHub, použijte **soukromý** repozitář.

## Komunitní sdílení (volitelné)
Spousta lidí čte tytéž matriky. Claude se proto před otevřením knihy podívá do dvou otevřených projektů:
[Mapa matrik](https://github.com/ondrnovy/mapa-matrik) (kde v knize začíná který rok nebo ves, bez jmen) a
[index matrik](https://github.com/pe-pan/matriky-index) (zápisy, které už někdo přečetl). Ušetří to hledání, kredity
i servery archivů (#138). Po prvním kole se vás **jednou** zeptá, jestli může na oplátku sdílet, co sám přečetl:
orientační body a přepisy zápisů starších 100 let (narození) a 75 let (sňatky, úmrtí), s odkazem na snímek. Výřezy,
fotky, údaje od rodiny ani závěry rodokmenu se nesdílí. Účet nepotřebujete (posílá se přes sběrnou schránku Mapy
matrik, máte-li GitHub, tak i pod vaším účtem); když řeknete ne, už se neptá. Podrobnosti: [skills/rodokmen/reference/sdileni.md](skills/rodokmen/reference/sdileni.md).

## Bezpečnost
Skill je text (návod pro Clauda) a skripty v Pythonu a JavaScriptu. Všechno si můžete před instalací prohlédnout tady.
- **Žádný automaticky spouštěný kód.** Plugin nemá hooky ani MCP servery. Skripty spouští Claude, když je potřebuje,
  a Claude Code se vás na ně zeptá. Výjimkou je volitelný **hlídač sítě** (`tools/hlidac_site.py`, hook
  v `.claude/settings.json` projektu): Claude se na něj zeptá při zakládání projektu. Zamítne příkaz nebo čtení
  stránky, které by šly na web archivu mimo brzdu; sám nic nestahuje ani neposílá.
- **Brzda proti zablokování archivem.** Nástroje mají společný limit pro každý web (`tools/slusne.py`) a po varování
  archivu se zastaví. Projekt má zakázané přímé `curl` a `wget`, stahuje se jen přes brzdu.
- **Kam skripty sahají:** do složky projektu. Mimo ni jen dočasné soubory systému (i mezipaměť dlaždic reliéfu),
  stav brzdy a mezipaměť stažených snímků v `~/.cache` (na Windows v `%LOCALAPPDATA%`), složka `~/.rodokmen_sdilene`
  (fary, knihy a vaše souhlasy s podmínkami portálů; tu nemažte), npm při instalaci webu
  a přihlášení nástroje pro nasazení. Mimo projekt nic nemažou ani nepřepisují, kromě nejstarších snímků ve vlastní
  mezipaměti nad limitem.
- **Na které servery chodí:**
  - archivní portály (ARON, Porta fontium, eBadatelna, AHMP, Národní archiv, SOA Litoměřice, MZA, Matricula, zayt.org), databáze
    hrobů a obětí (cintoriny.sk, Raum der Namen v Mauthausenu, po vašem souhlasu holocaust.cz a Arolsen Archives),
    Encyklopedie dějin města Brna,
    noviny (ANNO, Kramerius) a OpenStreetMap (Nominatim, souřadnice obcí);
  - mapové služby: CENIA `gis.cenia.cz` (staré mapy), ČÚZK `ags.cuzk.gov.cz` (letecké snímky), AWS
    `s3.amazonaws.com` (reliéf), Overpass `overpass-api.de` a `overpass.kumi.systems` (řeky a města do knihy);
  - `api.github.com` (je nová verze skillu?), při instalaci webu registr npm;
  - Cloudflare (a `cloudflare-dns.com` pro kontrolu adresy) nebo Netlify, jen když web sami zveřejníte. S hostingem
    `node` jen na server, který zadáte ve `web.json`.

  - Mapa matrik a index matrik podle oddílu [Komunitní sdílení](#komunitní-sdílení-volitelné); vaše přepisy tam jdou jen
    po vašem souhlasu.

  Nikam jinam nic neposílají, ani vaše data, ani poznámky.
- **Doporučení:** nechte v Claude Code zapnuté schvalování příkazů, aspoň dokud si nezvyknete, co Claude dělá.
  Skilly a pluginy instalujte jen od lidí, kterým věříte.
- **Poznámky pro autory.** Claude si do `poznamky_pro_skill.md` v projektu píše, co by šlo na skillu zlepšit, bez údajů
  o rodině. Občas nabídne, že je pošlete. Samo se neposílá nic.

Zranitelnost hlaste soukromě, postup je v [SECURITY.md](SECURITY.md).

## Omezení
- **Je to pomůcka, ne genealog.** AI se plete: špatně přečte jméno nebo splete dva Jany ze stejné vsi. Proto je
  u každého údaje zdroj a sporná místa rozhodujete vy. Kdo potřebuje rodokmen, na který se dá spolehnout, ať se obrátí
  na [Českou](https://www.genealogie.cz) nebo [Moravskou](https://www.mghs.cz) genealogickou a heraldickou společnost.
- Schránka Doplnit a odkaz pro rodinu fungují jen s hostingem `cloudflare` a `node`. Vlastní server je vyzkoušený
  s ukázkou na Debianu 13 za nginx, nahrání přes ssh a delší provoz ne. Nasazení na Cloudflare s novou bránou podle README Matriky neprošlo
  ostrou zkouškou na skutečném účtu. Když narazíte na chybu, založte prosím issue.
- Druhý strom je jeden. Víc vějířů mimo přímou linii web neumí.
- Staré mapy jsou jen pro Česko (CENIA); u obcí mimo Česko kniha otevře rod bez mapy.
- Na macOS Chrome v sandboxu Claude Code nenastartuje; krok s PDF knihy se pak spouští mimo sandbox
  (`reference/kniha.md`).

## Zpětná vazba
Chyby a nápady k této verzi patří do [issues tohoto repozitáře](https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/issues). Issues jsou veřejné, nepište do nich
údaje o žijících lidech ani odpověď na rodinnou otázku. Jak přispět kódem, je v [CONTRIBUTING.md](CONTRIBUTING.md).

Obecné poznatky o archivech a čtení matrik ocení i autoři, ze kterých tahle verze vychází:
[issues původního skillu](https://github.com/sarsonj/rodokmen-skill/issues) a
[issues Matriky](https://github.com/lunashirley/rodokmen-matrika/issues). Jejich nové verze sem přebíráme ručně, po přečtení.

## Licence
[MIT](LICENSE): smíte skill volně používat, upravovat a šířit dál, jen zachovejte uvedení autorů. Původní skill napsal
Jindřich Šaršon, Matriku Luna Shirley, další části autoři uvedení v [NOTICE](NOTICE).
