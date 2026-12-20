"""
Schritt 6 (Paket 2a): Merkmalsstand V2 der synthetischen Bevölkerung
====================================================================

ALLE PERSONEN SIND SIMULIERT.  Dieses Skript liest jedes V1-Replikat (agenten/…_rNN.csv.gz,
bleibt unverändert) und schreibt eine V2-Fassung nach agenten/v2/.  Personen, Haushalte, Zellen
und die Zeilenfolge bleiben gleich: Zeile i ist in V1 und V2 dieselbe Person.  So sind alle
Vergleiche V1 ↔ V2 GEPAART, und lade_fuer_abm(merkmale="v1") bleibt bitgleich zu v1.0.

Was sich ändert (Plan report/paket_v2.md, Abschnitt 1.2; Annahmen in merkmale_annahmen.json,
Schlüssel v2_*):

1. pflegebedarf (0/1, NEU) – Pflegebedürftigkeit nach SGB XI.
   Bedingte Zuweisung nach Alter (5er-Gruppen) × Geschlecht × Wohnform:
     Privathaushalt     p = zu Hause Versorgte / (Bevölkerung − Heimbewohner)   (Destatis 2025)
     GU ab 65           p = 0,95 (Annahme: Gemeinschaftsunterkünfte im Alter ≈ Pflegeheime)
     GU unter 65        wie Privathaushalt
   Warum „ohne Heimbewohner“ im Nenner?  Die Pflegequote der Statistik bezieht sich auf ALLE
   Menschen der Altersgruppe, also auch auf Heimbewohner.  In der synthetischen Bevölkerung
   stecken Heimbewohner aber in den GU.  Für Privathaushalte brauchen wir deshalb die Quote unter
   den Nicht-Heimbewohnern.
   Zufallsziehung: Jede Person bekommt unabhängig eine Bernoulli-Ziehung mit ihrem p.

2. pflegeart (0–4, NEU): 0 kein Bedarf, 1 Angehörige allein, 2 mit ambulantem Dienst,
   3 Pflegegrad 1 ohne bzw. nur landesrechtliche Leistungen (oder teilstationär),
   4 vollstationär.  Privathaushalt: 1/2/3 nach den Anteilen der Statistik je Alter × Geschlecht;
   GU: 4.  (Das Pflegedienst-Netz in Paket 2b braucht Art 2.)

3. pflege-Fix (Pflegeverantwortung, Fragebogen-Item MA11 – NICHT Pflegebedarf).
   V1-Fehler: ab 80 Jahren immer 0, weil es im Survey kaum Spender ab 80 gab.
   Neu: In Privathaushalten mit pflegebedürftiger Person pflegt mit p = 0,8 ein anderes
   erwachsenes Mitglied (Vorrang Partner/in).  Alle anderen Erwachsenen ohne eigenen
   Pflegebedarf bekommen eine Grundquote, die so gewählt ist, dass der Anteil unter allen
   Erwachsenen genau dem V1-Anteil des Replikats entspricht (≈ 11 %).  Kinder: 0.

4. Abhängige Merkmale bei pflegebedarf = 1 (sonst unverändert aus V1):
   mobil_eingeschraenkt 0,8, medikamente 0,9, strom_geraet 0,10 (Annahmen mit Spanne);
   medikamente_vorrat / medikamente_kuehl werden neu gezogen, wo sich medikamente ändert.
   auto: Allein lebende Pflegebedürftige behalten ihr Auto nur mit p = 0,5; genauso viele
   autolose Privathaushalte ohne Pflegebedarf bekommen eines, damit der Anteil der
   Privathaushalte mit Auto exakt wie in V1 bleibt (≈ 78 %).  kanal_autoradio folgt dem Auto.

Zufall: eigener Strom je Replikat, default_rng([20261217, r, 1_000_000 + seed_nr]).
Dieselbe Eingabe ergibt also immer dieselbe V2-Datei.

Aufruf:
    .venv/bin/python bevoelkerung/06_merkmale_v2.py              # beide Seeds, 20 Replikate
    .venv/bin/python bevoelkerung/06_merkmale_v2.py --replikate 1
Ausgabe: agenten/v2/{,ersatz_}bevoelkerung_rNN.csv.gz (nicht in git), daten/merkmale_v2_protokoll.csv
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
sys.path.insert(0, str(ORDNER))
import pflegestatistik  # noqa: E402

AGENTEN = ORDNER / "agenten"
DATEN = ORDNER / "daten"
ANNAHMEN = json.loads((ORDNER / "merkmale_annahmen.json").read_text())
SEED_NR = {"standard": 1, "ersatz": 2}


# --------------------------------------------------------------------------------------------
# 1) Pflegebedarf und Pflegeart
# --------------------------------------------------------------------------------------------
def statistik_je_person(pers, stat):
    """Zeile der Pflegestatistik (5er-Altersgruppe × Geschlecht) für jede Person."""
    s = stat[stat.geschlecht != "alle"].copy()
    s["g"] = s.geschlecht.map({"m": 1, "w": 2})
    # Altersgruppe: 0–4 → 0, 5–9 → 5, …, 95+ → 95
    agr = np.minimum(pers.alter.to_numpy() // 5 * 5, 95)
    schluessel = pd.MultiIndex.from_arrays([pers.geschlecht.to_numpy(), agr])
    s = s.set_index(["g", "alter_von"])
    return s.reindex(schluessel).reset_index(drop=True)


def pflegebedarf_ziehen(pers, stat, rng):
    a = ANNAHMEN["v2_pflegebedarf"]
    zeile = statistik_je_person(pers, stat)
    assert zeile.p_privat.notna().all(), "Altersgruppe/Geschlecht ohne Wert in der Pflegestatistik"
    p = zeile.p_privat.to_numpy() * a["nrw_faktor"]
    gu_alt = (pers.gu.to_numpy() == 1) & (pers.alter.to_numpy() >= 65)
    p = np.where(gu_alt, a["anteil_gu_ab65"], p)
    p = np.clip(p, 0, 1)
    bedarf = (rng.random(len(pers)) < p).astype(int)
    # Pflegeart: GU → 4; Privathaushalt → 1/2/3 nach Anteilen (eine gleichverteilte Zahl u
    # wird mit den kumulierten Anteilen verglichen = Ziehung aus einer kategorialen Verteilung)
    u = rng.random(len(pers))
    k1 = zeile.anteil_angehoerige.to_numpy()
    k2 = k1 + zeile.anteil_ambulant.to_numpy()
    art_privat = np.where(u < k1, 1, np.where(u < k2, 2, 3))
    art = np.where(bedarf == 0, 0, np.where(pers.gu.to_numpy() == 1, 4, art_privat))
    return bedarf, art.astype(int), p


# --------------------------------------------------------------------------------------------
# 2) pflege (Pflegeverantwortung) reparieren
# --------------------------------------------------------------------------------------------
def pflege_neu(pers, rng):
    a = ANNAHMEN["v2_pflege_fix"]
    erwachsen = pers.alter.to_numpy() >= 18
    v1_quote = pers.pflege.to_numpy()[erwachsen].mean()      # Kalibrierziel: V1-Anteil Erwachsene
    bedarf = pers.pflegebedarf.to_numpy() == 1
    kann = erwachsen & ~bedarf                                # darf pflegen
    pflege = np.zeros(len(pers), dtype=int)

    # a) Hauptpflegeperson in Privathaushalten mit Pflegebedarf
    privat = pers.gu.to_numpy() == 0
    hh_mit = pd.unique(pers.haushalt_id.to_numpy()[bedarf & privat])
    idx = pers.reset_index(drop=True)
    gruppen = idx[idx.haushalt_id.isin(hh_mit)].groupby("haushalt_id").groups
    # feste Reihenfolge der Haushalte (sortiert), damit der Zufallsstrom reproduzierbar ist
    for hh in sorted(gruppen):
        zeilen = np.asarray(gruppen[hh])
        if rng.random() >= a["p_hauptpflege"]:
            continue                                          # keine Pflege im Haushalt (z. B. Dienst)
        kand = zeilen[kann[zeilen]]
        if len(kand) == 0:
            continue                                          # allein lebend oder nur Kinder
        rollen = pers.rolle.to_numpy()
        # wer ist pflegebedürftig?  die mit der kleinsten Rolle bestimmt den Vorrang
        r_bed = rollen[zeilen[bedarf[zeilen]]].min()
        vorrang = {1: [2], 2: [1], 3: [1, 2], 4: [1, 2]}[int(r_bed)]
        wahl = None
        for r in vorrang:
            treffer = kand[rollen[kand] == r]
            if len(treffer):
                wahl = treffer[0]
                break
        if wahl is None:
            wahl = kand[rng.integers(len(kand))]
        pflege[wahl] = 1

    # b) Grundquote für alle übrigen Erwachsenen ohne Pflegebedarf
    #    Exakt so viele, dass die Zahl der Erwachsenen mit pflege = 1 der V1-Zahl entspricht
    #    (Ziehen ohne Zurücklegen; die Grundquote r ist dann Anzahl / Kandidaten).
    ziel = int(pers.pflege.to_numpy()[erwachsen].sum())
    rest = np.flatnonzero(kann & (pflege == 0))
    anzahl = max(0, ziel - int(pflege.sum()))
    pflege[rng.choice(rest, size=anzahl, replace=False)] = 1
    return pflege, v1_quote, anzahl / len(rest)


# --------------------------------------------------------------------------------------------
# 3) Abhängige Merkmale
# --------------------------------------------------------------------------------------------
def abhaengige(pers, rng):
    a = ANNAHMEN["v2_abhaengige_merkmale"]
    n = len(pers)
    bed = pers.pflegebedarf.to_numpy() == 1
    neu = {}
    for spalte in ["mobil_eingeschraenkt", "medikamente", "strom_geraet"]:
        alt = pers[spalte].to_numpy()
        gezogen = (rng.random(n) < a[spalte]).astype(int)
        neu[spalte] = np.where(bed, gezogen, alt).astype(alt.dtype)
    # Medikamentenvorrat und Kühlpflicht nur dort neu, wo medikamente sich ändert
    mv, mk = ANNAHMEN["medikamente_vorrat"], ANNAHMEN["medikamente_kuehl"]
    tage = np.clip(rng.gamma(mv["gamma_form"], mv["gamma_skala"], n), 0, mv["max_tage"])
    klasse = np.select([tage < mv["grenzen_tage"][0], tage < mv["grenzen_tage"][1]],
                       mv["klassenmitten"][:2], mv["klassenmitten"][2])
    kuehl = (rng.random(n) < mk["anteil_bei_medikamenten"]).astype(int)
    alt_med = pers.medikamente.to_numpy()
    an = (neu["medikamente"] == 1) & (alt_med == 0)
    aus = (neu["medikamente"] == 0) & (alt_med == 1)
    neu["medikamente_vorrat"] = np.where(an, klasse, np.where(aus, 0.0, pers.medikamente_vorrat.to_numpy()))
    neu["medikamente_kuehl"] = np.where(an, kuehl, np.where(aus, 0, pers.medikamente_kuehl.to_numpy())).astype(int)
    return neu


def auto_anpassen(pers, rng):
    """Auto bei allein lebenden Pflegebedürftigen senken, Haushaltsanteil exakt halten."""
    a = ANNAHMEN["v2_auto"]
    hh = pers.groupby("haushalt_id", sort=True).agg(auto=("auto", "first"), gu=("gu", "first"),
                                                    groesse=("hh_groesse", "first"),
                                                    bedarf=("pflegebedarf", "max"),
                                                    radio=("kanal_autoradio", "first"))
    privat = hh.gu == 0
    v1_anteil = hh.auto[privat].mean()
    betroffen = privat & (hh.groesse == 1) & (hh.bedarf == 1) & (hh.auto == 1)
    weg = betroffen & (rng.random(len(hh)) >= a["faktor_allein_pflege"])
    kandidaten = np.flatnonzero((privat & (hh.auto == 0) & (hh.bedarf == 0)).to_numpy())
    dazu_idx = rng.choice(kandidaten, size=int(weg.sum()), replace=False)
    auto = hh.auto.to_numpy().copy()
    radio = hh.radio.to_numpy().copy()
    auto[weg.to_numpy()] = 0
    radio[weg.to_numpy()] = 0
    auto[dazu_idx] = 1
    radio[dazu_idx] = (rng.random(len(dazu_idx)) < ANNAHMEN["kanal_autoradio"]["anteil_mit_auto"]).astype(int)
    hh_auto = pd.Series(auto, index=hh.index)
    hh_radio = pd.Series(radio, index=hh.index)
    neu_anteil = hh_auto[privat].mean()
    assert abs(neu_anteil - v1_anteil) < 1e-12, "Autoanteil der Privathaushalte nicht gehalten"
    return (pers.haushalt_id.map(hh_auto).to_numpy().astype(int),
            pers.haushalt_id.map(hh_radio).to_numpy().astype(int), int(weg.sum()), v1_anteil)


# --------------------------------------------------------------------------------------------
def replikat_v2(r, seed, stat):
    vor = "" if seed == "standard" else "ersatz_"
    pers = pd.read_csv(AGENTEN / f"{vor}bevoelkerung_r{r:02d}.csv.gz")
    rng = np.random.default_rng([20261217, r, 1_000_000 + SEED_NR[seed]])
    bedarf, art, _ = pflegebedarf_ziehen(pers, stat, rng)
    pers["pflegebedarf"] = bedarf
    pers["pflegeart"] = art
    pflege, v1_quote, grundquote = pflege_neu(pers, rng)
    pers["pflege"] = pflege
    for spalte, werte in abhaengige(pers, rng).items():
        pers[spalte] = werte
    pers["auto"], pers["kanal_autoradio"], n_auto_weg, auto_anteil = auto_anpassen(pers, rng)
    pers["merkmale_stand"] = "v2"
    ziel = AGENTEN / "v2" / f"{vor}bevoelkerung_r{r:02d}.csv.gz"
    ziel.parent.mkdir(exist_ok=True)
    # Ohne float_format schreibt pandas die kürzeste Dezimalzahl, die beim Lesen exakt dieselbe
    # Gleitkommazahl ergibt: unveränderte Spalten sind in V1 und V2 bitgleich (auch der Typ).
    pers.to_csv(ziel, index=False)
    erw = pers.alter >= 18
    return {"seed": seed, "replikat": r, "personen": len(pers), "pflegebedarf": int(bedarf.sum()),
            "pflegebedarf_anteil": round(bedarf.mean(), 4),
            "pflegebedarf_privat": int(bedarf[pers.gu.to_numpy() == 0].sum()),
            "pflegebedarf_gu": int(bedarf[pers.gu.to_numpy() == 1].sum()),
            "pflege_erwachsene_v1": round(v1_quote, 4), "pflege_erwachsene_v2": round(pers.pflege[erw].mean(), 4),
            "pflege_grundquote": round(grundquote, 4), "pflege_ab80": round(pers.pflege[pers.alter >= 80].mean(), 4),
            "auto_weg_allein_pflege": n_auto_weg, "auto_anteil_privathaushalte": round(auto_anteil, 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replikate", type=int, default=20)
    ap.add_argument("--seed", choices=["standard", "ersatz", "beide"], default="beide")
    a = ap.parse_args()
    stat = pflegestatistik.lade()
    seeds = ["standard", "ersatz"] if a.seed == "beide" else [a.seed]
    t0 = time.time()
    prot = []
    for seed in seeds:
        for r in range(1, a.replikate + 1):
            prot.append(replikat_v2(r, seed, stat))
            z = prot[-1]
            print(f"  {seed:8s} r{r:02d}: Pflegebedarf {z['pflegebedarf']} ({z['pflegebedarf_anteil']:.1%}), "
                  f"pflege Erw. {z['pflege_erwachsene_v1']:.3f}→{z['pflege_erwachsene_v2']:.3f}, "
                  f"ab 80 {z['pflege_ab80']:.3f}, Auto weg {z['auto_weg_allein_pflege']}", flush=True)
    pd.DataFrame(prot).to_csv(DATEN / "merkmale_v2_protokoll.csv", index=False)
    print(f"Fertig: {len(prot)} Replikate in {time.time() - t0:.0f} s → agenten/v2/")


if __name__ == "__main__":
    main()
