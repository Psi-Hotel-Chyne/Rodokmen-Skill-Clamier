#!/usr/bin/env python3
"""Brzda proti zablokování archivem: společný limit dotazů pro všechny procesy na jednom počítači.

Archivy blokují IP adresu po sérii rychlých dotazů (MZA, ZA Opava…). Nástroje v tools/ si brzdu načítají samy
(`import slusne`). Vlastní skripty, curl a shellové skripty spouštěj přes obal:

  python3 -I tools/slusne.py pracovni/muj_skript.py [argumenty]   -> Python skript (urllib, requests…)
  python3 -I tools/slusne.py - <<'EOF' … EOF                       -> kód v Pythonu ze vstupu (heredoc), i -c "kód"
  python3 -I tools/slusne.py curl [argumenty curl]                 -> curl se stejným limitem a jménem nástroje
  python3 -I tools/slusne.py bash pracovni/skript.sh [argumenty]   -> shellový skript; curl uvnitř jde přes brzdu
  python3 -I tools/slusne.py stav                                  -> limity a zastavené weby
  python3 -I tools/slusne.py odblokuj [web]                        -> zrušit stopku (jen když víš, proč nastala)
  python3 -I tools/slusne.py zastav <web|adresa> [důvod] [--den]   -> zapsat stopku ručně (archiv odmítl prohlížeč:
                                                                      403/429/503) – zastaví i skripty a nástroje;
                                                                      --den = do dalšího dne

Pravidla (pro každý web zvlášť, společně pro všechny procesy i projekty na počítači – mají jednu IP adresu):
  - dotazy (stránky, hledání, API) nejvýš 1 za 2 s (Porta fontium a Slovakiana 1 za 10 s i snímky, Geneteka 1 za 120 s),
    obrázky a dlaždice nejvýš 10 za s;
    omezuje se frekvence, ne souběh (vlákna stahování dlaždic nevadí),
  - po odpovědi 429/503/403 (i na obrázek), po stránce „zablokováno“ nebo po 3 nepovedených spojeních za sebou
    se web zastaví pro všechny procesy a nástroj hned skončí (kód 3). Nic se neopakuje, nic se neobchází.
    Stopka trvá 30 minut, po druhém odmítnutí během 24 h do dalšího dne (aspoň 8 hodin). Když archiv v hlavičce
    Retry-After žádá delší pauzu, platí ta jeho.
  - všem archivům se dotazy představují stejně (UA níže: rodokmen a odkaz na projekt), i když si skript nebo curl
    nastaví jméno jiné.
  - curl, python a bash spuštěné z Pythonu (subprocess) jdou taky přes brzdu.
  - MZA Brno (mza.cz) skripty nepovoluje: skriptem jen hledání knih (…/actapublica/matrika/hledani…,
    1 dotaz za 4 s), detail knihy a snímky jen v prohlížeči. Jiná adresa MZA nástroj hned ukončí (kód 3).
    Doména actapublica.eu MZA nepatří – skripty na ni taky ne.
  - SOA Třeboň (digi.ceskearchivy.cz) nástroj od 2. 11. 2026 odmítá: skripty nic, jen prohlížeč.
  - SOA Praha (soapraha.cz, eBadatelna) nástroj od 2. 11. 2026 zakazuje (robots.txt): skripty nic, jen prohlížeč.
  - ZA Opava (archives.cz) od 11/2026 skripty nepouští (robots.txt, obrázky 403/404): skripty nic, jen prohlížeč.
  - AHMP (nový katalog), SOA Litoměřice a Národní archiv mají v robots.txt zákaz pro všechny nástroje: jen prohlížeč.
  - Matricula zakazuje nástrojům snímky a Claudovi celý web: čte ji člověk sám.
localhost, vlastní web (Netlify, Cloudflare), GitHub a npm se nebrzdí. V prohlížeči (Playwright, Claude in Chrome) brzda neplatí –
tam aspoň 10 s mezi stránkami, žádné souběžné dotazy ani smyčky přes celé svazky (SKILL.md, Šetrně k archivům).
Stav je v ~/.cache/rodokmen_slusne/ (Windows %LOCALAPPDATA%\\rodokmen_slusne), jen malé soubory JSON.
"""
import contextlib, datetime, email.utils, functools, http.client, io, json, math, os, posixpath, random, re, shutil, socket, subprocess, sys
import tempfile, threading, time
from urllib.parse import unquote, urlsplit

DOTAZ, OBRAZEK = 2.0, 0.1            # výchozí rozestup v sekundách
LIMITY = {                           # konec názvu webu: (dotaz, obrázek)
    "kramerius.cbvk.cz": (10.0, 10.0),   # krajské Krameriusy (JVK, SVK Plzeň): po ~15 dotazech za 20 min 403 na hodinu
    "kramerius.svkpk.cz": (10.0, 10.0),
    "archives.cz": (4.0, 0.3),       # ZA Opava (digi.archives.cz, images.archives.cz) – blokuje na 30 min, obrázky po ~6 snímcích 403
    "nominatim.openstreetmap.org": (1.1, 1.1),   # pravidla Nominatimu: nejvýš 1 dotaz za s
    "mza.cz": (4.0, 4.0),            # MZA Brno – skriptem jen hledání knih (ZAKAZ níže), blokuje i za rychlé dotazy na katalog
    "aron.vychodoceskearchivy.cz": (2.0, 2.0),   # ARON: celý sken (2–4 MB) jedním požadavkem; dlaždice imgx.… dál 0,1 s
    "portafontium.eu": (10.0, 10.0), # SOA Plzeň – robots.txt „Crawl-delay: 10“ (snímek IIIF je jeden požadavek)
    "slovakiana.sk": (10.0, 10.0),   # Slovakiana (SNA) – robots.txt „Crawl-delay: 10“, platí i pro API wcm.… a snímky content.…
    "geneteka.genealodzy.pl": (120.0, 120.0),   # robots.txt „Crawl-delay: 120“
}
ZAKAZ = {                            # konec názvu webu: (cesty povolené skriptům, hláška pro ostatní)
    suffix: (re.compile(r"/actapublica/matrika/hledani(?:/|$)"),
             "MZA od 2. 11. 2026 nepovoluje stahování skriptem. Skriptem jen hledání knih "
             "(https://www.mza.cz/actapublica/matrika/hledani?typ=obec&search_by_obec=<obec>&page=<n>); detail knihy "
             "a snímky jen v prohlížeči Acta Publica – přiblížit zápis a uložit snímek obrazovky (reference/portaly.md, "
             "MZA Brno). Neobcházej to (jiná adresa, nástroj, hlavičky).")
    for suffix in ("mza.cz",)
}
ZAKAZ["actapublica.eu"] = (         # cizí doména s obsahem MZA (MZA 3. 11. 2026: „není v naší správě“)
    re.compile(r"(?!)"),
    "actapublica.eu není web MZA (doménu MZA nespravuje) – nepoužívej ji. Matriky MZA jsou na "
    "https://www.mza.cz/actapublica (skriptem jen hledání knih, snímky v prohlížeči; reference/portaly.md, MZA Brno).")
ZAKAZ["digi.ceskearchivy.cz"] = (   # SOA Třeboň: od 2. 11. 2026 vrací nástroji (User-Agent „rodokmen“) 403
    re.compile(r"(?!)"),             # skriptům nic
    "SOA Třeboň od 2. 11. 2026 nástroj rodokmen odmítá (HTTP 403) – trebon.py ani vlastní skripty nepoužívej. "
    "Matriky čti v prohlížeči digi.ceskearchivy.cz: přiblížit zápis a uložit snímek obrazovky (reference/portaly.md, "
    "SOA Třeboň). Neobcházej to (jiný User-Agent, nástroj, hlavičky).")
ZAKAZ["soapraha.cz"] = (            # SOA Praha (eBadatelna): od 2. 11. 2026 robots.txt „User-agent: rodokmen / Disallow: /“, 403
    re.compile(r"(?!)"),             # skriptům nic
    "SOA Praha (eBadatelna) od 2. 11. 2026 nástroj rodokmen zakazuje (robots.txt, HTTP 403) – ebadatelna.py ani vlastní "
    "skripty nepoužívej. Matriky čti v prohlížeči eBadatelny: výřez zápisu ze snímku, který prohlížeč načetl, a snímek "
    "obrazovky (reference/portaly.md, SOA Praha). Neobcházej to (jiný User-Agent, nástroj, hlavičky).")
ZAKAZ["archives.cz"] = (            # ZA Opava: robots.txt „Disallow: /“, od 11/2026 obrázky skriptům 403/404, jen prohlížeč
    re.compile(r"(?!)"),             # skriptům nic
    "ZA Opava (digi.archives.cz, images.archives.cz) od listopadu 2026 nástroje nepouští (robots.txt, obrázky "
    "HTTP 403/404) – vlastní skripty nepoužívej. Čti v Claude in Chrome: snímek obrazovky "
    "přiblíženého zápisu, celý snímek z mezipaměti prohlížeče (cache.py z-chromu) – reference/portaly.md, ZA Opava. "
    "Neobcházej to (jiný User-Agent, nástroj, hlavičky).")
