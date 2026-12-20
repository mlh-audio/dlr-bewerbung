"""
ST. AUGUSTIN – SCHRITT 1: Echte Geodaten holen und aufbereiten
===============================================================

Dieses Skript holt die ECHTEN räumlichen Grundlagen für das räumlich verankerte Modell:

  1. Gemeindegrenze von Sankt Augustin            -> OpenStreetMap (Overpass API)
  2. KRITIS-Versorgungspunkte                      -> OpenStreetMap
       Supermärkte, Tankstellen, Apotheken, Arztpraxen, Krankenhäuser
  3. Straßen, Flüsse, Bahnlinien (nur für die Karte) -> OpenStreetMap
  4. Wo wohnen wie viele Menschen?                 -> Zensus 2022, 100-m-Gitter (Destatis)

Echt sind hier nur die ORTE (Lage der Einrichtungen, Straßen, Bevölkerungsverteilung).
Das VERHALTEN der Agenten bleibt simuliert (aus den synthetischen Befragungsdaten).

Alle Downloads werden in st_augustin/rohdaten/ zwischengespeichert. Wer das Skript
ein zweites Mal startet, braucht kein Internet mehr. Ergebnis: st_augustin/daten/geodaten.json

Koordinaten: Der Zensus nutzt das Bezugssystem ETRS89-LAEA (EPSG:3035, Meter).
OSM liefert Längen-/Breitengrade (WGS84, EPSG:4326). Wir rechnen alles in EPSG:3035 um,
weil man dort Abstände direkt in Metern messen kann (wichtig für Wege und Nachbarschaft).

Lizenzen:
  - OSM-Daten: © OpenStreetMap-Mitwirkende, Open Database License (ODbL 1.0)
  - Zensus 2022: © Statistisches Bundesamt (Destatis); Nutzungsbedingungen/Lizenz
    für die Gitterdaten vor Veröffentlichung prüfen (Destatis nennt für seine Geodaten
    die Datenlizenz Deutschland – Namensnennung 2.0).

Aufruf:  .venv/bin/python st_augustin/01_daten_holen.py
"""
import io
import json
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely.geometry import Point, Polygon, MultiPolygon, LineString
from shapely.ops import linemerge, polygonize, unary_union

ORDNER = Path(__file__).parent
ROH = ORDNER / "rohdaten"
AUS = ORDNER / "daten"
ROH.mkdir(exist_ok=True)
AUS.mkdir(exist_ok=True)

OVERPASS = "https://overpass-api.de/api/interpreter"
ZENSUS_URL = "https://www.destatis.de/static/DE/zensus/gitterdaten/Zensus2022_Bevoelkerungszahl.zip"
KENNUNG = "agentic-model-lern-demo/0.1 (Python urllib)"   # höfliche Kennung für die Overpass-API

# Von WGS84 (Grad) nach ETRS89-LAEA (Meter). always_xy=True: Reihenfolge immer (Länge, Breite).
NACH_LAEA = Transformer.from_crs(4326, 3035, always_xy=True)


# ---------------------------------------------------------------------------
# Hilfsfunktionen für Downloads
# ---------------------------------------------------------------------------
def overpass(name, abfrage):
    """Schickt eine Abfrage an die Overpass-API und speichert die Antwort.

    Der öffentliche Server ist oft ausgelastet (Fehler 429/502/504). Deshalb:
    'exponentielles Backoff' – nach jedem Fehlversuch doppelt so lange warten.
    Liegt die Antwort schon in rohdaten/, wird gar nicht erst gefragt (Cache).
    """
    datei = ROH / f"osm_{name}.json"
    if datei.exists():
        return json.loads(datei.read_text())
    warte = 10
    for versuch in range(1, 8):
        try:
            daten = urllib.parse.urlencode({"data": abfrage}).encode()
            anfrage = urllib.request.Request(OVERPASS, data=daten, headers={"User-Agent": KENNUNG})
            with urllib.request.urlopen(anfrage, timeout=180) as antwort:
                text = antwort.read().decode()
            ergebnis = json.loads(text)                     # scheitert, wenn eine Fehlerseite kam
            datei.write_text(text)
            print(f"  OSM '{name}': {len(ergebnis['elements'])} Objekte geladen")
            return ergebnis
        except Exception as fehler:                         # noqa: BLE001 – wir wollen jeden Fehler abfangen
            print(f"  OSM '{name}': Versuch {versuch} fehlgeschlagen ({type(fehler).__name__}), "
                  f"warte {warte} s …")
            time.sleep(warte)
            warte *= 2
    raise RuntimeError(f"Overpass-Abfrage '{name}' ging dauerhaft schief. Später erneut versuchen.")


