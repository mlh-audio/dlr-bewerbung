"""
Schnittstelle: synthetische Bevölkerung von Sankt Augustin für das ABM (abm.py) und die Karte
============================================================================================

ALLE PERSONEN SIND SIMULIERT (Spalte „simuliert“ = 1).  Erzeugt von 03_ipu_synthese.py.

Funktionen
----------
lade_bevoelkerung(replikat=1, seed="standard")
    Die vollständige Personentabelle eines Replikats (56.060 Zeilen, ~80 Spalten):
    Haushalt, 100-m-Zelle, Koordinate (EPSG:3035, Meter), Alter, Geschlecht, Rolle,
    Familienstand, Haushaltstyp, Wohnmerkmale und alle Verhaltensmerkmale.
    seed="ersatz" lädt die Replikate aus dem Ersatz-Seed (nur zum Vergleich).

lade_fuer_abm(replikat=1, k=8, seed="standard") -> (agenten, raum)
    Genau das, was abm.simuliere(..., raum=raum, agenten=agenten) erwartet
    (Schnittstelle aus ergebnisse/AENDERUNGEN_C.md, Abschnitt 10):
      agenten  pandas-Tabelle, eine Zeile je Agent, ALLE Spalten von daten/personen_skalen.csv.
               Basis ist der Hot-Deck-Spender (spender_person = Zeile der simulierten Befragten);
               alle Spalten, die die synthetische Bevölkerung selbst hat (alter, alter_10,
               kinder, auto, Medikamente, Heizung, Vorrat, Kanäle …), überschreiben den Spender.
               Dazu Kennungen, die das ABM bisher nicht liest: person_id, haushalt_id
               (int, gleiche Zahl = gleicher Haushalt; GU-Bewohner je eigener „Haushalt“),
               haushaltsvertretung (0/1, genau eine 1 je haushalt_id = Person mit rolle 1, d. h.
               Bezugsperson der Hauptlebensform laut Campus-File; ihre Einstellungen übernehmen
               die Kinder des Haushalts), x, y, gitter_id, km_id, geschlecht, rolle, hh_typ, gu.
      raum     {"nachbarn": int-Array n × k, "mast": int-Array n}
               nachbarn = die k räumlich nächsten Personen AUSSERHALB des eigenen Haushalts
                 (Haushaltsmitglieder haben dieselbe Koordinate und würden sonst die Liste
                 füllen; im ABM ist „Nachbarn sehen Schlangen/Aufbruch“ gemeint).
               mast = Funkzelle je Agent (0 … M−1).  Standard (V1): die 1-km-Gitterzelle (38).
                 Seit Paket 2a wahlweise Masten aus der EMF-Datenbank (mast_quelle, masten.py);
                 raum hat dann auch mast_anzahl, mast_xy, mast_gewicht, mast_quelle.
    Schalter merkmale / koordinaten / mast_quelle / cache: siehe lade_fuer_abm und README
    („Version 2“).  Standardwerte = v1.0, bitgleich (v1_referenz.py).

gruppen(personen), lade_gruppen(replikat)
    Gruppen G1–G4 und Mitte je Person (0/1), braucht merkmale="v2".
    Beispiel:
        import abm, json
        from bevoelkerung.bevoelkerung import lade_fuer_abm
        agenten, raum = lade_fuer_abm(1)
        param = json.load(open("daten/parameter.json"))
        df = abm.simuliere(param, None, szenario={"einwohner_faktor": len(agenten) / 2500},
                           seed=1, raum=raum, agenten=agenten)
    einwohner_faktor = 56.060 / 2.500 = 22,42 skaliert Kapazitäten, Lager usw. auf die Stadt.

Hinweis: Auch Kinder sind Agenten (sie zählen zur Bevölkerung).  Ihre Einstellungen kommen
vom Spender ihrer Haushaltsvertretung (merkmale.py) – eine Vereinfachung, siehe README.
"""
from pathlib import Path

import sys

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
PROJEKT = ORDNER.parent
AGENTEN = ORDNER / "agenten"
if str(ORDNER) not in sys.path:          # masten.py liegt daneben
    sys.path.insert(0, str(ORDNER))


# Version der Nachbarn-Berechnung: hochzählen, wenn sich nachbarn_berechnen() ändert,
# damit alte Cache-Dateien nicht mehr passen.
NACHBARN_VERSION = 1
CACHE = ORDNER / "daten" / "cache"
SCHALTER = {"merkmale": ("v1", "v2"), "koordinaten": ("v1", "zelle"),
            "mast_quelle": ("schematisch", "emf_1km", "emf_punkte")}


def _pruefe_schalter(**werte):
    for name, wert in werte.items():
        if wert not in SCHALTER[name]:
            raise ValueError(f"{name} muss eine von {SCHALTER[name]} sein, nicht {wert!r}")


