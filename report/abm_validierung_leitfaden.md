# Leitfaden: Verifikation und Validierung des ABM

**Stand:** 17.12.2026, abends. Recherche-Thread „Wissenslücken recherchieren und dokumentieren“. Nur Doku, kein Code geändert.

**Quellenstatus:** ✓ = Titel, Jahr, Zeitschrift und DOI am 17.12.2026 über Crossref bestätigt (oder schon im APA7-Leitfaden mit ✓). **(DOI nicht geprüft)** = Werk sicher bekannt, DOI aus dem Gedächtnis, vor Zitat prüfen. Inhalte aus Abstracts und Lehrbuchwissen, Volltexte nicht gelesen, wenn nicht anders gesagt.

**Nicht doppelt:** ODD-Grundlagen und APA-Berichtsregeln stehen in `paper/APA7_leitfaden.md` (Abschnitt 10.2, Simulationsstudien/ADEMP). Statistik-Einzelbefunde (S1–S20) in `report/statistik_pruefung.md`. Hier geht es um den **Gesamtprozess**: Wie zeigt man, dass das ABM richtig gebaut ist (Verifikation) und für seinen Zweck taugt (Validierung)?

---

## 0 Begriffe in einem Satz

- **Verifikation:** Macht der Code, was das konzeptionelle Modell sagt? (Tests, Rauchtests, Parameter Recovery, Docking.)
- **Validierung:** Ist das konzeptionelle Modell für den Zweck gut genug? (Muster aus der Realität, Expertenurteil, Vorhersage auf zurückgehaltenen Daten.)
- **Zweck zuerst:** Edmonds et al. (2019 ✓) unterscheiden u. a. Vorhersage, Erklärung, Beschreibung, theoretische Exposition, Illustration, Analogie und soziales Lernen. Jeder Zweck verlangt eine andere Validierung. *Unser ABM ist ehrlicherweise **theoretische Exposition + Illustration** (Was folgt aus PMT/PADM-Annahmen für Lasten?), nicht Vorhersage.* Das gehört an den Anfang des Reports und der Demo.

---

## Checkliste (Reihenfolge, wie ein Gutachter prüft)

- [ ] **Zweck** nach Edmonds et al. 2019 benannt, Validierungsanspruch daran ausgerichtet
- [ ] **ODD** (Grimm et al. 2020) vollständig als `ODD.md`, mit ODD+D-Teil für Entscheidungen (Müller et al. 2013)
- [ ] **TRACE**-Dokument (Grimm et al. 2014): welche Tests, welche Ergebnisse, wo im Repo
- [ ] Verifikation: Unit-Tests der Mechanik (Warteschlange, Notstrom, Netzkurve), Erhaltungsgrößen (Personen gehen nicht verloren), Extremwerttests (Kapazität ∞ → keine Schlange; Netz 100 % → keine Anlaufstellen-Notrufe)
- [ ] Parameter Recovery mit mehreren Replikationen (Bias, Abdeckung) – vgl. S9
- [ ] **Docking** gegen eine unabhängige Implementierung (z. B. Web-Port in `web/` gegen Python, oder Warteschlangen-Formel)
- [ ] **Anzahl Läufe/Seeds** begründet (Variationskoeffizient stabil, Monte-Carlo-Standardfehler angegeben)
- [ ] **Globale Sensitivitätsanalyse** (Morris als Screening, dann Sobol auf wenigen Größen) für P(Kippen) und Versorgungsverlust
- [ ] **Pattern-oriented modelling:** 3–6 reale Muster festgelegt *bevor* kalibriert wird (siehe `kontext/empirie_stromausfaelle.md`)
- [ ] **Kalibrierung ohne Zirkelschluss:** Kalibrierziele ≠ berichtete Ergebnisse; Hold-out-Muster; ABC oder Rejection Sampling statt Handjustierung
- [ ] **Unsicherheitsquantifizierung:** Parameter-, Struktur- und stochastische Unsicherheit getrennt ausweisen
- [ ] **Face validity** mit 2–3 Expert\*innen (Feuerwehr, Katastrophenschutz der Stadt, Versorger), dokumentiert mit Fragen und Antworten
- [ ] Code, Daten und Seeds öffentlich (Repo + Lizenz), Ergebnisse reproduzierbar mit einem Befehl (`alles_ausfuehren.sh` ✔)

---

## 1 ODD und TRACE

