# Sankt Augustin: räumlich verankertes Agentenmodell (Zusatzpaket F)

> **Simulierte Daten · Lern- und Demonstrationsmodell.** Echt sind nur die *Orte* (OpenStreetMap, Liste der KAT-Leuchttürme der Stadt) und die *Einwohnerzahlen* (Zensus 2022). Die Bevölkerung ist synthetisch, das gesamte *Verhalten* ist simuliert.

Das Modell aus `abm.py` läuft hier nicht auf einem abstrakten 50 × 50-Gitter, sondern mit allen 56.060 Menschen einer synthetischen Bevölkerung von Sankt Augustin auf der echten Karte. Man sieht Stunde für Stunde, wie Menschen zuhause bleiben, zu Supermarkt, Tankstelle, Apotheke/Arzt oder einem KAT-Leuchtturm losgehen, sich dort stauen, versorgt (oder unversorgt) zurückkehren oder das Gebiet verlassen.

**Bezeichnung:** Das ist ein *räumlich verankertes ABM*, kein digitaler Zwilling. Es gibt keine Live-Daten, keine Kopplung an echte Infrastruktur und keine Validierung an beobachtetem Verhalten in Sankt Augustin.

## Vorführen (5 Minuten)

`st_augustin/sankt_augustin_karte.html` im Browser öffnen (Doppelklick). Die Datei (rund 29 MB) läuft offline, ohne Installation.

1. **K0W0H0N0M0A0S0 (nur Stromausfall), Abspielen.** 1 Punkt = 1 Mensch, zufällig in seiner 100-m-Zelle. Blaue Dreiecke sind Mobilfunkmasten, die blaue Fläche ihr Versorgungsgebiet; schon in Stunde 1 fallen die meisten aus (rotes Dreieck, Fläche verschwindet) und kommen gestuft zurück. Ab Stunde 3 kommt die Warnung, Menschen ziehen los und stauen sich als Spiralen an den wenigen Läden mit Notstrom. Nach 20 h ist der Diesel leer, Tankstellen werden dunkel (grau gestrichelt).
2. **Rechts:** Versorgungsgrad, „bisher ≥ 12 h am Stück ohne Essen oder Wasser“, Handynetz und Innentemperatur. Darunter die Auslastung je Service (logarithmisch: Läden bis Faktor 100 überlastet, der Leuchtturm bleibt unter 1).
3. **alles an + 100 % Vorsorge:** Kaum jemand bleibt 12 h ohne Essen oder Wasser (2 % statt 33 %).
4. **Leiter durchklicken:** Ab H (Herdenverhalten) gehen mehr Menschen los und die Schlangen wachsen; mit A (Wasserausfall) steigt die lange Versorgungslücke. Ab M ist das Handynetz großflächig weg.
5. **Kasten „Alle Szenarien im Vergleich“** (rechts unten): Klick auf eine Zeile wählt das Szenario.

Für Folien: `ergebnisse/F1_luftlinie_vs_strassennetz.png` und `ergebnisse/F2_szenarien.png`.

## Neu bauen

```bash
.venv/bin/python st_augustin/01_daten_holen.py          # Geodaten holen (nur beim ersten Mal Internet nötig)
.venv/bin/python st_augustin/01b_wege_berechnen.py      # Wegenetz, kürzeste Wege (ca. 5 s mit Cache)
.venv/bin/python st_augustin/02_simulation_raeumlich.py # Modell V2: 12 Szenarien × 10 Läufe + Beispielläufe, ca. 13 Minuten
                                                        # --v1: alte V1-Leiter (→ *_v1-Dateien), --rauch: 2 × 2 Läufe
.venv/bin/python st_augustin/03_karte_bauen.py          # HTML-Karte schreiben (--v1 / --rauch wie bei 02)
.venv/bin/python st_augustin/05_web_export.py --bev standard [--alle-zellen]  # Dateien für die Website (ergebnisse/web/, nicht im Repo)
.venv/bin/python st_augustin/04_abbildungen.py          # Abbildungen F1, F2
```

Voraussetzung für `02`: die synthetische Bevölkerung in `bevoelkerung/agenten/` (siehe `bevoelkerung/README.md`; die Dateien sind wegen des Campus-Files nicht im Repository). Pakete: `pyproj`, `shapely`, `scipy` (in `requirements.txt`).

