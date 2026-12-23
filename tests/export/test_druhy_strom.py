"""Větve mimo přímou linii (osoby.py PARTNERI s rodiči z PARTNERI) a druhý vějíř (DRUHY_STROM): export a kontrola.
Spuštění: python -I -X utf8 -m pytest tests/export/test_druhy_strom.py -q"""
import importlib.util, json, os, shutil, subprocess, sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
_spec = importlib.util.spec_from_file_location("export_web", os.path.join(TOOLS, "export_web.py"))
ew = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ew)

P = {1: dict(n="Ego", y="* 1989", st="fam", sex="F", f=[], r=[], note="Žijící: údaje jen základní."),
     2: dict(n="Jan Novák", y="1950–2000", st="fam", f=[], r=[])}
# dítě je v seznamu před rodiči: na pořadí nesmí záležet
PARTNERI = [dict(id="irena", n="Irena Malá", y="1955–2010", sex="F", partner=2, rodice=["otec", "matka"], t="Druhá žena."),
            dict(id="otec", n="Karel Malý", y="1920–1990", sex="M", st="doc", r=["krest", "neni"], f=["* 1920 Chrast"]),
            dict(id="matka", n="Vlasta Malá", y="1925–1995", sex="F", partner="otec", f=["* 1925 Skuteč"])]
ZIJICI = [dict(id="ben", n="Ben Novák", y=1980, sex="M", rodice=[2, "irena"])]
STROM = dict(koren="ben", nadpis="Předkové Bena", rody={8: "Malí"})


def test_export_vetve_a_korene():
    slugs = {1: "ego", 2: "jan"}
    people = {s: dict(k=k, slug=s, name=P[k]["n"], years="", y="", sex="F") for k, s in slugs.items()}
    zive, _, _ = ew.build_living(ZIJICI, P, {}, slugs, people, {}, [], {}, {z["id"] for z in PARTNERI})
    ew.add_partners(PARTNERI, slugs, zive, [], people, {}, ZIJICI, {"krest": {}})
    podle = {v["id"]: v for v in zive.values()}
    adresy = lambda refs: [r["s"] for r in refs]
    assert adresy(podle["ben"]["parents"]) == ["jan", podle["irena"]["slug"]]
    assert adresy(podle["irena"]["parents"]) == [podle["otec"]["slug"], podle["matka"]["slug"]]
    assert adresy(podle["irena"]["children"]) == [podle["ben"]["slug"]]
    assert podle["matka"]["spouse"]["s"] == podle["otec"]["slug"]
    assert (podle["otec"]["st"], podle["otec"]["records"], podle["matka"]["st"]) == ("doc", ["krest"], "fam")
    assert ew.druhy_strom(STROM, slugs, zive) == dict(root=podle["ben"]["slug"], title="Předkové Bena", lines={"8": "Malí"})
    assert ew.druhy_strom({}, slugs, zive) is None
    with pytest.raises(SystemExit):
        ew.druhy_strom(dict(koren="nikdo", nadpis="x"), slugs, zive)


def kontrola(tmp_path, partneri, strom):
    for d in ("tools", "data"):
        (tmp_path / d).mkdir()
    shutil.copy(os.path.join(TOOLS, "kontrola.py"), tmp_path / "tools" / "kontrola.py")
    (tmp_path / "data" / "osoby.py").write_text(
        f"P = {P!r}\nZIJICI = {ZIJICI!r}\nPARTNERI = {partneri!r}\nDRUHY_STROM = {strom!r}\n", encoding="utf-8")
    zapis = dict(klic="krest", svazek="s", snimek=1, druh="N", datum="1920", nazev="Křest", shrnuti="x", odkaz="https://example.invalid/x")
    (tmp_path / "data" / "zaznamy.json").write_text(json.dumps([zapis]), encoding="utf-8")
    (tmp_path / "data" / "svazky.json").write_text(json.dumps({"s": {"archiv": "A", "svazek": "B"}}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(tmp_path / "tools" / "kontrola.py")], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def test_kontrola_vetev_prijme_a_chyby_najde(tmp_path):
    dobre = [dict(PARTNERI[0]), dict(PARTNERI[1], r=["krest"]), dict(PARTNERI[2])]
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    rc, out = kontrola(tmp_path / "a", dobre, STROM)
    assert rc == 0 and "necituje ho žádná osoba" not in out, out
    spatne = [dict(dobre[0], rodice=["otec", "stryc"]), dobre[1], dict(dobre[2], partner="nikdo"), dict(id="stryc", n="Jiří", sex="M", f=["* 1922"])]
    rc, out = kontrola(tmp_path / "b", spatne, dict(koren="nikdo", nadpis="x", rody={7: "x"}))
    assert rc == 1
    for hlaska in ("nejvýš otec a matka", "partner 'nikdo'", "koren musí být", "rody mají čísla 8 až 15"):
        assert hlaska in out, out
