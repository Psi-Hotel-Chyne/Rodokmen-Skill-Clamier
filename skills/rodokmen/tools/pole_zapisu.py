#!/usr/bin/env python3
"""Klikací místa na snímku zápisu (data/pole_zapisu.json): která slova přepisu patří ke kterému místu na snímku.
Web pak po kliknutí na slovo na to místo přiletí (web/RUNBOOK.md).

Použití (z kořene projektu):
  pole_zapisu.py mrizka <klic> [x0,y0,x1,y1]   snímek s mřížkou v pixelech (celý, nebo jen výřez oblasti)
  pole_zapisu.py zapis <vstup.json>            zkontroluje místa, uloží je a nakreslí kontrolní obrázek
  pole_zapisu.py nahled <klic>                 jen znovu nakreslí kontrolní obrázek z uložených míst

vstup.json (napiš ho nástrojem Write do pracovni/):
  {"<klic>": [{"id": "otec", "label": "Otec", "boxes": [[x0,y0,x1,y1]], "cs": ["Jan Novák"], "orig": ["Johann Nowak"]}]}
  boxes = obdélníky v pixelech snímku, ze kterého je mřížka; pořadí položek = pořadí šipek na webu
  id = malá písmena bez diakritiky, číslice, _ a -; nejvýš 60 položek na zápis
  cs / orig = slova doslova opsaná z data/prepisy.json; „kontext‖slova“ vybere výskyt za tímto kontextem
Když kterákoli kontrola selže, neuloží se nic. Obrázky jsou v pracovni/pole_zapisu/ – kontrolní si vždy prohlédni.
Potřebuje Pillow.
"""
import hashlib, json, os, re, site, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "pole_zapisu.json")
OUT = os.path.join(ROOT, "pracovni", "pole_zapisu")
RED, BLUE, PALE = (194, 59, 34), (0, 130, 255), (175, 215, 245)
MAX_POLI = 60


def pillow():
    """Image, ImageDraw, ImageFont, ImageOps – Pillow potřebuje jen tento nástroj, proto se importuje až tady."""
    try:
        import PIL  # noqa: F401
    except ImportError:
        site.addsitedir(site.getusersitepackages())   # python -I uživatelskou složku balíčků nevidí
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageOps
    except ImportError:
        sys.exit("Chybí knihovna Pillow. Nainstaluj ji: python3 -m pip install --user Pillow "
                 "(Windows: python -m pip install --user Pillow) a spusť nástroj znovu. Nic jsem nezapsal.")
    return Image, ImageDraw, ImageFont, ImageOps


def font(size):
    ImageFont = pillow()[2]
    try:
        return ImageFont.load_default(size)
    except TypeError:   # Pillow starší než 10.1 velikost neumí
        return ImageFont.load_default()


def jload(path, default=None):
    name = os.path.relpath(path, ROOT).replace(os.sep, "/")
    if not os.path.exists(path):
        if default is not None:
            return default
        sys.exit(f"Chybí soubor {name}.")
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except (ValueError, OSError) as e:
        sys.exit(f"{name} nejde přečíst: {e}")


def snimek(key):
    """Obrázek, který ukáže web (stejná volba jako web/scripts/scans.mjs): celý snímek ze zdroje/, a když chybí nebo je
    oříznutý jinak než výřez (poměr stran o víc než 2 %), výřez."""
    Image, _, _, ImageOps = pillow()
    obrazky = []
    for slozka in ("zdroje", "vyrezy"):
        path = os.path.join(ROOT, slozka, key + ".jpg")
        if not os.path.exists(path):
            obrazky.append(None)
            continue
        try:
            obrazky.append(ImageOps.exif_transpose(Image.open(path)).convert("RGB"))
        except (OSError, SyntaxError, ValueError) as e:
            sys.exit(f"Obrázek {slozka}/{key}.jpg nejde otevřít: {e}")
    cely, vyrez = obrazky
    if cely is None and vyrez is None:
        sys.exit(f"Zápis {key} nemá snímek (chybí zdroje/{key}.jpg i vyrezy/{key}.jpg). Nic jsem nezapsal.")
    if cely is None or vyrez is not None and abs((vyrez.width / vyrez.height) / (cely.width / cely.height) - 1) > 0.02:
        return vyrez
    return cely


def uloz_obrazek(im, name):
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name))
    return f"pracovni/pole_zapisu/{name}"


