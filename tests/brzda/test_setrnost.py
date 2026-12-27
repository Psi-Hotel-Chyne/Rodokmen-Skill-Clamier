"""Pravidla archivů v brzdě: zákazy, pauza Genetky, délka stopky a Retry-After. Bez sítě a bez čekání (čas je umělý).
Spuštění: python -I -X utf8 -m pytest tests/brzda/test_setrnost.py -q"""
import http.client, importlib.util, json, os, subprocess, sys, time

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
HTTP = {jm: getattr(http.client.HTTPConnection, jm) for jm in ("putrequest", "putheader", "endheaders", "send", "connect", "getresponse")}
HTTP["_slusne"] = False
RANO, VECER = time.mktime((2026, 12, 23, 9, 0, 0, 0, 0, -1)), time.mktime((2026, 12, 23, 22, 30, 0, 0, 0, -1))


@pytest.fixture
def brzda(tmp_path, monkeypatch):
    monkeypatch.setenv("SLUSNE_STAV", str(tmp_path))
    for jm, puvodni in HTTP.items():   # každý test má vlastní brzdu, ne tu z prvního testu
        monkeypatch.setattr(http.client.HTTPConnection, jm, puvodni, raising=False)
    spec = importlib.util.spec_from_file_location("slusne_setrnost", os.path.join(TOOLS, "slusne.py"))
    slusne = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(slusne)
    slusne.cas, slusne.cekani = [RANO], []

    def spi(s):
        slusne.cekani.append(s)
        slusne.cas[0] += s
    monkeypatch.setattr(slusne.time, "time", lambda: slusne.cas[0])
    monkeypatch.setattr(slusne.time, "sleep", spi)
    slusne.skutecny_beh = slusne._beh   # umělé sekundy od spuštění běží s umělým časem
    monkeypatch.setattr(slusne, "_beh", lambda: ("zkouška", 1e6 + slusne.cas[0] - RANO))
    return slusne


class Zasuvka:
    """Navázané spojení, které jen zapisuje, co by odešlo."""
    def __init__(self, poslano):
        self.sendall, self.close = poslano.append, lambda: None


@pytest.mark.parametrize("url", [
    "https://digi.soalitomerice.cz/digitalnibadatelna/", "https://images.soalitomerice.cz/ximage/a/ImageProperties.xml",
    "https://digi.nacr.cz/prihlasky2/", "https://vademecum.nacr.cz/vademecum/",
    "https://data.matricula-online.eu/de/", "https://img.data.matricula-online.eu/x",
    "https://content.slovakiana.sk/imageserver-proxy/public/x/default.jpg", "https://www.virtualnycintorin.sk/hrob/1"])
def test_zakazane_archivy(brzda, url):
    with pytest.raises(SystemExit):
        brzda.pockej(url)
    assert not brzda.cekani


def test_slovakiana_ma_odstup_10_s(brzda):
    for _ in range(2):
        brzda.pockej("https://slovakiana.sk/scitacie-harky")
    assert sum(brzda.cekani) >= 10


@pytest.mark.parametrize("host, zacatek", [
    ("overpass-api.de", "rodokmen ("), ("overpass.kumi.systems", "rodokmen ("),   # „Mozilla“ odmítá (406)
    ("www.portafontium.eu", "Mozilla/5.0 (compatible; rodokmen;")])             # bez „Mozilla“ vrací 403
def test_jmeno_podle_webu(brzda, host, zacatek):
    spojeni, poslano = http.client.HTTPSConnection(host), []
    spojeni.sock = Zasuvka(poslano)
    spojeni.putrequest("GET", "/")
    spojeni.putheader("User-Agent", "cokoli")
    spojeni.endheaders()
    jmena = [r[12:] for r in b"".join(poslano).decode().split("\r\n") if r.lower().startswith("user-agent: ")]
    assert len(jmena) == 1 and jmena[0].startswith(zacatek)


def test_geneteka_dve_minuty(brzda):
    for _ in range(2):
        brzda.pockej("https://geneteka.genealodzy.pl/api/getAct.php?w=01mz")
    assert sum(brzda.cekani) == pytest.approx(120)


