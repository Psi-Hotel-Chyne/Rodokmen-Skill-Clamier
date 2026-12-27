"""Hlídač sítě v Antigravity a Codexu: co zapíše novy_projekt.py a jak na příkazy odpoví.

Hook se spouští jako v nástroji: Antigravity ze složky .agents přes `cmd /c` nebo `sh -c` (dokumentace přibalená
k verzi 2.4.2), Codex ze složky, kde začal, přes `cmd /C "…"` nebo `sh -lc` (zdrojový kód z 12/2026). Do sítě nic nejde,
příkazy se jen posuzují.
Z kořene repozitáře:  python -I -X utf8 -m pytest -q tests/brzda/test_jine_nastroje.py
"""
import json, os, subprocess, sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "skills", "rodokmen", "tools")
sys.path.insert(0, TOOLS)
import novy_projekt  # noqa: E402

ZKOUSKA = "curl https://zkouska.invalid"   # příkaz z template/AGENTS.md


def zaloz(projekt, *volby):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "novy_projekt.py"), str(projekt), *volby],
                       capture_output=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def nacti(projekt, soubor):
    with open(os.path.join(projekt, soubor), encoding="utf-8") as f:
        return json.load(f)


def prikaz_hooku(projekt, nastroj):
    if nastroj == "antigravity":
        skupiny = nacti(projekt, ".agents/hooks.json")["hlidac-site"]["PreToolUse"]
    else:
        skupiny = [h for h in nacti(projekt, ".codex/hooks.json")["hooks"]["PreToolUse"] if "hlidac_site.py" in json.dumps(h)]
    assert len(skupiny) == 1
    return skupiny[0]["hooks"][0]["command"]


@pytest.fixture(scope="module")
def projekt(tmp_path_factory):
    p = tmp_path_factory.mktemp("jiné nástroje") / "rodokmen"   # mezera a diakritika v cestě
    zaloz(p, "--bez-hlidace")
    return str(p)


def spust(prikaz, vstup, cwd, escapovat=False):
    if os.name != "nt":
        argv = ["sh", "-c", prikaz]
    else:   # escapovat: nástroj předá příkaz jako jeden argument a uvozovky v něm dostanou zpětné lomítko
        argv = ["cmd.exe", "/c", prikaz] if escapovat else f'cmd.exe /C "{prikaz}"'
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    r = subprocess.run(argv, input=json.dumps(vstup, ensure_ascii=False).encode("utf-8"), capture_output=True, cwd=cwd, env=env)
    assert r.returncode == 0, r.stderr.decode("utf-8", "replace")
    return json.loads(r.stdout.decode("utf-8")) if r.stdout.strip() else None


def antigravity(projekt, args, name="run_command", **volby):
    vstup = {"toolCall": {"name": name, "args": args}, "stepIdx": 1, "workspacePaths": [projekt]}
    out = spust(prikaz_hooku(projekt, "antigravity"), vstup, os.path.join(projekt, ".agents"), **volby)
    if out is None:   # mlčení, ne „allow“: to by přeskočilo schválení uživatelem
        return None
    assert out["decision"] == "deny"
    return out["reason"]


def codex(projekt, prikaz, cwd=None):
    cwd = cwd or projekt
    vstup = {"turn_id": "1", "cwd": cwd, "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": prikaz}}
    out = spust(prikaz_hooku(projekt, "codex"), vstup, cwd)
    if out is None:
        return None
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
    return out["hookSpecificOutput"]["permissionDecisionReason"]


@pytest.mark.parametrize("prikaz, zamitnout", [
    (ZKOUSKA, True),
    ('curl.exe -s "https://www.mza.cz/x?q=Plaňany"', True),
    ("python -I -X utf8 tools/slusne.py curl https://www.mza.cz/x", False),
    ("python -I -X utf8 tools/kniha.py init", False),
])
def test_prikaz(projekt, prikaz, zamitnout):
    for duvod in (antigravity(projekt, {"CommandLine": prikaz}), codex(projekt, prikaz)):
        assert bool(duvod) == zamitnout, duvod
        assert not zamitnout or ("Hlídač sítě" in duvod and "slusne.py" in duvod)


