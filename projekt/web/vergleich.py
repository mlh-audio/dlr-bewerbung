"""
Vergleich: Web-Demo (JavaScript) gegen abm.py (Python)
=====================================================

Beide Modelle werden mit DENSELBEN Einstellungen viele Male laufen gelassen (Monte Carlo).
Weil Python und JavaScript verschiedene Zufallszahlengeneratoren benutzen, können einzelne
Läufe nicht identisch sein. Prüfen kann man aber, ob die MITTELWERTE übereinstimmen –
bis auf die Zufallsstreuung des Monte-Carlo-Mittels.

Die JavaScript-Seite läuft in Node.js (web/vergleich_js.mjs) mit genau dem Modell-Code aus
web/index.html. Ergebnis: Tabelle in web/vergleich_ergebnis.md (wird in web/README.md zitiert).

Aufruf:  .venv/bin/python web/vergleich.py      (Laufzeit ca. 1–2 Minuten)
"""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

WEB = Path(__file__).parent
sys.path.insert(0, str(WEB.parent))
from abm import lade, monte_carlo, services_mit_kapazitaet   # noqa: E402

LAEUFE = 100     # Läufe pro Szenario und Sprache
KIPP_MIN = 3     # wie 05_kipppunkte.py

# Dieselben Szenarien wie in 03_simulation.py und 05_kipppunkte.py
SZENARIEN = {
    "Standard (Warnung ab 12 h)": {},
    "Frühe Warnung (ab 2 h)": {"warnung_ab": 2},
    "Keine Warnung": {"warnung_ab": None},
    "Ohne Game-Korrektur": {"absicht_korrektur": False},
    "Sozialer Einfluss 2×": {"sozial_faktor": 2.0},
    "+ Mobilfunkausfall ab 8 h": {"netzausfall_ab": 8},
    "+ Kältewelle ab 36 h": {"kaelte_ab": 36},
    "+ Mobilfunk + Kälte": {"netzausfall_ab": 8, "kaelte_ab": 36},
    "Apotheke halbiert (17/h)": {"kapazitaet": {"apotheke_arzt": 17}},
    "Anlaufstelle halbiert (5/h)": {"kapazitaet": {"anlaufstelle": 5}},
    # Service-Abhängigkeiten wie in 07_abhaengigkeiten.py
    "Notstrom-Lücke (50 % Tank/Apo)": {"notstrom_anteil": {"tanken": 0.5, "apotheke_arzt": 0.5}},
    "Notstrom-Kaskade (Diesel 48 h)": {"notstrom_anteil": {"tanken": 0.5, "apotheke_arzt": 0.5},
                                       "notstrom_stunden": 48},
    "Kaskade + Mobilfunk + Kälte": {"notstrom_anteil": {"tanken": 0.5, "apotheke_arzt": 0.5},
                                    "notstrom_stunden": 48, "netzausfall_ab": 8, "kaelte_ab": 36},
    # PMT/PADM-Hebel (seit 17.12.2026): Warnmix, Kampagne, Vertrauen
    "Warnmix nur Sirene + Radio": {"warnkanaele": ["radio", "batterieradio", "sirene"]},
    "Kampagne (+0,5 SD Bewält., +3 Tage)": {"kampagne_bewaeltigung": 0.5, "kampagne_vorrat_tage": 3.0},
    "Vertrauen −1": {"vertrauen_verschiebung": -1.0},
    "Vertrauen +1": {"vertrauen_verschiebung": 1.0},
    # Nachtrag 6: Tagesrhythmus und Lager ausgeschaltet bzw. Nutzen der Warnung ausgeschaltet
    "Ohne Tagesrhythmus": {"startzeit_uhr": None},
    "Warnung ohne Lenkung": {"warnung_lenkung": {}, "warnung_stau_malus": 0.0},
    # Nachtrag 7b: Verhaltens- und Kapazitätseffekt der Warnung getrennt
    "Warnung ohne Aufstockung": {"aufstockung_ab": None},
    "Aufstockung ohne Warnung (ab 12 h)": {"warnung_ab": None, "aufstockung_ab": 12},
}


