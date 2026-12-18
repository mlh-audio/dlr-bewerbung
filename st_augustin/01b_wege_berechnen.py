"""
ST. AUGUSTIN – SCHRITT 1b: Wege über das echte Straßennetz statt Luftlinie
==========================================================================

Warum? In Sankt Augustin trennen die Sieg, die Bahnlinie und die A 560 Ortsteile voneinander.
Eine Apotheke kann in Luftlinie 600 m entfernt sein, über die nächste Brücke aber 2,5 km.
Für die Wahl der Einrichtung zählt der Weg, den man wirklich gehen oder fahren muss.

Was das Skript macht:
  1. Holt ALLE Wege (highway=*) aus OpenStreetMap, mit 1 km Rand um die Gemeinde
     (damit Wege, die kurz aus dem Gemeindegebiet hinausführen, nicht abreißen).
  2. Baut daraus zwei GRAPHEN (Knoten = OSM-Punkte, Kanten = Wegstücke mit Länge in m):
       - Fuß:  alle Wege außer Autobahnen und Wegen mit foot=no; Richtung egal
       - Auto: nur befahrbare Straßen; Einbahnstraßen nur in Fahrtrichtung
  3. Rechnet mit dem Dijkstra-Algorithmus EINMAL VORAB die kürzeste Weglänge von jeder
     bewohnten Zensus-Zelle zu jeder Einrichtung aus – zu Fuß und mit dem Auto.
     (72 Einrichtungen × 2 Netze = 144 Dijkstra-Läufe, dauert wenige Sekunden.)
  4. Speichert das Ergebnis in daten/wege.json. Die Simulation liest es nur noch.

Bewusst NICHT modelliert (nächster Schritt, siehe README): Staus, Verkehrsumlegung,
Geschwindigkeiten, Abbiegeverbote. Entfernung = Weglänge in Metern, nicht Fahrzeit.

Dijkstra kurz erklärt: Man startet an einer Einrichtung mit Entfernung 0 und arbeitet sich
immer vom nächstgelegenen noch nicht fertigen Knoten aus weiter. So bekommt jeder Knoten
garantiert seine kürzeste Entfernung. Wir nutzen die fertige Umsetzung in scipy
(scipy.sparse.csgraph.dijkstra), kein Zusatzpaket nötig.

Aufruf:  .venv/bin/python st_augustin/01b_wege_berechnen.py
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

ORDNER = Path(__file__).parent
DATEN = ORDNER / "daten"

# Hilfsfunktionen aus Schritt 1 wiederverwenden (Overpass mit Backoff und Cache, Umrechnung).
# Der Dateiname beginnt mit einer Ziffer, deshalb laden wir ihn über importlib.
_spec = importlib.util.spec_from_file_location("schritt1", ORDNER / "01_daten_holen.py")
schritt1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(schritt1)

# Welche Straßentypen sind für Autos befahrbar?
AUTO_TYPEN = {"motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link",
              "secondary", "secondary_link", "tertiary", "tertiary_link", "unclassified",
              "residential", "living_street", "service", "road"}
# Wo dürfen/können Fußgänger nicht gehen?
NICHT_ZU_FUSS = {"motorway", "motorway_link", "construction", "proposed", "raceway", "bus_guideway"}


def hole_wege(grenze):
    s, w, n, o = schritt1.bbox_wgs84(grenze, puffer=1000)
    return schritt1.overpass("wegenetz", f"""
        [out:json][timeout:180][bbox:{s},{w},{n},{o}];
        way["highway"];
        out geom;""")


def baue_graphen(roh):
    """Macht aus den OSM-Wegen zwei Kantenlisten. Jeder OSM-Knoten (Punkt) bekommt eine
    laufende Nummer. Zwei Wege, die sich kreuzen, teilen sich in OSM einen Knoten –
    genau dadurch entsteht das Netz."""
    nummer = {}
    xy = []

    def knoten(osm_id, lon, lat):
        if osm_id not in nummer:
            nummer[osm_id] = len(xy)
            xy.append(schritt1.NACH_LAEA.transform(lon, lat))
        return nummer[osm_id]

    kanten = {"fuss": [], "auto": []}            # (von, nach) – Länge rechnen wir danach
    for e in roh["elements"]:
        t = e.get("tags", {})
        typ = t.get("highway")
        if "geometry" not in e or typ is None or len(e["nodes"]) < 2:
            continue
        ids = [knoten(i, p["lon"], p["lat"]) for i, p in zip(e["nodes"], e["geometry"])]
        paare = list(zip(ids[:-1], ids[1:]))
        # --- Fuß: ungerichtet (beide Richtungen) ---
        if typ not in NICHT_ZU_FUSS and t.get("foot") != "no" and t.get("access") not in ("no", "private"):
            kanten["fuss"] += paare + [(b, a) for a, b in paare]
        # --- Auto: gerichtet, Einbahnstraßen beachten ---
        if typ in AUTO_TYPEN and t.get("access") not in ("no", "private") and t.get("motor_vehicle") != "no":
            einbahn = t.get("oneway") in ("yes", "1", "true") or typ in ("motorway", "motorway_link") \
                or t.get("junction") == "roundabout"
            if t.get("oneway") == "-1":                 # Einbahnstraße gegen die Zeichenrichtung
                kanten["auto"] += [(b, a) for a, b in paare]
            elif einbahn:
                kanten["auto"] += paare
            else:
                kanten["auto"] += paare + [(b, a) for a, b in paare]
    xy = np.array(xy)
    graphen = {}
    for netz, liste in kanten.items():
        k = np.array(liste)
        laenge = np.hypot(*(xy[k[:, 0]] - xy[k[:, 1]]).T)
        G = coo_matrix((laenge, (k[:, 0], k[:, 1])), shape=(len(xy), len(xy))).tocsr()
        # Nur die größte zusammenhängende Komponente behalten. Sonst könnte man an einem
        # isolierten Wegstück "andocken", von dem aus nichts erreichbar ist.
        _, label = connected_components(G, directed=True, connection="strong")
        groesste = np.bincount(label).argmax()
        im_netz = np.flatnonzero(label == groesste)
        graphen[netz] = {"G": G, "knoten": im_netz}
        print(f"  Netz {netz}: {len(liste)} gerichtete Kanten, größte Komponente {len(im_netz)} "
              f"von {len(xy)} Knoten")
    return xy, graphen


def entfernungen(xy, netz, start_xy, ziel_xy):
    """Kürzeste Weglänge von jedem Start (Zensus-Zelle) zu jedem Ziel (Einrichtung).

    Andocken: Start und Ziel werden mit dem nächsten Knoten des Netzes verbunden; die
    Luftlinie bis dorthin wird dazugezählt. Wir rechnen Dijkstra VOM ZIEL aus auf dem
    umgedrehten Graphen (G.T). Das gibt für alle Knoten auf einmal den Weg ZUM Ziel –
    wichtig beim Auto, weil Einbahnstraßen nur in eine Richtung gelten."""
    k = netz["knoten"]
    baum = cKDTree(xy[k])
    d_start, i_start = baum.query(start_xy)
    d_ziel, i_ziel = baum.query(ziel_xy)
    dist = dijkstra(netz["G"].T.tocsr(), directed=True, indices=k[i_ziel])   # Ziele × alle Knoten
    D = dist[:, k[i_start]].T + d_start[:, None] + d_ziel[None, :]           # Zellen × Ziele
    return D, d_start


def main():
    geo = json.loads((DATEN / "geodaten.json").read_text())
    print("Wegenetz für Sankt Augustin …")
    grenze = schritt1.gemeindegrenze()
    roh = hole_wege(grenze)
    xy, graphen = baue_graphen(roh)
    zellen = np.array([[x, y] for x, y, _ in geo["zellen"]], float)
    einr = np.array([[e["x"], e["y"]] for e in geo["einrichtungen"]], float)
    luft = np.hypot(zellen[:, None, 0] - einr[None, :, 0], zellen[:, None, 1] - einr[None, :, 1])

    aus = {"luftlinie": np.round(luft).astype(int).tolist()}
    for netz in ("fuss", "auto"):
        D, andock = entfernungen(xy, graphen[netz], zellen, einr)
        if not np.isfinite(D).all():
            print(f"  Warnung: {np.isinf(D).sum()} unerreichbare Paare im Netz {netz} -> Luftlinie × 1,5")
            D = np.where(np.isfinite(D), D, luft * 1.5)
        umweg = D / np.maximum(luft, 50)
        print(f"  {netz}: Umwegfaktor Median {np.median(umweg):.2f}, 90 %-Quantil {np.quantile(umweg, .9):.2f}, "
              f"Andocken Median {np.median(andock):.0f} m")
        aus[netz] = np.round(D).astype(int).tolist()
    aus["erklaerung"] = ("Matrizen Zelle × Einrichtung in Metern; Zeilen in der Reihenfolge von "
                         "geodaten.json['zellen'], Spalten wie geodaten.json['einrichtungen']. "
                         "Weglänge über OSM-Wege, kein Stau, keine Fahrzeit.")
    (DATEN / "wege.json").write_text(json.dumps(aus))
    print(f"Gespeichert: {DATEN / 'wege.json'}")


if __name__ == "__main__":
    main()