## Dateien

| Datei | Inhalt |
|---|---|
| `01_daten_holen.py` | Gemeindegrenze, Einrichtungen, KAT-Leuchttürme, Straßen/Gewässer/Bahn aus OSM (Overpass API); Zensus-2022-Gitter. Alles in EPSG:3035 (Meter). → `daten/geodaten.json` |
| `01c_kritis.py` | Paket 2b (M1c): KRITIS-Orte für `abm.py` – Kinderklinik (170 Betten), 4 Pflegeheime (Bewohner aus der synthetischen Bevölkerung, pflegeart 4, dem nächsten Heim zugeordnet), 3 Kliniken außerhalb als Randknoten mit Fahrzeit (Annahme: Luftlinie × 1,34 bei 40 km/h + 3 min, je 1-km-Zelle), Dialyse (in der Stadt keine bekannt → Annahme Siegburg), Kläranlagen (nur Orientierung); Notstrom und Fahrzeiten als Annahmen mit Spanne. → `daten/kritis.json` |
| `01b_wege_berechnen.py` | Fuß- und Autonetz aus OSM, kürzeste Wege (Dijkstra) von jeder bewohnten Zensus-Zelle zu jeder Einrichtung. → `daten/wege.json` |
| `02_simulation_raeumlich.py` | Ruft `abm.simuliere()` mit der synthetischen Bevölkerung auf (`raum`, `agenten`, `einwohner_faktor`) und ordnet die Wartenden danach Einrichtungen zu. → `daten/simulation.json`, `ergebnisse/szenarien_monte_carlo.csv` |
| `05_web_export.py` | Web-Export für den One-Pager: je Szenario Zählwerte je 100-m-Zelle (5 Zustände), Last je Einrichtung, Mastzustand und Bewegung im Kartenformat; Leiter, Vorsorge oder alle 192 Zellen von Design A (`--alle-zellen`, ~16 min, ~560 MB). → `ergebnisse/web/` (gitignored) |
| `03_karte_bauen.py` | Ortsausgänge bestimmen, alles in `karte_vorlage.html` einsetzen. → `sankt_augustin_karte.html` |
| `04_abbildungen.py` | F1 (Luftlinie vs. Straßennetz), F2 (Szenarien) |
| `karte_vorlage.html` | Aussehen und Animation (Canvas, ohne externe Bibliotheken). Hier ändern, nicht in der fertigen Datei. |

## Was gegenüber `abm.py` räumlich wird

Seit Nachtrag 10 hat die Karte **keine eigene Verhaltenslogik mehr**. Sie ruft `abm.simuliere()` direkt auf; jede Änderung an `abm.py` kommt automatisch an. Ältere Fassungen mit eigener Schleifen-Kopie liegen in `_archiv/vor_nachtrag9_F/`.

| | `abm.py` (Standard) | Karte |
|---|---|---|
| Bevölkerung | 2.500 gezogene Befragte | synthetische Bevölkerung 1:1, 56.060 Menschen (`bevoelkerung/`, IPU an Zensus-Randsummen, Replikat 1) |
| Nachbarn | 8 Gitternachbarn | die 8 nächsten Menschen (`bevoelkerung.lade_fuer_abm`) |
| Mobilfunkmasten | 10 × 10 Gitterzellen je Mast | seit Paket 2a: 22 Modellmasten aus den echten Funkstandorten (EMF-Datenbank der Bundesnetzagentur, je 1-km-Zelle gezählt), jeder Mensch beim nächstgelegenen Mast (`bevoelkerung/masten.py`, `mast_quelle="emf_1km"`); V1: 38 schematische (`--masten schematisch`) |
| Kapazitäten | je 2.500 Ew. | × `einwohner_faktor` = 56.060 / 2.500 = 22,4 |
| Einrichtungen | 4 Services | 78 echte Orte: 18 Supermärkte, 10 Tankstellen, 13 Apotheken, 30 Arztpraxen, 1 Krankenhaus, 6 KAT-Leuchttürme |