def test_ukoncene_cekani_neodsune_dalsi_dotaz(brzda, monkeypatch):
    url = "https://geneteka.genealodzy.pl/api/getAct.php?w=01mz"
    brzda.pockej(url)

    def ukonceno(s):
        raise KeyboardInterrupt
    with monkeypatch.context() as m:
        m.setattr(brzda.time, "sleep", ukonceno)
        for _ in range(3):
            with pytest.raises(KeyboardInterrupt):
                brzda.pockej(url)
    brzda.pockej(url)
    assert sum(brzda.cekani) == pytest.approx(120)


def konec(brzda, *a):
    with pytest.raises(SystemExit):
        brzda.kontroluj_odpoved("archiv.cz", *a)
    return brzda._nacti(brzda._cesta("archiv.cz"))["stop"]


def test_druhe_odmitnuti_konci_den(brzda):
    assert konec(brzda, 429) == RANO + 1800
    brzda.cas[0] = RANO + 3600
    assert time.localtime(konec(brzda, 403))[:5] == (2026, 12, 24, 0, 0)


def test_pozde_vecer_aspon_osm_hodin(brzda):
    brzda.cas[0] = VECER
    konec(brzda, 503)
    brzda.cas[0] += 1800
    assert konec(brzda, 503) == VECER + 1800 + 8 * 3600


@pytest.mark.parametrize("hlavicka, sekund", [("7200", 7200), ("60", 1800), ("Wed, 23 Dec 2026 23:00:00 GMT", None),
                                             ("nesmysl", 1800), ("-5", 1800), ("", 1800), (None, 1800)])
def test_retry_after(brzda, hlavicka, sekund):
    if sekund is None:
        import calendar
        sekund = calendar.timegm((2026, 12, 23, 23, 0, 0)) - RANO
    assert konec(brzda, 429, None, None, hlavicka) == RANO + sekund


def test_delsi_pauza_prodlouzi_bezici_stopku(brzda):
    konec(brzda, 429)
    assert konec(brzda, 429, None, None, "7200") == RANO + 7200
    st = brzda._nacti(brzda._cesta("archiv.cz"))
    assert st["poradi"] == 1 and len(st["odmitnuti"]) == 1


@pytest.mark.parametrize("bezi", [False, True])
def test_zastav_do_dalsiho_dne(brzda, bezi):
    if bezi:
        konec(brzda, 429)
    with pytest.raises(SystemExit):
        brzda.main(["zastav", "archiv.cz", "varování 1 z 5", "--den"])
    st = brzda._nacti(brzda._cesta("archiv.cz"))
    assert time.localtime(st["stop"])[:5] == (2026, 12, 24, 0, 0) and st["duvod"] == "ručně: varování 1 z 5"


def test_neverejne_dilo_v_krameriu_neni_odmitnuti(brzda):
    brzda.kontroluj_odpoved("kramerius.nkp.cz", 403, None, "/search/api/v5.0/item/uuid:1/streams/IMG_FULL")
    assert not brzda._nacti(brzda._cesta("kramerius.nkp.cz")).get("stop")


# --- souběh, poškozený stav, hodiny ---
WEB = "https://archiv.cz/hledej"
GENETEKA = "https://geneteka.genealodzy.pl/api/getAct.php?w=01mz"


def zapis_stav(brzda, obsah, web="archiv.cz"):
    with open(brzda._cesta(web), "w", encoding="utf-8") as f:
        f.write(obsah if isinstance(obsah, str) else json.dumps(obsah))


def test_stopka_ulozena_behem_cekani_plati_i_bez_znacky(brzda, monkeypatch):
    """Jiný proces stihl zapsat stav, ale ne čas souboru .stop."""
    brzda.pockej(WEB)

    def spi(s):
        brzda.cas[0] += s
        zapis_stav(brzda, {"stop": brzda.cas[0] + 1800, "duvod": "HTTP 429"})
    monkeypatch.setattr(brzda.time, "sleep", spi)
    with pytest.raises(brzda.Zastaveno):
        brzda.pockej(WEB)


