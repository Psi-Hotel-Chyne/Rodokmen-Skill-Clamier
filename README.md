<h1 align="center">Rodokmen Matrika</h1>

<p align="center"><b>Rodokmen z českých matrik, rodinný web a tištěná kniha.</b><br>
Skill pro Claude Code: vy znáte rodinu, Claude čte matriky.</p>

<p align="center">
  <a href="https://github.com/lunashirley/rodokmen-matrika/releases/latest"><img src="https://img.shields.io/github/v/release/lunashirley/rodokmen-matrika?label=verze" alt="Nejnovější verze"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/lunashirley/rodokmen-matrika?label=licence" alt="Licence MIT"></a>
  <img src="https://img.shields.io/badge/Claude_Code-skill-4A0404" alt="Skill pro Claude Code">
</p>

<p align="center">
  <a href="#jak-začít"><b>Jak začít</b></a> ·
  <a href="#co-z-toho-budete-mít">Co umí</a> ·
  <a href="#co-je-jinak-než-v-původním-skillu">Co je jinak</a> ·
  <a href="#soukromí">Soukromí</a> ·
  <a href="CHANGELOG.md">Změny</a>
</p>

<p align="center">
  <img src="docs/matrika/banner.jpg" width="880" alt="Rodokmen Matrika: úvodní stránka rodinného webu a obálka tištěné knihy Odkud pocházíme, z ukázky s vymyšlenou rodinou Novákových">
</p>

**Rodokmen z českých matrik, soukromý rodinný web a tištěná kniha, které s vámi postaví Claude.** Vy znáte rodinu,
Claude čte matriky: najde zápisy v digitalizovaných archivech, přečte kurent i latinu a ke každému předkovi uloží
výřez původního zápisu s přepisem a překladem. Z toho pak udělá web, kde si rodina projde vějíř předků, příběhy rodů,
mapu míst a vzpomínky, a knihu k tisku, která zůstane v rodině.

