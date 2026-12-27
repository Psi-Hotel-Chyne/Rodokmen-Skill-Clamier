"""Test dvou hlášení v tools/kontrola.py: předek doložený přes slabší článek a sňatek jen s datem a jménem.
Vymyšlená rodina v dočasném projektu, nic nestahuje.

Z kořene repozitáře:
  python3 -I tests/kontrola/test_retez.py skills/rodokmen/tools/kontrola.py
"""
import os, shutil, subprocess, sys, tempfile

KONTROLA = os.path.abspath(sys.argv[1])
V = []


def kontrola(P, same={}):
    with tempfile.TemporaryDirectory(prefix="kontrola_retez_") as d:
        for s in ("data", "tools"):
            os.makedirs(os.path.join(d, s))
        shutil.copy(KONTROLA, os.path.join(d, "tools", "kontrola.py"))
        shutil.copy(os.path.join(os.path.dirname(KONTROLA), "osoby_data.py"), os.path.join(d, "tools"))
        with open(os.path.join(d, "data", "osoby.py"), "w", encoding="utf-8") as f:
            f.write(f"P = {P!r}\nSAME = {same!r}\n")
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(d, "tools", "kontrola.py"), "--vse"],
                           capture_output=True, text=True, encoding="utf-8")
        return r.stdout + r.stderr


def check(nazev, ok, detail=""):
    V.append(bool(ok))
    print(("OK   " if ok else "CHYBA ") + nazev + ("" if ok else f"\n    {detail}"))


def osoba(n, st="doc", f=(), note=""):
    return dict(n=n, y="1700–1760", st=st, f=list(f), r=[], note=note)


RETEZ = {1: osoba("Jan Novák"), 2: osoba("Petr Novák"), 4: osoba("Josef Novák", "prob"), 8: osoba("Karel Novák"),
         9: osoba("Anna Malá", note="napojení pravděpodobné, vede přes 4"), 16: osoba("Václav Novák")}
v = kontrola(RETEZ)
check("předci nad pravděpodobným článkem jsou v jednom hlášení", "2 předků je doc" in v and "přes 4 (Josef Novák, prob): 8, 16" in v, v)
v = kontrola({**RETEZ, 8: osoba("Karel Novák", note="povoláním pravděpodobně kovář")})
check("nejisté povolání není nejistá vazba", "přes 4 (Josef Novák, prob): 8, 16" in v, v)
DVAKRAT = {1: osoba("Jan Novák"), 2: osoba("Petr Novák"), 3: osoba("Marie Malá"), 4: osoba("Josef Novák", "prob"), 8: osoba("Karel Novák")}
v = kontrola({**DVAKRAT, 16: osoba("Václav Novák")}, {12: 8})
check("předek dvakrát ve stromu: stačí jedna pevná cesta", "slabší článek" not in v, v)
v = kontrola({**DVAKRAT, 4: osoba("Josef Novák"), 8: osoba("Karel Novák", "prob"), 16: osoba("Václav Novák")}, {12: 8, 8: 12})
check("kruh v SAME kontrolu nezacyklí", "Traceback" not in v and "Recursion" not in v, v)
v = kontrola({**DVAKRAT, 3: osoba("Marie Malá", "prob")}, {12: 8})
check("předek dvakrát ve stromu, obě cesty slabé", "přes 4 (Josef Novák, prob): 8" in v, v)
v = kontrola({**RETEZ, 4: osoba("Josef Novák")})
check("bez slabšího článku nic nehlásí", "slabší článek" not in v, v)


def snatek(*fakty):
    return kontrola({1: osoba("Jan Novák"), 2: osoba("Petr Novák", f=fakty), 3: osoba("Marie Malá")})


for fakty in (["× květen 1789 Marie Malá"], ["× XI 1789 Marie Malá"], ["× asi 1789, Anna Tichá (1. manželka)", "× 1792, Marie Malá"]):
    v = snatek(*fakty)
    check(f"sňatek bez místa se nehlásí: {fakty[0]}", "bez čárky" not in v and "není v mista.json" not in v, v)
v = snatek("× květen 1789 Holice Marie Malá")
check("chybějící čárka za obcí se hlásí dál", "… Holice, Marie Malá“" in v, v)
v = snatek("× 1849, Řetová, Marie Malá")
check("neznámá obec se hlásí dál", "není v mista.json" in v and "Řetová" in v, v)

print(f"\n{sum(V)} z {len(V)} správně")
sys.exit(0 if all(V) else 1)
