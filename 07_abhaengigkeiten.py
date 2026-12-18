"""
SCHRITT 7 – Service-Abhängigkeiten, Verkehrsnachfrage und Resilienzkurve
=========================================================================

Bezug zur Abteilung "Resilienz- und Risikomethodik" (Quellen nur aus kontext/lichte_forschung.md,
dort sind nur Projektbeschreibungen und Abstracts gelesen – deshalb überall "inspiriert von"):

  A) Service-Abhängigkeiten – inspiriert von den Service-Abhängigkeitsmodellen im DLR-Projekt
     PreKris (resiliente Krisenlogistik bei kaskadierenden KRITIS-Ausfällen).
     Tankstellen, Apotheken und Supermärkte brauchen Strom. Nur ein Teil hat Notstrom; der Rest
     arbeitet mit einer kleinen Rest-Kapazität. Reicht der Diesel nur begrenzt, fällt danach
     auch die Notstrom-Kapazität weg (Kaskade). Die Abhängigkeiten stehen als lesbare Tabelle
     in abm.ABHAENGIGKEITEN.

  B) Verkehrsnachfrage pro Stunde – als mögliche Schnittstelle zu einem agentenbasierten
     Verkehrsnachfragemodell (in PreKris ist dafür das DLR-Institut für Verkehrsforschung
     beteiligt). Ausgabe: Autofahrten pro Stunde nach Ziel, als CSV.

  C) Resilienzkurve – Leistung des Systems über die Zeit und drei Kennzahlen:
       Tiefe  = 1 − tiefster Wert der Kurve        (wie stark bricht die Leistung ein?)
       Dauer  = Stunden unter 95 % der Normalleistung (wie lange ist die Leistung gestört?)
       Fläche = Summe (1 − Leistung) über alle Stunden (Leistungsverlust in "Stunden")
     Für ZWEI Leistungsmaße, weil die Wahl des Maßes das Ergebnis beeinflusst (vgl. die von
     Halekotte, Mentges & Lichte 2024 beschriebene Lücke zwischen Resilienzverständnis und
     Resilienzmessung – nur Titel/Abstract bekannt):
       Servicegrad     = bediente / anstehende Personen pro Stunde (Sicht der Infrastruktur)
       Versorgungsgrad = Anteil der Anwesenden ohne offenen Bedarf (Sicht der Bevölkerung)

  D) Hebel "Notstrom-Anteil": Wie viel Leistungsverlust vermeidet mehr Notstrom?

ALLE DATEN SIND SIMULIERT. Alle Zahlen zu Notstrom, Rest-Kapazität und Diesel sind gesetzte
Annahmen, keine Daten über reale Tankstellen oder Apotheken.

Erzeugt in ergebnisse/:
  11_abhaengigkeiten.png, 12_verkehrsnachfrage.png, 13_resilienzkurve.png, 14_notstrom_hebel.png,
  abhaengigkeiten.csv, verkehrsnachfrage.csv, resilienz_kennzahlen.csv

Starten:  .venv/bin/python 07_abhaengigkeiten.py      (Laufzeit ca. 30 s)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                    # ohne Fenster, nur Dateien schreiben
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from abm import (ABHAENGIGKEITEN, STANDARD_SZENARIO, kapazitaet_effektiv, stromfaktor, lade, monte_carlo,
                 services_mit_kapazitaet, szenario_zusammenbauen, szenarien_laden)
import sys
# Seit Nachtrag 11: Standard = synthetische Bevölkerung von Sankt Augustin (56.060 Agenten,
# Replikate als zusätzliche Streuquelle); "--gitter" rechnet wie früher auf 2.500 Agenten.
import abm as _abm
if "--gitter" not in sys.argv:
    _abm.bevoelkerung_aktivieren(True)

ERG = Path(__file__).parent / "ergebnisse"
ERG.mkdir(exist_ok=True)
param, personen = lade()
AKT = param["aktionen"]                    # alle 5 Ziele
SERV = services_mit_kapazitaet(param)      # die 4 Ziele mit Kapazität
HINWEIS = "Simulierte Daten · Lern- und Demonstrationsmodell · Notstrom-Werte sind Annahmen" + " · " + _abm.bevoelkerung_beschreibung()
LAEUFE = 30
SCHWELLE = 0.95                            # unter 95 % Leistung gilt als "gestört"

# --- Szenarien ------------------------------------------------------------------------------
# Die gemeinsamen Szenarien aus daten/szenario.json (R0, B1–B4, C1–C3, D1–D4 auf R0 und C3, X1). R0
# enthält schon die realistische Notstrom-Lücke (nur wenige Läden, Tankstellen und Apotheken
# mit Notstrom) und die Kaskade (Diesel nach 20 h leer, nur die Anlaufstellen werden
# nachgetankt). Zum Vergleich "R0 + voller Notstrom": alle Services mit Notstrom und
# Nachschub (= die frühere, optimistische Annahme; eine sehr gut vorbereitete Kommune).
ALLE = szenarien_laden()
SZENARIEN = {f"{i} {e['name']}": e["abm"] for i, e in ALLE.items()}
VOLL = "R0 + voller Notstrom (Vergleich)"
SZENARIEN[VOLL] = {"notstrom_anteil": {"einkaufen": 1.0, "tanken": 1.0, "apotheke_arzt": 1.0},
                   "notstrom_stunden": None}
S1 = next(iter(SZENARIEN))
DIESEL_H = STANDARD_SZENARIO["notstrom_stunden"]
_cm = plt.get_cmap("tab20")
FARBEN = {name: _cm(i % 20) for i, name in enumerate(SZENARIEN)}
# Für Kurvenbilder nur die Leiter und zwei Hebel (sonst 18 Linien); Balken zeigen alle
KURVEN = [n for n in SZENARIEN if n.split(" ")[0] in ("R0", "C1", "C2", "C3", "D1", "D3")] + [VOLL]


def kennzahlen(q):
    """Drei Kennzahlen einer Resilienzkurve q (Werte 0–1, eine pro Stunde, Normal = 1)."""
    q = np.asarray(q, float)
    return {"tiefe": 1 - q.min(),                       # stärkster Einbruch
            "dauer_h": int((q < SCHWELLE).sum()),        # Stunden unter der Schwelle
            "flaeche_h": float((1 - q).sum())}           # Leistungsverlust in Stunden


# =============================================================================================
# Simulation aller Szenarien
# =============================================================================================
print(f"Simuliere {len(SZENARIEN)} Szenarien × {LAEUFE} Läufe ...")
laeufe = {name: monte_carlo(param, personen, sz, laeufe=LAEUFE) for name, sz in SZENARIEN.items()}

# Für die Website (seit Nachtrag 10): Verlauf je Szenario und Stunde mit 5–95-%-Band über die
# Läufe (Streuung einzelner Läufe, nicht die Unsicherheit des Mittels). Simulierte Daten.
_zeilen = []
for name, mc in laeufe.items():
    for mass in ("versorgungsgrad", "servicegrad", "je_luecke_lang"):
        g = mc.groupby("stunde")[mass]
        _t = pd.DataFrame({"mittel": g.mean(), "p05": g.quantile(0.05), "p95": g.quantile(0.95)})
        _t.columns = [f"{mass}_{c}" if c != "mittel" else mass for c in _t.columns]
        _zeilen.append(_t.assign(szenario=name))
_verlauf = pd.concat([pd.concat([z for z in _zeilen if z.szenario.iloc[0] == n], axis=1)
                      .loc[:, lambda d: ~d.columns.duplicated()] for n in laeufe])
_verlauf = _verlauf.reset_index()[["szenario", "stunde", "versorgungsgrad", "versorgungsgrad_p05",
                                    "versorgungsgrad_p95", "servicegrad", "servicegrad_p05", "servicegrad_p95",
                                    "je_luecke_lang", "je_luecke_lang_p05", "je_luecke_lang_p95"]]
_verlauf.round(4).to_csv(ERG / f"verlauf_szenarien{ENDUNG if 'ENDUNG' in globals() else ''}.csv", index=False)
mittel = {name: mc.groupby("stunde").mean() for name, mc in laeufe.items()}
# Einzelläufe (Nachtrag 11, für gepaarte Differenzen; Lauf i hat in jedem Szenario Seed i und
# dasselbe Bevölkerungs-Replikat)
pd.concat([_abm.lauf_kennzahlen(mc, szenario=name, seed_basis=0) for name, mc in laeufe.items()]) \
    .round(5).to_csv(ERG / "laeufe_szenarien_07.csv", index=False)

# =============================================================================================
# A) Abhängigkeiten: Tabelle + effektive Kapazität über die Zeit
# =============================================================================================
print("A) Service-Abhängigkeiten ...")
tab = pd.DataFrame(ABHAENGIGKEITEN)
tab.to_csv(ERG / "abhaengigkeiten.csv", index=False)

fig = plt.figure(figsize=(13, 7.5))
ax_t = fig.add_axes([0.02, 0.48, 0.96, 0.45]); ax_t.axis("off")
zellen = tab[["service", "haengt_ab_von", "wirkung", "parameter"]].values.tolist()
t = ax_t.table(cellText=zellen, colLabels=["Service", "hängt ab von", "Wirkung im Modell",
                                           "Parameter (abm.STANDARD_SZENARIO)"],
               loc="center", cellLoc="left", colWidths=[0.12, 0.2, 0.43, 0.25])
t.auto_set_font_size(False); t.set_fontsize(8); t.scale(1, 1.5)
ax_t.set_title("Service-Abhängigkeiten im Modell (inspiriert von PreKris, Werte sind Annahmen)",
               fontsize=11)
# Unten: effektive Kapazität je Service in der Kaskade, im Vergleich zur vollen Kapazität
ax_k = fig.add_axes([0.07, 0.08, 0.6, 0.33])
sz6 = szenario_zusammenbauen(SZENARIEN[S1])
stunden = np.arange(1, sz6["stunden"] + 1)
for a in SERV:
    # Nur die Stromabhängigkeit (ohne Öffnungszeiten und Aufstockung nach der Warnung),
    # damit die Kaskade sichtbar bleibt; abm.stromfaktor ist der Strom-Teil von kapazitaet_effektiv
    anteil = [stromfaktor(sz6, a, h) * 100 for h in stunden]
    ax_k.plot(stunden, anteil, lw=2, label=a.replace("_", "/"))
ax_k.axvline(DIESEL_H, c="k", ls=":"); ax_k.text(DIESEL_H + 1, 85, "Diesel leer", fontsize=8)
ax_k.set(xlabel="Stunden seit Stromausfall", ylabel="Kapazität (% von voll)", ylim=(-5, 105),
         title="R0 Grundszenario: verfügbare Kapazität (Strom-Teil)\n(Notstrom nur an wenigen "
               "Standorten; Diesel nach 20 h leer, Anlaufstellen werden nachgetankt)")
ax_k.legend(fontsize=8, loc="lower left"); ax_k.grid(alpha=.3)
ax_info = fig.add_axes([0.70, 0.08, 0.28, 0.33]); ax_info.axis("off")
ax_info.text(0, 1, "Strom-Teil der Kapazität (abm.stromfaktor):\n\n"
             "Kapazität × [ Notstrom-Anteil × D(t)\n"
             "            + (1 − Notstrom-Anteil) × Rest ]\n\n"
             "D(t) = 1, solange der Diesel reicht,\n"
             "       danach = Rest (Kaskade)\n\n"
             "Rest ohne Strom (Annahme):\n" +
             "\n".join(f"  {a}: {STANDARD_SZENARIO['rest_ohne_strom'][a]:.0%}" for a in SERV),
             va="top", fontsize=8, family="monospace")
fig.text(0.01, 0.005, HINWEIS, fontsize=7, color="grey")
fig.savefig(ERG / "11_abhaengigkeiten.png", dpi=150); plt.close(fig)

# =============================================================================================
# B) Verkehrsnachfrage: Autofahrten pro Stunde nach Ziel
# =============================================================================================
print("B) Verkehrsnachfrage ...")
spalten = [f"autofahrten_{a}" for a in AKT] + ["autofahrten"]
verkehr = pd.concat([m[spalten].assign(szenario=name).reset_index() for name, m in mittel.items()],
                    ignore_index=True)
verkehr = verkehr[["szenario", "stunde"] + spalten].round(2)
verkehr.to_csv(ERG / "verkehrsnachfrage.csv", index=False)

fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
for ax, name in zip(axs[:2], (VOLL, S1)):
    m = mittel[name]
    ax.stackplot(m.index, [m[f"autofahrten_{a}"] for a in AKT],
                 labels=[a.replace("_", " ") for a in AKT], alpha=.85)
    ax.set(xlabel="Stunden seit Stromausfall", ylabel="Autofahrten pro Stunde (Hinfahrten)",
           title=name)
    ax.grid(alpha=.3)
axs[0].legend(fontsize=7, loc="upper left")
axs[1].axvline(DIESEL_H, c="k", ls=":")
ymax = max(ax.get_ylim()[1] for ax in axs[:2])
for ax in axs[:2]:
    ax.set_ylim(0, ymax)
for name, m in ((n, mittel[n]) for n in KURVEN):
    axs[2].plot(m.index, m.autofahrten, c=FARBEN[name], lw=1.5, label=name)
axs[2].set(xlabel="Stunden seit Stromausfall", ylabel="Autofahrten pro Stunde, alle Ziele",
           title="Leiter R0 → C3 und Hebel")
axs[2].legend(fontsize=7); axs[2].grid(alpha=.3)
fig.suptitle("Verkehrsnachfrage aus dem Verhaltensmodell – mögliche Schnittstelle zu einem "
             "Verkehrsnachfragemodell (CSV: ergebnisse/verkehrsnachfrage.csv)")
fig.text(0.01, 0.005, HINWEIS + " · Annahme: Autobesitzer fahren immer mit dem Auto; "
         "Wiederholungsversuche nach dem Aufgeben zählen als neue Fahrt (Suchverkehr)",
         fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(ERG / "12_verkehrsnachfrage.png", dpi=150)
plt.close(fig)

# =============================================================================================
# C) Resilienzkurve und Kennzahlen
# =============================================================================================
print("C) Resilienzkurven ...")
zeilen = []
for name, mc in laeufe.items():
    for mass in ("servicegrad", "versorgungsgrad"):
        k = pd.DataFrame([kennzahlen(g[mass]) for _, g in mc.groupby("lauf")])
        zeilen.append({"szenario": name, "leistungsmass": mass,
                       "tiefe": k.tiefe.mean(), "dauer_h": k.dauer_h.mean(),
                       "flaeche_h": k.flaeche_h.mean(),
                       "flaeche_h_5pct": k.flaeche_h.quantile(.05),
                       "flaeche_h_95pct": k.flaeche_h.quantile(.95)})
kz = pd.DataFrame(zeilen)
kz.round(3).to_csv(ERG / "resilienz_kennzahlen.csv", index=False)

fig, axs = plt.subplots(1, 3, figsize=(16, 7), gridspec_kw={"width_ratios": [1, 1, 0.9]})
for ax, mass, titel in ((axs[0], "servicegrad", "Servicegrad (Sicht der Infrastruktur)"),
                        (axs[1], "versorgungsgrad", "Versorgungsgrad (Sicht der Bevölkerung)")):
    for name, mc in ((n, laeufe[n]) for n in KURVEN):
        g = mc.groupby("stunde")[mass]
        ax.fill_between(g.mean().index, g.quantile(.05) * 100, g.quantile(.95) * 100,
                        color=FARBEN[name], alpha=.12)
        ax.plot(g.mean() * 100, c=FARBEN[name], lw=1.8, label=name)
    ax.axhline(SCHWELLE * 100, c="grey", ls="--", lw=1)
    ax.set(xlabel="Stunden seit Stromausfall", ylabel="Leistung (%)", title=titel, ylim=(0, 103))
    ax.grid(alpha=.3)
axs[0].legend(fontsize=7, loc="lower left")
# Balken: Fläche des Leistungsverlusts je Szenario, für beide Maße
breite = 0.38
y = np.arange(len(SZENARIEN))
for i, (mass, farbe) in enumerate((("servicegrad", "tab:gray"), ("versorgungsgrad", "tab:cyan"))):
    d = kz[kz.leistungsmass == mass].set_index("szenario").loc[list(SZENARIEN)]
    axs[2].barh(y + (i - .5) * breite, d.flaeche_h, height=breite, color=farbe, label=mass,
                xerr=[d.flaeche_h - d.flaeche_h_5pct, d.flaeche_h_95pct - d.flaeche_h],
                error_kw={"lw": .8})
axs[2].set_yticks(y, list(SZENARIEN), fontsize=8); axs[2].invert_yaxis()
axs[2].set(xlabel="Fläche des Leistungsverlusts (Stunden × Anteil)",
           title="Leistungsverlust je Szenario\n(Balken = Mittel, Strich = 90 % der Läufe)")
axs[2].legend(fontsize=8); axs[2].grid(alpha=.3, axis="x")
fig.suptitle("Resilienzkurven: dieselbe Simulation, zwei Leistungsmaße – das Maß bestimmt mit, "
             "wie 'resilient' ein Szenario aussieht")
fig.text(0.01, 0.005, HINWEIS + f" · gestrichelt: Schwelle {SCHWELLE:.0%} für die Dauer",
         fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 0.94)); fig.savefig(ERG / "13_resilienzkurve.png", dpi=150)
plt.close(fig)

# =============================================================================================
# D) Hebel Notstrom-Anteil (Reagieren: Was bringt mehr Notstrom?)
# =============================================================================================
print("D) Hebel Notstrom-Anteil ...")
ANTEILE = np.round(np.arange(0, 1.01, 0.1), 2)
hebel = []
# Seit Nachtrag 10c (Gegencheck): Supermärkte gehören zum Hebel. Drei Kurven:
#   alle (Supermarkt + Tankstelle + Apotheke) mit Diesel unbegrenzt bzw. Standard-Diesel,
#   nur Supermärkte (Standard-Diesel) – zeigt, woher der Hebel kommt.
VARIANTEN_D = [("alle", None), ("alle", DIESEL_H), ("nur Supermärkte", DIESEL_H)]
for welche, diesel in VARIANTEN_D:
    for anteil in ANTEILE:
        if welche == "alle":
            na = {"einkaufen": anteil, "tanken": anteil, "apotheke_arzt": anteil}
        else:
            na = {"einkaufen": anteil}
        sz = {"notstrom_anteil": na, "notstrom_stunden": diesel}
        mc = monte_carlo(param, personen, sz, laeufe=15, seed=300)
        for mass in ("servicegrad", "versorgungsgrad"):
            f = [kennzahlen(g[mass])["flaeche_h"] for _, g in mc.groupby("lauf")]
            hebel.append({"diesel": ("unbegrenzt" if diesel is None else f"{diesel} h") + f", {welche}",
                          "notstrom_anteil": anteil, "leistungsmass": mass,
                          "flaeche_h": np.mean(f), "lo": np.quantile(f, .05),
                          "hi": np.quantile(f, .95),
                          "autofahrten_gesamt": mc.groupby("lauf").autofahrten.sum().mean()})
hebel = pd.DataFrame(hebel)
hebel.round(3).to_csv(ERG / "notstrom_hebel.csv", index=False)

fig, axs = plt.subplots(1, 2, figsize=(12, 4.5))
for (diesel, mass), g in hebel.groupby(["diesel", "leistungsmass"]):
    ls = "-" if mass == "servicegrad" else "--"
    c = {"unbegrenzt": "tab:purple"}.get(diesel.split(",")[0], "tab:brown") if "nur" not in diesel else "tab:green"
    axs[0].plot(g.notstrom_anteil * 100, g.flaeche_h, ls=ls, c=c, marker="o", ms=3,
                label=f"{mass}, Diesel {diesel}")
    axs[0].fill_between(g.notstrom_anteil * 100, g.lo, g.hi, color=c, alpha=.1)
axs[0].set(xlabel="Notstrom-Anteil (%) – alle: Supermarkt, Tankstelle, Apotheke",
           ylabel="Fläche des Leistungsverlusts (h)", title="Was bringt mehr Notstrom?")
axs[0].legend(fontsize=7); axs[0].grid(alpha=.3)
for diesel, g in hebel[hebel.leistungsmass == "servicegrad"].groupby("diesel"):
    c = {"unbegrenzt": "tab:purple"}.get(diesel.split(",")[0], "tab:brown") if "nur" not in diesel else "tab:green"
    axs[1].plot(g.notstrom_anteil * 100, g.autofahrten_gesamt, c=c, marker="o", ms=3,
                label=f"Diesel {diesel}")
axs[1].set(xlabel="Notstrom-Anteil (%) – alle: Supermarkt, Tankstelle, Apotheke",
           ylabel="Autofahrten in 72 h (Summe)", title="Weniger Notstrom -> mehr Suchverkehr")
axs[1].legend(fontsize=8); axs[1].grid(alpha=.3)
fig.text(0.01, 0.005, HINWEIS, fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(ERG / "14_notstrom_hebel.png", dpi=150)
plt.close(fig)

# =============================================================================================
# Zusammenfassung
# =============================================================================================
pd.set_option("display.width", 160)
print("\nResilienz-Kennzahlen (Mittel aus", LAEUFE, "Läufen):")
print(kz.drop(columns=["flaeche_h_5pct", "flaeche_h_95pct"]).round(2).to_string(index=False))
print("\nVerkehr: Autofahrten in 72 h und Spitzenstunde")
for name, m in mittel.items():
    print(f"   {name:34s}: {m.autofahrten.sum():6.0f} Fahrten, Spitze {m.autofahrten.max():5.1f}/h "
          f"in Stunde {m.autofahrten.idxmax()}")
print("\nGrafiken und Tabellen in", ERG, "– alle Daten simuliert.")

# =============================================================================================
# E) Dosis-Wirkung: Anteil der Haushalte mit Vorsorge nach BBK (seit Nachtrag 11)
# =============================================================================================
# Marvins Frage: "Sollte man bei Vorsorge nach BBK einstellen können, wie viele das haben?"
# Regler abm.STANDARD_SZENARIO["bbk_anteil"] (0–1, Haushaltsebene, zufällig ergänzt; wer laut
# Daten schon vorgesorgt hat, bleibt dabei). Gerechnet auf R0 und auf dem Worst Case C3.
print("E) Dosis-Wirkung BBK-Vorsorge ...")
BBK_ANTEILE = np.round(np.arange(0, 1.01, 0.1), 2)
LAEUFE_E = 10
dosis, dosis_laeufe = [], []
for basis in ("R0", "C3"):
    for anteil in BBK_ANTEILE:
        mc = monte_carlo(param, personen, {**ALLE[basis]["abm"], "bbk_anteil": float(anteil)},
                         laeufe=LAEUFE_E, seed=400)
        g = mc.groupby("lauf")
        dosis_laeufe.append(_abm.lauf_kennzahlen(mc, basis=basis, bbk_anteil=float(anteil), seed_basis=400))
        luecke = g.je_luecke_lang.last()
        dosis.append({"basis": basis, "bbk_anteil": anteil,
                      "bbk_anteil_ist": g.bbk_anteil_ist.first().mean(),
                      "status_quo": g.bbk_anteil_status_quo.first().mean(),
                      "versorgungsgrad": g.versorgungsgrad.mean().mean(),
                      "schutzgrad": g.schutzgrad.mean().mean(),
                      "anteil_luecke_lang": luecke.mean(),
                      "luecke_p05": luecke.quantile(.05), "luecke_p95": luecke.quantile(.95)})
dosis = pd.DataFrame(dosis)
pd.concat(dosis_laeufe).round(5).to_csv(ERG / "laeufe_bbk_dosis.csv", index=False)
dosis.round(4).to_csv(ERG / "bbk_dosis_wirkung.csv", index=False)
STATUS_QUO = STANDARD_SZENARIO["bbk_anteil"]        # Annahme 10 % (Spanne 5–20 %), szenario.json


def schwelle_5(d):
    """Kleinster Anteil, ab dem ≥ 12 h unversorgt dauerhaft unter 5 % liegt (linear interpoliert)."""
    x, y = d.bbk_anteil.to_numpy(), d.anteil_luecke_lang.to_numpy()
    for i in range(len(x)):
        if (y[i:] < 0.05).all():
            if i == 0:
                return x[0]
            return x[i - 1] + (y[i - 1] - 0.05) / (y[i - 1] - y[i]) * (x[i] - x[i - 1])
    return np.nan


schwellen = {b: schwelle_5(dosis[dosis.basis == b]) for b in ("R0", "C3")}
fig, axs = plt.subplots(1, 3, figsize=(16, 4.8))
for basis, farbe in (("R0", "tab:blue"), ("C3", "tab:red")):
    d = dosis[dosis.basis == basis]
    for ax, spalte, titel in ((axs[0], "anteil_luecke_lang", "Anteil ≥ 12 h ohne Essen/Wasser"),
                              (axs[1], "versorgungsgrad", "Versorgungsgrad (Mittel über 72 h)"),
                              (axs[2], "schutzgrad", "Schutzgrad (Mittel über 72 h)")):
        ax.plot(d.bbk_anteil * 100, d[spalte] * 100, "o-", c=farbe, label=f"{basis} {ALLE[basis]['name']}")
        if spalte == "anteil_luecke_lang":
            ax.fill_between(d.bbk_anteil * 100, d.luecke_p05 * 100, d.luecke_p95 * 100, color=farbe, alpha=.12)
        ax.set(title=titel, xlabel="Haushalte mit Vorsorge nach BBK (%)", ylabel="%")
for ax in axs:
    ax.axvspan(5, 20, color="k", alpha=.06)
    ax.axvline(STATUS_QUO * 100, c="k", ls=":", lw=1)
    ax.grid(alpha=.3)
axs[0].text(STATUS_QUO * 100 + 1, 0.95, f"Status quo (Annahme): {STATUS_QUO:.0%}\nSpanne 5–20 %", fontsize=8,
            transform=axs[0].get_xaxis_transform(), va="top")
axs[0].axhline(5, c="grey", ls="--", lw=1)
for basis, farbe in (("R0", "tab:blue"), ("C3", "tab:red")):
    if np.isfinite(schwellen[basis]):
        axs[0].axvline(schwellen[basis] * 100, c=farbe, ls="--", lw=1)
        axs[0].text(schwellen[basis] * 100 - 2, 9 if basis == "R0" else 12, f"{basis}: < 5 % ab {schwellen[basis]:.0%}",
                    color=farbe, fontsize=8, ha="right")
axs[0].legend(fontsize=8)
fig.suptitle("Dosis-Wirkung: Wie viele Haushalte müssten nach BBK vorsorgen? (10 Tage Essen und Wasser, "
             "Batterieradio, Bargeld, Hausapotheke, Powerbank)")
fig.text(0.01, 0.005, HINWEIS + f" · {LAEUFE_E} Läufe je Punkt\nStatus quo ca. 10 % (5–20 %), hergeleitet aus "
         "NeuENV 2013 (16,6 % mit Lebensmitteln für ca. 2 Wochen, BT-Drs. 20/3009) und YouGov/dpa 01/2026 "
         "(51 % mit ≥ 3 Tagen Vorrat); keine aktuelle repräsentative Zahl für den vollständigen BBK-Vorrat",
         fontsize=7, color="grey")
fig.tight_layout(rect=(0, 0.07, 1, 0.94)); fig.savefig(ERG / "23_bbk_dosis_wirkung.png", dpi=150)
plt.close(fig)
print(f"   Status quo (Annahme): {STATUS_QUO:.0%}; ≥ 12 h unversorgt < 5 % ab: "
      + ", ".join(f"{b} {v:.0%}" for b, v in schwellen.items()))
