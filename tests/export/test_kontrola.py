"""kontrola.py a gruntovní knihy (druh „G“): zápis čtený na skenu smí dokládat „doc“, opis ne.
Spuštění: python -I -X utf8 -m pytest tests/export/test_kontrola.py -q"""
import json, os, shutil, subprocess, sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")


def run(tmp_path, cteno="sken", st="doc", folio="fol. 97", druh="G", stav=None, log=None, args=(), mista=None):
    (tmp_path / "tools").mkdir()
    shutil.copy(os.path.join(TOOLS, "kontrola.py"), tmp_path / "tools" / "kontrola.py")
    shutil.copy(os.path.join(TOOLS, "osoby_data.py"), tmp_path / "tools" / "osoby_data.py")
    data = tmp_path / "data"
    data.mkdir()
    (data / "osoby.py").write_text(
        "P = {1: dict(n='Ego', y='* 1989', st='fam', sex='F', f=[], r=[], note='Žijící: údaje jen základní.'),\n"
        f"     2: dict(n='Jan Novák', y='1750–1800', st='{st}', f=[], r=['g_1783'])}}\n", encoding="utf-8")
    zapis = dict(klic="g_1783", svazek="g1", snimek=105, druh=druh, datum="25. 1. 1783", nazev="Kup", shrnuti="Kup gruntu",
                 odkaz="https://example.invalid/x", **({"cteno": cteno} if cteno else {}), **({"folio": folio} if folio else {}))
    (data / "zaznamy.json").write_text(json.dumps([zapis]), encoding="utf-8")
    (data / "svazky.json").write_text(json.dumps({"g1": {"archiv": "A", "svazek": "Gruntovní kniha"}}), encoding="utf-8")
    if mista:
        (data / "mista.json").write_text(json.dumps(mista), encoding="utf-8")
    if stav is not None:
        (data / "STAV.md").write_text(stav, encoding="utf-8")
    if log is not None:
        (data / "research_log.md").write_text(log, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(tmp_path / "tools" / "kontrola.py"), *args],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def test_land_book_read_on_scan_supports_doc(tmp_path):
    code, out = run(tmp_path, "sken")
    assert code == 0, out
    assert "jen podle opisu" not in out


def test_land_book_known_from_transcription_cannot_make_doc(tmp_path):
    code, out = run(tmp_path, "opis")
    assert code == 1
    assert "jen podle opisu gruntovní knihy" in out


def test_transcription_is_fine_for_prob(tmp_path):
    code, out = run(tmp_path, "opis", st="prob")
    assert "jen podle opisu" not in out


def test_land_book_needs_cteno_and_folio(tmp_path):
    code, out = run(tmp_path, None, folio=None)
    assert code == 1
    assert "potřebuje „cteno“" in out
    assert "bez „folio“" in out


def test_unknown_kind_is_an_error(tmp_path):
    code, out = run(tmp_path, None, folio=None, druh="X")
    assert "neznámý druh „X“" in out


def test_long_stav_warns(tmp_path):
    code, out = run(tmp_path, stav="- řádek\n" * 301)
    assert "data/STAV.md má" in out and "STAV_archiv.md" in out


def test_short_stav_is_quiet(tmp_path):
    code, out = run(tmp_path, stav="- řádek\n" * 10)
    assert "STAV.md" not in out


HLAVICKA = "| # | datum | zdroj | rozsah | hledáno | výsledek | citace |\n|---|---|---|---|---|---|---|\n"


def test_diary_label_missing_warns_only_for_new_rows(tmp_path):
    log = HLAVICKA + ("| 1 | 2026-12-01 | A | s. 1 | jméno | NENALEZENO | - |\n"
                      "| 2 | 2026-12-21 | A | s. 2 | jméno | NENALEZENO | - |\n"
                      "| 3 | 2026-12-22 | A | s. 3 | jméno | NENALEZENO-DOKLAD | - |\n"
                      "| 4 | 2026-12-22 | A | s. 4 | jméno | NENALEZENO-ORIENT | - |\n")
    code, out = run(tmp_path, log=log)
    radek = next(l for l in out.splitlines() if "bez štítku" in l)
    assert radek.endswith("řádcích 2")


def test_output_is_capped_unless_vse(tmp_path):
    mista = {f"Ves{i}": {"re": "x"} for i in range(20)}
    code, out = run(tmp_path, mista=mista)
    assert out.count("upozornění:") == 15 and "… a " in out and "(--vse)" in out
    (tmp_path / "b").mkdir()
    code, out = run(tmp_path / "b", mista=mista, args=["--vse"])
    assert out.count("upozornění:") >= 20 and "(--vse)" not in out


def test_index_entry_alone_cannot_make_doc(tmp_path):
    code, out = run(tmp_path, None, folio=None, druh="I")
    assert code == 1 and "jen podle rejstříku" in out


def test_lower_case_negative_with_czech_date_needs_a_tag(tmp_path):
    _, out = run(tmp_path, log="| 1 | 1. 1. 2027 | Kniha | sn. 1 | Novák | nenalezeno | - |\n")
    assert "bez štítku" in out