for _h in ("digi.ahmp.cz", "digi-images.ahmp.cz"):   # AHMP – nový Archivní katalog: robots.txt „Disallow: /“, ochrana proti robotům
    ZAKAZ[_h] = (
        re.compile(r"(?!)"),
        "Nový Archivní katalog AHMP (digi.ahmp.cz) nástroje nepouští (robots.txt, ochrana proti robotům, zákaz "
        "automatizace na úvodní stránce). Čti v Claude in Chrome: snímek obrazovky přiblíženého zápisu, celý snímek "
        "z mezipaměti prohlížeče (cache.py z-chromu) – reference/portaly.md, AHMP. Neobcházej to (jiný User-Agent, "
        "nástroj, hlavičky).")
for _h in ("digi.soalitomerice.cz", "images.soalitomerice.cz"):   # robots.txt „Disallow: /“ na obou (12/2026)
    ZAKAZ[_h] = (
        re.compile(r"(?!)"),
        "SOA Litoměřice nástroje nepouští (robots.txt) – vlastní skripty nepoužívej. Se souhlasem uživatele čti "
        "v prohlížeči: snímek obrazovky přiblíženého zápisu – reference/portaly.md, SOA Litoměřice. Neobcházej to (jiný User-Agent, nástroj, "
        "hlavičky).")
for _h in ("digi.nacr.cz", "vademecum.nacr.cz"):   # Národní archiv: robots.txt „Disallow: /“ (12/2026)
    ZAKAZ[_h] = (
        re.compile(r"(?!)"),
        "Národní archiv (digi.nacr.cz, vademecum.nacr.cz) nástroje nepouští (robots.txt) – vlastní skripty nepoužívej. "
        "Se souhlasem uživatele hledej a čti v prohlížeči – reference/portaly.md, Národní archiv. Neobcházej to (jiný User-Agent, "
        "nástroj, hlavičky).")
ZAKAZ["content.slovakiana.sk"] = (  # snímky sčítacích hárků: robots.txt „Disallow: /“ (12/2026)
    re.compile(r"(?!)"),
    "Slovakiana snímky hárků skriptům zakazuje (robots.txt). Se souhlasem uživatele čti v prohlížeči na slovakiana.sk/scitacie-harky: "
    "přiblížit a uložit snímek obrazovky (reference/slovensko.md, Sčítání a soupisy). Neobcházej to (jiná adresa, nástroj, hlavičky).")
ZAKAZ["virtualnycintorin.sk"] = (   # robots.txt „Disallow: /zosnuli/, /hrob/, /obec/“, po pár dotazech blokuje (12/2026)
    re.compile(r"(?!)"),
    "virtualnycintorin.sk karty hrobů robotům zakazuje (robots.txt). Ať hledá uživatel ve svém prohlížeči; ty použij "
    "cintoriny.py a pohrebiska.py (reference/slovensko.md, Hroby). Neobcházej to (jiný nástroj, hlavičky).")
ZAKAZ["matricula-online.eu"] = (    # robots.txt: snímky (?pg=) nikomu, „User-agent: ClaudeBot / Disallow: /“ (12/2026)
    re.compile(r"(?!)"),
    "Matricula zakazuje nástrojům snímky a Claudovi celý web (robots.txt) – skripty ani Claude in Chrome nepoužívej. "
    "Knihu otevře uživatel sám: dej mu odkaz, číslo snímku a co hledat, zápis ti pošle jako fotku nebo snímek obrazovky "
    "(reference/portaly.md, Matricula).")
VOLNE = ("localhost", "127.0.0.1", "::1", "0.0.0.0", "netlify.app", "netlify.com", "workers.dev", "cloudflare.com", "github.com",
         "githubusercontent.com", "npmjs.org", "pypi.org", "pythonhosted.org")
# Jedno jméno pro všechny archivy. „rodokmen“ v něm musí zůstat (archivy podle něj nástroj zakazují nebo povolují),
# tvar „Mozilla/5.0 (compatible; …)“ taky: bez něj Porta fontium vrací 403.
UA = "Mozilla/5.0 (compatible; rodokmen; +https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier)"
# Overpass (OpenStreetMap) naopak jméno s „Mozilla“ odmítá (406) a chce prosté jméno programu.
UA_PROSTE = "rodokmen (+https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier)"
PROSTE = ("overpass-api.de", "overpass.kumi.systems")
STOPKA = 30 * 60                     # po 1. odmítnutí; po dalším během OKNO je pro ten den konec (_konec_stopky)
OKNO = 24 * 3600
NOC = 8 * 3600
REZERVA = 30                         # delší čekání než tolik sekund se nerezervuje dopředu
CEKANI = 10 * 60                     # nejdelší čekání jednoho dotazu, když volné místo pokaždé zabere jiný proces
ZAMEK_S = 30                         # jak dlouho zkoušet zámek stavu, který drží jiný proces
BAN_TEXT = {"archives.cz": re.compile(rb"zablokov[a\xc3\xa1]n|byl[a ]+zablokov|blocked", re.I)}
OBRAZEK_RE = re.compile(r"\.(jpe?g|png|gif|webp|tiff?|jp2|bmp)(\?|$)|_files/|/tilegroup|/ximage/|zoomify|iipsrv|"
                        r"isrv8\.cgi|/iiif/|/tile|/image/|/thumb|//img\.|/referencedfiles/", re.I)   # ARON: celý sken
OBRAZEK_DOTAZ = re.compile(r"iipsrv|isrv8\.cgi|[?&]zoomify=", re.I)   # obrazová rozhraní, která mají cestu až za otazníkem
STAV = os.environ.get("SLUSNE_STAV") or os.path.join(
    os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".cache"), "rodokmen_slusne")
KOD = 3
_slozka_ = []
_slozka_zamek = threading.Lock()


def _slozka():
    """Složka stavu. Když do ní nejde psát (sandbox Claude Code), zkusí dočasnou složku systému; když ani to,
    platí brzda jen uvnitř tohoto procesu (None)."""
    with _slozka_zamek:   # první dotaz z víc vláken najednou: zkouška jen jednou (na Windows by si soubory překážely)
        return _slozka_bez_zamku()


def _slozka_bez_zamku():
    if not _slozka_:
        for d in dict.fromkeys([STAV, os.path.join(tempfile.gettempdir(), "rodokmen_slusne")]):
            try:
                os.makedirs(d, exist_ok=True)
                t = os.path.join(d, f".zkouska_{os.getpid()}_{threading.get_ident()}")
                open(t, "w").close()
                os.remove(t)
                _slozka_.append(d)
                break
            except OSError:
                continue
        else:
            _slozka_.append(None)
            print(f"slusne: do {STAV} ani do dočasné složky nejde zapisovat – brzda platí jen pro tento proces, "
                  "ne pro ostatní. Spouštěj proto stahování po jednom.", file=sys.stderr)
    return _slozka_[0]


class Zastaveno(SystemExit):
    """Web je zastavený. Dědí ze SystemExit: smyčky `except Exception` / `except OSError` ji nespolknou."""


def _skupina(host):
    host = (host or "").lower().strip("[]").rstrip(".")
    if not host or any(host == v or host.endswith("." + v) for v in VOLNE):
        return None, None
    for suffix, lim in LIMITY.items():
        if host == suffix or host.endswith("." + suffix):
            return suffix, lim
    return host, (DOTAZ, OBRAZEK)


def je_obrazek(url):
    """Rozhoduje cesta: „/search?q=foto.jpg“ je hledání, ne obrázek, a má pauzu stránky."""
    cesta, otaznik, dotaz = (url or "").partition("#")[0].partition("?")   # část za # na server neodchází
    return bool(OBRAZEK_RE.search(cesta) or OBRAZEK_DOTAZ.search(otaznik + dotaz))


