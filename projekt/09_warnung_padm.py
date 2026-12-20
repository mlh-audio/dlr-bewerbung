"""
SCHRITT 9 – Warnung, Reaktion und Vertrauen: PADM und PMT im agentenbasierten Modell
===================================================================================

Was zeigt dieses Skript? (alle Daten simuliert, alle Szenario-Werte gesetzt)

  A) Wen erreicht eine Warnung, über welchen Kanal – mit und ohne Mobilfunkausfall?
     (PADM, Lindell & Perry 2012: Empfang -> Beachten -> Verstehen)
  B) Wie groß ist der Anteil der Nachfrage aus maladaptivem Verhalten?
     (PMT, Rogers 1975/1983: hohe Bedrohung + niedrige Bewältigung -> Horten/Verdrängen)
  C) Drei Szenarien:
       Warnmix      – Behörden warnen nur per App   vs.   App + Sirene + Radio
       Kampagne     – Selbstwirksamkeits-/Vorratskampagne im Vorfeld
                      (Bewältigung + 0,5 SD, Vorrat + 2 Tage)
       Vertrauen    – Vertrauen in Behörden 1 Skalenpunkt niedriger bzw. höher
     jeweils ohne und mit Mobilfunkausfall ab Stunde 8.
Quellen nur als Einordnung, bibliografische Angaben vor Veröffentlichung prüfen.

Kennzahlen je Szenario (Mittel aus LAEUFE Läufen):
  gewarnt_24h, verstanden_24h – Anteil der Anwesenden, den die Warnung bis Stunde 24
                                 erreicht hat bzw. der sie verstanden hat
  anteil_horten_nachfrage     – Anteil der Hortkäufe an allen Neuzugängen in Schlangen
  p_kipp                      – Anteil der Läufe, in denen ein Service ≥ 3 h am Stück
                                 überlastet ist (Definition wie in 05_kipppunkte.py),
                                 seit Nachtrag 7 mit 95-%-Wilson-Intervall (p_kipp_ki95_*)
  flaeche_servicegrad / flaeche_versorgungsgrad – Leistungsverlust in Stunden
  flaeche_schutzgrad – zweites Maß: Akutfall offen, Medikation leer oder stark ausgekühlt (h)
  flaeche_kalt, akutfall_stunden_offen, notruf_wartestunden – Bausteine dieses Maßes
                                 (wie in 07_abhaengigkeiten.py)

Erzeugt:
  ergebnisse/17_warnreichweite.png, 18_reaktionen.png, 19_padm_szenarien.png
  ergebnisse/warnreichweite.csv, padm_szenarien.csv

Aufruf:  .venv/bin/python 09_warnung_padm.py            (ca. 1 Minute)
         .venv/bin/python 09_warnung_padm.py --schnell  (weniger Läufe, Rauchtest)
"""
import json
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from abm import (KANAELE, REAKTIONEN_ABM, gekippt, lade, monte_carlo, services_mit_kapazitaet,
                 szenarien_laden)
# Seit Nachtrag 11: Standard = synthetische Bevölkerung von Sankt Augustin (56.060 Agenten,
# Replikate als zusätzliche Streuquelle); "--gitter" rechnet wie früher auf 2.500 Agenten.
import abm as _abm
if "--gitter" not in sys.argv:
    _abm.bevoelkerung_aktivieren(True)

ERG = Path(__file__).parent / "ergebnisse"
ERG.mkdir(exist_ok=True)
SCHNELL = "--schnell" in sys.argv
LAEUFE = 8 if SCHNELL else 30
# Der Rauchtest soll die echten Ergebnisse nicht überschreiben (wie 06 und 08)
ENDUNG = "_rauchtest" if SCHNELL else ""
FUSS = "Simulierte Daten · Lern- und Demonstrationsmodell · Szenario-Werte sind Annahmen · " + _abm.bevoelkerung_beschreibung()

t0 = time.time()
param, personen = lade()
AKT = services_mit_kapazitaet(param)


