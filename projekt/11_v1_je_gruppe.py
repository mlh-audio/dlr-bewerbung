"""Paket V2, Unterpaket 2a: Version-1-Kernzahlen je Gruppe, Mast-Vergleich und Zeitmessung.

ALLE DATEN SIND SIMULIERT. Das Modell ist ein Lern- und Demonstrationsmodell.

Was das Skript zeigt
--------------------
1. V1-Kernzahlen erstmals je Gruppe ("Wer ist schon heute am Rand betroffen?").
   Das Modell bleibt Version 1 (alle V2-Schalter aus, bitgleich zu v1.0), nur die Ausgabe ist neu:
   je Gruppe G1–G4 und Mitte die Maße Y1–Y5 (Definitionen in abm.gruppen_kennzahlen).
     G1 alleinlebend ab 75 in Privathaushalten (Hauptgruppe)   G2 Pflegebedarf
     G3 ohne Auto                                              G4 Haushalt mit Kind unter 6
     Mitte = in keiner Gruppe
   Die Gruppen kommen aus bevoelkerung.lade_gruppen() (V2-Datei, gleiche Personen wie in V1).
   Seeds 0–29 laufen über alle 20 Replikate, die Unsicherheit der Synthese steckt also in den
   Intervallen. (Erster Lauf am 19.12. nur auf Replikat 1, weil die V2-Dateien noch fehlten.)
2. Mast-Sensitivität: 38 schematische Masten (V1) gegen 22 Masten aus der EMF-Zählung der
   Bundesnetzagentur je 1-km-Zelle (öffentliche Variante), ohne und mit Redundanz
   (mast_redundanz: Zelle mit k Standorten läuft, wenn mindestens einer läuft).
3. Zeitmessung: Sekunden je Lauf (1 Prozess und 8 Prozesse) und Speicher je Prozess.

Gepaarte Vergleiche: Gleicher Seed = gleiche Zufallszahlen und gleiches Replikat (Common Random
Numbers). Unterschiede werden als gepaarte Differenz mit 95-%-Bootstrap-Intervall berichtet,
dazu der Monte-Carlo-Standardfehler (MCSE = SD der Differenzen / √Läufe). Keine p-Werte.

Ausgaben (ergebnisse/):
  v1_gruppen_laeufe.csv      je Lauf × Szenario × Gruppe × Teil (Einzelläufe)
  v1_gruppen_kennzahlen.csv  Mittel und 95-%-Intervall je Szenario × Gruppe
  v1_gruppen_kontraste.csv   G1 − Mitte je Szenario (gepaart, KI, MCSE)
  mast_vergleich.csv         emf_1km (aus/an) − schematisch je Gruppe (gepaart)
  zeitmessung_2a.json        s je Lauf, MB je Prozess
  24_v1_je_gruppe.png        Abbildung

Aufruf: .venv/bin/python 11_v1_je_gruppe.py   (ca. 8 min auf 8 Kernen beim ersten Mal)
        mit --schnell: 3 Läufe je Szenario, Ausgaben als *_rauchtest-Dateien
"""
import json
import resource
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import abm

ERG = Path(__file__).parent / "ergebnisse"
SCHNELL = "--schnell" in sys.argv                 # Rauchtest mit wenigen Läufen
LAEUFE = 3 if SCHNELL else 30
SEEDS = list(range(LAEUFE))                      # Seed s → Replikat s mod 20 + 1 (alle 20 Replikate)
SZENARIEN = ["R0", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "D1", "D2", "D3", "D4", "X1"]
MAST_SZENARIEN = ["R0", "B1", "C3"]
GRUPPEN = ["stadt", "G1", "G2", "G3", "G4", "mitte"]
MASSE = ["Y1", "Y2", "Y3", "Y4", "Y5b"]
NAMEN_MASSE = {"Y1": "Y1 schwere Mehrfach-Deprivation (Anteil)", "Y2": "Y2 Mangel-Stunden je Person",
               "Y3": "Y3 Versorgungsverlust (h)", "Y4": "Y4 Schutzverlust (h)",
               "Y5b": "Y5b Stunden mit offenem Akutfall je 1.000"}
RNG = np.random.default_rng(2026)


