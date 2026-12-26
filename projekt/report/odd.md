# Modellbeschreibung nach ODD+D, mit TRACE

*Stand 20.12.2026 (Version 2, Zweig `v2`; Version 1 = Tag `v1.0`). Gehört zum Bericht
[report.md](report.md), Abschnitte 5 und 10.*

> **Alle Verhaltensdaten sind simuliert.** Das Modell ist ein Lern- und Demonstrationsmodell.
> Die Parameter des Verhaltens sind aus simulierten Befragungen geschätzt. Szenario-Werte sind
> Annahmen mit Quellen. Ihren Prüfstatus zeigt das Annahmen-Register: Version 1 in
> [annahmen_register.md](annahmen_register.md), Version 2 in
> [annahmen_register_v2.md](annahmen_register_v2.md) (automatisch aus `daten/szenario.json`
> erzeugt).

Diese Beschreibung folgt dem ODD-Protokoll (*Overview, Design concepts, Details*) in der Fassung
von Grimm et al. (2020). Für die Entscheidungen der Menschen nutzt sie die Zusatzfragen von ODD+D
(Müller et al., 2013). Teil 2 ordnet die Prüfung des Modells nach TRACE (Grimm et al., 2014).
Die Simulationsexperimente beschreibt [stress.md](stress.md) nach STRESS-ABS, die geplante
Online-Befragung [cherries.md](cherries.md) nach CHERRIES.

**Code:** `abm.py`, Funktion `simuliere`, Python 3.10. Zahlen in Klammern sind Schlüssel in
`abm.STANDARD_SZENARIO` bzw. `daten/szenario.json`.

**Zwei Fassungen, ein Code.** Version 2 (V2) baut auf Version 1 (V1) auf. Jeder neue Baustein
steckt hinter einem Schalter, dessen Standardwert das V1-Verhalten ist. Ein Test
(`tests/test_v1_gleichheit.py`) prüft nach jeder Änderung, dass `abm.py` mit V1-Einstellungen
**bitgleich** wie der Tag `v1.0` rechnet. Das gilt auf dem Gitter und mit der Bevölkerung, mit 1
und mit 8 Prozessen. Die Studien von Version 2 rechnen mit der **V2-Basis**
(`szenario.json → v2_basis`), in der alle Bausteine eingeschaltet sind. Was nur für V2 gilt, ist
mit **[V2]** markiert.

---

# Teil 1: ODD+D

## 1 Zweck und Muster

**Zweck.** Das Modell soll **Szenarien und Maßnahmen vergleichen**. Die Frage ist, wie sich in einem
großflächigen Stromausfall von 72 Stunden die Nachfrage der Bevölkerung verändert: nach Versorgung
(Supermarkt, Tankstelle, Apotheke/Arzt), nach Information und nach Hilfe (KAT-Leuchtturm,
Rettungsdienst). Dazu kommen vier Fragen: Wo entstehen Engpässe? Kippen sie? Verstärken sich
mehrere Stressoren gegenseitig? Welche Hebel verbessern die Versorgung?

