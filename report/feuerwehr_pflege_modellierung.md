# Feuerwehr, Rettungsdienst und ambulante Pflege richtig modellieren

Stand: 20.12.2026, nur Dokumentation. `abm.py` wurde nicht geändert. Bauvorschläge sind an Thread C gerichtet.
Alle Zahlen aus dem Code beziehen sich auf den Stand von Branch `v2`, Commit `e162af3`.

---

## 1 Kurzfassung

Feuerwehr und Pflegedienst zeigen keine Wirkung, weil sie im Modell **an keiner Stelle knapp werden können** und weil ein Ausfall **kaum Folgen** für die Menschen hätte. Das ist ein Befund über den Modellbau, nicht über die Wirklichkeit. Berlin 2019 und 2026 zeigen das Gegenteil: Notrufe fielen aus, Transportkapazität fehlte, Pendler kamen nicht zum Dienst, niemand wusste, welche Pflegedienste kritische Patienten hatten.

| Baustein | Warum heute ≈ 0 | Wichtigste Korrektur |
|---|---|---|
| Feuerwehr (Faktor F) | wirkt nur auf die Leuchtturm-Kapazität; der Leuchtturm ist nach der Kalibrierung an Berlin 2025 nie der Engpass (kmax 0,64–0,75 < 1) | Feuerwehr als **gemeinsamer Personalpool** für Leuchtturm, technische Hilfe, Notstrom-Logistik und Krankentransport, mit Vorrang-Disposition |
| Rettungsdienst | Kapazität 0,5 Einsätze/h je 2.500 Ew. = rund 11 RTW-Stunden je Stunde für Sankt Augustin, etwa **20× die normale Last** (siehe 3.2); die Schlange bleibt leer | Ganzzahliger **RTW-Pool** mit realer Vorhaltung, Bindungszeit und Verstärkung nach Stunden, Wartezeit als Messgröße |
| Pflegedienst | Kapazität 1,25 Besuche je Klient und Tag, also 25 % Reserve; „verpasst“ zählt erst ab 24 h Verspätung, also frühestens in Stunde 72 | Pflegedienst mit **Personal**, Besuchsdauer, Fahrzeit, Sprit aus der Diesel-Kaskade, Mobilfunk für die Tourensteuerung, **Triage** und echten Folgen eines Besuchs |

**DISruptionMap** (Schneider et al. 2025) modelliert Feuerwehr, Rettungsdienst oder Pflegedienste **nicht** als Kapazität. Es bildet die Abhängigkeit von Kliniken von Strom, Wasser, Straßen und Kommunikation über Fehlerbaum-Gatter in einem Bayes-Netz ab, statisch und ohne Bevölkerung. Auch ERIMap (Schneider et al. 2024) ist kein Ressourcenmodell, sondern ein Bayes-Netz zur Lageeinschätzung („sind in Gebäude X noch Menschen?“). Übernehmen lässt sich die **Abhängigkeitsschicht** (Gatter je Wache und je Pflegedienst), nicht die Kapazitätslogik. Die kommt aus der Operations-Research-Literatur zu Rettungsdiensten (Warteschlangen, ereignisdiskrete Simulation) und zu Hauskrankenpflege (Touren- und Einsatzplanung).

---

## 2 Was der Code heute tut (gelesen in `abm.py`)

### 2.1 Feuerwehr (`feuerwehr_geteilt`, Faktor F)

- `feuerwehr_faktor()` (Z. 712 ff.) rechnet aus der Leuchtturm-Kapazität eine Soll-Zahl Kräfte (13 / 3,25 = 4 je 2.500 Ew., nach Warnung 8) und zieht gebundene Kräfte ab: Grundlast 0,5, in der Kälte +1, plus 0,5 je offenem Einsatz. Ergebnis: ein Faktor auf **Anlaufstelle und Wärmestube**, sonst nichts.
- Die Feuerwehr ist **nicht** mit dem Rettungsdienst verbunden, fährt keine eigenen Einsätze (Brand, CO, Aufzug, Notstrom für Heime) und hat kein eigenes Einsatzaufkommen.
- Weil die Leuchttürme nach der Kalibrierung (Berlin 2025, Verschiebung −6) nie voll sind, ändert weniger Personal dort nichts. Das steht so schon in `ergebnisse/AENDERUNGEN_C.md` (Knockout „ohne Feuerwehr-Kopplung“: 0,0 in allen Maßen) und in `report/ketten_pruefung_v2.md` (T4). Selbst F1 (1 Kraft je Leuchtturm) wirkt kaum, weil schwere Fälle selten zum Leuchtturm kommen: Notruf läuft über Mobilfunk, Nachsehen oder Heimpersonal.

