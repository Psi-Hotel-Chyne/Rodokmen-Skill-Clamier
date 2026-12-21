#!/usr/bin/env python3
"""Co z tohoto svazku už je přečtené? Offline dotaz do dat projektu, než se cokoli znovu stáhne z archivu.

Použití (z kořene projektu):
  precteno.py <svazek nebo část názvu/signatury> [snímek]
      svazek = přesné id z data/svazky.json, jinak část id, názvu (svazek) nebo popisu bez ohledu na velikost písmen
      Vypíše: hlavičku svazku, jeho zápisy z data/zaznamy.json (klíč, snímek, datum, název; výřez/zdroj/přepis),
      řádky deníku data/research_log.md (svazek nebo jeho signatura, u snímku i číslo snímku) a soubory v pracovni/.
      Kód 0 = něco nalezeno (vypsané řádky deníku projdi: řádek může snímek jen zmínit), 1 = nic, 2 = špatné použití.
"""
import json, os, re, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX = 10


def jload(name, default):
    p = os.path.join(ROOT, "data", name)
    try:
        return json.load(open(p, encoding="utf-8-sig"))
    except (OSError, ValueError):
        return default


def slovo(cislo, text):
    return re.search(rf"(?<![\w]){re.escape(cislo)}(?![\w])", text) is not None


def ma_snimek(n, text):
    """Číslo snímku jen v údaji o snímcích (sn. 12, sk. 105–107), ne kdekoli v řádku: malá čísla jsou v deníku všude."""
    if not n.isdigit():
        return slovo(n, text)
    for m in re.finditer(r"(?<!\w)(?:sn|sk|snímky|snímek|snímků)\.?\s", text):
        pred, za = text[max(0, m.start() - 15):m.start()].lower(), text[m.end():m.end() + 80]
        if re.search(r"asi|zbýv|nečten|nepřečt|odhad|≈|~", pred) or za.lstrip()[:1] in "~≈":
            continue   # odhad nebo zbytek k hledání, ne přečtený snímek
        seg = re.sub(r"\([^)]*(\)|$)", "", za)
        seg = re.split(r"[;|]|[^\W\d_]{3,}", seg)[0]
        for a, b in re.findall(r"(\d+)(?:\s*[–-]\s*(\d+))?", seg):
            if int(a) == int(n) or (b and int(a) <= int(n) <= int(b)):
                return True
    return False


def stejny(a, b):
    a, b = (re.sub(r"(?<=\d)\s*\(.*$", "", str(x).strip()) for x in (a, b))   # „57 (str. 62)“ = snímek 57
    return a == b or (a.isdigit() and b.isdigit() and int(a) == int(b))


def soubory(i, snimek):
    """Soubory v pracovni/ ke svazku (a snímku): pracovni/mza_1234/16.png i pracovni/mza_1234_16.png."""
    out = []
    for base, _, files in os.walk(os.path.join(ROOT, "pracovni")):
        for f in files:
            rel = os.path.relpath(os.path.join(base, f), ROOT).replace(os.sep, "/")
            m = re.search(re.escape(i) + r"(?!\d)(.*)", rel, re.I)
            if m and (not snimek or (re.search(rf"(?<!\d)0*{int(snimek)}(?!\d)", m[1]) if snimek.isdigit() else slovo(snimek, rel))):
                out.append(rel)
    return sorted(out)


def vypis_souboru(nalezene):
    for rel in nalezene[:MAX]:
        print("  soubor", rel)
    if len(nalezene) > MAX:
        print(f"  … a {len(nalezene) - MAX} dalších souborů")


def radek(c):
    return f"  # {c[1]} {c[2]}: {(c[3] + ' ' + c[4])[:120]}" + (f" → {c[6][:80]}" if c[6] else "")


def radky_deniku():
    p = os.path.join(ROOT, "data", "research_log.md")
    if not os.path.exists(p):
        return
    for l in open(p, encoding="utf-8-sig"):
        c = [x.strip() for x in l.split("|")]
        if len(c) >= 7 and re.fullmatch(r"\d+|[A-Za-z][A-Za-z0-9]*-\d+", c[1]):   # i textové ID (BA-1), jako kontrola.py
            yield l, c


def main():
    args = sys.argv[1:]
    if not 1 <= len(args) <= 2 or args[0].startswith("-"):
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    hledane, snimek = args[0], (args[1].strip() if len(args) == 2 else None)
    svazky, zaz, prepisy = jload("svazky.json", {}), jload("zaznamy.json", []), jload("prepisy.json", {})
    if hledane in svazky:
        ids = [hledane]
    else:
        h = hledane.lower()
        ids = [i for i, s in svazky.items()
               if h in i.lower() or slovo(h, str(s.get("svazek", "")).lower()) or slovo(h, str(s.get("popis", "")).lower())]
    nalezeno = False
    for i in ids:
        s = svazky[i]
        sig = (re.search(r"sign\.\s*([^,]+)", str(s.get("svazek", ""))) or [None, ""])[1].strip()
        print(f"svazek {i}" + (f" (sign. {sig})" if sig else "") + (f" {s.get('url')}" if s.get("url") else ""))
        nalezeno = nalezeno or not snimek   # u snímku musí něco najít i pod hlavičkou svazku
        for z in zaz:
            if z.get("svazek") != i or (snimek and not stejny(z.get("snimek", ""), snimek)):
                continue
            k = z.get("klic")
            nalezeno = True
            print(f"  {k}: snímek {z.get('snimek')}, {z.get('datum', '')}, {z.get('nazev', '')} "
                  f"[výřez {'ano' if os.path.exists(os.path.join(ROOT, 'vyrezy', f'{k}.jpg')) else 'ne'}, "
                  f"zdroj {'ano' if os.path.exists(os.path.join(ROOT, 'zdroje', f'{k}.jpg')) else 'ne'}, "
                  f"přepis {'ano' if k in prepisy else 'ne'}]")
        rows = []
        for l, c in radky_deniku():
            if (slovo(i, l) or (sig and slovo(sig, l))) and (not snimek or ma_snimek(snimek, l)):
                rows.insert(0, radek(c))   # nejnovější první
        print("\n".join(rows[:MAX]) + (f"\n  … a {len(rows) - MAX} dalších" if len(rows) > MAX else ""))
        nalezeno = nalezeno or bool(rows)
        obrazky = soubory(i, snimek)
        nalezeno = nalezeno or bool(obrazky)
        vypis_souboru(obrazky)
    if not ids:   # svazek ještě není v svazky.json (rejstřík, kniha jen listovaná): aspoň deník a soubory
        rows = [radek(c) for l, c in radky_deniku()
                if slovo(hledane.lower(), l.lower()) and (not snimek or ma_snimek(snimek, l))][::-1]
        print(f"svazek „{hledane}“ není v data/svazky.json" + ("; deník:" if rows else ", ani v deníku nic"))
        if rows:
            print("\n".join(rows[:MAX]) + (f"\n  … a {len(rows) - MAX} dalších" if len(rows) > MAX else ""))
        obrazky = soubory(hledane, snimek)
        vypis_souboru(obrazky)
        nalezeno = bool(rows or obrazky)
    sys.exit(0 if nalezeno else 1)


if __name__ == "__main__":
    main()
