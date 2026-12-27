#!/usr/bin/env python3
"""Okolí rodiny: kdo se vrací v záznamech jako kmotr nebo svědek a které domy stojí ve víc záznamech.

Použití (z kořene projektu): python3 -I tools/okoli.py kmotri [--vse]
                            python3 -I tools/okoli.py domy [<obec>] [--vse]
kmotri vypíše osoby ze dvou a více záznamů (Vracejí se) a osoby s příjmením rodiny (Příjmení rodiny).
domy vypíše domy s číslem popisným alespoň ve dvou zdrojích (záznam nebo osoba).
S <obec> u domy se vypíšou jen domy té obce, i když mají jediný zdroj.
Bez --vse se z každého seznamu ukáže prvních 15 položek.
Je to stopa, kde hledat, ne doklad.
"""
import os, sys, re, json, unicodedata
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import osoby_data  # noqa: E402 – čte osoby.py jen jako data
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
if any(a in ("-h", "--help") for a in sys.argv[1:]):
    print(__doc__.strip())
    sys.exit(0)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZACATEK = "Je to stopa, kde hledat, ne doklad."
ZKRATKY = {"čp", "roz", "č", "sv", "tzv"}
KONCOVKY = ("ovych", "ovou", "eho", "emu", "iho", "imu", "ovi", "ova", "ove", "em", "ou", "a", "y", "u", "e", "i")
KONCOVKY_OBCE = ("eho", "emu", "iho", "imu", "ich", "ach", "ech", "ych", "ami", "emi", "im", "ym", "em", "am", "um", "ou",
                 "a", "e", "i", "o", "u", "y")
TITULY = {"otec", "matka", "manžel", "manželka", "manželé", "syn", "dcera", "bratr", "sestra", "vdova", "vdovec",
          "pan", "paní", "kněz", "farář", "děd", "dědeček", "babička", "strýc", "teta", "rodiče"}
PREDLOZKY = {"z", "ze", "v", "ve", "na", "do", "u"}   # za nimi stojí obec, ne člověk
RE_SLOVO = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")
RE_CP = re.compile(r"č\.?\s?p\.\s*(\d+[a-zA-Z]?)", re.IGNORECASE)


def chyba(zprava):
    print("Chyba: " + zprava, file=sys.stderr)
    sys.exit(2)


def nacti_json(jmeno, vychozi):
    cesta = os.path.join(ROOT, "data", jmeno)
    if not os.path.exists(cesta):
        return vychozi
    try:
        with open(cesta, encoding="utf-8-sig") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return vychozi


ns = {}
_cesta_osoby = os.path.join(ROOT, "data", "osoby.py")
if os.path.exists(_cesta_osoby):
    ns = osoby_data.soubor(_cesta_osoby)
P = {k: v for k, v in ns.get("P", {}).items() if isinstance(k, int)}
SAME = ns.get("SAME", {})
zz = nacti_json("zaznamy.json", [])
ZAZNAMY = [r for r in zz if isinstance(r, dict)] if isinstance(zz, list) else []
pp = nacti_json("prepisy.json", {})
PREPISY = pp if isinstance(pp, dict) else {}
mm = nacti_json("mista.json", {})
MISTA = []   # (název, výraz pro skloňované tvary) z mapy míst
for _n, _m in (mm.items() if isinstance(mm, dict) else ()):
    try:
        MISTA.append((_n, re.compile(_m["re"])))
    except (KeyError, TypeError, re.error):
        pass


def bez_diakritiky(s):
    return "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch))


def ocisti_koncovku(s):
    for k in KONCOVKY:
        if s.endswith(k) and len(s) - len(k) >= 3:
            s = s[:-len(k)]
            break
    if s.endswith("ov"):
        s = s[:-2]
    return bez_pohybneho_e(s)


def bez_pohybneho_e(s):
    """Dušek – Dušková, Karel – Karlem, Hradec – Hradci."""
    return re.sub(r"([^aeiouy])e([klcs])$", r"\1\2", s)


def pismena(s):
    return re.sub(r"[^a-z]", "", bez_diakritiky(str(s)).lower())


