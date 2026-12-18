# DISruptionMap (DLR) und unser Modell: Abgleich der Infrastruktur-Abhängigkeiten

*Stand 18.12.2026, 01 Uhr. Nur Recherche und Doku: Code, Daten und Szenarien sind unverändert (Paket 2a läuft).
Gelesen wurden der Volltext der Sci-Rep-Fassung (PMC), die arXiv-Fassung, der elib-Eintrag, die Dissertation von
M. Schneider (elib 224527, nur die Teile zu DISruptionMap und der Ausblick) und die Zenodo-Seite. Bei uns:
`report/kritis_karte_compound.md`, `report/paket_v2.md` (1.5, 2A, Start-Prompts 2b/2f), `07_abhaengigkeiten.py`,
`10_bayes_netz.py`, `abm.py` (`ABHAENGIGKEITEN`, `stromfaktor`, Notstrom/Netz-Parameter), `st_augustin/README.md`.
Markierungen: **(prüfen)** = nicht selbst belegt; **(eigene Einschätzung)** = Bewertung, keine Quelle.*

---

## Kurzfassung

1. **Was DISruptionMap ist:** ein Verfahren zur Abschätzung von Kaskaden bei KRITIS-**Diensten** im Katastrophenfall.
   Direkte Schäden kommen aus GIS-Modellen (Hochwassertiefe, Straßen-Erreichbarkeit, Trafo-Fragilität). Die indirekten
   Ausfälle kommen aus einem kleinen **Bayes-Netz**, das aus einem **Fehlerbaum** (UND/ODER-Gatter) abgeleitet ist.
   Das Netz wird für jeden Zielstandort einmal kopiert. Fallstudie: Köln, Hochwasser HQ500, 27 Krankenhäuser,
   Zielknoten „Notfallversorgung“. Ergebnis ist eine Karte mit dem Zustand je Klinik: verfügbar, unsicher oder ausgefallen.
2. **Was es nicht ist:** Es hat keine Zeitachse, keine Bevölkerung, keine Nachfrage und kein Verhalten. Es ist
   ausdrücklich nicht validiert („proof of concept“), und der Code ist nicht öffentlich (Daten „auf Anfrage“).
3. **Zenodo 18612738 gehört nicht dazu.** Der Eintrag ist *DisruptionPy* (MIT, Plasma-Disruptionen in Fusionsreaktoren).
   Nicht zitieren.
4. **Verhältnis zu uns:** DISruptionMap modelliert die **Angebotsseite** (Ist der Dienst am Ort verfügbar?). Wir
   modellieren die **Nachfrageseite** (Wer braucht ihn, wer kommt, wer bleibt unversorgt?), haben eine Zeitachse und
   Rückkopplungen, aber nur eine grobe Angebotsseite. Die Ansätze ergänzen sich. Die Grenzen, die die Autoren selbst
   nennen (Zeit, Dieselvorrat, Rückkopplungen), sind genau die Stellen, an denen ein ABM hilft.
5. **Übernehmen (klein, lohnend):** (a) `abm.ABHAENGIGKEITEN` als Fehlerbaum mit ausdrücklichen Gattern darstellen,
   (b) für KRITIS-Standorte aus 2b (Kliniken, Pflegeheime, Dialyse) einen **Zustand je Standort und Stunde** mit
   drei Klassen auf der Karte zeigen, (c) Abfrage von Ankerpunkten + Lognormal-Anpassung für unsichere Einzelwerte
   (z. B. Mast-USV bei Frost) als Spannen für Sobol/RDM, (d) in 2f ein kleines **Experten-Fehlerbaum-BN** gegen
   unser **aus dem ABM gelerntes BN** (10) stellen.
6. **Bewerbung:** Nicht als Konkurrenz und nicht als Nachbau auftreten, sondern als **Bevölkerungs- und
   Verhaltensschicht**, die an ein dienstbasiertes Abhängigkeitsmodell wie DISruptionMap anschließen kann.
   Formulierungsvorschläge in Abschnitt 7.