**Der räumliche Schritt danach:** Die Schlangen rechnet `abm.py` je Service in *einem* Topf. Danach wird jeder Wartende einer Einrichtung seines Services zugeordnet: Huff-Modell, P ∝ Gewicht des Typs × exp(−Weg / 1 km) über das OSM-Wegenetz (mit Auto Fahrweg, sonst Fußweg, zum Tanken immer Fahrweg), nur unter Orten mit Strom. Wer schon an einem Ort steht, bleibt dort. Daraus folgt die Last je Ort = Kritikalität des Services × (Anteil an den Wartenden / Anteil an der Kapazität). Das ist eine **nachgelagerte Auswertung**: Niemand weicht auf der Karte einem vollen Laden aus. Der frühere Befund mit getrennten Schlangen je Ort (Pooling: grob 10–20 % mehr Kapazität nötig) ist deshalb nicht mehr neu gerechnet; er steht in `_archiv/vor_nachtrag9_F/README.md`.

**Annahmen dieses Schritts (eigene Annahmen):**
- **Kapazität je Ort:** Gesamtkapazität je Service aus `abm.py`, gleich auf die Orte verteilt, bei Apotheke/Arzt nach Typ (Apotheke 2 : Praxis 1 : Krankenhaus 6). Keine echten Ladenflächen oder Personalzahlen.
- **KAT-Leuchtturm:** 13 je 2.500 Ew. × 22,4 = 291 Anliegen pro Stunde für die Stadt, also rund 48 je Leuchtturm = 4 Kräfte × 12 Anliegen pro Stunde. Das ist hergeleitet, nicht kalibriert; die Herleitung steht in `daten/szenario.json` (`abm_annahmen.kapazitaet`). Nach der Warnung doppelt so viel. In B4, C3 und den Hebeln auf C3 nur 1 Kraft (3,25 je 2.500 Ew.) und keine Verstärkung.
- **Notstrom je Ort:** Je Service bekommen round(Anteil × Zahl der Orte) Orte Notstrom, mindestens einer, wenn der Anteil über 0 liegt. Das Krankenhaus hat immer Notstrom. Ohne Notstrom arbeitet ein Ort mit `rest_ohne_strom`; Tankstellen sind dann dunkel. Diesel reicht 20 h, nachgetankt werden nur die Leuchttürme.

**Datenschutz:** Die synthetische Bevölkerung beruht auf dem Mikrozensus-Campus-File. Die Karte enthält deshalb nur **Zählwerte je 100-m-Zelle und Stunde** (wie viele zuhause, in der Schlange an Ort X …). Die Punkte streut der Browser zufällig in die Zelle; ein Punkt ist kein Haushalt.

## Ergebnisse Modell Version 2 (10 Läufe je Szenario, je 56.060 Menschen, simuliert; Stand 20.12.2026)

Seit 20.12.2026 rechnet die Karte mit Modell Version 2: V2-Bevölkerung (Merkmale v2, Koordinaten je Zelle, Netz, 22 Masten je 1 km) und Zellen von Design A über `abm.zelle_szenario()` mit der V2-Basis, genau wie im Hauptlauf. Gezeigt wird die Leiter (jede Stufe schaltet einen Stressor mehr dazu: K Kältewelle, W späte Warnung, H Herdenverhalten, N Nachbarschaftshilfe schwach, M Mobilfunk großflächig, A Wasserausfall, S Winter-Kopplungen; F bleibt auf Stufe 0) und Modul B (Anteil vorsorgender Haushalte) auf „alles an“. Die Zahlen sind Mittel aus 10 Läufen derselben Bevölkerung (Replikat 1) und beschreiben die Karte; die berichteten Ergebnisse mit Intervallen und allen 20 Replikaten stehen im Bericht (Design A, Modul B).

