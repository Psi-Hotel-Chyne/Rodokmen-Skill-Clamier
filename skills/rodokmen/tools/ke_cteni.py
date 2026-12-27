#!/usr/bin/env python3
"""Seznam ke čtení: večer v archivu pro člověka. Archivů, které nástroje nepouštějí, přibývá; knihy v nich otevírá uživatel.
Místo jedné karty za druhou dostane jednu stránku: odkazy, čísla snímků, koho hledat, co opsat a jak obrázek pojmenovat.

Použití (z kořene projektu, bez sítě):
  ke_cteni.py pracovni/<kolo>/cile.json [--jazyk sk|en]   zkontroluje cíle a vedle nich napíše seznam.html (k otevření i tisku)
  ke_cteni.py pracovni/<kolo>/cile.json --doslo           co už uživatel do složky uložil a co chybí

cile.json píše Claude: seznam cílů, nejcennější a nejlevnější první, cíle ze stejné knihy za sebou. Číslo karty = pořadí
v souboru, proto po předání jen přidávej na konec.
  [{"svazek": "id ze svazky.json", "snimky": "110" nebo "asi 52-58" nebo "139-143, 137",
    "hledat": "křest Ondřeje Nováka 1860, otec Ignác, matka Mariana",
    "opsat": "co má být na obrázku vidět",  "proc": "co to rozhodne",
    "osoby": [52], "url": "přímý odkaz na snímek", "pozn": "ves je až na druhé polovině strany"}]
Povinné: svazek, snimky, hledat. Texty piš jazykem uživatele. Víc snímků = v tomhle pořadí, než se zápis najde.
Kniha mimo svazky.json: místo „svazek“ dej "kniha", "archiv" a "url"; bez odkazu ji uživatel najde podle signatury.

Obrázky ukládá uživatel do téže složky pod číslem karty (3.png, 3b.png). Kód 0 = v pořádku, 1 = chyba v cílech.
"""
import html, json, os, re, sys, time
from urllib.parse import urlsplit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import precteno, slusne  # noqa: E402
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = precteno.ROOT
POLE = {"svazek", "kniha", "archiv", "snimky", "hledat", "opsat", "proc", "osoby", "url", "pozn"}
OBRAZKY = (".png", ".jpg", ".jpeg", ".webp", ".heic", ".pdf")
NA_VECER = 20   # snímků; víc jeden člověk za večer v klidu nepřečte
ROZSAH = re.compile(r"(\d+)(?:\s*[-–]\s*(\d+))?")
T = {
    "cs": dict(titul="Seznam ke čtení", karet="karet", uvod="Nejdůležitější jsou první, skončit se dá kdykoli.", snimek="Snímek", asi="asi ",
               primo="odkaz otevře rovnou snímek", kniha="v knize přejít na snímek", postupne="v tomto pořadí, stačí první, kde zápis je",
               bez="odkaz nemáme, knihu najít v archivu podle signatury", videt="Na obrázku má být vidět", proc="Proč", tyka="týká se",
               uloz="Uložit jako", hotovo="hotovo", stop="Sem chodit až po {}. Archiv naši síť odmítl nebo neodpovídal a další pokusy pauzu prodlužují.", jak=[
        "Otevřít knihu z odkazu a najít snímek. Čísla s „asi“ jsou odhad, zápis může být o pár snímků vedle.",
        "Uložit dva výřezy obrazovky (Windows: Win+Shift+S, Mac: Cmd+Shift+4): celou stranu a zápis přiblížený tak, aby šel přečíst.",
        "Uložit je do složky, kde leží tenhle seznam, pod číslem karty: 3.png a 3b.png. Nebo je vložit do chatu i s číslem.",
        "Zápis tam není? I to je výsledek. Stačí Claudovi napsat číslo karty a prohlédnuté snímky.",
        "Mezi snímky nechat asi 10 sekund. Když archiv odmítá nebo snímek zůstane bílý, pro ten den skončit."]),
    "sk": dict(titul="Zoznam na čítanie", karet="kariet", uvod="Najdôležitejšie sú prvé, skončiť sa dá kedykoľvek.", snimek="Snímka", asi="asi ",
               primo="odkaz otvorí rovno snímku", kniha="v knihe prejsť na snímku", postupne="v tomto poradí, stačí prvá, kde zápis je",
               bez="odkaz nemáme, knihu nájsť v archíve podľa signatúry", videt="Na obrázku má byť vidieť", proc="Prečo", tyka="týka sa",
               uloz="Uložiť ako", hotovo="hotovo", stop="Sem chodiť až po {}. Archív našu sieť odmietol alebo neodpovedal a ďalšie pokusy pauzu predlžujú.", jak=[
        "Otvoriť knihu z odkazu a nájsť snímku. Čísla s „asi“ sú odhad, zápis môže byť o pár snímok vedľa.",
        "Uložiť dva výrezy obrazovky (Windows: Win+Shift+S, Mac: Cmd+Shift+4): celú stranu a zápis priblížený tak, aby sa dal prečítať.",
        "Uložiť ich do priečinka, kde leží tento zoznam, pod číslom karty: 3.png a 3b.png. Alebo ich vložiť do chatu aj s číslom.",
        "Zápis tam nie je? Aj to je výsledok. Stačí Claudovi napísať číslo karty a prezreté snímky.",
        "Medzi snímkami nechať asi 10 sekúnd. Keď archív odmieta alebo snímka zostane biela, v ten deň skončiť."]),
    "en": dict(titul="Reading list", karet="cards", uvod="The most important come first; stop whenever you like.", snimek="Image", asi="about ",
               primo="the link opens the image itself", kniha="go to this image in the book", postupne="in this order, until the entry turns up",
               bez="no saved link, find the book by its signature", videt="The picture should show", proc="Why", tyka="concerns",
               uloz="Save as", hotovo="done", stop="Not before {}. The archive refused our network or did not answer, and more tries make the pause longer.", jak=[
        "Open the book from its link and go to the image. “About” means an estimate; the entry can be a few images off.",
        "Take two screenshots (Windows: Win+Shift+S, Mac: Cmd+Shift+4): the whole page, and the entry zoomed in until it is readable.",
        "Save them in the folder this list is in, under the card number: 3.png and 3b.png. Or paste them into the chat with the number.",
        "The entry is not there? That is a result too. Tell Claude the card number and which images you looked at.",
        "Leave about 10 seconds between images. If the archive refuses or an image stays white, stop for the day."]),
}


