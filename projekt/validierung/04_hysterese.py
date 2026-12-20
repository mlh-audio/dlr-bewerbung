"""Punkt 5c: Hysterese-/Puls-Test am Leuchtturm (report/kipppunkte_methodik.md, Abschnitt 2).

ALLE Werte sind SIMULIERT (simulierte Befragte, synthetische Bevölkerung).

Frage: Ist die Überlast am Leuchtturm ein echter Kipppunkt (das System springt in einen
zweiten, selbsterhaltenden Zustand und kommt nicht von allein zurück = Hysterese) oder eine
Überlastschwelle (nach einer Störung kehrt es auf den alten Verlauf zurück)?

Warum kein klassischer Hin- und Rücklauf? Jeder Lauf von abm.simuliere startet neu; ein
Endzustand lässt sich nicht als Startzustand des nächsten Laufs übergeben. Darum der
Puls-Test aus Abschnitt 2, Punkt 3:
  * Ab Stunde 24 fällt der Leuchtturm 6 h aus (Kapazität 0, z. B. Aggregat defekt), danach
    arbeitet er wieder normal. Die Nachfrage staut sich in dieser Zeit.
  * Vergleich mit dem Lauf OHNE Puls bei gleichem Seed (Common Random Numbers).
  * Für sozialen Faktor 0,5 / 1 / 2 / 3 (Kontrollparameter der Kipppunkt-Analyse) und
    zusätzlich mit halber Leuchtturm-Kapazität (näher an der Schwelle).
Kriterium (präregistriert): Kehren Schlange und Kritikalität binnen 12 h nach Pulsende auf
den Verlauf ohne Puls zurück (Schlange: Abstand < 10 % der Spitze ohne Puls, mindestens 5
Personen; K-Differenz < 0,1), ist das System dort monostabil -> "Überlastschwelle". Bleibt
die Abweichung bis Stunde 72 oder wächst sie mit dem sozialen Faktor -> Hinweis auf
Selbstverstärkung.

Technik: Der Puls wird NUR in diesem Skript eingebaut, indem abm.kapazitaet_effektiv für den
Lauf ersetzt wird ("monkeypatching"). abm.py selbst bleibt unverändert.

Ausgabe: validierung/hysterese.csv, hysterese_verlauf.csv, V4_hysterese.png
Aufruf:  .venv/bin/python validierung/04_hysterese.py      (5 × 2 × 2 × 10 = 200 Läufe)
"""
import time

import numpy as np
import pandas as pd

import gemeinsam
from gemeinsam import VAL, argumente, modus_setzen, viele_laeufe, fussnote

abm = gemeinsam.abm
PULS_START, PULS_DAUER = 24, 6
PULS_ENDE = PULS_START + PULS_DAUER
FENSTER = 12                                  # so viele Stunden hat das System zur Rückkehr
_ORIGINAL = abm.kapazitaet_effektiv
_PULS = {"an": False}


def kapazitaet_mit_puls(sz, a, h):
    """Wie abm.kapazitaet_effektiv, nur während des Pulses ist der Leuchtturm zu (Kapazität 0)."""
    if _PULS["an"] and a == "anlaufstelle" and PULS_START <= h < PULS_ENDE:
        return 0
    return _ORIGINAL(sz, a, h)


abm.kapazitaet_effektiv = kapazitaet_mit_puls     # gilt auch in den (per fork) gestarteten Prozessen


def lauf_puls(aufgabe):
    szenario, puls, seed, kennung = aufgabe
    _PULS["an"] = puls
    try:
        return gemeinsam.lauf((szenario, None, seed, kennung))
    finally:
        _PULS["an"] = False


