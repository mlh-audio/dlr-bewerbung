# Messmodell-Plan: CFA, Reliabilität, Diskriminanz und Messinvarianz

*Stand 17.12.2026, als Antwort auf Review 2 (W4). Alle bisher ausgewerteten Daten sind simuliert.*

**Wer rechnet was?**
- Im Gesamtlauf rechnet `02_auswertung.py` (Thread C) die CFA und die Messinvarianz in Python.
- [`messmodell_cfa.R`](messmodell_cfa.R) ist eine **Ergänzung in lavaan**. Mit ihm würde man echte Daten auswerten, und man kann das Python-Ergebnis daran prüfen. Am 26.12.2026 ist es auf den simulierten Daten gelaufen: CFI/TLI 0,999, RMSEA 0,005, SRMR 0,026; Messinvarianz über drei Altersgruppen bis zur skalaren Stufe (Ausgaben `ergebnisse/cfa_wlsmv_*.csv`). Der Vergleich nach Kindern im Haushalt ließ sich nicht stabil schätzen (199 Personen mit Kindern).
- Dieser Plan legt *vor* der Erhebung fest, was gerechnet wird und was aus den Ergebnissen folgt. Er gehört in die Präregistrierung.

## 1. Messmodell

| Faktor | Items | Theorie |
|---|---|---|
| Schwere, Verwundbarkeit, Belohnungen (maladaptiv) | SW01, VU01, BE01 (je 3) | PMT: Bedrohungseinschätzung |
| Furcht | FU01 (3) | PMT (Rogers 1975), getrennt von der Schwere |
| Handlungswirksamkeit, Selbstwirksamkeit, Handlungskosten | RE01, SE01, RC01 (je 3) | PMT: Bewältigungseinschätzung |
| Beachten, Verstehen | BA01, VS01 (je 3) | PADM: Warnungsverarbeitung |
| Behörden, Feuerwehr/THW, Medien | AK01_01/02, _03/04, _05/06 | PADM: Wahrnehmung der Akteure (Vertrauen, Expertise) |
| Informationssuche | IS01 (3, seit Review 2) | PADM |

- Je Konstrukt gibt es einen Faktor, und alle Faktoren dürfen korrelieren.
- **AK01_07** (Schutzverantwortung) ist ein Einzelitem und geht manifest in die Auswertung ein, nicht als Faktor.
- Die Indizes `bedrohung` und `bewaeltigung` sind Summenindizes (Variablenliste, Abschnitt 1). Die CFA prüft, ob die Teilkonstrukte dahinter tragen. Ein Faktor zweiter Ordnung „Bedrohung“ ist **nicht** vorgesehen, denn Belohnungen gehen theoretisch *negativ* ein, und ein reflektiver Faktor würde das nicht abbilden.

**Schätzung.**
- Die Schätzung ist ordinal: WLSMV auf polychorischen Korrelationen (Rosseel 2012).
- Begründung: Fünf Stufen kann man nur bei annähernd symmetrischen Verteilungen als stetig behandeln (Rhemtulla, Brosseau-Liard & Savalei 2012). Krisenitems sind erfahrungsgemäß schief.

**Modellgüte.**
- Gemeldet werden CFI, TLI, RMSEA (skaliert) und SRMR.
- Richtwerte nach Hu und Bentler (1999): CFI/TLI ≥ .95, RMSEA ≤ .06, SRMR ≤ .08. Für WLSMV sind das nur grobe Orientierungen und keine Grenzwerte.

## 2. Reliabilität und Trennschärfe

- Je Faktor wird Omega aus der CFA berichtet, bei ordinalen Items in der Fassung für Summenwerte (Flora 2020; Dunn, Baguley & Brunsden 2014). Alpha steht nur zum Vergleich daneben.
- Bei drei Items sind niedrige Werte zu erwarten. Als Ziel gilt **ω ≥ .70**.
- Als Trennschärfe dient die korrigierte Item-Skala-Korrelation. Unter .30 ist sie kritisch.

## 3. Diskriminanz

Review 2 nennt drei riskante Paare:

| Paar | Warum riskant |
|---|---|
| Belohnungen (BE01_02/03) vs. Handlungskosten (RC01_01) | Beide beschreiben, was Vorsorge „kostet“ bzw. was Nichtstun „bringt“. |
| Beachten (BA01) vs. Vertrauen in Behörden (AK01_01/02) | Das alte BA01_02 „nehme ich ernst“ maß Glaubwürdigkeit. **Seit Review 2 ersetzt** durch ein Aufmerksamkeitsitem. |
| Furcht vs. Schwere | Inhaltlich nah; in der PMT bewusst getrennt. |

**Kriterien.**
- Die Faktorkorrelation soll deutlich unter 1 liegen. Ihr 95-%-Intervall darf .90 nicht einschließen.
- HTMT < .85 (Henseler, Ringle & Sarstedt 2015).

**Wenn ein Paar nicht trennt:**
- Zuerst die Itemformulierung im Pretest prüfen (kognitive Interviews, Web Probing).
- Danach die Items überarbeiten.
- Erst als letzte Möglichkeit die Konstrukte zusammenlegen. Das muss im Bericht begründet werden, denn es weicht von der Theorie ab.

## 4. Messinvarianz

**Gruppen.**
- Altersgruppen (18–39, 40–59, 60+). Ältere könnten Verwundbarkeit und Selbstwirksamkeit anders verstehen.
- Kinder im Haushalt (ja/nein).
- Bei echten Daten zusätzlich Spieler vs. Nichtspieler (SG02). So lässt sich prüfen, ob die Selbstselektion ins Spiel auch die Messung betrifft.

