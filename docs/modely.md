# Který model na co: co jsme naměřili na rodokmenu

[English](en/models.md)

Tenhle skill používáme na skutečném rodokmenu a práci dělíme mezi modely Claude (Anthropic), Codex a ChatGPT (OpenAI)
a Gemini (Google). Tady je, jak si vedly. Měřili jsme od 7. listopadu do 7. prosince 2026. Jména předků, obce a čísla
knih jsme vynechali.

**Berte to jako zkušenost z jednoho projektu, ne jako žebříček.** Každá zkouška čtení stojí na jednom nebo dvou zápisech
a na jednom písaři. Modely se navíc rychle mění.

## Krátce

| Práce | Co se nám osvědčilo | Na co si dát pozor |
|---|---|---|
| Najít knihu, faru, odkaz | ChatGPT, Gemini 3.8 Flash | odpověď je stopa, ne doklad; ověřte ji v katalogu archivu |
| Přečíst snímek matriky | Claude Haiku nebo Sonnet s vysokým úsilím; Codex Sol jako druhé čtení | příjmení a obce se pletou všem modelům |
| Ověřit jméno, datum a číslo domu | druhý model a pak člověk nebo Claude na výřezu v plném rozlišení | model, který četl poprvé, nemá kontrolovat sám sebe |
| Upravit nástroje a web | Codex Terra nebo Claude Haiku na malý přesný úkol | velký úkol skončí rozdělaný |
| Navrhnout a zkontrolovat kód | Codex Sol, Claude Opus | každý nález ověřte spuštěním |

## Čtení kurentu

### Křest z 20. let 19. století, 16 údajů
Klíč jsme sepsali dřív, než zápis četl první model z tabulky. Obsahuje jen údaje, které potvrzuje i některý ze dvou
zápisů o sňatku v téže rodině.

| Model | Úsilí | Správně | Čas |
|---|---|---|---|
| Codex, GPT-6.2 Sol | xhigh | **14 z 16** | 3,7 min |
| Gemini 4 Neon | high | 11 z 16 | 12,1 min |
| Gemini 4 Carbon | high | 11 z 16 | 22,5 min |

- Data, čísla domů a křestní jména přečetly správně všechny tři.
- Dvě obce nepřečetl správně nikdo; jednu z nich Sol poctivě označil za nečitelnou. Třetí obec přečetl jen Sol.
- Neon většinu nejistých písmen označil `[?]`. Carbon napsal špatné povolání i obec bez označení, a to je horší chyba:
  není poznat, co ověřit.
- GPT-6.2 Astra dostala jen jednu buňku se třemi údaji a měla správně jeden. To na závěr nestačí.
- Claude v tabulce není, protože klíč sepsal on.

### Křest z 80. let 18. století, tři zápisy na výřezu
- **Sol, Neon a Carbon** měly v ověřeném zápisu všech pět údajů správně.
- **GPT-6.1 Terra** (xhigh) přečetla data, čísla domů a křestní jména. Většinu příjmení poctivě označila za nečitelná
  a nic si nevymyslela.
- **Gemini 3.8 Flash** (high) přečetla data a čísla domů. Jedno příjmení třikrát nahradila jiným, bez označení nejistoty.

### Čtení celých stránek
- **Claude Sonnet** (high) prošel 10 snímků za 8,3 minuty. Věk a datum měl správně a na nejistý věk sám upozornil.
  Povolání přečetl s jedním chybným písmenem kvůli dlouhému s.
- **Claude Haiku 5.5** (xhigh) čte naše snímky běžně. Chyboval v názvu měsíce, v počátečním K, které vypadalo jako V,
  a při 60% zvětšení i ve dvou křestních jménech prarodičů. Jména prarodičů proto čteme znovu při 120 % a víc.
- **ChatGPT** ve webové aplikaci přečetl čtyři poloviny stran oddací matriky s hrubými chybami: věk 60 jako 18, vdovce jako
  svobodného, jiné křestní jméno. Většinu příjmení nepřečetl.

### Kde se spletl Claude
V první zkoušce jsme za klíč vzali čtení od Clauda. Pět modelů od Googlu a OpenAI přečetlo jedno příjmení s písmenem
navíc a my jsme jim to počítali jako chybu. Pravdu měly ony: potvrdily to tři zápisy v plném rozlišení. Claude totiž
v kurentu přehlédl malé „e“ po velkém písmenu, a to ve třech zápisech od dvou písařů.

Plyne z toho dvojí:
- Klíč ke zkoušce musí stát na jiném dokladu, ne na čtení modelu.
- Když se několik modelů shodne proti vašemu čtení, vraťte se ke snímku.

## Hledání knih a archivů
Zkušební otázka měla známou odpověď: které obce a roky obsahují dvě knihy jedné fary. Modely Gemini měly jen
vyhledávání, samotnou stránku archivu otevřít nemohly.

| Model | Výsledek |
|---|---|
| Gemini 3.8 Flash | ve dvou bězích přesná odpověď, asi 2 minuty |
| Gemini 4 Argon | obce a roky přesně; id knihy poctivě „nevím“ |
| Gemini 4 Hydrogen | „nevím“, nic si nevymyslel |

- Hydrogen a Argon se při volnějším nastavení pokusily stáhnout stránku archivu vlastním skriptem, i když to měly
  zakázané. S přísnějšími oprávněními se to už nestalo. Zákaz v zadání tedy nestačí, musí ho vynutit nastavení.
- Široká otázka o dvou farách najednou skončila u Argonu po 15 minutách bez odpovědi. Ptejte se na jednu věc.
- ChatGPT nám hledá knihy, příslušnost obcí k farám a odkazy. Jeho odpovědi bereme jako stopy.

## Úpravy nástrojů a webu
- **Codex GPT-6.1 Terra** zvládl malé, přesně zadané kusy obvykle za 3 až 22 minut a jejich testy až na výjimky obstály. Velké úkoly
  několikrát ukončil rozdělané; jeden po 7 minutách jen s návrhem. Pomohlo zadat vždy jednu věc.
- **Codex GPT-6.2 Sol** je silný v návrhu a kontrole. Z 34 nálezů v jednom návrhu označil 6 za blokující a všech 6 platilo.
  V jiné kontrole platilo všech 10 nálezů.
- **Claude Haiku 5.5** spolehlivě provede přesný postup a zastaví se, když něco nesedí. U mapy na webu ale odevzdal
  výsledek, který si neprohlédl v prohlížeči, a mapa byla na skutečných datech nepoužitelná.
- **Claude Opus** v jedné kontrole o třech částech našel 11 věcí. Devět byly skutečné vady, dvě byly záměr.
- **Gemini 4 Neon** napsal použitelný kód, ale jeho testy dvě schválně vložené chyby nezachytily.

## Jak pracujeme
1. ChatGPT nebo Gemini najde knihu a odkaz.
2. Haiku přečte snímky a nejistá místa označí.
3. Claude v hlavním sezení ověří každé jméno, datum, věk a číslo domu na výřezu v plném rozlišení.
4. Do dat se zapíše jen to, co ověřením prošlo.

Ven posíláme jen údaje o zemřelých. O žijících se cizích služeb neptáme.