def mrizka(key, area=None):
    ImageDraw = pillow()[1]
    im = snimek(key)
    try:
        x0, y0, x1, y1 = [int(v) for v in area.split(",")] if area else (0, 0, *im.size)
    except ValueError:
        sys.exit(__doc__.strip())
    if not (0 <= x0 < x1 <= im.width and 0 <= y0 < y1 <= im.height):
        sys.exit(f"Oblast {area} neleží ve snímku {im.width} × {im.height}.")
    span, tiles = min(x1 - x0, 1640), -(-(x1 - x0) // 1640)   # dlouhý proužek po částech, aby šla čísla přečíst
    s = min(1700 / span, 1500 / (y1 - y0), 3)
    for t in range(tiles):
        a = x0 + t * (x1 - x0 - span) // max(1, tiles - 1)
        tile = im.crop((a, y0, a + span, y1)).resize((max(1, int(span * s)), max(1, int((y1 - y0) * s))))
        d = ImageDraw.Draw(tile)
        for x in range(-(-a // 50) * 50, a + span, 50):
            d.line(((x - a) * s, 0, (x - a) * s, tile.height), fill=PALE if x % 100 else BLUE)
            if x % 100 == 0:
                d.text(((x - a) * s + 2, 0), str(x), fill=RED, font=font(15))
        for y in range(-(-y0 // 50) * 50, y1, 50):
            d.line((0, (y - y0) * s, tile.width, (y - y0) * s), fill=PALE if y % 100 else BLUE)
            d.text((2, (y - y0) * s), str(y), fill=RED, font=font(15))
        oblast = "_" + area.replace(",", "_") if area else ""
        print(uloz_obrazek(tile, f"mrizka_{key}{oblast}_{t + 1}.png"), f"({tile.width} × {tile.height})")


def kontrolni(key, im, fields):
    """Kontrolní obrázek: rámečky uložených míst (zlomky snímku) s jejich id."""
    ImageDraw = pillow()[1]
    im = im.copy()
    d = ImageDraw.Draw(im)
    for f in fields:
        for b in f["boxes"]:
            box = [v * (im.height if i % 2 else im.width) for i, v in enumerate(b)]
            d.rectangle(box, outline=RED, width=3)
            d.text((box[0] + 5, box[3] - 20), f["id"], fill=(0, 90, 220), font=font(17))
    return uloz_obrazek(im, f"kontrola_{key}.png")


def otisk_prepisu(text):
    """Otisk přepisu a překladu, ke kterým místa patří. Po opravě textu nesedí a kontrola.py zápis jmenuje."""
    return hashlib.sha256(f'{text.get("orig") or ""}\0{text.get("cs") or ""}'.encode()).hexdigest()[:16]


def spravny_tvar(f):
    return (isinstance(f, dict) and set(f) <= {"id", "label", "boxes", "cs", "orig"}
            and isinstance(f.get("id"), str) and isinstance(f.get("label"), str) and f["label"].strip()
            and isinstance(f.get("boxes"), list) and f["boxes"]
            and all(isinstance(b, list) and len(b) == 4 and all(type(v) in (int, float) for v in b) for b in f["boxes"])
            and all(isinstance(f.get(c, []), list) and all(isinstance(p, str) for p in f.get(c, []))
                    for c in ("cs", "orig")))


def umisti(key, fields, text, size, bad):
    """Zkontroluje místa jednoho zápisu a vrátí je v uloženém tvaru; chyby přidá do bad."""
    w, h = size
    rows, used = [], {"cs": [], "orig": []}
    ids = [f["id"] for f in fields]
    if len(set(ids)) != len(ids):
        bad.append(f"{key}: stejné id dvakrát")
    for f in fields:
        fid, row = f["id"], {"id": f["id"], "label": f["label"]}
        if not re.fullmatch(r"[a-z0-9_-]+", fid):
            bad.append(f"{key}: id „{fid}“ smí mít jen malá písmena bez diakritiky, číslice, _ a -")
        for col in used:
            row[col] = []
            for phrase in f.get(col, []):
                t = text.get(col) or ""
                before, _, p = phrase.rpartition("‖")
                if re.search("[\ue000-\uf8ff]", phrase):
                    bad.append(f"{key} {col}: „{phrase}“ obsahuje neviditelný znak ze soukromé oblasti Unicode")
                    continue
                at = t.find(before + p)
                if not p or at < 0:
                    bad.append(f"{key} {col}: v data/prepisy.json chybí „{phrase}“")
                    continue
                at += len(before)
                line = t.rfind("\n", 0, at) + 1
                if col == "orig" and ("\n" in p or t[line] == "[" and at <= t.find("]", line)):
                    bad.append(f"{key} orig: „{p}“ zasahuje do názvu sloupce nebo přes řádek")
                if t[at + len(p):].lstrip().startswith("(?)"):
                    bad.append(f"{key} {col}: k „{p}“ patří i (?)")
                used[col].append((at, at + len(p), fid))
                n = t.count(p, 0, at)
                row[col].append([p, n] if n else p)
        for b in f["boxes"]:
            if not (0 <= b[0] < b[2] <= w and 0 <= b[1] < b[3] <= h):
                bad.append(f"{key} {fid}: rámeček {b} mimo snímek {w} × {h}")
        row["boxes"] = [[round(v / (h if i % 2 else w), 4) for i, v in enumerate(b)] for b in f["boxes"]]
        rows.append(row)
    for col, spans in used.items():
        spans.sort()
        bad += [f"{key} {col}: místa {a[2]} a {b[2]} se v textu překrývají" for a, b in zip(spans, spans[1:]) if a[1] > b[0]]
    return {"w": w, "h": h, "t": otisk_prepisu(text), "fields": rows}


def zapis(file):
    vstup = jload(os.path.abspath(file))
    if not isinstance(vstup, dict) or not vstup:
        sys.exit("Vstup má být objekt {\"<klic>\": [ … ]}. Viz --help. Nic jsem nezapsal.")
    klice = {z.get("klic") for z in jload(os.path.join(ROOT, "data", "zaznamy.json"), [])}
    texts = jload(os.path.join(ROOT, "data", "prepisy.json"), {})
    data = jload(DATA, {})
    if not isinstance(data, dict):
        sys.exit("data/pole_zapisu.json má být objekt {\"<klic>\": …}. Nic jsem nezapsal.")
    bad, hotovo = [], []
    for key, fields in vstup.items():
        if key not in klice:
            sys.exit(f"Zápis {key} není v data/zaznamy.json. Nic jsem nezapsal.")
        if not isinstance(texts.get(key), dict):
            sys.exit(f"Zápis {key} nemá přepis v data/prepisy.json. Nic jsem nezapsal.")
        if not (isinstance(fields, list) and 0 < len(fields) <= MAX_POLI and all(spravny_tvar(f) for f in fields)):
            sys.exit(f"{key}: čekám 1 až {MAX_POLI} položek {{\"id\", \"label\", \"boxes\": [[x0,y0,x1,y1]], \"cs\": [], "
                     "\"orig\": []}. Nic jsem nezapsal.")
        im = snimek(key)
        data[key] = umisti(key, fields, texts[key], im.size, bad)
        hotovo.append((key, im))
    if bad:
        sys.exit("\n".join(bad + ["Nic jsem nezapsal."]))
    line = lambda v: json.dumps(v, ensure_ascii=False)   # jedna položka na řádek, ať je v historii vidět, co se změnilo
    otisk = lambda r: f'"t": {line(r["t"])}, ' if r.get("t") else ""   # vnořené stejné uvozovky umí až Python 3.12
    tmp = DATA + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(
            f' {line(k)}: {{"w": {r["w"]}, "h": {r["h"]}, {otisk(r)}"fields": [\n' + ",\n".join("  " + line(x) for x in r["fields"])
            + "\n ]}" for k, r in data.items()) + "\n}\n")
    os.replace(tmp, DATA)
    for key, im in hotovo:
        print(f"{key}: uloženo {len(data[key]['fields'])} míst; prohlédni si {kontrolni(key, im, data[key]['fields'])}")


def nahled(key):
    m = jload(DATA, {}).get(key)
    if not m:
        sys.exit(f"Zápis {key} v data/pole_zapisu.json žádná místa nemá.")
    im = snimek(key)
    if abs((m["w"] / m["h"]) / (im.width / im.height) - 1) > 0.02:
        sys.exit(f"Snímek zápisu {key} má jiný tvar než při označení, web místa neukáže. Označ je znovu (mrizka, zapis).")
    print(kontrolni(key, im, m["fields"]))


def main():
    args = sys.argv[1:]
    if args[:1] in (["-h"], ["--help"]):
        print(__doc__.strip())
        return
    prikazy = {"mrizka": (mrizka, (1, 2)), "zapis": (zapis, (1,)), "nahled": (nahled, (1,))}
    if not args or args[0] not in prikazy or len(args) - 1 not in prikazy[args[0]][1]:
        sys.exit(__doc__.strip())
    prikazy[args[0]][0](*args[1:])


if __name__ == "__main__":
    main()