class _Zamek:
    """Zámek souboru, společný všem procesům (flock, na Windows msvcrt). Zkouší se po setinách sekundy: čekání uvnitř
    msvcrt trvá celé sekundy a zpožděné dotazy by pak odešly naráz. Když zámek nejde získat, dotaz neodejde."""
    _vlakna = threading.Lock()

    def __init__(self, path):
        self.path = path

    def _nejde(self, duvod):
        print(f"slusne: zámek stavu {self.path} nejde získat ({duvod}). Bez něj brzda nehlídá pauzy ani stopky, "
              "proto na web nic neposílám.", file=sys.stderr)
        raise Zastaveno(KOD)

    def __enter__(self):
        if not self._vlakna.acquire(timeout=2 * ZAMEK_S):
            self._nejde("drží ho jiné vlákno")
        self.f = None
        try:
            if not self.path.startswith("pamet:"):
                self.f = open(self.path, "a+b")
                self._zamkni()
        except BaseException:
            if self.f:
                self.f.close()
            self._vlakna.release()
            raise
        return self

    def _zamkni(self):
        if os.name == "nt":
            import msvcrt
        else:
            import fcntl
        konec = time.monotonic() + ZAMEK_S
        while True:
            try:
                if os.name == "nt":
                    self.f.seek(0)
                    msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    fcntl.flock(self.f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                return
            except OSError as e:
                if not isinstance(e, (PermissionError, BlockingIOError)):   # jen tyto dvě znamenají „drží ho někdo jiný“
                    self._nejde(e)
                if time.monotonic() > konec:
                    self._nejde(f"už {ZAMEK_S} s ho drží jiný proces")
            time.sleep(random.uniform(0.005, 0.02))

    def __exit__(self, *exc):
        try:
            if self.f and os.name == "nt":
                import msvcrt
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
            if self.f:
                self.f.close()
        finally:
            self._vlakna.release()


def _cesta(skupina):
    d = _slozka()
    return os.path.join(d, re.sub(r"[^a-z0-9.-]", "_", skupina) + ".json") if d else "pamet:" + skupina


_pamet = {}


class StavPoskozen(Exception):
    """Soubor stavu existuje, ale nejde přečíst: může v něm být stopka, takže prázdným stavem se nahradit nesmí."""


def _cislo(x):
    try:
        return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
    except OverflowError:   # celé číslo o stovkách číslic
        return False


@functools.lru_cache(maxsize=None)   # během jednoho procesu se nezmění
def _start_systemu():
    """Značka tohoto spuštění počítače, kterou změna hodin nemění; "" = nejde zjistit."""
    try:
        if os.name == "nt":   # tahle větev registru vzniká při každém startu znovu, čas jejího zápisu pak zůstává
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION") as k:
                return str(winreg.QueryInfoKey(k)[2])
        if sys.platform == "darwin":
            return _bez_prepisu(subprocess.run, ["/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"],
                                capture_output=True, text=True, timeout=5).stdout.strip()
        with open("/proc/sys/kernel/random/boot_id", encoding="ascii") as f:
            start = f.read().strip()
        prostor = "/proc/self/ns/time"   # kontejner může mít vlastní počátek času
        return start + (os.readlink(prostor) if os.path.lexists(prostor) else "")
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""


def _hodiny():
    """(spuštění počítače, sekundy od něj, čas). Sekundy musí běžet i ve spánku; kde to nejde zaručit, je spuštění ""
    a platí jen čas."""
    ted = time.time()
    try:
        if os.name == "nt":
            return _start_systemu(), time.monotonic(), ted
        zdroj = getattr(time, "CLOCK_MONOTONIC" if sys.platform == "darwin" else "CLOCK_BOOTTIME", None)
        return ("", 0, ted) if zdroj is None else (_start_systemu(), time.clock_gettime(zdroj), ted)
    except OSError:
        return "", 0, ted


def _srovnej_hodiny(st):
    """Posunuly se od zápisu stopky hodiny počítače? Přepočte stopku a odmítnutí na dnešní hodiny, aby stopka trvala stejně
    dlouho. Po restartu to poznat nejde, pak platí čas ze souboru. Záznam patří ke stopce, se kterou vznikl: když ji
    přepsala starší verze brzdy nebo nedává smysl, nepoužije se."""
    z, stop = st.get("hodiny"), st.get("stop", 0)
    if not (isinstance(z, list) and len(z) == 4 and z[0] and all(map(_cislo, z[1:])) and z[3] == stop
            and 0 <= stop - z[2] <= 400 * 86400):   # nejdelší pauza je rok (_pauza_archivu)
        return st
    start, bezi, ted = _hodiny()
    posun = (ted - z[2]) - (bezi - z[1])
    if start == z[0] and bezi >= z[1] and abs(posun) > 60:   # menší rozdíl je běžné dorovnávání hodin
        st.update(stop=stop + posun, odmitnuti=[t + posun for t in st.get("odmitnuti", [])],
                  hodiny=[start, bezi, ted, stop + posun])
    return st


def _nacti(path):
    """Stav z disku; chybějící soubor = {}, nečitelný nebo s nesmyslnými hodnotami = StavPoskozen."""
    if path.startswith("pamet:"):
        return _srovnej_hodiny(dict(_pamet.get(path, {})))
    for pokus in range(40):
        try:
            with open(path, encoding="utf-8") as f:
                st = json.load(f)
            break
        except FileNotFoundError:
            return {}
        except PermissionError as e:   # Windows: jiný proces soubor právě vyměňuje
            if pokus == 39:
                raise StavPoskozen(e) from e
            time.sleep(0.025)
        except (OSError, ValueError) as e:
            raise StavPoskozen(e) from e
    if not isinstance(st, dict):
        raise StavPoskozen("není to objekt JSON")
    for k in ("stop", "dalsi_dotaz", "dalsi_obrazek", "odeslano", "stazeno", "z_mezipameti", "stazeno_mb", "usetreno_mb"):
        if k in st and not _cislo(st[k]):
            raise StavPoskozen(f"{k} není číslo")
    for k in ("odmitnuti", "casy"):
        if k in st and not (isinstance(st[k], list) and all(map(_cislo, st[k]))):
            raise StavPoskozen(f"{k} není seznam časů")
    return _srovnej_hodiny(st)


def _znacka_stopky(path):
    """Konec stopky podle času souboru <stav>.stop, 0 = žádná. Použije se jen tam, kde samotný stav nejde přečíst."""
    try:
        do = os.stat(path + ".stop").st_mtime
    except OSError:
        return 0
    return do if do > time.time() else 0


def _hlaska_poskozeni(skupina, path, e):
    do = _znacka_stopky(path)
    return (f"slusne: stav webu {skupina} nejde přečíst ({path}: {e}), dotazy na něj proto stojí.\n"
            + (f"Podle značky má stopku do {_cas(do)}. Potom" if do else "Značka žádnou stopku neukazuje:")
            + f" spusť python3 -I tools/slusne.py odblokuj {skupina} (poškozený soubor odloží a začne nový).")


def _uloz(path, data, jiste=False):
    """jiste=True: vynutit zápis na disk (stopka má přežít i výpadek proudu)."""
    if path.startswith("pamet:"):
        _pamet[path] = dict(data)
        return
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f)
        if jiste:
            f.flush()
            os.fsync(f.fileno())
    for pokus in range(40):   # atomicky – souběžné procesy nikdy nenačtou rozepsaný soubor
        try:
            os.replace(tmp, path)
            return
        except PermissionError:   # Windows: soubor má právě otevřený jiný proces (slusne.py stav, antivir)
            if pokus == 39:
                raise
            time.sleep(0.025)


def _cas(t):
    lt = time.localtime(t)
    return time.strftime("%H:%M", lt) if lt[:3] == time.localtime()[:3] else f"{lt.tm_mday}. {lt.tm_mon}. {lt.tm_hour}:{lt.tm_min:02d}"


def _hlaska(skupina, st):
    do, n = _cas(st["stop"]), st.get("poradi", 1)
    return (f"slusne: {skupina} je zastavený do {do} ({st.get('duvod', '')}"
            f"{f', {n}. odmítnutí za 24 h' if n > 1 else ''}). Archiv dává najevo, že ho zatěžujeme.\n"
            f"Nezkoušej to znovu dřív a nic neobcházej (jiný nástroj, prohlížeč, jiný postup). Do té doby dělej jinou práci.\n"
            f"Uživateli řekni, co se stalo. Stav: python3 -I tools/slusne.py stav")


_ohlaseno = set()


def _ohlas(skupina, st, hlaska=None):
    if skupina not in _ohlaseno:   # z vláken stahování jen jednou
        _ohlaseno.add(skupina)
        print(hlaska or _hlaska(skupina, st), file=sys.stderr)


def _stav_webu(skupina, path, zapsat=True):
    """Stav webu. Zastavený web nebo nečitelný stav -> hláška a Zastaveno. Zapisovat smí jen volání pod zámkem."""
    try:
        st = _nacti(path)
    except StavPoskozen as e:
        _ohlas(skupina, {}, _hlaska_poskozeni(skupina, path, e))
        raise Zastaveno(KOD) from None
    ted, vznik = time.time(), max(st.get("odmitnuti") or [0])
    # Hodiny se vrátily o víc než den: stopka nemá trvat měsíce. O méně ne – hodiny mohly jít špatně jen chvíli a zkrácená
    # stopka by po jejich srovnání zmizela.
    if st.get("stop", 0) > ted and vznik - ted > OKNO:
        st.update(stop=st["stop"] - (vznik - ted), odmitnuti=[t - (vznik - ted) for t in st["odmitnuti"]])
        if zapsat:
            _uloz(path, st, jiste=True)
    if st.get("stop", 0) > ted:
        _ohlas(skupina, st)
        raise Zastaveno(KOD)
    return st