### 2.2 Rettungsdienst

- `rettungsdienst_pro_stunde = 0,5` je 2.500 Ew. Die Begründung in `daten/szenario.json` sagt selbst: normal sind etwa **0,05** je Stunde und 2.500 Ew.; „im Ausfall verstärkt der Kreis“. Der Faktor 10 ist nicht belegt.
- Mit `kritis_gesundheit` wird daraus ein Guthaben in RTW-Stunden; ein Einsatz kostet (2 × Fahrzeit + 30 min) / 60. Bei rund 15–20 min Fahrzeit sind das gut 1 h je Einsatz. Für 56.060 Ew. stehen also rund **11 RTW-Stunden je Stunde** bereit, also etwa 10 Einsätze je Stunde.
- Nachfrage (grobe Überschlagsrechnung aus den Parametern, nicht gemessen): 56.060 × 1 %/Tag × etwa 1,3 (Kinder) × etwa 0,75 (Hausapotheke) × 0,3 (schwer) ≈ **160 schwere Fälle am Tag ≈ 7 je Stunde**, mit Kälte mehr. Auslastung also etwa 0,6–0,7, ohne Spitzen über 1. Darum gibt es keine Schlange beim RTW, und nichts, was F dort verschärfen könnte.

### 2.3 Pflegedienst (`netz_v2`, bipartites Netz P)

- Kapazität je Dienst und **Tagstunde** = Klienten / 12. Tagstunden sind alle außer Nacht (22–7 Uhr), also 15. Das ergibt **1,25 Besuche je Klient und Tag** bei einem Bedarf von 1. Ab Stunde 48 sinkt die Kapazität fest auf 50 % (`pflegedienst_sprit_h`, `pflegedienst_rest`), also 0,63 je Tag.
- „Verpasst“ zählt nur, wer **24 h über die Fälligkeit** wartet (`h >= besuch_faellig + 24`). Wer ab Stunde 48 nicht mehr besucht wird, wäre frühestens in Stunde 72 „verpasst“, und dort endet der Lauf. **0 verpasste Besuche ist also durch die Definition festgelegt.** Außerdem zählt die Formel je Stunde und nicht je Klient.
- Die Kapazität hängt an keinem Modellzustand: nicht am Mobilfunk, nicht an der Kälte, nicht am Personal, nicht an der Diesel-Kaskade (nur die feste 48-h-Stufe).
- Ein Besuch setzt nur einen Notruf bei einem schweren Akutfall ab und meldet Bedarf an die Nachbarschaftshilfe. Er bringt keine Medikamente, keine Wärme, keinen Akku für Geräte, keinen Transport in die Wärmestube. Selbst ein ausgefallener Besuch hätte darum wenig Folgen für Y1–Y5. Das erklärt die gleichen 1.775 Besuche in allen 17 Zellen.

---

## 3 Was die Empirie sagt

### 3.1 Berlin Südwest, Januar 2026 (rund 100.000 Ew., 104 h, Frost)

