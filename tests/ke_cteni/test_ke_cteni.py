"""ke_cteni.py: seznam ke čtení pro člověka (vymyšlená data).
Spuštění: python -I -X utf8 -m pytest tests/ke_cteni/test_ke_cteni.py -q"""
import json, os, shutil, subprocess, sys, time

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
CIL = {"svazek": "xov1", "snimky": "asi 52-54", "hledat": "křest Jana <Nováka> 1860", "opsat": "otec matky", "osoby": [8]}


@pytest.fixture
def kolo(tmp_path):
    (tmp_path / "tools").mkdir()
    for f in ("ke_cteni.py", "precteno.py", "slusne.py", "cache.py", "osoby_data.py"):
        shutil.copy(os.path.join(TOOLS, f), tmp_path / "tools" / f)
    d = tmp_path / "data"
    d.mkdir()
    (d / "svazky.json").write_text(json.dumps({"xov1": {"archiv": "Archiv A", "svazek": "N Xov, sign. Z IX 99",
                                                        "url": "https://archiv.invalid/kniha?a=1&b=2"}}), encoding="utf-8")
    (d / "zaznamy.json").write_text(json.dumps([{"klic": "x", "svazek": "xov1", "snimek": 97}]), encoding="utf-8")
    (d / "research_log.md").write_text("| 7 | 2026-12-01 | Matrika Xov Z IX 99 | sn. 81 | Novák | PLÁN | - |\n", encoding="utf-8")
    (d / "osoby.py").write_text('P = {8: dict(n="Ignác Novák")}\n', encoding="utf-8")
    k = tmp_path / "pracovni" / "vecer"
    k.mkdir(parents=True)
    return k


def run(kolo, cile, *args):
    (kolo / "cile.json").write_text(json.dumps(cile, ensure_ascii=False), encoding="utf-8")
    root = kolo.parent.parent
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(root / "tools" / "ke_cteni.py"), str(kolo / "cile.json"), *args],
                       capture_output=True, text=True, encoding="utf-8", cwd=root, env={**os.environ, "SLUSNE_STAV": str(root / "brzda")})
    return r.returncode, r.stdout + r.stderr


def test_page_has_everything_a_person_needs(kolo):
    code, out = run(kolo, [CIL, {"kniha": "Taufbuch", "archiv": "Matricula", "url": "https://m.invalid/?pg=7", "snimky": "7", "hledat": "křest"}])
    s = (kolo / "seznam.html").read_text(encoding="utf-8")
    assert code == 0 and "2 karet, 4 snímků" in out and "POZOR" not in out
    assert "křest Jana &lt;Nováka&gt; 1860" in s and "Snímek asi 52–54" in s and "Ignác Novák" in s and "1.png" in s
    assert 'href="https://archiv.invalid/kniha?a=1&amp;b=2"' in s and "Matricula" in s


@pytest.mark.parametrize("zmena, hlaska", [
    ({"svazek": "neni"}, "není v data/svazky.json"), ({"snimky": "strana 5"}, "číslo nebo rozsah"), ({"snimky": "9-3"}, "číslo nebo rozsah"),
    ({"hledat": ""}, "chybí „hledat“"), ({"osoby": [999]}, "nejsou v data/osoby.py"), ({"url": "javascript:alert(1)"}, "má začínat https"),
    ({"snimek": 5}, "neznámé pole"), ({"osoby": 8}, "seznam klíčů"), ({"url": 5}, "má začínat https"), ({"url": "http://["}, "má začínat https")])
def test_wrong_target_stops_before_the_page(kolo, zmena, hlaska):
    code, out = run(kolo, [{**CIL, **zmena}])
    assert code == 1 and "cíl 1" in out and hlaska in out and not (kolo / "seznam.html").exists()


def test_scattered_frames_no_link_and_english(kolo):
    code, out = run(kolo, [{"kniha": "Fr V 4", "archiv": "Archive", "snimky": "asi 139-141, 137", "hledat": "baptism"}], "--jazyk", "en")
    s = (kolo / "seznam.html").read_text(encoding="utf-8")
    assert code == 0 and "4 snímků" in out and '<html lang="en">' in s
    assert "Image about 139–141, 137" in s and "no saved link" in s and "<a " not in s


def test_warns_about_a_frame_already_read_and_too_much_work(kolo):
    code, out = run(kolo, [{**CIL, "snimky": "80-110"}])
    assert code == 0 and "snímek 97 už máš" in out and "snímek 81 je v deníku, řádek 7" in out and "na jeden večer moc" in out


def test_an_archive_that_refused_us_is_marked(kolo):
    b = kolo.parent.parent / "brzda"
    b.mkdir()
    (b / "archiv.invalid.json").write_text(json.dumps({"stop": time.time() + 3600}), encoding="utf-8")
    code, out = run(kolo, [{"kniha": "Fr", "archiv": "Archiv A", "snimky": "3", "hledat": "křest"}, CIL])   # první karta je bez odkazu
    assert code == 0 and "je zastavený do" in out and "Sem chodit až po" in (kolo / "seznam.html").read_text(encoding="utf-8")


def test_card_pictures_are_not_frames_of_the_volume(kolo):
    kolo = kolo.rename(kolo.parent / "xov1")   # kolo pojmenované po svazku
    (kolo / "52.png").write_bytes(b"x")
    assert "už máš" not in run(kolo, [CIL])[1]
    (kolo.parent / "xov1_53.png").write_bytes(b"x")
    assert "snímek 53 už máš" in run(kolo, [CIL])[1]


def test_pictures_are_matched_by_card_number(kolo):
    for f in ("1.png", "1b.PNG", "2 (1).jpg", "IMG_2041.jpg", "20261226.png", "10.png"):
        (kolo / f).write_bytes(b"x")
    code, out = run(kolo, [CIL, CIL, CIL], "--doslo")
    assert code == 0 and "1.png, 1b.PNG" in out and "2 (1).jpg" in out and "Hotovo 2 z 3" in out
    assert "Nezařazené" in out and all(x in out.split("Nezařazené")[1] for x in ("IMG_2041.jpg", "20261226.png", "10.png"))