# Szenarien R0, B1–B4, C1–C3, D1–D4 (auf R0 und C3), X1 aus der gemeinsamen Datei daten/szenario.json
SZ = szenarien_laden()


def kippt(lauf):
    """Anlaufstelle ≥ 3 Stunden am Stück über Kapazität (abm.gekippt, wie in 05)."""
    return gekippt(lauf)


def wilson(k, n, z=1.96):
    """95-%-Intervall für einen Anteil k/n nach Wilson (Review 2, W5). Anders als
    p ± 1,96·SE bleibt es zwischen 0 und 1 und ist auch bei 0 von 30 Läufen sinnvoll."""
    if n == 0:
        return np.nan, np.nan
    p = k / n
    mitte = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    breite = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return max(0.0, mitte - breite), min(1.0, mitte + breite)


def kennzahlen(mc):
    """Kennzahlen eines Monte-Carlo-Ergebnisses (alle Läufe untereinander)."""
    h24 = mc[mc.stunde == 24]
    gekippt = [kippt(l) for _, l in mc.groupby("lauf")]
    ki = wilson(sum(gekippt), len(gekippt))
    return {
        "gewarnt_24h": h24["anteil_gewarnt"].mean(),
        "verstanden_24h": h24["anteil_verstanden"].mean(),
        "anteil_horten_nachfrage": mc["nachfrage_maladaptiv"].sum() / max(mc["neu_in_schlange"].sum(), 1),
        "p_kipp": np.mean(gekippt),
        "p_kipp_ki95_unten": ki[0], "p_kipp_ki95_oben": ki[1],
        "flaeche_servicegrad": (1 - mc["servicegrad"]).sum() / mc["lauf"].nunique(),
        "flaeche_versorgungsgrad": (1 - mc["versorgungsgrad"]).sum() / mc["lauf"].nunique(),
        "abgereist_72h": mc[mc.stunde == mc.stunde.max()]["anteil_abgereist"].mean(),
        "ohne_wasser_72h": mc[mc.stunde == mc.stunde.max()]["anteil_ohne_wasser"].mean(),
        "kauf_ohne_geld": mc["kauf_ohne_geld"].sum() / mc["lauf"].nunique(),
        # Zweites Maß (Nachtrag 10c): Schutzverlust = Akutfälle offen, Medikation leer oder stark
        # ausgekühlt; dazu einzeln: Kälte-Personenstunden-Anteil und offene Akutfall-Stunden je Lauf
        "flaeche_schutzgrad": (1 - mc["schutzgrad"]).sum() / mc["lauf"].nunique(),
        "flaeche_kalt": mc["anteil_kalt"].sum() / mc["lauf"].nunique(),
        "akutfall_stunden_offen": mc["akut_offen"].sum() / mc["lauf"].nunique(),
        "notruf_wartestunden": mc["notruf_wartet"].sum() / mc["lauf"].nunique(),
        "wartestunden_ueberlastet_je_ew": mc["wartende_ueberlastet"].sum() / mc["lauf"].nunique(),
    }


# =============================================================================
# A) Warnreichweite je Kanal
# =============================================================================
print(f"A) Warnreichweite je Kanal ({LAEUFE} Läufe je Szenario) ...")
FARBEN = {"app": "#1f77b4", "cb": "#6baed6", "social": "#9ecae1", "radio": "#ff7f0e",
          "batterieradio": "#fdae6b", "sirene": "#d62728", "nachbarn": "#2ca02c", "info": "#9467bd"}
NAMEN = {"app": "Warn-App", "cb": "Cell Broadcast", "social": "soziale Medien", "radio": "Autoradio",
         "batterieradio": "Batterieradio", "sirene": "Sirene", "nachbarn": "Nachbarn",
         "info": "eigene Informationssuche"}