**ODD** (Overview, Design concepts, Details): Grimm, V. et al. (2020). The ODD protocol for describing agent-based and other simulation models: A second update to improve clarity, replication, and structural realism. *JASSS, 23*(2), 7. https://doi.org/10.18564/jasss.4259 ✓. Erstfassung Grimm et al. (2006), *Ecological Modelling, 198*, 115–126, https://doi.org/10.1016/j.ecolmodel.2006.04.023 ✓.

- Sieben Elemente: Zweck und Muster · Entitäten, Zustandsvariablen, Skalen · Prozessüberblick und Ablauf · Design-Konzepte · Initialisierung · Eingangsdaten · Submodelle.
- Neu seit 2020: Element 1 heißt „Purpose **and patterns**“ – die Muster, an denen das Modell gemessen wird, gehören in die Beschreibung (Verbindung zu POM).
- **ODD+D** für menschliche Entscheidungen: Müller, B. et al. (2013). *Environmental Modelling & Software, 48*, 37–48. https://doi.org/10.1016/j.envsoft.2013.06.003 ✓. Passt zu PMT/PADM: Theorie der Entscheidung, Lernen, Wahrnehmung, Heterogenität explizit.

**TRACE** (TRAnsparent and Comprehensive model Evaludation): Grimm, V. et al. (2014). Towards better modelling and decision support: Documenting model development, testing, and analysis using TRACE. *Ecological Modelling, 280*, 129–139. https://doi.org/10.1016/j.ecolmodel.2014.01.018 ✓.

- Gliederung: Problemformulierung · Modellbeschreibung (= ODD) · Datenauswertung · Konzeptionelle Modellbewertung · Implementierungsverifikation · Modelloutput-Verifikation · Sensitivitätsanalyse · Modelloutput-Bestätigung („corroboration“).
- „Evaludation“ = Evaluation + Validierung als laufender Prozess. Für uns ideal, weil die `AENDERUNGEN_C.md`-Nachträge schon eine Entwicklungsgeschichte sind; TRACE ordnet sie.

## 2 Pattern-oriented modelling (POM)

Grimm, V. et al. (2005). Pattern-oriented modeling of agent-based complex systems: Lessons from ecology. *Science, 310*(5750), 987–991. https://doi.org/10.1126/science.1116681 (DOI nicht geprüft). Lehrbuch: Railsback, S. F. & Grimm, V. (2019). *Agent-Based and Individual-Based Modeling* (2. Aufl.). Princeton University Press.

- Idee: Statt *eine* Kurve zu treffen, soll das Modell **mehrere schwache, unabhängige Muster gleichzeitig** reproduzieren (auf verschiedenen Ebenen: Individuum, Gruppe, System). Jedes Muster filtert Parameterkombinationen; zusammen engen sie stark ein.
- Muster werden **vor** der Kalibrierung festgelegt und qualitativ oder als Bereich formuliert.
- **Mögliche Muster für uns** (Belege in `kontext/empirie_stromausfaelle.md`):
  1. Anlaufstellen-Nutzung bei ca. 60 h im Bereich 0,5–3 % der Bevölkerung (Berlin Sept. 2025).
  2. Notunterkünfte werden kaum genutzt; die meisten bleiben zu Hause oder gehen zu Verwandten (Köpenick 2019; Texas: 18 % verlassen das Haus, 2 % davon in öffentliche Unterkunft).
  3. Mobilfunk innerhalb weniger Stunden weitgehend weg (Köpenick, Berlin 2026).
  4. Radio erreicht rund die Hälfte bis zwei Drittel, ein Drittel davon erst nach > 2 h (Spanien 2025).
  5. Keine Panik, Nachbarschaftshilfe überwiegt (Rubin & Rogers 2019; Spanien).
  6. Erste Warnung nach 3–6 h (Berlin 2025/2026).

## 3 Globale Sensitivitätsanalyse (GSA)

Kernquellen: Saltelli, A. et al. (2008). *Global Sensitivity Analysis: The Primer.* Wiley. https://doi.org/10.1002/9780470725184 (DOI nicht geprüft) · Morris, M. D. (1991). Factorial sampling plans for preliminary computational experiments. *Technometrics, 33*(2), 161–174. https://doi.org/10.1080/00401706.1991.10484804 (DOI nicht geprüft) · Campolongo, F., Cariboni, J. & Saltelli, A. (2007). An effective screening design for sensitivity analysis of large models. *Environmental Modelling & Software, 22*(10), 1509–1518. https://doi.org/10.1016/j.envsoft.2006.10.004 (DOI nicht geprüft) · Sobol', I. M. (2001). Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates. *Mathematics and Computers in Simulation, 55*(1–3), 271–280. https://doi.org/10.1016/S0378-4754(00)00270-6 (DOI nicht geprüft) · Saltelli, A. et al. (2010). Variance based sensitivity analysis of model output. *Computer Physics Communications, 181*(2), 259–270. https://doi.org/10.1016/j.cpc.2009.09.018 (DOI nicht geprüft).

