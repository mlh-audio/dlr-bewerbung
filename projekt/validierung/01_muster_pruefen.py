"""Punkt 4: Pattern-oriented modelling (POM) / Out-of-sample-Prüfung.

ALLE Modellwerte sind SIMULIERT. Die Vergleichswerte stammen aus realen Ereignissen
(Quellen in validierung/muster.json und report/validierung.md, Teil 1).

Ablauf:
  1. Prüfen, dass die Präregistrierung (validierung/muster.json) seit dem Einfrieren
     unverändert ist (SHA-256 in validierung/praeregistrierung_sha256.txt). Sonst Abbruch:
     Ziele und Toleranzen dürfen nicht nach dem Rechnen angepasst werden.
  2. Für jede Szenario-Variante (Berlin 2025, Köpenick 2019, Texas 2021, Spanien 2025,
     Warntag mit Netz, Münsterland 2005) 20 Läufe mit der synthetischen Bevölkerung.
  3. Je Muster die Modellgröße berechnen (Mittel, Monte-Carlo-Standardfehler, 5–95 %),
     mit dem grünen/gelben Bereich vergleichen und eine Ampel vergeben.
  4. Ausgabe: validierung/muster_ergebnisse.csv, validierung/muster_laeufe.csv,
     validierung/V1_muster_ampel.png

Aufruf:  .venv/bin/python validierung/01_muster_pruefen.py            (voll, ca. 2–4 min)
         .venv/bin/python validierung/01_muster_pruefen.py --gitter --schnell   (Rauchtest)
"""
import hashlib
import json
import sys
import time

import numpy as np
import pandas as pd

from gemeinsam import (VAL, EINWOHNER_STADT, LEUCHTTUERME_STADT, argumente, modus_setzen,
                       viele_laeufe, fussnote)

MITTLERE_AUFENTHALTSDAUER = 6.0   # (waerme_dauer_min + waerme_dauer_max) / 2 aus szenario.json


def praeregistrierung_pruefen():
    """Bricht ab, wenn muster.json nicht mehr dem eingefrorenen Stand entspricht."""
    soll = {}
    for zeile in (VAL / "praeregistrierung_sha256.txt").read_text().splitlines():
        teile = zeile.split(" ", 1)
        soll[teile[1].split(" ")[0]] = teile[0]
    ist = hashlib.sha256((VAL / "muster.json").read_bytes()).hexdigest()
    if soll.get("validierung/muster.json") != ist:
        sys.exit("ABBRUCH: validierung/muster.json wurde nach der Präregistrierung verändert. "
                 "Änderungen nur als 'Abweichung' in report/validierung.md, Teil 3.")
    print("Präregistrierung unverändert (SHA-256 stimmt).")


def kennzahlen(df, n, variante_abm):
    """Alle Modellgrößen, die in muster.json vorkommen, aus EINEM Lauf."""
    letzte = df.iloc[-1]
    stunden = int(df["stunde"].iloc[-1])
    k = {}
    # Leuchtturm-Nutzung: Anteil der Personen, die bis zum Ende mindestens einmal dort waren
    k["nutzer_anteil_ende"] = float(letzte["je_anlaufstelle"])
    # ... umgerechnet auf Personen je Leuchtturm und Stunde für Sankt Augustin (6 Leuchttürme)
    k["nutzer_je_leuchtturm_stunde"] = k["nutzer_anteil_ende"] * EINWOHNER_STADT / stunden / LEUCHTTUERME_STADT
    # Wärmestube: höchste gleichzeitige Belegung / Bevölkerung
    k["waerme_spitze_anteil"] = float(df["waermestube_belegt"].max()) / n
    # ... und grob "jemals dort": Belegungsstunden / mittlere Aufenthaltsdauer
    k["waerme_jemals_anteil"] = float(df["waermestube_belegt"].sum()) / MITTLERE_AUFENTHALTSDAUER / n
    k["abgereist_ende"] = float(letzte["anteil_abgereist"])
    # Radio: Zuwachs der zuerst per Radio (Auto- oder Batterieradio) Erreichten je Stunde.
    # 'stunde' beginnt bei 1 (= Ende der ersten Stunde). "Nach mehr als 2 h" = Stunde ≥ 3.
    radio = (df["empfangen_radio"] + df["empfangen_batterieradio"]).to_numpy()
    zuwachs = np.diff(np.concatenate([[0.0], radio]))
    zuwachs = np.clip(zuwachs, 0, None)     # Anteile der Anwesenden: Abreisen können ihn minimal senken
    gesamt = zuwachs.sum()
    k["radio_spaet_anteil"] = float(zuwachs[df["stunde"].to_numpy() >= 3].sum() / gesamt) if gesamt > 0 else np.nan
    k["ohne_wasser_ende"] = float(letzte["anteil_ohne_wasser"])
    k["medikament_leer_ende"] = float(letzte["medikament_leer"]) / n
    w = variante_abm.get("warnung_ab", 3)
    zeile = df[df["stunde"] == min(w + 12, stunden)]
    k["gewarnt_12h_nach_warnung"] = float(zeile["anteil_gewarnt"].iloc[0])
    kanaele = [c for c in df.columns if c.startswith("empfangen_")]
    rang = letzte[kanaele].rank(ascending=False, method="min")
    k["erstkanal_cb_rang"] = float(rang["empfangen_cb"])
    k["gewarnt_5h"] = float(df.loc[df["stunde"] == 5, "anteil_gewarnt"].iloc[0])
    # Zusätzlich (nur beschreibend): Erstkanal-Anteile am Ende
    for c in kanaele:
        k["anteil_" + c] = float(letzte[c])
    return k


