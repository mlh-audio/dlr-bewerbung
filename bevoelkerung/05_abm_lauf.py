"""
BEVÖLKERUNG – SCHRITT 5: Echter ABM-Lauf mit der ganzen synthetischen Stadt (Zeit + Speicher)
============================================================================================

Lässt abm.simuliere() (unverändert) einmal mit allen 56.060 synthetischen Einwohnern von
Sankt Augustin laufen (Replikat 1, Standardszenario aus daten/szenario.json, einwohner_faktor
= 56.060 / 2.500) und zum Vergleich einmal mit dem gewohnten 50 × 50-Gitter (2.500 Agenten).
Gemessen werden:
  * Ladezeit (lade_fuer_abm: CSV lesen, Spender verbinden, k-nächste Nachbarn)
  * Laufzeit von simuliere()
  * Spitzen-Arbeitsspeicher des Prozesses (ru_maxrss; macOS: Bytes, Linux: KiB)
Ergebnis: daten/abm_lauf.json und eine kurze Kennzahl-Ausgabe.  Die Kennzahlen sind KEIN
Ergebnis über Sankt Augustin (alle Daten simuliert), sondern ein Funktions- und Lasttest.

Aufruf:  .venv/bin/python bevoelkerung/05_abm_lauf.py [--k 8] [--seed 1]
"""
import argparse
import json
import platform
import resource
import sys
import time
from pathlib import Path

import numpy as np

ORDNER = Path(__file__).resolve().parent
PROJEKT = ORDNER.parent
sys.path.insert(0, str(PROJEKT))
sys.path.insert(0, str(ORDNER))

import abm                      # noqa: E402  (nur lesen/aufrufen, nicht ändern)
import pandas as pd             # noqa: E402
from bevoelkerung import lade_fuer_abm   # noqa: E402


def spitzenspeicher_mb():
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss / 1e6 if platform.system() == "Darwin" else rss / 1e3


def kennzahlen(df):
    """Ein paar Kennzahlen aus der Stundentabelle (nur zum Plausibilisieren)."""
    out = {"stunden": int(len(df))}
    for c in ["anteil_los", "anteil_gewarnt", "anteil_ohne_vorrat", "anteil_abgereist"]:
        if c in df:
            out[f"{c}_ende"] = round(float(df[c].iloc[-1]), 4)
    for c in ["kritikalitaet_anlaufstelle", "kritikalitaet_einkaufen"]:
        if c in df:
            out[f"{c}_max"] = round(float(df[c].max()), 3)
    if "versorgungsgrad" in df:
        out["versorgungsgrad_min"] = round(float(df["versorgungsgrad"].min()), 4)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    param = json.loads((PROJEKT / "daten" / "parameter.json").read_text())
    personen = pd.read_csv(PROJEKT / "daten" / "personen_skalen.csv")
    erg = {"hinweis": "Lasttest mit simulierter Bevölkerung, keine Aussage über Sankt Augustin"}

    # Vergleich: Standardlauf 2.500 Agenten (Gitter)
    t = time.time()
    df_g = abm.simuliere(param, personen, szenario=None, seed=args.seed)
    erg["gitter_2500"] = {"laufzeit_s": round(time.time() - t, 1), **kennzahlen(df_g)}
    print(f"Gitter 2.500 Agenten: {erg['gitter_2500']['laufzeit_s']} s")

    # Ganze Stadt
    t = time.time()
    agenten, raum = lade_fuer_abm(1, k=args.k)
    t_laden = time.time() - t
    n = len(agenten)
    faktor = n / 2500
    print(f"Geladen: {n} Agenten, Nachbarn {raum['nachbarn'].shape}, {raum['mast'].max() + 1} Funkzellen "
          f"({t_laden:.1f} s)")
    t = time.time()
    df = abm.simuliere(param, None, szenario={"einwohner_faktor": faktor}, seed=args.seed,
                       raum=raum, agenten=agenten)
    t_lauf = time.time() - t
    erg["stadt"] = {"agenten": n, "k_nachbarn": args.k, "funkzellen": int(raum["mast"].max() + 1),
                    "einwohner_faktor": round(faktor, 4), "ladezeit_s": round(t_laden, 1),
                    "laufzeit_s": round(t_lauf, 1), **kennzahlen(df)}
    erg["spitzenspeicher_mb"] = round(spitzenspeicher_mb(), 0)
    erg["rechner"] = f"{platform.system()} {platform.machine()}, Python {platform.python_version()}"
    (ORDNER / "daten" / "abm_lauf.json").write_text(json.dumps(erg, indent=1, ensure_ascii=False))
    print(json.dumps(erg, indent=1, ensure_ascii=False))
    assert np.isfinite(df.select_dtypes("number").to_numpy(float)).any()


if __name__ == "__main__":
    main()
