"""V1-Gleichheitstest (Paket V2, Unterpaket 2a).

Frage: Rechnet abm.py mit allen V2-Schaltern auf ihrem Standard noch *bitgleich* wie Version 1
(Git-Tag v1.0)?

Vorgehen (Live-Vergleich statt gespeicherter Zahlen):
  1. Aus dem Tag v1.0 werden abm.py und daten/szenario.json nach tests/_v1/ geholt
     (`git show v1.0:…`). tests/_v1/bevoelkerung zeigt per Symlink auf den echten Ordner.
  2. Beide Fassungen (alt = abm_v1, neu = abm) rechnen dieselben Szenarien R0, B1 und D1
     mit denselben Seeds auf derselben synthetischen Bevölkerung.
  3. Die Stundentabellen müssen mit `DataFrame.equals` gleich sein: gleiche Spalten, gleiche
     Werte bis aufs letzte Bit. Einmal mit 1 Prozess und einmal mit 8 Prozessen; außerdem
     muss 8 Prozesse = 1 Prozess gelten (Parallelisierung darf nichts ändern).

Warum live und nicht gegen gespeicherte CSVs? Die Bevölkerung wird in V2 neu gebaut (Pflegebedarf).
Ändert sie sich, ändern sich auch die V1-Zahlen – das ist kein Fehler von abm.py. Der Live-Vergleich
trennt genau das: Beide Fassungen bekommen dieselbe Bevölkerung, ein Unterschied kann nur aus dem
Modellcode kommen. Neue Spalten in der Ausgabe sind erlaubt, solange Schalter aus = keine neuen Spalten.

Aufruf:  .venv/bin/python tests/test_v1_gleichheit.py          (ca. 2 min)
         .venv/bin/python tests/test_v1_gleichheit.py --schnell (nur Gitter + 1 Prozess, ca. 20 s)
Exit-Code 0 = grün, 1 = rot.
"""
import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

ORDNER = Path(__file__).resolve().parent.parent
V1 = Path(__file__).resolve().parent / "_v1"
SZENARIEN = ["R0", "B1", "D1"]
LAEUFE = 4          # Seeds 0–3 = Replikate 1–4 (deckt auch den Replikat-Wechsel ab)


def v1_holen():
    """abm.py und szenario.json aus dem Tag v1.0 nach tests/_v1/ schreiben."""
    (V1 / "daten").mkdir(parents=True, exist_ok=True)
    for pfad in ["abm.py", "daten/szenario.json", "daten/parameter.json", "daten/personen_skalen.csv"]:
        inhalt = subprocess.run(["git", "show", f"v1.0:{pfad}"], cwd=ORDNER, check=True,
                                capture_output=True).stdout
        (V1 / pfad).write_bytes(inhalt)
    link = V1 / "bevoelkerung"
    if not link.exists():
        link.symlink_to(ORDNER / "bevoelkerung")


def modul(name, pfad):
    spec = importlib.util.spec_from_file_location(name, pfad)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m          # nötig, damit Pool-Prozesse (fork) die Funktionen finden
    spec.loader.exec_module(m)
    return m


def rechnen(m, prozesse, bevoelkerung=True):
    """Stundentabellen für R0, B1, D1 mit festen Seeds. param/personen sind die *aktuellen*
    Dateien für beide Fassungen (geändert werden soll nur der Modellcode, nicht die Eingaben)."""
    m.BEVOELKERUNG["prozesse"] = prozesse
    m.bevoelkerung_aktivieren(bevoelkerung)
    param, personen = m.lade()
    sz = {k: v["abm"] for k, v in m.szenarien_laden().items()}
    return {k: m.monte_carlo(param, personen, sz[k], laeufe=LAEUFE, seed=0) for k in SZENARIEN}


def vergleichen(titel, a, b):
    ok = True
    for k in SZENARIEN:
        gleich = a[k].equals(b[k])
        if not gleich:
            ok = False
            spalten = [c for c in a[k].columns if c not in b[k].columns or not a[k][c].equals(b[k][c])]
            print(f"  ROT  {titel} {k}: abweichende Spalten {spalten[:8]}")
        else:
            print(f"  grün {titel} {k}")
    return ok


def main():
    t0 = time.time()
    v1_holen()
    alt = modul("abm_v1", V1 / "abm.py")
    sys.path.insert(0, str(ORDNER))
    neu = modul("abm", ORDNER / "abm.py")
    ok = True
    # Gitter (2.500 Agenten): schnell, prüft den Kern ohne Bevölkerung
    ok &= vergleichen("Gitter, 1 Prozess:", rechnen(alt, 1, False), rechnen(neu, 1, False))
    if "--schnell" not in sys.argv:
        a1, n1 = rechnen(alt, 1), rechnen(neu, 1)
        ok &= vergleichen("Bevölkerung, 1 Prozess:", a1, n1)
        a8, n8 = rechnen(alt, 8), rechnen(neu, 8)
        ok &= vergleichen("Bevölkerung, 8 Prozesse:", a8, n8)
        ok &= vergleichen("neu 8 Prozesse = neu 1 Prozess:", n8, n1)
    print(f"V1-Gleichheitstest {'GRÜN' if ok else 'ROT'} ({time.time() - t0:.0f} s)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
