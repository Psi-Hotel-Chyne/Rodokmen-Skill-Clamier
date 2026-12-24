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
import os
import re
import sys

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
    with open(os.path.join(ROOT, "data", "osoby.py"), encoding="utf-8-sig") as fh:
        exec(fh.read(), ns)
except FileNotFoundError:
    pass
P = {k: v for k, v in ns.get("P", {}).items() if isinstance(k, int)}
SAME = {k: v for k, v in (ns.get("SAME") or {}).items() if isinstance(k, int) and isinstance(v, int)}

RE_DEN = re.compile(r"\d{1,2}\. ?\d{1,2}\. ?\d{4}")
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
    return any(f.startswith(znak) and RE_DEN.search(f.split(",")[0]) for f in fakty(d))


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
        ys = str(yv).strip()
        if ys[:1] == "*" or ys[:1].isdigit():
            m = RE_ROK.search(ys)
            if m:
                out.append(int(m.group()))
    return out


def rok_smrti(d):
    """Rok úmrtí z faktu † nebo z rozsahu let („1826–1895“); 0 = zemřel, rok neznáme; None = o úmrtí nic."""
    y = str(d.get("y") or "")
    for f in [f for f in fakty(d) if f.startswith("†")] + [y[y.find("†"):] if "†" in y else ""]:
        m = RE_ROK.search(f)
        if m:
            return int(m.group())
    casti = re.split(r"[–-]", y, maxsplit=1)
    if len(casti) == 2 and casti[1].strip(" ?") and "*" not in y:
        m = re.search(r"\d{4}", casti[1])
        if m:
            return int(m.group())
    return 0 if "†" in y or any(f.startswith("†") for f in fakty(d)) else None


def smrt_jen_mez(d):
    """„† před 1895“ nebo „1826 – před 1895“ je mez, ne rok."""
    return bool(re.search(r"(†|[–-])\s*(\?\s*)?(před|po)\b", " ".join(fakty(d)) + " " + str(d.get("y") or "")))


def ma_smrt(d):
    return rok_smrti(d) is not None


def muze_zit(k):
    d = P[k]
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
    roky = birth_years(k)
    if roky:
        b = roky[0]
        return okno(b - 2, b + 2)
    deti = birth_years(k // 2)
    if deti:
        c = min(deti)
        return okno(c - 50, c - 16)
    return "roky neznámé"


def okno_snatek(k):
    deti = birth_years(k // 2)
    if not deti:
        return "roky neznámé"
    c = deti[0]
    return okno(c - 15, c + 1)


def okno_smrti(k):
    smrt = rok_smrti(P[k])
    if smrt and not smrt_jen_mez(P[k]):
        return okno(smrt - 2, smrt + 2)
    deti = birth_years(k // 2)
    if not deti:
        return "roky neznámé"
    c = deti[0]
    moje = birth_years(k)
    if moje:
        hi = moje[0] + 100
    else:
        hi = c + 85
    return okno(c, hi)


def chybi_snatek(k):
    c = k // 2
    for p in (2 * c, 2 * c + 1):
        d = P.get(resolve(p))
        if d and ma_den(d, "×"):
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
    if k <= 1 or k in SAME or not znamy_reseny(k):
        continue
    if not v_rozsahu(k):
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
