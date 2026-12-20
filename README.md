<p align="center"><a href="https://mlh-audio.github.io/dlr-bewerbung/"><img src="docs/bilder/vorschau.jpg" alt="Projektseite öffnen" width="900"></a></p>
<h3 align="center"><a href="https://mlh-audio.github.io/dlr-bewerbung/">▶ Zur Projektseite: Überblick in fünf Minuten, Live-Karte, Spiel im Browser</a></h3>

# Bevölkerungsverhalten bei einem Stromausfall: von der Befragung zum agentenbasierten Modell

> **Alle Verhaltensdaten in diesem Projekt sind simuliert.** Es ist ein Lern- und
> Demonstrationsprojekt. Die Zahlen zeigen, wie die Methode funktioniert, nicht wie sich echte
> Menschen verhalten. Echt sind nur die Orte (OpenStreetMap, Liste der KAT-Leuchttürme der Stadt),
> Einwohnerverteilung und Haushaltsstruktur von Sankt Augustin (Zensus 2022) und die
> Haushaltsstichprobe des Mikrozensus-Campus-Files 2010, aus der die synthetische Bevölkerung
> gebaut ist. *Stand: Version 2, 20.12.2026 (Version 1: Tag `v1.0`).*

Das Projekt führt die Kette vor, um die es in der DLR-Stelle 6923 „Erhebung und Modellierung von
Bevölkerungsverhalten“ geht: Eine Online-Befragung und ein Serious Game erheben Verhalten, eine
statistische Auswertung macht daraus Parameter, ein agentenbasiertes Modell (ABM) rechnet damit
die Nachfrage nach Versorgung, Information und Hilfe bei einem 72-stündigen Stromausfall in
Sankt Augustin, mit allen 56.060 Einwohnerinnen und Einwohnern als synthetischer Bevölkerung.
Eine Szenario-Leiter trennt einzelne Stressoren (Kälte, späte Warnung, Herdeneffekt,
Personalmangel), ihre Kombination als Compound Event und vier Hebel; untersucht werden
Kapazitätsbedarf, Kipppunkte und Hysterese, und eine präregistrierte Validierung prüft das Modell
an sechs dokumentierten Ausfällen. Theoretische Grundlage
ist die *Protection Motivation Theory* (PMT), eingebettet in das *Protective Action Decision Model*
(PADM): Jeder Agent durchläuft jede Stunde die Kette von der Warnung bis zur Handlung.

