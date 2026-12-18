# Review 2: kritisches Gutachten zu agentic-model (Stand 17.12.2026, ca. 16 Uhr)

*Unabhängig und bewusst streng geschrieben, wie ein Gutachter am DLR lesen würde. Geprüft wurden Code, Fragebogen, Codebook, Doku und Ergebnisdateien im Zustand von etwa 15:45 bis 16:05 Uhr. Thread C hat `abm.py` während des Reviews erweitert (Tag/Nacht, Lager, Warnnutzen); die Zeilennummern zu `abm.py` beziehen sich auf den Stand von 16:05 Uhr. Eigene Testrechnungen liefen außerhalb des Projekts (Scratch-Ordner), in `daten/` und `ergebnisse/` wurde nichts geschrieben.*

*Eine Ausnahme muss ich offenlegen: Ich habe `survey/codebook_pruefen.py` gestartet, um die Konsistenz zu prüfen. Das Skript schreibt `survey/codebook.md` auch dann neu, wenn es danach mit FEHLER abbricht. Die Datei wird aus `codebook.csv` erzeugt und im Gesamtlauf (Schritt 2c) ohnehin neu geschrieben; inhaltlich ist nichts verloren, aber sie hat jetzt den Zeitstempel 16:05.*

---

## Kurzfassung und Gesamturteil

**Gesamturteil: handwerklich weit überdurchschnittlich für ein Portfolio-Projekt, theoretisch aber noch nicht „vollständig und korrekt“.** Die Kette Survey → Hazardmodell → ABM → Kipppunkte → Lagebild läuft, ist ehrlich als simuliert gekennzeichnet und erfindet keine Quellen. Fragebogen und Auswertung haben die meisten Empfehlungen des Methodik-Reviews umgesetzt.

Die Antwort auf Marvins Kernfrage lautet trotzdem **nein**:

- **PMT:** Alle sechs Konstrukte plus Furcht werden *gemessen*, *simuliert* und *geschätzt*. Im ABM wirken sie aber nur als zwei feste Summenindizes. Furcht wirkt nicht auf das Losgehen, und die Bewertung reagiert nicht auf Warnungen oder Hinweisreize (nur Kälte verschiebt sie). Zwei der vier Reaktionen (adaptiv, abwarten) sind im ABM verhaltensgleich. Damit ist die PMT im ABM **reduziert**, nicht vollständig umgesetzt.
- **PADM:** Die Kette Empfang → Beachten → Verstehen ist gebaut, hat aber einen Fehler, der sie praktisch wirkungslos macht: Beachten und Verstehen werden bei **jedem** stündlichen Empfang neu gewürfelt. Dadurch beachten nach 24 h 98 % die Warnung, auch Menschen mit geringem Vertrauen, für die die Auswertung 37 % schätzt (Testrechnung unten). Außerdem fehlen Teile des Modells: Wahrnehmung der Schutzhandlungen bei der *Wahl* der Handlung, die Verantwortungs-Dimension der Akteure, Hilfsorganisationen und Medien (erhoben, aber nirgends verwendet), Rückkopplung der Infosuche auf die Bedrohungswahrnehmung. Der „Umweltreiz“ bedeutet im ABM etwas anderes als in der Vignette.
- **Statistik:** Der Hazard-Schätzer ist korrekt hergeleitet und findet die Werte wieder. Die Recovery ist aber **zirkulär**, weil die wahren Effekte auf die *beobachteten* Skalen wirken (kein Messfehler, also keine Abschwächung) und weil Datenerzeugung und Schätzmodell identisch sind. Unsicherheit wird an keiner Stelle bis zum Kipppunkt weitergereicht. Das ABM verwendet den Vorrat anders, als er geschätzt wurde (Doppelzählung, +11 Prozentpunkte Losgehen bis 72 h in der Testrechnung).
- **Bayes:** Es gibt **kein Bayes-Netz**, und die Doku behauptet das auch nirgends (gut). `08` ist ein korrektes Gitter-Update eines einzigen Parameters mit synthetischer Likelihood. Die Temperierung 0,5 ist ad hoc, und nach 48 h liegt die Abdeckung des 90-%-Intervalls nur noch bei 82–84 %.

Die Stärken sind groß genug, dass sich die Mühe lohnt. Die kritischen Punkte unten (K1–K6) sollten vor dem Versand behoben oder offen benannt werden. Ein Gutachter mit Psychologie-Hintergrund findet K1, K2 und K4 in einer Stunde.

---

## 1 Stärken

