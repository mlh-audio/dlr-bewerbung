"""
BEVÖLKERUNG – SCHRITT 1: Zensus-2022-Gitterdaten für Sankt Augustin holen und zuschneiden
=========================================================================================

Worum es geht
-------------
Für eine synthetische Bevölkerung im Maßstab 1:1 brauchen wir für jede bewohnte 100-m-Zelle
von Sankt Augustin möglichst viele „Ränder“ (Randverteilungen, englisch *marginals*):
Wie viele Menschen leben dort, wie alt sind sie, wie groß und welcher Art sind die Haushalte,
wie wird geheizt, wie alt sind die Gebäude?  Der Zensus 2022 veröffentlicht genau solche
Zählungen im europaweit einheitlichen INSPIRE-Gitter (100 m, 1 km, 10 km).

Die Dateinamen stammen von der Destatis-Seite „Ergebnisse des Zensus 2022 in Gitterzellen“
(https://www.zensus2022.de/DE/Ergebnisse-des-Zensus/gitterzellen.html, abgerufen 17.12.2026),
dort abgelesen und nicht geraten.

Was das Skript tut
------------------
1. Lädt die ZIP-Dateien (einmalig, danach liegen sie in bevoelkerung/rohdaten/ als Cache).
   Die Bevölkerungszahl liest es aus st_augustin/rohdaten/, falls die Karte sie schon geholt hat.
2. Liest aus jeder ZIP-Datei die deutschlandweite 100-m-Tabelle zeilenweise und behält nur
   die bewohnten Zellen, die auch die Karte benutzt (st_augustin/daten/geodaten.json, Liste
   „zellen“; Regel dort: Zellmittelpunkt in der OSM-Gemeindegrenze). Wir übernehmen die
   Zellliste statt die Grenze neu zu testen, weil die gespeicherte Grenze vereinfacht ist
   (5 m Toleranz) und sonst eine Randzelle mit 32 Einwohnern zusätzlich hineinrutscht.
   So kommen wir auf genau dieselben 1.254 Zellen und 56.060 Einwohner wie Thread F.
3. Schreibt eine breite Tabelle (eine Zeile je 100-m-Zelle) nach daten/zensus_zellen.csv und
   die 1-km-Zeilen der berührten Kilometerzellen nach daten/zensus_1km.csv (nur zum Vergleich).

Geheimhaltung (wichtig für alles Weitere)
-----------------------------------------
Destatis schützt Einzelangaben mit der *Cell-Key-Methode* (CKM): Fallzahlen werden zufällig
leicht verändert, und kleine Werte erscheinen als „–“ („genau null oder auf null geändert“,
laut Datensatzbeschreibung). Folgen:
  * Teilwerte addieren sich nicht genau zur Summe (z. B. 5 Einpersonenhaushalte + 3 Ehepaare
    bei „5 Haushalten insgesamt“).
  * Bei dünn besiedelten Zellen fehlen viele Kategorien („–“).
Wir speichern „–“ als LEER (NaN) und entscheiden erst in Schritt 3, wie damit umgegangen
wird (dort: als 0 lesen und je Zone auf die Summe hochskalieren). Wie viel geheim gehalten
ist, protokolliert dieses Skript.

Lizenz der Zensus-Daten: Datenlizenz Deutschland – Namensnennung – Version 2.0
(dl-de/by-2-0, steht in jeder Datensatzbeschreibung). Quellenvermerk:
„© Statistische Ämter des Bundes und der Länder, Zensus 2022“.

Aufruf:  .venv/bin/python bevoelkerung/01_zensus_holen.py
Laufzeit: beim ersten Mal Download (~400 MB), danach ca. 3–4 min (die CSVs sind je 150–250 MB
          und werden komplett durchgelesen).
"""
import io
import json
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from shapely.geometry import Polygon
from shapely.ops import unary_union

ORDNER = Path(__file__).resolve().parent
PROJEKT = ORDNER.parent
ROH = ORDNER / "rohdaten"
DATEN = ORDNER / "daten"
ROH.mkdir(exist_ok=True)
DATEN.mkdir(exist_ok=True)

BASIS_URL = "https://www.destatis.de/static/DE/zensus/gitterdaten/"
KENNUNG = "agentic-model-lern-demo/0.1 (Python urllib)"

