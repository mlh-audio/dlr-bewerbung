"""
Theoretischer Rahmen als Grafik: PADM-Kette mit eingebetteter PMT-Bewertung
==========================================================================

Zeichnet, wie die beiden Theorien im Projekt zusammenarbeiten:

  PADM (Protective Action Decision Model, Lindell & Perry 2012) beschreibt den WEG
  einer Information: Hinweisreize -> Empfang -> Beachten -> Verstehen -> ...
  -> Entscheidung -> Verhalten, beeinflusst von Förderern und Hindernissen.

  PMT (Protection Motivation Theory, Rogers 1975, 1983) liefert die BEWERTUNG in der
  Mitte dieser Kette: Bedrohungs- und Bewältigungseinschätzung -> adaptive oder
  maladaptive Reaktion.

Jeder Kasten nennt die Fragebogen-Kennungen (z. B. SW01) und die Schlüssel in
daten/parameter.json bzw. abm.STANDARD_SZENARIO, damit man vom Bild direkt in den
Code findet. Bibliografische Angaben vor Veröffentlichung prüfen.

Es werden keine Daten gelesen: Die Grafik ist eine reine Zeichnung des Modells.

Erzeugt:  report/bilder/pmt_padm_kette.png
Aufruf:   .venv/bin/python report/theorie_grafik.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ZIEL = Path(__file__).parent / "bilder" / "pmt_padm_kette.png"
ZIEL.parent.mkdir(exist_ok=True)

# Farben: PADM-Stufen blau, PMT-Bewertung orange, Ergebnis grün/rot, Rahmenbedingungen grau
PADM, PMT, GUT, SCHLECHT, GRAU = "#dbe9f6", "#fde3c8", "#d7efd4", "#f7d4d4", "#ececec"

fig, ax = plt.subplots(figsize=(17, 8.2))
ax.set_xlim(0, 17)
ax.set_ylim(0, 8.2)
ax.axis("off")


def kasten(x, y, b, h, titel, text, farbe, titelgroesse=11):
    """Abgerundeter Kasten mit fettem Titel und kleinem Erklärtext darunter.
    (x, y) ist die linke untere Ecke, b/h Breite und Höhe."""
    ax.add_patch(FancyBboxPatch((x, y), b, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=farbe, ec="#555555", lw=1.1))
    ax.text(x + b / 2, y + h - 0.22, titel, ha="center", va="top",
            fontsize=titelgroesse, fontweight="bold")
    ax.text(x + b / 2, y + h - 0.62, text, ha="center", va="top", fontsize=8.3,
            linespacing=1.35)
    return (x, y, b, h)


def pfeil(start, ende, text=None, bogen=0.0, farbe="#333333", stil="-|>", textpos=0.5,
          dy=0.15, groesse=8.3):
    """Pfeil von start nach ende (je (x, y)); optional mit Beschriftung."""
    ax.add_patch(FancyArrowPatch(start, ende, arrowstyle=stil, mutation_scale=16,
                                 lw=1.4, color=farbe,
                                 connectionstyle=f"arc3,rad={bogen}"))
    if text:
        mx = start[0] + (ende[0] - start[0]) * textpos
        my = start[1] + (ende[1] - start[1]) * textpos + dy
        ax.text(mx, my, text, ha="center", va="bottom", fontsize=groesse, color=farbe,
                style="italic")


# --- Obere Reihe: die PADM-Kette ---------------------------------------------
Y, H = 4.3, 2.6
kasten(0.2, Y, 2.3, H, "1 Hinweisreize",
       "Umwelt: Dauer; Läden oder\nTankstelle wegen des Ausfalls\nzu oder ausverkauft (umwelt)\n"
       "sozial: Anteil der Nachbarn,\ndie schon los sind (nachbarn)\nWarnung (ab Stunde 12)", PADM)
kasten(2.85, Y, 2.15, H, "2 Empfang",
       "nur über Kanäle, die man\nhat UND die funktionieren\n(WK01 → padm.empfang)\n\n"
       "Ohne Netz oder Akku:\nApp, Cell Broadcast,\nsoziale Medien fallen weg", PADM)
kasten(5.35, Y, 2.0, H, "3 Beachten\n   & Verstehen",
       "einmal je Person, abhängig\nvom Vertrauen in Behörden;\nVerstehen setzt Beachten\nvoraus (BA01, VS01, AK01\n"
       "→ padm.beachten/verstehen)\nSirene: Ton ohne Inhalt", PADM, titelgroesse=10.5)

# PMT-Bewertung als großer Kasten in der Mitte
kasten(7.75, Y - 0.55, 3.55, H + 1.1, "4 Bewertung (PMT)", "", PMT, titelgroesse=12)
ax.text(9.525, Y + H + 0.05, "Bedrohungseinschätzung", ha="center", va="top",
        fontsize=9.5, fontweight="bold")
ax.text(9.525, Y + H - 0.3,
        "Schwere (SW01) + Verwundbarkeit (VU01)\n− Belohnungen des Nichtstuns (BE01)\n→ bedrohung",
        ha="center", va="top", fontsize=8.3, linespacing=1.35)
ax.text(9.525, Y + 1.25, "Bewältigungseinschätzung", ha="center", va="top",
        fontsize=9.5, fontweight="bold")
ax.text(9.525, Y + 0.9,
        "Wirksamkeit (RE01) + Selbstwirksamkeit (SE01)\n− Kosten der Maßnahme (RC01)\n→ bewaeltigung",
        ha="center", va="top", fontsize=8.3, linespacing=1.35)
ax.text(9.525, Y - 0.38, "dazu Furcht (FU01) und bedrohung × bewaeltigung;\nIndizes aus latenten Faktorwerten",
        ha="center", va="bottom", fontsize=8, color="#7a4a10")

# Ergebnis: Reaktion
kasten(11.7, Y - 0.55, 2.45, H + 1.1, "5 Reaktion",
       "(RK01–03 → reaktion.*, Zustand)", GRAU)
reakt = [("adaptiv", "vorbereitet bleiben\noder gezielt versorgen", GUT),
         ("informieren", "erst Informationen\nsuchen", PADM),
         ("abwarten", "Bedrohung niedrig", GRAU),
         ("maladaptiv", "horten (Kauf ohne Bedarf)\noder verdrängen (später Notfall)", SCHLECHT)]
for i, (name, txt, f) in enumerate(reakt):
    yy = Y + 2.0 - i * 0.74
    ax.add_patch(FancyBboxPatch((11.85, yy - 0.3), 2.15, 0.66,
                                boxstyle="round,pad=0.01,rounding_size=0.08",
                                fc=f, ec="#777777", lw=0.8))
    ax.text(12.925, yy + 0.25, name, ha="center", va="top", fontsize=8.8, fontweight="bold")
    ax.text(12.925, yy - 0.02, txt, ha="center", va="top", fontsize=7.2, linespacing=1.2)

kasten(14.55, Y, 2.25, H, "6 Verhalten",
       "Hazard: losgehen ja/nein\n(handeln.*, cloglog;\nnachts selten)\nZiel wählen (aktion.*):\neinkaufen, tanken,\n"
       "Apotheke/Arzt, Anlaufstelle,\nabreisen → Schlange,\nÖffnungszeit, Lager", GUT)

# Pfeile der Kette
pfeil((2.5, Y + H / 2), (2.85, Y + H / 2))
pfeil((5.0, Y + H / 2), (5.35, Y + H / 2))
pfeil((7.35, Y + H / 2), (7.75, Y + H / 2))
pfeil((11.3, Y + H / 2), (11.7, Y + H / 2))
pfeil((14.15, Y + H / 2), (14.55, Y + H / 2))

# --- Untere Reihe: Informationssuche, Förderer/Hindernisse, Rückkopplung -------
kasten(5.35, 1.55, 3.6, 1.6, "Informationssuche (PADM)",
       "Neigung IS01, Quellen IQ01 (padm.info_quelle):\nRadio, Internet, Nachbarn, Anlaufstelle, Aushang\n"
       "kostet Zeit (info_dauer); an der Anlaufstelle\nauch Kapazität (info_aufwand)", PADM, 10)
# "informieren" -> Infosuche -> zurück zum Verstehen
pfeil((11.85, Y + 1.17 - 0.1), (8.95, 2.75), bogen=-0.15, farbe="#1f5f99")
pfeil((6.2, 3.15), (6.2, Y), farbe="#1f5f99")
ax.text(6.3, 3.6, "unklar? → nachfragen", fontsize=7.8, color="#1f5f99", style="italic",
        ha="left", va="center")

kasten(11.7, 1.55, 5.1, 1.6, "Förderer und Hindernisse (PADM)",
       "Auto (MA04), Bus (MA10) ermöglichen Abreise · eingeschränkte Mobilität (MA09)\n"
       "und Pflegeverantwortung (MA11) verhindern sie · strombetriebenes Gerät\n"
       "(MB07) macht nach dem Akku die Anlaufstelle dringend", GRAU, 10)
pfeil((15.4, 3.15), (15.4, Y), farbe="#555555")

# Rückkopplung: Verhalten erzeugt neue Hinweisreize (Schlangen, Nachbarn draußen)
# Linienzug unter den unteren Kästen entlang, damit nichts überdeckt wird
ax.plot([16.8, 16.95, 16.95, 1.35, 1.35], [Y + 0.4, Y + 0.4, 1.1, 1.1, Y - 0.25], color="#b03a2e", lw=1.6, ls="--")
ax.add_patch(FancyArrowPatch((1.35, Y - 0.3), (1.35, Y), arrowstyle="-|>", mutation_scale=16,
                             lw=1.6, color="#b03a2e"))
ax.text(2.2, 0.62, "Rückkopplung: Wer losgeht, zählt für die Nachbarn; leere Regale werden zum Umweltreiz. "
        "Beides sind neue Hinweisreize (sozialer Einfluss → Kaskaden, Kipppunkte)",
        fontsize=8.6, color="#b03a2e", style="italic", ha="left")

# --- Rahmen-Beschriftung oben ---------------------------------------------------
ax.annotate("", xy=(16.8, 7.95), xytext=(0.2, 7.95),
            arrowprops=dict(arrowstyle="-", color="#1f5f99", lw=2))
ax.text(0.2, 8.05, "PADM (Lindell & Perry 2012): Weg der Information von Hinweisreiz bis Verhalten",
        fontsize=10, color="#1f5f99", fontweight="bold", va="bottom")
ax.annotate("", xy=(11.3, 7.55), xytext=(7.75, 7.55),
            arrowprops=dict(arrowstyle="-", color="#b5651d", lw=2))
ax.text(9.525, 7.62, "PMT (Rogers 1975, 1983): Bewertung", fontsize=9.5, color="#b5651d",
        fontweight="bold", ha="center", va="bottom")

fig.text(0.01, 0.005,
         "Theoretischer Rahmen des Projekts · in Klammern: Fragebogen-Kennung bzw. Modellparameter · "
         "alle Daten im Projekt simuliert · bibliografische Angaben vor Veröffentlichung prüfen",
         fontsize=8, color="#777777")
fig.tight_layout()
fig.savefig(ZIEL, dpi=160)
print(f"Geschrieben: {ZIEL.relative_to(Path(__file__).parent.parent)}")