1. **Rückverfolgbarkeit Frage → Spalte → Parameter → ABM.** `survey/variablen_pmt_padm.md`, Codebook und `codebook_pruefen.py` sind vorbildlich. Kaum eine echte Studie ist so dokumentiert.
2. **Hazard-Design statt „Stunde danach“.** Die Umstellung auf Intervalle mit cloglog und exakter Summe Σ h^β (`hazard_modell.py:14–25`) ist methodisch richtig und gut erklärt. Gradient analytisch, Random Intercept per Gauß-Hermite, SE aus der Hesse-Matrix: sauber.
3. **Survey-Methodik weitgehend umgesetzt:** Seriousness Check am Anfang (`ZS01`), AC02 nicht als Ausschluss, „pseudonymisiert“ statt „anonym“, eigene Art.-9-Einwilligung (`EI02`), Smartphone-taugliche Einzelfragen statt Matrix, Winter-Vignette, Zeiträume, Option „anderes“, `MB07` aufgeteilt, Hilfe-Hinweis, Pretest-Plan mit kognitiven Interviews und Präregistrierung.
4. **Experimentelle Logik:** 32 Vignettentypen ohne Zurücklegen; im Spiel fünf randomisierte Faktoren, damit Warnung, Nachbarn und Dauer nicht konfundiert sind (`game/szenario.py:13–50`).
5. **Ehrlichkeit:** Simuliert-Kennzeichnung überall, keine erfundenen Quellen, Bayes-Teil ausdrücklich „kein Bayes'sches Netz wie im Original“ (`web/index.html:331`, README 354–358), Frühwarnsignale ehrlich als schwach berichtet, „kein digitaler Zwilling“.
6. **Verifikation:** JS-gegen-Python-Vergleich mit 100 Läufen je Szenario (`web/vergleich_ergebnis.md`), Rauchtest-Modus mit eigenen Dateinamen, Kalibrierungsprüfung des Lagebilds statt nur Beispielbildern.
7. **Kopplung Survey ↔ Spiel** über Teilnahmecode mit Prüfziffer, Doppel-Code-Erkennung und klarer Behandlung fehlender Werte (`02_auswertung.py:117–180`).

---

## 2 PMT und PADM: Konstrukt für Konstrukt

Legende: ✅ umgesetzt · ◐ teilweise oder anders als die Theorie · ❌ fehlt

### 2.1 PMT (Rogers 1975, 1983)

| Konstrukt | Fragebogen | Daten (01) | Auswertung (02) | ABM | Befund |
|---|---|---|---|---|---|
| Schweregrad | ✅ SW01 | ✅ | ✅ über `bedrohung` | ✅ über `bedrohung` | – |
| Verwundbarkeit | ✅ VU01 | ✅ | ✅ | ✅ | – |
| Belohnungen (maladaptiv) | ◐ BE01 | ✅ | ✅ (−) | ✅ (−) | BE01_02/03 („abwarten erspart Mühe/Weg“) ist inhaltlich das Spiegelbild von RC01_01 („loszugehen wäre Aufwand“). Mit echten Daten korrelieren Belohnung und Kosten stark; in der Simulation ist r = 0,00, weil sie unabhängig erzeugt wurden. |
| Handlungswirksamkeit | ◐ RE01 | ✅ | ✅ | ✅ | Gemischter Bezug: RE01_03 fragt nach *Vorsorge* (vorher), RE01_01/02 nach *Selbstversorgung während* des Ausfalls. Die abhängige Variable ist das Losgehen während des Ausfalls. |
| Selbstwirksamkeit | ✅ SE01 | ✅ | ✅ | ✅ | – |
| Handlungskosten | ✅ RC01 | ✅ | ✅ (−) | ✅ (−) | – |
| Furcht | ✅ FU01 | ✅ | ◐ nur im Reaktionsmodell | ◐ nur Reaktionswahl | In der PMT (1983) wirkt Furcht über die Schwere-Einschätzung. Als „Mediator“ bezeichnet, aber keine Mediation geschätzt; auf das Losgehen wirkt Furcht gar nicht. |
| Bedrohung × Bewältigung | ✅ abgeleitet | ✅ | ✅ | ✅ | – |
| Schutzmotivation → Reaktion | ✅ VH + RK | ◐ | ◐ | ◐ | Zwei getrennte Modelle (Hazard und Reaktion) für dieselbe Entscheidung, in der Simulation unabhängig erzeugt. Im ABM werden sie mit gesetzten Regeln verkettet (K4). |
| Dynamik der Bewertung | – | – | – | ❌ | Bedrohung ist im ABM über 72 h konstant; nur `kaelte_schwere` verschiebt sie. Warnung, Schlangen und Nachbarn wirken direkt auf die Rate, nicht über die Bedrohungseinschätzung. |

### 2.2 PADM (Lindell & Perry 2012)