def gekippt(df, services):
    """Mindestens ein Service KIPP_MIN Stunden am Stück mit K > 1 (wie kipp_stunde in 05)."""
    for a in services:
        lauf = 0
        for u in df[f"kritikalitaet_{a}"].to_numpy() > 1:
            lauf = lauf + 1 if u else 0
            if lauf >= KIPP_MIN:
                return True
    return False


def kennzahlen_python(param, personen, sz):
    t0 = time.time()
    mc = monte_carlo(param, personen, sz, laeufe=LAEUFE, seed=0)
    e = {"ms_pro_lauf": (time.time() - t0) * 1000 / LAEUFE}
    agg = mc.groupby("stunde")
    for h in (6, 12, 18, 24, 48, 72):
        e[f"los_{h}h"] = agg.anteil_los.mean()[h]
    e["versorgt_72h"] = agg.anteil_versorgt.mean()[72]
    e["abgereist_72h"] = agg.anteil_abgereist.mean()[72]
    e["ohne_vorrat_max"] = mc.groupby("lauf").anteil_ohne_vorrat.max().mean()
    services = services_mit_kapazitaet(param)   # gebiet_verlassen hat keine Schlange
    for a in services:
        e[f"max_schlange_{a}"] = agg[f"schlange_{a}"].mean().max()
        e[f"max_K_{a}"] = mc.groupby("lauf")[f"kritikalitaet_{a}"].max().mean()
    for mass in ("servicegrad", "versorgungsgrad"):          # wie kennzahlen() in 07_abhaengigkeiten.py
        q = mc.groupby("lauf")[mass]
        e[f"flaeche_{mass}"] = q.apply(lambda x: (1 - x).sum()).mean()
        e[f"tiefe_{mass}"] = q.apply(lambda x: 1 - x.min()).mean()
    e["autofahrten_summe"] = mc.groupby("lauf").autofahrten.sum().mean()
    # PADM-Kette und Reaktionen
    for k in ("gewarnt", "beachtet", "verstanden"):
        e[f"{k}_24h"] = agg[f"anteil_{k}"].mean()[24]
    lauf = mc.groupby("lauf")
    for k in ("reaktion_informieren", "reaktion_abwarten", "reaktion_horten", "reaktion_verdraengen",
              "nachfrage_maladaptiv", "info_anlaufstelle"):
        e[f"{k}_summe"] = lauf[k].sum().mean()
    # Nachtrag 6: Lager (Rest Supermarkt nach 72 h) und Abgewiesene (Ladenschluss, ausverkauft)
    e["lager_einkaufen_72h"] = agg["lager_einkaufen"].mean()[72]
    e["abgewiesen_summe"] = sum(lauf[f"abgewiesen_{a}"].sum().mean() for a in services)
    e["anteil_abwarten_24h"] = agg["anteil_abwarten"].mean()[24]
    e["p_kippen"] = np.mean([gekippt(g, services) for _, g in mc.groupby("lauf")])
    return e, mc


param, personen = lade()
print(f"Python: {len(SZENARIEN)} Szenarien × {LAEUFE} Läufe ...")
py, py_mc = {}, {}
for name, sz in SZENARIEN.items():
    py[name], py_mc[name] = kennzahlen_python(param, personen, sz)

print("JavaScript (Node.js, Code aus web/index.html) ...")
aufruf = json.dumps({"szenarien": SZENARIEN, "laeufe": LAEUFE})
js = json.loads(subprocess.run(["node", str(WEB / "vergleich_js.mjs"), aufruf],
                               capture_output=True, text=True, check=True).stdout)

