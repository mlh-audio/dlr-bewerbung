# Prüfung der gesamten Statistik

Stand: 17.12.2026, 18:40 Uhr. Gelesen: `02_auswertung.py`, `hazard_modell.py`, `skalen.py`, `06_power_analyse.py`, `05_kipppunkte.py`, `08_lagebild_bayes.py`, `10_bayes_netz.py`, `survey/messmodell_cfa.R`, Fragebogen-Abschnitte zu Fallzahl und Power, Ergebnisdateien in `ergebnisse/`. Zwei eigene Prüfläufe ohne Dateiänderung (Skripte in `/private/tmp/claude-501/s/921468210746/scratchpad/r3/`). Am Code nichts geändert.

**Wichtig zum Zeitpunkt:** C setzt gerade Nachtrag 10 und die Kettenprüfung um (`abm.py` 18:37, `parameter.json` 18:38). Die **Methodik** unten gilt unabhängig davon. Alle **Zahlen** aus `ergebnisse/` (Kipppunkte 18:19, Bayes-Update 16:58, Bayes-Netz 17:01) stammen aus älteren Modellständen und müssen nach dem nächsten Gesamtlauf neu gelesen werden. Das prüfe ich gegen, sobald C fertig ist (Abschnitt 7).

Kriterien je Baustein: Ist das Verfahren richtig gewählt? Ist es korrekt umgesetzt? Wird es richtig berichtet (Unsicherheit, Annahmen, keine Überinterpretation)?

---

## 1 Gesamturteil

Die Verfahren sind fast überall richtig gewählt und sauber umgesetzt: eigener ML-Schätzer für das diskrete Hazardmodell mit exakter Intervalllänge und Gauß-Hermite-Integration, Zielwahl-MNL mit Verfügbarkeit und Cluster-Sandwich, CFA mit Omega und HTMT, simulationsbasierte Power wie in `simr`, Bootstrap und Parameterzüge für Kipppunkte, ein Bayes-Netz mit Test auf zurückgehaltenen Läufen. Für ein Portfolio ist das stark.

„Flawless“ ist es nicht. Ich habe **sechs Befunde mit Priorität 1** gefunden, die eine Statistikerin oder ein Ingenieur im Gespräch finden würde. Zwei davon verfälschen berichtete Zahlen direkt:

1. **Power wird von einem seltenen Merkmal gedrückt.** Die „Power“ für β_nachbarn bei N = 100 bis 200 ist in Wahrheit die Rate, mit der die Hesse-Matrix invertierbar ist, weil das 2-%-Merkmal `strom_geraet` in kleinen Stichproben fehlt.
2. **Kipppunkt und Intervall passen nicht zusammen.** Berichtet wird S1 = 1,51 (lineare Interpolation), das 95-%-Intervall [1,58; 1,74] gehört aber zur logistischen Schätzung 1,65 und enthält 1,51 nicht.

Dazu kommen ein „95-%-Intervall“ aus 12 Zügen, ein Bayes-Netz, das schlechter vorhersagt als eine einfache Tabelle, die Übertragung „Spiel = echtes Verhalten“ auf alle Agenten und eine Erstereignis-Rate, die im ABM für wiederholte Gänge benutzt wird.

---

## 2 Übersicht der Befunde