def klic_prijmeni(s):
    return ocisti_koncovku(pismena(s))


def klic_jmena(s):
    # The same ending strip also covers inflected first names (Jan, Janem); the whole stem, Jaroslav is not Jaromír.
    return ocisti_koncovku(pismena(s))


def klic_osoby(prvni, prijmeni):
    """Josef Kolář a Josefa Kolářová jsou dva lidé: rozhodne tvar příjmení, u „Dvořákovi“ koncovka jména."""
    p = prijmeni.lower()
    zena = p.endswith(("ová", "ové", "ovou", "á", "é", "ou"))
    if p.endswith(("ovi", "ových", "ých")):
        zena = prvni.lower().endswith(("a", "e", "ie"))
    return (klic_jmena(prvni), klic_prijmeni(prijmeni), zena)


def pocet_slov(n, jedn, malo, mnoho):
    if n == 1:
        return f"{n} {jedn}"
    if 2 <= n <= 4:
        return f"{n} {malo}"
    return f"{n} {mnoho}"


def popis_zaznamu(r):
    d = str(r.get("datum") or "")
    n = str(r.get("nazev") or "")
    k = r.get("klic")
    k = "" if k is None else str(k)
    cast = " ".join(x for x in (d, n) if x)
    return f"{cast} ({k})" if cast else f"({k})"


def text_zaznamu(r):
    t = r.get("shrnuti") or ""
    if not isinstance(t, str):
        t = str(t)
    k = r.get("klic")
    p = PREPISY.get(k)
    if p is None and k is not None:
        p = PREPISY.get(str(k))
    cs = ""
    if isinstance(p, dict):
        cs = p.get("cs") or ""
        if not isinstance(cs, str):
            cs = str(cs)
    if t and cs:
        return t + "\n" + cs
    return t or cs


def fakta(k):
    f = P[k].get("f")
    if f is None:
        return []
    if isinstance(f, str):
        return [f]
    if isinstance(f, list):
        return [str(x) for x in f if x is not None]
    return []


# --- kmotri ---

def tecka_chrani(pred):
    if pred and pred[-1].isdigit():
        return True
    m = re.search(r"[^\W\d_]+$", pred)
    if not m:
        return False
    slovo = m.group(0)
    if slovo.lower() in ZKRATKY:
        return True
    return len(slovo) == 1 and slovo.isupper()


def rozdel_vety(text):
    vety = []
    buf = []
    for ch in text:
        if ch in "\r\n;":
            veta = "".join(buf).strip()
            if veta:
                vety.append(veta)
            buf = []
        elif ch == ".":
            pred = "".join(buf)
            if tecka_chrani(pred):
                buf.append(ch)
            else:
                veta = pred.strip()
                if veta:
                    vety.append(veta)
                buf = []
        else:
            buf.append(ch)
    veta = "".join(buf).strip()
    if veta:
        vety.append(veta)
    return vety


def role_slova(t):
    s = t.lower()
    if s.startswith("kmot"):
        return "kmotr"
    if s.startswith(("svědk", "svědc", "svědek")):
        return "svědek"
    return None


def muze_jmeno(t):
    if len(t) <= 1 or not t[0].isupper():
        return False
    return role_slova(t) is None and t.lower() not in ZKRATKY and t.lower() not in TITULY


