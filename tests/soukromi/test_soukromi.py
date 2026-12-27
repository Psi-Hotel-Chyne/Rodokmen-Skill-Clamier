"""Soukromí na webu: kdo může žít, nezletilí, citlivá slova, víc odpovědí na rodinnou otázku, vyřazené obrázky.
Spuštění: python -I -X utf8 -m pytest tests/soukromi/test_soukromi.py -q"""
import datetime, hashlib, importlib.util, json, os, re, shutil, subprocess, sys

import pytest

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen")
TOOLS = os.path.join(SKILL, "tools")
LETOS = datetime.date.today().year
PY = [sys.executable, "-I", "-X", "utf8"]


def modul(jmeno):
    if TOOLS not in sys.path:
        sys.path.insert(0, TOOLS)
    spec = importlib.util.spec_from_file_location(jmeno, os.path.join(TOOLS, jmeno + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def vzor(tmp_path_factory):
    p = tmp_path_factory.mktemp("vzor") / "projekt"
    r = subprocess.run(PY + [os.path.join(TOOLS, "novy_projekt.py"), str(p), "--ukazka"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return p


@pytest.fixture
def projekt(vzor, tmp_path):
    return shutil.copytree(vzor, tmp_path / "projekt")


def spust(p, nastroj, *args):
    r = subprocess.run(PY + [str(p / "tools" / nastroj), *args], capture_output=True, text=True, encoding="utf-8", cwd=p)
    return r.returncode, r.stdout + r.stderr


def pridej(p, text):
    with open(p / "data" / "osoby.py", "a", encoding="utf-8") as f:
        f.write("\n" + text + "\n")


def web_json(p, **zmeny):
    cesta = p / "data" / "web.json"
    cfg = json.loads(cesta.read_text(encoding="utf-8-sig"))
    cesta.write_text(json.dumps({**cfg, **zmeny}, ensure_ascii=False), encoding="utf-8")


@pytest.mark.parametrize("osoba, zije", [
    (dict(y=f"* {LETOS - 60}"), True),
    (dict(y=f"{LETOS - 60}–"), True),
    (dict(y=f"* {LETOS - 60}", f=[f"† {LETOS - 5} Holice"]), False),
    (dict(y=f"{LETOS - 60}–?"), False),
    (dict(y=f"{LETOS - 90}–{LETOS - 10}"), False),
    (dict(y=f"† {LETOS - 10}"), False),
    (dict(y=f"* {LETOS - 130}"), False),
    (dict(y="", note="Žijící – údaje jen základní."), True),
    (dict(y=""), False),
    (dict(y="", note="Žijúci – údaje len základné."), True),
    (dict(y="", f=[f"* 4. 3. {LETOS - 60} Lhota čp. 5"]), True),
    (dict(y="", f=[f"* 4. 3. {LETOS - 130} Lhota (křestní list z roku {LETOS - 60})"]), False),
    (dict(y="", f=[f"* 4. 3. {LETOS - 60} Lhota", f"† {LETOS - 5}"]), False),
    (dict(y=f"* {LETOS - 102}–{LETOS - 98}"), True),
    (dict(y=f"* {LETOS - 112}–{LETOS - 108}"), False),
    (dict(y=str(LETOS - 60), f=["× 1980 Praha, vdova po † Josefovi"]), True),
])
def test_same_rule_in_book_check_and_site(osoba, zije):
    for m in ("kniha", "kontrola", "export_struktura"):
        assert modul(m).zije(dict(n="X Y", **osoba)) is zije, m


def test_unmarked_living_ancestor_is_an_error_and_stays_basic_on_site(projekt):
    pridej(projekt, f"P[4] = dict(n='František Novák', y='* {LETOS - 80}', st='fam', f=['* {LETOS - 80} Holice', 'řidič'], r=[])")
    code, out = spust(projekt, "kontrola.py")
    assert code == 1 and "osoba 4 (František Novák)" in out
    code, out = spust(projekt, "export_web.py")
    assert code == 0, out
    site = json.loads((projekt / "web/src/data/site.json").read_text(encoding="utf-8"))
    assert next(x for x in site["people"].values() if x["k"] == 4)["living"] is True


def test_child_under_18_must_be_minor(projekt):
    pridej(projekt, f"ZIJICI.append(dict(id='zkouska-dite', n='Ema Nováková', y={LETOS - 9}, sex='F', rodice=[1]))")
    for nastroj in ("kontrola.py", "export_web.py"):
        code, out = spust(projekt, nastroj)
        assert code == 1 and "minor=True" in out, out


@pytest.mark.parametrize("text, hlasi", [
    ("V roce 1985 byla rozvedená.", True), ("Od roku 1970 dlužil sousedům.", True), ("Onemocněl v roce 1980.", True),
    ("Zemřel v nemocnici roku 1980.", False), ("Lhůtu mu v roce 1980 prodloužili.", False)])
def test_sensitive_words(projekt, text, hlasi):
    (projekt / "data" / "jak_se_zilo_zkouska.md").write_text(f"---\ntitle: X\n---\n\n{text}\n", encoding="utf-8")
    _, out = spust(projekt, "kontrola.py", "--vse")
    assert ("CITLIVÉ (jak_se_zilo_zkouska.md)" in out) is hlasi, out


def test_every_accepted_answer_opens_the_gate_and_dropped_pictures_go(projekt):
    web_json(projekt, prihlaseni=dict(otazka="Pes?", odpoved=["Alík", "Alíček"]))
    img = projekt / "web" / "public" / "img"
    img.mkdir(parents=True, exist_ok=True)
    (img / "vyrazena.jpg").write_bytes(b"x")
    ciste, velikosti = img / "z" / "vyrazena.jpg", projekt / "web" / "src" / "generated" / "scans.json"
    for f in (ciste, velikosti):
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("{}", encoding="utf-8")
    code, out = spust(projekt, "export_web.py")
    assert code == 0, out
    assert not ciste.exists() and not velikosti.exists()   # web sestavený jen z exportu nesmí ukázat starý čistý snímek
    otisky = [hashlib.sha256(f"rodokmen:{x}".encode()).hexdigest() for x in ("alik", "alicek")]
    web = projekt / "web"
    nginx = (web / "nginx.conf").read_text(encoding="utf-8")
    apache = (web / "apache.htaccess").read_text(encoding="utf-8")
    vzorec = re.search(r"%\{HTTP_COOKIE\} !(\S.*)", apache).group(1)
    for o in otisky:
        assert f'"{o}" 1;' in nginx
        assert re.search(vzorec, f"a=1; rodokmen={o}")
        assert o in (web / "netlify/edge-functions/brana.js").read_text(encoding="utf-8")
    assert not re.search(vzorec, "rodokmen=" + "0" * 64)
    assert not (img / "vyrazena.jpg").exists()


def test_name_changes_of_the_living_are_not_published():
    ep = modul("export_pridano")
    site = dict(people={"eva": dict(living=True), "jan": dict(living=False)}, living={"ema": dict(id="ema")})
    zmena = lambda kind, i: dict(date="2026-12-01", kind=kind, id=i, field="name", **{"from": "Staré", "to": "Nové"})
    ep.history = lambda root, today=None: dict({k: {} for k in ep.KINDS}, changes=[
        zmena("people", 3), zmena("people", 8), zmena("living", "ema")])
    ep.pridej(site, {3: "eva", 8: "jan"}, "neexistuje")
    assert [c["slug"] for c in site["changes"]] == ["jan"]


def test_gedcom_skeleton_keeps_only_basics_of_the_living(tmp_path):
    ged = tmp_path / "strom.ged"
    ged.write_text(f"""0 HEAD
1 CHAR UTF-8
0 @I1@ INDI
1 NAME Petr /Novák/
1 SEX M
1 BIRT
2 DATE 14 FEB {LETOS - 40}
2 PLAC Holice
1 OCCU programátor
1 NOTE rozvedený
1 FAMC @F1@
0 @I2@ INDI
1 NAME Jan /Novák/
1 SEX M
1 OCCU řidič
1 FAMS @F1@
0 @I3@ INDI
1 NAME Eva /Dvořáková/
1 SEX F
1 BIRT
2 DATE {LETOS - 70}
1 DEAT Y
1 OCCU švadlena
1 FAMS @F1@
0 @F1@ FAM
1 HUSB @I2@
1 WIFE @I3@
1 CHIL @I1@
0 TRLR
""", encoding="utf-8")
    r = subprocess.run(PY + [os.path.join(TOOLS, "ged_import.py"), str(ged), "@I1@", "--osoby"], capture_output=True, text=True, encoding="utf-8")
    ns = {}
    exec(r.stdout, ns)
    P = ns["P"]
    assert P[1]["y"] == f"* {LETOS - 40}" and P[1]["f"] == [] and P[1]["note"].startswith("Žijící")
    assert P[2]["f"] == [] and P[2]["note"].startswith("Žijící")
    assert P[3]["y"] == f"{LETOS - 70}–?" and "švadlena" in P[3]["f"]
    assert "Zřejmě žijící (2)" in r.stderr


@pytest.mark.parametrize("nastroj", ["kontrola", "export_struktura", "kniha"])
def test_rozmezi_narozeni_neni_umrti(nastroj):
    zije = modul(nastroj).zije
    assert zije({"y": f"* {LETOS - 70}–{LETOS - 65}"}) and zije({"y": f"* asi {LETOS - 70}–{LETOS - 65}"})
    assert not zije({"y": f"* {LETOS - 70} – † {LETOS - 5}"}) and not zije({"y": f"{LETOS - 70}–{LETOS - 5}"})
    assert not zije({"y": f"* {LETOS - 70}–{LETOS - 65}", "f": [f"† {LETOS - 5}"]})


def test_rozmezi_narozeni_neni_umrti_v_gedcomu():
    ge = modul("ged_export")
    assert ge.life_years({"y": "* 1950–1955"}, []) == (1955, None, False)
    assert ge.life_years({"y": "* 1950 – † 1990"}, []) == (1950, 1990, True)


NAROZENI = [f"* 14. února {LETOS - 60} Brno", f"* před {LETOS - 60} Brno", f"* Brno {LETOS - 60}", f"* Brno čp. 1720, {LETOS - 60}",
            f"* {LETOS - 102} nebo 3. 4. {LETOS - 98} Lhota", f"* Lhota ({LETOS - 60})", f"* Lhota (křest {LETOS - 60})"]


@pytest.mark.parametrize("osoba, muze", [
    *[(dict(y="", f=[f]), True) for f in NAROZENI],
    (dict(y="", f=[f"* 14. února {LETOS - 160} Brno (zápis opraven {LETOS - 60})"]), False),
    (dict(y=f"* {LETOS - 104}", note="žijící"), True), (dict(y=f"* {LETOS - 104}", note="Dcera Josefa. Žijící v Brně."), True),
    (dict(y=f"{LETOS - 176}–{LETOS - 106}", note="Zemřel v Brně. Žijící potomci v USA."), False),
    (dict(y=f"{LETOS - 176}–{LETOS - 106}", note="Žijící potomci v USA."), False),
    (dict(y=f"* {LETOS - 126}", note="Bratr Karel, žijící v Praze."), False), (dict(y=f"* {LETOS - 104}", note="Rodinný údaj: žijící v Brně."), True),
    (dict(y="", f=[f"* Brno (zápis opraven {LETOS - 60})"]), False), (dict(y=f"* {LETOS - 112}", f=[f"* {LETOS - 102} nebo {LETOS - 98} Brno"]), True),
    (dict(y=f"* {LETOS - 102}–{LETOS - 98}", f=[f"* {LETOS - 102} Brno"]), True),
    (dict(y=f"* {LETOS - 136} – po {LETOS - 76}"), False), (dict(y=f"* {LETOS - 70} – po {LETOS - 16}"), True)])
def test_kdo_muze_zit_poznaji_vsechny_nastroje_stejne(osoba, muze):
    assert [modul(n).zije(osoba) for n in ("kontrola", "export_struktura", "kniha")] == [muze] * 3
    assert ("Vzorov" in gedcom({1: dict(n="Dita Malá", y=f"{LETOS - 130}–{LETOS - 60}", st="fam"), 2: dict(n="Jan Vzorový", st="doc", **osoba)})) is not muze


def test_odkaz_na_denik_s_textovym_id_na_web_nejde():
    assert modul("export_web").scrub("Křest (deník BA-1). Kmotr (křest 1878, deník 28, BA-2).") == "Křest. Kmotr (křest 1878)."


def gedcom(P, **volby):
    ge = modul("ged_export")
    ge.load_people = lambda: dict(P=P, SIDE=[], SAME={}, ZIJICI=[])
    ge.jload = lambda jmeno, vychozi: vychozi
    return ge.Export(with_images=False, now=LETOS, **volby).build()


@pytest.mark.parametrize("osoba, zijici, mrtvy", [
    (dict(y=f"* {LETOS - 111}", note="Žijící – údaje jen základní."), True, False),
    (dict(y=f"* {LETOS - 111}"), True, True), (dict(y=f"* {LETOS - 112}–{LETOS - 108}"), False, False)])
def test_stolety_zijici_neni_v_gedcomu_mrtvy(osoba, zijici, mrtvy):
    assert ("1 DEAT" in gedcom({1: dict(n="Anna Vzorová", **osoba)}, living=zijici)) is mrtvy


@pytest.mark.parametrize("osoba", [dict(y=f"* {LETOS - 102}–{LETOS - 98}"), dict(y="", f=[f"* {LETOS - 102}–{LETOS - 98} Lhota"]),
                                   dict(y=f"* {LETOS - 105}", note="Žijúci – údaje len základné.")])
def test_kdo_muze_zit_je_v_gedcomu_chraneny(osoba):
    assert "Vzorová" not in gedcom({1: dict(n="Anna Vzorová", **osoba)})


def test_vetev_neprozradi_zijiciho_partnera():
    P = {1: dict(n="Dita Vzorová", y=f"* {LETOS - 50}", st="fam"),
         2: dict(n="Josef Vzor", y=f"{LETOS - 96}–{LETOS - 40}", st="fam", f=[f"× {LETOS - 65} Lhota, Anna Veselá"]),
         3: dict(n="Anna Veselá", y=f"* {LETOS - 86}", st="fam", note="Žijící – údaje jen základní.")}
    vetev = gedcom(P, root=2)
    assert "Josef" in vetev and "Vesel" not in vetev and f"Sňatek: {LETOS - 65}" in vetev
    assert "Vesel" in gedcom(P, root=2, living=True)
    P[3] = dict(n="Anna Veselá", y=f"{LETOS - 95}–{LETOS - 35}", st="fam")
    assert "Anna Veselá" in gedcom(P, root=2)
    P[3] = dict(n="Anna Dymová", y=f"{LETOS - 95}–{LETOS - 35}", st="fam")
    assert "Vesel" not in gedcom(P, root=2)   # stejné křestní jméno, jiné příjmení: je to někdo jiný
    P[3] = dict(n="Anna", y=f"{LETOS - 95}–{LETOS - 35}", st="fam")
    assert "Anna Veselá" in gedcom(P, root=2)
    P[3] = dict(n="Anna Veselá", y=f"{LETOS - 95}–{LETOS - 35}", st="fam")
    for eva, root in (("Nová", 1), ("Nová", 2), ("Veselá", 2)):   # druhá žena, strom ji nezná
        P[2]["f"] = [f"× {LETOS - 41} Lhota, Eva {eva}"]
        ged = gedcom(P, root=root)
        assert "Eva" not in ged and f"Sňatek: {LETOS - 41}" in ged
    P[2]["f"] = [f"× {LETOS - 65} Lhota, Anna Veselá"]
    del P[3]
    assert "Vesel" not in gedcom(P, root=2)   # kdo partner je, strom neví