# ---------------------------------------------------------------------------
# 1) Gemeindegrenze
# ---------------------------------------------------------------------------
def gemeindegrenze():
    """Die Grenze ist in OSM eine 'Relation' aus vielen Linienstücken (Wegen).
    polygonize() setzt die Stücke zu geschlossenen Flächen zusammen."""
    roh = overpass("grenze", """
        [out:json][timeout:90];
        rel["boundary"="administrative"]["admin_level"="8"]["name"="Sankt Augustin"];
        out geom;""")
    rel = roh["elements"][0]
    linien = [LineString([NACH_LAEA.transform(p["lon"], p["lat"]) for p in m["geometry"]])
              for m in rel["members"] if m["type"] == "way" and m.get("role", "outer") == "outer"]
    flaechen = list(polygonize(linemerge(unary_union(linien))))
    grenze = unary_union(flaechen)
    print(f"  Gemeindefläche laut OSM-Grenze: {grenze.area / 1e6:.1f} km²")
    return grenze


# ---------------------------------------------------------------------------
# 2) KRITIS-Versorgungspunkte
# ---------------------------------------------------------------------------
# Zuordnung OSM-Merkmal -> Service im Modell (Namen wie in abm.py / parameter.json)
SERVICE_REGELN = [
    ("shop", "supermarket", "einkaufen", "Supermarkt"),
    ("amenity", "fuel", "tanken", "Tankstelle"),
    ("amenity", "pharmacy", "apotheke_arzt", "Apotheke"),
    ("amenity", "doctors", "apotheke_arzt", "Arztpraxis"),
    ("amenity", "hospital", "apotheke_arzt", "Krankenhaus"),
]


def versorgungspunkte(grenze):
    """Holt alle Einrichtungen in der Gemeinde. Bei Flächen (Gebäuden) nimmt
    'out center' den Mittelpunkt. Doppelte Einträge (z. B. Apotheke als Punkt UND
    als Gebäude) werden entfernt, wenn sie gleich heißen und < 50 m auseinanderliegen."""
    filter_ = "".join(f'nwr["{k}"="{v}"](area.a);' for k, v, _, _ in SERVICE_REGELN)
    roh = overpass("versorgung", f"""
        [out:json][timeout:120];
        area["boundary"="administrative"]["admin_level"="8"]["name"="Sankt Augustin"]->.a;
        ({filter_});
        out center tags;""")
    punkte = []
    for e in roh["elements"]:
        lon, lat = (e["lon"], e["lat"]) if e["type"] == "node" else (e["center"]["lon"], e["center"]["lat"])
        x, y = NACH_LAEA.transform(lon, lat)
        if not grenze.buffer(50).contains(Point(x, y)):
            continue
        t = e.get("tags", {})
        for k, v, service, art in SERVICE_REGELN:
            if t.get(k) == v:
                name = t.get("name") or t.get("brand") or art
                if any(p["name"] == name and np.hypot(p["x"] - x, p["y"] - y) < 50 for p in punkte):
                    break
                punkte.append({"osm": f"{e['type']}/{e['id']}", "service": service, "art": art,
                               "name": name, "x": round(x, 1), "y": round(y, 1),
                               "lon": round(lon, 6), "lat": round(lat, 6)})
                break
    from collections import Counter
    print("  Einrichtungen:", dict(Counter(p["art"] for p in punkte)))
    return punkte


# ---------------------------------------------------------------------------
# 2b) Anlaufstellen: die offiziellen KAT-Leuchttürme der Stadt Sankt Augustin
# ---------------------------------------------------------------------------
# Quelle der LISTE: Website der Stadt, Seite "Ausfall der Energieinfrastruktur"
# (geprüft am 17.12.2026, auf der Seite selbst ist kein Stand angegeben).
# Die Stadt schreibt dort u. a., dass bei einem Teilausfall nicht alle KAT-Leuchttürme
# besetzt sein müssen und bei Bedarf weitere mobile eingerichtet werden können.
# Die KOORDINATEN holen wir aus OSM (Feuerwachen, amenity=fire_station bzw. Adresse).
KAT_QUELLE = "https://www.sankt-augustin.de/bevoelkerungsschutz/ausfall-der-energieinfrastruktur/"
KAT_LEUCHTTUERME = [   # (Name laut Stadt, Straße, Hausnummer)
    ("Feuerwehrhaus Mülldorf", "Gartenstraße", "31"),
    ("Feuerwehrhaus Hangelar", "Graf-Zeppelin-Straße", "5"),
    ("Feuerwehrhaus Menden", "Siegstraße", "131"),
    ("Feuerwehrhaus Meindorf", "Liebfrauenstraße", "27a"),
    ("Feuerwehrhaus Niederpleis", "Schulstraße", "4"),
    ("Feuerwehrhaus Buisdorf", "Frankfurter Straße", "60"),
]


