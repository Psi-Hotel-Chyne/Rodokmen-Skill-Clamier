"""Testy drobných oprav: roky ve vějíři a na webu (years), brzda po čekání na slot (slusne.pockej),
deník, hypotézy a otázky bez stavu nehlásí kontrola.py nic (web Matriky je tak neukazuje).

Z kořene repozitáře:
  python3 -I tests/drobne/test_drobne.py
  (Windows: python -I -X utf8 tests/drobne/test_drobne.py)
Nic nestahuje: brzda jen rezervuje sloty v dočasném stavu, kontrola běží v dočasném projektu.
"""
import importlib.util, os, shutil, subprocess, sys, tempfile, threading, time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(REPO, "skills", "rodokmen", "tools")
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="drobne_slusne_")
vysledky = []


def nacti(jmeno, slozka=TOOLS):
    spec = importlib.util.spec_from_file_location(jmeno, os.path.join(slozka, jmeno + ".py"))
    m = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(m)
    except SystemExit:   # fan_chart.py při načtení kreslí i plakát; bez funkčního Chrome skončí, funkce už ale má
        if not hasattr(m, "years"):
            raise
    return m


def ok(nazev, podminka, detail=""):
    vysledky.append(bool(podminka))
    print(("OK   " if podminka else "CHYBA"), nazev, "" if podminka else detail)


# 1) roky: horní odhad úmrtí se neztratí, nejisté úmrtí má otazník – web i vějíř stejně
vejir = tempfile.mkdtemp(prefix="drobne_vejir_")   # fan_chart.py při importu čte data/osoby.py
os.makedirs(os.path.join(vejir, "data"))
os.makedirs(os.path.join(vejir, "tools"))
with open(os.path.join(vejir, "data", "osoby.py"), "w", encoding="utf-8") as f:
    f.write("P = {1: dict(n='Petr Novák', y='1990')}\n")
shutil.copy(os.path.join(TOOLS, "fan_chart.py"), os.path.join(vejir, "tools"))
shutil.copy(os.path.join(TOOLS, "osoby_data.py"), os.path.join(vejir, "tools"))
for modul, slozka in (("export_web", TOOLS), ("fan_chart", os.path.join(vejir, "tools"))):
    years = nacti(modul, slozka).years
    for y, cekam in (("1889 – před 1936", "1889–před 1936"), ("1849 – 1901 (?)", "1849–1901?"),
                     ("1820 – po 1852", "1820–po 1852"), ("asi 1795 – asi 1850", "≈1795–≈1850"), ("1820 – 1890", "1820–1890")):
        if modul == "export_web":   # Matrika na webu píše údaj tak, jak je v datech; bez mezer jen dva holé roky
            cekam = "1820–1890" if y == "1820 – 1890" else y
        ok(f"{modul}.years({y!r})", years(y) == cekam, f"vyšlo {years(y)!r}, čekal jsem {cekam!r}")

# 2) brzda: dotaz čeká na slot, mezitím jiné vlákno web zastaví → dotaz neodejde
sl = nacti("slusne")
host = "digi.archives.cz"   # limit 4 s mezi dotazy
sl.pockej(host, obrazek=False)   # první dotaz projde hned, další čeká ~4 s
vysledek = []


def druhy():
    try:
        sl.pockej(host, obrazek=False)
        vysledek.append("odešel")
    except sl.Zastaveno:
        vysledek.append("zastaven")


t = threading.Thread(target=druhy)
t.start()
time.sleep(0.5)
try:
    sl.zastav(host, "test: 429 během čekání")
except sl.Zastaveno:
    pass
t.join(10)
ok("brzda: zastavení během čekání na slot", vysledek == ["zastaven"], f"druhý dotaz: {vysledek}")

# po čekání se stopka čte pod zámkem: dokud ho někdo drží, dotaz neodejde; jakmile ho pustí, jde hned (ne po celých sekundách)
sl2 = "www.portafontium.eu"
sl.pockej(sl2, obrazek=False)
konec = []
t = threading.Thread(target=lambda: (sl.pockej(sl2, obrazek=False), konec.append(time.time())))
zacatek = time.time()
t.start()
time.sleep(0.3)   # rezervace slotu už proběhla
with sl._Zamek(sl._cesta(sl._skupina(sl2)[0]) + ".lock"):
    time.sleep(max(0, zacatek + 10.8 - time.time()))
    drzi = not konec