| # | Baustein | Befund | Prio | Paket |
|---|---|---|---|---|
| S1 | Power (06) | „Power“ bei kleinem N = Konvergenzrate (seltenes `strom_geraet`) | P1 | C |
| S2 | Kipppunkte (05) | Punktschätzer (Interpolation) und Intervall (logistisch) stammen aus verschiedenen Verfahren | P1 | C, E |
| S3 | Kipppunkte (05) | „95-%-Intervall“ der Parameterunsicherheit aus nur 12 Zügen × 3 Läufen | P1 | C |
| S4 | Hazard → ABM | Erstereignis-Hazard aus dem Survey wird im ABM für wiederholte Gänge benutzt; Spiel-Log mischt Risikodefinitionen | P1 | C, E |
| S5 | Hazard → ABM | `game_verschiebung` (+0,61) wird allen Agenten als „echtes Verhalten“ aufgeschlagen; das Spiel ist auch hypothetisch | P1 | C, E |
| S6 | Bayes-Netz (10) | Netz (Brier 0,082) schlechter als Tabelle direkt aus den Ursachen (0,045): Strukturannahmen kosten Genauigkeit, nicht berichtet | P1 | G |
| S7 | Messinvarianz (02) | „metrisch“ = Ladungen aus der Gesamtstichprobe fixiert; Δχ²-Test und Δdf ungültig, skalare Stufe fehlt | P2 | C |
| S8 | Faktorwerte → ABM | Geschrumpfte Faktorwerte als Agenteneigenschaften: Heterogenität zu klein; Produkt von Faktorwerten als latente Interaktion verzerrt | P2 | C |
| S9 | Recovery (02) | Eine einzige Replikation; 96/101 sagt wenig über Verzerrung und Abdeckung je Parameter | P2 | C |
| S10 | Reaktion als Kovariate | Selbstberichtete Reaktion als Prädiktor im Hazard: Mediator mit gemeinsamer Methodenvarianz | P2 | C, E |
| S11 | Zielwahl-MNL | Survey und Spiel ohne Quellen-Dummy gepoolt; Lage der Vignette (Warnung, Netz, Kälte) geht nicht ein; IIA | P2 | C |
| S12 | P(Kippen) | Anteile aus 15–30 Läufen ohne Intervall (05), „S2 3 %“ = 1 von 30 | P2 | C, E |
| S13 | Bayes-Update (08) | Beobachtet werden Tankstelle und Apotheke; Tankstellen sind seit Nachtrag 9 praktisch zu → Kanal tot; Ergebnisse von 16:58 veraltet; Brier bei Grundrate 2 % nichtssagend | P2 | G |
| S14 | Kipppunkt-Begriff | Logistischer Übergang über einen Kontrollparameter ist eine Schwelle, kein Nachweis eines Kipppunkts (Bistabilität, Hysterese) | P2 | E |
| S15 | Sensitivität | Annahmen nur einzeln variiert; keine globale Sensitivitätsanalyse | P2 | C |
| S16 | Power-Design | Annahme: alle Befragten spielen; laut Fragebogen ist das Spiel freiwillig | P2 | C, Methodik |
| S17 | Monte Carlo | 5–95-%-Bänder zeigen Streuung zwischen Läufen, nicht die Unsicherheit des Mittels; gleiche Seeds (CRN) zwischen Szenarien nicht erwähnt | P3 | E |
| S18 | CFA | ML auf Pearson statt WLSMV/ordinal; R-Skript richtig, läuft aber nicht im Gesamtlauf | P3 | C, Methodik |
| S19 | PADM-Wahrscheinlichkeit | Dichotomisierung „Skala > 3“ ist willkürlich | P3 | C |
| S20 | Doku | Fragebogen sagt, Power sei für 8 Typen gerechnet; 06 rechnet längst mit 32 Typen und Intervallen | P3 | Methodik, E |

---

## 3 Befunde mit Priorität 1

### S1 Power-Analyse: „Power“ ist bei kleinem N die Konvergenzrate

In `ergebnisse/power_analyse.csv` ist die Power für β_nachbarn bei N = 100 bis 200 fast genau gleich dem Anteil „konvergiert“ (z. B. N = 100, V = 3: Power 0,77, konvergiert 0,77; N = 200, V = 2: 0,95 und 0,95), obwohl die Präzision dort schon bei 0,93 bis 1,00 liegt.

Ursache, im Prüflauf bestätigt (20 Datensätze, N = 100, V = 3): In allen 8 Fällen ohne Konvergenz kam das Merkmal `strom_geraet` (Anteil 2 %) in der Stichprobe nicht vor. Dann ist die Spalte konstant 0, die Hesse-Matrix singulär, `hazard_modell.schaetzen` setzt **alle** Standardfehler auf NaN, und `ki_ohne_null` wird falsch. Die Schätzung von β_nachbarn selbst war in diesen Fällen normal (2,32 bis 2,98).

Folge: Die Power für kleine N ist unterschätzt, und zwar aus einem Grund, der mit β_nachbarn nichts zu tun hat. Die Empfehlung „N ≈ 1.000, 3 Vignetten“ stützt sich zum Glück auf die Präzision, nicht auf diese Power.