| Szenario | Versorgungsgrad Ø² | ≥ 12 h ohne Essen/Wasser³ | Warten an überlasteten Orten⁴ | abgereist bis 72 h | Netz nach 24 h | Leuchttürme kippen¹ |
|---|---|---|---|---|---|---|
| K0W0H0N0M0A0S0 nur Stromausfall | 77 % | 26 % | 11,1 h | 9 % | 69 % | 0 % |
| K1W0H0N0M0A0S0 + Kälte | 77 % | 27 % | 11,2 h | 10 % | 69 % | 0 % |
| K1W1H0N0M0A0S0 + späte Warnung | 77 % | 27 % | 10,5 h | 10 % | 69 % | 0 % |
| K1W1H0N0M1A0S0 + Mobilfunk großflächig | 77 % | 28 % | 10,6 h | 9 % | 30 % | 0 % |
| K1W1H1N0M1A0S0 + Herdenverhalten | 72 % | 28 % | 14,4 h | 11 % | 30 % | 0 % |
| K1W1H1N1M1A0S0 + Hilfe schwach | 72 % | 28 % | 14,5 h | 11 % | 30 % | 0 % |
| K1W1H1N1M1A1S0 + Wasserausfall | 70 % | 33 % | 14,8 h | 11 % | 30 % | 0 % |
| K1W1H1N1M1A1S1 alles an | 70 % | 33 % | 14,8 h | 11 % | 30 % | 0 % |
| alles an + 30 % Vorsorge | 74 % | 26 % | 13,4 h | 11 % | 31 % | 0 % |
| alles an + 50 % Vorsorge | 78 % | 19 % | 12,1 h | 10 % | 32 % | 0 % |
| alles an + 80 % Vorsorge | 83 % | 9 % | 10,0 h | 9 % | 33 % | 0 % |
| alles an + 100 % Vorsorge | 88 % | 2 % | 8,3 h | 8 % | 34 % | 0 % |

¹ wie `abm.gekippt`: alle KAT-Leuchttürme zusammen 3 h am Stück über Kapazität.
² Anteil der Menschen, die zuhause versorgt sind (nicht in der Schlange, mit Essen und Wasser), Mittel über 72 h.
³ Anteil, der bis Stunde 72 mindestens einmal 12 h am Stück ohne Essen oder Wasser war (`je_luecke_lang`).
⁴ Personenstunden in Schlangen an Orten mit Last > 1, geteilt durch die Einwohnerzahl (`wartestunden_ueberlastet`, Stunden je Einwohner in 72 h).

**Was die Karte zeigt (Mittel aus 10 Läufen):**
- **Herdenverhalten treibt das Warten:** H hebt die Wartezeit von 10,6 auf 14,4 h je Einwohner und senkt den Versorgungsgrad um 5 Pp. Kälte, späte Warnung, schwache Nachbarschaftshilfe und S ändern die Kartenzahlen kaum.
- **Wasserausfall (A)** erhöht den Anteil mit langer Versorgungslücke von 28 auf 33 %.
- **Mobilfunk großflächig (M)** senkt das Netz nach 24 h von 69 auf 30 %, die Versorgung bleibt in diesen Läufen gleich.
- **Vorsorge wirkt fast linear:** Auf „alles an“ senkt Vorsorge die lange Lücke von 33 % (ohne Modul B) auf 2 % (alle Haushalte). Erst ab 80 % liegt sie unter 10 %.
- **Leuchttürme kippen in keinem V2-Szenario** (wie in Design A). Die Abreise liegt in V2 bei 9–11 % (V1: 22 %), weil die Abreise seit Nachtrag 11 je Haushalt entschieden wird und die V2-Merkmale gelten.
- **Gesättigt:** In jedem Szenario liegen 63 der 78 Orte mindestens 3 h am Stück über Kapazität, darunter alle 18 Supermärkte (Läden ohne Notstrom). Trennscharf ist die Wartezeit.

Die V1-Karte (Szenario-Leiter R0–X1, Stand Nachtrag 11) liegt in `_archiv/vor_v2_F/` und lässt sich mit `--v1` neu bauen (→ `simulation_v1.json`, `sankt_augustin_karte_v1.html`).

### Mast-Sensitivität: 38 schematische gegen 22 echte Masten (Paket 2a)

R0, gleiche Bevölkerung, je 10 Läufe mit denselben Seeds (`02_simulation_raeumlich.py --masten-vergleich` → `ergebnisse/masten_vergleich_karte.csv`, `…_differenz.csv`). Differenz = emf_1km − schematisch mit 95-%-Intervall über die gepaarten Läufe (MCSE-basiert, keine p-Werte).

