import datetime
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[2] / "skills" / "rodokmen" / "tools" / "slabiny.py"


def spust(tmp_path, P, SAME=None, args=()):
    data = tmp_path / "data"
    data.mkdir(exist_ok=True)
    tools = tmp_path / "tools"
    tools.mkdir(exist_ok=True)
    shutil.copy(TOOL, tools / "slabiny.py")
    shutil.copy(TOOL.parent / "osoby_data.py", tools / "osoby_data.py")
    text = "P = " + repr(P) + "\n"
    if SAME is not None:
        text += "SAME = " + repr(SAME) + "\n"
    (data / "osoby.py").write_text(text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, "-I", "-X", "utf8", str(tools / "slabiny.py"), *args],
        capture_output=True,
        encoding="utf-8",
        timeout=30,
    )


def osoba(n, st="doc", y="", f=None):
    return {"n": n, "st": st, "y": y, "f": list(f or []), "r": []}


def test_pocet_visi_na_slabe_vazbe_se_same(tmp_path):
    P = {
        1: osoba("Petr Novák", y="1925", f=["* 1. 1. 1925", "† 1. 1. 2000"]),
        2: osoba("Jan Novák", y="1900", f=["* 1. 1. 1900", "† 1. 1. 1980"]),
        3: osoba("Marie Nováková", y="1902", f=["* 1. 1. 1902", "† 1. 1. 1982"]),
        4: osoba("Otec Předek", st="prob", y="1870", f=["* 1. 1. 1870", "† 1. 1. 1950"]),
        5: osoba("Matka Předka", y="1872", f=["* 1. 1. 1872", "† 1. 1. 1952"]),
        8: osoba("Děd Novák", y="1840", f=["* 1. 1. 1840", "† 1. 1. 1920"]),
        9: osoba("Babi Nováková", y="1842", f=["* 1. 1. 1842", "† 1. 1. 1922"]),
        18: osoba("Praděd Novák", y="1810", f=["* 1. 1. 1810", "† 1. 1. 1890"]),
        19: osoba("Prababi Alias", y="1812", f=["* 1. 1. 1812", "† 1. 1. 1892"]),
    }
    SAME = {19: 6}
    P[6] = osoba("Hlavní Místo", y="1812", f=["* 1. 1. 1812", "† 1. 1. 1892"])
    P[12] = osoba("Jeho Otec", y="1780", f=["* 1. 1. 1780", "† 1. 1. 1850"])
    r = spust(tmp_path, P, SAME=SAME)
    assert r.returncode == 0
    out = r.stdout
    radky = [l for l in out.splitlines() if "Otec Předek" in l and "lidí:" in l]
    assert len(radky) == 1
    assert "lidí: 6" in radky[0]
    assert "Jan Novák" in radky[0]
    assert "prob" in radky[0]
    assert "Prababi Alias" not in out
    assert "Celkem: slabé vazby 1," in out


def test_smycka_v_same_neskonci(tmp_path):
    P = {
        1: osoba("Petr Novák", y="1925", f=["* 1. 1. 1925", "† 1. 1. 2000"]),
        2: osoba("Jan Novák", y="1900", f=["* 1. 1. 1900", "† 1. 1. 1980"]),
        4: osoba("Otec Novák", st="prob", y="1870", f=["* 1. 1. 1870", "† 1. 1. 1950"]),
        8: osoba("Děd A Novák", y="1840", f=["* 1. 1. 1840", "† 1. 1. 1920"]),
        9: osoba("Děd B Novák", y="1842", f=["* 1. 1. 1842", "† 1. 1. 1922"]),
    }
    SAME = {8: 9, 9: 8}
    r = spust(tmp_path, P, SAME=SAME)
    assert r.returncode == 0
    assert "== Slabé vazby" in r.stdout
    radky = [l for l in r.stdout.splitlines() if "Otec Novák" in l and "lidí:" in l]
    assert len(radky) == 1
    assert "lidí: 3" in radky[0]


def test_mozna_zijici_osoba_se_vynecha(tmp_path):
    rok = datetime.date.today().year
    P = {
        1: osoba("Petr Novák", y="2010", f=["* 1. 1. 2010", "† 1. 1. 2020"]),
        2: osoba("Živý Novák", y=f"*{rok - 40}", f=[f"* {rok - 40}"]),
        3: osoba("Starý Novák", y="1900", f=["* 1900"]),
    }
    r = spust(tmp_path, P)
    assert r.returncode == 0
    out = r.stdout
    assert "Živý Novák" not in out
    assert "Starý Novák" in out
    assert "roky neznámé" not in out


