"""Puls-/Hysterese-Test am Leuchtturm auf Modell Version 2 (Präreg V2 Teil 1, Abschnitt 9: „Puls-Test
auf V2, Kältewelle ergänzt“). Methode und Kriterien wie validierung/04_hysterese.py (V1, 17.12.2026).

ALLE Werte sind SIMULIERT (synthetische Bevölkerung, Modell V2).
- Ab Stunde 24 fällt der Leuchtturm 6 h aus (Kapazität 0), danach normal. Vergleich mit dem Lauf
  ohne Puls bei gleichem Seed (Common Random Numbers) und über die Mittelwerte der Seeds.
- Lagen: R0 (Design A, S = 1) und R0 + Kältewelle (K = 1, S = 1).
- Stufen: sozialer Faktor 0,5 / 1 / 2 / 3 und „sozial 2, halbe Leuchtturm-Kapazität“
  (halbe V2-Grundkapazität statt des V1-Werts 6,5).
- 10 Seeds (3000–3009): 2 Lagen × 5 Stufen × 2 (Puls ja/nein) × 10 = 200 Läufe.
Technik: Der Puls wird nur hier eingebaut (abm.kapazitaet_effektiv ersetzt, Schalter "_puls" im
Szenario, dafür in abm.STANDARD_SZENARIO nur im Speicher ergänzt). abm.py bleibt unverändert.
Ergebnis-Cache aus, damit Puls-Läufe nie mit normalen Läufen verwechselt werden.
Aufruf: .venv/bin/python validierung/12_hysterese_v2.py [--schnell]
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

VAL = Path(__file__).resolve().parent
sys.path.insert(0, str(VAL))
import gemeinsam  # noqa: E402

abm = gemeinsam.abm
PULS_START, PULS_DAUER = 24, 6
PULS_ENDE = PULS_START + PULS_DAUER
FENSTER = 12
_ORIGINAL = abm.kapazitaet_effektiv
abm.STANDARD_SZENARIO.setdefault("_puls", False)
abm.CACHE["aus"] = True


def kapazitaet_mit_puls(sz, a, h):
    if sz.get("_puls") and a == "anlaufstelle" and PULS_START <= h < PULS_ENDE:
        return 0
    return _ORIGINAL(sz, a, h)


abm.kapazitaet_effektiv = kapazitaet_mit_puls     # vor dem Start der Prozesse (fork)

SPALTEN = ["stunde", "schlange_anlaufstelle", "kritikalitaet_anlaufstelle", "kapazitaet_eff_anlaufstelle",
           "versorgungsgrad", "je_luecke_lang", "je_anlaufstelle"]


def auswerten(verlauf):
    zeilen = []
    for (lage, name, s), g in verlauf.groupby(["lage", "stufe", "seed"]):
        ohne = g[~g.puls].set_index("stunde")
        mit = g[g.puls].set_index("stunde")
        d_s = (mit.schlange_anlaufstelle - ohne.schlange_anlaufstelle).abs()
        d_k = (mit.kritikalitaet_anlaufstelle - ohne.kritikalitaet_anlaufstelle).abs()
        ok = (d_s <= max(0.1 * ohne.schlange_anlaufstelle.max(), 5)) & (d_k < 0.1)
        rueck = np.nan
        for h in d_s.index[d_s.index >= PULS_ENDE]:
            if ok.loc[h:].all():
                rueck = h - PULS_ENDE
                break
        zeilen.append({"lage": lage, "stufe": name, "seed": s,
                       "schlange_spitze_puls": mit.schlange_anlaufstelle.loc[PULS_START:PULS_ENDE].max(),
                       "schlange_spitze_ohne": ohne.schlange_anlaufstelle.max(),
                       "rueckkehr_stunden": rueck,
                       "zurueck_binnen_12h": bool(rueck <= FENSTER) if not np.isnan(rueck) else False,
                       "diff_luecke_lang_72h": float(mit.je_luecke_lang.iloc[-1] - ohne.je_luecke_lang.iloc[-1]),
                       "diff_versorgungsgrad_mittel": float(mit.versorgungsgrad.mean() - ohne.versorgungsgrad.mean())})
    tab = pd.DataFrame(zeilen)
    zus = tab.groupby(["lage", "stufe"]).agg(rueckkehr_median=("rueckkehr_stunden", "median"),
                                             rueckkehr_max=("rueckkehr_stunden", "max"),
                                             anteil_zurueck=("zurueck_binnen_12h", "mean"),
                                             spitze_puls=("schlange_spitze_puls", "mean"),
                                             spitze_ohne=("schlange_spitze_ohne", "mean"),
                                             diff_luecke=("diff_luecke_lang_72h", "mean"))
    ens = []
    for (lage, name), g in verlauf.groupby(["lage", "stufe"]):
        m = g.groupby(["puls", "stunde"])[["schlange_anlaufstelle", "kritikalitaet_anlaufstelle"]].mean()
        ohne, mit = m.loc[False], m.loc[True]
        d_s = (mit.schlange_anlaufstelle - ohne.schlange_anlaufstelle).abs()
        d_k = (mit.kritikalitaet_anlaufstelle - ohne.kritikalitaet_anlaufstelle).abs()
        ok = (d_s <= max(0.1 * ohne.schlange_anlaufstelle.max(), 2)) & (d_k < 0.1)
        rueck = np.nan
        for h in d_s.index[d_s.index >= PULS_ENDE]:
            if ok.loc[h:].all():
                rueck = h - PULS_ENDE
                break
        ens.append({"lage": lage, "stufe": name, "rueckkehr_mittelwerte_h": rueck,
                    "k_diff_max_nach_fenster": float(d_k.loc[PULS_ENDE + FENSTER:].max())})
    return tab, zus.join(pd.DataFrame(ens).set_index(["lage", "stufe"]))


def abbildung(verlauf, pfad):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lagen = list(dict.fromkeys(verlauf.lage))
    fig, axs = plt.subplots(1, len(lagen), figsize=(6 * len(lagen), 4), sharey=True)
    axs = np.atleast_1d(axs)
    for ax, lage in zip(axs, lagen):
        g = verlauf[(verlauf.lage == lage) & (verlauf.stufe.isin(["sozial 1", "sozial 3"]))]
        m = g.groupby(["stufe", "puls", "stunde"]).schlange_anlaufstelle.mean()
        for (stufe, puls), farbe in [(("sozial 1", False), "#9aa5b1"), (("sozial 1", True), "#1f6feb"),
                                     (("sozial 3", False), "#c9a27e"), (("sozial 3", True), "#d1495b")]:
            s = m.loc[(stufe, puls)]
            ax.plot(s.index, s.values, color=farbe, lw=2 if puls else 1.2, ls="-" if puls else "--",
                    label=f"{stufe}, {'mit' if puls else 'ohne'} 6-h-Ausfall")
        ax.axvspan(PULS_START, PULS_ENDE, color="#eeeeee", zorder=0)
        ax.set_title({"R0": "Grundszenario", "R0_kaelte": "mit Kältewelle"}.get(lage, lage))
        ax.set_xlabel("Stunde")
    axs[0].set_ylabel("Schlange am Leuchtturm (Personen, Mittel über Seeds)")
    axs[0].legend(fontsize=8)
    fig.suptitle("Stoßtest am Leuchtturm (Modell V2): kehrt die Schlange nach dem Ausfall zurück?")
    fig.text(0.01, 0.01, "SIMULIERT. Synthetische Bevölkerung Sankt Augustin, 10 Seeds je Linie.", fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(pfad, dpi=150)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--schnell", action="store_true")
    args = ap.parse_args()
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(True, **basis.get("bevoelkerung", {}))
    lagen = {"R0": abm.zelle_szenario({"S": 1}, faktoren, basis),
             "R0_kaelte": abm.zelle_szenario({"K": 1, "S": 1}, faktoren, basis)}
    seeds = range(3000, 3002 if args.schnell else 3010)
    plan = []
    for lage, grund in lagen.items():
        kap = abm.szenario_zusammenbauen(grund)["kapazitaet"]["anlaufstelle"]
        stufen = [("sozial 0,5", {"sozial_faktor": 0.5}), ("sozial 1", {"sozial_faktor": 1.0}),
                  ("sozial 2", {"sozial_faktor": 2.0}), ("sozial 3", {"sozial_faktor": 3.0}),
                  ("sozial 2, halbe Kapazität", {"sozial_faktor": 2.0,
                                                 "kapazitaet": {**grund.get("kapazitaet", {}), "anlaufstelle": kap / 2}})]
        for name, ueber in stufen:
            for puls in (False, True):
                for s in seeds:
                    plan.append({"seed": s, "szenario": {**grund, **ueber, "_puls": puls}, "verlauf": True,
                                 "lage": lage, "stufe": name, "puls": puls})
    t0 = time.time()
    print(f"Puls-Test V2: {len(plan)} Läufe", flush=True)
    _, _, verl = abm.plan_rechnen(gemeinsam.PARAM, gemeinsam.PERSONEN, plan)
    teile = []
    for i, a in enumerate(plan):
        t = verl[i][SPALTEN].copy()
        t["lage"], t["stufe"], t["puls"], t["seed"] = a["lage"], a["stufe"], a["puls"], a["seed"]
        teile.append(t)
    verlauf = pd.concat(teile, ignore_index=True)
    endung = "_rauchtest" if args.schnell else ""
    verlauf.to_csv(VAL / f"hysterese_v2_verlauf{endung}.csv", index=False)
    tab, zus = auswerten(verlauf)
    tab.to_csv(VAL / f"hysterese_v2{endung}.csv", index=False)
    zus.to_csv(VAL / f"hysterese_v2_zusammenfassung{endung}.csv")
    print(zus.round(3).to_string())
    abbildung(verlauf, VAL / f"V4_hysterese_v2{endung}.png")
    print(f"Laufzeit {time.time() - t0:.0f} s. SIMULIERT.")


if __name__ == "__main__":
    main()