| Element | Fragebogen | Daten | Auswertung | ABM | Befund |
|---|---|---|---|---|---|
| Umwelthinweise | ✅ Vignette `umwelt` | ✅ | ✅ | ◐ | Vignette: „Straßenbeleuchtung aus, Tankstelle und Geschäfte geschlossen“. ABM: Schlange mit K > 1,5 *offener* Services (`abm.py:588`). Das ist ein anderes Konstrukt; Dunkelheit herrscht im Ausfall ab Stunde 1. Im Standardlauf ist der Reiz ab Stunde 2 in 69 % der Stunden an. |
| Soziale Hinweise | ✅ `nachbarn` | ✅ | ✅ | ◐ | Vignette: Anteil, der *schon* los ist (kumulativ, 0–75 %). ABM: Anteil der 8 Nachbarn, die *in den letzten 24 h* draußen waren, bis 100 % (Extrapolation). |
| Warnkanäle, Empfang | ✅ WK01 | ✅ | ✅ Anteile | ✅ | Gut gebaut. Empfangswahrscheinlichkeiten je Stunde sind gesetzt. |
| Beachten | ◐ BA01 | ✅ | ◐ | ❌ faktisch | (K1) Neu-Würfeln bei jedem Empfang. BA01_02 („nehme ich ernst“) misst eher Glaubwürdigkeit als Aufmerksamkeit. |
| Verstehen | ◐ VS01 | ✅ | ◐ | ◐ | Gleiche Neu-Würfel-Logik. VS01 mischt Wissen (Sirenensignale) und Verständlichkeit. Beides wird über P(Skala > 3) zu einer Wahrscheinlichkeit, eine willkürliche Schwelle (`02_auswertung.py:386`). |
| Bedrohungswahrnehmung | ✅ (PMT) | ✅ | ✅ | ◐ statisch | siehe PMT |
| Wahrnehmung der Schutzhandlungen | ◐ (RE/SE/RC) | ✅ | ✅ | ❌ bei der Wahl | Im PADM bewerten Menschen *Alternativen*. Die Zielwahl (MNL) nutzt nur Auto, Kinder, Alter, Zeit, Medikamente und Heizung, keinerlei Wahrnehmung (`02_auswertung.py:348`, `abm.py:741`). |
| Wahrnehmung der Akteure | ◐ AK01 | ✅ | ◐ | ◐ | Nur zwei von drei PADM-Dimensionen (Vertrauen, Expertise; die *Schutzverantwortung* fehlt). THW/Feuerwehr und Medien werden erhoben, aber nirgends verwendet. |
| Informationssuche | ◐ IS01 + IQ01 | ✅ | ✅ | ✅ | IS01 ist ein Einzelitem (keine Reliabilität). Im ABM führt Suche nur zum Empfang, nicht zur Neubewertung. |
| Förderer, Hindernisse | ✅ | ✅ | ✅ | ◐ | (K6) Agenten ohne Auto können „tanken“ wählen. `mobil_eingeschraenkt` beeinflusst Rate und Infoquelle, aber nicht Ziel oder Abreise. |
| Reaktion: Schutz / Info / emotionsbezogen | ✅ RK | ✅ | ✅ | ◐ | „abwarten“ = „adaptiv“ im ABM (K4). |

**Antwort auf die Frage:** Beide Modelle sind im **Fragebogen** fast vollständig, in den **Daten** und der **Auswertung** weitgehend umgesetzt. Im **ABM** ist die PMT auf zwei statische Indizes reduziert, und die PADM-Kette ist zwar gebaut, aber ihre mittleren Stufen (Beachten, Verstehen) sind durch einen Implementierungsfehler wirkungslos und mehrere Elemente wirken anders als in der Theorie. Die Formulierung „PMT vollständig … im ABM umgesetzt“ (`report/report.md:142`, README 377) sollte deshalb geändert werden.

---

## 3 Schwächen nach Schwere

### Kritisch

**K1 – Beachten und Verstehen werden stündlich neu gewürfelt; die PADM-Filter verpuffen.**
*Wo:* `abm.py:557` (`neu_b = wer & ~beachtet & (rng.random(n) < p_beachten)`), ebenso Verstehen; identisch kopiert in `st_augustin/02_simulation_raeumlich.py:365`.
*Problem:* Wer die App hat, empfängt die Warnung ab Stunde 12 jede Stunde mit 90 % erneut und bekommt jedes Mal eine neue Chance zu beachten. Die Auswertung liefert aber eine *Personeneigenschaft* („Wie sehr beachte ich Warnungen?“), keine Wahrscheinlichkeit pro Kontakt. Testrechnung: Bei geringem Vertrauen (< 2,5) schätzt die Auswertung P(beachten) = 0,37; nach 12 Kontakten beachten 99 %. Im Standardlauf beachten nach 24 h 97,6 % und verstehen 97,1 %. Deshalb ändern die Szenarien „Vertrauen −1/+1“ fast nichts (`ergebnisse/padm_szenarien.csv`: P(Kippen) 0,067 gegen 0,067) und der Vertrauens-Hebel ist im Modell eine Attrappe.
*Fix:* Beachten und Verstehen **einmal je Agent** würfeln (latente Eigenschaft) oder nur beim *ersten* Kontakt je Kanal; wiederholte Kontakte über einen eigenen, benannten Parameter (z. B. `wiederholung_bonus`) modellieren. Danach 09 und Web-Demo neu rechnen. **Paket C** (und F für die Kopie, B für die JS-Version).

**K2 – Der Warnungseffekt wird doppelt abgezinst.**
*Wo:* `abm.py:563` und die Rate in Zeile ~697 (`warn_wirkung * (empfangen & beachtet)`).
*Problem:* Der Koeffizient `warnkanal_app` stammt aus Vignetten, in denen jede befragte Person die Warnung *gelesen* hat. Er ist also schon ein Mittel über Menschen, die sie ernst nehmen, und solche, die das nicht tun. Das ABM multipliziert ihn zusätzlich mit P(beachten). Wird K1 behoben, wird dieser Fehler sichtbar (Warnung wirkt dann nur bei ~69 %).
*Fix:* Entweder die Warnung im Hazardmodell mit `beachten` interagieren lassen (`warnkanal × beachten_c`, dann ist die Zerlegung geschätzt) oder im ABM nur den *Empfang* als Filter nutzen. **Paket C**.

