# Statistik nach Best Practice: Was wir schon gut machen und was sich noch lohnt

Stand: 17.12.2026, ca. 23:30 Uhr. **Nur Recherche und Bewertung, am Code und an den Daten wurde nichts geändert** (C rechnet den Endlauf).

Gelesen: `01_survey_simulieren.py`, `02_auswertung.py`, `skalen.py`, `hazard_modell.py`, `05_kipppunkte.py` (A–F), `06_power_analyse.py`, `07_abhaengigkeiten.py`, `08_lagebild_bayes.py`, `09_warnung_padm.py`, `10_bayes_netz.py`, `validierung/` mit `report/validierung.md`, `bevoelkerung/` (IPU, TRS, SRMSE), `report/statistik_pruefung.md`, `report/gegencheck_nachtrag10.md`, `report/bayes_netz_leitfaden.md`, `report/abm_validierung_leitfaden.md`, `report/kipppunkte_methodik.md`, `report/odd_check.md`.

Dieses Dokument wiederholt nicht, was in den Leitfäden schon steht, sondern verweist darauf. Neu sind die Querschnittsthemen (Unsicherheit der ABM-Ausgaben, Effektstärken statt p-Werte, Emulator und History Matching, Reporting) und eine **Bewertung jeder Verbesserung** nach

- **Nutzen** für dieses Projekt (hoch / mittel / gering),
- **Aufwand** (gering ≈ unter 2 h, mittel ≈ 2–6 h, groß ≈ mehr als 6 h, jeweils Bau ohne Rechenzeit),
- **Gutachter**: Was würde ein Gutachter aus der Simulations-, Resilienz- oder Survey-Methodik erwarten? (erwartet / gern gesehen / Kür).

**Alle Modellwerte im Projekt sind simuliert.** Das ändert die Bewertung an einigen Stellen: Was mit echten Daten Pflicht wäre (z. B. Multiple-Testing-Korrektur für Survey-Koeffizienten), ist hier vor allem eine Frage, ob der Code für echte Daten schon richtig vorbereitet ist.

**Quellen:** Nur Quellen mit DOI. ✓ = DOI, Autor, Jahr, Titel und Fundstelle am 17.12.2026 über Crossref geprüft. ✓ (früher) = in einer anderen Projektdatei schon als geprüft markiert. Unsicheres ist ausdrücklich markiert. Inhaltliche Aussagen beruhen auf meinem Wissen über diese Arbeiten und den Kurzfassungen; Volltexte wurden nicht gelesen. Vor dem Zitieren im Paper bitte die zitierte Stelle selbst ansehen.

**Campus-File:** Keine der vorgeschlagenen Verbesserungen braucht es, Mikrodaten oder daraus gezogene Agentendateien zu veröffentlichen. Emulatoren, History Matching und ABC arbeiten nur mit aggregierten ABM-Ausgaben. Die Replikate in `bevoelkerung/agenten/` bleiben gitignored.

---

## 0 Kurzfassung

Die Statistik des Projekts ist für ein Demo-Projekt **ungewöhnlich weit**: Präregistrierte Muster-Validierung (POM) mit Ampel und Monte-Carlo-Fehler, Morris und Sobol, Puls-Test auf Hysterese, gemeinsame Zufallszahlen im 2⁴-Design, Wilson-Intervalle, Bootstrap- und Parameterunsicherheit am Kipppunkt, synthetische Likelihood mit begründeter Temperierung, Bayes-Netz mit Kreuzvalidierung, Baseline und Holm-Korrektur, IPU-Bevölkerung mit zurückgehaltenen Zensustabellen. Damit liegt das Projekt über dem Feld: In einer Übersicht über 53 Evakuierungs-ABM nannten rund drei Viertel weder eine Validierung noch eine Sensitivitätsanalyse (Mls et al. 2022, siehe `abm_validierung_leitfaden.md`).

Die Lücken liegen weniger bei den einzelnen Verfahren als an drei Stellen dazwischen:

1. **Wie Szenarioergebnisse berichtet werden.** Die Tabellen zeigen Mittelwerte und 5–95-%-Bänder über Läufe, aber selten das Intervall des *Unterschieds* zwischen Szenarien und keine vorab festgelegte Schwelle, ab der ein Unterschied praktisch zählt.
2. **Gesetzte Annahmen gehen nicht in die Kernzahlen ein.** Die Sensitivitätsanalyse zeigt, *welche* Annahmen wichtig sind, aber die Kernzahlen („≥ 12 h unversorgt ≈ 30 %“) gelten weiter für einen einzigen Satz Annahmen. Best Practice ist, die Zahl über alle Annahmen zu berichten, die mit den realen Mustern verträglich sind (History Matching oder ABC).
3. **Die Kette Survey → Schätzung ist an zwei Stellen noch Einzelfall statt Simulationsstudie**: Recovery mit einer Replikation (S9), Messmodell mit Pearson-ML und geschrumpften Faktorwerten (S7, S8, S18).

### Top 5

| # | Verbesserung | Nutzen | Aufwand | Gutachter |
|---|---|---|---|---|
| 1 | Szenariovergleiche als **gepaarte Differenzen mit 95-%-Intervall** (gemeinsame Zufallszahlen nutzen), **vorab festgelegte Mindestrelevanz**, keine Signifikanztests auf Simulationsläufe | hoch | gering | erwartet |
| 2 | **Parameter Recovery als Simulationsstudie** nach ADEMP: ≥ 100 Datensätze, je Parameter Bias, Abdeckung und Monte-Carlo-Fehler (S9) | hoch | gering–mittel | erwartet |
| 3 | **Epistemische Unsicherheit in die Kernzahlen**: History Matching (oder ABC-Rejection) gegen die präregistrierten Muster, Kernzahlen als Spanne über die „nicht ausgeschlossenen“ Annahmen | hoch | mittel–groß | gern gesehen, bei DLR-Resilienzmethodik eher erwartet |
| 4 | **Messmodell auf Stand bringen**: ordinale CFA (WLSMV) im Gesamtlauf, echte Multigruppen-Invarianz bis skalar, ω mit Intervall, Strukturteil per SAM oder Plausible Values statt geschrumpfter Faktorwerte (S7, S8, S18) | mittel–hoch | mittel | erwartet (Survey-Gutachter) |
| 5 | **Reporting-Paket**: ODD (in Arbeit), TRACE-Dokument, STRESS-Checkliste für die Simulationsexperimente, ADEMP für Recovery und Power | hoch | mittel | erwartet |

Knapp dahinter: Sobol für das stochastische Modell sauber trennen (Zufall vs. Annahmen) und auf Kältewelle wiederholen; Effektstärken im Hazard- und Wahlmodell (Hazard Ratios, durchschnittliche marginale Effekte); simulationsbasierte Kalibrierungsprüfung für das Bayes-Update in 08.

---

## 1 Welche Methoden das Projekt einsetzt