- **416 Einsätze** der Berliner Feuerwehr im Ausfallgebiet während der 104 Stunden, davon **40** wegen Sauerstoffpatienten ohne Strom (ein Viertel mit Notarzt), **12** mit höchster Dringlichkeit (zwei Beatmungspatienten), **3** Reanimationen. Quelle: Auswertung des Feuerwehrprotokolls durch den Tagesspiegel-Podcast „104 Stunden Blackout“, berichtet von Münster Aktuell (3.5.2026). Sekundärquelle, prüfen.
- **136 Transporte** bis 8.1.2026 17:29 Uhr; „eine erhöhte Anzahl an Rettungsdiensteinsätzen“, aber keine Gesamtzahl. Quelle: Abgeordnetenhaus Berlin, Schriftliche Anfrage 19/25204 (2.3.2026).
- **9–10 Notrufannahmepunkte** (THW bzw. Feuerwehr), zugleich Wärme- und Ladepunkte; über 350 Feuerwehrleute am ersten Tag. „Ausgefallene Notrufnummern“; Mobilfunk nach rund 30 min Pufferzeit weg; Notrufe erst nach etwa 48 h wieder über mobile Masten. Quellen: Expertenkommission „Resilienz in Berlin“ (06/2026), S. 5, 23, 32; Nordkurier 3.1.2026; Nachbereitungsbericht Bezirksamt Steglitz-Zehlendorf (7.7.2026), S. 11, 19.
- **Personal:** Krisenstäbe konnten zeitweise keinen 24/7-Betrieb halten; **Pendler kamen spät oder gar nicht**; Ehrenamtliche waren bei mehreren Organisationen eingeplant, aber nur einmal verfügbar. Expertenkommission S. 41–42.
- **Pflege:** über 70 Pflegeeinrichtungen betroffen; keine Datenbank vulnerabler Menschen; ambulante Dienste haben „sehr gut“ versorgt, obwohl teils selbst betroffen, aber ohne Zahlen. Feuerwehr und THW versorgten Kliniken in 48 h und Heime in 72 h mit Notstrom. Expertenkommission S. 6–7, 35; Bezirksamt S. 10–11.
- **Sprit:** kritischer Mangel an Netzersatzanlagen und Diesel, keine geplante Treibstofflogistik; eine Klinik mit 1.800 l Diesel hatte nur rund 20 h. Expertenkommission S. 6.

### 3.2 Normallast in Sankt Augustin

- Sankt Augustin: 55.847 Ew. (31.12.2019), Einsatzkernbereich mit Hilfsfrist 8 min bei 90 % Erreichungsgrad. Bundesweiter Schnitt: **88,3 Notfälle je 1.000 Ew. und Jahr**. Quelle: Rettungsdienstbedarfsplan Rhein-Sieg-Kreis 2023, S. 17–18, 31, 39–46. Daraus etwa 4.900 Notfälle im Jahr, also rund **0,56 je Stunde**.
- Die Vorhaltung der Rettungswache Sankt Augustin (Zahl RTW tags und nachts, Bindungszeit) steht in Anlage B.16 (S. 201) desselben Plans. Die konnte ich nicht lesen, **bitte prüfen**.
- Berlin 2026 hochgerechnet: 416 / 104 h für etwa 100.000 Ew. ≈ 4 Einsätze je Stunde und 100.000 Ew., für Sankt Augustin also rund **2,2 je Stunde**, also etwa 4× Normallast. Ob die 416 alle Einsätze im Gebiet sind oder nur die ausfallbedingten, ist offen (prüfen).
- **Vergleich mit dem Modell:** Nachfrage im Modell etwa 7 schwere Fälle je Stunde (3× Berlin-Niveau), Kapazität rund 10 je Stunde (etwa 20× Normallast). Beides ist zu hoch, die Kapazität aber weit mehr als die Nachfrage.

### 3.3 Köpenick 2019 und ambulante Pflege allgemein

- Köpenick (31 h, etwa 80.000 Ew.): Heimbeatmete und Dialysepatienten „sind nirgendwo erfasst“; das DRK wusste nicht, „welcher Pflegedienst wie viele kritische Patienten hat“. Die Feuerwehr besuchte Kunstherz-Patienten, die telefonisch nicht erreichbar waren, und brachte Akkus; eine Intensivpflege-WG wurde evakuiert. Mobilfunk überlastet, Mast-Akkus nach Stunden leer, Kontakt zu Pflegediensten und Angehörigen gestört. Quelle: DRK, Schriften der Forschung Band 7 Teil 2 (2020), S. 9–10, 19–21.
- Ambulante Dienste in Deutschland: etwa 14.700 Dienste, im Mittel **67 Klienten** je Dienst; nur etwa 28 % des Personals Vollzeit, über 86 % Frauen, etwa 43 % Pflegefachkräfte; kaum Reserven für längere Störungen; ohne Strom fallen Heizung und Geräte (Beatmung, Absaugung, Heimdialyse), Tankstellen und Telefon aus. Quelle: Krüger, Ewers & Oschmiansky (Hrsg.) 2021, AUPIK Working Paper 1 (DRK/IZEW).
- Rest & Hirsch (2021) haben für einen Wiener Dienst Touren unter Krisenbedingungen neu geplant: **+50 % Besuchsdauer** erhöhte die mittlere Überstundenzeit je Pflegekraft von etwa 53 auf etwa 189 min, die mittlere Verspätung von 5 auf 31 min. Eine Triage modellieren sie nicht, halten sie für große Katastrophen aber für nötig. Ihre Wirkungsdiagramme für den Blackout nennen: verfügbare Pflegekräfte, Gesundheit, informelle Pflege, Effizienz, Fahrzeiten, Verkehrsmittel, IKT.

