"""„Co hledáme“: otevřená otázka ukáže text pro rodinu (třetí položka ISSUES), odkazy na osoby zůstanou podle pracovního stavu.
Spuštění z kořene projektu:  python -I -X utf8 -m pytest tests/export/test_otazky.py -q"""
import json, pathlib, subprocess, sys

SKILL = pathlib.Path(__file__).resolve().parents[2] / "skills" / "rodokmen"


def py(*a):
    return subprocess.run([sys.executable, "-I", "-X", "utf8", *map(str, a)], capture_output=True, text=True, encoding="utf-8")


def test_text_pro_rodinu(tmp_path):
    projekt = tmp_path / "p"
    assert py(SKILL / "tools" / "novy_projekt.py", projekt, "--ukazka").returncode == 0
    with open(projekt / "data" / "osoby.py", "a", encoding="utf-8") as f:
        f.write('\nISSUES = [\n'
                ' ("Kdy se narodil?", "Otevřené: Josef Šimek (28), sn. 214.", "Rok křtu zatím neznáme."),\n'
                ' ("Bez textu", "Otevřené: Josef Šimek (28)."),\n'
                ' ("Prázdný text", "Otevřené: jiný stav.", " "),\n'
                ' ("Hotovo", "Vyřešeno 1. 12. 2026: našli jsme ho.", "Starý text."),\n'
                ' "Jen otázka",\n]\n')
    r = py(projekt / "tools" / "export_web.py")
    assert r.returncode == 0, r.stdout + r.stderr
    raw = (projekt / "web" / "src" / "data" / "site.json").read_text(encoding="utf-8")
    q = json.loads(raw)["issues"]
    assert [x["text"] for x in q] == ["Rok křtu zatím neznáme.", "Otevřené: Josef Šimek (28).", "Otevřené: jiný stav.",
                                      "Vyřešeno 1. 12. 2026: našli jsme ho.", ""]
    assert q[0]["people"] == q[1]["people"] and len(q[0]["people"]) == 1
    assert all(set(x) == {"id", "title", "text", "people"} for x in q) and "sn. 214" not in raw

    out = py(projekt / "tools" / "kontrola.py")
    assert "ISSUES[" not in out.stdout + out.stderr
    with open(projekt / "data" / "osoby.py", "a", encoding="utf-8") as f:
        f.write('\nISSUES = [("a", "b", "c", "d"), ("a", "b", 3)]\n')
    out = py(projekt / "tools" / "kontrola.py")
    assert "ISSUES[0]" in out.stdout + out.stderr and "ISSUES[1]" in out.stdout + out.stderr


def test_pracovni_stav_nezustane_ani_po_chybe(tmp_path):
    """Rozšířený export smí spadnout (web se dogeneruje bez něj), pracovní stav se přesto do site.json nedostane."""
    projekt = tmp_path / "p"
    assert py(SKILL / "tools" / "novy_projekt.py", projekt, "--ukazka").returncode == 0
    with open(projekt / "data" / "osoby.py", "a", encoding="utf-8") as f:
        f.write('\nISSUES = [("Kdy?", "Otevřené: sn. 214.", "Zatím nevíme.")]\n')
    with open(projekt / "tools" / "export_struktura.py", "a", encoding="utf-8") as f:
        f.write('\n\ndef rozsir(*a, **k):\n    raise ValueError("schválně")\n')
    r = py(projekt / "tools" / "export_web.py")
    assert "schválně" in r.stdout + r.stderr
    raw = (projekt / "web" / "src" / "data" / "site.json").read_text(encoding="utf-8")
    assert "Zatím nevíme." in raw and "sn. 214" not in raw
