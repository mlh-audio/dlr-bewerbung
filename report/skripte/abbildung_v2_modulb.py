"""Abbildung für den Bericht, Abschnitt 10.5: Herdenschutz-Kurve aus Modul B.

Liest nur die fertige Auswertung `validierung/modulB/modulb_kurven.csv` (geschrieben von
`validierung/10_modulb_auswertung_v2.py`) und rechnet nichts neu.

Gezeigt wird der indirekte Effekt IE(α) = Y2(α) − Y2(10 %) für Alleinlebende ab 75 (G1), die
selbst NICHT vorsorgen: Wie viele Mangel-Stunden weniger haben sie, wenn ein Anteil α der übrigen
Haushalte nach BBK-Ratgeber vorsorgt? Negativ heißt Schutz. Zwei Lagen: R0 (nur Stromausfall) und
„alle an“ (alle sechs Stressoren aus Design A). Arm 1, Vorsorge räumlich geklumpt (Hauptanalyse).
Das Band ist das 97,5-%-Intervall aus der Auswertung. Alle Daten simuliert.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # ohne Fenster, nur Datei
import matplotlib.pyplot as plt
import pandas as pd

WURZEL = Path(__file__).resolve().parents[2]
EIN = WURZEL / "validierung" / "modulB" / "modulb_kurven.csv"
AUS = WURZEL / "report" / "bilder" / "v2_modulb_herdenschutz.png"
DELTA_B = 2.85  # Mindestrelevanz aus Nachtrag 2b (Stunden)

# Farben wie in der Compound-Abbildung: blau = R0, orange = alle Stressoren an
LAGEN = [("R0", "nur Stromausfall (R0)", "#257de0"),
         ("alle_an", "alle sechs Stressoren an", "#f47230")]


def main():
    k = pd.read_csv(EIN)
    # Hauptanalyse: Arm 1 (G1 behält ihren Stand), Vorsorge geklumpt, Gruppe G1
    k = k[(k.arm == 1) & (k.verteilung == "geklumpt") & (k.gruppe == "G1")]

    fig, ax = plt.subplots(figsize=(7.5, 4.3))
    for last, name, farbe in LAGEN:
        d = k[k["last"] == last].sort_values("alpha")
        x = d.alpha * 100
        ax.fill_between(x, d.ki_unten, d.ki_oben, color=farbe, alpha=0.2, linewidth=0)
        ax.plot(x, d.IE, color=farbe, linewidth=2, label=name)
        # Wert bei 80 % direkt beschriften (Prüfpunkt von H-B1)
        w = d.loc[d.alpha.round(3) == 0.8, "IE"].iloc[0]
        ax.plot([80], [w], "o", color=farbe, markersize=7, markeredgecolor="white")
        ax.annotate(f"{w:+.1f} h".replace(".", ",").replace("-", "−"), (80, w), textcoords="offset points",
                    xytext=(-14, -16) if last == "R0" else (8, 6), fontsize=9, color="#333333")

    # Mindestrelevanz: H-B1 verlangt, dass das Intervall bei 80 % ganz unter −δ_B liegt
    ax.axhline(-DELTA_B, color="#666666", linestyle="--", linewidth=1)
    ax.text(1, -DELTA_B - 0.15, "−δ_B = −2,85 h", va="top", fontsize=8, color="#555555")
    ax.axhline(0, color="#999999", linewidth=0.8)
    ax.axvline(10, color="#cccccc", linewidth=0.8)  # Bezugspunkt 10 %

    ax.set_xlabel("Anteil der übrigen Haushalte, die nach BBK vorsorgen (%)")
    ax.set_ylabel("Mangel-Stunden G1 (nicht vorsorgend)\nim Vergleich zu 10 % Vorsorge")
    ax.set_xlim(0, 100)
    ax.grid(axis="y", color="#eeeeee")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="lower left")
    ax.set_title("Herdenschutz durch Vorsorge (simuliert, 30 gepaarte Läufe je Punkt)",
                 fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(AUS, dpi=200)
    print("Abbildung:", AUS)


if __name__ == "__main__":
    main()
