# Zajímavosti a příběh rodu

Kvůli tomuhle rodina web čte. Tabulka jmen a dat nikoho nechytí, ale „prapradědeček se narodil 267 dní po svatbě“
nebo „rod žil sto let v jednom domě“ ano. Nečekej s tím až na konec výzkumu.

## Zajímavosti („fun facts“) – sbírej průběžně
Kdykoli při čtení zápisu narazíš na něco neobvyklého, **hned** to napiš do `data/zajimavosti.md` jako krátký odstavec
a řekni to uživateli jako příběh. Po každém větším kole spusť `python3 -I tools/napady.py`. Nástroj projde data
a vypíše náměty (svatby krátce před porodem, rod v jednom domě, sňatky příbuzných, dlouhověkost, epidemie…).
Každý námět si ověř v zápisu, než ho napíšeš.

Co bývá zajímavé (všechno z jednoho skutečného rodokmenu):
| Typ | Příklad, jak to napsat |
|---|---|
| Svatby na poslední chvíli | tabulka: svatba – dítě – za kolik dní (spočítej přesně); „přesná trefa“: narozen 267 dní po svatbě – počat nejspíš o svatební noci |
| Nemanželské děti, legitimace | „Jméno přežilo díky svobodné matce“ – příjmení se dědilo po matce; poznámka o legitimaci na okraji zápisu |
| Sto let v jednom domě | stejné číslo popisné přes 3–5 generací, kdo se v něm narodil a zemřel |
| Předek v rodokmenu vícekrát | děda a babička byli vzdálení příbuzní (`SAME`) – kde se větve potkaly |
| Neobvyklá jména | křestní jméno po světici (a jak se jméno v matrikách zkomolilo) |
| Významní svědci a kmotři | radní, rychtář, farář, vrchnostenský úředník na svatbě obyčejného řemeslníka |
| Dispense | svatba s povolením od biskupa (příbuzenství, zákaz ohlášek, adventní doba) |
| Řemesla v rodě | krejčí, puškaři, ranhojič, sládek… jako jeden odstavec přes všechny rody |
| Osudy žen | dvakrát vdova během deseti let; služka, která si vzala o 25 let staršího vdovce |
| Děti, které brzy přišly o rodiče | matka zemřela po porodu, otec v epidemii – kdo děti vychoval |
| Epidemie a války | cholera 1831/1855/1866, prusko-rakouská válka 1866, španělská chřipka 1918 (příčina úmrtí v zápisu!) |
| Moderní doba | civilní sňatek na úřadě a povolení soudu pro nezletilou nevěstu; přestěhování do pohraničí po 1945 |
| Rodinné vyprávění vs. matrika | „rodina říkala Marie, ve skutečnosti Anna“; potvrzená rodinná pověst („babička byla ze statku“) |
| Ztracený začátek | kde linie končí a proč (shořelé knihy, nemanželské dítě bez otce) |
| Noviny | výstřižek o jmenování, vyznamenání, penzi, parte – přidej obrázek do `dokumenty.json` |

Styl: nadpis `## Krátký a zvědavý`, 2–5 vět, konkrétní data a místa, odkazy na osoby `[Jméno](/osoba/<slug>/)`.
Nejlepší 2–4 dej i na úvod webu (`web.json` → `zajimavosti_na_uvodu`).
Citlivé věci z 20. století (sebevraždy, nemoci, rozvody, nemanželské děti u nedávno žijících) piš jen se souhlasem
uživatele (`reference/soukromi.md`). `kontrola.py` je hlídá.

## Příběh hlavního rodu
**Hlavní rod** je rod výchozí osoby (rodné příjmení, většinou rod č. 8 v `LINES`). Když uživatel chce jiný, nastav
`web.json` → `pribeh.rod`. Příběh se jmenuje **„Příběh <rodu ve 2. pádě>“** (Příběh Novákových, Příběh Dvořáků).
Má vlastní položku v menu a je hlavní věcí na úvodní stránce.

**Kdy psát:** jakmile má hlavní rod zhruba 5 generací doložených matrikou. Nečekej, až bude „hotovo“, protože příběh
jde později doplnit. `kontrola.py` na to upozorní. Uživateli to nabídni, i když dřív řekl „až bude víc dat“.

**Postup:**
1. Sesbírej materiál: fakta a poznámky osob hlavního rodu, `SIDE`, zajímavosti, `udaje_od_rodiny.md`,
   rodinné paměti a dokumenty, novinové výstřižky.
2. Napiš **koncept do chatu** a nech si ho schválit (délka, tón, co ano/ne). Pod koncept připiš, co je z matrik
   a co od rodiny, a co jsi vynechal jako citlivé. Teprve po schválení ho ulož.
3. Ulož do `data/pribeh.md`:
   ```markdown
   ---
   title: Příběh Novákových
   lead: Jedna věta, která chytí – od koho k komu příběh vede.
   ---

   ## Prolog v mlze (1700–1750)
   …
   ## Kováři z čísla 112 (1777–1874)
   …
   ```