| | 38 schematisch | 22 EMF (1 km) | Differenz [95-%-KI] |
|---|---|---|---|
| Menschen je Mast (Median) | 1.249 | 2.427 | |
| mit Netz nach 24 h | 42 % | 49 % | +6,9 Pp [−0,2; +14,0] |
| mit Netz im Mittel über 72 h | 33 % | 38 % | +5,3 Pp [+1,2; +9,5] |
| gewarnt nach 24 h | 94,6 % | 95,2 % | +0,6 Pp [0,0; +1,2] |
| Versorgungsgrad Ø | 76,8 % | 76,9 % | +0,0 Pp [−0,2; +0,3] |
| ≥ 12 h ohne Essen/Wasser | 26,2 % | 26,0 % | −0,1 Pp [−0,3; 0,0] |
| Warten an überlasteten Orten | 9,9 h | 9,8 h | −0,01 h [−0,15; +0,13] |

Mit weniger, größeren Masten hängt mehr am Zufall einzelner Masten: Läuft ein großer Mast, haben viele Menschen Netz. Im Mittel der 10 Läufe lag die Netzabdeckung etwas höher (bei 10 Läufen und so groben Einheiten mit Vorsicht zu lesen). Auf Warnung und Versorgung wirkt die Wahl der Masten praktisch nicht. Die Mastquelle ist für die Kernergebnisse also unkritisch.

**Einzelne Standorte (nur intern):** Mit `--masten-vergleich --intern` rechnet das Skript zusätzlich mit den einzelnen EMF-Standorten (40 wahrscheinliche bzw. 31 belegte, Voronoi je Standort). Die Punktliste ist CC BY-ND und wird nicht veröffentlicht; deshalb landen diese Läufe nur in gitignorten `*_intern`-Dateien (`st_augustin/.gitignore`). Ergebnis (R0, je 10 gepaarte Läufe gegen schematisch): Netz im Mittel +3 Pp (KI schließt 0 ein), Versorgung, lange Lücken, Warten und Abreise unverändert (alle |Δ| < 0,2 Pp bzw. 0,1 h). Eine interne Karte mit den einzelnen Standorten baut `02_simulation_raeumlich.py --masten emf_punkte --intern` und `03_karte_bauen.py --intern` (→ `sankt_augustin_karte_intern.html`, nie veröffentlichen). Alle Läufe hier mit `mast_redundanz` aus (V1-Standard).
- **Abreise (geprüft, vor Nachtrag 11):** In der ganzen Stadt reisten bis Stunde 72 rund 26 % ab, auf dem `abm.py`-Gitter mit Befragten rund 21 %. Die Differenz von 5 Punkten kommt aus der **Zusammensetzung der Bevölkerung**, nicht aus dem Raum: 2.500 zufällige synthetische Menschen auf dem Gitter reisen genauso oft ab (25 %), zufällige statt räumlicher Nachbarn oder ein einziger Mast ändern nichts (je 26 %). Treiber ist vor allem das Auto: In der synthetischen Bevölkerung leben 83 % der *Personen* in einem Haushalt mit Auto, bei den Befragten 74 % (Haushalte mit Auto sind größer). Setzt man Auto, Kinder und Heizung auf die Verteilung der Befragten, sinkt die Abreise auf 21 %. Seit Nachtrag 11 entscheidet deshalb der Haushalt (die Haushaltsvertretung wählt, alle fahren mit, ein Auto je Haushalt); R0 liegt jetzt bei 22 %.

## Grenzen (ehrlich)