Fix: Konstante Spalten vor der Schätzung entfernen (oder bei singulärer Hesse-Matrix die Pseudo-Inverse nur für den betroffenen Block nutzen); Power nur über konvergierte Läufe berechnen und die Konvergenzrate getrennt berichten. **C.**

### S2 Kipppunkt: Punktschätzer und Intervall passen nicht zusammen

`ergebnisse/kipppunkte.csv` (18:19): S1 `kipppunkt_sozialer_faktor` 1,51 (lineare Interpolation der beobachteten P(gekippt) bei 50 %), `kipppunkt_logistisch` 1,65 mit Bootstrap-Intervall [1,58; 1,74] und Parameter-Intervall [1,46; 1,84]. In CLAUDE.md, README und Report steht 1,51, also ein Wert **außerhalb** seines eigenen Bootstrap-Intervalls. Bei S2 (1,43 vs. 1,50 [1,43; 1,59]) liegt er genau auf dem Rand.

Fix: Einen Schätzer festlegen (die logistische ML-Anpassung ist der bessere, weil sie alle Läufe nutzt) und überall diesen mit seinen Intervallen berichten; die Interpolation höchstens als Kontrolle in der Grafik. **C, E.**

Dazu: S6 hat den Kipppunkt 0,02 mit Bootstrap-Intervall [−0,03; 0,07]. Ein negativer sozialer Faktor ist sinnlos; die Funktion erlaubt K50 bis 0,5 unterhalb des Rasters. Ehrlich berichtet heißt das: „kippt schon ohne sozialen Einfluss, kein Kipppunkt im Bereich“. **C, E.**

### S3 Parameter-Intervall aus 12 Zügen

Teil E(ii) zieht `N_ZUEGE = 12` Koeffizientenvektoren, rechnet je Zug 11 Faktorwerte × 3 Läufe, passt die logistische Kurve an und nimmt das 2,5- und 97,5-%-Perzentil der 12 Kipppunkte. Bei 12 Werten sind das praktisch Minimum und Maximum; die Monte-Carlo-Unsicherheit aus nur 33 Läufen je Zug steckt mit drin. Das ist kein 95-%-Intervall, sondern eine Spannweite.

Fix: mindestens 200 Züge (dafür weniger Läufe je Zug oder Common Random Numbers je Zug), oder ehrlich „Spannweite über 12 Züge“ schreiben. Außerdem werden nur die Hazard-Koeffizienten gezogen; Reaktions-MNL, Zielwahl-MNL und PADM-Logits sind auch geschätzt und bleiben fest. Das gehört als Grenze in die Legende. **C, E.**

### S4 Erstereignis-Rate wird im ABM für wiederholte Gänge benutzt

02 bildet das Risiko-Set des Surveys „bis einschließlich zum ersten Ja“ je Vignette (Z. 440–444). Das ist die richtige Wahl für ein diskretes Hazardmodell des **ersten** Losgehens. Im ABM wird dieselbe Rate aber nach jeder Rückkehr wieder angewendet (nur durch Ruhezeit und Vorrat gebremst). Ob Menschen nach dem ersten Gang mit derselben Rate erneut losgehen, haben die Daten nicht gemessen. Gleichzeitig gehen im Spiel-Log (Simulation in 01: „bis die Person handelt“) nur Erstereignisse ein, in echten Spiel-Logs aber alle Stunden mit allen Aktionen.

Fix: im ABM klar trennen zwischen erstem Gang (geschätzt) und Folgegängen (Annahme, z. B. Bedarf + Ruhezeit), im Report als Annahme ausweisen; in 02 bei echten Spiel-Logs das Risiko-Set ebenfalls bis zur ersten Aktion kürzen oder ein Modell für wiederholte Ereignisse wählen (z. B. Andersen-Gill-artige Zählprozesse mit Ereignisnummer als Kovariate). **C, E.**

### S5 Spiel-Verschiebung als „Verhalten statt Absicht“

`game_verschiebung` = 0,61 (cloglog-Einheiten) wird mit `absicht_korrektur = True` jedem Agenten aufgeschlagen. Das heißt: Die Rate im Spiel gilt als das echte Verhalten. Identifiziert ist aber nur der Unterschied zwischen zwei Erhebungsformen (Vignette mit Zeitintervallen vs. Spiel mit Stunden, Selbstselektion ins Spiel, andere Darbietung). Beide sind hypothetisch. Die Absichts-Verhaltens-Lücke ist so nicht identifiziert.

