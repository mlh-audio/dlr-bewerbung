"""
V2 – Gegenrechnung: Was ändert sich, wenn ein Einkauf den ganzen Haushalt versorgt?
==================================================================================

Im Modell hat jede Person einen eigenen Vorrat. Ein Einkauf füllt nur den Vorrat der Person auf,
die einkauft; Partner und Kinder im selben Haushalt gehen leer aus. Das ist eine Vereinfachung
(report/odd.md 4.7) und lässt Mehrpersonenhaushalte schlechter dastehen, als sie sind.

Dieses Skript rechnet das Gegenstück: Kauft ein Mitglied ein, bekommen alle anwesenden Mitglieder
dieselbe Menge an Essen und Wasser und verlassen die Schlange am Laden. Die Zusatzmenge wird NICHT
vom Ladenbestand abgezogen. Die Gegenrechnung ist deshalb eine Obergrenze des Effekts.

`abm.py` bleibt unverändert (registrierter Hash). Die Änderung wird nur im Speicher in den Quelltext
eingesetzt; passt die Stelle nicht mehr, bricht das Skript ab.

ALLE DATEN SIND SIMULIERT. Erkundend, nicht präregistriert.

Ausgabe: ergebnisse/v2_haushaltsvorrat.csv (Mittel, gepaarte Differenz, 95-%-Bootstrap-Intervall)
Starten: .venv/bin/python 15_v2_haushaltsvorrat.py [--schnell]
"""
import sys
import types
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

HIER = Path(__file__).resolve().parent
SCHNELL = "--schnell" in sys.argv
LAEUFE = 2 if SCHNELL else 30
GRUPPEN = ["stadt", "G1", "G2", "G3", "G4", "mitte"]

ANKER = '        vorrat[im_laden] += sz["nachkauf_tage"] * 24\n'
ZUSATZ = '''        if hh is not None and im_laden.any():
            _kauft = np.zeros(hh.max() + 1, bool); _kauft[hh[im_laden]] = True
            _mit = _kauft[hh] & ~im_laden & da & ~im_heim
            vorrat[_mit] += sz["nachkauf_tage"] * 24
            wasser[_mit] += sz["nachkauf_tage"] * 24
            wartet[_mit & (ziel == i_einkaufen)] = False
'''


def modell(geteilt):
    """abm.py laden, wahlweise mit geteiltem Einkauf (nur im Speicher)."""
    pfad = HIER / "abm.py"
    text = pfad.read_text(encoding="utf-8")
    if geteilt:
        if text.count(ANKER) != 1:
            raise SystemExit("abm.py hat sich geändert: Stelle für den geteilten Einkauf nicht eindeutig.")
        text = text.replace(ANKER, ANKER + ZUSATZ)
    name = "abm_haushalt" if geteilt else "abm_standard"
    m = types.ModuleType(name)
    m.__file__ = str(pfad)
    sys.modules[name] = m
    exec(compile(text, str(pfad), "exec"), m.__dict__)
    faktoren, basis = m.faktoren_laden()
    m.bevoelkerung_aktivieren(**basis["bevoelkerung"])
    param, personen = m.lade()
    lagen = {"R0": m.zelle_szenario({"S": 1}, faktoren, basis),
             "alle an": m.zelle_szenario({k: 1 for k in "KWHNMAS"}, faktoren, basis)}
    return m, param, personen, lagen


MODELLE = {}


def lauf(aufgabe):
    variante, lage, seed = aufgabe
    m, param, personen, lagen = MODELLE[variante]
    g = m.simuliere(param, personen, seed=seed, szenario=lagen[lage], gruppen_ausgabe=True)[1]
    g = g[(g.teil == "alle") & g.gruppe.isin(GRUPPEN)][["gruppe", "Y1", "Y2"]].copy()
    g["Y1"] *= 100
    return g.assign(variante=variante, lage=lage, seed=seed)


def main():
    sys.path.insert(0, str(HIER))
    for v in ("je Person", "je Haushalt"):
        MODELLE[v] = modell(v == "je Haushalt")
    aufgaben = [(v, lage, s) for s in range(LAEUFE) for lage in ("R0", "alle an") for v in MODELLE]
    with get_context("fork").Pool() as pool:
        d = pd.concat(pool.map(lauf, aufgaben, chunksize=1))
    rng = np.random.default_rng(2026)
    zeilen = []
    for (lage, gruppe), t in d.groupby(["lage", "gruppe"]):
        for mass in ("Y1", "Y2"):
            w = t.pivot(index="seed", columns="variante", values=mass)
            diff = (w["je Haushalt"] - w["je Person"]).to_numpy()
            boot = rng.choice(diff, (10_000, len(diff))).mean(1)
            zeilen.append({"lage": lage, "gruppe": gruppe, "mass": mass, "laeufe": len(diff),
                           "je_person": w["je Person"].mean(), "je_haushalt": w["je Haushalt"].mean(),
                           "differenz": diff.mean(), "ki_unten": np.quantile(boot, 0.025),
                           "ki_oben": np.quantile(boot, 0.975)})
    aus = pd.DataFrame(zeilen).round(3)
    ziel = HIER / "ergebnisse" / f"v2_haushaltsvorrat{'_rauchtest' if SCHNELL else ''}.csv"
    aus.to_csv(ziel, index=False)
    print(aus.to_string(index=False))
    print(f"geschrieben: {ziel.relative_to(HIER)}")


if __name__ == "__main__":
    main()
