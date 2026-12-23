"""Testy tištěné knihy: tools/sazba.py (typografie) a tools/kniha.py nad ukázkovou rodinou (jen HTML, bez prohlížeče).

Z kořene repozitáře:
  python3 -I tests/kniha/test_kniha.py
  (Windows: python -I -X utf8 tests/kniha/test_kniha.py)
Založí dočasný projekt s ukázkovými daty (novy_projekt.py --ukazka), knihu sestaví s --bez-pdf a kontroluje HTML.
"""
import importlib.util, json, os, re, shutil, subprocess, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILL = os.path.join(REPO, "skills", "rodokmen")
NBSP = "\u00a0"
vysledky = []


def ok(nazev, podminka, detail=""):
    vysledky.append(bool(podminka))
    print(("OK   " if podminka else "CHYBA"), nazev, "" if podminka else detail)


spec = importlib.util.spec_from_file_location("sazba", os.path.join(SKILL, "tools", "sazba.py"))
sazba = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sazba)

ok("předložka v", sazba.typo("bydlel v Holicích") == f"bydlel v{NBSP}Holicích")
ok("dvě předložky za sebou", sazba.typo("a v lese") == f"a{NBSP}v{NBSP}lese")
ok("datum", sazba.typo("14. 2. 1890") == f"14.{NBSP}2.{NBSP}1890")
ok("čp.", sazba.typo("čp. 112") == f"čp.{NBSP}112")
ok("rozsah let", sazba.typo("1850-1910") == "1850–1910")
ok("rozsah let s pomlčkou", sazba.typo("1850 - 1910") == f"1850{NBSP}– 1910")
ok("pomlčka ve větě zůstane", sazba.typo("kovář - a mlynář") == f"kovář{NBSP}– a{NBSP}mlynář")
ok("pomlčka ve větě na čárku", sazba.typo("kovář - a mlynář", carky=True) == f"kovář, a{NBSP}mlynář")
ok("uvozovky", sazba.typo('řekl "dost"') == "řekl „dost“")
ok("symbol narození", sazba.typo("* 1890 Holice") == f"*{NBSP}1890 Holice")
ok("inline kurzíva, ne hvězdička narození", sazba.inline("*Liber natorum*, * 1890") == f"<em>Liber natorum</em>, *{NBSP}1890")

spec = importlib.util.spec_from_file_location("kniha", os.path.join(SKILL, "tools", "kniha.py"))
kniha_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kniha_mod)
slova = ("rok", "roky", "let")
ok("skloňování let", [kniha_mod.sklon(n, slova) for n in (1, 3, 5, 12, 21, 22, 34, 112)] ==
   ["rok", "roky", "let", "let", "let", "roky", "roky", "let"])
jmena = ["Řehoř", "Rada", "Šimek", "Sedlák", "Chalupa", "Hora", "Cibulka", "Čech", "Žák", "Zeman", "Ábel"]
ok("české řazení (č, ch, ř, š, ž)", sorted(jmena, key=kniha_mod.sazba_klic) ==
   ["Ábel", "Cibulka", "Čech", "Hora", "Chalupa", "Rada", "Řehoř", "Sedlák", "Šimek", "Zeman", "Žák"])
ok("písmeno rejstříku Ch", kniha_mod.pismeno_abecedy("Chalupa") == "Ch" and kniha_mod.pismeno_abecedy("Ábel") == "A")
ok("otevřený rozsah = žije", kniha_mod.zije({"y": "1960–"}) and not kniha_mod.zije({"y": "1890–1944"}))