def aus(name):
    """Ausgabepfad; mit --schnell als *_rauchtest-Datei, damit berichtete Ergebnisse unverändert bleiben."""
    p = ERG / name
    return p.with_name(f"{p.stem}_rauchtest{p.suffix}") if SCHNELL else p


def ki(x, b=2000):
    """Mittel und 95-%-Bootstrap-Intervall (Perzentil) über Läufe."""
    x = np.asarray(x, float)
    boot = RNG.choice(x, (b, len(x))).mean(1)
    return x.mean(), np.quantile(boot, 0.025), np.quantile(boot, 0.975)


def gepaart(a, b):
    """Gepaarte Differenz a − b (gleiche Seeds): Mittel, 95-%-KI, MCSE."""
    d = np.asarray(a, float) - np.asarray(b, float)
    m, lo, hi = ki(d)
    return {"diff": m, "ki_unten": lo, "ki_oben": hi, "mcse": d.std(ddof=1) / np.sqrt(len(d))}


def main():
    t_start = time.time()
    abm.bevoelkerung_aktivieren()
    param, personen = abm.lade()
    sz = abm.szenarien_laden()
    if abm.bevoelkerung_laden(1) is None:
        sys.exit("Keine synthetische Bevölkerung – dieses Skript braucht sie (kein Gitter für Zahlen).")

    # --- 3 Zeitmessung (vorab, ohne Cache) -------------------------------------------------
    abm.CACHE["aus"] = True
    t = time.time()
    for s in SEEDS[:3]:
        abm.simuliere(param, personen, sz["R0"]["abm"], seed=s, gruppen_ausgabe=True)
    s_ein_kern = (time.time() - t) / 3
    t = time.time()
    abm.plan_rechnen(param, personen, [{"seed": s, "szenario": sz["R0"]["abm"]} for s in SEEDS[:16]],
                     fortschritt=False)
    s_acht = (time.time() - t) / 16
    abm.CACHE["aus"] = False
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024)

    # --- 1 V1 je Gruppe -------------------------------------------------------------------
    aufgaben = [{"szenario_id": k, "lauf": i, "seed": s, "szenario": sz[k]["abm"]}
                for k in SZENARIEN for i, s in enumerate(SEEDS)]
    kz, gr, _ = abm.plan_rechnen(param, personen, aufgaben)
    gr = gr.assign(mast="schematisch")
    gr.to_csv(aus("v1_gruppen_laeufe.csv"), index=False)

    zeilen = []
    for (k, g, teil), x in gr.groupby(["szenario_id", "gruppe", "teil"], sort=False):
        z = {"szenario": k, "gruppe": g, "teil": teil, "n_personen": int(x.n.iloc[0])}
        for m in MASSE:
            if x[m].notna().all():
                z[m], z[m + "_lo"], z[m + "_hi"] = ki(x[m])
        zeilen.append(z)
    tab = pd.DataFrame(zeilen)
    tab.round(5).to_csv(aus("v1_gruppen_kennzahlen.csv"), index=False)

    kontraste = []
    for k in SZENARIEN:
        x = gr[(gr.szenario_id == k) & (gr.teil == "alle")]
        for g in ["G1", "G2", "G3", "G4"]:
            a = x[x.gruppe == g].sort_values("lauf")
            b = x[x.gruppe == "mitte"].sort_values("lauf")
            if a.n.iloc[0] == 0:
                continue
            for m in MASSE:
                kontraste.append({"szenario": k, "kontrast": f"{g} − Mitte", "mass": m, **gepaart(a[m], b[m])})
    kon = pd.DataFrame(kontraste)
    kon.round(5).to_csv(aus("v1_gruppen_kontraste.csv"), index=False)

    # --- 2 Mast-Vergleich -----------------------------------------------------------------
    varianten = {}
    for name, redundanz in [("emf_1km", False), ("emf_1km_redundanz", True)]:
        abm.bevoelkerung_aktivieren(mast_quelle="emf_1km")
        auf = [{"szenario_id": k, "lauf": i, "seed": s,
                "szenario": {**sz[k]["abm"], "mast_redundanz": redundanz}}
               for k in MAST_SZENARIEN for i, s in enumerate(SEEDS)]
        _, g2, _ = abm.plan_rechnen(param, personen, auf)
        varianten[name] = g2
    abm.bevoelkerung_aktivieren(mast_quelle="schematisch")
    mast = []
    for name, g2 in varianten.items():
        for k in MAST_SZENARIEN:
            for g in GRUPPEN:
                a = g2[(g2.szenario_id == k) & (g2.gruppe == g) & (g2.teil == "alle")].sort_values("lauf")
                b = gr[(gr.szenario_id == k) & (gr.gruppe == g) & (gr.teil == "alle")].sort_values("lauf")
                if a.n.iloc[0] == 0:
                    continue
                for m in ["Y1", "Y3", "Y4"]:
                    mast.append({"variante": f"{name} − schematisch", "szenario": k, "gruppe": g, "mass": m,
                                 "schematisch": b[m].mean(), "variante_wert": a[m].mean(), **gepaart(a[m], b[m])})
    mast = pd.DataFrame(mast)
    mast.round(5).to_csv(aus("mast_vergleich.csv"), index=False)

    zeit = {"s_je_lauf_1_prozess": round(s_ein_kern, 2), "s_je_lauf_8_prozesse_effektiv": round(s_acht, 2),
            "max_speicher_hauptprozess_mb": round(mb, 0), "laeufe_gesamt": len(aufgaben) + 2 * 3 * LAEUFE,
            "laufzeit_skript_s": round(time.time() - t_start), "cache": dict(treffer=abm.CACHE["treffer"],
                                                                           gerechnet=abm.CACHE["gerechnet"])}
    (aus("zeitmessung_2a.json")).write_text(json.dumps(zeit, indent=2), encoding="utf-8")

    # --- Abbildung ------------------------------------------------------------------------
    farben = {"G1": "#c0392b", "G2": "#8e44ad", "G3": "#d68910", "G4": "#2e86c1", "mitte": "#7f8c8d"}
    fig, axs = plt.subplots(1, 3, figsize=(18, 6))
    for ax, m in zip(axs, ["Y1", "Y3", "Y4"]):
        t = tab[tab.teil == "alle"]
        breite = 0.16
        for j, g in enumerate(["G1", "G2", "G3", "G4", "mitte"]):
            y = t[t.gruppe == g].set_index("szenario").reindex(SZENARIEN)
            if y[m].isna().all():
                continue
            xpos = np.arange(len(SZENARIEN)) + (j - 2) * breite
            ax.bar(xpos, y[m], breite, color=farben[g], label=g,
                   yerr=[y[m] - y[m + "_lo"], y[m + "_hi"] - y[m]], error_kw={"lw": 0.6})
        ax.set_xticks(np.arange(len(SZENARIEN)), SZENARIEN)
        ax.set_title(NAMEN_MASSE[m])
        ax.grid(axis="y", alpha=0.3)
    axs[0].legend(title="Gruppe", fontsize=8)
    fig.suptitle("Version 1 je Gruppe: G1 alleinlebend ab 75 · G2 Pflegebedarf · G3 ohne Auto · "
                 "G4 Kind unter 6 · Mitte = keine Gruppe")
    fig.text(0.01, 0.01, f"Simulierte Daten · Lern- und Demonstrationsmodell · Modell Version 1 (bitgleich v1.0) · "
                         f"synthetische Bevölkerung Sankt Augustin, 20 Replikate · {LAEUFE} Läufe je Szenario · "
                         f"Intervalle: Bootstrap über Läufe (95 %)", fontsize=7, color="gray")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(aus("24_v1_je_gruppe.png"), dpi=150)

    # --- Konsole ---------------------------------------------------------------------------
    pd.set_option("display.width", 200)
    print("\nY1 (schwere Mehrfach-Deprivation) je Gruppe, Mittel über Läufe:")
    print(tab[tab.teil == "alle"].pivot(index="szenario", columns="gruppe", values="Y1")
          .reindex(SZENARIEN)[GRUPPEN].round(3).to_string())
    print("\nG1 − Mitte (gepaart):")
    print(kon[kon.kontrast == "G1 − Mitte"].pivot(index="szenario", columns="mass", values="diff")
          .reindex(SZENARIEN).round(3).to_string())
    print("\nMast-Vergleich (Stadt):")
    print(mast[mast.gruppe == "stadt"].round(3).to_string(index=False))
    print("\nZeit:", zeit)


if __name__ == "__main__":
    main()
