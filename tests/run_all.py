"""Spustí všechny testy repozitáře jedním příkazem a vypíše řádek OK/FAIL na soubor a souhrn.

Z kořene repozitáře:  python -I -X utf8 tests/run_all.py [část cesty …]
Bez argumentů jde o všechny; argumenty vyberou soubory, jejichž cesta je obsahuje. Kód 1, když některý test selže nebo výběru žádný neodpovídá.
Přeskočí se jen to, co nejde spustit (bez Dockeru testy webové brány, vypsáno v souhrnu).
"""
import glob, os, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = [sys.executable, "-I", "-X", "utf8"]
SLUSNE = "skills/rodokmen/tools/slusne.py"
# Skripty se svým argumentem; přes obal slusne.py jdou ty, které samy volají curl (tests/brzda/README.md).
SKRIPTY = {
    "tests/aktualizace/test_aktualizace.py": ["skills/rodokmen"],
    "tests/anno/test_ztraty.py": ["skills/rodokmen/tools"],
    "tests/brzda/test_brzda.py": [SLUSNE, "tests/brzda/test_brzda.py", SLUSNE],
    "tests/brzda/test_hlidac.py": [SLUSNE, "tests/brzda/test_hlidac.py", "skills/rodokmen"],
    "tests/brzda/test_mezipamet.py": [SLUSNE, "tests/brzda/test_mezipamet.py", "skills/rodokmen/tools"],
    "tests/brzda/test_curl.py": [SLUSNE],
    "tests/brzda/test_prohlizec.py": ["skills/rodokmen/tools"],
    "tests/brzda/test_hook_windows.py": ["skills/rodokmen"],
    "tests/fary/test_fary.py": ["skills/rodokmen"],
    "tests/folio/test_folio.py": ["skills/rodokmen/tools"],
    "tests/gedcom/test_ged_export.py": [],
    "tests/gedcom/test_ged_vazba.py": [],
    "tests/kniha/test_kniha.py": [],
    "tests/knihy/test_knihy.py": ["skills/rodokmen"],
    "tests/ahmp_odkaz/test_ahmp_odkaz.py": [],
    "tests/arolsen/test_arolsen.py": [],
    "tests/aron/test_aron_link.py": [],
    "tests/brno/test_brno_encyklopedie.py": [],
    "tests/cintoriny/test_cintoriny.py": [],
    "tests/drobne/test_drobne.py": [],
    "tests/ebadatelna/test_ebadatelna.py": [],
    "tests/ged_import/test_ged_import.py": [],
    "tests/kontrola/test_cisla.py": ["skills/rodokmen/tools/kontrola.py"],
    "tests/kontrola/test_denik.py": [],
    "tests/kontrola/test_pohlavi.py": ["skills/rodokmen/tools/kontrola.py"],
    "tests/kontrola/test_retez.py": ["skills/rodokmen/tools/kontrola.py"],
    "tests/kramerius/test_kramerius.py": [],
    "tests/mapa/test_mapa.py": [],
    "tests/mauthausen/test_mauthausen.py": [],
    "tests/obeti/test_obeti.py": [],
    "tests/mapa/test_sloupce.py": ["skills/rodokmen/tools"],
    "tests/mista/test_mista.py": [],
    "tests/portafontium/test_amtsbuch.py": ["skills/rodokmen/tools"],
    "tests/portafontium/test_obec.py": ["skills/rodokmen/tools"],
    "tests/portafontium/test_scitani.py": ["skills/rodokmen/tools"],
    "tests/roky/test_roky.py": [],
    "tests/sdileni/test_sdileni.py": [],
    "tests/souhlas/test_souhlas.py": [],
    "tests/verze/test_verze.py": ["skills/rodokmen"],
    "tests/vyrez/test_kontrast.py": ["skills/rodokmen/tools"],
    "tests/web/test_apache.py": ["skills/rodokmen"],
    "tests/web/test_nginx.py": ["skills/rodokmen"],
    "tests/web/test_overit.py": ["skills/rodokmen"],
    "tests/web/test_ramecky.py": [],
    "tests/zayt/test_zayt.py": ["skills/rodokmen/tools"],
}
POTREBUJE_DOCKER = {"tests/web/test_apache.py", "tests/web/test_nginx.py"}
# Vše mimo tabulku jsou pytest soubory.


def main():
    vyber = sys.argv[1:]
    mam = lambda f: not vyber or any(v in f for v in vyber)
    pytest = sorted(os.path.relpath(f, ROOT).replace(os.sep, "/")
                    for f in glob.glob(os.path.join(ROOT, "tests", "*", "test_*.py")))
    pytest = [f for f in pytest if f not in SKRIPTY and mam(f)]
    nezname = [f for f in SKRIPTY if not os.path.exists(os.path.join(ROOT, f))]
    vysledky, preskoceno = [], []
    docker = shutil.which("docker") is not None
    for f in sorted(SKRIPTY) + pytest:
        if not mam(f):
            continue
        if f in POTREBUJE_DOCKER and not docker:
            preskoceno.append(f"{f} (chybí Docker)")
            continue
        if f in SKRIPTY:
            args = SKRIPTY[f]
            cmd = PY + ([f] + args if len(args) < 2 or args[0] != SLUSNE else args)
        else:
            cmd = PY + ["-m", "pytest", "-q", f]
        t = time.time()
        print(f"…    {f}", flush=True)   # který test právě běží, ať dlouhý nevypadá jako zaseknutý
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok = r.returncode == 0
        vysledky.append((f, ok))
        print(f"{'OK  ' if ok else 'FAIL'} {f} ({time.time() - t:.0f} s)", flush=True)
        if not ok:
            radky = (r.stdout + r.stderr).strip().splitlines()   # neúspěšné kontroly, ať jsou kdekoli, a konec výpisu
            print("\n".join("     " + l for l in [x for x in radky[:-15] if "CHYBA" in x][:15] + radky[-15:]), flush=True)
    for f in nezname:
        vysledky.append((f, False))
        print(f"FAIL {f} (soubor neexistuje)")
    selhalo = [f for f, ok in vysledky if not ok]
    print(f"\n== {len(vysledky) - len(selhalo)} z {len(vysledky)} souborů v pořádku"
          + (f", selhalo: {', '.join(selhalo)}" if selhalo else "")
          + (f", přeskočeno: {', '.join(preskoceno)}" if preskoceno else ""))
    sys.exit(1 if selhalo or not vysledky + preskoceno else 0)


if __name__ == "__main__":
    main()
