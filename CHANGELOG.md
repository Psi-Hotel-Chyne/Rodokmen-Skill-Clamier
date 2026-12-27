# Co je nového

Změny ve skillu rodokmen, nejnovější verze nahoře. Každá verze má na GitHubu i
[vydání (Releases)](https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/releases) – kdo chce dostávat upozornění,
dá v repozitáři **Watch → Custom → Releases**.

Projekt založený starší verzí Claude sám nabídne aktualizovat (pozná to podle souboru `VERZE`).

## 2.0.10 – 27. 12. 2026

Nový záznam v Doplnit, bezpečnější čtení dat a soukromí v exportu do GEDCOM. Formát dat se nemění. Aktualizuj projekt a web
znovu sestav a nahraj.

**Doplnit a bezpečnost** – převzato z [Po předcích 1.13.0 a 1.13.1](https://github.com/lunashirley/rodokmen-matrika/releases).
**Díky: Luna Shirley.**
- Příbuzný může poslat i celý záznam: co to je (narození, svatba, úmrtí, člověk, který chybí), koho se týká, kdy, kde, kdo
  další a odkud to ví. Vede na něj i „Přidat záznam“ na stránce osoby v „Jak to víme“. Funguje i na vlastním serveru.
- Claude každý příspěvek ukáže a do rodokmenu ho zapíše, až když řeknete ano. Nový záznam bere jako stopu a hledá k němu
  zápis v matrice.
- Nástroje čtou `osoby.py` jen jako data. Kdyby se do něj s cizím textem dostal kód, odmítnou ho s číslem řádku a nespustí.
- Web udělá odkaz jen z adresy webu nebo e-mailu, ne z adresy, která by v prohlížeči něco spustila.
- „Čeká na zpracování“ už neukazuje nic, co odesílatel napsal, jen stránku osoby nebo obce.
- Příspěvek ke dvěma obcím stejného jména se přiřadí té, ze které člověk formulář otevřel. Poškozená zpráva nezastaví
  stažení ostatních.

**Soukromí v GEDCOM**
- Poznámka, která říká, kdo údaj poskytl („údaj poskytl Ivo Nový“), nebo jmenuje někoho, kdo může žít, se nevyveze. Platí
  pro sňatek, narození, úmrtí, ostatní fakta, poznámku osoby, boční příbuzné, souhrn zápisu i popis fotky.
- Jméno člověka, který může žít, se nevyveze ani v příčině úmrtí, místě, názvu a popisu zdroje, jménu archivu, odkazu,
  přepisu a překladu, ani ve jménu souboru s obrázkem. Kontrola pozná i slovenské pády.
- Dobová jména v zápisech starších než 100 let zůstávají. Vynechají se jen dnešní dodatky: kdo zápis četl, přepsal nebo
  k němu něco řekl.
- Poznámky u sňatku lidí, kteří žili v posledních 100 letech, se nevyvezou, stejně jako dosud poznámky u osob.

## 2.0.9 – 27. 12. 2026

Oprava brzdy. Formát dat se nemění. Aktualizuj projekt.

- Brzda: když se hodiny počítače posunou dopředu, stopka archivu neskončí dřív. Drží ji i doba od spuštění počítače.
  Po restartu platí čas konce stopky jako dosud.

## 2.0.8 – 27. 12. 2026

Rychlejší kniha a opravy brzdy. Vzhled ani formát dat se nemění. Aktualizuj projekt.

- Kniha: obrázky se převádějí čtyři naráz a hotový převod se použije i pro další variantu a další sestavení
  (`kniha/vystup/.obrazky/`, složku jde kdykoli smazat). Ukázková kniha ve dvou variantách se sestaví asi třikrát rychleji.
- Testy: `tests/run_all.py` vypíše, který test právě běží.

**Brzda a hlídač sítě** – převzato z [Po předcích 1.13.1](https://github.com/lunashirley/rodokmen-matrika/releases/tag/v1.13.1).
**Díky: Luna Shirley.**
- Poslední kontrola stopky před odesláním stav jen přečte. Dřív čekala na zámek a zpožděné snímky pak pod zátěží odešly
  naráz (naměřeno 13 za sekundu, v pořádku je 10 až 11).
- Krátce špatně nastavené hodiny počítače už nesmažou stopku archivu. Zkrátí se jen při posunu o víc než den.
- `curl -L` jde na weby, které brzda nehlídá (třeba GitHub). U archivů zůstává zakázané.
- `python3 <<EOF` ve skriptu spuštěném přes brzdu jde přes brzdu. Hlídač pozná i `iex("…")`.
- Knihovnu, kterou brzda neuhlídá, skript uvidí jako nenainstalovanou a může použít jinou.

## 2.0.7 – 27. 12. 2026

Oprava soukromí v exportu do GEDCOM. Formát dat se nemění. Aktualizuj projekt.

**Opravy**
- GEDCOM: předek, u kterého ani v linii k výchozí osobě není žádný rok, se do 4. generace předků (čísla 16 až 31) vyveze jen jako
  „Žijící osoba“ a jeho sourozenci bez data se vynechají. Dřív to platilo jen do prarodičů. Celý se vyveze, když jeho stáří
  doloží sňatek (i zapsaný jen u partnera) nebo datum zápisu; „po 1905“ ani rok v názvu souboru nestačí.
- GEDCOM: rodič nejstaršího známého potomka se počítá jako o 15 let starší, ne o 20. Matka, která měla dítě v patnácti,
  tak zůstane skrytá, dokud může žít.
- GEDCOM: zápis, ve kterém je i člověk, který může žít (i příbuzný ze `SIDE`), jde ven jen jako „Zápis“ se svazkem, snímkem
  a datem. Dřív jméno zůstalo v názvu zápisu, v odkazu, a u příbuzného i v textu a na obrázku.
- GEDCOM: u sňatku bez data se neznámý partner nevypíše, dokud nic nedokládá, že už nežije.
- Rozdílový export: osoba, která ve stromu nemá jméno, ho už nedostane z projektu, když může žít. Přehled `_zmeny.md` je
  označený jako soukromý.

## 2.0.6 – 27. 12. 2026

Opravy z nezávislé revize. Formát dat se nemění. Aktualizuj projekt a web sestav a nasaď znovu.

**Opravy**
- Soukromí: liší-li se rok narození v `y` a ve faktu, platí pozdější. Počítá se i datum v závorce (`* Brno (1966)`,
  `(křest 1966)`), poznámka jako „zápis opraven 1966“ ne. „Bratr Karel, žijící v Praze“ ani „Žijící potomci v USA“ už za
  žijícího neoznačí předka.
- GEDCOM: v poznámce o sňatku zůstane jméno partnera, jen když s partnerem ve stromu sedí křestní jméno i příjmení.
- Aktualizace projektu ze starší verze, kterou něco přeruší, se příště dokončí jako převod a starý soubor uloží do zálohy.
  Nečitelný soubor v projektu ji zastaví dřív, než se cokoli změní.
- Brzda: vrácené hodiny počítače neprodlouží stopku a část adresy za `#` nerozhoduje o tom, jestli jde o obrázek.
- Hlídač sítě posoudí včas i dlouhý příkaz a nezastaví příkaz, který `python` má jen v textu nebo v komentáři.

## 2.0.5 – 27. 12. 2026

Sloučení skillu Po předcích (dřív Rodokmen Matrika) 1.8.1 až 1.12.5 od Luny Shirley. Formát dat se nemění. Aktualizuj
projekt a web sestav a nasaď znovu.

**Předci ze Slovenska**
- Návod `reference/slovensko.md`: matriky, sčítání 1930 a 1869, uherské soupisy, kdo má nárok na výpis, maďarský slovníček,
  jména, hroby, vojáci a vystěhovalci. Slovensky mluvícímu Claude odpovídá slovensky.
- Hroby hledá i `pohrebiska.py` (pohrebiska.sk, pohrebiskasr.sk).

**Rodinný web**
- Slovenská verze `/sk/`. Zapneš ji v `data/web.json` (`"jazyky": ["cs", "sk", "en"]`), jinak je web česky a anglicky. Slovensky
  je i tmavý vzhled, druhý strom a schránka Doplnit na vlastním serveru.
- Nová přihlašovací stránka, znak a ikony. Otevřené otázky mohou mít text psaný pro rodinu.
- **Bezpečnost:** staré adresy (`/rod/…`, `/rodina/…`) se přesměrují až po přihlášení. Dřív z nich i cizí člověk poznal jméno
  předka. Na Cloudflare brána pustí z jedné sítě asi 10 odpovědí na rodinnou otázku za minutu.

**Nové nástroje**
- `obnova.py` srovná a vyčistí starou fotku bez generativní AI, originál zůstane.
- `ke_cteni.py` připraví stránku s tím, co má uživatel v archivu otevřít a opsat sám.
- `naslepo.py` a návod `kontroly.md`: zápisy přečte ještě jednou někdo, kdo nezná odpověď.

**Opravy a změny**
- GEDCOM: povoláním je jen známé řemeslo, i s rokem. Co seznam nezná, zůstane jako poznámka. Kdo nemá úmrtí a narodil se před
  víc než 110 lety, jde ven jako zemřelý (dřív stačilo 100 let). Jméno partnera v závorce neskončí v místě sňatku.
- Aktualizace projektu smaže stránky ve `web/src/pages/`, které šablona už nemá a projekt je neupravil, a vypíše je.
- Aktualizace, kterou něco přeruší, už nenechá soubor prázdný: v projektu zůstane celá stará, nebo celá nová verze. Odkaz
  (junction, symlink) na složku mimo projekt ji zastaví dřív, než se cokoli přesune nebo smaže.
- Aktualizace zachová vlastní hooky vedle hlídače sítě a nastavení, kterému nerozumí, nechá být a ohlásí ho.
- Soukromí: kdo má datum narození jen ve faktech nebo rozmezí přes hranici 100 let, je chráněný na webu, v knize i v GEDCOM. Export
  větve neuvede jméno partnera, který může žít. Žijícího staršího 110 let už `--zijici` neoznačí za zemřelého.
- Brzda přečte stopku znovu až po navázání spojení, těsně před odesláním, a u dotazů tam ohlídá i pauzu. Když soubor s jejím
  stavem nejde přečíst, dotazy stojí, dokud ho neodložíš příkazem `slusne.py odblokuj`. Dřív se tím stopka ztratila.
- `slusne.py curl` odmítne `-L`, `--stderr` a `-w @soubor` a nečte `.curlrc`. Přesměrování mohlo vést na web, který skripty
  zakazuje, a bez hlášek curlu by brzda nepoznala odmítnutí.
- Hlídač sítě pozná i program s celou cestou a skript s mezerou v názvu. Název příkazu v textu už nezamítne.
- Brzda nepustí skripty ke snímkům hárků na Slovakianě ani ke kartám hrobů na virtualnycintorin.sk. Zakazuje to robots.txt.

Komu za co patří dík, je v [přehledu změn původního repozitáře](https://github.com/lunashirley/rodokmen-matrika/blob/main/CHANGELOG.md).

## 2.0.4 – 24. 12. 2026

Opravy webu a knihy. Data zůstávají, jak jsou. Aktualizuj projekt a web sestav znovu.

**Opravy webu**
- Klepnutí myší na slovo v přepisu někdy neudělalo nic: když předchozí slovo mělo na snímku víc míst než nové.

**Opravy knihy**
- Řemeslo se pozná i z údaje s domem a rokem („kovář v Holicích čp. 8 (1822)“). Bydliště, původ a příbuzenství už kniha
  za řemeslo nepovažuje.
- Najde se i řemeslo zapsané až za stavem nebo původem („vdovec, kovář v Holicích“). Úmrtí, pohřeb ani vojenská služba
  řemeslo nejsou.
- Mapy ukazují jen obce v Česku, na Slovensku a těsně za hranicemi. Jedna obec dál v cizině dřív roztáhla mapu na stovky
  kilometrů. Máš-li takovou mapu, smaž v `kniha/podklady/` soubory `relief.jpg`, `relief.json` a `osm.json` a nech je
  stáhnout znovu.
- Řeky a města na mapě se zase stáhnou. Overpass odmítal jméno, kterým se nástroj představoval.
- Domovskou obec rodu neurčuje člověk, který ještě žije, a najde se i pod kratším jménem.
- Věta o příbuzném stojí v portrétu rodu až na konci, takže „Jeho otec“ patří vždy předkovi.
- Správný 2. pád jmen jako Salvatore.

**Kontrola**
- Když se opraví přepis zápisu, který má na snímku označená slova, `kontrola.py` ho vypíše, i když v něm ta slova zůstala.
  Platí pro místa uložená od této verze.

## 2.0.3 – 24. 12. 2026

Sloučení Matriky 1.6.0 až 1.8.0 (Luna Shirley) a šetrnější chování k archivům. Formát dat se nemění. Aktualizuj projekt
a web sestav znovu.

**Šetrněji k archivům**
- **Skripty už nejdou na SOA Litoměřice, Národní archiv a Matriculu.** Podle autorky Matriky to tyto weby nástrojům
  zakazují. Litoměřice a Národní archiv čte Claude v prohlížeči, Matriculu otevíráte vy a zápis mu pošlete. Nástroje
  `soal_zoomify.py`, `policie_prihlasky.py`, `matricula_dl.sh` a `matricula_batch.sh` jsou pryč, v projektu je můžete smazat.
- **Nejdřív se zeptá.** Než Claude otevře knihy archivu, který nástroje odmítá, řekne, co archiv dnes píše, a vyberete si,
  kdo bude číst.
- **Po odmítnutí čeká déle.** Dodrží pauzu, o kterou archiv sám požádá, a po druhém odmítnutí ten den končí.
- Geneteka dostane nejvýš jeden dotaz za 2 minuty. Porta fontium a Slovakiana čekají 10 s i mezi stránkou a snímkem.
- **Brzda hlídá víc cest.** `slusne.py` nově pohlídá i Python ve skriptu pro bash a odmítne `wget`, `curl -K`,
  `curl` v `os.system` a knihovny, které neuhlídá (`httpx`, `aiohttp`, `pycurl`).

**Nové na webu**
- Rukopis hned v seznamu zápisů a v záhlaví člověka.
- Hledání snese překlep v příjmení („dvrak“ najde Dvořáka) a dlouhou skupinu výsledků ukáže celou.
- Úvodní stránka řekne, co přibylo od poslední návštěvy. U lidí, které ještě někdo pamatuje, se web zeptá na vzpomínku.
- Reliéf vyplní celou mapu míst. Řekněte Claudovi, ať ho vytvoří znovu, stačí jednou.

**Nové nástroje**
- `slabiny.py` vypíše nedoložené vazby podle toho, kolik předků na nich visí, a chybějící narození, sňatky a úmrtí s roky,
  kde hledat.
- `okoli.py` najde kmotry a svědky, kteří se v zápisech vracejí nebo mají příjmení rodiny, a domy ve víc zápisech.

**Nové v knize**
- Druhé PDF pro tiskárnu se spadávkou 3 mm, fotky rodičů a prarodičů, vějíř přes celou stranu a výpis, co knize chybí.

**Opravy**
- Tlačítko Zpět zavře otevřenou fotku, zápis nebo obec. Kolečko myši a tah prstem na mapě posouvají stránku.
- Kontrola: předkovi, který je ve stromu dvakrát, stačí jedna pevná cesta k výchozí osobě.
- Mapa: obec kmotra v závorce a jeho bydliště se osobě nepočítá.
- GEDCOM: pohřeb s celou adresou nezapíše místo úmrtí a u sňatku zůstane text před středníkem i za ním.
- Kniha: na Windows se dělí slova, z rejstříku nemizí čísla předků. U předka, který se ženil dvakrát, uvede svatbu
  s vaší prababičkou, ne tu první. Nová fotka na obálce se opravdu vymění. V knize pro jednoho rodiče nezmizí předek,
  který je ve stromu dvakrát, a mapa neukáže obce žijících.
- Aktualizace projektu nechá vaše vlastní hooky, i když jsou ve stejné skupině jako hlídač sítě.
- GEDCOM ven: „* (pokř.) 26. 9. 1850“ je křest s datem, „z Lhoty“ ani „poddaný“ není povolání, víra má vlastní pole, nejisté úmrtí „1760?“ zůstane přibližné
  a předek bez známého úmrtí se na MyHeritage neukáže jako žijící (#266, #324).
- GEDCOM dovnitř: české datum z Family Tree Builderu („Odhadovaný: 23. úno, 1907“), znaky jako `&aacute;` a e-mail
  v poznámce, který se dál nevypisuje (#25, #143).
- `ftb_export.py` upozorní na změny, které Family Tree Builder ještě neuložil, a výchozí osobu najde i bez roku narození
  (#142, #325).
- Kdo má známý jen rok svatby, má na webu a ve vějíři „× 1755“, ne „1755“ jako rok narození (#264).
- Kontrola: odkaz SAME na další odkaz je chyba, zástupné osoby nehlásí u mapy a datum poznámky s číslem deníku nebere jako
  nedávnou událost. Snímku od archivu bez adresy stačí `"bez_odkazu": true` (#25, #210, #264, #267).
- `verze.py` se ptá GitHubu po 6 hodinách, s `--znovu` hned, a bez odpovědi netvrdí, že je vše aktuální (#211, #312).
- `slusne.py` snese volby Pythonu před skriptem, `overit.py` ohlásí nepovedený výřez (#25, #37, #264).

**Návody**
- `jine_nastroje.md`: co je jinak v Codexu a Antigravity a jak v nich ověřit hlídač sítě.

## 2.0.2 – 23. 12. 2026

Měření modelů na rodokmenu, bezpečnostní aktualizace balíků a opravy chyb, které přinesly verze 2.0.0 a 2.0.1. Formát dat se nemění.

**Pozor:** web teď potřebuje Node.js 22.23.4 nebo novější (dřív 22.12), protože ho vyžaduje nové Astro.

**Nové**
- [docs/modely.md](docs/modely.md): jak si modely Claude, Codex a Gemini vedly ve čtení kurentu, hledání knih a úpravách
  nástrojů. Je i anglicky.

**Opravy**
- Astro 7.5.2 a novější `css-select`, `css-what` a `domutils`. `npm audit` teď nehlásí žádnou známou chybu.
- Kontrola: sňatek „× asi 1849, Marie Malá“ bez obce nehlásí jako neznámé místo, „× 1849, Řetová, Anna Malá“ ano.
- Kontrola: slabší článek najde i u předka na dvou místech stromu; nejisté povolání v poznámce ho neschová.
- Kontrola pohlaví přeskočí jen osobu, u které křestní jméno neznáme, ne tu s poznámkou o druhém jménu.
- GEDCOM: „† V 101 letech“ není květen roku 101 a místo „Svatá Helena“ zůstane celé i u partnerky Anny (Heleny).
- Roky: „* ? – † 1750“ má na webu rok úmrtí, „* ? 1750“ je nejisté narození a „1750 – kolem 1810“ má ve vějíři značku odhadu.
- Mapa: obec poddaného a obec za větou o křtu („…, později žil v Hořicích“) se osobě zase počítá.
- `mista.py` dá přednost Slovensku, jen když tam leží víc než polovina míst projektu.

## 2.0.1 – 23. 12. 2026

Opravy kontroly dat a hledání míst podle připomínek k původnímu skillu. Formát dat se nemění.

**Opravy**
- `kontrola.py` vypíše doložené předky, jejichž cesta k výchozí osobě vede přes osobu jen pravděpodobnou (#281).
- `kontrola.py --vse` ukáže celý výčet faktů bez čárky, ne jen prvních pět (#305).
- Sňatek jen s datem a jménem („× květen 1789 Marie Malá“) už kontrola nehlásí jako chybu (#308).
- Kontrola upozorní na deník vedený po nadpisech místo tabulky; jeho záznamy nástroje nevidí (#308).
- Kontrola neodhaduje pohlaví z příjmení, když křestní jméno není známé.
- `mista.py` hledá novou obec na Slovensku, když tam leží většina míst projektu (#294).

## 2.0.0 – 23. 12. 2026

První vydání verze Clamier. Spojuje Matriku 1.5.2 (Luna Shirley) s původním skillem 0.13.1 (Jindřich Šaršon) a přidává
vlastní server, tmavý vzhled a druhý strom. Formát dat se nemění.

**Nové**
- Obě verze v jednom: web, kniha a pravidla bádání z Matriky a k tomu všechno, co do původního skillu přibylo ve verzích
  0.13.0 a 0.13.1 (zayt.org, sčítání lidu, holocaust.cz, Arolsen, Mauthausen, cintoriny.sk, Encyklopedie dějin města Brna,
  společná paměť o farách a knihách, Codex).
- Doplnit a odkaz pro rodinu fungují i na vlastním serveru s Node.js (`"hosting": "node"`). Příspěvky zůstanou na něm, účet
  na Cloudflare není potřeba. Založení serveru popisuje `web/RUNBOOK.md`.
- Tmavý vzhled: tlačítko v hlavičce a patičce, výchozí vzhled určí `rezim` ve `web.json` (`svetly`, `tmavy`, `system`).
- Druhý strom: `DRUHY_STROM` v `data/osoby.py` přidá na web vějíř předků manžela, manželky nebo druhého rodiče nevlastního
  sourozence. `PARTNERI` proto smí mít rodiče, stav a zápisy.

**Opravy**
- Stavba webu nespadne na zápisu ze sčítání, z rejstříku ani z jiného pramene (druhy S, I a J).
- Hlavička webu se vejde i na šířku 768 px.
- Před přihlášením už nejde zobrazit stránka 404, která má v hlavičce jména žijících příbuzných (i na Cloudflare).
- Kdo podle dat může žít, nesmí do `PARTNERI`: kontrola to hlásí jako chybu a export se zastaví.
- Kontrola pozná u žijících dva otce nebo dvě matky a osobu 1 bere podle jejího `sex`.
- Plakát vějíře a PDF knihy vzniknou i na Windows, kde Claude běží jako správce: prohlížeč tam skončí dřív, než soubor
  dopíše, a nástroj na něj teď počká.
- Přehledy a vějíř neukazují jako rok narození rok, kdy člověk jen žil nebo zemřel („* ? – po 1750“), a odhad („~1730“,
  „nejspíš 1760“, „před 1740“) nevypadá jako přesný rok (podle návrhu #315 původního skillu).
- Na mapě se osobě nepočítá obec kmotra, svědka, oddávajícího ani panství (#315).
- GEDCOM: měsíc římskou číslicí („XI 1834“) je datum, ne místo; pohřeb za čárkou není místo úmrtí; doplněk za středníkem
  se u sňatku neztratí a partner se pozná i podle jména v závorce (#278, #286, #308).
- `npm` v projektu nevypisuje nabídku nové verze sebe sama.

**Dobré vědět**
- Kdo přechází z původního skillu nebo z Matriky, ať starý skill vypne: všechny tři se jmenují `rodokmen`.
- Přechod z původního skillu vymění web za nový. Projekt si předtím zálohujte.
- Vlastní server je vyzkoušený s ukázkou na Debianu 13 za nginx. Nahrání přes ssh a delší provoz ne.

*Níže je historie původního skillu. Historie Matriky je v
[jejím repozitáři](https://github.com/lunashirley/rodokmen-matrika/blob/main/CHANGELOG.md).*

## 0.13.1 – 22. 12. 2026

Skill jde nově používat i v Codexu, zatím zkušebně. V Claude Code se nic nemění.

**Nové**
- Codex: nainstalujete ho stejnou větou jako v Claude Code („Nainstaluj mi plugin rodokmen z …“) a aktualizujete větou
  „Aktualizuj plugin rodokmen“.
- Codex standardně blokuje internet, takže by nešlo stahovat z archivů. Při zakládání projektu se vás proto zeptá,
  jestli ho smí pro složku rodokmenu povolit (#42, díky xsigik).
- Kontrola verze pozná i skill nainstalovaný v Codexu a poradí, jak ho aktualizovat.

**Dobré vědět**
- Hlídač sítě funguje jen v Claude Code. V Codexu brzdí stahování samotné nástroje.

## 0.13.0 – 22. 12. 2026

Nové archivy a databáze a společná paměť o farách a knihách. Formát dat se nemění. Nové nástroje se do projektu
dostanou při aktualizaci (Claude ji nabídne sám).

**Velké díky: Borda** za přípravu celého vydání – výběr příspěvků, jejich úpravy a testy (#302).

**Nové**
- Claude si pamatuje, do které fary která ves v které době patřila a za které roky jsou její knihy online. Ke knihám si
  píše, kde je rejstřík a na kterém snímku začíná který rok, takže příště otevře rovnou správné místo. Využijí to všechny
  vaše rodokmeny, proto je to mimo projekt, ve složce `.rodokmen_sdilene` ve vašem uživatelském účtu (#293, díky ondrajanak).
- Židovské matriky, kontrolní matriky a familiantské knihy na zayt.org (#291, díky filiptoth94).
- Sčítání lidu 1857–1921: návod, kde a jak ho v jednotlivých archivech najít. Západní Čechy (Porta fontium) jdou i bez
  prohlížeče. Ukázkový projekt má nově i zápis ze sčítání 1921 (#255, díky xkraust).
- Slovensko: sčítání 1930 na Slovakianě v prohlížeči (#199) a hroby na cintoriny.sk (#117, díky jozefizso).
- Oběti 2. světové války: databáze obětí holocaust.cz (#123), Arolsen Archives (#124) a zemřelí v Mauthausenu (#122).
  Holocaust.cz a Arolsen chtějí souhlas s podmínkami – Claude vám je ukáže, zeptá se a bez vašeho „ano“ nic nestáhne
  (díky srameko).
- Encyklopedie dějin města Brna: adresy, povolání a hroby (#121, díky srameko).

**Návody**
- Než Claude otevře první snímek, zjistí, do které fary ves v hledaném roce patřila.
- Co z holocaust.cz a Arolsenu smí na rodinný web: přepis s citací a odkazem ano, kopie karty z Arolsenu ne.

## 0.12.5 – 21. 12. 2026

Návody, dokumentace a drobnosti od přispěvatelů. Nic se nemění ve formátu dat ani šablony webu, projekty se aktualizují jako obvykle.

**Nové**
- Jednodušší instalace a aktualizace: stačí o ně požádat Clauda („Nainstaluj mi plugin rodokmen z…“), nebo použít
  jeden příkaz v terminálu (díky Borda).
- Doporučené modely: hlavní Claude Opus 5.6 (staré písmo čte výrazně lépe než Opus 5.5), pro pomocníky Sonnet 5.6.
- Přehled všeho, co jde nastavit (velikost a složka mezipaměti snímků, složka brzdy, cesta k `curl`), je
  v `docs/nastaveni.md` (díky AdamFiser).
- Návod ke sporným čtením: nejdřív je znovu projde silnější model ze snímků na disku, uživateli jde jen zbytek
  (díky ondrejcitek-star); u příjmení se vždy ověřuje první písmeno (ſſ × P, Sl- × K, díky svamberk).
- Nové prameny v návodech: písemnosti vrchnosti, zemské desky a databáze vodních mlýnů (díky mandmi92); FamilySearch
  ve vestavěném prohlížeči a sčítání lidu (díky zdenekhejl); SOA Třeboň čti v přiblížení a při varování
  archivu „Příliš mnoho požadavků“ přestaň (díky elhombreforestal).
- Kontrola dat počítá řádky deníku s ID jako `BA-1` a upozorní na opakovaná ID; návody k předání výzkumu a GEDCOM
  (díky vlapacek). eBadatelna hlásí, že čeká na další pokus (díky vlapacek).

**Opravy**
- Knihy úmrtí jdou do archivu po 75 letech od posledního zápisu, ne po 30 (§ 23 zákona 301/2000 Sb.); 30 let platí jen
  pro vydání jednotlivého zápisu na úřadě. Opraveno v návodech, v README i ve výpisu
  `ged_import.py` (díky jirihajek).
- README správně uvádí, že pražské matriky (AHMP) a ZA Opava jdou jen přes Claude in Chrome.
- Brzda zná limity krajských Krameriů (kramerius.cbvk.cz, kramerius.svkpk.cz); nový projekt ignoruje složky
  `.playwright-mcp/` a `dokumenty/originaly/` (díky jirihajek a vlapacek).
- Překlep ve větě o dotazech na uživatele (díky chrabros).

## 0.12.4 – 21. 12. 2026

Souhrn oprav, které do skillu přinesli přispěvatelé. Změny ve vytváření webu a v kontrole dat se projeví po aktualizaci
projektu (Claude ji nabídne sám).

**Velké díky: Borda** za přípravu celého vydání – výběr příspěvků, jejich opravy a testy (#302).

**Nové**
- Kontrola dat (`kontrola.py`) upozorní na prohozené rodiče (jméno ženy na čísle otce a naopak), osobu zapsanou
  dvakrát a předka, který by byl svým vlastním předkem. Strom a vějíř na webu jdou do 14. generace; vějíř se zvětší
  jen tomu, kdo tak vzdálené předky má (díky ochaloup).
- Mapa na webu ukazuje jen obce, kde osoba sama žila; kontrola vypíše všechny předky, kterým se obec určit nepodařilo
  (díky tomas-novak). Kdo chce na mapě i fary křtů a sňatků, nastaví ve `web.json` `"mapa_fary": true` (díky svamberk).
- Export webu je rychlý: po přidání jednoho rámečku se překreslí jen ten snímek, ne stovky velkých skenů (díky kukulich).
- Tabulky generací na stránce Předci mají stejné sloupce, i na mobilu (díky tomaskuthan).
- Hledání v Krameriu zřetelně označí neveřejná díla; jen veřejná ukáže s `--verejna` (díky dominikvoda, jirihajek a svamberk).
- Trvalé odkazy na snímky AHMP v novém tvaru a převod starých odkazů nástrojem `ahmp_odkaz.py` (díky ondrajanak).

**Opravy**
- Odkaz na snímek ARON otevře správný snímek, ne první (#18, díky dplachetka a ondrajanak); `aron_img.py odkazy --opravit`
  opraví starší odkazy v projektu.
- Snímky na čtení a přepis se stahují v plném rozlišení (#119, díky AdamFiser); když nejde stáhnout celý sken, záloha
  po dlaždicích zůstává poloviční, aby archiv nedostal 4× víc požadavků.
- Roky „* asi 1700“ na webu už nevypadají jako přesný rok a „* asi 1633 – † 1716“ neztratí úmrtí (#297, díky mosladil).
- Úmrtí „před 1740“ se na webu a ve vějíři ukáže celé, dřív z něj zbyl jen otazník (díky tomas-novak).
- Když archiv zastaví stahování, neodejdou už ani dotazy, které zrovna čekaly ve frontě (díky tomas-novak a svamberk).
- Kontrola hledá citlivé údaje i v hypotézách a deníku, které jdou také na web (díky tomas-novak).
- Export GEDCOM nespadne na stromě, kde je stejný předek zapsaný pod dvěma čísly a druhé číslo nemá řádek
  (díky pavelzbornik).
- Zamčená verze Vite 8.3.8 proti kritické zranitelnosti (díky MichalTichy).
- „Co hledáme“ ukáže štítek stavu i s datem v závorce („Otevřené (12. 11. 2026): …“) a nově také hypotézy.

**Návody**
- Těžké písmo může Claude dát přečíst i pomocníkovi na nejsilnějším modelu; jména a čísla ověřuje zvlášť (částečně #119).

## 0.12.3 – 9. 12. 2026

**Nové**
- Gruntovní (pozemkové) knihy a urbáře SOA Plzeň a okresních archivů kraje (Klatovy, Domažlice, Tachov…) na Porta
  fontium stahuje Claude nástrojem `portafontium.py` v plném rozlišení, stejně jako matriky – stačí adresa knihy
  z prohlížeče. Nečte je tak ze zmenšeného snímku okna, kde se písmo slévá.

**Návody**
- Husté písmo gruntovních knih 18. století (hnědý inkoust na šedém papíře) čte Claude z úzkých pruhů po 3–4 řádcích
  v šedé se zvýšeným kontrastem; na zkušebním zápisu z Kolince (1779) to zvedlo přečtený text z poloviny na dvě
  třetiny (částečně #119).

## 0.12.2 – 9. 12. 2026

**Návody**
- Když se zápis nedaří přečíst (hodně „[…]“, nečtená jména a obce), Claude nejdřív zjistí příčinu – rozlišení
  snímku, kontrast, písmo, chybějící kontext – a zkusí ji odstranit: čte po výřezech, snímek okna prohlížeče
  dělá až po přiblížení, vybledlé písmo s kontrastem. Když to ani tak nejde, napíše, co přečetl, proč zbytek ne
  a co pomůže (plné rozlišení, obec, hledané jméno) – platí i pro jediný obrázek poslaný k přečtení (částečně #119).

## 0.12.1 – 2. 12. 2026

Opravná verze **exportu do GEDCOM** (MyHeritage, Gramps) a jednotný zápis faktů. Do místa události se dostávalo
jméno partnera (např. „Týniště Dorota, Česko“), do příčiny úmrtí věk nebo poznámka („58 let“) a osoba bez
jakéhokoli roku se vyvážela celým jménem, i když mohla žít. Kdo už rodokmen importoval, ať si v cílovém stromu
zkontroluje **místa sňatků, příčiny úmrtí a nejbližší příbuzné bez roků** – nový export je tam sám neopraví.

**Nové**
- Jednotný tvar faktů `značka datum místo, doplněk` – doplněk vždy za čárkou: u sňatku partner
  (`× 1919 Ústí nad Orlicí, Josefa Pokorná`), u úmrtí příčina výslovně s „příčina:“ (`† 1850 Holice, příčina: cholera`).
  Stejný zápis se ukazuje na webu. Ukázkový projekt je v novém tvaru.
- `kontrola.py` vypíše starší zápisy bez čárky s navrženou opravou a sňatky s místem, které není v `mista.json`;
  Claude je opraví v datech, u nejasných se zeptá. Příčinu úmrtí z posledních ~100 let hlásí jako citlivou (na web
  jen se souhlasem).
- Export nehádá: sňatek, u kterého nejde poznat, kde končí obec, vyváží bez místa (text v poznámce); příčinu úmrtí
  vyplní jen u „příčina: …“, ostatní doplňky jsou poznámky. Obojí na konci vypíše, aby je Claude v datech opravil.

**Opravy**
- Export GEDCOM:
  - Jméno partnera se z místa odebere i tehdy, když je ve faktu jen křestní jméno nebo jiný tvar („Dorota“ ~ „Dorothea“,
    „Novák“ ~ „Nováková“); sňatek se pak i správně přiřadí rodině – dřív zůstal jen poznámkou u osoby.
  - Osoba bez jakéhokoli roku: rok narození se odhadne podle potomků; výchozí osoba, rodiče a prarodiče bez roků
    jsou chránění, stejně jako „† ?“ u člověka narozeného nedávno. U nedávno zemřelých se nevyváží ani poznámka
    v závorce u úmrtí (mohla v ní být příčina).
  - Data: měsíce slovy (`14. února 1890`), nejisté čtení (`21. (?) 11. 1837`, `1720?`, `1913(?)`), rozmezí `1890–1895`,
    `před 1785;`; věk za datem (`† 1972, 84 let`) se k datu nepřilepí; neexistující den (`31. 9.`) zůstane jako text
    a export ho vypíše.
  - Číslo domu i ve tvaru `č. 23` a `čp. 5/57` jde do adresy; `Praha-Podskalí` je místo „Podskalí, Praha“; víceslovné
    obce („Horní Branná“, „Nový Hradec Králové“) už nenechávají zbytky názvu v poznámkách.
- Import stromu (`ged_import.py`) zapisuje do faktů jen obec (okres a stát doplní `mista.json`) a partnera za čárkou;
  okres a stát ze starších importů export pozná a nedá je do poznámky ani do příčiny úmrtí (částečně #143).

**Návody**
- `data.md` a šablona `osoby.py`: tvar faktů s čárkou a „příčina:“. Před exportem do GEDCOM spustit kontrolu, opravit
  tvar faktů a projít výpisy exportu (sňatky bez místa, úmrtí bez „příčina:“).

## 0.12.0 – 30. 11. 2026

Hlavní změny: **web s přihlášením i na běžném hostingu s Apache** (FTP, NAS) a **šetrnější práce s archivy
v prohlížeči** – delší pauzy, opatrný limit MZA a žádné obcházení blokace.

**Nové**
- Web na vlastním hostingu s Apache (webhosting přes FTP/SFTP, NAS Synology Web Station): `npm run pripravit-apache`
  sestaví web i s přihlašovací bránou `.htaccess` (rodinná otázka jako na Cloudflare). Když hosting `.htaccess`
  nepodporuje, vrátí chybu, ne otevřený web; `npm run overit -- --url …` po nahrání ověří, že brána funguje.
  Dřív byl web nahraný přes FTP otevřený komukoli.
- Hlídač sítě (volitelný) nově zamítne i čtení webu archivu přes WebFetch – šlo mimo brzdu. Jiné weby (Wikipedie,
  mapy) pustí.

**Opravy**
- Windows: brzda pozná odpověď 429 i u příkazu `curl` s vlastním `-w` (dřív archiv nezastavila) a `npm run overit`
  nepadá s chybou Node (#254, díky Tomáši Krausovi).

**Návody**
- Prohlížeč: mezi stránkami archivu aspoň 10 s, výslovným krokem čekání (v Claude in Chrome i v Playwrightu), stránky
  s náhledy jen výjimečně, žádní pomocníci v prohlížeči.
- MZA: počítat jen s 10–15 snímky denně (limit je na IP adresu), 15 s mezi snímky; po blokaci aspoň den pauza
  a nikdy jiná síť, VPN ani mobilní data – to platí obecně pro všechny archivy.
- SOA Třeboň: nové podmínky použití a postup, jak s nimi pracovat; FamilySearch jako jiná cesta ke knihám Třeboně;
  fara malé obce v „Historické údaje“; oprava souřadnic přiblížení v Claude in Chrome (#258).

## 0.11.1 – 25. 11. 2026

Opravná verze: drobné opravy nástrojů a nový pomocník pro skok na folio v knize.

**Nové**
- `folio.py` – ze 2–3 dvojic snímek=folio, které už v knize znáš, odhadne snímek pro hledané folio nebo stranu
  (`--pagina`); zvládne i knihy, kde se posun mezi foliem a snímkem mění oddíl od oddílu (knihy po vsích, vlepené listy).

**Opravy**
- `vyrez.py` odmítne vstup, který je zároveň jeho výstupem (`zdroje/<klíč>.jpg`) – dřív ho přepsal výřezem a další
  oprava ořezávala už oříznutý obrázek.
- `mista.py` při chybě geokodéru (HTTP 5xx, 629, výpadek sítě) jednou počká a zkusí to znovu; když to nepomůže, uloží
  místa dohledaná do té doby a skončí jednou srozumitelnou větou místo výpisu chyby. Malou osadu, kterou OpenStreetMap
  nenajde, přidá `mista.py pridej "Název" --souradnice 49.6512,15.2031`.

**Návody**
- Upřesňující úpravy v `portaly.md` a `matriky.md`.

## 0.11.0 – 24. 11. 2026

Hlavní změny: **export rodokmenu do GEDCOM** (i do vlastního stromu na MyHeritage) a nový postup pro **ZA Opava
a AHMP Praha**, které nástroje ani Playwright nepouštějí – čtení v Claude in Chrome, celý snímek z mezipaměti
prohlížeče.

**Nové**
- Export do GEDCOM 5.5.1 (`tools/ged_export.py`) – osoby, zápisy s citacemi a výřezy, svazky, místa i dokumenty;
  ZIP s obrázky, nebo rozbalená složka pro Family Tree Builder (cesta do MyHeritage i s obrázky). Žijící a nedávno
  zemřelí jsou jen „Žijící / Chráněná osoba“, pokud uživatel výslovně nechce jinak. Claude export nabídne sám,
  když zmíníte MyHeritage, Ancestry, Geni nebo test DNA (#246, #33; díky Tomáši Krausovi).
- Sloučení s vlastním stromem na MyHeritage: osoby si pamatují ID z importovaného stromu a `ged_export.py --rozdil`
  vyveze jen nové předky a místa napojení, s přehledem ke kontrole před importem do Family Tree Builderu (#247).
- `cache.py z-chromu` složí celý snímek ZA Opava nebo AHMP z dlaždic, které si prohlížeč snímků sám načetl do
  mezipaměti Chromu – archiv nedostane žádný dotaz navíc.

**Opravy**
- Brzda už nezastaví Českou digitální knihovnu (`api.ceskadigitalniknihovna.cz`) kvůli 403 u neveřejného díla.
- `ahmp_scan.py` a `ahmp_search.sh` po sobě mažou dočasné složky – v `/tmp` jich dřív zůstávaly tisíce (#220).
- `napady.py` už nebere datum zdroje v závorce za datum události („dožil se 131 let“).
- Hlídač sítě pozná i `python3.11` a podobné.
- `policie_prihlasky.py` najde i karty s příponou `.JPG`.

**Návody**
- **ZA Opava:** jen v Claude in Chrome (Playwright od listopadu ochrana proti robotům nepustí). Čtení ze snímku
  obrazovky přiblíženého zápisu, celý snímek volitelně z mezipaměti prohlížeče. Tlačítko „Uložit obrázek“
  v badatelně nefunguje (chyba na straně archivu).
- **AHMP Praha:** starý katalog katalog.ahmp.cz archiv 30. 11. 2026 ukončuje – do té doby fungují nástroje, pak nový
  Archivní katalog digi.ahmp.cz jen v Claude in Chrome (stejný postup jako ZA Opava).

## 0.10.2 – 16. 11. 2026

Opravná verze: bezpečnější založení a aktualizace projektu, správný požadavek na Node a pravidla, aby chybné „není
tam“ od pomocníka neschovalo předka.

**Opravy**
- Založení a aktualizace projektu už nemůžou zapsat mimo projekt, když je `.claude/` nebo `.skill_verze` symbolický
  odkaz jinam (#193). Komentář v hlídači sítě, který skener Hermes Agent mylně bral jako nebezpečný kód, je
  přeformulovaný.
- Web potřebuje Node 22.12 nebo novější (Astro 7) – návod chtěl jen Node 20 a s ním web nešel sestavit. `npm run data`
  teď starší Node hned srozumitelně ohlásí.
- `kontrola.py` upozorní na hypotézu (`HYPOTEZY`) zapsanou jinak než `dict(…)` – export webu na ní padal.
- Brzda už nezastaví celý Kramerius na hodiny kvůli HTTP 403 u neveřejného díla (OCR, stránky, obrázky) – to není
  blokace, dílo jen není volně dostupné.

**Návody**
- Záporný výsledek pomocníka („prošel jsem snímky 20–60, není tam“) Claude přijme jen s dokladem – první a poslední
  jméno a data z každého snímku, čtené ve zvětšení – a v deníku rozliší úsek prošlý s dokladem a jen orientačně.
  Chybné „není“ dřív mohlo předka schovat natrvalo.

## 0.10.1 – 13. 11. 2026

Hlavní změna: **ZA Opava a SOA Praha omezily automatizovaný přístup.** ZA Opava od listopadu nepouští nástroje ani
k obrázkům a na úvodní stránce upozorňuje na limity provozu. SOA Praha oznámila „automatizovaná bezpečnostní opatření
a limity“ v eBadatelně. Obě badatelny dál fungují v prohlížeči tempem člověka – ověřil jsem to 13. 11. – a návody
podle toho upravil. U Opavy je nově doporučený prohlížeč Playwright, protože jen v něm jde uložit celý snímek.

**Nové**
- ZA Opava: celý snímek přes Playwright. Prohlížeč snímků stránku sám přiblíží a projde, úryvek z dlaždic, které
  přitom načetl, složí celý snímek – archiv nedostane žádný dotaz navíc a snímek se dál čte z disku. Uloží se do
  sdílené mezipaměti, takže se stejný snímek podruhé neotvírá (#191).
- `zapis.py --prepsat` nahradí položku celou, i když náhrada některá pole nemá.

**Opravy**
- ZA Opava: `soal_zoomify.py` pro Opavu skončí srozumitelnou hláškou s náhradním postupem a brzda skripty na archiv
  zastaví – dřív končil výpisem chyby na HTTP 404 a návod ho pořád doporučoval (#191). Pro SOA Litoměřice nástroj
  funguje dál.
- Lokální web: `npm run nahled` už nehlásí „Another astro preview server is already running“, když běží náhled, který
  pustil Claude (#186).
- `zapis.py` už tiše nepřepíše existující položku kratší verzí – když by se ztratila pole (třeba podrobný seznam obcí
  svazku), nic nezmění a vypíše je.
- `kontrola.py` nově upozorní na překlad uložený pod jiným klíčem než `cs` (na webu se nezobrazil), na rodinný
  dokument bez výřezu (na webu chyběl) a na chybně zapsanou položku `ISSUES`, na které spadl export webu.
- `napady.py` nebere „† před 6/1919“ jako úmrtí v roce 1919 – už nevymýšlí španělskou chřipku ani dlouhověkost.
- `ramecek.py` bez výřezu nespadne a nic nezapíše; `anno_snap.py` srozumitelně ohlásí, že dotaz v čísle novin nemá shodu.
- Kontrola nové verze najde skill nainstalovaný k účtu v aplikaci Claude desktop i z kopie v projektu.

**Návody**
- SOA Praha: co dělat, když eBadatelna omezí i prohlížeč – skončit a čtení předat uživateli (#190).
- ZA Opava: denní limit asi 50 snímků (po prvním odmítnutí ten den skončit), „Server Exception“ hned po CAPTCHA
  limit není, žádné `fetch` na stránce. Matriky ZA Opava a pozemkové knihy Opavy a Olomouce jsou i na FamilySearch
  v plném rozlišení – jak svazky spárovat a proč nikdy nepočítat s odhadnutým posunem snímků.

## 0.10.0 – 10. 11. 2026

Hlavní novinka: **přepracované návody.** SKILL.md, který Claude čte v každém sezení, je o třetinu kratší – podrobnosti
k instalaci a importu stromu jsou v samostatných návodech, které čte, až je potřebuje. Anglickou metodickou příručku
nahradila česká `metodika.md`: spojování záznamů, ztotožnění osob, co dělat, když se hledání zasekne, a prameny
na Slovensku, v Rakousku, Polsku, Německu a Maďarsku. Pravidla, na kterých stojí kvalita, zůstala beze změny.

**Nové**
- Dva rodokmeny na jednom účtu Cloudflare: název webu jde nastavit v `web.json` (`cloudflare.web`, výchozí zůstává
  „rodokmen“). Nasazení nově nepřepíše web jiného projektu – když na účtu web stejného jména už je, zastaví se a poradí.
- Úvodní stránka webu na mobilu ukazuje jen vějíř (dřív vějíř i rodokmen pod sebou).
- Vějíř: přibližování kolečkem je úměrné posunu, takže na touchpadu notebooku už neskáče (#165).
- `zapis.py odkaz` přidá k osobě v `osoby.py` odkaz na zápis bez rizika rozbitých uvozovek.
- Staré mapy z archivu ČÚZK: návod na ostrý výřez vsi z indikační skici ve vysokém rozlišení.

**Opravy**
- Windows: zápis dat přes vstup (`zapis.py … -`) už tiše nerozbíjí češtinu; nasazení na Cloudflare funguje i ze složky
  s mezerou v cestě a kontrola soukromí webu na Netlify konečně proběhne. Prosím o zpětnou vazbu, na Windows jsem to
  zkoušel jen nepřímo.
- Brzda proti zablokování archivem chytí i adresu bez `https://`, víc adres nebo rozsah `[1-200]` v jednom `curl`
  a vlastní výpis stavového kódu – dřív tudy mohly odejít dávky dotazů a odmítnutí archivu nezastavilo další.
- ZA Opava: snímky se stahují pomaleji a při odmítnutí se nástroj zastaví místo opakování – po několika snímcích
  rychle za sebou archiv blokoval.
- Hlídač sítě nezamítá nevinné příkazy (text v uvozovkách v commitu nebo poznámce, `grep` vedle Pythonu).
- Export webu nespadne na zástupné osobě bez jména, na opakovaném předkovi odkazujícím na neznámou osobu, na dokumentu
  bez popisu ani na číselné odpovědi na přihlašovací otázku; dva rody stejného jména se na webu objeví oba.
- Import rodinného stromu (GEDCOM) zvládne soubory v UTF-16 a sdílené poznámky a nezasekne se na chybě ve stromu.
- `mista.py pridej` s novým dotazem obec znovu vyhledá – oprava stejnojmenné obce na mapě (#167).
- Matricula: prošlý odkaz už neuloží chybovou stránku jako snímek.
- Soubory dat s neviditelnou značkou BOM z Windows (Poznámkový blok, PowerShell) už nástroje neshodí.
- Nástroje na `--help` a bez argumentů vypíšou nápovědu místo pádu (#157).

**Návody**
- Matriční úřad: zápis starší 100 / 75 / 30 let vydá komukoli i ze svazku, který je ještě na úřadě; mladší jen rodina
  (§ 25b zákona o matrikách). Na Slovensku platí jiná pravidla (#150).
- Pozemkové knihy jsou online i u SOA Třeboň a ZA Opava; doplněný slovníček latinských a německých výrazů.
- Starší projekt se zapnutým hlídačem sítě se o nové verzi dozví i tehdy, když hlídač kontrolu zamítne.

Děkuji všem za podrobné poznámky z praxe a za hotové návrhy oprav.

## 0.9.2 – 7. 11. 2026

**Opravy**
- Kontrola nové verze z 0.9.1 u některých lidí neproběhla: hlídač sítě ji zablokoval (teď pustí skript, který se ptá
  jen GitHubu) a kopie nástroje v projektu nenašla nainstalovaný skill (teď ho najde, a když ne, netvrdí „aktuální“).
  U ručně nakopírovaného skillu radí stáhnout novou verzi z GitHubu místo příkazů pro plugin (#136).
- Windows: hlídač sítě se po aktualizaci projektu nemusel spustit – v nastavení byl jen příkaz `python`, který
  v prostředí Claude Code může vést na nefunkční zástupce z Microsoft Store. Teď je tam vždy plná cesta k Pythonu.
- `npm install` ve `web/` už nehlásí závažnou zranitelnost (knihovna `undici`, používá ji jen sestavení webu).

**Návody**
- MZA Brno: snímky přes Playwright, ne vestavěný prohlížeč Claude desktop (dostává 403 i po pauze). Bílý snímek
  s chybou 403 je blokace, ne pomalé načítání – Claude přestane a řekne to (#147).

Děkuji všem za rychlá hlášení e-mailem i na GitHubu.

## 0.9.1 – 6. 11. 2026

**Nové**
- Kontrola nové verze i proti GitHubu: Claude na začátku konverzace zjistí, jestli nevyšla novější verze, než je
  nainstalovaná (nejvýš jednou denně), a poradí, jak skill aktualizovat. Dřív to poznal, jen když se kopie skillu
  aktualizovala sama, a to se u některých instalací děje se zpožděním hodin až dnů (#98).

**Opravy**
- Aktualizace projektu odmítne starší kopii skillu, než ze které projekt vznikl – projekt se tak nevrátí ke staré verzi.

## 0.9.0 – 6. 11. 2026

Hlavní novinka: **rodinný web se nově zveřejňuje na Cloudflare.** Nasazování i přenos jsou zdarma bez limitu,
takže web jde aktualizovat kdykoli (bezplatný Netlify vystačí jen na zhruba 20 nasazení měsíčně).

**Nové**
- **Zveřejnění na Cloudflare (výchozí).** Uživatel si jen založí účet a v prohlížeči klikne na „Allow“, zbytek
  udělá Claude: navrhne adresu podle rodu (`https://rodokmen.novakovi.workers.dev`), předem ověří, že je volná,
  a web nasadí příkazem `npm run nasadit-cloudflare`. Rodinná otázka chrání stránky i fotky, kontrola po nasazení
  počká, až se nová adresa rozšíří, a ověří, že web bez přihlášení ukáže otázku (#50, #67).
- Kdo má web na Netlify, nic měnit nemusí – `npm run nasadit` funguje dál. Claude teď ale po zveřejnění nenasazuje
  po každém kole, jen na pokyn nebo jednou na konci sezení, a hlášku „Forbidden“ vysvětlí jako vyčerpané kredity (#54).

**Opravy**
- Vlastní server (Docker, CapRover): nginx kvůli přihlašovací otázce vůbec nenastartoval (chyba 502), u otevřeného
  webu padal na dvojí `default`. Image je nově `nginx:stable-alpine` (#56, #61).
- Odpověď na přihlašovací otázku jen z azbuky nebo symbolů: nasazení teď řekne proč, místo „není odpověď“.
- Hlavička `SKILL.md` je platný YAML – hlásil ji jako chybnou GitHub i GitHub Copilot (#131).
- Indikační skici stabilního katastru: v budově je červeně číslo popisné a černě číslo stavební parcely, ne
  naopak (#132).

**Návody**
- Vlastní server: úklid starého image po přestavbě, příprava webu bez Node.js, přihlášení jen přes https,
  za reverse proxy subdoména místo podadresáře.

Děkuji všem, kdo poslali poznámky a opravy – hlavně za zkušenosti s Cloudflare a Dockerem.

## 0.8.2 – 5. 11. 2026

**Opravy**
- SOA Plzeň (Porta fontium): nástroje se ptají nejvýš jednou za 10 sekund, jak archiv žádá ve svém robots.txt.
  Stahování je pomalejší, hlavně mapa knihy (#129).

## 0.8.1 – 5. 11. 2026

V dnešním vydání jsem se zaměřil na nejčastěji hlášené problémy a vylepšení.

**Nové**
- Porta fontium: `portafontium.py obec "<obec>"` vypíše všechny knihy obce seskupené podle fary a seřazené podle let.
  Je z toho vidět i přechod obce mezi farami a stejnojmenné obce jiných far.
- FamilySearch: snímek z přihlášeného prohlížeče (Playwright) jde uložit do mezipaměti a do projektu v plném
  rozlišení (`cache.py uloz`) a dál normálně vyříznout. Nový postup pro **Slovensko**: najít faru v katalogu,
  zjistit, do kdy jsou knihy natočené (často jen do 1895), a jak pracovat s neúplným indexem.
- Vybledlé snímky: `vyrez.py` a `overit.py` mají přepínač `--kontrast`. Bledá stránka se už nemá prohlásit za prázdnou.
- Vojáci 1. světové války: `anno.py --ztraty` hledá jen v rakouských seznamech ztrát (pluk, domovská obec, ročník,
  raněn/zajat/padl).
- Netlify: po `npm run nasadit` se web sám otevře bez přihlášení a pozná, jestli ho místo rodinné otázky chrání
  přihlášení k Netlify (ochrana týmu u nových webů). Vypíše, jak ji vypnout. Ručně `npm run overit`.

**Opravy**
- Brzda se zastaví i tehdy, když archiv přijme spojení, ale neodpovídá (noční výpadky). Dřív každé volání čekalo
  přes dvě minuty.
- `anno.py`: filtr podle listu (`ANNO_TITLE`) vracel vždy 0 výsledků.

**Návody**
- ZA Opava: detail svazku neotvírat přímou adresou (ukáže jiný svazek), raději trvalým odkazem `permalink?xid`.
  Vestavěný prohlížeč aplikace Claude archiv odmítne, okno aspoň 1400×900, CAPTCHA řeší uživatel.
- SOA Litoměřice: hledání přes pole Místo, vyzkoušený úryvek pro adresy snímků, jak poznat blokaci.
- MZA: sčítací operáty 1857–1921 (jen v prohlížeči). Nástroj na stahování snímků z MZA nebude, archiv to zakázal.
- Claude in Chrome: výstup JavaScriptu s adresou rozšíření zablokuje – jak to obejít.
- Svazky „dosud uložené na matričním úřadě“, knihy řazené po vsích (neúplný popis, samostatné knihy vsí, pasti
  rejstříků) a posun mezi číslem v rejstříku a snímkem.
- Mapy stabilního katastru: jak se dostat k indikační skice a jak ji číst.
- Výpadky archivů: co dělat, když archiv večer nebo v noci neodpovídá.

Děkuji všem, kdo poslali zkušenosti e-mailem.

## 0.8.0 – 4. 11. 2026

Bezpečná aktualizace projektu (vlastní úpravy zůstanou), rychlé stahování z ARONu a přesnější kontrola dat.

**Nové**
- Aktualizace projektu už nepřepisuje vlastní úpravy webu a nástrojů. Projekt si pamatuje šablonu, ze které vznikl,
  a při aktualizaci každý soubor buď přepíše (neupravený), nechá (šablona se nezměnila), nebo sloučí obě změny.
  Kde to nejde, nechá soubor beze změny a Claude s vámi projde, co je nového a co je vaše úprava. Projekt ze starší
  verze se při první aktualizaci přepíše jako dřív, ale původní soubory (nově i `tools/`) zůstanou v záloze
  v `pracovni/` (#79, PR #88).
- ARON: snímek se stahuje celý jedním požadavkem (jako tlačítko „stáhnout“) místo desítek dlaždic. Stránka, která
  trvala minuty, je tu za sekundu, v plném rozlišení přesně původní sken. Zmenšení a výřez se dělají z disku a další
  výřezy téže stránky už archiv nezatěžují.
- `kontrola.py` hlásí sňatek, který nejmenuje partnera z rodokmenu (druhý sňatek vdovce u první ženy), a číslo domu,
  které žádný citovaný zápis nedokládá (#80, PR #86). U předků bez obce na mapě ukáže slova, která vypadají jako obec
  (#81).

**Opravy**
- `mista.py` hledá jen sídla – už nenajde bar nebo kadeřnictví stejného jména – a varuje, když je nové místo přes
  50 km od ostatních (stejnojmenná obec jinde) (#81, PR #85).
- Mezipaměť obrázků ukládá jen celé obrázky: přerušené stažení se neuloží a zkrácený snímek se stáhne znovu.
- Aktualizace projektu neslučuje `package-lock.json`, vezme nový.

**Návody**
- SOA Třeboň: nástroj `trebon.py` je na žádost archivu odstraněn (licence DigiArchivu nepovoluje stahování
  snímků skripty, #91). Matriky se čtou v prohlížeči jako dosud.

Aktualizaci projektu napsal pavelzbornik (PR #88), stejně jako opravu `mista.py` (PR #85) a nové kontroly
(PR #86). Děkuji i všem, kdo poslali zkušenosti e-mailem.

## 0.7.0 – 3. 11. 2026

Sdílená mezipaměť obrázků: každý snímek se z archivu stáhne jen jednou. A kontrola, která nenechá prázdné rody a mapu.

**Nové**
- Mezipaměť obrázků pro všechny projekty na počítači (`~/.cache/rodokmen_snimky`, nejvýš 5 GB, staré se mažou
  samy). Snímek nebo dlaždici, kterou už nějaký nástroj stáhl, vezme příště z disku bez dotazu na archiv. Porta
  fontium dělá výřezy a náhledy z uloženého snímku. Kolik se ušetřilo, ukáže `cache.py stav` (#71, PR #60).
- eBadatelna (SOA Praha): snímek načtený v prohlížeči se uloží do mezipaměti a dál se čte z disku. Při návratu
  ke snímku (rejstřík, opakované čtení) už archiv nedostane žádný dotaz. `cache.py uloz … --nahled x.jpg` uloží
  snímek a rovnou udělá náhled 1600 px.
- `kontrola.py` hlásí známé pradědečky a prababičky (8–15) bez rodu v `LINES` a doložené předky, jejichž obec
  chybí na mapě. Upozornění, že je čas napsat příběh rodu, přijde i bez vyplněných rodů.

**Opravy**
- Hlídač sítě už nezamítá heredoc, který jen obsahuje text „import http.client“ v řetězci.
- `aron_img.py` si vytvoří výstupní složku sám.

**Návody**
- MZA: listovat v otevřené stránce (návrat je z mezipaměti prohlížeče), stránku neobnovovat. SOA Třeboň stahuje
  při každém zobrazení snímku všechno znovu – přečíst všechny potřebné zápisy najednou.
- Fáze 2: rod do `LINES` hned, jak je znám pradědeček nebo prababička, a každou novou obec do mapy.
- `matriky.md`: náboženství dětí ze smíšených manželství, jiné křestní jméno než v dospělosti, jméno opravené
  v zápisu, ale původní v rejstříku.

Mezipaměť navrhl MarekLu (#71) a první verzi napsal AdamFiser (PR #60). Děkuji i všem, kdo poslali zkušenosti
e-mailem.

## 0.6.4 – 3. 11. 2026

SOA Praha jen přes prohlížeč, orientace v knihách řazených po vsích, opravy nástrojů.

**Nové**
- SOA Praha (eBadatelna) od 2. 11. nástroj rodokmen zakazuje (robots.txt, HTTP 403). Skill proto čte středočeské
  matriky a archiválie jen v prohlížeči eBadatelny: výřez zápisu vykreslí ze snímku, který prohlížeč už načetl,
  a uloží snímek obrazovky. `ebadatelna.py` je zatím vypnutý (kromě odkazů) a brzda skripty na soapraha.cz
  zastaví (#72).
- Nástroj `mapa_knihy.py` pro knihy řazené po vsích: horní pruhy každého N-tého snímku pod sebou (stavba knihy
  na jednom obrázku) nebo sloupec se jmény z několika snímků vedle sebe. ARON, Porta fontium, AHMP, nebo
  z uložených snímků obrazovky (#12).
- Brzda: `slusne.py zastav <web>` – když archiv odmítne prohlížeč, stopka platí i pro skripty a pomocníky.

**Opravy**
- Policejní přihlášky: když portál přiškrtí přístup, umí vrátit kartu úplně jiné osoby. Nástroj teď ověří,
  že karta patří k hledání, jinak skončí chybou a nic neuloží. Brzda pro digi.nacr.cz 1 dotaz za 4 s.
- Vějíř: předek, který je v rodokmenu dvakrát, má na obou místech celou větev předků (#31). Velký plakát
  na pomalejším počítači už nehlásí falešnou chybu.
- Import GEDCOM z MyHeritage: český znak rozdělený na konci řádku se už nerozbije.
- `aron_img.py`: méně souběžných stahování (na macOS padal překlad adres), srozumitelné hlášky u svazku bez
  snímků, neexistujícího svazku a výpadku certifikátu ARONu; bez argumentů vypíše nápovědu (stejně
  `kramerius.py`).
- `kontrola.py`: žádné falešné poplachy u „nejsou dluhy“ a u data dovětku.
- `overit.py` si vytvoří výstupní složku sám.

**Návody**
- Čtení v prohlížeči: tempo 5–10 s mezi stránkami, jeden prohlížeč na archiv, při 403/429/503 hned skončit;
  když nejde ani prohlížeč, pošle snímky obrazovky uživatel.
- `matriky.md`: knihy řazené po vsích – nejdřív popis knihy a rejstřík, mapa knihy, montáž sloupců, pasti.
- MZA: doména actapublica.eu archivu nepatří.

Blokaci eBadatelny nahlásil george190321 (#72), chybu vějíře michalspondr (#31). Děkuji i všem, kdo poslali
zkušenosti e-mailem.

## 0.6.3 – 3. 11. 2026

Opravy po hlášeních z praxe.

**Opravy**
- Brzda: `slusne.py curl` se bez `-A` představí stejně jako nástroje. Porta fontium výchozí „curl“ odmítá (403)
  a brzda to brala jako zablokování archivu.
- SOA Litoměřice změnil koncem října cesty k obrázkům – `soal_zoomify.py` je potřeba dávat celou adresu
  obrázku (návod upraven).

**Návody**
- Příprava (Fáze 0): na macOS ověřit https – Python z python.org po instalaci nemá certifikáty.
- Prohlížeč pro Clauda: jak nainstalovat doplněk Playwright (README a příprava).
- Archivní mapy ČÚZK na nové adrese ags.cuzk.gov.cz/archiv.

Děkuji všem, kdo poslali hlášení e-mailem.

## 0.6.2 – 2. 11. 2026

SOA Třeboň jen přes prohlížeč.

**Nové**
- SOA Třeboň od 2. 11. odmítá stahovací nástroje (`trebon.py` dostává HTTP 403). Skill proto čte jihočeské
  matriky jen v prohlížeči archivu: přiblíží zápis a uloží snímek obrazovky, výřez pak jako u jiných archivů.
  `trebon.py` je zatím vypnutý a brzda skripty na digi.ceskearchivy.cz zastaví.

**Návody**
- `portaly.md`: SOA Třeboň a MZA Brno – vyzkoušené úryvky pro přiblížení zápisu v prohlížeči archivu,
  u Třeboně i trvalý odkaz přímo na zápis.

Kdo pracoval s `trebon.py`: Claude teď místo něj otevře prohlížeč (Playwright). Bez prohlížeče pošlete
snímky obrazovky sami. Děkuji všem, kdo na blokaci upozornili e-mailem.

## 0.6.1 – 2. 11. 2026

MZA Brno jen přes prohlížeč, opravy brzdy a hlídače na Windows.

**Nové**
- MZA Brno (Acta Publica) od 2. 11. blokuje stahovací skripty. Skill proto čte snímky jen v jejich prohlížeči:
  přiblíží zápis a uloží snímek obrazovky (Playwright), výřez pak jako u jiných archivů. Bez prohlížeče pošle
  snímky obrazovky uživatel sám. Skriptem jde jen hledání knih, ostatní adresy MZA brzda zastaví (#64).
- Brzda: když archiv odmítne podruhé za 24 hodin, stopka trvá 2 hodiny, potřetí 8 hodin (#53).
- Brzda hlídá i `curl`, `python` a `bash` spuštěné z Pythonu (#53).

**Opravy**
- Windows: hlídač sítě bez Git for Windows zamítal každý příkaz. Nově se spouští bez shellu, takže funguje
  v Git Bashi i v PowerShellu, i v projektu sdíleném přes OneDrive.
- Windows: brzda nepoznala u `curl` odmítnutí archivu (429/503) a po zablokování poslala další dotaz;
  `slusne.py bash` spuštěný z PowerShellu nebrzdil `curl` uvnitř skriptu (#53).
- Windows se Smart App Control: když `curl` z Gitu nejde spustit, brzda použije systémový `curl.exe`.
- Hlášky brzdy a hlídače na Windows bez rozsypané češtiny.
- Hlídač pozná i `import json, urllib.request`, `python -c "…"`, `bash -c "curl …"` a nástroj Monitor.

**Návody**
- `portaly.md`: MZA – postup v prohlížeči a tipy, jak listovat méně (části matriky, rejstříky, strana → snímek).
- `portaly.md`: židovské matriky Národního archivu ve VadeMeCum místo badatelna.eu (#54).
- README: jak aktualizovat skill (#58).

Kdo má na Windows zapnutý hlídač a Claude mu zamítá každý příkaz: nechte Claude aktualizovat projekt
(nabídne to sám), nebo hlídač vypněte příkazem `novy_projekt.py <projekt> --bez-hlidace`.

Opravy pro Windows a testy připravil svamberk (#53), blokaci MZA nahlásil HonzinaThor (#64).
Děkuji i všem, kdo e-mailem poslali zkušenosti z Windows a nápady k MZA.

## 0.6.0 – 2. 11. 2026

Brzda proti zablokování archivem.

**Nové**
- Brzda `tools/slusne.py`: společný limit dotazů pro každý archiv a všechny procesy na počítači
  (stránky 1 za 2 s, obrázky 10 za s). Když archiv dá najevo, že ho zatěžujeme, stahování se na 30 minut
  zastaví. Nástroje ji mají samy, vlastní skripty a `curl` se spouštějí přes ni (#45).
- Volitelný hlídač sítě (`novy_projekt.py --hlidac`): zamítne příkazy, které by šly na archiv mimo brzdu.
- Projekt má v `.claude/settings.json` zakázané přímé `curl` a `wget`.

**Opravy**
- Úvodní stránka webu s prázdným úvodem už nevypíše „0“.
- `kontrola.py`: žádné falešné poplachy u obce Petrovice nebo kontaktu „Petrovi“, zápisy z hypotéz
  se počítají jako citované, chybějící přihlašovací otázku hlídá až nasazení.
- Legenda vějíře neusekne popis rodu na „čp.“, „roz.“ a podobně.
- `novy_projekt.py --help` už nezaloží složku „--help“.

**Návody**
- SKILL.md: „Šetrně k archivům“ – síť jen přes brzdu, i u pomocníků, na jeden archiv nejvýš jeden pomocník.

Brzdu navrhl MarekLu (#45). Děkuji i všem, kdo poslali vlastní vyzkoušená řešení a zkušenosti s blokacemi.

## 0.5.0 – 24. 10. 2026

Zpětná vazba uživatelů (přes čtyřicet podnětů od šesti lidí).

**Nové**
- `zapis.py` – změní jednu položku dat a formát souboru nechá beze změny.
- `kontrola.py`: schválené citlivé zmínky (`citlive_schvaleno` ve `web.json`) a hranice 100 let.
- `mista.py` zkusí i sousední země.

**Opravy**
- Bezpečnost: otevřené přesměrování po přihlášení na webu.
- Konce řádků LF ve všech zápisech nástrojů.
- `soal_zoomify` bez `montage` (padal na ImageMagick 7.1.2), 4 vlákna, úklid dočasné složky.
- ImageMagick 6 (`convert`) mimo Windows.
- `vyrez` a `overit` odmítnou souřadnice v pixelech.
- `aron_search` při chybě opakuje dotaz.
- Mapa na webu přes celou šířku.

**Návody**
- ZA Opava (přepsáno), MZA Acta Publica, Geneteka API, rejstříky v Matricule.
- Druhopisy, roční výtahy, obce mezi farami, nejisté datum, chybějící nejmladší svazky.
- Přihlášení k Netlify v agentovi, oběti 2. světové války.

## 0.4.7 – 22. 10. 2026

**Opravy**
- Roky „– před 1888“ / „po 1921“ ve vějíři i na webu.
- `policie_prihlasky.py`: karta i pro pořadí nad 20.
- Konce řádků LF (`.gitattributes`, `novy_projekt` převede `.sh`).

**Návody**
- Příbuzenství doslova, datum sňatku ve křtu, špatný měsíc v oddacím zápisu, posun snímek–strana, Windows.

## 0.4.6 – 22. 10. 2026

**Opravy**
- UTF-8 výstup ve všech nástrojích (#11).
- Certifikát Porta fontium.
- `ged_import` čte Brother's Keeper (ANSI, česká data).
- `trebon`: hláška pro neznámá místa.

**Návody**
- winget, kontrola Pythonu, rejstřík místo chybějící matriky, pomocníci, Geneteka.

## 0.4.5 – 22. 10. 2026

**Opravy**
- `trebon.py`: místo bez diakritiky a mezer.
- `soal_zoomify` stahuje jen ze serverů archivů.
- `ramecek` ověří ImageMagick před zápisem.
- `.claude/launch.json` pro náhled webu v Claude desktop.

**Návody**
- Netlify Team protection, civilní matriky v Třeboni, posun stran v eBadatelně, víceznačné obce, heredoc ve Windows.

## 0.4.4 – 22. 10. 2026

**Opravy**
- Kontrola ImageMagicku před stahováním.
- `aron_search`: víc slov a řazení podle fary.
- Kontrola nefunkčních odkazů v textech webu.
- ZA Opava přes `soal_zoomify`.

**Návody**
- Rejstříky podle německého pravopisu.

## 0.4.3 – 21. 10. 2026

**Opravy**
- `overit.py` bere souřadnice jako zlomky.

**Návody**
- Rejstříky o pár stran vedle, evangelické a židovské matriky, údaje z cizích stromů ověřit jménem.

## 0.4.2 – 21. 10. 2026

**Nové**
- Claude sám nabídne aktualizaci projektu (verze skillu v `VERZE`, projekt si ji pamatuje v `.skill_verze`).
- Aktualizace projektu přepíše i změněné šablony webu (se zálohou do `pracovni/`); export odmítne starou šablonu přihlášení (#9).

**Opravy**
- `ftb_export`: vazby v rodinách jen na osoby, které jsou v exportu (#4).
- Porta fontium: odkaz spárovaný přímo se snímkem, kontrola výřezu, čekání po HTTP 429 a pauza mezi požadavky (#5).

## 0.4.1 – 21. 10. 2026

**Nové**
- Vedlejší nálezy se nezahazují (jedna věta v deníku).
- Hřbitovy jako doplňující otázka k úmrtí; formulace k hrobům bez návrhů na otevírání.
- FamilySearch: snímky filmů a limit 429.

**Bezpečnost** (podle externí analýzy)
- Nasazení bez přihlašovací otázky skončí chybou, v cookie jen otisk odpovědi.
- Escapování v mapě, v tooltipu mapy a v legendě vějíře.
- Cache ARON ve složce projektu, `novy_projekt` nepíše přes symlinky.

## 0.4.0 – 21. 10. 2026

**Nové**
- `portafontium.py` – matriky SOA Plzeň bez prohlížeče.
- `ebadatelna.py` – matriky a archiválie SOA Praha bez prohlížeče.
- `ftb_export.py` – záloha MyHeritage (`.ftb`) → GEDCOM a přehled přímé linie.
- Podpora Windows (Python bez `python3`, UTF-8, limit délky příkazu, Chrome/Edge).
- Bohatší ukázková rodina, licence MIT, upozornění v README, odkazy na genealogické společnosti, hlášení chyb přes issues.

**Opravy**
- `ged_import --osoby` escapuje jména (uvozovky ve jménu rozbily `osoby.py`).
- `vyrez.py` maže EXIF/GPS z fotek a otáčí je podle orientace.
- `fan_chart.py`: předek starší než 10. generace neshodí vějíř ani export webu.
- `ebadatelna.py`: stránkování u obcí s víc než 50 knihami; `portafontium.py`: název fary s diakritikou.

## 0.3.0 – 20. 10. 2026

- Oprava roků u neznámého narození.
- Policejní přihlášky, SOA Litoměřice.
- Pomocníci na modelu Sonnet, sporná čtení.

## 0.2.0 – 16. 10. 2026

Poučení z prvního ostrého projektu.

- Nové nástroje: `trebon.py`, `ahmp_*`, `matricula_*`, `anno*`, `kramerius.py`, `overit.py`, `ged_import.py`, `napady.py`.
- Metodika: začínat od nejmladšího zápisu, ověřování pomocníků, noviny u úředníků a vojáků.
- Zajímavosti průběžně a „Příběh rodu“ s konceptem ke schválení.
- `kontrola.py`: citlivé údaje z 20. století na webu.

## 0.1.0 – 16. 10. 2026

První verze: průvodce, nástroje, šablona webu a ukázka.