def ampel(m, mittel, se):
    """grün/gelb/rot nach der präregistrierten Regel; 'knapp', wenn < 2 SE von einer Grenze."""
    g_lo, g_hi = m["gruen"]
    y_lo, y_hi = m["gelb"]
    if np.isnan(mittel):
        return "nicht bestimmbar", ""
    if g_lo <= mittel <= g_hi:
        farbe = "grün"
    elif y_lo <= mittel <= y_hi:
        farbe = "gelb"
    else:
        farbe = "rot"
    if farbe == "grün" and not m.get("quelle_geprueft", True):
        farbe = "gelb"           # Regel: Quelle 'zu prüfen' -> höchstens gelb
        zusatz = "Quelle zu prüfen"
    else:
        zusatz = ""
    if mittel == 0 and g_lo == 0:
        zusatz = (zusatz + "; " if zusatz else "") + "schwacher Test (Modell exakt 0)"
    grenzen = [g for g in (g_lo, g_hi, y_lo, y_hi) if g is not None]
    if se > 0 and any(abs(mittel - g) < 2 * se for g in grenzen if 0 < g < 1e9):
        zusatz = (zusatz + "; " if zusatz else "") + "knapp"
    return farbe, zusatz


def main():
    args = argumente(__doc__).parse_args()
    praeregistrierung_pruefen()
    text = modus_setzen(args)
    spec = json.loads((VAL / "muster.json").read_text(encoding="utf-8"))
    laeufe = 4 if args.schnell else spec["laeufe_je_variante"]
    varianten = spec["varianten"]

    aufgaben = [(v["abm"], None, s, name) for name, v in varianten.items() for s in range(laeufe)]
    t0 = time.time()
    print(f"{len(aufgaben)} Läufe ({text}) …")
    ergebnisse = viele_laeufe(aufgaben)
    print(f"fertig nach {time.time() - t0:.0f} s")

    zeilen = []
    for (name, df, n), (_, _, seed, _) in zip(ergebnisse, aufgaben):
        zeilen.append({"variante": name, "seed": seed, "agenten": n,
                       **kennzahlen(df, n, varianten[name]["abm"])})
    laeufe_df = pd.DataFrame(zeilen)
    endung = "_rauchtest" if (args.schnell or args.gitter) else ""
    laeufe_df.to_csv(VAL / f"muster_laeufe{endung}.csv", index=False)

    tabelle = []
    for m in spec["muster"]:
        x = laeufe_df.loc[laeufe_df["variante"] == m["variante"], m["groesse"]].dropna().to_numpy()
        mittel = float(x.mean())
        se = float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else 0.0
        farbe, zusatz = ampel(m, mittel, se)
        tabelle.append({"id": m["id"], "muster": m["name"], "rolle": m["rolle"], "variante": m["variante"],
                        "groesse": m["groesse"], "ziel": m["zielwert"],
                        "gruen_von": m["gruen"][0], "gruen_bis": m["gruen"][1],
                        "gelb_von": m["gelb"][0], "gelb_bis": m["gelb"][1],
                        "modell_mittel": mittel, "modell_se": se,
                        "modell_p05": float(np.percentile(x, 5)), "modell_p95": float(np.percentile(x, 95)),
                        "laeufe": len(x), "ampel": farbe, "hinweis": zusatz,
                        "quelle": m["quelle"], "quelle_geprueft": m["quelle_geprueft"]})
    tab = pd.DataFrame(tabelle)
    tab.to_csv(VAL / f"muster_ergebnisse{endung}.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_colwidth", 40):
        print(tab[["id", "groesse", "ziel", "modell_mittel", "modell_se", "ampel", "hinweis"]].to_string(index=False))
    abbildung(tab, VAL / f"V1_muster_ampel{endung}.png", text)


