"""
V2 – Warnung und Informationskette: Warum informiert das Modell zu schnell? (Muster M10)
========================================================================================

Muster M10 (validierung/muster.json, präregistriert, NIE Kalibrierziel): Münsterland 2005,
Kanäle von damals (kein Cell Broadcast, keine App, Radio meldet nach etwa 1 h). Nach etwa 5 h
war erst die Hälfte informiert (Ziel 50 %, grün 30–70 %, gelb 15–85 %; Quelle aus zweiter
Hand, „zu prüfen“). Version 1 lag bei 75 % (gelb), Version 2 bei 93 % (rot).

Dieses Skript ANALYSIERT nur, es stellt keinen Parameter auf M10 ein (Projektregel: kein Tuning
an Validierungsmustern). Fragen:
  A) Über welchen Kanal erfahren die Menschen zuerst von der Warnung (Stunde 1–24)?
  B) Welcher Mechanismus treibt den Unterschied V1 → V2? Knockouts in der Münsterland-Variante:
     ohne Netz-Warnung im Haus, ohne Telefon/Gruppen, ohne persönliche Weitergabe
     (Mundpropaganda), ohne Lautsprecherwagen, ohne komplexe Ansteckung, ganz ohne soziales
     Netz (Warnung wie V1) und mit V1-Bevölkerung (Lader wie V1).
  C) Wie stark hängt M10 an den unsicheren Raten? Spannen aus szenario.json (Design S):
     netz_haus_rate 0,3–0,9 und netz_telefon_rate 0,1–0,6, dazu die Empfangsrate der
     persönlichen Weitergabe (empfang_pro_stunde.nachbarn) × 0,25/0,5/1. Ergebnis als
     Kurve, nicht als neuer Standardwert.

ALLE DATEN SIMULIERT. Erkundend, nicht präregistriert.
Ausgabe: ergebnisse/v2_warnung_kanaele.csv, v2_warnung_knockout.csv, v2_warnung_spannen.csv,
         v2_warnung.json, 27_v2_warnung.png
Starten: .venv/bin/python 14_v2_warnung.py   (≈ 400 Läufe, mit 8 Prozessen rund 8 min)
         .venv/bin/python 14_v2_warnung.py --schnell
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

import abm

SCHNELL = "--schnell" in sys.argv
ENDUNG = "_rauchtest" if SCHNELL else ""
ERG = Path(__file__).parent / "ergebnisse"
T0 = time.time()
FAKTOREN, BASIS = abm.faktoren_laden()
MUSTER = json.loads((Path(__file__).parent / "validierung" / "muster.json").read_text(encoding="utf-8"))
MUENSTER = MUSTER["varianten"]["muensterland_2005"]["abm"] if "varianten" in MUSTER else None
if MUENSTER is None:                                          # Varianten stehen im letzten Block
    MUENSTER = next(v["muensterland_2005"]["abm"] for v in MUSTER.values()
                    if isinstance(v, dict) and "muensterland_2005" in v)
M10 = next(m for m in MUSTER["muster"] if m["id"] == "M10")
SEEDS = list(range(4)) if SCHNELL else list(range(20))
HINWEIS = "Simulierte Daten · Münsterland-Variante auf der V2-Basis · erkundend, nicht präregistriert, nicht kalibriert"


def basis_v2(extra=None):
    return {**abm.zelle_szenario({}, FAKTOREN, BASIS), **MUENSTER, **(extra or {})}


def ep_mal(faktor):
    """Empfangsraten mit der persönlichen Weitergabe (Kanal nachbarn) × faktor."""
    ep = dict(abm.szenario_zusammenbauen(basis_v2())["empfang_pro_stunde"])
    ep["nachbarn"] = ep["nachbarn"] * faktor
    return {"empfang_pro_stunde": ep}


def rechne(varianten, lader):
    """varianten: {name: szenario}; lader: Bevölkerungs-Schalter. → Tabelle je Lauf und Stunde."""
    abm.bevoelkerung_aktivieren(**lader)
    param, personen = abm.lade()
    namen = list(varianten)
    plan = [{"seed": s, "szenario": varianten[n], "verlauf": True} for n in namen for s in SEEDS]
    _, _, vl = abm.plan_rechnen(param, personen, plan, fortschritt=False)
    teile = []
    for i, (n, s) in enumerate([(n, s) for n in namen for s in SEEDS]):
        d = vl[i]
        spalten = ["stunde", "anteil_gewarnt"] + [c for c in d.columns if c.startswith("empfangen_")]
        teile.append(d[spalten].assign(variante=n, seed=s))
    return pd.concat(teile, ignore_index=True)


LADER_V2 = BASIS["bevoelkerung"]
LADER_V1 = {k: v for k, v in LADER_V2.items()}
LADER_V1.update({"netz": False})

# ------------------------------------------------------------------------------------------
# A + B: Kanäle und Knockouts
# ------------------------------------------------------------------------------------------
KO = {
    "V2 (Münsterland)": basis_v2(),
    "ohne Warnung im Haus": basis_v2({"netz_haus_rate": 0.0}),
    "ohne Telefon/Gruppen": basis_v2({"netz_telefon_rate": 0.0, "netz_gruppe_rate": 0.0}),
    "ohne persönliche Weitergabe": basis_v2(ep_mal(0.0)),
    "alle Netz-Wege aus":
        basis_v2({"netz_haus_rate": 0.0, "netz_telefon_rate": 0.0, "netz_gruppe_rate": 0.0, **ep_mal(0.0)}),
    "ohne Lautsprecherwagen": basis_v2({"lautsprecher_empfang": 0.0}),
    "ohne komplexe Ansteckung": basis_v2({"komplexe_ansteckung": False}),
}
print(f"A/B) {len(KO)} Varianten × {len(SEEDS)} Seeds (V2-Bevölkerung) ...")
tab = rechne(KO, LADER_V2)
print(f"   {time.time() - T0:.0f} s")
print("    V1-Vergleich: Warnung ohne Netz-Schicht (netz=False), sonst V2-Basis ...")
tab_v1 = rechne({"ohne soziales Netz (Warnung wie V1)": {**basis_v2(), "netz_v2": False, "komplexe_ansteckung": False}},
                {**LADER_V2, "netz": False})
tab = pd.concat([tab, tab_v1], ignore_index=True)
print(f"   {time.time() - T0:.0f} s")

h5 = tab[tab.stunde == 5].groupby(["variante", "seed"]).anteil_gewarnt.mean().unstack()
ref = h5.loc["V2 (Münsterland)"]
ko_tab = []
for v in h5.index:
    d = h5.loc[v] - ref
    ko_tab.append({"variante": v, "gewarnt_5h": h5.loc[v].mean(), "diff_zu_v2": d.mean(),
                   "ki_unten": d.mean() - 1.96 * d.std(ddof=1) / np.sqrt(len(d)),
                   "ki_oben": d.mean() + 1.96 * d.std(ddof=1) / np.sqrt(len(d)),
                   "ampel": ("grün" if M10["gruen"][0] <= h5.loc[v].mean() <= M10["gruen"][1] else
                             "gelb" if M10["gelb"][0] <= h5.loc[v].mean() <= M10["gelb"][1] else "rot")})
ko_tab = pd.DataFrame(ko_tab).sort_values("gewarnt_5h", ascending=False)
ko_tab.to_csv(ERG / f"v2_warnung_knockout{ENDUNG}.csv", index=False)

kanal = (tab[tab.variante == "V2 (Münsterland)"].groupby("stunde")
         [[c for c in tab.columns if c.startswith("empfangen_")] + ["anteil_gewarnt"]].mean())
kanal = kanal.loc[:, (kanal.max() > 0.001) | (kanal.columns == "anteil_gewarnt")]
kanal_v1 = (tab[tab.variante == "ohne soziales Netz (Warnung wie V1)"].groupby("stunde")
            [[c for c in tab.columns if c.startswith("empfangen_")] + ["anteil_gewarnt"]].mean())
kanal.reset_index().to_csv(ERG / f"v2_warnung_kanaele{ENDUNG}.csv", index=False)

# ------------------------------------------------------------------------------------------
# C: Spannen der unsicheren Raten (Design S), nicht kalibriert
# ------------------------------------------------------------------------------------------
SP = {}
for r in ([0.3, 0.9] if SCHNELL else [0.0, 0.3, 0.5, 0.7, 0.9]):
    SP[f"haus {r}"] = ("netz_haus_rate", r, basis_v2({"netz_haus_rate": r}))
for r in ([0.1, 0.6] if SCHNELL else [0.0, 0.1, 0.3, 0.6]):
    SP[f"telefon {r}"] = ("netz_telefon_rate", r, basis_v2({"netz_telefon_rate": r}))
for r in ([0.25, 1.0] if SCHNELL else [0.0, 0.25, 0.5, 1.0]):
    SP[f"persönlich ×{r}"] = ("nachbarn_faktor", r, basis_v2(ep_mal(r)))
print(f"C) Spannen: {len(SP)} Varianten ...")
tab_sp = rechne({k: v[2] for k, v in SP.items()}, LADER_V2)
sp = (tab_sp[tab_sp.stunde == 5].groupby("variante").anteil_gewarnt.agg(["mean", "std", "count"]).reset_index())
sp["parameter"] = sp.variante.map(lambda v: SP[v][0])
sp["wert"] = sp.variante.map(lambda v: SP[v][1])
sp.to_csv(ERG / f"v2_warnung_spannen{ENDUNG}.csv", index=False)
print(f"   {time.time() - T0:.0f} s")

# ------------------------------------------------------------------------------------------
# Abbildung
# ------------------------------------------------------------------------------------------
NAMEN = {"empfangen_radio": "Autoradio", "empfangen_batterieradio": "Batterieradio", "empfangen_sirene": "Sirene",
         "empfangen_nachbarn": "soziales Netz",
         "empfangen_lautsprecher": "Lautsprecherwagen", "empfangen_info": "eigene Suche",
         "empfangen_app": "App", "empfangen_cb": "Cell Broadcast", "empfangen_social": "soziale Medien"}
fig, ax = plt.subplots(1, 3, figsize=(18, 6), gridspec_kw={"width_ratios": [1.15, 1, 1]})
a = ax[0]
k = kanal.loc[kanal.index <= 24]
spalten = [c for c in k.columns if c.startswith("empfangen_")]
a.stackplot(k.index, *[k[c] for c in spalten], labels=[NAMEN.get(c, c) for c in spalten], alpha=0.85)
a.plot(kanal_v1.loc[kanal_v1.index <= 24].anteil_gewarnt, "k--", lw=1.5, label="gesamt ohne Netz-Schicht (wie V1)")
a.axvline(5, color="grey", ls=":"); a.plot([5], [M10["zielwert"]], "D", color="green", ms=8, label="M10: Ziel nach 5 h")
a.set(xlabel="Stunde", ylabel="Anteil gewarnt (nach erstem Kanal)", title="A  Wer warnt zuerst? (Münsterland-Kanäle)",
      ylim=(0, 1))
a.legend(fontsize=7, loc="lower right", framealpha=0.95)
a = ax[1]
y = np.arange(len(ko_tab))
farbe = ko_tab.ampel.map({"grün": "#2ca02c", "gelb": "#ff9f0e", "rot": "#d62728"})
a.barh(y, ko_tab.gewarnt_5h, color=farbe)
a.set_yticks(y, ko_tab.variante, fontsize=8)
a.axvspan(*M10["gruen"], color="green", alpha=0.08); a.axvline(M10["zielwert"], color="green", ls="--")
a.set(xlabel="Anteil gewarnt nach 5 h", title="B  Knockouts: was treibt die Geschwindigkeit?", xlim=(0, 1))
a.invert_yaxis()
a = ax[2]
for par, stil in (("netz_haus_rate", "-o"), ("netz_telefon_rate", "-s"), ("nachbarn_faktor", "-^")):
    t = sp[sp.parameter == par].sort_values("wert")
    a.plot(t.wert, t["mean"], stil, label={"netz_haus_rate": "Warnung im Haus (Rate je h)",
                                          "netz_telefon_rate": "Telefon (Rate je h)",
                                          "nachbarn_faktor": "persönliche Weitergabe (× Rate)"}[par])
a.axhspan(*M10["gruen"], color="green", alpha=0.08); a.axhline(M10["zielwert"], color="green", ls="--")
a.set(xlabel="Wert der Annahme (Spanne aus Design S)", ylabel="Anteil gewarnt nach 5 h", ylim=(0, 1),
      title="C  Wie stark hängt M10 an den Netz-Raten?")
a.legend(fontsize=8)
fig.suptitle("Version 2: Warum ist die Warnung im Modell schneller als in Münsterland 2005? (Muster M10, nicht kalibriert)",
             fontsize=11)
fig.text(0.5, 0.005, HINWEIS, ha="center", fontsize=8, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 0.94))
fig.savefig(ERG / f"27_v2_warnung{ENDUNG}.png", dpi=150)

zus = {"hinweis": HINWEIS, "m10": M10, "seeds": len(SEEDS), "knockouts": ko_tab.to_dict("records"),
       "kanaele_stunde_5": kanal.loc[5].to_dict(), "kanaele_v1_stunde_5": kanal_v1.loc[5].to_dict(),
       "spannen": sp.to_dict("records"), "laufzeit_s": round(time.time() - T0)}
(ERG / f"v2_warnung{ENDUNG}.json").write_text(json.dumps(zus, ensure_ascii=False, indent=1, default=float),
                                             encoding="utf-8")
print(ko_tab.round(3).to_string())
print(kanal.loc[[1, 2, 3, 5, 8, 12, 24]].round(3).to_string())
print(kanal_v1.loc[[1, 2, 3, 5, 8, 12, 24]].round(3).to_string())
print(sp.round(3).to_string())
print(f"Laufzeit {time.time() - T0:.0f} s")
