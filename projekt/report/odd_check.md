# ODD-Check: Gibt es eine vollständige Modellbeschreibung?

Stand: 17.12.2026, ca. 22 Uhr. Nur gelesen, nichts geändert.

## Antwort

**Nein.** Im Projekt gibt es keine Modellbeschreibung nach ODD (Grimm et al. 2020) und keinen ODD+D-Teil für Entscheidungen (Müller et al. 2013). Eine Datei `ODD.md` existiert nicht; die Suche nach „ODD“ und „Grimm“ findet nur Verweise darauf, dass sie fehlt oder geschrieben werden soll:

- die erste Projektprüfung (S2): „ODD-Protokoll fehlt“.
- `report/abm_validierung_leitfaden.md` Z. 22: offene Aufgabe „ODD vollständig als `ODD.md`, mit ODD+D-Teil“, dazu TRACE.
- `paper/APA7_leitfaden.md` Abschnitt 10.2: erklärt die sieben Elemente und empfiehlt das volle ODD als Anhang.
- `report/website_plan.md`: ODD als aufklappbarer Kasten geplant.

Der Inhalt ist zu großen Teilen **vorhanden, aber verstreut** (Docstring von `abm.py`, Report Kapitel 1 und 5, `daten/szenario.json`, `AENDERUNGEN_C.md`, `report/validierung.md`, `bevoelkerung/`). Ein ODD wäre daher überwiegend Zusammentragen und Ordnen, nicht neues Denken.

**Zusätzlich wichtig:** Die einzige zusammenhängende Modellbeschreibung, Report Abschnitt 5.2 und 5.4, ist **veraltet**. Dort stehen noch die Werte vor Nachtrag 10: Warnung ab 12 h, Notstrom 15/8/25 %, Diesel 48 h, Anlaufstelle 50 Plätze, Wasser 60 % ab 24 h, Szenarien S1–S8, 2.500 Agenten auf einem Gitter. Ein Gutachter, der ODD erwartet und den Report liest, findet also eine Beschreibung, die nicht zum Code passt. Das ODD sollte erst nach Cs nächster Fertigmeldung (neues Szenario-Set, 2^4-Design, Bevölkerung) geschrieben werden, sonst veraltet es sofort wieder.

## Abgleich mit den ODD-Elementen (Grimm et al. 2020) und ODD+D (Müller et al. 2013)

Legende: ✓ vorhanden und aktuell · ◐ vorhanden, aber verstreut, unvollständig oder veraltet · ✗ fehlt

### Overview

| Element | Status | Wo es heute steht | Was fehlt |
|---|---|---|---|
| 1 Zweck und Muster (*purpose and patterns*) | ◐ | Report Kap. 1 (Fragestellung), README; Muster in `report/validierung.md` (M1–M10, präregistriert) | Ein Absatz, der den Zweck als Modellzweck formuliert (Erklären? Vorhersage? Szenarien vergleichen?), und die Muster als Prüfkriterien ausdrücklich dazu stellen. Seit 2020 Pflicht in Element 1. |
| 2 Entitäten, Zustandsvariablen, Skalen | ◐ | Docstring `abm.py`, Report 5.2, `STANDARD_SZENARIO` | Tabelle aller Entitäten (Agent/Person, Haushalt, Gitterzelle, Mast, Service, Leuchtturm/Wärmestube, Rettungsdienst, globale Umwelt) mit ihren Zustandsvariablen, Typ, Einheit und ob statisch oder dynamisch. Viele Zustände aus Nachtrag 10 sind nirgends als Liste dokumentiert (Bargeld, Geräteakku, Handyakku, Powerbank, Kennt-Leuchtturm, Wärmestube-bis, Akutfall offen, Notruf wartet, Umweltreiz je Person). Räumliche und zeitliche Skala: 1 h, 72 h, Zellgröße und was eine Zelle in Metern bedeutet; mit der neuen Bevölkerung (56.060 Agenten, Zensus-Gitter) ändert sich die räumliche Skala. |
| 3 Prozessüberblick und Ablaufplanung (*scheduling*) | ◐ | Docstring `abm.py` (Schritte 0–9), Report 5.2 (veraltet) | Eine aktuelle, nummerierte Reihenfolge der Teilprozesse je Stunde, die genau der Schleife in `simuliere()` entspricht, mit Angabe, ob Agenten **synchron oder in zufälliger Reihenfolge** aktualisiert werden, wer bei knapper Kapazität zuerst bedient wird (Reihenfolge der Schlange) und wann Zustände wirksam werden (gleiche Stunde oder nächste). Das ist für Replikation zentral und fehlt ganz. |