**K3 – Der Vorrat wird im ABM anders verwendet, als er geschätzt wurde (Doppelzählung der Zeit).**
*Wo:* `01_survey_simulieren.py:308` (Vorrat zu Beginn, konstant), `abm.py:697` (aktueller, sinkender Vorrat).
*Problem:* In Survey und Spiel ist `vorrat_tage` der Vorrat *zu Beginn*; dass Vorräte schrumpfen, steckt schon im Zeiteffekt `log_stunde`. Das ABM lässt den Vorrat zusätzlich stündlich sinken und setzt ihn in denselben Koeffizienten ein. Testrechnung (ohne Nachbarn, Warnung, Umweltreiz, mit Game-Verschiebung): P(mindestens einmal los bis 72 h) = 68,2 % mit der Survey-Logik gegen 78,7 % mit der ABM-Logik. Dazu kommt die Notfallregel (Vorrat 0 → p ≥ 0,5). Weil der Kipppunkt als Vielfaches von β_nachbarn gemessen wird, verschiebt dieser Fehler alle Kipppunkte.
*Fix:* Im ABM entweder den Startvorrat konstant einsetzen und Erschöpfung nur über die Notfallregel wirken lassen, oder im Survey/Spiel den aktuellen Vorrat als zeitvariable Kovariate erheben (das Spiel loggt ihn bereits in `verlauf.csv`) und dann `log_stunde` ohne Vorrat neu schätzen. **Paket C**, für das Spiel **A**.

**K4 – Reaktionsmodell und Hazardmodell sind nicht gemeinsam geschätzt, und „abwarten“ hat keine Wirkung.**
*Wo:* `abm.py:35` („adaptiv / abwarten -> normales Entscheidungsmodell“), Reaktionswahl ab Zeile 643; `01_survey_simulieren.py:344–356` (Reaktion unabhängig vom Losgehen erzeugt).
*Probleme:*
(a) „abwarten“ (32 % der Survey-Antworten) und „adaptiv“ sind im ABM verhaltensgleich. Theoretisch sollte Abwarten die Rate senken.
(b) Wer in der Vignette „horten“ angibt, hat die Zeitfragen derselben Vignette schon horten-konform beantwortet. Das ABM legt Hortphasen (p = 0,3/h, 12 h, +3 Tage) *zusätzlich* auf die geschätzte Rate: Doppelzählung, alle Hort-Parameter sind gesetzt.
(c) Die Reaktion wird pro Agent im Mittel 2,5-mal gezogen (Stunde 1, jede neue Warnung, erster Umweltreiz). Im Survey ist es *eine* Gesamtreaktion je Situation. So wird maladaptives Verhalten häufiger als gemessen (pro Zug 9,6 %, über 2,5 Züge grob 22 % der Agenten mindestens einmal).
*Fix:* Reaktionstyp **einmal** je Agent ziehen (oder je Krisenphase) und im Hazardmodell als Kovariate (`reaktion` × Zeit) mitschätzen, oder Hazard und Reaktion gemeinsam modellieren (z. B. Reaktion als latente Klasse). Für „abwarten“ einen geschätzten Effekt auf die Rate einbauen. Ehrlich benennen, dass die Hort-Mechanik eine Annahme ist. **Paket C**, Survey-Simulation **C**.

**K5 – Die Parameter Recovery ist zirkulär und zu optimistisch.**
*Wo:* `01_survey_simulieren.py:294–297` („Die wahren Effekte wirken auf diese beobachteten Werte“), `225` (Vertrauen), `skalen.py:5–10`.
*Problem:* (a) Die wahren Effekte wirken auf die *beobachteten* Skalenmittel, nicht auf die latenten Konstrukte. Damit gibt es keinen Messfehler-Bias; mit echten Daten wären die Koeffizienten bei Reliabilitäten um 0,72 spürbar abgeschwächt (die Größenordnung hängt von der Reliabilität des Index ab). (b) Datenerzeugung und Schätzmodell sind identisch (gleiche Prädiktoren, keine Person×Vignette-Varianz, keine Methodenvarianz, kein Ja-Sage-Stil, tau-äquivalente Items: deshalb ist Alpha = Omega auf drei Stellen, `ergebnisse/skalen_reliabilitaet.csv`). (c) Für das Ziel-MNL wird keine Recovery mit Intervallen berichtet, nur eine gedruckte Liste; `gebiet_verlassen` ist deutlich daneben (Intercept −6,04 statt −5,0; `log_stunde` 1,04 statt 0,7).
*Fix:* In 01 Effekte auf *latente* Werte legen und einen kleinen Robustheitslauf mit Fehlspezifikation zeigen (Person×Vignette-Effekt, Akquieszenz-Faktor, korrelierte Belohnung/Kosten). Recovery-Tabelle um das Ziel-MNL ergänzen. In README/Report klar trennen: Recovery = **Verifikation** des Schätzers, keine **Validierung** des Modells (offen aus Review 1, S1). **Paket C**, Doku **E**.

