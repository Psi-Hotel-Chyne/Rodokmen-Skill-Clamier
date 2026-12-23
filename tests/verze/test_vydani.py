"""Číslo verze je všude stejné a text vydání jde z CHANGELOG.md vytáhnout; odkazy v dokumentaci na GitHubu někam vedou."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]


def cti(cesta):
    return (ROOT / cesta).read_text(encoding="utf-8")


def test_verze_je_vsude_stejna():
    verze = cti("skills/rodokmen/VERZE").strip()
    assert json.loads(cti(".claude-plugin/plugin.json"))["version"] == verze
    assert f"**Aktuální verze: {verze} (" in cti("README.md")
    assert f"**Current version: {verze} (" in cti("docs/en/README.md")
    prvni = re.search(r"^## (\S+) – \d+\. \d+\. \d{4}\n(.*?)(?=^## |\Z)", cti("CHANGELOG.md"), re.M | re.S)
    assert prvni[1] == verze and prvni[2].strip()


def _kotvy(text):
    """Kotvy nadpisů, jak je dělá GitHub."""
    text = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    return {re.sub(r"[^\w\- ]", "", n.lower()).strip().replace(" ", "-") for n in re.findall(r"^#+ (.+)$", text, re.M)}


def test_odkazy_v_dokumentaci_vedou_na_soubor_i_nadpis():
    chyby = []
    for soubor in [*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md")]:
        text = soubor.read_text(encoding="utf-8")
        for cil in re.findall(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"", text):
            cil = cil[0] or cil[1]
            if re.match(r"[a-z]+:", cil):
                continue
            cesta, _, kotva = cil.partition("#")
            kam = (soubor.parent / cesta).resolve() if cesta else soubor
            if not kam.exists():
                chyby.append(f"{soubor.name}: {cil}")
            elif kotva and kotva not in _kotvy(kam.read_text(encoding="utf-8")):
                chyby.append(f"{soubor.name}: {cil} (nadpis)")
    assert not chyby, chyby