Fix: Im ABM als Szenario-Schalter mit beiden Varianten rechnen (Survey-Niveau, Spiel-Niveau) und die Spanne berichten; im Report „Format-Effekt Spiel vs. Survey“ statt „Verhalten statt Absicht“ schreiben, solange keine Verhaltensdaten (z. B. Köpenick, Berlin 2026) zum Abgleich vorliegen. **C, E.**

### S6 Das Bayes-Netz sagt schlechter vorher als eine Tabelle

`ergebnisse/bayes_netz_kalibrierung.csv` (17:01): Vorwärts-Vorhersage des Kippens auf zurückgehaltenen Läufen, Brier 0,082 für das Netz gegen **0,045 für die Tabelle direkt aus den Ursachen** (Grundrate 0,238). Das Netz halbiert also fast die Genauigkeit gegenüber dem einfachen Zählen. Das ist ein Hinweis, dass die Unabhängigkeitsannahmen der von Hand gesetzten Struktur verletzt sind: Es fehlen direkte Kanten, die das ABM hat, etwa Mobilfunk → Nachfrage Anlaufstelle (Notruf), Wasser → Nachfrage Anlaufstelle (Trinkwasser), Notstrom → Nachfrage (geschlossene Läden lenken um), Vorsorge → Nachfrage. AUC 0,96 klingt gut, sagt aber nur, dass die Reihenfolge stimmt.

Fix: (1) im Report beide Werte nennen und den Unterschied erklären; (2) fehlende Kanten ergänzen und mit einem Strukturtest (z. B. bedingte Unabhängigkeit auf den Lern-Läufen, oder BIC-Vergleich gegen eine gelernte Struktur mit pgmpy) begründen; (3) nach Nachtrag 10 neu rechnen. Die Diagnose „Mobilfunkausfall ist kaum erkennbar“ (AUC 0,53) ist richtig und sollte bleiben. **G.**

---

## 4 Befunde mit Priorität 2

**S7 Messinvarianz.** 02 vergleicht „konfigural“ (je Gruppe frei) mit „metrisch“ (Ladungen aus der Gesamtstichprobe in beiden Gruppen fixiert). Das ist kein genestetes Modell mit Gleichheitsrestriktion: Fixiert werden in beiden Gruppen alle freien Ladungen, also doppelt so viele Freiheitsgrade wie bei echter metrischer Invarianz, und die fixierten Werte stammen aus denselben Daten. Der Δχ²-Test mit seinem p-Wert ist damit nicht gültig, und „CFI_mittel“ (Mittel zweier Einzelfits) ist kein Multigruppen-CFI. Die skalare Stufe fehlt, ist aber nötig, um Mittelwerte zwischen Alt und Jung zu vergleichen. Das R-Skript macht es richtig (lavaan, WLSMV, Wu & Estabrook 2016, `measEq.syntax`), läuft aber nicht im Gesamtlauf. Fix: im Report nur das R-Ergebnis berichten (oder semopy-Multigruppe mit Gleichheitsrestriktionen) und die Python-Näherung als „Plausibilitätscheck, kein Test“ kennzeichnen. **C.**

**S8 Faktorwerte als Agenteneigenschaften.** Regressions-Faktorwerte sind als **Prädiktoren** gut gewählt (Regressionskalibrierung; Skrondal & Laake 2001, Quelle prüfen). Im ABM werden dieselben Werte aber als **Personenmerkmale** der Agenten benutzt. Sie sind zur Mitte geschrumpft (Varianz = Reliabilität × latente Varianz). Die Verteilung von η über die Agenten ist dadurch zu schmal, und bei Schwellen- und Kippverhalten zählen gerade die Ränder. Zweitens ist `bedrohung_x_bewaeltigung` das Produkt zweier Faktorwerte; als Schätzer der latenten Interaktion ist das verzerrt. Fix: Für das ABM „plausible values“ ziehen (Faktorwert + Normalrauschen mit der Posterior-Varianz des Faktors), die Interaktion als latente Interaktion schätzen oder im Report als Näherung benennen. **C.**