REIHE = ["app", "cb", "social", "radio", "batterieradio", "sirene", "nachbarn", "info"]
mittel, tabelle = {}, []
for titel, sz in [("R0 Grundszenario: Mobilfunk fällt gestuft aus", SZ["R0"]["abm"]),
                  ("D2 Robuster Mobilfunk (alle Masten mit Notstrom)", SZ["D2"]["abm"])]:
    mc = monte_carlo(param, personen, sz, laeufe=LAEUFE, seed=100)
    mittel[titel] = mc.groupby("stunde").mean(numeric_only=True)
    for h in (12, 24, 72):
        zeile = {"szenario": titel, "stunde": h}
        for k in REIHE:
            zeile[k] = mittel[titel].loc[h, f"empfangen_{k}"]
        zeile.update({"gesamt": mittel[titel].loc[h, "anteil_gewarnt"],
                      "beachtet": mittel[titel].loc[h, "anteil_beachtet"],
                      "verstanden": mittel[titel].loc[h, "anteil_verstanden"]})
        tabelle.append(zeile)
tabelle = pd.DataFrame(tabelle)
tabelle.to_csv(ERG / f"warnreichweite{ENDUNG}.csv", index=False)
print(tabelle.to_string(index=False, float_format=lambda x: f"{x:.2f}"))

fig, axs = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
for ax, (titel, m) in zip(axs, mittel.items()):
    ax.stackplot(m.index, [m[f"empfangen_{k}"] * 100 for k in REIHE],
                 labels=[NAMEN[k] for k in REIHE], colors=[FARBEN[k] for k in REIHE], alpha=0.85)
    ax.plot(m.index, m["anteil_beachtet"] * 100, "k--", lw=1.5, label="beachtet")
    ax.plot(m.index, m["anteil_verstanden"] * 100, "k:", lw=2, label="verstanden")
    ax.axvline(12, color="gray", lw=0.8)
    ax.text(12.5, 3, "Warnung", fontsize=8, color="gray")
    ax.plot(m.index, m["anteil_netz"] * 100, color="gray", lw=1, ls="-.", label="mit Netz und Akku")
    ax.set(title=titel, xlabel="Stunden seit Stromausfall", xlim=(1, 72), ylim=(0, 100))
    ax.grid(alpha=.3)
axs[0].set_ylabel("Anteil der Bevölkerung (%)\nFläche = Kanal, über den die Warnung ZUERST ankam")
axs[1].legend(fontsize=8, loc="lower right", ncol=2)
fig.suptitle("PADM: Empfang, Beachten und Verstehen einer Warnung je Kanal (Mittel aus "
             f"{LAEUFE} Läufen)")
fig.text(0.01, 0.01, FUSS + " · App, Cell Broadcast und soziale Medien brauchen Mobilfunk",
         fontsize=8, color="gray")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(ERG / f"17_warnreichweite{ENDUNG}.png", dpi=150)
plt.close(fig)

# =============================================================================
# B) Reaktionen und maladaptive Nachfrage
# =============================================================================
print("\nB) Reaktionen und maladaptive Nachfrage ...")
GRUND = {f"{i} {e['name']}": e["abm"] for i, e in SZ.items()}
reak, mal_zeit = [], {}
for name, sz in GRUND.items():
    mc = monte_carlo(param, personen, sz, laeufe=LAEUFE, seed=200)
    summe = {r: mc[f"reaktion_{r}"].sum() / LAEUFE for r in REAKTIONEN_ABM}
    reak.append({"szenario": name, **summe,
                 "anteil_horten_nachfrage": mc["nachfrage_maladaptiv"].sum() / max(mc["neu_in_schlange"].sum(), 1)})
    mal_zeit[name] = mc.groupby("stunde")[["nachfrage_maladaptiv", "neu_in_schlange"]].mean()
reak = pd.DataFrame(reak)
print(reak.to_string(index=False, float_format=lambda x: f"{x:.2f}"))

fig, axs = plt.subplots(1, 2, figsize=(13, 5))
FR = {"adaptiv": "#2ca02c", "abwarten": "#bbbbbb", "informieren": "#1f77b4", "horten": "#d62728",
      "verdraengen": "#9467bd"}