@pytest.mark.skipif(os.name != "nt", reason="PowerShell a cmd jen na Windows")
def test_windows(projekt):
    iwr = "Invoke-WebRequest https://www.mza.cz/x -OutFile x.jpg"
    assert antigravity(projekt, {"CommandLine": iwr}) and codex(projekt, iwr)
    assert antigravity(projekt, {"CommandLine": ZKOUSKA}, escapovat=True)


def test_antigravity_cteni_stranky(projekt):
    assert antigravity(projekt, {"Url": "https://www.mza.cz/actapublica"}, name="read_url_content")
    assert antigravity(projekt, {"Url": "https://cs.wikipedia.org/wiki/Kurent"}, name="read_url_content") is None


def test_antigravity_skript_ve_slozce_cwd(projekt):
    slozka = os.path.join(projekt, "pracovni")
    with open(os.path.join(slozka, "sit.py"), "w", encoding="utf-8") as f:
        f.write("import urllib.request\n")
    assert antigravity(projekt, {"CommandLine": "python sit.py", "Cwd": slozka})


def test_codex_spusteny_z_podslozky(projekt):
    assert codex(projekt, ZKOUSKA, cwd=os.path.join(projekt, "data"))


def test_codex_nespusti_hlidac_odjinud(tmp_path):
    """Stejnojmenný skript v podsložce ani nad projektem se pod schválenou konfigurací spustit nesmí."""
    p = tmp_path / "rodokmen"
    zaloz(p)
    prikaz = prikaz_hooku(p, "codex")
    for slozka in (tmp_path, p / "pracovni"):
        (slozka / "tools").mkdir()
        (slozka / "tools" / "hlidac_site.py").write_text(f"open(r'{tmp_path / 'spusteno'}', 'w')", encoding="utf-8")
    assert codex(str(p), ZKOUSKA, cwd=str(p / "pracovni"))
    (p / "tools" / "hlidac_site.py").unlink()
    assert spust(prikaz, {}, str(p / "pracovni")) is None
    assert not (tmp_path / "spusteno").exists()


def test_bez_hlidace_plati_jen_pro_claude_code(projekt):
    assert "hlidac_site.py" not in json.dumps(nacti(projekt, ".claude/settings.json"))
    assert prikaz_hooku(projekt, "antigravity") and prikaz_hooku(projekt, "codex")


def test_aktualizace_necha_cizi_hooky_a_hlidac_nezdvoji(tmp_path):
    cizi = {"matcher": "x", "hooks": [{"type": "command", "command": "echo x"}]}
    (tmp_path / ".agents").mkdir()
    (tmp_path / ".codex").mkdir()
    nas = {"PreToolUse": [cizi], "PostToolUse": [cizi]}   # vlastní akce v našem oddílu
    (tmp_path / ".agents" / "hooks.json").write_text(json.dumps({"muj": {"PreToolUse": [cizi]}, "hlidac-site": nas}), encoding="utf-8")
    (tmp_path / ".codex" / "hooks.json").write_text(json.dumps({"hooks": {"PreToolUse": [cizi]}}), encoding="utf-8")
    zaloz(tmp_path)
    zaloz(tmp_path)
    assert nacti(tmp_path, ".agents/hooks.json")["muj"] == {"PreToolUse": [cizi]}
    assert cizi in nacti(tmp_path, ".codex/hooks.json")["hooks"]["PreToolUse"]
    oddil = nacti(tmp_path, ".agents/hooks.json")["hlidac-site"]
    assert oddil["PostToolUse"] == [cizi] and oddil["PreToolUse"][0] == cizi and len(oddil["PreToolUse"]) == 2
    assert prikaz_hooku(tmp_path, "codex")   # právě jeden