| Baustein | Skript | Methode | Stand nach Gegencheck (21:00) |
|---|---|---|---|
| Datenerzeugung | 01 | Faktormodell (kongenerisch, Messfehler, Akquieszenz, Methodenfaktor), bewusste Fehlspezifikation | gut |
| Messmodell | 02, skalen.py | CFA (semopy, ML), α, ω, HTMT, Invarianz nach Alter (Näherung), Regressions-Faktorwerte | S7, S8, S18 offen |
| Handlungszeitpunkt | 02, hazard_modell.py | diskretes Hazardmodell, cloglog, Random Intercept (Gauß-Hermite), Survey + Spiel gepoolt | gut; S4/S5 behoben, S10 offen |
| Ziel- und Reaktionswahl | 02 | MNL mit Verfügbarkeit, eigener ML-Schätzer, Cluster-SE | S11 offen |
| Recovery | 02 | Schätzwert vs. wahr, 1 Datensatz | S9 offen |
| Power | 06 | simulationsbasiert, 100 Wiederholungen je Design, zwei Annahmenwelten | gut; S16 offen |
| Kipppunkt / Schwelle | 05 B, E | Bifurkationsdiagramm, logistische Kurve (ML), Bootstrap, 100 Parameterzüge, Wilson | gut |
| Frühwarnsignale | 05 C | Varianz, AC1, Kendalls τ | ehrlich als schwach berichtet |
| Compound | 05 F | 2⁴ vollfaktoriell, gemeinsame Zufallszahlen, Kontraste, gepaarter Bootstrap | gut |
| Dosis-Wirkung | 07 E | BBK-Anteil 0–100 %, Schwelle 5 % | Intervalle fehlen |
| Resilienzkurve | 07 C | Tiefe, Dauer, Fläche, zwei Leistungsmaße | Bänder = Streuung, nicht Unsicherheit |
| Szenarien | 09 | Mittel aus 30 Läufen, Wilson für P(Kippen) | Intervalle der übrigen Kennzahlen fehlen |
| Lagebild | 08 | Gitter-Bayes, synthetische Likelihood, Temperierung τ (AR(1)-Begründung + Abdeckung), BSS | gut |
| Bayes-Netz | 10 | DAG, CPTs, Kreuzvalidierung, Baseline-Tabelle, Holm, d-Separation | gut; Abstand zur Tabelle berichtet |
| Validierung | validierung/ | POM präregistriert (SHA-256), Ampel + MCSE, Morris (r = 20), Sobol (N = 256, 5 Faktoren, Jansen, Bootstrap), Puls-Test | sehr gut |
| Bevölkerung | bevoelkerung/ | IPU, TRS, 20 Replikate, SRMSE auf gefitteten und zurückgehaltenen Tabellen | sehr gut |

---

## 2 Was schon Best Practice ist (für das Gespräch)

- **Präregistrierung der Validierung** mit Prüfsumme, Toleranzen vorab, Kalibrierziel getrennt von Validierungszielen. Das ist strenger als fast alles, was in ABM-Papern üblich ist, und entspricht der Logik von POM (Grimm et al. 2005 ✓) und Äquivalenztests (Robinson & Froese 2004 ✓: Die Beweislast liegt beim Modell, nicht bei der Ablehnung).
- **Recovery als Verifikation, nicht Validierung** benannt. Die Unterscheidung macht ein Gutachter als Erstes.
- **Gemeinsame Zufallszahlen (CRN)** im 2⁴-Design und gepaarter Bootstrap: genau das, was die Simulations-Versuchsplanung empfiehlt (Kleijnen 2005 ✓).
- **Zwei Stufen der Sensitivitätsanalyse** (Morris-Screening, dann Sobol), mit Konvergenzprüfung und Zufallsanteil am Grundpunkt. Das entspricht dem Rat von Saltelli et al. (2019 ✓), nicht „einen Faktor nach dem anderen“ zu variieren, und der ABM-Übersicht von ten Broeke et al. (2016 ✓).
- **Hysterese-Test** statt Kipppunkt-Behauptung. Der Befund „Überlastschwelle, kein Kipppunkt“ ist ehrlich und methodisch sauber.
- **Wilson-Intervalle** für Anteile aus wenigen Läufen (Brown, Cai & DasGupta 2001 ✓ empfehlen Wilson statt Wald).
- **Synthetische Likelihood** (Wood 2010 ✓ früher; Price et al. 2018 ✓ früher) und **Temperierung** mit zwei unabhängigen Begründungen (AR(1)-Formel und empirische Abdeckung). Das ist der Kern der „generalisierten Bayes“-Literatur (Bissiri et al. 2016 ✓ früher).
- **Proper Scoring** mit Brier Skill Score gegen die Grundrate (Gneiting & Raftery 2007 ✓) und Vergleich mit einer einfachen Baseline im Bayes-Netz. Dass das Netz schlechter abschneiden darf als die Tabelle und das berichtet wird, ist ein Pluspunkt, kein Makel.
- **Holm-Korrektur** bei der Kantensuche im Bayes-Netz.
- **Bevölkerung mit zurückgehaltenen Zensustabellen** validiert und mehreren Replikaten als Unsicherheitsquelle. Das ist mehr, als die meisten Arbeiten zur Populationssynthese berichten (vgl. Chapuis et al. 2022 ✓, Lovelace et al. 2015 ✓).
- **Power simulationsbasiert**, mit konservativer Annahmenwelt (Arend & Schäfer 2019 ✓; Green & MacLeod 2016 ✓).

---

## 3 Bewertung je Methode

### 3.1 Monte-Carlo-Läufe: Wie viele, und welche Unsicherheit wird gezeigt?

**Best Practice.** Ein stochastisches ABM hat drei Unsicherheitsquellen, die getrennt berichtet werden sollten: Zufall zwischen Läufen (aleatorisch), Unsicherheit der Parameter (epistemisch) und Struktur (Baker et al. 2022 ✓; Lee et al. 2015 ✓). Für den Zufall gilt:
- Die Zahl der Läufe wird **an der Genauigkeit der berichteten Größe** festgemacht, nicht fest gewählt: so viele Läufe, bis der Monte-Carlo-Standardfehler (MCSE) oder die relative Breite des Intervalls unter einer Vorgabe liegt (Hoad, Robinson & Davies 2010 ✓; Lorscheid et al. 2012 ✓ früher; Vandin et al. 2022 ✓ mit sequenziellem Abbruch).
- **Streuung zwischen Läufen** (5–95-%-Band: „wie verschieden kann es kommen“) und **Unsicherheit des Mittels** (MCSE, Konfidenzintervall: „wie genau kennen wir das Modellmittel“) sind zwei verschiedene Aussagen und gehören beide, klar beschriftet, in die Grafik oder Tabelle.

**Bei uns.** 05 A–F, 07, 09 und validierung/ nutzen feste Zahlen (10–30 Läufe, Morris 20, Validierung 20). AENDERUNGEN_C Abschnitt 8 gibt einen MCSE < 0,3 Prozentpunkte für die Kernzahlen an; validierung/ berichtet den MCSE in der Ampel. 07 und 09 zeigen nur Mittel bzw. 5–95-%-Bänder (S17 teilweise).

**Empfehlung.** (a) In jede Ergebnistabelle eine Spalte MCSE oder 95-%-KI des Mittels; in Grafiken das Band als „Streuung zwischen Läufen“ beschriften. (b) Im Report einen Satz zur Wahl der Läufe: „n = 30, weil der MCSE der Kernzahlen dann unter 0,3 pp liegt“ (Zahl aus dem Endlauf). Ein sequenzielles Abbruchkriterium im Code ist Kür.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| hoch | gering | erwartet |

### 3.2 Szenariovergleiche: Effektstärken statt p-Werte, und Multiple Testing

**Best Practice.** Bei Simulationsläufen sind Signifikanztests sinnlos: Mit genug Läufen wird jeder noch so kleine Unterschied „signifikant“, und die Zahl der Läufe wählt man selbst (White et al. 2014 ✓, *Oikos*: „Ecologists should not use statistical significance tests to interpret simulation model results“). Stattdessen: **Effektstärke mit Intervall** (Cumming 2014 ✓) und eine **vorab festgelegte Mindestrelevanz** (z. B. „ein Hebel zählt, wenn er den Anteil ≥ 12 h unversorgt um mindestens 2 Prozentpunkte senkt“). Mit gemeinsamen Zufallszahlen ist das Intervall der **gepaarten Differenz** viel enger als der Vergleich zweier unabhängiger Intervalle (Kleijnen 2005 ✓). Ob ein Hebel „nichts bringt“, zeigt man mit einem Äquivalenzintervall (Unterschied liegt ganz innerhalb ± Mindestrelevanz; Robinson & Froese 2004 ✓), nicht mit „nicht signifikant“.

