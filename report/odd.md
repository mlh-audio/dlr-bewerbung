# Modellbeschreibung nach ODD+D, mit TRACE

*Stand 18.12.2026 (Version 1). Gehört zum Bericht [report.md](report.md), Abschnitt 5.*

> **Alle Verhaltensdaten sind simuliert.** Das Modell ist ein Lern- und Demonstrationsmodell.
> Die Parameter des Verhaltens sind aus simulierten Befragungen geschätzt; Szenario-Werte sind
> Annahmen mit Quellen, deren Prüfstatus im [Annahmen-Register](annahmen_register.md) steht.

Diese Beschreibung folgt dem ODD-Protokoll (*Overview, Design concepts, Details*) in der
Fassung von Grimm et al. (2020). Für die Entscheidungen der Menschen nutzt sie die zusätzlichen
Fragen von ODD+D (Müller et al., 2013). Teil 2 ordnet die Prüfung des Modells nach TRACE
(Grimm et al., 2014). Alle drei Quellen sind **bibliografisch zu prüfen**.

Code: `abm.py` (Funktion `simuliere`), Python 3. Zahlen in Klammern sind Schlüssel in
`abm.STANDARD_SZENARIO` bzw. `daten/szenario.json`.

---

# Teil 1: ODD+D

## 1 Zweck und Muster

**Zweck.** Das Modell soll **Szenarien und Maßnahmen vergleichen**: Wie verändert sich in einem
großflächigen Stromausfall von 72 Stunden die Nachfrage der Bevölkerung nach Versorgung
(Supermarkt, Tankstelle, Apotheke/Arzt), Information und Hilfe (KAT-Leuchtturm, Rettungsdienst)?
Wo entstehen Engpässe, ob sie kippen, ob sich mehrere Stressoren gegenseitig verstärken und welche
Hebel die Versorgung verbessern. Es ist **kein Vorhersagemodell** für einen bestimmten Ausfall,
sondern ein Werkzeug, um Wirkungen relativ zueinander zu vergleichen und um zu zeigen, welche
Größen erhoben werden müssten. Ein zweiter Zweck ist methodisch: Es verbindet eine (simulierte)
Erhebung mit einem Modell, sodass jede Verhaltensregel auf eine Frage im Fragebogen zurückgeht.

**Muster.** Das Modell gilt für diesen Zweck als brauchbar, wenn es die zehn vorab festgelegten
Muster M1–M10 aus dokumentierten Ausfällen reproduziert ([validierung.md](validierung.md),
präregistriert mit SHA-256-Prüfwert). Beispiele: Nur rund 1 % nutzt die Leuchttürme (Berlin
2025, kalibriert, zählt nur als Kontrolle); Notunterkünfte bleiben weitgehend leer (Köpenick
2019, Texas 2021); gut ein Drittel der Radiohörenden wird erst nach mehr als zwei Stunden erreicht
(Spanien 2025); nach 5 Stunden weiß etwa die Hälfte Bescheid (Münsterland 2005).

## 2 Entitäten, Zustandsvariablen und Skalen

### 2.1 Entitäten

| Entität | Anzahl | Herkunft |
|---|---|---|
| **Person (Agent)** | 56.060 (Sankt Augustin); im Gitter-Modus 2.500 | synthetische Bevölkerung (`bevoelkerung/`), sonst Ziehung aus den simulierten Befragten |
| **Haushalt** | rund 27.800 | synthetische Bevölkerung; im Gitter-Modus ist jede Person ein Haushalt |
| **Wohnort (Zelle)** | 1.254 bewohnte 100-m-Zellen; im Gitter-Modus 50 × 50 | Zensus 2022 |
| **Funkzelle (Mast)** | 1-km-Zellen des Zensus-Gitters; im Gitter-Modus 10 × 10 Zellen je Mast (`mast_block`) | Annahme |
| **Service** | 4 Arten mit Kapazität: einkaufen, tanken, apotheke_arzt, anlaufstelle (KAT-Leuchtturm) | Kapazitäten je 2.500 Einwohner, auf die Stadt hochgerechnet (`einwohner_faktor`) |
| **Wärmestube** | Plätze am Leuchtturm (`waerme_plaetze`, 11 je 2.500 Ew.) | Annahme |
| **Rettungsdienst** | ein Zähler mit 0,5 Einsätzen je Stunde und 2.500 Ew. | Annahme |
| **Umwelt** | global: Uhrzeit, Außentemperatur, Netzverfügbarkeit, Wasser, Notstrom, Warnung | `daten/szenario.json` |

