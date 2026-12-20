"""
BEVÖLKERUNG – SCHRITT 2: Seed (Startstichprobe) für die Synthese
================================================================

Was ist ein Seed?
-----------------
Die Zensus-Gitterdaten sagen uns nur RÄNDER: z. B. „in dieser Zone 400 Einpersonenhaushalte“
und „in dieser Zone 300 Menschen zwischen 70 und 79“. Wer mit wem in einem Haushalt lebt,
steht dort nicht.  Diese GEMEINSAME Struktur (z. B. Ehepaar 74/71 Jahre, oder Mutter 34 mit
Kindern 8 und 5) holen wir aus einer Mikrodaten-Stichprobe ganzer Haushalte, dem *Seed*.
Die Synthese (Schritt 3, IPU) gewichtet die Seed-Haushalte dann so, dass die gewichtete
Summe die Zensus-Ränder trifft, und „klont“ Haushalte entsprechend ihren Gewichten.

Zwei Wege
---------
A) ECHT: Mikrozensus-Campus-File der Forschungsdatenzentren (FDZ) der Statistischen Ämter.
   Download nur nach Registrierung (https://campus-file-fdz.nrw.de/, Stand 17.12.2026);
   das macht Marvin selbst. Die Datei gehört unverändert nach
       bevoelkerung/rohdaten/campusfile/
   Dieses Skript findet sie dann, listet die Variablen und liest sie über die Zuordnung in
   campusfile_zuordnung.json (Variablennamen des Campus-Files -> unsere Namen).
   Getestet am 17.12.2026 mit dem Campus-File 2010 (mz2010_cf.dta, 23.374 Personen,
   11.461 Privathaushalte); Variablen und Codes laut Schlüsselverzeichnis in der JSON-Datei.
   Seed = 8.811 westdeutsche Privathaushalte am Hauptwohnsitz + 267 GU-Personen, Startgewicht
   = Hochrechnungsfaktor.  ACHTUNG: Seed-Jahr 2010, Ränder Zensus 2022 (siehe README, Grenzen).
   Lizenz: Campus Files sind „zum Zweck der wissenschaftlichen Lehre kostenfrei“ (FDZ-Seite).
   Die Mikrodaten selbst und der daraus gelesene Seed bleiben deshalb lokal
   (bevoelkerung/.gitignore: rohdaten/, daten/seed_*.csv).

B) ERSATZ (wenn A fehlt; wird immer zusätzlich als Vergleich geschrieben): ein regelbasierter Ersatz-Seed.  Er erzeugt viele
   unterschiedliche, in sich stimmige Haushalte (Alleinlebende, Paare mit/ohne Kinder,
   Alleinerziehende, Wohngemeinschaften, Bewohner von Gemeinschaftsunterkünften) mit Alter,
   Geschlecht und Familienstand nach EIGENEN ANNAHMEN.  Die Altersstruktur muss dabei nicht
   stimmen – das erledigt die IPU-Gewichtung.  Was der Ersatz-Seed NICHT liefern kann, ist
   echte Information über Zusammenhänge, die der Zensus nicht kontrolliert (Geschlecht,
   Familienstand, Altersabstand in Paaren).  Genau diese Größen prüfen wir in Schritt 4 als
   „zurückgehaltene Ränder“ – beim Ersatz-Seed testen sie also unsere Annahmen.

Ausgabe (gleiches Format für A und B):
  daten/seed_haushalte.csv  hh_seed, hh_groesse, hh_typ, senior, gu, lebensform, gewicht, quelle
  daten/seed_personen.csv   hh_seed, pnr, alter, geschlecht, rolle, familienstand
  daten/seed_ersatz_*.csv   dasselbe für den Ersatz-Seed (immer, als Vergleich für Schritt 4)
  gewicht = Startgewicht der IPU (Campus-File: Hochrechnungsfaktor ef952, Ersatz: 1)

Codes (wie die Zensus-Tabellen):
  hh_typ   0 = Gemeinschaftsunterkunft (GU, kein privater Haushalt), 1 = Einpersonenhaushalt,
           2 = Paar ohne Kind, 3 = Paar mit Kind(ern), 4 = Alleinerziehend,
           5 = Mehrpersonenhaushalt ohne Kernfamilie
  senior   1 = nur Senioren, 2 = mit Senioren, 3 = ohne Senioren (Senior = ab 65, eigene
           Festlegung; die Datensatzbeschreibung nennt die Altersgrenze nicht -> zu prüfen)
  lebensform 1 Einpersonen, 2 Ehepaar, 3 nichteheliche Lebensgemeinschaft (inkl. eingetr.
           Lebenspartnerschaft), 4 alleinerziehende Mutter, 5 alleinerziehender Vater,
           6 Mehrpersonen ohne Kernfamilie, 0 GU
  geschlecht 1 = männlich, 2 = weiblich
  rolle    1 Bezugsperson, 2 Partner/in, 3 Kind, 4 weitere Person
  familienstand 1 ledig, 2 verheiratet, 3 verwitwet, 4 geschieden, 5 eingetragene
           Lebenspartnerschaft, 6 eingetr. Lebenspartner verstorben/Partnerschaft aufgehoben
           (5 und 6 nur im Campus-File; der Zensus 2022 weist sie ebenfalls getrennt aus)

Aufruf:  .venv/bin/python bevoelkerung/02_seed_campusfile.py [--ersatz]
         --ersatz: daten/seed_*.csv = Ersatz, auch wenn ein Campus-File da ist.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
DATEN = ORDNER / "daten"
CAMPUS = ORDNER / "rohdaten" / "campusfile"
DATEN.mkdir(exist_ok=True)
SEED = 20261217          # fester Basis-Seed des Projekts (Datum), damit alles reproduzierbar ist
SENIOR_AB = 65


# ===========================================================================
# A) Campus-File
# ===========================================================================
def campusfile_finden():
    """Sucht eine Datendatei im Campus-File-Ordner (Stata, SPSS oder CSV, auch in ZIPs)."""
    if not CAMPUS.exists():
        return None
    for muster in ("*.dta", "*.sav", "*.csv", "*.zip"):
        treffer = sorted(CAMPUS.rglob(muster))
        if treffer:
            return treffer[0]
    return None


def campusfile_lesen(pfad):
    """Liest das Mikrozensus-Campus-File 2010 und baut daraus Seed-Haushalte (Weg A).

    Getestet am 17.12.2026 mit mz2010_cf.dta (23.374 Personen).  Alle Variablennamen und Codes
    stehen in campusfile_zuordnung.json (dort auch die Codes laut Schlüsselverzeichnis).

    Schritte
    1) Datei lesen (Stata über pandas.read_stata; die Wertelabels brauchen wir nicht, weil wir
       mit den Zahlencodes aus dem Schlüsselverzeichnis arbeiten) und die Variablenliste mit
       Labels nach daten/campusfile_variablen.txt schreiben (zum Nachschlagen).
    2) Haushalts-ID bilden: Land × Auswahlbezirk × Haushaltsnummer.  Die Nummern sind
       „systemfrei“ (neu vergeben) und wiederholen sich zwischen Ost und West – deshalb gehört
       das Land (ef1) in den Schlüssel.
    3) Privathaushalte: nur Westdeutschland (Sankt Augustin liegt in NRW) und nur Haushalte am
       Hauptwohnsitz (der Zensus zählt Einwohner am Hauptwohnsitz).
    4) ROLLE im Haushalt aus dem Lebensformenkonzept (ef27, ef35):
       Wir nehmen die Lebensform, zu der die erste Person des Haushalts gehört („Hauptfamilie“).
         rolle 1 = Bezugsperson dieser Lebensform  (ef35 = 1)
         rolle 2 = Ehe-/Lebenspartner(in)           (ef35 = 2)
         rolle 3 = lediges Kind                     (ef35 = 3)
         rolle 4 = alle anderen (z. B. Großmutter im Haushalt, Mitbewohner, zweite Familie)
       Warum nicht einfach ef661 (Stellung zur Haushaltsbezugsperson)?  ef661 kennt keine
       nichtehelichen Partner (die stehen unter 9 „nicht verwandt“) und zählt auch verheiratete
       Kinder als „Kind“.  Der Zensus-Haushaltstyp „Paare mit Kind(ern)“ meint aber ledige
       Kinder einer Paarfamilie – genau das liefert das Lebensformenkonzept.
    5) Startgewicht = Hochrechnungsfaktor (ef952).  Die IPU startet dann bei der
       hochgerechneten Struktur Westdeutschlands und passt sie nur so weit an, wie die Ränder
       von Sankt Augustin es verlangen.
    6) Gemeinschaftsunterkünfte (ef31 = 2): 267 Personen aus ganz Deutschland, jede als
       eigener „Haushalt“ der Größe 1 (das Campus-File enthält keine ganzen Heime).
    """
    import zipfile
    if pfad.suffix == ".zip":
        with zipfile.ZipFile(pfad) as z:
            innen = [n for n in z.namelist() if n.lower().endswith((".dta", ".sav", ".csv"))]
            if not innen:
                raise SystemExit(f"In {pfad.name} keine .dta/.sav/.csv gefunden.")
            z.extract(innen[0], CAMPUS)
            pfad = CAMPUS / innen[0]
    labels = {}
    if pfad.suffix == ".dta":
        with pd.io.stata.StataReader(pfad) as leser:
            roh = leser.read(convert_categoricals=False)
            labels = leser.variable_labels()
    elif pfad.suffix == ".sav":
        roh = pd.read_spss(pfad, convert_categoricals=False)        # braucht pyreadstat
    else:
        roh = pd.read_csv(pfad, sep=None, engine="python")
    roh = roh.copy()                                                # Stata-Frames sind fragmentiert
    (DATEN / "campusfile_variablen.txt").write_text(
        "\n".join(f"{c}\t{labels.get(c, '')}" for c in roh.columns))
    zuo = json.loads((ORDNER / "campusfile_zuordnung.json").read_text())
    v = zuo["variablen"]
    fehlt = [x for x in v.values() if x not in roh.columns]
    if fehlt:
        raise SystemExit(
            f"Campus-File gefunden ({pfad.name}, {len(roh)} Zeilen), aber diese Variablen aus "
            f"campusfile_zuordnung.json fehlen: {fehlt}.\nVariablenliste: daten/campusfile_variablen.txt "
            "– bitte die Zuordnung anpassen und erneut starten. Bis dahin: --ersatz verwenden.")
    roh["hh_id"] = (roh[v["land"]].astype("int64") * 10**8 + roh[v["auswahlbezirk"]].astype("int64") * 100
                    + roh[v["haushalt_im_bezirk"]].astype("int64"))
    fs_codes = {int(k): w for k, w in zuo["codes"]["familienstand"].items()}
    g_codes = {int(k): w for k, w in zuo["codes"]["geschlecht"].items()}

    # ---- Privathaushalte ---------------------------------------------------------------
    aus = zuo["auswahl"]
    ph = roh[(roh[v["privathaushalt"]] == 1)
             & roh[v["land"]].isin(aus["land_privathaushalte"])
             & roh[v["haushalt_hauptwohnsitz"]].isin(aus["haushalt_hauptwohnsitz"])].copy()
    # Kontrolle: jeder Haushalt vollständig (Zeilen = Haushaltsgröße laut ef663/ef20)
    groesse_cf = ph.groupby("hh_id").size()
    assert (groesse_cf == ph.groupby("hh_id")["ef20"].first()).all(), "Haushalte unvollständig"
    ph = ph.sort_values(["hh_id", v["person_im_haushalt"]])
    # Lebensform der ersten Person je Haushalt = „Hauptfamilie“
    erste_lf = ph.groupby("hh_id")[v["lebensform_nr"]].transform("first")
    in_haupt = ph[v["lebensform_nr"]] == erste_lf
    stellung = ph[v["stellung_in_lebensform"]]
    rolle = np.select([in_haupt & (stellung == 1), in_haupt & (stellung == 2), in_haupt & (stellung == 3)],
                      [1, 2, 3], default=4)
    p = pd.DataFrame({
        "hh_seed": ph["hh_id"].to_numpy(),
        "alter": ph[v["alter"]].astype(int).to_numpy(),
        "geschlecht": ph[v["geschlecht"]].map(g_codes).astype(int).to_numpy(),
        "familienstand": ph[v["familienstand"]].map(fs_codes).astype(int).to_numpy(),
        "rolle": rolle,
    })
    assert (p.groupby("hh_seed").rolle.apply(lambda r: (r == 1).sum()) == 1).all(), "Bezugsperson fehlt/doppelt"
    p["pnr"] = p.groupby("hh_seed").cumcount() + 1
    h = haushalte_ableiten(p)
    gew = ph.groupby("hh_id")[v["hochrechnungsfaktor"]].first()
    h["gewicht"] = gew.loc[h.hh_seed].to_numpy()
    h["quelle"] = "campusfile"

    # ---- Gemeinschaftsunterkünfte (je Person ein Seed-„Haushalt“) ---------------------
    gu = roh[roh[v["privathaushalt"]] == 2]
    start = int(h.hh_seed.max()) + 1
    gu_ids = np.arange(start, start + len(gu))
    gu_p = pd.DataFrame({"hh_seed": gu_ids, "pnr": 1, "alter": gu[v["alter"]].astype(int).to_numpy(),
                         "geschlecht": gu[v["geschlecht"]].map(g_codes).astype(int).to_numpy(), "rolle": 1,
                         "familienstand": gu[v["familienstand"]].map(fs_codes).astype(int).to_numpy()})
    gu_h = pd.DataFrame({"hh_seed": gu_ids, "hh_groesse": 1, "hh_typ": 0, "senior": 0, "gu": 1,
                         "lebensform": 0, "gewicht": gu[v["hochrechnungsfaktor"]].to_numpy(),
                         "quelle": "campusfile"})
    spalten_p = ["hh_seed", "pnr", "alter", "geschlecht", "rolle", "familienstand"]
    return pd.concat([h, gu_h], ignore_index=True), pd.concat([p[spalten_p], gu_p[spalten_p]], ignore_index=True)


# ===========================================================================
# B) Ersatz-Seed (eigene Annahmen)
# ===========================================================================
def familienstand_allein(rng, alter, geschlecht):
    """Familienstand von Menschen ohne Partner im Haushalt – EIGENE ANNAHME nach Alter:
    jung fast nur ledig, mittleres Alter ledig/geschieden, im Alter oft verwitwet
    (Frauen häufiger, weil sie im Mittel länger leben).  Wird in Schritt 4 gegen den
    Zensus-Rand „Familienstand“ geprüft."""
    if alter < 18:
        return 1
    if alter < 35:
        p = [0.90, 0.02, 0.00, 0.08]
    elif alter < 65:
        p = [0.45, 0.07, 0.06, 0.42]
    elif alter < 80:
        p = [0.12, 0.05, 0.50 if geschlecht == 2 else 0.35, 0.33 if geschlecht == 2 else 0.48]
    else:
        p = [0.08, 0.04, 0.80 if geschlecht == 2 else 0.65, 0.08 if geschlecht == 2 else 0.23]
    p = np.array(p) / np.sum(p)
    return int(rng.choice([1, 2, 3, 4], p=p))


def kinder_ziehen(rng, eltern_alter, n):
    """n ledige Kinder: jedes Kind mindestens 18 Jahre jünger als der jüngere Elternteil,
    höchstens 45 Jahre jünger; Kinder können erwachsen sein (Zensus zählt ledige Kinder
    jeden Alters).  Höchstalter 40 (eigene Annahme)."""
    hoechst = min(eltern_alter - 18, 40)
    tiefst = max(eltern_alter - 45, 0)
    if hoechst < 0:
        return []
    return sorted((rng.integers(tiefst, hoechst + 1, n)).tolist(), reverse=True)


def ersatz_gu(rng, start_id, n=900):
    """Personen in Gemeinschaftsunterkünften (Pflegeheime, Wohnheime, Klöster …):
    je ein 'Haushalt' der Größe 1.  Alter breit gestreut (0–100), damit IPU frei wählen kann."""
    h, p = [], []
    alter = np.concatenate([rng.integers(65, 101, n // 2), rng.integers(0, 65, n - n // 2)])
    for i, a in enumerate(alter):
        hid = start_id + i
        g = int(rng.choice([1, 2], p=[0.4, 0.6] if a >= 65 else [0.55, 0.45]))
        h.append(dict(hh_seed=hid, hh_groesse=1, hh_typ=0, senior=0, gu=1, lebensform=0, quelle="ersatz"))
        p.append(dict(hh_seed=hid, pnr=1, alter=int(a), geschlecht=g, rolle=1,
                      familienstand=familienstand_allein(rng, int(a), g)))
    return pd.DataFrame(h), pd.DataFrame(p)


def ersatz_seed(rng):
    """Erzeugt den Ersatz-Seed.  Anzahlen je Typ sind so gewählt, dass jede Kombination aus
    Haushaltsgröße, Typ, Seniorenstatus und Altersgruppe mehrfach vorkommt (IPU braucht
    für jede Zensus-Kategorie Seed-Haushalte, sonst kann es sie nicht treffen)."""
    personen = []
    hid = 0

    def neu(mitglieder):
        nonlocal hid
        hid += 1
        for i, (a, g, r, fs) in enumerate(mitglieder, start=1):
            personen.append(dict(hh_seed=hid, pnr=i, alter=int(a), geschlecht=int(g), rolle=r, familienstand=fs))

    # 1) Einpersonenhaushalte: Alter 18–100; im Alter mehr Frauen (eigene Annahme)
    for a in rng.integers(18, 101, 2200):
        g = int(rng.choice([1, 2], p=[0.32, 0.68] if a >= 70 else [0.52, 0.48]))
        neu([(a, g, 1, familienstand_allein(rng, a, g))])

    # 2) Paare ohne Kind: Bezugsperson 19–98, Partner ± ein paar Jahre; 85 % verheiratet,
    #    sonst nichtehelich; 1 % gleichgeschlechtlich; 8 % mit einer weiteren Person
    #    (z. B. Elternteil oder Geschwister – zählt laut Zensus trotzdem als „Paar ohne Kind“)
    for a in rng.integers(19, 99, 1800):
        b = int(np.clip(a + rng.normal(-2, 4), 18, 100))
        verh = rng.random() < (0.85 if a >= 35 else 0.45)
        g1 = int(rng.integers(1, 3))
        g2 = g1 if rng.random() < 0.01 else 3 - g1
        fs1 = 2 if verh else int(rng.choice([1, 4], p=[0.6, 0.4]))
        fs2 = 2 if verh else int(rng.choice([1, 4], p=[0.6, 0.4]))
        m = [(a, g1, 1, fs1), (b, g2, 2, fs2)]
        if rng.random() < 0.08:
            c = int(np.clip(a + rng.choice([-1, 1]) * rng.integers(20, 35), 18, 100))
            gc = int(rng.integers(1, 3))
            m.append((c, gc, 4, familienstand_allein(rng, c, gc)))
        neu(m)

    # 3) Paare mit Kind(ern): Eltern 20–75, 1–5 Kinder (Gewichte eigene Annahme),
    #    8 % mit Großelternteil -> erzeugt auch Haushalte mit 6+ Personen und
    #    "mit Senioren"-Haushalte
    for a in rng.integers(20, 76, 2400):
        b = int(np.clip(a + rng.normal(-2, 4), 18, 90))
        n_k = int(rng.choice([1, 2, 3, 4, 5], p=[0.42, 0.40, 0.12, 0.045, 0.015]))
        kinder = kinder_ziehen(rng, min(a, b), n_k)
        if not kinder:
            continue
        verh = rng.random() < 0.78
        g1 = int(rng.integers(1, 3))
        m = [(a, g1, 1, 2 if verh else 1), (b, 3 - g1, 2, 2 if verh else 1)]
        m += [(k, int(rng.integers(1, 3)), 3, 1) for k in kinder]
        if rng.random() < 0.08:
            c = int(np.clip(max(a, b) + rng.integers(20, 35), 40, 100))
            gc = int(rng.integers(1, 3))
            m.append((c, gc, 4, familienstand_allein(rng, c, gc)))
        neu(m)

    # 4) Alleinerziehende: Elternteil 18–80, 80 % Mütter (eigene Annahme), 1–4 Kinder
    for a in rng.integers(18, 81, 1300):
        n_k = int(rng.choice([1, 2, 3, 4], p=[0.58, 0.31, 0.08, 0.03]))
        kinder = kinder_ziehen(rng, a, n_k)
        if not kinder:
            continue
        g = 2 if rng.random() < 0.8 else 1
        fs = int(rng.choice([1, 2, 3, 4], p=[0.40, 0.07, 0.08, 0.45]))   # 2 = getrennt lebend
        m = [(a, g, 1, fs)] + [(k, int(rng.integers(1, 3)), 3, 1) for k in kinder]
        if rng.random() < 0.05:
            c = int(np.clip(a + rng.integers(20, 35), 40, 100))
            gc = int(rng.integers(1, 3))
            m.append((c, gc, 4, familienstand_allein(rng, c, gc)))
        neu(m)

    # 5) Mehrpersonenhaushalte ohne Kernfamilie: 2–4 Erwachsene; halb Wohngemeinschaften
    #    junger Menschen, halb z. B. Geschwister oder Eltern mit nicht ledigen Kindern
    for _ in range(900):
        n = int(rng.choice([2, 3, 4], p=[0.7, 0.2, 0.1]))
        if rng.random() < 0.5:
            alter = rng.integers(18, 35, n)
        else:
            alter = rng.integers(25, 100, n)
        m = []
        for i, a in enumerate(alter):
            g = int(rng.integers(1, 3))
            m.append((a, g, 1 if i == 0 else 4, familienstand_allein(rng, int(a), g)))
        neu(m)

    p = pd.DataFrame(personen)
    h = haushalte_ableiten(p)
    h["quelle"] = "ersatz"
    gu_h, gu_p = ersatz_gu(rng, start_id=int(h.hh_seed.max()) + 1)
    h = pd.concat([h, gu_h], ignore_index=True)
    h["gewicht"] = 1.0                       # kein Hochrechnungsfaktor: alle Haushalte gleich
    return h, pd.concat([p, gu_p], ignore_index=True)


def haushalte_ableiten(p):
    """Haushaltsmerkmale aus den Personen: Größe, Typ, Seniorenstatus, Lebensform.
    Typ nach den Rollen: Partner da? Kinder da? (wie die Zensus-Definition 'Familien')."""
    g = p.groupby("hh_seed")
    h = pd.DataFrame({
        "hh_groesse": g.size(),
        "partner": g.rolle.apply(lambda r: (r == 2).any()),
        "kind": g.rolle.apply(lambda r: (r == 3).any()),
        "n_senior": g.alter.apply(lambda a: (a >= SENIOR_AB).sum()),
        "verheiratet": g.apply(lambda d: bool((d.loc[d.rolle == 1, "familienstand"] == 2).any()
                                              and (d.loc[d.rolle == 2, "familienstand"] == 2).any()),
                               include_groups=False),
        "ref_geschlecht": g.apply(lambda d: int(d.loc[d.rolle == 1, "geschlecht"].iloc[0]), include_groups=False),
    }).reset_index()
    typ = np.select([h.hh_groesse == 1, h.partner & ~h.kind, h.partner & h.kind, ~h.partner & h.kind],
                    [1, 2, 3, 4], default=5)
    h["hh_typ"] = typ
    h["senior"] = np.select([h.n_senior == h.hh_groesse, h.n_senior > 0], [1, 2], default=3)
    h["gu"] = 0
    h["lebensform"] = np.select(
        [typ == 1, (typ >= 2) & (typ <= 3) & h.verheiratet, (typ >= 2) & (typ <= 3),
         (typ == 4) & (h.ref_geschlecht == 2), typ == 4], [1, 2, 3, 4, 5], default=6)
    return h[["hh_seed", "hh_groesse", "hh_typ", "senior", "gu", "lebensform"]]


def speichern(h, p, praefix):
    h.to_csv(DATEN / f"{praefix}_haushalte.csv", index=False)
    p.to_csv(DATEN / f"{praefix}_personen.csv", index=False)
    print(f"{praefix}: {len(h)} Haushalte ({int(h.gu.sum())} GU-Personen), {len(p)} Personen, "
          f"Quelle: {h.quelle.iloc[0]}")
    ph = h[h.gu == 0]
    print("  Haushaltstypen:", ph.hh_typ.value_counts().sort_index().to_dict())
    print("  Haushaltsgrößen:", ph.hh_groesse.clip(upper=6).value_counts().sort_index().to_dict())
    print("  Seniorenstatus:", ph.senior.value_counts().sort_index().to_dict())


def main():
    """Schreibt IMMER den Ersatz-Seed (daten/seed_ersatz_*.csv, für den Vergleich in Schritt 4)
    und, falls vorhanden, den Campus-File-Seed.  daten/seed_*.csv ist der Seed, den Schritt 3
    standardmäßig nimmt: Campus-File, wenn da, sonst Ersatz (oder Ersatz mit --ersatz)."""
    ersatz_h, ersatz_p = ersatz_seed(np.random.default_rng(SEED))
    speichern(ersatz_h, ersatz_p, "seed_ersatz")
    pfad = None if "--ersatz" in sys.argv else campusfile_finden()
    if pfad is not None:
        print(f"Campus-File gefunden: {pfad.name} – lese echten Seed (Weg A)")
        h, p = campusfile_lesen(pfad)
    else:
        if "--ersatz" not in sys.argv:
            print("Kein Campus-File in bevoelkerung/rohdaten/campusfile/ -> ERSATZ-SEED (eigene Annahmen).\n"
                  "  Für den echten Seed: Campus-File bei https://campus-file-fdz.nrw.de/ herunterladen "
                  "(Registrierung nötig) und dort ablegen.")
        h, p = ersatz_h, ersatz_p
    speichern(h, p, "seed")


if __name__ == "__main__":
    main()