**K6 – Agenten ohne Auto tanken.**
*Wo:* `01_survey_simulieren.py:329–341` (tanken für `auto = 0` erlaubt), `abm.py:741` (Ziel-MNL ohne Verfügbarkeitsprüfung); im Fragebogen offen (Methodik-Review 14: „tanken ohne Auto noch nicht ausgeblendet“).
*Problem:* Testrechnung bei 24 h: P(tanken | ohne Auto) = 10,7 %. Etwa 10 % der Tank-Nachfrage kommt von Menschen ohne Auto. Tanken ist einer der Services, die kippen.
*Fix:* Im ABM `tanken` für `auto = 0` auf −∞ setzen (wie bei der Abreise, `abm.py:778`), in 01 ebenso; im Fragebogen die Option per Filter ausblenden. **Paket C**, Fragebogen **Methodik-Thread**.

### Wichtig

**W1 – Spiel-Faktoren werden nicht ausgewertet; die Game-Verschiebung ist kontaminiert.**
*Wo:* `game/szenario.py:30–50` (randomisiert: Medikamentenvorrat, akuter Bedarf in Stunde 18/36, Kältewelle 50 %), `game/logbuch.py` (nur in `verlauf.csv`, nicht in `game_long.csv`), `02_auswertung.py:279–286`.
*Problem:* Mit echten Spieldaten schluckt `game_verschiebung` die Effekte von Kältewelle, Fieber/Schnittwunde und sinkendem Spielvorrat. Das ABM legt dann seine eigene Kälte-Mechanik *und* diese Verschiebung oben drauf. „Absichts-Verhaltens-Lücke“ stimmt dann nicht mehr. Die Randomisierung im Spiel ist so umsonst.
*Fix:* Diese Spalten in `game_long.csv` übernehmen und im Hazardmodell als Kovariaten (nur Spielzeilen) schätzen. **Paket A** + **C**.

**W2 – Echte Befragte liefern keine Vignetten-Antworten; die Game-Verschiebung wird zwischen Stichproben statt innerhalb der Person geschätzt.**
*Wo:* `survey/export_sosci.py` (schreibt nur `personen_echt.csv`), `02_auswertung.py:162–164`.
*Problem:* Mit echten Daten kommen nur Personenmerkmale und Spiel-Logs dazu; die VH- und RK-Antworten aus SoSci werden nicht exportiert. Die Verschiebung vergleicht dann echte Spieler mit *simulierten* Befragten. Außerdem werden echte und simulierte Personen gemeinsam z-standardisiert (`skalen.py:64–65`), sodass sich die Indizes der simulierten Personen beim Anhängen echter Daten verschieben.
*Fix:* Export auf `survey_long` und `survey_vignetten` erweitern; echte und simulierte Daten nie in einer Schätzung mischen (Schalter „nur echt“). **Methodik-Thread** + **C**.

**W3 – Ausschlusskriterien aus der Präregistrierung sind im Export nicht umgesetzt.**
*Wo:* `survey/fragebogen.md:461–468` gegenüber `survey/export_sosci.py:30–35`.
*Problem:* AC01-Ausschluss, Relative Speed Index und Longstring-Markierung fehlen im Export; umgesetzt sind nur EI01, FINISHED, ZS01, ZE01. `MB03 ≤ MB02` wird nicht geprüft.
*Fix:* Im Export ergänzen, mit Zählung je Ausschlussgrund (Flussdiagramm). **Methodik-Thread**.

**W4 – Testtheorie: CFA, Messinvarianz, Diskriminanz fehlen im Code.**
*Wo:* `02_auswertung.py:224–227` (CFA „wäre der nächste Schritt“), `mcdonald_omega` (Pearson-ML statt polychorisch).
*Problem:* Empfehlung 10 aus dem Methodik-Review ist nur zur Hälfte umgesetzt (Omega ja; CFA mit WLSMV, Invarianz nach Alter/Kindern, Trennschärfen, Person×Vignette-Effekt, Slot/Carry-over als Kovariate nein). Die Korrelationsmatrix ist kein Ersatz für eine CFA. Inhaltliche Diskriminanzrisiken: Belohnung vs. Kosten (BE01_02/03 vs. RC01_01), Beachten vs. Vertrauen (BA01_02 „nehme ich ernst“, r = 0,47 in der Simulation *gesetzt*), Furcht vs. Schwere. Alle Items sind gleich gepolt (Empfehlung 8 bewusst nicht umgesetzt), Akquieszenz ist also nicht erkennbar. IS01 ist ein Einzelitem.
*Fix:* `02b_messmodell.R` mit `lavaan::cfa(..., ordered = TRUE)`, Invarianz (configural/metric/scalar), HTMT; nicht im Gesamtlauf, aber im Repo. Das ist zugleich Marvins stärkstes Feld (R). Slot als Kovariate und `(1 | person:vignette)` im Hazardmodell ergänzen (`hazard_modell.py` hat bisher nur einen Random Intercept). **C** bzw. **Methodik-Thread**.

