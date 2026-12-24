"""Skill slibuje Python 3.9 (SKILL.md, reference/instalace.md), testy běží na novějším: hlídá zápis, který 3.9 nepřečte."""
import ast
import io
import sys
import tokenize
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[2] / "skills" / "rodokmen"


def novy_zapis(text):
    """Řádek, který Python 3.9 nepřečte: syntaxe z 3.10+ nebo f-string se stejnými uvozovkami uvnitř (až 3.12)."""
    try:
        ast.parse(text, feature_version=(3, 9))
    except SyntaxError as e:
        return e.lineno
    otevrene = []
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        jmeno = tokenize.tok_name[t.type]
        if jmeno in ("STRING", "FSTRING_START"):
            uvozovky = t.string.lstrip("rRbBuUfF")
            uvozovky = uvozovky[:3] if uvozovky[:3] in ('"""', "'''") else uvozovky[0]
            if uvozovky in otevrene:
                return t.start[0]
            if jmeno == "FSTRING_START":
                otevrene.append(uvozovky)
        elif jmeno == "FSTRING_END":
            otevrene.pop()
    return None


@pytest.mark.skipif(sys.version_info < (3, 12), reason="starší Python takový soubor sám nespustí")
def test_nastroje_precte_python_39():
    assert novy_zapis("""x = f'{"a" + 'b'}'\n""") == 1 and novy_zapis("""x = f'{"a"}' + 'b'\n""") is None
    soubory = [p for p in SKILL.rglob("*.py") if "node_modules" not in p.parts]
    assert len(soubory) > 40
    assert not [f"{p.relative_to(SKILL)}:{r}" for p in soubory if (r := novy_zapis(p.read_text(encoding="utf-8")))]
