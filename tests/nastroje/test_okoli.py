import json
import shutil
import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parents[2] / "skills" / "rodokmen" / "tools" / "okoli.py"


def priprav(tmp_path, osoby=None, zaznamy=None, prepisy=None):
    tools = tmp_path / "tools"
    tools.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TOOL, tools / "okoli.py")
    shutil.copyfile(TOOL.parent / "osoby_data.py", tools / "osoby_data.py")
    if osoby is not None:
        data = tmp_path / "data"
        data.mkdir(parents=True, exist_ok=True)
        (data / "osoby.py").write_text(osoby, encoding="utf-8-sig")
        if zaznamy is not None:
            text = json.dumps(zaznamy, ensure_ascii=False)
            (data / "zaznamy.json").write_text(text, encoding="utf-8-sig")
        if prepisy is not None:
            text = json.dumps(prepisy, ensure_ascii=False)
            (data / "prepisy.json").write_text(text, encoding="utf-8-sig")
    return tools / "okoli.py"


def spust(tool, *args):
    return subprocess.run(
        [sys.executable, "-I", "-X", "utf8", str(tool), *args],
        capture_output=True,
        timeout=30,
        encoding="utf-8",
    )


def zaznam(klic, datum, nazev, shrnuti):
    return {"klic": klic, "svazek": "1", "druh": "záznam", "datum": datum, "nazev": nazev,
            "shrnuti": shrnuti}


def test_kmotr_v_dvou_padech(tmp_path):
    osoby = 'P = {1: {"n": "Jan Novák", "st": "doc", "f": []}}\nSAME = {}\n'
    zaznamy = [
        zaznam("R1", "1870", "Křest Anny Novákové", "Křest dítěte. Kmotr Jan Kolář."),
        zaznam("R2", "1872", "Sňatek Marie Novákové", "Sňatek."),
    ]
    prepisy = {"R2": {"orig": "Marriage record", "cs": "Sňatek. Kmotrem Janem Kolářem."}}
    tool = priprav(tmp_path, osoby, zaznamy, prepisy)
    r = spust(tool, "kmotri")
    assert r.returncode == 0
    assert r.stdout.startswith("Je to stopa, kde hledat, ne doklad.")
    vraceji = r.stdout.split("Příjmení rodiny:")[0]
    assert "Vracejí se:" in vraceji
    assert "Jan Kolář, kmotr, 2 záznamy" in vraceji
    assert "1870 Křest Anny Novákové (R1)" in vraceji
    assert "1872 Sňatek Marie Novákové (R2)" in vraceji


def test_manzele_s_jednim_prijmenim(tmp_path):
    zaznamy = [
        zaznam("R1", "1881", "Sňatek", "Svědky při sňatku: Josefa a Vojtěch Dvořákovi."),
        zaznam("R2", "1882", "Křest", "Kmotry byli Josefa a Vojtěch Dvořákovi."),
    ]
    tool = priprav(tmp_path, "P = {}\n", zaznamy)
    r = spust(tool, "kmotri")
    assert r.returncode == 0
    out = r.stdout
    assert "Josefa Dvořákovi, svědek, 2 záznamy" in out
    assert "Vojtěch Dvořákovi, svědek, 2 záznamy" in out
    assert "Josefa a Vojtěch Dvořákovi," not in out


def test_muz_zena_obec_a_titul_nejsou_tyz_clovek(tmp_path):
    zaznamy = [
        zaznam("R1", "1870", "Křest", "Kmotr Josef Kolář, domkář v Dolní Holici. Kmotrou Matka Anna."),
        zaznam("R2", "1871", "Křest", "Kmotrou byla Josefa Kolářová z Dolní Holice. Kmotrou Matka Anna."),
    ]
    r = spust(priprav(tmp_path, "P = {}\n", zaznamy), "kmotri")
    assert "Nic se nevrací." in r.stdout


def test_obce_se_stejnym_zacatkem_a_nazev_z_mapy(tmp_path):
    zaznamy = [
        zaznam("R1", "1880", "Křest", "Narozen v Dolní Lhotě čp. 5."),
        zaznam("R2", "1881", "Křest", "Narozena v Dolních Holicích čp. 5."),
        zaznam("R3", "1882", "Křest", "Bydleli v Dolní Lhotě č. p. 5."),
    ]
    tool = priprav(tmp_path, "P = {}\n", zaznamy)
    (tmp_path / "data" / "mista.json").write_text('{"Dolní Lhota": {"re": "Doln\\\\w* Lho[tť]"}}', encoding="utf-8")
    out = spust(tool, "domy").stdout
    assert "Dolní Lhota čp. 5 (2 zdroje)" in out
    assert "Holic" not in out