def _datei(replikat, seed, merkmale="v1"):
    vor = "" if seed == "standard" else "ersatz_"
    unter = AGENTEN if merkmale == "v1" else AGENTEN / "v2"
    pfad = unter / f"{vor}bevoelkerung_r{int(replikat):02d}.csv.gz"
    if not pfad.exists():
        wer = "bevoelkerung/03_ipu_synthese.py" if merkmale == "v1" else "bevoelkerung/06_merkmale_v2.py"
        raise FileNotFoundError(f"{pfad} fehlt – erst {wer} laufen lassen.")
    return pfad


def lade_bevoelkerung(replikat=1, seed="standard", merkmale="v1"):
    """Vollständige synthetische Personentabelle eines Replikats.

    merkmale="v1"  Stand v1.0 (agenten/bevoelkerung_rNN.csv.gz), unverändert.
    merkmale="v2"  dieselben Personen, Haushalte und Zellen in derselben Zeilenfolge, dazu
                   pflegebedarf, pflegeart, reparierte pflege und die davon abhängigen Merkmale
                   (agenten/v2/, erzeugt von 06_merkmale_v2.py).  Zeile i ist in beiden Fassungen
                   dieselbe Person – darum sind V1/V2-Vergleiche gepaart."""
    _pruefe_schalter(merkmale=merkmale)
    return pd.read_csv(_datei(replikat, seed, merkmale))


def koordinaten_zelle(pers, replikat=1, seed="standard"):
    """Korrigierte Koordinaten (Schalter koordinaten="zelle").

    Bekannter Fehler V1: Die Agentendateien speichern x/y mit 4 gültigen Stellen
    (float_format "%.4g" in 03_ipu_synthese.py), z. B. 4124937 → 4125000.  Es bleiben nur 63
    verschiedene Punkte auf einem 1-km-Raster übrig.  Die richtige 100-m-Zelle steht aber
    unverändert in gitter_id.  Hier wird die Koordinate neu gebildet wie in 03 gedacht:
    Mittelpunkt der 100-m-Zelle + gleichverteilter Versatz ±45 m in x und y, EIN Versatz je
    Haushalt (alle Mitglieder wohnen an derselben Stelle).  Der Versatz hängt nur an Replikat,
    Seed-Quelle und haushalt_id (fester Zufallsstrom), ist also reproduzierbar und für
    merkmale="v1" und "v2" gleich."""
    from masten import zellmitte
    mitte = zellmitte(pers.gitter_id, 100)
    hh = np.sort(pers.haushalt_id.unique())
    rng = np.random.default_rng([20261218, int(replikat), 0 if seed == "standard" else 1])
    versatz = rng.uniform(-45, 45, size=(len(hh), 2))
    zeile = np.searchsorted(hh, pers.haushalt_id.to_numpy())
    xy = mitte + versatz[zeile]
    return xy[:, 0], xy[:, 1]


def nachbarn_berechnen(x, y, haushalt, k=8):
    """k nächste Personen je Person, ohne Mitglieder des eigenen Haushalts.

    Vorgehen: KD-Baum (scipy.spatial.cKDTree) über alle Koordinaten; je Person werden
    k + (größter Haushalt) Kandidaten gesucht, die eigenen Haushaltsmitglieder (inkl. der
    Person selbst) gestrichen und die ersten k behalten.  Bei gleichem Abstand entscheidet
    die Reihenfolge des KD-Baums (deterministisch)."""
    from scipy.spatial import cKDTree
    pkt = np.column_stack([x, y])
    haushalt = np.asarray(haushalt)
    m = int(pd.Series(haushalt).value_counts().max())
    baum = cKDTree(pkt)
    _, kand = baum.query(pkt, k=k + m)
    fremd = haushalt[kand] != haushalt[:, None]                  # True = anderer Haushalt
    # die ersten k „fremden“ Kandidaten je Zeile: stabile Sortierung nach (nicht fremd)
    reihenfolge = np.argsort(~fremd, axis=1, kind="stable")[:, :k]
    nb = np.take_along_axis(kand, reihenfolge, axis=1)
    assert np.take_along_axis(fremd, reihenfolge, axis=1).all(), "zu wenige Nachbarn gefunden"
    return nb.astype(np.int64)