Im Raum-Modus (Karte `st_augustin/`) ordnet ein Gravitationsmodell die Nachfrage danach den echten
Orten zu; das ändert das Verhalten der Agenten nicht.

### 2.2 Zustandsvariablen der Person

**Statisch** (zu Beginn gesetzt, ändern sich nicht):

| Gruppe | Variablen | Herkunft |
|---|---|---|
| Soziodemografie | Alter, Geschlecht, Haushalt, Bezugsperson, Kinder im Haushalt, Auto, Bus, eingeschränkte Mobilität, Pflege, Stockwerk | synthetische Bevölkerung (Zensus 2022, Campus-File 2010) |
| Bewertung (PMT) | Bedrohungs- und Bewältigungsindex, Furcht, Schutzverantwortung | Hot-Deck aus simulierten Befragten (Altersklasse × Kinder × Auto) |
| Warnkette (PADM) | Vertrauen in Behörden, Hilfsorganisationen, Medien; Neigung zur Infosuche; **beachtet Warnungen**, **versteht Warnungen**, versteht die Sirene (je einmal gewürfelt) | Hot-Deck; Wahrscheinlichkeiten aus `parameter.json` |
| Kanäle | Warn-App, Cell Broadcast, soziale Medien, Batterieradio (auf 25 % gebracht), Autoradio, im Hörbereich einer Sirene | Hot-Deck, Annahmen |
| Ausstattung | Vorrat (Tage), Wasservorrat, Bargeld, Hausapotheke, Powerbank, Dauermedikation, strombetriebenes medizinisches Gerät, Heizung ohne Strom, Dämmung (Zeitkonstante τ), kennt den Leuchtturm | Hot-Deck, Annahmen, BBK-Regler |
| Persönliche Rate | Random Intercept *u* | gezogen aus N(0, σ²), σ geschätzt |

**Dynamisch** (ändern sich je Stunde):

| Gruppe | Variablen |
|---|---|
| Bedarf | Vorrat, Wasser, Innentemperatur, Kältegrad, Akku des Handys, Akku des Geräts, Medikamentenstunden, Bargeld, Dauer der aktuellen Versorgungslücke |
| Warnung | empfangen, erster Kanal, beachtet, verstanden, Wirkung der Warnung auf die Rate, Infosuche bis, Quelle der Info |
| Reaktion | Reaktionszustand (adaptiv, informieren, abwarten, maladaptiv als horten oder verdrängen) |
| Gänge | wartet, Wartezeit, Ziel, war schon einmal los, zuletzt draußen, Ruhezeit bis, in der Wärmestube bis |
| Akutfall | offen, schwer, Notruf abgesetzt |
| Abreise | will weg, weg |
| Wissen | weiß von geschlossenen Läden (Umweltreiz), kennt den Leuchtturm |
| Zähler | je versorgt, je am Leuchtturm, je lange Lücke, je verdrängt, Horten- und Infogänge |

**Services** führen Kapazität (nach Notstrom, Diesel, Öffnungszeit, Personal), Lager und die
Vorstunden-Merker „ausverkauft“, „eingeschränkt“ und „Stau“.

### 2.3 Skalen

- **Zeit:** 1 Schritt = 1 Stunde, 72 Schritte. Der Ausfall beginnt an einem Januartag um 6 Uhr;
  Schritt 1 ist 7 Uhr. Tag 8–17 Uhr, Nacht 22–7 Uhr.
- **Raum:** Personen wohnen in 100-m-Zellen. Bewegung wird nicht modelliert: Ein Gang ist ein
  Ereignis, das in derselben Stunde am Ziel ankommt.
- **Nachbarschaft:** die 8 nächsten Personen außerhalb des eigenen Haushalts (im Gitter die
  Moore-Nachbarschaft).

## 3 Prozessüberblick und Ablaufplanung