Speziell für ABM: ten Broeke, G., van Voorn, G. & Ligtenberg, A. (2016). Which sensitivity analysis method should I use for my agent-based model? *JASSS, 19*(1), 5. https://doi.org/10.18564/jasss.2857 ✓ · Ligmann-Zielinska, A. et al. (2020). „One size does not fit all“: A roadmap of purpose-driven mixed-method pathways for sensitivity analysis of agent-based models. *JASSS, 23*(1), 6. https://doi.org/10.18564/jasss.4201 ✓ · Thiele, J. C., Kurth, W. & Grimm, V. (2014). Facilitating parameter estimation and sensitivity analysis of agent-based models: A cookbook using NetLogo and R. *JASSS, 17*(3), 11. https://doi.org/10.18564/jasss.2503 ✓ · Lee, J.-S. et al. (2015). The complexities of agent-based modeling output analysis. *JASSS, 18*(4), 4. https://doi.org/10.18564/jasss.2897 ✓.

**Praxis für unser Modell:**
- **Stufe 1 – Morris (Elementareffekte):** 15–25 gesetzte Größen (Kapazitäten, Verdopplung nach Warnung, Notstromanteile, Diesel-h, Warnzeit, Empfang je Kanal, β_nachbarn-Faktor, Akutrate, Wasserkurve, Vorrat). r = 10–20 Trajektorien × (k+1) Punkte × 5 Seeds ≈ 1.000–2.500 Läufe. Ergebnis: μ* (Wichtigkeit) und σ (Nichtlinearität/Wechselwirkung).
- **Stufe 2 – Sobol** auf die 5–8 wichtigsten: Saltelli-Schema, N = 512–1.024 Basispunkte → N·(k+2) Läufe; bei teurem Modell mit **Emulator** (Gauss-Prozess, siehe 6).
- **Stochastik beachten:** ABM-Output ist zufällig. Entweder Mittel über mehrere Seeds je Punkt (dann Varianz der Seeds getrennt ausweisen) oder Seed als eigene „Eingangsgröße“ behandeln (Anteil der Varianz, den der Zufall erklärt).
- **Zielgrößen:** P(Kippen), Kipp-Stunde, Versorgungsverlust (h), Spitzen-K der Anlaufstelle, Abreiseanteil. Nicht nur eine.
- In Python: `SALib` (Morris, Sobol, Latin Hypercube) – existiert und ist Standard; Version vor Einsatz prüfen.

## 4 Kalibrierung ohne Zirkelschluss

- **Problem bei uns** (Register, Teil 1b): Kapazitäten wurden mehrfach so gesetzt, dass S1 knapp unter dem Kipppunkt liegt. Das Kalibrierziel ist dann identisch mit dem berichteten Ergebnis.
- **Regel 1 – Trennung:** Muster für die Kalibrierung und Muster für die Validierung getrennt halten (Hold-out). Z. B. kalibrieren an Köpenick 2019 (31 h), validieren an Berlin 2025 (60 h).
- **Regel 2 – formale Verfahren statt Handjustierung:** Hartig, F. et al. (2011). Statistical inference for stochastic simulation models – theory and application. *Ecology Letters, 14*(8), 816–827. https://doi.org/10.1111/j.1461-0248.2011.01640.x ✓ (Überblick: ABC, synthetische Likelihood, Rejection Sampling). Csilléry, K. et al. (2010). Approximate Bayesian Computation (ABC) in practice. *Trends in Ecology & Evolution, 25*(7), 410–418. https://doi.org/10.1016/j.tree.2010.04.001 (DOI nicht geprüft). Wood (2010) synthetische Likelihood ist schon geprüft (`/bayes_netz.md`).
- **ABC-Rejection, einfach:** Prioren auf die gesetzten Größen ziehen (LHS, 2.000–10.000 Punkte), jeden Punkt simulieren, Distanz zu den POM-Mustern berechnen, die besten 1–5 % behalten → Posterior. Danach P(Kippen) **über die Posterior-Verteilung** berichten.
- **Regel 3 – ein Ergebnis darf kein Kalibrierziel sein.** Die Kapazität der Anlaufstelle besser als **Ergebnisgröße** drehen („nötige Kapazität für P(Kippen) < 10 %“), wie im Register vorgeschlagen (`21_kapazitaetsbedarf.png` geht schon in diese Richtung).