# ---------------------------------------------------------------------------
# Welche Tabellen wir holen.  Schlüssel = Kurzname in unserer Tabelle (Präfix der Spalten),
# Wert = (ZIP-Name auf der Destatis-Seite, Rolle im Projekt).
# Rolle "fit"      = geht als Rand in die Synthese (IPU) bzw. Verteilung auf Zellen
#       "merkmal"  = Wohn-/Gebäudemerkmal, das Haushalten zugewiesen wird
#       "pruefung" = zurückgehaltener Rand: geht NICHT in die Synthese, nur in die Validierung
# ---------------------------------------------------------------------------
TABELLEN = {
    "ew":        ("Zensus2022_Bevoelkerungszahl.zip", "fit"),
    "alter10":   ("Alter_in_10er-Jahresgruppen.zip", "fit"),
    "hhgr":      ("Zensus2022_Groesse_des_privaten_Haushalts_in_Gitterzellen.zip", "fit"),
    "hhtyp":     ("Typ_des_privaten_Haushalts_Familien.zip", "fit"),
    "senior":    ("Seniorenstatus_eines_privaten_Haushalts.zip", "fit"),
    "heizart":   ("Zensus2022_Heizungsart.zip", "merkmal"),
    "energie":   ("Zensus2022_Energietraeger.zip", "merkmal"),
    "baujahr":   ("Gebaeude_nach_Baujahr_in_Mikrozensus_Klassen.zip", "merkmal"),
    "wfl":       ("Durchschnittliche_Wohnflaeche_je_Bewohner_in_Gitterzellen.zip", "merkmal"),
    "eigentum":  ("Eigentuemerquote_in_Gitterzellen.zip", "merkmal"),
    "alter5":    ("Alter_in_5_Altersklassen.zip", "pruefung"),
    "dalter":    ("Durchschnittsalter_in_Gitterzellen.zip", "pruefung"),
    "ab65":      ("Anteil_ab_65-jaehrige_in_Gitterzellen.zip", "pruefung"),
    "unter18":   ("Anteil_unter_18-jaehrige_in_Gitterzellen.zip", "pruefung"),
    "famstand":  ("Familienstand_in_Gitterzellen.zip", "pruefung"),
    "dhhgr":     ("Durchschnittliche_Haushaltsgroesse_in_Gitterzellen.zip", "pruefung"),
    "lebensform": ("Typ_des_privaren_Haushalts_Lebensform.zip", "pruefung"),   # „privaren“ sic (Destatis)
}


def zip_holen(zipname):
    """Gibt den Pfad zur ZIP-Datei zurück; lädt sie, wenn sie noch nicht da ist.
    Die Bevölkerungszahl hat der Kartenthread schon geholt – die nehmen wir mit (nur lesen)."""
    ziel = ROH / zipname
    if ziel.exists():
        return ziel
    karte = PROJEKT / "st_augustin" / "rohdaten" / zipname
    if karte.exists():
        return karte
    print(f"  lade {zipname} …", flush=True)
    anfrage = urllib.request.Request(BASIS_URL + zipname, headers={"User-Agent": KENNUNG})
    with urllib.request.urlopen(anfrage, timeout=600) as antwort, open(ziel, "wb") as f:
        while block := antwort.read(1 << 20):
            f.write(block)
    return ziel


def grenze_laden():
    """Gemeindegrenze aus der Karte (EPSG:3035).  Gleiche Grenze = gleiche Zellen wie Thread F."""
    geo = json.loads((PROJEKT / "st_augustin" / "daten" / "geodaten.json").read_text())
    teile = [Polygon(ring) for ring in geo["grenze"]]
    return unary_union(teile), geo


def wert(text):
    """Zensus-Zahl lesen.  '–' (geheim/null) und leere Felder -> NaN; Dezimalkomma -> Punkt."""
    t = text.strip()
    if t == "" or not any(ch.isdigit() for ch in t):
        return np.nan
    return float(t.replace(",", "."))


def tabelle_zuschneiden(kurz, zipname, zellen, rahmen):
    """Liest die 100-m-Tabelle einer ZIP-Datei und behält die Zellen der Gemeinde
    (Menge zellen = {(x, y)} der Zellmittelpunkte aus geodaten.json).
    Gibt (DataFrame, Wertspalten, 1-km-Zeilen) zurück."""
    pfad = zip_holen(zipname)
    x0, y0, x1, y1 = rahmen
    with zipfile.ZipFile(pfad) as z:
        namen = z.namelist()
        n100 = [n for n in namen if n.endswith("100m-Gitter.csv")][0]
        n1km = [n for n in namen if n.endswith("1km-Gitter.csv")][0]
        zeilen, kopf = [], None
        with z.open(n100) as f:
            for zeile in io.TextIOWrapper(f, encoding="utf-8", errors="replace"):
                teile = zeile.rstrip("\r\n").split(";")
                if kopf is None:
                    kopf = teile
                    continue
                x, y = int(teile[1]), int(teile[2])              # Zellmittelpunkt EPSG:3035
                if not (x0 <= x <= x1 and y0 <= y <= y1):       # grober Rahmen zuerst (schnell)
                    continue
                if (x, y) in zellen:                            # dann genau: Zelle der Gemeinde
                    zeilen.append(teile)
        # 1-km-Zeilen: alle Kilometerzellen, die den Rahmen berühren (Vergleichswerte)
        km_zeilen, km_kopf = [], None
        with z.open(n1km) as f:
            for zeile in io.TextIOWrapper(f, encoding="utf-8", errors="replace"):
                teile = zeile.rstrip("\r\n").split(";")
                if km_kopf is None:
                    km_kopf = teile
                    continue
                x, y = int(teile[1]), int(teile[2])
                if x0 - 500 <= x <= x1 + 500 and y0 - 500 <= y <= y1 + 500:
                    km_zeilen.append(teile)
    # Spalten: GITTER_ID_100m;x;y;Werte… – Werte bekommen das Präfix "<kurz>_"
    wertspalten = [k for k in kopf[3:] if k != "werterlaeuternde_Zeichen"]
    df = pd.DataFrame({"gitter_id": [t[0] for t in zeilen],
                       "x": [int(t[1]) for t in zeilen], "y": [int(t[2]) for t in zeilen]})
    for j, k in enumerate(kopf[3:], start=3):
        if k == "werterlaeuternde_Zeichen":
            # z. B. "KLAMMERN" = Wert mit eingeschränkter Aussagekraft -> als Merkmal behalten
            df[f"{kurz}_hinweis"] = [t[j] if j < len(t) else "" for t in zeilen]
            continue
        df[f"{kurz}_{k}"] = [wert(t[j]) if j < len(t) else np.nan for t in zeilen]
    km = pd.DataFrame(km_zeilen, columns=km_kopf)
    km.insert(0, "tabelle", kurz)
    return df, wertspalten, km


