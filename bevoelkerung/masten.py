"""
Mobilfunkmasten für das ABM und die Karte (Paket 2a, Plan 1.3) – EINE Quelle für beide
===================================================================================

Warum diese Datei?
------------------
In V1 hatte jede 1-km-Zensuszelle mit Einwohnern genau einen gedachten Mast (38 Masten,
„schematisch“), weil die echten Standorte unbekannt waren.  Seit dem 18.12.2026 kennen wir die
Standorte aus der EMF-Datenbank der Bundesnetzagentur (kontext/emf_standorte_st_augustin.md):
45 Funkstandorte im Stadtgebiet, davon 31 Mobilfunk belegt und 40 wahrscheinlich, gebündelt in
nur 22 der 1-km-Zellen.  ABM (über bevoelkerung.lade_fuer_abm) und Karte (st_augustin/, Thread F)
lesen die Masten künftig beide von hier, damit sie nie mit verschiedenen Masten rechnen
(Risiko L2 im Paketplan).

Drei Quellen (Schalter mast_quelle)
-----------------------------------
"schematisch"  V1-Standard, bitgleich: Mast = 1-km-Zelle des Agenten (km_id), 38 Masten,
               Position = Mittelpunkt der Zelle, Gewicht 1.
"emf_1km"      Hauptlauf V2, ÖFFENTLICH nachrechenbar: je 1-km-Zelle mit mindestens einem
               wahrscheinlichen Mobilfunkstandort ein Mast am Zellmittelpunkt (22 Masten).
               Gewicht = Zahl der Standorte in der Zelle (Summe 40).  Grundlage ist nur die
               eigene Zählung je Zelle (kontext/emf_standorte_st_augustin_je_1km.csv).
"emf_punkte"   NUR INTERN (Sensitivität): die einzelnen Standorte aus der Punktliste
               (kontext/emf_standorte_st_augustin.csv, CC BY-ND, wird nie veröffentlicht).
               nur_belegt=False: 40 wahrscheinliche Standorte; nur_belegt=True: 31 belegte.
               Gewicht 1 je Standort.

Zuordnung der Agenten (Voronoi)
-------------------------------
Bei den EMF-Quellen versorgt jeden Agenten der NÄCHSTGELEGENE Mast (Luftlinie in EPSG:3035,
Meter).  Das ist eine Voronoi-Zerlegung der Stadt: Jeder Mast bekommt das Gebiet, das ihm näher
liegt als jedem anderen.  Gerechnet wird mit dem Mittelpunkt der 100-m-Zensuszelle des Agenten
(gitter_id), nicht mit seiner Koordinate x/y.  Grund: In den V1-Agentendateien sind x/y nur mit
4 gültigen Stellen gespeichert (≈ 1-km-Raster, siehe README „Änderungen“); der Zellmittelpunkt
ist dagegen auf 50 m genau und in V1 und V2 gleich.  So bekommt dieselbe Person mit
merkmale="v1" und "v2" denselben Mast.
Vereinfachungen (Annahmen): keine Sektoren, keine Reichweite, keine Abschattung, keine Masten
außerhalb der Stadtgrenze (Agenten am Stadtrand könnten real von Bonn/Siegburg versorgt werden).
Die BNetzA nennt eine Positionsunschärfe von bis zu 80 m.

Was raum bekommt (zuordnen())
-----------------------------
  mast          int64 je Agent, 0 … M−1
  mast_anzahl   M (int), auch Masten ohne zugeordnete Agenten zählen
  mast_xy       float64 M × 2 (x, y in EPSG:3035)
  mast_gewicht  int64 je Mast, ≥ 1 (Standorte hinter dem Modellmast; C nutzt es für die
                Redundanz: ein Modellmast bleibt an, solange einer seiner Standorte läuft)
  mast_quelle   String, wie übergeben (das Lauf-Manifest liest es)

Aufruf als Skript:  .venv/bin/python bevoelkerung/masten.py
  schreibt daten/masten_1km.csv (öffentlich) und daten/masten_vergleich.csv (nur Kennzahlen),
  druckt die Mastzahlen 38 / 22 / 40 / 31.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
PROJEKT = ORDNER.parent
KONTEXT = PROJEKT / "kontext"
EMF_1KM = KONTEXT / "emf_standorte_st_augustin_je_1km.csv"      # öffentlich (eigene Zählung)
EMF_PUNKTE = KONTEXT / "emf_standorte_st_augustin.csv"          # intern (CC BY-ND)
QUELLEN = ("schematisch", "emf_1km", "emf_punkte")

QUELLENANGABE = ("Lage der Mobilfunkstandorte abgeleitet aus: Bundesnetzagentur, EMF-Datenbank "
                 "(EMF-Karte), https://www.bundesnetzagentur.de/DE/Vportal/TK/Funktechnik/EMF/start.html, "
                 "Abruf 18.12.2026; eigene Aggregation auf das 1-km-Gitter des Zensus 2022. "
                 "Positionsunschärfe bis 80 m laut Bundesnetzagentur. Keine Betreiberangaben.")


# --------------------------------------------------------------------------------------------
# Hilfen: Zensus-Gitter-Kennungen in Meter-Koordinaten
# --------------------------------------------------------------------------------------------
def _ecke(kennung):
    """Linke untere Ecke einer Zensus-Zelle in Metern (EPSG:3035).
    Versteht beide Schreibweisen:
      'CRS3035RES100mN3074700E4124900'  (Zensus 2022, N/E in Metern)
      '1kmN3074E4123'                   (Kurzform der EMF-Zählung, N/E in Kilometern)"""
    if kennung.startswith("CRS"):
        n, e = kennung.split("mN")[1].split("E")
        return int(e), int(n)
    n, e = kennung.split("kmN")[1].split("E")
    return int(e) * 1000, int(n) * 1000


def zellmitte(kennungen, groesse):
    """Mittelpunkte (n × 2, Meter) einer Liste von Zellkennungen der Kantenlänge `groesse` m."""
    ecken = np.array([_ecke(k) for k in kennungen], dtype=float)
    return ecken + groesse / 2


# --------------------------------------------------------------------------------------------
# Mastlisten
# --------------------------------------------------------------------------------------------
def emf_punkte_lesen(nur_belegt=False):
    """Interne Punktliste: wahrscheinliche (40) bzw. belegte (31) Mobilfunkstandorte, in EPSG:3035.

    Einteilung wie kontext/emf_standorte_st_augustin.md:
      belegt         Art beginnt mit „Mobilfunk“ (30 reine + 1 gemischter Standort)
      wahrscheinlich belegt + „ohne Antennenliste“ (9, Betreiberkategorie Mobilfunk)
      nie            „Sonstige Funkanlage“ (5; Richtfunk/BOS/Rundfunk, kein Mobilfunk belegt)
    Umrechnung WGS84 (Grad) → ETRS89-LAEA (EPSG:3035) mit pyproj; always_xy=True heißt:
    Eingabe (Länge, Breite), Ausgabe (Ost = x, Nord = y)."""
    if not EMF_PUNKTE.exists():
        raise FileNotFoundError(f"{EMF_PUNKTE} fehlt. Die Punktliste ist nur intern (nicht im Repo); "
                                "öffentlich nachrechenbar ist mast_quelle='emf_1km'.")
    from pyproj import Transformer
    d = pd.read_csv(EMF_PUNKTE)
    belegt = d.art.str.startswith("Mobilfunk")
    wahrscheinlich = belegt | d.art.str.startswith("ohne Antennenliste")
    d = d[belegt if nur_belegt else wahrscheinlich].reset_index(drop=True)
    tr = Transformer.from_crs("EPSG:4326", "EPSG:3035", always_xy=True)
    x, y = tr.transform(d.lon.to_numpy(), d.lat.to_numpy())
    return pd.DataFrame({"x": x, "y": y, "gewicht": 1, "zensus_1km": d.zensus_1km})


def emf_1km_lesen():
    """Öffentliche Variante: ein Mast je 1-km-Zelle mit Standort, am Zellmittelpunkt."""
    d = pd.read_csv(EMF_1KM)
    d = d[d.n_standorte_mobilfunk_wahrscheinlich >= 1].sort_values("zensus_1km").reset_index(drop=True)
    xy = zellmitte(d.zensus_1km, 1000)
    return pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1],
                         "gewicht": d.n_standorte_mobilfunk_wahrscheinlich.astype(np.int64),
                         "zensus_1km": d.zensus_1km, "n_standorte": d.n_standorte})


# --------------------------------------------------------------------------------------------
# Zuordnung der Agenten
# --------------------------------------------------------------------------------------------
def zuordnen(pers, mast_quelle="schematisch", nur_belegt=False):
    """raum-Einträge für die Masten (siehe Modulkopf).  pers braucht km_id und gitter_id."""
    if mast_quelle not in QUELLEN:
        raise ValueError(f"mast_quelle muss eine von {QUELLEN} sein, nicht {mast_quelle!r}")
    if mast_quelle == "schematisch":
        # GENAU wie V1 (bevoelkerung.py v1.0): Kategorie-Codes der km_id, sortiert nach Kennung
        km = pers.km_id.astype("category")
        mast = km.cat.codes.to_numpy().astype(np.int64)
        xy = zellmitte(list(km.cat.categories), 1000)
        gewicht = np.ones(len(xy), dtype=np.int64)
    else:
        m = emf_1km_lesen() if mast_quelle == "emf_1km" else emf_punkte_lesen(nur_belegt)
        xy = m[["x", "y"]].to_numpy(float)
        gewicht = m.gewicht.to_numpy().astype(np.int64)
        # Voronoi: nächster Mast zum Mittelpunkt der 100-m-Zelle.  Gerechnet je Zelle (≈ 1.250
        # Zellen statt 56.060 Personen), dann auf die Personen verteilt.
        from scipy.spatial import cKDTree
        zellen = pd.Index(pers.gitter_id.unique())
        _, naechster = cKDTree(xy).query(zellmitte(zellen, 100), k=1)
        mast = np.asarray(naechster, dtype=np.int64)[zellen.get_indexer(pers.gitter_id)]
    return {"mast": mast, "mast_anzahl": int(len(xy)), "mast_xy": np.ascontiguousarray(xy, dtype=np.float64),
            "mast_gewicht": gewicht, "mast_quelle": mast_quelle}


def kennzahlen(pers, eintrag):
    """Aggregierte Kennzahlen einer Zuordnung (darf veröffentlicht werden: keine Punkte)."""
    je_mast = np.bincount(eintrag["mast"], minlength=eintrag["mast_anzahl"])
    zelle = zellmitte(pers.gitter_id, 100)
    abstand = np.hypot(*(zelle - eintrag["mast_xy"][eintrag["mast"]]).T)
    return {"masten": eintrag["mast_anzahl"], "standorte_summe": int(eintrag["mast_gewicht"].sum()),
            "masten_ohne_agenten": int((je_mast == 0).sum()),
            "agenten_je_mast_min": int(je_mast.min()), "agenten_je_mast_median": float(np.median(je_mast)),
            "agenten_je_mast_max": int(je_mast.max()),
            "anteil_groesster_mast": round(je_mast.max() / je_mast.sum(), 4),
            "abstand_m_median": round(float(np.median(abstand)), 0),
            "abstand_m_p90": round(float(np.quantile(abstand, 0.9)), 0),
            "abstand_m_max": round(float(abstand.max()), 0)}


def main():
    sys.path.insert(0, str(ORDNER))
    from bevoelkerung import lade_bevoelkerung
    daten = ORDNER / "daten"
    # 1) Öffentliche Mastliste (nur Zellen und Zählungen, keine Punkte)
    m = emf_1km_lesen()
    oeff = m.assign(mast=range(len(m)))[["mast", "zensus_1km", "x", "y", "gewicht", "n_standorte"]]
    oeff = oeff.rename(columns={"gewicht": "standorte_mobilfunk_wahrscheinlich", "n_standorte": "standorte_alle"})
    oeff["quelle"] = QUELLENANGABE
    oeff.to_csv(daten / "masten_1km.csv", index=False)
    # 2) Kennzahlen je Quelle, gemittelt wird nicht: Replikat 1 (Zuordnung hängt nur an der Zelle)
    pers = lade_bevoelkerung(1)
    zeilen = []
    for quelle, belegt, name in [("schematisch", False, "schematisch (V1)"), ("emf_1km", False, "emf_1km (Hauptlauf)"),
                                 ("emf_punkte", False, "emf_punkte, wahrscheinlich (intern)"),
                                 ("emf_punkte", True, "emf_punkte, belegt (intern)")]:
        e = zuordnen(pers, quelle, nur_belegt=belegt)
        zeilen.append({"variante": name, **kennzahlen(pers, e)})
    tab = pd.DataFrame(zeilen)
    tab.to_csv(daten / "masten_vergleich.csv", index=False)
    print("Masten je Quelle (Replikat 1, 56.060 Agenten):")
    print(tab.to_string(index=False))
    print("Mastzahlen:", " / ".join(str(z) for z in tab.masten), "(Soll 38 / 22 / 40 / 31)")


if __name__ == "__main__":
    main()