### 3.4 DISruptionMap und ERIMap (DLR)

- **DISruptionMap** (Schneider, Halekotte, Mentges & Fiedrich 2025): je Klinik 6 Knoten und 6 Kanten, deterministische Wahrscheinlichkeitstabellen aus Fehlerbaum-Gattern (UND/ODER), GIS-Eingänge (Hochwasser-Routing, Trafo-Fragilität, Voronoi-Versorgungsgebiete), Fall Köln HQ500 mit 27 Kliniken. **Keine Zeit, keine Kapazität, keine Bevölkerung, keine Einsatzkräfte.** Siehe schon `report/disruptionmap_abgleich.md`.
- **ERIMap** (Schneider, Halekotte, Comes, Lichte & Fiedrich 2024): Bayes-Netz, das Beobachtungen in eine Lageeinschätzung je Gebäude übersetzt (Chlorgas-Fall, Werkfeuerwehr). Kein Modell von Kräften, Fahrzeiten, Disposition oder Warteschlangen.
- Ehrlich gesagt: **Das, was hier fehlt, hat das DLR in diesen Arbeiten nicht gebaut.** Der Anschluss für die Bewerbung ist genau diese Lücke: DISruptionMap sagt, *ob* ein Dienst läuft; unser ABM soll sagen, *wie viel* er schafft und *wen* es trifft, wenn er weniger schafft.

### 3.5 Wie die Fachliteratur das baut

- **Rettungsdienst:** Warteschlangen- und ereignisdiskrete Modelle mit einem ganzzahligen Fahrzeugpool, Prioritätsklassen, Bindungszeit (Anfahrt + Versorgung + Transport + Übergabe + Rückfahrt) und Messgrößen Wartezeit, Hilfsfrist-Erreichung, Auslastung. Überblicke: Aringhieri et al. 2017 (Computers & Operations Research), Bélanger, Ruiz & Soriano 2019 (EJOR, Disposition und Umsetzung von Fahrzeugen).
- **Ambulante Pflege:** Touren- und Einsatzplanung mit Pflegekräften, Zeitfenstern, Besuchsdauern, Fahrzeiten und Qualifikation. Überblick: Fikar & Hirsch 2017 (Computers & Operations Research); Krisenfall: Rest & Hirsch 2021.
- Für unser ABM reicht eine **vereinfachte Fassung je Stunde**: Pool mit Kopfzahl, Bindungszeit in Stunden, Vorrangregel. Eine volle Tourenoptimierung ist nicht nötig.

---

## 4 Bauvorschläge für C

Alle hinter Schaltern, Standard = heutiges V2 (bitgleich), eigener Zufallsstrom wie bei 2b/2c. Alle Zahlen sind **Annahmen mit Spanne**, eingetragen in `daten/szenario.json` mit Begründung und Quelle.

### 4.0 Erst messen, dann bauen (ohne neuen Mechanismus)

1. Je Lauf und Stunde ausgeben: RTW-Auslastung (Bedarf / Guthaben), wartende Notrufe, Leuchtturm-K, Pflegekapazität / fällige Besuche. Damit sieht man, wo es eng wird.
2. **Schnelltest ohne Code:** R0 und C3 mit `rettungsdienst_pro_stunde` ∈ {0,5; 0,2; 0,1; 0,05}. Reagieren Y1–Y5 und G2 überhaupt auf eine knappe Rettung? Wenn nicht, fehlt auch die Folge (siehe 4.6).

### 4.1 Rettungsdienst als RTW-Pool (`rd_pool`)