Multiple-Testing-Korrektur (Holm; Benjamini & Hochberg 1995 ✓ für die False Discovery Rate) gehört dorthin, wo wirklich getestet wird: Kantensuche im Bayes-Netz (schon da) und später die Koeffizienten echter Survey-Daten, wenn viele Hypothesen gleichzeitig geprüft werden. Für die 17 Szenarien × 4–6 Maße ist sie unnötig, wenn man keine Tests macht, sondern Intervalle und Relevanzschwellen zeigt. Wer trotzdem viele Intervalle gleichzeitig deutet, kann simultane Intervalle (z. B. Bonferroni-breit) als Robustheitsangabe zeigen.

**Bei uns.** 05 F macht das für den Compound-Überschuss schon richtig (gepaarter Bootstrap). 09 (`padm_szenarien.csv`) und 07 E (Dosis-Wirkung) zeigen für die meisten Kennzahlen nur Mittel. Im Text stehen Formulierungen wie „B4 wirkt kaum“ ohne Intervall. Eine Mindestrelevanz ist nirgends festgelegt.

**Empfehlung.** (a) Für alle Szenarien und Hebel eine Tabelle „Differenz zu R0 (bzw. C3) mit 95-%-Intervall aus gepaartem Bootstrap über Läufe“, Code aus 05 F wiederverwenden. (b) Vor dem Endlauf (oder als offen benannte Nachfestlegung) je Kernmaß eine Mindestrelevanz festlegen und „wirkt / wirkt nicht (äquivalent) / unklar“ danach einteilen. (c) Im Paper kein „signifikant“ für Simulationsvergleiche.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| hoch | gering | erwartet |

### 3.3 Compound-Effekt und Interaktionen (05 F)

**Best Practice.** Ob Stressoren „sich verstärken“, hängt von der **Skala** ab: Auf einer additiven Skala kann Überlappung negativ, auf einer multiplikativen Skala gleichzeitig positiv sein. Die Epidemiologie empfiehlt, Interaktion auf **beiden** Skalen zu berichten und die additive für Fragen der öffentlichen Wirkung zu bevorzugen (VanderWeele & Knol 2014 ✓). Für Anteile nahe 0 oder 1 erzeugen Boden- und Deckeneffekte negative additive Interaktion ohne jede inhaltliche Überlappung. Die Compound-Literatur unterscheidet zudem Typen (vorbelastet, mehrere Treiber, zeitlich folgend; Zscheischler et al. 2018 ✓ früher, 2020 ✓ früher).

**Bei uns.** Additiver Überschuss mit gepaartem Bootstrap und volle Zweifach-Kontraste: methodisch gut. Der Schnelltest zeigt „Überschuss eher negativ (Überlappung)“.

**Empfehlung.** Zusätzlich den Überschuss auf Verhältnis-Skala (C3/R0 gegen Produkt der Einzelverhältnisse) oder auf der Logit-Skala für Anteile zeigen und in einem Satz sagen, ob „Überlappung“ ein Deckeneffekt ist. Dreifach- und Vierfach-Wechselwirkungen aus dem 2⁴-Design wenigstens in der CSV ausgeben (sie sind frei verfügbar, weil das Design vollfaktoriell ist).

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| mittel | gering | gern gesehen |

### 3.4 Globale Sensitivitätsanalyse für ein stochastisches Modell

