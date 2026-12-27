#!/usr/bin/env python3
"""Slabé vazby a chybějící události rodinného stromu.

Použití (z kořene projektu): python -I tools/slabiny.py [<číslo>] [--do <generace>] [--vse]
Sekce Slabé vazby: známé osoby se stavem prob nebo mh (k > 1), jejich dítě a počet známých lidí,
kteří na vazbě visí (osoba a všichni její známí předci, i přes SAME).
Sekce Chybějící události: narození, sňatek (jednou za pár) a úmrtí bez přesného dne, s oknem let,
kde hledat. Osoba s rokem narození po roce (dnešní rok - 100) a bez úmrtí se celá vynechá.
Bez --vse každá sekce ukáže prvních 15 řádků a pak „… a dalších N (--vse)“.
Číslo vybere jen tu osobu a její předky; --do omezí generace (kořen má 1).
"""
import datetime
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import osoby_data  # noqa: E402 – čte osoby.py jen jako data
import os
import re
import sys
import unicodedata

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

if "-h" in sys.argv[1:] or "--help" in sys.argv[1:]:
    print(__doc__.strip())
    sys.exit(0)


def chyba(zprava):
    print(zprava, file=sys.stderr)
    sys.exit(2)


def nacti_argumenty(argv):
    cislo, do, vse, i = None, None, False, 0
    while i < len(argv):
        a = argv[i]
        if a == "--vse":
            vse = True
            i += 1
        elif a == "--do":
            if i + 1 >= len(argv):
                chyba("Chyba: chybí hodnota k --do.")
            v = argv[i + 1]
            try:
                n = int(v)
            except ValueError:
                chyba(f"Chyba: neplatný počet generací {v}.")
            if n < 1:
                chyba(f"Chyba: neplatný počet generací {v}.")
            do = n
            i += 2
        elif a.startswith("-"):
            chyba(f"Chyba: neznámý přepínač {a}.")
        else:
            if cislo is not None:
                chyba("Chyba: více čísel.")
            try:
                cislo = int(a)
            except ValueError:
                chyba(f"Chyba: neplatné číslo {a}.")
            if cislo < 1:
                chyba(f"Chyba: neplatné číslo {a}.")
            i += 1
    return cislo, do, vse


CISLO, DO, VSE = nacti_argumenty(sys.argv[1:])

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ns = {}
try:
    ns = osoby_data.soubor(os.path.join(ROOT, "data", "osoby.py"))
except FileNotFoundError:
    pass
P = {k: v for k, v in ns.get("P", {}).items() if isinstance(k, int)}
SAME = {k: v for k, v in (ns.get("SAME") or {}).items() if isinstance(k, int) and isinstance(v, int)}

MESICE = "led|únor|břez|dub|květ|červ|srp|září|říj|list|pros"
RE_DEN = re.compile(rf"\d{{1,2}}\. ?(?:\d{{1,2}}\.|[IVX]{{1,4}}\.|(?:{MESICE})\w*) ?\d{{4}}")
RE_ZACATEK = re.compile(r"\*?\s*(?:(?:asi|kolem|okolo|cca|ca|nejspíš|snad|před|po|mezi|od|pokř\w*)\.?\s+|[~≈]\s*)*(?:\d{1,2}\.\s*){0,2}(\d{4})")
RE_MEZ = r"\b%s\s+(?:r\.\s*|roce\s+|rokem\s+)?(?:[\d.]+\s*){0,2}?(\d{4})"
RE_ROK = re.compile(r"\d{4}")
ROK = datetime.date.today().year
HRANICE = ROK - 100


def resolve(n):
    seen = set()
    while n in SAME and n not in seen:
        seen.add(n)
        n = SAME[n]
    return n


def znamy_reseny(r):
    d = P.get(r)
    return d is not None and d.get("st") != "unk"


def gen(k):
    return k.bit_length()


def nazev(n):
    d = P.get(resolve(n))
    if not d:
        return "?"
    j = d.get("n")
    return str(j) if j else "?"


# All numbers that can appear as persons or tree positions.
U = set(P)
for _a, _b in SAME.items():
    U.add(_a)
    U.add(_b)

# rod[x] = all u in U whose ancestor path (u, u//2, ...) contains x.
rod = {}
for _u in U:
    _a = _u
    while _a >= 1:
        rod.setdefault(_a, []).append(_u)
        _a //= 2