# ---------- Tabelle schreiben ----------
KENNZAHLEN = [("los_12h", "los 12 h", "%"), ("los_24h", "los 24 h", "%"), ("los_48h", "los 48 h", "%"),
              ("versorgt_72h", "versorgt 72 h", "%"), ("abgereist_72h", "abgereist 72 h", "%"),
              ("max_schlange_tanken", "max. Schlange Tanken", "n"),
              ("max_schlange_apotheke_arzt", "max. Schlange Apotheke", "n"),
              ("max_schlange_anlaufstelle", "max. Schlange Anlaufstelle", "n"),
              ("max_K_apotheke_arzt", "K max Apotheke", "k"),
              ("flaeche_servicegrad", "Fläche Servicegrad (h)", "n"),
              ("flaeche_versorgungsgrad", "Fläche Versorgungsgrad (h)", "n"),
              ("autofahrten_summe", "Autofahrten 72 h", "n"), ("p_kippen", "P(Kippen)", "%"),
              ("gewarnt_24h", "gewarnt 24 h", "%"), ("verstanden_24h", "verstanden 24 h", "%"),
              ("reaktion_informieren_summe", "Reaktion informieren", "n"),
              ("reaktion_horten_summe", "Reaktion horten", "n"),
              ("nachfrage_maladaptiv_summe", "Hortkäufe", "n"),
              ("info_anlaufstelle_summe", "Info an Anlaufstelle", "n"),
              ("lager_einkaufen_72h", "Lager Supermarkt 72 h", "n"),
              ("abgewiesen_summe", "Abgewiesene 72 h", "n"),
              ("anteil_abwarten_24h", "wartet ab 24 h", "%")]


def fmt(v, art):
    return f"{v * 100:.1f} %" if art == "%" else (f"{v:.1f}" if art == "n" else f"{v:.2f}")


zeilen = [f"# Vergleich Web-Demo (JavaScript) und abm.py (Python)\n",
          f"Je Szenario {LAEUFE} Läufe pro Sprache, 2.500 Agenten, 72 h. Erzeugt von `web/vergleich.py`. "
          "**Alle Daten sind simuliert.**\n",
          "Zelle: Python / JavaScript. In Klammern die Differenz JS − Python.\n"]
kopf = "| Szenario | " + " | ".join(k[1] for k in KENNZAHLEN) + " |"
zeilen += [kopf, "|" + "---|" * (len(KENNZAHLEN) + 1)]
max_diff_los = 0.0
for name in SZENARIEN:
    zellen = []
    for key, _, art in KENNZAHLEN:
        p, j = py[name][key], js[name][key]
        d = j - p
        if key.startswith("los_"):
            max_diff_los = max(max_diff_los, abs(d))
        dtxt = f"{d * 100:+.1f}" if art == "%" else (f"{d:+.1f}" if art == "n" else f"{d:+.2f}")
        zellen.append(f"{fmt(p, art)} / {fmt(j, art)} ({dtxt})")
    zeilen.append(f"| {name} | " + " | ".join(zellen) + " |")

# Zufallsstreuung des Mittels zum Einordnen: Standardfehler von anteil_los bei 24 h im Standard-Szenario
std = py_mc["Standard (Warnung ab 12 h)"]
se24 = std[std.stunde == 24].anteil_los.std() / np.sqrt(LAEUFE)
zeilen += ["", f"Größte Abweichung beim Anteil „losgegangen“ (12/24/48 h, alle Szenarien): "
               f"**{max_diff_los * 100:.1f} Prozentpunkte**.",
           f"Zum Vergleich: Standardfehler des Mittelwerts nach 24 h (Standard, Python): {se24 * 100:.2f} Prozentpunkte; "
           f"die Differenz zweier Mittel streut also mit etwa {np.sqrt(2) * se24 * 100:.2f} Prozentpunkten.",
           f"Rechenzeit pro Lauf: Python ≈ {np.mean([v['ms_pro_lauf'] for v in py.values()]):.0f} ms, "
           f"JavaScript (Node) ≈ {np.mean([v['ms_pro_lauf'] for v in js.values()]):.0f} ms."]
(WEB / "vergleich_ergebnis.md").write_text("\n".join(zeilen) + "\n")
print("\n".join(zeilen))