def vytahni_jmena(veta):
    toky = [{"t": m.group(0), "s": m.start(), "e": m.end()} for m in RE_SLOVO.finditer(veta)]
    n = len(toky)
    kandidat = [muze_jmeno(x["t"]) for x in toky]

    def spoje(a, b):
        return b == a + 1 and toky[b]["s"] > toky[a]["e"] and veta[toky[a]["e"]:toky[b]["s"]].isspace()

    vysledky = []

    def pridej(pos, prvni, prijmeni):
        display = f"{prvni} {prijmeni}"
        vysledky.append((pos, prvni.split()[0], prijmeni, display))

    i = 0
    while i < n:
        if not kandidat[i]:
            i += 1
            continue
        if i and toky[i - 1]["t"].lower() in PREDLOZKY and spoje(i - 1, i):
            i += 1
            while i < n and kandidat[i] and spoje(i - 1, i):
                i += 1
            continue
        # Two first names joined by "a" or "i" with one shared surname.
        if (i + 3 < n and spoje(i, i + 1) and spoje(i + 1, i + 2) and spoje(i + 2, i + 3)
                and toky[i + 1]["t"].lower() in ("a", "i") and kandidat[i + 2] and kandidat[i + 3]
                and not (i + 4 < n and kandidat[i + 4] and spoje(i + 3, i + 4))):
            pr = toky[i + 3]["t"]
            vysledky.append((i, toky[i]["t"], pr, f"{toky[i]['t']} {pr}"))
            vysledky.append((i + 2, toky[i + 2]["t"], pr, f"{toky[i + 2]['t']} {pr}"))
            i += 4
            continue
        j = i + 1
        while j < n and kandidat[j] and spoje(j - 1, j):
            j += 1
        pos = i
        zbyva = j - i
        while zbyva >= 3:
            if zbyva == 4:
                break
            pridej(pos, f"{toky[pos]['t']} {toky[pos + 1]['t']}", toky[pos + 2]["t"])
            pos += 3
            zbyva -= 3
        while zbyva >= 2:
            pridej(pos, toky[pos]["t"], toky[pos + 1]["t"])
            pos += 2
            zbyva -= 2
        i = j
    return vysledky


def role_pro_jmeno(role_seznam, start):
    vybrany = None
    for idx, role in role_seznam:
        if idx < start:
            vybrany = role
        else:
            break
    return vybrany or role_seznam[0][1]


def role_uvadi_jmeno(veta, idx, jmena):
    """„kmotr Václav Hora“ ano; „Václav Hora, kmotr, a Anna Malá“ ne (za rolí je hned čárka)."""
    konec = list(RE_SLOVO.finditer(veta))[idx].end()
    return any(j[0] > idx for j in jmena) and not veta[konec:].lstrip().startswith(",")


def najdi_osoby():
    osoby = {}
    for r in ZAZNAMY:
        rid = str(r.get("klic"))
        text = text_zaznamu(r)
        for veta in rozdel_vety(text):
            role_seznam = []
            for idx, m in enumerate(RE_SLOVO.finditer(veta)):
                role = role_slova(m.group(0))
                if role:
                    role_seznam.append((idx, role))
            if not role_seznam:
                continue
            jmena = vytahni_jmena(veta)
            if role_uvadi_jmeno(veta, role_seznam[0][0], jmena):   # „syn Jana Nováka, kmotr Václav Hora“: otec není kmotr
                jmena = [j for j in jmena if j[0] > role_seznam[0][0]]
            for pos, prvni, prijmeni, display in jmena:
                role = role_pro_jmeno(role_seznam, pos)
                key = klic_osoby(prvni, prijmeni)
                z = osoby.get(key)
                if z is None:
                    z = {"jmeno": display, "role": role, "zaznamy": {}}
                    osoby[key] = z
                if rid not in z["zaznamy"]:
                    z["zaznamy"][rid] = r
    return osoby


def rodinne_prijmeni():
    jmena_v_P = set()
    prijmeni = set()
    for k, v in P.items():
        if not isinstance(v, dict):
            continue
        n = v.get("n") or ""
        if not isinstance(n, str):
            n = str(n)
        n = n.strip()
        if not n:
            continue
        bez = n.split("(")[0].strip()
        slova = RE_SLOVO.findall(bez)
        if not slova:
            continue
        if len(slova) >= 2:
            jmena_v_P.add(klic_osoby(slova[0], slova[-1]))
        if v.get("st") != "unk":
            prijmeni.add(klic_prijmeni(slova[-1]))
    return jmena_v_P, prijmeni


