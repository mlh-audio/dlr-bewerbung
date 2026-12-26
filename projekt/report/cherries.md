# Online-Befragung nach CHERRIES

*Stand 20.12.2026. Gehört zum Fragebogen [survey/fragebogen.md](../survey/fragebogen.md) und zum
Bericht [report.md](report.md), Abschnitt 3.1.*

> **Die Befragung ist nicht im Feld.** Es gibt bisher keine echten Antworten. Alle Daten, die das
> Projekt auswertet, sind simuliert (`01_survey_simulieren.py`). Diese Datei beschreibt den
> **geplanten** Ablauf nach CHERRIES. Punkte, die erst im Feld entstehen (Rücklauf, Ausschlüsse,
> Dauer), sind als „im Feld zu berichten“ markiert, damit sie später nicht vergessen werden.

CHERRIES (*Checklist for Reporting Results of Internet E-Surveys*; Eysenbach, 2004) ist eine
Checkliste für Berichte über Online-Befragungen. Sie hat acht Teile. Die Tabelle folgt ihnen Punkt
für Punkt.

| Teil | Punkt | Stand im Projekt | Wo |
|---|---|---|---|
| **1 Design** | Beschreibung des Designs | Querschnittliche Online-Befragung, rund 20 Minuten, mit eingebettetem faktoriellem Survey: 3 von 32 Kern-Vignetten (4 × 2 × 4) und 2 von 4 Compound-Vignetten (Netz × Frost) je Person. Danach optional ein Serious Game, verknüpft über einen Teilnahmecode. Zielgruppe: Erwachsene ab 18 in Deutschland. Die Stichprobe ist **nicht** probabilistisch geplant (Online-Access-Panel mit Quoten), ein probabilistisches Panel wird geprüft. | `survey/fragebogen.md`, Aufbau; `survey/methodik_grundlagen.md`, Abschnitt 14 |
| **2 Ethik und Einwilligung** | Ethikvotum | Noch nicht beantragt. Die Zuständigkeit am DLR ist zu prüfen. | `methodik_grundlagen.md`, Abschnitt 16 |
| | Einwilligung | Seite 2: Information zum Datenschutz, Einwilligung EI01 (Teilnahme, mindestens 18 Jahre) und **getrennte ausdrückliche Einwilligung EI02** für Gesundheitsangaben (Art. 9 Abs. 2 lit. a DSGVO). Ohne EI02 werden die Gesundheitsfragen nicht gezeigt. Inhaltshinweis auf Seite 1, Abbruch jederzeit, Aufklärung am Ende. | `fragebogen.md`, Blöcke E, D, Z |
| | Datenschutz | Keine Namen, E-Mail- oder IP-Adressen. Die Daten sind **pseudonymisiert, nicht anonym** (Teilnahmecode). Löschung über den Code möglich. Open Data nur nach Prüfung der Re-Identifizierbarkeit (Alter in Gruppen, PLZ-Region). Abstimmung mit der Datenschutzstelle steht aus. | `fragebogen.md`, Block D; `methodik_grundlagen.md`, 16 |
| **3 Entwicklung und Pretest** | Entwicklung | Items in Anlehnung an PMT (Rogers, 1975, 1983) und PADM (Lindell & Perry, 2012). Die Herkunft je Item steht im Codebook. Fassung 2 nach einem Methodik-Review (17.12.2026). Netzmodul (Block H) mit OSSS-3, LSNS-6 und eigenen, als nicht validiert markierten Items (seit 19.12.2026). Die Items sind **nicht validiert**. | `survey/codebook.md`, `survey/methodik_review.md`, `survey/variablen_pmt_padm.md` |
| | Pretest | Geplant in drei Stufen: kognitive Interviews (5–8 Personen, davon mindestens zwei über 70), technischer Pretest (10–20 Personen, mindestens drei Smartphones) und Item-Pretest (100–150 Personen) mit Split-Ballot zu Reihenfolge und Polung sowie Web Probing. Danach wird der Fragebogen eingefroren und der Analyseplan auf OSF registriert. | `fragebogen.md`, Pretest-Plan; `survey/messmodell_plan.md` |
| **4 Rekrutierung und Stichprobe** | offen oder geschlossen | Geschlossen geplant (Einladung über ein Panel). | `methodik_grundlagen.md`, 14 |
| | Kontaktweg | Einladung durch den Panelanbieter, kein offener Link in sozialen Medien. | geplant |
| | Werbung | Keine. | geplant |
| | Fallzahl | Die Power-Analyse (simuliert) empfiehlt rund 1.000 Personen bei 3 Vignetten je Person. Sie wird nach dem Pretest mit der echten Spielquote neu gerechnet. | `06_power_analyse.py`, Bericht 9.1 |
| **5 Durchführung** | Plattform | SoSci Survey; das Projekt wird aus `survey/sosci_fragen.py` erzeugt (`sosci_projekt.xml`). Ein Demo-Projekt ohne Auswertung ist eingerichtet. | `survey/sosci_live_aenderungen.md` |
| | Kontext | Wissenschaftliche Befragung zum Verhalten im Stromausfall; Hinweis, dass die Ergebnisse in Planungsmodelle fließen. | `fragebogen.md`, Block E |
| | freiwillig, Pflichtfragen | Freiwillig. Keine Pflichtfragen außer den Einwilligungen; jede Frage kann übersprungen werden. | Block E |
| | Anreize | Noch offen (hängt vom Panel ab). | im Feld zu berichten |
| | Zeitraum | Noch offen. | im Feld zu berichten |
| | Zufall in Reihenfolge und Inhalt | Items innerhalb einer Frage in zufälliger Reihenfolge; Vignetten zufällig ohne Zurücklegen mit gleich häufiger Ziehung (SoSci-Zufallsgeneratoren VT01, VT02). | `fragebogen.md`, Blöcke V und K |
| | adaptive Fragen | Ja, über Filter: EI01, EI02 (Gesundheit), MB03 (Vorrat), Option „tanken“ nur mit Auto, Block K, Spiel nur mit Zustimmung. | `fragebogen.md`, Filterhinweise |
| | Zahl der Items und Seiten | 23 Seiten; das Codebook führt 145 Variablen (einschließlich Spiel-Log und Steuervariablen). | `survey/codebook.csv` |
| | Vollständigkeitsprüfung | Keine erzwungene Antwort; fehlende Werte werden kodiert (−9 weiß nicht oder keine Angabe, −1 nicht gezeigt). | `fragebogen.md`, Schreibweise |
| | Zurückblättern | Erlaubt; der Teilnahmecode bleibt dabei gleich. | Block S |
| **6 Rücklauf** | Besucher, Ansichtsrate, Teilnahmerate, Abschlussrate | Nicht vorhanden. Im Feld aus den SoSci-Variablen (`FINISHED`, `LASTPAGE`) und den Zahlen des Panels zu berechnen und als Flussdiagramm zu berichten. | `survey/export_sosci.py` → `survey/export/ausschluesse.md` |
| **7 Mehrfachteilnahme** | Cookies, IP-Prüfung, Logdateien, Registrierung | Keine IP-Speicherung. Schutz über das Panel (eine Einladung je Person) und den Teilnahmecode; Dubletten-Prüfung im Export ist noch nicht gebaut. | geplant |
| **8 Auswertung** | unvollständige Fragebögen | Ausschluss in fester Reihenfolge: keine Einwilligung, nicht beendet, „nur umschauen“ (ZS01), nicht ernsthaft (ZE01), Aufmerksamkeitscheck AC01 falsch, zu schnell (Relative Speed Index über 2,0; Grenzwert vor der Erhebung festlegen). Eine Analyse ohne die Ausschlüsse 2 bis 6 läuft als Robustheitsprüfung. | `fragebogen.md`, Datenqualität; `export_sosci.py` |
| | auffällige Zeitstempel | Gesamtzeit unter 40 % des Medians und Straightlining werden nur markiert (Sensitivität), nicht ausgeschlossen. | `survey/export/qualitaet_echt.csv` (im Feld) |
| | statistische Korrektur | Gewichtung nach Alter, Geschlecht und Bildung geplant (GESIS-Leitfaden). Sie korrigiert nur, was mit diesen Merkmalen zusammenhängt. Messmodell: CFA (ML), Omega, HTMT, Messinvarianz (metrisch, angenähert, zwei Altersgruppen); ordinale Schätzung (WLSMV, `lavaan`) mit skalarer Invarianz über drei Altersgruppen, alles an simulierten Antworten. | `methodik_grundlagen.md`, 14; `messmodell_plan.md` |

**Was die Simulation ersetzt und was nicht.** Die simulierte Befragung (800 Personen) prüft die
Auswertungskette: ob die Modelle die bekannten „wahren“ Parameter wiederfinden (94 von 101 im
95-%-Intervall). Sie sagt nichts über Rücklauf, Verständnis der Items oder Verzerrungen durch das
Panel. Diese Punkte beantwortet erst der Pretest.

## Quellen

DOI über Crossref geprüft am 20.12.2026.

- Eysenbach, G. (2004). Improving the quality of web surveys: The Checklist for Reporting Results of
  Internet E-Surveys (CHERRIES). *Journal of Medical Internet Research, 6*(3), e34.
  https://doi.org/10.2196/jmir.6.3.e34
- Lindell, M. K. & Perry, R. W. (2012). The Protective Action Decision Model: Theoretical
  modifications and additional evidence. *Risk Analysis, 32*(4), 616–632.
  https://doi.org/10.1111/j.1539-6924.2011.01647.x
- Rogers, R. W. (1975, 1983), siehe Bericht.
- Weitere Quellen zu Panels, Gewichtung und Datenqualität: `survey/methodik_grundlagen.md`, Abschnitt 17.