Je Stunde *h* laufen die Teilprozesse in dieser Reihenfolge. Innerhalb eines Teilprozesses werden
alle Personen **gleichzeitig** (vektorisiert) aktualisiert; jede Person sieht den Zustand der
anderen aus der Vorstunde. Wo knappe Kapazität verteilt wird, ist die Reihenfolge **zufällig**
(Schritt 8).

| Nr. | Teilprozess | Kurz |
|---|---|---|
| 0 | Nachlieferung | um 6 Uhr Lager auffüllen (Standard: 0) |
| 0a | Auskühlung | Innentemperatur nach Newton, Kältegrad; Wärmestube schützt |
| 0b | Verbrauch | Vorrat sinkt; Wasser nur, wenn kein Leitungswasser |
| 1 | Hinweisreize | Anteil der Nachbarn, die schon losgegangen sind; Umweltreiz |
| 2 | Empfang | je Kanal, dann Nachbarn, Lautsprecherwagen, Ende der Infosuche |
| 3 | Bedrohung | PMT-Bedrohung plus Kälte |
| 4 | Reaktion | multinomiales Logit, nur bei Auslösern neu |
| 5 | Losgehen | Hazardrate; Akutfälle, Notruf, Rettungsdienst; Geräte und Medikamente; Folgegänge nach Bedarf; Nacht- und Dunkelfaktor |
| 6 | Ziehen | wer in dieser Stunde losgeht |
| 7 | Ziel | multinomiales Logit mit Zusatzregeln |
| 8 | Bedienung | je Service in zufälliger Reihenfolge bis Kapazität und Lager; Bezahlen; Wärmestube |
| 9 | Abreise und Ausgabe | Haushalt reist ab; Kennzahlen der Stunde |

### 3.1 Wer wird bedient, wenn die Kapazität nicht reicht?

Für jeden Service und jede Stunde:

1. Alle Wartenden mit diesem Ziel werden **zufällig gemischt** (`rng.permutation`). Es gibt
   **keine Reihenfolge nach Ankunft** und keinen Vorrang für Akutfälle oder Ältere.
2. Jede Person verbraucht einen Teil der Kapazität: 1 für ein normales Anliegen, 0,25 für reine
   Infosuche am Leuchtturm (`info_aufwand`).
3. Bedient wird, solange die Summe der Aufwände die Kapazität nicht übersteigt **und** das Lager
   reicht (Summe der Mengen ≤ Lagerbestand). Geschlossene oder leere Services bedienen niemanden.
4. Wer bedient wird, muss bezahlen: mit Karte nur, wenn der Laden Notstrom hat und das Netz am Ort
   geht; sonst bar (40 € je Einkauf). Ohne Geld gelingt der Kauf mit 30 % (Anschreiben, Hilfe).
5. Wer nicht bedient wird, wartet weiter; nach 6 Stunden gibt er auf (`geduld_stunden`) und geht
   für 2 Stunden nicht wieder los.
6. Die Plätze der Wärmestube werden ebenfalls in zufälliger Reihenfolge vergeben.
7. Der Rettungsdienst sammelt Kapazität an (0,5 Einsätze je Stunde und 2.500 Ew.) und wählt
   zufällig unter den offenen Notrufen. *Ein Code-Kommentar spricht von „ältesten zuerst“, der
   Code zieht aber zufällig; der Report beschreibt das Verhalten des Codes.*

Die Zufallsreihenfolge ist eine bewusste Vereinfachung. Eine echte Warteschlange (wer zuerst
kommt) würde die Wartezeiten anders verteilen, die Zahl der Bedienten je Stunde aber nicht ändern.

## 4 Design-Konzepte

### 4.1 Theoretischer und empirischer Hintergrund (ODD+D I)

- **Theorie:** Protective Action Decision Model (PADM; Lindell & Perry, 2012) als Rahmen für den
  Weg der Information; Protection Motivation Theory (PMT; Rogers, 1975, 1983) für die Bewertung
  innerhalb dieses Rahmens. Bericht Abschnitt 1.
- **Umgesetzt:** Hinweisreize, Empfang über Kanäle, Beachten und Verstehen, Bedrohung und
  Bewältigung, Furcht, Reaktion als Zustand, Informationssuche mit Rückkopplung, Verhalten mit
  situativen Hindernissen (Auto, Mobilität, Pflege, Geld, Öffnungszeit, Dunkelheit).
