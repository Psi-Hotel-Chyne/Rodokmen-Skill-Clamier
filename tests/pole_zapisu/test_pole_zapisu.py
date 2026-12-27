"""tools/pole_zapisu.py a jeho upozornění v kontrola.py: vymyšlený projekt v dočasné složce, obrázky kreslí Pillow."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

Image = pytest.importorskip("PIL.Image")

TOOLS = Path(__file__).resolve().parents[2] / "skills" / "rodokmen" / "tools"
KEY = "krest_novak"
PREPIS = {"cs": "Jan Novák, syn Jana Nováka z Holic.", "orig": "[Dítě] Joannes\n[Otec] Joannes Nowak"}


@pytest.fixture
def projekt(tmp_path):
    for d in ("tools", "data", "vyrezy", "zdroje"):
        (tmp_path / d).mkdir()
    for f in ("pole_zapisu.py", "kontrola.py", "osoby_data.py"):
        shutil.copy(TOOLS / f, tmp_path / "tools" / f)
    (tmp_path / "data" / "osoby.py").write_text(f'P = {{1: dict(n="Jan Novák", y="", st="fam", f=[], r=["{KEY}"])}}\n', encoding="utf-8")
    zapis_json(tmp_path / "data" / "zaznamy.json",
               [{"klic": KEY, "druh": "N", "datum": "1890", "nazev": "Křest", "shrnuti": "Jan Novák", "odkaz": "x"}])
    zapis_json(tmp_path / "data" / "prepisy.json", {KEY: PREPIS})
    Image.new("RGB", (800, 200), "white").save(tmp_path / "zdroje" / f"{KEY}.jpg")
    Image.new("RGB", (400, 100), "white").save(tmp_path / "vyrezy" / f"{KEY}.jpg")
    return tmp_path


def zapis_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def run(projekt, tool, *args):
    return subprocess.run([sys.executable, "-I", "-X", "utf8", str(projekt / "tools" / tool), *args],
                          capture_output=True, text=True, encoding="utf-8")


def pole(fid="otec", boxes=((400, 0, 800, 200),), cs=("Nováka",), orig=("Joannes Nowak",)):
    return {"id": fid, "label": "Otec", "boxes": [list(b) for b in boxes], "cs": list(cs), "orig": list(orig)}


def uloz(projekt, *fields, key=KEY):
    zapis_json(projekt / "vstup.json", {key: list(fields)})
    return run(projekt, "pole_zapisu.py", "zapis", str(projekt / "vstup.json"))


def data(projekt):
    return json.loads((projekt / "data" / "pole_zapisu.json").read_text(encoding="utf-8"))


def test_save_repeat_context_and_other_entries_untouched(projekt):
    jine = {"w": 10, "h": 10, "fields": []}
    zapis_json(projekt / "data" / "pole_zapisu.json", {"jiny": jine})
    r = uloz(projekt, pole("dite", ((0, 0, 200, 100),), ["Jan"], ["Dítě] ‖Joannes"]),
             pole(cs=["syn ‖Jan"]))
    assert r.returncode == 0, r.stderr
    d = data(projekt)
    assert d["jiny"] == jine and (d[KEY]["w"], d[KEY]["h"]) == (800, 200)
    assert d[KEY]["fields"][0]["boxes"] == [[0.0, 0.0, 0.25, 0.5]]
    assert d[KEY]["fields"][1]["cs"] == [["Jan", 1]]
    assert b"\r\n" not in (projekt / "data" / "pole_zapisu.json").read_bytes()
    assert (projekt / "pracovni" / "pole_zapisu" / f"kontrola_{KEY}.png").is_file()


@pytest.mark.parametrize("fields, message", [
    ([pole(), pole("x", cs=["Josef"], orig=[])], "chybí „Josef“"),
    ([pole(boxes=((0, 0, 801, 50),))], "mimo snímek"),
    ([pole(), pole("x", cs=["Jana Nováka"], orig=[])], "překrývají"),
    ([pole('a"><b')], "smí mít jen"),
    ([pole(cs=["\ue000"])], "soukromé oblasti"),
    ([pole(boxes=())], "čekám 1 až 60"),
])
def test_one_bad_mark_saves_nothing(projekt, fields, message):
    r = uloz(projekt, *fields)
    assert r.returncode != 0 and message in r.stderr and "Traceback" not in r.stderr
    assert not (projekt / "data" / "pole_zapisu.json").exists()


def test_missing_record_scan_transcription_and_bad_arguments(projekt):
    assert "není v data/zaznamy.json" in uloz(projekt, pole(), key="neznamy").stderr
    zapis_json(projekt / "data" / "prepisy.json", {})
    assert "nemá přepis" in uloz(projekt, pole()).stderr
    zapis_json(projekt / "data" / "prepisy.json", {KEY: PREPIS})
    for d in ("zdroje", "vyrezy"):
        (projekt / d / f"{KEY}.jpg").unlink()
    r = uloz(projekt, pole())
    assert r.returncode != 0 and "nemá snímek" in r.stderr
    assert not (projekt / "data" / "pole_zapisu.json").exists()
    for args in ((), ("mrizka",), ("zapis", "a", "b")):
        r = run(projekt, "pole_zapisu.py", *args)
        assert r.returncode != 0 and "Použití" in r.stderr
    assert run(projekt, "pole_zapisu.py", "--help").returncode == 0


def test_crop_is_used_when_full_scan_was_cut_differently(projekt):
    Image.new("RGB", (900, 900), "white").save(projekt / "zdroje" / f"{KEY}.jpg")
    assert uloz(projekt, pole(boxes=((0, 0, 400, 100),))).returncode == 0
    assert (data(projekt)[KEY]["w"], data(projekt)[KEY]["h"]) == (400, 100)
    assert run(projekt, "pole_zapisu.py", "mrizka", KEY, "0,0,200,100").returncode == 0
    assert run(projekt, "pole_zapisu.py", "nahled", KEY).returncode == 0


def test_kontrola_warns_about_marks_that_no_longer_fit(projekt):
    def kontrola():
        r = run(projekt, "kontrola.py", "--vse")
        assert r.returncode == 0, r.stdout + r.stderr
        return [line for line in r.stdout.splitlines() if "pole_zapisu" in line]

    assert kontrola() == []
    assert uloz(projekt, pole()).returncode == 0
    assert kontrola() == []
    zapis_json(projekt / "data" / "prepisy.json", {KEY: {**PREPIS, "cs": "Jan Novák."}})
    assert f"zápis {KEY}" in kontrola()[0] and "Nováka" in kontrola()[0]
    zapis_json(projekt / "data" / "pole_zapisu.json", {"jiny": data(projekt)[KEY]})
    assert "jiny není v zaznamy.json" in kontrola()[0]
    for bad in ("{", "[]", '{"%s": {}}' % KEY):
        (projekt / "data" / "pole_zapisu.json").write_text(bad, encoding="utf-8")
        assert len(kontrola()) == 1 and "poškozený" in kontrola()[0]


def test_changed_transcription_is_named_until_the_marks_are_saved_again(projekt):
    assert uloz(projekt, pole()).returncode == 0
    veta = "přepis se od označení míst na snímku změnil"
    assert veta not in run(projekt, "kontrola.py").stdout
    zapis_json(projekt / "data" / "prepisy.json", {KEY: {**PREPIS, "cs": "Josef Novák, syn Jana Nováka z Holic."}})   # slova míst v textu zůstala
    assert veta in run(projekt, "kontrola.py").stdout
    d = data(projekt)
    del d[KEY]["t"]   # místa uložená starší verzí otisk nemají
    zapis_json(projekt / "data" / "pole_zapisu.json", d)
    assert veta not in run(projekt, "kontrola.py").stdout
