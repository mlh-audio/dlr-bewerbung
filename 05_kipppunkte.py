"""
SCHRITT 6 – Kipppunkte, Kritikalität und Compound Events
=========================================================

Die Stellenanzeige verlangt eine "Methodik zur Kritikalitätsbewertung und Identifizierung
von Tipping Points von Verhaltensmustern ... während verschiedener Krisen oder Sequenzen
von Krisen". Dieses Skript zeigt drei Bausteine einer solchen Methodik am Modell aus abm.py:

  0) Kapazitätsbedarf der Anlaufstelle (seit Nachtrag 10)
     Die Kapazität der Anlaufstelle ist nicht mehr kalibriert, sondern hergeleitet (13 je
     2.500 Ew. = 4 Kräfte je KAT-Leuchtturm). Gerechnet wird, welche Kapazität je Szenario
     nötig wäre, damit der Leuchtturm in höchstens 10 % der Läufe kippt, für die Kriterien
     ≥ 1, 3 und 6 h Überlast am Stück. Dazu der Anteil der Bevölkerung, der ≥ 12 h am Stück
     ohne Essen oder Wasser ist. Die Teile A–E rechnen mit dem Bedarf von R0 als
     Bezugskapazität (offen ausgewiesen, kein Realwert).

  A) Kritikalitätsindex pro Service
     K_s(t) = Nachfrage_s(t) / Kapazität_s.  K > 1 heißt: mehr Menschen stehen an, als der
     Service in dieser Stunde bedienen kann. Seit Nachtrag 9 kommen die Szenarien aus der
     gemeinsamen Datei daten/szenario.json. Hier: R0 Grundszenario, B1 Kältewelle, B2 späte
     Warnung, C1 beides, D1 Vorsorge nach BBK, D2 robuster Mobilfunk. Szenarien, die selbst
     den sozialen Faktor setzen (B3, C2, C3, D4), stehen in 09 und in Teil F.

  B) Bifurkationsdiagramm über den sozialen Einfluss
     Für viele Werte des Kontrollparameters (Stärke des Nachbar-Effekts) wird jeder einzelne
     Lauf als Punkt gezeigt. Ein Kipppunkt zeigt sich als steiler Sprung, und in seiner Nähe
     als große Streuung zwischen Läufen (manche kippen, manche nicht).
     Daraus: Kipp-Wahrscheinlichkeit = Anteil der Läufe, in denen die Anlaufstelle
     (KAT-Leuchtturm) mindestens 3 Stunden am Stück überlastet ist (K > 1; abm.kipp_stunde).
     Supermarkt, Tankstelle und Apotheke sind mit realistischem Notstrom in allen Szenarien
     überlastet; das zeigt Teil A, für den Kipppunkt zählt die geplante Anlaufstelle.

  C) Frühwarnsignale ("critical slowing down")
     Theorie (z. B. Scheffer et al. 2009, Nature – Quelle vor Verwendung prüfen): Kurz vor einem
     Kipppunkt erholt sich ein System langsamer von kleinen Störungen. Messbar wird das als
     steigende Varianz und steigende Autokorrelation (Lag 1) der Schwankungen um den Trend.
     Wir prüfen beides
       (i)  über den Kontrollparameter: Streuung zwischen Läufen und AC1 je sozialem Faktor
       (ii) in der Zeitreihe: rollierende Varianz und AC1 der stündlichen Neu-Aufbrüche
            bis zur Kipp-Stunde, mit Kendalls tau als Trendmaß.

     Ergebnis im simulierten Fall (ehrlich): Über den Kontrollparameter steigt die AC1 schon
     vor dem Kipppunkt – ein brauchbares Signal. In einzelnen Zeitreihen steigt die Varianz
     aber auch in Läufen, die NICHT kippen (Nullmodell), weil sie einfach mit der Nachfrage
     wächst. Grund: Hier treibt ein schneller äußerer Antrieb (Dauer, Warnung) das System;
     die CSD-Theorie setzt eine langsame Annäherung an den Kipppunkt voraus.

  D) Räumliche Cluster: Schnappschüsse des Gitters, an denen man sieht, wie aus
     Nachbarschaftseffekten Inseln von Aufbrüchen entstehen.

  E) Unsicherheit der Kipppunkte (seit Review 2, Nachtrag 7)
     (i)  Logistische Kurve P(gekippt | Faktor) = 1 / (1 + exp(−(Faktor − K50) / s)), per
          Maximum Likelihood an die einzelnen Läufe angepasst; K50 ist der Kipppunkt.
          95-%-Intervall per Bootstrap (Läufe je Faktor mit Zurücklegen neu ziehen):
          Monte-Carlo-Unsicherheit.
     (ii) Schätzunsicherheit: Die Hazard-Koeffizienten werden aus ihrer geschätzten
          Verteilung gezogen (multivariat normal, Kovarianz aus 02), für jeden Zug wird der
          Kipppunkt neu bestimmt. Das Intervall enthält Schätz- UND Monte-Carlo-Unsicherheit.
     Nicht enthalten: Unsicherheit der gesetzten Annahmen (Kapazitäten, Lager, Öffnungszeiten);
     die zeigt die Sensitivitätsanalyse in 03/07.

ALLE DATEN SIND SIMULIERT. Die Zahlen zeigen, wie die Methode funktioniert, nicht wie
sich echte Menschen verhalten.

Erzeugt in ergebnisse/:
  06_kritikalitaet.png, 07_bifurkation.png, 08_fruehwarnsignale.png, 09_raeumliche_cluster.png,
  20_kipppunkt_unsicherheit.png, 21_kapazitaetsbedarf.png, kapazitaetsbedarf.csv, kritikalitaet.csv, kipppunkte.csv (seit Nachtrag 7 mit
  Spalten kipppunkt_logistisch, ki95_bootstrap_*, ki95_parameter_*)

Starten:  .venv/bin/python 05_kipppunkte.py      (Laufzeit ca. 5 Minuten)
          .venv/bin/python 05_kipppunkte.py --schnell   (weniger Läufe und Züge, ca. 1,5 Minuten)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                    # ohne Fenster, nur Dateien schreiben
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, TwoSlopeNorm
import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
from scipy.stats import kendalltau

from abm import (ABGEREIST, KIPP_MIN_STUNDEN, OHNE_VORRAT, SCHLANGE, STANDARD_SZENARIO, UNTERWEGS,
                 VERSORGT, ZUHAUSE, kipp_stunde, lade, monte_carlo, services_mit_kapazitaet,
                 simuliere, szenarien_laden)

SCHNELL = "--schnell" in sys.argv
import abm as _abm
# Seit Nachtrag 11: Standard = synthetische Bevölkerung von Sankt Augustin (56.060 Agenten,
# Replikate als zusätzliche Streuquelle); "--gitter" rechnet wie früher auf 2.500 Agenten.
if "--gitter" not in sys.argv:
    _abm.bevoelkerung_aktivieren(True)


def _ein_lauf(a):
    """Ein Lauf für die parallele Ausführung: a = (param, szenario, seed)."""
    return simuliere(a[0], personen, a[1], seed=a[2])


def laeufe_parallel(aufgaben):
    """Liste von (param, szenario, seed) -> Liste der Stundentabellen (parallel im Bevölkerungsmodus)."""
    return _abm.parallel(_ein_lauf, aufgaben, [a[2] for a in aufgaben])
ENDUNG = "_rauchtest" if SCHNELL else ""     # Schnelllauf überschreibt die echten Ergebnisse nicht
ERG = Path(__file__).parent / "ergebnisse"
ERG.mkdir(exist_ok=True)
param, personen = lade()
# Nur Services mit Kapazität haben eine Kritikalität (gebiet_verlassen hat keine Schlange)
AKT = services_mit_kapazitaet(param)
KAP = STANDARD_SZENARIO["kapazitaet"]
HINWEIS = "Simulierte Daten · Lern- und Demonstrationsmodell" + " · " + _abm.bevoelkerung_beschreibung()

# Szenarien aus der gemeinsamen Datei daten/szenario.json (R0, B1–B4, C1–C3, D1–D4, X1).
# Der Kipppunkt wird über den sozialen Faktor gesucht; Szenarien, die selbst einen sozialen
# Faktor setzen (B3, C2, C3, D4), sind Punkte auf diesen Kurven und stehen in Teil F und 09.
ALLE = szenarien_laden()
KIPP_IDS = ["R0", "B1", "B2", "C1", "D1", "D2"]
SZENARIEN = {f"{i} {ALLE[i]['name']}": ALLE[i]["abm"] for i in KIPP_IDS}
NAME = {i: f"{i} {ALLE[i]['name']}" for i in KIPP_IDS}
KAELTE_AB = ALLE["B1"]["abm"]["kaelte_ab"]
FARBEN = dict(zip(SZENARIEN, ["tab:blue", "tab:orange", "tab:green", "tab:grey", "tab:red", "tab:purple"]))
# "gekippt" = die Anlaufstelle (KAT-Leuchtturm) ist >= 3 Stunden am Stück überlastet
# (abm.kipp_stunde; Begründung bei abm.KIPP_SERVICES)
MIN_STUNDEN = KIPP_MIN_STUNDEN


def gesamtlast(df):
    """Alle, die in einer Stunde an irgendeinem Service anstehen (Zustandsgröße des Systems)."""
    return sum(df[f"nachfrage_{a}"] for a in AKT).to_numpy()


def laengste_serie(maske):
    """Längste Folge von True-Werten hintereinander (z. B. Stunden am Stück überlastet)."""
    best = lauf = 0
    for m in maske:
        lauf = lauf + 1 if m else 0
        best = max(best, lauf)
    return best


# kipp_stunde kommt seit Nachtrag 9 aus abm.py (für alle Skripte gleich)


# =====================================================================================
# 0) Kapazitätsbedarf der Anlaufstelle (seit Nachtrag 10)
# =====================================================================================
# Früher wurde die Kapazität der Anlaufstelle so gewählt, dass das Grundszenario "knapp nicht kippt" –
# das war ein Zirkelschluss (Annahmen-Register, Teil 1b). Jetzt ist sie hergeleitet
# (4 Kräfte × 12 Anliegen/h, umgerechnet auf 2.500 Agenten = 13, siehe daten/szenario.json)
# und die Frage wird umgedreht: Welche Kapazität BRÄUCHTE ein KAT-Leuchtturm je Szenario,
# damit er in höchstens 10 % der Läufe kippt? Das ist eine Planungsaussage.
#
# Robustheit (Hinweis aus der Karte): In S1 kippt die Anlaufstelle oft nur in einer
# Morgenspitze (Tag 3, 7 Uhr). Darum wird der Bedarf für drei Kipp-Kriterien gezeigt:
# ≥ 1, ≥ 3 (Standard) und ≥ 6 Stunden am Stück überlastet. Liegen die drei nah beieinander,
# hängt die Aussage nicht an einer einzelnen Stunde.
#
# Daneben steht immer das Maß für die BEVÖLKERUNG: Anteil der Menschen, die mindestens
# 12 Stunden am Stück ohne Lebensmittel oder Wasser sind (abm: je_luecke_lang). Es hängt
# kaum an der Anlaufstelle, sondern an Notstrom im Handel und an den Vorräten.
EW_JE_LEUCHTTURM = 56060 / 6          # Sankt Augustin: Einwohner je KAT-Leuchtturm (Zensus 2022, Stadt)
UMRECHNUNG = EW_JE_LEUCHTTURM / 2500   # 2.500 Agenten -> ein Leuchtturm
ANLIEGEN_JE_KRAFT = 12                 # 5 Minuten je kurzem Anliegen (Annahme, szenario.json)
KAP_HERGELEITET = KAP["anlaufstelle"]
KAP_RASTER = ([2, 4, 6, 8, 10, 15, 20, 30, 45, 60, 90, 130] if SCHNELL
              else [2, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 30, 40, 50, 60, 75, 90, 110, 130, 160])
LAEUFE_0 = 3 if SCHNELL else 10
KRITERIEN = (1, 3, 6)
BEDARF_IDS = [i for i in ALLE if not i.endswith("_C3")]   # alle außer den Hebeln auf C3
print(f"0) Kapazitätsbedarf der Anlaufstelle: {len(BEDARF_IDS)} Szenarien × {len(KAP_RASTER)} "
      f"Kapazitäten × {LAEUFE_0} Läufe ...")
roh0 = []
_auf = [(i, kap, lauf) for i in BEDARF_IDS for kap in KAP_RASTER for lauf in range(LAEUFE_0)]
_dfs = laeufe_parallel([(param, {**ALLE[i]["abm"], "kapazitaet": {"anlaufstelle": kap}}, 3000 + lauf)
                        for i, kap, lauf in _auf])
for (i, kap, lauf), df in zip(_auf, _dfs):
    if True:
            roh0.append({"id": i, "kapazitaet": kap, "lauf": lauf,
                         "serie": laengste_serie(df["kritikalitaet_anlaufstelle"].values > 1),
                         "k_max": df["kritikalitaet_anlaufstelle"].max(),
                         "luecke12": df["je_luecke_lang"].iloc[-1],
                         "versorgungsgrad": df["versorgungsgrad"].mean()})
roh0 = pd.DataFrame(roh0)


def bedarf(teil, m, grenze=0.10):
    """Kleinste Kapazität im Raster, ab der P(≥ m h am Stück überlastet) dauerhaft ≤ grenze ist."""
    p = teil.groupby("kapazitaet").serie.apply(lambda x: np.mean(x >= m))
    ok = p <= grenze
    for kap in p.index:
        if ok.loc[kap:].all():
            return kap
    return np.nan                        # auch die größte Kapazität im Raster reicht nicht


zeilen0 = []
for i in BEDARF_IDS:
    teil = roh0[roh0.id == i]
    std = teil[teil.kapazitaet == min(KAP_RASTER, key=lambda k: abs(k - KAP_HERGELEITET))]
    z = {"id": i, "name": ALLE[i]["name"],
         "p_kipp_hergeleitet": np.mean(std.serie >= KIPP_MIN_STUNDEN),
         "laeufe": len(std),
         "k_max_hergeleitet": std.k_max.mean()}
    for m in KRITERIEN:
        z[f"bedarf_{m}h"] = bedarf(teil, m)
    b = z[f"bedarf_{KIPP_MIN_STUNDEN}h"]
    z["bedarf_je_leuchtturm_h"] = b * UMRECHNUNG if np.isfinite(b) else np.nan
    z["kraefte_je_leuchtturm"] = np.ceil(b * UMRECHNUNG / ANLIEGEN_JE_KRAFT) if np.isfinite(b) else np.nan
    z["ohne_versorgung_12h"] = std.luecke12.mean()          # Bevölkerung: ≥ 12 h ohne Essen/Wasser
    z["versorgungsgrad_mittel"] = std.versorgungsgrad.mean()
    zeilen0.append(z)
bedarf_tab = pd.DataFrame(zeilen0)
bedarf_tab.round(3).to_csv(ERG / f"kapazitaetsbedarf{ENDUNG}.csv", index=False)

# Für die Kipppunkt-Analysen B–E braucht man ein System NAHE am Kipppunkt. Bezug ist darum
# der Bedarf von R0 (Kriterium 3 h): "Ein Leuchtturm, der genau für das Grundszenario
# ausgelegt ist – wie viel Herdenverhalten verträgt er?" Das ist eine offene Bezugsgröße,
# kein Realwert und kein Befund über Sankt Augustin.
KAP_REF = int(bedarf_tab.set_index("id").loc["R0", f"bedarf_{KIPP_MIN_STUNDEN}h"])
print(f"   Bezugskapazität für B–E = Bedarf in R0: {KAP_REF} (hergeleitet: {KAP_HERGELEITET})")

fig, axs = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={"width_ratios": [1.1, 1]})
farben0 = plt.cm.tab20(np.arange(len(BEDARF_IDS)) % 20)
for f_, i in zip(farben0, BEDARF_IDS):
    p = roh0[roh0.id == i].groupby("kapazitaet").serie.apply(lambda x: np.mean(x >= KIPP_MIN_STUNDEN))
    axs[0].plot(p.index, p.values, "o-", ms=3, color=f_, label=f"{i} {ALLE[i]['name']}")
axs[0].axvline(KAP_HERGELEITET, color="k", ls="--", lw=1)
axs[0].text(KAP_HERGELEITET, 0.5, f" hergeleitet: {KAP_HERGELEITET}\n (4 Kräfte)", fontsize=8, va="center")
axs[0].axhline(0.10, color="grey", ls=":", lw=1)
axs[0].set(xscale="log", xlabel="Kapazität der Anlaufstelle (Anliegen/h je 2.500 Ew., vor Verstärkung)",
           ylabel=f"P(Anlaufstelle ≥ {KIPP_MIN_STUNDEN} h am Stück überlastet)",
           title="Kipp-Wahrscheinlichkeit nach Kapazität", ylim=(-0.03, 1.12))
axs[0].legend(fontsize=7, loc="upper right", framealpha=0.9)
y = np.arange(len(bedarf_tab))
KAP_TEXT_X = np.nanmax(bedarf_tab["bedarf_1h"].fillna(max(KAP_RASTER))) * 1.6   # Text rechts der Balken
b3 = bedarf_tab[f"bedarf_{KIPP_MIN_STUNDEN}h"].fillna(max(KAP_RASTER) * 1.15)
axs[1].barh(y, b3, color=farben0, alpha=0.75)
axs[1].scatter(bedarf_tab["bedarf_1h"].fillna(max(KAP_RASTER) * 1.15), y, marker="|", s=200, color="k",
               label="Kriterium ≥ 1 h")
axs[1].scatter(bedarf_tab["bedarf_6h"].fillna(max(KAP_RASTER) * 1.15), y, marker="x", color="k",
               label="Kriterium ≥ 6 h")
axs[1].axvline(KAP_HERGELEITET, color="k", ls="--", lw=1)
for yi, z in zip(y, bedarf_tab.itertuples()):
    txt = (f"{z.bedarf_je_leuchtturm_h:.0f}/h ≈ {z.kraefte_je_leuchtturm:.0f} Kräfte"
           if np.isfinite(z.bedarf_je_leuchtturm_h) else "> Raster")
    axs[1].text(KAP_TEXT_X, yi, f"{txt} · {z.ohne_versorgung_12h:.0%} ≥ 12 h unversorgt",
                va="center", fontsize=7.5)
axs[1].set_yticks(y, [f"{z.id} {z.name}" for z in bedarf_tab.itertuples()], fontsize=8)
axs[1].invert_yaxis()
axs[1].set(xscale="log", xlim=(min(KAP_RASTER) * 0.8, KAP_TEXT_X * 30),
           xlabel="nötige Kapazität (P ≤ 10 %), Balken: Kriterium ≥ 3 h",
           title="Bedarf je Szenario · rechts: je Leuchtturm in Sankt Augustin\n"
                 "und Anteil der Bevölkerung ≥ 12 h ohne Essen/Wasser")
axs[1].legend(fontsize=7, loc="upper right")
fig.suptitle("Wie viel Kapazität bräuchte ein KAT-Leuchtturm? (Planungsgröße statt Kalibrierung)", fontsize=12)
fig.text(0.5, 0.005, HINWEIS + f" · {LAEUFE_0} Läufe je Punkt · 1 Leuchtturm ≈ {EW_JE_LEUCHTTURM:,.0f} Ew. "
         f"(Sankt Augustin, 6 Leuchttürme) · {ANLIEGEN_JE_KRAFT} Anliegen je Kraft und Stunde (Annahme)",
         ha="center", fontsize=8, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(ERG / f"21_kapazitaetsbedarf{ENDUNG}.png", dpi=150)
plt.close(fig)

# Ab hier (A–E): alle Szenarien mit der Bezugskapazität
SZENARIEN = {n: {**sz, "kapazitaet": {"anlaufstelle": KAP_REF}} for n, sz in SZENARIEN.items()}
REF = {"kapazitaet": {"anlaufstelle": KAP_REF}}



# =====================================================================================
# A) Kritikalitätsindex pro Service und Szenario
# =====================================================================================
print(f"A) Kritikalitätsindex: {len(SZENARIEN)} Szenarien × 30 Läufe ...")
zeilen, mittel = [], {}
for name, sz in SZENARIEN.items():
    mc = monte_carlo(param, personen, sz, laeufe=10 if SCHNELL else 30)
    mittel[name] = mc.groupby("stunde").mean()        # Mittel über die Läufe je Stunde
    for a in AKT:
        k = mc.pivot(index="stunde", columns="lauf", values=f"kritikalitaet_{a}")
        zeilen.append({
            "szenario": name, "service": a,
            "K_max_mittel": k.max().mean(),                       # höchste Last, gemittelt
            "stunden_ueberlastet": (k > 1).sum().mean(),          # Stunden mit K > 1
            "p_ueberlastung_3h": np.mean([laengste_serie(k[c] > 1) >= 3 for c in k]),
            "aufgegeben_gesamt": mc.groupby("lauf")[f"aufgegeben_{a}"].sum().mean(),
            "erste_stunde_K_gt_1": mittel[name][f"kritikalitaet_{a}"].gt(1).idxmax()
            if mittel[name][f"kritikalitaet_{a}"].gt(1).any() else None,
        })
krit = pd.DataFrame(zeilen)
krit.round(2).to_csv(ERG / f"kritikalitaet{ENDUNG}.csv", index=False)

# Heatmap: Zeilen = Services, Spalten = Stunden, Farbe = K (log-Skala, Mitte bei K = 1)
fig, axs = plt.subplots(len(SZENARIEN) + 2, 1, figsize=(11, 13), sharex=True,
                        gridspec_kw={"height_ratios": [1] * len(SZENARIEN) + [0.8, 0.8]})
norm = TwoSlopeNorm(vmin=-2, vcenter=0, vmax=2)          # log2(K): -2 = ¼ Last, +2 = 4-fach
for ax, (name, m) in zip(axs, mittel.items()):
    mat = np.log2(np.clip(m[[f"kritikalitaet_{a}" for a in AKT]].to_numpy().T, 1e-3, None))
    bild = ax.imshow(mat, aspect="auto", cmap="RdBu_r", norm=norm,
                     extent=[0.5, len(m) + 0.5, len(AKT) - 0.5, -0.5])
    ax.set_yticks(range(len(AKT)), [a.replace("_", "/") for a in AKT], fontsize=8)
    ax.set_title(name, loc="left", fontsize=10)
    if "Kälte" in name:
        ax.axvline(KAELTE_AB, c="k", ls=":", lw=1); ax.text(KAELTE_AB + .5, -0.3, "Kälte", fontsize=7)
    ax.axvline(STANDARD_SZENARIO["warnung_ab"], c="grey", ls="--", lw=1)
cb = fig.colorbar(bild, ax=axs, pad=0.01, shrink=0.8, ticks=[-2, -1, 0, 1, 2])
cb.ax.set_yticklabels(["¼", "½", "1 = Kapazität", "2×", "4×"])
cb.set_label("Kritikalität K = Nachfrage / Kapazität")
# Unten: Anteil der Bevölkerung, den die Warnung erreicht, und Anteil ohne Vorrat
axs[-2].plot(mittel[NAME["R0"]].anteil_gewarnt * 100, c="tab:blue",
             label="Grundszenario: Mobilfunk fällt gestuft aus (dann Sirene, Radio, Nachbarn)")
axs[-2].plot(mittel[NAME["D2"]].anteil_gewarnt * 100, c="tab:green",
             label="Robuster Mobilfunk (alle Masten mit Notstrom)")
axs[-2].set(ylabel="% von Warnung\nerreicht", ylim=(0, 105))
axs[-2].legend(fontsize=7, loc="lower right"); axs[-2].grid(alpha=.3)
# Ganz unten: Abreisen pro Stunde (gebiet_verlassen) = Verkehrsaufkommen aus der Region
for name, m in mittel.items():
    axs[-1].plot(m.abreisen, c=FARBEN[name], lw=1, label=name)
axs[-1].set(ylabel="Abreisen\npro Stunde", xlabel="Stunden seit Stromausfall")
axs[-1].legend(fontsize=7, loc="upper left", ncol=2); axs[-1].grid(alpha=.3)
fig.suptitle("Kritikalitätsindex pro KRITIS-Service, Szenarien aus daten/szenario.json (Mittel über die Läufe)\n"
             "Mit realistischem Notstrom sind Supermarkt, Tankstelle und Apotheke in allen Szenarien überlastet")
fig.text(0.01, 0.005, HINWEIS, fontsize=7, color="grey")
fig.savefig(ERG / f"06_kritikalitaet{ENDUNG}.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# =====================================================================================
# B) Bifurkationsdiagramm über den sozialen Einfluss
# =====================================================================================
FAKTOREN = np.round(np.arange(0, 3.01, 0.1), 2)
LAEUFE_B = 6 if SCHNELL else 15
KIPP_STUNDE_18 = 18        # Vergleichsstunde wie in 03_simulation.py
print(f"B) Bifurkationsdiagramm: sozialer Faktor 0–3, {len(SZENARIEN)} Szenarien "
      f"× {LAEUFE_B} Läufe je Wert ...")
bif = []
_auf = [(name, f, lauf) for name in SZENARIEN for f in FAKTOREN for lauf in range(LAEUFE_B)]
_dfs = laeufe_parallel([(param, {**SZENARIEN[name], "sozial_faktor": f}, 1000 + lauf) for name, f, lauf in _auf])
for (name, f, lauf), df in zip(_auf, _dfs):
    if True:
            kh = kipp_stunde(df)
            bif.append({"szenario": name, "faktor": f, "lauf": lauf,
                        "los_18h": df.anteil_los.iloc[KIPP_STUNDE_18 - 1],
                        # höchste Kritikalität irgendeines Services in irgendeiner Stunde
                        "k_max": max(df[f"kritikalitaet_{a}"].max() for a in AKT),
                        "gekippt": kh is not None, "kipp_stunde": kh,
                        "last": gesamtlast(df)})          # Zeitreihe für Teil C
bif = pd.DataFrame(bif)


def kipppunkt(p_kurve):
    """Lineare Interpolation: bei welchem Faktor erreicht P(gekippt) zum ersten Mal 50 %?"""
    f, p = p_kurve.index.to_numpy(), p_kurve.to_numpy()
    i = int(np.argmax(p >= 0.5))
    if p[i] < 0.5:
        return np.nan                      # kippt im untersuchten Bereich nie
    if i == 0:
        return f[0]                        # schon ohne sozialen Einfluss gekippt
    return f[i - 1] + (0.5 - p[i - 1]) / (p[i] - p[i - 1]) * (f[i] - f[i - 1])


def logistisch_anpassen(faktor, gekippt):
    """ML-Anpassung von P(gekippt | f) = 1 / (1 + exp(−(f − k50) / s)). Gibt (k50, s) zurück.
    Ist die Kurve im Bereich fast eine Stufe, wird s klein; k50 bleibt gut bestimmt."""
    f = np.asarray(faktor, float)
    y = np.asarray(gekippt, float)
    if y.min() == y.max():
        return np.nan, np.nan             # nie oder immer gekippt: kein Kipppunkt im Bereich

    def nll(t):
        k50, log_s = t
        eta = np.clip((f - k50) / np.exp(log_s), -35, 35)
        return np.sum(np.logaddexp(0, eta) - y * eta)   # −log L der Bernoulli-Verteilung
    start = [f[np.argmin(np.abs(pd.Series(y).groupby(f).transform("mean") - 0.5))], np.log(0.2)]
    erg = minimize(nll, start, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-6})
    k50, log_s = erg.x
    # Statistikprüfung S2: nur Kipppunkte INNERHALB des untersuchten Bereichs (vorher ±0,5,
    # dadurch negative soziale Faktoren im Intervall). Liegt K50 unter dem kleinsten Faktor,
    # kippt das System schon ohne sozialen Einfluss -> kein Kipppunkt im Bereich.
    if not (f.min() <= k50 <= f.max()):
        return np.nan, np.nan
    return float(k50), float(np.exp(log_s))



kipp = {n: bif[bif.szenario == n].groupby("faktor").gekippt.mean() for n in SZENARIEN}
# Statistikprüfung S2 (Nachtrag 10): EIN Schätzer für den Kipppunkt, und zwar die logistische
# ML-Anpassung über alle Läufe (dieselbe, aus der Bootstrap- und Parameter-Intervalle kommen).
# Vorher stand die lineare Interpolation als Punktwert neben dem logistischen Intervall
# (S1: 1,51 außerhalb von [1,58; 1,74]). Die Interpolation bleibt nur als Kontrolle in der CSV.
kp_interpoliert = {n: kipppunkt(p) for n, p in kipp.items()}
kp_werte = {n: logistisch_anpassen(bif[bif.szenario == n].faktor, bif[bif.szenario == n].gekippt)[0]
            for n in SZENARIEN}
# Schon bei Faktor 0 überwiegend gekippt? Dann "kippt ohne sozialen Einfluss" statt Kipppunkt
kippt_immer = {n: kipp[n].iloc[0] >= 0.5 for n in SZENARIEN}

fig, axs = plt.subplots(1, 3, figsize=(15, 4.8))
rng = np.random.default_rng(0)
# (a) klassisches Bifurkationsdiagramm: Verhalten der Bevölkerung nach 18 h, je Lauf ein Punkt
for name in (NAME["R0"], NAME["D2"]):
    g = bif[bif.szenario == name]
    axs[0].scatter(g.faktor + rng.uniform(-.03, .03, len(g)), g.los_18h * 100, s=7, alpha=.45,
                   c=FARBEN[name], label=name)
axs[0].set(ylabel=f"nach {KIPP_STUNDE_18} h mind. einmal losgegangen (%)",
           title="Bifurkationsdiagramm (Verhalten)\njeder Punkt = 1 Lauf")
axs[0].legend(fontsize=7, markerscale=2)
# (b) Spitzenlast des am stärksten belasteten Services, alle Szenarien
for name in SZENARIEN:
    g = bif[bif.szenario == name]
    axs[1].scatter(g.faktor + rng.uniform(-.03, .03, len(g)), g.k_max, s=6, alpha=.35, c=FARBEN[name])
    axs[1].plot(g.groupby("faktor").k_max.median(), c=FARBEN[name], lw=1.5, label=name)
axs[1].axhline(1, c="k", ls="--", lw=1)
axs[1].set(yscale="log", ylabel="max. Kritikalität (höchster Service, log;\nmeist Supermarkt/Tankstelle)",
           title="Spitzenlast der Infrastruktur\nLinie = Median")
axs[1].legend(fontsize=7)
# (c) Kipp-Wahrscheinlichkeit
for name in SZENARIEN:
    axs[2].plot(kipp[name].index, kipp[name] * 100, marker="o", ms=3, c=FARBEN[name],
                label=f"{name}: Kipppunkt ≈ {kp_werte[name]:.2f}" if np.isfinite(kp_werte[name])
                else (f"{name}: kippt schon ohne sozialen Einfluss" if kippt_immer[name]
                      else f"{name}: kippt bis Faktor 3 nicht"))
    if np.isfinite(kp_werte[name]):
        axs[2].axvline(kp_werte[name], c=FARBEN[name], ls=":")
axs[2].axhline(50, c="grey", lw=.8)
axs[2].set(ylabel=f"Läufe mit ≥ {MIN_STUNDEN} h Überlastung (%)",
           title="Kipp-Wahrscheinlichkeit\n(Anlaufstelle ≥ 3 h am Stück über Kapazität)")
axs[2].legend(fontsize=7, loc="lower right")
for ax in axs:
    ax.axvline(1, c="grey", ls="--", lw=1); ax.grid(alpha=.3)
    ax.set_xlabel("Sozialer Einfluss (× geschätztes β_nachbarn)")
fig.text(0.01, 0.005, HINWEIS + " · grau gestrichelt: geschätzter Wert (Faktor 1) · "
         "gepunktet: Kipppunkt (P = 50 %)", fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(ERG / f"07_bifurkation{ENDUNG}.png", dpi=150)
plt.close(fig)

# =====================================================================================
# C) Frühwarnsignale
# =====================================================================================
print("C) Frühwarnsignale ...")
SIGMA = 3                  # Glättung für den Trend (Stunden)


def residuen(x):
    """Trend mit Gauß-Filter entfernen: übrig bleiben die Schwankungen um den Trend."""
    x = np.asarray(x, float)
    return x - gaussian_filter1d(x, SIGMA, mode="nearest")


def ac1(x):
    """Autokorrelation mit Lag 1: Wie ähnlich ist eine Stunde der vorherigen?"""
    x = np.asarray(x, float) - np.mean(x)
    nenner = (x * x).sum()
    return (x[1:] * x[:-1]).sum() / nenner if nenner > 0 else np.nan


def trend_tau(reihe):
    """Kendalls tau zwischen Zeit und Indikator: +1 = steigt immer, 0 = kein Trend."""
    r = pd.Series(reihe).dropna()
    return kendalltau(np.arange(len(r)), r)[0] if len(r) > 3 else np.nan


def rollierend(x, fenster):
    """Rollierende Varianz und AC1 der Residuen (Fenster endet jeweils in Stunde t)."""
    s = pd.Series(residuen(x))
    return s.rolling(fenster).var(), s.rolling(fenster).apply(ac1, raw=True)


# (i) Über den Kontrollparameter: Varianz und AC1 der Schwankungen in den ersten 18 h
#     sowie die Streuung zwischen Läufen – je sozialem Faktor
fws = []
for (name, f), g in bif[bif.szenario.isin([NAME["R0"], NAME["D2"]])].groupby(
        ["szenario", "faktor"]):
    res = [residuen(l[:KIPP_STUNDE_18]) for l in g["last"]]
    fws.append({"szenario": name, "faktor": f,
                "varianz": np.mean([r.var() for r in res]),
                "ac1": np.nanmean([ac1(r) for r in res]),
                "streuung_zwischen_laeufen": g.los_18h.std() * 100})
fws = pd.DataFrame(fws)

# (ii) In der Zeitreihe: Läufe NAHE am Kipppunkt (Szenario 1), die kippen, werden bis zur
#      Kipp-Stunde ausgewertet. Vergleich ("Nullmodell"): Läufe beim geschätzten Faktor 1,
#      die NICHT kippen, über denselben Zeitraum. Ein brauchbarer Indikator muss bei den
#      kippenden Läufen deutlich positiver sein als beim Nullmodell.
kp1 = kp_werte[NAME["R0"]]
faktor_nah = round(float(kp1), 1) if np.isfinite(kp1) else 1.5
kippende, nullmodell = [], []
for df in laeufe_parallel([(param, {**REF, "sozial_faktor": faktor_nah}, 5000 + lauf) for lauf in range(60)]):
    kh = kipp_stunde(df)
    if kh is not None and kh >= 10:                # mind. 10 h Vorlauf für Statistiken
        kippende.append((gesamtlast(df), kh))
h_vergleich = int(np.median([kh for _, kh in kippende])) if kippende else 24
for df in laeufe_parallel([(param, {**REF, "sozial_faktor": 1.0}, 9000 + lauf) for lauf in range(60)]):
    if kipp_stunde(df) is None:
        nullmodell.append((gesamtlast(df), h_vergleich))

taus = []
for gruppe, liste in (("kippt", kippende), ("Nullmodell", nullmodell)):
    for last, kh in liste:
        fenster = max(5, kh // 2)                  # üblich: halbe Länge der Zeitreihe
        v, a = rollierend(last[:kh], fenster)
        taus.append({"gruppe": gruppe, "kipp_stunde": kh,
                     "tau_varianz": trend_tau(v), "tau_ac1": trend_tau(a)})
taus = pd.DataFrame(taus)

fig, axs = plt.subplots(2, 3, figsize=(15, 8))
for name, g in fws.groupby("szenario"):
    for ax, spalte in zip(axs[0], ("varianz", "ac1", "streuung_zwischen_laeufen")):
        ax.plot(g.faktor, g[spalte], marker="o", ms=3, c=FARBEN[name], label=name)
        if np.isfinite(kp_werte[name]):
            ax.axvline(kp_werte[name], c=FARBEN[name], ls=":")
for ax, titel in zip(axs[0], ("Varianz der Schwankungen\n(Gesamtlast, erste 18 h)",
                              "Autokorrelation Lag 1\n(Gesamtlast, erste 18 h)",
                              "Streuung zwischen Läufen\n(SD von 'losgegangen' nach 18 h, %-Punkte)")):
    ax.set(xlabel="Sozialer Einfluss (× β_nachbarn)", title=titel); ax.grid(alpha=.3)
    ax.axvline(1, c="grey", ls="--", lw=1)
axs[0, 0].legend(fontsize=7)

# Untere Reihe: ein Beispiel-Lauf, der kippt
if kippende:
    last, kh = kippende[0]
    std = np.arange(1, len(last) + 1)
    axs[1, 0].bar(std, last, color="lightgrey", label="Gesamtlast (alle Wartenden)")
    axs[1, 0].plot(std, gaussian_filter1d(last.astype(float), SIGMA), c="k", label="Trend")
    axs[1, 0].axvline(kh, c="red", ls=":", label=f"Kipp-Stunde ({kh} h)")
    axs[1, 0].set(xlabel="Stunde", ylabel="Personen", title=f"Beispiel-Lauf, Faktor {faktor_nah}")
    axs[1, 0].legend(fontsize=7)
    v, a = rollierend(last[:kh], max(5, kh // 2))
    axs[1, 1].plot(np.arange(1, kh + 1), v, c="tab:purple")
    axs[1, 1].set_ylabel("rollierende Varianz", color="tab:purple")
    ax2 = axs[1, 1].twinx()
    ax2.plot(np.arange(1, kh + 1), a, c="tab:green")
    ax2.set_ylabel("rollierende AC1", color="tab:green")
    axs[1, 1].set(xlabel="Stunde (bis zur Kipp-Stunde)",
                  title=f"Indikatoren im Beispiel-Lauf (Fenster {max(5, kh // 2)} h)")
# Verteilung der Kendall-tau-Werte
pos, daten, namen = [1, 2, 4, 5], [], []
for spalte, kurz in (("tau_varianz", "Varianz"), ("tau_ac1", "AC1")):
    for gruppe in ("kippt", "Nullmodell"):
        daten.append(taus[taus.gruppe == gruppe][spalte].dropna())
        namen.append(f"{kurz}\n{gruppe}\n(n={len(daten[-1])})")
axs[1, 2].boxplot(daten, positions=pos, widths=.7)
axs[1, 2].set_xticks(pos, namen, fontsize=8)
axs[1, 2].axhline(0, c="grey", lw=.8)
axs[1, 2].set(ylabel="Kendalls τ (Trend bis zur Kipp-Stunde)",
              title=f"Steigen die Indikatoren vor dem Kippen?\n"
                    f"kippt: ×{faktor_nah} · Null: ×1, bis Stunde {h_vergleich}")
for ax in axs[1]:
    ax.grid(alpha=.3)
fig.suptitle("Frühwarnsignale (critical slowing down) – oben: über den Kontrollparameter, "
             "unten: in einzelnen Zeitreihen")
fig.text(0.01, 0.005, HINWEIS, fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(ERG / f"08_fruehwarnsignale{ENDUNG}.png", dpi=150)
plt.close(fig)

# =====================================================================================
# D) Räumliche Cluster: Gitter-Schnappschüsse
# =====================================================================================
print("D) Räumliche Cluster ...")
STUNDEN_D = (6, 12, 18, 24)
FAKTOREN_D = (1.0, 2.5)        # geschätzter Wert und deutlich jenseits des Kipppunkts
farbtabelle = ListedColormap(["#e8e8e8", "#d62728", "#ff7f0e", "#2ca02c", "#000000", "#1f77b4"])
fig, axs = plt.subplots(2, len(STUNDEN_D), figsize=(12, 6.6))
for zeile, f in enumerate(FAKTOREN_D):
    _, gitter = simuliere(param, personen, {**REF, "sozial_faktor": f}, seed=7, zustaende=True)
    for spalte, h in enumerate(STUNDEN_D):
        ax = axs[zeile, spalte]
        ax.imshow(gitter[h - 1], cmap=farbtabelle, vmin=-0.5, vmax=5.5, interpolation="nearest")
        ax.set_xticks([]); ax.set_yticks([])
        if zeile == 0:
            ax.set_title(f"Stunde {h}", fontsize=9)
    axs[zeile, 0].set_ylabel(f"sozialer Faktor {f}", fontsize=9)
from matplotlib.patches import Patch
legende = [Patch(color=farbtabelle(i), label=t) for i, t in
           [(ZUHAUSE, "zuhause, noch nie los"), (SCHLANGE, "in der Schlange"),
            (UNTERWEGS, "gerade bedient"), (VERSORGT, "versorgt, wieder zuhause"),
            (OHNE_VORRAT, "Vorrat aufgebraucht"), (ABGEREIST, "Gebiet verlassen")]]
fig.legend(handles=legende, loc="lower center", ncol=6, fontsize=8, bbox_to_anchor=(0.5, 0.025))
fig.suptitle("Wie sich Aufbrüche über Nachbarschaften ausbreiten (50 × 50 Agenten)")
fig.text(0.01, 0.005, HINWEIS, fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(ERG / f"09_raeumliche_cluster{ENDUNG}.png", dpi=150)
plt.close(fig)

# =====================================================================================
# E) Unsicherheit der Kipppunkte (Review 2, W5)
# =====================================================================================
print("E) Unsicherheit der Kipppunkte: logistische Kurve, Bootstrap, Parameterzüge ...")
B_BOOT = 300 if SCHNELL else 1000
boot_rng = np.random.default_rng(11)
ki_boot, k_log = {}, {}
for name in SZENARIEN:
    g = bif[bif.szenario == name][["faktor", "gekippt"]].reset_index(drop=True)
    k_log[name] = logistisch_anpassen(g.faktor, g.gekippt)[0]
    gruppen = [grp.index.to_numpy() for _, grp in g.groupby("faktor")]
    werte = []
    for _ in range(B_BOOT):
        idx = np.concatenate([boot_rng.choice(ix, len(ix)) for ix in gruppen])
        werte.append(logistisch_anpassen(g.faktor[idx], g.gekippt[idx])[0])
    werte = np.array(werte)
    ki_boot[name] = np.nanpercentile(werte, [2.5, 97.5]) if np.isfinite(werte).mean() > 0.5 else (np.nan, np.nan)

# (ii) Schätzunsicherheit: Hazard-Koeffizienten ziehen und die Kipp-Kurve neu rechnen
kov = param.get("handeln_kovarianz")
# Statistikprüfung S3 (Nachtrag 10): vorher 12 Züge × 3 Läufe -> 2,5/97,5-Perzentil waren
# praktisch Minimum und Maximum. Jetzt 100 Züge mit je 1 Lauf pro Faktor; die Seeds sind über
# die Züge gleich (Common Random Numbers), damit der Zufall der Simulation die Streuung nicht
# aufbläht. Gezogen werden NUR die Hazard-Koeffizienten (und σ, Spiel-Verschiebung);
# Reaktions-, Zielwahl- und PADM-Modelle bleiben fest. Gerechnet nur für Szenarien mit
# einem Kipppunkt im Bereich.
N_ZUEGE = 20 if SCHNELL else 100
FAKTOREN_E = np.round(np.arange(0.25, 3.01, 0.25), 2)
LAEUFE_E = 1
ki_param, zug_werte = {}, {}
if kov is not None and np.all(np.isfinite(kov["matrix"])):
    namen, V = kov["namen"], np.array(kov["matrix"])
    mitte = np.array([param["handeln"].get(k, param["game_verschiebung"] if k == "game" else
                                         np.log(param["sd_person"]) if k == "log_sigma" else np.nan)
                      for k in namen])
    zuege = np.random.default_rng(12).multivariate_normal(mitte, V, N_ZUEGE)
    for name, sz in SZENARIEN.items():
        if not np.isfinite(k_log[name]):
            continue                      # kein Kipppunkt im Bereich -> nichts zu streuen
        k_zug = []
        for z_i, zug in enumerate(zuege):
            p_zug = {**param, "handeln": dict(param["handeln"])}
            for k, v in zip(namen, zug):
                if k == "game":
                    p_zug["game_verschiebung"] = float(v)
                elif k == "log_sigma":
                    p_zug["sd_person"] = float(np.exp(v))
                else:
                    p_zug["handeln"][k] = float(v)
            ff, yy = [], []
            _auf = [(f, lauf) for f in FAKTOREN_E for lauf in range(LAEUFE_E)]
            _dfs = laeufe_parallel([(p_zug, {**sz, "sozial_faktor": f}, 5000 + lauf) for f, lauf in _auf])  # CRN
            for (f, lauf), df in zip(_auf, _dfs):
                    ff.append(f)
                    yy.append(kipp_stunde(df) is not None)
            k_zug.append(logistisch_anpassen(ff, yy)[0])
        zug_werte[name] = np.array(k_zug)
        ki_param[name] = (np.nanpercentile(zug_werte[name], [2.5, 97.5])
                          if np.isfinite(zug_werte[name]).mean() > 0.5 else (np.nan, np.nan))
else:
    print("   (parameter.json ohne Kovarianzmatrix -> keine Parameterzüge; 02 neu ausführen)")

fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
for name in SZENARIEN:
    g = bif[bif.szenario == name]
    p_beob = g.groupby("faktor").gekippt.mean()
    axs[0].plot(p_beob.index, p_beob * 100, "o", ms=3, c=FARBEN[name], alpha=.6)
    if np.isfinite(k_log[name]):
        k50, s_ = logistisch_anpassen(g.faktor, g.gekippt)
        fx = np.linspace(0, 3, 200)
        axs[0].plot(fx, 100 / (1 + np.exp(-(fx - k50) / s_)), c=FARBEN[name],
                    label=f"{name}: {k50:.2f} [{ki_boot[name][0]:.2f}; {ki_boot[name][1]:.2f}]")
        axs[0].axvspan(*ki_boot[name], color=FARBEN[name], alpha=.12)
axs[0].axhline(50, c="grey", lw=.8)
axs[0].set(xlabel="Sozialer Einfluss (× geschätztes β_nachbarn)", ylabel="P(gekippt) (%)",
           title="(i) Logistische Kurve und 95-%-Bootstrap-Intervall\n(Monte-Carlo-Unsicherheit)")
axs[0].legend(fontsize=7, loc="lower right")
namen_sz = list(SZENARIEN)
for j, name in enumerate(namen_sz):
    if name in zug_werte:
        w = zug_werte[name][np.isfinite(zug_werte[name])]
        axs[1].scatter(w, np.full(len(w), j) + np.random.default_rng(j).uniform(-.12, .12, len(w)),
                       s=14, c=FARBEN[name], alpha=.7)
        axs[1].plot(ki_param[name], [j, j], c=FARBEN[name], lw=3, alpha=.5)
        axs[1].plot(k_log[name], j, "k|", ms=14)
axs[1].set_yticks(range(len(namen_sz)), namen_sz)
axs[1].set(xlabel="Kipppunkt (sozialer Faktor)",
           title=f"(ii) Kipppunkt je Zug der Hazard-Koeffizienten ({N_ZUEGE} Züge, 1 Lauf je Faktor)\n"
                 "Balken: 2,5–97,5 % der Züge · Strich: Schätzung · fest: Reaktion, Zielwahl, PADM")
for ax in axs:
    ax.axvline(1, c="grey", ls="--", lw=1); ax.grid(alpha=.3)
fig.text(0.01, 0.005, HINWEIS + " · Annahmen (Kapazitäten, Lager) sind hier NICHT variiert",
         fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(ERG / f"20_kipppunkt_unsicherheit{ENDUNG}.png", dpi=150)
plt.close(fig)

# =====================================================================================
# Zusammenfassung
# =====================================================================================
def wilson(k, n, z=1.96):
    """Wilson-Intervall für einen Anteil k/n (Statistikprüfung S12)."""
    if n == 0:
        return np.nan, np.nan
    p = k / n
    m = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(m - h, 0.0), min(m + h, 1.0)


def p_ki(name, f=1.0):
    g = bif[(bif.szenario == name) & (bif.faktor == f)].gekippt
    return wilson(int(g.sum()), len(g))


zus = pd.DataFrame([{"szenario": n, "kipppunkt_sozialer_faktor": round(kp_werte[n], 2),
                     "kipppunkt_interpoliert_kontrolle": round(kp_interpoliert[n], 2),
                     "kippt_ohne_sozialen_einfluss": bool(kippt_immer[n]),
                     "p_kipp_bei_faktor_1": kipp[n].loc[1.0],
                     "p_kipp_ki95_unten": round(p_ki(n)[0], 3), "p_kipp_ki95_oben": round(p_ki(n)[1], 3),
                     "laeufe_je_faktor": LAEUFE_B, "zuege_parameter": N_ZUEGE,
                     "kipppunkt_logistisch": round(k_log[n], 2),
                     "ki95_bootstrap_unten": round(ki_boot[n][0], 2), "ki95_bootstrap_oben": round(ki_boot[n][1], 2),
                     "ki95_parameter_unten": round(ki_param.get(n, (np.nan, np.nan))[0], 2),
                     "ki95_parameter_oben": round(ki_param.get(n, (np.nan, np.nan))[1], 2)} for n in kipp])
zus["bezugskapazitaet_anlaufstelle"] = KAP_REF
zus.to_csv(ERG / f"kipppunkte{ENDUNG}.csv", index=False)

print("\nGebiet verlassen (Mittel aus 30 Läufen):")
for name, m in mittel.items():
    print(f"   {name:24s}: nach 72 h abgereist {m.anteil_abgereist.iloc[-1]:.1%}, "
          f"höchstens {m.abreisen.max():.1f} Abreisen pro Stunde")
print("\nKritikalität (Mittel aus 30 Läufen):")
print(krit.round(2).to_string(index=False))
print("\nKapazitätsbedarf der Anlaufstelle (P(Kippen) ≤ 10 %; Bevölkerung: Anteil ≥ 12 h ohne Essen/Wasser):")
print(bedarf_tab.round(2).to_string(index=False))
print(f"\nKipppunkt (bei Bezugskapazität {KAP_REF} = Bedarf in R0) des sozialen Einflusses (Faktor, bei dem in 50 % der Läufe die Anlaufstelle ≥ 3 h am Stück überlastet ist):")
print(zus.to_string(index=False))
print(f"\nFrühwarnsignale, Kendalls τ bis zur Kipp-Stunde (Median; kippt = Faktor {faktor_nah}):")
print(taus.groupby("gruppe")[["kipp_stunde", "tau_varianz", "tau_ac1"]].median().round(2).to_string())
print("\nGrafiken und Tabellen in", ERG, "– alle Daten simuliert.")


# =====================================================================================
# F) Compound-Effekt: vollfaktorielles 2⁴-Design der vier Stressoren (seit Nachtrag 11)
# =====================================================================================
# Frage: Ist der Worst Case C3 schlimmer als die Summe seiner Teile? Die vier Stressoren
# (B1 Kälte, B2 späte Warnung, B3 Herdeneffekt, B4 Leuchttürme mit 1 Kraft) werden in allen
# 2⁴ = 16 Kombinationen gerechnet, jede mit denselben Seeds (gemeinsame Zufallszahlen: Lauf i
# hat in jeder Zelle dieselben Zufallszahlen und dasselbe Bevölkerungs-Replikat). Dadurch sind
# Differenzen zwischen Zellen viel genauer als die Zellen selbst.
#
#   Compound-Überschuss = (C3 − R0) − Σ_i (B_i − R0)
#     > 0 bei einem "Schaden"-Maß: die Stressoren verstärken sich (Synergie)
#     < 0: sie überlappen (wer schon unversorgt ist, kann es nicht doppelt werden)
#   Intervall: Bootstrap über Läufe (gepaart, 2.000 Ziehungen).
# Außerdem aus dem 2⁴-Design: Haupteffekte und alle Zweifach-Wechselwirkungen
# (Kontraste mit −1/+1-Kodierung, wie in der klassischen Versuchsplanung; ein Effekt ist die
# Differenz der Mittel "Faktor an" − "Faktor aus", gemittelt über alle anderen Faktoren).
# Und: die Hebel D1–D4 jeweils auf R0 und auf C3 – trägt ein Hebel auch unter Compound-Last?
import itertools

print("\nF) Compound-Effekt: 2⁴-Design der vier Stressoren und Hebel auf R0/C3 ...")
STRESSOREN = {"B1": ALLE["B1"]["abm"], "B2": ALLE["B2"]["abm"],
              "B3": ALLE["B3"]["abm"], "B4": ALLE["B4"]["abm"]}
LAEUFE_F = 4 if SCHNELL else 20
# Maße: Verlust in Stunden (Fläche unter 1 − Grad) bzw. Anteil am Ende, alle "mehr = schlechter"
MASSE_F = {"versorgungsverlust_h": lambda d: float((1 - d["versorgungsgrad"]).sum()),
           "anteil_luecke_lang": lambda d: float(d["je_luecke_lang"].iloc[-1]),
           "schutzverlust_h": lambda d: float((1 - d["schutzgrad"]).sum()),
           "wartestunden_ueberlastet_je_ew": lambda d: float(d["wartende_ueberlastet"].sum())}
MASS_TEXT = {"versorgungsverlust_h": "Versorgungsverlust (h)",
             "anteil_luecke_lang": "Anteil ≥ 12 h ohne Essen/Wasser",
             "schutzverlust_h": "Schutzverlust (h)",
             "wartestunden_ueberlastet_je_ew": "Wartestunden an überlasteten Orten je Ew."}


def kombi_szenario(an):
    """Szenario aus einer Menge eingeschalteter Stressoren (Reihenfolge egal, keine Überschneidung)."""
    sz = {}
    for b in an:
        sz.update(STRESSOREN[b])
    return sz


ZELLEN = [tuple(b for b, x in zip(STRESSOREN, bits) if x) for bits in itertools.product((0, 1), repeat=4)]
HEBEL_IDS = ["D1", "D2", "D3", "D4", "D1_C3", "D2_C3", "D3_C3", "D4_C3"]
_auf = ([("zelle", z, lauf) for z in ZELLEN for lauf in range(LAEUFE_F)]
        + [("hebel", h_, lauf) for h_ in HEBEL_IDS for lauf in range(LAEUFE_F)])
_dfs = laeufe_parallel([(param, kombi_szenario(x) if art == "zelle" else ALLE[x]["abm"], 7000 + lauf)
                        for art, x, lauf in _auf])
fak = []
for (art, x, lauf), df in zip(_auf, _dfs):
    zeile = {"art": art, "lauf": lauf, "zelle": "+".join(x) if art == "zelle" else x}
    if art == "zelle":
        zeile.update({b: int(b in x) for b in STRESSOREN})
    zeile.update({m: f(df) for m, f in MASSE_F.items()})
    fak.append(zeile)
fak = pd.DataFrame(fak)
fak.loc[fak.zelle == "", "zelle"] = "R0"
fak.to_csv(ERG / f"faktoriell_2hoch4_laeufe{ENDUNG}.csv", index=False)

zellen = fak[fak.art == "zelle"]
# Matrix Lauf × Zelle je Maß (gepaart über die Läufe)
def matrix(mass):
    return zellen.pivot(index="lauf", columns="zelle", values=mass)


C3_NAME = "B1+B2+B3+B4"
LEITER = [("R0", "R0"), ("C1", "B1+B2"), ("C2", "B1+B2+B3"), ("C3", C3_NAME)]
rng_b = np.random.default_rng(11)
B_BOOT = 2000
erg_f, leiter_rows = [], []
for mass in MASSE_F:
    M = matrix(mass)
    def ueberschuss(idx):
        m = M.iloc[idx].mean()
        return (m[C3_NAME] - m["R0"]) - sum(m[b] - m["R0"] for b in STRESSOREN)
    alle_idx = np.arange(len(M))
    punkt = ueberschuss(alle_idx)
    boot = np.array([ueberschuss(rng_b.integers(0, len(M), len(M))) for _ in range(B_BOOT)])
    m = M.mean()
    summe_einzel = sum(m[b] - m["R0"] for b in STRESSOREN)
    erg_f.append({"mass": mass, "R0": m["R0"], "C3": m[C3_NAME],
                  **{f"effekt_{b}": m[b] - m["R0"] for b in STRESSOREN},
                  "effekt_C3": m[C3_NAME] - m["R0"], "summe_einzeleffekte": summe_einzel,
                  "compound_ueberschuss": punkt,
                  "ki95_unten": np.percentile(boot, 2.5), "ki95_oben": np.percentile(boot, 97.5),
                  "ueberschuss_relativ_zur_summe": punkt / summe_einzel if summe_einzel else np.nan,
                  "laeufe_je_zelle": len(M)})
    # Leiter: tatsächlicher Wert vs. additive Vorhersage R0 + Σ Einzeleffekte der enthaltenen Stressoren
    for stufe, zelle in LEITER:
        enth = [] if zelle == "R0" else zelle.split("+")
        leiter_rows.append({"mass": mass, "stufe": stufe, "tatsaechlich": m[zelle],
                            "additiv": m["R0"] + sum(m[b] - m["R0"] for b in enth)})
erg_f = pd.DataFrame(erg_f)
erg_f.round(4).to_csv(ERG / f"compound_effekt{ENDUNG}.csv", index=False)
leiter = pd.DataFrame(leiter_rows)

# Haupteffekte und Zweifach-Wechselwirkungen (−1/+1-Kontraste über das ganze 2⁴-Design)
eff = []
for mass in MASSE_F:
    mz = zellen.groupby("zelle")[[mass, *STRESSOREN]].mean()
    x = {b: 2 * mz[b] - 1 for b in STRESSOREN}
    for k in (1, 2):
        for kombi in itertools.combinations(STRESSOREN, k):
            kontrast = np.prod([x[b] for b in kombi], axis=0)
            eff.append({"mass": mass, "effekt": " × ".join(kombi),
                        "wert": float((kontrast * mz[mass]).sum() / (len(mz) / 2))})
eff = pd.DataFrame(eff)
eff.round(4).to_csv(ERG / f"faktoriell_effekte{ENDUNG}.csv", index=False)

# Hebel: Wirkung auf R0 und auf C3 (Differenz zu R0 bzw. C3, gepaart über die Läufe)
hebel_rows = []
for mass in MASSE_F:
    basis = {"R0": matrix(mass)["R0"], "C3": matrix(mass)[C3_NAME]}
    h_m = fak[fak.art == "hebel"].pivot(index="lauf", columns="zelle", values=mass)
    for d in ("D1", "D2", "D3", "D4"):
        for auf, spalte in (("R0", d), ("C3", d + "_C3")):
            diff = h_m[spalte] - basis[auf]
            boot = [diff.iloc[rng_b.integers(0, len(diff), len(diff))].mean() for _ in range(B_BOOT)]
            hebel_rows.append({"mass": mass, "hebel": f"{d} {ALLE[d]['name']}", "auf": auf,
                               "wirkung": diff.mean(), "ki95_unten": np.percentile(boot, 2.5),
                               "ki95_oben": np.percentile(boot, 97.5)})
hebel_f = pd.DataFrame(hebel_rows)
hebel_f.round(4).to_csv(ERG / f"hebel_r0_c3{ENDUNG}.csv", index=False)

fig, axs = plt.subplots(2, len(MASSE_F), figsize=(5 * len(MASSE_F), 9))
for j, mass in enumerate(MASSE_F):
    ax = axs[0, j]
    l = leiter[leiter.mass == mass]
    ax.plot(l.stufe, l.tatsaechlich, "o-", c="tab:red", lw=2, label="tatsächlich (gerechnet)")
    ax.plot(l.stufe, l.additiv, "s--", c="tab:grey", label="Summe der Einzeleffekte")
    e = erg_f.set_index("mass").loc[mass]
    ax.set_title(f"{MASS_TEXT[mass]}\nÜberschuss C3: {e.compound_ueberschuss:+.3g} "
                 f"[{e.ki95_unten:+.3g}; {e.ki95_oben:+.3g}]", fontsize=10)
    ax.grid(alpha=.3)
    if j == 0:
        ax.legend(fontsize=8)
    ax = axs[1, j]
    hh_ = hebel_f[hebel_f.mass == mass]
    namen_h = list(dict.fromkeys(hh_.hebel))
    yy = np.arange(len(namen_h))
    for k, (auf, farbe) in enumerate((("R0", "tab:blue"), ("C3", "tab:red"))):
        t = hh_[hh_.auf == auf].set_index("hebel").loc[namen_h]
        ax.barh(yy + (k - .5) * .38, t.wirkung, height=.38, color=farbe, label=f"auf {auf}",
                xerr=[t.wirkung - t.ki95_unten, t.ki95_oben - t.wirkung], error_kw={"lw": .8})
    ax.axvline(0, c="k", lw=.8)
    ax.set_yticks(yy, namen_h if j == 0 else [""] * len(namen_h), fontsize=8)
    ax.invert_yaxis(); ax.grid(alpha=.3, axis="x")
    ax.set_title("Wirkung der Hebel (negativ = besser)", fontsize=10)
    if j == 0:
        ax.legend(fontsize=8)
fig.suptitle("Compound-Leiter R0 → C1 (Kälte + späte Warnung) → C2 (+ Herdeneffekt) → C3 (+ Leuchttürme mit "
             f"1 Kraft) gegen die Summe der Einzeleffekte · {LAEUFE_F} gepaarte Läufe je Zelle, 2⁴-Design")
fig.text(0.01, 0.005, HINWEIS + " · Intervalle: Bootstrap über Läufe (95 %)", fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(ERG / f"22_compound_leiter{ENDUNG}.png", dpi=150)
plt.close(fig)

print("\nCompound-Effekt (C3 − R0 − Σ Einzeleffekte, 95-%-Bootstrap):")
print(erg_f.round(3).to_string(index=False))
print("\nHaupteffekte und Zweifach-Wechselwirkungen (2⁴-Design):")
print(eff.pivot(index="effekt", columns="mass", values="wert").round(3).to_string())
print("\nHebel auf R0 und C3:")
print(hebel_f.pivot_table(index="hebel", columns=["mass", "auf"], values="wirkung").round(3).to_string())
