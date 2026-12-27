"""Opravy podle issues původního skillu (#25, #142, #143, #210, #264, #266, #267, #324): každá na malém vymyšleném vstupu."""
import importlib.util
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[2] / "skills" / "rodokmen" / "tools"
PY = [sys.executable, "-I", "-X", "utf8"]


def nacti(jmeno):
    sys.path.insert(0, str(TOOLS))
    try:
        spec = importlib.util.spec_from_file_location(jmeno + "_issues", TOOLS / (jmeno + ".py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path.remove(str(TOOLS))


def spust(*args, **k):
    return subprocess.run(PY + [str(a) for a in args], capture_output=True, encoding="utf-8", timeout=60, **k)


def projekt(tmp_path, osoby, zaznamy=(), nastroj="kontrola.py"):
    for d in ("data", "tools"):
        (tmp_path / d).mkdir()
    for f in ("kontrola.py", "export_web.py", "ged_export.py", "ged_import.py", "export_struktura.py", "osoby_data.py"):
        shutil.copy(TOOLS / f, tmp_path / "tools")
    (tmp_path / "data" / "osoby.py").write_text(osoby, encoding="utf-8")
    (tmp_path / "data" / "zaznamy.json").write_text(json.dumps(list(zaznamy), ensure_ascii=False), encoding="utf-8")
    return tmp_path / "tools" / nastroj


@pytest.mark.parametrize("fakt, znacka, datum", [
    ("* (pokř.) 26. 9. 1850 Lhota", "CHR", "26 SEP 1850"), ("* (pokřtěna) 8. 8. 1766 Lhota", "CHR", "8 AUG 1766"),
    ("† (pohřben) 11. 10. 1823", "BURI", "11 OCT 1823"), ("* 5. 5. 1855 Lhota", "BIRT", "5 MAY 1855")])
def test_christening_in_brackets(fakt, znacka, datum):
    g = nacti("ged_export")
    e = g.parse_fact(fakt, g.Places({}))
    assert (e["gtag"], e["date"]) == (znacka, datum)


def test_export_death_religion_and_occupation(tmp_path):
    osoby = ('P = {1: dict(n="Petr Novák", y="1890–1950", st="doc", f=[], r=[]),\n'
             ' 2: dict(n="Jan Novák", y="1850 – před 1900", st="doc", f=["kovář", "z Lhoty", "katolík", "poddaný panství Lhota"], r=[]),\n'
             ' 4: dict(n="Josef Novák", y="* 1820", st="doc", f=[], r=[]),\n'
             ' 8: dict(n="Karel Novák", y="* 1790", st="doc", f=["† 3. 2. 1850 Lhota"], r=[])}\n')
    r = spust(projekt(tmp_path, osoby, nastroj="ged_export.py"), "--slozka", cwd=tmp_path)
    vystup = next(tmp_path.rglob("*.ged"), None)
    assert vystup, r.stdout + r.stderr
    osoba = {b.split("@")[0]: b.splitlines() for b in vystup.read_text(encoding="utf-8-sig").split("0 @I")[1:]}
    assert [x for x in osoba["2"] if "OCCU" in x] == ["1 OCCU kovář"]
    assert "1 RELI katolík" in osoba["2"]
    assert osoba["2"][osoba["2"].index("1 DEAT") + 1] == "2 DATE BEF 1900"
    assert "1 DEAT Y" in osoba["4"]
    assert sum(x.startswith("1 DEAT") for x in osoba["8"]) == 1


@pytest.mark.parametrize("vstup, cekam", [
    ("Odhadovaný: 23. úno, 1907", "asi 23. 2. 1907"), ("Okolo roku 1850", "asi 1850"), ("Po roce 1900", "po 1900"),
    ("Před rokem 1880", "před 1880"), ("5. červenec 1907", "5. 7. 1907"), ("5. června 1907", "5. 6. 1907"),
    ("14 FEB 1890", "14. 2. 1890"), ("SRPEN 1945", "8. 1945"), ("PODZIM 1951", "podzim 1951")])
def test_czech_dates_of_family_tree_builder(vstup, cekam):
    assert nacti("ged_import").cz_date(vstup) == cekam


def test_import_entities_and_email(tmp_path):
    ged = tmp_path / "s.ged"
    ged.write_text("0 HEAD\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Petr /Nov&aacute;k/\n1 BIRT\n2 DATE 1850\n1 DEAT\n2 DATE 1900\n"
                   "1 NOTE Napsal petr.novak@example.org o rodu\n0 TRLR\n", encoding="utf-8")
    r = spust(TOOLS / "ged_import.py", ged, "@I1@", "--osoby")
    assert "Petr Novák" in r.stdout and "o rodu" in r.stdout and "example.org" not in r.stdout


def test_marriage_year_is_not_a_birth():
    assert nacti("export_web").years("× před 1747") == "× před 1747"
    assert nacti("export_web").years("× 1755") == "× 1755"


def test_check_same_archive_scan_and_note_date(tmp_path):
    osoby = ('P = {1: dict(n="Petr Novák", y="1890–1950", st="doc", f=["* 1890 Lhota"], r=["a"]),\n'
             ' 2: dict(n="Jan Novák", y="1850–1900", st="doc", f=["* 1850 Lhota"], r=["a"]),\n'
             ' 4: dict(n="Josef Novák", y="1820–1880", st="doc", f=["* 1820 Lhota"], r=["a"]),\n'
             ' 8: dict(n="Karel Novák", y="1790–1850", st="prob", f=["nemoc zapsána (15. 11. 2026, deník 50)"], r=["a"]),\n'
             ' 6: dict(n="Josef Novák", y="1820–1880", st="doc", f=["TÁŽ OSOBA jako 4"], r=["a"])}\nSAME = {6: 4}\n')
    z = dict(klic="a", druh="N", datum="1850", nazev="Křest", shrnuti="Křest.", bez_odkazu=True)
    k = projekt(tmp_path, osoby, [z])
    out = spust(k, "--vse").stdout
    mapa = next(l for l in out.splitlines() if "mapa:" in l)
    assert "3 doložených" in mapa and "6 Josef" not in mapa
    assert "chybí odkaz na snímek" not in out and "CITLIVÉ" not in out
    (tmp_path / "data" / "osoby.py").write_text(osoby.replace("SAME = {6: 4}", "SAME = {6: 4, 4: 6}"), encoding="utf-8")
    (tmp_path / "data" / "zaznamy.json").write_text(json.dumps([dict(z, klic="../a")]), encoding="utf-8")
    out = spust(k, "--vse").stdout
    assert "je samo odkaz na" in out and "klíč nesmí obsahovat" in out


def test_brake_passes_interpreter_options(tmp_path):
    (tmp_path / "x.py").write_text("import sys; print('OK', sys.argv[1:])", encoding="utf-8")
    env = dict(os.environ, SLUSNE_STAV=str(tmp_path / "stav"))
    r = spust(TOOLS / "slusne.py", sys.executable, "-I", "-X", "utf8", tmp_path / "x.py", "a", env=env)
    assert "OK ['a']" in r.stdout, r.stderr


def test_default_person_without_a_birth_year_and_wal(tmp_path, monkeypatch, capsys):
    f = nacti("ftb_export")
    data = {"ind": {1: 0, 2: 0}, "facts": {2: [dict(tag="BIRT", date="1850")]}}
    vybrana = []
    monkeypatch.setattr(f, "load", lambda p: data)
    monkeypatch.setattr(f, "write_ged", lambda D, o: None)
    monkeypatch.setattr(f, "write_line", lambda D, i, o, p: vybrana.append(i))
    monkeypatch.setattr(f, "full_name", lambda p: "Jan Novák")
    for rok in ("1900", "1850"):
        monkeypatch.setattr(sys, "argv", ["x", "a.ftb", str(tmp_path / "a.ged"), "Jan Novák", rok, str(tmp_path / "b.txt")])
        f.main()
    assert vybrana == [1, 2]
    monkeypatch.undo()
    db = tmp_path / "s.ftb"
    sqlite3.connect(db).close()
    Path(str(db) + "-wal").write_bytes(b"x")
    with pytest.raises(sqlite3.Error):   # prázdná databáze nemá tabulky; upozornění musí zaznít dřív
        f.load(str(db))
    assert "s.ftb-wal" in capsys.readouterr().err
