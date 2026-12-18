"""
Selbsttest der synthetischen Bevölkerung (bevoelkerung/).  Bricht mit AssertionError ab,
wenn etwas nicht stimmt; sonst „Alle Prüfungen bestanden“.

Prüft (Replikat 1, Standard-Seed):
  1. Seed: jeder Haushalt genau eine Bezugsperson, Größe = Zahl der Personen, Typ passt zu Rollen
  2. Bevölkerung: genau 56.060 Personen; Einwohner je 100-m-Zelle = Zensus EXAKT
  3. Haushalte: alle Mitglieder in derselben Zelle und am selben Punkt; Größe stimmt
  4. Spalte simuliert = 1 überall; Kodierung wie personen_skalen.csv (kategoriale Spalten nur
     bekannte Codes, z. B. medikamente_vorrat ∈ {0; 1,5; 4,5; 10}; metrische im Wertebereich)
  5. lade_fuer_abm: alle Spalten von personen_skalen.csv vorhanden, keine NaN in den ABM-Spalten,
     nachbarn n × k ohne eigenen Haushalt, mast 0 … M−1
  6. Validierung (falls gelaufen): bei den zurückgehaltenen Tabellen Familienstand und
     Lebensform ist das Campus-File auf Stadt- und Zonenebene besser als der Ersatz-Seed

Aufruf:  .venv/bin/python bevoelkerung/pruefen.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
PROJEKT = ORDNER.parent
DATEN = ORDNER / "daten"
sys.path.insert(0, str(ORDNER))
sys.path.insert(0, str(PROJEKT))

from bevoelkerung import lade_bevoelkerung, lade_fuer_abm   # noqa: E402


def ok(text):
    print(f"  ok  {text}")


def main():
    # 1) Seed
    for praefix in ("seed", "seed_ersatz"):
        h = pd.read_csv(DATEN / f"{praefix}_haushalte.csv")
        p = pd.read_csv(DATEN / f"{praefix}_personen.csv")
        n_ref = p[p.rolle == 1].groupby("hh_seed").size()
        assert (n_ref.reindex(h.hh_seed).fillna(0) == 1).all(), f"{praefix}: Bezugsperson fehlt/doppelt"
        gr = p.groupby("hh_seed").size().reindex(h.hh_seed).to_numpy()
        assert (gr == h.hh_groesse.to_numpy()).all(), f"{praefix}: Haushaltsgröße stimmt nicht"
        hat_partner = p[p.rolle == 2].hh_seed.unique()
        paare = h[h.hh_typ.isin([2, 3])].hh_seed
        assert paare.isin(hat_partner).all(), f"{praefix}: Paar-Haushalt ohne Partner"
        assert (h.gewicht > 0).all()
        ok(f"{praefix}: {len(h)} Haushalte konsistent (Quelle {h.quelle.iloc[0]})")

    # 2)–4) Bevölkerung
    z = pd.read_csv(DATEN / "zellen_zonen.csv")
    pers = lade_bevoelkerung(1)
    assert len(pers) == 56060 == int(z.ew_Einwohner.sum())
    je_zelle = np.bincount(pers.zellindex, minlength=len(z))
    assert (je_zelle == z.ew_Einwohner.to_numpy()).all(), "Einwohner je Zelle stimmen nicht"
    ok("56.060 Personen, Einwohner je 100-m-Zelle exakt wie Zensus")
    g = pers.groupby("haushalt_id")
    assert (g.zellindex.nunique() == 1).all() and (g.x.nunique() == 1).all() and (g.y.nunique() == 1).all()
    assert (g.size() == g.hh_groesse.first()).all()
    assert (pers.groupby("haushalt_id").haushaltsvertretung.sum() == 1).all()
    ok(f"{pers.haushalt_id.nunique()} Haushalte: Mitglieder am selben Ort, Größe stimmt, je eine Vertretung")
    assert (pers.simuliert == 1).all()
    ok("alle Personen als simuliert markiert")

    # 4b) Kodierung wie personen_skalen.csv
    mv = set(np.round(pers.medikamente_vorrat.unique(), 3))
    assert mv <= {0.0, 1.5, 4.5, 10.0}, f"medikamente_vorrat hat Werte außerhalb der Tagesklassen: {mv}"
    assert ((pers.medikamente_vorrat > 0) == (pers.medikamente == 1)).all(), "Vorrat > 0 nur mit Medikamenten"
    assert (pers.medikamente_kuehl <= pers.medikamente).all() and (pers.kanal_autoradio <= pers.auto).all()
    skalen_df = pd.read_csv(PROJEKT / "daten" / "personen_skalen.csv")
    # haushalt ist laut survey/codebook.md (MA02) metrisch 1–20; die simulierten Befragten haben
    # nur 1–5, die echte Synthese auch 6–8 -> eigener Bereichstest statt Kategorienvergleich
    assert pers.haushalt.between(1, 20).all() and (pers.haushalt == pers.hh_groesse).all()
    # wasser_liter hängt an der Haushaltsgröße (VO01: Liter = Tage · 2 · haushalt), Codebuch 0–500
    assert pers.wasser_liter.between(0, 500).all()
    for c in [c for c in pers.columns if c in skalen_df.columns and c not in ("haushalt", "wasser_liter")]:
        werte_s = set(np.round(skalen_df[c].dropna().unique(), 3))
        if len(werte_s) <= 12:                       # kategoriale Spalte: nur bekannte Codes
            neu = set(np.round(pers[c].dropna().unique(), 3)) - werte_s
            assert not neu, f"{c}: Codes {neu} kommen in personen_skalen.csv nicht vor"
        elif c not in ("alter", "alter_10"):         # metrisch: im Wertebereich der Befragten
            # Toleranz 0,01: die Replikate speichern Kommazahlen mit 4 signifikanten Stellen
            assert pers[c].between(skalen_df[c].min() - 0.01, skalen_df[c].max() + 0.01).all(), c
    ok("Kodierung wie personen_skalen.csv (u. a. medikamente_vorrat ∈ {0; 1,5; 4,5; 10})")

    # 5) ABM-Schnittstelle
    agenten, raum = lade_fuer_abm(1, k=8)
    skalen = pd.read_csv(PROJEKT / "daten" / "personen_skalen.csv", nrows=1).columns
    fehlt = [c for c in skalen if c not in agenten.columns]
    assert not fehlt, f"Spalten fehlen: {fehlt}"
    import abm
    abm_spalten = ["schwere_c", "selbstwirksamkeit_c", "vorrat_tage", "kinder", "auto", "alter_10"] + \
        [c for c in abm.PERSON_SPALTEN if c in agenten]
    assert not agenten[abm_spalten].isna().any().any(), "NaN in ABM-Spalten"
    nb = raum["nachbarn"]
    assert nb.shape == (len(agenten), 8) and nb.min() >= 0 and nb.max() < len(agenten)
    assert set(agenten.haushaltsvertretung.unique()) <= {0, 1}
    assert (agenten.groupby("haushalt_id").haushaltsvertretung.sum() == 1).all(), "nicht genau eine Vertretung"
    assert ((agenten.haushaltsvertretung == 1) == (agenten.rolle == 1)).all()
    hh = agenten.haushalt_id.to_numpy()
    assert (hh[nb] != hh[:, None]).all(), "Nachbar aus eigenem Haushalt"
    m = raum["mast"]
    assert m.min() == 0 and len(np.unique(m)) == m.max() + 1
    ok(f"lade_fuer_abm: {len(agenten)} Agenten, {len(skalen)} Spalten wie personen_skalen.csv, "
       f"nachbarn {nb.shape}, {m.max() + 1} Funkzellen, je Haushalt genau eine Vertretung")

    # 6) Validierung
    vd = DATEN / "validierung.csv"
    if vd.exists():
        v = pd.read_csv(vd)
        mw = v.groupby(["tabelle", "ebene", "seed"]).srmse.mean().unstack("seed")
        if {"Campus-File", "Ersatz-Seed"} <= set(mw.columns):
            for tab in ("Familienstand", "Lebensform"):
                for eb in ("Stadt", "Zone"):
                    c, e = mw.loc[(tab, eb), "Campus-File"], mw.loc[(tab, eb), "Ersatz-Seed"]
                    assert c < e, f"{tab}/{eb}: Campus {c:.3f} nicht besser als Ersatz {e:.3f}"
            ok("held-out Familienstand/Lebensform: Campus-File besser als Ersatz-Seed")
    print("Alle Prüfungen bestanden.")


if __name__ == "__main__":
    main()
