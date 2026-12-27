"""Nálezy kontroly verze 2.0.3: brzda, hooky, GEDCOM, slabiny.py, okoli.py a kniha.py. Vymyšlené rodiny, bez sítě."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[2] / "skills" / "rodokmen" / "tools"
PY = [sys.executable, "-I", "-X", "utf8"]


def nacti(jmeno):
    sys.path.insert(0, str(TOOLS))
    try:
        spec = importlib.util.spec_from_file_location(jmeno + "_203", TOOLS / (jmeno + ".py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path.remove(str(TOOLS))


def projekt(tmp_path, nastroj, P, SAME=None, zaznamy=(), mista=None, args=()):
    for d in ("data", "tools"):
        (tmp_path / d).mkdir(exist_ok=True)
    for f in (nastroj, "osoby_data.py"):
        shutil.copy(TOOLS / f, tmp_path / "tools")
    (tmp_path / "data" / "osoby.py").write_text(f"P = {P!r}\nSAME = {SAME or {}!r}\n", encoding="utf-8")
    (tmp_path / "data" / "zaznamy.json").write_text(json.dumps(list(zaznamy)), encoding="utf-8")
    (tmp_path / "data" / "mista.json").write_text(json.dumps(mista or {}), encoding="utf-8")
    r = subprocess.run(PY + [str(tmp_path / "tools" / nastroj), *args], capture_output=True, encoding="utf-8", timeout=30)
    assert r.returncode == 0, r.stderr
    return r.stdout


def brzda(tmp_path, *args, vstup=None):
    env = dict(os.environ, SLUSNE_STAV=str(tmp_path / "stav"))
    return subprocess.run(PY + [str(TOOLS / "slusne.py"), *map(str, args)], capture_output=True, encoding="utf-8",
                          errors="replace", timeout=60, env=env, input=vstup)


# --- brzda: cesty, kterými by dotaz odešel mimo ni ---
@pytest.mark.parametrize("args", [["-K", "a.txt"], ["-sKa.txt"], ["--config=a.txt"], ["-s", "--config", "a.txt"]])
def test_curl_config_is_refused(tmp_path, args):
    r = brzda(tmp_path, "curl", *args)
    assert r.returncode == 2 and "--config nejde" in r.stderr


def test_grouped_short_options():
    s = nacti("slusne")
    assert s._curl_prepinace(["-sw", "%{http_code}", "-SLo", "x.jpg", "-H", "-w"]) == [
        ("-s", False), ("-w", False), ("%{http_code}", True), ("-S", False), ("-L", False), ("-o", False), ("x.jpg", True),
        ("-H", False), ("-w", True)]
    assert s._curl_prepinace(["-oimg", "--url=https://a.cz/-g"]) == [("-o", False), ("img", True), ("--url", False),
                                                                     ("https://a.cz/-g", True)]


@pytest.mark.parametrize("kod, hlaska", [
    ("import httpx", "httpx brzda neuhlídá"), ("import os; os.system('curl -s https://a.cz')", "pro shell"),
    ("import subprocess; subprocess.run('wget https://a.cz', shell=True)", "pro shell"),
    ("import subprocess; subprocess.run(['wget', 'https://a.cz'])", "wget brzda neumí"),
    ("import os; os.system('echo ano')", None)])
def test_python_script_cannot_leave_the_brake(tmp_path, kod, hlaska):
    r = brzda(tmp_path, "-c", kod)
    assert hlaska in r.stderr if hlaska else r.returncode == 0 and "ano" in r.stdout


def test_wget_and_python_inside_a_shell_script(tmp_path):
    (tmp_path / "site.py").write_text("import httpx", encoding="utf-8")
    (tmp_path / "x.sh").write_text("wget https://a.cz\npython3 -I site.py\npython3 --version\n", encoding="utf-8", newline="\n")
    env = dict(os.environ, SLUSNE_STAV=str(tmp_path / "stav"))
    r = subprocess.run(PY + [str(TOOLS / "slusne.py"), "bash", "x.sh"], capture_output=True, encoding="utf-8", errors="replace",
                       timeout=60, env=env, cwd=tmp_path)
    assert "wget brzda neumí" in r.stderr and "httpx brzda neuhlídá" in r.stderr and "Python 3" in r.stdout


def test_one_queue_when_pages_and_images_share_the_pause(tmp_path, monkeypatch):
    monkeypatch.setenv("SLUSNE_STAV", str(tmp_path))
    s, cas, cekani = nacti("slusne"), [1_800_000_000.0], []
    monkeypatch.setattr(s.time, "time", lambda: cas[0])
    monkeypatch.setattr(s.time, "sleep", lambda x: (cekani.append(x), cas.__setitem__(0, cas[0] + x)))
    s.pockej("https://www.portafontium.eu/a")
    s.pockej("https://www.portafontium.eu/iiif/b.jpg")
    assert sum(cekani) == pytest.approx(10)


def test_foreign_hook_in_the_same_group_stays():
    np = nacti("novy_projekt")
    cizi = [{"type": "command", "command": "echo x"}, {"type": "command", "command": "echo audit-hlidac_site.py"}]
    for nas in (np.hook_hlidace(), {"type": "command", "command": np.HLIDAC},
                {"type": "command", "command": "C:/Python/python.exe -I -X utf8 ../tools/hlidac_site.py"},
                {"type": "command", "command": f'"C:/Můj Python/python.exe" -I -X utf8 -c "{np.KOD_CODEX}"'},
                {"type": "command", "command": f'python3 -I -X utf8 -c "{np.KOD_CODEX_DO_2_0}"'}):
        assert np.bez_hlidace([{"matcher": "Bash", "hooks": [nas, *cizi]}, {"matcher": "Bash", "hooks": [nas]}]) == [
            {"matcher": "Bash", "hooks": cizi}]


# --- GEDCOM a kontrola ---
@pytest.mark.parametrize("fakt, vira", [("římsko-katolické vyznání", True), ("evangelík a. v.", True), ("bez vyznání", True),
                                       ("evangelický farář", False), ("židovský obchodník", False)])
def test_religion_is_the_whole_fact(fakt, vira):
    assert bool(nacti("ged_export").VIRA.fullmatch(fakt)) == vira


@pytest.mark.parametrize("roky, datum", [("1700–1760?", "ABT 1760"), ("1700 – 1760 (?)", "ABT 1760"), ("1700–1760", "1760")])
def test_uncertain_death_year_stays_uncertain(tmp_path, roky, datum):
    for f in ("export_web.py", "export_struktura.py"):
        (tmp_path / "tools").mkdir(exist_ok=True)
        shutil.copy(TOOLS / f, tmp_path / "tools")
    P = {1: dict(n="Petr Novák", y="1890–1950", st="doc", f=[], r=[]), 2: dict(n="Jan Novák", y=roky, st="doc", f=["evangelický farář"], r=[])}
    projekt(tmp_path, "ged_export.py", P, args=["--slozka"])
    text = next(tmp_path.rglob("*.ged")).read_text(encoding="utf-8-sig")
    assert f"1 DEAT\n2 DATE {datum}\n" in text.replace("\r\n", "\n")
    assert "1 OCCU evangelický farář" in text


def test_import_keeps_web_addresses(tmp_path):
    ged = tmp_path / "s.ged"
    ged.write_text("0 HEAD\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Petr /Nov&aacute;k/\n1 DEAT\n2 DATE 1900\n"
                   "1 NOTE https://example.org/?id=1&section=2&copy=3\n0 TRLR\n", encoding="utf-8")
    recs = nacti("ged_import").read(str(ged))
    text = json.dumps(recs, ensure_ascii=False) if isinstance(recs, dict) else str(recs)
    assert "&section=2&copy=3" in text and "Novák" in text


# --- slabiny.py ---
def osoba(n, y="", f=(), st="doc", **k):
    return dict(n=n, y=y, f=list(f), st=st, r=[], **k)


def udalosti(out):
    return {(r.split()[1], next(u for u in ("narození", "sňatek", "úmrtí") if f" {u} " in r)): r.rsplit("  ", 1)[1].strip()
            for r in out.splitlines() if r.startswith("g")}


def test_windows_follow_bounds_and_written_forms(tmp_path):
    P = {2: osoba("Jan Novák", "* 1850", ["* 14. února 1850 Holice"]),
         4: osoba("Josef Novák", "1826 – před 1895", ["chalupník – po otci"]), 5: osoba("Anna Malá", "1828–1890", ["zahradnice – po matce"]),
         8: osoba("Karel Novák", "asi 1795–1850"), 9: osoba("Marie Horová", "* ? – po 1860"),
         16: osoba("Václav Novák", "", ["* před 1770 Holice"]), 3: osoba("Eva Novotná", "", note="Žijící – údaje jen základní.")}
    u = udalosti(projekt(tmp_path, "slabiny.py", P, args=["--vse"]))
    assert ("2", "narození") not in u and not [k for k in u if k[0] == "3"]
    assert u[("4", "úmrtí")] == "1850-1895" and u[("5", "úmrtí")] == "1888-1892"
    assert u[("8", "narození")] == "1793-1797" and u[("9", "narození")] == "1776-1810"
    assert u[("9", "úmrtí")].startswith("1860-") and u[("16", "narození")] == "1745-1770"


def test_marriage_of_this_couple_and_weak_second_place(tmp_path):
    P = {2: osoba("Jan Novák", "1890–1950", ["* 1. 1. 1890", "† 1. 1. 1950"]),
         4: osoba("Josef Novák", "1840–1900", ["× 3. 2. 1860 Holice, Anna Malá", "× 1875 Holice, s Marií Novou"]),
         5: osoba("Marie Nová", "1850–1910"), 6: osoba("Karel Hora", "1850–1910"), 9: osoba("Eva Horová", "1820–1880"),
         19: osoba("Karel Hora", "1850–1910", st="prob")}
    out = projekt(tmp_path, "slabiny.py", P, SAME={19: 6}, args=["--vse"])
    assert ("4", "sňatek") in udalosti(out)
    slabe = out.split("== Chybějící")[0]
    assert "    19  Karel Hora" in slabe and "dítě: Eva Horová" in slabe


# --- okoli.py ---
def zaznam(klic, text):
    return dict(klic=klic, svazek="1", druh="N", datum="1850", nazev="Křest", shrnuti=text)


def test_godparents_are_not_merged_split_or_parents(tmp_path):
    z = [zaznam("R1", "Josef, syn Jana Nováka a Marie Malé, kmotr Jaroslav Hora. Svědek Karel Dušek."),
         zaznam("R2", "Anna, dcera Jana Nováka a Marie Malé, kmotr Jaromír Hora. Se svědkem Karlem Duškem."),
         zaznam("R3", "Václav Kolář, kmotr, a Anna Dušková, svědkyně.")]
    out = projekt(tmp_path, "okoli.py", {1: osoba("Petr Dušek"), 2: osoba("Jan Kolář")}, zaznamy=z, args=["kmotri", "--vse"])
    vraceji, rodina = out.split("Příjmení rodiny:")
    assert "Karel Dušek, svědek, 2 záznamy" in vraceji
    assert "Hora" not in vraceji and "Novák" not in vraceji and "Mal" not in vraceji
    assert "Anna Dušková" in rodina and "Václav Kolář" in rodina


@pytest.mark.parametrize("a, b, spolu", [("Hradec", "Hradiště", False), ("Holice", "Holičky", False), ("Bukovina", "Bukovany", False),
                                         ("Lhota", "Ve Lhotě", True), ("Hradec", "V Hradci", True), ("Dolní Lhota", "V Dolní Lhotě", True),
                                         ("Nová Ves", "V Nové Vsi", True), ("Holice", "V Holicích", True)])
def test_houses_of_two_villages(tmp_path, a, b, spolu):
    z = [zaznam("R1", f"{a} čp. 5"), zaznam("R2", f"{b} čp. 5")]
    out = projekt(tmp_path, "okoli.py", {1: osoba("Petr Novák")}, zaznamy=z, args=["domy"])
    assert ("(2 zdroje)" in out) == spolu, out


def test_bare_number_belongs_to_the_last_village_mentioned(tmp_path):
    P = {1: osoba("Petr Novák"), 2: osoba("Jan Novák", f=["* 1862 Holice čp. 5, od 1869 v Ostřetíně, čp. 16"])}
    out = projekt(tmp_path, "okoli.py", P, args=["domy", "Ostřetín"])
    assert "čp. 16" in out and "Nic se nevrací" not in out


# --- kniha.py ---
class Kn:
    def __init__(self, P):
        self.d = {"P": P}


def test_book_marriage_death_and_living():
    k = nacti("kniha")
    P = {4: osoba("Josef Novák", "1880–1950", ["× 1910 Holice, Anna Malá", "× 1919 Lhota, Josefa Pokorná"]), 5: osoba("Josefa Pokorná", "1890–1960")}
    assert k.svatba(Kn(P), 4, 5) == (1919, "Lhota")
    assert k.svatba(Kn(P), 4, 7) == (1910, "Holice")
    ziva = osoba("Jana Malá", "", ["* 12. 5. 1962 Pardubice", "vdova po Josefu († 1995)"], st="fam")
    assert k.zije(ziva) and not k.zemrel(ziva)
    assert k.rok_umr(osoba("Jan", "* 1880", ["† 3. 4. 1912 Holice"])) == 1912
    assert k.zemrel(osoba("Jan", "† 1940"))


def test_drop_cap_only_in_the_first_paragraph():
    k = nacti("kniha")
    assert k.iniciala("<p>Jan koval.</p>") == '<p class="prvni inic">Jan koval.</p>'
    assert k.iniciala("<p>„Tatínek koval,“ řekla.</p><p>Pak odešel.</p>") == "<p>„Tatínek koval,“ řekla.</p><p>Pak odešel.</p>"


def test_ancestor_with_main_number_outside_the_book():
    k = nacti("kniha")
    P = {n: osoba(f"Osoba {n}") for n in (1, 2, 3, 4, 9, 6, 12, 24, 25)}
    P2, same = k.vetev_do_stromu(P, {18: 12}, 2)
    assert P2[18] is P[12] and P2[36] is P[24] and P2[37] is P[25]
    assert same == {12: 18, 24: 36, 25: 37}
    assert k.vetev_do_stromu(P, {18: 12}, 1) == (P, {18: 12})   # celý strom: beze změny