**S9 Recovery mit einer Replikation.** „96/101 Parameter im 95-%-Intervall“ beruht auf **einem** simulierten Datensatz. Die Parameter sind korreliert, und bei 101 Parametern erwartet man im Mittel 96 Treffer, mit einer Spanne von etwa 91 bis 100 schon aus Zufall. Das sagt wenig darüber, ob einzelne Parameter verzerrt sind, gerade bei eingebauter Fehlspezifikation. Fix: Recovery über z. B. 100 Datensätze (wie in 06, das schon parallel läuft), je Parameter mittlere Verzerrung, Abdeckung und Monte-Carlo-Fehler berichten. **C.**

**S10 Reaktion als Kovariate.** Die selbstberichtete Gesamtreaktion (adaptiv, abwarten, horten …) geht als Prädiktor in das Hazardmodell ein, im selben Vignettenblock erhoben wie die Verhaltensabsicht. Das ist ein Mediator mit gemeinsamer Methodenvarianz; die geschätzten „direkten“ Effekte von Warnung, Nachbarn und Umwelt sind dann bedingt auf die Reaktion. Im ABM ist das konsistent umgesetzt (beide Pfade), aber der Effekt „reaktion_abwarten −0,81“ ist keine kausale Wirkung des Abwartens, sondern zum Teil dieselbe Antwort zweimal. Fix: Im Report als Mediationsannahme benennen; als Robustheitsprüfung das Modell ohne Reaktions-Dummies schätzen und den Unterschied in der ABM-Vorhersage zeigen. **C, E.**

**S11 Zielwahl-MNL.** Survey- und Spielwahlen werden ohne Quellen-Dummy gemeinsam geschätzt; im Hazardmodell gibt es diesen Dummy. Die Lage der Vignette (Warnung, Umweltreiz, im Compound-Block Netzausfall und Frost) geht nicht in die Zielwahl ein; im ABM ersetzen gesetzte Boni diese Wirkung, obwohl KN01, KA01 und KW01 dazu erhoben werden (siehe Kettenprüfung B14). Personen mit mehreren Wahlen: Cluster-SE richtig, aber keine Personen-Heterogenität (Mixed Logit). IIA ist für „Apotheke vs. Anlaufstelle“ (beide Notruf/Hilfe) fraglich. Fix: Quellen-Dummy, Lage-Variablen als Prädiktoren, IIA prüfen (Hausman-McFadden) oder Nested Logit mit Nest „Hilfe“. **C.**

**S12 P(Kippen) ohne Intervall.** 05 berichtet `p_kipp_bei_faktor_1` als Anteil aus 15 Läufen, ohne Intervall; CLAUDE.md nennt „S2 3 %“ (1 von 30) und „S1 0 %“. Mit 30 Läufen ist 0 von 30 mit einem wahren Wert bis etwa 12 % verträglich (Clopper-Pearson, oberes 95-%-Limit). 09 macht es richtig (Wilson-Intervall). Fix: in 05 ebenfalls Wilson- oder Clopper-Pearson-Intervalle, in Doku und Web „0 % (95 %: 0–12 %)“. **C, E.**

**S13 Bayes-Update (08).** Beobachtet werden die Schlangen an `tanken` und `apotheke_arzt` (Z. 137). Seit Nachtrag 9 haben Tankstellen 2 % Notstrom und sind nach 20 h ganz zu; im Prüflauf gab es je Lauf rund 14 Bedienungen an der Tankstelle. Der Kanal trägt kaum noch Information. Die Ergebnisdatei ist von 16:58, also vor Nachtrag 9 und 10. Der Brier-Score der 12-h-Vorhersage (0,0197 mit und ohne Lagemeldungen in den ersten Stunden) ist bei einer Grundrate von rund 2 % kein brauchbares Gütemaß; besser Brier Skill Score gegen die Grundrate oder Log-Score. Die Temperierung τ wird auf eigenen Läufen im „perfekten Modell“ abgestimmt; mit echten Lagemeldungen wäre die Abdeckung schlechter (steht korrekt bei den Grenzen). Fix: Beobachtung auf Leuchtturm und Supermarkt umstellen, neu rechnen, Skill Score berichten. **G.**