4. Nastav `web.json` → `"pribeh": {"menu": "Příběh Novákových", "rod": 8, "tlacitko": "Přečíst příběh Novákových"}`
   a úvod (`uvod.nadpis`, 2–3 odstavce lákadla, fotka). Bez úvodu se na úvodní stránce ukáže aspoň název a `lead` příběhu.
   Obrázek na kartě Příběhy: volitelně `obrazek:` v hlavičce (klíč obrázku z `doby.json` nebo cesta jako
   `/domy/holice_112.jpg`). Bez něj karta vezme obrázek kapitoly, starou mapu domu rodu nebo obrázek z Dob.

**Jak má vypadat** (osvědčený tvar, asi 800–1500 slov):
- Kapitoly po generacích, od nejstaršího předka k dnešku. Nadpis = člověk nebo jeho role + roky
  („Krejčí z Holic (asi 1756–1812)“, „Služka, která zachránila jméno“).
- Každá kapitola 1–3 krátké odstavce: kde žil, čím se živil, svatba, děti, něco lidského (zápis, svědek, nehoda, stěhování).
- Konkrétně: data, místa, čísla domů, citace ze zápisu v uvozovkách. Odkazy na osoby `[Jméno](/osoba/<slug>/)`
  (slugy ve `web/src/data/site.json`).
- Názvy obcí: archiv a OpenStreetMap píší třeba „Veliš“, rodina a dnešní úřední podoba „Velíš“. Zeptej se, jakou podobu
  rodina používá, a drž ji v celém textu.
- Poctivě: co nevíme, napiš jako otázku nebo domněnku („nejspíš“, „podle rodiny“). Nic nevymýšlej kvůli plynulosti.
- Na konci kapitola o dnešku: jen jména a vztahy žijících, bez podrobností.
- Ostatní rody dostanou svůj prostor na stránkách rodů (popis v `LINES`, `HYPOTEZY`) a v zajímavostech.

## Jak se žilo (témata napříč jednou generací)
Doby říkají, co se dělo v období. **Jak se žilo** vypráví, jak se žila jedna stránka života (práce a mzdy, nemoc,
škola, cesty) za jedné generace, na lidech z rodokmenu. Jedno téma = jedna stránka, tvarem jako rodový příběh.

**Kdy nabídnout:** až je kostra hotová a je kontext (časová osa, noviny, kroniky) a když dva rody mají doložené lidi
ve stejné generaci. Nevnucuj, nabídni jednou.

**Volba tématu** (bez sítě, z dat, která už máš): pro každé téma a období spočítej fakta s pramenem v časové ose,
`kontext.json`, poznámkách osob a zajímavostech. Vezmi téma, které má aspoň dvě fakta ve třech až čtyřech obdobích;
tenká témata (často peníze, hudba) nech být. Zeptej se uživatele, které ho láká.

**Tvar, který se osvědčil:**
- **Jedna generace, 30–60 let kolem zlomu** (válka, krize, nový zákon, dráha). Staletí na jedné stránce zabijí
  pointy a stránka vypadá jako databáze.
- **Jmenovaní příbuzní, ideálně dva rody z různých krajů** (hutě a pole, město a vesnice). Jejich osudy nesou text,
  dějiny jsou kulisa. Stránka graduje k pointě, která dopadne (srovnání, odhalení „to jsou naše babičky“).
- Tři až pět kapitol po 300–400 slovech, nadpis je chvíle s roky („Každý pytel do knihy (1914–1918)“). Kapitolu
  „Na co se ještě ptáme“ sem nedávej, nejistotu napiš jednou větou v textu.
- Přechod do druhého kraje začni odstavcem s tučným úvodem (`**V Chrudimi** zemřel…`); web z něj udělá stejný úvod
  kapitálkami jako na začátku kapitoly.
- Platí pravidla hlasu níže. Koncept nejdřív do chatu ke schválení.

**Ceny přes mzdu, ne přes inflaci.** Přepočet na dnešní koruny čtenáři nic neřekne a sedí jen napůl. Srovnej cenu se
mzdou člověka z příběhu nebo z jeho kraje a co nejbližšího roku: „pytel mouky se pod rukou prodával za padesát dní
otcovy mzdy“. Výpočet zapiš do souboru faktů (vstupy, mezikroky), zaokrouhli dolů a v textu řekni, čí mzda to je.

**Výzkum a soubor faktů.** Než píšeš, založ `pracovni/jak_se_zilo/<téma>_fakta.md`: tabulka faktů s ID podle zdroje
(M matriky a data projektu, každý kraj zvlášť, R zákony, V výpočty), u každého citát z originálu, pramen a jestli je
ověřený na obrázku stránky (OCR plete čísla a jména, pomocník taky). Každá věta konceptu má ID v hranatých závorkách;
do `data/` jdou věty bez nich. Na konci souboru sekce „Co v příběhu není a proč“ (nenalezeno, nečitelné, nelze citovat
kvůli licenci). Noviny: `kramerius.py`, `anno.py`, kroniky a regionální knihy; pomocníci podle `pomocnici.md`, síť jen
přes `tools/slusne.py`.

