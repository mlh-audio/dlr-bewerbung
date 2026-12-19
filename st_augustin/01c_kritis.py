"""
ST. AUGUSTIN – SCHRITT 1c: KRITIS-Daten für das Modell (Paket 2b, Meilenstein M1c)
==================================================================================

Was macht dieses Skript?
------------------------
Es stellt die Orte zusammen, die C in abm.py für das Paket „Gesundheit“ braucht
(report/kritis_karte_compound.md, Abschnitt 1.3, Punkte G1, G2, G5, G6):

  klinik         Kliniken mit Erwachsenen-Notaufnahme AUSSERHALB der Stadt („Randknoten“).
                 In Sankt Augustin selbst gibt es nur die Kinderklinik.
  kinderklinik   Asklepios Kinderklinik Sankt Augustin (nur für Kinder)
  pflegeheim     stationäre Pflegeeinrichtungen in der Stadt (OSM)
  dialyse        Dialyse: in der Stadt keine bekannt -> nur ein Hinweis-Eintrag (siehe unten)
  apotheke, tankstelle, geldautomat, bank, feuerwache, polizei, oepnv_halt  (seit 19.12.2026,
                 Module Notruf/Apotheken/Tankstellen/Bargeld/ÖPNV; Bushaltestellen nur als Zahl je km)
  klaeranlage    Abwasserbehandlung (OSM), nur zur Orientierung; das Abwasser-Merkmal je Zelle
                 ist noch offen (Daten fehlen, siehe „abwasser_zelle“)

Jeder Eintrag hat: typ, name, x/y (EPSG:3035, Meter), km_id (1-km-Zensuszelle), plaetze bzw.
bewohner, notstrom ("ja" | "nein" | "Annahme: …"), bei Randknoten fahrzeit_min, und quelle.
Werte ohne geprüfte Quelle sind ausdrücklich als „Annahme“ markiert, mit Spanne.

Woher kommen die Zahlen?
------------------------
* Orte: OpenStreetMap (Overpass, gleicher Cache wie 01_daten_holen.py in rohdaten/).
* Bewohner je Pflegeheim: aus der synthetischen Bevölkerung (merkmale="v2"): Personen mit
  pflegeart 4 (vollstationär, in Gemeinschaftsunterkunft) werden dem nächstgelegenen Heim
  zugeordnet. Das ist eine AGGREGATION (Zahl je Heim), keine Einzelperson. Die Gesamtzahl kommt
  damit aus der Pflegestatistik-Kalibrierung der Bevölkerung, nicht aus Angaben der Heime
  (die sind in den Portalen nicht verlässlich zu finden, Websuche 19.12.2026).
* Betten Kinderklinik: 170 vollstationäre (+ 46 teilstationäre) laut Infoformular der
  Universität zu Köln für die Pädiatrie, Stand 2023 (zu prüfen gegen den Qualitätsbericht 2024).
* Fahrzeit zu Randknoten: Annahme. Luftlinie × 1,34 (Umwegfaktor Median aus F1, Straßennetz der
  Stadt) bei 40 km/h im Mittel, plus 3 min. Gerechnet je bewohnter 1-km-Zelle und für den
  Schwerpunkt der Stadt. Kein Stau, keine ausgefallenen Ampeln (Spanne ±50 %).

Aufruf:  .venv/bin/python st_augustin/01c_kritis.py     (ein paar Sekunden mit Cache)
Ausgabe: st_augustin/daten/kritis.json
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ORDNER = Path(__file__).parent
PROJEKT = ORDNER.parent
sys.path.insert(0, str(PROJEKT / "bevoelkerung"))

# Overpass-Helfer und Gemeindegrenze aus Schritt 1 wiederverwenden (gleicher Cache)
_spec = importlib.util.spec_from_file_location("daten_holen", ORDNER / "01_daten_holen.py")
d1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(d1)

# ---------------------------------------------------------------------------
# Annahmen (alle mit Spanne; Quelle „Annahme“, solange nichts geprüft ist)
# ---------------------------------------------------------------------------
ANNAHMEN = {
    "umwegfaktor": {"wert": 1.34, "spanne": [1.2, 1.6],
                    "quelle": "Median Straßennetz/Luftlinie in Sankt Augustin (F1, eigene Rechnung)"},
    "geschwindigkeit_kmh": {"wert": 40, "spanne": [25, 60],
                            "quelle": "Annahme: Stadt- und Landstraße gemischt, ohne Ampeln (Stromausfall)"},
    "zuschlag_min": {"wert": 3, "spanne": [0, 10], "quelle": "Annahme: Anfahrt, Parken/Übergabe"},
    "notstrom_klinik": {"wert": "ja", "quelle": "Annahme: Krankenhäuser haben Netzersatzanlagen "
                        "(Pflicht nach Landesrecht/Normen – Wortlaut zu prüfen)"},
    "notstrom_pflegeheim": {"wert": "nein", "spanne": ["nein", "teilweise"],
                            "quelle": "Annahme: keine generelle Notstrompflicht für Pflegeheime (zu prüfen); "
                            "Skarha et al. 2021 (DOI 10.1001/jamahealthforum.2021.3900) zeigen höhere "
                            "Sterblichkeit in Heimen mit Stromausfall"},
}
OSM = "© OpenStreetMap-Mitwirkende (ODbL), Overpass-Abfrage"
# Randknoten: Kliniken mit Notaufnahme (OSM emergency=yes) in der Nähe. Ausgewählt die nächste
# (Siegburg), die nächste in Bonn-Beuel und die Uniklinik als Maximalversorger.
RANDKNOTEN = ["Helios Klinikum Siegburg", "Sankt Josef", "Universitätsklinikum Bonn"]


def lage(e):
    lon, lat = (e["lon"], e["lat"]) if e["type"] == "node" else (e["center"]["lon"], e["center"]["lat"])
    return d1.NACH_LAEA.transform(lon, lat)


def km_id(x, y):
    """1-km-Zensuszelle wie in den Agentendateien (CRS3035RES1000mN…E…)."""
    return f"CRS3035RES1000mN{int(y // 1000) * 1000}E{int(x // 1000) * 1000}"


def main():
    grenze = d1.gemeindegrenze()
    s, w, n, o = d1.bbox_wgs84(grenze, 12000)
    stadt = d1.overpass("kritis_stadt", """
        [out:json][timeout:120];
        area["boundary"="administrative"]["admin_level"="8"]["name"="Sankt Augustin"]->.a;
        ( nwr["amenity"="hospital"](area.a); nwr["healthcare"="hospital"](area.a);
          nwr["amenity"="nursing_home"](area.a); nwr["social_facility"="nursing_home"](area.a);
          nwr["social_facility"="assisted_living"](area.a); nwr["healthcare"="dialysis"](area.a);
          nwr["healthcare:speciality"~"nephrology|dialysis"](area.a);
          nwr["man_made"="wastewater_plant"](area.a); nwr["man_made"="pumping_station"](area.a);
          nwr["pumping_station"="sewage"](area.a); );
        out center tags;""")
    umland = d1.overpass("kliniken_umland", f"""
        [out:json][timeout:120];
        ( nwr["amenity"="hospital"]({s},{w},{n},{o}); nwr["healthcare"="dialysis"]({s},{w},{n},{o}); );
        out center tags;""")

    orte = []
    # --- Kinderklinik (in der Stadt) ---
    for e in stadt["elements"]:
        t = e["tags"]
        if t.get("amenity") == "hospital" or t.get("healthcare") == "hospital":
            x, y = lage(e)
            orte.append({"typ": "kinderklinik", "name": t.get("name", "Klinik"), "x": round(x), "y": round(y),
                         "km_id": km_id(x, y), "plaetze": 170, "notaufnahme": True, "nur_kinder": True,
                         "notstrom": "ja (Annahme, siehe annahmen.notstrom_klinik)",
                         "quelle": f"{OSM}; Betten: Infoformular Asklepios St. Augustin Pädiatrie 2023, "
                                   "Universität zu Köln (170 vollstationär, 46 teilstationär; zu prüfen)"})
    # --- Pflegeheime (OSM) ---
    heime = [e for e in stadt["elements"] if e["tags"].get("social_facility") == "nursing_home"
             or e["tags"].get("amenity") == "nursing_home"]
    hxy = np.array([lage(e) for e in heime])
    # Bewohner: synthetische Bevölkerung, pflegeart 4 (vollstationär), dem nächsten Heim zugeordnet
    from bevoelkerung import lade_fuer_abm
    agenten, _ = lade_fuer_abm(1, k=8, merkmale="v2")
    stat = agenten[agenten.pflegeart == 4]
    rest = stat.gitter_id.str.split("mN").str[1].str.split("E")
    sx = rest.str[1].astype(float).to_numpy() + 50
    sy = rest.str[0].astype(float).to_numpy() + 50
    naechstes = np.argmin((sx[:, None] - hxy[None, :, 0]) ** 2 + (sy[:, None] - hxy[None, :, 1]) ** 2, axis=1)
    bewohner = np.bincount(naechstes, minlength=len(heime))
    for e, (x, y), b in zip(heime, hxy, bewohner):
        orte.append({"typ": "pflegeheim", "name": e["tags"].get("name", "Pflegeheim"), "x": round(x), "y": round(y),
                     "km_id": km_id(x, y), "bewohner": int(b),
                     "bewohner_quelle": "synthetische Bevölkerung (Replikat 1, merkmale v2): Personen mit "
                                        "pflegeart 4 (vollstationär), dem nächsten Heim zugeordnet; keine "
                                        "Angabe des Heims",
                     "notstrom": "nein (Annahme, siehe annahmen.notstrom_pflegeheim)", "quelle": OSM})
    # --- Randknoten: Kliniken außerhalb mit Notaufnahme ---
    c = grenze.centroid
    a = ANNAHMEN
    v = a["geschwindigkeit_kmh"]["wert"] / 60 * 1000          # Meter je Minute

    def fahrzeit(dx, dy):
        return np.hypot(dx, dy) * a["umwegfaktor"]["wert"] / v + a["zuschlag_min"]["wert"]
    zellen = sorted(set(agenten.km_id))
    zxy = np.array([[int(k.split("mN")[1].split("E")[1]) + 500, int(k.split("mN")[1].split("E")[0]) + 500] for k in zellen])
    for e in umland["elements"]:
        t = e["tags"]
        if t.get("name") in RANDKNOTEN:
            if any(o_["name"] == t["name"] for o_ in orte):
                continue
            x, y = lage(e)
            orte.append({"typ": "klinik", "name": t["name"], "x": round(x), "y": round(y), "km_id": km_id(x, y),
                         "randknoten": True, "notaufnahme": t.get("emergency") == "yes",
                         "fahrzeit_min": round(float(fahrzeit(x - c.x, y - c.y)), 1),
                         "fahrzeit_min_je_km_id": {k: round(float(fahrzeit(x - zx, y - zy)), 1)
                                                   for k, (zx, zy) in zip(zellen, zxy)},
                         "plaetze": None, "notstrom": "ja (Annahme, siehe annahmen.notstrom_klinik)",
                         "quelle": f"{OSM} (emergency={t.get('emergency', '?')}); Fahrzeit: Annahme, "
                                   "siehe annahmen"})
    # --- Dialyse: keine in der Stadt bekannt ---
    dialyse_stadt = [e for e in stadt["elements"] if e["tags"].get("healthcare") == "dialysis"]
    hinweis_dialyse = ("In Sankt Augustin ist keine Dialyse bekannt (OSM-Abfrage und Websuche 19.12.2026; "
                       "OSM ist bei Dialyse lückenhaft, zu prüfen). Annahme für das Modell: Dialysepatienten "
                       "werden außerhalb versorgt; als Ziel dient der nächste Randknoten (Siegburg).")
    if not dialyse_stadt:
        sieg = next(o_ for o_ in orte if o_["name"] == "Helios Klinikum Siegburg")
        orte.append({"typ": "dialyse", "name": "Dialyse außerhalb (Annahme: Siegburg)", "x": sieg["x"],
                     "y": sieg["y"], "km_id": sieg["km_id"], "randknoten": True,
                     "fahrzeit_min": sieg["fahrzeit_min"], "plaetze": None,
                     "notstrom": "ja (Annahme)", "quelle": "Annahme, " + hinweis_dialyse})
    # --- Kläranlagen (nur Orientierung) ---
    for e in stadt["elements"]:
        if e["tags"].get("man_made") == "wastewater_plant":
            x, y = lage(e)
            orte.append({"typ": "klaeranlage", "name": e["tags"].get("name", "Kläranlage"), "x": round(x),
                         "y": round(y), "km_id": km_id(x, y), "notstrom": "unbekannt",
                         "nur_orientierung": True, "quelle": OSM})

    # --- Module seit 19.12.2026 (Notruf, Apotheken, Tankstellen, Bargeld, ÖPNV) ---
    # Eine zweite OSM-Abfrage; Notstrom überall als Annahme, weil es keine öffentliche Liste gibt
    # (Websuche 19.12.2026: keine Notstrom-Tankstellenliste für den Rhein-Sieg-Kreis gefunden).
    module = d1.overpass("kritis_module", """
        [out:json][timeout:120];
        area["boundary"="administrative"]["admin_level"="8"]["name"="Sankt Augustin"]->.a;
        ( nwr["amenity"="pharmacy"](area.a); nwr["amenity"="fuel"](area.a);
          nwr["amenity"="atm"](area.a); nwr["amenity"="bank"](area.a);
          nwr["amenity"="fire_station"](area.a); nwr["amenity"="police"](area.a);
          nwr["railway"~"^(station|halt|tram_stop)$"](area.a);
          nwr["public_transport"="station"](area.a);
          node["highway"="bus_stop"](area.a); );
        out center tags;""")
    regeln = [  # (Bedingung, typ, notstrom-Text)
        (lambda t: t.get("amenity") == "pharmacy", "apotheke", "Annahme: wie abm.py notstrom_anteil apotheke_arzt (wenige)"),
        (lambda t: t.get("amenity") == "fuel", "tankstelle",
         "Annahme: wie abm.py notstrom_anteil tanken (2 %), keine öffentliche Notstromliste gefunden"),
        (lambda t: t.get("amenity") == "atm", "geldautomat", "Annahme: nein (ohne Strom und Netz aus)"),
        (lambda t: t.get("amenity") == "bank", "bank", "Annahme: nein (Filiale geschlossen)"),
        (lambda t: t.get("amenity") == "fire_station", "feuerwache",
         "Annahme: ja (KAT-Leuchtturm bzw. Feuerwehrhaus mit Netzersatz, siehe szenario.json)"),
        (lambda t: t.get("amenity") == "police", "polizei", "Annahme: ja (Netzersatzanlage, zu prüfen)"),
        (lambda t: t.get("railway") in ("station", "halt", "tram_stop") or t.get("public_transport") == "station",
         "oepnv_halt", "Bahn/Stadtbahn ohne Fahrstrom: steht ab Stunde 0 (Annahme)"),
    ]
    gesehen = set()
    busse = {}
    for e in module["elements"]:
        t = e["tags"]
        x, y = lage(e)
        if t.get("highway") == "bus_stop":           # Bushaltestellen nur als Zahl je 1-km-Zelle
            busse[km_id(x, y)] = busse.get(km_id(x, y), 0) + 1
            continue
        for bed, typ, nstrom in regeln:
            if not bed(t):
                continue
            name = t.get("name") or t.get("operator") or typ
            schluessel = (typ, name, round(x / 100), round(y / 100))   # Punkt+Gebäude doppelt -> einmal
            if schluessel in gesehen:
                break
            gesehen.add(schluessel)
            ort = {"typ": typ, "name": name, "x": round(x), "y": round(y), "km_id": km_id(x, y),
                   "notstrom": nstrom, "quelle": OSM}
            if typ == "apotheke":
                # Notdienst ist in OSM nicht hinterlegt (wechselt täglich, Apothekerkammer Nordrhein)
                ort["notdienst"] = "unbekannt (wechselnd; Annahme im Modell: nachts eine Apotheke)"
                ort["oeffnungszeiten_osm"] = t.get("opening_hours")
            if typ in ("feuerwache", "polizei"):
                ort["notruf_anlaufpunkt"] = True    # Notruf persönlich absetzen, wenn 112/110 nicht geht
            if typ == "oepnv_halt":
                ort["art"] = t.get("railway") or t.get("public_transport")
                ort["nur_orientierung"] = True
            if typ == "geldautomat":
                ort["betreiber"] = t.get("operator")
            orte.append(ort)
            break
    bushalte_je_km = dict(sorted(busse.items()))

    out = {
        "beschreibung": "KRITIS-Orte für abm.py (Paket 2b, M1c). Simulierte bzw. angenommene Werte sind "
                        "gekennzeichnet. Koordinaten EPSG:3035 (Meter). Erzeugt von st_augustin/01c_kritis.py.",
        "quellen": [OSM, "Destatis Zensus 2022 / synthetische Bevölkerung (bevoelkerung/)",
                    "Infoformular Asklepios St. Augustin Pädiatrie 2023, Universität zu Köln "
                    "(https://medfak.uni-koeln.de/sites/eupca/user_upload/Infoformular_Asklepios_St._Augustin_Paediatrie_2023.pdf)"],
        "annahmen": ANNAHMEN,
        "abwasser_zelle": {"status": "offen",
                           "hinweis": "Für ein Abwasser-Merkmal je Zelle fehlen Höhen- und Kellerdaten "
                                      "(Hebeanlagen sind nicht kartiert). Vorschlag: Merkmal über Stockwerk/Keller "
                                      "der Bevölkerung statt Punkte (kritis_karte_compound.md, G6)."},
        "dialyse_hinweis": hinweis_dialyse,
        "bushaltestellen_je_km_id": bushalte_je_km,
        "notruf_hinweis": "Feuerwachen und Polizei sind als notruf_anlaufpunkt markiert: Wer 112/110 ohne "
                          "Festnetz und Mobilfunk nicht erreicht, muss den Notruf persönlich absetzen. Ob 112 im "
                          "Stromausfall erreichbar ist, hängt am Netz (Logik in abm.py, Thread C).",
        "orte": orte,
    }
    ziel = ORDNER / "daten" / "kritis.json"
    ziel.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    from collections import Counter
    print("Gespeichert:", ziel, dict(Counter(o_["typ"] for o_ in orte)))
    for o_ in orte:
        print(f"  {o_['typ']:12s} {o_['name'][:45]:45s} {o_.get('bewohner', o_.get('plaetze', ''))!s:>5} "
              f"{o_.get('fahrzeit_min', '')}")


if __name__ == "__main__":
    main()