**S14 Was ein Kipppunkt ist.** Die Kurve P(gekippt | sozialer Faktor) ist ein Schwellenübergang einer stochastischen Simulation. Ein Kipppunkt im Sinne der Systemtheorie verlangt mehr: Bistabilität oder Hysterese (zurück über die Schwelle reicht nicht, um zurückzukehren) oder eine selbstverstärkende Rückkopplung, die den Übergang abrupt macht. Teil C (Frühwarnsignale) ist dazu ehrlich. Fix: im Report „Schwelle der Überlastung“ sagen oder die Rückkopplung zeigen (z. B. Lauf mit sinkendem Faktor ab einem gekippten Zustand). Das ist genau die Frage, die ein Ingenieur stellt. **E.**

**S15 Globale Sensitivität.** Kapazitäten, Lager, Notstromanteile, Raten für Akutfälle usw. sind gesetzt und werden nur einzeln variiert (03, 07). Wechselwirkungen bleiben unsichtbar. Fix: Latin Hypercube über die 10–15 wichtigsten Annahmen (z. B. 200 Punkte × 5 Läufe), Sobol- oder Morris-Indizes für P(Kippen) und Versorgungsverlust. Das ist in der DLR-Modellierung üblich und schließt die Lücke „Modellierung/Simulation“ sichtbar. **C.**

**S16 Power-Design: Wer spielt?** 06 simuliert für jede befragte Person auch ein Spiel-Log. Im Fragebogen ist das Spiel freiwillig (SG02), mit unbekannter Quote; Methodik nennt 30 % als Grenze. Die Power für `game_verschiebung` hängt fast nur an der Zahl der Spielenden. Fix: Spielquote als Designparameter (z. B. 20/30/50 %) in 06; dazu Selbstselektion (wer spielt, ist anders) als Robustheitsfall. **C, Methodik-Thread.**

---

## 5 Befunde mit Priorität 3

**S17 Monte-Carlo-Berichte.** 03 und 07 zeigen 5–95-%-Bänder über Läufe. Das ist die Streuung einzelner Läufe (gut für „wie unterschiedlich kann es kommen“), nicht die Unsicherheit des Mittelwerts. Für Szenarienvergleiche wie „Versorgungsverlust S1 7,8 h vs. S7 0,3 h“ gehört der Standardfehler des Mittels oder ein Intervall der Differenz dazu. Gleiche Seeds über Szenarien (Common Random Numbers) sind gut für Vergleiche, sollten aber erwähnt werden, weil die Läufe dann nicht unabhängig sind. **E.**

**S18 CFA-Schätzer.** 02 schätzt ML auf Pearson-Kovarianzen bei 5-stufigen Items; die Methodik dazu ist im Code richtig kommentiert, und das R-Skript mit WLSMV liegt bereit. Für echte Daten sollte das R-Ergebnis berichtet werden; im Gesamtlauf ist R nicht eingebunden. **C, Methodik-Thread.**

**S19 PADM-Wahrscheinlichkeiten.** Für das ABM wird „beachtet/versteht“ als P(Skalenwert > 3) per Logit geschätzt. Die Schwelle 3 ist willkürlich (Skalenmitte), und Mittelwerte von 3,33 zählen schon als „ja“. Eine ordinale Regression oder die latente Variable direkt wäre konsistenter. Klein, aber nennbar. **C.**

**S20 Veraltete Doku.** `survey/fragebogen.md` Z. 57 und 320 sagen, die Power sei für 8 Typen und das Stundenformat gerechnet und müsse neu gerechnet werden. 06 nutzt bereits 32 Typen und 5 Intervalle. **Methodik-Thread, E.**

---

## 6 Was richtig gut ist (für das Gespräch)

