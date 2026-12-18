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
               mast = Funkzelle je Agent: hier die 1-km-Gitterzelle (0 … M−1) als einfache
                 Näherung, weil wir die echten Mast-Standorte nicht kennen (Annahme).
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

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
PROJEKT = ORDNER.parent
AGENTEN = ORDNER / "agenten"


def _datei(replikat, seed):
    vor = "" if seed == "standard" else "ersatz_"
    pfad = AGENTEN / f"{vor}bevoelkerung_r{int(replikat):02d}.csv.gz"
    if not pfad.exists():
        raise FileNotFoundError(f"{pfad} fehlt – erst bevoelkerung/03_ipu_synthese.py laufen lassen.")
    return pfad


def lade_bevoelkerung(replikat=1, seed="standard"):
    """Vollständige synthetische Personentabelle eines Replikats."""
    return pd.read_csv(_datei(replikat, seed))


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


def lade_fuer_abm(replikat=1, k=8, seed="standard"):
    """(agenten, raum) für abm.simuliere(..., raum=raum, agenten=agenten)."""
    pers = lade_bevoelkerung(replikat, seed)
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
    raum = {"nachbarn": nachbarn_berechnen(pers.x.to_numpy(), pers.y.to_numpy(), pers.haushalt_id.to_numpy(), k),
            "mast": pers.km_id.astype("category").cat.codes.to_numpy().astype(np.int64)}
    return agenten, raum