def test_snatek_jen_jednou_za_par(tmp_path):
    P = {
        1: osoba("Petr Novák", y="1925", f=["* 1. 5. 1925", "† 1. 1. 2000"]),
        2: osoba("Jan Novák", y="1900", f=["* 1. 1. 1900", "× 1924", "† 1. 1. 1980"]),
        3: osoba("Marie Nováková", y="1902", f=["* 1. 1. 1902", "† 1. 1. 1982"]),
        4: osoba("Josef Novák", y="1870", f=["* 1. 1. 1870", "† 1. 1. 1940"]),
        5: osoba("Anna Nováková", y="1872", f=["* 1. 1. 1872", "× 10. 10. 1895 Holice", "† 1. 1. 1942"]),
    }
    r = spust(tmp_path, P)
    assert r.returncode == 0
    out = r.stdout
    snatky = [l for l in out.splitlines() if "sňatek" in l]
    assert len(snatky) == 1
    assert snatky[0].split()[1] == "2"
    assert "Jan Novák" in snatky[0]
    assert "1910-1926" in snatky[0]
    assert "Josef Novák" not in out
    assert "Anna Nováková" not in out
    assert "Celkem: slabé vazby 0, chybějící události 1" in out


def test_okna_z_roku_ditete(tmp_path):
    P = {
        1: osoba("Petr Novák", y="1925", f=["* 1. 1. 1925", "† 1. 1. 2000"]),
        2: osoba("Jan Novák", y="1900", f=["* 5. 5. 1900", "† 1. 1. 1980"]),
        4: osoba("Oldřich Novák", y="", f=["† Holice"]),
    }
    r = spust(tmp_path, P)
    assert r.returncode == 0
    radky = [l for l in r.stdout.splitlines() if "Oldřich Novák" in l]
    narozeni = [l for l in radky if "narození" in l]
    snatek = [l for l in radky if "sňatek" in l]
    umrti = [l for l in radky if "úmrtí" in l]
    assert len(narozeni) == 1 and "1850-1884" in narozeni[0]
    assert len(snatek) == 1 and "1885-1901" in snatek[0]
    assert len(umrti) == 1 and "1900-1985" in umrti[0]


def test_rok_smrti_z_rozsahu_a_den_jen_pred_carkou(tmp_path):
    rok = datetime.date.today().year
    P = {
        1: osoba("Petr Novák", y="1995"),
        2: osoba("Jan Novák", y=f"{rok - 90}–{rok - 10}", f=["× Marie Malá, děti od 1. 2. 1790"]),
        4: osoba("Josef Novák", y="1826 – před 1895"),
    }
    out = spust(tmp_path, P).stdout
    radky = {(l.split()[1], next(u for u in ("narození", "sňatek", "úmrtí") if u in l)): l.split()[-1]
             for l in out.splitlines() if l.startswith("g")}
    assert radky[("2", "úmrtí")] == f"{rok - 12}-{rok - 8}"
    assert ("2", "sňatek") in radky
    assert radky[("4", "úmrtí")] == "1875-1895"   # „před 1895“ je horní konec okna


def test_vse_ukaze_vsechny_radky(tmp_path):
    P = {}
    for k in range(1, 20):
        P[k] = osoba(
            f"Osoba {k} Novák",
            st="doc" if k == 1 else "prob",
            y="1900",
            f=["* 1. 1. 1900", "† 1. 1. 1950"],
        )
    r = spust(tmp_path, P)
    assert r.returncode == 0
    radky = r.stdout.splitlines()
    assert "… a dalších 3 (--vse)" in r.stdout
    assert sum("lidí:" in l for l in radky) == 15
    r2 = spust(tmp_path, P, args=("--vse",))
    assert r2.returncode == 0
    assert "… a dalších" not in r2.stdout
    assert sum("lidí:" in l for l in r2.stdout.splitlines()) == 18
    r3 = spust(tmp_path, P, args=("--do", "2", "--vse"))
    assert r3.returncode == 0
    assert "Celkem: slabé vazby 2, chybějící události 1" in r3.stdout
    r4 = spust(tmp_path, P, args=("999",))
    assert r4.returncode == 2
    assert len([l for l in (r4.stdout + r4.stderr).splitlines() if l.strip()]) == 1
    r5 = spust(tmp_path, P, args=("--do", "x"))
    assert r5.returncode == 2
    assert len([l for l in (r5.stdout + r5.stderr).splitlines() if l.strip()]) == 1