- **Nicht umgesetzt:** soziale Normen als eigene Größe, Wahrnehmung der Akteure über Vertrauen
  hinaus, Schwellenverteilungen (Granovetter), gegenseitige Hilfe (Drury).
- **Empirische Grundlage:** Alle Verhaltensgewichte sind aus einer **simulierten** Befragung mit
  faktoriellen Vignetten und einem simulierten Serious Game geschätzt (`02_auswertung.py`).
  Infrastruktur- und Szenario-Werte stammen aus Berichten über reale Ausfälle (Quellen in
  `szenario.json`, Prüfstatus im Annahmen-Register).

### 4.2 Individuelle Entscheidung (ODD+D II.i)

- **Wer entscheidet:** die **Person** über Losgehen, Ziel und Reaktion; der **Haushalt** (über die
  Bezugsperson) über die Abreise.
- **Ziele:** implizit. Die Person handelt, um Vorrat, Wasser, Medikamente, Information, Wärme oder
  Hilfe zu bekommen; es gibt keine explizite Nutzenmaximierung über die Zeit.
- **Rationalität:** begrenzt und **empirisch**: Die Wahrscheinlichkeiten stammen aus statistischen
  Modellen der (simulierten) Befragung, nicht aus einer Optimierung. Drei Teilmodelle:
  1. *Ob* jemand losgeht: diskretes Hazardmodell (cloglog) mit Random Intercept,
     Rate je Stunde `exp(xβ + u) · h^β_logh`.
  2. *Wohin*: multinomiales Logit über fünf Ziele mit Zusatzregeln (geschlossen, dunkel oder unbekannt
     wird nicht angesteuert; ausverkauft oder gestaut in der Vorstunde gibt Abschläge).
  3. *Wie insgesamt*: multinomiales Logit über die Reaktion.
- **Anpassung:** Die Reaktion wird nur bei Auslösern neu gewählt (Beginn, erste Warnung, Umweltreiz,
  Kälte, Ende der Infosuche). Nach dem ersten Gang folgen weitere nur bei Bedarf: Vorrat oder Wasser
  unter einem Tag (Rate 0,2 je Stunde), Akutfall, Medikamente leer, Gerät leer.
- **Soziale Normen:** nur indirekt über den Nachbar-Effekt (Anteil der Nachbarn, die schon
  losgegangen sind, kumulativ, höchstens 75 %).
- **Raum und Zeit:** Uhrzeit und Dunkelheit dämpfen die Rate (Nacht × 0,15, Dämmerung × 0,6, nicht
  für Akutfälle). Die Dauer des Ausfalls wirkt als Hinweisreiz (log-Stunde im Hazard).
- **Unsicherheit:** Agenten kennen die Dauer des Ausfalls nicht und rechnen nicht mit ihr.

### 4.3 Lernen (ODD+D II.ii)

**Die Agenten lernen nicht.** Ihre Entscheidungsregeln und Gewichte bleiben über die 72 Stunden
gleich. Es gibt nur zwei Formen von Gedächtnis:

- Ein Service, der in der Vorstunde **ausverkauft, eingeschränkt oder gestaut** war, bekommt für
  eine Stunde einen Abschlag in der Zielwahl. Das gilt für alle gleich, die es wissen können.
- **Leuchtturm-Kenntnis:** Wer über einen Text- oder Sprachkanal gewarnt wurde (nicht über den
  Sirenenton) oder schon einmal dort war, kennt den Leuchtturm danach dauerhaft.

Das ist eine bewusste Entscheidung: Lernen über mehrere Krisen (Erfahrung aus der ersten Krise)
würde Daten zu Wiederholungsereignissen brauchen, die es nicht gibt.

### 4.4 Wahrnehmung (ODD+D II.iii)

Eine Person weiß:

- wie viele ihrer 8 Nachbarn schon losgegangen sind (fehlerfrei);
- ob Läden oder Tankstellen wegen des Ausfalls geschlossen oder ausverkauft sind (Umweltreiz), aber
  nur, wenn sie selbst schon unterwegs war, ein Nachbar unterwegs war oder sie gewarnt ist;
