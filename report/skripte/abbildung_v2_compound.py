"""Abbildung für den Bericht (Version 2, Design A): Compound je Gruppe.

Liest die Läufe des präregistrierten Hauptlaufs (validierung/hauptlauf_v2_laeufe.csv.gz,
nach Registrierung von Teil 2 geöffnet) und zeigt je Gruppe drei Balken:
  1. R0 (Grundszenario V2, Winter-Kopplungen an),
  2. „additiv erwartet“ = R0 + Summe der sechs Einzeleffekte (K1, W, H, N, M, A),
  3. „alle an“ gemessen.
Der Abstand von 2 zu 3 ist der Compound-Überschuss IC (Präreg. Teil 1, 6.1).
Alle Werte sind SIMULIERT. Rechnet nichts neu, liest nur (ca. 10 s).

Aufruf: .venv/bin/python report/skripte/abbildung_v2_compound.py
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WURZEL = Path(__file__).resolve().parents[2]
LAEUFE = WURZEL / "validierung" / "hauptlauf_v2_laeufe.csv.gz"
AUS_PNG = WURZEL / "report" / "bilder" / "v2_compound_gruppen.png"
AUS_CSV = WURZEL / "report" / "bilder" / "v2_compound_gruppen.csv"

GRUPPEN = [("stadt", "Stadt"), ("G1", "G1 allein ab 75"), ("G2", "G2 Pflegebedarf"),
           ("G3", "G3 ohne Auto"), ("G4", "G4 Kind < 6"), ("mitte", "Mitte")]
STRESSOREN = ["W", "H", "N", "M", "A"]   # dazu K = 1


def zellname(**stufen):
    """Zellname wie im Hauptlauf, z. B. K0W0H0N0M0A0S1 (S = Winter-Kopplungen an)."""
    d = dict(K=0, W=0, H=0, N=0, M=0, A=0, S=1)
    d.update(stufen)
    return "".join(f"{k}{d[k]}" for k in "KWHNMAS")


def main():
    gr = pd.read_csv(LAEUFE)
    gr = gr[gr.teil == "alle"].copy()
    gr["Y1"] = gr["Y1"] * 100          # Anteil -> Prozent
    zeilen = []
    for mass in ("Y1", "Y2"):
        for g, _ in GRUPPEN:
            d = gr[gr.gruppe == g]
            mittel = lambda z: d.loc[d.zelle == z, mass].mean()
            r0 = mittel(zellname())
            einzeln = mittel(zellname(K=1)) - r0 + sum(mittel(zellname(**{f: 1})) - r0 for f in STRESSOREN)
            alle = mittel(zellname(K=1, W=1, H=1, N=1, M=1, A=1))
            zeilen.append(dict(mass=mass, gruppe=g, r0=r0, additiv=r0 + einzeln, alle_an=alle,
                               ic=alle - (r0 + einzeln)))
    tab = pd.DataFrame(zeilen)
    tab.round(2).to_csv(AUS_CSV, index=False)

    # Farben: R0 neutral grau, additiv Slot 1 (blau), gemessen Slot 2 (orange) der Standardpalette
    farben = {"r0": "#b3b3b3", "additiv": "#257de0", "alle_an": "#f47230"}
    namen = {"r0": "R0 (Grundszenario)", "additiv": "additiv erwartet (R0 + Summe Einzeleffekte)",
             "alle_an": "alle sechs Stressoren gemessen"}
    titel = {"Y1": "Y1: Anteil ≥ 12 h am Stück mit ≥ 2 Mängeln (%)",
             "Y2": "Y2: Mangel-Personenstunden je Person (h)"}
    fig, achsen = plt.subplots(1, 2, figsize=(12, 5.4))
    breite = 0.26
    for ax, mass in zip(achsen, ("Y1", "Y2")):
        t = tab[tab.mass == mass].reset_index(drop=True)
        for i, sp in enumerate(("r0", "additiv", "alle_an")):
            x = [j + (i - 1) * (breite + 0.02) for j in range(len(t))]
            ax.bar(x, t[sp], width=breite, color=farben[sp], label=namen[sp])
            if sp == "alle_an":
                for xx, yy in zip(x, t[sp]):
                    ax.text(xx, yy, f"{yy:.1f}", ha="center", va="bottom", fontsize=8, color="#191919")
        ax.set_xticks(range(len(t)))
        ax.set_xticklabels([n for _, n in GRUPPEN], rotation=20, ha="right", fontsize=9)
        ax.set_title(titel[mass], fontsize=10, loc="left", color="#191919")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors="#666666")
    griffe, texte = achsen[0].get_legend_handles_labels()
    fig.legend(griffe, texte, frameon=False, fontsize=9, loc="lower center", ncol=3)
    fig.suptitle("Version 2, Design A: Krisenverkettung je Gruppe (30 gepaarte Läufe je Zelle, SIMULIERT)",
                 fontsize=11, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(AUS_PNG, dpi=150)
    print(tab.round(2).to_string())
    print("Abbildung:", AUS_PNG)


if __name__ == "__main__":
    main()