## 5 Wie viele Läufe und Seeds?

- Lorscheid, I., Heine, B.-O. & Meyer, M. (2012). Opening the „black box“ of simulations: Increased transparency and effective communication through the systematic design of experiments. *Computational and Mathematical Organization Theory, 18*(1), 22–62. https://doi.org/10.1007/s10588-011-9097-3 ✓ – Läufe erhöhen, bis der **Variationskoeffizient** der Zielgröße stabil ist.
- Secchi, D. & Seri, R. (2017). Controlling for false negatives in agent-based models: A review of power analysis in organizational research. *CMOT, 23*(1), 94–121. https://doi.org/10.1007/s10588-016-9218-0 ✓ – Läufe per **Power-Analyse** bestimmen statt fester Zahl.
- Morris, White & Crowther (2019, ✓ im APA7-Leitfaden): **Monte-Carlo-Standardfehler** angeben.
- **Faustregel für Anteile:** Bei P(Kippen) aus n Läufen ist der Standardfehler √(p(1−p)/n). Bei p = 0,5 und n = 15 sind das ±0,13; für ±0,05 braucht man n ≈ 100. Für den 50-%-Punkt einer logistischen Kurve reichen weniger Läufe je Punkt, wenn es viele Punkte gibt (siehe `report/kipppunkte_methodik.md`).
- **Common Random Numbers** (gleiche Seeds zwischen Szenarien) verringern die Varianz von *Unterschieden*; im Report erwähnen (S17).

## 6 Unsicherheitsquantifizierung (UQ)

Drei Quellen getrennt ausweisen:
1. **Stochastisch (aleatorisch):** Streuung zwischen Seeds bei festen Parametern.
2. **Parameter (epistemisch):** Schätzunsicherheit (Kovarianz aus dem Hazardmodell, schon da) **und** gesetzte Größen (Prioren, bisher nicht propagiert).
3. **Struktur:** andere plausible Mechaniken (z. B. Wärmestube als Plätze statt Durchsatz; Kipp-Definition). Am ehrlichsten als Szenario- oder Multiversum-Vergleich (siehe `report/kipppunkte_methodik.md`).

- Kennedy, M. C. & O'Hagan, A. (2001). Bayesian calibration of computer models. *JRSS B, 63*(3), 425–464. https://doi.org/10.1111/1467-9868.00294 (DOI nicht geprüft) – Rahmen für Kalibrierung mit **Modelldiskrepanz**.
- **Emulator:** Bei > 10.000 nötigen Läufen einen Gauss-Prozess (oder Random Forest) auf LHS-Läufe anpassen und GSA/UQ auf dem Emulator rechnen; Emulatorgüte auf zurückgehaltenen Läufen zeigen.

## 7 Face validity mit Expert\*innen

- Sargent, R. G. (2013). Verification and validation of simulation models. *Journal of Simulation, 7*(1), 12–24. https://doi.org/10.1057/jos.2012.20 (DOI nicht geprüft) – Face validity, Turing-Test (Expert\*innen unterscheiden echte von simulierten Verläufen?), Extremwerttests, Ereignisvalidität.
- **Praktisch:** 30-min-Gespräch mit Feuerwehr Sankt Augustin / Katastrophenschutz Rhein-Sieg-Kreis, Kat-Leuchtturm-Betreuung, Wahnbachtalsperrenverband. Leitfragen: (1) Wie viele Menschen erwarten Sie je Leuchtturm und Stunde? (2) Wie viel Personal? (3) Wann ist der Leuchtturm einsatzbereit? (4) Welche Anliegen dominieren? (5) Wirken die Verläufe in `13_resilienzkurve.png` plausibel? Antworten als Tabelle im TRACE-Dokument.
- Bezug DLR: Lichte et al. (2022) und PreKris nennen Praxispartner (Feuerwehr Gelsenkirchen); Face validity mit Praktiker\*innen ist dort üblich (`kontext/lichte_forschung.md`, nur Kurzbeschreibungen).

## 8 Docking (Modell-Alignment)