- ob sie gewarnt wurde, über welchen Kanal, und ob sie die Warnung beachtet und versteht;
- ihren eigenen Vorrat, Wasser, Akku, Bargeld, Temperatur und Gesundheitszustand (fehlerfrei);
- welche Services in der Vorstunde ausverkauft oder gestaut waren (für alle gleich).

Sie weiß **nicht**, wie lange der Ausfall dauert, wie lang die Schlange am Ziel jetzt ist und wie
viele Läden Notstrom haben.

### 4.5 Vorhersage (ODD+D II.iv)

**Keine.** Die Agenten machen keine Vorhersage über die Dauer des Ausfalls oder die Lage am Ziel.
Die Zeit seit Beginn wirkt nur als Hinweisreiz. Hortkäufe (mehr Vorrat als nötig) sind eine
Reaktion, keine Erwartungsbildung.

### 4.6 Interaktion (ODD+D II.v)

- **Direkt:** Nachbarn geben die Warnung mündlich weiter (Wahrscheinlichkeit × Anteil gewarnter
  Nachbarn); losgegangene Nachbarn erhöhen die eigene Rate (geschätzter Nachbar-Effekt).
- **Indirekt** über gemeinsame Ressourcen: Kapazität, Lager, Wärmeplätze und Rettungsdienst.
  Volle Läden werden ausverkauft und damit zum Umweltreiz für andere.
- Reichweite: 8 nächste Personen; Ressourcen gelten für die ganze Stadt (im Raum-Modus je Ort).

### 4.7 Kollektive (ODD+D II.vi)

- **Haushalt:** Über die Abreise entscheidet die Bezugsperson; fährt sie, fährt der ganze Haushalt
  mit einem Auto. Kinder übernehmen die Einstellungen der Bezugsperson. Sonst entscheidet jede
  Person für sich, auch innerhalb eines Haushalts.
- **Keine weiteren Kollektive:** keine Nachbarschaftsgruppen, Vereine oder Pflegebeziehungen über
  den Haushalt hinaus. Kollektive werden nicht im Lauf gebildet.

### 4.8 Heterogenität (ODD+D II.vii)

Heterogen sind alle statischen Variablen in 2.2: Soziodemografie und Haushalt (aus der
Bevölkerung), Einstellungen und Kanäle (aus den Befragten), Ausstattung (Befragte und Annahmen),
der Random Intercept und die Dämmung. Die **Entscheidungsregeln** sind für alle gleich; Unterschiede
entstehen über die Merkmale in diesen Regeln.

### 4.9 Stochastizität (ODD+D II.viii)

Jeder Lauf hat einen Seed; daraus entsteht ein Zufallsgenerator (`numpy.random.default_rng`). Zufall
steckt in:

| Prozess | Wann |
|---|---|
| Wahl des Bevölkerungs-Replikats (Lauf *s* nutzt Replikat *s* mod 20 + 1) | Start |
| Random Intercept, Dämmung, Akku-Startwert, Kanalbesitz-Auffüllung (Batterieradio, BBK) | Start |
| Beachten und Verstehen je Person | Start |
| Empfang je Kanal und Stunde; erster Kanal unter mehreren Treffern | stündlich |
| Mündliche Warnung, Lautsprecherwagen | stündlich |
| Reaktionswahl | bei Auslösern |
| Losgehen (Bernoulli mit Hazard-Wahrscheinlichkeit) | stündlich |
| Akutfall, schwer oder leicht, Hausapotheke löst ihn | stündlich |
| Zielwahl | beim Losgehen |
| Reihenfolge der Bedienung, Wärmeplätze, Rettungsdienst | stündlich |
| Bezahlen ohne Geld (30 %) | bei Bedienung |
| Ruhezeit nach dem Gang (8–36 h, gestreut) und Aufenthalt in der Wärmestube (4–8 h) | nach Ereignis |

**Seeds:** Monte-Carlo-Läufe nutzen Seed, Seed + 1, … Szenarien werden mit denselben Seeds
gerechnet (*common random numbers*), damit Unterschiede zwischen Szenarien nicht vom Zufall kommen.
Das 2⁴-Design und die Hebel nutzen diese Paarung für gepaarte Differenzen. Die synthetische
Bevölkerung ist ebenfalls reproduzierbar (fester Basis-Seed in `bevoelkerung/`).

