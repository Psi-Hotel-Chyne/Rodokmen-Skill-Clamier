"""SOA Litoměřice: brzda drží 8 s mezi snímky, ne mezi dlaždicemi jednoho snímku. Bez sítě a bez čekání (čas je umělý).
Spuštění: python -I -X utf8 -m pytest tests/brzda/test_dlazdice.py -q"""
import importlib.util, os

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
SNIMEK = "https://images.soalitomerice.cz/ximage/matriky/zoomify/cz/archives/CZ-214000010/NAD-856/dao/images/0701/a.jpg"


def test_pauza_mezi_snimky(tmp_path, monkeypatch):
    monkeypatch.setenv("SLUSNE_STAV", str(tmp_path))
    spec = importlib.util.spec_from_file_location("slusne_dlazdice", os.path.join(TOOLS, "slusne.py"))
    slusne = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(slusne)
    cas, cekani = [1_800_000_000.0], []

    def spi(s):
        cekani.append(s)
        cas[0] += s
    monkeypatch.setattr(slusne.time, "time", lambda: cas[0])
    monkeypatch.setattr(slusne.time, "sleep", spi)

    slusne.pockej(SNIMEK + "/ImageProperties.xml")
    for i in range(50):
        slusne.pockej(f"{SNIMEK}/TileGroup0/5-{i}-0.jpg")
    assert sum(cekani) < 6
    cekani.clear()
    slusne.pockej(SNIMEK + "/ImageProperties.xml")
    assert 7.5 < sum(cekani) <= 8

    stav = slusne._cesta("images.soalitomerice.cz")   # další procesy čekají ve frontě: dlaždice jim slot nezkrátí
    st = slusne._nacti(stav)
    st["dalsi_dotaz"] = cas[0] + 24
    slusne._uloz(stav, st)
    slusne.pockej(f"{SNIMEK}/TileGroup0/5-0-1.jpg")
    assert slusne._nacti(stav)["dalsi_dotaz"] >= cas[0] + 20

    assert slusne.je_obrazek("https://katalog.ahmp.cz/zoomify/a/ImageProperties.xml")   # jiné archivy beze změny
    assert not slusne.je_obrazek("/zoomify/a/ImageProperties.xml", "images.soalitomerice.cz")   # http.client dává jen cestu