@pytest.mark.parametrize("obsah", ['{"stop":', "[]", "", '{"stop": "zítra"}', '{"odmitnuti": 5}', '{"stop": NaN}'])
def test_poskozeny_stav_dotazy_zastavi(brzda, obsah, capsys):
    zapis_stav(brzda, obsah)
    for _ in range(2):
        with pytest.raises(brzda.Zastaveno):
            brzda.pockej(WEB)
    with open(brzda._cesta("archiv.cz"), encoding="utf-8") as f:
        assert f.read() == obsah
    brzda.main(["stav"])
    vystup = capsys.readouterr().out
    assert "STOJÍ stav webu archiv.cz" in vystup and "žádný web není zastavený" not in vystup
    brzda.main(["odblokuj", "archiv.cz"])
    brzda.pockej(WEB)
    assert os.path.isfile(brzda._cesta("archiv.cz") + ".poskozeny")


def test_odmitnuti_pri_poskozenem_stavu_zapise_stopku(brzda):
    zapis_stav(brzda, "{")
    assert konec(brzda, 429) == RANO + 1800


def odeslani(host, adresa, mezi=lambda: None):
    spojeni, poslano = http.client.HTTPConnection(host), []
    spojeni.sock = Zasuvka(poslano)
    spojeni.putrequest("GET", adresa)
    mezi()
    spojeni.endheaders()
    return poslano


def test_stopka_mezi_pripravou_a_odeslanim(brzda):
    with pytest.raises(brzda.Zastaveno):
        odeslani("archiv.cz", "/a", mezi=lambda: zapis_stav(brzda, {"stop": RANO + 1800}))
    assert not brzda.cekani


def test_stopka_behem_spojovani(brzda, monkeypatch):
    """Spojení se navazuje až při odesílání a může trvat: stopka zapsaná mezitím platí a na web nejde ani hlavička."""
    poslano = []

    def spoj(self):
        self.sock = Zasuvka(poslano)
        zapis_stav(brzda, {"stop": RANO + 1800})
    monkeypatch.setattr(http.client.HTTPConnection, "connect", spoj)
    spojeni = http.client.HTTPConnection("archiv.cz")
    spojeni.putrequest("GET", "/a")
    with pytest.raises(brzda.Zastaveno):
        spojeni.endheaders()
    assert not poslano and spojeni.sock is None


def test_pauza_plati_mezi_odeslanimi(brzda):
    """Dva dotazy dostaly místo po 2 s, ale první se spojoval déle a odešel až s druhým."""
    a, b, poslano = http.client.HTTPConnection("archiv.cz"), http.client.HTTPConnection("archiv.cz"), []
    for spojeni, adresa in ((a, "/a"), (b, "/b")):
        spojeni.sock = Zasuvka(poslano)
        spojeni.putrequest("GET", adresa)
    a.endheaders()
    odeslano = brzda.cas[0]
    b.endheaders()
    assert brzda.cas[0] - odeslano == pytest.approx(2) and len(poslano) == 2


@pytest.mark.parametrize("host, adresa", [("127.0.0.1", "http://digi.nacr.cz/a"), ("proxy.firma.cz", "HTTP://digi.nacr.cz/a"),
                                          ("digi.nacr.cz", "http://localhost/a"), ("digi.nacr.cz", "http://jiny.cz/a")])
def test_zakaz_plati_i_pres_proxy(brzda, host, adresa):
    with pytest.raises(brzda.Zastaveno):
        odeslani(host, adresa)


def test_adresa_v_dotazu_neni_cilovy_web(brzda):
    odeslani("archiv.cz", "/hledej?u=http://localhost/")
    assert "dalsi_dotaz" in brzda._nacti(brzda._cesta("archiv.cz"))


def test_prevezme_frontu_obrazku_ze_starsi_verze(brzda):
    zapis_stav(brzda, {"dalsi_obrazek": RANO + 10}, "portafontium.eu")
    brzda.pockej("https://www.portafontium.eu/iiif/a.jpg")
    assert sum(brzda.cekani) == pytest.approx(10)
    assert "dalsi_obrazek" not in brzda._nacti(brzda._cesta("portafontium.eu"))


@pytest.mark.parametrize("web, adresa, pauza", [("archiv.cz", WEB, 2), ("geneteka.genealodzy.pl", GENETEKA, 120)])
def test_vracene_hodiny_nezpusobi_rok_cekani(brzda, web, adresa, pauza):
    zapis_stav(brzda, {"dalsi_dotaz": RANO + 365 * 86400}, web)
    brzda.pockej(adresa)
    assert sum(brzda.cekani) == pytest.approx(pauza)


