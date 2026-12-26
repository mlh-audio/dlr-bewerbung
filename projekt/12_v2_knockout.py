"""Paket V2, Unterpaket 2b: Knockout-Tabelle der neuen Mechanismen, V2 gegen V1 je Gruppe, Zeittest.

ALLE DATEN SIND SIMULIERT. Das Modell ist ein Lern- und Demonstrationsmodell.

Was das Skript zeigt
--------------------
1. Knockout: Modell Version 2 (alle 2b-Mechanismen an, siehe daten/szenario.json → v2_basis)
   gegen dieselbe Zelle mit genau EINEM Mechanismus aus. So sieht man, was jeder Baustein zum
   Ergebnis beiträgt, und ob er in die erwartete Richtung wirkt (Plausibilitätsprüfung).
   Zwei Grundzellen: R0 (keine Kälte) und K1+S (Kältewelle ab 36 h mit Winter-Kopplungen).
   Ausnahmen: "mit Gerüchten" schaltet etwas EIN (Sensitivität, Standard aus);
   "ohne Winter-Kopplungen" gibt es nur in der Kältezelle.
2. V2 gegen V1 je Gruppe: Mittelwerte V2 (diese Läufe) neben den V1-Werten aus Paket 2a
   (ergebnisse/v1_gruppen_kennzahlen.csv; R0 ↔ R0, K1+S ↔ B1). Das ist KEIN gepaarter Vergleich
   (andere Bevölkerungs-Schalter, andere Seeds), darum nur Mittel mit Intervall nebeneinander.
3. Zeittest: Sekunden je Lauf (1 Prozess, 8 Prozesse) und Speicher des Hauptprozesses mit Netz.

Gepaart: gleicher Seed = gleiches Replikat und gleiche Zufallszahlen (Common Random Numbers).
Differenz Knockout − V2 mit 95-%-Bootstrap-Intervall und MCSE. Keine p-Werte.
Seeds 0–19: jedes der 20 Replikate genau einmal.

Ausgaben (ergebnisse/):
  v2_knockout_laeufe.csv   Einzelläufe (Zelle × Variante × Seed × Gruppe × Teil)
  v2_knockout.csv          gepaarte Differenzen je Zelle × Variante × Gruppe × Maß
  v2_gegen_v1.csv          V2- und V1-Mittel je Zelle × Gruppe × Maß
  zeitmessung_2b.json      s je Lauf, MB
  25_v2_knockout.png       Abbildung (Y1 je Gruppe)
"""
import json
import resource
import sys
import time

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import abm

ERG = abm.ORDNER / "ergebnisse"
SCHNELL = "--schnell" in sys.argv        # Rauchtest mit wenigen Läufen
SEEDS = list(range(2 if SCHNELL else 20))
GRUPPEN = ["stadt", "G1", "G2", "G3", "G4", "mitte"]
MASSE = ["Y1", "Y1_ohne_info", "Y2", "Y3", "Y4", "Y5b", "Y5c", "kaeltestunden"]

# Varianten: Name → Overrides, die NACH der V2-Zelle gelten (ein Mechanismus aus)
VARIANTEN = {
    "V2 komplett": {},
    "OBERGRUPPE ohne Netz (enthält Hilfe, Nachsehen, Pflegedienst)": {"netz_v2": False},
    "ohne komplexe Ansteckung": {"komplexe_ansteckung": False},
    "ohne Nachbarschaftshilfe": {"hilfe_rate_tag": 0.0},
    "ohne Nachsehen bei Älteren": {"nachsehen_rate_tag": 0.0},
    "ohne Pflegedienst-Besuche": {"pflegedienst_besuch_h": 10 ** 6},
    "ohne Warnung im Haus": {"netz_haus_rate": 0.0},
    "ohne Telefon/Gruppen-Warnung": {"netz_telefon_rate": 0.0, "netz_gruppe_rate": 0.0},
    "ohne KRITIS Kliniken/RTW/Dialyse": {"kritis_gesundheit": False},
    "ohne KRITIS Heime": {"kritis_heime": False},
    "ohne Feuerwehr-Kopplung": {"feuerwehr_geteilt": False},
    "ohne Mast-Redundanz": {"mast_redundanz": False},
    "mit Gerüchten (20 %)": {"geruechte_anteil": 0.2},
    "ohne Notruf-Vorrang am Leuchtturm": {"notruf_vorrang": False},
    "ohne Tank-Modul": {"tank_modul": False},
    "ohne Notfall-Grundrate (2c: aus Akutrate)": {"einsatz_arten": False},
    "ohne RTW-Pool (2c: Guthaben)": {"rd_pool": False},
    "ohne Feuerwehr-Pool (2c: feste Kürzung)": {"fw_pool": False},
    "ohne Pflegedienst v3 (2c)": {"pflege_v3": False},
    "RTW knapp (2 tags/2 nachts, keine Verstärkung)": {"rtw_tag": 2, "rtw_nacht": 2, "rtw_verstaerkung": 0},
    "Leitungsfrost alt (6 °C Raumluft)": {"leitung_frost_modus": "innen", "leitung_frost_temperatur": 6.0},
    "ohne Winter-Kopplungen": {"winter_kopplungen": False},
}
ZELLEN = {"R0": {}, "K1+S": {"K": 1, "S": 1}, "F1": {"F": 1}}
V1_PARTNER = {"R0": "R0", "K1+S": "B1", "F1": "B4"}