pusteno = time.time()
t.join(15)
ok("brzda: po čekání dotaz počká na zámek a pak jde hned", drzi and konec and konec[0] - pusteno < 0.5, f"{drzi} {konec} {pusteno}")
# zápis stavu přežije krátké PermissionError (Windows: soubor má otevřený čtenář)
puvodni, pokusy = sl.os.replace, []


def replace(a, b):
    pokusy.append(1)
    if len(pokusy) < 3:
        raise PermissionError("obsazeno")
    return puvodni(a, b)


sl.os.replace = replace
try:
    cesta = os.path.join(os.environ["SLUSNE_STAV"], "zkouska.json")
    sl._uloz(cesta, {"a": 1})
finally:
    sl.os.replace = puvodni
ok("brzda: zápis stavu zopakuje obsazený soubor", sl._nacti(cesta) == {"a": 1} and len(pokusy) == 3, pokusy)

# 3) kontrola: otázka bez stavu ani citlivé slovo v hypotéze a v deníku se nehlásí
d = tempfile.mkdtemp(prefix="drobne_kontrola_")
try:
    os.makedirs(os.path.join(d, "data"))
    os.makedirs(os.path.join(d, "tools"))
    for n in ("kontrola.py", "export_web.py", "osoby_data.py"):
        shutil.copy(os.path.join(TOOLS, n), os.path.join(d, "tools"))
    P = {1: dict(n="Petr Novák", st="doc", f=["* 1990"])}
    with open(os.path.join(d, "data", "osoby.py"), "w", encoding="utf-8") as f:
        f.write(f"P = {P!r}\n"
                "ISSUES = [('Kde se narodil Jan?', 'Hledáme křest v Hořicích.'), ('Otec Anny', 'Otevřené: nevíme.'), ('Matka Anny', 'Otevřené (12. 11. 2026): nevíme.'), ('Děd', 'Vyřešeno 13. 11. 2026: ano.')]\n"
                "HYPOTEZY = [dict(nadpis='Rozvod 1975', text='Anna se v roce 1975 rozvedla a odstěhovala.')]\n")
    with open(os.path.join(d, "data", "research_log.md"), "w", encoding="utf-8") as f:
        f.write("| # | datum | zdroj | rozsah | hledáno | výsledek | citace |\n|---|---|---|---|---|---|---|\n"
                "| 1 | 2026-01-01 | Matrika N 1780–1800 | sn. 5 | křest 1789 | nemanželské dítě 1789, matka Anna | – |\n"
                "| 2 | 2026-01-02 | Matrika O 1780–1800 a obecní kronika | – | sňatek 1789 | v kronice: rozvod 1975 u vnuka | – |\n")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(d, "tools", "kontrola.py")],
                       capture_output=True, text=True, encoding="utf-8")
    out = r.stdout + r.stderr
    ok("kontrola: deník ani hypotézy na web Matriky nejdou, CITLIVÉ se nehlásí", "CITLIVÉ" not in out and "Traceback" not in out, out)
    ok("kontrola: ISSUES bez stavu se nehlásí, Matrika štítek neukazuje", "ISSUES" not in out, out)
    # chybné záznamy nesmí kontrolu shodit; citlivé slovo v položce hypotézy a v těsně zapsaném řádku deníku se zachytí
    with open(os.path.join(d, "data", "osoby.py"), "w", encoding="utf-8") as f:
        f.write(f"P = {P!r}\n"
                "ISSUES = [('Jen otázka',), (), {'a': 1}, 'Otevřené: v pořádku', ('Bez stavu', 'Hledáme.')]\n"
                "HYPOTEZY = [dict(nadpis='Rod', text='Nic.', polozky=[('Jan', 'rozvod 1975'), ('Anna',), 5])]\n")
    with open(os.path.join(d, "data", "research_log.md"), "w", encoding="utf-8-sig", newline="") as f:
        f.write("| # | datum | zdroj |\n|---|---|---|\n| 1 | x\n|3|2026-01-03|kronika: rozvod 1975 u vnuka|\n")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(d, "tools", "kontrola.py")],
                       capture_output=True, text=True, encoding="utf-8")
    out = r.stdout + r.stderr
    ok("kontrola: chybné ISSUES, položky hypotézy a řádky deníku ji neshodí, chybné ISSUES hlásí", "Traceback" not in out
       and "CHYBA: ISSUES[0]" in out and "CHYBA: ISSUES[1]" in out and "CHYBA: ISSUES[2]" in out, out)
finally:
    shutil.rmtree(d, ignore_errors=True)

print(f"\n{sum(vysledky)}/{len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
