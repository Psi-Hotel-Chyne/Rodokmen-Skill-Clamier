"""precteno.py: dotaz, co z svazku už je přečtené (vymyšlená data).
Spuštění: python -I -X utf8 -m pytest tests/precteno/test_precteno.py -q"""
import json, os, shutil, subprocess, sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
DENIK = ("| # | datum | zdroj | rozsah | hledáno | výsledek | citace |\n|---|---|---|---|---|---|---|\n"
         "| 1 | 2026-12-01 | Matrika Xov Z IX 99 | sn. 97 | Novák | NENALEZENO-DOKLAD | - |\n"
         "| 2 | 2026-12-02 | Matrika Xov Z IX 99 | sn. 9 | Dvořák | nalezeno | - |\n")


def projekt(tmp_path):
    (tmp_path / "tools").mkdir()
    shutil.copy(os.path.join(TOOLS, "precteno.py"), tmp_path / "tools" / "precteno.py")
    d = tmp_path / "data"
    d.mkdir()
    (d / "svazky.json").write_text(json.dumps({"xov1": {
        "archiv": "A", "svazek": "Matrika Xov, sign. Z IX 99, inv. č. 12345", "popis": "", "url": "https://example.invalid/x"}}),
        encoding="utf-8")
    (d / "zaznamy.json").write_text(json.dumps([
        {"klic": "x_97", "svazek": "xov1", "snimek": "97", "datum": "1. 1. 1800", "nazev": "Křest"},
        {"klic": "x_12", "svazek": "xov1", "snimek": "12", "datum": "2. 2. 1801", "nazev": "Úmrtí"}]), encoding="utf-8")
    (d / "research_log.md").write_text(DENIK, encoding="utf-8")
    (tmp_path / "vyrezy").mkdir()
    (tmp_path / "vyrezy" / "x_97.jpg").write_bytes(b"x")
    return tmp_path


def run(tmp_path, *args):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(tmp_path / "tools" / "precteno.py"), *args],
                       capture_output=True, text=True, encoding="utf-8", cwd=tmp_path)
    return r.returncode, r.stdout + r.stderr


def test_hit_by_id(tmp_path):
    code, out = run(projekt(tmp_path), "xov1")
    assert code == 0 and "svazek xov1 (sign. Z IX 99)" in out
    assert "x_97" in out and "výřez ano" in out and "x_12" in out and "výřez ne" in out


def test_hit_by_signature_substring(tmp_path):
    code, out = run(projekt(tmp_path), "z ix 99")
    assert code == 0 and "svazek xov1" in out


def test_snimek_filter(tmp_path):
    code, out = run(projekt(tmp_path), "xov1", "97")
    assert code == 0 and "x_97" in out and "x_12" not in out


def test_diary_row_matches_whole_word_only(tmp_path):
    p = projekt(tmp_path)
    code, out = run(p, "xov1", "9")
    assert "# 2 " in out and "# 1 " not in out
    code, out = run(p, "xov1", "97")
    assert "# 1 " in out and "# 2 " not in out


def test_miss_exits_1(tmp_path):
    p = projekt(tmp_path)
    assert run(p, "nic-takového")[0] == 1
    assert run(p, "xov1", "500")[0] == 1


def test_usage_error_exits_2(tmp_path):
    assert run(projekt(tmp_path))[0] == 2


def test_diary_scan_range_and_not_other_numbers(tmp_path):
    p = projekt(tmp_path)
    with open(p / "data" / "research_log.md", "a", encoding="utf-8") as f:
        f.write("| 3 | 2026-12-03 | Matrika Xov Z IX 99, sn. 40–44 (str. 13) | 1801 | Svoboda | NENALEZENO-ORIENT | - |\n")
    assert "# 3 " in run(p, "xov1", "42")[1]
    assert "# 3 " not in run(p, "xov1", "13")[1]


def test_signature_needs_whole_words(tmp_path):
    p = projekt(tmp_path)
    assert run(p, "ix 9")[0] == 1          # ne „ix 99“
    assert run(p, "z ix 99")[0] == 0


def test_volume_only_in_diary(tmp_path):
    p = projekt(tmp_path)
    with open(p / "data" / "research_log.md", "a", encoding="utf-8") as f:
        f.write("| 4 | 2026-12-04 | rejstřík Q VII 3, sn. 5 | 1801 | Svoboda | NENALEZENO-ORIENT | - |\n")
    code, out = run(p, "Q VII 3")
    assert code == 0 and "není v data/svazky.json" in out and "# 4 " in out
    assert run(p, "Q VII 3", "6")[0] == 1


def test_diary_row_with_text_id_is_found(tmp_path):
    p = projekt(tmp_path)
    with open(p / "data" / "research_log.md", "a", encoding="utf-8") as f:
        f.write("| BA-1 | 2026-12-05 | Xov Z IX 99 | sn. 60 | x | NENALEZENO-DOKLAD | - |\n")
    assert run(p, "xov1", "60")[0] == 0


def test_estimates_and_leftovers_are_not_reads(tmp_path):
    p = projekt(tmp_path)
    with open(p / "data" / "research_log.md", "a", encoding="utf-8") as f:
        f.write("| 5 | 2026-12-05 | Xov Z IX 99 | zbývá (sn. ~56–73); I-O asi sn. 80–90 | x | NENALEZENO-ORIENT | - |\n")
    assert run(p, "xov1", "60")[0] == 1
    assert run(p, "xov1", "85")[0] == 1


def test_screenshot_named_with_underscores_is_found(tmp_path):
    p = projekt(tmp_path)
    (p / "pracovni").mkdir(exist_ok=True)
    for f in ("mza_1234_16.png", "mza_12345_17.png"):
        (p / "pracovni" / f).write_bytes(b"x")
    code, out = run(p, "mza_1234", "16")
    assert code == 0 and "mza_1234_16.png" in out
    assert run(p, "mza_1234", "17")[0] == 1   # jiná kniha
    assert run(p, "mza_1234", "6")[0] == 1


def test_diary_row_shows_its_result(tmp_path):
    _, out = run(projekt(tmp_path), "xov1", "97")
    assert "NENALEZENO-DOKLAD" in out
