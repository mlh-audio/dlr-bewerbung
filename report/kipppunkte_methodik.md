# Kipppunkte und Schwellen in Simulationen sauber bestimmen und berichten

**Stand:** 17.12.2026, abends. Recherche-Thread „Wissenslücken recherchieren und dokumentieren“. Nur Doku, kein Code geändert.

**Quellenstatus:** ✓ = am 17.12.2026 über Crossref bestätigt. **(DOI nicht geprüft)** = Werk sicher bekannt, DOI aus dem Gedächtnis, vor Zitat prüfen. Inhalte aus Abstracts und Lehrbuchwissen.

**Nicht doppelt:** Statistik-Einzelbefunde zu `05_kipppunkte.py` (S2 Punktschätzer vs. Intervall, S3 12 Züge, S12 Intervalle für P(Kippen), S14 Begriff) stehen in `report/statistik_pruefung.md`; die Kritik an der Kipp-Definition und der kalibrierten Kapazität in `report/annahmen_register.md`, Teil 1b. Hier steht, **wie man es methodisch richtig macht**.

---

## Checkliste

- [ ] **Begriff klären:** Ist es ein dynamischer Kipppunkt (Bifurkation, Rückkopplung, Hysterese) oder eine **operationale Schwelle** (Überlast K > 1 für ≥ 3 h)? Im Text das passende Wort benutzen.
- [ ] Wenn „Kipppunkt“: **Bistabilität/Hysterese** testen (Hin- und Rücklauf des Kontrollparameters, verschiedene Startzustände).
- [ ] Schwelle als **logistische Dosis-Wirkungs-Kurve** schätzen, Punktschätzer *und* Intervall aus demselben Verfahren (S2).
- [ ] Intervall richtig: Profile-Likelihood/Fieller oder parametrischer Bootstrap; Parameterunsicherheit mit genug Zügen (≥ 200) (S3).
- [ ] **Robustheit gegenüber der Definition:** Raster über Dauer (1/3/6 h), Grenze (K > 1/1,2/1,5), Ort (Anlaufstelle/alle Services/Versorgungsgrad) → Multiversum-Grafik.
- [ ] **Zweites Maß aus Sicht der Bevölkerung** immer daneben (Versorgungsgrad / Resilienzkurve).
- [ ] Frühwarnsignale nur mit Hinweis auf ihre Annahmen (langsame Annäherung, kein schneller Antrieb) und mit Falsch-Positiv-Rate.
- [ ] **Compound Events** mit Typologie nach Zscheischler et al. (2020) einordnen und als Interaktion testen (nicht nur „beides zusammen“).
- [ ] Resilienzkurve mit benannten Kennzahlen (Tiefe, Dauer, Fläche, Erholungsrate) nach Poulin & Kane (2021).
- [ ] Kontrollparameter benennen und begründen (warum sozialer Einfluss und nicht z. B. Kapazität oder Warnzeit?).

---

## 1 Kipppunkt, Bifurkation, Perkolation – oder Schwelle?

**Dynamischer Kipppunkt (Bifurkation):** Ein System hat für einen Bereich des Kontrollparameters zwei stabile Zustände; am Kipppunkt verschwindet einer (Sattel-Knoten-Bifurkation), das System springt und kommt beim Zurückdrehen **nicht** am selben Punkt zurück (**Hysterese**).
- Scheffer, M. et al. (2009). Early-warning signals for critical transitions. *Nature, 461*, 53–59. https://doi.org/10.1038/nature08227 (DOI nicht geprüft; im Report bisher „zu prüfen“)
- Lenton, T. M. et al. (2008). Tipping elements in the Earth's climate system. *PNAS, 105*(6), 1786–1793. https://doi.org/10.1073/pnas.0705414105 (DOI nicht geprüft)
- Ashwin, P., Wieczorek, S., Vitolo, R. & Cox, P. (2012). Tipping points in open systems: Bifurcation, noise-induced and rate-dependent examples in the climate system. *Phil. Trans. R. Soc. A, 370*(1962), 1166–1184. https://doi.org/10.1098/rsta.2011.0306 ✓ – unterscheidet **B-Tipping** (Bifurkation), **N-Tipping** (Rauschen) und **R-Tipping** (zu schnelle Änderung). *Für uns wichtig:* Ein 72-h-Stromausfall ist ein schneller äußerer Antrieb; wenn überhaupt, liegt eher R- oder N-Tipping vor, nicht B-Tipping.
- Kuehn, C. (2011). A mathematical framework for critical transitions: Bifurcations, fast–slow systems and stochastic dynamics. *Physica D, 240*(12), 1020–1035. https://doi.org/10.1016/j.physd.2011.02.012 (DOI nicht geprüft)