---

## 1. Quellenlage

| Quelle | Was es ist | Befund |
|---|---|---|
| arXiv 2410.05286 (v1, eingereicht 01.10.2024) | Preprint, *physics.soc-ph* | Volltext (HTML) gelesen. Gleicher Inhalt wie die Zeitschriftenfassung, soweit verglichen. |
| Sci Rep 15 (2025), DOI [10.1038/s41598-025-89469-0](https://doi.org/10.1038/s41598-025-89469-0) | begutachteter Artikel, Open Access | Volltext über [PMC11833130](https://pmc.ncbi.nlm.nih.gov/articles/PMC11833130) gelesen. Artikelnummer nicht notiert **(prüfen vor Zitat)**. |
| [elib.dlr.de/215481](https://elib.dlr.de/215481/) | DLR-Publikationseintrag zum Sci-Rep-Artikel (Feb. 2025) | Kein Volltext dort. Schlagwörter: critical infrastructure, cascading effects, flood risk management, Bayesian network, GIS. Damit ist es eine DLR-Veröffentlichung. |
| [Zenodo 18612738](https://zenodo.org/records/18612738) | **DisruptionPy v0.13.0** (MIT PSFC, Software, MIT-Lizenz, 11.02.2026) | **Kein Bezug** zu DISruptionMap. Weder Code noch Daten. Vermutlich eine Verwechslung über den Namen. |
| Dissertation M. Schneider, *Spatial Inference Methods for Decision Support in Disaster Risk Management*, Univ. Wuppertal, eingereicht 13.01.2026 ([elib 224527](https://elib.dlr.de/224527/1/Spatial%20inference%20methods%20for%20decision%20support%20in%20disaster%20risk%20management.pdf)) | Rahmen um drei Methoden: ERIMap, DISruptionMap („Methode II“), PrioReMap | Keine Erweiterung von DISruptionMap (gleiche Fallstudie). Im Ausblick steht, dass die Methoden einen gemeinsamen „GIS-informed BN“-Kern haben und kombinierbar sind, auch mit Variablen wie der Anwesenheit von Menschen. |
| PrioReMap (Schneider, Halekotte, Comes & Fiedrich, [arXiv 2506.18423](https://arxiv.org/abs/2506.18423), Juni 2025) | GIS-informiertes BN zur Priorisierung von Gebieten, Köln-Hochwasser | Laut Dissertation nutzt es Zensus-Bevölkerungsdaten; nicht im Detail gelesen **(prüfen)**. |

**Code und Daten:** Im Artikel steht wörtlich: *„The datasets generated during the current study are available from
the corresponding author upon request.“* Ein öffentliches Repository war nicht zu finden (Suche nach GitHub/Zenodo
mit „DISruptionMap“, 18.12.2026). Als Werkzeuge werden **pgmpy** und **geopandas** genannt, die Karte entsteht in
QGIS. pgmpy nutzen wir in `10_bayes_netz.py` auch.

---

## 2. So ist DISruptionMap gebaut

### 2.1 Ablauf (aus dem Text rekonstruiert, im Artikel nicht nummeriert)

1. Gefahr, Wirkungsmaß (hier Überflutungstiefe), **Ziel-KRITIS** (hier Krankenhäuser) und deren Standorte festlegen.
2. **Räumliche Dienstmodelle** für direkte Ausfälle bauen (GIS).
3. Das **Abhängigkeitsnetz rückwärts vom Ziel** aufbauen: „Was braucht der Dienst?“, so lange weiterfragen, bis die
   Blätter direkt von der Gefahr betroffen sind.
4. Abhängigkeiten über **Fehlerbaum-Gatter** und Expertenwissen quantifizieren.
5. Das Netz **je Zielstandort kopieren** und mit der räumlichen Evidenz füttern.
6. Ergebnis als Karte bzw. Dashboard ausgeben.

### 2.2 Knoten und Kanten

Sechs Knoten und sechs Kanten (so auch in der Dissertation):

```
Überflutungstiefe am Krankenhaus ─┬──────────────────────────────► Notfallversorgung (Ziel)
 (keine/gering/mittel/hoch)       └─► Notstrom-Aggregat ─┐                ▲   ▲
                                      Stromnetz ─────────┴─► Stromversorgung ┘   │
                                      Erreichbarkeit ────────────────────────────┘
```

Alle Knoten sind zweistufig, nur die Überflutungstiefe hat vier Stufen. Das Aggregat hängt an der Überflutungstiefe,
weil es im Gebäude steht. Die Autoren nennen ihr Vorgehen **dienstzentriert** („service-centred“). Physische,
cyber- und geografische Kopplungstypen (Rinaldi et al. 2001) werden besprochen, aber nicht getrennt modelliert.

### 2.3 Bayes-Netz und CPTs

- Der Experte gibt **je abhängigem Knoten nur eine Angabe**: UND oder ODER. Die CPT wird daraus automatisch gefüllt.
  So sinkt der Aufwand für die Erhebung stark. Das ist der methodische Kern des Artikels.
- **Stromversorgung** fällt nur aus, wenn Netz **und** Aggregat ausfallen (verfügbar = Netz ODER Aggregat).
- **Notfallversorgung** fällt sicher aus, wenn die Klinik nicht erreichbar ist **oder** der Strom fehlt. Nur wenn
  beides da ist, zählt die Überflutungstiefe: gering 0,75/0,25, mittel 0,25/0,75 (verfügbar/ausgefallen).
- **Aggregat-CPT:** keine Überflutung 1/0, gering 0,75/0,25, mittel 0,25/0,75, hoch 0/1.
- Die Gatter sind **deterministisch**. „Noisy“-Gatter werden nur als künftige Option genannt.
- **Evidenz:** hart (z. B. „nicht erreichbar“) oder **weich** als Wahrscheinlichkeitsverhältnis (Beispiel im Text:
  Stromnetz (0,8; 0,2)).

### 2.4 GIS (direkte Ausfälle)

- **Erreichbarkeit:** OSM-Straßennetz, jede Kante mit Länge und maximaler Überflutungstiefe. Eine Klinik gilt als
  erreichbar, wenn es von einem östlichen oder westlichen Quellpunkt eine Route gibt, deren Abschnitte alle unter
  **27 cm** liegen (Literaturwert für die kritische Spanne von 27–30 cm). Geroutet werden nur Rettungsfahrzeuge,
  Einbahnstraßen werden ignoriert.
- **Stromnetz:** nur der Ausfall von **Transformatorstationen**. Die Ausfallwahrscheinlichkeit kommt aus einer
  **lognormalen Fragilitätskurve**, die an von Experten genannte Ankerpunkte angepasst ist (Abfrage nach Pita et al.
  2021, zitiert nach Schneider et al. 2025; Original nicht gelesen **(prüfen)**). Die Versorgungsgebiete sind
  **Voronoi-Zellen** um die Trafos (nach Held & Williamson, **(prüfen)**). Umspannwerke und Leitungen fehlen.
- **Überflutungstiefe am Standort:** direkt aus dem Raster.
- Die räumliche Auflösung ist nicht angegeben.

### 2.5 Datenquellen

OpenStreetMap (Straßen, Kliniken, Trafostationen; Planet-Dump 2017; laut Text „nicht auf Richtigkeit und
Vollständigkeit geprüft“), die HQ500-Hochwasserkarte NRW (INSPIRE, Abruf 09.04.2024) und Expertenwissen
(Gatter, Ankerpunkte, CPT-Werte). Netzbetreiberdaten oder amtliche Krankenhausregister werden nicht genutzt.

### 2.6 Validierung

Es gibt keine. Die Fallstudie heißt ausdrücklich „proof of concept“ mit Beispieldaten. Eine Sensitivitätsanalyse
ist als künftige Arbeit genannt.

### 2.7 Zielgrößen und Ergebnisse

Je Klinik P(Notfallversorgung), P(Stromversorgung) und Erreichbarkeit, gezeigt in drei Klassen: verfügbar,
unsicher, ausgefallen. Die Schwellen zwischen den Klassen haben wir nicht gefunden **(prüfen)**. Köln: von
27 Kliniken liegen 8 im Überflutungsgebiet, 6 sind nicht erreichbar, bei 5 ist der Strom unsicher, bei 1 sicher
weg, und bei 7 fällt die Notfallversorgung ganz aus. Beispiel: Eine Klinik ist erreichbar, steht 1,12 m im Wasser,
ihr Trafo 0,55 m (14 % Ausfall), daraus folgt P(Notfallversorgung) = 23 %.

### 2.8 Grenzen laut Autoren

Die Zustände sind zweistufig und die Gatter deterministisch. Es gibt **keine Zeitachse**: Aggregate laufen nur so
lange, wie der Treibstoff reicht, und die Zeit müsste über dynamische BN kommen. Rückkopplungen fehlen, weil ein BN
kreisfrei ist. Das Ergebnis ist nur so gut wie die OSM-Daten, und Schwellen und Fragilität sind Annahmen.
**Bevölkerung, Nachfrage und Verhalten kommen nicht vor.**

---

## 3. Abgleich mit unserem Projekt

| Dimension | DISruptionMap | Unser Modell | Einordnung |
|---|---|---|---|
| **Frage** | Ist der Dienst am Standort verfügbar? | Wer bleibt wie lange unversorgt, und wo staut es sich? | Angebot gegenüber Nachfrage: ergänzend |
| **Gefahr** | Hochwasser, räumlich sehr ungleich | 72-h-Blackout im ganzen Gebiet; räumlich ungleich sind nur Masten, Wege und Einrichtungen | Unser Netz-Teil braucht keine Fragilität (Totalausfall); sie wird erst bei gestufter Wiederversorgung nötig (G15, V3) |
| **Knoten/Kanten** | 6 Knoten, Fehlerbaum je Klinik | `abm.ABHAENGIGKEITEN`: 9 Zeilen „Dienst – hängt ab von – Wirkung – Parameter“, ohne ausdrückliches Gatter | Inhaltlich gleiche Logik, aber bei uns nicht als Graph dargestellt (Ü1) |
| **Strom am Dienst** | verfügbar = Netz ODER Aggregat (statisch) | `stromfaktor`: Notstrom-Anteil × (1, solange Diesel reicht oder nachgetankt wird, sonst Rest) + (1 − Anteil) × Rest | **Gleiches Gatter, bei uns mit Zeit** (Diesel 20 h, Nachschub nur Leuchttürme) und mit Restbetrieb ohne Strom. Das ist genau die Erweiterung, die die Autoren als Ausblick nennen. Aber wir haben einen Anteil je Dienst-Topf, keinen Zustand je Standort. |
| **Weitere Kopplungen** | keine | Mobilfunk → Warnung, Notruf, Bezahlen, Telefon-Sprechstunde; Strom → Heizung, Wasserdruck; Abreise → Tanken; Verhalten (Herde, Warnung → Hinausgehen) | Wir haben mehr Kopplungen, vor allem cyber- und verhaltensbezogene. **Geografische** Kopplung fehlt beiden (bei uns G4 Feuerwehr geteilt). |
| **Bayes-Netz** | von Experten gebaut, Gatter, CPTs fest, je Standort kopiert | `10_bayes_netz.py`: Struktur von Hand + Bootstrap-BIC-Suche, CPTs **aus ABM-Läufen gelernt** (BDeu, ESS 5), 5-fache Kreuzvalidierung, Brier/AUC; **ein** Netz für die ganze Stadt | Anderer Zweck: ihres ist ein **Abhängigkeitsmodell**, unseres ein **Meta-Modell (Emulator)** über das ABM. Beide nutzen pgmpy. |
| **GIS** | OSM-Routing mit Überflutungsschwelle, Trafo-Voronoi, Raster | OSM-Fuß- und Autonetz (Dijkstra je Zensuszelle), Zensus-100-m-Gitter, Huff-Zuordnung zu 78 Orten, Masten (schematisch, echte EMF-Standorte vorbereitet) | Bei uns mehr Bevölkerungsraum, bei ihnen mehr Gefahrenraum |
| **Daten** | OSM 2017, HQ500 NRW, Experten | OSM, Zensus 2022, Mikrozensus-Campus-File 2010 (IPU), Berlin 2025/26 (Kalibrierung), BBK, EMF-Datenbank BNetzA | Wir sind breiter, aber auch nicht an Betreiberdaten angebunden |
| **Validierung** | keine („proof of concept“) | Kalibrierung an Berlin 2025 (Anlaufstelle), POM-Muster, Morris/Sobol, Puls-Test, Kreuzvalidierung des BN | Wir prüfen mehr, aber **auch nicht gegen beobachtetes Verhalten in Sankt Augustin**. Nicht überbetonen. |
| **Zielgrößen** | P(Notfallversorgung) je Klinik, drei Klassen | Versorgungsgrad, `je_luecke_lang` (≥ 12 h ohne Essen/Wasser), Servicegrad, Wartestunden je Ew., Resilienzkurve | Uns fehlt eine **standortbezogene** Zielgröße für KRITIS, ihnen eine **bevölkerungsbezogene** |
| **Gesundheit** | Kliniken sind das Ziel | eine Kinderklinik mit Gewicht 6 im Topf „Apotheke/Arzt“, Rettungsdienst ohne Ziel (K26) | Unsere größte Lücke ist genau ihr Kernthema (schon in `kritis_karte_compound.md` G1–G3) |

**Ehrlicher Punkt zu unseren Dateien:** Der Docstring von `07_abhaengigkeiten.py` und `report/report.md` nennen als
Vorbild nur PreKris („nur Projektbeschreibung“). DISruptionMap ist jetzt im Volltext gelesen und die passendere,
begutachtete Referenz für die Dienst-Abhängigkeiten. Beim nächsten Doku-Schritt (2g bzw. E) sollte sie dort
zitiert werden, ohne „nachgebaut“ zu behaupten.

---

## 4. Was wir übernehmen können

| # | Idee aus DISruptionMap | Umsetzung bei uns | Aufwand **(eigene Einschätzung)** | Paket |
|---|---|---|---|---|
| **Ü1** | **Fehlerbaum** mit UND/ODER-Gattern statt Prosa | In `ABHAENGIGKEITEN` die Felder `eltern` und `gatter` ergänzen (z. B. *Tankstelle verfügbar = Strom UND Zapfsäule; Strom = Netz ODER (Notstrom UND Diesel)*); daraus eine Abbildung „Abhängigkeitsbaum“ in 07 bzw. im Paper. Am Rechenweg ändert sich nichts. | 1–2 h | 2b (Code) oder 2g (nur Abbildung) |
| **Ü2** | **Zielorientierter Aufbau** („Was braucht der Dienst?“, rückwärts vom Ziel) | Für die neuen Ziel-KRITIS aus 2b (Kliniken + Randknoten Siegburg/Bonn, Pflegeheime, Dialyse) je einen kleinen Baum festlegen, bevor gerechnet wird. Beispiel Pflegeheim: *Wärme = Heizung ODER Wärmestube erreichbar; Heizung = Strom; Strom = Netz ODER (Notstrom UND Diesel)*. Die Gatter und Annahmen kommen in `szenario.json` (mit Begründung, wie bisher). | 2–3 h Doku, Rechnung in 2b | 2b |
| **Ü3** | **Zustand je Standort in drei Klassen** auf der Karte | Für jeden KRITIS-Standort je Stunde einen Status *verfügbar / eingeschränkt / ausgefallen* aus Strom, Diesel, Netz und Auslastung. Anders als bei ihnen **mit Zeitachse**. Klassengrenzen setzen wir selbst und schreiben sie auf. | 3–4 h (F) | 2b (Daten), 2f (Karte V2) |
| **Ü4** | **Abfrage über Ankerpunkte + Lognormal-Anpassung** für unsichere Werte | Für Größen ohne Daten (Mast-USV-Pufferzeit bei Frost, Notstrom-Laufzeit in Pflegeheimen, Anteil Heime mit Aggregat) nicht einen Punktwert setzen, sondern 2–3 Ankerpunkte („sicher ausgefallen nach … h“) und daraus eine Verteilung. Die geht als Spanne in Sobol/RDM. Ohne echte Experten bleibt es eine Annahme, aber eine nachvollziehbare. Falls möglich: Ankerpunkte im Gespräch mit Feuerwehr/Stadt erfragen. | 2 h je Größe | 2b (Werte), 2f (Spannen) |
| **Ü5** | **Weiche Evidenz** | In 10 Szenario-Knoten auch als Wahrscheinlichkeit eingeben (z. B. „Mobilfunk zu 70 % gestuft“) statt nur ja/nein. pgmpy kennt „virtual evidence“ **(prüfen, welche Version)**. Für das Lagebild (08/10) ist das realistischer. | 1–2 h | 2f (G) |
| **Ü6** | **Experten-BN gegen gelerntes BN** | In 2f ein kleines Fehlerbaum-BN nach DISruptionMap-Art für *„Versorgung am Leuchtturm/Klinik verfügbar“* bauen und gegen das Verhalten im ABM bzw. das gelernte BN aus 10 prüfen: Stimmen die deterministischen Gatter mit dem, was im ABM passiert? Wo nicht, liegt es meist an Nachfrage oder Verhalten. Das ist ein **eigener, kleiner Beitrag**, der beide Ansätze verbindet. | 4–6 h | 2f (G + C) |

**Nicht übernehmen:** Trafo-Fragilität und Überflutungsrouting passen nicht zum flächigen Blackout. Voronoi-Gebiete um
Ortsnetzstationen wären erst bei gestufter Wiederversorgung (G15, V3) sinnvoll. Ob OSM die Stationen in Sankt Augustin
vollständig kennt, ist offen **(prüfen)**.

---

## 5. Wo sich die Ansätze ergänzen

**Infrastruktur fällt aus ≠ Mensch ist unversorgt.** DISruptionMap sagt, *ob* ein Dienst verfügbar ist. Ob daraus
eine Versorgungslücke wird, hängt von Vorsorge, Warnung, Mobilität, Netz und Verhalten ab. Genau das rechnet das ABM.
Unser Befund nach der Kalibrierung zeigt das: Die Anlaufstelle kippt nicht. Der Engpass ist die Versorgung, und den
treiben vor allem Vorsorge (D1) und die Herde (B3), nicht nur die Technik.

| DISruptionMap liefert | Unser ABM liefert | Gemeinsam möglich |
|---|---|---|
| Status je Standort (Angebot) | Nachfrage je Standort und Stunde (Huff, Wartende) | **Auslastung = Nachfrage / verfügbare Kapazität je Standort** |
| statische Gatter | Zeit: Diesel, Nachschub, Netzkurve, Kältewelle ab 36 h | ein zeitlicher Fehlerbaum je Stunde (das „dynamische BN“ aus ihrem Ausblick, hier durch Simulation statt DBN gelöst) |
| kreisfrei | Rückkopplungen: Schlange → Herde → mehr Schlange, Warnung → Hinausgehen, Abreise → Tanken | Kreise bleiben im ABM, das BN fasst nur die Ergebnisse zusammen |
| kein Mensch im Modell | 56.060 synthetische Personen mit Pflege, Heizart, Auto, Radio, Vorsorge | Ziel „Menschen in Pflegeheimen ohne Wärme > x h“ statt nur „Heim ohne Strom“ |
| Expertenwissen, keine Validierung | Kalibrierung, Muster, Sensitivität | Gatter der Experten am ABM-Verhalten prüfen (Ü6) |

Schneiders Dissertation sieht diese Richtung selbst vor: Die Methoden teilen einen BN-Kern und lassen sich mit
Variablen wie der *Anwesenheit von Menschen* kombinieren. Unser Angebot ist, wie diese Variablen aus einer
Bevölkerungssimulation kommen können. **(eigene Einschätzung)**

**Schnittstelle, falls man koppeln wollte** (nur Konzept, nichts beauftragt): Je Standort und Stunde eine Tabelle
`standort_id, stunde, p_strom, p_erreichbar, kapazitaet_faktor`. Das ABM liest sie statt eines Anteils je Dienst-Topf.
Zurück geht `nachfrage, wartende, unversorgte_ew` je Standort. Das passt zu unserem Aufbau, weil die Karte die Last schon
je Ort auswertet (`st_augustin/02_simulation_raeumlich.py`). Allerdings geschieht das bisher **nachgelagert** (niemand
weicht aus). Eine echte Kapazität je Ort im ABM wäre ein größerer Umbau und gehört nicht in 2b.

---

## 6. Konkret in Paket 2b und 2f

**2b (Netzwerk + KRITIS/Winter), ohne den Umfang zu vergrößern:**

- **F (KRITIS-Daten):** Für G1/G2/G5 je Standort ein *Abhängigkeitsprofil* anlegen: Notstrom ja/nein/unbekannt,
  Diesel-Stunden, Heizart, erreichbar über welche Wege. Gatter nach Ü2. Quelle und Unsicherheit wie im
  Annahmen-Register.
- **C (abm.py):** `ABHAENGIGKEITEN` um `eltern`/`gatter` ergänzen (Ü1). Die neuen KRITIS-Dienste (Klinik-Randknoten,
  Pflegeheim-Wärme, Dialyse-Frist) über dasselbe Muster wie `stromfaktor` ansetzen, damit alles einer Logik folgt.
  Winter-Kopplung S als **zeitabhängiges Gatter** schreiben (Mast-USV-Puffer bei Frost kürzer).
- **G4 Feuerwehr geteilt:** Das ist die geografische Kopplung, die DISruptionMap auch nicht hat. Im Paper so benennen.
- **Abnahme 2b ergänzen:** eine Abbildung „Abhängigkeitsbaum“ (aus den Daten erzeugt, nicht gezeichnet).

**2f (Erkundung + Validierung):**

- **Karte V2 (F):** Status je KRITIS-Standort und Stunde in drei Klassen (Ü3), neben der Nachfrage.
- **G (10 auf V2):** weiche Evidenz (Ü5); Vergleich Experten-Fehlerbaum gegen gelerntes BN (Ü6).
- **Validierung:** die Ankerpunkt-Verteilungen (Ü4) als Spannen in Emulator-Sobol und RDM. Im Text den Unterschied
  „Kalibrierung an Berlin“ gegen „Validierung“ wie bisher sauber halten.
- **2g/E (Doku):** DISruptionMap in 07-Docstring, Report und ODD zitieren; Kopplungstypen nach Rinaldi tabellieren.

---

## 7. Positionierung in der Bewerbung

**Grundhaltung:** Respekt vor der Methode und klar unterscheiden. DISruptionMap ist ein schlankes Werkzeug für die
Einsatzplanung bei räumlich ungleichen Gefahren. Unser Projekt fragt etwas anderes: Was passiert mit den Menschen,
wenn die Dienste ausfallen? Also **kein Nachbau, sondern die Bevölkerungsseite dazu.**

**Formulierungsvorschlag Anschreiben (1–2 Sätze):**
> „Die Abhängigkeiten der Versorgungsdienste von Strom, Notstrom und Mobilfunk habe ich dienstbasiert modelliert,
> ähnlich wie DISruptionMap (Schneider et al., 2025), und um eine Zeitachse und eine synthetische Bevölkerung
> ergänzt. So lässt sich zeigen, wann aus einem Dienstausfall eine Versorgungslücke für Menschen wird und welche
> Hebel (Vorsorge, Warnung, Notstrom) das verhindern.“

**Für das Gespräch (Stichpunkte):**
- „DISruptionMap beantwortet, *ob* eine Klinik arbeiten kann. Mein ABM beantwortet, *wer* dann unversorgt bleibt.
  Die Kopplung wäre eine Tabelle je Standort und Stunde.“
- „Den Ausblick im Artikel (Zeit, Dieselvorrat, Rückkopplungen) löse ich in der Simulation statt im dynamischen BN.
  Das BN nutze ich als Meta-Modell über die Läufe.“
- „Ich würde gern prüfen, ob Experten-Gatter und simuliertes Verhalten übereinstimmen“ (Ü6). Das ist eine konkrete
  Idee für eine Zusammenarbeit.
- Gesundheit offen ansprechen: „Kliniken und Pflegeheime sind bei mir noch die dünnste Stelle. Genau da ist Ihre
  Methode stark.“

**Vermeiden:**
- „DISruptionMap kann X nicht.“ Besser: „Die Autoren nennen als nächsten Schritt …“
- Validierung überbetonen. Beide Modelle sind nicht gegen beobachtetes Verhalten vor Ort geprüft.
- „Digitaler Zwilling“ (unser README sagt zu Recht: räumlich verankertes ABM).
- Zenodo 18612738 oder eine Code-Quelle für DISruptionMap nennen. Es gibt keine öffentliche.
- Institutszugehörigkeit der Autoren und die Artikelnummer ohne Prüfung nennen **(prüfen)**.

---

## 8. Offene Punkte

- Artikelnummer der Sci-Rep-Fassung und die Klassengrenzen „verfügbar/unsicher/ausgefallen“ nachsehen.
- Pita et al. (2021) und Held & Williamson im Original prüfen, falls wir sie zitieren.
- pgmpy-Version auf weiche/virtuelle Evidenz prüfen (Ü5).
- Entscheidung Marvin: Sollen Ü1–Ü3 in 2b und Ü4–Ü6 in 2f aufgenommen werden? Nichts davon ist beauftragt.

## Quellen

- Schneider, M., Halekotte, L., Mentges, A., & Fiedrich, F. (2025). Dependent Infrastructure Service Disruption Mapping
  (DISruptionMap): A method to assess cascading service disruptions in disaster scenarios. *Scientific Reports, 15*.
  https://doi.org/10.1038/s41598-025-89469-0 · Volltext: https://pmc.ncbi.nlm.nih.gov/articles/PMC11833130 ·
  Preprint: https://arxiv.org/abs/2410.05286 · DLR elib: https://elib.dlr.de/215481/
- Schneider, M. T. (2026). *Spatial Inference Methods for Decision Support in Disaster Risk Management* (Dissertation,
  Bergische Universität Wuppertal). https://elib.dlr.de/224527/
- Schneider, M., Halekotte, L., Comes, T., & Fiedrich, F. (2025). A Method for Rapid Area Prioritisation in Flood
  Disaster Response (PrioReMap). arXiv: https://arxiv.org/abs/2506.18423
- Schneider, M., Halekotte, L., Comes, T., Lichte, D., & Fiedrich, F. (2025). ERIMap. *Reliability Engineering &
  System Safety, 255*. https://doi.org/10.1016/j.ress.2024.110640 (bereits in `report/bayes_netz_leitfaden.md`)
- Rinaldi, S. M., Peerenboom, J. P., & Kelly, T. K. (2001). *IEEE Control Systems, 21*(6), 11–25.
  https://doi.org/10.1109/37.969131
- Zur Abgrenzung: Zenodo 10.5281/zenodo.18612738 = DisruptionPy (MIT PSFC), **nicht** DISruptionMap.