def vypsat_kmotri(vse):
    osoby = najdi_osoby()
    vraceji = [z for z in osoby.values() if len(z["zaznamy"]) >= 2]
    jmena_v_P, prijmeni = rodinne_prijmeni()
    rodina = []
    for key, z in osoby.items():
        if key[1] in prijmeni and key not in jmena_v_P:
            rodina.append(z)

    def klic_trideni(z):
        return (-len(z["zaznamy"]), bez_diakritiky(z["jmeno"]).lower(), z["jmeno"])

    vraceji.sort(key=klic_trideni)
    rodina.sort(key=klic_trideni)
    print(ZACATEK)
    if not vraceji and not rodina:
        print("Nic se nevrací.")
        return
    for nadpis, seznam in (("Vracejí se:", vraceji), ("Příjmení rodiny:", rodina)):
        print()
        print(nadpis)
        if not seznam:
            print("  nic")
            continue
        for z in seznam[:15] if not vse else seznam:
            pocet = pocet_slov(len(z["zaznamy"]), "záznam", "záznamy", "záznamů")
            print(f"  {z['jmeno']}, {z['role']}, {pocet}")
            for r in z["zaznamy"].values():
                print(f"    {popis_zaznamu(r)}")
        if not vse and len(seznam) > 15:
            print(f"… a dalších {len(seznam) - 15} (--vse)")


# --- domy ---

def klic_obce(slova):
    """Klíč po slovech, aby se Dolní Lhota nespojila s Dolní Cerekví; obec z mapy míst má klíčem svůj název."""
    fraze = " ".join(slova)
    for nazev, vyraz in MISTA:
        if len(nazev.split()) == len(slova) and vyraz.match(fraze):
            slova = nazev.split()
            break
    klic = []
    for s in slova:
        p = pismena(s)
        for k in KONCOVKY_OBCE:   # jen pádová koncovka: Hradec není Hradiště, Holice nejsou Holičky
            if p.endswith(k) and len(p) - len(k) >= 2:
                p = p[:-len(k)]
                break
        klic.append(bez_pohybneho_e(p))
    return tuple(klic)


def jmeno_obce(tvary):
    """Název z mapy míst, jinak nejčastější tvar z textů."""
    klic = klic_obce(next(iter(tvary)).split())
    for nazev, _ in MISTA:
        if klic_obce(nazev.split()) == klic:
            return nazev
    return max(tvary.items(), key=lambda kv: kv[1])[0]


def obec_pred(text, pozice):
    prefix = text[:pozice]
    toky = list(RE_SLOVO.finditer(prefix))
    vybrane = []
    konec = pozice
    for m in reversed(toky):
        if len(vybrane) >= 3:
            break
        mezera = prefix[m.end():konec]
        if not mezera or not mezera.isspace():
            break
        t = m.group(0)
        if len(t) <= 1 or not t[0].isupper():
            break
        if t.lower() in ZKRATKY or t.lower() in PREDLOZKY or role_slova(t):
            break
        vybrane.append(t)
        konec = m.start()
    vybrane.reverse()
    return vybrane


def zminena_obec(text):
    """Obec zmíněná v textu jako poslední: „od 1869 v Ostřetíně, čp. 16“, nebo název z mapy míst."""
    nalezy = []
    for m in re.finditer(r"\b(?:[VvZz]e?|[Dd]o|[Nn]a)\s+", text):
        slova = []
        for s in re.finditer(r"([^\W\d_]+)(\s*)", text[m.end():]):
            if s.start() != sum(len(x) for x in slova) or not s.group(1)[0].isupper() or len(slova) == 3:
                break
            slova.append(s.group(0))
            if not s.group(2):
                break
        if slova:
            nalezy.append((m.end(), "".join(slova).split()))
    for nazev, vyraz in MISTA:
        for m in vyraz.finditer(text):
            if m.group(0)[:1].isupper():
                nalezy.append((m.start(), nazev.split()))
    return max(nalezy, key=lambda x: x[0])[1] if nalezy else None


def klic_cisla(cislo):
    m = re.match(r"(\d+)(.*)", cislo)
    if not m:
        return (0, cislo.lower())
    return (int(m.group(1)), m.group(2).lower())