tmp = tempfile.mkdtemp(prefix="kniha_test_")
try:
    proj = os.path.join(tmp, "projekt")
    r = subprocess.run([sys.executable, "-I", os.path.join(SKILL, "tools", "novy_projekt.py"), proj, "--ukazka"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok("ukázkový projekt založen", r.returncode == 0, r.stdout[-400:] + r.stderr[-400:])
    ok("písma knihy v projektu", os.path.exists(os.path.join(proj, "kniha", "pisma", "Newsreader-Regular.ttf")))
    ok("kniha.py a sazba.py v tools/", all(os.path.exists(os.path.join(proj, "tools", f)) for f in ("kniha.py", "sazba.py")))
    kniha = [sys.executable, "-I", "-X", "utf8", os.path.join(proj, "tools", "kniha.py")]
    r = subprocess.run(kniha + ["init"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=proj)
    ok("init", r.returncode == 0 and os.path.exists(os.path.join(proj, "kniha", "varianty.json")), r.stderr[-400:])
    p = os.path.join(proj, "kniha", "varianty.json")
    konf = json.load(open(p, encoding="utf-8"))
    konf["varianty"]["hlavni"].update(jmeno="Petr Novák", genitiv="Petra", rod="m", podnazev="Novákovi a Kučerovi")
    konf["varianty"]["sk"] = dict(konf["varianty"]["hlavni"], jazyk="sk")
    json.dump(konf, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    r = subprocess.run(kniha + ["hlavni", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=proj)
    ok("sestavení HTML", r.returncode == 0, r.stdout[-600:] + r.stderr[-600:])
    h = open(os.path.join(proj, "kniha", "vystup", "hlavni", "kniha.html"), encoding="utf-8").read()
    for k in ("c-1", "k-nejblizsi", "k-vejir", "c-2", "r8", "r15", "c-3", "k-mapa", "k-doba", "c-4", "k-konec",
              "k-predkove", "k-prilohy"):
        ok(f"kapitola {k}", f"QQ{k}QQ" in h)
    ok("pořadí: části I–IV, pak rodinné listy a přílohy",
       h.index("QQc-1QQ") < h.index("QQc-2QQ") < h.index("QQc-3QQ") < h.index("QQc-4QQ") < h.index("QQk-predkoveQQ")
       < h.index("QQk-prilohyQQ"))
    rod8 = h[h.index("QQr8QQ"):h.index("QQr9QQ")]
    ok("příběh s rod: 8 je v kapitole Nováků", re.search(r"Kovář\sJakub\sa\sdům", rod8))
    ok("kontext rodu: vztah ke čtenáři", re.search(r"Tohle\sje\srod\stvého\spradědečka\sJana,\statínka\stvého\sdědečka\sFrantiška", rod8))
    ok("hlas rodiny na otvíráku", "Vyprávěl tvůj táta Josef" in rod8)
    ok("stará mapa a dům se zlatým kroužkem", 'class="otv-img"' in rod8 and 'class="kruh' in rod8)
    ok("rodinné jméno Novákovi, bez Po meči a V číslech", "Novákovi" in h and "Po meči" not in h and "V číslech" not in h)
    ok("každý rod má vlastní výřez staré mapy", len(set(re.findall(r"img/stara_([\w-]+)\.jpg", h))) == 8)
    ok("mapa s reliéfem a větou o rodech", '<image href="img/relief.jpg"' in h and re.search(r"Na\strzích\sa\spoutích", h))
    ok("časová osa", h.count('class="osa-u') >= 5)
    nejbl = h[h.index("QQk-nejblizsiQQ"):h.index("QQk-vejirQQ")]
    ok("žijící rodiče v části I jen jménem", "Josef Novák" in nejbl and "1952" not in nejbl and "1955" not in nejbl)
    ok("statická písma z kniha/pisma (ne variabilní: Type3 v PDF)", "Newsreader-Regular.ttf" in h and "font-variation-settings" not in h)
    ok("zápis z kapitoly rodu se v rodinných listech neopakuje", len(re.findall(r"img/z_ukazka_krest_jan_novak_1890[\w-]*\.jpg", h)) == 1)
    ok("prameny po archivech", h.count('class="pr-arch"') >= 1 and h.count("SOA Zámrsk") == 1)
    ok("obálka bez fotky má kresbu vějíře", 'class="ob-kresba"' in h)
    nevime = h[h.index("QQx-nevimeQQ"):h.index("QQx-otazkyQQ")]
    ok("co ještě nevíme: nejvýš tři otázky", 1 <= nevime.count('class="otazka') <= 3, nevime.count('class="otazka'))
    otazky = h[h.index("QQx-otazkyQQ"):h.index("QQx-hloubkaQQ")]
    n_ot = otazky.count('class="otazka cislovana"')
    ok("otázky pro rodinu: 3 až 9", 3 <= n_ot <= 9, n_ot)
    ok("otázka s věkem předka", re.search(r"tehdy měla?\s\d+\s(let|roky)", otazky))
    roky = [int(x) for x in re.findall(r"V\s\w+\s(19\d\d)", otazky)]
    ok("rok v otázkách roste", len(roky) >= 2 and roky == sorted(roky), roky)
    ok("tvar podle čtenáře (rod m)", "chtěl být" in h and "chtěl(a)" not in h)
    ok("tvůj příběh: osm stran s řádky", h[h.index("QQx-pribehQQ"):].count('class="psani') == 8)
    ok("žijící bez faktů", "1980 Pardubice" not in h)
    ns = {}
    exec(open(os.path.join(proj, "data", "osoby.py"), encoding="utf-8").read(), ns)
    zijici = [x["n"] for x in ns["P"].values() if kniha_mod.zije(x)]
    vety = re.findall(r"[^.?]*se\svzali[^.?]*", otazky)
    ok("svatby jen zemřelých", zijici and not any(z in v for z in zijici for v in vety), vety)
    ok("bez žargonu (Ukázka) z faktů", "(Ukázka" not in h[h.index("QQk-predkoveQQ"):h.index("QQk-konecQQ")])
    ok("rejstřík jmen", "QQk-seznamQQ" in h and 'class="rj"' in h)
    ok("pevná mezera v textu", NBSP in h)
    r = subprocess.run(kniha + ["sk", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=proj)
    hs = open(os.path.join(proj, "kniha", "vystup", "sk", "kniha.html"), encoding="utf-8").read()
    ok("slovenská varianta", r.returncode == 0 and "Teraz je rad na tebe" in hs and "Otázky pre rodinu" in hs, r.stderr[-400:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\n{sum(vysledky)}/{len(vysledky)} prošlo")
sys.exit(0 if all(vysledky) else 1)