### 4.10 Beobachtung (ODD+D II.ix)

Je Stunde gibt `simuliere` u. a. aus: Anteil losgegangen, Wartende, Nachfrage und Kapazität je
Service, Kritikalität K = Nachfrage / effektive Kapazität, Versorgungsgrad, Schutzgrad, Servicegrad,
Anteil mit Netz, mit leerem Akku, ohne Wasser, Anteil gewarnt, beachtet, verstanden, abgereist,
Wartende an überlasteten Orten. Daraus abgeleitet:

| Kennzahl | Definition |
|---|---|
| Versorgungsgrad | Anteil, der weder ansteht noch ohne Essen oder ohne Wasser ist |
| Schutzgrad | Anteil ohne offenen Akutfall, ohne leere Dauermedikation und ohne starke Auskühlung |
| Servicegrad | Bediente / Anstehende je Stunde |
| Verlust | Fläche über der Kurve eines Grades in Stunden (z. B. Versorgungsverlust) |
| ≥ 12 h unversorgt | Anteil, der mindestens 12 Stunden am Stück ohne Essen oder Wasser war |
| Wartestunden an überlasteten Orten je Ew. | Summe der Wartestunden an Orten mit K > 1, je Einwohner |
| Kippen | Leuchtturm mindestens 3 Stunden am Stück mit K > 1 |
| Compound-Überschuss | C3 − R0 − Σ(Bᵢ − R0) aus dem 2⁴-Design |

Standard: 30 Läufe je Szenario, 20 je Zelle im 2⁴-Design, 10 je Punkt in Kapazitäts- und
Dosis-Wirkungs-Kurven. Intervalle per Bootstrap über die Läufe.

### 4.11 Emergenz

**Emergent** (nicht vorgegeben): Schlangen und Überlastung, Ausverkauf und die daraus folgenden
Umweltreize, Ausbreitung der Warnung über Nachbarn, Suchverkehr, Versorgungslücken, die Wirkung
der Hebel und das Zusammenwirken der Stressoren. **Vorgegeben:** Netzverfügbarkeit, Notstrom und
Diesel, Wasser, Temperatur, Warnzeitpunkt, Kapazitäten.

## 5 Initialisierung

1. Bevölkerung laden: Replikat *s* mod 20 + 1 der synthetischen Bevölkerung (Campus-File-Seed,
   sonst Ersatz-Seed). Ohne Bevölkerung bricht der Gesamtlauf ab; den Gitter-Modus muss man
   ausdrücklich wählen (`--gitter`).
2. Einstellungen kommen per Hot-Deck von einem simulierten Befragten derselben Zelle aus
   Altersklasse, Kinder- und Autostatus.
3. Regler anwenden: Batterieradio auf 25 % bringen, BBK-Vorsorge für 10 % der Haushalte
   (10 Tage Essen und Wasser, Batterieradio, Bargeld, Hausapotheke, Powerbank); Kampagne und
   Vertrauen, wenn gesetzt.
4. Startwerte: Innentemperatur 20 °C, Handy-Akku 30–100 %, Bargeld je nach Befragung, Netz 100 %,
   Lager voll, niemand gewarnt, alle zu Hause.
5. Kapazitäten mit `einwohner_faktor` = Einwohner / 2.500 hochrechnen.

Die Initialisierung ist je Lauf zufällig, aber durch den Seed reproduzierbar.

## 6 Eingangsdaten

Zeitlich veränderliche Treiber stehen in `daten/szenario.json`, jeweils mit Begründung und Quelle:

| Treiber | Grundszenario R0 |
|---|---|
| Außentemperatur | tags 3 °C, nachts 0 °C; Kältewelle (B1) ab 36 h −8/−12 °C |
| Mobilfunk | `berlin_aggregate`: 100 % → 10 % (1 h) → 15 % (2 h) → 25 % (4 h) → 35 % (8 h) → 55 % (24 h) → 70 % (48 h) |
| Notstrom | Läden 8 %, Tankstellen 2 %, Apotheken 5 %, Leuchtturm 100 %; Diesel nach 20 h leer, Nachschub nur für den Leuchtturm |
| Rest ohne Strom | Läden 15 %, Apotheken 20 %, Leuchtturm 50 % der Kapazität |
| Wasser | Leitungswasser 95 % ab 24 h, 85 % ab 48 h; oberhalb des 6. Stocks früher |
| Warnung | ab 3 h; Lautsprecherwagen ab 5 h, tags |
| Leuchttürme | ab 2 h besetzt, 4 Kräfte; nach der Warnung verstärkt (× 2, Vorlauf 6 h) |
| Öffnungszeiten | Supermarkt 7–21, Tankstelle 6–22, Apotheke 8–20 Uhr, Leuchtturm rund um die Uhr |