def posbirej_domy():
    domy = {}

    def pridej(obec_slova, cislo, zdroj_id, zdroj_text, odvozena):
        vk = klic_obce(obec_slova)
        hk = (vk, cislo.lower())
        d = domy.get(hk)
        if d is None:
            d = {"obce": {}, "cisla": {}, "zdroje": {}}
            domy[hk] = d
        fraze = " ".join(obec_slova)
        d["obce"][fraze] = d["obce"].get(fraze, 0) + 1
        d["cisla"][cislo] = d["cisla"].get(cislo, 0) + 1
        z = d["zdroje"].get(zdroj_id)
        if z is None:
            d["zdroje"][zdroj_id] = {"text": zdroj_text, "odvozena": odvozena}
        elif z["odvozena"] and not odvozena:
            z["text"] = zdroj_text
            z["odvozena"] = False

    def zpracuj(text, zdroj_id, zdroj_text):
        posledni, konec = None, 0
        for m in RE_CP.finditer(text):
            slova = obec_pred(text, m.start())
            posledni = zminena_obec(text[konec:m.start()]) or posledni
            konec = m.end()
            if slova:
                posledni = slova
                odvozena = False
            else:
                if posledni is None:
                    continue
                slova = posledni
                odvozena = True
            pridej(slova, m.group(1), zdroj_id, zdroj_text, odvozena)

    for r in ZAZNAMY:
        rid = ("r", str(r.get("klic")))
        zpracuj(text_zaznamu(r), rid, popis_zaznamu(r))
    for k in sorted(P):
        v = P[k]
        if not isinstance(v, dict):
            continue
        jmeno = v.get("n") or ""
        if not isinstance(jmeno, str):
            jmeno = str(jmeno)
        for fakt in fakta(k):
            popis = f"{k} {jmeno}: {fakt}" if jmeno else f"{k}: {fakt}"
            zpracuj(fakt, ("p", k), popis)

    vysledky = []
    for hk, d in domy.items():
        obec = jmeno_obce(d["obce"])
        cislo = max(d["cisla"].items(), key=lambda kv: kv[1])[0]
        vysledky.append({"klic": hk, "obec": obec, "cislo": cislo, "zdroje": d["zdroje"]})
    vysledky.sort(key=lambda x: (-len(x["zdroje"]), x["klic"][0], klic_cisla(x["cislo"]), x["obec"]))
    return vysledky


def vypsat_domy(obec_arg, vse):
    vysledky = posbirej_domy()
    if obec_arg is not None:
        arg_key = klic_obce(obec_arg.split())
        vysledky = [x for x in vysledky if x["klic"][0] == arg_key]
    else:
        vysledky = [x for x in vysledky if len(x["zdroje"]) >= 2]
    print(ZACATEK)
    if not vysledky:
        print("Nic se nevrací.")
        return
    vybrane = vysledky[:15] if not vse else vysledky
    for h in vybrane:
        pocet = pocet_slov(len(h["zdroje"]), "zdroj", "zdroje", "zdrojů")
        print(f"{h['obec']} čp. {h['cislo']} ({pocet})")
        for z in h["zdroje"].values():
            radek = f"  {z['text']}"
            if z["odvozena"]:
                radek += " (obec odvozená)"
            print(radek)
    if not vse and len(vysledky) > 15:
        print(f"… a dalších {len(vysledky) - 15} (--vse)")


def main():
    args = sys.argv[1:]
    if not args:
        chyba("chybí příkaz (kmotri nebo domy)")
    cmd = args[0]
    if cmd not in ("kmotri", "domy"):
        chyba(f"neznámý příkaz „{cmd}“. Použití: kmotri [--vse] nebo domy [<obec>] [--vse]")
    vse = False
    obec = None
    for a in args[1:]:
        if a == "--vse":
            vse = True
        elif a.startswith("-"):
            chyba(f"neznámý přepínač „{a}“")
        elif cmd == "kmotri":
            chyba(f"nečekaný argument „{a}“ pro kmotri")
        elif obec is None:
            obec = a
        else:
            chyba("domy bere nejvýš jednu obec")
    if obec is not None:
        slova = obec.split()
        if not (1 <= len(slova) <= 3) or any(not RE_SLOVO.fullmatch(w) for w in slova):
            chyba("obec musí být 1 až 3 slova z písmen")
    if cmd == "kmotri":
        vypsat_kmotri(vse)
    else:
        vypsat_domy(obec, vse)


if __name__ == "__main__":
    main()
