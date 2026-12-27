"""Aktualizace projektu, kterou něco přeruší, a odkazy mimo projekt: vlastní soubory se nesmí ztratit.

Z kořene repozitáře:  python -I -X utf8 -m pytest -q tests/aktualizace/test_preruseni.py
"""
import importlib.util, os, subprocess, sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")


@pytest.fixture
def np(tmp_path, monkeypatch):
    """novy_projekt.py nad malým skillem v tmp_path/skill; np.spust(projekt) ho spustí v tomto procesu."""
    spec = importlib.util.spec_from_file_location("novy_projekt_preruseni", os.path.join(TOOLS, "novy_projekt.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    skill = tmp_path / "skill"
    for jmeno, text in (("VERZE", "9.9.9"), ("tools/example.py", "1\n2\n3\n4\n5\n"), ("template/data/STAV.md", "# Stav\n"),
                        ("template/web/package.json", "{}"), ("template/web/brana/worker.js", "x\n"),
                        ("template/web/src/pages/test.astro", "x\n"), ("template/CLAUDE.md", "x\n"), ("template/AGENTS.md", "x\n"),
                        ("template/.gitignore", "x\n"), ("template/.gitattributes", "x\n"),
                        ("template/poznamky_pro_skill.md", "x\n"), ("template/.claude/launch.json", "{}")):
        (skill / jmeno).parent.mkdir(parents=True, exist_ok=True)
        (skill / jmeno).write_bytes(text.encode("utf-8"))
    monkeypatch.setattr(m, "SKILL", str(skill))

    def spust(projekt, *volby):
        monkeypatch.setattr(sys, "argv", ["novy_projekt.py", str(projekt), *volby])
        m.main()
    m.spust = spust
    return m


def odkaz(cil, misto):
    """Odkaz na složku: na Windows junction (nepotřebuje práva správce)."""
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(misto), str(cil)], check=True, capture_output=True)
    else:
        os.symlink(cil, misto)


def obsah(slozka):
    return {str(p.relative_to(slozka)): p.read_bytes() for p in slozka.rglob("*") if p.is_file()}


@pytest.mark.parametrize("kde", ["fsync", "replace"])
def test_preruseny_zapis_necha_vlastni_upravu(np, tmp_path, monkeypatch, kde):
    projekt = tmp_path / "Rod můj"
    np.spust(projekt)
    muj = projekt / "tools" / "example.py"
    muj.write_bytes(b"moje\n2\n3\n4\n5\n")
    (tmp_path / "skill" / "tools" / "example.py").write_bytes(b"1\n2\n3\n4\nnove\n")

    def pad(*a):
        raise KeyboardInterrupt
    with monkeypatch.context() as m:
        m.setattr(np.os, kde, pad)
        with pytest.raises(KeyboardInterrupt):
            np.spust(projekt)
    assert muj.read_bytes() == b"moje\n2\n3\n4\n5\n"
    np.spust(projekt)
    assert muj.read_bytes() == b"moje\n2\n3\n4\nnove\n"
    assert not list(projekt.rglob("*.tmp"))


def test_preruseny_prevod_stareho_projektu_se_dokonci(np, tmp_path, monkeypatch):
    """Projekt bez .skill_sablona/: po přerušení se zbylé soubory převedou se zálohou, ne jako konflikt."""
    projekt = tmp_path / "projekt"
    stary = projekt / "tools" / "example.py"
    stary.parent.mkdir(parents=True)
    stary.write_bytes(b"stary nastroj\n")
    puvodni = np.zapis

    def pad(p, *a, **k):
        if os.path.normpath(p) == str(stary):
            raise KeyboardInterrupt
        return puvodni(p, *a, **k)
    with monkeypatch.context() as m:
        m.setattr(np, "zapis", pad)
        with pytest.raises(KeyboardInterrupt):
            np.spust(projekt)
    assert stary.read_bytes() == b"stary nastroj\n" and (projekt / ".skill_sablona").is_dir()
    np.spust(projekt)
    assert stary.read_bytes() == b"1\n2\n3\n4\n5\n"
    assert any(p.read_bytes() == b"stary nastroj\n" for p in (projekt / "pracovni").rglob("example.py"))
    assert not (projekt / ".skill_sablona" / np.PREVOD).exists()