def main():
    ap = argumente(__doc__)
    args = ap.parse_args()
    text = modus_setzen(args)
    seeds = range(3) if args.schnell else range(10)
    stufen = [("sozial 0,5", {"sozial_faktor": 0.5}), ("sozial 1", {"sozial_faktor": 1.0}),
              ("sozial 2", {"sozial_faktor": 2.0}), ("sozial 3", {"sozial_faktor": 3.0}),
              ("sozial 2, halbe Kapazität", {"sozial_faktor": 2.0, "kapazitaet": {"anlaufstelle": 6.5}})]
    aufgaben = [(sz, puls, 3000 + s, (name, puls, s)) for name, sz in stufen
                for puls in (False, True) for s in seeds]
    t0 = time.time()
    print(f"{len(aufgaben)} Läufe ({text}) …")
    ergebnisse = abm.parallel(lauf_puls, aufgaben, [a[2] for a in aufgaben])
    print(f"fertig nach {time.time() - t0:.0f} s")

    verlauf = []
    for (name, puls, s), df, n in ergebnisse:
        t = df[["stunde", "schlange_anlaufstelle", "kritikalitaet_anlaufstelle", "kapazitaet_eff_anlaufstelle",
                "versorgungsgrad", "je_luecke_lang", "je_anlaufstelle"]].copy()
        t["stufe"], t["puls"], t["seed"] = name, puls, s
        verlauf.append(t)
    verlauf = pd.concat(verlauf, ignore_index=True)
    endung = "_rauchtest" if (args.schnell or args.gitter) else ""
    verlauf.to_csv(VAL / f"hysterese_verlauf{endung}.csv", index=False)

    zeilen = []
    for (name, s), g in verlauf.groupby(["stufe", "seed"]):
        ohne = g[~g.puls].set_index("stunde")
        mit = g[g.puls].set_index("stunde")
        d_schlange = (mit.schlange_anlaufstelle - ohne.schlange_anlaufstelle).abs()
        d_k = (mit.kritikalitaet_anlaufstelle - ohne.kritikalitaet_anlaufstelle).abs()
        grenze_s = max(0.1 * ohne.schlange_anlaufstelle.max(), 5)
        nach = d_schlange.index >= PULS_ENDE
        ok = (d_schlange <= grenze_s) & (d_k < 0.1)
        # erste Stunde nach Pulsende, ab der der Abstand dauerhaft klein bleibt
        rueck = np.nan
        for h in d_schlange.index[nach]:
            if ok.loc[h:].all():
                rueck = h - PULS_ENDE
                break
        zeilen.append({"stufe": name, "seed": s,
                       "schlange_spitze_puls": mit.schlange_anlaufstelle.loc[PULS_START:PULS_ENDE].max(),
                       "schlange_spitze_ohne": ohne.schlange_anlaufstelle.max(),
                       "rueckkehr_stunden": rueck, "zurueck_binnen_12h": bool(rueck <= FENSTER) if not np.isnan(rueck) else False,
                       "diff_luecke_lang_72h": float(mit.je_luecke_lang.iloc[-1] - ohne.je_luecke_lang.iloc[-1]),
                       "diff_nutzer_72h": float(mit.je_anlaufstelle.iloc[-1] - ohne.je_anlaufstelle.iloc[-1]),
                       "diff_versorgungsgrad_mittel": float(mit.versorgungsgrad.mean() - ohne.versorgungsgrad.mean())})
    tab = pd.DataFrame(zeilen)
    tab.to_csv(VAL / f"hysterese{endung}.csv", index=False)
    zus = tab.groupby("stufe").agg(rueckkehr_median=("rueckkehr_stunden", "median"),
                                   rueckkehr_max=("rueckkehr_stunden", "max"),
                                   anteil_zurueck=("zurueck_binnen_12h", "mean"),
                                   spitze_puls=("schlange_spitze_puls", "mean"),
                                   diff_luecke=("diff_luecke_lang_72h", "mean"),
                                   diff_nutzer=("diff_nutzer_72h", "mean"))
    # Zweites Kriterium (Abweichung von der Präregistrierung, siehe report/validierung.md,
    # Teil 3): Vergleich der MITTELWERTE über die Seeds. Grund: Mit gleichem Seed laufen die
    # Zufallszahlen nach dem Puls trotzdem auseinander (andere Agenten ziehen andere Zahlen),
    # so dass einzelne Läufe auch ohne jede Selbstverstärkung dauerhaft verschieden bleiben.
    ens = []
    for name, g in verlauf.groupby("stufe"):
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
        ens.append({"stufe": name, "rueckkehr_mittelwerte_h": rueck,
                    "k_diff_max_nach_fenster": float(d_k.loc[PULS_ENDE + FENSTER:].max())})
    zus = zus.join(pd.DataFrame(ens).set_index("stufe"))
    zus.to_csv(VAL / f"hysterese_zusammenfassung{endung}.csv")
    print(zus.round(4).to_string())
    abbildung(verlauf, zus, VAL / f"V4_hysterese{endung}.png", text)


def abbildung(verlauf, zus, pfad, text):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    stufen = list(dict.fromkeys(verlauf.stufe))
    fig, achsen = plt.subplots(1, len(stufen), figsize=(3.6 * len(stufen), 3.6), sharey=False)
    for ax, st in zip(achsen, stufen):
        g = verlauf[verlauf.stufe == st].groupby(["puls", "stunde"])["schlange_anlaufstelle"].mean()
        ax.axvspan(PULS_START, PULS_ENDE, color="#ffcdd2", alpha=0.6, lw=0)
        ax.axvspan(PULS_ENDE, PULS_ENDE + FENSTER, color="#eeeeee", alpha=0.6, lw=0)
        ax.plot(g.loc[False].index, g.loc[False].values, color="#4a6fa5", label="ohne Puls")
        ax.plot(g.loc[True].index, g.loc[True].values, color="#c62828", ls="--", label="mit Puls")
        z = zus.loc[st]
        ax.set_title(f"{st}\nMittel zurück nach {z.rueckkehr_mittelwerte_h:.0f} h; einzeln: {z.anteil_zurueck:.0%} der Seeds", fontsize=8)
        ax.set_xlabel("Stunde", fontsize=7)
        ax.tick_params(labelsize=7)
    achsen[0].set_ylabel("Schlange am Leuchtturm (Personen, Mittel)", fontsize=7)
    achsen[0].legend(fontsize=7)
    fig.suptitle("Puls-Test: Leuchtturm 6 h zu (rot) – kehrt die Schlange zurück (grau = 12-h-Fenster)?", fontsize=10)
    fig.text(0.01, 0.005, fussnote(text), fontsize=7)
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    fig.savefig(pfad, dpi=150)
    plt.close(fig)
    print("Abbildung:", pfad)


if __name__ == "__main__":
    main()