**W5 – Keine Unsicherheitsfortpflanzung bis zum Kipppunkt, keine Intervalle für Kipppunkte.**
*Wo:* `05_kipppunkte.py:173–201` (15 Läufe je Faktor, Interpolation der ersten 50-%-Kreuzung), `09_warnung_padm.py` (30 Läufe, Punktwerte), `abm.py` (nur Punktschätzer aus `parameter.json`).
*Problem:* Kipppunkte wie 1,34 werden ohne Intervall berichtet, obwohl jede P(Kippen) auf 15 Läufen beruht (SE bis 0,13). Die „erste Kreuzung“ von 0,5 ist bei verrauschten Kurven nach unten verzerrt. Szenarienvergleiche in `padm_szenarien.csv` (0,067 gegen 0,067, 0,43 gegen 0,20) haben keine Konfidenzintervalle; mehrere Vergleiche werden ohne Korrektur nebeneinander interpretiert. Parameterunsicherheit (SE von β, `sd_person`) geht nirgends ins ABM (offen aus Review 1, S4).
*Fix:* Logistische Kurve P(Kippen | Faktor) an alle Läufe anpassen, Kipppunkt = Wendepunkt, Bootstrap-Intervall. In 09 Wilson-Intervalle. Ein Lauf „Posterior-Ziehungen statt Punktschätzer“ (β aus N(β̂, Σ̂)) für den Kipppunkt. **Paket C**.

**W6 – Die Power-Analyse deckt die Theorie-Parameter nicht ab und ist optimistisch.**
*Wo:* `06_power_analyse.py:107–110, 212–213, 258–261`.
*Problem:* Nur β_nachbarn und Game-Verschiebung. Für die PMT/PADM-Fragen fehlen Power-Angaben zur Wechselwirkung Bedrohung × Bewältigung (Interaktionen brauchen grob ein Vielfaches an N), zu den drei Warnkanal-Kontrasten und zum Reaktions-MNL. Annahmen sind günstig: alle Befragten spielen (SG02 ist freiwillig), kein Person×Vignette-Effekt, kein Abbruch, korrekt spezifiziertes Modell. Das ±20-%-Kriterium passt nicht zum Abstand zum Kipppunkt (Review 1, S4).
*Fix:* Spielquote (z. B. 30–50 %) und Vignetten-Varianz einbauen; Power für `bedrohung_x_bewaeltigung` und `warnkanal_*` ergänzen; Präzisionsziel aus dem Kipppunkt-Abstand ableiten. **Paket C** (06 gehört laut Memory zu C).

**W7 – Bayes-Lagebild: Temperierung ad hoc, Unterdeckung, kein starker Vergleichsmaßstab.**
*Wo:* `08_lagebild_bayes.py:123` (`TEMPERIERUNG = 0.5`), `121` (Prior), Kalibrierung `402–437`; Ergebnis `ergebnisse/lagebild_kalibrierung.csv`.
*Was korrekt ist:* Prior (Log-Normal mit Jacobi-Term), Gaußsche synthetische Likelihood mit Modell- plus Messvarianz, Normierung, Quantile auf dem Gitter, Vorhersage als Posterior-gewichtetes Mittel, getrennte Seeds für Ensemble und „wahre“ Läufe. Das ist sauber.
*Probleme:* (a) **Kein Bayes-Netz**, sondern ein Gitter-Update eines Skalars; die Doku sagt das richtig. (b) Die Abhängigkeit aufeinanderfolgender Stunden wird pauschal mit 0,5 gedämpft; Ergebnis: Abdeckung 90–94 % bis 24 h, dann 84 % (48 h) und 82–83 % (60–72 h), also überkonfident. (c) Die Kalibrierung zieht θ aus demselben Prior und nutzt dasselbe Modell („perfektes Modell“). Sie prüft nur innere Konsistenz. (d) Brier-Score nur gegen „nur Prior“; der naheliegende operative Vergleich, eine Persistenz-Vorhersage („jetzt überlastet → bleibt überlastet“), fehlt. Ohne ihn ist der Nutzen der Lagemeldungen nicht belegt. (e) Der Prior heißt „aus Survey + Spiel“, ist aber gesetzt (aus den Daten ergäbe sich SE(β_nachbarn)/β ≈ 4 %).
*Fix:* Temperierung per Kalibrierung wählen oder die Likelihood auf Differenzen bzw. ein AR(1)-Fehlermodell umstellen; Persistenz-Baseline und Reliabilitätsdiagramm ergänzen; Prior ehrlich als „Expertenannahme zur Übertragbarkeit“ benennen; eine Fehlspezifikations-Kalibrierung (z. B. Kapazität ±20 % unbekannt). Im Gespräch klar sagen: „Bayes-Update mit synthetischer Likelihood, kein Bayes-Netz.“ **Paket G**.

**W8 – Hazardmodell für das *erste* Losgehen wird im ABM für *alle* Gänge benutzt.**
*Wo:* `02_auswertung.py:265–270` (Risiko-Set bis zum ersten „ja“), `abm.py` Ruhe- und Wiederholungslogik.
*Problem:* Für Zweit- und Drittgänge gibt es keine geschätzte Rate; die Vorlage dafür (Block A, AV04) wird nicht genutzt. Die starre Ruhezeit ist bekannt und beauftragt; der Grundpunkt (Ereignis „erstmals“ vs. wiederkehrende Ereignisse) gehört aber in die Grenzen.
*Fix:* In der Doku benennen; mittelfristig AV04 als Spannweite für ein Wiederholungsmodell verwenden. **C**, **E**.