**Perkolation / Kaskaden in Netzen:** Ab einem kritischen Anteil ausgefallener Knoten zerfällt ein Netz schlagartig. Für gekoppelte Infrastrukturen: Buldyrev, S. V. et al. (2010). Catastrophic cascade of failures in interdependent networks. *Nature, 464*, 1025–1028. https://doi.org/10.1038/nature08932 (DOI nicht geprüft). Passt zu den Service-Abhängigkeiten (Strom → Mast → Warnung), aber unser Modell hat kein Netz mit vielen Knoten; Perkolation daher nur als Begriff zur Abgrenzung.

**Schwellenmodelle kollektiven Verhaltens:** Granovetter, M. (1978). Threshold models of collective behavior. *American Journal of Sociology, 83*(6), 1420–1443. https://doi.org/10.1086/226707 (DOI nicht geprüft). Jeder handelt, sobald genug andere handeln; je nach Verteilung der Schwellen entsteht ein Sprung. *Das ist die beste theoretische Rahmung für den sozialen Faktor im Modell* (Report 1.4 nennt es schon).

**Operationale Schwelle:** Eine Setzung wie „Anlaufstelle ≥ 3 h am Stück K > 1“. Das ist ein **Leistungskriterium** (wie in Zuverlässigkeits- und Warteschlangentechnik: Auslastung ρ ≥ 1 → Schlange wächst unbegrenzt). Völlig legitim, aber es heißt besser **„Überlastschwelle“** oder **„kritische Last“**.

**Empfehlung:** Im Report „Kipppunkt“ nur benutzen, wenn ein Hysterese-Test (Abschnitt 2) positiv ist; sonst „Schwelle“ oder „kritischer sozialer Einfluss“. Das deckt sich mit S14 und Report-Abschnitt 10.

## 2 Bistabilität und Hysterese testen (Simulationsrezept)

1. Kontrollparameter f (sozialer Faktor) in kleinen Schritten **hochfahren**, Zustand des Laufs am Ende eines Schritts als Startzustand des nächsten nehmen (Fortsetzung); dann **herunterfahren**. Weichen die Kurven ab → Hysterese.
2. Alternativ: bei festem f aus **verschiedenen Startzuständen** starten (leere vs. volle Schlange, viele vs. wenige schon unterwegs). Zwei getrennte Endzustände → Bistabilität.
3. Bei einem 72-h-Ereignis mit festem Zeitverlauf ist (1) schwer umzusetzen. Dann (2) nutzen: z. B. zur Stunde 24 die Schlange künstlich füllen und schauen, ob sie sich auflöst (stabil) oder hält (selbstverstärkend). Das ist ein **Störungs- oder Puls-Test**.
4. Bimodalität der Spitzenlast über viele Seeds bei festem f (Histogramm) ist ein schwächerer Hinweis.

## 3 Schwelle schätzen: logistische Kurve mit Konfidenzintervall

Modell: P(Kippen | f) = 1 / (1 + exp(−(f − f₅₀)/s)), angepasst per Maximum Likelihood auf **alle Einzelläufe** (Binomial-GLM, logit oder probit), nicht auf gemittelte Anteile.

- **f₅₀** ist die Schwelle (wie LD50 in der Toxikologie). Weitere Quantile (f₁₀, f₉₀) zeigen die Breite des Übergangs; für Planung ist **f₁₀** oft nützlicher („ab wann wird es riskant?“).
- **Konfidenzintervall:** f₅₀ = −β₀/β₁ ist ein Quotient → **Fieller-Intervall** oder **Profile-Likelihood**; Delta-Methode nur bei großem n. Alternativ parametrischer Bootstrap über die Läufe. Lehrbuch: Finney, D. J. (1971). *Probit Analysis* (3. Aufl.). Cambridge University Press; Kleijnen, J. P. C. (2015). *Design and Analysis of Simulation Experiments* (2. Aufl.). Springer. https://doi.org/10.1007/978-3-319-18087-8 (DOI nicht geprüft).
- **Zwei Unsicherheiten verschachteln:** äußere Schleife Parameterzüge (aus Hazard-Kovarianz und Prioren der gesetzten Größen), innere Schleife Läufe. Für jeden Zug f₅₀ schätzen → Verteilung von f₅₀. Bei nur 12 Zügen (S3) ist ein 95-%-Intervall nicht belastbar; **≥ 200 Züge mit je 1 Lauf über ein f-Raster** sind meist effizienter als wenige Züge mit vielen Läufen.
- **Versuchsplanung:** Mehr f-Punkte nahe der Schwelle (adaptiv: grobes Raster, dann verfeinern) statt gleichmäßig 0–3.
- **Nichtmonotonie** (P sinkt bei f > 2,5 wieder): Logistik passt dann nicht über den ganzen Bereich; Anpassung auf den aufsteigenden Ast begrenzen und das offen sagen, oder GAM statt Logistik.
- **Punktschätzer und Intervall aus demselben Verfahren** berichten (S2).

