"""Čte data/osoby.py jako data: soubor smí jen skládat hodnoty, nikdy nic spustit.

osoby.py je zapsaný v Pythonu a vkládá se do něj i text od rodiny a z cizích stromů. Kdyby se s ním dovnitř dostal kód,
nástroje by ho dřív spustily. Tady se každý řádek nejdřív porovná se seznamem povolených tvarů a jiný soubor se odmítne
s číslem řádku. Povolené: přiřazení (P = {…}, P[8] = dict(…), SIDE += […]), texty, čísla, seznamy, slovníky, dict(…)
a úpravy hotových seznamů a slovníků (.append, .extend, .insert, .update, .setdefault, del P[8]).

  import osoby_data; ns = osoby_data.nacti(text)   nebo   osoby_data.soubor(cesta)
"""
import ast

UPRAVY = {"append", "extend", "insert", "update", "setdefault"}
HODNOTY = (ast.Constant, ast.List, ast.Tuple, ast.Dict, ast.Set, ast.Subscript, ast.Starred, ast.keyword,
           ast.Load, ast.Store, ast.Del, ast.Add, ast.BitOr, ast.USub, ast.UAdd)


class NeniData(ValueError):
    pass


def _odmitni(uzel, jmeno):
    raise NeniData(f"{jmeno}, řádek {getattr(uzel, 'lineno', '?')}: tohle nejsou data, ale kód, a nespustí se. "
                   "Povolené jsou jen texty, čísla, seznamy, slovníky a dict(…). Nevíš, kde se řádek vzal? Ukáže to git diff.")


def _hodnota(uzel, jmeno):
    if isinstance(uzel, ast.Call):
        if not (isinstance(uzel.func, ast.Name) and uzel.func.id == "dict"):
            _odmitni(uzel, jmeno)
        deti = [*uzel.args, *uzel.keywords]
    elif isinstance(uzel, ast.Name):
        if uzel.id.startswith("__"):
            _odmitni(uzel, jmeno)
        return
    elif isinstance(uzel, (ast.BinOp, ast.UnaryOp, *HODNOTY)):
        deti = list(ast.iter_child_nodes(uzel))
    else:
        _odmitni(uzel, jmeno)
    for d in deti:
        # znaménka a kontext (ast.Add, ast.Load…) nemají řádek: ohlásí se výraz, ve kterém stojí
        if not hasattr(d, "lineno") and not isinstance(d, HODNOTY):
            _odmitni(uzel, jmeno)
        _hodnota(d, jmeno)


def _cil(uzel, jmeno):
    if isinstance(uzel, ast.Name) and uzel.id == "dict" or not isinstance(uzel, (ast.Name, ast.Subscript)):
        _odmitni(uzel, jmeno)
    _hodnota(uzel, jmeno)


def _prikaz(uzel, jmeno):
    if isinstance(uzel, ast.Assign):
        for t in uzel.targets:
            _cil(t, jmeno)
        _hodnota(uzel.value, jmeno)
    elif isinstance(uzel, ast.AugAssign) and isinstance(uzel.op, (ast.Add, ast.BitOr)):
        _cil(uzel.target, jmeno)
        _hodnota(uzel.value, jmeno)
    elif isinstance(uzel, ast.Delete):
        for t in uzel.targets:
            _cil(t, jmeno)
    elif isinstance(uzel, ast.Expr) and isinstance(uzel.value, ast.Constant):
        pass   # úvodní popis souboru
    elif isinstance(uzel, ast.Expr) and isinstance(uzel.value, ast.Call) and isinstance(uzel.value.func, ast.Attribute) \
            and uzel.value.func.attr in UPRAVY:
        _cil(uzel.value.func.value, jmeno)
        for d in [*uzel.value.args, *uzel.value.keywords]:
            _hodnota(d, jmeno)
    else:
        _odmitni(uzel, jmeno)


def nacti(zdroj, jmeno="data/osoby.py"):
    """Proměnné ze zdrojového textu (str nebo bytes). Vyhodí NeniData, když v něm je cokoli jiného než data."""
    strom = ast.parse(zdroj.lstrip("\ufeff") if isinstance(zdroj, str) else zdroj, jmeno)
    for uzel in strom.body:
        _prikaz(uzel, jmeno)
    ns = {"__builtins__": {"dict": dict}}
    exec(compile(strom, jmeno, "exec"), ns)
    del ns["__builtins__"]
    return ns


def soubor(cesta):
    with open(cesta, encoding="utf-8-sig") as f:
        return nacti(f.read())