def aus(name):
    """Ausgabepfad; mit --schnell als *_rauchtest-Datei, damit berichtete Ergebnisse unverändert bleiben."""
    p = ERG / name
    return p.with_name(f"{p.stem}_rauchtest{p.suffix}") if SCHNELL else p

def ki(x, b=2000):
    """Mittel und 95-%-Bootstrap-Intervall (Perzentil)."""
    x = np.asarray(x, float)
    r = np.random.default_rng(1)
    m = r.choice(x, (b, len(x))).mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def gepaart(a, b):
    """Gepaarte Differenz a − b (gleiche Seeds): Mittel, 95-%-KI, MCSE."""
    d = np.asarray(a, float) - np.asarray(b, float)
    m, lo, hi = ki(d)
    return {"diff": m, "ki_unten": lo, "ki_oben": hi, "mcse": d.std(ddof=1) / np.sqrt(len(d))}


def main():
    t_start = time.time()
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(**basis["bevoelkerung"])
    param, personen = abm.lade()
    if abm.bevoelkerung_laden(1) is None:
        sys.exit("Keine synthetische Bevölkerung – dieses Skript braucht sie (kein Gitter für Zahlen).")

    # --- 3 Zeittest (ohne Cache) ---------------------------------------------------------
    abm.CACHE["aus"] = True
    sz_v2 = abm.zelle_szenario({}, faktoren, basis)
    t = time.time()
    for s in SEEDS[:3]:
        abm.simuliere(param, personen, sz_v2, seed=s, gruppen_ausgabe=True)
    s_ein = (time.time() - t) / 3
    t = time.time()
    abm.plan_rechnen(param, personen, [{"seed": s, "szenario": sz_v2} for s in SEEDS[:16]], fortschritt=False)
    s_acht = (time.time() - t) / 16
    abm.CACHE["aus"] = False

    # --- 1 Knockout -----------------------------------------------------------------------
    aufgaben = []
    for zelle, stufen in ZELLEN.items():
        grund = abm.zelle_szenario(stufen, faktoren, basis)
        for name, ko in VARIANTEN.items():
            if name in ("ohne Winter-Kopplungen", "Leitungsfrost alt (6 °C Raumluft)") and zelle != "K1+S":
                continue
            if zelle == "F1" and name not in ("V2 komplett", "ohne Notruf-Vorrang am Leuchtturm", "ohne Feuerwehr-Kopplung",
                                              "ohne Feuerwehr-Pool (2c: feste Kürzung)"):
                continue      # F1 nur für die Leuchtturm-Bausteine (Vorrang, Feuerwehr)
            for s in SEEDS:
                # zelle/variante landen als Spalten in den Ergebnissen (plan_rechnen)
                aufgaben.append({"seed": s, "szenario": {**grund, **ko}, "zelle": zelle, "variante": name})
    kz, gr, _ = abm.plan_rechnen(param, personen, aufgaben)
    laeufe = gr
    laeufe.to_csv(aus("v2_knockout_laeufe.csv"), index=False)
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6   # macOS: Bytes

    zeilen = []
    alle = laeufe[laeufe.teil == "alle"]
    for (zelle, name), d in alle.groupby(["zelle", "variante"]):
        if name == "V2 komplett":
            continue
        ref = alle[(alle.zelle == zelle) & (alle.variante == "V2 komplett")]
        for g in GRUPPEN:
            a = d[d.gruppe == g].sort_values("seed")
            b = ref[ref.gruppe == g].sort_values("seed")
            for y in MASSE:
                zeilen.append({"zelle": zelle, "variante": name, "gruppe": g, "mass": y,
                               "v2": b[y].mean(), "variante_mittel": a[y].mean(),
                               **gepaart(a[y].to_numpy(), b[y].to_numpy())})
    ko = pd.DataFrame(zeilen)
    ko.to_csv(aus("v2_knockout.csv"), index=False, float_format="%.5f")

    # --- 2 V2 gegen V1 --------------------------------------------------------------------
    # V1 mit DERSELBEN Messung neu rechnen (seit 2c: Kälte-Mangel unter 8 °C, Info-Mangel enger).
    # Die Mess-Schalter ändern die Dynamik nicht, nur die Zählung; das Modell bleibt V1 (V1-Bevölkerung,
    # alle V2-Schalter aus). Nicht gepaart mit V2 (andere Bevölkerungs-Schalter).
    mess = {k: v for k, v in basis["abm"].items() if k in ("y1_kaelte_grad", "y1_info")}
    v1_szen = abm.szenarien_laden()
    abm.bevoelkerung_aktivieren(**abm.LADER_V1)
    _, gr1, _ = abm.plan_rechnen(param, personen, [
        {"seed": s, "szenario": {**v1_szen[V1_PARTNER[z]]["abm"], **mess}, "zelle": z}
        for z in ZELLEN for s in SEEDS])
    gr1 = gr1[gr1.teil == "alle"]
    zeilen = []
    for zelle in ZELLEN:
        d = alle[(alle.zelle == zelle) & (alle.variante == "V2 komplett")]
        d1 = gr1[gr1.zelle == zelle]
        for g in GRUPPEN:
            for y in MASSE:
                m, lo, hi = ki(d[d.gruppe == g][y])
                m1, lo1, hi1 = ki(d1[d1.gruppe == g][y])
                zeilen.append({"zelle": zelle, "v1_szenario": V1_PARTNER[zelle], "gruppe": g, "mass": y,
                               "v2": m, "v2_lo": lo, "v2_hi": hi, "v1": m1, "v1_lo": lo1, "v1_hi": hi1})
    vv = pd.DataFrame(zeilen)
    vv.to_csv(aus("v2_gegen_v1.csv"), index=False, float_format="%.5f")

    zeit = {"s_je_lauf_1_prozess": round(s_ein, 2), "s_je_lauf_8_prozesse": round(s_acht, 2),
            "mb_hauptprozess_max": round(mb), "laeufe": len(aufgaben),
            "gesamt_min": round((time.time() - t_start) / 60, 1)}
    (aus("zeitmessung_2b.json")).write_text(json.dumps(zeit, indent=2), encoding="utf-8")

    # --- Abbildung: Differenz je Variante, Stadt und G1; oben Y1, unten Y4 ----------------
    # Y1 = Anteil ≥ 12 h am Stück mit ≥ 2 gleichzeitigen Mängeln (Prozentpunkte; seit 2c Kälte ab
    # unter 8 °C, Info = nicht gewarnt und kennt keine Anlaufstelle), Y2 = Mangel-Personenstunden je
    # Person (ko-primär). F1 steht nur in der CSV.
    # "OBERGRUPPE ohne Netz" enthält Hilfe, Nachsehen und Pflegedienst: nicht aufaddieren.
    fig, achsen = plt.subplots(2, 2, figsize=(14, 11), sharey="row")
    for zeile, (mass, faktor, einheit) in enumerate([("Y1", 100, "Prozentpunkte"), ("Y2", 1, "Mangel-Stunden je Person")]):
        for ax, zelle in zip(achsen[zeile], ["R0", "K1+S"]):
            d = ko[(ko.zelle == zelle) & (ko.mass == mass)]
            namen = [v for v in VARIANTEN if v != "V2 komplett" and v in set(d.variante)]
            y = np.arange(len(namen))
            for k, (g, farbe) in enumerate([("stadt", "#4a6fa5"), ("G1", "#c0504d")]):
                dd = d[d.gruppe == g].set_index("variante").loc[namen]
                ax.errorbar(dd["diff"] * faktor, y + (k - 0.5) * 0.25,
                            xerr=[(dd["diff"] - dd["ki_unten"]) * faktor, (dd["ki_oben"] - dd["diff"]) * faktor],
                            fmt="o", color=farbe, label="Stadt" if g == "stadt" else "G1 allein ab 75")
            ax.axvline(0, color="grey", lw=0.8)
            ax.set_yticks(y)
            ax.set_yticklabels(namen, fontsize=8)
            ax.set_title(f"{mass}, Zelle {zelle}")
            ax.set_xlabel(f"{mass} Knockout − V2 ({einheit}, 95-%-KI)")
    achsen[0, 1].legend(loc="center right")
    fig.suptitle("Was jeder neue Baustein beiträgt (positiv = ohne den Baustein schlechter)\n"
                 "Y1: Anteil ≥ 12 h mit ≥ 2 Mängeln · Y2: Mangel-Stunden je Person · Simulierte Daten, 20 Läufe, gepaart")
    fig.tight_layout()
    fig.savefig(aus("25_v2_knockout.png"), dpi=150)

    print(json.dumps(zeit))
    with pd.option_context("display.width", 200):
        print(ko[(ko.mass == "Y1") & ko.gruppe.isin(["stadt", "G1"])]
              .pivot_table(index="variante", columns=["zelle", "gruppe"], values="diff").mul(100).round(2))
        print(ko[(ko.mass == "Y2") & ko.gruppe.isin(["stadt", "G1"])]
              .pivot_table(index="variante", columns=["zelle", "gruppe"], values="diff").round(3))
        print(vv[vv.mass.isin(["Y1", "Y2"])].pivot_table(index="gruppe", columns=["zelle", "mass"],
                                                         values=["v1", "v2"]).round(3))


if __name__ == "__main__":
    main()