**W9 – Zentrale Aussagen sind Folgen gesetzter Annahmen (offen aus Review 1, K1).**
*Wo:* `abm.py:91–93` („Gewählt so, dass das Standard-Szenario knapp UNTER dem Kipppunkt liegt“), Anlaufstelle mit Kapazität 10 als Engstelle des Compound-Szenarios.
*Problem:* Kipppunkt 0,14 für „Mobilfunk + Kälte“ folgt fast vollständig aus gesetzten Boni (`kaelte_waerme_bonus`, `netz_anlaufstelle_bonus`) und der gesetzten Kapazität 10. Eine Grafik Kipppunkt × Kapazitätsniveau fehlt weiter.
*Fix:* Sensitivitätsanalyse (z. B. Morris oder ein Sobol-Ersatz mit wenigen Läufen) über die gesetzten Annahmen, mindestens Kipppunkt × Kapazität 80–150 %. **C**.

**W10 – Web-Demo weicht bei seltenen Ereignissen von Python ab.**
*Wo:* `web/vergleich_ergebnis.md`, Zeile „Standard“: P(Kippen) Python 9 % gegen JavaScript 0 % (je 100 Läufe; das ist kein Zufall, p < 0,01); „Mobilfunk + Kälte“: max. Schlange Apotheke 24,3 gegen 17,5.
*Problem:* Die Zusammenfassung nennt nur die größte Abweichung beim Anteil „losgegangen“ (1,1 pp). Gerade die Kipp-Kennzahl, die die Demo zeigt, stimmt im Standard nicht.
*Fix:* Ursache suchen (vermutlich Rundung der Kapazität, Reihenfolge der Bedienung oder Info-Aufwand an der Anlaufstelle); Vergleich um einen Test für P(Kippen) ergänzen. **Paket B**.

**W11 – Gesamtlauf bricht im Moment an Schritt 2c ab.**
*Wo:* `survey/codebook_pruefen.py:117–119`.
*Problem:* Die neuen Szenario-Schlüssel aus Thread C (`nacht_*`, `lager`, `ruhe_*`, `warnung_*`, `oeffnungszeiten` usw., 17 Stück) sind keiner Frage zugeordnet → `sys.exit(1)`. Das ist ein Zwischenstand der parallelen Arbeit, muss aber vor dem nächsten Gesamtlauf erledigt sein.
*Fix:* In `KEINE_BEFRAGUNGSGROESSE` eintragen oder Fragen zuordnen. **C** mit **Methodik-Thread**.

### Klein

- **Bereits bekannt und beauftragt** (nur der Vollständigkeit halber): kein Tag-Nacht-Rhythmus, starre Ruhezeit 24 h, unbegrenzte Lager, gleiche Kapazität aller Praxen und des Krankenhauses, Warnung ohne Nutzen, zu schwache Abreise bei Kälte. Thread C baut Tag/Nacht, Lager und Warnnutzen gerade ein.
- **Kritikalität mischt Bestand und Fluss** (alle Wartenden inkl. Rückstau / Stundenkapazität), dadurch ist „≥ 3 h über 1“ leicht erreichbar. `05_kipppunkte.py:99–111`. Ergänzend den Neuzugang / Kapazität berichten. **C**.
- **Frühwarnsignale:** Die „kippenden“ Läufe (Faktor ≈ Kipppunkt) und das Nullmodell (Faktor 1) unterscheiden sich im Kontrollparameter *und* sind nach dem Ergebnis ausgewählt. Das ehrlich so beschreiben. `05_kipppunkte.py:292–304`. **C**.
- **„Bifurkation“ und „Kipppunkt“** im strengen Sinn (Bistabilität, Hysterese) weiter nicht geprüft (Review 1, S3). **C/E**.
- **Omega aus Pearson-Korrelationen** bei 5-stufigen Items; polychorisch wäre korrekt. `02_auswertung.py:193–202`. **C**.
- **MNL (Ziel, Reaktion) ohne Clusterung:** bis zu 15 Survey-Zeilen plus Spiel je Person, Standardfehler zu klein. Cluster-robuste SE oder Mixed-MNL. `02_auswertung.py:348, 362`. **C**.
- **Risiko-Set verwirft gültige Antworten:** Die Instruktion fragt jeden Zeitraum „für sich“ (bedingt auf „noch nicht unterwegs“). Damit sind auch die Antworten nach dem ersten „ja“ gültige bedingte Antworten und könnten ins Hazardmodell. `02_auswertung.py:268–270`. Entscheidung begründen. **C**.
- **„Nicht-adaptive“ Gauß-Hermite mit 15 Punkten** ist bei σ ≈ 0,8 in Ordnung; der Hinweis „gleiches Modell wie glmer nAGQ = 15“ stimmt nicht ganz (glmer ist adaptiv). Ein Abgleich mit `glmer` auf denselben Daten fehlt weiter (Review 1, S6). **C**.
- **Prüfziffer des Teilnahmecodes:** Gewichte 1,3,5,7,9 mod 32 erkennen jede Einzelvertauschung, aber keine Vertauschung benachbarter Zeichen, die sich um 16 Positionen im Alphabet unterscheiden. Für den Zweck ausreichend; im Code einen Satz dazu. **A**.
- **Karte:** `st_augustin/02_simulation_raeumlich.py` ist eine 800-Zeilen-Kopie der ABM-Schleife; jeder Fix (K1–K4, K6) muss doppelt gemacht werden. Mittelfristig die Schleife in `abm.py` mit austauschbarer „Raum“-Komponente. **F/C**.
- **Bus als Förderer der Abreise** im Stromausfall: Ob Busse fahren, ist eine Annahme; benennen. **C**.
- **Uneinheitliche Kampagne:** `web/vergleich.py:50` nutzt +3 Vorratstage, README/Report/09 +2. **B**.
- **Doku-Stand:** README enthält noch die Platzhalter `KIPP1`–`KIPP4` (Zeilen 296–299, 383–384) und `report/demo_ablauf.md:100–101`; Thread E arbeitet daran. Aktuell laut `ergebnisse/kipppunkte.csv` (15:55): 1,34 / 1,01 / 0,82 / 0,14. `CLAUDE.md` nennt noch 1,28 / 1,23 / 0,95 / 0,48 und „20–30 %“ Pooling (README: 10–20 %). **E**.
- **Überzogene Formulierung:** „PMT vollständig … in Fragebogen, Daten, Auswertung und ABM umgesetzt“ (`report/report.md:142`; README 377). Vorschlag: „PMT vollständig erhoben und geschätzt; im ABM als zwei Indizes und Reaktionswahl umgesetzt“. **E**.