**Best Practice.** Morris zum Sichten, dann varianzbasierte Sobol-Indizes (Morris 1991 ✓; Campolongo et al. 2007 ✓; Saltelli et al. 2010 ✓; Jansen 1999 ✓). Bei einem **stochastischen** Simulator ist der Output selbst zufällig. Dann gibt es zwei saubere Wege: (a) Sobol auf das **Mittel über Replikate** je Punkt, mit dem Zufall als eigenem, berichtetem Varianzanteil, oder (b) ein Emulator, der Mittel und Streuung getrennt modelliert (gemeinsame Metamodelle: Marrel et al. 2012 ✓; verallgemeinerte Lambda-Surrogate: Zhu & Sudret 2021 ✓; heteroskedastischer Gauß-Prozess: Binois, Gramacy & Ludkovski 2018 ✓). Bei vielen Faktoren und teuren Läufen ist der Emulator der Standardweg (Oakley & O'Hagan 2004 ✓). Faktorbereiche sollten begründet und dokumentiert sein; die Ergebnisse gelten nur für diese Bereiche (Saltelli et al. 2019 ✓).

**Bei uns.** Morris über 17 Faktoren, Sobol nur über die 5 wichtigsten (N = 256), Zufallsanteil am Grundpunkt berichtet. Beim Schutzgrad ist der Zufall größer als die Gesamtvarianz, die Indizes sind „nicht deutbar“ (ehrlich berichtet). Gerechnet nur im Grundszenario; Wärmeplätze und Aufstockung wirken erst bei Kälte.

**Empfehlung.** (a) Morris auf B1 bzw. C3 wiederholen (steht schon als Vorschlag in `validierung.md` 2.6). (b) Für Maße mit großem Zufallsanteil je Sobol-Punkt über 3–5 Replikate mitteln oder den Zufall als Varianzanteil ausweisen (Weg a). (c) Kür: Emulator (siehe 3.5), dann Sobol über alle 17 Faktoren auf dem Emulator, mit Emulatorgüte auf zurückgehaltenen Läufen.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| mittel–hoch | gering (a, b) / groß (c) | erwartet (GSA überhaupt, schon erfüllt); Kältewelle gern gesehen |

### 3.5 Kalibrierung und epistemische Unsicherheit: History Matching, Emulator, ABC

**Best Practice.** Gesetzte Annahmen sollen nicht als feste Zahl in die Kernergebnisse gehen, sondern als Verteilung oder Bereich, und Kalibrierung soll ein formales Verfahren sein statt Handjustierung (Hartig et al. 2011 ✓ früher; Kennedy & O'Hagan 2001 ✓ mit Modelldiskrepanz). Für stochastische ABM gibt es zwei etablierte Wege:

- **History Matching mit Emulator** (Vernon, Goldstein & Bower 2010 ✓; Tutorial mit Fallstudie: Andrianakis et al. 2015 ✓; R-Paket hmer: Iskauskas et al. 2024 ✓; für ABM: McCulloch et al. 2022 ✓; Quantil-Emulator für ABM: Fadikar et al. 2018 ✓). Man schließt in Wellen alle Annahmen aus, für die das Modell ein Muster *unplausibel* verfehlt. Die „Implausibilität“ rechnet Beobachtungsfehler, Modelldiskrepanz, Emulatorunsicherheit und Zufall des Modells ausdrücklich ein. Übrig bleibt der Bereich „noch nicht ausgeschlossen“. Das passt sehr gut zu unseren **Mustern mit Toleranzen**, weil die Toleranzen schon eine Form der Diskrepanz sind. Ein aktueller Tutorial-Vorabdruck (Kimpton, Challenor & Salter, arXiv 2409.16776, **kein DOI, nicht begutachtet**) beschreibt genau diesen Ablauf für ABM: Latin Hypercube mit Replikaten, heteroskedastischer GP, sequenzielles Design, Wellen.
- **ABC-Rejection** (Beaumont, Zhang & Balding 2002 ✓; Praxisleitfaden Csilléry et al. 2010 ✓; für Individuenmodelle van der Vaart et al. 2015 ✓; Übersicht für stochastische Modelle McKinley et al. 2018 ✓): Annahmen aus Prioren ziehen, simulieren, die Punkte behalten, deren Ausgaben nah an den Mustern liegen. Einfacher zu erklären, braucht aber mehr Läufe.

**Bei uns.** Kalibriert wird **ein** Regler (`anlaufstelle_verschiebung = −6`) an **einem** Muster (Berlin 2025), sauber getrennt von den Validierungsmustern. Die übrigen 16 Annahmen sind Punktwerte. Die Kernzahlen gelten für genau diesen Punkt. Die Sensitivitätsanalyse zeigt, dass gerade die wichtigsten Treiber (Ladenkapazität, sozialer Faktor, Diesel) gesetzt sind.

**Empfehlung (in zwei Stufen).**
1. **Klein, ohne Emulator:** Die schon gerechneten Morris- und Sobol-Läufe (gut 2.000 Punkte im Annahmenraum) nachträglich gegen die Muster M2–M10 halten. Jeder Punkt, der kein Muster „rot“ verfehlt, ist „nicht ausgeschlossen“. Die Kernzahlen über diese Menge als Spanne berichten („≥ 12 h unversorgt: 30 %, über alle mit den Mustern verträglichen Annahmen 18–41 %“, Zahlen erfunden). Das ist eine grobe Rejection-ABC mit Ampel-Distanz. Achtung: Die Morris- und Sobol-Läufe wurden für S1/R0 gerechnet, die Muster brauchen eigene Varianten (Köpenick, Texas, Spanien). Für einen fairen Abgleich müssen die Punkte in den Muster-Varianten neu gerechnet werden. Das ist Rechenzeit, kein neuer Code. Die Präregistrierung bleibt unberührt, wenn dies als zusätzliche, nachträglich festgelegte Analyse in Teil 3 von `validierung.md` steht.
2. **Groß:** History Matching mit heteroskedastischem GP (Python: eigene Umsetzung oder R hmer/hetGP), 2–3 Wellen. Lohnt sich, wenn das Projekt nach der Bewerbung weiterläuft.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| hoch | mittel (1) / groß (2) | gern gesehen; in einer Resilienz- und Risikomethodik-Abteilung wahrscheinlich die Frage „Wie unsicher ist die 30 %?“ |

### 3.6 Muster-Validierung (POM)

**Best Practice.** Mehrere schwache, unabhängige Muster gleichzeitig (Grimm et al. 2005 ✓), Toleranzen vorab, Kalibrierziele nicht doppelt zählen. Statistisch ist die Ampel ein **Äquivalenztest**: Das Modell besteht, wenn es *innerhalb* der Toleranz liegt (Robinson & Froese 2004 ✓). Die Unsicherheit des Zielwerts (Stichprobengröße der Umfrage) gehört mit in die Toleranz.

**Bei uns.** Sehr gut umgesetzt, inklusive MCSE und „knapp“. Offen ist nur, dass die Toleranzbereiche den **Stichprobenfehler der realen Quelle** nicht ausdrücklich enthalten (z. B. Texas n ≈ 1.500, Spanien CIS).

**Empfehlung.** Im Report einen Satz und, wo die Quelle n nennt, das 95-%-Intervall des realen Werts neben die Ampel stellen. Die Präregistrierung nicht ändern; nur als Zusatzinformation.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| mittel | gering | gern gesehen |

### 3.7 Schwelle, Kipppunkt und Frühwarnsignale (05 B, C, E)

**Best Practice.** Siehe `report/kipppunkte_methodik.md`. Ergänzend: Ein steigender Kendall-τ von Varianz oder AC1 ist nur aussagekräftig gegen eine **Nullverteilung aus Surrogaten** (Dakos et al. 2012 ✓); ohne sie liefern Frühwarnsignale viele Fehlalarme (Boettiger & Hastings 2012 ✓, J. R. Soc. Interface). Für die logistische Schwelle ist der Bootstrap über Läufe richtig; Perzentil-Intervalle reichen, BCa ist eine Verfeinerung (Efron 1987, DOI 10.1080/01621459.1987.10478410 **nicht geprüft**, Crossref nicht erreichbar).

**Bei uns.** Der Puls-Test hat „kein Kipppunkt“ gezeigt, die Frühwarnsignale sind ehrlich als schwach berichtet. Seit der Kalibrierung kippt die Anlaufstelle bei der Bezugskapazität nicht mehr.

**Empfehlung.** Teil C nur noch als methodische Demonstration führen und dort einen Satz zur fehlenden Surrogat-Nullverteilung ergänzen (oder die Nicht-Kipp-Läufe ausdrücklich als Nullmodell benennen, was 05 schon tut). Keine weitere Arbeit nötig.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| gering | gering | gern gesehen |

### 3.8 Messmodell: CFA, Invarianz, Reliabilität, Faktorwerte (02, skalen.py)

**Best Practice.**
- Bei 5–6-stufigen Items ist ML auf Pearson meist vertretbar, aber kategoriale Schätzer (WLSMV auf polychorischen Korrelationen) sind bei schiefen Items und wenigen Stufen robuster (Rhemtulla, Brosseau-Liard & Savalei 2012 ✓).
- **Invarianz** als genestete Multigruppenmodelle konfigural → metrisch → skalar, für ordinale Items mit der Identifikation nach Wu & Estabrook (2016 ✓); Entscheidung über ΔCFI/ΔRMSEA statt nur Δχ² (Chen 2007 ✓). Ohne skalare Invarianz keine Mittelwertvergleiche zwischen Gruppen.
- Reliabilität als **ω** statt nur α, mit Intervall (McNeish 2018 ✓). Diskriminanz mit HTMT (Henseler et al. 2015 ✓, schon umgesetzt).
- **Faktorwerte als Prädiktoren:** Regressions-Faktorwerte für die Prädiktorseite sind ein anerkannter Weg (Skrondal & Laake 2001 ✓), aber Standardfehler und Interaktionen sind verzerrt. Besser: Croon-Korrektur oder **Structural After Measurement (SAM)**, das Mess- und Strukturteil getrennt, aber konsistent schätzt (Devlieger, Mayer & Rosseel 2016 ✓; Rosseel & Loh 2024 ✓; in lavaan als `sam()` verfügbar). Für Agenten-Eigenschaften im ABM nicht die geschrumpften Faktorwerte nehmen, sondern **Plausible Values** (Ziehungen aus der Posterior-Verteilung des Faktors), sonst ist die Heterogenität zu klein (S8).

**Bei uns.** S7 (Invarianz nur Näherung), S8 (geschrumpfte Faktorwerte im ABM, Produkt als latente Interaktion) und S18 (ML statt WLSMV, R-Skript nicht im Gesamtlauf) sind „offen, benannt“. Mit simulierten Daten sind die Folgen klein; mit echten Daten wären sie die ersten Fragen eines Survey-Gutachters.

**Empfehlung.** (a) `messmodell_cfa.R` (lavaan, WLSMV, `measEq.syntax`) in den Gesamtlauf aufnehmen, wenn R vorhanden ist, sonst überspringen; im Report nur dieses Ergebnis als Invarianztest berichten. (b) ω mit Bootstrap-Intervall. (c) Für das ABM Plausible Values statt Faktorwerte (kleiner Eingriff in skalen.py: Faktorwert + Normalrauschen mit der Posterior-Varianz). (d) SAM als Robustheitsprüfung des Hazardmodells nur, wenn echte Daten kommen.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| mittel–hoch | mittel | erwartet (Survey-Methodik) |

### 3.9 Hazard- und Wahlmodelle (02, hazard_modell.py)

**Best Practice.**
- Diskrete Ereigniszeitmodelle mit cloglog und Personeneffekt sind der richtige Ansatz für Intervalldaten (Singer & Willett 1993 ✓). Wenn dieselbe Person wiederholt handelt, sind Modelle für **wiederkehrende Ereignisse** angemessen (Andersen-Gill, PWP oder Frailty; Amorim & Cai 2015 ✓). Bei uns ist das über S4 gelöst (Folgegänge nur bei Bedarf), sollte aber mit dieser Literatur begründet werden.
- **Effektstärken** berichten: Hazard Ratios exp(β) mit Intervall für das Hazardmodell; für das MNL **durchschnittliche marginale Effekte** (Änderung der Wahlwahrscheinlichkeit in Prozentpunkten), weil MNL-Koeffizienten allein nicht deutbar sind.
- **IIA:** Der Hausman-McFadden-Test ist in der Praxis unzuverlässig (Cheng & Long 2007 ✓); besser inhaltlich begründet ein Nested Logit (Nest „Hilfe“: Apotheke/Arzt, Anlaufstelle) oder ein Mixed Logit, das auch Heterogenität zwischen Personen abbildet (Hensher & Greene 2003 ✓; Train, *Discrete Choice Methods with Simulation*, Cambridge UP, DOI 10.1017/CBO9780511805271 ✓, **Auflage/Jahr laut Crossref uneindeutig, vor Zitat prüfen**).
- **Vignetten:** Design und Randomisierung nach Atzmüller & Steiner (2010 ✓); dass Vignetten echtes Verhalten gut vorhersagen können, zeigen Hainmueller, Hangartner & Yamamoto (2015 ✓), allerdings nicht für Krisen. Die Absichts-Verhaltens-Lücke bleibt eine Annahme (S5 als „Format-Effekt“ benannt).

**Bei uns.** Schätzer sauber (analytischer Gradient, Gauß-Hermite, Cluster-SE). In 02 werden keine Hazard Ratios oder marginalen Effekte ausgegeben. S10 (Reaktion als Mediator) und S11 (Quellen-Dummy, Lage, IIA) sind offen.

**Empfehlung.** (a) HR und AME als zusätzliche Spalten in die Ergebnis-CSV, Report-Tabelle mit diesen statt Rohkoeffizienten (gering). (b) S10 als Robustheitsmodell ohne Reaktions-Dummies (gering–mittel). (c) Nested Logit nur, wenn echte Daten kommen; jetzt einen Satz zur IIA-Annahme.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| mittel | gering (a) / mittel (b, c) | erwartet (Effektstärken), gern gesehen (Nested/Mixed) |

### 3.10 Parameter Recovery und Power (02, 06)

**Best Practice.** Simulationsstudien werden nach **ADEMP** geplant und berichtet: Ziele, datenerzeugender Mechanismus, Schätzgrößen, Methoden, Leistungsmaße, dazu die Zahl der Replikationen mit Begründung und der MCSE jedes Leistungsmaßes (Morris, White & Crowther 2019 ✓ früher). Für Recovery heißt das: viele simulierte Datensätze, je Parameter mittlere Verzerrung, empirischer Standardfehler vs. mittlerer geschätzter Standardfehler, Abdeckung der 95-%-Intervalle, jeweils mit MCSE. Für Power: Power und Präzision je Design mit MCSE (bei 100 Wiederholungen ist der MCSE einer Power von 0,8 etwa 0,04).

**Bei uns.** 06 ist schon so gebaut (100 Wiederholungen, parallel, zwei Annahmenwelten). Recovery in 02 beruht auf **einem** Datensatz (S9): „94/101 im Intervall“ trennt Zufall nicht von Verzerrung. Die 7 Ausreißer liegen fast alle im Reaktions-MNL, wo die Fehlspezifikation sitzt; genau dort wäre die Information wertvoll.

**Empfehlung.** Die Schleife aus 06 für Recovery wiederverwenden: 100–200 Datensätze, Ausgabe je Parameter Bias, relative Bias, Abdeckung, SE-Verhältnis, jeweils mit MCSE; Grafik als „Zip-Plot“ oder Punkt mit Intervall je Parameter. In 06 die Spielquote als Designfaktor (S16). Beides im Report im ADEMP-Schema.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| hoch | gering–mittel (+ Rechenzeit) | erwartet |

### 3.11 Bayes-Update des Lagebilds (08)

**Best Practice.** Ein Bayes-Verfahren auf simulierten Daten prüft man mit **simulationsbasierter Kalibrierung (SBC)**: θ aus dem Prior ziehen, Daten simulieren, Posterior rechnen, den Rang des wahren θ in der Posterior notieren; die Ränge müssen gleichverteilt sein (Modrák et al. 2025 ✓). Das ist strenger als die Abdeckung bei einigen festen θ, weil es die ganze Posterior prüft. Für die Temperierung gibt es eine theoretische Grundlage in der verallgemeinerten Bayes-Inferenz (Bissiri et al. 2016 ✓ früher; Holmes & Walker 2017, *Biometrika*, DOI 10.1093/biomet/asx010, **DOI geprüft, Titel in Crossref nur als Platzhalter, vor Zitat prüfen**). Vorhersagen mit proper Scores (Log-Score, BSS) und Zuverlässigkeitsdiagramm berichten (Gneiting & Raftery 2007 ✓; Dimitriadis et al. 2021 ✓ früher). Prior-Sensitivität zeigen.

**Bei uns.** Abdeckung der 90-%-Intervalle 91–93 % mit Wilson, τ zweifach begründet, BSS berichtet. Offen laut Leitfaden: θ-Prior in 08 lognormal, in 10 gleichverteilt.

**Empfehlung.** (a) Die vorhandene Abdeckungsprüfung zu SBC erweitern: θ für die Prüf-Lagen aus dem Prior ziehen statt fest (kleiner Eingriff, Läufe sind ohnehin da). (b) Ein Satz und eine Zeile Prior-Sensitivität (sd(log θ) = 0,25 / 0,5 / 1). (c) Prior in 08 und 10 angleichen oder begründen.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| mittel | gering–mittel | gern gesehen |

### 3.12 Bayes-Netz (10)

Ausführlich in `report/bayes_netz_leitfaden.md` (Marcot et al. 2006 ✓ früher; Chen & Pollino 2012 ✓ früher). Stand: Kreuzvalidierung, Baseline, Holm, d-Separationstests umgesetzt. Ergänzend aus Sicht dieses Dokuments nur: Die Unsicherheit der CPTs (Dirichlet-Posterior) in die Abfragen tragen und die Vorhersage-Intervalle neben die Punktwahrscheinlichkeiten schreiben; das steht als Punkt im Leitfaden. Das Netz als **Meta-Modell des ABM** zu bezeichnen (nicht als eigenständiges Kausalmodell der Realität), ist die richtige Rahmung.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| gering–mittel | mittel | Kür |

### 3.13 Synthetische Bevölkerung (bevoelkerung/)

**Best Practice.** IPU und ganzzahlige Ziehung (Lovelace & Ballas 2013 ✓), Güte mit SRMSE oder TAE auf gefitteten **und** zurückgehaltenen Rändern, mehrere Replikate (Lovelace et al. 2015 ✓; Hermes & Poulsen 2012 ✓; Übersicht Chapuis et al. 2022 ✓). Ehrlich zu benennen: Seed-Daten aus einer anderen Zeit und Region (Mikrozensus 2010, Westdeutschland) übertragen Zusammenhänge, die sich geändert haben können.

**Bei uns.** Alles davon umgesetzt, einschließlich zurückgehaltener Tabellen und Vergleich zweier Seeds. Replikate gehen als Streuquelle ins ABM.

**Empfehlung.** Nur Report: Die Varianz zwischen Bevölkerungs-Replikaten einmal getrennt vom übrigen Zufall ausweisen (Anteil an der Gesamtstreuung der Kernzahl). Sonst nichts.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| gering | gering | gern gesehen |

### 3.14 Reporting-Standards

**Best Practice.**
- **ODD** für die Modellbeschreibung (Grimm et al. 2020 ✓ früher), mit **ODD+D** für Entscheidungsmodelle von Menschen (Müller et al. 2013 ✓ früher).
- **TRACE** als Dokument, das zu jedem der acht Elemente (Problemformulierung, Modellbeschreibung, Datenbewertung, konzeptionelle Bewertung, Implementierungsprüfung, Output-Verifikation, Modellanalyse, Output-Bestätigung) zeigt, was getan wurde (Grimm et al. 2014 ✓ früher; Ayllón et al. 2021 ✓ als Praxisanleitung „modelling notebook“).
- **STRESS-ABS** für die Simulationsexperimente: Ziele, Logik, Daten, Experimente, Implementierung, Code-Zugang (Monks et al. 2019 ✓).
- **ADEMP** für Recovery und Power (Morris et al. 2019 ✓ früher).
- Versuchsplan-Tabellen nach Lorscheid et al. (2012 ✓ früher).

**Bei uns.** `report/odd_check.md` zeigt die Lücken; `report/odd.md` ist für E nach Cs Endlauf vorgemerkt. TRACE und STRESS fehlen. Viel Material für TRACE existiert schon verteilt (Präregistrierung, Ketten-Prüfung, Statistik-Prüfung, Gegencheck, Recovery).

**Empfehlung.** E schreibt zusammen mit `odd.md` ein kurzes `report/trace.md`, das vor allem **verweist** (je TRACE-Element 3–5 Zeilen mit Links auf die vorhandenen Prüfberichte), und eine ausgefüllte STRESS-ABS-Tabelle im Anhang des Papers.

| Nutzen | Aufwand | Gutachter |
|---|---|---|
| hoch | mittel | erwartet |

---

## 4 Gesamttabelle, nach Priorität

| Prio | Verbesserung | Abschnitt | Nutzen | Aufwand | Gutachter | Wer (Vorschlag) |
|---|---|---|---|---|---|---|
| 1 | Gepaarte Differenzen mit KI, Mindestrelevanz, keine Tests auf Simulationsläufe | 3.2 | hoch | gering | erwartet | C (05/07/09), E (Text) |
| 2 | MCSE bzw. KI des Mittels in alle Ergebnistabellen; Bänder beschriften | 3.1 | hoch | gering | erwartet | C, E |
| 3 | Recovery nach ADEMP mit 100–200 Datensätzen | 3.10 | hoch | gering–mittel | erwartet | C |
| 4 | Reporting: ODD + TRACE + STRESS + ADEMP | 3.14 | hoch | mittel | erwartet | E |
| 5 | Kernzahlen über „nicht ausgeschlossene“ Annahmen (Rejection gegen Muster) | 3.5 | hoch | mittel | gern gesehen / erwartet | Validierungs-Thread |
| 6 | Messmodell: WLSMV im Gesamtlauf, Invarianz bis skalar, ω mit KI, Plausible Values fürs ABM | 3.8 | mittel–hoch | mittel | erwartet (Survey) | C, Methodik |
| 7 | Hazard Ratios und marginale Effekte ausgeben | 3.9 | mittel | gering | erwartet | C |
| 8 | Morris auf Kältewelle; Zufallsanteil bei Sobol sauber trennen | 3.4 | mittel–hoch | gering | gern gesehen | Validierungs-Thread |
| 9 | SBC und Prior-Sensitivität in 08 | 3.11 | mittel | gering–mittel | gern gesehen | G |
| 10 | Compound auch auf Verhältnis-/Logit-Skala | 3.3 | mittel | gering | gern gesehen | C |
| 11 | Robustheitsmodell ohne Reaktions-Dummies (S10) | 3.9 | mittel | gering–mittel | gern gesehen | C |
| 12 | Stichprobenfehler der realen Muster neben die Ampel | 3.6 | mittel | gering | gern gesehen | Validierungs-Thread |
| 13 | History Matching mit heteroskedastischem GP, Sobol auf Emulator | 3.4, 3.5 | hoch (langfristig) | groß | Kür | später |
| 14 | Nested/Mixed Logit | 3.9 | gering (simuliert) | mittel | Kür | erst mit echten Daten |
| 15 | Surrogat-Nullverteilung für Frühwarnsignale | 3.7 | gering | gering | Kür | E (ein Satz) |
| 16 | CPT-Unsicherheit im Bayes-Netz | 3.12 | gering–mittel | mittel | Kür | G |
| 17 | Replikat-Varianz der Bevölkerung getrennt ausweisen | 3.13 | gering | gering | gern gesehen | E |

Punkte 1, 2, 7 und 10 sind reine Auswertung vorhandener Läufe, wenn C die Einzelläufe (nicht nur Mittel) als CSV speichert. Das wäre die eine Bitte an C für den Endlauf, falls noch möglich; sonst nach dem Endlauf.

---

## 5 Was wir bewusst nicht tun sollten

- **Keine p-Werte und keine Multiple-Testing-Korrektur für Szenariovergleiche.** Das wäre ein Fehler, kein Plus (White et al. 2014 ✓).
- **Keine weitere Handkalibrierung** an Mustern, die als Validierung gezählt werden. Jede weitere Anpassung als Abweichung dokumentieren oder formal (3.5) machen.
- **Kein großer Emulator-Umbau vor der Abgabe.** Die kleine Rejection-Variante (3.5, Stufe 1) bringt 80 % der Aussage.
- **Keine „perfekte“ Survey-Methodik an simulierten Daten erzwingen** (Nested Logit, SAM, Mixed Logit). Wichtiger ist, dass der Code die richtigen Verfahren für echte Daten schon vorsieht und der Report sagt, welche es sind.

---

## 6 Quellen

✓ = am 17.12.2026 über Crossref geprüft (DOI, Autor, Jahr, Titel, Fundstelle). ✓ (früher) = in einer anderen Projektdatei als geprüft markiert, hier nicht erneut geprüft.

- Amorim, L. D. A. F., & Cai, J. (2015). Modelling recurrent events: A tutorial for analysis in epidemiology. *International Journal of Epidemiology, 44*(1), 324–333. https://doi.org/10.1093/ije/dyu222 ✓
- Andrianakis, I., et al. (2015). Bayesian history matching of complex infectious disease models using emulation: A tutorial and a case study on HIV in Uganda. *PLoS Computational Biology, 11*(1), e1003968. https://doi.org/10.1371/journal.pcbi.1003968 ✓
- Arend, M. G., & Schäfer, T. (2019). Statistical power in two-level models: A tutorial based on Monte Carlo simulation. *Psychological Methods, 24*(1), 1–19. https://doi.org/10.1037/met0000195 ✓
- Atzmüller, C., & Steiner, P. M. (2010). Experimental vignette studies in survey research. *Methodology, 6*(3), 128–138. https://doi.org/10.1027/1614-2241/a000014 ✓
- Ayllón, D., et al. (2021). Keeping modelling notebooks with TRACE: Good for you and good for environmental research and management support. *Environmental Modelling & Software, 136*, 104932. https://doi.org/10.1016/j.envsoft.2020.104932 ✓
- Baker, E., et al. (2022). Analyzing stochastic computer models: A review with opportunities. *Statistical Science, 37*(1), 64–89. https://doi.org/10.1214/21-STS822 ✓
- Beaumont, M. A., Zhang, W., & Balding, D. J. (2002). Approximate Bayesian computation in population genetics. *Genetics, 162*(4), 2025–2035. https://doi.org/10.1093/genetics/162.4.2025 ✓
- Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: A practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society: Series B, 57*(1), 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x ✓
- Binois, M., Gramacy, R. B., & Ludkovski, M. (2018). Practical heteroscedastic Gaussian process modeling for large simulation experiments. *Journal of Computational and Graphical Statistics, 27*(4), 808–821. https://doi.org/10.1080/10618600.2018.1458625 ✓
- Bissiri, P. G., Holmes, C. C., & Walker, S. G. (2016). A general framework for updating belief distributions. *JRSS B, 78*(5), 1103–1130. https://doi.org/10.1111/rssb.12158 ✓ (früher)
- Boettiger, C., & Hastings, A. (2012). Quantifying limits to detection of early warning for critical transitions. *Journal of the Royal Society Interface, 9*(75), 2527–2539. https://doi.org/10.1098/rsif.2012.0125 ✓
- Brown, L. D., Cai, T. T., & DasGupta, A. (2001). Interval estimation for a binomial proportion. *Statistical Science, 16*(2), 101–133. https://doi.org/10.1214/ss/1009213286 ✓ (Seiten aus Crossref nicht lesbar, zu prüfen)
- Campolongo, F., Cariboni, J., & Saltelli, A. (2007). An effective screening design for sensitivity analysis of large models. *Environmental Modelling & Software, 22*(10), 1509–1518. https://doi.org/10.1016/j.envsoft.2006.10.004 ✓
- Chapuis, K., et al. (2022). Generation of synthetic populations in social simulations: A review of methods and practices. *JASSS, 25*(2), 6. https://doi.org/10.18564/jasss.4762 ✓
- Chen, F. F. (2007). Sensitivity of goodness of fit indexes to lack of measurement invariance. *Structural Equation Modeling, 14*(3), 464–504. https://doi.org/10.1080/10705510701301834 ✓
- Chen, S. H., & Pollino, C. A. (2012). Good practice in Bayesian network modelling. *Environmental Modelling & Software, 37*, 134–145. https://doi.org/10.1016/j.envsoft.2012.03.012 ✓ (früher)
- Cheng, S., & Long, J. S. (2007). Testing for IIA in the multinomial logit model. *Sociological Methods & Research, 35*(4), 583–600. https://doi.org/10.1177/0049124106292361 ✓
- Csilléry, K., Blum, M. G. B., Gaggiotti, O. E., & François, O. (2010). Approximate Bayesian computation (ABC) in practice. *Trends in Ecology & Evolution, 25*(7), 410–418. https://doi.org/10.1016/j.tree.2010.04.001 ✓
- Cumming, G. (2014). The new statistics: Why and how. *Psychological Science, 25*(1), 7–29. https://doi.org/10.1177/0956797613504966 ✓
- Dakos, V., et al. (2012). Methods for detecting early warnings of critical transitions in time series illustrated using simulated ecological data. *PLoS ONE, 7*(7), e41010. https://doi.org/10.1371/journal.pone.0041010 ✓
- Devlieger, I., Mayer, A., & Rosseel, Y. (2016). Hypothesis testing using factor score regression: A comparison of four methods. *Educational and Psychological Measurement, 76*(5), 741–770. https://doi.org/10.1177/0013164415607618 ✓
- Dimitriadis, T., Gneiting, T., & Jordan, A. I. (2021). Stable reliability diagrams for probabilistic classifiers. *PNAS, 118*(8), e2016191118. https://doi.org/10.1073/pnas.2016191118 ✓ (früher)
- Efron, B. (1987). Better bootstrap confidence intervals. *JASA, 82*(397), 171–185. https://doi.org/10.1080/01621459.1987.10478410 — **nicht geprüft** (Crossref-Abruf schlug fehl)
- Fadikar, A., et al. (2018). Calibrating a stochastic, agent-based model using quantile-based emulation. *SIAM/ASA Journal on Uncertainty Quantification, 6*(4), 1685–1706. https://doi.org/10.1137/17M1161233 ✓
- Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *JASA, 102*(477), 359–378. https://doi.org/10.1198/016214506000001437 ✓
- Green, P., & MacLeod, C. J. (2016). SIMR: An R package for power analysis of generalized linear mixed models by simulation. *Methods in Ecology and Evolution, 7*(4), 493–498. https://doi.org/10.1111/2041-210X.12504 ✓
- Grimm, V., et al. (2005). Pattern-oriented modeling of agent-based complex systems: Lessons from ecology. *Science, 310*(5750), 987–991. https://doi.org/10.1126/science.1116681 ✓
- Grimm, V., et al. (2014). Towards better modelling and decision support: Documenting model development, testing, and analysis using TRACE. *Ecological Modelling, 280*, 129–139. https://doi.org/10.1016/j.ecolmodel.2014.01.018 ✓ (früher)
- Grimm, V., et al. (2020). The ODD protocol for describing agent-based and other simulation models: A second update. *JASSS, 23*(2), 7. https://doi.org/10.18564/jasss.4259 ✓ (früher)
- Hainmueller, J., Hangartner, D., & Yamamoto, T. (2015). Validating vignette and conjoint survey experiments against real-world behavior. *PNAS, 112*(8), 2395–2400. https://doi.org/10.1073/pnas.1416587112 ✓
- Hartig, F., et al. (2011). Statistical inference for stochastic simulation models – theory and application. *Ecology Letters, 14*(8), 816–827. https://doi.org/10.1111/j.1461-0248.2011.01640.x ✓ (früher)
- Henseler, J., Ringle, C. M., & Sarstedt, M. (2015). A new criterion for assessing discriminant validity in variance-based structural equation modeling. *Journal of the Academy of Marketing Science, 43*(1), 115–135. https://doi.org/10.1007/s11747-014-0403-8 ✓
- Hensher, D. A., & Greene, W. H. (2003). The mixed logit model: The state of practice. *Transportation, 30*(2), 133–176. https://doi.org/10.1023/A:1022558715350 ✓
- Hermes, K., & Poulsen, M. (2012). A review of current methods to generate synthetic spatial microdata using reweighting and future directions. *Computers, Environment and Urban Systems, 36*(4), 281–290. https://doi.org/10.1016/j.compenvurbsys.2012.03.005 ✓
- Hoad, K., Robinson, S., & Davies, R. (2010). Automated selection of the number of replications for a discrete-event simulation. *Journal of the Operational Research Society, 61*(11), 1632–1644. https://doi.org/10.1057/jors.2009.121 ✓
- Holmes, C. C., & Walker, S. G. (2017). Assigning a value to a power likelihood in a general Bayesian model. *Biometrika, 104*(2), 497–503. https://doi.org/10.1093/biomet/asx010 — **DOI existiert, Titel/Seiten in Crossref nur als Platzhalter; vor Zitat prüfen**
- Iskauskas, A., et al. (2024). Emulation and history matching using the hmer package. *Journal of Statistical Software, 109*(10). https://doi.org/10.18637/jss.v109.i10 ✓
- Jansen, M. J. W. (1999). Analysis of variance designs for model output. *Computer Physics Communications, 117*(1–2), 35–43. https://doi.org/10.1016/S0010-4655(98)00154-4 ✓
- Kennedy, M. C., & O'Hagan, A. (2001). Bayesian calibration of computer models. *JRSS B, 63*(3), 425–464. https://doi.org/10.1111/1467-9868.00294 ✓
- Kleijnen, J. P. C. (2005). An overview of the design and analysis of simulation experiments for sensitivity analysis. *European Journal of Operational Research, 164*(2), 287–300. https://doi.org/10.1016/j.ejor.2004.02.005 ✓
- Lakens, D. (2013). Calculating and reporting effect sizes to facilitate cumulative science: A practical primer for t-tests and ANOVAs. *Frontiers in Psychology, 4*, 863. https://doi.org/10.3389/fpsyg.2013.00863 ✓
- Lee, J.-S., et al. (2015). The complexities of agent-based modeling output analysis. *JASSS, 18*(4), 4. https://doi.org/10.18564/jasss.2897 ✓
- Lorscheid, I., Heine, B.-O., & Meyer, M. (2012). Opening the „black box“ of simulations. *Computational and Mathematical Organization Theory, 18*(1), 22–62. https://doi.org/10.1007/s10588-011-9097-3 ✓ (früher)
- Lovelace, R., & Ballas, D. (2013). „Truncate, replicate, sample“: A method for creating integer weights for spatial microsimulation. *Computers, Environment and Urban Systems, 41*, 1–11. https://doi.org/10.1016/j.compenvurbsys.2013.03.004 ✓
- Lovelace, R., Birkin, M., Ballas, D., & van Leeuwen, E. (2015). Evaluating the performance of iterative proportional fitting for spatial microsimulation: New tests for an established technique. *JASSS, 18*(2), 21. https://doi.org/10.18564/jasss.2768 ✓
- Marcot, B. G., et al. (2006). Guidelines for developing and updating Bayesian belief networks applied to ecological modeling and conservation. *Canadian Journal of Forest Research, 36*(12), 3063–3074. https://doi.org/10.1139/x06-135 ✓ (früher)
- Marrel, A., Iooss, B., Da Veiga, S., & Ribatet, M. (2012). Global sensitivity analysis of stochastic computer models with joint metamodels. *Statistics and Computing, 22*(3), 833–847. https://doi.org/10.1007/s11222-011-9274-8 ✓
- McCulloch, J., et al. (2022). Calibrating agent-based models using uncertainty quantification methods. *JASSS, 25*(2), 1. https://doi.org/10.18564/jasss.4791 ✓
- McKinley, T. J., et al. (2018). Approximate Bayesian computation and simulation-based inference for complex stochastic epidemic models. *Statistical Science, 33*(1), 4–18. https://doi.org/10.1214/17-STS618 ✓ (Seiten aus Crossref nicht lesbar, zu prüfen)
- McNeish, D. (2018). Thanks coefficient alpha, we'll take it from here. *Psychological Methods, 23*(3), 412–433. https://doi.org/10.1037/met0000144 ✓
- Mls, K., et al. (2022). Agent-based models of human response to natural hazards: Systematic review of tsunami evacuation. *Natural Hazards, 115*(3), 1887–1908. https://doi.org/10.1007/s11069-022-05643-x ✓ (früher)
- Modrák, M., et al. (2025). Simulation-based calibration checking for Bayesian computation: The choice of test quantities shapes sensitivity. *Bayesian Analysis, 20*(2), 461–488. https://doi.org/10.1214/23-BA1404 ✓
- Monks, T., et al. (2019). Strengthening the reporting of empirical simulation studies: Introducing the STRESS guidelines. *Journal of Simulation, 13*(1), 55–67. https://doi.org/10.1080/17477778.2018.1442155 ✓
- Morris, M. D. (1991). Factorial sampling plans for preliminary computational experiments. *Technometrics, 33*(2), 161–174. https://doi.org/10.1080/00401706.1991.10484804 ✓
- Morris, T. P., White, I. R., & Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods. *Statistics in Medicine, 38*(11), 2074–2102. https://doi.org/10.1002/sim.8086 ✓ (früher)
- Müller, B., et al. (2013). Describing human decisions in agent-based models – ODD+D. *Environmental Modelling & Software, 48*, 37–48. https://doi.org/10.1016/j.envsoft.2013.06.003 ✓ (früher)
- Oakley, J. E., & O'Hagan, A. (2004). Probabilistic sensitivity analysis of complex models: A Bayesian approach. *JRSS B, 66*(3), 751–769. https://doi.org/10.1111/j.1467-9868.2004.05304.x ✓
- Price, L. F., Drovandi, C. C., Lee, A., & Nott, D. J. (2018). Bayesian synthetic likelihood. *Journal of Computational and Graphical Statistics, 27*(1), 1–11. https://doi.org/10.1080/10618600.2017.1302882 ✓ (früher)
- Rhemtulla, M., Brosseau-Liard, P. É., & Savalei, V. (2012). When can categorical variables be treated as continuous? *Psychological Methods, 17*(3), 354–373. https://doi.org/10.1037/a0029315 ✓
- Robinson, A. P., & Froese, R. E. (2004). Model validation using equivalence tests. *Ecological Modelling, 176*(3–4), 349–358. https://doi.org/10.1016/j.ecolmodel.2004.01.013 ✓
- Rosseel, Y., & Loh, W. W. (2024). A structural after measurement approach to structural equation modeling. *Psychological Methods, 29*(3), 561–588. https://doi.org/10.1037/met0000503 ✓
- Saltelli, A., et al. (2010). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. *Computer Physics Communications, 181*(2), 259–270. https://doi.org/10.1016/j.cpc.2009.09.018 ✓
- Saltelli, A., et al. (2019). Why so many published sensitivity analyses are false: A systematic review of sensitivity analysis practices. *Environmental Modelling & Software, 114*, 29–39. https://doi.org/10.1016/j.envsoft.2019.01.012 ✓
- Singer, J. D., & Willett, J. B. (1993). It's about time: Using discrete-time survival analysis to study duration and the timing of events. *Journal of Educational Statistics, 18*(2), 155–195. https://doi.org/10.3102/10769986018002155 ✓
- Skrondal, A., & Laake, P. (2001). Regression among factor scores. *Psychometrika, 66*(4), 563–575. https://doi.org/10.1007/BF02296196 ✓
- ten Broeke, G., van Voorn, G., & Ligtenberg, A. (2016). Which sensitivity analysis method should I use for my agent-based model? *JASSS, 19*(1), 5. https://doi.org/10.18564/jasss.2857 ✓
- Train, K. E. *Discrete choice methods with simulation*. Cambridge University Press. https://doi.org/10.1017/CBO9780511805271 ✓ — **Auflage und Jahr laut Crossref uneindeutig, vor Zitat prüfen**
- van der Vaart, E., Beaumont, M. A., Johnston, A. S. A., & Sibly, R. M. (2015). Calibration and evaluation of individual-based models using approximate Bayesian computation. *Ecological Modelling, 312*, 182–190. https://doi.org/10.1016/j.ecolmodel.2015.05.020 ✓
- VanderWeele, T. J., & Knol, M. J. (2014). A tutorial on interaction. *Epidemiologic Methods, 3*(1), 33–72. https://doi.org/10.1515/em-2013-0005 ✓
- Vandin, A., Giachini, D., Lamperti, F., & Chiaromonte, F. (2022). Automated and distributed statistical analysis of economic agent-based models. *Journal of Economic Dynamics and Control, 143*, 104458. https://doi.org/10.1016/j.jedc.2022.104458 ✓
- Vernon, I., Goldstein, M., & Bower, R. G. (2010). Galaxy formation: A Bayesian uncertainty analysis. *Bayesian Analysis, 5*(4), 619–669. https://doi.org/10.1214/10-BA524 ✓
- White, J. W., Rassweiler, A., Samhouri, J. F., Stier, A. C., & White, C. (2014). Ecologists should not use statistical significance tests to interpret simulation model results. *Oikos, 123*(4), 385–388. https://doi.org/10.1111/j.1600-0706.2013.01073.x ✓ (DOI über dissem.in bestätigt, Crossref-Abruf schlug fehl)
- Wood, S. N. (2010). Statistical inference for noisy nonlinear ecological dynamic systems. *Nature, 466*, 1102–1104. https://doi.org/10.1038/nature09319 ✓ (früher)
- Wu, H., & Estabrook, R. (2016). Identification of confirmatory factor analysis models of different levels of invariance for ordered categorical outcomes. *Psychometrika, 81*(4), 1014–1045. https://doi.org/10.1007/s11336-016-9506-0 ✓
- Zhu, X., & Sudret, B. (2021). Global sensitivity analysis for stochastic simulators based on generalized lambda surrogate models. *Reliability Engineering & System Safety, 214*, 107815. https://doi.org/10.1016/j.ress.2021.107815 ✓
- Zscheischler, J., et al. (2018). Future climate risk from compound events. *Nature Climate Change, 8*, 469–477. https://doi.org/10.1038/s41558-018-0156-3 ✓ (früher)

Ohne DOI, nur als Hinweis (nicht zitierfähig ohne Prüfung): Kimpton, L., Challenor, P., & Salter, J. *Uncertainty quantification for agent based models: A tutorial.* arXiv:2409.16776 (Vorabdruck, nicht begutachtet).