def test_necitelny_soubor_projektu_zastavi_pred_zmenou(np, tmp_path, monkeypatch):
    projekt = tmp_path / "projekt"
    np.spust(projekt)
    (tmp_path / "skill" / "tools" / "example.py").write_bytes(b"nove\n")
    (tmp_path / "skill" / "template" / "web" / "src" / "pages" / "test.astro").write_bytes(b"nove\n")
    pred, otevri = obsah(projekt), open

    def zakazano(cesta, *a, **k):
        if os.path.normpath(str(cesta)) == str(projekt / "tools" / "example.py"):
            raise PermissionError(13, "Permission denied", str(cesta))
        return otevri(cesta, *a, **k)
    with monkeypatch.context() as m:
        m.setattr(np, "open", zakazano, raising=False)
        with pytest.raises(SystemExit) as e:
            np.spust(projekt)
    assert "nejde přečíst" in str(e.value) and obsah(projekt) == pred


@pytest.mark.parametrize("kde", ["skill/template/web/src/pages", "projekt/.skill_sablona/web/src/pages", "projekt/web/src/pages"])
def test_necitelna_slozka_neni_smazana_stranka(np, tmp_path, monkeypatch, kde):
    projekt = tmp_path / "projekt"
    np.spust(projekt)
    (tmp_path / "skill" / "tools" / "example.py").write_bytes(b"nove\n")
    pred, scandir = obsah(projekt), os.scandir

    def zakazano(cesta="."):
        if os.path.normpath(str(cesta)) == os.path.normpath(str(tmp_path / kde)):
            raise PermissionError(13, "Permission denied", str(cesta))
        return scandir(cesta)
    monkeypatch.setattr(np.os, "scandir", zakazano)
    with pytest.raises(SystemExit) as e:
        np.spust(projekt)
    monkeypatch.undo()
    assert "nejde přečíst" in str(e.value) and obsah(projekt) == pred


@pytest.mark.parametrize("co", [".skill_sablona", ".skill_sablona/web", "web", "pracovni"])
def test_vymena_stareho_webu_nejde_pres_odkaz_ven(np, tmp_path, co):
    projekt, venku = tmp_path / "projekt", tmp_path / "venku"
    for d in (projekt / "web", projekt / "data", venku / "web" / "src"):
        d.mkdir(parents=True)
    (projekt / "web" / "package.json").write_text("{}", encoding="utf-8")   # bez brana/worker.js = starý web
    (venku / "package.json").write_text("{}", encoding="utf-8")
    (venku / "web" / "src" / "cizi.txt").write_text("cizí", encoding="utf-8")
    if co == "web":
        (projekt / "web" / "package.json").unlink()
        (projekt / "web").rmdir()
    (projekt / co).parent.mkdir(exist_ok=True)
    odkaz(venku, projekt / co)
    pred = obsah(venku), sorted(os.listdir(projekt))
    with pytest.raises(SystemExit) as e:
        np.spust(projekt)
    assert "mimo projekt" in str(e.value) and (obsah(venku), sorted(os.listdir(projekt))) == pred


def test_vymena_stareho_webu_po_preruseni_dobehne(np, tmp_path, monkeypatch):
    projekt = tmp_path / "projekt"
    np.spust(projekt)
    (projekt / "web" / "brana" / "worker.js").unlink()
    (projekt / "web" / "muj.txt").write_text("moje", encoding="utf-8")

    def pad(*a):
        raise KeyboardInterrupt
    with monkeypatch.context() as m:
        m.setattr(np.shutil, "move", pad)
        with pytest.raises(KeyboardInterrupt):
            np.spust(projekt)
    np.spust(projekt)
    assert (projekt / "web" / "brana" / "worker.js").is_file()
    assert [p.read_text(encoding="utf-8") for p in projekt.glob("pracovni/zaloha_*/web_stary/muj.txt")] == ["moje"]


def test_data_se_nekopiruji_pres_odkaz_ven(np, tmp_path, capsys):
    projekt, venku = tmp_path / "projekt", tmp_path / "venku"
    projekt.mkdir()
    venku.mkdir()
    odkaz(venku, projekt / "data")
    np.spust(projekt)
    assert not os.listdir(venku) and "vede mimo projekt" in capsys.readouterr().out