def test_vracene_hodiny_neprodlouzi_stopku(brzda):
    with pytest.raises(brzda.Zastaveno):
        brzda.zastav("archiv.cz", "HTTP 429")
    brzda.cas[0] -= 365 * 86400
    with pytest.raises(brzda.Zastaveno):
        brzda.pockej(WEB)
    assert brzda._nacti(brzda._cesta("archiv.cz"))["stop"] - brzda.cas[0] == pytest.approx(brzda.STOPKA)


def stopka_a_skok(brzda, monkeypatch, posun, start="a", uplynulo=600, **zmena):
    """Stopka na půl hodiny; za `uplynulo` sekund, během kterých se hodiny posunou o `posun`, se na web smí? A do kdy ne."""
    monkeypatch.setattr(brzda, "_beh", lambda: ("a", 1000.0))
    with pytest.raises(brzda.Zastaveno):
        brzda.zastav("archiv.cz", "HTTP 429")
    zapis_stav(brzda, {**brzda._nacti(brzda._cesta("archiv.cz")), **zmena})
    monkeypatch.setattr(brzda, "_beh", lambda: (start, 1000.0 + uplynulo))
    brzda.cas[0] += uplynulo + posun
    zbyva = max(0, brzda._konec(brzda._nacti(brzda._cesta("archiv.cz"))) - brzda.cas[0])
    try:
        brzda.pockej(WEB)
        return True, zbyva
    except brzda.Zastaveno:
        return False, zbyva


@pytest.mark.parametrize("posun, uplynulo, smi, zbyva", [
    (3600, 600, False, 1200), (30 * 86400, 1799, False, 1), (86400, 1801, True, 0), (0, 600, False, 1200), (0, 1801, True, 0)])
def test_hodiny_posunute_dopredu_stopku_nezkrati(brzda, monkeypatch, capsys, posun, uplynulo, smi, zbyva):
    """Mutace: _konec bez max(…); zastav bez záznamu hodin; stav čte jen st["stop"]."""
    assert stopka_a_skok(brzda, monkeypatch, posun, uplynulo=uplynulo) == (smi, pytest.approx(zbyva))
    capsys.readouterr()
    brzda.main(["stav"])
    assert ("ZASTAVENO archiv.cz" in capsys.readouterr().out) != smi


def test_odmitnuti_behem_podrzene_stopky_neni_nove(brzda, monkeypatch):
    """Mutace: zastav počítá nove jen z času."""
    stopka_a_skok(brzda, monkeypatch, 3600)
    with pytest.raises(brzda.Zastaveno):
        brzda.zastav("archiv.cz", "HTTP 429", pauza=7200)
    st = brzda._nacti(brzda._cesta("archiv.cz"))
    assert st["poradi"] == 1 and brzda._konec(st) == pytest.approx(brzda.cas[0] + 7200)


@pytest.mark.parametrize("zmena", [
    {"start": "po restartu"}, {"hodiny": ["a", 1000, 1e20, RANO + 1800]}, {"hodiny": None},
    {"hodiny": ["a", 10 ** 400, 1800, RANO + 1800]}, {"hodiny": ["a", -1, 1800, RANO + 1800]}, {"hodiny": ["a", 5000, 1800, RANO + 1800]}])
def test_kde_zaznam_hodin_nesedi_plati_cas(brzda, monkeypatch, zmena):
    """Stopku pak neuvolní dřív ani nepodrží déle. Mutace: bez meze 400 dní."""
    assert stopka_a_skok(brzda, monkeypatch, 0, **zmena)[0] is False
    start = brzda._beh()[0]
    monkeypatch.setattr(brzda, "_beh", lambda: (start, 4600.0))
    brzda.cas[0] = RANO + 3600
    brzda.pockej(WEB)


@pytest.mark.parametrize("zmena", [{"start": "po restartu", "posun": 86400}, {"stop": RANO + 300}, {"stop": 0}])
def test_zaznam_hodin_jine_stopky_ji_nepodrzi(brzda, monkeypatch, zmena):
    """Počítač se restartoval, nebo stopku zkrátila či zrušila starší verze brzdy. Mutace: bez start == z[0]; bez z[3] == stop."""
    assert stopka_a_skok(brzda, monkeypatch, **{"posun": 0, **zmena}) == (True, 0)