### Design concepts

| Konzept (ODD / ODD+D) | Status | Wo | Was fehlt |
|---|---|---|---|
| Theoretischer und empirischer Hintergrund (ODD+D I.i) | ◐ | Report 1.1–1.3 (PADM mit PMT), `variablen_pmt_padm.md` | Zuordnung, welche Teile der Theorie im Modell **umgesetzt** sind und welche nicht (z. B. Informationssuche teils, soziale Normen nicht als eigene Größe). Empirische Grundlage klar trennen: geschätzt aus (simulierten) Survey-/Spieldaten, kalibriert (Berlin 2025), gesetzt (Annahmen-Register). |
| Individuelle Entscheidung (ODD+D II.i): Subjekte, Ziele, Rationalität, Anpassung, soziale Normen, räumliche und zeitliche Aspekte, Unsicherheit | ◐ | Report 5.2 Schritte 3–5, `02_auswertung.py` | Ausdrücklich nennen: Entscheidungsebene ist die Person, nicht der Haushalt (oder doch? mit der Bevölkerung offen); Ziele (Versorgung, Information, Wärme, Sicherheit); Art der Rationalität (begrenzt, stochastisch, Zufallsnutzen); wie Agenten sich an Lage anpassen (Neubewertung der Reaktion); zeitlicher Horizont (kein Vorausplanen); wie Unsicherheit eingeht (gar nicht ausdrücklich). |
| Lernen (ODD+D II.ii) | ✗ | – | Satz, dass Agenten nicht lernen (außer: ausverkauft/überlastet gemerkt für eine Stunde, Leuchtturm-Kenntnis). Das ist eine bewusste Entscheidung und sollte so stehen. |
| Wahrnehmung (*sensing*, ODD+D II.iii) | ◐ | Report 5.2 Schritt 2, AENDERUNGEN_C Abschnitt 3 | Liste, was ein Agent weiß und woher: Nachbarn (8 Zellen), Umweltreiz je Person, Warnkanäle, Überlastung der Vorstunde (global oder lokal?), eigener Vorrat. Ob Wahrnehmung fehlerfrei ist. |
| Vorhersage (*prediction*, ODD+D II.iv) | ✗ | – | Ein Satz: Agenten machen keine Vorhersage über die Dauer des Ausfalls; „Dauer“ wirkt nur als Hinweisreiz. |
| Interaktion (ODD+D II.v) | ◐ | Report 5.2 Ende (Nachbarn, Schlangen) | Direkt (mündliche Warnung, Nachbar-Effekt) vs. indirekt (über Kapazität, Lager, Schlangen); Reichweite; ob Kommunikation stattfindet. |
| Kollektive (ODD+D II.vi) | ✗ | – | Haushalte als Kollektiv? Pflegebeziehungen? Derzeit offenbar keine Kollektive außer implizit „Haushalt mit Kindern“; das klar sagen, vor allem nach Umstieg auf die synthetische Bevölkerung mit Haushalten. |
| Heterogenität (ODD+D II.vii) | ◐ | Report 5.2 (Merkmale aus Befragten, Random Intercept) | Tabelle: welche Merkmale heterogen sind (Vorrat, Kanäle, PMT-Werte, Vertrauen, Auto, Ofen, Dämmung, Stockwerk, Bargeld …) und woher (Survey, Bevölkerung, Annahme). Hinweis aus der Statistikprüfung S8: Faktorwerte sind geschrumpft. |
| Stochastizität (ODD+D II.viii) | ◐ | im Code verstreut | Liste aller Zufallsprozesse (Ziehen der Agenten, Random Intercept, Losgehen, Zielwahl, Kanäle, Akutfälle, Ruhezeit, Wartezeit …) und wie Seeds gesetzt werden (gleiche Seeds über Szenarien). |
| Beobachtung (ODD+D II.ix) | ◐ | `simuliere()` gibt DataFrame zurück; Kennzahlen in 03/05/07 | Liste der Ausgaben je Stunde und der abgeleiteten Kennzahlen mit Definition (Versorgungsgrad, je_luecke_lang, Kritikalität, Kipp-Definition, Servicegrad), Monte-Carlo-Umfang. |
| Emergenz | ◐ | Report 5.2 Ende („Kaskaden, die niemand programmiert hat“) | Welche Ergebnisse emergent sind (Schlangen, Ausverkauf, Kaskaden) und welche direkt vorgegeben (Netzausfall, Notstrom). |
| Anpassung, Ziele (*adaptation, objectives*) | ◐ | siehe Entscheidung | wie oben |