**Schritte für ordinale Items** (Wu & Estabrook 2016):
1. konfigural
2. gleiche Schwellen
3. zusätzlich gleiche Ladungen (metrisch)
4. zusätzlich gleiche Intercepts (skalar)

**Entscheidung.**
- Grundlage sind der skalierte χ²-Differenztest und die Änderung des CFI.
- Eine Abnahme um mehr als .01 spricht gegen die nächste Stufe (Chen 2007).
- Berichtet wird nach Putnick und Bornstein (2016); zum Vorgehen siehe auch Steinmetz et al. (2009).

**Was daraus folgt.**
- **Skalare Invarianz gilt:** Gruppenmittelwerte und Interaktionen „Konstrukt × Gruppe“ im Hazardmodell sind deutbar.
- **Nur metrische Invarianz gilt:** Zusammenhänge sind vergleichbar, Mittelwerte nicht. Dann wird partielle Invarianz geprüft, indem einzelne Intercepts gezielt freigegeben werden, und das wird berichtet.
- **Nicht einmal metrische Invarianz gilt:** Das Konstrukt wird in den Gruppen getrennt modelliert oder ausgeschlossen, und das wird berichtet.

**Leere Zellen.** Fehlt in einer Gruppe eine Antwortkategorie, sind die Schwellen nicht identifiziert. Dann werden Randkategorien vorher zusammengelegt (z. B. 1 und 2). Das wird festgelegt, bevor man die Ergebnisse sieht.

## 5. Grenzen der Messung, die bewusst bleiben

- **Alle Items sind gleich gepolt.** Akquieszenz lässt sich damit nicht vom Inhalt trennen.
  - Umgepolte Items erzeugen eigene Fehler (Weijters & Baumgartner 2012). Deshalb gibt es im Hauptfragebogen keine.
  - Im **Pretest** prüft ein Split-Ballot, ob eine Fassung mit je einem *inhaltlich gegensätzlichen* (nicht verneinten) Item pro PMT-Skala die Faktorstruktur und die Mittelwerte verändert (siehe `fragebogen.md`, Pretest-Plan).
- **VS01_01** (Wissen über Sirenensignale) ist Wissen, VS01_02/03 sind Verständnis.
  - Bleibt der Modifikationsindex für eine Querladung oder einen korrelierten Fehler hoch, wird VS01_01 als eigenes manifestes Wissensmaß geführt. Das passt auch inhaltlich zu `sirene_verstehen_faktor` im ABM.
- **Gemeinsame Methode.** Skalen und Vignetten stammen aus demselben Fragebogen mit demselben Format (Podsakoff et al. 2003). Das Serious Game ist die zweite Datenquelle, die das ausgleicht.
- **Person × Vignette und Slot im Hazardmodell** gehören nicht zum Messmodell. Sie liegen bei Thread C (Review 2, W4).

## Quellen

Methodische Quellen sind per DOI geprüft (doi.org/Crossref, 17.12.2026). Die Liste der Grundlagen steht in [`methodik_grundlagen.md`](methodik_grundlagen.md).

- Chen, F. F. (2007). Sensitivity of goodness of fit indexes to lack of measurement invariance. *Structural Equation Modeling, 14*(3), 464–504. https://doi.org/10.1080/10705510701301834
- Dunn, T. J., Baguley, T., & Brunsden, V. (2014). From alpha to omega: A practical solution to the pervasive problem of internal consistency estimation. *British Journal of Psychology, 105*(3), 399–412. https://doi.org/10.1111/bjop.12046
- Flora, D. B. (2020). Your coefficient alpha is probably wrong, but which coefficient omega is right? A tutorial on using R to obtain better reliability estimates. *Advances in Methods and Practices in Psychological Science, 3*(4), 484–501. https://doi.org/10.1177/2515245920951747
- Henseler, J., Ringle, C. M., & Sarstedt, M. (2015). A new criterion for assessing discriminant validity in variance-based structural equation modeling. *Journal of the Academy of Marketing Science, 43*(1), 115–135. https://doi.org/10.1007/s11747-014-0403-8
- Hu, L., & Bentler, P. M. (1999). Cutoff criteria for fit indexes in covariance structure analysis. *Structural Equation Modeling, 6*(1), 1–55. https://doi.org/10.1080/10705519909540118
- Putnick, D. L., & Bornstein, M. H. (2016). Measurement invariance conventions and reporting. *Developmental Review, 41*, 71–90. https://doi.org/10.1016/j.dr.2016.06.004
- Rhemtulla, M., Brosseau-Liard, P. É., & Savalei, V. (2012). When can categorical variables be treated as continuous? *Psychological Methods, 17*(3), 354–373. https://doi.org/10.1037/a0029315
- Rosseel, Y. (2012). lavaan: An R package for structural equation modeling. *Journal of Statistical Software, 48*(2). https://doi.org/10.18637/jss.v048.i02
- Steinmetz, H., Schmidt, P., Tina-Booh, A., Wieczorek, S., & Schwartz, S. H. (2009). Testing measurement invariance using multigroup CFA. *Quality & Quantity, 43*(4), 599–616. https://doi.org/10.1007/s11135-007-9143-x
- Weijters, B., & Baumgartner, H. (2012). Misresponse to reversed and negated items in surveys: A review. *Journal of Marketing Research, 49*(5), 737–747. https://doi.org/10.1509/jmr.11.0368
- Wu, H., & Estabrook, R. (2016). Identification of confirmatory factor analysis models of different levels of invariance for ordered categorical outcomes. *Psychometrika, 81*(4), 1014–1045. https://doi.org/10.1007/s11336-016-9506-0
- Theorie (bibliografische Angaben vor Veröffentlichung prüfen): Rogers (1975, 1983); Lindell & Perry (2012).
- Podsakoff et al. (2003): siehe [`methodik_grundlagen.md`](methodik_grundlagen.md).
