"""
ST. AUGUSTIN – SCHRITT 3: Die Karte als eigenständige HTML-Datei bauen
=======================================================================

Setzt die Geodaten (Schritt 1) und die gespeicherten Simulationsläufe (Schritt 2) in die
Vorlage karte_vorlage.html ein. Ergebnis: st_augustin/sankt_augustin_karte.html

Diese eine Datei läuft ohne Internet und ohne Installation in jedem aktuellen Browser
(Chrome, Firefox, Safari, Edge). Hintergrundkacheln aus dem Netz brauchen wir nicht,
weil die Straßen selbst aus den OSM-Daten gezeichnet werden.

Datenschutz-Entscheidung: Arztpraxen heißen in OSM oft nach den Ärztinnen und Ärzten.
Für eine Demo, in der simulierte Schlangen vor echten Praxen stehen, zeigen wir deshalb
nur "Arztpraxis" statt des Namens. Supermärkte, Tankstellen, Apotheken und das Krankenhaus
behalten ihre Namen (Firmen bzw. Einrichtungen).

Aufruf:  .venv/bin/python st_augustin/03_karte_bauen.py
"""
import json
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

ORDNER = Path(__file__).parent
DATEN = ORDNER / "daten"


def ortsausgaenge(geo):
    """Stellen, an denen eine große Straße (Autobahn, Bundes-/Land-/Kreisstraße) die
    Gemeindegrenze kreuzt. Dorthin fahren Agenten, die das Gebiet verlassen.
    Punkte, die näher als 400 m beieinanderliegen, werden zu einem zusammengefasst."""
    grenze = unary_union([Polygon(r) for r in geo["grenze"]]).boundary
    punkte = []
    for klasse in (0, 1, 2):
        for linie in geo["karte"]["strasse"][klasse]:
            schnitt = LineString(linie).intersection(grenze)
            if schnitt.is_empty:
                continue
            geoms = getattr(schnitt, "geoms", [schnitt])
            punkte += [g for g in geoms if isinstance(g, Point)]
    ausgaenge = []
    for pkt in punkte:
        if all(pkt.distance(Point(a)) > 400 for a in ausgaenge):
            ausgaenge.append((round(pkt.x), round(pkt.y)))
    print(f"  {len(ausgaenge)} Ortsausgänge an großen Straßen gefunden")
    return [list(a) for a in ausgaenge]


def main():
    geo = json.loads((DATEN / "geodaten.json").read_text())
    # --intern: Karte aus simulation_intern.json (einzelne EMF-Standorte, CC BY-ND) -> nur lokal,
    # gitignored, nie veröffentlichen.
    endung = "_intern" if "--intern" in sys.argv else ""
    # --v1: alte Karte (V1-Leiter) aus simulation_v1.json; --rauch: Rauchtest-Datei aus 02 --rauch
    endung += "_v1" if "--v1" in sys.argv else ""
    endung += "_rauchtest" if "--rauch" in sys.argv else ""
    sim = json.loads((DATEN / f"simulation{endung}.json").read_text())

    for e in geo["einrichtungen"]:
        if e["art"] == "Arztpraxis":
            e["name"] = "Arztpraxis"            # keine Personennamen in der Demo

    geo["ausgaenge"] = ortsausgaenge(geo)

    vorlage = (ORDNER / "karte_vorlage.html").read_text()
    # Kompaktes JSON (ohne Leerzeichen). "</" wird maskiert, damit kein Text im JSON
    # versehentlich den <script>-Block beendet.
    def js(obj):
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    assert "/*GEO*/null" in vorlage and "/*SIM*/null" in vorlage
    html = vorlage.replace("/*GEO*/null", js(geo)).replace("/*SIM*/null", js(sim))
    if "_intern" in endung:   # interne Karte deutlich markieren, damit sie niemand weitergibt
        html = html.replace("je 1 km gezählt)", "einzelne Standorte, CC BY-ND)").replace(
            "\n<body>", '\n<body><div style="background:#b91c1c;color:#fff;text-align:center;padding:4px;'
            'font-weight:bold">INTERN – nicht weitergeben oder veröffentlichen: enthält einzelne '
            'EMF-Funkstandorte der Bundesnetzagentur (CC BY-ND)</div>', 1)
    ziel = ORDNER / f"sankt_augustin_karte{endung}.html"
    ziel.write_text(html)
    print(f"Gespeichert: {ziel} ({ziel.stat().st_size / 1e6:.1f} MB) – im Browser öffnen, läuft offline.")


if __name__ == "__main__":
    main()