**Původ.** Matrika je fork skillu [**Rodokmen** od Jindřicha Šaršona](https://github.com/sarsonj/rodokmen-skill)
(licence MIT). On vymyslel postup, nástroje pro archivy a první verzi webu; bez jeho práce by tahle verze nevznikla.
Výzkumné postupy verze 1.1.0 a základ tištěné knihy pocházejí z forku
[rodokmen v2](https://github.com/borisbosiak/rodokmen-skill) (borisbosiak, MIT). Kdo co napsal, je v [NOTICE](NOTICE).

**Hobby projekt.** Fork rozvíjím ve volném čase. Na issues a PR odpovídám, když se k nim dostanu, někdy i za pár týdnů. Kdo chce cokoli převzít do svého forku, klidně (MIT), jen prosím s uvedením zdroje.

*In English: a Claude Code skill that builds a family tree from Czech parish registers and turns it into a private
family website and a printed family book. It speaks Czech and works with Czech archives. A fork of
[sarsonj/rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) (MIT) with a new multi-page website, a print
book, a richer data model, stricter research rules and more sources.*

*Všechny snímky jsou z ukázky s vymyšlenou rodinou Novákových.*

## Co z toho budete mít
- **Rodokmen, kterému se dá věřit.** U každého údaje je zdroj: snímek z matriky s vyznačeným zápisem, přepis
  a překlad. Klik na slova překladu ukáže místo, kde stojí v matrice. Co je jisté, pravděpodobné, nebo jen
  z vyprávění, je na první pohled vidět.
- **Web, který rodina opravdu čte.** Vějíř předků, příběhy rodů, mapa obcí, domy na starých mapách, „co prožili“
  a vzpomínky. Každý si vybere, kdo je („Kdo jsi?“), a web mu píše „tvůj prapradědeček“.
- **Kniha, která zůstane v rodině.** PDF k tisku a kroužkové vazbě pro ty, kdo web neotevřou.
- **Rodina se může zapojit.** Tlačítkem Doplnit pošle vzpomínku, opravu nebo fotku; Claude ji zapracuje.
- **Nemusíte umět genealogii ani programovat.** Claude se ptá jen na to, co víte vy, a technickou práci dělá sám.

## Jak to probíhá
| Fáze | Co děláte vy | Co dělá Claude |
|---|---|---|
| 0. Příprava | potvrdíte instalaci programů | založí projekt |
| 1. Rozhovor | vyprávíte, dodáte dokumenty a fotky, zeptáte se příbuzných | zapisuje, čte dokumenty, chystá arch otázek pro příbuzné |
| 2. Matriky | rozhodujete sporná místa | hledá od nejmladších k nejstarším, čte zápisy, dělá výřezy, přepisy a překlady |
| 3. Příběhy a souvislosti | doplníte historky, schválíte texty | píše příběhy rodů, hledá domy, kontext obcí a řemesel |
| 4. Web | díváte se a říkáte, co upravit | staví web a ukazuje náhled u vás v počítači |
| 5. Zveřejnění | založíte účet (Cloudflare zdarma), schválíte obsah | nasadí web za rodinnou otázkou |
| 6. Kniha (volitelně) | řeknete, pro koho je | sestaví PDF k tisku u vás v počítači |

Počítejte s několika večery a s placeným tarifem Claude (oddíl [Co budete potřebovat](#co-budete-potřebovat)).
Matriky jsou online jen do určitého data: narození starší než 100 let, sňatky a úmrtí 75 let. Mladší údaje se
žádají na matričním úřadě; Claude řekne, kdy je to potřeba.

## Jak začít
1. Nainstalujte skill (níže) a restartujte Claude Code.
2. Napište „chci začít rodokmen“, nebo `/rodokmen`.
3. Požádejte nejdřív o ukázku: Claude založí vymyšlenou rodinu Novákových a pustí její web, takže za pár minut
   uvidíte, kam to vede. Pak začnete se svou rodinou.

**Instalace jako plugin** (v Claude Code):
```
/plugin marketplace add lunashirley/rodokmen-matrika
/plugin install rodokmen@rodokmen-matrika
```
**Ručně:** stáhněte repozitář (**Code → Download ZIP**) a složku `skills/rodokmen` zkopírujte do `~/.claude/skills/`
(Windows `C:\Users\<jméno>\.claude\skills\`). Máte-li nainstalovaný i původní skill, jeden z nich vypněte.

**Aktualizace:** u pluginu `claude plugin marketplace update rodokmen-matrika` a
`claude plugin update rodokmen@rodokmen-matrika`, ručně stáhněte novou verzi a složku nahraďte. Pak Claude Code
restartujte. Claude na začátku práce sám řekne, když vyjde nová verze, a rozpracovaný projekt nabídne aktualizovat;
data i vlastní úpravy zůstanou.

**Aktuální verze: 1.5.0 (22. 12. 2026).** Opravy z původního skillu jsou převzaté po verzi 0.12.5 včetně. Změny
po verzích jsou v [CHANGELOG.md](CHANGELOG.md).

## Co je jinak než v původním skillu

Základ je pořád Jindřichův: fáze práce od rozhovoru po web, nástroje pro archivy a jejich brzda, výřezy s přepisem
a překladem, formát dat i stavy jistoty (`doc`, `prob`, `fam`, `mh`). Matrika z něj vyrostla na jednom velkém
rodokmenu (230 předků, 92 sezení) a změny míří hlavně na tři věci:

- **U velkého stromu se chyby sčítají.** Jeden špatně určený Jan Novák znamená celou větev cizích lidí. Část pravidel
  z původních návodů je proto podmínkou při každém zápisu a hlídá je i `kontrola.py`, další pravidla přibyla.
- **Archivy mají čím dál tvrdší limity.** Claude se proto nejdřív podívá, co už je přečtené v projektu a co přečetli
  jiní, a teprve pak otevře snímek.
- **Web je pro příbuzné, kteří genealogii nikdy nedělali.** Proto je postavený znovu kolem příběhů, míst a otázky „kdo
  je to pro mě?“. Pro ty, kdo web neotevřou, je kniha.

| Oblast | Původní skill 0.12.5 | Matrika |
|---|---|---|
| Doložený předek | `doc` = přečteno na snímku; pravidlo dvou nezávislých znaků je v metodice | dva znaky jsou podmínkou pro `doc`; hodnotí se i vazba na rodiče |
| Neúspěšné hledání | v deníku s rozsahem; doklad a orientaci rozlišuje u pomocníků | štítek u každého hledání, hlídá ho `kontrola.py`; devět kontrol, než platí „nenalezeno“ |
| Šetrnost k archivům | brzda, limity a mezipaměť snímků | navíc kontrola, co už projekt přečetl, a co přečetli jiní (Mapa matrik, index matrik) |
| Velký projekt | sezení navazují přes `STAV.md`, velká kola s pomocníky | navíc víc sezení vedle sebe: role, předávání, validační kola, mapa mezer |
| Prameny | matriky, noviny, gruntovní knihy, policejní přihlášky a další | navíc staré mapy, letecké snímky, jmenný index PM Genealogie, databáze padlých; přesnější postup pro skici, RÚIAN a hroby |
| Data | osoby, zápisy, místa, příběh | navíc vzpomínky, domy, časová osa, kontext, příjmení, žijící příbuzní |
| Web | úvodní stránka s ukázkou všeho a podstránky | pět částí, „Kdo jsi?“, Doplnit, anglická verze, zápisy s klikacími slovy na snímku |
| Kniha | není | tištěná rodinná kniha (PDF A4) |
| Žijící lidé | pravidla v návodu, ochrana při exportu do GEDCOM | navíc je hlídá kontrola dat a stavba webu, i když u člověka chybí poznámka „Žijící“ |
| Nasazení | Cloudflare, Netlify, Apache, vlastní server | na Cloudflare brána jako Worker se schránkou Doplnit; ostatní zůstávají |

Fork se oddělil od verze 0.12.3. Verze 0.12.4 a 0.12.5 jsou do něj sloučené, kromě oprav starého webu, který tu už není.

### Co jde převzít samostatně
Fork jako celek sloučit nejde, web a jeho export jsou postavené znovu. Jednotlivé části ale na webu většinou nezávisí:

| Část | Na čem závisí |
|---|---|
| Výzkumné postupy (`matriky.md`, `metodika.md`), postupy k archivům (`portaly.md`), velký projekt (`provoz.md`), práce s rodinou (`rodina.md`) | jen text; místy odkazuje na nástroje níže |
| `precteno.py` (co už je přečtené) | čte jen data projektu; v deníku potřebuje jednotný zápis pramene |
| `mezery.py` (mapa mezer) | čte jen `data/osoby.py` |
| `sdileni.py` (Mapa matrik, index matrik) | je to PR [#185](https://github.com/sarsonj/rodokmen-skill/pull/185) do původního skillu, napsal ho ondrnovy |
| Kniha (`kniha.py`, `sazba.py`, `stara_mapa.py`, `kniha_podklady.py`, písma) | čte datové soubory původního skillu; nové soubory, třeba vzpomínky a domy, jsou navíc |
| Web | jen vcelku: šablona, `export_web.py`, `export_struktura.py` a `export_pridano.py` patří k sobě |

Převzít si můžete cokoli (MIT, s uvedením zdroje). Podrobnosti ke každé oblasti jsou níže.

### Bádání: kdy je předek opravdu náš
Staví na původní metodice a na výzkumných postupech z forku rodokmen v2. Návody: `matriky.md` a `metodika.md`.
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
- **Brzda zastaví všechno naráz.** Když archiv odmítne jeden proces, zastaví se i ty, které už čekají, a chyby spojení se
  počítají i mezi samostatnými příkazy.
- **Limity podle archivu:** ZA Opava asi 24 načtení aplikace za den, FamilySearch asi 90 snímků, rozpočet snímků
  obrazovky na sezení. Pomocník čte nejvýš 9 snímků a zapisuje důkaz čtení.
- **Který archiv:** návod zná okresy, jejichž matriky leží jinde, než by napovídal dnešní kraj (třeba Semily,
  Havlíčkův Brod, Pelhřimov a Prostějov).

### Velký projekt a práce s rodinou
- **`reference/provoz.md`:** rodokmen ve víc sezeních naráz: role sezení, kola, předávání, validační a kontextová
  kola, krátký `STAV.md`. Vznikl na skutečném projektu (92 sezení za tři týdny, 230 předků do 9. generace).
- **`mezery.py`:** kolik předků známe v každé generaci a čtvrtině stromu a kde chybí rodič. Podle toho se plánuje další
  kolo.
- **`reference/rodina.md`:** kontakt s příbuznými přes vás, arch otázek pro příbuzného, vzpomínky jako data,
  oslovení podle toho, kdo se dívá, rodinné fotky a schránka Doplnit.
- **`reference/soukromi.md`:** rozhodnutí, na která se Claude zeptá včas (kdo uvidí web, žijící lidé, fotky,
  citlivé věci) a zapíše je.

### Prameny navíc
Postupy jsou v `reference/portaly.md`, u nástrojů jde síť přes brzdu. RÚIAN, skici, hroby, Arolsen a archive.org zmiňoval
už původní návod, tady je k nim přesnější postup.

| Pramen | Co přidá | Jak |
|---|---|---|
| II. vojenské mapování 1836–1852 (CENIA) | stará mapa obce pod domy na webu, otvírák rodu v knize | `stara_mapa.py`, `kniha_podklady.py` |
| Ortofoto ČÚZK (otevřená data, CC BY 4.0) | dnešní letecký snímek ve stejném výřezu jako stará mapa domu | `dnes_domy.py` |
| RÚIAN (ČÚZK) | dnešní adresní body: zachovala se čísla domů, kam skočit na skice | postup v návodu |
| Indikační skici Moravy, ARON MZA (pozemkové knihy, josefínský a stabilní katastr) | domy, čísla popisná, majitelé | v prohlížeči |
| Gruntovní knihy a opisy místních badatelů (veřejné dokumenty a tabulky) | řada majitelů domu; opis vede k cílenému ověření na skenu | zápis druhu G, stažení přes brzdu |
| FamilySearch: veřejný strom bez přihlášení, rejstřík pod snímkem | větve s emigranty, přesné cíle do matrik | postup v návodu |
| PM Genealogie, jmenný index matrik (dobrovolníci, většinou MZA Brno) | hledání podle příjmení, vrátí signaturu a stranu | dotaz přes brzdu; zápis se vždy čte na snímku |
| Hroby: BillionGraves, hřbitovy Brna | data úmrtí, rodinné hroby | čtení stránek |
| Vojáci a padlí: vets.cz, databáze padlých VÚA, seznamy ztrát (des.genealogy.net), Arolsen, žadatelé podle zákona 255/1946 Sb. | osudy mužů z obou válek a politických vězňů | postup v návodu |
| Knihy z archive.org, Kramerius (text OCR), ANNO se zástupnými znaky | místní vlastivědné knihy, kantoři, rodáci, seznamy ztrát | brzda, lokální vykreslení |
| Reliéf (AWS Terrain Tiles) a řeky a města (OpenStreetMap) | mapa kraje v knize, reliéf pod mapou webu | `kniha_podklady.py`, `web/tools/build_relief.py` |

Přibyly i zkušenosti s Digitální badatelnou ZA Opava (denní limit, údržba, rejstříky), s výřezy přes Claude in Chrome a se
stránkami, které roboty odmítají (ty jdou jen přes uživatele, brzda je zastaví).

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
| `PARTNERI` | zemřelí příbuzní mimo přímou linii (druhý manžel, sourozenec předka) | vlastní stránka |
| `OSLOVENI` | jak se v rodině skutečně oslovují („táta“ místo „otec“) | „Kdo jsi?“, kniha |
| zápis druhu **G** | gruntovní a pozemkové knihy; opis jiného badatele je jen stopa, doklad až sken | `kontrola.py` to hlídá |

### Web: pět částí místo jedné dlouhé stránky
Původní web dával všechno na úvodní stránku (příběh, zajímavosti, mapa, rody, vějíř) a k tomu seznamy, karty
a výzkumný deník. Matrika je postavená jako kniha k prohlížení: **Domů, Strom, Příběhy, Místa a Archiv**, česky
i anglicky (`/en/`). Výzkumný deník na web nejde, protože jmenuje i cizí lidi. Návod: `reference/web.md`.

| Část | Co tam je |
|---|---|
| **Domů** | kdo jsme a odkud, dveře do stromu, příběhů, míst a doby, výročí dne, vzpomínka dne |
| **Strom** | vějíř předků (na telefonu žebřík), karta osoby; stránka osoby se shrnutím, vzpomínkami, „co prožil“, životní cestou se zdroji a „Jak to víme“ |
| **Příběhy** | rodové příběhy, Vzpomínky, Doby a události, Jak se žilo, Zajímavosti, Jména |
| **Místa** | mapa obcí s rody a sňatky mezi nimi; stránka obce s domy na starých mapách a posuvníkem tehdy/dnes |
| **Archiv** | Co přibylo (z historie gitu), Co hledáme s přehledem pokrytí, Zápisy, Fotky |

Navíc v hlavičce: **Kdo jsi?** (návštěvník si vybere sebe a příbuzenská slova se přepočítají z jeho pohledu)
a **Doplnit** (+): příbuzný pošle vzpomínku, opravu nebo fotku do schránky, odkud ji Claude stáhne
(`npm run doplneni`) a zapracuje.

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
Výchozí je **Cloudflare**: `npm run nasadit-cloudflare` nasadí web s bránou jako Worker, sám založí úložiště pro
Doplnit a nastaví rodinnou otázku. Netlify, běžný hosting s Apache, Docker a CapRover fungují dál se starší bránou,
jen bez Doplnit a odkazu pro rodinu.

### Nové nástroje
| Nástroj (`skills/rodokmen/tools/`) | Co dělá |
|---|---|
| `precteno.py` | bez sítě zjistí, jestli projekt daný snímek nebo svazek už četl |
| `sdileni.py` | Mapa matrik a index matrik: co už přečetli jiní (autor ondrnovy) |
| `mezery.py` | mapa mezer: kolik předků známe v každé generaci a čtvrtině stromu, kde chybí rodič |
| `kniha.py` | sestaví tištěnou knihu (HTML, pak PDF přes Chrome nebo Edge) |
| `kniha_podklady.py` | stáhne do knihy staré mapy obcí, reliéf a řeky |
| `sazba.py` | česká a slovenská typografie pro tisk |
| `stara_mapa.py` | stará mapa celé obce pod výřezy domů na webu |
| `dnes_domy.py` | dnešní letecký snímek ke každému výřezu domu (posuvník tehdy/dnes) |
| `export_struktura.py` | strukturovaný export dat pro nový web (data, události, místa jako pole, ne text) |
| `export_pridano.py` | kdy co přibylo a co se opravilo, z historie gitu (stránka Co přibylo) |

Upravené jsou `export_web.py`, `kontrola.py` (hlídá vzpomínky, id domů, citlivá slova v dalších příbězích,
opisy jako doklad), `novy_projekt.py` a `verze.py` (hlídá nové verze tohoto forku). Ve webu přibyly skripty
`npm run doplneni`, `brana-odkaz` (odkaz pro rodinu bez otázky) a `preklady` (stav anglických textů).

## Co je v repozitáři
| Cesta | Co tam je |
|---|---|
| `skills/rodokmen/SKILL.md` | hlavní návod pro Clauda: fáze práce, pravidla kvality, šetrnost k archivům |
| `skills/rodokmen/reference/` | podrobné návody: čtení matrik, archivy, metodika, data, rodina, velký projekt, příběhy, web, kniha, soukromí |
| `skills/rodokmen/tools/` | nástroje v Pythonu: archivy přes brzdu, výřezy, zápis a kontrola dat, mapa mezer, export webu, GEDCOM, kniha |
| `skills/rodokmen/template/web/` | rodinný web (Astro), brána, nasazení; `RUNBOOK.md` pro Clauda |
| `skills/rodokmen/template/ukazka/` | vymyšlená rodina Novákových, na které jde všechno hned vyzkoušet |
| `tests/` | testy nástrojů, exportu a knihy |

Váš rodokmen žije ve vlastní složce projektu (`data/`, `vyrezy/`, `web/`, `kniha/`), ne v tomto repozitáři.

## Co budete potřebovat
- **Claude Code** (aplikace pro Mac a Windows nebo příkazová řádka) a placené předplatné Claude. Rodokmen spotřebuje
  dost kreditů: tarif Pro nejspíš stačí jen na vyzkoušení, na celý rodokmen počítejte aspoň s nejnižším tarifem Max.
  Po dokončení můžete předplatné snížit, web i data vám zůstanou.
- **macOS nebo Windows** (Windows 11 s Pythonem z python.org a Git Bashem). Linux by měl fungovat, vyzkoušený není.
- **Python 3, Node.js 22.12 nebo novější, ImageMagick a git.** Nemusíte je instalovat předem: Claude zkontroluje,
  co chybí, a pomůže (na Macu přes [Homebrew](https://brew.sh), na Windows přes winget).
- **Prohlížeč pro Clauda** pro archivy, které stahovací nástroje nepouštějí: doplněk Playwright pro SOA Praha,
  SOA Třeboň a MZA Brno, [Claude in Chrome](https://claude.com/chrome) pro ZA Opava a Prahu (AHMP). Instalace Playwrightu: `/plugin install playwright@claude-plugins-official`, pak restart.
- **Pro knihu:** Chrome nebo Edge a `pdftotext` (na Windows je součástí Git for Windows). Na mapy v knize
  a reliéf pod mapou webu Python balíky `numpy` a `Pillow`; Claude je nainstaluje, až je budete chtít.
- Volitelně účet na [Cloudflare](https://www.cloudflare.com) (zdarma), pokud chcete web zveřejnit.

## S jakými modely to vzniklo
Skill vznikal s hlavním modelem **Claude Opus 5.5** a s pomocníky na **Claude Sonnet 5.5**. Původní skill dnes doporučuje
**Opus 5.6**, který podle něj čte staré písmo výrazně lépe, a pro pomocníky **Sonnet 5.6**. Pomocníci hledají a čtou
matriky jako první, hlavní model každý jejich nález ověřuje na snímku. S jiným nebo slabším modelem počítejte s víc
chybami ve čtení starého písma.

## Nastavení
Nic nastavovat nemusíte. Co změnit jde (třeba velikost mezipaměti snímků), je v [docs/nastaveni.md](docs/nastaveni.md);
stačí o to říct Claudovi.

## Soukromí
Projekt obsahuje osobní údaje vaší rodiny a zůstává na vašem počítači. Web je za rodinnou otázkou a není indexovaný
vyhledávači; bez nastavené otázky ho nástroj nenasadí. Je to ochrana proti náhodným návštěvníkům, ne trezor: kdo zná
odpověď, vidí všechno, co na web dáte. Žijící příbuzní (`ZIJICI`) mají v datech jen jméno, rok narození a vazby, jiná pole `kontrola.py`
odmítne; co dalšího na web půjde, rozhodujete vy. Kniha je soukromý dárek a na web nepatří. Zálohujete-li projekt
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
  stav brzdy a mezipaměť stažených snímků v `~/.cache` (na Windows v `%LOCALAPPDATA%`), npm při instalaci webu
  a přihlášení nástroje pro nasazení. Mimo projekt nic nemažou ani nepřepisují, kromě nejstarších snímků ve vlastní
  mezipaměti nad limitem.
- **Na které servery chodí:**
  - archivní portály (ARON, Porta fontium, eBadatelna, AHMP, Národní archiv, SOA Litoměřice, MZA, Matricula),
    noviny (ANNO, Kramerius) a OpenStreetMap (Nominatim, souřadnice obcí);
  - nově mapové služby: CENIA `gis.cenia.cz` (staré mapy), ČÚZK `ags.cuzk.gov.cz` (letecké snímky), AWS
    `s3.amazonaws.com` (reliéf), Overpass `overpass-api.de` a `overpass.kumi.systems` (řeky a města do knihy);
  - `api.github.com` (je nová verze skillu?), při instalaci webu registr npm;
  - Cloudflare (a `cloudflare-dns.com` pro kontrolu adresy) nebo Netlify, jen když web sami zveřejníte. Příspěvky
    z Doplnit leží v úložišti vašeho účtu na Cloudflare.

  Nikam jinam nic neposílají, ani vaše data, ani poznámky.
- **Doporučení:** nechte v Claude Code zapnuté schvalování příkazů, aspoň dokud si nezvyknete, co Claude dělá.
  Skilly a pluginy instalujte jen od lidí, kterým věříte.

## Omezení
- **Je to pomůcka, ne genealog.** AI se plete: špatně přečte jméno nebo splete dva Jany ze stejné vsi. Proto je
  u každého údaje zdroj a sporná místa rozhodujete vy. Kdo potřebuje rodokmen, na který se dá spolehnout, ať se obrátí
  na [Českou](https://www.genealogie.cz) nebo [Moravskou](https://www.mghs.cz) genealogickou a heraldickou společnost.
- Schránka Doplnit a odkaz pro rodinu fungují jen na Cloudflare. Nasazení s novou bránou zatím neprošlo ostrou
  zkouškou na skutečném účtu; když narazíte na chybu, založte prosím issue.
- Staré mapy jsou jen pro Česko (CENIA); u obcí mimo Česko kniha otevře rod bez mapy.
- Na macOS Chrome v sandboxu Claude Code nenastartuje; krok s PDF knihy se pak spouští mimo sandbox
  (`reference/kniha.md`).

## Zpětná vazba
Chyby a nápady k této verzi: [issues tohoto repozitáře](https://github.com/lunashirley/rodokmen-matrika/issues).
Issues jsou veřejné, nepište do nich údaje o žijících lidech. Obecné poznatky o archivech a čtení matrik ocení
i autor původního skillu ([jeho issues](https://github.com/sarsonj/rodokmen-skill/issues)).

## Licence
[MIT](LICENSE): smíte skill volně používat, upravovat a šířit dál, jen zachovejte uvedení autorů. Původní skill
napsal Jindřich Šaršon; jeho README s historií projektu je
[v původním repozitáři](https://github.com/sarsonj/rodokmen-skill/blob/main/README.md).