def _over_stopku(skupina):
    """Po čekání: nezapsal mezitím stopku jiný proces nebo vlákno? Bez zámku (stav se vyměňuje celý najednou): čekáním na něj
    by se dotazy zpozdily a pak odešly naráz."""
    _stav_webu(skupina, _cesta(skupina), zapsat=False)


def _pred_odeslanim(host, obrazek, zapsat=True):
    """Poslední krok před odesláním, až je spojení navázané: platí stopka a od minulého dotazu uplynula pauza. Volné místo
    z pockej() je na začátek spojování; když se spojení protáhne, odešly by jinak dva dotazy těsně za sebou.
    zapsat=False (curl): odchází hned ve své chvíli z pockej(), stačí počkat na opožděný dotaz někoho jiného."""
    skupina, lim = _skupina(host)
    if not skupina:
        return
    path = _cesta(skupina)
    if obrazek and lim[0] != lim[1]:   # dlaždice jdou po desetinách sekundy, u nich stačí místo ve frontě
        return _over_stopku(skupina)
    while True:
        with _Zamek(path + ".lock") if zapsat else contextlib.nullcontext():
            st = _stav_webu(skupina, path, zapsat)
            ted, minule = time.time(), st.get("odeslano", 0)
            zbyva = minule + lim[0] - ted if minule <= ted else 0   # minule v budoucnu = hodiny se vrátily
            if zbyva <= 0:
                if zapsat:
                    st["odeslano"] = ted
                    _uloz(path, st)
                return
        time.sleep(zbyva)


def jmeno(host):
    """Jméno, kterým se nástroj webu představí."""
    return UA_PROSTE if (host or "").lower().rstrip(".") in PROSTE else UA


_CELA_ADRESA = re.compile(r"(?i)[a-z][a-z0-9+.-]*://")   # „/hledej?u=http://…“ celá adresa není


def zakaz(host, url):
    """Web, který skripty nepovoluje (ZAKAZ): jiná než povolená cesta -> hláška a Zastaveno (bez stopky)."""
    host = (host or "").lower().strip("[]").rstrip(".")
    for suffix, (povoleno, hlaska) in ZAKAZ.items():
        if host == suffix or host.endswith("." + suffix):
            cesta = urlsplit(url).path if _CELA_ADRESA.match(url) else re.split(r"[?#]", url, maxsplit=1)[0]
            if not povoleno.match(posixpath.normpath(unquote(cesta) or "/")):   # i „hledani/../detail/1“ je detail
                print(f"slusne: {hlaska}", file=sys.stderr)
                raise Zastaveno(KOD)


def _volno(st, ted, obrazek, lim):
    """(klíč fronty, čas nejbližšího volného místa). Stejná pauza „i snímky“ = jedna fronta."""
    klic = "dalsi_obrazek" if obrazek and lim[0] != lim[1] else "dalsi_dotaz"
    cas = st.get(klic, 0)
    if lim[0] == lim[1]:   # starší verze měla pro obrázky vlastní frontu i tady: převzít ji
        cas = max(cas, st.get("dalsi_obrazek", 0))
    pauza = lim[1 if obrazek else 0]
    if cas > ted + REZERVA + max(lim):   # tak daleko rezervace nesahá: hodiny se vrátily
        cas = ted + pauza
    return klic, max(ted, cas)


def pockej(url_nebo_host, obrazek=None):
    """Před dotazem: počká na volný slot (rezervace pod zámkem, čeká se bez zámku). Zastavený web -> Zastaveno."""
    host = urlsplit(url_nebo_host).hostname if "://" in url_nebo_host else url_nebo_host
    if "://" in url_nebo_host:
        zakaz(host, url_nebo_host)
    skupina, lim = _skupina(host)
    if not skupina:
        return
    if obrazek is None:
        obrazek = je_obrazek(url_nebo_host)
    path, cekano = _cesta(skupina), 0
    while True:
        with _Zamek(path + ".lock"):
            st = _stav_webu(skupina, path)
            ted = time.time()
            klic, slot = _volno(st, ted, obrazek, lim)
            pauza = lim[1 if obrazek else 0]
            dlouho = slot - ted > REZERVA   # Geneteka: bez rezervace, příkaz ukončený časovým limitem by jinak další dotaz odsunul
            if lim[0] == lim[1]:
                st.pop("dalsi_obrazek", None)
            st[klic] = slot if dlouho else slot + pauza
            st.pop("stop", None)
            _uloz(path, st)
        if not dlouho:
            break
        if cekano + slot - ted > CEKANI:
            print(f"slusne: na {skupina} čeká víc procesů a za {cekano / 60:.0f} min se na tento dotaz nedostalo. Nic jsem "
                  "neposlal; zkus to, až ostatní skončí.", file=sys.stderr)
            raise Zastaveno(KOD)
        print(f"slusne: {skupina} chce delší pauzu mezi dotazy, čekám {slot - ted:.0f} s", file=sys.stderr, flush=True)
        time.sleep(slot - ted)
        cekano += slot - ted
    if slot > ted:
        time.sleep(slot - ted)
        _over_stopku(skupina)   # archiv mezitím mohl odmítnout jiný proces nebo vlákno


def _konec_stopky(ted, poradi):
    """Po 1. odmítnutí za 24 h půl hodiny, po dalším je pro ten den konec: do půlnoci, nejméně 8 hodin."""
    if poradi < 2:
        return ted + STOPKA
    zitra = datetime.date.fromtimestamp(ted) + datetime.timedelta(days=1)
    return max(ted + NOC, time.mktime(zitra.timetuple()))


def _pauza_archivu(hodnota):
    """Hlavička Retry-After (sekundy nebo datum) -> počet sekund; chybí nebo nesmysl -> 0."""
    h = (hodnota or "").strip()
    try:
        s = int(h) if h.isdigit() else email.utils.parsedate_to_datetime(h).timestamp() - time.time()
    except (ValueError, TypeError, OverflowError, OSError):
        return 0
    return min(max(s, 0), 365 * 86400)


def zastav(host, duvod, pauza=0, den=False):
    """Zapíše stopku a skončí. pauza = sekundy, o které archiv sám požádal (Retry-After); platí delší z obou.
    den = skončit rovnou do dalšího dne."""
    skupina, _ = _skupina(host)
    if not skupina:
        return
    path = _cesta(skupina)
    with _Zamek(path + ".lock"):
        try:
            st = _nacti(path)
        except StavPoskozen:   # co v souboru bylo, neví nikdo: platí aspoň konec stopky podle značky
            st = {"stop": _znacka_stopky(path)}
        start, bezi, ted = _hodiny()
        nove = st.get("stop", 0) <= ted   # už zastavený web = odpověď na souběžný dotaz, ne nové odmítnutí
        if nove:
            odm = [t for t in st.get("odmitnuti", []) if t > ted - OKNO] + [ted]
            st.update(stop=_konec_stopky(ted, 2 if den else len(odm)), duvod=duvod,
                      kdy=time.strftime("%Y-%m-%d %H:%M"), odmitnuti=odm, poradi=len(odm))
        delsi = st["stop"] < ted + pauza
        if delsi:
            st.update(stop=ted + pauza, duvod=f"{duvod}, tak dlouhou pauzu žádá archiv")
        if den and st["stop"] < _konec_stopky(ted, 2):   # stopka už běží, jen kratší
            delsi = True
            st.update(stop=_konec_stopky(ted, 2), duvod=duvod)
        if nove or delsi:
            st["hodiny"] = [start, bezi, ted, st["stop"]]
            _uloz(path, st, jiste=True)
            if not path.startswith("pamet:"):
                open(path + ".stop", "w").close()
                os.utime(path + ".stop", (st["stop"], st["stop"]))
    _ohlas(skupina, st)
    raise Zastaveno(KOD)


def _spojeni_selhalo(host, e):
    """Počítadlo je v souboru: každý `slusne.py curl` je nový proces a v paměti by začínal vždy od nuly."""
    skupina, _ = _skupina(host)
    if not skupina:
        return
    path = _cesta(skupina)
    with _Zamek(path + ".lock"):
        ted = time.time()
        try:
            casy = _nacti(path + ".selhani").get("casy", [])
        except StavPoskozen:   # jen počítadlo: začít znovu
            casy = []
        casy = [t for t in casy if t > ted - STOPKA] + [ted]
        _uloz(path + ".selhani", {"casy": casy})
    if len(casy) >= 3:
        _zapomen_selhani(path)
        zastav(host, f"3 nepovedená spojení za sebou ({type(e).__name__}) – archiv neodpovídá nebo nás zablokoval")


def _zapomen_selhani(path):
    _pamet.pop(path + ".selhani", None)
    if os.path.exists(path + ".selhani"):
        try:
            os.remove(path + ".selhani")
        except OSError:   # právě ho drží jiný proces; smaže ho další odpověď
            pass