def abbildung(tab, pfad, text):
    """Je Muster eine Zeile: grüner und gelber Bereich als Balken, Ziel als Strich,
    Modell (Mittel und 5–95 %) als Punkt mit Linie. Achsen je Muster normiert auf den
    gelben Bereich, damit alle Muster in eine Grafik passen; echte Zahlen stehen daneben."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    farben = {"grün": "#2e7d32", "gelb": "#f9a825", "rot": "#c62828", "nicht bestimmbar": "#9e9e9e"}
    n = len(tab)
    fig, ax = plt.subplots(figsize=(12, 0.55 * n + 1.8))
    for i, r in enumerate(tab.itertuples()):
        y = n - 1 - i
        lo, hi = r.gelb_von, r.gelb_bis
        breite = max(hi - lo, 1e-9)
        # Darstellung: gelber Bereich auf [0,1] abbilden, Rand von 0,25 links und rechts
        def t(v):
            return (v - lo) / breite
        ax.barh(y, 1, left=0, height=0.6, color="#fff3c4", edgecolor="none")
        ax.barh(y, t(r.gruen_bis) - t(r.gruen_von), left=t(r.gruen_von), height=0.6, color="#c8e6c9", edgecolor="none")
        ax.plot([t(r.ziel)] * 2, [y - 0.3, y + 0.3], color="black", lw=1.5)
        xm = np.clip(t(r.modell_mittel), -0.45, 1.45)
        ax.plot([np.clip(t(r.modell_p05), -0.45, 1.45), np.clip(t(r.modell_p95), -0.45, 1.45)], [y, y],
                color=farben[r.ampel], lw=2)
        ax.plot(xm, y, "o", color=farben[r.ampel], ms=8, mec="black")
        if t(r.modell_mittel) > 1.45 or t(r.modell_mittel) < -0.45:
            ax.annotate("→" if t(r.modell_mittel) > 1 else "←", (xm, y + 0.25), ha="center", fontsize=9)
        def fmt(v):
            return f"{v:.1%}" if (abs(v) <= 1 and r.groesse != "erstkanal_cb_rang"
                                 and r.groesse != "nutzer_je_leuchtturm_stunde") else f"{v:.2g}"
        ax.text(1.5, y, f"Modell {fmt(r.modell_mittel)}  |  Ziel {fmt(r.ziel)}  |  {r.ampel.upper()}"
                + (f" ({r.hinweis})" if r.hinweis else ""), va="center", fontsize=8)
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"{r.id}: {r.muster[:60]}" for r in tab.itertuples()][::-1], fontsize=8)
    ax.set_xlim(-0.5, 2.9)
    ax.set_xticks([])
    ax.axvline(0, color="#ddd", lw=0.5)
    ax.axvline(1, color="#ddd", lw=0.5)
    ax.set_title("Out-of-sample-Muster: Modell gegen reale Ereignisse (präregistriert)\n"
                 "hellgrün = grüner Bereich, hellgelb = gelber Bereich, Strich = Zielwert, Punkt = Modellmittel (Linie 5–95 %)",
                 fontsize=9)
    import textwrap
    fig.text(0.01, 0.01, textwrap.fill(fussnote(text) + " M1/M1b = Kalibrierziel, nur Kontrolle.", 170), fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(pfad, dpi=150)
    plt.close(fig)
    print("Abbildung:", pfad)


if __name__ == "__main__":
    main()