- Axtell, R., Axelrod, R., Epstein, J. M. & Cohen, M. D. (1996). Aligning simulation models: A case study and results. *Computational and Mathematical Organization Theory, 1*(2), 123–141. https://doi.org/10.1007/BF01299065 (DOI nicht geprüft). Drei Stufen der Gleichheit: identisch, verteilungsgleich, relational gleich.
- **Bei uns schon fast vorhanden:** Der JS-Port in `web/index.html` (Abweichung ≤ 0,2 pp laut Memory) ist ein Docking. Formal machen: gleiche Szenarien, viele Seeds, Test auf Verteilungsgleichheit (z. B. Kolmogorow-Smirnow auf Spitzen-K) und im TRACE berichten.
- **Zweites Docking:** Anlaufstelle als M/M/c-Warteschlange analytisch rechnen (Ankunftsrate aus dem ABM) und mit der simulierten Schlange vergleichen. Das prüft die Warteschlangenmechanik unabhängig.

## 9 Standards und Stand für Katastrophen-ABM

- Mls, K. et al. (2022). Agent-based models of human response to natural hazards: Systematic review of tsunami evacuation. *Natural Hazards, 115*(3), 1887–1908. https://doi.org/10.1007/s11069-022-05643-x ✓ (Crossref/PMC). Von 53 Studien nennen **rund 74 % keine Validierungsmethode** und **74 % keine Sensitivitätsanalyse**; nur 5 vergleichen mit realen Daten; ODD wird „nicht breit“ genutzt. → Wer ODD + GSA + POM macht, liegt deutlich über dem Feld.
- Hawe, G. I., Coates, G., Wilson, D. T. & Crouch, R. S. (2012). Agent-based simulation for large-scale emergency response: A survey of usage and implementation. *ACM Computing Surveys, 45*(1), Art. 8. https://doi.org/10.1145/2379776.2379784 ✓.
- Windrum, P., Fagiolo, G. & Moneta, A. (2007). Empirical validation of agent-based models: Alternatives and prospects. *JASSS, 10*(2), 8 (DOI nicht geprüft; https://www.jasss.org/10/2/8.html).
- **Einen verbindlichen Standard nur für sozialwissenschaftliche Katastrophen-ABM gibt es nicht** (nicht gefunden). Gebräuchlich ist die Kombination ODD(+D) + TRACE + GSA + empirische Muster. Für Simulationsstudien in der Statistik: ADEMP (APA7-Leitfaden).

---

## 10 Abgleich mit unserem Projekt

| Baustein | Stand im Projekt | Lücke | Aufwand |
|---|---|---|---|
| Zweck | implizit „Methoden-Demonstrator“ (Register) | Zweck nach Edmonds et al. nicht benannt | klein (E) |
| ODD | fehlt (Review S2 offen) | `ODD.md` mit ODD+D-Teil | mittel (E, C liest gegen) |
| TRACE | Nachträge in `AENDERUNGEN_C.md`, Prüfberichte in `report/` | ordnen nach TRACE-Gliederung | klein–mittel (E) |
| Verifikation | Rauchtests, Parameter Recovery (1 Replikation), Web-Port | Unit-Tests der Mechanik, Extremwerttests, Recovery mit Replikationen | mittel (C) |
| Docking | JS-Port ≤ 0,2 pp | formal berichten; M/M/c-Vergleich | klein (C/B) |
| Läufe/Seeds | 10–30 Läufe, CRN in Teilen (`seed=5000+lauf`) | Begründung (CV-Kurve), MC-Standardfehler, Intervalle für P(Kippen) (S12) | klein (C) |
| GSA | nur Ein-Faktor-Variation (S15) | Morris → Sobol | mittel–groß (C, Rechenzeit) |
| POM | keine realen Muster | 4–6 Muster aus `kontext/empirie_stromausfaelle.md` | mittel (C) |
| Kalibrierung | Handjustierung der Kapazitäten auf das Ergebnis (Zirkelschluss) | ABC-Rejection gegen Muster, Hold-out, Kapazität als Ergebnisgröße | mittel–groß (C) |
| UQ | Bootstrap + Parameterzüge für Kipppunkte | gesetzte Größen nicht propagiert; Strukturunsicherheit nur über Szenarien | mittel (C) |
| Face validity | keine | 2–3 Gespräche | Marvin |

**Was den größten Unterschied macht (für das Gespräch mit einem Ingenieur):** (1) POM mit realen Mustern, weil damit erstmals *Validierung* statt nur Verifikation dasteht, und der Anlaufstellen-Abgleich mit Berlin 2025 die Kipp-Aussage direkt prüft; (2) Morris-Screening, weil es zeigt, *welche* gesetzten Zahlen das Ergebnis tragen; (3) ODD + TRACE als Dokumente, weil sie die Arbeit der letzten Nachträge sichtbar ordnen.