- **Hazardmodell:** cloglog mit exakter Summe Σ h^β innerhalb unterschiedlich langer Intervalle statt nur Offset; Random Intercept per Gauß-Hermite (15 Punkte reichen bei σ ≈ 0,88); analytischer Gradient; Kovarianzmatrix wird bis in die Kipppunkte weitergereicht. Das ist über Lehrbuchniveau.
- **Zielwahl:** eigenes MNL mit Verfügbarkeit (tanken nur mit Auto) und Cluster-Sandwich mit Kleinstichprobenkorrektur.
- **Messmodell:** CFA, Omega statt nur Alpha, HTMT, Faktorwerte gegen Abschwächung, Referenzstichprobe gegen „Mitschleppen“ angehängter Personen; das R-Skript mit WLSMV und Wu-Estabrook-Invarianz ist methodisch auf dem Stand.
- **Power:** simulationsbasiert mit demselben Schätzer, zwei Annahmewelten, Präzisionskriterium statt nur Signifikanz.
- **Ehrlichkeit:** Recovery als Verifikation benannt, Frühwarnsignale mit Nullmodell, Grenzen von 08 und 10 offen beschrieben, 09 mit Wilson-Intervallen.

---

## 7 Kettenbrüche nach Nachtrag 10: vorläufige Kontrolle

Code-Stand `abm.py` 18:37 Uhr. C arbeitet noch; das ist eine Sichtprüfung des Codes, die Zahlen prüfe ich nach dem Gesamtlauf.

| Bruch | Status im Code | Fundstelle |
|---|---|---|
| B1 Apotheke liefert Essen/Wasser | behoben: Essen nur im Supermarkt (Notverpflegung am Leuchtturm), Wasser Supermarkt und Leuchtturm | Z. ~1450 |
| B2 Bezahlung nach Lager | behoben: Zahlung wird vor der Ware geprüft, wer nicht zahlt, nimmt nichts | Z. ~1355 |
| B3 Arzt kostet Bargeld | behoben: Rezept, Akutfall und Dauermedikation ohne Zahlung | Z. ~1361 |
| B4 Notruf ohne Rettungsdienst | behoben: schwere Fälle (30 %) brauchen Rettungsdienst mit Kapazität; mit Netz Notruf von zu Hause | Z. ~1150 |
| B5 Wärmestube als Durchgang | behoben: Aufenthalt 4–8 h mit Plätzen als zweite Kapazität | Z. ~1460 |
| B6 Autoradio und Laden im Auto | behoben: Radio nur nach Fahrt in der Vorstunde, Laden nur bei Fahrten | Z. ~944, ~1020 |
| B7 Nachtfaktor bei Akutfällen | behoben: akute Fälle ohne Nachtdämpfung | Z. ~1191 |

Zwei Punkte schaue ich mir nach dem Lauf genauer an: Ein **leichter** Akutfall, der am Leuchtturm landet (z. B. ohne Netz), wird dort nach dem Code nicht mehr gelöst und braucht danach noch Arzt oder Apotheke; das ist plausibel, kann aber zu wiederholten Gängen führen. Und der Rettungsdienst-Puffer ist bei 5 Einsätzen gedeckelt; das sollte in `szenario.json` begründet sein.

Nach dem Gesamtlauf neu zu lesen: `kipppunkte.csv`, `power_analyse.csv`, `lagebild_kalibrierung.csv`, `bayes_netz_kalibrierung.csv`, `parameter_recovery.csv`.

---

## 8 Empfohlene Reihenfolge

1. S2 und S12 (Berichtsfehler, schnell behoben), S1 (konstante Spalten), S20.
2. S3 (mehr Züge), S6 (Netz gegen Tabelle berichten, Kanten ergänzen), S13 (Beobachtung umstellen).
3. S4 und S5 (Annahmen im ABM sichtbar machen, Schalter für Spiel-Niveau).
4. S7–S11 als Methodik-Feinschliff, S15 als sichtbare Stärke für die Stelle.

## 9 Kurze Antwort an Marvin

Die Statistik ist gut gewählt und größtenteils sauber umgesetzt, aber noch nicht fehlerfrei. Zwei berichtete Zahlen sind falsch: Die Power bei kleinen Stichproben wird durch ein seltenes Merkmal gedrückt, und der Kipppunkt 1,51 liegt außerhalb seines eigenen Intervalls, weil Schätzer und Intervall aus zwei verschiedenen Verfahren stammen. Dazu kommen ein „95-%-Intervall“ aus nur 12 Zügen, ein Bayes-Netz, das schlechter vorhersagt als eine einfache Tabelle, und zwei Übertragungen ins ABM, die als Annahmen benannt werden müssen. Die sieben Kettenbrüche sind im Code nach erster Sicht behoben; die Zahlen prüfe ich nach Cs Gesamtlauf gegen.