## 7 Submodelle

Jedes Submodell mit Gleichung und Herkunft der Parameter (S = geschätzt, K = kalibriert,
A = Annahme, L = Literatur). Werte und Quellen stehen im Annahmen-Register.

**7.1 Auskühlung (A/L).** Newton: T(h+1) = T(h) + (T_außen − T(h)) / τ, τ je Haushalt 60–150 h.
Heizung ohne Strom hält 18 °C. Kältegrad = (16 − T) / 4, begrenzt auf 0–2; in der Wärmestube 0.

**7.2 Verbrauch (A).** Vorrat sinkt um 1/24 Tag je Stunde, bei Kälte × 1,25. Wasser nur, wenn kein
Leitungswasser fließt.

**7.3 Hinweisreize (S/A).** Nachbar-Effekt = Anteil der 8 Nachbarn, die seit Beginn losgegangen
sind, höchstens 75 %. Umweltreiz, wenn Läden oder Tankstellen unter 50 % ihrer Kapazität fallen oder
in der Vorstunde ausverkauft waren, für Personen, die es wissen können.

**7.4 Empfang (A, L).** Je Kanal und Stunde mit Wahrscheinlichkeit p (App 0,9, Cell Broadcast 0,95,
Radio 0,3, Batterieradio 0,3, Sirene 0,8, soziale Medien 0,4, Nachbarn 0,3). App, Cell Broadcast und
soziale Medien brauchen Netz am Wohnort und Akku. Das Autoradio hört nur, wer im Auto sitzt (in der
Vorstunde unterwegs oder 5 % je Stunde). Die Sirene ertönt nur in der Warnstunde und erreicht 60 %.
Lautsprecherwagen 5 % je Stunde, tags, ab 2 h nach der Warnung. Mündlich: p × Anteil gewarnter
Nachbarn.

**7.5 Beachten und Verstehen (S).** Logit auf das Vertrauen in Behörden, einmal je Person
gewürfelt; Verstehen setzt Beachten voraus. Die Sirene wird mit Faktor 0,3 verstanden.

**7.6 Reaktion (S).** Multinomiales Logit (Referenz adaptiv) mit Bedrohung, Bewältigung, ihrer
Interaktion, Furcht, Vertrauen, Schutzverantwortung, Infosuche, Warnung, Umweltreiz und Nachbarn.
Maladaptiv teilt sich in horten und verdrängen (Anteile aus der Befragung).

**7.7 Losgehen (S).** p = 1 − exp(−exp(η)), η = xβ + u + β_logh · log h + Warnwirkung + Reaktion
(Hazardmodell aus `02_auswertung.py`, Format-Effekt des Spiels eingerechnet). Multipliziert mit
Nacht- (0,15) und Dunkelfaktor (0,6). Nach einem Gang Ruhezeit 8–36 h (gestreut, abhängig vom
Vorrat); weitere Gänge nur nach Bedarf (7.8).

**7.8 Bedarf und Akutfälle (A).** Folgegang mit Rate 0,2, wenn Vorrat oder Wasser unter einem Tag.
Akutfall 1 % je Person und Tag (Kinder × 2), Hausapotheke löst die Hälfte, 30 % sind schwer und
brauchen Notruf und Rettungsdienst. Gerät ohne Strom hält 8 h, Dauermedikation reicht nach Vorrat.

**7.9 Zielwahl (S/A/K).** Multinomiales Logit über einkaufen, tanken, apotheke_arzt, anlaufstelle,
gebiet_verlassen, dazu Boni (Akutfall → Arzt, Gerät → Leuchtturm, Kälte → Wärmestube und Abreise,
Warnung lenkt zu Apotheke und Leuchtturm) und Abschläge (ausverkauft, Stau, ohne Geld). Geschlossen
oder dunkel = nicht wählbar; Leuchtturm unbekannt = Abschlag 1,5. Nutzen der Anlaufstelle um −6
verschoben (**kalibriert** an Berlin 2025, Bericht 5.3).