- `rtw_vorhaltung`: RTW tags und nachts aus RDBP Anlage B.16 (prüfen), skaliert mit `einwohner_faktor`. Dazu `rtw_verstaerkung` (Zahl) ab `rtw_verstaerkung_ab_h` (Kreis, Hilfsorganisationen, Spanne 0–2× Vorhaltung).
- Bindungszeit je Einsatz = Anfahrt (aus Wegenetz, × `fahrzeit_faktor_ausfall` für Ampelausfall und Dunkelheit, Spanne 1,0–1,5) + Versorgung (30 min) + Transport zur Klinik (aus `kritis.json`) + Übergabe (× Faktor bei Klinik im Notbetrieb) + Rückfahrt.
- Vorrang: RD1 (lebensbedrohlich, stromabhängige Geräte, Reanimation) vor RD2. Innerhalb der Klasse die ältesten zuerst.
- Neue Messgrößen: Wartezeit bis Eintreffen (Median, p90), Anteil über 8 min bzw. über 1 h, Zahl wartender Notrufe je Stunde. Folge des Wartens siehe 4.6.

### 4.2 Einsatzaufkommen nach Arten (`einsatz_arten`)

| Art | heute | Vorschlag | Anker |
|---|---|---|---|
| medizinisch normal | in `akut_rate_pro_tag` | Grundrate 88,3/1.000/Jahr × Ausfallfaktor | RDBP 2023 |
| stromabhängige Geräte (O2, Beatmung) | `strom_geraet` | Einsatz, wenn Geräteakku leer und keine Ladung | Berlin 2026: 40 O2-Einsätze |
| Kälte, CO, Brand (Kerzen, Öfen) | in Akutrate | eigener Strom, steigt mit Kältegrad, bindet **Feuerwehr** | Casey et al. 2020 (Richtung) |
| technische Hilfe (Aufzüge in den ersten Stunden, Wasser) | fehlt | bindet Feuerwehr, Spitze in Stunde 0–3 | Annahme |
| Krankentransport, Verlegung (Heime, Intensiv-WG, Dialyse) | teils | bindet RTW/KTW | Berlin 2026: 136 Transporte |
| Notstrom-Logistik KRITIS | fehlt | bindet Feuerwehr/THW-Kräfte je Einrichtung | Berlin: Kliniken in 48 h, Heime in 72 h |

Kalibrierziel (als Muster, nicht als Parameter): Summe über 104 h ≈ 4 je Stunde und 100.000 Ew. (Berlin 2026, prüfen); Anteil Geräte-Einsätze ≈ 10 %.

### 4.3 Feuerwehr als gemeinsamer Personalpool (`fw_pool`, ersetzt die heutige Faktorlogik)

- Kräfte (Berufs- + Freiwillige Feuerwehr) mit **Verfügbarkeit je Stunde**: Alarmierung (Sirene, Funkmeldeempfänger; ohne Mobilfunk langsamer), eigene Betroffenheit (Anteil, Spanne 10–30 %), Pendeln, Schichtwechsel ab Tag 2 (24/7-Betrieb halbiert die gleichzeitig Verfügbaren).
- Aufgaben mit fester **Vorrangfolge**: 1) Lebensrettung und Brand, 2) Notstrom für Kliniken, Heime und Wachen, 3) Mindestbesetzung Leuchtturm/Notrufannahme, 4) technische Hilfe, 5) Wärmestube und Auskunft.
- Der Leuchtturm bekommt nur, was nach 1) und 2) übrig ist. Erst dann kann Faktor F wirken: weniger Kräfte → Notrufannahme am Leuchtturm wartet → Notruf ohne Netz kommt später an → RTW später.
- Faktor F neu: „Feuerwehr knapp“ = Verfügbarkeit oder Kopfzahl auf ein unteres Ende der Spanne.

### 4.4 Pflegedienst mit Personal und Triage (`pflege_v3`)

- Je Dienst Pflegekräfte statt „Klienten / 12“: Kopfzahl aus Klienten (Mittel 67 je Dienst, AUPIK) und Besuchen je Kraft und Schicht (Annahme, prüfen).
- **Verfügbarkeit je Stunde** = f(eigene Betroffenheit, Kinderbetreuung bei Kita- und Schulschließung, Pendeln ohne ÖPNV/Sprit, Erschöpfung ab Tag 2). Spannen als Annahmen.
- **Besuchsdauer** × (1 + Mehraufwand) bei Kälte, Dunkelheit, Aufzug aus, kein Wasser. Spanne 0–50 % (Rest & Hirsch 2021 rechnen mit bis +50 %).
- **Fahrzeit** × `fahrzeit_faktor_ausfall` (wie 4.1).
- **Sprit** aus der Diesel-/Tankstellen-Kaskade des Modells statt fester 48-h-Stufe.
- **Mobilfunk:** Geplante Touren laufen weiter (Papierplan), aber Umplanung, Anrufe von Klienten und Angehörigen gehen nur mit Netz. Ohne Netz keine neuen Klienten, keine Meldung von Notfällen außer beim Besuch.
- **Mehr Nachfrage:** Wenn Angehörigenpflege ausfällt (Angehörige selbst betroffen oder abgereist), werden Pflegebedürftige mit `pflegeart` Angehörige ganz oder teilweise zu Klienten.
- **Triage** in drei Klassen: P1 stromabhängige Geräte und Insulin, P2 allein lebend ohne Kontakt, P3 Rest. P3-Besuche dürfen auf 48 h gestreckt werden.