**[V2] Zweck von Version 2.** Version 2 fragt nach der **Verteilung**: Wen trifft eine
Krisenverkettung? Trägt eine verletzliche Gruppe einen Compound-Effekt über die Summe der
Einzeleffekte hinaus? Hauptgruppe sind Alleinlebende ab 75 in Privathaushalten. Dazu kommt die
Frage nach dem Herdenschutz: Schützt die Vorsorge der anderen auch die, die selbst nicht
vorsorgen? Beides ist vorab registriert (OSF, <https://osf.io/kb58w/> und <https://osf.io/b6zva/>).

Das Modell ist **kein Vorhersagemodell** für einen bestimmten Ausfall. Es ist ein Werkzeug, um
Wirkungen relativ zueinander zu vergleichen und um zu zeigen, welche Größen man erheben müsste.
Ein zweiter Zweck ist methodisch: Es verbindet eine (simulierte) Erhebung mit einem Modell. So geht
jede Verhaltensregel auf eine Frage im Fragebogen zurück.

**Muster.** Das Modell gilt für diesen Zweck als brauchbar, wenn es die zehn vorab festgelegten
Muster M1–M10 aus dokumentierten Ausfällen reproduziert ([validierung.md](validierung.md),
präregistriert mit SHA-256-Prüfwert). Beispiele:
- Nur rund 1 % nutzt die Leuchttürme (Berlin 2025; kalibriert, zählt nur als Kontrolle).
- Notunterkünfte bleiben weitgehend leer (Köpenick 2019, Texas 2021).
- Gut ein Drittel der Radiohörenden wird erst nach mehr als zwei Stunden erreicht (Spanien 2025).
- Nach 5 Stunden weiß etwa die Hälfte Bescheid (Münsterland 2005).

**[V2]** Dazu kommt das Muster M11: Einsätze wegen Sauerstoff- und Beatmungsgeräten (Berlin 2026).
Weil der Modellwert vorher bekannt war, ist M11 ausdrücklich kein blinder Test.

## 2 Entitäten, Zustandsvariablen und Skalen

### 2.1 Entitäten

| Entität | Anzahl | Herkunft |
|---|---|---|
| **Person (Agent)** | 56.060 (Sankt Augustin); im Gitter-Modus 2.500 | synthetische Bevölkerung (`bevoelkerung/`), sonst Ziehung aus den simulierten Befragten |
| **Haushalt** | 27.819 | synthetische Bevölkerung; im Gitter-Modus ist jede Person ein Haushalt |
| **Wohnort (Zelle)** | 1.254 bewohnte 100-m-Zellen; im Gitter-Modus 50 × 50 | Zensus 2022 |
| **Mobilfunkmast** | V1: 38 schematische Masten, einer je 1-km-Zelle. **[V2]** 22 Masten aus der Zählung der EMF-Datenbank je 1-km-Zelle (`mast_quelle = "emf_1km"`), jeder gewichtet mit der Zahl der Standorte | V1 Annahme; V2 BNetzA, nur aggregiert |
| **Service** | 4 Arten mit Kapazität: einkaufen, tanken, apotheke_arzt, anlaufstelle (KAT-Leuchtturm) | Kapazitäten je 2.500 Einwohner, auf die Stadt hochgerechnet (`einwohner_faktor`) |
| **Wärmestube** | Plätze am Leuchtturm (`waerme_plaetze`, 11 je 2.500 Ew.) | Annahme |
| **Rettungsdienst** | V1: ein Zähler mit 0,5 Einsätzen je Stunde und 2.500 Ew. **[V2]** Pool aus Rettungswagen (RTW): 4 tags, 3 nachts, ab Stunde 6 zwei zur Verstärkung (`rd_pool`) | Annahme; Hilfsfrist aus dem Rettungsdienstbedarfsplan |
| **[V2] Kliniken** | Kinderklinik in der Stadt (nur Kinder); Notaufnahmen außerhalb (Helios Klinikum Siegburg, Universitätsklinikum Bonn) mit Fahrzeit; Dialyse außerhalb (Annahme: Siegburg) | `st_augustin/daten/kritis.json` |
| **[V2] Feuerwehr und Hilfsorganisationen** | ein gemeinsamer Personalpool, 11 Kräfte je 2.500 Ew. (`fw_pool`) | Annahme, Spanne 7–18 |
| **[V2] Pflegeheime** | 4 Heime ohne eigenen Notstrom mit 167, 106, 261 und 49 Bewohnern | `kritis.json`; Bewohner aus der Bevölkerung |
| **[V2] Ambulante Pflegedienste** | 16 Dienste mit ihren Klienten (Schicht P) | `bevoelkerung/netzwerk.py`, Annahme |
| **[V2] Digitale Nachbarschaftsgruppen** | Gruppen von Haushalten (Schicht D) | `netzwerk.py`, Annahme |
| **Umwelt** | global: Uhrzeit, Außentemperatur, Netzverfügbarkeit, Wasser, Notstrom, Warnung | `daten/szenario.json` |

Im Raum-Modus (Karte `st_augustin/`) ordnet ein Gravitationsmodell die Nachfrage den echten Orten
zu. Das ändert das Verhalten der Agenten nicht.

**[V2] Soziales Netz.** Knoten sind Haushalte; Personen erben die Kanten ihres Haushalts. Das Netz
lehnt sich an Guarino et al. (2021) an. Jedes Paar steht in höchstens einer der Schichten F, N und
B (Vorrang F vor N vor B).

| Schicht | Inhalt | Gewicht | Umfang |
|---|---|---|---|
| N | Hausgemeinschaft (Näherung: Pseudo-Gebäude zu 6 Wohnungen) und nahe Nachbarn | 1,0 / 0,5 | Grad 7,0 je Haushalt (davon Haus 3,1) |
| F | Familie in der Stadt | 1,0 | Grad 1,0 |
| B | Bekannte (Homophilie nach Alter, Abstand) | 0,5 | Grad 2,8 |
| P | Haushalt × Pflegedienst (bipartit) | – | 2,3 % der Personen |
| D | Haushalt × digitale Gruppe (bipartit) | – | 16,9 % der Personen |

8,5 % der Haushalte sind isoliert, haben also weder Familie noch Bekannte. Ihre
Nachbarschaftskanten zählen nur mit dem Faktor 0,25 (`n_isoliert`, Spanne 0–0,5). Alle Größen des
Netzes sind Annahmen mit Spanne (`bevoelkerung/netz_annahmen.json`). In Version 1 ist die
Nachbarschaft dagegen die Menge der 8 nächsten Personen außerhalb des eigenen Haushalts.

### 2.2 Zustandsvariablen der Person

**Statisch** (zu Beginn gesetzt, ändern sich nicht):

| Gruppe | Variablen | Herkunft |
|---|---|---|
| Soziodemografie | Alter, Geschlecht, Haushalt, Bezugsperson, Kinder im Haushalt, Auto, Bus, eingeschränkte Mobilität, Pflegeverantwortung, Stockwerk | synthetische Bevölkerung (Zensus 2022, Campus-File 2010) |
| **[V2]** Pflege und Gruppen | `pflegebedarf` (Pflegestatistik 2025 nach Alter, Geschlecht und Wohnform), Pflegeart (2 = ambulant, 4 = Heim), Gruppen G1–G4 | `bevoelkerung/merkmale.py` (Merkmale v2) |
| **[V2]** Netz | Kanten je Schicht, isoliert, Verwandte außerhalb, Pflegedienst, digitale Gruppe | `bevoelkerung/netzwerk.py` |
| Bewertung (PMT) | Bedrohungs- und Bewältigungsindex, Furcht, Schutzverantwortung | Hot-Deck aus simulierten Befragten (Altersklasse × Kinder × Auto) |
| Warnkette (PADM) | Vertrauen in Behörden, Hilfsorganisationen, Medien; Neigung zur Infosuche; **beachtet Warnungen**, **versteht Warnungen**, versteht die Sirene (je einmal gewürfelt) | Hot-Deck; Wahrscheinlichkeiten aus `parameter.json` |
| Kanäle | Warn-App, Cell Broadcast, soziale Medien, Batterieradio (auf 25 % gebracht), Autoradio, im Hörbereich einer Sirene | Hot-Deck, Annahmen |
| Ausstattung | Vorrat (Tage), Wasservorrat, Bargeld, Hausapotheke, Powerbank, Dauermedikation, strombetriebenes medizinisches Gerät, Heizung ohne Strom, Dämmung (Zeitkonstante τ), kennt den Leuchtturm. **[V2]** Tank voll genug (60 % der Haushalte mit Auto), Laufzeit des Geräte-Akkus (4–24 h; die Hälfte hat einen Ersatzakku), Dialysepflicht (0,11 %) | Hot-Deck, Annahmen, BBK-Regler |
| Persönliche Rate | Random Intercept *u* | gezogen aus N(0, σ²), σ geschätzt |

**Dynamisch** (ändern sich je Stunde):

| Gruppe | Variablen |
|---|---|
| Bedarf | Vorrat, Wasser, Innentemperatur, Kältegrad, Akku des Handys, Akku des Geräts, Medikamentenstunden, Bargeld, Dauer der aktuellen Versorgungslücke. **[V2]** Leitung eingefroren, Frostsumme, nächste Dialyse fällig |
| Warnung | empfangen, erster Kanal, beachtet, verstanden, Wirkung der Warnung auf die Rate, Infosuche bis, Quelle der Info |
| Reaktion | Reaktionszustand (adaptiv, informieren, abwarten, maladaptiv als horten oder verdrängen) |
| Gänge | wartet, Wartezeit, Ziel, war schon einmal los, zuletzt draußen, Ruhezeit bis, in der Wärmestube bis |
| Notfall | Akutfall offen, schwer, Notruf abgesetzt. **[V2]** Klasse RD1 (lebensbedrohlich) oder RD2, Wartezeit auf den RTW |
| Abreise | will weg, weg |
| Wissen | weiß von geschlossenen Läden (Umweltreiz), kennt den Leuchtturm |
| **[V2]** Netz | Restbudget als Helfer (höchstens 48 Personenstunden), zuletzt nachgesehen, zuletzt vom Pflegedienst besucht, Hilfe dringend gemeldet |
| Zähler | je versorgt, je am Leuchtturm, je lange Lücke, je verdrängt, Horten- und Infogänge. **[V2]** gleichzeitige Mängel, Serie der Mangelstunden, Kältestunden, Stunden mit offenem schwerem Notfall |

**Services** führen Kapazität (nach Notstrom, Diesel, Öffnungszeit, Personal), Lager und die
Vorstunden-Merker „ausverkauft“, „eingeschränkt“ und „Stau“. **[V2] Pools** führen je RTW die
Uhrzeit „frei ab“, die verfügbaren Kräfte der Feuerwehr, die Versorgung jedes Heims mit Aggregat
und Diesel sowie das Personal je Pflegedienst.

### 2.3 Skalen

- **Zeit:** 1 Schritt = 1 Stunde, 72 Schritte. Der Ausfall beginnt an einem Januartag um 6 Uhr,
  Schritt 1 ist 7 Uhr. Tag ist 8–17 Uhr, Nacht 22–7 Uhr.
- **Raum:** Personen wohnen in 100-m-Zellen. Bewegung wird nicht modelliert: Ein Gang ist ein
  Ereignis, das in derselben Stunde am Ziel ankommt. **[V2]** Fahrzeiten zu Kliniken außerhalb
  gehen in die Bindungszeit der RTW ein (im Ausfall × 1,25). Eine Warnung wird „persönlich“ bis
  1 km Abstand weitergegeben.
- **Nachbarschaft:** V1 die 8 nächsten Personen außerhalb des eigenen Haushalts (im Gitter die
  Moore-Nachbarschaft). **[V2]** die Schichten des Netzes (2.1).

## 3 Prozessüberblick und Ablaufplanung

Je Stunde *h* laufen die Teilprozesse in dieser Reihenfolge. Innerhalb eines Teilprozesses werden
alle Personen **gleichzeitig** (vektorisiert) aktualisiert; jede Person sieht den Zustand der
anderen aus der Vorstunde. An den vier Services wird knappe Kapazität in **zufälliger** Reihenfolge
verteilt. Die Pools von Version 2 bedienen dagegen nach Vorrang (3.1).

| Nr. | Teilprozess | Kurz |
|---|---|---|
| – | Infrastruktur der Stunde | Mobilfunk je Mast (**[V2]** mit Redundanz, bei Frost schwächer), Handy-Akku (**[V2]** in Kälte schneller leer), Leitungswasser (**[V2]** außer bei eingefrorener Leitung), Öffnung der Services |
| 0 | Nachlieferung | um 6 Uhr Lager auffüllen (Standard: 0) |
| 0a | Auskühlung | Innentemperatur nach Newton, Kältegrad; die Wärmestube schützt. **[V2]** Heime kühlen langsamer aus und halten die Wärme, solange ihr Aggregat läuft |
| 0b | Verbrauch | Vorrat sinkt; Wasser nur, wenn kein Leitungswasser fließt. **[V2] Nachbarschaftshilfe** gibt Essen und Wasser an Bedürftige |
| 1 | Hinweisreize | Nachbar-Effekt (V1: Anteil der 8 Nachbarn; **[V2]** Kontakte in N, F und B, erst ab 2 Kontakten); Umweltreiz |
| 2 | Empfang | je Kanal, dann Nachbarn (**[V2]** Haus, persönlich, Telefon, digitale Gruppe), Lautsprecherwagen, Ende der Infosuche |
| 3 | Bedrohung | PMT-Bedrohung plus Kälte |
| 4 | Reaktion | multinomiales Logit, nur bei Auslösern neu |
| 5 | Losgehen und Notfälle | Hazardrate; Akutfälle und Notruf. **[V2]** Notfälle aus der Grundrate, Nachsehen bei Älteren, Pflegedienst-Besuche, Dialyse, RTW-Pool mit Krankentransporten, Feuerwehr-Pool. Dazu Geräte und Medikamente, Folgegänge nach Bedarf, Nacht- und Dunkelfaktor |
| 6 | Ziehen | wer in dieser Stunde losgeht |
| 7 | Ziel | multinomiales Logit mit Zusatzregeln |
| 8 | Bedienung | je Service in zufälliger Reihenfolge bis Kapazität und Lager; Bezahlen; Wärmestube. **[V2]** Kapazität des Leuchtturms × Faktor der Feuerwehr; ein schwerer Fall in der Schlange setzt sofort den Notruf ab |
| 9 | Abreise und Ausgabe | Haushalt reist ab (**[V2]** nur mit Ziel und genug Sprit); Kennzahlen der Stunde; **[V2]** Mängel je Person und Gruppe |

### 3.1 Wer wird bedient, wenn die Kapazität nicht reicht?

Für die vier Services und jede Stunde:

1. Alle Wartenden mit diesem Ziel werden **zufällig gemischt** (`rng.permutation`). Es gibt
   **keine Reihenfolge nach Ankunft** und keinen Vorrang für Ältere.
2. Jede Person verbraucht einen Teil der Kapazität: 1 für ein normales Anliegen, 0,25 für reine
   Infosuche am Leuchtturm (`info_aufwand`).
3. Bedient wird, solange die Summe der Aufwände die Kapazität nicht übersteigt **und** das Lager
   reicht (Summe der Mengen ≤ Lagerbestand). Geschlossene oder leere Services bedienen niemanden.
4. Wer bedient wird, muss bezahlen: mit Karte nur, wenn der Laden Notstrom hat und das Netz am Ort
   geht, sonst bar (40 € je Einkauf). Ohne Geld gelingt der Kauf mit 30 % (Anschreiben, Hilfe).
5. Wer nicht bedient wird, wartet weiter. Nach 6 Stunden gibt die Person auf (`geduld_stunden`)
   und geht für 2 Stunden nicht wieder los.
6. Die Plätze der Wärmestube werden ebenfalls in zufälliger Reihenfolge vergeben.

Für Rettungsdienst, Feuerwehr und Pflege:

7. **Rettungsdienst V1:** Er sammelt Kapazität an (0,5 Einsätze je Stunde und 2.500 Ew.) und
   wählt zufällig unter den offenen Notrufen.
8. **[V2] RTW-Pool:** Wartende Notrufe werden nach Vorrang bedient: RD1 vor RD2, innerhalb einer
   Klasse die ältesten zuerst. Ein Fahrzeug nimmt einen Einsatz, sobald es frei ist. Es ist dann
   gebunden für Anfahrt (8 min), Versorgung (20 min), Fahrt zur Klinik, Übergabe und Rückfahrt;
   alle Fahrzeiten zählen × 1,25. Krankentransporte (1,3 je Stunde und 100.000 Ew., je 1,5 h)
   werden nach den Notrufen disponiert. Nach 24 h ohne offene Tankstelle sind 80 % der Fahrzeuge
   einsatzbereit.
9. **[V2] Feuerwehr-Pool:** Verfügbar sind die Kräfte abzüglich der selbst Betroffenen (20 %).
   Sie kommen erst nach der Alarmierung (2 h, ohne Mobilfunk doppelt so lange), ab 24 h im
   Schichtbetrieb nur zur Hälfte. Vorrangfolge:
   1. Brand und CO (steigt mit dem Kältegrad);
   2. Notstrom für die Heime ab Stunde 12, einschließlich Diesel-Nachschub (0,5 Kräfte je Heim);
   3. der Leuchtturm aus dem Rest.

   Der Rest bestimmt die Kapazität von Leuchtturm und Wärmestube.
10. **[V2] Pflegedienst:** Triage P1 (stromabhängiges Gerät) vor P2 (allein lebend) vor P3 (Rest,
    nur alle 48 h). Das Personal je Dienst ist Klienten × 1,15 / 10 Besuche. Es wird gemindert durch
    Betroffene, Kinderbetreuung (ab 24 h), Erschöpfung (ab 48 h), fehlenden Sprit und fehlendes Netz.

Die Zufallsreihenfolge an den vier Services ist eine bewusste Vereinfachung. Eine echte
Warteschlange (wer zuerst kommt) würde die Wartezeiten anders verteilen, die Zahl der Bedienten je
Stunde aber nicht ändern.

## 4 Design-Konzepte

### 4.1 Theoretischer und empirischer Hintergrund (ODD+D I)

- **Theorie:**
  - Protective Action Decision Model (PADM; Lindell & Perry, 2012) als Rahmen für den Weg der
    Information.
  - Protection Motivation Theory (PMT; Rogers, 1975, 1983) für die Bewertung innerhalb dieses
    Rahmens (Bericht, Abschnitt 1).
  - **[V2]** Ausbreitung von Verhalten als komplexe Ansteckung (Centola & Macy, 2007): Eine Person
    übernimmt ein Verhalten erst, wenn mindestens zwei Kontakte es zeigen.
- **Umgesetzt:**
  - Hinweisreize, Empfang über Kanäle, Beachten und Verstehen;
  - Bedrohung und Bewältigung, Furcht, Reaktion als Zustand;
  - Informationssuche mit Rückkopplung;
  - Verhalten mit situativen Hindernissen (Auto, Mobilität, Pflege, Geld, Öffnungszeit, Dunkelheit);
  - **[V2]** gegenseitige Hilfe über Netzkanten (Nachbarschaftshilfe mit Budget, Nachsehen bei
    Älteren).
- **Nicht umgesetzt:** soziale Normen als eigene Größe, Wahrnehmung der Akteure über Vertrauen
  hinaus, Schwellenverteilungen (Granovetter), Gruppenidentität in der Krise (Drury).
- **Empirische Grundlage:** Alle Verhaltensgewichte sind aus einer **simulierten** Befragung mit
  faktoriellen Vignetten und einem simulierten Serious Game geschätzt (`02_auswertung.py`).
  Infrastruktur- und Szenario-Werte stammen aus Berichten über reale Ausfälle (Quellen in
  `szenario.json`, Prüfstatus im Annahmen-Register). **[V2]** Die Raten von Hilfe, Nachsehen und
  Pflegedienst sind eigene Annahmen. Der Fragebogen misst sie seit 19.12.2026 mit Block H (OSSS-3,
  LSNS-6 und eigene Blackout-Items).

### 4.2 Individuelle Entscheidung (ODD+D II.i)

- **Wer entscheidet:** die **Person** über Losgehen, Ziel und Reaktion; der **Haushalt** (über die
  Bezugsperson) über die Abreise. **[V2]** Helfende Haushalte entscheiden nicht, ob sie helfen.
  Hilfe ist ein Zufallsereignis mit fester Rate, begrenzt durch Vorrat und Budget.
- **Ziele:** implizit. Die Person handelt, um Vorrat, Wasser, Medikamente, Information, Wärme oder
  Hilfe zu bekommen. Es gibt keine explizite Nutzenmaximierung über die Zeit.
- **Rationalität:** begrenzt und **empirisch**. Die Wahrscheinlichkeiten stammen aus statistischen
  Modellen der (simulierten) Befragung, nicht aus einer Optimierung. Drei Teilmodelle:
  1. *Ob* jemand losgeht: diskretes Hazardmodell (cloglog) mit Random Intercept,
     Rate je Stunde `exp(xβ + u) · h^β_logh`.
  2. *Wohin*: multinomiales Logit über fünf Ziele mit Zusatzregeln (Geschlossenes, Dunkles oder
     Unbekanntes wird nicht angesteuert; ausverkauft oder gestaut in der Vorstunde gibt Abschläge).
  3. *Wie insgesamt*: multinomiales Logit über die Reaktion.
- **Anpassung:** Die Reaktion wird nur bei Auslösern neu gewählt (Beginn, erste Warnung, Umweltreiz,
  Kälte, Ende der Infosuche). Nach dem ersten Gang folgen weitere nur bei Bedarf: Vorrat oder Wasser
  unter einem Tag (Rate 0,2 je Stunde), Akutfall, Medikamente leer, Gerät leer.
- **Soziale Normen:** nur indirekt über den Nachbar-Effekt. V1: Anteil der Nachbarn, die schon
  losgegangen sind, kumulativ, höchstens 75 %. **[V2]** dieselbe Größe über die gewichteten
  Kontakte in N, F und B, aber erst ab 2 Kontakten (komplexe Ansteckung).
- **Raum und Zeit:** Uhrzeit und Dunkelheit dämpfen die Rate (Nacht × 0,15, Dämmerung × 0,6, nicht
  für Akutfälle). Die Dauer des Ausfalls wirkt als Hinweisreiz (log-Stunde im Hazard).
- **Unsicherheit:** Agenten kennen die Dauer des Ausfalls nicht und rechnen auch nicht mit ihr.

### 4.3 Lernen (ODD+D II.ii)

**Die Agenten lernen nicht.** Ihre Entscheidungsregeln und Gewichte bleiben über die 72 Stunden
gleich. Es gibt nur zwei Formen von Gedächtnis:

- Ein Service, der in der Vorstunde **ausverkauft, eingeschränkt oder gestaut** war, bekommt für
  eine Stunde einen Abschlag in der Zielwahl. Das gilt für alle gleich, die es wissen können.
- **Leuchtturm-Kenntnis:** Wer über einen Text- oder Sprachkanal gewarnt wurde (nicht über den
  Sirenenton) oder schon einmal dort war, kennt den Leuchtturm danach dauerhaft.

Das ist eine bewusste Entscheidung. Lernen über mehrere Krisen hinweg würde Daten zu
Wiederholungsereignissen brauchen, die es nicht gibt.

### 4.4 Wahrnehmung (ODD+D II.iii)

Eine Person weiß:

- wie viele ihrer Nachbarn (V1: 8 nächste Personen; **[V2]** Kontakte im Netz) schon losgegangen
  sind (fehlerfrei);
- ob Läden oder Tankstellen wegen des Ausfalls geschlossen oder ausverkauft sind (Umweltreiz), aber
  nur, wenn sie selbst schon unterwegs war, ein Nachbar unterwegs war oder sie gewarnt ist;
- ob sie gewarnt wurde, über welchen Kanal, und ob sie die Warnung beachtet und versteht;
- ihren eigenen Vorrat, Wasser, Akku, Bargeld, Temperatur und Gesundheitszustand (fehlerfrei);
- welche Services in der Vorstunde ausverkauft oder gestaut waren (für alle gleich).

Sie weiß **nicht**, wie lange der Ausfall dauert, wie lang die Schlange am Ziel jetzt ist und wie
viele Läden Notstrom haben. **[V2]** Helfende wissen, wer in ihrem Netz bedürftig ist. Das ist eine
optimistische Vereinfachung.

### 4.5 Vorhersage (ODD+D II.iv)

**Keine.** Die Agenten machen keine Vorhersage über die Dauer des Ausfalls oder die Lage am Ziel.
Die Zeit seit Beginn wirkt nur als Hinweisreiz. Hortkäufe (mehr Vorrat als nötig) sind eine
Reaktion, keine Erwartungsbildung.

### 4.6 Interaktion (ODD+D II.v)

- **Direkt (V1):** Nachbarn geben die Warnung mündlich weiter (Wahrscheinlichkeit × Anteil
  gewarnter Nachbarn); losgegangene Nachbarn erhöhen die eigene Rate (geschätzter Nachbar-Effekt).
- **Direkt über die Kanten des Netzes [V2]:**
  - *Warnung:* im Haus (Rate 0,5), persönlich in N sowie in F und B bis 1 km, per Telefon in F und
    B über 1 km (nur wenn beide Netz haben), in der digitalen Gruppe (nur mit Netz und Akku).
    Gerüchte sind als Sensitivität vorgesehen (Standard 0).
  - *Nachbarschaftshilfe:* Ein bedürftiger Haushalt bekommt mit der Rate 0,3 je Tag (nur
    tagsüber) Hilfe von genau einem Helfer aus Haus, Nachbarschaft oder Familie. Helfen kann nur,
    wer selbst mehr als 2 Tage Essen und Wasser (oder Leitungswasser) hat. Was der Helfer gibt
    (einen Tag Essen und Trinken für eine Person), fehlt ihm danach (Massenerhaltung). Jeder
    Haushalt gibt insgesamt höchstens 48 Personenstunden.
  - *Nachsehen bei Älteren:* Alleinlebende ab 75 bekommen mit der Rate 0,5 je Tag Besuch aus dem
    Netz, danach frühestens wieder nach einem Tag. Der Besuch setzt im Notfall den Notruf ab und
    meldet Bedarf an Essen und Wasser als dringend an die Nachbarschaftshilfe.
  - *Pflegedienst:* Ein Besuch bringt 24 h Dauermedikation, tauscht den Geräte-Akku, setzt den
    Notruf ab und bringt Ausgekühlte in die Wärmestube.
- **Indirekt** über gemeinsame Ressourcen: Kapazität, Lager, Wärmeplätze, Rettungsdienst und
  **[V2]** die Pools von RTW, Feuerwehr und Pflegediensten. Volle Läden werden ausverkauft und
  damit zum Umweltreiz für andere.
- **Reichweite:** V1 die 8 nächsten Personen; **[V2]** die Kanten des Netzes. Ressourcen gelten für
  die ganze Stadt (im Raum-Modus je Ort).

### 4.7 Kollektive (ODD+D II.vi)

- **Haushalt:** Über die Abreise entscheidet die Bezugsperson. Fährt sie, fährt der ganze Haushalt
  mit einem Auto. Kinder übernehmen die Einstellungen der Bezugsperson. Sonst entscheidet jede
  Person für sich, auch innerhalb eines Haushalts. Auch Vorräte gelten je Person: Ein Einkauf
  versorgt nur die Person, die einkauft. Das überschätzt den Mangel in Mehrpersonenhaushalten eher
  (Gegenrechnung: `15_v2_haushaltsvorrat.py`, `validierung.md` Teil 9).
- **V1:** Es gibt keine Kollektive über den Haushalt hinaus.
- **[V2] Weitere Kollektive, fest und nicht im Lauf gebildet:** Hausgemeinschaften, Familien,
  Bekanntenkreise, Pflegedienste mit ihren Klienten, digitale Nachbarschaftsgruppen und Heime.
  Sie handeln nicht als Einheit. Sie bestimmen nur, wer wen warnt, wer wem hilft und wer wen
  versorgt.

### 4.8 Heterogenität (ODD+D II.vii)

Heterogen sind alle statischen Variablen in 2.2:
- Soziodemografie und Haushalt, aus der Bevölkerung;
- Einstellungen und Kanäle, aus den Befragten;
- Ausstattung, aus Befragten und Annahmen;
- der Random Intercept und die Dämmung;
- **[V2]** Pflegebedarf, Netzposition und Tankfüllung.

Die **Entscheidungsregeln** sind für alle gleich; Unterschiede entstehen über die Merkmale in diesen
Regeln. **[V2] Gegen den Zirkelschluss:** `abm.py` enthält keine Wechselwirkung, die nur für eine
Gruppe gilt. Gruppen unterscheiden sich nur über benannte Mechanismen: Auto, Radio, Netzgröße,
Mobilität und Pflegebedarf. Die Auskühlzeit ist für alle Wohnungen gleich verteilt; nur Heime kühlen
langsamer aus.

### 4.9 Stochastizität (ODD+D II.viii)

Jeder Lauf hat einen Seed. Daraus entsteht ein Zufallsgenerator (`numpy.random.default_rng`). Zufall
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
| Reihenfolge der Bedienung, Wärmeplätze, Rettungsdienst (V1) | stündlich |
| Bezahlen ohne Geld (30 %) | bei Bedienung |
| Ruhezeit nach dem Gang (8–36 h, gestreut) und Aufenthalt in der Wärmestube (4–8 h) | nach Ereignis |
| **[V2]** Netz: Warnung über Kanten, Helfer und Hilfe, Nachsehen | stündlich, eigener Strom |
| **[V2]** KRITIS: Dialyse, Verteilung der Heimbewohner, Aggregat-Ausfälle (1 % je Stunde) | Start und stündlich, eigener Strom |
| **[V2]** Notfälle aus der Grundrate, Geräte-Akkus, Krankentransporte (Poisson), Pflegedienst | stündlich, eigener Strom |
| **[V2]** Tankfüllung, Festnetz mit Batterie | Start, eigener Strom |
| **[V2]** Pseudogruppen des Platzhalter-Tests | Start, eigener Strom, nur wenn eingeschaltet |

**Regel für Version 2:** Ein ausgeschalteter Baustein zieht keine Zufallszahlen, und jeder neue
Baustein hat einen eigenen Zufallsstrom. So bleibt der V1-Strom unberührt (bitgleich), und das
Einschalten eines Bausteins verschiebt die Zufallszahlen der anderen nicht.

**Seeds:** Monte-Carlo-Läufe nutzen Seed, Seed + 1 usw. Szenarien werden mit denselben Seeds
gerechnet (*common random numbers*), damit Unterschiede zwischen Szenarien nicht vom Zufall kommen.
Das 2⁴-Design (V1), Design A (V2) und die Hebel nutzen diese Paarung für gepaarte Differenzen. Die
synthetische Bevölkerung ist ebenfalls reproduzierbar (fester Basis-Seed in `bevoelkerung/`). Die
Seed-Bereiche von Version 2 legt die Präregistrierung fest: Vorprüfung 9000–9999, Design A 0–29,
Modul B ab 8000, Design S und C ab 20000.

### 4.10 Beobachtung (ODD+D II.ix)

Je Stunde gibt `simuliere` unter anderem aus:
- Anteil losgegangen, Wartende, Nachfrage und Kapazität je Service;
- Kritikalität K = Nachfrage / effektive Kapazität;
- Versorgungsgrad, Schutzgrad, Servicegrad;
- Anteil mit Netz, mit leerem Akku, ohne Wasser;
- Anteil gewarnt, beachtet, verstanden, abgereist;
- Wartende an überlasteten Orten.

Daraus abgeleitet (V1):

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

**[V2] Maße je Lauf und Gruppe.** Mit `simuliere(..., gruppen_ausgabe=True)` kommen Zeilen für
Stadt, G1–G4 und Mitte, jeweils für alle und für die nicht Vorsorgenden. Es sind nur Kennzahlen,
keine Agentendateien. Ein **Mangel** liegt in einer Stunde vor, wenn eine Person

- (a) unversorgt ist (Essen oder Wasser),
- (b) ausgekühlt ist (Raumtemperatur unter 8 °C),
- (c) eine leere Medikation oder einen unbehandelten Akutfall hat oder
- (d) ohne Information ist (nicht gewarnt **und** kennt keine Anlaufstelle).

| Maß | Definition |
|---|---|
| **Y1** schwere Mehrfach-Deprivation | Anteil mit ≥ 12 h am Stück mit mindestens 2 Mängeln gleichzeitig |
| **Y2** Mangel-Personenstunden | je Person die Summe der gleichzeitigen Mängel über 72 h, gemittelt |
| Y1_ohne_info | Y1 ohne den Info-Mangel (Sensitivität) |
| Y3 / Y4 | Versorgungs- bzw. Schutzverlust in Stunden (Anschluss an V1) |
| Y5a / Y5b / Y5c | je 1.000 Personen: offene Akutfälle am Ende; Stunden mit offenem Akutfall; Stunden mit offenem **schwerem** Notfall |
| Verteilung | p50, p90, p99, CVaR₁₀ und Atkinson-Index (ε = 1) von Y2 |
| Zähler je Lauf | Hilfen, Nachsehen, Pflegebesuche und verpasste Besuche, RTW-Einsätze und Wartezeiten, Geräte-Notfälle, Brand-Einsätze, Heim-Stunden mit Notstrom, verpasste Dialysen |

**Laufzahlen:** V1 30 Läufe je Szenario, 20 je Zelle im 2⁴-Design, 10 je Punkt in Kurven. **[V2]**
Design A 30 gepaarte Läufe je Zelle (Regel der Präregistrierung, Teil 2). Intervalle per Bootstrap
über die Läufe, dazu der Monte-Carlo-Standardfehler (MCSE).

### 4.11 Emergenz

**Emergent** (nicht vorgegeben):
- Schlangen und Überlastung;
- Ausverkauf und die daraus folgenden Umweltreize;
- Ausbreitung der Warnung über Nachbarn bzw. das Netz;
- Suchverkehr und Versorgungslücken;
- **[V2]** wer Hilfe bekommt und wem sie fehlt (Helfende leeren die eigenen Vorräte), Wartezeiten
  der RTW;
- die Wirkung der Hebel, das Zusammenwirken der Stressoren und **[V2]** ihre Verteilung auf Gruppen.

**Vorgegeben:**
- Netzverfügbarkeit, Notstrom und Diesel, Wasser, Temperatur, Warnzeitpunkt, Kapazitäten;
- **[V2]** die Grundraten von Notfällen, Hilfe, Nachsehen und Krankentransporten.

## 5 Initialisierung

1. Bevölkerung laden: Replikat *s* mod 20 + 1 der synthetischen Bevölkerung (Campus-File-Seed,
   sonst Ersatz-Seed). Ohne Bevölkerung bricht der Gesamtlauf ab; den Gitter-Modus muss man
   ausdrücklich wählen (`--gitter`). **[V2]** Mit `bevoelkerung_aktivieren(merkmale="v2",
   mast_quelle="emf_1km", netz=True, n_isoliert=0.25)` kommen Pflegebedarf, Gruppen, Netz und
   Mastzuordnung dazu. Jede Person gehört zum nächstgelegenen Mast (Voronoi).
2. Einstellungen kommen per Hot-Deck von einem simulierten Befragten derselben Zelle aus
   Altersklasse, Kinder- und Autostatus.
3. Regler anwenden: Batterieradio auf 25 % bringen, BBK-Vorsorge für 10 % der Haushalte
   (10 Tage Essen und Wasser, Batterieradio, Bargeld, Hausapotheke, Powerbank); Kampagne und
   Vertrauen, wenn gesetzt.
4. Startwerte: Innentemperatur 20 °C, Handy-Akku 30–100 %, Bargeld je nach Befragung, Netz 100 %,
   Lager voll, niemand gewarnt, alle zu Hause. **[V2]** Heimbewohner (Pflegeart 4) werden nach den
   Bewohnerzahlen auf die 4 Heime verteilt, Dialysetermine gestreut. RTW stehen bereit, die
   Feuerwehr nach der Alarmierung.
5. Kapazitäten mit `einwohner_faktor` = Einwohner / 2.500 hochrechnen.

Die Initialisierung ist je Lauf zufällig, aber durch den Seed reproduzierbar.

## 6 Eingangsdaten

Zeitlich veränderliche Treiber stehen in `daten/szenario.json`, jeweils mit Begründung und Quelle:

| Treiber | Grundszenario R0 |
|---|---|
| Außentemperatur | tags 3 °C, nachts 0 °C. Kältewelle ab 36 h: −8/−12 °C (V1 B1, V2 K1), −12/−15 °C (V2 K2) |
| Mobilfunk | `berlin_aggregate`: 100 % → 10 % (1 h) → 15 % (2 h) → 25 % (4 h) → 35 % (8 h) → 55 % (24 h) → 70 % (48 h) |
| Notstrom | Läden 8 %, Tankstellen 2 %, Apotheken 5 %, Leuchtturm 100 %; Diesel nach 20 h leer, Nachschub nur für den Leuchtturm (**[V2]** und über die Feuerwehr für die Heime) |
| Rest ohne Strom | Läden 15 %, Apotheken 20 %, Leuchtturm 50 % der Kapazität |
| Wasser | Leitungswasser 95 % ab 24 h, 85 % ab 48 h; oberhalb des 6. Stocks früher. **[V2]** Leitungsfrost nach 200 Kelvin-Stunden Außenfrost und unter 8 °C in der Wohnung |
| Warnung | ab 3 h; Lautsprecherwagen ab 5 h, tags |
| Leuchttürme | ab 2 h besetzt, 4 Kräfte; nach der Warnung verstärkt (× 2, Vorlauf 6 h) |
| Öffnungszeiten | Supermarkt 7–21, Tankstelle 6–22, Apotheke 8–20 Uhr, Leuchtturm rund um die Uhr |
| **[V2]** Notfälle | Grundrate 88,3 je 1.000 Ew. und Jahr (Bundesschnitt) × Ausfallfaktor 2 |
| **[V2]** Stufen von Design A | `szenario.json → faktoren_v2` (K, W, H, F, N, M, A, S), jede mit Begründung |

## 7 Submodelle

Jedes Submodell mit Gleichung und Herkunft der Parameter (S = geschätzt, K = kalibriert,
A = Annahme, L = Literatur, D = Daten). Werte und Quellen stehen im Annahmen-Register.

**7.1 Auskühlung (A/L).** Newton: T(h+1) = T(h) + (T_außen − T(h)) / τ, τ je Haushalt 60–150 h.
Heizung ohne Strom hält 18 °C. Kältegrad = (16 − T) / 4, begrenzt auf 0–2; in der Wärmestube 0.
**[V2]** Heime: τ × 1,5; solange ihr Aggregat läuft, halten sie die Temperatur.

**7.2 Verbrauch (A).** Der Vorrat sinkt um 1/24 Tag je Stunde, bei Kälte × 1,25. Wasser wird nur
verbraucht, wenn kein Leitungswasser fließt.

**7.3 Hinweisreize (S/A).** Nachbar-Effekt = Anteil der Nachbarn, die seit Beginn losgegangen sind,
höchstens 75 %; **[V2]** über die gewichteten Kontakte in N, F und B, null unter 2 Kontakten.
Umweltreiz, wenn Läden oder Tankstellen unter 50 % ihrer Kapazität fallen oder in der Vorstunde
ausverkauft waren, für Personen, die es wissen können.

**7.4 Empfang (A, L).** Je Kanal und Stunde mit der Wahrscheinlichkeit p:

| Kanal | p | Bedingung |
|---|---|---|
| App | 0,9 | Netz am Wohnort und Akku |
| Cell Broadcast | 0,95 | Netz am Wohnort und Akku |
| soziale Medien | 0,4 | Netz am Wohnort und Akku |
| Radio | 0,3 | – |
| Batterieradio | 0,3 | – |
| Sirene | 0,8 | nur in der Warnstunde; erreicht 60 % |
| Nachbarn | 0,3 | × Anteil gewarnter Nachbarn |

- Das Autoradio hört nur, wer im Auto sitzt (in der Vorstunde unterwegs, oder 5 % je Stunde).
- Lautsprecherwagen: 5 % je Stunde, tags, ab 2 h nach der Warnung.
- **[V2]** Im Netz: Haus 0,5, Telefon 0,3, digitale Gruppe 0,3, jeweils × Kantengewicht. Die
  persönliche Weitergabe in N sowie in F und B bis 1 km folgt der V1-Rate.

**7.5 Beachten und Verstehen (S).** Logit auf das Vertrauen in Behörden, einmal je Person
gewürfelt; Verstehen setzt Beachten voraus. Die Sirene wird mit dem Faktor 0,3 verstanden.

**7.6 Reaktion (S).** Multinomiales Logit (Referenz adaptiv) mit Bedrohung, Bewältigung, ihrer
Interaktion, Furcht, Vertrauen, Schutzverantwortung, Infosuche, Warnung, Umweltreiz und Nachbarn.
Maladaptiv teilt sich in horten und verdrängen (Anteile aus der Befragung).

**7.7 Losgehen (S).** p = 1 − exp(−exp(η)), η = xβ + u + β_logh · log h + Warnwirkung + Reaktion
(Hazardmodell aus `02_auswertung.py`, Format-Effekt des Spiels eingerechnet). Multipliziert mit
Nacht- (0,15) und Dunkelfaktor (0,6). Nach einem Gang gilt eine Ruhezeit von 8–36 h (gestreut,
abhängig vom Vorrat); weitere Gänge nur nach Bedarf (7.8).

**7.8 Bedarf, Akutfälle und Notruf (A/D).** Folgegang mit Rate 0,2, wenn Vorrat oder Wasser unter
einem Tag liegen.
- **V1:** Akutfall 1 % je Person und Tag (Kinder × 2). Die Hausapotheke löst die Hälfte; 30 % sind
  schwer und brauchen Notruf und Rettungsdienst.
- **[V2]:** Schwere Notfälle kommen aus der Grundrate (88,3 je 1.000 und Jahr × 2), in der Kälte
  und bei Pflegebedarf erhöht. Ein leerer Akku an einem lebenserhaltenden Gerät (3 % der
  Gerätenutzer) wird ein Notfall der Klasse RD1.
- **Notruf:** von zu Hause mit Netz und Akku. Ohne Netz setzt ihn jemand am Leuchtturm ab, **[V2]**
  oder ein Besuch beim Nachsehen, der Pflegedienst oder das Heimpersonal. **[V2]** Ein schwerer
  Fall in der Schlange am Leuchtturm setzt den Notruf sofort ab (`notruf_vorrang`). Festnetz mit
  Batterie: Anteil 0 (Spanne 0–0,1).

**7.9 Zielwahl (S/A/K).** Multinomiales Logit über einkaufen, tanken, apotheke_arzt, anlaufstelle und
gebiet_verlassen.
- **Boni:** Akutfall → Arzt, Gerät → Leuchtturm, Kälte → Wärmestube und Abreise; die Warnung lenkt
  zu Apotheke und Leuchtturm.
- **Abschläge:** ausverkauft, Stau, ohne Geld; Leuchtturm unbekannt (Abschlag 1,5).
- Geschlossene oder dunkle Ziele sind nicht wählbar.
- **Kalibriert:** Der Nutzen der Anlaufstelle ist um −6 verschoben (an Berlin 2025, Bericht 5.3).

**7.10 Bedienung (A).** Siehe 3.1.

**7.11 Abreise (S/A).** Die Bezugsperson entscheidet. Voraussetzung sind Auto oder Bus und keine
Pflege- oder Mobilitätshindernisse. Ohne Diesel an den Tankstellen tankt nur ein Teil vor der
Abreise. **[V2]** Abreisen kann nur, wer Verwandte außerhalb hat. Mit `tank_modul` haben 60 % der
Haushalte mit Auto genug Sprit; die übrigen müssen tanken und bleiben, wenn die Tankstelle zu ist.

**7.12 [V2] Nachbarschaftshilfe, Nachsehen, Pflegedienst (A).** Siehe 4.6 und 3.1, Punkt 10. Alle
Raten sind Annahmen mit Spanne (`netz_v2`, `kraefte_v2`).

**7.13 [V2] Winter-Kopplungen (A, Schalter S).**
- Akkus leeren sich in kalten Wohnungen schneller (× 1,5).
- Mast-Batterien halten bei Frost kürzer (Verfügbarkeit × 0,8).
- Die Akutrate steigt mit dem Kältegrad, bei Pflegebedarf stärker.
- Leitungen frieren nach der Frostsumme ein (7.14).

**7.14 [V2] Leitungsfrost (A).** Eine Leitung friert ein, wenn außen 200 Kelvin-Stunden Frost
erreicht sind (Spanne 100–400) **und** die Wohnung unter 8 °C liegt (Spanne 4–10 °C). Danach
bleibt sie bis zum Ende ohne Wasser. Das ist eher eine Obergrenze: In K1 mit S sind 56 % ohne
Leitungswasser.

**7.15 [V2] KRITIS Gesundheit (D/A).**
- Kinder fahren in die Kinderklinik der Stadt, Erwachsene in die nächste Notaufnahme außerhalb.
  Die Fahrzeiten kommen aus `kritis.json`.
- Dialyse: 0,11 % der Personen, im Mittel alle 56 h. Wer kein Auto hat, wird nach 24 h Verzug ein
  schwerer Notfall.
- Heime: Bewohner sind versorgt und gehen nicht los; den Notruf setzt das Personal ab. Ein Aggregat
  fällt je Stunde mit 1 % aus und braucht nach 24 h Diesel.

**7.16 [V2] Masten (D/A).**
- 22 Masten am Mittelpunkt der 1-km-Zellen, in denen die EMF-Datenbank Standorte zählt.
- Ein Mast läuft mit p = 1 − (1 − p_netz)^k, mit k = Standorte je Mast (Redundanz).
- Die Punktliste der Standorte ist nicht öffentlich. Sie dient nur intern als Sensitivität.

---

# Teil 2: TRACE

TRACE (*TRAnsparent and Comprehensive model Evaludation*, Grimm et al., 2014) ordnet, wie ein Modell
geprüft wurde. Die Tabelle verweist auf die Dokumente, in denen es steht.

| TRACE-Element | Version 1 (Tag `v1.0`) | **Version 2** (Zweig `v2`) |
|---|---|---|
| 1 Problemformulierung | Bericht Abschnitt 1; ODD Abschnitt 1 | Präregistrierung V2 Teil 1, Abschnitt 1 (Fragen A–C, OSF `kb58w`); Bericht Abschnitt 10 |
| 2 Modellbeschreibung | diese Datei, Teil 1 | diese Datei, Stellen mit **[V2]**; Änderungsprotokoll `ergebnisse/AENDERUNGEN_C.md` (Pakete 2a–2d) |
| 3 Datenauswertung | Messmodell, Hazard- und Logit-Modelle, Parameter Recovery (94 von 101 wahren Werten im 95-%-Intervall; `ergebnisse/parameter_recovery.csv`) | Bevölkerung V2: Pflegequote je Alter × Geschlecht × Wohnform gegen die Pflegestatistik (± 2 Pp; `bevoelkerung/pruefen.py`, Punkte 7–14); Netzkennzahlen je Gruppe (`bevoelkerung/daten/netz_kennzahlen*.csv`) |
| 4 Konzeptuelle Modellbewertung | Theoriegrafik, Kettenprüfung (Fehlerbaum je Bedarf), drei Reviews der Mechanik (`report/review.md`, `review_2.md`, `review_3_logik.md`, `ketten_pruefung.md`) | Kettenprüfung V2 (19 Ketten, alle durchlaufend; `report/ketten_pruefung_v2.md`); Gegencheck 2b mit Korrektur der Massenerhaltung (`report/gegencheck_2b.md`); Modellierung von Feuerwehr und Pflege (`report/feuerwehr_pflege_modellierung.md`) |
| 5 Implementierungsprüfung | Python gegen JavaScript (`web/vergleich_ergebnis.md`); Prüfskripte für Codebook und Bevölkerung; Gegencheck nach dem Umbau (`report/gegencheck_nachtrag10.md`) | **V1-Gleichheitstest** (`tests/test_v1_gleichheit.py`, bitgleich mit `v1.0`, nach jeder Änderung); Ergebnis-Cache mit SHA-256 über Quelltext, Szenario und Agentendatei; der Platzhalter-Test lässt echte Ausgaben bitgleich |
| 6 Modellausgabe-Verifikation | Statistikprüfung (Power, Kipppunkt-Intervalle, Zahl der Läufe; `report/statistik_pruefung.md`) | Mechanismus-Knockouts (`ergebnisse/v2_knockout.csv`, Abb. `25_v2_knockout.png`); V2 gegen V1 je Gruppe (`ergebnisse/v2_gegen_v1.csv`); Abschlussprüfung V2 (`report/abschlusspruefung_v2.md`) |
| 7 Modellanalyse | Morris (18 Annahmen), Sobol (5), Puls-Test auf Hysterese, 2⁴-Design (`validierung/`, Bericht 7.2–7.3, 9.4) | Vorprüfung mit Streichregel (F gestrichen); **Design A**, 3 × 2⁶ = 192 Zellen × 30 Läufe, präregistriert (Bericht 10.3); Design S (Morris mit 24, Sobol mit 5 Annahmen), Puls-Test und Kipppunkte auf V2 gerechnet (`report/validierung.md`, Teile 7–8) |
| 8 Modellausgabe-Validierung | zehn präregistrierte Muster aus sechs Ereignissen; kein Muster rot, M1 nur Kontrolle (`report/validierung.md`) | Muster M1–M10 auf V2 und neues Muster M11 (Geräte-Notfälle Berlin 2026, kein blinder Test) gerechnet: 4 grün (2 davon schwache Tests), 4 gelb, 2 rot (`report/validierung.md`, Teil 6) |
| Querschnitt | Annahmen-Register, Gesamtlauf und Ersatz-Seed (`report/annahmen_register.md`, `report/gesamtcheck_v2.md`) | Annahmen-Register V2 (erzeugt, 48 Annahmen mit Spanne); Präregistrierung Teil 1 und 2 mit SHA-256 von Text, Code, Bevölkerung und versiegelten Rohläufen; Lauf-Manifest je Gesamtlauf |

**Was TRACE hier nicht abdeckt:** Es gibt keine Validierung an echten Verhaltensdaten aus Sankt
Augustin, und die Prüfungen 3, 6 und 7 nutzen Daten, die das Modell selbst erzeugt hat. Für die
Bausteine von Version 2 (Hilfe, Nachsehen, Kräfte-Pools) gibt es noch kein Kalibriermuster. Ihre
Raten sind Annahmen; Design S hat sie über ihre Spannen variiert. Das Gewicht der Nachbarschaftskontakte
isolierter Haushalte (`n_isoliert`) ist getrennt gerechnet (`report/validierung.md`, Teil 3, Nr. 27).

## Quellen

DOI über Crossref geprüft am 20.12.2026, wo angegeben.

- Centola, D. & Macy, M. (2007). Complex contagions and the weakness of long ties. *American Journal
  of Sociology, 113*(3), 702–734. https://doi.org/10.1086/521848
- Grimm, V., Railsback, S. F., Vincenot, C. E., Berger, U., Gallagher, C., DeAngelis, D. L.,
  et al. (2020). The ODD protocol for describing agent-based and other simulation models: A second
  update to improve clarity, replication, and structural realism. *Journal of Artificial Societies
  and Social Simulation, 23*(2), 7. https://doi.org/10.18564/jasss.4259
- Grimm, V., Augusiak, J., Focks, A., Frank, B. M., Gabsi, F., Johnston, A. S. A., et al. (2014).
  Towards better modelling and decision support: Documenting model development, testing, and
  analysis using TRACE. *Ecological Modelling, 280*, 129–139.
  https://doi.org/10.1016/j.ecolmodel.2014.01.018
- Guarino, S., Mastrostefano, E., Celestini, A., Bernaschi, M., Cianfriglia, M., Torre, D. &
  Zastrow, L. R. (2021). A model for urban social networks. In *Lecture Notes in Computer Science*
  (S. 281–294). Springer. https://doi.org/10.1007/978-3-030-77967-2_23
- Lindell, M. K. & Perry, R. W. (2012). The Protective Action Decision Model: Theoretical
  modifications and additional evidence. *Risk Analysis, 32*(4), 616–632.
  https://doi.org/10.1111/j.1539-6924.2011.01647.x
- Müller, B., Bohn, F., Dreßler, G., Groeneveld, J., Klassert, C., Martin, R., et al. (2013).
  Describing human decisions in agent-based models – ODD + D, an extension of the ODD protocol.
  *Environmental Modelling & Software, 48*, 37–48. https://doi.org/10.1016/j.envsoft.2013.06.003
- Rogers, R. W. (1975, 1983), siehe Bericht.
