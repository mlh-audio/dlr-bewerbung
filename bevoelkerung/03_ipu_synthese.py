"""
BEVÖLKERUNG – SCHRITT 3: Synthetische Bevölkerung von Sankt Augustin (1:1) per IPU
==================================================================================

Ergebnis: 20 Replikate einer synthetischen Bevölkerung mit GENAU den 56.060 Einwohnern des
Zensus-2022-Gitters, jede Person mit Haushalt, 100-m-Zelle, Koordinate und Merkmalen.
ALLE PERSONEN SIND SIMULIERT (keine echte Person, kein echter Haushalt) – Spalte „simuliert“.

Ablauf (Details zu IPU/TRS/Verteilung in ipu.py)
------------------------------------------------
 a) Zellen vorbereiten (daten/zensus_zellen.csv aus Schritt 1)
    * Gemeinschaftsunterkünfte (GU: Pflegeheime, Wohnheime …) sind keine Privathaushalte.
      Ihre Bewohner zählen zur Einwohnerzahl, aber nicht zu den Haushaltstabellen.  Schätzung
      je Zelle:  GU = Einwohner − Haushalte × durchschnittliche Haushaltsgröße, wenn der Rest
      deutlich ist (> 5 Personen und > 10 % der Zelle; kleinere Reste sind Rauschen der
      Geheimhaltung).  Zellen ganz ohne Haushaltsangaben: ab 30 Einwohnern GU (z. B. eine Zelle
      mit 106 Einwohnern, davon 76 über 80 – offensichtlich ein Pflegeheim), darunter
      Privathaushalte, deren Angaben nur geheim gehalten sind.
 b) Zonen bilden: 1-km-Gitterzellen; Zonen unter 500 Einwohnern werden mit der nächsten Zone
    zusammengelegt (zu wenig Information für eine stabile Gewichtung).
 c) Ränder je Zone aus den 100-m-Zellen summieren.  „–“ (geheim) zählt als 0; danach wird jede
    Randverteilung auf die Gesamtzahl der Zone hochskaliert (Annahme: Geheimhaltung trifft
    alle Kategorien anteilig – kleine Kategorien werden dadurch eher unterschätzt).
      Haushaltsränder: Größe (1 … 6+), Typ (5 Familien-Typen), Seniorenstatus (3), GU-Zahl
      Personenränder: Alter in 10er-Gruppen (9 Klassen)
 d) IPU je Zone (ipu.ipu), dann TRS (ipu.trs) getrennt für Privathaushalte und GU, dann die
    Personenzahl der Zone exakt herstellen (ipu.personen_genau_treffen).
 e) Haushalte auf die 100-m-Zellen der Zone verteilen (ipu.auf_zellen_verteilen): Einwohner je
    Zelle exakt, Haushaltsgröße und Alter je Zelle so gut es geht.  Koordinate = Zellmittelpunkt
    + gleichverteilter Versatz (± 45 m) je Haushalt, alle Mitglieder am selben Punkt.
 f) Zusatzmerkmale (merkmale.py, Quoten in merkmale_annahmen.json).
 g) Speichern: agenten/bevoelkerung_r01.csv.gz … r20 und daten/ipu_protokoll.csv.

Replikate: Basis-Seed 20261217, Replikat r nutzt Seed 20261217 + r.  Das IPU-Gewicht ist für
alle Replikate gleich (deterministisch); Zufall steckt in TRS, Zellverteilung und Merkmalen.

Aufruf:  .venv/bin/python bevoelkerung/03_ipu_synthese.py [--replikate 20] [--seed ersatz]
         --seed ersatz: Ersatz-Seed statt Campus-File -> agenten/ersatz_bevoelkerung_rNN.csv.gz,
         daten/ipu_protokoll_ersatz.csv (nur für den Vergleich in Schritt 4)
Laufzeit: siehe README (gemessen).
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

import ipu
import merkmale

ORDNER = Path(__file__).resolve().parent
DATEN = ORDNER / "daten"
AGENTEN = ORDNER / "agenten"
AGENTEN.mkdir(exist_ok=True)
BASIS_SEED = 20261217
MIN_ZONE = 500                       # Einwohner; kleinere Zonen werden zusammengelegt

ALTER_SPALTEN = ["Unter10", "a10bis19", "a20bis29", "a30bis39", "a40bis49", "a50bis59",
                 "a60bis69", "a70bis79", "a80undaelter"]
GROESSE_SPALTEN = ["1_Person", "2_Personen", "3_Personen", "4_Personen", "5_Personen",
                   "6_Personen_und_mehr"]
TYP_SPALTEN = ["EinpersHH_SingleHH", "Paare_ohneKind", "Paare_mitKind", "Alleinerziehende",
               "MehrpersHHohneKernfam"]
SENIOR_SPALTEN = ["HH_nurSenioren", "HH_mitSenioren", "HH_ohneSenioren"]


# ---------------------------------------------------------------------------
# a) Zellen
# ---------------------------------------------------------------------------
def zellen_vorbereiten():
    z = pd.read_csv(DATEN / "zensus_zellen.csv")
    ew = z["ew_Einwohner"].to_numpy(float)
    hh = z["hhgr_Insgesamt_Haushalte"].to_numpy(float)
    dgr = z["dhhgr_DurchschnHHGroesse"].to_numpy(float)
    rest = ew - hh * dgr
    gu = np.where(np.isnan(hh), np.where(ew >= 30, ew, 0),
                  np.where((rest > 5) & (rest > 0.1 * ew), np.round(rest), 0))
    z["gu"] = gu.astype(int)
    z["privat"] = (ew - z["gu"]).astype(int)
    return z


# ---------------------------------------------------------------------------
# b) Zonen
# ---------------------------------------------------------------------------
def zonen_bilden(z):
    """1-km-Zellen als Startzonen; die kleinste Zone unter MIN_ZONE Einwohnern wird so lange
    mit der nächstgelegenen Zone (Abstand der einwohnergewichteten Schwerpunkte) vereinigt,
    bis alle Zonen groß genug sind."""
    zone = z["km_id"].astype("category").cat.codes.to_numpy().copy()
    ew = z["ew_Einwohner"].to_numpy(float)
    while True:
        ids = np.unique(zone)
        summe = np.array([ew[zone == i].sum() for i in ids])
        if summe.min() >= MIN_ZONE:
            break
        klein = ids[np.argmin(summe)]
        sx = np.array([np.average(z.x[zone == i], weights=ew[zone == i]) for i in ids])
        sy = np.array([np.average(z.y[zone == i], weights=ew[zone == i]) for i in ids])
        k = np.flatnonzero(ids == klein)[0]
        d = np.hypot(sx - sx[k], sy - sy[k])
        d[k] = np.inf
        zone[zone == klein] = ids[np.argmin(d)]
    # fortlaufend nummerieren
    _, zone = np.unique(zone, return_inverse=True)
    z["zone"] = zone
    return z


# ---------------------------------------------------------------------------
# c) Ränder je Zone
# ---------------------------------------------------------------------------
def raender_zone(zz):
    """Zielwerte (Ränder) einer Zone, alle auf gemeinsame Summen skaliert."""
    E = zz["ew_Einwohner"].sum()
    GU = zz["gu"].sum()
    P = E - GU                                                    # Personen in Privathaushalten
    hh_bekannt = zz["hhgr_Insgesamt_Haushalte"].notna()
    # Haushaltszahl: bekannte Zellen + für Zellen ohne Angabe aus der mittleren Größe geschätzt
    mittel = (zz.loc[hh_bekannt, "privat"].sum() / zz.loc[hh_bekannt, "hhgr_Insgesamt_Haushalte"].sum()
              if hh_bekannt.any() else 2.1)
    H = zz.loc[hh_bekannt, "hhgr_Insgesamt_Haushalte"].sum() + zz.loc[~hh_bekannt, "privat"].sum() / mittel

    def verteilung(praefix, spalten, total):
        werte = zz[[f"{praefix}_{s}" for s in spalten]].fillna(0).sum().to_numpy(float)
        if werte.sum() == 0:
            return np.full(len(spalten), total / len(spalten))
        return werte / werte.sum() * total

    return {
        "groesse": verteilung("hhgr", GROESSE_SPALTEN, H),
        "typ": verteilung("hhtyp", TYP_SPALTEN, H),
        "senior": verteilung("senior", SENIOR_SPALTEN, H),
        "gu": float(GU),
        "alter": verteilung("alter10", ALTER_SPALTEN, E),
        "E": int(E), "GU": int(GU), "P": int(P), "H": H,
    }


# ---------------------------------------------------------------------------
# Seed als Häufigkeitsmatrix
# ---------------------------------------------------------------------------
def seed_laden(praefix="seed"):
    """praefix 'seed' = Standard-Seed (Campus-File, falls vorhanden), 'seed_ersatz' = Ersatz-Seed."""
    h = pd.read_csv(DATEN / f"{praefix}_haushalte.csv").sort_values("hh_seed").reset_index(drop=True)
    p = pd.read_csv(DATEN / f"{praefix}_personen.csv")
    if "gewicht" not in h:
        h["gewicht"] = 1.0
    pos = pd.Series(np.arange(len(h)), index=h.hh_seed)
    p["hpos"] = pos.loc[p.hh_seed].to_numpy()
    p["aklasse"] = np.minimum(p.alter // 10, 8)
    alter_zaehler = np.zeros((len(h), 9), int)
    np.add.at(alter_zaehler, (p.hpos.to_numpy(), p.aklasse.to_numpy()), 1)
    gu = h.gu.to_numpy() == 1
    privat = ~gu
    A = np.column_stack(
        [(privat & (np.minimum(h.hh_groesse, 6) == k)) for k in range(1, 7)]
        + [(privat & (h.hh_typ == k)) for k in range(1, 6)]
        + [(privat & (h.senior == k)) for k in range(1, 4)]
        + [gu]).astype(float)
    A = np.column_stack([A, alter_zaehler])                      # Personenspalten
    return h, p, A, alter_zaehler


def ziele_vektor(r):
    return np.concatenate([r["groesse"], r["typ"], r["senior"], [r["gu"]], r["alter"]])


# ---------------------------------------------------------------------------
# Ein Replikat
# ---------------------------------------------------------------------------
def replikat_erzeugen(r, z, h, p, A, alter_zaehler, gewichte, protokoll=None):
    rng = np.random.default_rng(BASIS_SEED + r)
    groesse = h.hh_groesse.to_numpy()
    gu = h.gu.to_numpy() == 1
    teile_h, hh_zaehler = [], 0
    for zone in sorted(z.zone.unique()):
        zz = z[z.zone == zone]
        R = raender_zone(zz)
        w = gewichte[zone]
        # d) TRS getrennt: GU-Personen exakt R["GU"], Privathaushalte auf gerundete Gewichtssumme
        kop = np.zeros(len(h), int)
        if R["GU"] > 0:
            kop[gu] = ipu.trs(w[gu], rng, ziel=R["GU"])
        kop[~gu] = ipu.trs(w[~gu], rng)
        kp = ipu.personen_genau_treffen(kop[~gu], groesse[~gu], w[~gu], R["P"], rng)
        kop[~gu] = kp
        idx = np.repeat(np.arange(len(h)), kop)                    # Seed-Haushalt je Kopie
        # e) auf Zellen verteilen: Privathaushalte und GU getrennt (eigene Kapazitäten)
        zellen = zz.index.to_numpy()
        zelle = np.empty(len(idx), int)
        n_gr = zz[[f"hhgr_{s}" for s in GROESSE_SPALTEN]].fillna(0).to_numpy(float)
        m_alt = zz[[f"alter10_{s}" for s in ALTER_SPALTEN]].fillna(0).to_numpy(float)
        for ist_gu, kap in ((False, zz["privat"].to_numpy()), (True, zz["gu"].to_numpy())):
            sel = np.flatnonzero(gu[idx] == ist_gu)
            if len(sel) == 0:
                continue
            nutzbar = kap > 0
            lokal = ipu.auf_zellen_verteilen(groesse[idx[sel]], alter_zaehler[idx[sel]], kap[nutzbar],
                                             n_gr[nutzbar], m_alt[nutzbar], rng)
            zelle[sel] = zellen[nutzbar][lokal]
        teile_h.append(pd.DataFrame({"hh_seed": h.hh_seed.to_numpy()[idx], "zellindex": zelle,
                                     "zone": zone}))
        if protokoll is not None:
            protokoll.append({"zone": int(zone), "zellen": len(zz), "einwohner": R["E"], "gu": R["GU"],
                              "haushalte_ziel": round(R["H"], 1), "haushalte_synth": int((~gu[idx]).sum())})
    hh = pd.concat(teile_h, ignore_index=True)
    hh["haushalt_id"] = np.arange(1, len(hh) + 1)
    # Koordinaten: Zellmittelpunkt + Versatz je Haushalt (alle Mitglieder am selben Punkt)
    hh["x"] = z.x.to_numpy()[hh.zellindex] + rng.uniform(-45, 45, len(hh))
    hh["y"] = z.y.to_numpy()[hh.zellindex] + rng.uniform(-45, 45, len(hh))
    hh["gitter_id"] = z.gitter_id.to_numpy()[hh.zellindex]
    hh["km_id"] = z.km_id.to_numpy()[hh.zellindex]
    # Personen dazuholen
    pers = hh.merge(p.drop(columns=["hpos", "aklasse"], errors="ignore"), on="hh_seed")
    pers = pers.merge(h[["hh_seed", "hh_groesse", "hh_typ", "senior", "gu", "lebensform"]], on="hh_seed")
    pers = pers.sort_values(["haushalt_id", "pnr"]).reset_index(drop=True)
    pers.insert(0, "person_id", np.arange(1, len(pers) + 1))
    # f) Merkmale
    pers = merkmale.zuweisen(pers, z, rng)
    pers["replikat"] = r
    pers["simuliert"] = 1
    return pers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replikate", type=int, default=20)
    ap.add_argument("--seed", choices=["standard", "ersatz"], default="standard",
                    help="standard = daten/seed_*.csv (Campus-File), ersatz = daten/seed_ersatz_*.csv")
    args = ap.parse_args()
    # Ausgabenamen: Standard ohne Zusatz, Ersatz mit Präfix/Suffix, damit beide nebeneinander liegen
    praefix = "seed" if args.seed == "standard" else "seed_ersatz"
    datei_vor = "" if args.seed == "standard" else "ersatz_"
    suffix = "" if args.seed == "standard" else "_ersatz"
    t0 = time.time()
    z = zonen_bilden(zellen_vorbereiten())
    h, p, A, alter_zaehler = seed_laden(praefix)
    # Startgewichte: beim Campus-File der Hochrechnungsfaktor (ef952).  IPU ändert sie nur so
    # weit, wie die Ränder es verlangen; ohne Rand bleibt die hochgerechnete Struktur erhalten.
    w0 = h.gewicht.to_numpy(float)
    quelle = h.quelle.iloc[0]
    print(f"Seed: {len(h)} Haushalte, Quelle '{quelle}' | Zellen {len(z)}, Zonen {z.zone.nunique()}, "
          f"GU-Personen {z.gu.sum()}, Einwohner {z.ew_Einwohner.sum():.0f}")
    # IPU-Gewichte je Zone (deterministisch, für alle Replikate gleich)
    gewichte, fit = {}, []
    for zone in sorted(z.zone.unique()):
        R = raender_zone(z[z.zone == zone])
        C = ziele_vektor(R)
        w, verlauf = ipu.ipu(A, C, w0=w0)
        gewichte[zone] = w
        ist = A.T @ w
        fit.append({"zone": int(zone), "runden": len(verlauf), "delta": float(verlauf[-1]),
                    "max_rel_abw_haushalt": float(np.max(np.abs(ist[:15] - C[:15]) / np.maximum(C[:15], 1))),
                    "max_rel_abw_personen": float(np.max(np.abs(ist[15:] - C[15:]) / np.maximum(C[15:], 1)))})
    fit = pd.DataFrame(fit)
    print(f"IPU: Runden im Mittel {fit.runden.mean():.0f}, δ (mittl. rel. Abweichung) "
          f"Median {fit.delta.median():.4f}, max {fit.delta.max():.4f}  ({time.time() - t0:.1f} s)")
    z.to_csv(DATEN / "zellen_zonen.csv", index=False)
    for r in range(1, args.replikate + 1):
        t1 = time.time()
        prot = [] if r == 1 else None
        pers = replikat_erzeugen(r, z, h, p, A, alter_zaehler, gewichte, prot)
        if prot is not None:
            pd.DataFrame(prot).merge(fit, on="zone").to_csv(DATEN / f"ipu_protokoll{suffix}.csv", index=False)
        assert len(pers) == int(z.ew_Einwohner.sum()), "Einwohnersumme stimmt nicht"
        pers["seed_quelle"] = quelle
        pers.to_csv(AGENTEN / f"{datei_vor}bevoelkerung_r{r:02d}.csv.gz", index=False, float_format="%.4g")
        tsd = lambda n: f"{n:,}".replace(",", ".")              # deutsche Tausenderpunkte
        print(f"  Replikat {r:2d}: {tsd(len(pers))} Personen, {tsd(pers.haushalt_id.nunique())} Haushalte "
              f"({time.time() - t1:.1f} s)", flush=True)
    (DATEN / f"synthese_meta{suffix}.json").write_text(json.dumps({
        "seed_quelle": quelle, "replikate": args.replikate, "basis_seed": BASIS_SEED,
        "zonen": int(z.zone.nunique()), "min_zone": MIN_ZONE,
        "einwohner": int(z.ew_Einwohner.sum()), "gu_personen": int(z.gu.sum()),
        "laufzeit_s": round(time.time() - t0, 1)}, indent=1))
    print(f"Fertig in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