### 4.5 Messgrößen Pflege korrigieren

- „Verpasst“ je **Klient**, nicht je Stunde: Verspätung über 6 h (P1) bzw. 12 h (P2, P3) nach Fälligkeit, und Anteil Klienten ohne Kontakt über 24 h.
- Ausgabe je Lauf und Gruppe (G2) in der Gruppentabelle.

### 4.6 Folgen eines Besuchs und einer Wartezeit (sonst bleibt alles ≈ 0)

- Besuch: bringt Dauermedikation, wenn der Dienst sie vorrätig hat (setzt `med_stunden` zurück); misst Wärme und veranlasst unter einer Schwelle den Umzug in Wärmestube oder Heim (Transport bindet Kräfte); meldet stromabhängige Geräte an die Feuerwehr (Akku-Tausch wie Köpenick 2019).
- Ausgefallener oder später Besuch: Akutfall wird später entdeckt, Medikamente laufen leer, Auskühlen wird nicht bemerkt.
- Wartezeit beim RTW: neue Messgröße „Stunden mit unversorgtem schwerem Notfall“ je Person und Gruppe; optional Eskalation (aus RD2 wird nach x h RD1).

### 4.7 DISruptionMap-Schicht übernehmen (klein, gut für die Bewerbung)

- Je Rettungswache, Feuerwache und Pflegedienst-Sitz ein Fehlerbaum wie bei DISruptionMap: Strom = Netz ODER Notstrom (mit Diesel); Kommunikation = Digitalfunk ODER Mobilfunk ODER Festnetz; Mobilität = Sprit UND Straße; Personal ≥ Mindeststärke. UND über alle → Status je Stunde (läuft, eingeschränkt, aus).
- Status → Kapazitätsfaktor im Pool. Damit hängt jede Einsatzkraft an denselben Kaskaden wie die Bevölkerung, und Compound-Effekte können entstehen.
- Zitieren als „inspiriert von DISruptionMap“, nicht als Nachbau.

---

## 5 Erwartete Wirkung und Prüfung

- Nach 4.1 bis 4.3 erwarte ich Schlangen beim RTW in der Kälte und bei spätem Netz, und einen messbaren Faktor F über die Notrufannahme. Nach 4.4 bis 4.6 einen Effekt in G2 (Pflegebedarf), der mit Mobilfunk, Sprit und Kälte wechselwirkt. Das sind **Erwartungen, keine Ergebnisse**.
- Prüfung: Knockout je Mechanismus wie in `12_v2_knockout.py`; Muster aus Berlin 2026 (Einsätze je Stunde und 100.000 Ew., Anteil Geräte-Einsätze, Transporte) als neue Muster nur über eine dokumentierte Abweichung zur Präregistrierung (`validierung/muster.json` ist eingefroren).
- Aufwand grob: 4.0 eine Stunde, 4.1–4.3 drei bis fünf Stunden, 4.4–4.6 vier bis sechs Stunden, 4.7 zwei Stunden, plus Läufe.

---

## 6 Quellen

Per OpenAlex geprüft (DOI):