def test_svedek_s_rodinym_prijmenim(tmp_path):
    osoby = (
        'P = {\n'
        ' 1: {"n": "Jan Novák", "st": "doc", "f": []},\n'
        ' 2: {"n": "Josef Novák (1890)", "st": "fam", "f": []},\n'
        ' 3: {"n": "Marie Nováková", "st": "doc", "f": []},\n'
        '}\n'
        'SAME = {4: 2}\n'
    )
    zaznamy = [zaznam("R1", "1890", "Křest", "Kmotr Josef Novák. Svědkem byl Petr Novák.")]
    tool = priprav(tmp_path, osoby, zaznamy)
    r = spust(tool, "kmotri")
    assert r.returncode == 0
    assert "Vracejí se:" in r.stdout
    rodina = r.stdout.split("Příjmení rodiny:")[1]
    assert "Petr Novák, svědek, 1 záznam" in rodina
    assert "Josef Novák" not in rodina


def test_dum_v_zaznamu_i_faktu(tmp_path):
    osoby = (
        'P = {\n'
        ' 1: {"n": "Jan Novák", "st": "doc", "f": []},\n'
        ' 5: {"n": "Petr Novák", "st": "doc", "f": ["*1880 Holice čp. 12"]},\n'
        '}\n'
    )
    domy = " ".join(["Holice čp. 20,"] + [f"čp. {n}," for n in range(21, 37)])
    zaznamy = [
        zaznam("R1", "1875", "Sňatek v Holicích",
               "Sňatek. Holice čp. 12. Dům v Holicích čp. 12."),
        zaznam("R2", "1876", "Soupis", f"Soupis: {domy}"),
    ]
    tool = priprav(tmp_path, osoby, zaznamy)
    r = spust(tool, "domy")
    assert r.returncode == 0
    out = r.stdout
    assert "Holice čp. 12 (2 zdroje)" in out
    assert "1875 Sňatek v Holicích (R1)" in out
    assert "5 Petr Novák: *1880 Holice čp. 12" in out
    assert "čp. 20" not in out

    r = spust(tool, "domy", "Holice")
    assert r.returncode == 0
    assert "… a dalších 3 (--vse)" in r.stdout
    assert "čp. 36" not in r.stdout

    r = spust(tool, "domy", "Holice", "--vse")
    assert r.returncode == 0
    assert "čp. 36" in r.stdout
    assert "… a dalších" not in r.stdout


def test_cp_bez_obce(tmp_path):
    zaznamy = [
        zaznam("R1", "1880", "Soupis", "V Holicích čp. 12 a čp. 15."),
        zaznam("R2", "1881", "Jiný", "Samotné čp. 20 bez obce."),
    ]
    tool = priprav(tmp_path, "P = {}\n", zaznamy)
    r = spust(tool, "domy")
    assert r.returncode == 0
    assert "Nic se nevrací." in r.stdout

    r = spust(tool, "domy", "Holice")
    assert r.returncode == 0
    out = r.stdout
    assert "Holicích čp. 12 (1 zdroj)" in out
    assert "Holicích čp. 15 (1 zdroj)" in out
    assert "čp. 20" not in out
    radky = out.splitlines()
    i = next(n for n, radek in enumerate(radky) if "čp. 12 (" in radek)
    j = next(n for n, radek in enumerate(radky) if "čp. 15 (" in radek)
    assert not radky[i + 1].endswith("(obec odvozená)")
    assert radky[j + 1].endswith("(obec odvozená)")


def test_prazdny_projekt_a_spatne_argumenty(tmp_path):
    tools = tmp_path / "tools"
    tools.mkdir()
    shutil.copyfile(TOOL, tools / "okoli.py")
    shutil.copyfile(TOOL.parent / "osoby_data.py", tools / "osoby_data.py")
    tool = tools / "okoli.py"
    for prikaz in ("kmotri", "domy"):
        r = spust(tool, prikaz)
        assert r.returncode == 0
        assert r.stdout.startswith("Je to stopa, kde hledat, ne doklad.")
        assert "Nic se nevrací." in r.stdout

    r = spust(tool, "-h")
    assert r.returncode == 0
    assert "Použití" in r.stdout

    r = spust(tool, "nesmysl")
    assert r.returncode == 2
    assert len(r.stderr.strip().splitlines()) == 1
    r = spust(tool, "domy", "a", "b", "c", "d")
    assert r.returncode == 2
    assert len(r.stderr.strip().splitlines()) == 1