def main():
    t0 = time.time()
    grenze, geo = grenze_laden()
    rahmen = grenze.buffer(200).bounds
    zellen = {(x, y) for x, y, _ in geo["zellen"]}
    print(f"Gemeindegrenze aus st_augustin/daten/geodaten.json: {grenze.area / 1e6:.2f} km²")

    gesamt, km_alle, protokoll = None, [], []
    for kurz, (zipname, rolle) in TABELLEN.items():
        df, wertspalten, km = tabelle_zuschneiden(kurz, zipname, zellen, rahmen)
        km_alle.append(km)
        # Geheimhaltung protokollieren: Anteil "–" in den Teilkategorien
        teil = [c for c in df.columns if c.startswith(kurz + "_") and not c.endswith("_hinweis")]
        werte = df[teil].to_numpy(float)
        protokoll.append({"tabelle": kurz, "zip": zipname, "rolle": rolle, "zellen": len(df),
                          "anteil_geheim": round(float(np.isnan(werte).mean()), 3)})
        print(f"  {kurz:10s} {len(df):5d} Zellen, '–' in {np.isnan(werte).mean():5.1%} der Felder  ({zipname})",
              flush=True)
        gesamt = df if gesamt is None else gesamt.merge(df, on=["gitter_id", "x", "y"], how="outer")

    # Nur Zellen mit Einwohnern behalten (Zellen ohne Einwohner haben z. B. nur Gebäude)
    gesamt = gesamt[gesamt["ew_Einwohner"].fillna(0) > 0].copy()
    # 1-km-Zelle (Zone) aus dem 100-m-Mittelpunkt: untere linke Ecke auf 1000 m abrunden
    ecke_x = (gesamt["x"] // 1000) * 1000
    ecke_y = (gesamt["y"] // 1000) * 1000
    gesamt.insert(3, "km_id", "CRS3035RES1000mN" + ecke_y.astype(str) + "E" + ecke_x.astype(str))
    gesamt = gesamt.sort_values(["y", "x"]).reset_index(drop=True)

    # Abgleich mit der Karte (Thread F): gleiche Zellen, gleiche Summe?
    karte = {(x, y): ew for x, y, ew in geo["zellen"]}
    eigen = dict(zip(zip(gesamt.x, gesamt.y), gesamt["ew_Einwohner"]))
    gleich = karte == eigen
    print(f"\nBewohnte 100-m-Zellen: {len(gesamt)}, Einwohner: {int(gesamt['ew_Einwohner'].sum()):,}"
          .replace(",", "."), f"| identisch mit Karte (geodaten.json): {gleich}")
    if not gleich:
        raise RuntimeError("Zellen weichen von st_augustin/daten/geodaten.json ab – Grenze prüfen.")

    gesamt.to_csv(DATEN / "zensus_zellen.csv", index=False)
    pd.concat(km_alle).to_csv(DATEN / "zensus_1km.csv", index=False)
    meta = {
        "quelle": "Statistische Ämter des Bundes und der Länder, Zensus 2022 (Stichtag 15.05.2022), "
                  "Ergebnisse in Gitterzellen, https://www.zensus2022.de/DE/Ergebnisse-des-Zensus/gitterzellen.html",
        "lizenz": "Datenlizenz Deutschland – Namensnennung – Version 2.0 (dl-de/by-2-0), "
                  "http://www.govdata.de/dl-de/by-2-0",
        "abgerufen": time.strftime("%Y-%m-%d"),
        "zuschnitt": "bewohnte Zellen laut st_augustin/daten/geodaten.json (Zellmittelpunkt in der OSM-Grenze)",
        "geheimhaltung": "Cell-Key-Methode; '–' = genau null oder auf null geändert -> hier leer (NaN)",
        "tabellen": protokoll,
        "zellen": int(len(gesamt)),
        "einwohner": int(gesamt["ew_Einwohner"].sum()),
    }
    (DATEN / "zensus_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print(f"Gespeichert: daten/zensus_zellen.csv, daten/zensus_1km.csv, daten/zensus_meta.json "
          f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
