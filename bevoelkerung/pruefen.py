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
Paket 2a (V2), seit 19.12.2026:
  7. V1-Gleichheit: lade_fuer_abm mit Standard-Schaltern = Fingerabdruck v1.0; V1-Agentendateien
     unverändert (v1_referenz.py)
  8. V2-Dateien (alle 40, falls vorhanden): gleiche Personen in gleicher Zeilenfolge wie V1;
     pflegebedarf/pflegeart konsistent (Art 4 nur in GU, Art 0 genau ohne Bedarf), pflege ab 80 > 0,
     niemand pflegt sich selbst, Kinder pflegen nicht, Autoanteil der Privathaushalte wie V1
  9. Pflegequote je Alter × Geschlecht × Wohnform (Mittel über die Replikate) höchstens
     max(2 Pp, z* SE) vom Zielwert entfernt, z* = Bonferroni über alle Zellen (≈ 3,6); Zellen
     über 3 SE werden genannt (daten/validierung_pflege.csv aus 04 --teil pflege)
 10. Gruppen: g2 = pflegebedarf, g1 ⊂ g1_inkl_gu, g1 nur Privathaushalte, mitte = keine Gruppe
 11. Masten: mast int, 0 … M−1, Gewicht ≥ 1; emf_1km 22 Masten mit Summe 40; öffentliche Dateien
     enthalten keine Einzelstandorte (nur 1-km-Zellen)
 12. Nachbarn-Cache = Neuberechnung
Paket 2b, seit 19.12.2026:
 13. Netz (alle 40 Dateien): H × H-Schichten symmetrisch, ohne Diagonale (also keine Kante im
     eigenen Haushalt), F/N/B disjunkt, N_haus ⊂ N, abstand_F/B gleiche Struktur wie F/B und > 0,
     isolierte Haushalte ohne F/B, P je Klienten-Haushalt genau ein Dienst, D nur digitale Haushalte;
     lade_fuer_abm(netz=True) passt; netz=False ändert nichts (V1-Gleichheit oben); Nullmodell
     erzeugbar mit fast gleicher Gradfolge; anteil() = direkte Rechnung
 14. LCA-Typen: je Person ein Typ 0 … K−1 in allen 40 Replikaten; Anteile je Replikat nahe Replikat 1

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
    pruefen_v2()
    print("Alle Prüfungen bestanden.")