## 4 Frühwarnsignale (critical slowing down)

- Scheffer et al. (2009) s. o.; Scheffer, M. et al. (2012). Anticipating critical transitions. *Science, 338*(6105), 344–348. https://doi.org/10.1126/science.1225244 (DOI nicht geprüft).
- Dakos, V. et al. (2012). Methods for detecting early warnings of critical transitions in time series illustrated using simulated ecological data. *PLoS ONE, 7*(7), e41010. https://doi.org/10.1371/journal.pone.0041010 (DOI nicht geprüft) – praktische Anleitung: Detrending, gleitendes Fenster, Kendall-τ.
- **Grenzen:** Ditlevsen, P. D. & Johnsen, S. J. (2010). Tipping points: Early warning and wishful thinking. *Geophysical Research Letters, 37*, L19703. https://doi.org/10.1029/2010GL044486 (DOI nicht geprüft). Boettiger, C. & Hastings, A. (2012). Early warning signals and the prosecutor's fallacy. *Proc. R. Soc. B, 279*(1748), 4734–4739. https://doi.org/10.1098/rspb.2012.2085 ✓ – wer nur Läufe ansieht, *die* gekippt sind, überschätzt die Signale; immer auch nicht gekippte Läufe auswerten (**Falsch-Positiv-Rate**, ROC).
- **Bezug zu unserem Befund:** Report 7.2 zeigt, dass Varianz/Autokorrelation in Einzelzeitreihen auch ohne Kippen steigen. Das ist genau das, was Boettiger & Hastings und Ashwin et al. (R-Tipping) erwarten lassen. *Das ist ein guter, ehrlicher Befund* – mit diesen Quellen belegt, wird er zu einer methodischen Stärke. Besser als Signal: **ROC/AUC** der Indikatoren über viele gekippte und nicht gekippte Läufe berichten.

## 5 Robustheit gegenüber der Schwellendefinition

- Steegen, S., Tuerlinckx, F., Gelman, A. & Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. *Perspectives on Psychological Science, 11*(5), 702–712. https://doi.org/10.1177/1745691616658637 ✓.
- **Multiversum für uns:** Dauer {1, 3, 6 h} × Grenze K {1,0; 1,2; 1,5} × Ort {Anlaufstelle; Anlaufstelle + Apotheke; Versorgungsgrad < 0,8} × Kapazität {80, 100, 150 %}. Für jede Kombination f₅₀ je Szenario. Ergebnisgrafik: Verteilung der f₅₀ und vor allem **ob die Rangfolge der Szenarien hält** (S7/S3 stabil, S4–S6/S8 instabil). Stabile Rangfolge = robuster Befund; schwankende absolute f₅₀ = ehrlich als setzungsabhängig berichten.
- Kapazität im Raster löst zugleich den Zirkelschluss aus dem Register (Kapazität nicht mehr kalibriert, sondern gedreht).

## 6 Compound Events

- Zscheischler, J. et al. (2018). Future climate risk from compound events. *Nature Climate Change, 8*(6), 469–477. https://doi.org/10.1038/s41558-018-0156-3 ✓.
- Zscheischler, J. et al. (2020). A typology of compound weather and climate events. *Nature Reviews Earth & Environment, 1*(7), 333–347. https://doi.org/10.1038/s43017-020-0060-z ✓. Vier Typen: **vorbelastet** (preconditioned), **mehrere Treiber** (multivariate), **zeitlich aufeinanderfolgend** (temporally compounding), **räumlich gleichzeitig** (spatially compounding).
- **Einordnung unserer Szenarien:** Stromausfall + Kältewelle ab 36 h = **zeitlich aufeinanderfolgend** und **vorbelastet** (Wohnungen schon ausgekühlt). Stromausfall + Mobilfunkausfall = eher Kaskade (Abhängigkeit) als Compound im Sinne von Zscheischler; besser „kaskadierender Ausfall“ nennen.
- **Methodisch:** Compound-Wirkung als **Interaktion** testen: Δ(Kälte+Netz) − Δ(Kälte) − Δ(Netz). Nur wenn das deutlich von 0 abweicht, ist der Compound-Effekt mehr als die Summe. Mit CRN und Bootstrap-Intervall berichten.