- **Verhalten simuliert:** Alle Verhaltensparameter stammen aus synthetischen Daten.
- **Kapazitäten angenommen:** gleich verteilt (Apotheke/Arzt nach Typ gewichtet), keine echten Ladenflächen oder Personal. Öffnungszeiten, Nachtruhe und Lager sind einheitliche Annahmen aus `abm.py`, nicht die echten Zeiten der Orte. Welche Orte Notstrom haben, ist gezogen, nicht erhoben.
- **Keine Rückkopplung des Raums:** Die Schlangen rechnet `abm.py` je Service; welcher Ort, wird erst danach zugeordnet. Niemand meidet einen vollen Laden.
- **KAT-Leuchttürme:** Die sechs Standorte stammen von der Website der Stadt (ohne Stand). Laut Stadt sind bei einem Teilausfall nicht zwingend alle besetzt, bei Bedarf kommen mobile hinzu. Im Modell sind immer alle sechs offen, mit angenommener Kapazität.
- **Arztpraxen:** In OSM sind auch Fachpraxen (z. B. Kieferorthopädie, Radiologie) als `amenity=doctors` eingetragen. Wir behandeln alle gleich. Namen von Praxen werden in der Karte nicht gezeigt.
- **Wege:** Weglänge über das OSM-Netz, aber ohne Staus, Geschwindigkeiten, Abbiegeverbote; die Entfernung wirkt nur auf die Wahl des Ortes, nicht auf die Dauer. Die Animation zeichnet die Wege als gerade Linien. **Nächster Schritt:** Fahrzeiten und Verkehrsumlegung (z. B. Abreise-Verkehr auf der A 560, Staus an Tankstellen), etwa mit `osmnx`/`networkx` oder einem Verkehrsmodell wie SUMO.
- **Abreise:** Wohin Abreisende fahren, ist nicht modelliert; der Ortsausgang ist nur für die Animation. Niemand kauft in Siegburg, Bonn oder Niederkassel ein, niemand von dort in Sankt Augustin (Randeffekt).
- **Mobilfunk:** 22 Modellmasten am Mittelpunkt der 1-km-Zellen mit echten Standorten (BNetzA-EMF-Datenbank, Positionsunschärfe bis 80 m; die Einzelstandorte sind intern und nicht auf der Karte, keine Betreiber). Zuordnung nach Luftlinie zum nächsten Mast, ohne Sektoren, Reichweite oder Abschattung. Masten in Bonn-Beuel, Siegburg, Troisdorf und Niederkassel fehlen; Randgebiete wirken deshalb schlechter versorgt als real (Grenze L4).
- **Bevölkerung:** synthetisch (IPU an Zensus-Randsummen, Mikrozensus-Campus-File 2010 als Startwerte). Einstellungen und Vorsorge (PMT-Werte, Vorrat, Warnkanäle) kommen über einen Spender aus den *simulierten* Befragten. Nur Replikat 1 von 20 wird genutzt; die Unsicherheit der Synthese steckt nicht in den Intervallen.
- **OSM-Vollständigkeit:** Was in OSM fehlt, fehlt im Modell. Stand: Abruf am Tag des Laufs von `01_daten_holen.py`.
- **Huff-Modell:** Die Idee der Gravitationsmodelle in der Handelsgeographie geht auf Huff (1963/1964) zurück. **Quelle vor Verwendung prüfen.**

## Quellen und Lizenzen

- **Mobilfunkstandorte:** Bundesnetzagentur, EMF-Datenbank (EMF-Karte), https://www.bundesnetzagentur.de/DE/Vportal/TK/Funktechnik/EMF/start.html, Abruf 18.12.2026; eigene Zählung je 1-km-Zelle des Zensus 2022 (`bevoelkerung/daten/masten_1km.csv`). Die Punktliste selbst wird nicht veröffentlicht.
- **OpenStreetMap:** © OpenStreetMap-Mitwirkende. Daten unter der Open Database License (ODbL 1.0), https://www.openstreetmap.org/copyright. Abgerufen über die Overpass API (overpass-api.de). Die Karte ist aus diesen Daten selbst gezeichnet (keine Kacheln).
- **KAT-Leuchttürme:** Stadt Sankt Augustin, „Ausfall der Energieinfrastruktur“, https://www.sankt-augustin.de/bevoelkerungsschutz/ausfall-der-energieinfrastruktur/ (abgerufen 17.12.2026, auf der Seite kein Stand angegeben). Lage der sechs Feuerwehrhäuser aus OSM.
- **Zensus 2022:** Statistisches Bundesamt (Destatis), Bevölkerungszahl im 100-m-Gitter, Stichtag 15.05.2022, https://www.destatis.de/static/DE/zensus/gitterdaten/Zensus2022_Bevoelkerungszahl.zip. Destatis nennt für seine Geodaten die *Datenlizenz Deutschland – Namensnennung – Version 2.0*. **Ob das ausdrücklich auch für die Gitterdaten gilt, vor einer Veröffentlichung auf der Destatis-Seite prüfen.** Zellen mit wenigen Einwohnern sind aus Datenschutzgründen verändert bzw. geheim gehalten; die Summe (56.060) kann deshalb von der amtlichen Einwohnerzahl abweichen.