def anlaufstellen(grenze):
    """Sucht für jeden KAT-Leuchtturm den Ort in OSM: zuerst eine Feuerwache mit derselben
    Adresse, dann eine Feuerwache, deren Name den Ortsteil enthält, zuletzt irgendein Objekt
    mit genau dieser Adresse. Wird nichts gefunden, fehlt der Punkt und das wird gemeldet –
    wir raten KEINE Koordinaten."""
    strassen = "|".join(sorted({s for _, s, _ in KAT_LEUCHTTUERME}))
    roh = overpass("anlaufstellen", f"""
        [out:json][timeout:120];
        area["boundary"="administrative"]["admin_level"="8"]["name"="Sankt Augustin"]->.a;
        (nwr["amenity"="fire_station"](area.a);
         nwr["addr:street"~"^({strassen})$"]["addr:housenumber"](area.a););
        out center tags;""")
    elemente = roh["elements"]

    def lage(e):
        return (e["lon"], e["lat"]) if e["type"] == "node" else (e["center"]["lon"], e["center"]["lat"])

    punkte = []
    for name, strasse, nr in KAT_LEUCHTTUERME:
        ortsteil = name.split()[-1]
        t_ = lambda e: e.get("tags", {})                         # noqa: E731
        adresse = lambda e: t_(e).get("addr:street") == strasse and             t_(e).get("addr:housenumber", "").lower().replace(" ", "") == nr      # noqa: E731
        kandidaten = ([e for e in elemente if t_(e).get("amenity") == "fire_station" and adresse(e)]
                      or [e for e in elemente if t_(e).get("amenity") == "fire_station"
                          and ortsteil.lower() in t_(e).get("name", "").lower()]
                      or [e for e in elemente if adresse(e)])
        if not kandidaten:
            print(f"  ! {name}: in OSM nicht gefunden – fehlt in der Karte")
            continue
        e = kandidaten[0]
        lon, lat = lage(e)
        x, y = NACH_LAEA.transform(lon, lat)
        punkte.append({"osm": f"{e['type']}/{e['id']}", "service": "anlaufstelle", "art": "KAT-Leuchtturm",
                       "name": name, "adresse": f"{strasse} {nr}", "x": round(x, 1), "y": round(y, 1),
                       "lon": round(lon, 6), "lat": round(lat, 6)})
        print(f"  {name}: OSM {e['type']}/{e['id']} ({t_(e).get('name', 'ohne Namen')})")
    return punkte


# ---------------------------------------------------------------------------
# 3) Grundkarte: Straßen, Gewässer, Bahn
# ---------------------------------------------------------------------------
STRASSEN_KLASSEN = {   # OSM-Straßentyp -> Zeichenklasse (0 = groß … 3 = klein)
    "motorway": 0, "trunk": 0, "motorway_link": 1, "trunk_link": 1, "primary": 1, "primary_link": 1,
    "secondary": 1, "secondary_link": 2, "tertiary": 2, "tertiary_link": 2,
    "residential": 3, "unclassified": 3, "living_street": 3,
}


def grundkarte(grenze):
    """Linien für die Hintergrundkarte. Wir runden auf ganze Meter und lassen
    Zwischenpunkte weg (simplify), damit die HTML-Datei klein bleibt."""
    s, w, n, o = bbox_wgs84(grenze, puffer=400)
    roh = overpass("grundkarte", f"""
        [out:json][timeout:180][bbox:{s},{w},{n},{o}];
        (way["highway"~"^({'|'.join(STRASSEN_KLASSEN)})$"];
         way["waterway"="river"];
         way["railway"~"^(rail|light_rail|tram)$"];
         way["natural"="water"];);
        out geom;""")
    linien = {"strasse": [[], [], [], []], "fluss": [], "bahn": [], "wasser": []}
    for e in roh["elements"]:
        if "geometry" not in e:
            continue
        xy = [NACH_LAEA.transform(p["lon"], p["lat"]) for p in e["geometry"]]
        if len(xy) < 2:
            continue
        g = LineString(xy).simplify(4)                      # 4 m Toleranz reicht für die Karte
        koord = [[round(x), round(y)] for x, y in g.coords]
        t = e["tags"]
        if "highway" in t:
            linien["strasse"][STRASSEN_KLASSEN[t["highway"]]].append(koord)
        elif t.get("waterway") == "river":
            linien["fluss"].append(koord)
        elif "railway" in t:
            linien["bahn"].append(koord)
        elif t.get("natural") == "water" and len(koord) > 3:
            linien["wasser"].append(koord)
    print(f"  Grundkarte: {sum(len(k) for k in linien['strasse'])} Straßenstücke, "
          f"{len(linien['fluss'])} Flussstücke, {len(linien['bahn'])} Bahnstücke")
    return linien