def snimky(text):
    """Čísla snímků v pořadí čtení: „asi 139-143, 137“ → [139, …, 143, 137]; [] = nesrozumitelné."""
    out = []
    for cast in re.sub(r"^asi\s+", "", str(text or "").strip(), flags=re.I).split(","):
        m = ROZSAH.fullmatch(cast.strip())
        if not m or int(m[2] or m[1]) < int(m[1]) or int(m[2] or m[1]) - int(m[1]) > 500:
            return []
        out += range(int(m[1]), int(m[2] or m[1]) + 1)
    return out


def webovy(url):
    try:
        u = urlsplit(url) if isinstance(url, str) else None
        return bool(u and u.scheme in ("http", "https") and u.hostname)
    except ValueError:
        return False


def osoby_projektu():
    ns = {}
    try:
        with open(os.path.join(ROOT, "data", "osoby.py"), encoding="utf-8-sig") as f:
            exec(f.read(), ns)
    except OSError:
        pass
    return ns.get("P", {})


def nacti(cesta):
    """(cíle doplněné o knihu, archiv, odkaz a čísla snímků, chyby)"""
    try:
        with open(cesta, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        return [], [f"{cesta} nejde přečíst: {e}"]
    if not isinstance(data, list) or not data or not all(isinstance(c, dict) for c in data):
        return [], [f"{cesta}: má to být neprázdný seznam cílů [{{…}}, …]"]
    svazky, P, cile, chyby = precteno.jload("svazky.json", {}), osoby_projektu(), [], []
    for n, c in enumerate(data, 1):
        moje = [f"neznámé pole „{k}“" for k in c if k not in POLE]
        sv = svazky.get(c.get("svazek")) or {}
        if c.get("svazek") and not sv:
            moje.append(f"svazek „{c['svazek']}“ není v data/svazky.json")
        kniha, archiv = c.get("kniha") or sv.get("svazek"), c.get("archiv") or sv.get("archiv")
        url, osoby = c.get("url") or sv.get("url") or "", c.get("osoby") or []
        if not isinstance(osoby, list):
            moje.append("„osoby“ má být seznam klíčů, třeba [52]")
            osoby = []
        if not sv and not c.get("svazek") and not (kniha and archiv):
            moje.append("chybí „svazek“, nebo „kniha“ a „archiv“")
        if url and not webovy(url):
            moje.append("odkaz má začínat https://")
        if not str(c.get("hledat") or "").strip():
            moje.append("chybí „hledat“")
        cisla = snimky(c.get("snimky"))
        if not cisla:
            moje.append("„snimky“ má být číslo nebo rozsah (110, asi 52-58, 139-143, 137)")
        cizi = [k for k in osoby if k not in P]
        if cizi:
            moje.append(f"osoby {cizi} nejsou v data/osoby.py")
        chyby += [f"cíl {n}: {x}" for x in moje]
        cile.append(dict(c, n=n, kniha=kniha or "", archiv=archiv or "", url=url, cisla=cisla, primy=bool(c.get("url")) and bool(sv),
                         jmena=[P[k].get("n", "") for k in osoby if k in P]))
    return cile, chyby


def uz_ctene(c, svazky, zaznamy, slozka):
    """(snímky se zápisem nebo souborem, {snímek: čísla řádků deníku}). Řádek deníku snímek někdy jen plánuje nebo zmiňuje.
    Obrázky ve složce seznamu mají číslo karty, ne snímku, a nepočítají se."""
    tady = os.path.relpath(slozka, ROOT).replace(os.sep, "/") + "/" if slozka.startswith(ROOT) else "\0"
    i = c.get("svazek")
    jiste, denik = [], {}
    for s in map(str, c["cisla"]) if i else ():
        if any(z.get("svazek") == i and precteno.stejny(z.get("snimek", ""), s) for z in zaznamy) or any(not f.startswith(tady) for f in precteno.soubory(i, s)):
            jiste.append(s)
        elif radky := precteno.rozdel_radky(precteno.oznaceni(i, svazky[i]), s, svazky)[0]:
            denik[s] = [x.split()[1] for x in radky]
    return jiste, denik


def stopka(url):
    """Do kdy archiv podle brzdy odpočívá, nebo prázdno. Odmítnutí platí pro celou domácí síť, tedy i pro člověka."""
    skupina, _ = slusne._skupina(urlsplit(url).hostname)
    try:
        st = slusne._nacti(slusne._cesta(skupina)) if skupina else {}
    except slusne.StavPoskozen:
        st = {"stop": slusne._znacka_stopky(slusne._cesta(skupina))}
    return slusne._cas(st["stop"]) if st.get("stop", 0) > time.time() else ""


STYL = """body{margin:0 auto;max-width:46rem;padding:2rem 1.25rem 4rem;background:#F6F2E9;color:#1D1A17;font:17px/1.55 system-ui,"Segoe UI",sans-serif}
h1,h2,h3{font-family:Georgia,serif;font-weight:600;line-height:1.25;text-wrap:balance}h1{color:#4A0404;margin:0 0 .5rem}
h2{margin:2.5rem 0 .25rem;padding-top:1rem;border-top:2px solid #4A0404}h3{margin:0 0 .4rem;font-size:1.15rem}
p{margin:.35rem 0}a{color:#4A0404}ol.jak{padding-left:1.3rem}.karta{display:grid;grid-template-columns:2.6rem 1fr;margin:1rem 0;padding:1rem 1rem 1rem .75rem;background:#FFFDF8;border:1px solid #D8CFBF;border-radius:6px;break-inside:avoid}
.cislo{font:600 1.5rem/1.2 Georgia,serif;color:#4A0404}.kniha{color:#4B443C}.snimek{font-weight:600}.stop{padding:.6rem .8rem;border:2px solid #7A1A12;border-radius:6px;font-weight:600}
.drobne{font-size:.94rem;color:#4B443C;overflow-wrap:anywhere}input{width:1.2rem;height:1.2rem;margin:.4rem 0 0}
@media print{body{background:#fff;padding:0;font-size:11pt}.karta{border-color:#999}.karta a::after{content:" (" attr(href) ")";font-size:.8em;overflow-wrap:anywhere}}"""


def stranka(cile, jazyk="cs"):
    e, t = lambda x: html.escape(str(x)), T[jazyk]
    out, minule = [], None
    for c in cile:
        if c["archiv"] != minule:
            minule = c["archiv"]
            out.append(f"<h2>{e(minule)}</h2>")
            if do := next(filter(None, (stopka(x["url"]) for x in cile if x["archiv"] == minule)), ""):
                out.append(f'<p class="stop">{e(t["stop"].format(do))}</p>')
        text = str(c["snimky"]).strip()
        kde = re.sub(r"\s*-\s*", "–", re.sub(r"^asi\s+", t["asi"], text, flags=re.I))
        kam = t["bez"] if not c["url"] else t["postupne"] if "," in text else t["primo"] if c["primy"] else t["kniha"]
        odkaz = f'<a href="{e(c["url"])}" target="_blank" rel="noreferrer">{e(c["kniha"])}</a>' if c["url"] else e(c["kniha"])
        radky = [f'<p class="kniha">{odkaz}</p>',
                 f'<p><span class="snimek">{t["snimek"]} {e(kde)}</span> <span class="drobne">({kam})</span></p>']
        if c.get("opsat"):
            radky.append(f"<p>{t['videt']}: {e(c['opsat'])}</p>")
        if c.get("pozn"):
            radky.append(f"<p>{e(c['pozn'])}</p>")
        proc = [c["proc"]] if c.get("proc") else []
        if c["jmena"]:
            proc.append(t["tyka"] + ": " + ", ".join(c["jmena"]))
        if proc:
            radky.append(f'<p class="drobne">{t["proc"]}: {e("; ".join(proc))}</p>')
        radky.append(f'<p class="drobne">{t["uloz"]} <strong>{c["n"]}.png</strong></p>')
        out.append(f'<section class="karta"><div><div class="cislo">{c["n"]}</div><input type="checkbox" aria-label="{c["n"]} {t["hotovo"]}"></div>'
                   f'<div><h3>{e(c["hledat"])}</h3>{"".join(radky)}</div></section>')
    d = time.localtime()
    return f"""<!doctype html><html lang="{jazyk}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>{t["titul"]}</title><style>{STYL}</style></head><body>
<h1>{t["titul"]}</h1><p>{d.tm_mday}. {d.tm_mon}. {d.tm_year}, {t["karet"]}: {len(cile)}. {t["uvod"]}</p>
<ol class="jak">{"".join(f"<li>{x}</li>" for x in t["jak"])}</ol>
{"".join(out)}</body></html>
"""


def doslo(cile, slozka):
    """Obrázky ve složce podle čísla karty na začátku jména. (chybějící karty, nezařazené soubory)"""
    podle, jine = {}, []
    for f in sorted(os.listdir(slozka)):
        if f.lower().endswith(OBRAZKY):
            m = re.match(r"0*(\d+)(?:\s*[a-z])?(?=[\s._(-])", f, re.I)
            n = int(m[1]) if m else 0
            podle.setdefault(n, []).append(f) if 1 <= n <= len(cile) else jine.append(f)
    for c in cile:
        print(f"{c['n']:>3}  {', '.join(podle.get(c['n'], [])) or 'chybí'}  | {c['hledat']}")
    if jine:
        print("Nezařazené (poznej kartu podle obsahu): " + ", ".join(jine))
    return [c["n"] for c in cile if c["n"] not in podle], jine


def main():
    args, jazyk = [a for a in sys.argv[1:] if a != "--doslo"], "cs"
    if "--jazyk" in args[:-1]:
        i = args.index("--jazyk")
        jazyk = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1 or args[0].startswith("-") or jazyk not in T:
        print(__doc__.strip(), file=sys.stderr)
        return 0 if args[:1] in (["-h"], ["--help"]) else 2
    cile, chyby = nacti(args[0])
    if chyby:
        print("\n".join("CHYBA: " + x for x in chyby), file=sys.stderr)
        return 1
    slozka = os.path.dirname(os.path.abspath(args[0]))
    if "--doslo" in sys.argv:
        chybi, _ = doslo(cile, slozka)
        print(f"Hotovo {len(cile) - len(chybi)} z {len(cile)} karet.")
        return 0
    svazky, zaznamy = precteno.jload("svazky.json", {}), precteno.jload("zaznamy.json", [])
    for c in cile:
        jiste, denik = uz_ctene(c, svazky, zaznamy, slozka)
        if jiste:
            print(f"POZOR cíl {c['n']}: snímek {', '.join(jiste)} už máš přečtený nebo uložený (precteno.py {c['svazek']} {jiste[0]}).")
        for s, radky in denik.items():
            print(f"POZOR cíl {c['n']}: snímek {s} je v deníku, řádek {', '.join(radky[:4])}. Podívej se, jestli už není přečtený.")
        if do := stopka(c["url"]):
            print(f"POZOR cíl {c['n']}: {urlsplit(c['url']).hostname} je zastavený do {do}.")
    kusu = sum(len(c["cisla"]) for c in cile)
    if kusu > NA_VECER:
        print(f"POZOR: {kusu} snímků je na jeden večer moc (nejvýš asi {NA_VECER}). Nech jen nejcennější, zbytek na příště.")
    ven = os.path.join(slozka, "seznam.html")
    with open(ven, "w", encoding="utf-8", newline="\n") as f:
        f.write(stranka(cile, jazyk))
    print(f"{len(cile)} karet, {kusu} snímků → {os.path.relpath(ven, ROOT) if ven.startswith(ROOT) else ven}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