def nachbarn_mit_cache(x, y, haushalt, k=8, cache=True):
    """nachbarn_berechnen() mit Zwischenspeicher auf der Platte (Paket 2a, Wunsch von C).

    Der Schlüssel ist ein SHA-256 über die Eingaben (x, y, haushalt als rohe Bytes, k) und
    NACHBARN_VERSION.  Gleiche Eingaben → gleiche Datei → exakt dasselbe Array (np.save/np.load
    speichern die Bytes unverändert; pruefen.py vergleicht Cache und Neuberechnung).
    Ändert sich auch nur eine Koordinate, entsteht ein neuer Schlüssel; veraltete Dateien
    werden nie gelesen.  Ablage: daten/cache/ (nicht in git, kann jederzeit weg)."""
    import hashlib
    x = np.ascontiguousarray(x, dtype=np.float64)
    y = np.ascontiguousarray(y, dtype=np.float64)
    haushalt = np.ascontiguousarray(haushalt, dtype=np.int64)
    if not cache:
        return nachbarn_berechnen(x, y, haushalt, k)
    h = hashlib.sha256()
    for teil in (x, y, haushalt):
        h.update(teil.tobytes())
    h.update(f"k={k};version={NACHBARN_VERSION}".encode())
    pfad = CACHE / f"nachbarn_{h.hexdigest()[:24]}.npy"
    if pfad.exists():
        return np.load(pfad)
    nb = nachbarn_berechnen(x, y, haushalt, k)
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = pfad.with_suffix(".tmp.npy")
    np.save(tmp, nb)
    tmp.replace(pfad)                     # erst fertig schreiben, dann umbenennen (parallele Läufe)
    return nb


def gruppen(personen):
    """Gruppenzugehörigkeit je Person (0/1-Spalten), vorab aus der Literatur festgelegt
    (report/paket_v2.md, Abschnitt Gruppen; Entscheidung Marvin 17./18.12.2026).

      g1          allein lebend ab 75 in einem PRIVATHAUSHALT (hh_groesse 1, alter ≥ 75, gu 0)
                  – Hauptgruppe; Replikat 1: 2.825 Personen
      g1_inkl_gu  alte Definition mit Bewohnern von Gemeinschaftsunterkünften (Heimen); nur
                  Sensitivität (Replikat 1: 3.349)
      g2          Pflegebedarf (pflegebedarf == 1; braucht merkmale="v2")
      g3          Haushalt ohne Auto (auto == 0)
      g4          Haushalt mit Kind unter 6 (irgendein Haushaltsmitglied jünger als 6)
      mitte       in keiner von g1–g4 (Vergleichsgruppe)
      mitte_inkl_gu  wie mitte, aber mit g1_inkl_gu statt g1 (zur Sensitivität)
    Gruppen überlappen (eine Person kann in g1 und g2 sein).  Kinder zählen mit."""
    p = personen
    if "pflegebedarf" not in p.columns:
        raise KeyError("gruppen() braucht pflegebedarf – mit merkmale='v2' laden "
                       "(oder lade_gruppen(replikat) für V1-Läufe nutzen; Zeilen sind gepaart).")
    allein75 = (p.hh_groesse == 1) & (p.alter >= 75)
    kind6 = p.alter.lt(6).groupby(p.haushalt_id).transform("any")
    g = pd.DataFrame({"g1": (allein75 & (p.gu == 0)), "g1_inkl_gu": allein75,
                      "g2": p.pflegebedarf == 1, "g3": p.auto == 0, "g4": kind6}, index=p.index)
    g["mitte"] = ~(g.g1 | g.g2 | g.g3 | g.g4)
    g["mitte_inkl_gu"] = ~(g.g1_inkl_gu | g.g2 | g.g3 | g.g4)
    return g.astype(np.int8)


def lade_gruppen(replikat=1, seed="standard"):
    """Gruppen je Agent für ein Replikat, aus der V2-Datei.  Weil Zeile i in V1 und V2 dieselbe
    Person ist, passen diese Spalten auch zu einem V1-Lauf (V1-Kernzahlen je Gruppe)."""
    return gruppen(lade_bevoelkerung(replikat, seed, merkmale="v2"))