# Kramerius: 403 u stránek, OCR a obrázků neveřejného díla (autorský zákon, licence) není blokace – dílo jen není
# volně dostupné; zastavit kvůli němu celý web na hodiny by zastavilo i veřejná díla.
KRAMERIUS = re.compile(r"kramerius|(^|\.)(ndk|digitalniknihovna|ceskadigitalniknihovna)\.cz$", re.I)   # CDK: api.ceskadigitalniknihovna.cz
KRAMERIUS_DILO = re.compile(r"/(item|uuid)[/:].*/(ocr|streams|full|image|thumb|preview|foxml)|/iiif/|/ocr\b|/img\b", re.I)


def kontroluj_odpoved(host, status, telo=None, cesta=None, retry_after=None):
    skupina, _ = _skupina(host)
    if not skupina:
        return
    if status:   # curl hlásí nepovedené spojení jako kód 0
        _zapomen_selhani(_cesta(skupina))
    if status == 403 and cesta and KRAMERIUS.search(host or "") and KRAMERIUS_DILO.search(cesta):
        print(f"slusne: HTTP 403 u {host} – dílo není veřejně dostupné (licence), nejde o blokaci; web nezastavuji. "
              "Neveřejná díla jdou číst jen v badatelně knihovny.", file=sys.stderr)
        return
    if status in (403, 429, 503):
        zastav(host, f"HTTP {status}", _pauza_archivu(retry_after))
    vzor = BAN_TEXT.get(skupina)
    if vzor and telo and vzor.search(telo):
        zastav(host, "stránka hlásí zablokování")


# --- brzda pro http.client: pokryje urllib, requests i vlastní skripty bez úprav --------------------------------
def _host(conn):
    """Web, na který dotaz opravdu jde: cíl tunelu, u HTTP přes proxy host z celé adresy, jinak protějšek spojení."""
    return getattr(conn, "_slusne_host", None) or getattr(conn, "_tunnel_host", None) or conn.host


def _host_z_adresy(conn, url):
    """Host z celé adresy („GET http://web/…“ se posílá přes proxy); None = adresa je jen cesta."""
    if not _CELA_ADRESA.match(url):
        return None
    try:
        host = urlsplit(url).hostname
    except ValueError:
        host = None
    if not host:
        sys.exit(f"slusne: z adresy {url!r} nejde poznat web, dotaz neposílám.")
    primo = getattr(conn, "_tunnel_host", None) or conn.host
    return primo if not _skupina(host)[0] else host   # volný web v adrese nesmí schovat archiv, se kterým se mluví


try:   # sdílená mezipaměť obrázků (tools/cache.py); bez ní brzda funguje dál, jen bez úspory
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cache as _mezipamet
except Exception:   # noqa: BLE001 – starší projekt bez cache.py
    _mezipamet = None
finally:
    sys.path.pop(0)


def _plna_url(conn, url):
    if _CELA_ADRESA.match(url):
        return url
    https = isinstance(conn, getattr(http.client, "HTTPSConnection", ()))
    port = getattr(conn, "_tunnel_port", None) or conn.port
    vychozi = 443 if https else 80
    return f"{'https' if https else 'http'}://{_host(conn)}{'' if not port or port == vychozi else f':{port}'}{url}"


def zapocti(host, velikost, z_disku=True):
    """Statistika pro slusne.py stav: obrázek vzatý z mezipaměti místo z archivu (z_disku=True), nebo stažený
    z archivu a uložený do mezipaměti (z_disku=False). Volá ji i ebadatelna.py a cache.py (snímky z prohlížeče)."""
    skupina, _ = _skupina(host)
    if not skupina:
        return
    pocet, mb = ("z_mezipameti", "usetreno_mb") if z_disku else ("stazeno", "stazeno_mb")
    path = _cesta(skupina)
    try:
        with _Zamek(path + ".lock"):
            st = _nacti(path)
            st[pocet] = st.get(pocet, 0) + 1
            st[mb] = round(st.get(mb, 0) + velikost / 1024 ** 2, 2)
            st.setdefault("pocitano_od", time.strftime("%Y-%m-%d"))
            _uloz(path, st)
    except (OSError, StavPoskozen):
        pass


_zapocti = zapocti


class _Soubor:   # „socket“ pro odpověď z mezipaměti
    def __init__(self, data):
        self.data = data

    def makefile(self, *a, **k):
        return io.BytesIO(self.data)


def _odpoved_z_disku(path):
    data = open(path, "rb").read()
    typ = {".jpg": "image/jpeg", ".png": "image/png", ".gif": "image/gif", ".tif": "image/tiff",
           ".webp": "image/webp"}.get(os.path.splitext(path)[1], "application/octet-stream")
    hlava = (f"HTTP/1.1 200 OK\r\nContent-Type: {typ}\r\nContent-Length: {len(data)}\r\n"
             "X-Rodokmen: mezipamet\r\n\r\n").encode()
    r = http.client.HTTPResponse(_Soubor(hlava + data), method="GET")
    r.begin()
    return r, len(data)


def _zapni():
    C = http.client.HTTPConnection
    if getattr(C, "_slusne", False):
        return
    put, get, connect = C.putrequest, C.getresponse, C.connect
    putheader, endheaders, send = C.putheader, C.endheaders, C.send
    PRIMO = (C, getattr(http.client, "HTTPSConnection", C))   # odpověď z disku jen pro urllib (ne urllib3 a spol.)

    def putrequest(self, method, url, *a, **k):
        self._slusne_host = _host_z_adresy(self, url)
        self._slusne_obr = je_obrazek(url)
        self._slusne_cesta = url
        self._slusne_jmeno = bool(_skupina(_host(self))[0])
        self._slusne_disk = self._slusne_ulozit = None
        zakaz(_host(self), url)
        zakaz(self.host, url)   # celá adresa jiného webu poslaná přímo archivu
        if _mezipamet and method == "GET" and self._slusne_obr and _skupina(_host(self))[0]:
            plna = _plna_url(self, url)
            ulozeny = _mezipamet.najdi_url(plna) if type(self) in PRIMO else None
            if ulozeny:   # z mezipaměti: na archiv nejde nic, ani čekání brzdy
                self._slusne_disk = ulozeny
                return None
            self._slusne_ulozit = plna
        pockej(_host(self), self._slusne_obr)
        return put(self, method, url, *a, **k)

    def putheader_(self, jmeno, *a):
        text = jmeno.decode("latin-1") if isinstance(jmeno, bytes) else str(jmeno)
        if getattr(self, "_slusne_disk", None) or (getattr(self, "_slusne_jmeno", False) and text.lower() == "user-agent"):
            return None   # archivu se představí až endheaders_, vždy stejně
        return putheader(self, jmeno, *a)

    def endheaders_(self, *a, **k):
        if getattr(self, "_slusne_disk", None):
            return None
        if getattr(self, "_slusne_jmeno", False):
            putheader(self, "User-Agent", jmeno(_host(self)))
            self._slusne_ceka = True
        return endheaders(self, *a, **k)

    def send_(self, data, *a, **k):
        if getattr(self, "_slusne_disk", None):
            return None
        if getattr(self, "_slusne_ceka", False):   # začátek dotazu: nejdřív spojení, pak teprve stopka a pauza
            self._slusne_ceka = False              # dotaz na proxy (CONNECT) uvnitř connect() už projde
            if self.sock is None and self.auto_open:
                self.connect()
            try:
                _pred_odeslanim(_host(self), self._slusne_obr)
            except Zastaveno:
                self.close()
                raise
        return send(self, data, *a, **k)

    def connect_(self):
        if getattr(self, "_slusne_disk", None):
            return None
        try:
            return connect(self)
        except (ConnectionRefusedError, ConnectionResetError, TimeoutError, socket.timeout) as e:
            _spojeni_selhalo(_host(self), e)
            raise

    def getresponse(self):
        ulozeny = getattr(self, "_slusne_disk", None)
        if ulozeny:
            self._slusne_disk = None
            r, velikost = _odpoved_z_disku(ulozeny)
            _zapocti(_host(self), velikost)
            return r
        try:
            r = get(self)
        except (TimeoutError, socket.timeout) as e:   # spojení vzniklo, ale odpověď nepřišla (archiv „visí“)
            _spojeni_selhalo(_host(self), e)
            raise
        host, telo = _host(self), None
        skupina, _ = _skupina(host)
        if skupina in BAN_TEXT and r.status == 200 and "html" in (r.getheader("Content-Type") or ""):
            telo = r.read()             # přečíst a vrátit zpět, aby volající dostal celé tělo
            r.fp, r.length, r.chunked, r.will_close = io.BytesIO(telo), len(telo), False, True
        kontroluj_odpoved(host, r.status, telo, getattr(self, "_slusne_cesta", None), r.getheader("Retry-After"))
        plna = getattr(self, "_slusne_ulozit", None)
        if plna and r.status == 200 and not r.getheader("Content-Encoding"):
            delka = r.getheader("Content-Length")
            data = r.read()             # obrázek uložit a vrátit volajícímu celý
            r.fp, r.length, r.chunked, r.will_close = io.BytesIO(data), len(data), False, True
            delka = int(delka) if delka and delka.strip().isdigit() else None
            if _mezipamet.uloz_url(plna, data, delka):   # jen úplný obrázek (délka, značka konce)
                zapocti(host, len(data), z_disku=False)
        return r

    C.putrequest, C.getresponse, C.connect, C._slusne = putrequest, getresponse, connect_, True
    C.putheader, C.endheaders, C.send = putheader_, endheaders_, send_


