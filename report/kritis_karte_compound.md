# KRITIS auf der Karte und Compound-Effekt – Recherche und Bewertung

Stand: 17.12.2026, ca. 23:55 Uhr. **Nur Dokumentation.** An Code, Karte und Daten wurde nichts geändert.
Gelesen: `st_augustin/01–04`, `st_augustin/daten/geodaten.json`, `abm.py` (ABHAENGIGKEITEN, Rettungsdienst, Heizung),
`daten/szenario.json`, `report/annahmen_register.md`, `report/ketten_pruefung.md`, `report/review_3_logik.md`,
`bevoelkerung/merkmale.py` und `bevoelkerung/daten/zensus_zellen.csv`, `ergebnisse/compound_effekt.csv` und
`ergebnisse/faktoriell_effekte.csv` (**Stand 22:25, also vor Cs neuem Endlauf**; Vorzeichen nach dem Endlauf prüfen).

Quellen: Alle DOIs unten wurden am 17.12. über Crossref oder die Verlagsseite geprüft (Titel, Jahr, Band stimmen).
Was nicht sicher belegt ist, steht als **(prüfen)** oder **(unsicher)** im Text.

---

## Kurzfassung

1. **Die Karte bildet die Versorgungsseite gut ab, die KRITIS-Seite nur zum Teil.** Abgebildet sind Strom (als
   totaler Ausfall), Notstrom mit Diesel-Kaskade, Mobilfunk je Mast, Warnkanäle, Wasser nach Stockwerk, Heizung
   (räumlich aus Zensus 2022), Bargeld, Rettungsdienst als Kapazität, sechs KAT-Leuchttürme, 72 Versorgungsorte
   aus OSM. Das deckt nach BBK/BSI die Sektoren Energie, Wasser (teilweise), Ernährung, IT/TK (Mobilfunk),
   Gesundheit (teilweise), Finanzen (Bargeld) und Staat/Verwaltung (Leuchttürme) ab.
2. **Drei Lücken sind für einen 72-h-Winter-Blackout wirklich wichtig** (Nutzen hoch, Daten vorhanden):
   (a) **Pflegeheime und ambulant Gepflegte**, (b) **Krankenhaus richtig abbilden** (die einzige Klinik in
   Sankt Augustin ist die Asklepios *Kinder*klinik; Erwachsene müssen nach Siegburg/Bonn), (c) **Feuerwehr als
   geteilte Ressource** (dieselben Kräfte besetzen Leuchttürme und fahren Einsätze). Dialyse und Abwasser sind
   die nächsten Kandidaten. Alles andere (BOS-Funk, Bahn, Banken, Umspannwerke) ist eher Kartenkontext.
3. **Der leicht negative Compound-Überschuss ist akzeptabel und plausibel** – die Literatur verlangt keine
   Aufschaukelung, und sub-additive („antagonistische“) Kombinationen sind in Mehrfach-Stressor-Studien häufig.
   **Aber:** Er ist im Moment vor allem eine Folge davon, dass die Kälte im Modell kaum an die Versorgung
   gekoppelt ist und die späte Warnung den Herdeneffekt bremst. Mehrere real belegte Winter-Kopplungen fehlen
   (Kälte → Akkus/Mast-USV, Kälte → Wasserleitungen, Kälte → Feuerwehr-Einsätze, Kälte → Pflegebedürftige).
   Der Befund ist damit **ein Ergebnis unter den modellierten Kopplungen**, nicht eine Eigenschaft von
   Blackouts. So sollte es im Paper stehen (Formulierungsvorschlag in Abschnitt 2.6).

---

## 1. KRITIS auf der Karte

### 1.1 Was Karte und Modell heute abbilden

| Element | Wo | Wie | Bewertung |
|---|---|---|---|
| Stromausfall | `szenario.json` | ganzes Gebiet, 72 h, ab 6 Uhr | passend; Netz-Topologie ist bei Totalausfall egal (s. 1.2) |
| Notstrom + Diesel | `notstrom` | Anteil je Service (Laden 8 %, Tanke 2 %, Apotheke/Arzt 5 %, Leuchtturm 100 %), Diesel 20 h, Nachschub nur Leuchttürme | gut; „Woher kommt der Diesel?“ offen (Ketten-Prüfung B19) |
| Mobilfunk | `netz`, Karte | gestufte Verfügbarkeit (Berlin 2025/26), schematisch 1 Mast je 1-km-Zelle | Mechanik gut, **Mastorte schematisch** |
| Warnung | `sirene`, Lautsprecher, Radio, App | Kanäle mit Netz- bzw. Batteriebedingung | gut |
| Wasser | `wasser` | Druckverlust nach Stockwerk, 5–15 %, Ausgabe am Leuchtturm | gut; **Abwasser fehlt** (Register 1.5 „Lücke“) |
| Heizung | `bevoelkerung/merkmale.py` | Heizungsart + Energieträger je 100-m-Zelle aus Zensus 2022, Auskühlung nach Baujahr | **sehr gut** – schon räumlich belegt (Sankt Augustin: ca. 78 % Zentral-, 10 % Fernheizung, 3 % Einzelöfen; Energieträger ca. 72 % Gas, 12 % Öl, 10 % Fernwärme; Gebäudezählung, CKM-gerundet) |
| Bargeld/Bezahlen | `bargeld` | Geldautomaten aus, Karte nur mit Mast | gut, ohne Ortsbezug (reicht) |
| Versorgungsorte | OSM | 18 Supermärkte, 10 Tankstellen, 13 Apotheken, 30 Arztpraxen, 1 Krankenhaus | gut; Krankenhaus s. Lücke G1 |
| KAT-Leuchttürme | Stadt Sankt Augustin + OSM | 6 Feuerwehrhäuser, Kapazität 4 Kräfte, Wärmestube, Notruf, Wasser | gut |
| Rettungsdienst | `abm.py` | Kapazität 0,5 Einsätze/h je 2.500 Ew., ohne Ort | fehlt räumlich, Ziel-Klinik fehlt (Ketten-Prüfung K26) |
| Straßen, Bahn, Sieg | OSM | Wege-Netz für Fuß/Auto | gut; Bahn nur als Linie |