**Obrázky a odkazy.**
- Výstřižek z novin (volné dílo, výřez z IIIF v plném rozlišení, pár řádků k věci) ulož do `web/public/osa/` a vlož
  do kapitoly samostatným řádkem `![Národní listy, 3. prosince 1915: ceny mouky.](/osa/noviny_1915_mouka.jpg "Kramerius
  Národní knihovny, volné dílo")`. Popisek = noviny, datum a o čem výstřižek je, v uvozovkách zdroj a licence. Jen
  soubory webu, žádné odkazy na cizí obrázky.
- Obrázek do záhlaví a na kartu: `obrazek:` = klíč z `doby.json` (tam je i autor a licence).
- Film nebo zvuk jen odkazem v textu na přehrávač instituce (ČT edu, NFA); web vlastní přehrávač nemá.

**Soubor a web.** `data/jak_se_zilo_<slug>.md`, slug je adresa stránky (`mouka-na-listky`):
```markdown
---
title: Mouka na lístky
lead: Kdo a kde, o čem téma je, kam vede (jedna až dvě věty).
karta: Kratší věta na kartu v Příbězích.
roky: 1912–1925
rody: 13, 12
obrazek: klic_z_doby_json
---

## Pytel za čtyři dny (1912–1914)
… [Josef Kučera](/osoba/josef-kucera-1866/) …

![Popisek výstřižku.](/osa/soubor.jpg "zdroj, licence")

**V Chrudimi** pracoval …

## Prameny
- …
```
Web ukáže kartu na `/pribehy/jak-se-zilo/` a stránku `/pribehy/jak-se-zilo/<slug>/`: rody jako štítky v záhlaví,
lidé z odkazů jako štítky u kapitol, Kam dál na rodové příběhy obou rodů. Segment „Jak se žilo“ v Příbězích se objeví
s prvním souborem; téma bez souboru na webu není, takže nevznikají prázdné karty. Stránky osob a dob na témata
neodkazují. Ukázka: `--ukazka` obsahuje téma „Mouka na lístky“.

## Hlas a pravidla psaní (příběhy, zajímavosti, texty webu)
Naučeno na velkém projektu po několika revizích; první verze byly „cítit Claudem“.
- **Hlas uživatele, ne výzkumný deník.** Příběh vypráví uživatel („já“, „můj pradědeček“), střídmě a vřele. Žádné
  vyznávání citů a dojemné tečky na konci odstavců; ptej se, jak moc citově chce psát. „Nevíme“ osmnáctkrát za sebou
  nepiš: nejistota patří do poznámky nebo do „Co hledáme“, v textu stačí jednou a krátce.
- **Každý fakt jednou.** Co říká karta časové osy, neopakuje úvod obce; co je v příběhu jednoho rodu, nevysvětluj znovu
  u druhého.
- **Nejistota tak, jak je v datech.** Roky a data piš, jak jsou uložená („asi 1845“, „mezi 1881 a 1907“, „(?)“), nikdy
  z nich nedělej falešné rozpětí („1838–1907“). Na webu je nejisté slovo podtržené tečkami s vysvětlením.
- **Označení odpovídá dokladu.** „Doloženo matrikou“ jen tam, kde matrika opravdu je; údaj od rodiny označ jako od rodiny.
- **Generace kontroluj proti číslům předků** (prapradědeček × praprapradědeček se snadno spletou) a jedno jméno piš
  všude stejně (Rozálie × Rosalie).
- **Čeština podle pádů.** Šablona, která vloží jméno v 1. pádě do věty („zápis o smrti Josef Novák“), čtenáře urazí.
  Přeformuluj tak, aby jméno stálo v 1. pádě, nebo jméno skloňuj.
- **Typografie:** bez dlouhých pomlček (větná pomlčka → čárka nebo tečka, krátká pomlčka jen v rozsazích 1850–1910),
  nezlomitelná mezera po jednopísmenných předložkách, v datech a po „čp.“, české uvozovky. „čp.“ vysvětli jednou.
- **Angličtina jen jako záloha**, když rodina čte česky: koncepty označené „koncept“, revizi nevyžaduj.
- **Válečné údaje** s pochybným datem („nezvěstný od“ dříve než vyhlášení války) piš i na webu jako „uveden jako
  nezvěstný, datum nejisté“.
- Hotový text před ukázáním projdi jednou s ohledem na typické znaky textu z AI (přehnané obraty, trojice, prázdná
  shrnutí) a po větší úpravě nech uživatele přečíst celý.