def test_bez_hodin_ktere_bezi_i_ve_spanku_plati_cas(brzda, monkeypatch):
    """Mutace: _beh bez except OSError; místo CLOCK_BOOTTIME stačí CLOCK_MONOTONIC."""
    def nejde(*a):
        raise OSError(22, "Invalid argument")
    with monkeypatch.context() as m:
        m.setattr(brzda.os, "name", "posix")
        m.setattr(brzda.sys, "platform", "linux")
        m.setattr(brzda.time, "clock_gettime", nejde, raising=False)
        m.setattr(brzda.time, "CLOCK_BOOTTIME", 7, raising=False)
        jadro_nedovoli = brzda.skutecny_beh()
        m.setattr(brzda.time, "clock_gettime", lambda *a: 5.0)
        m.setattr(brzda.time, "CLOCK_MONOTONIC", 1, raising=False)
        m.delattr(brzda.time, "CLOCK_BOOTTIME")
        bez_boottime = brzda.skutecny_beh()
    assert jadro_nedovoli == bez_boottime == ("", 0)


def test_skutecne_spusteni_pocitace(brzda):
    """Značka spuštění drží i v jiném procesu, jinak by se posun nikdy nepoznal."""
    kod = f"import sys; sys.path.insert(0, {TOOLS!r}); import slusne; print(*slusne._beh())"
    r = subprocess.run([sys.executable, "-I", "-c", kod], capture_output=True, text=True, timeout=60)
    start, bezi = r.stdout.split()
    tady = brzda.skutecny_beh()
    assert start == tady[0] != "" and 0 <= tady[1] - float(bezi) < 60


def test_predbihani_ma_konec(brzda, monkeypatch):
    brzda.pockej(GENETEKA)

    def spi(s):   # než se čekající probudí, vezme volné místo někdo jiný
        brzda.cekani.append(s)
        brzda.cas[0] += s
        zapis_stav(brzda, {"dalsi_dotaz": brzda.cas[0] + 120}, "geneteka.genealodzy.pl")
    monkeypatch.setattr(brzda.time, "sleep", spi)
    with pytest.raises(brzda.Zastaveno):
        brzda.pockej(GENETEKA)
    assert sum(brzda.cekani) <= brzda.CEKANI


@pytest.mark.parametrize("chyba", [OSError(22, "Invalid argument"), PermissionError(13, "drží ho jiný")])
def test_zamek_se_nezkousi_donekonecna(brzda, monkeypatch, chyba):
    modul, funkce = ("msvcrt", "locking") if os.name == "nt" else ("fcntl", "flock")

    def nejde(*a):
        raise chyba
    monkeypatch.setattr(__import__(modul), funkce, nejde)
    hodiny = iter(range(0, 10 ** 6, 5))
    monkeypatch.setattr(brzda.time, "monotonic", lambda: next(hodiny))
    with pytest.raises(brzda.Zastaveno):
        brzda.pockej(WEB)
    monkeypatch.undo()
    assert not brzda._Zamek._vlakna.locked()


@pytest.mark.parametrize("adresa, obrazek", [("/search?q=foo.jpg", False), ("/search#help?zoomify=1", False), ("/a?dir=/iiif/", False), ("/t/1_2.jpg?v=3", True),
                                             ("/fcgi-bin/iipsrv.fcgi?IIIF=a", True), ("/get?f=/isrv8.cgi", True)])
def test_druh_dotazu_urcuje_cesta(brzda, adresa, obrazek):
    assert brzda.je_obrazek("https://archiv.cz" + adresa) == obrazek


@pytest.mark.parametrize("cesta, jde", [("hledani?typ=obec", True), ("hledani/", True), ("hledaniDalsi", False),
                                        ("hledani/../detail/1", False), ("hledani/%2e%2e/detail/1", False)])
def test_mza_jen_hledani(brzda, cesta, jde):
    url = "https://www.mza.cz/actapublica/matrika/" + cesta
    if jde:
        brzda.pockej(url)
    else:
        with pytest.raises(brzda.Zastaveno):
            brzda.pockej(url)


