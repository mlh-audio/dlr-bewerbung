"""Zwei registrierte Zusatzauswertungen zu Design A, nachgeholt am 26.12.2026.
ALLE DATEN SIMULIERT. Erkundend; die Entscheidungen zu H-A1 und H-A2 bleiben die aus Skript 07.

  1. g1_inkl_gu (Teil 1, Abschnitt 6.3): H-A1 und H-A2 mit Alleinlebenden ab 75 einschließlich der
     Menschen in Gemeinschaftsunterkünften. Diese Gruppe fehlt in den versiegelten Rohläufen.
  2. n_isoliert 0 / 0,25 / 0,5 (Teil 1, Abschnitt 8): Gewicht der Nachbarschaftskontakte von Haushalten
     ohne Familie und Bekannte in der Stadt. 0 = keine Kontakte, 1 = wie alle anderen.

Je Variante acht Zellen (R0, sechs Störungen einzeln, alle an; Winter-Kopplungen an, Kältestufe 1) × 30
gepaarte Läufe mit den Seeds von Design A. Nur die Gruppenspalten bzw. das Netz werden im Speicher
getauscht, abm.py bleibt unverändert. Ohne Campus-File rechnet der Ersatz-Seed.

Maß: Δ = IC_G1 − IC_Mitte mit IC = (alle an − R0) − Summe der sechs Einzeleffekte, Bootstrap-Intervall
98,75 % wie in Skript 07; dazu Y1 und Y2 je Gruppe in R0 und „alle an“.

Ausgabe: validierung/designA/zusatz_compound.csv, zusatz_gruppen.csv
Aufruf:  .venv/bin/python validierung/15_zusatzlaeufe_v2.py [--schnell]
"""
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

VAL = Path(__file__).resolve().parent
sys.path.insert(0, str(VAL.parent))
import abm  # noqa: E402

SCHNELL = "--schnell" in sys.argv
LAEUFE = 2 if SCHNELL else 30
STOERUNGEN = "KWHNMA"
ZELLEN = {"R0": {"S": 1}, **{k: {"S": 1, k: 1} for k in STOERUNGEN},
          "alle an": {k: 1 for k in STOERUNGEN + "S"}}
# Name: (n_isoliert, G1 einschließlich Gemeinschaftsunterkünften)
VARIANTEN = {"wie Design A": (0.25, False), "G1 mit Heimen": (0.25, True),
             "n_isoliert 0": (0.0, False), "n_isoliert 0,5": (0.5, False)}
GRUPPEN = ["stadt", "G1", "mitte"]
DELTA = {"Y1": 2.0, "Y2": 4.61}
GLOBAL = {}

# Zusätzliche Gruppe G1_GU nur für die Ausgabe; das Verhalten im Lauf hängt nicht an den Gruppen.
_gruppen_bilden = abm.gruppen_bilden
abm.gruppen_bilden = lambda ag, replikat=None: {**_gruppen_bilden(ag, replikat),
                                                "G1_GU": ag["g1_inkl_gu"].to_numpy() == 1}


def lauf(aufgabe):
    seed, zelle, n_iso = aufgabe
    abm.BEVOELKERUNG["lader"]["n_isoliert"] = n_iso
    g = abm.simuliere(GLOBAL["param"], GLOBAL["personen"], seed=seed,
                      szenario=GLOBAL["szenario"][zelle], gruppen_ausgabe=True)[1]
    g = g[(g.teil == "alle") & g.gruppe.isin(GRUPPEN + ["G1_GU"])][["gruppe", "n", "Y1", "Y2"]].copy()
    g["Y1"] *= 100
    zeilen = []
    for name, (n, mit_heimen) in VARIANTEN.items():
        if n == n_iso:
            t = g[g.gruppe != ("G1" if mit_heimen else "G1_GU")].replace({"gruppe": {"G1_GU": "G1"}})
            zeilen.append(t.assign(variante=name, zelle=zelle, seed=seed))
    return pd.concat(zeilen)


def main():
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(**basis["bevoelkerung"])
    GLOBAL["param"], GLOBAL["personen"] = abm.lade()
    GLOBAL["szenario"] = {k: abm.zelle_szenario(v, faktoren, basis) for k, v in ZELLEN.items()}
    aufgaben = [(s, z, n) for s in range(LAEUFE) for n in (0.25, 0.0, 0.5) for z in ZELLEN]
    with get_context("fork").Pool(maxtasksperchild=24) as pool:
        d = pd.concat(pool.map(lauf, aufgaben, chunksize=8))
    print("Es rechnet:", abm.bevoelkerung_beschreibung() if abm.bevoelkerung_laden(1) else "Gitter")

    rng = np.random.default_rng(2026)
    compound = []
    for name in VARIANTEN:
        for mass, delta in DELTA.items():
            w = d[d.variante == name].pivot(index=["gruppe", "seed"], columns="zelle", values=mass)
            ic = w["alle an"] - w["R0"] - w[list(STOERUNGEN)].sub(w["R0"], axis=0).sum(axis=1)
            diff = (ic["G1"] - ic["mitte"]).to_numpy()
            boot = rng.choice(diff, (10_000, len(diff))).mean(1)
            lo, hi = np.quantile(boot, [0.00625, 0.99375])
            compound.append({"variante": name, "mass": mass, "laeufe": len(diff), "ic_g1": ic["G1"].mean(),
                             "ic_mitte": ic["mitte"].mean(), "delta_ic": diff.mean(), "ki_unten": lo,
                             "ki_oben": hi, "mindestrelevanz": delta,
                             "lage_im_band": "ganz in ±δ" if -delta < lo and hi < delta
                             else "ganz über δ" if lo > delta else "unklar"})
    compound = pd.DataFrame(compound).round(3)
    gruppen = (d[d.zelle.isin(["R0", "alle an"])].groupby(["variante", "zelle", "gruppe"], sort=False)
               [["n", "Y1", "Y2"]].mean().round(3).reset_index())
    endung = "_rauchtest" if SCHNELL else ""
    ziel = VAL / "designA"
    compound.to_csv(ziel / f"zusatz_compound{endung}.csv", index=False)
    gruppen.to_csv(ziel / f"zusatz_gruppen{endung}.csv", index=False)
    print(compound.to_string(index=False)); print(gruppen.to_string(index=False))


if __name__ == "__main__":
    main()