# --- brzda pro podprocesy: curl, python a bash spuštěné z Pythonu (úpravu http.client nedědí) ---------------------
_primo = threading.local()   # volání skutečného curl a bash z této brzdy se nepřepisuje


_SHELL_SIT = re.compile(r"(?:^|[\s;&|(\"'/\\])(?:curl|wget)(?:\.exe)?\s", re.I)


# jediný příkaz „python … slusne.py …“; za středníkem, rourou nebo v $(…) už může stát cokoli mimo brzdu
_OBAL = re.compile(r"""\s*(?:"[^"]*python[\w.]*"|[^\s"']*python[\w.]*|py(?:\.exe)?)(?:\s+-\S+(?:\s+utf8)?)*"""
                   r"""\s+(?:"[^"]*slusne\.py"|'[^']*slusne\.py'|[^\s"']*slusne\.py)(?=\s|$)""", re.I)


_CD = re.compile(r"""\s*cd\s+(?:/d\s+)?(?:"[^"]*"|'[^']*'|[^\s"';&|<>()]+)\s*&&""", re.I)   # „cd projekt && python3 tools/slusne.py …“


def _jen_obal(text):
    text = _CD.sub("", text, count=1) if _CD.match(text) else text
    if not _OBAL.match(text):
        return False
    bez_uvozovek = re.sub(r'"[^"]*"' if os.name == "nt" else r""""[^"]*"|'[^']*'""", "x", text)   # cmd nezná apostrofy
    bez_uvozovek = re.sub(r"\d?>{1,2}\s*(?:&\d|[^\s;&|<>()]+)", "", bez_uvozovek)   # výstup do souboru nic nespouští
    return not re.search(r"[;&|\n<>]", bez_uvozovek) and not re.search(r"`|\$\(", text)


def _hlidej_shell(prikaz):
    """os.system a shell=True: curl a wget v textu příkazu by šly mimo brzdu."""
    text = (subprocess.list2cmdline(map(str, prikaz)) if isinstance(prikaz, (list, tuple))
            else os.fsdecode(prikaz) if isinstance(prikaz, bytes) else str(prikaz))
    if _SHELL_SIT.search(text) and not _jen_obal(text):
        sys.exit("slusne: curl a wget v příkazu pro shell brzda neuhlídá. Zavolej subprocess.run([\"curl\", …]) se seznamem "
                 "argumentů, nebo stahuj přes urllib.")


def _je_python(jmeno):
    return bool(re.fullmatch(r"(?:pythonw?[\d.]*|py)(?:\.exe)?", os.path.basename(str(jmeno)), re.I))


def _python_volby(args):
    """Argumenty interpretu → (volby Pythonu, zbytek od skriptu, „-“, „-c“ nebo „-m“). Zná i tvary „-Ic kód“ a „-mmodul“."""
    volby, i = [], 0
    while i < len(args):
        a = str(args[i])
        if a == "-" or not a.startswith("-"):
            return volby, list(args[i:])
        volby.append(args[i])
        for j, c in enumerate(a[1:] if not a.startswith("--") else "", 1):
            if c in "cm":
                volby[-1:] = [a[:j]] if j > 1 else []
                return volby, ["-" + c, *([a[j + 1:]] if a[j + 1:] else []), *args[i + 1:]]
            if c in "XW":
                if j == len(a) - 1 and i + 1 < len(args):   # hodnota je další argument
                    i += 1
                    volby.append(args[i])
                break
        i += 1
    return volby, []


def _prepis(argv):
    jm = os.path.basename(str(argv[0])).lower()
    jm = jm[:-4] if jm.endswith(".exe") else jm
    me = [sys.executable, "-I", "-X", "utf8", os.path.abspath(__file__)]
    if jm == "curl":
        return me + ["curl", *argv[1:]]
    if jm == "wget":
        return me + ["wget"]
    if jm in ("bash", "sh") and len(argv) > 1:
        return me + ["bash", *argv[1:]]
    if _je_python(jm):
        volby, zbytek = _python_volby(argv[1:])
        if zbytek and zbytek != ["-m"] and zbytek != ["-c"] and os.path.basename(str(zbytek[0])) != "slusne.py":
            return [argv[0], *volby, os.path.abspath(__file__), *zbytek]
    return argv


def _hlidej_podprocesy():
    P = subprocess.Popen
    if getattr(P, "_slusne", False):
        return
    init = P.__init__

    def init_(self, args, *a, **k):
        if not getattr(_primo, "ano", False):
            if k.get("shell") or isinstance(args, (str, bytes)):
                _hlidej_shell(args)
            elif isinstance(args, (list, tuple)) and args:
                args = _prepis(list(args))
        init(self, args, *a, **k)

    P.__init__, P._slusne = init_, True
    system = os.system

    def system_(prikaz):
        _hlidej_shell(prikaz)
        return system(prikaz)
    os.system = system_


def _bez_prepisu(fce, *a, **k):
    _primo.ano = True
    try:
        return fce(*a, **k)
    finally:
        _primo.ano = False


_zapni()
_hlidej_podprocesy()


