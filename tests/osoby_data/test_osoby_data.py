"""data/osoby.py se čte jen jako data: co projde, co se odmítne a že se nic nespustí.
Spuštění: python -I -X utf8 -m pytest tests/osoby_data/test_osoby_data.py -q"""
import glob, importlib.util, os, re, shutil, subprocess, sys

import pytest

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen")
TOOLS = os.path.join(SKILL, "tools")
_spec = importlib.util.spec_from_file_location("osoby_data", os.path.join(TOOLS, "osoby_data.py"))
od = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(od)


@pytest.mark.parametrize("sada", ["data", "ukazka"])
def test_sample_projects_read_the_same_as_before(sada):
    src = open(os.path.join(SKILL, "template", sada, "osoby.py"), encoding="utf-8-sig").read()
    drive = {}
    exec(src, drive)
    del drive["__builtins__"]
    assert od.nacti(src) == drive


def test_everyday_edits_are_allowed():
    ns = od.nacti('''"""popis"""
P = {1: dict(n="A" " B", f=["* 1890"], r=[])}
P[2] = dict(P[1], n="otec")
P[1]["f"].append("kovář"); P[1].update(st="doc"); P.update({3: {**P[2], "n": "matka"}})
P[4] = {}; P[4].setdefault("r", []); P[5] = {}; del P[5]
SIDE = []; SIDE += [dict(k=-1), dict(k=+3)]; SIDE.extend([dict(k=2)])
ISSUES = [("Otázka", "Otevřené: " + "x")]
''')
    assert ns["P"][1]["f"] == ["* 1890", "kovář"] and ns["P"][3]["n"] == "matka" and len(ns["SIDE"]) == 3
    assert ns["P"][4] == {"r": []} and 5 not in ns["P"]


@pytest.mark.parametrize("radek", [
    "import os",
    "__import__('os').system('x')",
    "P = open('x').read()",
    "P = {1: dict(n=__import__('os').getcwd())}",
    "P = {1: dict(n=f'{open(1)}')}",
    "P = [x for x in (1, 2)]",
    "P = ().__class__.__base__.__subclasses__()",
    "P = {}\nP.get(1)",
    "P = {}\nP.update.__self__.clear()",
    "dict = eval",
    "P = {}\nP.append(eval)('x')",
    "P = lambda: 1",
    "def f(): pass",
    "for x in (): pass",
    "P = __builtins__",
    "P = {}\nP[print(1)] = 1",
    "P = (y := 1)",
    "P: print('x') = 1",
    "if True:\n    P = 1",
    "P = 'a' * 9",
    "x = 1; x.real = 2",
    "@print\nclass A: pass",
])
def test_code_is_refused_with_the_line_number(radek):
    with pytest.raises(od.NeniData, match=r"řádek \d+"):
        od.nacti(radek)


def test_a_pasted_snippet_does_not_run_in_the_tools(tmp_path):
    p = tmp_path / "projekt"
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "novy_projekt.py"), str(p), "--ukazka"], capture_output=True)
    assert r.returncode == 0
    stopa = tmp_path / "spusteno"
    with open(p / "data" / "osoby.py", "a", encoding="utf-8") as f:
        f.write(f"\nP[8]['note'] = 'babička' + str(open({str(stopa)!r}, 'w'))\n")
    for nastroj in ("kontrola.py", "mezery.py", "export_web.py"):
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(p / "tools" / nastroj)], capture_output=True, text=True, encoding="utf-8", cwd=p)
        assert r.returncode != 0 and "nejsou data" in r.stdout + r.stderr, nastroj
        assert not stopa.exists(), nastroj


def test_no_tool_runs_the_file_on_its_own():
    for f in glob.glob(os.path.join(TOOLS, "*.py")):
        if os.path.basename(f) in ("osoby_data.py", "slusne.py"):   # slusne.py spouští skript, který mu někdo zadá
            continue
        assert not re.search(r"\bexec\(", open(f, encoding="utf-8").read()), os.path.basename(f)