- Aringhieri, R., Bruni, M. E., Khodaparasti, S., & van Essen, J. T. (2016/2017). Emergency medical services and beyond: Addressing new challenges through a wide literature review. *Computers & Operations Research*. https://doi.org/10.1016/j.cor.2016.09.016
- Bélanger, V., Ruiz, A., & Soriano, P. (2018/2019). Recent optimization models and trends in location, relocation, and dispatching of emergency medical vehicles. *European Journal of Operational Research*. https://doi.org/10.1016/j.ejor.2018.02.055
- Fikar, C., & Hirsch, P. (2016/2017). Home health care routing and scheduling: A review. *Computers & Operations Research*. https://doi.org/10.1016/j.cor.2016.07.019
- Rest, K.-D., & Hirsch, P. (2021). Insights and decision support for home health care services in times of disasters. *Central European Journal of Operations Research*. https://doi.org/10.1007/s10100-021-00770-5
- Schneider, M., Halekotte, L., Mentges, A., & Fiedrich, F. (2025). Dependent Infrastructure Service Disruption Mapping (DISruptionMap). *Scientific Reports, 15*. https://doi.org/10.1038/s41598-025-89469-0
- Schneider, M., Halekotte, L., Comes, T., Lichte, D., & Fiedrich, F. (2024). Emergency Response Inference Mapping (ERIMap). *Reliability Engineering & System Safety*. https://doi.org/10.1016/j.ress.2024.110640
- Rinaldi, S. M., Peerenboom, J. P., & Kelly, T. K. (2001). Identifying, understanding, and analyzing critical infrastructure interdependencies. *IEEE Control Systems Magazine, 21*(6), 11–25. https://doi.org/10.1109/37.969131

Graue Literatur und Berichte (gelesen, ohne DOI):

- Expertenkommission des Regierenden Bürgermeisters (Broemme, Kroemer, Nerger, Nikutta) (2026). *Resilienz in Berlin: Über die Funktionsfähigkeit der kritischen Infrastruktur*. https://www.berlin.de/rbmskzl/_assets/aktuelles/expertenbericht_resilienz_final.pdf
- Bezirksamt Steglitz-Zehlendorf (2026). *Stromausfall Jan. 2026, Nachbereitungsbericht* (7.7.2026). https://www.berlin.de/ba-steglitz-zehlendorf/politik-und-verwaltung/bezirksamt/protokolle/2026/2026-07-07_stromausfall-jan-2026---nachbereitungsbericht-fuer-bezirksamt_top-01pdf.pdf
- Abgeordnetenhaus Berlin (2026). Schriftliche Anfrage 19/25204 „Lehren aus dem Blackout in Berlin (4) – Gesundheitsversorgung“. https://pardok.parlament-berlin.de/starweb/adis/citat/VT/19/SchrAnfr/S19-25204.pdf
- Eichler, T. (3.5.2026). Berliner Stromausfall: Feuerwehrprotokoll enthüllt Notfälle. *Münster Aktuell* (nach Tagesspiegel-Podcast „104 Stunden Blackout“). https://ms-aktuell.de/?p=119277 – Sekundärquelle, Primärquelle prüfen.
- Nordkurier (3.1.2026). Stromausfall: Feuerwehr richtet zahlreiche Anlaufstellen ein. https://www.nordkurier.de/regional/brandenburg/stromausfall-feuerwehr-richtet-zahlreiche-anlaufstellen-ein-4238609
- Schmersal, E., Dahremöller, C., Oschmiansky, H., Schulze, M., & Max, M. (2020). *Dokumentationen von Einsatzlagen, Teil 2: Der Stromausfall in Berlin-Köpenick im Februar 2019*. DRK, Schriften der Forschung Band 7. https://www.drk.de/fileadmin/user_upload/Forschung/schriftenreihe/Band_7/Schriftenreihe_Band7_Teil2.pdf
- Krüger, Ewers & Oschmiansky (Hrsg.) (2021). *Perspektiven auf die Aufrechterhaltung der ambulanten Pflegeinfrastruktur in Krisen und Katastrophenfällen*. AUPIK Working Paper 1. https://www.drk.de/fileadmin/user_upload/Forschung/aktuelle_Projekte/AUPIK/Aupik_Working_Paper_final.pdf
- Rhein-Sieg-Kreis (2023). *Rettungsdienstbedarfsplan 2023*. https://www.rhein-sieg-kreis.de/vv/ressourcen/medien/downloads/Dezernat_5/Amt_38_-_Amt_fuer_Bevoelkerungsschutz/RDBP2023_finale-Version.pdf – Anlage B.16 (Wache Sankt Augustin) noch lesen.

Im Modell schon zitiert, hier nur als Richtung: Casey et al. 2020, doi:10.1007/s40572-020-00295-0.