# --- obal pro skripty, curl a bash ---------------------------------------------------------------------------------
def _najdi_curl():
    """Curl, který jde spustit, a jeho verze (%{stderr} umí od 7.63, %header{…} od 7.84). Na Windows po Git curl i systémový curl.exe –
    Smart App Control spouštění curl z Gitu blokuje (WinError 4551)."""
    kandidati = [os.environ.get("SLUSNE_CURL"), shutil.which("curl")]
    if os.name == "nt":
        kandidati.append(os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "curl.exe"))
    chyby = []
    for c in dict.fromkeys(k for k in kandidati if k):
        try:
            v = _bez_prepisu(subprocess.run, [c, "--version"], capture_output=True, text=True).stdout
        except OSError as e:
            chyby.append(f"{c}: {e}")
            continue
        m = re.match(r"curl (\d+)\.(\d+)", v)
        return c, (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    sys.exit("slusne: curl nejde spustit" + (" (" + "; ".join(chyby) + ")" if chyby else " – není nainstalovaný") +
             ". Na Windows pomůže v .claude/settings.json → \"env\": {\"SLUSNE_CURL\": \"C:\\\\Windows\\\\System32\\\\curl.exe\"}.")


def _bash_cesta():
    """bash k spuštění skriptu; na Windows ne C:\\Windows\\System32\\bash.exe (to je WSL, jiný systém), ale Git Bash."""
    if os.name != "nt":
        return shutil.which("bash") or "bash"
    for d in os.environ.get("PATH", "").split(os.pathsep):
        b = os.path.join(d, "bash.exe")
        if os.path.isfile(b) and "system32" not in b.lower() and "windowsapps" not in b.lower():
            return b
    git = shutil.which("git")
    if git:
        for b in (os.path.join(os.path.dirname(os.path.dirname(git)), "bin", "bash.exe"),
                  os.path.join(os.path.dirname(git), "bash.exe")):
            if os.path.isfile(b):
                return b
    return "bash"


# přepínače curlu, které berou hodnotu (ta pak není adresa); krátké se dají slučovat („-sSLo soubor“)
_CURL_HODNOTA = {"--url", "--output", "--header", "--user-agent", "--data", "--data-raw", "--data-binary", "--data-urlencode",
                 "--data-ascii", "--json", "--referer", "--user", "--proxy", "--write-out", "--cookie", "--cookie-jar",
                 "--request", "--upload-file", "--form", "--form-string", "--max-time", "--range", "--config",
                 "--connect-timeout", "--retry", "--retry-delay", "--retry-max-time", "--limit-rate", "--continue-at",
                 "--output-dir", "--resolve", "--connect-to", "--cacert", "--capath", "--cert", "--key", "--dump-header",
                 "--speed-limit", "--speed-time", "--max-filesize", "--max-redirs", "--time-cond", "--interface",
                 "--proto", "--proto-redir", "--stderr", "--trace", "--trace-ascii", "--etag-save", "--etag-compare",
                 "--proxy-user", "--proxy-header", "--preproxy", "--noproxy", "--socks4", "--socks4a", "--socks5", "--socks5-hostname",
                 "--url-query", "--request-target", "--netrc-file", "--oauth2-bearer", "--ciphers", "--tls-max", "--cert-type",
                 "--key-type", "--pass", "--pinnedpubkey", "--crlfile", "--dns-servers", "--doh-url", "--unix-socket", "--rate",
                 "--local-port", "--keepalive-time", "--parallel-max", "--trace-config", "--variable"}
_CURL_KRATKE = set("oHAdeuxwbcXTFmrKCDEYyzPQtU")
_CURL_L = re.compile(r"-L$|--loc(?!al)|--fol")
_CURL_NE = (   # přepínače (i zkrácené, curl je bere), se kterými brzda neví, kam nebo kolikrát dotaz jde
    (re.compile(r"-K$|--conf"), "-K / --config nejde, adresu v souboru brzda nevidí. Napiš ji přímo do příkazu."),
    (re.compile(r"--std"), "--stderr nejde, brzda by nepoznala odmítnutí (403, 429, 503). Hlášky curl ulož přesměrováním: 2> soubor."),
    (_CURL_L,
     "-L / --location nejde: přesměrování by šlo bez pauzy a třeba na web, který skripty nepovoluje. Cíl ukáže "
     f"curl -s -o {os.devnull} -w \"%{{redirect_url}}\" <adresa>, pak zavolej curl znovu s ním."))
_HOLY_HOST = re.compile(r"(?i)^[a-z0-9-]+(\.[a-z0-9-]+)+\.?(:\d+)?([/?#].*)?$")   # www.mza.cz/… bez https://


def _curl_prepinace(args):
    """Argumenty curl → [(argument, je to hodnota přepínače?)]. Sloučené krátké přepínače a „--volba=hodnota“ rozdělí:
    „-sSo soubor“ → -s -S -o soubor, „-oimg“ → -o img. Jen tak jde poznat, co je přepínač a co jméno souboru."""
    out, hodnota = [], False
    for a in args:
        if hodnota:
            out.append((a, True))
            hodnota = False
        elif a == "--":   # přepínače brzdy se přidávají na konec, za „--“ by je curl bral jako adresy
            continue
        elif a.startswith("--"):
            jmeno_, rovna_se, zbytek = a.partition("=")
            if rovna_se and jmeno_ in _CURL_HODNOTA:
                out += [(jmeno_, False), (zbytek, True)]
            else:
                out.append((a, False))
                hodnota = a in _CURL_HODNOTA
        elif re.match(r"-[^-]", a):
            for j, c in enumerate(a[1:], 1):
                out.append(("-" + c, False))
                if c in _CURL_KRATKE:
                    if j < len(a) - 1:
                        out.append((a[j + 1:], True))
                    else:
                        hodnota = True
                    break
        else:
            out.append((a, False))
    return out


def _curl_adresy(polozky):
    """Adresy v příkazu curl; adresa bez schématu dostane http:// (curl ji tak bere)."""
    out, pred = [], ""
    for a, hodnota in polozky:
        if (pred == "--url") if hodnota else re.match(r"(?i)https?://", a) or _HOLY_HOST.match(a):
            out.append(a if "://" in a else "http://" + a)
        pred = a
    return out


def _curl(args):
    real, verze = _najdi_curl()
    polozky = _curl_prepinace(args)
    prepinace = [a for a, hodnota in polozky if not hodnota]
    urls = _curl_adresy(polozky)
    volny = bool(urls) and not any(_skupina(urlsplit(u).hostname)[0] for u in urls)
    for vzor, hlaska in _CURL_NE:
        if any(vzor.match(a) for a in prepinace) and not (volny and vzor is _CURL_L):   # GitHub apod. přesměrovává běžně
            print("slusne: " + hlaska, file=sys.stderr)
            return 2
    if len(urls) > 1:   # curl by je poslal hned za sebou, brzda by nestihla čekat ani zastavit
        print("slusne: jeden curl = jedna adresa. Víc snímků stahuj postupně (každý zvlášť přes brzdu).", file=sys.stderr)
        return 2
    if urls and "-g" not in prepinace and "--globoff" not in prepinace and re.search(r"[\[\]{}]", urls[0]):   # mnoho dotazů naráz
        print("slusne: rozsahy [..] a {..} v adrese nejdou (curl by je stáhl všechny naráz). Stahuj snímky postupně, "
              "nebo je-li závorka v adrese doslova, přidej -g.", file=sys.stderr)
        return 2
    # vlastní -w vyjmout, brzda ho spojí se svou značkou (curl použije jen poslední -w)
    args, vlastni, ceka = [], "", False
    for a, hodnota in polozky:
        if hodnota and ceka:
            vlastni = a
            if a.startswith("@"):
                print("slusne: -w @soubor nejde, brzda by nepoznala odmítnutí (403, 429, 503). Napiš formát přímo do -w.",
                      file=sys.stderr)
                return 2
        elif not hodnota and a in ("-w", "--write-out"):
            ceka = True
            continue
        else:
            args.append(a)
        ceka = False
    if urls and _skupina(urlsplit(urls[0]).hostname)[0]:
        if any(re.match(r"(?i)\s*user-agent\s*:", a) for a, hodnota in polozky if hodnota):
            print("slusne: jméno nástroje se nemění – vynech hlavičku User-Agent.", file=sys.stderr)
            return 2
        args += ["-A", jmeno(urlsplit(urls[0]).hostname)]   # platí poslední -A
    for u in urls:
        pockej(u)
    # \n jako zpětné lomítko + n: curl ho v -w sám převede na nový řádek a argument nemá skutečný konec řádku –
    # ten by se přes curl.cmd/.bat (i podvržený curl v testu na Windows) nepředal a značka by se usekla
    znacka = r"%{stderr}\n@@slusne %{http_code} %{url_effective}" + (" %header{retry-after}" if verze >= (7, 84) else "") + r"\n"
    # značka je první: za %{onerror} ve vlastním -w by ji curl u povedeného dotazu vynechal
    extra = ["-w", znacka + ("%{stdout}" + vlastni if vlastni else "")] if verze >= (7, 63) else ["-w", vlastni] if vlastni else []   # starý curl značku neumí
    if any(a.startswith("--retry") for a in prepinace):   # opakování po 429/503 by šlo mimo brzdu
        extra += ["--retry", "0"]
    for u in urls:
        _pred_odeslanim(urlsplit(u).hostname, je_obrazek(u), zapsat=False)
    # -q (musí být první): .curlrc by mohl zapnout následování přesměrování nebo přidat adresu
    p = _bez_prepisu(subprocess.run, [real, "-q", *args, *extra], stderr=subprocess.PIPE)
    err = p.stderr.decode("utf-8", "replace").replace("\r\n", "\n")   # curl na Windows píše do stderr \r\n
    kody = re.findall(r"^@@slusne (\d+) (\S*) ?(.*)$", err, re.M)
    sys.stderr.write(re.sub(r"\n?@@slusne \d+ .*\n", "", err))
    for kod, url, retry_after in kody:
        kontroluj_odpoved(urlsplit(url).hostname, int(kod), cesta=urlsplit(url).path, retry_after=retry_after)
    if p.returncode in (7, 28, 35, 56) and urls:   # nepřipojil se / timeout / spojení přerušeno
        _spojeni_selhalo(urlsplit(urls[0]).hostname, ConnectionError(f"curl kód {p.returncode}"))
    elif p.returncode == 0 and urls and _skupina(urlsplit(urls[0]).hostname)[0]:   # i když kód odpovědi neznáme (starý curl)
        _zapomen_selhani(_cesta(_skupina(urlsplit(urls[0]).hostname)[0]))
    return p.returncode


def _posix(p):
    """Cesta pro Git Bash: C:\\Users\\x → /c/Users/x (mimo Windows beze změny)."""
    if os.name != "nt":
        return p
    p = p.replace("\\", "/")
    return "/" + p[0].lower() + p[2:] if re.match(r"[A-Za-z]:", p) else p


def _bash(args):
    shim = tempfile.mkdtemp(prefix="slusne_")
    try:
        me = os.path.abspath(__file__)
        with open(os.path.join(shim, "curl"), "w", encoding="utf-8", newline="\n") as f:
            py, me_ = sys.executable.replace("\\", "/"), me.replace("\\", "/")   # Git Bash: lomítka místo zpětných
            f.write(f'#!/bin/sh\nexec "{py}" -I -X utf8 "{me_}" curl "$@"\n')
        for jm in ("wget", "python", "python3"):   # wget odmítne, Python spuštěný ze skriptu pustí přes brzdu
            with open(os.path.join(shim, jm), "w", encoding="utf-8", newline="\n") as f:
                f.write(f'#!/bin/sh\nexec "{py}" -I -X utf8 "{me_}" {"wget" if jm == "wget" else "--python"} "$@"\n')
        for jm in ("curl", "wget", "python", "python3"):
            os.chmod(os.path.join(shim, jm), 0o755)
        # Git\bin\bash.exe (z PowerShellu jiný bash není) si PATH přestaví a skutečný curl by byl před náhradním.
        # BASH_ENV načte každý neinteraktivní bash (i vnořený `bash -c`) až potom, takže náhradní curl vrátí dopředu.
        with open(os.path.join(shim, "env.sh"), "w", encoding="utf-8", newline="\n") as f:
            f.write(f'PATH="{_posix(shim)}:$PATH"; export PATH\n')
        try:
            skutecny = _najdi_curl()[0]   # skutečný curl, který jde spustit (náhradní je v PATH první)
        except SystemExit:
            skutecny = ""                 # skript curl možná nepotřebuje; když ano, hlášku vypíše náhradní curl
        env = dict(os.environ, SLUSNE_CURL=skutecny,
                   PATH=shim + os.pathsep + os.environ.get("PATH", ""), BASH_ENV=_posix(os.path.join(shim, "env.sh")))
        return _bez_prepisu(subprocess.run, [_bash_cesta(), *args], env=env).returncode
    finally:
        shutil.rmtree(shim, ignore_errors=True)


class _BezBrzdy:
    """Síťové knihovny, které nejdou přes http.client: brzda by je neviděla, proto je skript nenačte. ImportError, ne konec:
    knihovna, která je má jen jako jednu z možností, si vezme jinou."""
    JMENA = {"httpx", "aiohttp", "pycurl", "httpcore", "curl_cffi", "tornado"}

    @classmethod
    def find_spec(cls, jmeno, *_):
        if jmeno.partition(".")[0] in cls.JMENA:
            raise ImportError(f"slusne: knihovnu {jmeno} brzda neuhlídá. Použij urllib.request nebo requests.")


def _skript(args):
    import runpy
    sys.meta_path.insert(0, _BezBrzdy)
    if args[0] in ("-", "-c"):   # kód ze vstupu (heredoc) nebo z argumentu
        kod = sys.stdin.read() if args[0] == "-" else (args[1] if len(args) > 1 else "")
        sys.argv = [args[0], *args[2 if args[0] == "-c" else 1:]]
        exec(compile(kod, "<stdin>" if args[0] == "-" else "<string>", "exec"), {"__name__": "__main__"})
        return 0
    if args[0] == "-m":
        if len(args) < 2:
            sys.exit("slusne.py -m <modul> [argumenty]")
        if not sys.flags.isolated:   # jako „python -m“: moduly z aktuální složky
            sys.path.insert(0, os.getcwd())
        sys.argv = args[1:]
        runpy.run_module(args[1], run_name="__main__", alter_sys=True)
    else:
        sys.argv = list(args)
        sys.path.insert(0, os.path.dirname(os.path.abspath(args[0])))
        runpy.run_path(args[0], run_name="__main__")
    return 0


def _stav():
    print(f"Limity: dotaz 1 za {DOTAZ:g} s, obrázek 1 za {OBRAZEK:g} s; zvlášť: " +
          ", ".join(f"{k} {v[0]:g}/{v[1]:g} s" for k, v in LIMITY.items()))
    print("Skripty nepovolují: " + ", ".join(ZAKAZ) + " (jen prohlížeč, Matriculu čte člověk; u MZA skriptem hledání knih, viz --help)")
    d = _slozka()
    print("Stav:", d or "jen v paměti procesu (do složky nejde zapisovat)")
    nic = True
    for f in sorted(os.listdir(d)) if d else []:
        if f.endswith(".json"):
            try:
                st = _nacti(os.path.join(d, f))
            except StavPoskozen as e:
                nic = False
                print("  STOJÍ " + _hlaska_poskozeni(f[:-5], os.path.join(d, f), e)[len("slusne: "):].replace("\n", "\n    "))
                continue
            ted = time.time()
            odm = [t for t in st.get("odmitnuti", []) if t > ted - OKNO]
            if st.get("stop", 0) > ted:
                nic = False
                print(f"  ZASTAVENO {f[:-5]} do {_cas(st['stop'])} – {st.get('duvod', '')} (od {st.get('kdy', '?')}, "
                      f"{st.get('poradi', 1)}. odmítnutí za 24 h)")
            elif odm:
                print(f"  {f[:-5]}: odmítnutí za 24 h {len(odm)} (poslední {_cas(odm[-1])}), po dalším je pro ten den konec")
    if nic:
        print("  žádný web není zastavený")
    _stav_mezipameti(d)


def _stav_mezipameti(d):
    """Kolik obrázků se stáhlo z archivu a kolikrát se místo dalšího stažení vzaly z disku (tools/cache.py)."""
    weby = []
    for f in sorted(os.listdir(d)) if d else []:
        if f.endswith(".json"):
            try:
                weby.append((f[:-5], _nacti(os.path.join(d, f))))
            except StavPoskozen:   # vypíše ho _stav
                pass
    weby = [(w, st) for w, st in weby if st.get("z_mezipameti") or st.get("stazeno")]
    if not weby:
        return
    od = min(st.get("pocitano_od", "?") for _, st in weby)
    print(f"Mezipaměť obrázků (tools/cache.py), počítáno od {od}:")
    sz = sd = mz = md = 0
    for w, st in weby:
        z, d_, m1, m2 = st.get("stazeno", 0), st.get("z_mezipameti", 0), st.get("stazeno_mb", 0), st.get("usetreno_mb", 0)
        sz, sd, mz, md = sz + z, sd + d_, mz + m1, md + m2
        print(f"  {w}: z archivu {z}× ({_mb(m1)}), z disku {d_}× ({_mb(m2)}){_podil(z, d_)}")
    if len(weby) > 1:
        print(f"  celkem: z archivu {sz}× ({_mb(mz)}), z disku {sd}× ({_mb(md)}){_podil(sz, sd)}")


def _mb(m):
    return f"{m:.0f} MB" if m >= 10 else f"{m:.1f} MB"


def _podil(z, d):
    """Podíl dotazů na obrázky, které archiv díky mezipaměti nedostal."""
    return f" – ušetřeno {100 * d / (z + d):.0f} % stažení" if z + d else ""


def _odblokuj(web=None):
    d = _slozka()
    for f in os.listdir(d) if d else []:
        if f.endswith(".json") and (not web or f[:-5] in (web, _skupina(web)[0])):
            path = os.path.join(d, f)
            with _Zamek(path + ".lock"):
                try:
                    st = _nacti(path)
                except StavPoskozen:
                    os.replace(path, path + ".poskozeny")
                    print(f"odblokováno: {f[:-5]} (nečitelný stav je odložený v {path}.poskozeny)")
                    st = {}
                if os.path.exists(path + ".stop"):
                    os.remove(path + ".stop")
                if st.pop("stop", None):
                    print("odblokováno:", f[:-5])
                    st["odmitnuti"] = st.get("odmitnuti", [])[:-1]   # byla to naše chyba – do prodlužování se nepočítá
                _uloz(path, st)


def main(argv):
    for s in (sys.stdout, sys.stderr):   # hlášky česky i na Windows bez -X utf8 (např. z curl ve skriptu)
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdin, "reconfigure"):   # kód ze vstupu („slusne.py -“) je UTF-8, na Windows ne cp1250
        sys.stdin.reconfigure(encoding="utf-8-sig")
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "--stav":   # tvar ze starší brzdy scripts/slusne.py
        cmd = "stav"
    if cmd == "stav":
        return _stav()
    if cmd == "odblokuj":
        return _odblokuj(rest[0] if rest else None)
    if cmd == "zastav":   # odmítnutí, které brzda sama nevidí (prohlížeč) – stejná stopka jako u skriptů
        den, rest = "--den" in rest, [a for a in rest if a != "--den"]
        if not rest:
            sys.exit("slusne.py zastav <web nebo adresa> [důvod] [--den], např. zastav ebadatelna.soapraha.cz \"HTTP 403 v prohlížeči\"")
        web = urlsplit(rest[0] if "//" in rest[0] else "//" + rest[0]).hostname
        if not _skupina(web)[0]:
            sys.exit(f"slusne: {rest[0]} brzda nehlídá (vlastní web, localhost…) – není co zastavit")
        zastav(web, "ručně: " + (" ".join(rest[1:]) or "archiv odmítl prohlížeč"), den=den)
    if cmd == "curl":
        return _curl(rest)
    if cmd == "wget":
        print("slusne: wget brzda neumí, použij curl -o soubor adresa.", file=sys.stderr)
        return 2
    if cmd == "--python":   # náhradní python v PATH skriptu z _bash: „python3 --version“ projde beze změny
        volby, zbytek = _python_volby(rest)
        if not zbytek and not sys.stdin.isatty() and not any(re.match(r"-[a-zA-Z]*[Vh?]|--", str(a)) for a in volby):
            rest = [*rest, "-"]   # „python3 <<EOF“: kód ze vstupu i bez pomlčky
        return _bez_prepisu(subprocess.run, _prepis([sys.executable, *rest])).returncode
    if cmd in ("bash", "sh"):
        return _bash(rest)
    if _je_python(cmd):   # „slusne.py python3 x.py“ = „slusne.py x.py“
        rest = _python_volby(rest)[1]   # „-I -X utf8“ patří interpretu
        if not rest:
            sys.exit("slusne.py python3 <skript.py> [argumenty]")
        cmd, rest = rest[0], rest[1:]
    return _skript([cmd, *rest])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