def bbox_wgs84(grenze, puffer=0):
    """Begrenzungsrahmen der Gemeinde (Süd, West, Nord, Ost) in Grad – für Overpass."""
    zurueck = Transformer.from_crs(3035, 4326, always_xy=True)
    x0, y0, x1, y1 = grenze.buffer(puffer).bounds
    w, s = zurueck.transform(x0, y0)
    o, n = zurueck.transform(x1, y1)
    return round(s, 5), round(w, 5), round(n, 5), round(o, 5)


# ---------------------------------------------------------------------------
# 4) Bevölkerung aus dem Zensus 2022 (100-m-Gitter)
# ---------------------------------------------------------------------------
def bevoelkerung(grenze):
    """Liest die Einwohnerzahl je 100-m-Zelle und behält die Zellen, deren Mittelpunkt
    in der Gemeinde liegt. Die Datei ist deutschlandweit (~150 MB entpackt); wir lesen sie
    zeilenweise und filtern zuerst grob über den Rahmen, dann genau über das Polygon.

    Hinweis: Zellen mit sehr wenigen Einwohnern sind im Zensus aus Datenschutzgründen
    verändert bzw. geheim gehalten (Details in der Datensatzbeschreibung im ZIP).
    Die Summe weicht daher leicht von der amtlichen Einwohnerzahl ab."""
    zipdatei = ROH / "Zensus2022_Bevoelkerungszahl.zip"
    if not zipdatei.exists():
        print("  Lade Zensus-Gitter (~18 MB) …")
        urllib.request.urlretrieve(ZENSUS_URL, zipdatei)
    x0, y0, x1, y1 = grenze.bounds
    zellen = []
    with zipfile.ZipFile(zipdatei) as z:
        with z.open("Zensus2022_Bevoelkerungszahl_100m-Gitter.csv") as f:
            for zeile in io.TextIOWrapper(f, encoding="utf-8"):
                teile = zeile.rstrip().split(";")
                if teile[0].startswith("GITTER"):           # Kopfzeile überspringen
                    continue
                x, y = int(teile[1]), int(teile[2])         # Zellmittelpunkt in EPSG:3035
                if not (x0 <= x <= x1 and y0 <= y <= y1):
                    continue
                ew = teile[3].strip()
                if not ew.lstrip("-").isdigit() or int(ew) <= 0:   # geheim gehalten / leer
                    continue
                if grenze.contains(Point(x, y)):
                    zellen.append([x, y, int(ew)])
    summe = sum(z[2] for z in zellen)
    print(f"  Zensus 2022: {len(zellen)} bewohnte 100-m-Zellen, zusammen {summe:_} Einwohner".replace("_", "."))
    return zellen


def main():
    print("Hole Geodaten für Sankt Augustin …")
    grenze = gemeindegrenze()
    punkte = versorgungspunkte(grenze) + anlaufstellen(grenze)
    karte = grundkarte(grenze)
    zellen = bevoelkerung(grenze)

    # Grenze als Koordinatenliste (bei mehreren Teilflächen: alle)
    teile = grenze.geoms if isinstance(grenze, MultiPolygon) else [grenze]
    grenz_koord = [[[round(x), round(y)] for x, y in p.simplify(5).exterior.coords] for p in teile]

    ergebnis = {
        "crs": "EPSG:3035 (ETRS89-LAEA, Meter)",
        "abgerufen": time.strftime("%Y-%m-%d"),
        "quellen": {
            "osm": "© OpenStreetMap-Mitwirkende, ODbL 1.0 (openstreetmap.org/copyright), über die Overpass API",
            "kat_leuchttuerme": "Liste der KAT-Leuchttürme: Stadt Sankt Augustin, " + KAT_QUELLE +
                                " (abgerufen 17.12.2026, ohne Standangabe); Lage aus OSM",
            "zensus": "Statistisches Bundesamt (Destatis), Zensus 2022, Bevölkerungszahl im 100-m-Gitter "
                      "(Stichtag 15.05.2022), " + ZENSUS_URL,
        },
        "grenze": grenz_koord,
        "flaeche_km2": round(grenze.area / 1e6, 2),
        "einrichtungen": punkte,
        "zellen": zellen,
        "karte": karte,
    }
    (AUS / "geodaten.json").write_text(json.dumps(ergebnis, ensure_ascii=False))
    print(f"Gespeichert: {AUS / 'geodaten.json'}")


if __name__ == "__main__":
    main()
