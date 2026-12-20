# Web-Demo: das agentenbasierte Modell im Browser (Version 1)

**Alle Daten sind simuliert. Lern- und Demonstrationsmodell.**

> **Stand Version 1.** Diese Demo ist ein vereinfachter Browser-Port von Modell Version 1 (2.500 Agenten auf einem Gitter).
> Die berichteten Ergebnisse stammen aus Version 2 (synthetische Bevölkerung mit 56.060 Personen, soziales Netz,
> Einsatzkräfte, Winter-Kopplungen), die sich im Browser nicht nachrechnen lässt. Ergebnisse und Karte von Version 2
> zeigt die Projektseite (`docs/index.html`, https://mlh-audio.github.io/dlr-bewerbung/). Die Demo wird nicht weiter
> gepflegt und läuft im Gesamtlauf nur mit `./alles_ausfuehren.sh --mit-v1`.

`index.html` ist eine einzelne Datei: Doppelklick, und sie läuft in jedem aktuellen Browser.
Es gibt keine Installation, keinen Server, kein Internet und keine externen Bibliotheken.
Das Modell ist ein JavaScript-Port von `abm.py`, Stand 17.12.2026 (nach den Nachträgen 6, 7 und 7b von Paket C): fünf Ziele
(einkaufen, tanken, Apotheke/Arzt, Anlaufstelle, Gebiet verlassen), Personenmerkmale Medikamente und
Heizung ohne Strom, Service-Abhängigkeiten vom Strom (Notstrom-Anteil, Diesel-Reichweite, Kaskade),
Zusatznutzen von Anlaufstelle und Apotheke/Arzt bei Mobilfunkausfall (Notruf bzw. Arzt nicht anrufbar), Kältewelle als zweite Krise (schnellerer Verbrauch, mehr Arztbedarf; wer ohne Strom keine Heizung hat, geht eher in die Wärmestube oder reist ab), Autofahrten pro Stunde, Servicegrad und Versorgungsgrad.

Seit der PMT/PADM-Umstellung von `abm.py` (17.12.2026) rechnet auch die Demo so:

- **Entscheiden** mit einer stündlichen Handlungsrate aus einem Hazardmodell, p = 1 − exp(−exp(η)) (cloglog,
  `parameter.json` → `handeln`), mit Bedrohung × Bewältigung (Protection Motivation Theory, Rogers 1975/1983),
  Furcht, Vertrauen, Vorrat zu Beginn, Pflege, eingeschränkter Mobilität, medizinischem Gerät, Umweltreiz,
  Warnkanal × Beachten und der gewählten Reaktion.
- **Warnkette** nach dem Protective Action Decision Model (PADM, Lindell & Perry 2012, Quelle zu prüfen):
  Empfang nur über Kanäle, die jemand hat und die funktionieren (App, Cell Broadcast, Autoradio, Batterieradio,
  Sirene, soziale Medien, Nachbarn, eigene Suche). Ob jemand Warnungen beachtet und versteht, ist eine
  Personeneigenschaft (abhängig vom Vertrauen, `padm.*`) und wird einmal je Agent gewürfelt.
- **Reaktion als Zustand**: zu Beginn gewählt und neu bewertet bei erster Warnung, erstem Umweltreiz, Beginn der
  Kälte und Ende der eigenen Informationssuche: handeln, abwarten, informieren (2 h, ggf. Auskunft an der
  Anlaufstelle) oder maladaptiv, aufgeteilt in **Horten** (Hortkauf mit 3 Tagen extra) und **Verdrängen**.
  Die Reaktion wirkt mit geschätzten Koeffizienten auf die Rate loszugehen.
- **Tag und Nacht** (Nachtrag 6): Der Ausfall beginnt um 6 Uhr; nachts (22–7 Uhr) ist die Rate × 0,15.
  Öffnungszeiten (Supermarkt 7–21, Tankstelle 6–22, Apotheke/Arzt 8–20 Uhr, nachts Notdienst mit 20 % nur für
  medizinisch Dringende, Anlaufstelle rund um die Uhr). Kapazitäten gelten pro Öffnungsstunde (96/64/56/12).
- **Lager**: Supermarkt 2.000, Tankstelle 1.300, Apotheke 1.000 Bedienungen, Nachlieferung im Standard 0.
  Ausverkauft heißt Kapazität 0; das spricht sich herum (Malus bei der Zielwahl) und ist ein Umweltreiz.
- **Nutzen der Warnung**: Wer sie verstanden hat, weiß, wo Hilfe ist (Lenkung zu Notdienst und Anlaufstelle),
  und meidet Services, die in der Vorstunde überlastet waren. Die Stadt verdoppelt die Anlaufstelle 6 h nach
  der Warnung. Seit Nachtrag 7b sind beide Effekte getrennt schaltbar (`aufstockung_ab`).
- **Weitere Review-Befunde** (Nachtrag 7): Nachbarn wirken kumulativ (Anteil, der schon losgegangen ist, höchstens
  75 %), Umweltreiz nur, wenn Supermarkt oder Tankstelle wegen des Ausfalls zu oder ausverkauft sind, tanken nur
  mit Auto, Ruhezeit nach dem Einkauf abhängig vom neuen Vorrat (8–36 h).
- **Förderer und Hindernisse**: Wegfahren nur mit Auto oder Bus und ohne Pflegeverantwortung; eingeschränkt
  Mobile holen sich keine Information an der Anlaufstelle; wer ein strombetriebenes medizinisches Gerät hat,
  zieht es nach 8 h Akku zur Anlaufstelle.
- **Regler**: Warnmix, Kampagne vor der Krise (Bewältigung + x SD, Vorrat + x Tage), Vertrauen in Behörden,
  Tag und Nacht an/aus, Lenkung durch die Warnung an/aus und Aufstockung der Anlaufstelle (mit der Warnung,
  nie oder ab einer festen Stunde).

Es rechnet mit den Schätzungen aus `daten/parameter.json` und zieht seine 2.500 Agenten aus den
800 simulierten Befragten in `daten/personen_skalen.csv`. Beides ist in die HTML-Datei eingebettet.

## Dateien

| Datei | Inhalt |
|---|---|
| `index.html` | Die Demo: Modell, Gitter, Diagramme, Schieberegler, eingebettete Daten |
| `daten_einbetten.py` | Schreibt Parameter, Befragte, `STANDARD_SZENARIO` und `ABHAENGIGKEITEN` aus `abm.py` sowie (falls vorhanden) `ergebnisse/lagebild_bayes.csv` neu in `index.html` (läuft in `alles_ausfuehren.sh` als Schritt 2b) |
| `vergleich.py` | Rechnet dieselben Szenarien mit Python und JavaScript und vergleicht die Mittelwerte |
| `vergleich_js.mjs` | JavaScript-Hälfte des Vergleichs; führt den Modell-Block aus `index.html` in Node.js aus |
| `vergleich_ergebnis.md` | Ergebnis-Tabelle des Vergleichs |

```bash
.venv/bin/python web/daten_einbetten.py   # nach jedem neuen Lauf von 02_auswertung.py
.venv/bin/python web/vergleich.py         # Vergleich Python gegen JavaScript (ca. 30 s, braucht Node.js)
```

## Aufbau: vier Resilienzfähigkeiten

Die Seite ist nach den vier Fähigkeiten gegliedert, inspiriert vom Framework für operatives
Resilienzmanagement von Lichte, Sill Torres & Engler (2022), *Infrastructures* 7(5). Uns ist davon nur
die Kurzbeschreibung bekannt (siehe `kontext/lichte_forschung.md`). Welche Teile der Demo zu welcher
Fähigkeit gehören, haben wir selbst entschieden.

| Fähigkeit | Was die Demo zeigt |
|---|---|
| **① Überwachen** | Animiertes Gitter als Lagebild mit Uhrzeit (☾ nachts; in allen Zeitdiagrammen sind die Nachtstunden grau hinterlegt), Kurven für die Bevölkerung, **Warnkette** (empfangen, beachtet, verstanden; Anteile, die gerade Informationen suchen, abwarten, horten oder verdrängen; über welchen Kanal die Warnung zuerst ankam; gewählte Reaktionen), Schlangen bzw. Kritikalität K = Nachfrage / effektive Kapazität je Service mit Restlager in % (und „zu“, „Notdienst“, „ausverkauft“, „aufgestockt“), Ampel (grün K < 0,8, gelb 0,8–1, rot K > 1; die Schwellen sind gesetzt), **Resilienzkurve** (Servicegrad und Versorgungsgrad) mit Tiefe, Dauer und Fläche des Leistungsverlusts, **Verkehrsnachfrage** (Autofahrten pro Stunde je Ziel) |
| **② Antizipieren** | Links: **Vorsorge vor der Krise** als Regler (Kampagne für Bewältigung und Vorrat, Vertrauen in Behörden). Rechts: Prognose aus 30 Läufen (Band und P(Kippen)). Abstand zum Kipppunkt: P(Kippen) über den sozialen Einfluss 0–3× (13 Werte × 12 Läufe, je nach Rechner 5–20 s), Kipppunkt bei 50 %, Puffer zur aktuellen Einstellung. Verweis auf die Frühwarnsignale in `05_kipppunkte.py` mit ihrem ehrlichen Befund |
| **③ Reagieren** | Maßnahmen als Regler: Warnzeitpunkt (oder keine Warnung), **Verhaltenseffekt** (Lenkung durch die Warnung an/aus) und **Kapazitätseffekt** (Anlaufstelle verdoppeln: mit der Warnung, nie, ab Stunde 6/12/24) getrennt, **Warnmix** (sechs Kanäle zum An- und Abwählen), Kapazitäten der vier Services, Notstrom-Anteil von Tankstellen und Apotheken/Ärzten, Diesel-Reichweite (Kaskade). Dazu aufklappbar die Abhängigkeitstabelle aus `abm.ABHAENGIGKEITEN` (inspiriert von den Service-Abhängigkeitsmodellen im DLR-Projekt PreKris) |
| **④ Lernen** | Die Kette Survey/Game → `02_auswertung.py` → `parameter.json` → `daten_einbetten.py` → Demo, mit der Tabelle, was geschätzt und was gesetzt ist. Darunter das Lagebild aus `08_lagebild_bayes.py`: Aus gemeldeten Schlangen wird die soziale Ansteckung θ per Bayes-Update geschätzt und P(Kippen in 6 h) vorhergesagt (vereinfachte Idee, inspiriert von ERIMap; in Python vorab gerechnet, im Browser nur angezeigt) |

Getrennt von den Maßnahmen steht oben links das **Szenario**: sozialer Einfluss, Game-Korrektur, Tag und Nacht und die
Compound Events (Mobilfunkausfall, Kältewelle). Das beschreibt die Krise, nicht die Reaktion darauf.

## Bedienung (für die Vorführung)

- **Leertaste**: Start/Pause. **Pfeiltasten**: eine Stunde vor oder zurück. Mit dem Zeitregler über dem Gitter kann man durch die Zeit ziehen.
- Ein ganzer Lauf dauert in Node etwa 65 ms (Python etwa 90 ms), im Browser je nach Rechner 60–200 ms. Deshalb rechnet die Seite bei jeder Regleränderung den kompletten Lauf neu, und die Animation spielt ihn nur ab. Man kann also bei Stunde 30 einen Regler bewegen und sieht die Wirkung sofort.
- **Gitter**: grau = noch nie los, rot = in der Schlange, blau = gerade bedient, grün = versorgt und wieder zuhause, lila = Vorrat aufgebraucht, schwarz = hat das Gebiet verlassen.
- **Gebiet verlassen** hat keine Schlange. Wer mit Auto abreist, stellt sich mit 50 % Wahrscheinlichkeit erst an der Tankstelle an (`abreise_tanken_anteil`). Danach fällt der Agent aus der lokalen Nachfrage.
- **Kipppunkt-Check**: Ein Lauf gilt als gekippt, wenn ein Service mindestens 3 Stunden am Stück K > 1 hat. Das ist dieselbe Definition wie in `05_kipppunkte.py`.

Ein möglicher 5-Minuten-Ablauf (Zahlen für den voreingestellten Lauf, Seed 1, sofern nicht anders angegeben):

1. **Überwachen:** Standard abspielen. Der Ausfall beginnt um 6 Uhr, die Warnung kommt um 18 Uhr (Stunde 12).
   Nachts (graue Streifen) bleibt es ruhig, der eigentliche Andrang kommt am nächsten Morgen (Spitze um 8 Uhr), bis zu
   159 Autofahrten pro Stunde. Nach 24 h haben 99 % die Warnung empfangen, aber nur 47 % verstanden, zuerst meist
   über Cell Broadcast (36 %) und App (24 %). Etwa 270 Gänge sind Hortkäufe; im Supermarkt sind nach 72 h noch
   etwa 22 % des Lagers übrig.
2. **Antizipieren:** „Abstand zum Kipppunkt berechnen“. Ergebnis etwa 1,6×, also rund 60 % Puffer
   (`05_kipppunkte.py`: 1,55×). Mit Mobilfunkausfall und Kältewelle ist der Kipppunkt mit etwa 0,55× schon
   überschritten (`05`: 0,61×). Dann links die Vorsorge-Kampagne (+0,5 SD Bewältigung, +3 Tage Vorrat): Nach 24 h
   sind nur noch 9 % statt 22 % losgegangen, die Spitze sinkt auf 74 Autofahrten pro Stunde.
3. **Reagieren, Warnung zerlegt** (Nachtrag 7b): „Anlaufstelle verdoppeln: nie“. Jetzt kippt die Anlaufstelle am
   Morgen nach der Warnung (in diesem Lauf ab Stunde 28; über 100 Läufe in 97–99 %). Ohne Warnung kippt es
   nur in etwa 50 % der Läufe, mit Aufstockung ohne Warnung nie. Die Warnung hilft den Menschen (Versorgungsverlust
   0,7 statt 1,0 h), erhöht aber die Nachfrage an der Anlaufstelle. Stabil bleibt es nur, weil die Stadt
   die Anlaufstelle verdoppelt. Diese Verdopplung ist eine gesetzte Annahme.
4. **Reagieren, Warnmix:** Aufstockung zurück, nur Sirene, Autoradio und Batterieradio. Dann werden nach 24 h nur
   90 % erreicht und 39 % verstehen die Warnung, weil die Sirene alarmiert, aber nicht sagt, was zu tun ist.
5. **Reagieren, Notstrom:** Warnmix zurück, Tankstellen und Apotheken auf 50 % Notstrom. Ab Stunde 25 kippt das
   System (Tankstelle 8 h, Apotheke 5 h am Stück überlastet). Der Servicegrad verliert 2,3 Stunden, der
   Versorgungsgrad 0,8 Stunden. Welches Leistungsmaß man wählt, bestimmt das Urteil mit.
6. **Kaskade:** Zurück auf 100 %, aber „Diesel reicht nur 48 h“. Ab Stunde 49 kippen alle vier Services, der
   Servicegrad verliert 15 Stunden, und der Suchverkehr steigt auf bis zu 196 Fahrten pro Stunde.
7. **Compound Event:** Diesel unbegrenzt, Mobilfunkausfall an. App, Cell Broadcast und soziale Medien fallen aus;
   nur 90 % werden gewarnt, 38 % verstehen. Dazu die Kältewelle ab Stunde 36: Die Wärmestube (Anlaufstelle) kippt,
   über 100 Läufe in etwa 90 %. Laut `05_kipppunkte.py` ist das mit Kipppunkt 0,61× das kritischste Szenario.
8. **Tag und Nacht aus:** Dann rechnet das Modell rund um die Uhr wie vor Nachtrag 6. Nach 24 h sind 58 % statt
   22 % losgegangen, und der Supermarkt ist nach etwa 68 h ausverkauft.
9. **Lernen:** Nach unten scrollen. Die Gewichte stammen aus Survey + Game. Das Lagebild „kippende Lage“ zeigt, wie
   das Bayes-Update θ aus den gemeldeten Schlangen erkennt, bevor das System kippt.

## Stimmt der Port mit Python überein?

Die Reihenfolge pro Stunde ist dieselbe wie in `abm.py`: Uhrzeit, Öffnung, Nachlieferung → Verbrauchen →
Hinweisreize (Nachbarn kumulativ, Umweltreiz) → Warnempfang über die Kanäle, Mundpropaganda, Ende der
Informationssuche → Reaktion bei neuem Hinweisreiz (als Zustand) → Entscheiden (Hazard, Ruhe, Notfall, Nacht) →
Würfeln → Ziel wählen (Hortkäufe, Info-Gang zur Anlaufstelle, geschlossene Ziele, bei Abreise eventuell erst
tanken) → Versorgung mit effektiver Kapazität und Lager, Notdienst, Geduld und Ruhezeit → Abreise → Leistungsmaße.
Die effektive Kapazität und die Ruhezeit werden wie in Python gerundet (x,5 zur geraden Zahl). Auch die
Zustandscodes des Gitters (0–5) und die Spalten des Verlaufs sind gleich.
**Einzelne Läufe sind trotzdem nicht identisch.** JavaScript nutzt einen eigenen Zufallsgenerator
(mulberry32 mit Seed) statt numpy. Vergleichbar sind deshalb nur Mittelwerte über viele Läufe.

`vergleich.py` hat 22 Szenarien mit je 100 Läufen pro Sprache gerechnet, darunter alle aus
`03_simulation.py`, `05_kipppunkte.py` und `07_abhaengigkeiten.py`, die PMT/PADM-Hebel (Warnmix, Kampagne,
Vertrauen) und fünf für Nachtrag 6, 7 und 7b (ohne Tagesrhythmus, Warnung ohne Lenkung, Warnung ohne
Aufstockung, Aufstockung ohne Warnung). Ausschnitt, ganze Tabelle in `vergleich_ergebnis.md`, Stand nach
Nachtrag 7b (17.12.2026). Zelle: Python / JavaScript.

| Szenario | losgegangen 24 h | verstanden 24 h | Fläche Servicegrad (h) | Fläche Versorgungsgrad (h) | Hortkäufe 72 h | Lager Supermarkt 72 h | Abgewiesene 72 h | P(Kippen) |
|---|---|---|---|---|---|---|---|---|
| Standard (Warnung ab 12 h) | 22,3 % / 22,2 % | 46,6 % / 46,6 % | 0,2 / 0,2 | 0,7 / 0,7 | 237 / 238 | 437 / 443 | 0,0 / 0,0 | 0,0 % / 0,0 % |
| Frühe Warnung (ab 2 h) | 34,1 % / 33,8 % | 46,7 % / 46,7 % | 0,4 / 0,4 | 0,6 / 0,6 | 234 / 231 | 391 / 398 | 0,0 / 0,0 | 20,0 % / 19,0 % |
| Keine Warnung | 17,6 % / 17,4 % | 0,0 % / 0,0 % | 0,1 / 0,2 | 1,0 / 1,0 | 150 / 149 | 700 / 700 | 0,0 / 0,0 | 49,0 % / 52,0 % |
| Ohne Game-Korrektur | 15,2 % / 15,1 % | 46,6 % / 46,6 % | 0,2 / 0,2 | 0,9 / 0,9 | 199 / 201 | 651 / 644 | 0,0 / 0,0 | 0,0 % / 0,0 % |
| Sozialer Einfluss 2× | 29,9 % / 29,8 % | 46,6 % / 46,6 % | 2,3 / 2,3 | 0,7 / 0,7 | 301 / 294 | 187 / 186 | 0,0 / 0,0 | 100,0 % / 100,0 % |
| + Mobilfunkausfall ab 8 h | 20,4 % / 20,2 % | 37,5 % / 37,4 % | 0,2 / 0,2 | 0,7 / 0,7 | 222 / 221 | 656 / 658 | 0,1 / 0,4 | 9,0 % / 12,0 % |
| + Kältewelle ab 36 h | 22,3 % / 22,2 % | 46,6 % / 46,6 % | 0,4 / 0,4 | 0,7 / 0,7 | 373 / 374 | 312 / 312 | 0,0 / 0,0 | 31,0 % / 29,0 % |
| + Mobilfunk + Kälte | 20,4 % / 20,2 % | 37,5 % / 37,4 % | 0,6 / 0,6 | 0,8 / 0,8 | 357 / 360 | 521 / 515 | 0,5 / 1,1 | 88,0 % / 90,0 % |
| Apotheke halbiert (17/h) | 22,3 % / 22,3 % | 46,6 % / 46,5 % | 8,1 / 8,1 | 1,1 / 1,1 | 238 / 239 | 337 / 338 | 42,3 / 41,6 | 100,0 % / 100,0 % |
| Anlaufstelle halbiert (5/h) | 22,1 % / 22,1 % | 46,6 % / 46,5 % | 2,4 / 2,5 | 0,8 / 0,8 | 237 / 234 | 420 / 426 | 0,0 / 0,0 | 100,0 % / 100,0 % |
| Notstrom-Lücke (50 % Tank/Apo) | 22,3 % / 22,2 % | 46,6 % / 46,6 % | 2,2 / 2,3 | 0,8 / 0,8 | 236 / 237 | 374 / 371 | 0,0 / 0,1 | 100,0 % / 100,0 % |
| Notstrom-Kaskade (Diesel 48 h) | 22,3 % / 22,2 % | 46,6 % / 46,6 % | 16,3 / 16,3 | 3,3 / 3,3 | 398 / 401 | 449 / 452 | 422 / 424 | 100,0 % / 100,0 % |
| Kaskade + Mobilfunk + Kälte | 20,4 % / 20,2 % | 37,5 % / 37,4 % | 20,0 / 20,0 | 3,7 / 3,7 | 454 / 459 | 518 / 512 | 388 / 391 | 100,0 % / 100,0 % |
| Warnmix nur Sirene + Radio | 20,4 % / 20,3 % | 38,4 % / 38,3 % | 0,1 / 0,1 | 0,7 / 0,7 | 223 / 223 | 475 / 478 | 0,0 / 0,0 | 0,0 % / 0,0 % |
| Kampagne (+0,5 SD Bewält., +3 Tage) | 9,3 % / 9,3 % | 46,6 % / 46,6 % | 0,1 / 0,1 | 0,0 / 0,0 | 123 / 126 | 1.085 / 1.087 | 0,0 / 0,0 | 0,0 % / 0,0 % |
| Vertrauen −1 | 20,5 % / 20,5 % | 15,1 % / 15,2 % | 0,2 / 0,2 | 0,7 / 0,7 | 252 / 249 | 411 / 414 | 0,0 / 0,0 | 0,0 % / 0,0 % |
| Vertrauen +1 | 24,4 % / 24,2 % | 77,5 % / 77,3 % | 0,3 / 0,4 | 0,6 / 0,6 | 229 / 226 | 460 / 463 | 0,0 / 0,0 | 3,0 % / 4,0 % |
| Ohne Tagesrhythmus | 59,6 % / 59,5 % | 46,6 % / 46,6 % | 2,7 / 2,7 | 0,2 / 0,2 | 399 / 399 | 0,0 / 0,0 | 156 / 156 | 24,0 % / 26,0 % |
| Warnung ohne Lenkung | 22,0 % / 22,0 % | 46,6 % / 46,6 % | 0,2 / 0,2 | 0,7 / 0,7 | 238 / 238 | 356 / 353 | 0,0 / 0,0 | 0,0 % / 0,0 % |
| Warnung ohne Aufstockung | 22,3 % / 22,2 % | 46,6 % / 46,6 % | 0,7 / 0,7 | 0,7 / 0,7 | 237 / 238 | 429 / 425 | 0,0 / 0,0 | 99,0 % / 97,0 % |
| Aufstockung ohne Warnung (ab 12 h) | 17,6 % / 17,4 % | 0,0 % / 0,0 % | 0,0 / 0,0 | 1,0 / 1,0 | 151 / 149 | 697 / 698 | 0,0 / 0,0 | 0,0 % / 0,0 % |

**Abweichung, ehrlich dokumentiert:**

- Anteil „losgegangen“ nach 12, 24 und 48 h: In allen 22 Szenarien beträgt die Differenz höchstens
  **0,3 Prozentpunkte**. Die Differenz zweier Mittel aus je 100 Läufen streut schon durch Zufall um etwa
  0,15 Prozentpunkte.
- PADM-Kette: gewarnt und verstanden nach 24 h weichen um höchstens 0,2 Prozentpunkte ab. Die Reaktionen
  (Anzahl informieren, horten) liegen meist innerhalb von 1 %. Die größte Differenz ist „informieren“ ohne
  Tagesrhythmus (2.664 gegen 2.632, 1,2 %).
- Lager, Abgewiesene, Resilienz-Flächen: Restlager im Supermarkt nach 72 h höchstens 7 von 2.000 Bedienungen
  auseinander, Abgewiesene höchstens 3, Flächen höchstens 0,1 Stunden.
- P(Kippen) liegt in allen Szenarien höchstens 3 Prozentpunkte auseinander (bei 100 Läufen ist das Zufall).
  Das Muster aus Nachtrag 7b kommt in beiden Sprachen heraus: Warnung ohne Aufstockung 99 % / 97 %, keine
  Warnung 49 % / 52 %, Aufstockung ohne Warnung 0 % / 0 %.
- Schlangen: Die größten mittleren Schlangen unterscheiden sich meist um wenige Personen (höchstens 3,4 bei
  Spitzen um 125). Ein Mittel aus 100 Läufen mit steilen Einzelverläufen ist an der Spitze ungenau.
- Abstand zum Kipppunkt: `05_kipppunkte.py` meldet 1,55× (Strom), 1,28× (+ Mobilfunk), 1,22× (+ Kälte) und
  0,61× (beides). Die Demo rechnet nur 12 Läufe je Faktor in Schritten von 0,25 und findet 1,60×, 1,38×, 1,05×
  und 0,55×. Mit dem JavaScript-Modell in Node, 40 Läufen je Faktor und Schritten von 0,1 ergeben sich 1,63×,
  1,29×, 1,14× und 0,63×. Das liegt nahe an den Bootstrap-Intervallen aus 05 (1,51–1,60; 1,22–1,33; 1,16–1,29;
  0,55–0,68), zwei Werte knapp außerhalb, weil 05 eine logistische Kurve anpasst und die Demo linear
  interpoliert. Die Reihenfolge der Szenarien ist dieselbe.
- Kritikalität bei Kapazität 0 (Tankstelle ohne Notstrom und ohne Diesel): Wie in `abm.py` wird durch
  mindestens 1 geteilt. Dann steht in der Ampel-Tabelle K = Zahl der Anstehenden, z. B. über 200.
  Ist ein Service ganz geschlossen (Ladenschluss), ist K = 0: Die Wartenden werden abgewiesen, das ist keine Überlast.
- Die Web-Demo zeigt im Gitter **einen** Lauf (Seed 1, „Neuer Lauf“ wählt einen anderen). Dieser
  einzelne Lauf kann vom Mittel abweichen. Das Prognose-Band zeigt, wie weit.

## Was die Demo nicht kann

- Das Modell, die Annahmen und ihre Grenzen sind dieselben wie in `abm.py`, siehe
  `ergebnisse/AENDERUNGEN_C.md` (Abschnitte „Grenzen“ und Nachträge 2 bis 7b). Die Demo fügt nur die
  Ampel-Schwellen hinzu. Gesetzte Annahmen sind unter anderem Öffnungszeiten, Nachtfaktor, Lagerbestände,
  Ruhezeit, Lenkung durch die Warnung und die Verdopplung der Anlaufstelle.
- Notstrom ist nur für Tankstelle und Apotheke/Arzt als Regler einstellbar; Supermarkt und Anlaufstelle
  bleiben beim Standard (100 % Notstrom).
- Das Lagebild (Bayes-Update) wird nicht live gerechnet, sondern aus `08_lagebild_bayes.py` angezeigt.
  Ändert man die Regler, ändert es sich nicht.
- Frühwarnsignale und das Bifurkationsdiagramm aus `05_kipppunkte.py` sind nicht eingebaut. Die Demo
  verweist auf sie.
- Die Gittergröße ist fest auf 50 × 50.
- Im Warnmix lassen sich die sechs behördlichen Kanäle an- und abwählen. Mundpropaganda unter Nachbarn und
  die eigene Informationssuche laufen immer mit. Die Empfangswahrscheinlichkeiten pro Stunde
  (`empfang_pro_stunde`) sind gesetzte Annahmen aus `abm.py` und nicht als Regler einstellbar.
- Die Reaktionswahl (handeln, abwarten, informieren, horten, verdrängen) ist eine Vereinfachung: Jeder Agent
  bewertet nur bei einem neuen Hinweisreiz neu. Die Wirkung der Reaktion auf die Rate ist geschätzt, die Dauer
  der Informationssuche (2 h) und die Menge eines Hortkaufs (3 Tage extra) sind gesetzt.
- Öffnungszeiten, Lager und Nachlieferung sind nicht als Regler einstellbar, nur Tag und Nacht als Ganzes.