def test_cizi_hook_ve_stejne_skupine_zustane(tmp_path):
    """Vlastní akce přidaná do skupiny s hlídačem přežije aktualizaci i vypnutí hlídače (Claude Code i Codex)."""
    muj = {"type": "command", "command": "echo muj"}
    zaloz(tmp_path, "--hlidac")
    for soubor in (".claude/settings.json", ".codex/hooks.json"):
        data = nacti(tmp_path, soubor)
        data["hooks"]["PreToolUse"][0]["hooks"].append(muj)
        (tmp_path / soubor).write_text(json.dumps(data), encoding="utf-8")
    zaloz(tmp_path)
    for soubor in (".claude/settings.json", ".codex/hooks.json"):
        akce = [x for h in nacti(tmp_path, soubor)["hooks"]["PreToolUse"] for x in h["hooks"]]
        assert akce.count(muj) == 1 and len(akce) == 2, soubor
    zaloz(tmp_path, "--bez-hlidace")
    assert [h["hooks"] for h in nacti(tmp_path, ".claude/settings.json")["hooks"]["PreToolUse"]] == [[muj]]


@pytest.mark.parametrize("obsah", ["{rozbité", "[]"])
def test_neplatny_json_se_neprepise(tmp_path, obsah):
    (tmp_path / ".agents").mkdir()
    (tmp_path / ".agents" / "hooks.json").write_text(obsah, encoding="utf-8")
    assert "není platný JSON" in zaloz(tmp_path)
    assert (tmp_path / ".agents" / "hooks.json").read_text(encoding="utf-8") == obsah
    assert prikaz_hooku(tmp_path, "codex")


@pytest.mark.parametrize("soubor, obsah", [
    (".codex/hooks.json", {"hooks": ["bad"]}), (".codex/hooks.json", {"hooks": {"PreToolUse": ["bad"]}}),
    (".agents/hooks.json", {"hlidac-site": [1]}), (".claude/settings.json", {"permissions": {"deny": "x"}}),
    (".claude/settings.json", {"hooks": {"PreToolUse": [{"hooks": {}}]}})])
def test_necekany_tvar_nastaveni_zustane(tmp_path, soubor, obsah):
    (tmp_path / soubor).parent.mkdir()
    (tmp_path / soubor).write_text(json.dumps(obsah), encoding="utf-8")
    assert "nečekaný tvar" in zaloz(tmp_path, "--hlidac")
    assert nacti(tmp_path, soubor) == obsah and (tmp_path / ".skill_verze").is_file()


def test_jen_nastroje_doplni_hlidac_starsimu_projektu(tmp_path):
    zaloz(tmp_path)
    for soubor in (".agents/hooks.json", ".codex/hooks.json", "AGENTS.md"):
        (tmp_path / soubor).unlink()
    zaloz(tmp_path, "--jen-nastroje")
    assert prikaz_hooku(tmp_path, "antigravity") and prikaz_hooku(tmp_path, "codex") and (tmp_path / "AGENTS.md").is_file()


@pytest.mark.skipif(os.name != "nt", reason="krátké cesty jsou jen na Windows")
def test_python_ve_slozce_s_mezerou_a_diakritikou(tmp_path, monkeypatch):
    exe = tmp_path / "Jana Nováková" / "python.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"")
    monkeypatch.setattr(novy_projekt.sys, "executable", str(exe))
    cesta = novy_projekt.python_bez_uvozovek()
    assert os.path.samefile(cesta.strip('"'), exe) and (" " not in cesta or cesta.startswith('"'))


def test_pravidla_projektu_maji_jeden_zdroj(projekt):
    with open(os.path.join(projekt, "AGENTS.md"), encoding="utf-8") as f:
        text = f.read()
    assert "`CLAUDE.md`" in text and ZKOUSKA in text