**7.10 Bedienung (A).** Siehe 3.1.

**7.11 Abreise (S/A).** Die Bezugsperson entscheidet; Voraussetzung Auto oder Bus und keine
Pflege- oder Mobilitätshindernisse. Ohne Diesel an Tankstellen tankt nur ein Teil vor der Abreise.

---

# Teil 2: TRACE

TRACE (*TRAnsparent and Comprehensive model Evaludation*, Grimm et al., 2014, prüfen) ordnet, wie
ein Modell geprüft wurde. Hier mit Verweis auf die Dokumente, in denen es steht.

| TRACE-Element | Was gezeigt wird | Wo |
|---|---|---|
| 1 Problemformulierung | Fragestellung, Zweck, Nutzer | Bericht Abschnitt 1; ODD Abschnitt 1 |
| 2 Modellbeschreibung | ODD+D | diese Datei, Teil 1 |
| 3 Datenauswertung | Messmodell, Hazard- und Logit-Modelle, Parameter Recovery (94 von 101 wahren Werten im 95-%-Intervall) | Bericht Abschnitt 4; `ergebnisse/parameter_recovery.csv` |
| 4 Konzeptuelle Modellbewertung | Theoriegrafik, Kettenprüfung (Fehlerbaum je Bedarf), zwei Reviews der Mechanik | `report/bilder/pmt_padm_kette.png`, `report/ketten_pruefung.md`, `report/review.md`, `report/review_2.md`, `report/review_3_logik.md` |
| 5 Implementierungsprüfung | Python gegen JavaScript (Web-Demo) bei gleichen Szenarien; Prüfskripte für Codebook und Bevölkerung; Gegencheck nach dem Umbau | `web/vergleich_ergebnis.md`, `survey/codebook_pruefen.py`, `bevoelkerung/pruefen.py`, `report/gegencheck_nachtrag10.md` |
| 6 Modellausgabe-Verifikation | Plausibilität der Ausgaben, Statistikprüfung (Power, Kipppunkt-Intervalle, Zahl der Läufe) | `report/statistik_pruefung.md` |
| 7 Modellanalyse | Morris-Screening (18 Annahmen), Sobol-Indizes (5 Annahmen), Puls-Test auf Hysterese, 2⁴-Design | `validierung/`, Bericht 7.2–7.3, 9.4 |
| 8 Modellausgabe-Validierung | zehn präregistrierte Muster aus sechs Ereignissen; kein Muster rot, M1 nur Kontrolle | `report/validierung.md`, `validierung/praeregistrierung_sha256.txt` |
| Querschnitt | Herkunft und Prüfstatus jeder Annahme; vollständiger Lauf und Ersatz-Seed | `report/annahmen_register.md`, `report/gesamtcheck_v2.md` |

**Was TRACE hier nicht abdeckt:** Es gibt keine Validierung an echten Verhaltensdaten aus
Sankt Augustin, und die Prüfungen 3, 6 und 7 nutzen Daten, die das Modell selbst erzeugt hat.

## Quellen (alle bibliografisch zu prüfen)

- Grimm, V., Railsback, S. F., Vincenot, C. E., et al. (2020). The ODD protocol for describing
  agent-based and other simulation models: A second update. *Journal of Artificial Societies and
  Social Simulation, 23*(2), 7.
- Müller, B., Bohn, F., Dreßler, G., et al. (2013). Describing human decisions in agent-based
  models – ODD + D, an extension of the ODD protocol. *Environmental Modelling & Software, 48*,
  37–48.
- Grimm, V., Augusiak, J., Focks, A., et al. (2014). Towards better modelling and decision
  support: Documenting model development, testing, and analysis using TRACE. *Ecological
  Modelling, 280*, 129–139.
- Lindell, M. K. & Perry, R. W. (2012). The Protective Action Decision Model: Theoretical
  modifications and additional evidence. *Risk Analysis, 32*(4), 616–632.
- Rogers, R. W. (1975, 1983), siehe Bericht.