**Projektseite:** [https://mlh-audio.github.io/dlr-bewerbung/](https://mlh-audio.github.io/dlr-bewerbung/) (Überblick in fünf Minuten, Live-Karte, Spiel im Browser) · English version: [README_EN.md](README_EN.md) · Bericht mit allen Grafiken: [report/report.md](projekt/report/report.md)

*Mit KI-Unterstützung (Claude Code) gebaut; Fragestellung, Design und Prüfung: Marvin Hannas.*

```
 ERHEBEN                      AUSWERTEN                   MODELLIEREN                      ANALYSIEREN
 survey/ (SoSci, PMT+PADM) ┐                                                               05 Kapazität, Kipppunkte, 2⁴-Design
 01_survey_simulieren      ├► 02_auswertung.py ──► daten/parameter.json ──► abm.py ─────►  07 Abhängigkeiten, Resilienz, Dosis-Wirkung
 game/spiel.py (PyGame)    ┘  CFA, Hazardmodell,   (einzige Brücke)        PADM-Kette,      08 Lagebild (Bayes), 10 Bayes-Netz
   └ Teilnahmecode verknüpft   MNL, PADM-Kette                    ▲        ODD: report/     09 Warnung, Reaktion, Regler
     Survey und Spiel                                             │            │            validierung/ Muster, Morris, Sobol, Puls
 bevoelkerung/: Zensus 2022 + Campus-File ─► synthetische Bevölkerung ┘          │
 06_power_analyse.py: Wie groß muss die echte Studie sein?                    ├──► web/index.html (Browser-Demo)
 survey/codebook_pruefen.py: Jeder Modellparameter hat eine Frage             └──► st_augustin/ (räumlich verankertes ABM)
```

## Starten

```bash
git clone https://github.com/mlh-audio/dlr-bewerbung.git
cd dlr-bewerbung/projekt                             # alle Projektdateien liegen in projekt/
python3 -m venv .venv                                  # nur beim ersten Mal
.venv/bin/python -m pip install -r requirements.txt    # feste Versionen
./alles_ausfuehren.sh                                  # alles, ca. 105 Minuten
./alles_ausfuehren.sh --schnell                        # weniger Läufe, vorhandene Bevölkerung wiederverwenden, ca. 35 Minuten
```

Immer `.venv/bin/python` benutzen: In der zsh zeigt `python3` auf ein anderes Python. Die
Laufzeiten gelten für einen Mac mit 10 Kernen (Apple Silicon); jeder Schritt zeigt die Minuten seit
Start, und am Ende schreibt der Lauf `ergebnisse/lauf_manifest.json` (Commit, Paketversionen,
Bevölkerungs- und Mastquelle, Laufzeit).

**Campus-File oder Ersatz-Seed.** Das Mikrozensus-Campus-File 2010 darf nicht weitergegeben werden
und liegt deshalb nicht im Repository. Wer es selbst herunterlädt (Forschungsdatenzentren der
Statistischen Ämter) und nach `bevoelkerung/rohdaten/campusfile/` legt, bekommt die
Standard-Bevölkerung. Ohne die Datei baut der Gesamtlauf einen **Ersatz-Seed** (konstruierte Haushaltstypen, die jede
Zensus-Kategorie abdecken), sagt das deutlich am Anfang und am Ende und rechnet damit; die Ergebnisse weichen
um etwa einen Prozentpunkt ab. Fehlt die Bevölkerung ganz, bricht der Lauf ab, statt still auf das
Gitter zurückzufallen.

| Zum Anschauen | Wie |
|---|---|
| Projektseite mit Live-Karte aller 192 Szenarien und Spiel im Browser | [https://mlh-audio.github.io/dlr-bewerbung/](https://mlh-audio.github.io/dlr-bewerbung/) oder `docs/index.html` per Doppelklick |
| Web-Demo Version 1 (Gitter-ABM, gegliedert nach den vier Resilienzfähigkeiten) | `web/index.html` per Doppelklick |
| Karte Sankt Augustin (Agenten Stunde für Stunde) | `st_augustin/sankt_augustin_karte.html` per Doppelklick |
| Serious Game | `.venv/bin/python game/spiel.py` |
| Grafiken | `ergebnisse/01_…png` bis `23_…png`, `ergebnisse/lagebild_*.png`, `ergebnisse/bayes_netz_*.png`, `validierung/V*.png`, `st_augustin/ergebnisse/F*.png`, `report/bilder/pmt_padm_kette.png` |

## Aufbau: vier Resilienzfähigkeiten

Die Ergebnisse sind nach vier Fähigkeiten geordnet, **inspiriert vom Framework für operatives
Resilienzmanagement von Lichte, Sill Torres & Engler (2022)**, *Infrastructures* 7(5). Uns ist
davon nur die Kurzbeschreibung bekannt; welche Teile des Projekts zu welcher Fähigkeit gehören,
haben wir selbst entschieden.

| Fähigkeit | Frage | Im Projekt |
|---|---|---|
| **Überwachen** | Wie ist die Lage jetzt? | Kritikalitätsindex K = Nachfrage / Kapazität je Service, Resilienzkurve, Verkehrsnachfrage, Warnreichweite, Reaktionen, Karte |
| **Antizipieren** | Wo liegen die Grenzen? | Kapazitätsbedarf, Suche nach Kipppunkten, Puls-Test auf Hysterese, Compound Events im 2⁴-Design (`05`, `validierung/`), Frühwarnsignale |
| **Reagieren** | Was hilft? | Hebel D1–D4 auf Grundszenario und Worst Case, Dosis-Wirkung der BBK-Vorsorge, Notstrom und Diesel (`07`), Warnmix, Kampagne, Vertrauen, Batterieradio, Mobilfunk-Variante (`09`), Regler in der Web-Demo |
| **Lernen** | Wie wird das Modell besser? | Messmodell (CFA), Parameter Recovery, echte Spiel-Logs einlesen, Power-Analyse (`06`), Bayes-Update des Lagebilds (`08`), Bayes'sches Netz (`10`), präregistrierte Validierung, Morris und Sobol (`validierung/`) |

## Theoretischer Rahmen: PADM mit eingebetteter PMT

Zwei Theorien teilen sich die Arbeit (bibliografische Angaben vor Veröffentlichung prüfen):

- Das **Protective Action Decision Model** (PADM; Lindell & Perry, 2012) beschreibt den **Weg einer
  Information**: Hinweisreize und Warnungen → empfangen, beachten, verstehen → Wahrnehmung von
  Bedrohung, Schutzmaßnahmen und Akteuren → Informationssuche → Entscheidung → Verhalten, beeinflusst
  von situativen Förderern und Hindernissen.
- Die **Protection Motivation Theory** (PMT; Rogers, 1975; 1983) liefert die **Bewertung** in der
  Mitte: Bedrohungseinschätzung (Schwere + Verwundbarkeit − Vorteile des Nichtstuns) und
  Bewältigungseinschätzung (Wirksamkeit + Selbstwirksamkeit − Kosten der Maßnahme) → adaptive oder
  maladaptive Reaktion.

![PADM-Kette mit eingebetteter PMT-Bewertung](projekt/report/bilder/pmt_padm_kette.png)

Jedes Konstrukt ist im Fragebogen, in den Daten, in der Auswertung und im Modell nachvollziehbar.
Die vollständige Tabelle Konstrukt → Theorie → Item → Variable → Parameter steht im
[Bericht, Abschnitt 1.2](projekt/report/report.md#12-vom-konstrukt-zum-modellparameter); hier die Kurzform:

| Konstrukt | Theorie | Frage | Variable | Modellparameter |
|---|---|---|---|---|
| Schwere, Verwundbarkeit, Belohnungen des Nichtstuns | PMT, Bedrohung | SW01, VU01, BE01 | `schwere`, `verwund`, `belohn` → `bedrohung` | `handeln.bedrohung`, `reaktion.*.bedrohung` |
| Wirksamkeit, Selbstwirksamkeit, Kosten | PMT, Bewältigung | RE01, SE01, RC01 | `wirks`, `selbstw`, `kosten` → `bewaeltigung` | `handeln.bewaeltigung`, `reaktion.*.bewaeltigung`, `kampagne_bewaeltigung` |
| Furcht | PMT, Mediator (optional) | FU01 | `furcht_c` | `handeln.furcht_c`, `reaktion.*.furcht_c` |
| Reaktion adaptiv / informieren / abwarten / maladaptiv | PMT und PADM | RK01–03 | `reaktion`, `reaktion_detail` | `reaktion.*`, `reaktion_detail.horten`, `handeln.reaktion_*` (Zustand wirkt auf die Rate) |
| Hinweisreize: Dauer, Umwelt, Nachbarn, Quelle der Warnung | PADM | Vignettenfaktoren | `stunde`, `umwelt`, `nachbarn`, `warnkanal` | `handeln.log_stunde`, `.umwelt`, `.nachbarn`, `.warnkanal_*` |
| Empfang über Warnkanäle | PADM | WK01 | `kanal_app` … `kanal_social` | `padm.empfang.*` |
| Beachten, Verstehen | PADM | BA01, VS01 | `beachten`, `verstehen` | `padm.beachten.*`, `padm.verstehen.*`, `handeln.warnung_x_beachten` |
| Wahrnehmung der Akteure (Vertrauen, Expertise, Schutzverantwortung) | PADM | AK01 | `vertrauen_behoerden_c`, `vertrauen_hilfsorg_c`, `vertrauen_medien_c`, `verantwortung_behoerden_c` | `handeln.vertrauen_behoerden_c`, `padm.beachten/verstehen.*`, `aktion.*.vertrauen_hilfsorg_c`, `reaktion.*.vertrauen_medien_c`, `reaktion.*.verantwortung_behoerden_c`, `vertrauen_verschiebung` |
| Informationssuche und -quellen | PADM | IS01, IQ01 | `info_suche_c`, `info_*` | `reaktion.informieren.info_suche_c`, `padm.info_quelle.*` |
| Förderer und Hindernisse | PADM | MA04, MA09–MA11, MB07 | `auto`, `bus`, `mobil_eingeschraenkt`, `pflege`, `strom_geraet` | `aktion.*.auto`, `verfuegbarkeit` (tanken nur mit Auto), `handeln.mobil_eingeschraenkt`, `.pflege`, `.strom_geraet` |

**Grenze:** Beide Theorien sagen Absichten besser vorher als tatsächliches Verhalten. **Genau deshalb
Survey + Serious Game:** Die Vignetten messen Absichten, das Spiel Entscheidungen, und das Modell
schätzt die Lücke als eigenen Parameter. Weitere Grenzen (additive Indizes, PADM als Rahmen- statt
Rechenmodell, kurze Skalen, Hazardmodell nur für das erste Losgehen) im Bericht, Abschnitt 1.3.

**Ausblick, nicht umgesetzt:** Schwellenmodelle kollektiven Verhaltens (Granovetter, 1978) wären
eine theoretische Grundlage für die Kipppunkte: Ob eine Kaskade entsteht, hängt an der Verteilung
individueller Schwellen. Forschung zu sozialer Identität und kollektiver Resilienz (Drury, Cocking &
Reicher, 2009) betont, dass Massenpanik in Katastrophen selten ist; deshalb heißt das maladaptive
Verhalten im Modell *Horten* und *Verdrängen*, nicht Panik, und gegenseitige Hilfe wäre der nächste
Baustein.

## Was wo liegt

Alle Pfade in diesem README beziehen sich auf den Ordner [`projekt/`](projekt/); die Projektseite liegt in [`docs/`](docs/).

| Datei / Ordner | Was passiert | Aufgabe aus der Anzeige |
|---|---|---|
| `survey/fragebogen.md`, `survey/codebook.csv`, `survey/sosci_projekt.xml` | Fragebogen für SoSci Survey (Projekt-ID 573432) / LimeSurvey: PMT- und PADM-Skalen, faktorielle Vignetten, Compound-Vignetten, Pretest-Plan; `variablen_pmt_padm.md` ist die verbindliche Variablenliste | Online-Survey |
| `survey/codebook_pruefen.py` | prüft, dass jeder Modellparameter einer Frage zugeordnet ist | Brücke Erhebung → Modell |
| `survey/export_sosci.py` | bringt echte SoSci-Antworten ins Format von `daten/personen.csv`, mit Teilnahmecode | Online-Survey → Auswertung |
| `game/` | PyGame-Prototyp „72 Stunden ohne Strom“, Teilnahmecode (`teilnahmecode.py`), loggt jede Entscheidung im Format von `daten/game_long.csv` | Serious Game |
| `01_survey_simulieren.py` | 800 synthetische Befragte mit allen PMT- und PADM-Konstrukten, Vignetten, Spiel-Logs; „wahre“ Parameter | Daten (simuliert) |
| `skalen.py`, `hazard_modell.py` | Messmodell je Skala, Faktorwerte und PMT-Indizes; eigener Schätzer für das diskrete Hazardmodell mit Random Intercept | Statistische Auswertung |
| `02_auswertung.py` | CFA, Omega, HTMT, Messinvarianz, Hazardmodell (cloglog, Random Intercept), Ziel- und Reaktions-MNL, PADM-Kette, Parameter Recovery; `--nur-echt` für echte Daten | Statistische Auswertung |
| `survey/messmodell_cfa.R` | ordinale CFA und Invarianz in lavaan als Referenz (geschrieben, mangels R noch nicht gelaufen) | Statistische Auswertung |
| `bevoelkerung/` | synthetische Bevölkerung: Zensus 2022 holen, Seed aus dem Campus-File (oder Ersatz-Seed), IPU-Synthese in 20 Replikaten, Validierung gegen den Zensus, Prüfskript | Bevölkerungsgruppen, Raum |
| `abm.py` | das Modell: Personen und Haushalte, Nachbarschaft, PADM-Kette mit PMT-Bewertung, Tagesrhythmus, Vorräte, Kapazitäten, Lager, Service-Abhängigkeiten, Akutfälle, Wärmestube, Abreise | Konzeptionelles Modell, ABM |
| `03_simulation.py` | Monte Carlo, Nachfrage gegen Kapazität, Szenarienvergleich | Nachfrage nach KRITIS-Services |
| `05_kipppunkte.py` | Kritikalitätsindex, Kapazitätsbedarf, Bifurkation, Kipp-Wahrscheinlichkeit, Frühwarnsignale, 2⁴-Design mit Compound-Überschuss, Hebel auf R0 und C3 | Kritikalität, Tipping Points, Compound Events |
| `06_power_analyse.py` | simulationsbasierte Power-Analyse für die echte Studie | Studienplanung |
| `07_abhaengigkeiten.py` | Notstrom und Kaskade, Verkehrsnachfrage, Resilienzkurve mit Kennzahlen, Dosis-Wirkung der BBK-Vorsorge | Kritikalität, Kaskaden, Nachfrage (Verkehr) |
| `08_lagebild_bayes.py` | Bayes-Update: aus gemeldeten Schlangen die soziale Ansteckung schätzen, kritische Versorgungslage vorhersagen | Lagebild, Lernen |
| `09_warnung_padm.py` | Warnreichweite je Kanal, Nachfrage aus Hortkäufen, alle Szenarien der Leiter und die Regler | Adaptives Verhalten, Nachfrage |
| `10_bayes_netz.py` | Bayes'sches Netz (pgmpy) aus ABM-Läufen: Versorgungslücke vorhersagen, Ursachen diagnostizieren | Lagebild, Lernen |
| `validierung/` | präregistrierte Muster aus sechs Ereignissen, Morris-Screening, Sobol-Indizes, Puls-Test auf Hysterese | Validierung, Tipping Points |
| `web/` | JavaScript-Port von `abm.py` im Browser, gegen Python geprüft | Präsentation |
| `st_augustin/` | dasselbe Modell mit der synthetischen Bevölkerung auf der Karte von Sankt Augustin, Nachfrage über das Straßennetz den echten Orten zugeordnet | räumlich verankertes ABM |
| `docs/` | Projektseite (GitHub Pages): statisches HTML, Karten als vorgerechnete Zählwerte je 100-m-Zelle, Spiel als Browser-Fassung, Fragebogen als PDF | Präsentation |
| `report/` | Bericht, ODD+D mit TRACE (`odd.md`), STRESS-ABS (`stress.md`), CHERRIES (`cherries.md`), Validierung, Annahmen-Register (V2 erzeugt von `skripte/register_v2.py`), unabhängige Prüfberichte (`review_2.md`, `review_3_logik.md`, `ketten_pruefung*.md`, `statistik_pruefung.md`, `gegencheck_*.md`, `gesamtcheck_v2.md`, `abschlusspruefung_v2.md`), Grafik des theoretischen Rahmens (`theorie_grafik.py`) | Präsentation |

## Grundlage 1 – Erheben

**Online-Befragung (`survey/`).** Der Fragebogen ist als Projekt in SoSci Survey angelegt
(Projekt-ID 573432; Import-Datei `survey/sosci_projekt.xml`, Abgleich über die SoSci-API mit
`survey/sosci_hochladen.py pruefen`). Die Druckansicht aus SoSci liegt als [survey/fragebogen_sosci.pdf](projekt/survey/fragebogen_sosci.pdf). `survey/fragebogen.md` wird bei jedem Gesamtlauf aus derselben
Quelle erzeugt wie das XML, damit beide wortgleich bleiben. Er erhebt Merkmale (Alter, Kinder, Auto,
Bus, Mobilität, Pflege, Vorräte, Erfahrung, Medikamente, medizinische Geräte, Heizung ohne Strom),
die sechs PMT-Konstrukte und Furcht mit je drei Items, die PADM-Blöcke (Warnkanäle, Beachten,
Verstehen, Vertrauen in Behörden, Feuerwehr/THW und Medien, Informationssuche) und dann faktorielle
Vignetten:

> „An einem Werktag im Januar fällt um 7 Uhr morgens in Ihrer ganzen Region der Strom aus. …
> *[Draußen ist es dunkel, weil die Straßenbeleuchtung aus ist. Die Tankstelle an der Ecke hat
> geschlossen … / Geschäfte … haben teilweise geöffnet.]* *[Es gibt bisher keine offizielle Warnung /
> Auf Ihrem Handy erscheint eine offizielle Warnmeldung … / Die Sirenen heulen … / Ein Nachbar
> erzählt Ihnen …]* *[Etwa ein Viertel Ihrer Nachbarn ist schon losgegangen …]*“
> Dann für fünf Zeiträume (0–3, 3–12, 12–24, 24–48, 48–72 h): „Würden Sie **in diesem Zeitraum**
> Ihre Wohnung verlassen? Wenn ja, wohin zuerst?“ Am Ende: „Welche Aussage beschreibt am besten,
> wie Sie in dieser Situation insgesamt reagieren würden?“ (gezielt das Nötige tun, erst
> Informationen suchen, abwarten, so viel wie möglich besorgen, nicht daran denken)

Jede Person bekommt drei von 32 Vignettentypen (Quelle der Warnung × Umweltreiz × Nachbarn). Weil
die Faktoren zufällig kombiniert werden, kann man ihre Effekte trennen. Ein zweiter Vignettenblock
variiert *Handynetz ja/nein × Kältewelle ja/nein* und soll die Annahmen für Compound Events durch
Daten ersetzen. Das Codebook ordnet jede Frage einem Modellparameter zu.

**Serious Game (`game/`).** Man erlebt den Stromausfall Stunde für Stunde und entscheidet jede
Runde: abwarten, einkaufen, tanken, Apotheke/Arzt, Anlaufstelle oder Gebiet verlassen.
Warnzeitpunkt, Tempo der Nachbarn und eine Kältewelle ab Stunde 36 (bei der Hälfte der Personen,
per Radiomeldung „strenger Frost bis −12 °C“, die Wohnung kühlt doppelt so schnell aus) werden pro
Person zufällig gesetzt. Die Items im Spiel sind selbst formuliert und **nicht validiert**.

**Survey und Spiel über den Teilnahmecode verknüpft.** SoSci zeigt am Ende einen Code aus 6
Zeichen mit Prüfziffer (z. B. `K7M2Q7`; jeder einzelne Tippfehler fällt auf, `game/teilnahmecode.py`).
Im Spiel gibt man ihn ein; das Spiel schreibt den Code zu jeder Sitzung. `survey/export_sosci.py`
bringt den SoSci-Export ins Format von `daten/personen.csv` (mit Spalte `teilnahmecode`, Person-IDs
ab 1.000.000), und `02_auswertung.py --spiel-logs` führt beides über den Code zusammen. So stehen für
die Spieldaten alle Merkmale aus dem Survey zur Verfügung, ohne dass das Spiel sie noch einmal
abfragt. Doppelte oder ungültige Codes werden nicht zugeordnet, fehlende Werte gemeldet. Echte
Antworten und Logs stehen in `.gitignore`. (Vorsicht: `--spiel-logs` überschreibt
`daten/parameter.json`.)

**Simulierte Daten (`01_survey_simulieren.py`).** Solange es keine echten Daten gibt, erzeugt
dieses Skript 800 Befragte aus festgelegten „wahren“ Parametern, mit begründeten Korrelationen
zwischen den Konstrukten (z. B. Vertrauen in Behörden und Beachten von Warnungen). Die Effekte
liegen auf latenten Konstrukten, die Items kommen aus einem Faktormodell; absichtlich eingebaut sind
Störungen, die das Schätzmodell nicht kennt (Zustimmungstendenz, ein Methodenfaktor, Streuung je
Person und Vignette). Im Spiel handeln die simulierten Personen früher, als sie im Fragebogen
angeben: die **Lücke zwischen Absicht und Verhalten**.

## Grundlage 2 – Auswerten (`02_auswertung.py`)

1. **Messmodell:** konfirmatorische Faktorenanalyse aller 13 Skalen mit mehreren Items (`semopy`):
   CFI 1,000, RMSEA 0,003, SRMR 0,023; Omega 0,68–0,83; HTMT höchstens 0,65; metrische Invarianz
   nach Alter hält. Die gute Passung ist erwartbar, weil die Daten aus einem Faktormodell stammen.
   Aus den Faktorwerten die PMT-Indizes `bedrohung = Schwere + Verwundbarkeit − Belohnung` und
   `bewaeltigung = Wirksamkeit + Selbstwirksamkeit − Kosten`, eine gängige Vereinfachung.
2. **Wann geht jemand los?** Ein diskretes Hazardmodell mit cloglog-Link und Random Intercept
   (in R grob `glmer(..., family = binomial("cloglog"), offset(log(intervall_h)))`):
   `handeln ~ log_stunde + nachbarn + warnkanal + warnung:beachten + umwelt + bedrohung * bewaeltigung + furcht + vertrauen + reaktion + vorrat + kinder + mobil_eingeschraenkt + pflege + strom_geraet + slot + game + (1 | person)`
   - `exp(xβ + u)` ist eine **Rate pro Stunde**, die das ABM direkt nutzt; die Länge der
     Zeiträume in der Vignette geht exakt ein.
   - Die **SD des Random Intercepts** sagt, wie unterschiedlich Menschen ticken.
   - Der Koeffizient von **game** misst den **Format-Effekt** (Spiel gegen Fragebogen); das Modell rechnet mit dem Spiel-Niveau. In einer früheren Fassung
     verschwand er ohne Random Intercept fast, weil schnelle Spieler früh aus dem Log ausscheiden
     (Selektionseffekt).
   - `slot` fängt Reihenfolge-Effekte der Vignetten ab, `reaktion` ist die Gesamtreaktion.
3. **Wohin?** Multinomiales Logit über fünf Ziele: einkaufen, tanken (nur mit Auto), Apotheke/Arzt,
   Anlaufstelle (Notruf, Hilfe, Wärme) und Gebiet verlassen, mit Vertrauen in Hilfsorganisationen
   und Handlungskosten; Standardfehler nach Person geclustert.
4. **Wie insgesamt?** Multinomiales Logit über die Reaktion (adaptiv, informieren, abwarten,
   maladaptiv) mit Bedrohung, Bewältigung, ihrer Interaktion, Furcht, Vertrauen in Behörden und
   Medien, Schutzverantwortung und Infosuche; Standardfehler nach Person geclustert.
5. **PADM-Kette:** Anteile der Warnkanäle und Informationsquellen, Beachten und Verstehen in
   Abhängigkeit vom Vertrauen in Behörden.
6. **Parameter Recovery:** 94 von 101 wahren Werten liegen im 95-%-Intervall (93 %), trotz der
   eingebauten Störungen (`ergebnisse/16_parameter_recovery.png`); Hazard 26 von 26, Ziel 35 von 35,
   Reaktion 30 von 36, PADM 3 von 4. Die Abweichungen sitzen fast alle im Reaktions-Logit. Das ist
   eine **Verifikation** des Schätzers, keine **Validierung** des Modells.

Ergebnis: `daten/parameter.json`, die einzige Verbindung zwischen Statistik und Modell.

## Grundlage 3 – Modellieren (`abm.py`)

Die vollständige Beschreibung nach dem ODD-Protokoll (mit ODD+D für die Entscheidungen und TRACE
für die Prüfung) steht in [report/odd.md](projekt/report/odd.md). Kurzfassung:

- **Synthetische Bevölkerung** (`bevoelkerung/`): die 56.060 Einwohnerinnen und Einwohner von
  Sankt Augustin als Agenten, in rund 27.800 Haushalten auf 1.254 bewohnten 100-m-Zellen. Gebaut
  aus Haushalten des Mikrozensus-Campus-Files 2010, per Iterative Proportional Updating (IPU) auf die
  Zensus-2022-Tabellen der Stadt gewichtet, in 20 Replikaten. Die Einstellungen (PMT, Vertrauen,
  Warnkanäle, Vorräte) kommen per Hot-Deck von simulierten Befragten mit gleicher Altersklasse,
  Kinder- und Autostatus. Nachbarn sind die 8 nächsten Personen außerhalb des Haushalts.
  Ohne Campus-File baut der Gesamtlauf einen Ersatz-Seed (Ergebnisse weichen um etwa einen
  Prozentpunkt ab). Lagebild (08) und Bayes-Netz (10) rechnen für tausende Läufe auf einem
  Gitter mit 2.500 Agenten.
- **Ablauf je Stunde:** Auskühlung und Verbrauch → Hinweisreize (Nachbarn, geschlossene Läden) →
  Empfang der Warnung über funktionierende Kanäle → Beachten und Verstehen (Eigenschaft der Person)
  → PMT-Bewertung und Reaktion (nur bei Auslösern neu) → Losgehen (geschätztes Hazardmodell; danach
  nur bei Bedarf) → Ziel (geschätztes multinomiales Logit) → Bedienung in zufälliger Reihenfolge
  bis Kapazität und Lager → Abreise des Haushalts.
- **Lage aus `daten/szenario.json`** (gemeinsam für Modell, Spiel, Survey-Texte, Karte und Web;
  jeder Wert mit Begründung und Quelle). Grundszenario R0: 72 h Stromausfall an einem Januartag ab
  6 Uhr; die Wohnungen kühlen aus; der Mobilfunk fällt nach etwa 30 Minuten Akkupuffer zu rund
  90 % aus und kommt über Aggregate gestuft zurück (70 % nach 48 h, wie in Berlin 2026); Notstrom
  haben nur 8 % der Läden, 2 % der Tankstellen und 5 % der Apotheken, der Diesel reicht 20 h;
  Leitungswasser bleibt weitgehend (95 % ab 24 h, 85 % ab 48 h); Bargeld ist knapp; die Warnung
  kommt nach 3 h; die KAT-Leuchttürme sind ab 2 h mit 4 Kräften besetzt (13 Anliegen je Stunde und
  2.500 Einwohner, hergeleitet) und werden nach der Warnung verstärkt.
- **Kalibriert** ist nur die Nutzung der Leuchttürme, an Berlin 2025 (rund 1 % der Betroffenen).
- **Service-Abhängigkeiten** (*inspiriert von den Service-Abhängigkeitsmodellen im DLR-Projekt
  PreKris*): `abm.ABHAENGIGKEITEN` hält fest, wovon jeder Service abhängt (Strom, Diesel, Netz,
  Personal, Lager).

**Szenario-Leiter** (`daten/szenario.json`):

| Gruppe | ID | Name | Was anders ist als in R0 |
|---|---|---|---|
| Referenz | R0 | Grundszenario | siehe oben |
| Stressor | B1 | Kältewelle | ab 36 h −8 °C tags, −12 °C nachts |
| | B2 | Späte Warnung | Warnung erst nach 12 h |
| | B3 | Herdeneffekt | Nachbar-Effekt × 2 (Gerüchte, Hamsterkäufe) |
| | B4 | Leuchttürme mit 1 Kraft | Personal gebunden, keine Verstärkung |
| Leiter | C1 → C2 → C3 | Kälte + späte Warnung → + Herdeneffekt → Worst Case (+ 1 Kraft) | |
| Hebel (je auf R0 und C3) | D1 | Vorsorge nach BBK | alle Haushalte mit 10 Tagen Essen und Wasser, Batterieradio, Bargeld, Hausapotheke, Powerbank |
| | D2 | Robuster Mobilfunk | alle Masten 72 h mit Notstrom |
| | D3 | Diesel-Nachschub für den Handel | Notstrom endet nicht nach 20 h |
| | D4 | Besonnene Bevölkerung | Nachbar-Effekt × 0,5 |
| Anhang | X1 | Keine offizielle Warnung | |

**Regler auf R0:** Mobilfunk-Standard `berlin_aggregate` (Variante `grossflaechig` als Worst Case);
Batterieradio 25 % (nicht repräsentative deutsche Umfrage rund 22 %, Spanien 2025 50 % als
Sensitivität); BBK-Vorsorge 10 % der Haushalte (Spanne 5–20 %, abgeleitet aus NeuENV 2013 und
YouGov 2026, Originale prüfen); Kampagne, Vertrauen, Warnmix.

Die Gewichte von Hazard, Ziel- und Reaktionswahl und der PADM-Kette sind **geschätzt** (aus
simulierten Daten). Alles andere sind **gesetzte Annahmen** mit Quelle; Herkunft und Prüfstatus im
[Annahmen-Register](projekt/report/annahmen_register.md).

## Ergebnisse

Alle Zahlen: Mittel über 30 Läufe mit der synthetischen Bevölkerung, simuliert. Details und
Grafiken im [Bericht](projekt/report/report.md).

### Überwachen: Wie ist die Lage?

| Szenario | Versorgungsverlust (h) | Schutzverlust (h) | ≥ 12 h ohne Essen/Wasser | abgereist | Leuchtturm kippt |
|---|---|---|---|---|---|
| R0 Grundszenario | 16,6 | 14,0 | 26 % | 22 % | 0 % |
| B1 Kältewelle | 16,7 | 22,0 | 26 % | 23 % | 0 % |
| B3 Herdeneffekt | 21,0 | 14,0 | 26 % | 26 % | 0 % |
| B4 Leuchttürme mit 1 Kraft | 16,6 | 14,0 | 26 % | 22 % | 100 % |
| C3 Worst Case | 20,0 | 21,9 | 26 % | 28 % | 97 % |
| D1 Vorsorge nach BBK | 1,7 | 12,9 | 0 % | 7 % | 0 % |
| X1 Keine Warnung | 14,1 | 14,0 | 28 % | 15 % | 0 % |

*Versorgungsverlust* ist die Fläche über der Kurve des Versorgungsgrads (Anteil, der weder ansteht
noch ohne Essen oder Wasser ist), *Schutzverlust* dasselbe für den Schutzgrad (kein offener
Akutfall, keine leere Medikation, keine starke Auskühlung).

- **Der Engpass ist die Versorgung, nicht der Leuchtturm.** Rund ein Viertel ist im Grundszenario
  mindestens 12 Stunden am Stück ohne Essen oder Wasser, weil kaum ein Laden Notstrom hat.
  Supermarkt, Tankstelle und Apotheke sind in jedem Szenario überlastet.
- **Das Leistungsmaß bestimmt das Urteil mit:** Der Servicegrad (Sicht der Infrastruktur) verliert
  in R0 rund 62 Stunden, der Versorgungsgrad (Sicht der Bevölkerung) rund 17.
- **Kälte trifft den Schutz** (+8 h), nicht die Versorgung.
- **Warnung:** Bis Stunde 24 erreicht sie 95 %, verstanden wird sie von 44 %. Weil das Netz zur
  Warnung schon weg ist, kommt sie zuerst über Sirene, Nachbarn und Batterieradio. Ohne Warnung (X1)
  ist der Versorgungsverlust kleiner, weil Gewarnte früher losgehen und die wenigen offenen Läden
  schneller leeren.
- **Verkehr:** rund 115.000 Autofahrten in 72 h, viel davon Suchverkehr
  (`ergebnisse/verkehrsnachfrage.csv` als Schnittstelle zu einem Verkehrsmodell).

### Antizipieren: Wo liegen die Grenzen?

- **Kapazitätsbedarf statt Kalibrierung:** Im Grundszenario reichen rund **2 Kräfte** je
  Leuchtturm (P(Kippen) ≤ 10 %); geplant sind 4. Mit robustem Mobilfunk oder BBK-Vorsorge braucht es 3,
  weil mehr Menschen von den Leuchttürmen erfahren. Im Worst Case erhöhen Vorsorge und Netz die Spitzenlast am
  schwach besetzten Leuchtturm: Bessere Information erhöht die Nachfrage.
- **Kein Kipppunkt:** Über den sozialen Einfluss (Faktor 0–3) gibt es keine Schwelle, und im
  Puls-Test erholt sich der Leuchtturm nach einem Ausfall sofort (keine Hysterese). Das System ist
  monostabil mit einer Überlastschwelle.
- **Compound Events:** Im vollständigen 2⁴-Design ist der Überschuss **leicht negativ**
  (Versorgungsverlust −0,80 h [−1,00; −0,59]): Die Stressoren überlappen, statt sich zu verstärken.
  Der Herdeneffekt treibt die Versorgung, die Kälte den Schutz. Das gilt unter den modellierten
  Kopplungen.

### Reagieren: Was hilft?

| Hebel | Versorgungsverlust auf R0 | auf C3 |
|---|---|---|
| D1 Vorsorge nach BBK | −14,8 h | −15,3 h |
| D2 Robuster Mobilfunk | ≈ 0 | ≈ 0 |
| D3 Diesel-Nachschub für den Handel | −0,6 h | −0,6 h |
| D4 Besonnene Bevölkerung | −2,0 h | −5,2 h |
| *Kampagne (Bewältigung +0,5 SD, Vorrat +2 Tage)* | *−9,6 h* | |

- **Vorsorge der Haushalte ist mit Abstand der stärkste Hebel.** **Besonnenheit wirkt unter Last
  stärker** (2,6-mal so stark im Worst Case).
- **Dosis-Wirkung:** Der Anteil, der 12 Stunden unversorgt ist, fällt fast linear mit dem Anteil
  vorsorgender Haushalte, von 29 % (niemand) über 26 % (Status quo 10 %) bis 0 (alle). **Unter 5 %
  kommt man erst ab rund 80 %.**
- **Notstrom:** Mit unbegrenztem Diesel senkt voller Notstrom den Versorgungsverlust auf rund
  3 Stunden; reicht der Diesel nur 20 Stunden, bringt mehr Notstrom fast nichts.
- **Vertrauen** wirkt stark auf das Verstehen der Warnung (14 % bis 72 %), kaum auf die Versorgung.

### Lernen: Wie wird das Modell besser?

- **Messmodell und Recovery** (`02`): CFA mit sehr guter Passung, 94 von 101 wahren Werten im
  95-%-Intervall, trotz eingebauter Fehlspezifikation. Verifikation, keine Validierung.
- **Echte Daten einlesen:** `02_auswertung.py --spiel-logs` verknüpft Spiel-Logs über den
  Teilnahmecode mit dem SoSci-Export; `--nur-echt` wertet nur echte Befragte aus.
- **Studienplanung (`06`):** Empfehlung **N ≈ 1.000, 3 Vignetten**; Engpass ist der Format-Effekt
  des Spiels (etwa 400 Befragte, bei halb so großen Effekten etwa 1.600).
- **Bayes-Update des Lagebilds (`08`)**, *eine vereinfachte, von ERIMap inspirierte Idee*
  (Schneider, Halekotte, Comes, Lichte & Fiedrich, 2025; nur Titel und Kurzbeschreibung bekannt):
  Aus stündlichen, ungenauen Lagemeldungen schätzt es die soziale Ansteckung und sagt eine kritische
  Versorgungslage vorher. Abdeckung der 90-%-Intervalle 89–97 %, Brier-Skill 0,79; ist das Modell
  absichtlich falsch, sinkt die Abdeckung auf 62–85 %.
- **Bayes'sches Netz (`10`)**, ebenfalls nur *von ERIMap inspiriert*: sagt die Versorgungslücke gut
  vorher (Brier-Skill 0,85), aber schlechter als eine direkte Auszählung (0,91). Rückwärts erkennt
  es fehlenden Notstrom und fehlende Vorsorge, Kälte und Wasser nicht. **Welche Beobachtungen ein
  Lagebild braucht, hängt davon ab, welche Ursache man erkennen will.**
- **Validierung (`validierung/`, [Bericht](projekt/report/validierung.md)):** zehn präregistrierte Muster aus
  Berlin 2025, Köpenick 2019, Texas 2021, Spanien 2025, Warntag 2024 und Münsterland 2005. **Kein
  Muster ist rot**; die gelben zeigen, dass das Modell zu schnell informiert und selbst nach der
  Kalibrierung rund dreimal so viele Menschen zum Leuchtturm schickt wie in Berlin. Morris- und
  Sobol-Analyse: Die Versorgung hängt vor allem an Ladenkapazität, sozialem Einfluss und Vorsorge.

## Version 2: Wen trifft eine Krisenverkettung?

*Stand 20.12.2026, Zweig `v2`. Version 1 ist als Tag `v1.0` eingefroren; mit V1-Einstellungen
rechnet das Modell weiterhin bitgleich. Details: Bericht, Abschnitt 10.*

Version 2 fragt nicht mehr nur, wie es der Stadt geht, sondern **wen** es trifft. Hauptgruppe sind
Menschen ab 75, die allein in einer Privatwohnung leben (G1, 5 % der Bevölkerung). Neu im Modell:
- Pflegebedarf nach der Pflegestatistik;
- ein soziales Netz aus Hausgemeinschaft, Familie, Bekannten, Pflegediensten und digitalen Gruppen,
  mit Nachbarschaftshilfe und Nachsehen bei Älteren;
- Rettungsdienst und Feuerwehr als Kräfte-Pools, Pflegeheime, Kliniken und Dialyse;
- Winter-Kopplungen (Akkus, Masten, Notfälle, Leitungsfrost);
- 22 Masten aus der öffentlichen EMF-Zählung.

**Präregistriertes Experiment (Design A,** [OSF Teil 1](https://osf.io/kb58w/), [Teil 2](https://osf.io/b6zva/)**):**
Kälte × späte Warnung × Herdenverhalten × schwache Nachbarschaftshilfe × Mobilfunk × Wasserausfall
× Winter-Kopplungen, 192 Zellen × 30 gepaarte Läufe. Die Rohläufe waren bis zur Registrierung der
Auswertungsregeln versiegelt.

| Hypothese | Maß | G1 gegen Mitte | Mindestrelevanz | Entscheidung |
|---|---|---|---|---|
| H-A1 | Anteil ≥ 12 h mit ≥ 2 Mängeln | +0,09 Pp [−0,58; +0,80] | 2,0 Pp | widerlegt |
| H-A2 | Mangel-Personenstunden | +0,81 h [+0,30; +1,34] | 4,61 h | widerlegt |

- **Kein überproportionaler Compound-Effekt** für Alleinlebende ab 75, ebenso wenig für
  Pflegebedürftige, Menschen ohne Auto und Familien mit Kleinkind.
- **G1 ist trotzdem stärker belastet** (alle Stressoren: 15,4 % schwer mehrfach depriviert gegen
  11,1 % in der Mitte). Das kommt aus den Einzeleffekten, vor allem der Kälte, nicht aus einem
  Aufschaukeln.
- Ob der Compound-Effekt über- oder unteradditiv ist, hängt am Maß: In Y1 ist er im Stadtmittel
  rund 20 % überadditiv (Kälte × Wasser), in Y2 unteradditiv, weil späte Warnung und
  Herdenverhalten über denselben Kanal wirken (erkundend).
- Das soziale Netz schützt vor allem G1 (ohne Netz +7,2 Mangelstunden). Die Raten von Hilfe und
  Nachsehen sind Annahmen; Design S soll sie variieren.

**Modul B: Herdenschutz durch Vorsorge** ([Nachtrag 2b](https://osf.io/9xpf7/), 5.490 Läufe).
Wenn 80 statt 10 % der übrigen Haushalte nach BBK vorsorgen, haben Alleinlebende ab 75, die selbst
**nicht** vorsorgen, **5,4 Mangelstunden weniger** [−5,6; −5,2] bei einer Mindestrelevanz von 2,85 h:
**bestätigt**.
- Der Schutz läuft fast nur über Vorräte, weil Vorsorgende Läden und Ausgabestellen entlasten.
  Information allein bringt fast nichts.
- Es gibt keine Schwelle; jeder Prozentpunkt hilft. Unter allen Stressoren ist der Schutz etwa halb
  so groß.
- Wo die Vorsorgenden wohnen, ist fast egal, und niemand wird verdrängt.
- Menschen ohne Auto sind ebenfalls geschützt. Bei Pflegebedürftigen liegt der Schutz unter der
  Mindestrelevanz, bei Familien mit Kleinkind ist er unklar.
- Wie stark Vorsorgende Läden real entlasten, ist eine Modellannahme.

Dokumentation: [ODD+D mit TRACE](projekt/report/odd.md), [STRESS-ABS](projekt/report/stress.md) für die
Simulationsexperimente, [CHERRIES](projekt/report/cherries.md) für die geplante Befragung,
[Annahmen-Register V2](projekt/report/annahmen_register_v2.md).

## Entwicklung

Frühere Fassungen rechneten mit 2.500 Agenten auf einem Gitter, einer Warnung nach 12 Stunden und
einer Kapazität der Anlaufstelle, die so gewählt war, dass das Grundszenario knapp unter einem
Kipppunkt lag. Eine Prüfung der Annahmen hat das als Zirkelschluss benannt. Version 1 ersetzt das
durch eine hergeleitete Kapazität, eine Kalibrierung an beobachteter Nutzung, die synthetische
Bevölkerung, die Szenario-Leiter und eine präregistrierte Validierung. Die alten Szenarien stehen
unter `szenarien_alt` in `daten/szenario.json`.

## Ehrliche Grenzen

Woher jede Zahl kommt und wie gut sie belegt ist, steht im
[Annahmen-Register](projekt/report/annahmen_register.md); die vollständige Liste im Bericht, Abschnitte 10.6 und 11.

- **Alle Verhaltensdaten sind simuliert.** Die Validierung zeigt Plausibilität, nicht Richtigkeit.
- PMT und PADM sagen Absichten besser vorher als Verhalten; auch das Spiel ist kein echtes
  Verhalten. Bericht, Abschnitt 1.3.
- Bevölkerung: Seed von 2010; Einstellungen per Hot-Deck; nur Wohnbevölkerung, keine Pendler.
- Kalibrierung an Berlin im September, übertragen auf eine mittelgroße Stadt im Januar.
- Viele Infrastruktur- und Verhaltenswerte sind gesetzt, nicht erhoben.
- Kein Kipppunkt und ein leicht negativer Compound-Effekt (Version 1) gelten nur unter den
  modellierten Kopplungen. Version 2 koppelt Kälte an Akkus, Masten, Notfälle und Leitungen.
- Bedienung in zufälliger Reihenfolge statt nach Ankunft; keine Staus, Fahrzeiten oder
  Bargeldautomaten mit Kapazität; Agenten lernen nicht.
- Lagebild und Bayes-Netz rechnen auf dem Gitter; dasselbe Modell erzeugt und schätzt die Daten.
- Fragebogen- und Spiel-Items sind nicht validiert.
- Nicht abgedeckt: Stromnachfrage der Haushalte, getrennte Krisen mit Erholung dazwischen.
  Ergebnisse nach Gruppen und gegenseitige Hilfe gibt es seit Version 2; die Raten der Hilfe sind
  Annahmen.
- Version 2: Informationskette zu schnell, Leitungsfrost eine Obergrenze, Rettungsdienst in
  Design A nie knapp, Horizont 72 h; Hauptergebnisse nur mit dem Campus-File (Bericht 10.6).

## Quellen

- Theorie (bibliografische Angaben vor Veröffentlichung prüfen): Rogers (1975; 1983) und Floyd,
  Prentice-Dunn & Rogers (2000) zur Protection Motivation Theory; Lindell & Perry (2012) zum
  Protective Action Decision Model; Granovetter (1978) zu Schwellenmodellen; Drury, Cocking &
  Reicher (2009) zu Solidarität in Notlagen. Vollständige Angaben im Bericht.
- Methoden (zu prüfen): Grimm et al. (2020), Müller et al. (2013) und Grimm et al. (2014) zu ODD,
  ODD+D und TRACE; Morris (1991); Saltelli et al. (2010); Scheffer et al. (2009); Huff (1963/1964);
  Wood (2010).
- Szenario-Werte (Details und Prüfstatus in `daten/szenario.json`): TAB-Bericht Petermann et al.
  (2011), BT-Drs. 17/5672; BBK-Ratgeber; Berichte und Expertenkommission zum Berliner Stromausfall
  im Januar 2026; Berlin-Treptow-Köpenick 2025; NeuENV 2013 nach BT-Drs. 20/3009; YouGov/dpa 2026.
- Bezug zur Abteilung (nur Kurzbeschreibungen und Abstracts bekannt, deshalb „inspiriert von“):
  DLR-Projekt PreKris; Lichte, Sill Torres & Engler (2022), *Infrastructures* 7(5);
  Halekotte, Mentges & Lichte (2024); Schneider, Halekotte, Comes, Lichte & Fiedrich (2025), ERIMap.
- Daten: © OpenStreetMap-Mitwirkende (ODbL 1.0); Statistisches Bundesamt, Zensus 2022;
  Mikrozensus 2010 Campus-File (FDZ der Statistischen Ämter; Mikrodaten und Replikate werden nicht
  veröffentlicht).