### Details

| Element | Status | Wo | Was fehlt |
|---|---|---|---|
| Umsetzungsdetails (ODD+D III.i) | ◐ | README „Starten“, `alles_ausfuehren.sh` | Sprache, Bibliotheken mit Versionen, Laufzeit je Lauf, Ort des Codes, wie man einen Lauf reproduziert; die Web-Demo als zweite Implementierung (Vergleich in `web/vergleich_ergebnis.md`) erwähnen. |
| 5 Initialisierung | ◐ | `erzeuge_bevoelkerung`, Docstring, `bevoelkerung/README.md` | Zustand zum Zeitpunkt 0 als Liste: woher die Agenten kommen (Survey-Befragte vs. synthetische Bevölkerung, Replikate), Startwerte (Vorrat, Temperatur, Akkus, Bargeld, Netz), ob die Initialisierung je Lauf zufällig ist. Mit Cs neuer Bevölkerung offen. |
| 6 Eingangsdaten | ◐ | `daten/szenario.json` (mit Begründungen), `daten/parameter.json` | ODD meint zeitlich veränderliche Treiber: Außentemperatur, Netzverfügbarkeit, Notstrom-Kurve, Wasser, Warnzeitpunkt. Sie stehen in `szenario.json`; im ODD genügt eine Tabelle mit Verweis. Klarstellen, dass `parameter.json` Parameter und nicht Eingangsdaten im ODD-Sinn sind. |
| 7 Submodelle | ◐ | Report 5.2, `hazard_modell.py`, 02, `abm.py` Funktionen | Je Submodell ein eigener Abschnitt mit Gleichung, Parametern (Wert, Einheit, Herkunft: geschätzt / kalibriert / gesetzt) und Begründung: Auskühlung (Newton), Mobilfunk und Akkus, Wasser, Notstrom und Diesel, Warnkanäle und Empfang, PADM-Beachten/Verstehen, Reaktions-MNL, Hazard (cloglog, Formel mit Intervall), Folgegänge nach Bedarf, Ziel-MNL inkl. Boni, Kapazität und Schlange, Lager, Bezahlen und Bargeld, Akutfälle und Rettungsdienst, Wärmestube, Abreise, Leuchtturm-Kenntnis, Lautsprecherwagen, Dunkelheit. Das ist der größte Block; die Inhalte gibt es, aber nur im Code und in den Nachträgen. |

### Was neben dem ODD noch fehlt

- **TRACE-Dokument** (Grimm et al. 2014), offene Aufgabe im Validierungsleitfaden. Die Inhalte liegen weitgehend vor: Annahmen-Register, Review 2 und 3, Ketten- und Statistikprüfung, Gegencheck, Validierung mit Präregistrierung, Web-Python-Vergleich. TRACE würde sie nur ordnen.
- **Konzeptionelles Diagramm**: Theoriegrafik (`report/theorie_grafik.py`) und Kettenprüfung (Mermaid) existieren; ein ODD sollte auf beide verweisen.
- **Zusammenfassung im Haupttext** („summary ODD“, eine halbe Seite) im Report und auf der Website, das volle ODD als Anhang.

## Empfehlung

1. `report/ODD.md` anlegen, gegliedert nach Grimm et al. 2020 mit den ODD+D-Fragen in den Design-Konzepten. Paket E schreibt, Paket C liefert die Zustands- und Submodell-Tabellen (am besten halbautomatisch aus `STANDARD_SZENARIO` und `szenario.json` erzeugt, damit sie nicht wieder veralten).
2. Erst nach Cs Fertigmeldung schreiben (neues Szenario-Set, 2^4-Design, Bevölkerung), weil sich Entitäten, Skalen und Initialisierung dadurch noch ändern.
3. Report 5.2 und 5.4 durch die ODD-Zusammenfassung ersetzen, damit es nur eine Beschreibung gibt.
4. Aufwand grob: 1 Tag für ODD, ein halber für TRACE, weil die Inhalte schon da sind.