## 7 Resilienzkurven

- Bruneau, M. et al. (2003). A framework to quantitatively assess and enhance the seismic resilience of communities. *Earthquake Spectra, 19*(4), 733–752. https://doi.org/10.1193/1.1623497 (DOI nicht geprüft) – „Resilienzdreieck“: Fläche des Leistungsverlusts.
- Hosseini, S., Barker, K. & Ramirez-Marquez, J. E. (2016). A review of definitions and measures of system resilience. *Reliability Engineering & System Safety, 145*, 47–61. https://doi.org/10.1016/j.ress.2015.08.006 ✓.
- Poulin, C. & Kane, M. B. (2021). Infrastructure resilience curves: Performance measures and summary metrics. *Reliability Engineering & System Safety, 216*, 107926. https://doi.org/10.1016/j.ress.2021.107926 ✓ – systematisiert Leistungsmaße und Kennzahlen (Tiefe, Dauer, Fläche, Raten).
- Ouyang, M., Dueñas-Osorio, L. & Min, X. (2012). A three-stage resilience analysis framework for urban infrastructure systems. *Structural Safety, 36–37*, 23–31. https://doi.org/10.1016/j.strusafe.2011.12.004 (DOI nicht geprüft).
- Bezug DLR: Halekotte, Mentges & Lichte (2024) zur Lücke zwischen Resilienzverständnis und -messung; Demmer et al. (2022) zur gleichungsbasierten Resilienzdarstellung (`kontext/lichte_forschung.md`, nur Titel).
- **Empfehlung:** Die Resilienzkurve (Servicegrad *und* Versorgungsgrad) ist das **bessere Hauptergebnis** als ein Kipppunkt, weil sie kontinuierlich ist und keine Schwellensetzung braucht. Kipppunkt als Zusatz: „Ab welchem sozialen Einfluss bricht die Kurve der Anlaufstelle ein?“

---

## 8 Abgleich mit unserem Projekt

| Punkt | Stand (Report 7.1/7.2, `05_kipppunkte.py`) | Urteil | Was zu tun wäre |
|---|---|---|---|
| Begriff | „Kipppunkt“ für Überlastschwelle; Report 10 sagt selbst „keine geprüfte Bifurkation“ | ehrlich, aber Wortwahl uneinheitlich | „Überlastschwelle“ oder Hysterese-/Puls-Test (Abschnitt 2), dann entscheiden (E, C) |
| Theorie | Granovetter-Schwellenmodelle nur als Ausblick | gut anschlussfähig | Granovetter + Ashwin (R-Tipping) in 7.1 zitieren (E) |
| Schätzung | Interpolation + Logistik + Bootstrap + 12 Parameterzüge | gemischt (S2, S3) | eine Methode (Logistik auf Einzelläufe), Fieller/Profile-Intervall, ≥ 200 Züge (C) |
| Nichtmonotonie | P sinkt bei f > 2,5 | korrekt beschrieben | Logistik auf aufsteigenden Ast begrenzen (C) |
| Definition | nur Anlaufstelle, ≥ 3 h, K > 1, Kapazität kalibriert | setzungsabhängig | Multiversum (Abschnitt 5) inkl. Kapazitätsraster (C) |
| Frühwarnsignale | Grenzen offen benannt | gute Beobachtung | Boettiger & Hastings + Ashwin zitieren, ROC/AUC statt Einzelbeispiel (C, E) |
| Compound | „Compound Events“ in 7.1; Kälte und Mobilfunk kombiniert | Begriff zu weit | Typologie (Zscheischler 2020), Interaktionsterm mit Intervall (C, E) |
| Resilienzkurve | Servicegrad + Versorgungsgrad, Tiefe/Dauer/Fläche, 30 Läufe | stark | Kennzahlen nach Poulin & Kane benennen; Intervalle der Flächen (C, E) |
| Empirischer Anker | keiner | wichtigste Lücke | Anlaufstellen-Nutzung gegen Berlin Sept. 2025 (ca. 800 Personen / 60 h / 4 Leuchttürme) prüfen; siehe `kontext/empirie_stromausfaelle.md` (C) |