@pytest.mark.parametrize("args, cekam", [
    (["-I", "-m", "timeit", "x"], ["-I", "B", "-m", "timeit", "x"]), (["-Im", "timeit"], ["-I", "B", "-m", "timeit"]),
    (["-Ic", "print(1)"], ["-I", "B", "-c", "print(1)"]), (["-X", "utf8", "-mtimeit"], ["-X", "utf8", "B", "-m", "timeit"]),
    (["-IX", "utf8", "x.py"], ["-IX", "utf8", "B", "x.py"]), (["--version"], ["--version"]), (["-m"], ["-m"]),
    (["-I", "tools/slusne.py", "stav"], ["-I", "tools/slusne.py", "stav"])])
def test_podproces_pythonu_jde_pres_brzdu(brzda, args, cekam):
    brzda_py = os.path.abspath(brzda.__file__)
    for jmeno in ("python3.11", "python.EXE"):
        assert brzda._prepis([jmeno, *args]) == [jmeno, *(brzda_py if a == "B" else a for a in cekam)]


@pytest.mark.parametrize("jmeno", ["python3", "python.EXE", "python3.11"])
def test_jmeno_interpretu_neni_skript(tmp_path, jmeno):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "slusne.py"), jmeno, "-I", "-X", "utf8", "-m",
                        "platform"], capture_output=True, encoding="utf-8", env={**os.environ, "SLUSNE_STAV": str(tmp_path)})
    assert r.returncode == 0 and r.stdout.strip(), r.stderr


@pytest.mark.parametrize("prikaz, jde", [
    ('python3 -I -X utf8 tools/slusne.py curl "https://a.cz/?x=1&y=2"', True), ("python tools/slusne.py stav && curl https://a.cz", False),
    ('python tools/slusne.py curl "$(curl https://a.cz)"', False), ("curl https://a.cz/slusne.py", False),
    ("echo tools/slusne.py | curl https://a.cz", False),
    ("python3 tools/slusne.py curl -s https://a.cz/x > x.html 2>&1", True), ('cd "můj projekt" && python3 tools/slusne.py curl https://a.cz', True),
    ("cd projekt && curl https://a.cz", False), ("python3 tools/slusne.py stav > >(curl https://a.cz)", False),
    ("cd a; curl https://a.cz && python3 tools/slusne.py stav", False)])
def test_zminka_o_brzde_nevyjme_cely_prikaz(brzda, prikaz, jde):
    if jde:
        brzda._hlidej_shell(prikaz)
    else:
        with pytest.raises(SystemExit):
            brzda._hlidej_shell(prikaz)


@pytest.mark.parametrize("kod, vystup", [
    ("try:\n    import httpx\nexcept ImportError:\n    print('jinak')", "jinak"), ("import aiohttp", "")])
def test_nehlidana_knihovna_je_jako_nenainstalovana(tmp_path, kod, vystup):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "slusne.py"), "-c", kod],
                       capture_output=True, encoding="utf-8", env={**os.environ, "SLUSNE_STAV": str(tmp_path)})
    assert r.stdout.strip() == vystup and (r.returncode == 0) == bool(vystup)
    assert vystup or "brzda neuhlídá" in r.stderr


def test_kratce_spatne_hodiny_stopku_nesmazou(brzda):
    with pytest.raises(brzda.Zastaveno):
        brzda.zastav("archiv.cz", "HTTP 429")
    for posun in (-3600, 3660):   # hodiny o hodinu zpět, pak srovnané: stopka z devíti hodin pořád platí
        brzda.cas[0] += posun
        with pytest.raises(brzda.Zastaveno):
            brzda.pockej(WEB)


def test_posledni_kontrola_stopky_neceka_na_zamek(brzda, monkeypatch):
    """Čekání na zámek těsně před odesláním dotazy zdrželo a pod zátěží pak odešly naráz."""
    with pytest.raises(brzda.Zastaveno):
        brzda.zastav("archiv.cz", "HTTP 429")
    monkeypatch.setattr(brzda, "_Zamek", lambda path: pytest.fail("kontrola čeká na zámek"))
    kontroly = (lambda: brzda._over_stopku("archiv.cz"), lambda: brzda._pred_odeslanim("archiv.cz", True))
    for kontrola in kontroly:
        with pytest.raises(brzda.Zastaveno):
            kontrola()
    brzda.cas[0] += brzda.STOPKA + 1
    for kontrola in kontroly:
        kontrola()