unten = np.zeros(len(reak))
for r in ["adaptiv", "abwarten", "informieren", "horten", "verdraengen"]:
    axs[0].barh(reak["szenario"], reak[r], left=unten, color=FR[r], label=r)
    unten += reak[r]
axs[0].invert_yaxis()
axs[0].set(xlabel="gewählte Reaktionen je Lauf (Neubewertung bei Beginn, erster Warnung,\n"
                  "Umweltreiz, Kälte, Ende der Infosuche; Reaktion = Zustand)",
           title="Gesamtreaktion der Agenten (PMT)")
axs[0].legend(fontsize=8, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.15))
m = mal_zeit[next(iter(GRUND))]
axs[1].fill_between(m.index, 0, m["neu_in_schlange"], color="#cccccc", label="alle Neuzugänge in Schlangen")
axs[1].fill_between(m.index, 0, m["nachfrage_maladaptiv"], color=FR["horten"], label="davon Hortkäufe")
axs[1].set(xlabel="Stunden seit Stromausfall", ylabel="Personen pro Stunde",
           title=f"Nachfrage ohne Bedarf (R0 Grundszenario):\nHortkäufe = "
                 f"{reak.anteil_horten_nachfrage[0]:.0%} der Neuzugänge")
axs[1].legend(fontsize=8); axs[1].grid(alpha=.3)
fig.text(0.01, 0.01, FUSS, fontsize=8, color="gray")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(ERG / f"18_reaktionen{ENDUNG}.png", dpi=150)
plt.close(fig)

# =============================================================================
# C) Szenarien Warnmix, Kampagne, Vertrauen
# =============================================================================
print("\nC) Szenarien und Regler (Warnmix, Kampagne, Vertrauen) ...")
# Alle Szenarien aus daten/szenario.json, dazu die Regler, jeweils auf das Grundszenario R0
# angewendet. "Verstärkung ohne Warnung" trennt den Kapazitätseffekt der Warnung vom
# Verhaltenseffekt (zusammen mit X1, keine Warnung).
VARIANTEN = {f"{i} {e['name']}": e["abm"] for i, e in SZ.items()}
REGLER = {
    "Regler: Verstärkung ohne Warnung": {"warnung_ab": None, "aufstockung_ab": 12},
    "Regler: Warnmix nur App": {"warnkanaele": ["app"]},
    "Regler: Warnmix App + Sirene + Radio": {"warnkanaele": ["app", "sirene", "radio", "batterieradio"]},
    "Regler: Kampagne (Bewältigung +0,5 SD, Vorrat +2 Tage)": {"kampagne_bewaeltigung": 0.5,
                                                               "kampagne_vorrat_tage": 2.0},
    "Regler: Vertrauen niedrig (−1)": {"vertrauen_verschiebung": -1.0},
    "Regler: Vertrauen hoch (+1)": {"vertrauen_verschiebung": 1.0},
    # Sensitivität (Nachtrag 11): Batterieradio wie Spanien 2025 statt 25 %
    "Regler: Batterieradio 50 % (Spanien 2025)": {"batterieradio_anteil": 0.50},
    # Sensitivität (Nachtrag 11): die andere Mobilfunk-Kurve aus daten/szenario.json
    **{f"Regler: Mobilfunk-Kurve {k}": {"netz_kurve": v["verfuegbarkeit"]}
       for k, v in json.loads((Path(__file__).parent / "daten" / "szenario.json").read_text(encoding="utf-8"))
       ["netz"]["varianten"].items()
       if k != json.loads((Path(__file__).parent / "daten" / "szenario.json").read_text(encoding="utf-8"))
       ["netz"]["standard_variante"]},
    # Sensitivität (Nachtrag 11): Status quo der BBK-Vorsorge 5 % bzw. 20 % statt 10 %
    "Regler: BBK-Vorsorge 5 % (untere Spanne)": {"bbk_anteil": 0.05},
    "Regler: BBK-Vorsorge 20 % (obere Spanne)": {"bbk_anteil": 0.20},
    # Statistikprüfung S5: Spiel- und Survey-Niveau sind beide hypothetisch; Spanne zeigen
    "Regler: Survey-Niveau (ohne Spiel-Effekt)": {"absicht_korrektur": False},
    # Statistikprüfung S4: alte Annahme, Erstereignis-Rate auch für Folgegänge
    "Regler: Folgegänge mit Hazard-Rate (alt)": {"folgegang_modus": "hazard"},
}
VARIANTEN.update(REGLER)
zeilen, laeufe_09 = [], []
for name, sz in VARIANTEN.items():
    mc = monte_carlo(param, personen, sz, laeufe=LAEUFE, seed=300)
    laeufe_09.append(_abm.lauf_kennzahlen(mc, variante=name, seed_basis=300))
    sid = name.split()[0] if name.split()[0] in SZ else ""
    zeilen.append({"id": sid, "gruppe": SZ[sid]["gruppe"] if sid else "Regler", "variante": name,
                   "kontext": SZ[sid]["kontext"] if sid else "auf R0 angewendet", **kennzahlen(mc)})