def meze(text):
    """„před 1895“ → (None, 1895); „po 1807 a před 1822“ → (1807, 1822); přesný rok → (None, None)."""
    od, do = re.search(RE_MEZ % "po", text), re.search(RE_MEZ % "před", text)
    return int(od[1]) if od else None, int(do[1]) if do else None


def slozit(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def snatky(d, partner):
    """Fakta × osoby; když jich má víc, jen to, které jmenuje partnera (vdovec se ženil dvakrát)."""
    vse = [f for f in fakty(d) if f.startswith("×")]
    jmeno = [slozit(x) for x in re.findall(r"[^\W\d_]+", str(partner or "").split("(")[0])]
    if len(vse) < 2 or len(jmeno) < 2:
        return vse
    kmeny = [x[:max(3, len(x) - 2)] for x in (jmeno[0], jmeno[-1])]
    jmenuji = [f for f in vse if all(any(w.startswith(k) for w in re.findall(r"[^\W\d_]+", slozit(f))) for k in kmeny)]
    return jmenuji or vse


def visi(k):
    """Known resolved persons hanging on k: k and all its known ancestors, also through SAME."""
    videne_poz = set()
    osoby = set()
    zas = [k]
    while zas:
        x = zas.pop()
        if x in videne_poz:
            continue
        videne_poz.add(x)
        r = resolve(x)
        if znamy_reseny(r):
            osoby.add(r)
        zas.extend(rod.get(x, ()))
        if r != x and r not in videne_poz:
            zas.append(r)
    return osoby


def vyber_osob():
    if CISLO is None:
        return None
    r = resolve(CISLO)
    if r not in P:
        chyba(f"Chyba: neznámé číslo {CISLO}.")
    return visi(r)


VYBER = vyber_osob()


def v_rozsahu(k):
    if VYBER is not None and k not in VYBER:
        return False
    if DO is not None and gen(k) > DO:
        return False
    return True


def fakty(d):
    f = d.get("f") or []
    if isinstance(f, str):
        f = [f]
    return [str(x).strip() for x in f if x is not None]


def ma_den(d, znak):
    # Den jen před první čárkou: „× Marie Malá, děti od 1. 2. 1790“ den svatby neříká.
    return any(f.startswith(znak) and den_pred_carkou(f) for f in fakty(d))


def den_pred_carkou(fakt):
    return bool(RE_DEN.search(fakt.split(",")[0]))


def birth_years(k):
    d = P.get(resolve(k))
    if not d:
        return []
    out = []
    for f in fakty(d):
        if f.startswith("*"):
            m = RE_ROK.search(f)
            if m:
                out.append(int(m.group()))
    yv = d.get("y")
    if yv is not None:
        m = RE_ZACATEK.match(re.split(r"[–-]", str(yv).strip(), maxsplit=1)[0])   # „* ? – po 1750“ narození neříká
        if m:
            out.append(int(m[1]))
    return out


def text_smrti(d):
    """Text s rokem úmrtí: fakt †, část y za †, konec rozsahu let („1826–1895“, „* ? – po 1750“); jinak ""."""
    y = str(d.get("y") or "")
    for f in [f.split(",")[0] for f in fakty(d) if f.startswith("†")] + [y[y.find("†"):] if "†" in y else ""]:
        if RE_ROK.search(f):
            return f
    casti = re.split(r"[–-]", y, maxsplit=1)   # „* 1950–1955“ je narození mezi roky, ne úmrtí
    if len(casti) == 2 and RE_ROK.search(casti[1]) and ("*" not in y or re.match(r"\s*(před|po)\b", casti[1])):
        return casti[1]
    return ""


def rok_smrti(d):
    """Rok úmrtí; 0 = zemřel, rok neznáme; None = o úmrtí nic."""
    m = RE_ROK.search(text_smrti(d))
    if m:
        return int(m.group())
    return 0 if "†" in str(d.get("y") or "") or any(f.startswith("†") for f in fakty(d)) else None


def ma_smrt(d):
    return rok_smrti(d) is not None


def muze_zit(k):
    d = P[k]
    if re.search(r"Žij[íú]c", f"{d.get('note') or ''} {d.get('y') or ''}"):
        return True
    roky = birth_years(k)
    if not roky or ma_smrt(d):
        return False
    return min(roky) > HRANICE


def okno(lo, hi):
    if lo is None or hi is None:
        return "roky neznámé"
    if hi > ROK:
        hi = ROK
    return f"{lo}-{hi}"


def okno_narozeni(k):
    roky, deti, d = birth_years(k), birth_years(k // 2), P[k]
    podle_deti = (min(deti) - 50, min(deti) - 16) if deti else None
    if roky:
        zacatek = [f.split(",")[0] for f in fakty(d) if f.startswith("*") and RE_ROK.search(f)] + [re.split(r"[–-]", str(d.get("y") or ""))[0]]
        lo, hi = meze(zacatek[0])
        if lo is None and hi is None:
            return okno(roky[0] - 2, roky[0] + 2)
        if lo is None:
            lo = podle_deti[0] if podle_deti and podle_deti[0] < hi else hi - 20
        if hi is None:
            hi = podle_deti[1] if podle_deti and podle_deti[1] > lo else lo + 20
        return okno(lo, hi)
    return okno(*podle_deti) if podle_deti else "roky neznámé"


def okno_snatek(k):
    deti = birth_years(k // 2)
    if not deti:
        return "roky neznámé"
    c = deti[0]
    return okno(c - 15, c + 1)


def okno_smrti(k):
    smrt = rok_smrti(P[k])
    od, do = meze(text_smrti(P[k]))
    if smrt and od is None and do is None:
        return okno(smrt - 2, smrt + 2)
    deti, moje = birth_years(k // 2), birth_years(k)
    lo = deti[0] if deti else moje[0] if moje else do - 50 if do else None
    hi = moje[0] + 100 if moje else deti[0] + 85 if deti else od + 50 if od else None
    if od is not None:
        lo, hi = od, hi if hi and hi > od else od + 20
    if do is not None:
        lo, hi = lo if lo < do else do - 20, do
    if not deti and od is None and do is None:
        return "roky neznámé"
    return okno(lo, hi)


def chybi_snatek(k):
    c = k // 2
    for p in (2 * c, 2 * c + 1):
        d = P.get(resolve(p))
        if d and any(den_pred_carkou(f) for f in snatky(d, (P.get(resolve(p ^ 1)) or {}).get("n"))):
            return False
    return True


def je_reprezentant(k, lidi):
    c = k // 2
    a, b = 2 * c, 2 * c + 1
    if a in lidi:
        return k == a
    if b in lidi:
        return k == b
    return False


# Section 1
slabe = []
for k in P:
    if k <= 1 or not znamy_reseny(k):   # i druhé místo téhož předka (SAME): vazba na dítě je tam jiná
        continue
    if (VYBER is not None and resolve(k) not in VYBER) or (DO is not None and gen(k) > DO):
        continue
    if P[k].get("st") not in ("prob", "mh"):
        continue
    pocet = len(visi(k))
    radek = f"{k:>6}  {nazev(k):<30}  {P[k].get('st'):<4}  dítě: {nazev(k // 2):<30}  lidí: {pocet}"
    slabe.append((-pocet, k, radek))
slabe.sort(key=lambda x: (x[0], x[1]))
slabe_radky = [x[2] for x in slabe]

# Section 2
lidi = []
for k in P:
    if k <= 1 or k in SAME or not znamy_reseny(k):
        continue
    if not v_rozsahu(k):
        continue
    if not muze_zit(k):
        lidi.append(k)
lidi_mnozina = set(lidi)

udalosti = []
for k in sorted(lidi, key=lambda x: (gen(x), x)):
    d = P[k]
    if not ma_den(d, "*"):
        udalosti.append((gen(k), k, 0, f"g{gen(k):<2} {k:>6}  {nazev(k):<30}  "
                                      f"narození  {okno_narozeni(k)}"))
    if je_reprezentant(k, lidi_mnozina) and chybi_snatek(k):
        udalosti.append((gen(k), k, 1, f"g{gen(k):<2} {k:>6}  {nazev(k):<30}  "
                                      f"sňatek    {okno_snatek(k)}"))
    if not ma_den(d, "†"):
        udalosti.append((gen(k), k, 2, f"g{gen(k):<2} {k:>6}  {nazev(k):<30}  "
                                      f"úmrtí    {okno_smrti(k)}"))
udalosti.sort(key=lambda x: (x[0], x[1], x[2]))
udalosti_radky = [x[3] for x in udalosti]


def vypis(radky):
    if VSE or len(radky) <= 15:
        for r in radky:
            print(r)
    else:
        for r in radky[:15]:
            print(r)
        print(f"… a dalších {len(radky) - 15} (--vse)")


print("== Slabé vazby")
vypis(slabe_radky)
print()
print("== Chybějící události")
vypis(udalosti_radky)
print()
print(f"Celkem: slabé vazby {len(slabe_radky)}, chybějící události {len(udalosti_radky)}")
