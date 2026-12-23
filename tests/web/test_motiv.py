"""Světlý a tmavý vzhled webu: obě sady barev v tokens.css mají stejné vlastnosti, text je v obou čitelný (4,5 : 1)
a nikde jinde než v tokens.css není barva napevno. Z kořene repozitáře: python -I -m pytest -q tests/web/test_motiv.py"""
import glob, os, re

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "template", "web", "src")
CSS = open(os.path.join(SRC, "styles", "tokens.css"), encoding="utf-8").read()


def barvy(blok):
    blok = re.sub(r"/\*.*?\*/", "", blok, flags=re.S)
    return {k: v.strip() for k, v in re.findall(r"(--[\w-]+):\s*([^;]+);", blok) if re.search(r"#|rgb\(", v)}


SVETLY = barvy(CSS[CSS.index(":root {"):CSS.index("html[data-theme='dark'] {")])
TMAVY = barvy(CSS[CSS.index("html[data-theme='dark'] {"):CSS.index("@media")])


def jas(h):
    k = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    k = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in k]
    return .2126 * k[0] + .7152 * k[1] + .0722 * k[2]


def kontrast(a, b):
    a, b = sorted((jas(a), jas(b)), reverse=True)
    return (a + .05) / (b + .05)


def test_stejne_vlastnosti_a_citelny_text():
    assert len(SVETLY) > 50 and set(SVETLY) == set(TMAVY)
    pary = [(t, p) for t in ("--ink", "--ink-2", "--ink-3", "--accent", "--evidence-text") for p in ("--paper", "--surface", "--sunk")]
    pary += [("--on-accent", "--accent"), ("--on-accent", "--accent-hover")]
    pary += [p for n in range(9) for p in ((f"--line-{n}-on", f"--line-{n}"), ("--ink", f"--line-{n}-tint"))]
    malo = [(vzhled, t, p, round(kontrast(s[t], s[p]), 2)) for vzhled, s in (("světlý", SVETLY), ("tmavý", TMAVY))
            for t, p in pary if kontrast(s[t], s[p]) < 4.5]
    assert malo == []


def test_barvy_jen_v_tokens_css():
    # masky (bílá = vidět, černá = nevidět) a stíny nejsou barvy vzhledu; barva okna prohlížeče je --paper obou vzhledů
    vyjimky = {"map-core.ts": {"#fff"}, "scan-viewer.ts": {"#fff", "#000"}, "strom.css": {"#000"},
               "Base.astro": {SVETLY["--paper"], TMAVY["--paper"]}}
    navic = []
    for f in glob.glob(os.path.join(SRC, "**", "*.*"), recursive=True):
        jm = os.path.basename(f)
        if not jm.endswith((".css", ".astro", ".ts")) or jm == "tokens.css" or jm.endswith(".test.ts"):
            continue
        for b in re.findall(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b|rgba?\((?!0 0 0 /)[^)]*\)", re.sub(r"/\*.*?\*/", "", open(f, encoding="utf-8").read(), flags=re.S)):
            if b not in vyjimky.get(jm, ()) and "href" not in b:
                navic.append((jm, b))
    assert navic == []