szen = pd.DataFrame(zeilen)
# Einzelläufe (Nachtrag 11): gepaart über Varianten (gleiche Seeds 300 + lauf, gleiche Replikate)
pd.concat(laeufe_09).round(5).to_csv(ERG / f"laeufe_szenarien_09{ENDUNG}.csv", index=False)
szen.to_csv(ERG / f"padm_szenarien{ENDUNG}.csv", index=False)
print(szen.drop(columns="kontext").to_string(index=False, float_format=lambda x: f"{x:.2f}"))

MASSE = [("gewarnt_24h", "Warnung erreicht\nbis 24 h (%)", 100),
         ("verstanden_24h", "Warnung verstanden\nbis 24 h (%)", 100),
         ("p_kipp", "Kipp-Wahrscheinlichkeit Anlaufstelle\n(%, ≥ 3 h; 95-%-Wilson-Intervall)", 100),
         ("flaeche_versorgungsgrad", "Versorgungsverlust\nVersorgungsgrad (h)", 1),
         ("flaeche_schutzgrad", "Schutzverlust (h)\nAkutfall, Medikation, Kälte", 1),
         ("wartestunden_ueberlastet_je_ew", "Wartestunden an\nüberlasteten Orten je Ew.", 1),
         ("abgereist_72h", "abgereist\nbis 72 h (%)", 100)]
fig, axs = plt.subplots(1, len(MASSE), figsize=(24, 9), sharey=True)
y = np.arange(len(VARIANTEN))
farben = ["#999999" if v.startswith("Regler") else "#1f77b4" for v in VARIANTEN]
for ax, (spalte, titel, faktor) in zip(axs, MASSE):
    teil = szen.set_index("variante").loc[list(VARIANTEN)]
    werte = teil[spalte] * faktor
    fehler = None
    if spalte == "p_kipp":     # Wilson-Intervall (95 %) für die Kipp-Wahrscheinlichkeit
        fehler = np.vstack([werte - teil["p_kipp_ki95_unten"] * 100, teil["p_kipp_ki95_oben"] * 100 - werte])
    ax.barh(y, werte, height=0.7, color=farben, xerr=fehler,
            error_kw={"lw": 1, "capsize": 2, "ecolor": "k"})
    ax.set_title(titel, fontsize=10)
    ax.grid(alpha=.3, axis="x")
axs[0].set_yticks(y, list(VARIANTEN), fontsize=9)
axs[0].invert_yaxis()
fig.suptitle(f"Szenarien (blau, aus daten/szenario.json) und Regler auf R0 (grau), "
             f"Mittel aus {LAEUFE} Läufen")
fig.text(0.01, 0.01, FUSS, fontsize=8, color="gray")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(ERG / f"19_padm_szenarien{ENDUNG}.png", dpi=150)
plt.close(fig)

print(f"\nFertig in {time.time() - t0:.0f} s. Grafiken 17–19{ENDUNG} in {ERG} – alle Daten simuliert.")