def lade_fuer_abm(replikat=1, k=8, seed="standard", merkmale="v1", koordinaten="v1",
                  mast_quelle="schematisch", mast_nur_belegt=False, cache=True, netz=False, typen=False,
                  n_isoliert=1.0, n_alter="flach"):
    """(agenten, raum) für abm.simuliere(..., raum=raum, agenten=agenten).

    Schalter (Standard = Stand v1.0, bitgleich; geprüft mit v1_referenz.py):
      merkmale     "v1" | "v2"   Merkmalsstand (v2: pflegebedarf, pflegeart, pflege-Fix, abhängige
                                 Merkmale; zusätzliche Spalten pflegebedarf, pflegeart und g1 … mitte)
      koordinaten  "v1" | "zelle"  "zelle" korrigiert den %.4g-Fehler (siehe koordinaten_zelle);
                                 ändert x, y und damit raum["nachbarn"]
      mast_quelle  "schematisch" | "emf_1km" | "emf_punkte"  (masten.py); mast_nur_belegt nur für
                                 emf_punkte (31 statt 40 Standorte)
      cache        Nachbarn aus daten/cache/ lesen bzw. dort ablegen (Ergebnis identisch)
      netz         False | True  (Paket 2b) True: raum["netz"] = soziales Mehrschichtennetz auf
                                 Haushaltsebene aus agenten/netz/ (netzwerk.py; Schichten N, N_haus,
                                 F, B, abstand_F/B, P, D, verwandte_ausserhalb, isoliert, dienste, hh).
                                 Das Netz ist für ein Replikat immer dasselbe, egal welche anderen
                                 Schalter gesetzt sind (gebaut aus V2-Datei + Zell-Koordinaten).
      typen        False | True  (Paket 2b) True: Spalte typ (LCA-Typ 0 … K−1, typen_lca.py)
      n_isoliert   1.0 (nur mit netz=True)  Faktor auf die N-/N_haus-Gewichte aller Kanten isolierter
                                 Haushalte (0 = auch keine Nachbarn; Vorschlag in netz_annahmen.json,
                                 netzwerk.isolation_auf_n).  1.0 = Netz wie gebaut.
      n_alter      "flach" | "abgestuft" (nur mit netz=True)  Nachbarschaftsgrad nach Alter ausdünnen
                                 (netzwerk.n_nach_alter; nur Sensitivität, Werte zu prüfen)
    Für V2-Hauptläufe: merkmale="v2", koordinaten="zelle", mast_quelle="emf_1km".
    raum enthält immer: nachbarn, mast, mast_anzahl, mast_xy, mast_gewicht, mast_quelle."""
    import masten
    _pruefe_schalter(merkmale=merkmale, koordinaten=koordinaten, mast_quelle=mast_quelle)
    pers = lade_bevoelkerung(replikat, seed, merkmale)
    if koordinaten == "zelle":
        x, y = koordinaten_zelle(pers, replikat, seed)
        pers["x"], pers["y"] = x, y
    spender = pd.read_csv(PROJEKT / "daten" / "personen_skalen.csv").set_index("person")
    # 1) Basis: alle Spalten der simulierten Befragten über den Hot-Deck-Spender
    agenten = spender.loc[pers.spender_person.to_numpy()].reset_index()
    # 2) Eigene Werte der synthetischen Bevölkerung haben Vorrang
    eigene = [c for c in agenten.columns if c in pers.columns and c != "person"]
    for c in eigene:
        agenten[c] = pers[c].to_numpy()
    agenten["person"] = pers.person_id.to_numpy()              # Personen-ID der Synthese
    for c in ["person_id", "haushalt_id", "haushaltsvertretung", "x", "y", "gitter_id", "km_id",
              "geschlecht", "rolle", "hh_typ", "gu", "simuliert"]:
        agenten[c] = pers[c].to_numpy()
    # haushaltsvertretung (0/1): genau eine Person je Haushalt = rolle 1 (Bezugsperson der
    # Hauptlebensform, siehe 02); ihre Spender-Einstellungen übernehmen die Kinder (merkmale.py)
    agenten["haushaltsvertretung"] = agenten["haushaltsvertretung"].astype(int)
    if merkmale == "v2":
        # neue Merkmale (gibt es bei den Befragten nicht) und die Gruppen als Spalten
        agenten["pflegebedarf"] = pers.pflegebedarf.to_numpy()
        agenten["pflegeart"] = pers.pflegeart.to_numpy()
        for c, w in gruppen(pers).items():
            agenten[c] = w.to_numpy()
    raum = {"nachbarn": nachbarn_mit_cache(pers.x.to_numpy(), pers.y.to_numpy(),
                                           pers.haushalt_id.to_numpy(), k, cache=cache)}
    # Masten: "schematisch" gibt exakt den V1-Wert raum["mast"] (km_id-Codes) zurück
    raum.update(masten.zuordnen(pers, mast_quelle, nur_belegt=mast_nur_belegt))
    if netz:
        import netzwerk
        n = netzwerk.lade(replikat, seed)
        # Sicherheitsprüfung: Haushaltsindex des Netzes passt zu genau diesen Personen
        ids = np.sort(pers.haushalt_id.unique())
        if not (len(ids) == len(n["haushalt_id"]) and (ids == n["haushalt_id"]).all()
                and (np.searchsorted(ids, pers.haushalt_id.to_numpy()) == n["hh"]).all()):
            raise ValueError("Netzdatei passt nicht zur Bevölkerung – netzwerk.py neu laufen lassen")
        if n_alter != "flach":
            v = pers[pers.haushaltsvertretung == 1].set_index("haushalt_id").alter.reindex(ids).to_numpy()
            n = netzwerk.n_nach_alter(n, v, replikat, seed, n_alter)
        raum["netz"] = netzwerk.isolation_auf_n(n, n_isoliert)
    if typen:
        import typen_lca
        agenten["typ"] = typen_lca.lade_typen(replikat, seed)
    return agenten, raum