---

## 4 Was aus Review 1 erledigt ist

| Punkt | Stand |
|---|---|
| K1 Sicherheitsabstand eingebaut | **offen** (Kommentar `abm.py:93` unverändert, keine Kapazitäts-Sensitivität) → W9 |
| K2 Pooling-Robustheit | **erledigt** (Sensitivität ergänzt, siehe Review 1, Abschnitt 5) |
| K3 Lizenz / ODbL | **teilweise**: ODbL-Attribution in Report und Karte; `LICENSE` fehlt weiter |
| K4 KI-Offenlegung | **offen** (README und Report erwähnen keine KI-Unterstützung) |
| S1 Verifikation vs. Validierung | **teilweise** („keine Validierung“ steht da, die Begriffe fehlen) → K5 |
| S2 ODD-Protokoll | **offen** |
| S3 Hysterese | **offen** |
| S4 Power-Ziel vs. Kipppunkt-Abstand | **offen** → W5, W6 |
| S5 Bevölkerungsschutz-Literatur | **offen** |
| S6 VB statt Laplace | **erledigt im Kern** (eigener ML-Schätzer mit Quadratur statt VB); `glmer`-Abgleich offen |
| S7 Ergebnisse nach Gruppen | **offen**, aber jetzt ehrlich als Grenze genannt |
| README-Platzhalter | **noch offen** (in Arbeit bei E) |

## 5 Umsetzungsstand Methodik-Review (survey/methodik_review.md)

Umgesetzt: 1–7, 9 (ohne Vorsorge-Checkliste), 11–13, 14 teilweise, 19. Bewusst nicht: 8. **Offen:** 10 (CFA/WLSMV, Invarianz, Person×Vignette-Effekt, Slot als Kovariate), 14 (tanken ohne Auto, → K6), 15 (Stichprobe/Quoten), 16–18 (Split-Ballot, Web Probing, Reihenfolge Survey/Spiel nur im Pretest-Plan). Neu dazugekommen: W2, W3.

---

## 6 Eigene Testrechnungen (nicht im Projekt gespeichert)

| Prüfung | Ergebnis |
|---|---|
| P(beachten) geschätzt vs. nach 12 Kontakten | alle: 0,69 → 0,999; Vertrauen < 2,5: 0,37 → 0,99 |
| ABM-Standardlauf, Stunde 24 | beachtet 97,6 %, verstanden 97,1 % |
| P(mind. einmal los bis 72 h), ohne Nachbarn/Warnung/Umwelt | Survey-Logik 68,2 %, ABM-Logik (sinkender Vorrat) 78,7 % |
| Reaktionsziehungen je Agent (5 Läufe) | 2,5; davon horten 4,8 %, verdrängen 4,8 %, abwarten 39 % |
| Umweltreiz im Standardlauf | an in 69 % der Stunden, ab Stunde 2 (Median) |
| P(tanken \| ohne Auto), 24 h | 10,7 %; ≈ 10 % der Tank-Nachfrage |
| Korrelationen in den simulierten Daten | Belohnung–Kosten 0,00; Beachten–Vertrauen 0,47; Bedrohung–Furcht 0,43 |

---

## 7 Empfohlene Reihenfolge

1. **K1, K2, K6** (klein im Code, große Wirkung auf PADM-Aussagen und Tank-Kipppunkt), danach 05/09/Web neu rechnen. Paket C, dann B und F.
2. **K3** (Vorrat) und **K4** (Reaktion einmal ziehen, abwarten mit Wirkung). Paket C.
3. **W1, W2** vor der ersten echten Erhebung. Pakete A, Methodik-Thread, C.
4. **K5, W4, W5** als „Statistik-Paket“: latente Effekte in 01, `02b_messmodell.R`, Intervalle für Kipppunkte. Paket C.
5. **W7** (Persistenz-Baseline, Temperierung). Paket G.
6. Formulierungen in README/Report anpassen (Kurzfassung oben, Klein-Liste). Paket E.