Abgebildete **Kopplungstypen nach Rinaldi et al. (2001)**: *physisch* (Strom → Service, Strom → Heizung,
Strom → Wasserdruck), *cyber* (Mobilfunk → Bezahlen, Warnung, Notruf, Telefonsprechstunde), *logisch*
(Verhalten: Warnung → Hinausgehen, Herde, Abreise → Tanken). **Geografische** Kopplungen (mehrere Dienste am
selben Ort, z. B. Feuerwehrhaus = Leuchtturm = Einsatzwache) fehlen bisher.

### 1.2 Best Practice in der Forschung

**Sektoren.** Das KRITIS-Dachgesetz (Bundesrat-Zustimmung 6.3.2026, setzt die EU-CER-Richtlinie um) nennt zehn
Sektoren, u. a. Energie, Wasser, Ernährung, Gesundheit, Transport und Verkehr
([beck-aktuell, 6.3.2026](https://www.beck-aktuell.de/heute-im-recht/rechtspolitik-gesetzgebung/kritis-dachgesetz-bundesrat-zustimmung-kritik-entschliessung-2026-03-06)).
Die volle Liste mit Schwellenwerten steht im Gesetz bzw. der BSI-KritisV **(Wortlaut prüfen, bevor es im Paper steht)**.
Für ein Bevölkerungsmodell zählt nicht die Betreiber-Schwelle, sondern welche *Dienstleistung* die Menschen
in 72 h erreicht.

**Abhängigkeiten.** Der Standard ist Rinaldi, Peerenboom & Kelly (2001) mit vier Kopplungstypen (physisch,
cyber, geografisch, logisch) und den Begriffen Kaskade, Eskalation, gemeinsame Ursache.
DOI [10.1109/37.969131](https://doi.org/10.1109/37.969131).
Ouyang (2014) ordnet die Modelle in Klassen: empirisch, agentenbasiert, Systemdynamik, ökonomisch
(Input-Output), netzwerkbasiert (Topologie/Fluss) und weitere; DOI
[10.1016/j.ress.2013.06.040](https://doi.org/10.1016/j.ress.2013.06.040). Unser Modell ist eine Mischung aus
agentenbasiert (Bevölkerung) und Dienst-Abhängigkeitsmodell. Das ist für die Frage „Was erreicht die
Bevölkerung?“ die passende Klasse. Die Input-Output-Variante (Haimes & Jiang 2001, DOI
[10.1061/(ASCE)1076-0342(2001)7:1(1)](https://doi.org/10.1061/(ASCE)1076-0342(2001)7:1(1))) und
Netzwerk-Kaskaden (Buldyrev et al. 2010, DOI [10.1038/nature08932](https://doi.org/10.1038/nature08932);
Dueñas-Osorio & Vemuru 2009, DOI [10.1016/j.strusafe.2008.06.007](https://doi.org/10.1016/j.strusafe.2008.06.007))
zielen auf das Ausbreiten eines Teilausfalls. **Bei einem flächigen Totalausfall ist die Netz-Topologie selbst
nicht mehr die Frage**, sondern die Autarkiezeit jeder Einrichtung (Notstrom, Batterie, Diesel). Hines et al.
(2010) warnen außerdem, dass rein topologische Netzmodelle die Verwundbarkeit von Stromnetzen falsch einschätzen
(DOI [10.1063/1.3489887](https://doi.org/10.1063/1.3489887)). Umspannwerke auf der Karte bringen darum nur etwas,
wenn man den **gestuften Netzwiederaufbau** modelliert.
Eusgeld et al. (2011) empfehlen für gekoppelte Systeme ein „System-of-Systems“-Vorgehen mit getrennten
Teilmodellen und klaren Schnittstellen (DOI [10.1016/j.ress.2010.12.010](https://doi.org/10.1016/j.ress.2010.12.010)) –
genau das tut `abm.simuliere()` + Karte bereits.

**DLR-Institut für den Schutz terrestrischer Infrastrukturen (Sankt Augustin).** Am nächsten an unserem Modell ist
**DISruptionMap** (Schneider, Halekotte, Mentges & Fiedrich 2025, *Scientific Reports* 15; DOI
[10.1038/s41598-025-89469-0](https://doi.org/10.1038/s41598-025-89469-0)): GIS-Modell für direkte Ausfälle plus
**Bayes-Netz der Dienst-Abhängigkeiten** für Kaskaden; die bedingten Wahrscheinlichkeiten kommen aus einem
Fehlerbaum (UND/ODER-Gatter). Fallstudie: Köln, 500-jährliches Hochwasser, **Krankenhäuser als Ziel-Infrastruktur**
([arXiv-Fassung](https://arxiv.org/html/2410.05286v1)). Daraus folgen zwei Dinge für uns: (1) Die Darstellung
„Dienst → hängt ab von → Wirkung“ in `abm.ABHAENGIGKEITEN` ist anschlussfähig und sollte im Paper als Fehlerbaum
bzw. Abhängigkeitsgraph gezeigt werden. (2) Das Institut schaut auf **Gesundheitseinrichtungen als Ziel** –
dort ist unsere Karte am dünnsten.
Weitere DLR-Arbeiten mit Bezug: Lichte, Sill Torres & Engler (2022), Rahmen für operatives
Resilienzmanagement, DOI [10.3390/infrastructures7050070](https://doi.org/10.3390/infrastructures7050070);
Mentges et al. (2023), Resilienz-Glossar für KRITIS, DOI
[10.1016/j.ijdrr.2023.103893](https://doi.org/10.1016/j.ijdrr.2023.103893); Halekotte, Mentges & Lichte (2025):
Resilienz als *Fähigkeit* verstehen, und dafür **mehrere Leistungskurven unter verschiedenen Störungen** zeigen,
nicht eine; DOI [10.1016/j.ijdrr.2025.105265](https://doi.org/10.1016/j.ijdrr.2025.105265). Das stützt unser
Szenario-Set (R0/B/C/D) ausdrücklich.

**TAB-Gutachten.** Petermann, Bradke, Lüllmann, Poetzsch & Riehm (2011): *Was bei einem Blackout geschieht*
(TAB, BT-Drs. 17/5672; engl. Fassung DOI [10.5445/IR/1000103292](https://doi.org/10.5445/IR/1000103292)).
Es geht Sektor für Sektor durch: Informationstechnik und Telekommunikation, Transport und Verkehr, Wasser und
Abwasser, Lebensmittel, Gesundheitswesen, Finanzdienstleistungen, Gefängnisse, Bevölkerungsschutz. Für das
Gesundheitswesen beschreibt es den Zusammenbruch binnen Tagen, besonders bei Pflege, Dialyse und häuslicher
Versorgung **(genaue Seitenangaben beim Zitieren prüfen)**. Unser Modell deckt diese Liste bis auf Abwasser,
Pflege und Dialyse ab.

**Gesundheitsfolgen (Empirie).** Casey et al. (2020) fassen zusammen, dass Stromausfälle vor allem über
stromabhängige Medizingeräte, Kälte/Hitze, CO-Vergiftungen und unterbrochene Versorgung schaden; DOI
[10.1007/s40572-020-00295-0](https://doi.org/10.1007/s40572-020-00295-0). New York 2003: erhöhte Sterblichkeit
während des Blackouts (Anderson & Bell 2012, DOI [10.1097/EDE.0b013e318245c61c](https://doi.org/10.1097/EDE.0b013e318245c61c)).
Pflegeheime in Florida nach Hurrikan Irma: mit Stromausfall höhere Sterblichkeit nach 7 Tagen (OR 1,25;
95-%-KI 1,05–1,48) und 30 Tagen (OR 1,12) (Skarha et al. 2021, *JAMA Health Forum* 2(11) e213900, DOI
[10.1001/jamahealthforum.2021.3900](https://doi.org/10.1001/jamahealthforum.2021.3900)). Dialyse nach Katrina
und Sandy: verpasste Sitzungen vor allem wegen geschlossener Zentren und Transport; ≥ 3 verpasste Sitzungen
erhöhten Krankenhausaufnahmen (Davis & Kopp 2015, Editorial mit Übersicht, DOI
[10.2215/CJN.07340715](https://doi.org/10.2215/CJN.07340715)).

**BOS-Digitalfunk.** Die Bundesregierung schreibt (BT-Drs. 21/4937 vom 24.3.2026), die für die Grundversorgung
nötigen TETRA-Basisstationen seien „gehärtet“, orientiert an der 72-h-Empfehlung des BBK
([PDF](https://dserver.bundestag.de/btd/21/049/2104937.pdf)). Standorte sind nicht öffentlich und sollten auch
nicht auf eine öffentliche Karte.

### 1.3 Was fehlt – Liste für Sankt Augustin

Aufwand: **S** = nur Kartenebene aus OSM, < 1 h, ändert keine Zahl · **M** = Ebene + kleine ABM-Kopplung,
2–4 h, neu rechnen · **L** = neuer Dienst mit Warteschlange oder neue Personengruppe, ≥ 1 Tag.
Nutzen bezieht sich auf die Kernaussagen (Versorgungs- und Schutzlücke) und auf die Glaubwürdigkeit gegenüber
dem DLR.

| # | Element | Daten (öffentlich) | Nutzen | Aufwand | Empfehlung |
|---|---|---|---|---|---|
| **G1** | **Krankenhaus richtig** | OSM `amenity=hospital`; Deutsches Krankenhausverzeichnis / G-BA-Qualitätsberichte (Betten, Notfallstufe). In Sankt Augustin nur die **Asklepios Kinderklinik**; Erwachsenen-Notaufnahme z. B. Helios Klinikum Siegburg (Lage per OSM prüfen) | **hoch**: heute zieht die Kinderklinik mit Gewicht 6 alle „Arzt“-Fälle an; Rettungsdienst endet ohne Ziel (K26) | M | Kinderklinik nur für Kinder, 1–2 Kliniken außerhalb als Randknoten mit Fahrzeit; Rettungsdienst fährt dorthin |
| **G2** | **Pflegeheime** | OSM `amenity=nursing_home` bzw. `social_facility=nursing_home` (Vollständigkeit prüfen); Heimaufsicht Rhein-Sieg-Kreis / Pflegeportale; Plätze aus Pflegestatistik (Destatis) | **hoch**: größte Risikogruppe bei Kälte (Skarha 2021); keine Notstrompflicht wie bei Kliniken **(prüfen)**; bindet Rettungsdienst und Feuerwehr | M | als eigene Orte mit Bewohnerzahl, Notstrom ja/nein als Annahme, Auskühlung → Akutfälle |
| **G3** | **Ambulant Gepflegte / stromabhängige Geräte** (Heimbeatmung, Sauerstoff, Pumpen) | keine Ortsdaten (Datenschutz); Zahl über Pflegestatistik und Literatur schätzen; Merkmal `pflege` gibt es schon in der Bevölkerung | **hoch** für Akutfälle; passt zu V2 (Pflegekanten im Netz) | M | als Personenmerkmal mit Geräte-Akku, kein Kartenpunkt |
| **G4** | **Feuerwehr als geteilte Ressource** | Feuerwehrhäuser schon auf der Karte (= Leuchttürme) | **hoch** für Compound: gleiche Kräfte für Leuchtturm, Brände/CO, Rettungshilfe (geografische Kopplung nach Rinaldi) | M | Einsatzaufkommen steigt mit Kälte/Kerzen; Kräfte fehlen dann am Leuchtturm |
| **G5** | **Dialyse** | OSM `healthcare=dialysis` (lückenhaft); Standortlisten der Träger (KfH, PHV, privat); Patientenzahl je Ew. aus Literatur | mittel: kleine Gruppe, aber harte 48–72-h-Frist und Transportbedarf | M | ein Dialyseort (falls vorhanden) mit Notstrom-Annahme; Patienten als Akutfälle nach 48–72 h ohne Dialyse |
| **G6** | **Abwasser / Hebeanlagen** | OSM `man_made=wastewater_plant`, `man_made=pumping_station` (+ `substance=sewage`, lückenhaft); Kellerhebeanlagen nicht kartiert | mittel: Toiletten in tiefen Lagen, Hygiene; TAB und DRK nennen es | M | als Gebäude-/Zellmerkmal (Höhe, Keller) statt Punkte; Register-Lücke schließen |
| **G7** | **Mobilfunkmasten echt** | OSM `man_made=mast/tower` + `communication:mobile_phone`; BNetzA EMF-Datenbank (Standorte mit Standortbescheinigung; **Nutzungsbedingungen für Export prüfen**) | mittel: ersetzt das schematische 1-km-Raster; macht räumliche Funklöcher echt | M | nur Standorte, Pufferzeit bleibt Annahme; Datenquelle sauber lizenzieren |
| **G8** | **Wasserwerk / Hochbehälter** | OSM `man_made=water_works`, `water_tower`, `reservoir_covered`; Versorger (Wahnbachtalsperrenverband, örtlicher Verteiler – **prüfen**) | niedrig–mittel: Wasser bleibt nach Berlin/Köpenick meist; Wert beim Versorger erfragen wäre besser als Punkte | S | Kontextebene + Satz im Register |
| **G9** | **Notunterkünfte/Wärmeorte** (Schulen, Turnhallen, Rathaus) | OSM `amenity=school`, `townhall`, `community_centre`; Notfallplan der Stadt | mittel: Wärmestube heute nur am Leuchtturm | S–M | Kontext; als Szenario-Hebel „zusätzliche Wärmeorte“ |
| G10 | Tankstellen | schon da (10) | – | – | Diesel-Nachschub für Leuchttürme an Schwerpunkttankstellen koppeln (B19) |
| G11 | Bahn/ÖPNV | OSM `railway=station/halt/tram_stop` (S-Bahn Siegstrecke, Stadtbahn 66) | niedrig: elektrischer Verkehr steht ab Minute 0; wichtig nur für Gestrandete zu Beginn und Bus-Shuttle | S | Kontextebene, Satz „steht sofort“ |
| G12 | Banken/Geldautomaten | OSM `amenity=bank/atm` | niedrig: Wirkung ist schon über `bargeld` drin | S | Kontextebene „alle aus“ |
| G13 | Polizei | OSM `amenity=police` | niedrig | S | Kontext |
| G14 | BOS-Funk | nicht öffentlich | niedrig (gehärtet, Drs. 21/4937) | – | **nicht kartieren**, nur Annahme im Text |
| G15 | Umspannwerke, Netzwiederaufbau | OSM `power=substation` | niedrig bei 72-h-Totalausfall; hoch nur bei gestufter Wiederversorgung | L | erst in V3 |
| G16 | Fernwärme | schon über Zensus (10 % Fernheizung); Heizwerk-Notstrom unbekannt | niedrig | S | Satz im Register |

**Grenzen der Gemeinde.** Kliniken, Dialyse und große Tankstellen liegen teils in Siegburg oder Bonn. Die
Annahme „geschlossene Gemeinde“ (`02_simulation_raeumlich.py`) ist für Einkaufen vertretbar, für Gesundheit
nicht. Best Practice: wenige **Randknoten** mit Fahrzeit statt einer harten Grenze.

**Kartenpunkte ohne Wirkung kennzeichnen.** Eine Ebene, die im Modell nichts tut, sollte in der Legende als
„nur Orientierung“ stehen. Sonst sieht es so aus, als wäre z. B. das Wasserwerk modelliert.

### 1.4 Empfehlung (Reihenfolge)

1. **Paket „Gesundheit“ (G1 + G2 + G3), ca. 1 Tag:** größter Gewinn an Realismus und genau der Fokus von
   DISruptionMap. Schließt gleichzeitig Ketten-Prüfung K26.
2. **G4 Feuerwehr geteilt, ca. 3 h:** schafft die fehlende geografische Kopplung und ist der wichtigste Test für
   den Compound-Befund (Abschnitt 2.5).
3. **S-Ebenen (G8, G9, G11–G13), zusammen ca. 1–2 h:** nur Karte, mit Kennzeichnung „Orientierung“.
4. **G5 Dialyse, G6 Abwasser, G7 Masten:** wenn Zeit bleibt; G7 erst nach Klärung der Nutzungsbedingungen.

Bis dahin reicht für die Bewerbung ein ehrlicher Satz: „Abgebildet sind die Dienste, die die Bevölkerung in
72 h direkt erreicht; Pflege, Dialyse und Abwasser sind noch nicht modelliert.“

---

## 2. Compound-Effekt

### 2.1 Was unser 2⁴-Design zeigt (Stand 22:25)

Compound-Überschuss = (C3 − R0) − Σ(Bᵢ − R0), 20 gepaarte Läufe je Zelle, 95-%-Bootstrap:

| Maß | Summe Einzeleffekte | C3 − R0 | Überschuss | 95-%-KI | relativ |
|---|---|---|---|---|---|
| Versorgungsverlust (h) | 4,21 | 3,47 | −0,75 | −0,99 bis −0,51 | −18 % |
| Anteil ≥ 12 h unversorgt | 0,0065 | 0,0037 | −0,003 | −0,005 bis −0,001 | −43 % (absolut winzig) |
| Schutzverlust (h) | 8,03 | 7,93 | −0,10 | −0,13 bis −0,07 | −1 % |
| Wartestunden überlastet je Ew. | 4,90 | 4,21 | −0,68 | −0,96 bis −0,41 | −14 % |

Woher das kommt (aus `faktoriell_effekte.csv`):
- Fast der ganze Versorgungseffekt kommt von **B3 Herde** (+3,9 h). **B1 Kälte** wirkt fast nur auf den
  *Schutz* (+8 h), kaum auf die Versorgung (+0,08 h). Kälte und Versorgung sind im Modell also **fast
  entkoppelt** – dann kann es zwischen ihnen keine Synergie geben.
- Die größte Wechselwirkung ist **B2 × B3 = −0,34 h**: Spät gewarnt heißt weniger Menschen gleichzeitig
  unterwegs, und damit hat der Herdeneffekt weniger Anlass. B2 allein senkt den Versorgungsverlust sogar
  (−0,51 h). Das ist eine Modellfolge der Annahme „Warnung → mehr Hinausgehen“ (Review 3, L5).
- B4 (Leuchtturm mit 1 Kraft) wirkt kaum, weil die Leuchttürme selten voll sind.

### 2.2 Verlangt die Literatur eine Aufschaukelung? Nein.

- Zscheischler et al. (2018) definieren Compound Events als **Kombination mehrerer Treiber und/oder Gefahren, die
  zum Risiko beiträgt** – die Definition verlangt keine Überadditivität; DOI
  [10.1038/s41558-018-0156-3](https://doi.org/10.1038/s41558-018-0156-3). Die Typologie von Zscheischler et al.
  (2020) unterscheidet vorkonditionierte, multivariate, zeitlich und räumlich zusammengesetzte Ereignisse; DOI
  [10.1038/s43017-020-0060-z](https://doi.org/10.1038/s43017-020-0060-z). Unser Fall (Blackout, ab h 36 Frost)
  ist **zeitlich zusammengesetzt**, mit vorkonditionierten Elementen (ausgekühlte Wohnung).
- Leonard et al. (2014) betonen, dass die Wirkung über das **Impact-Modell** entsteht, nicht über die Gefahren
  allein; DOI [10.1002/wcc.252](https://doi.org/10.1002/wcc.252). Ob sich etwas verstärkt, hängt also an den
  Kopplungen im Modell (siehe 2.4).
- Pescaroli & Alexander (2018) trennen *compound*, *interconnected*, *interacting* und *cascading*; Verstärkung
  ist dort an Verwundbarkeitspfade über Infrastruktur gebunden; DOI
  [10.1111/risa.13128](https://doi.org/10.1111/risa.13128) (auch Pescaroli & Alexander 2016, DOI
  [10.1007/s11069-016-2186-3](https://doi.org/10.1007/s11069-016-2186-3)).
- Gill & Malamud (2014) und Kappes et al. (2012) beschreiben Gefahren-Interaktionen, die verstärken **oder
  abschwächen** können; DOIs [10.1002/2013RG000445](https://doi.org/10.1002/2013RG000445),
  [10.1007/s11069-012-0294-2](https://doi.org/10.1007/s11069-012-0294-2). De Ruiter et al. (2020) zeigen, dass sich
  die Verwundbarkeit zwischen aufeinanderfolgenden Ereignissen in beide Richtungen ändern kann; DOI
  [10.1029/2019EF001425](https://doi.org/10.1029/2019EF001425). Raymond et al. (2020) zu verbundenen Extremen:
  DOI [10.1038/s41558-020-0790-4](https://doi.org/10.1038/s41558-020-0790-4).

### 2.3 Sub-additiv ist häufig und hat bekannte Gründe

- **Ökologie (Mehrfach-Stressoren):** In der Meta-Analyse von Crain, Kroeker & Halpern (2008) waren Kombinationen
  von Stressoren je nach Paar additiv, synergistisch **oder antagonistisch**; Antagonismus war nicht selten
  (DOI [10.1111/j.1461-0248.2008.01253.x](https://doi.org/10.1111/j.1461-0248.2008.01253.x)). Côté, Darling &
  Brown (2016) zeigen, dass Synergien seltener sind als oft angenommen (DOI
  [10.1098/rspb.2015.2592](https://doi.org/10.1098/rspb.2015.2592)). Piggott, Townsend & Matthaei (2015) betonen,
  dass „Synergie/Antagonismus“ **vom gewählten Nullmodell abhängt** (additiv vs. multiplikativ) und vom
  Vorzeichen der Einzeleffekte (DOI [10.1002/ece3.1465](https://doi.org/10.1002/ece3.1465)).
- **Sättigung/Decke:** Unsere Maße sind begrenzt (Versorgungsgrad ≤ 1, Anteile ≤ 1). Wer schon unversorgt ist,
  kann es nicht doppelt werden. Auf einer begrenzten Skala erzeugt Überlappung automatisch einen negativen
  additiven Überschuss.
- **Skalenabhängigkeit:** Loftus (1978) zeigt, dass eine Wechselwirkung ohne Vorzeichenwechsel durch eine
  monotone Transformation verschwinden oder umkippen kann (DOI
  [10.3758/BF03197461](https://doi.org/10.3758/BF03197461)). Ein Überschuss von −18 % auf der Stundenskala ist
  darum keine Aussage über „Mechanismus“, sondern über die Skala.

**Zwischenfazit:** Ein leicht negativer Überschuss ist akzeptabel und plausibel. Er ist **kein Modellfehler**.

### 2.4 Dämpfen fehlende Kopplungen den Effekt künstlich? Wahrscheinlich ja.

Reale Winter-Blackouts zeigen Verstärkung genau über Kopplungen, die bei uns fehlen. Texas 2021 war ein
Kälte-Blackout mit Kaskade über Gasversorgung, Wasser und Gesundheit (Busby et al. 2021, DOI
[10.1016/j.erss.2021.102106](https://doi.org/10.1016/j.erss.2021.102106); Details zu Wasser- und CO-Folgen
**beim Zitieren im Text prüfen**). Für Sankt Augustin fehlen vor allem:

| Fehlende Kopplung | Wirkt zwischen | Erwartete Richtung | Beleg |
|---|---|---|---|
| Kälte → kürzere Akkulaufzeit (Mast-USV, Handys) | B1 × B2 | **+** (Netz früher weg, Warnung schlechter) | Batteriechemie, Größe für Masten **unsicher** |
| Kälte → mehr Feuerwehr-/Rettungseinsätze (Kerzen, Öfen, CO, Stürze) → weniger Kräfte am Leuchtturm | B1 × B4 | **+** | Casey 2020 (CO, Unfälle); geteilte Kräfte = G4 |
| Kälte → Pflegeheime/Pflegebedürftige werden Akutfälle | B1 × B4, B1 × B2 | **+** | Skarha 2021 |
| Kälte → Wärmestube und Leuchtturm teilen Personal | B1 × B4 | **+** | Modell: `waerme_plaetze` (11 je 2.500 Ew.) ist fest und hängt nicht an B4 (`abm.py` Z. 272, 1603 geprüft) |
| Kälte → gefrorene Leitungen, Wasserbedarf | B1 × Versorgung | + | Texas 2021 **(prüfen)** |
| Kälte → Diesel/Holz-Bedarf, Tankstellen | B1 × Versorgung | + | Annahme |
| Warnung → Hinausgehen (L5) | B2 × B3 | **−** (heute der Haupttreiber des negativen Werts) | Review 3 |

Die meisten fehlenden Kopplungen wirken **positiv**. Mit ihnen wird der Überschuss also eher kleiner negativ,
null oder positiv. Wir können das Vorzeichen deshalb noch nicht als Eigenschaft des Systems berichten.
Dazu kommt: Unsere Maße sind Versorgung und Schutz, nicht Gesundheit. Die bekannten Winter-Verstärkungen wirken
vor allem auf Gesundheit (Akutfälle, Pflege).

### 2.5 Was man prüfen sollte (ohne großen Umbau)

1. **Nullmodell wechseln:** Überschuss zusätzlich multiplikativ rechnen (für Anteile
   1 − Π(1 − pᵢ) bzw. auf Logit-Skala). Bleibt er negativ, ist es echte Überlappung; wird er null, ist es Decke.
2. **Kopplungstest:** zwei bis drei der Kopplungen aus 2.4 als Schalter (z. B. G4 Feuerwehr geteilt,
   Kälte → Akku) und das 2⁴-Design wiederholen. Ergebnis als „Überschuss mit/ohne Kopplung“ berichten.
3. **Gesundheitsmaß ergänzen** (Akutfälle unbehandelt, Stunden in kalter Wohnung bei Pflegebedarf), weil dort die
   Winter-Synergien vermutet werden.
4. **Bericht nach Statistik-Best-Practice:** gepaarte Differenzen mit KI und vorab festgelegter Mindestrelevanz,
   keine p-Werte (siehe `report/statistik_best_practice.md`). −0,75 h bei 16,6 h Grundverlust ist praktisch klein.

### 2.6 So steht es sauber im Paper (Formulierungsvorschlag)

> „Wir prüfen in einem vollfaktoriellen 2⁴-Design, ob sich Kälte, späte Warnung, Herdenverhalten und reduzierte
> Leuchtturm-Besetzung gegenseitig verstärken. Unter den modellierten Kopplungen ist der Gesamteffekt des
> ungünstigsten Szenarios leicht **kleiner** als die Summe der Einzeleffekte (Versorgungsverlust −0,75 h,
> 95-%-KI −0,99 bis −0,51 h, bei 4,2 h Summe der Einzeleffekte). Die Stressoren überlappen also eher, als dass sie
> sich aufschaukeln. Das ist in der Literatur zu Mehrfach-Stressoren nicht ungewöhnlich und hängt vom Nullmodell
> und von begrenzten Ergebnismaßen ab. Der Befund gilt nur für die abgebildeten Abhängigkeiten: Kälte wirkt im
> Modell vor allem auf den Wärmeschutz und kaum auf die Versorgung, und die stärkste Wechselwirkung (späte Warnung
> × Herdeneffekt) entsteht, weil eine späte Warnung weniger Menschen gleichzeitig mobilisiert. Real belegte
> Winter-Kopplungen – kürzere Akkulaufzeiten bei Frost, zusätzliche Einsätze der Feuerwehr, die zugleich die
> Anlaufstellen besetzt, und gefährdete Pflegebedürftige – sind noch nicht enthalten und würden den Überschuss
> eher in positive Richtung verschieben. Wir berichten den Compound-Überschuss deshalb als Ergebnis unter
> Modellannahmen und nicht als Eigenschaft von Winter-Blackouts.“

Für das DLR-Gespräch in einem Satz: *„Die Stressoren addieren sich bei uns nicht über; das ist plausibel, aber
wir wissen, welche Winter-Kopplungen fehlen, und genau die würden wir als Nächstes testen.“*

---

## 3. Zusammenfassung

- **Karte:** Versorgung, Notstrom, Mobilfunk, Warnung, Wasser, Heizung und Bargeld sind gut und teils schon
  räumlich aus dem Zensus belegt. Für „wirklich KRITIS“ fehlen vor allem **Gesundheit** (Krankenhaus falsch –
  nur Kinderklinik –, Pflegeheime, ambulant Gepflegte, Dialyse), **Feuerwehr als geteilte Ressource** und
  **Abwasser**. Daten gibt es für fast alles über OSM und amtliche Verzeichnisse; BOS-Funk bewusst nicht kartieren.
  Empfohlene Reihenfolge: Gesundheit (≈ 1 Tag) → Feuerwehr geteilt (≈ 3 h) → Kontextebenen (≈ 1–2 h).
- **Compound:** Leicht negativer Überschuss ist **akzeptabel und plausibel** (Überlappung, Sättigung, Wahl des
  Nullmodells). Er ist aber **wahrscheinlich durch fehlende Winter-Kopplungen gedämpft**. Im Paper als Ergebnis
  unter Modellannahmen berichten, multiplikatives Nullmodell und einen Kopplungstest ergänzen.
- **Unsicher/zu prüfen:** Zahlen aus `compound_effekt.csv` stammen von 22:25 (vor Cs neuem Endlauf); genaue
  KRITIS-Sektorenliste im Gesetzestext; Notstrompflicht für Pflegeheime in NRW; Lage der Erwachsenen-Notaufnahme;
  Nutzungsbedingungen der BNetzA-Standortdaten; Kälte-Effekt auf Mast-USV; Texas-Details (Wasser, CO) bei
  Busby et al.
- **Nicht abrufbar:** Overpass-Abfrage zum Zählen von Pflegeheimen/Dialyse/Wasserwerken in Sankt Augustin war aus
  dieser Sitzung nicht erreichbar; die Zählung gehört zum Umsetzungsschritt (`01_daten_holen.py`).

## Quellen (DOI geprüft 17.12.2026)

- Anderson, G. B., & Bell, M. L. (2012). Lights out. *Epidemiology, 23*, 189–193. https://doi.org/10.1097/EDE.0b013e318245c61c
- Buldyrev, S. V., et al. (2010). Catastrophic cascade of failures in interdependent networks. *Nature, 464*, 1025–1028. https://doi.org/10.1038/nature08932
- Busby, J. W., et al. (2021). Cascading risks: Understanding the 2021 winter blackout in Texas. *Energy Research & Social Science, 77*, 102106. https://doi.org/10.1016/j.erss.2021.102106
- Casey, J. A., et al. (2020). Power outages and community health: A narrative review. *Current Environmental Health Reports, 7*, 371–383. https://doi.org/10.1007/s40572-020-00295-0
- Côté, I. M., Darling, E. S., & Brown, C. J. (2016). Interactions among ecosystem stressors and their importance in conservation. *Proc. R. Soc. B, 283*, 20152592. https://doi.org/10.1098/rspb.2015.2592
- Crain, C. M., Kroeker, K., & Halpern, B. S. (2008). Interactive and cumulative effects of multiple human stressors in marine systems. *Ecology Letters, 11*, 1304–1315. https://doi.org/10.1111/j.1461-0248.2008.01253.x
- Davis, M., & Kopp, J. B. (2015). Preparing for disasters for patients on dialysis. *CJASN, 10*(8), 1316–1317. https://doi.org/10.2215/CJN.07340715
- de Ruiter, M. C., et al. (2020). Why we can no longer ignore consecutive disasters. *Earth's Future, 8*. https://doi.org/10.1029/2019EF001425
- Dueñas-Osorio, L., & Vemuru, S. M. (2009). Cascading failures in complex infrastructure systems. *Structural Safety, 31*, 157–167. https://doi.org/10.1016/j.strusafe.2008.06.007
- Eusgeld, I., et al. (2011). "System-of-systems" approach for interdependent critical infrastructures. *RESS, 96*, 679–686. https://doi.org/10.1016/j.ress.2010.12.010
- Gill, J. C., & Malamud, B. D. (2014). Reviewing and visualizing the interactions of natural hazards. *Reviews of Geophysics, 52*, 680–722. https://doi.org/10.1002/2013RG000445
- Haimes, Y. Y., & Jiang, P. (2001). Leontief-based model of risk in complex interconnected infrastructures. *J. Infrastructure Systems, 7*, 1–12. https://doi.org/10.1061/(ASCE)1076-0342(2001)7:1(1)
- Halekotte, L., Mentges, A., & Lichte, D. (2025). Do we practice what we preach? *IJDRR, 118*, 105265. https://doi.org/10.1016/j.ijdrr.2025.105265
- Hines, P., Cotilla-Sanchez, E., & Blumsack, S. (2010). Do topological models provide good information about electricity infrastructure vulnerability? *Chaos, 20*. https://doi.org/10.1063/1.3489887
- Kappes, M. S., et al. (2012). Challenges of analyzing multi-hazard risk: A review. *Natural Hazards, 64*, 1925–1958. https://doi.org/10.1007/s11069-012-0294-2
- Leonard, M., et al. (2014). A compound event framework for understanding extreme impacts. *WIREs Climate Change, 5*, 113–128. https://doi.org/10.1002/wcc.252
- Lichte, D., Sill Torres, F., & Engler, E. (2022). Framework for operational resilience management of critical infrastructures and organizations. *Infrastructures, 7*(5), 70. https://doi.org/10.3390/infrastructures7050070
- Loftus, G. R. (1978). On interpretation of interactions. *Memory & Cognition, 6*, 312–319. https://doi.org/10.3758/BF03197461
- Mentges, A., et al. (2023). A resilience glossary shaped by context. *IJDRR, 96*, 103893. https://doi.org/10.1016/j.ijdrr.2023.103893
- Ouyang, M. (2014). Review on modeling and simulation of interdependent critical infrastructure systems. *RESS, 121*, 43–60. https://doi.org/10.1016/j.ress.2013.06.040
- Pescaroli, G., & Alexander, D. (2016). Critical infrastructure, panarchies and the vulnerability paths of cascading disasters. *Natural Hazards, 82*, 175–192. https://doi.org/10.1007/s11069-016-2186-3
- Pescaroli, G., & Alexander, D. (2018). Understanding compound, interconnected, interacting, and cascading risks. *Risk Analysis, 38*, 2245–2257. https://doi.org/10.1111/risa.13128
- Petermann, T., Bradke, H., Lüllmann, A., Poetzsch, M., & Riehm, U. (2011). *What happens during a blackout* (TAB; dt. BT-Drs. 17/5672). https://doi.org/10.5445/IR/1000103292
- Piggott, J. J., Townsend, C. R., & Matthaei, C. D. (2015). Reconceptualizing synergism and antagonism among multiple stressors. *Ecology and Evolution, 5*, 1538–1547. https://doi.org/10.1002/ece3.1465
- Raymond, C., et al. (2020). Understanding and managing connected extreme events. *Nature Climate Change, 10*, 611–621. https://doi.org/10.1038/s41558-020-0790-4
- Rinaldi, S. M., Peerenboom, J. P., & Kelly, T. K. (2001). Identifying, understanding, and analyzing critical infrastructure interdependencies. *IEEE Control Systems, 21*(6), 11–25. https://doi.org/10.1109/37.969131
- Schneider, M., Halekotte, L., Mentges, A., & Fiedrich, F. (2025). Dependent Infrastructure Service Disruption Mapping (DISruptionMap). *Scientific Reports, 15*. https://doi.org/10.1038/s41598-025-89469-0
- Skarha, J., et al. (2021). Association of power outage with mortality and hospitalizations among Florida nursing home residents after Hurricane Irma. *JAMA Health Forum, 2*(11), e213900. https://doi.org/10.1001/jamahealthforum.2021.3900
- Zscheischler, J., et al. (2018). Future climate risk from compound events. *Nature Climate Change, 8*, 469–477. https://doi.org/10.1038/s41558-018-0156-3
- Zscheischler, J., et al. (2020). A typology of compound weather and climate events. *Nature Reviews Earth & Environment, 1*, 333–347. https://doi.org/10.1038/s43017-020-0060-z

Ohne DOI (amtlich/Presse): BT-Drs. 21/4937 (24.3.2026); beck-aktuell 6.3.2026 (KRITIS-Dachgesetz); Zensus 2022 Gitterdaten Heizungsart/Energieträger (Destatis, bereits in `bevoelkerung/rohdaten/`).