def pruefen_v2():
    """Prüfpunkte 7–12 (Paket 2a).  Siehe Modulkopf."""
    import subprocess
    import masten
    from bevoelkerung import gruppen, nachbarn_mit_cache, nachbarn_berechnen, koordinaten_zelle

    # 7) V1-Gleichheit (eigener Prozess, damit nichts aus diesem Lauf hineinwirkt)
    erg = subprocess.run([sys.executable, str(ORDNER / "v1_referenz.py")], capture_output=True, text=True)
    assert erg.returncode == 0, "V1-Gleichheit verletzt:\n" + erg.stdout + erg.stderr
    ok("V1-Gleichheit: lade_fuer_abm (Standard) und alle V1-Agentendateien gleich v1.0")

    # 8) V2-Dateien
    v2 = sorted((ORDNER / "agenten" / "v2").glob("*.csv.gz"))
    v1 = sorted((ORDNER / "agenten").glob("*.csv.gz"))
    assert len(v2) == len(v1) == 40, f"V2-Dateien: {len(v2)} von {len(v1)} – erst 06_merkmale_v2.py laufen lassen"
    spalten = ["person_id", "haushalt_id", "gitter_id", "alter", "geschlecht", "gu", "hh_groesse",
               "rolle", "pflege", "auto", "kanal_autoradio", "medikamente", "medikamente_vorrat",
               "medikamente_kuehl"]
    for d2 in v2:
        a = pd.read_csv(ORDNER / "agenten" / d2.name, usecols=spalten)
        b = pd.read_csv(d2, usecols=spalten + ["pflegebedarf", "pflegeart"])
        for c in ["person_id", "haushalt_id", "gitter_id", "alter", "geschlecht", "gu", "hh_groesse", "rolle"]:
            assert (a[c].to_numpy() == b[c].to_numpy()).all(), f"{d2.name}: {c} weicht von V1 ab"
        assert set(b.pflegebedarf.unique()) <= {0, 1} and set(b.pflegeart.unique()) <= {0, 1, 2, 3, 4}
        assert ((b.pflegeart == 0) == (b.pflegebedarf == 0)).all(), f"{d2.name}: pflegeart 0 ≠ kein Bedarf"
        assert ((b.pflegeart == 4) == ((b.pflegebedarf == 1) & (b.gu == 1))).all(), f"{d2.name}: Art 4 ≠ GU"
        assert b.pflege[b.alter >= 80].mean() > 0, f"{d2.name}: pflege ab 80 immer 0"
        assert not ((b.pflege == 1) & (b.pflegebedarf == 1)).any(), f"{d2.name}: pflegt trotz Pflegebedarf"
        assert not ((b.pflege == 1) & (b.alter < 18)).any(), f"{d2.name}: Kind pflegt"
        erw = b.alter >= 18
        assert b.pflege[erw].sum() == a.pflege[erw].sum(), f"{d2.name}: Zahl Pflegender ≠ V1"
        hh_a = a[a.gu == 0].groupby("haushalt_id").auto.first()
        hh_b = b[b.gu == 0].groupby("haushalt_id").auto.first()
        assert hh_a.sum() == hh_b.sum(), f"{d2.name}: Autoanteil Privathaushalte ≠ V1"
        assert (b.groupby("haushalt_id").auto.nunique() == 1).all(), f"{d2.name}: Auto im Haushalt uneinheitlich"
        assert (b.kanal_autoradio <= b.auto).all() and (b.medikamente_kuehl <= b.medikamente).all()
        assert ((b.medikamente_vorrat > 0) == (b.medikamente == 1)).all(), f"{d2.name}: Vorrat ↔ Medikamente"
    ok(f"{len(v2)} V2-Dateien: gepaart zu V1, Pflegeart konsistent (Art 4 nur GU), pflege ab 80 > 0, "
       "Pflegende ohne eigenen Bedarf und erwachsen, Zahl Pflegender und Autoanteil wie V1")

    # 9) Pflegequote gegen Zielwert
    vp = DATEN / "validierung_pflege.csv"
    assert vp.exists(), "daten/validierung_pflege.csv fehlt – erst 04_validierung.py --teil pflege"
    t = pd.read_csv(vp)
    t = t[t.wohnform != "alle"]
    assert set(t.seed) == {"standard", "ersatz"} and (t.replikate == 20).all(), "Pflegetabelle unvollständig"
    aus = t[t.abweichung_pp.abs() > t.toleranz_bonferroni_pp]
    assert aus.empty, f"Pflegequote außerhalb der Toleranz:\n{aus}"
    ueber3 = t[t.abweichung_pp.abs() > t.toleranz_pp]
    ok(f"Pflegequote: alle {len(t)} Zellen Alter × Geschlecht × Wohnform innerhalb max(2 Pp, z* SE) "
       f"(größte Abweichung {t.abweichung_pp.abs().max():.2f} Pp; über 3 SE: {len(ueber3)} – "
       + ", ".join(f"{z.seed} {z.wohnform} {z.alter} g{z.geschlecht} {z.abweichung_pp:+.2f} Pp"
                   for z in ueber3.itertuples()) + ")")

    # 10) Gruppen (Replikat 1, beide Seeds)
    for seed in ("ersatz", "standard"):          # standard zuletzt: die Meldung nennt dessen Zahlen
        from bevoelkerung import lade_bevoelkerung
        p = lade_bevoelkerung(1, seed=seed, merkmale="v2")
        g = gruppen(p)
        assert (g.g2 == p.pflegebedarf).all(), "g2 ≠ pflegebedarf"
        assert (g.g1 <= g.g1_inkl_gu).all() and not (g.g1 & (p.gu == 1)).any(), "g1 enthält GU"
        assert ((g.g1 == 1) == ((p.hh_groesse == 1) & (p.alter >= 75) & (p.gu == 0))).all()
        assert ((g.g3 == 1) == (p.auto == 0)).all()
        assert (g.mitte == 1 - g[["g1", "g2", "g3", "g4"]].max(axis=1)).all()
    ok(f"Gruppen: g2 = pflegebedarf, g1 nur Privathaushalte (⊂ g1_inkl_gu), mitte = keine Gruppe "
       f"(Campus r01: G1 {int(g.g1.sum())}, G2 {int(g.g2.sum())}, G3 {int(g.g3.sum())}, G4 {int(g.g4.sum())})")

    # 11) Masten
    p = lade_bevoelkerung(1)
    for quelle in ("schematisch", "emf_1km"):
        m = masten.zuordnen(p, quelle)
        assert m["mast"].dtype == np.int64 and m["mast"].min() >= 0 and m["mast"].max() < m["mast_anzahl"]
        assert len(m["mast_xy"]) == m["mast_anzahl"] == len(m["mast_gewicht"]) and (m["mast_gewicht"] >= 1).all()
    m = masten.zuordnen(p, "emf_1km")
    assert m["mast_anzahl"] == 22 and m["mast_gewicht"].sum() == 40, "emf_1km: nicht 22 Masten / 40 Standorte"
    assert masten.zuordnen(p, "schematisch")["mast_anzahl"] == 38
    oeff = pd.read_csv(DATEN / "masten_1km.csv")
    # öffentliche Datei: nur 1-km-Zellen (Koordinaten = Zellmittelpunkte auf …500 m), keine Punkte
    for c in [c for c in oeff.columns if c in ("x", "y")]:
        assert ((oeff[c] % 1000) == 500).all(), f"masten_1km.csv: {c} ist kein 1-km-Zellmittelpunkt"
    assert not [c for c in oeff.columns if "lat" in c.lower() or "lon" in c.lower()], "Punktkoordinaten öffentlich"
    ok("Masten: int-Codes 0 … M−1, Gewicht ≥ 1, schematisch 38, emf_1km 22 (Summe 40); "
       "masten_1km.csv nur 1-km-Zellmittelpunkte")

    # 12) Nachbarn-Cache = Neuberechnung (V2-Koordinaten, Replikat 1)
    x, y = koordinaten_zelle(p, 1)
    hh = p.haushalt_id.to_numpy()
    nachbarn_mit_cache(x, y, hh, 8, cache=True)                  # Cache füllen (falls leer)
    assert np.array_equal(nachbarn_mit_cache(x, y, hh, 8, cache=True), nachbarn_berechnen(x, y, hh, 8))
    ok("Nachbarn-Cache liefert exakt die Neuberechnung")
    pruefen_2b()


