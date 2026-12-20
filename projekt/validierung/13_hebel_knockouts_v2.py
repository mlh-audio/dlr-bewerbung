"""Hebel und Mechanismus-Knockouts auf Modell Version 2 (Präreg V2 Teil 1, Abschnitt 7.3; beschreibend).

ALLE Werte sind SIMULIERT.
- Lagen wie Design A nach der Vorprüfung: R0 = {S: 1}; „alle an“ = K1, W, H, N, M, A, S (F gestrichen).
  Mit platzhalter_gruppen = 20 wie im Hauptlauf, damit die Grundzellen aus dem Cache kommen.
- Varianten: Basis; D1 Vorsorge nach BBK (bbk_vorsorge); D4 besonnene Bevölkerung (sozial_faktor 0,5);
  KO Netz aus (netz_v2 und komplexe_ansteckung aus: Warnweitergabe wieder über die 8 räumlichen Nachbarn,
  keine Netz-Hilfe und kein Nachsehen).
- Nicht gerechnet (Abweichung): KO „Mobilität gleich für alle“ und „Auskühlung gleich für alle“ – dafür gibt
  es in abm.py keinen Schalter, und abm.py bleibt eingefroren (Hashes der Registrierung). Die Auskühlung
  ist im Modell ohnehin nicht gruppenabhängig (tau gleichverteilt für alle, nur Heime × Faktor).
- Seeds 0–29 gepaart. Maße je Gruppe (Teil „alle“): Y1 in pp, Y2 in h, Y5c je 1.000.
Ausgabe: validierung/hebel_v2/hebel_ko_v2_effekte.csv (Effekt gegen Basis je Lage, Gruppe, Maß, 95-%-KI)
         validierung/hebel_v2/hebel_ko_v2_delta.csv (TE = alle an − R0 je Gruppe; ΔTE = TE_G1 − TE_Mitte je Variante)
Aufruf:  .venv/bin/python validierung/13_hebel_knockouts_v2.py [--schnell]
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent.parent
VAL = ORDNER / "validierung"
AUS = VAL / "hebel_v2"
sys.path.insert(0, str(ORDNER))
import abm  # noqa: E402

LAGEN = {"R0": {"S": 1}, "alle_an": {"K": 1, "W": 1, "H": 1, "N": 1, "M": 1, "A": 1, "S": 1}}
VARIANTEN = {"Basis": {}, "D1 Vorsorge nach BBK": {"bbk_vorsorge": True},
             "D4 besonnene Bevölkerung": {"sozial_faktor": 0.5},
             "KO Netz aus": {"netz_v2": False, "komplexe_ansteckung": False}}
GRUPPEN = ["stadt", "G1", "mitte", "G2", "G3", "G4"]
MASSE = ["Y1", "Y2", "Y5c"]
RNG = np.random.default_rng(20261220)


def ki(d, b=10_000):
    d = np.asarray(d, float)
    idx = RNG.integers(0, len(d), (b, len(d)))
    m = d[idx].mean(1)
    return d.mean(), np.quantile(m, 0.025), np.quantile(m, 0.975)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--schnell", action="store_true")
    args = ap.parse_args()
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(True, **basis["bevoelkerung"])
    param, personen = abm.lade()
    seeds = list(range(2 if args.schnell else 30))
    plan = []
    for lage, st in LAGEN.items():
        grund = {**abm.zelle_szenario(st, faktoren, basis), "platzhalter_gruppen": 20}
        for var, ueber in VARIANTEN.items():
            for s in seeds:
                plan.append({"seed": s, "szenario": {**grund, **ueber}, "lage": lage, "variante": var})
    t0 = time.time()
    print(f"Hebel/Knockouts V2: {len(plan)} Läufe", flush=True)
    _, gr, _ = abm.plan_rechnen(param, personen, plan)
    gr = gr[gr.teil == "alle"].copy()
    gr["Y1"] = gr["Y1"] * 100.0
    AUS.mkdir(exist_ok=True)
    endung = "_rauchtest" if args.schnell else ""
    tab = gr.pivot_table(index=["lage", "variante", "seed"], columns="gruppe", values=MASSE)

    eff = []
    for lage in LAGEN:
        b = tab.loc[(lage, "Basis")]
        for var in VARIANTEN:
            v = tab.loc[(lage, var)]
            for m in MASSE:
                for g in GRUPPEN:
                    if (m, g) not in v.columns:
                        continue
                    d = (v[(m, g)] - b[(m, g)]).dropna().to_numpy()
                    mw, lo, hi = ki(d) if var != "Basis" else (np.nan, np.nan, np.nan)
                    eff.append({"lage": lage, "variante": var, "gruppe": g, "mass": m,
                                "niveau": float(v[(m, g)].mean()), "effekt_gegen_basis": mw,
                                "ki_unten": lo, "ki_oben": hi, "laeufe": len(d)})
    pd.DataFrame(eff).to_csv(AUS / f"hebel_ko_v2_effekte{endung}.csv", index=False, float_format="%.4f")

    dl = []
    for var in VARIANTEN:
        r0, an = tab.loc[("R0", var)], tab.loc[("alle_an", var)]
        for m in MASSE:
            te = {g: (an[(m, g)] - r0[(m, g)]) for g in GRUPPEN if (m, g) in an.columns}
            for g, d in te.items():
                mw, lo, hi = ki(d.dropna())
                dl.append({"variante": var, "mass": m, "groesse": f"TE {g}", "wert": mw, "ki_unten": lo, "ki_oben": hi})
            mw, lo, hi = ki((te["G1"] - te["mitte"]).dropna())
            dl.append({"variante": var, "mass": m, "groesse": "ΔTE G1 − Mitte", "wert": mw, "ki_unten": lo, "ki_oben": hi})
    dlt = pd.DataFrame(dl)
    dlt.to_csv(AUS / f"hebel_ko_v2_delta{endung}.csv", index=False, float_format="%.4f")
    with pd.option_context("display.width", 200):
        e = pd.DataFrame(eff)
        print(e[e.gruppe.isin(["stadt", "G1"]) & (e.variante != "Basis")].round(3).to_string(index=False))
        print(dlt[dlt.groesse == "ΔTE G1 − Mitte"].round(3).to_string(index=False))
    print(f"Laufzeit {time.time() - t0:.0f} s. SIMULIERT.")


if __name__ == "__main__":
    main()
