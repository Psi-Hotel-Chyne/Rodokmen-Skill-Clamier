"""Každý test repozitáře je v některé části úlohy nastroje na GitHubu a prázdný výběr není úspěch."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_kazdy_test_je_v_nektere_casti():
    text = (ROOT / ".github/workflows/test.yml").read_text(encoding="utf-8")
    casti = " ".join(re.findall(r"^ +cast: (.+)$", text, re.M)).split()
    testy = [f.relative_to(ROOT).as_posix() for f in ROOT.glob("tests/*/test_*.py")]
    assert casti and testy
    assert [f for f in testy if not any(c in f for c in casti)] == []


def test_prazdny_vyber_neni_uspech():
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "tests/run_all.py", "tests/takovy-neni"], cwd=ROOT, capture_output=True)
    assert r.returncode == 1