def pruefen_2b():
    """Prüfpunkte 13–14 (Paket 2b)."""
    import scipy.sparse as sp
    import netzwerk
    import typen_lca
    from bevoelkerung import lade_bevoelkerung
    dateien = sorted((ORDNER / "agenten" / "netz").glob("*netz_r*.npz"))
    assert len(dateien) == 40, f"Netzdateien: {len(dateien)} von 40 – erst netzwerk.py laufen lassen"
    for d in dateien:
        seed = "ersatz" if d.name.startswith("ersatz_") else "standard"
        r = int(d.name.split("_r")[-1][:2])
        n = netzwerk.lade(r, seed)
        H = len(n["isoliert"])
        for s in ["N", "N_haus", "F", "B", "abstand_F", "abstand_B"]:
            a = n[s]
            assert a.shape == (H, H), f"{d.name} {s}: Form"
            assert abs(a - a.T).max() == 0 if a.nnz else True, f"{d.name} {s}: nicht symmetrisch"
            assert a.diagonal().sum() == 0, f"{d.name} {s}: Diagonale (Kante im eigenen Haushalt)"
        bin_ = {s: (n[s] != 0).astype(np.int8) for s in ["N", "N_haus", "F", "B"]}
        assert bin_["F"].multiply(bin_["N"]).nnz == 0 and bin_["F"].multiply(bin_["B"]).nnz == 0 \
            and bin_["N"].multiply(bin_["B"]).nnz == 0, f"{d.name}: Schichten F/N/B nicht disjunkt"
        assert (bin_["N_haus"] - bin_["N_haus"].multiply(bin_["N"])).nnz == 0, f"{d.name}: N_haus ⊄ N"
        for s in ["F", "B"]:
            m1, m2 = n[f"abstand_{s}"], n[s]
            assert np.array_equal(m1.indptr, m2.indptr) and np.array_equal(m1.indices, m2.indices), \
                f"{d.name}: abstand_{s} hat nicht die Struktur von {s}"
            assert (n[f"abstand_{s}"].data > 0).all()
        grad_fb = np.diff(n["F"].indptr) + np.diff(n["B"].indptr)
        assert (grad_fb[n["isoliert"]] == 0).all(), f"{d.name}: isolierter Haushalt mit F/B-Kante"
        assert not (n["isoliert"] & (grad_fb > 0)).any() and ((grad_fb == 0) <= n["isoliert"]).all()
        assert n["hh"].max() == H - 1 and n["hh"].min() == 0
        kl = np.diff(n["P"].indptr)
        assert kl.max() <= 1, f"{d.name}: Haushalt bei mehreren Pflegediensten"
        assert int(n["dienste"].klienten_haushalte.sum()) == int(kl.sum())
        assert len(n["dienste"]) == n["P"].shape[1] and n["dienste"][["x", "y"]].notna().all().all()
    ok(f"{len(dateien)} Netze: symmetrisch, ohne Diagonale, F/N/B disjunkt, N_haus ⊂ N, Abstände passend, "
       "Isolierte ohne F/B, je Klienten-Haushalt genau ein Pflegedienst")

    # Inhalt gegen die Personen (Replikat 1, Campus): Klienten = Haushalte mit pflegeart 2; D nur digital
    p = lade_bevoelkerung(1, merkmale="v2")
    n = netzwerk.lade(1)
    amb = np.bincount(n["hh"], weights=(p.pflegeart == 2).to_numpy(float), minlength=len(n["isoliert"])) > 0
    assert ((np.diff(n["P"].indptr) == 1) == amb).all(), "P ≠ Haushalte mit ambulantem Dienst"
    dig = netzwerk.haushalt_maske(n, ((p.kanal_app == 1) | (p.kanal_social == 1)).to_numpy())
    assert (np.diff(n["D"].indptr)[~dig] == 0).all(), "D-Mitglied ohne App/Social Media"
    # anteil() gegen eine direkte Rechnung für einen Haushalt
    maske = (p.alter >= 75).to_numpy()
    x = netzwerk.haushalt_maske(n, maske)
    an = netzwerk.anteil(n, "N", maske, je_person=False)
    i = int(np.flatnonzero(np.diff(n["N"].indptr) > 2)[0])
    zeile = n["N"].getrow(i)
    assert np.isclose(an[i], (zeile.data * x[zeile.indices]).sum() / zeile.data.sum())
    ad = netzwerk.anteil(n, "D", maske, je_person=False)
    pr = netzwerk.projiziere(n, "D")
    j = int(np.flatnonzero(np.diff(pr.indptr) > 0)[0])
    assert np.isclose(ad[j], x[pr.getrow(j).indices].mean()), "anteil(D) ≠ Rechnung über projiziere(D)"
    null = netzwerk.nullmodell(n, "B", seed=1)
    g0, g1 = np.diff(n["B"].indptr), np.diff(null.indptr)
    assert abs(g0.sum() - g1.sum()) / g0.sum() < 0.01 and np.corrcoef(g0, g1)[0, 1] > 0.95, "Nullmodell"
    from bevoelkerung import lade_fuer_abm
    ag, raum = lade_fuer_abm(1, merkmale="v2", koordinaten="zelle", mast_quelle="emf_1km", netz=True, typen=True)
    assert "netz" in raum and len(raum["netz"]["hh"]) == len(ag) and "typ" in ag
    # n_isoliert / n_alter (Review 2b): 1.0/flach = unverändert; 0 = isolierte ohne N; Gewichte, nicht binär
    assert netzwerk.isolation_auf_n(n, 1.0) is n and netzwerk.n_nach_alter(n, None, 1) is n
    n0 = netzwerk.isolation_auf_n(n, 0.0)
    iso = n["isoliert"]
    assert (np.diff(n0["N"].indptr)[iso] == 0).all() and (np.diff(n0["N_haus"].indptr)[iso] == 0).all()
    assert (n0["N"].data > 0).all(), "Kanten mit Gewicht 0 nicht entfernt"
    nq = netzwerk.isolation_auf_n(n, 0.25)
    assert nq["N"].nnz == n["N"].nnz and np.isclose(nq["N"].sum(), n["N"].sum() - 0.75 * n["N"][iso].sum()
                                                    - 0.75 * n["N"][~iso][:, iso].sum())
    for s_ in ("N", "N_haus"):
        assert abs(n0[s_] - n0[s_].T).max() == 0 and n0[s_].diagonal().sum() == 0
    alter_v = p[p.haushaltsvertretung == 1].set_index("haushalt_id").alter.reindex(n["haushalt_id"]).to_numpy()
    na = netzwerk.n_nach_alter(n, alter_v, 1, "standard", "abgestuft")
    assert abs(na["N"] - na["N"].T).max() == 0 and (na["N"].multiply(n["N_haus"]) != n["N_haus"]).nnz == 0
    alt85 = alter_v >= 85                                        # ab 85 sinkt der N-Grad
    assert np.diff(na["N"].indptr)[alt85].mean() < np.diff(n["N"].indptr)[alt85].mean()
    ok("n_isoliert: 1 = unverändert, 0 = Isolierte ohne N/N_haus (Nullkanten entfernt), 0,25 skaliert "
       "Gewichte; n_alter='abgestuft' symmetrisch, Hausgemeinschaft bleibt")
    ok("Netz passt zu den Personen (P = ambulant, D nur digital), anteil() = direkte Rechnung, "
       "projiziere() und Nullmodell funktionieren, lade_fuer_abm(netz=True, typen=True) läuft")

    # 14) LCA-Typen
    t = sorted((ORDNER / "agenten" / "typen").glob("*typen_r*.npy"))
    assert len(t) == 40, f"Typdateien: {len(t)} von 40"
    an = pd.read_csv(DATEN / "typen_lca_anteile.csv")
    an = an[an.gruppe == "stadt"]
    for seed, d in an.groupby("seed"):
        sp_ = [c for c in d.columns if c.startswith("typ_")]
        abw = (d[sp_] - d[d.replikat == 1][sp_].to_numpy()).abs().max().max()
        assert abw < 0.02, f"{seed}: Typanteile schwanken über Replikate um {abw:.3f}"
        assert len(typen_lca.lade_typen(1, seed)) == 56060
    ok("LCA-Typen: 40 Replikate klassifiziert, Typanteile je Replikat höchstens 2 Pp von Replikat 1 entfernt")


if __name__ == "__main__":
    main()
