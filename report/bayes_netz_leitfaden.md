# Leitfaden: Bayes-Netze statistisch solide anlegen

Stand: 17.12.2026 · Bezug: `10_bayes_netz.py` (pgmpy, aus ABM-Läufen gelernt) und `08_lagebild_bayes.py` (Bayes-Update auf einem Gitter) · Nur gelesen, kein Code geändert.

**Zweck.** Dieser Leitfaden fasst zusammen, was die Methodenliteratur unter „gutem“ Bayes-Netz-Modellieren versteht, und gleicht unser Projekt damit ab. Er ist für einen ingenieurwissenschaftlichen Gutachter geschrieben: Jede Empfehlung ist begründet, jede Quelle existiert. Einträge mit **✓** sind über Crossref, den Verlag oder ein Repositorium geprüft (Autoren, Jahr, Titel, Band). Einträge mit **(zu prüfen)** stammen aus Fachkenntnis und sind plausibel, aber in dieser Recherche nicht einzeln gegengeprüft.

Begriff: Mit „Bayes-Ketten“ sind hier **Bayes'sche Netze** gemeint (gerichtete azyklische Graphen, DAGs, mit bedingten Wahrscheinlichkeitstabellen, CPTs). Nicht gemeint sind Markov-Ketten oder MCMC.

---

## Inhalt

1. Grundlagen in fünf Sätzen
2. Vorgehen nach dem Stand der Literatur (Modellzyklus)
3. Struktur: Expertenwissen, Strukturlernen, Kausalität, d-Separation
4. Diskretisierung
5. Parameterschätzung: MLE, Dirichlet-Prior, Glättung, Datenmenge je Zelle
6. Validierung: Gütemaße, Kalibrierung, Kreuzvalidierung, Baselines
7. Sensitivitätsanalyse
8. Lernen aus Simulationsdaten (BN als Meta-Modell eines ABM)
9. Dynamische Bayes-Netze und laufendes Bayes-Update
10. Berichtsstandards
11. Anwendungen in Risiko, KRITIS und Katastrophenschutz
12. Abgleich mit unserem Projekt (08 und 10)
13. Checkliste
14. Quellen

---

## 1 Grundlagen in fünf Sätzen

1. Ein Bayes-Netz zerlegt die gemeinsame Verteilung aller Knoten in ein Produkt lokaler Tabellen: P(X₁,…,Xₙ) = Π P(Xᵢ | Eltern(Xᵢ)) (Pearl 1988; Koller & Friedman 2009).
2. Die Struktur ist eine **Behauptung über bedingte Unabhängigkeiten**: Jeder Knoten ist, gegeben seine Eltern, unabhängig von seinen Nicht-Nachkommen (lokale Markov-Eigenschaft). Welche Unabhängigkeiten der Graph insgesamt behauptet, liest man mit **d-Separation** ab.
3. Fehlt eine Kante, die in den Daten gebraucht wird, sind die Vorhersagen verzerrt; ist eine Kante zu viel, wächst die CPT und die Schätzung wird unsicher. Beides ist ein Bias-Varianz-Abwägen.
4. Ein Pfeil ist erst dann kausal zu lesen, wenn zusätzliche Annahmen gelten (keine unbeobachteten gemeinsamen Ursachen, Treue/Faithfulness, richtige Zeitordnung) (Pearl 2009; Spirtes, Glymour & Scheines 2000).
5. Ein Netz ist nur so gut, wie es **auf Daten geprüft** wurde, die nicht zum Lernen benutzt wurden, und zwar mit echten Wahrscheinlichkeitsmaßen (Brier, Log-Score, Kalibrierung), nicht nur mit Trefferquoten (Marcot 2012; Chen & Pollino 2012).

---

## 2 Vorgehen nach dem Stand der Literatur

Die beiden meistzitierten Anleitungen, Marcot et al. (2006) und Chen & Pollino (2012), beschreiben einen **iterativen Zyklus** statt eines einmaligen Baus. Zusammengeführt:

| Schritt | Inhalt | Ergebnis, das man berichten sollte |
|---|---|---|
| 1 Ziel | Welche Frage beantwortet das Netz? Vorhersage, Diagnose, Entscheidung? Zielknoten festlegen. | Ein Satz Zweck, Zielknoten, Nutzer |
| 2 Konzeptmodell | Einflussdiagramm mit Fachleuten bzw. aus der Theorie; Knoten klar definieren (messbar, eindeutige Zustände). | Knotentabelle mit Definition, Einheit, Zuständen, Quelle |
| 3 Struktur | Expertenstruktur, ggf. durch Strukturlernen geprüft oder ergänzt. | Kantenliste mit Begründung je Kante |
| 4 Diskretisierung | Grenzen festlegen und begründen. | Grenzen, Methode, Fallzahl je Stufe |
| 5 Parameter | CPTs aus Daten, Experten oder beidem; Prior angeben. | Schätzer, Prior, Fallzahl je Zelle |
| 6 Prüfung | Verhaltensprüfung (plausibel?), Sensitivität, Vorhersagegüte auf Testdaten. | Gütemaße mit Unsicherheit, Baselines |
| 7 Überarbeitung | Erkenntnisse aus 6 zurück in 2–5. | Änderungsprotokoll |

Pollino et al. (2007) zeigen den Zyklus an einem Risikomodell und trennen **„Evaluation“** in Plausibilitätsprüfung durch Fachleute, Sensitivitätsanalyse und Vergleich mit Daten. Pitchforth & Mengersen (2013) geben dafür ein Validierungsschema mit Begriffen aus der Psychometrie (Nomologische, Konstrukt-, Konvergenz-, Diskriminanz- und Vorhersagevalidität). Für unser Projekt (Bezug zur Testtheorie-Recherche) ist das ein guter Anknüpfungspunkt.

---

## 3 Struktur

### 3.1 Drei Wege zur Struktur

| Weg | Wie | Stärken | Schwächen |
|---|---|---|---|
| **Expertenwissen** | Pfeile aus Fachwissen bzw. aus dem bekannten Mechanismus | interpretierbar, kausal lesbar, braucht wenig Daten | übersieht Pfeile, Bestätigungsfehler |
| **Score-basiert** | Suche (Hill Climbing, Tabu, exakt) nach dem DAG mit bestem Score: **BIC** (Log-Likelihood minus ½·Parameterzahl·ln n) oder **BDeu** (marginale Likelihood mit Dirichlet-Prior) | nutzt die Daten, Ergebnis vergleichbar | lokale Optima; BDeu reagiert stark auf die „equivalent sample size“ (Silander, Kontkanen & Myllymäki 2007); findet nur eine Markov-Äquivalenzklasse |
| **Constraint-basiert** | bedingte Unabhängigkeitstests (PC-Algorithmus; Spirtes et al. 2000), Ergebnis ist ein CPDAG | macht die getesteten Unabhängigkeiten sichtbar | viele Tests → Fehler pflanzen sich fort; Reihenfolgeabhängigkeit (Colombo & Maathuis 2014) |

**Empfehlung der Literatur:** hybrid. Expertenstruktur als Ausgangspunkt, dazu **Verbote und Pflichtkanten** (Schichten bzw. Zeitordnung, „Tiers“) und eine datengestützte Suche nur im erlaubten Raum (Heckerman, Geiger & Chickering 1995; Scutari & Denis 2021). Das ist gängige Praxis in `bnlearn` (Scutari 2010) und in pgmpy über `ExpertKnowledge` (Ankan & Textor 2024).

### 3.2 Stabilität der gelernten Kanten

Eine einzige gelernte Struktur ist ein Punktschätzer. Solide ist es, die Suche auf **Bootstrap-Stichproben** zu wiederholen und für jede Kante die Häufigkeit zu berichten (Friedman, Goldszmidt & Wyner 1999). Scutari & Nagarajan (2013) geben eine datengetriebene Schwelle, ab der eine Kante als „gesichert“ gilt, und empfehlen gemittelte Netze (model averaging). Kanten unter etwa 50–70 % Bootstrap-Häufigkeit sollte man nicht als Befund berichten.

### 3.3 Prüfbare Folgerungen (d-Separation)

Jede Struktur behauptet bedingte Unabhängigkeiten. Diese lassen sich **testen**: Für jedes Knotenpaar ohne Kante folgt aus dem DAG eine Unabhängigkeit gegeben einer passenden Menge (z. B. den Eltern). Man prüft sie mit χ²- oder G²-Tests bzw. mit Mutual-Information-Tests auf den Lerndaten und berichtet, welche verletzt sind (Vorgehen wie bei „lokalen Tests“ in dagitty, Ankan, Wortel & Textor 2021, (zu prüfen)). Das ist die direkteste Antwort auf den Vorwurf „die Pfeile sind nur gesetzt“. Bei vielen Tests muss man für multiples Testen korrigieren oder Effektgrößen statt p-Werte berichten, weil bei großen simulierten Datenmengen fast jede Abweichung „signifikant“ wird.

### 3.4 Kausalität

- **Markov-Äquivalenz:** Verschiedene DAGs können dieselben Unabhängigkeiten ausdrücken; aus Beobachtungsdaten ist die Pfeilrichtung oft nicht identifizierbar (Verma & Pearl 1990 (zu prüfen); Pearl 2009). Strukturlernen allein liefert daher keine Kausalaussage.
- **Randomisierte Wurzelknoten:** Werden Ursachen im Versuch zufällig und unabhängig gesetzt (wie im Simulationsversuch), sind die Effekte dieser Wurzeln auf alle anderen Knoten **interventionell** und unverzerrt geschätzt (keine Konfundierung der Wurzeln). Für Pfeile **zwischen Zwischenknoten** (z. B. Nachfrage → Kippen) gilt das nicht, dort können gemeinsame Ursachen wirken.
- **Ehrliche Formulierung:** „kausal im Sinne des Simulationsmodells“, nicht „kausal in der Wirklichkeit“.

### 3.5 Größe: Eltern und CPT

Die Zahl der freien Parameter eines Knotens ist (Zustände − 1) × Π Zustände der Eltern. Sie wächst exponentiell. Marcot et al. (2006) empfehlen sinngemäß, **höchstens etwa drei Eltern** und **wenige Zustände (≤ 5)** je Knoten zu verwenden (Seite zu prüfen); Chen & Pollino (2012) geben ähnliche Faustregeln. Abhilfen bei zu vielen Eltern:

- **Zwischenknoten** einführen („divorcing“, Kjærulff & Madsen 2013),
- **kanonische Modelle** wie Noisy-OR/Noisy-MAX, die mit linear vielen Parametern auskommen (Oniśko, Druzdzel & Wasyluk 2001),
- Zustände zusammenlegen.

---

## 4 Diskretisierung

Diskrete Netze brauchen Stufen für stetige Größen. Die Wahl der Grenzen ändert Struktur, Parameter und Vorhersagegüte messbar (Nojavan, Qian & Stow 2017; Beuzen, Marshall & Splinter 2018).

| Methode | Beschreibung | Wann geeignet |
|---|---|---|
| Fachliche Grenzen | z. B. Kapazität erreicht (K > 1), Grenzwerte | am besten interpretierbar; erste Wahl, wenn es eine sinnvolle Schwelle gibt |
| Gleiche Häufigkeit (Quantile, Terzile) | jede Stufe gleich viele Fälle | gut für die Schätzung; schlecht bei Punktmassen (viele gleiche Werte) |
| Gleiche Breite | gleich breite Intervalle | einfach; leere Randstufen bei schiefen Verteilungen |
| Überwacht (z. B. MDL nach Fayyad & Irani 1993 (zu prüfen)) | Grenzen maximieren Information über den Zielknoten | für Vorhersage; Gefahr der Überanpassung |
| Beim Lernen (Friedman & Goldszmidt 1996 (zu prüfen)) | Grenzen und Struktur gemeinsam | aufwendig |
| Keine Diskretisierung | bedingt lineare Gauß-Netze, hybride Netze (Aguilera et al. 2011) | wenn Linearität/Normalität vertretbar ist |

Regeln, die alle Quellen teilen:

1. **Grenzen nur aus den Lerndaten** bestimmen, sonst fließt Information aus den Testdaten ein.
2. **Fallzahl je Stufe** prüfen und berichten; Punktmassen (z. B. sehr viele Nullen) machen Quantil-Grenzen unbrauchbar.
3. **Sensitivität** gegenüber einer zweiten Diskretisierung zeigen (z. B. Terzile gegen fachliche Grenzen; Beuzen et al. 2018 empfehlen genau diesen Vergleich).
4. Jede Stufe muss etwas Unterschiedliches bedeuten; Stufen ohne inhaltliche Deutung schaden der Erklärbarkeit.

---

## 5 Parameterschätzung

### 5.1 MLE gegen Bayes-Schätzer

- **Maximum Likelihood:** relative Häufigkeiten je Elternkombination. Bei leeren oder kleinen Zellen gibt es 0 % und 100 %, also Aussagen „unmöglich“ bzw. „sicher“. Für Diagnosen ist das gefährlich, weil eine einzige 0 die ganze Posterior auslöscht.
- **Bayes mit Dirichlet-Prior:** Posterior-Mittel (n_ijk + α_ijk) / (n_ij + α_ij). Mit **BDeu** wird ein gesamtes Vorwissen (equivalent sample size, ESS) gleichmäßig auf alle Zellen eines Knotens verteilt: α_ijk = ESS / (q_i · r_i) (Heckerman et al. 1995). Vorteil: keine 0/100 %; die Wirkung des Priors schrumpft, je mehr Daten es gibt.
- **K2/Laplace (α = 1 je Zelle):** stärkerer Prior, der bei großen CPTs die Schätzung zur Gleichverteilung zieht.

### 5.2 Wahl der ESS

Die ESS ist eine Annahme und muss berichtet werden. Für die **Struktursuche** mit BDeu ist das Ergebnis empfindlich (Silander et al. 2007; Steck 2008 (zu prüfen)); deshalb nutzen viele für die Suche BIC. Für die **Parameter** ist die Wirkung meist klein, sobald je Zelle mehr als einige Fälle vorliegen. Solide: Ergebnisse mit ESS ∈ {1, 5, 10} vergleichen.

### 5.3 Datenmenge je CPT-Zelle

Es gibt keine allgemein anerkannte Mindestzahl. Als Faustregel gilt in der Praxis: **mindestens etwa 5–10 Fälle je Elternkombination** für stabile Anteile; darunter dominiert der Prior. Wichtiger als eine Regel ist es, **die Verteilung der Fallzahlen je Zelle zu berichten** (Anteil leerer Zellen, Median, Zellen unter 5). Leere Zellen sind oft „strukturelle Nullen“ (Kombinationen, die im System nicht vorkommen); das ist für Vorhersagen harmlos, aber man sollte es wissen. Bei Simulationsdaten lässt sich das Problem durch **mehr Läufe** lösen, was bei echten Daten nicht geht.

### 5.4 Unsicherheit der Parameter

Ein Bayes-Netz liefert Punktwahrscheinlichkeiten. Die Unsicherheit der CPTs selbst (epistemisch) fehlt, wenn man sie nicht ausdrücklich mitführt. Wege: Bootstrap über die Lerndaten und Spannweite der Abfragen berichten; oder Dirichlet-Posterior ziehen (Uusitalo et al. 2015 (zu prüfen) für einen Überblick über Unsicherheitsmethoden in Umweltmodellen).

---

## 6 Validierung

### 6.1 Gütemaße

| Maß | Was es misst | Hinweis |
|---|---|---|
| **Brier-Score** (Brier 1950) | mittlerer quadrierter Fehler der Wahrscheinlichkeit | strikt proper; bei seltenen Ereignissen klein, auch wenn das Modell nichts kann |
| **Brier Skill Score** BSS = 1 − Brier/Brier_Referenz | Verbesserung gegenüber einer Referenz (meist Grundrate) | 0 = nicht besser als Grundrate; < 0 = schlechter |
| **Log-Score** (negative log. Wahrscheinlichkeit) | bestraft sichere Fehlurteile stark | strikt proper; empfindlich für 0/100 % |
| **AUC / ROC** (Hanley & McNeil 1982 (zu prüfen)) | Trennschärfe (Reihenfolge) | sagt **nichts** über Kalibrierung; allein nicht ausreichend |
| **Kalibrierung** | Stimmen 30 % Vorhersage mit 30 % Häufigkeit? | Zuverlässigkeitsdiagramm, am besten CORP-Methode (Dimitriadis, Gneiting & Jordan 2021); Murphy-Zerlegung des Brier in Zuverlässigkeit, Auflösung, Unsicherheit (Murphy 1973 (zu prüfen)) |
| Fehlerrate, Konfusionsmatrix | Klassifikation nach Schwelle | Marcot (2012) empfiehlt sie **zusätzlich**, nie allein |

Gneiting & Raftery (2007) begründen, warum nur **strikt propere** Bewertungsregeln (Brier, Log-Score) ehrliche Wahrscheinlichkeiten belohnen. Steyerberg et al. (2010) und Van Calster et al. (2019) fordern für Vorhersagemodelle immer **Trennschärfe und Kalibrierung zusammen**; Van Calster et al. nennen fehlende Kalibrierung die „Achillesferse“ der Vorhersagemodelle.

### 6.2 Testdesign

- **Getrennte Test-Daten**, nie dieselben wie zum Lernen (Hold-out).
- Besser: **k-fache Kreuzvalidierung**, bei kleinen Datensätzen wiederholt; Marcot (2012) empfiehlt k-fach ausdrücklich für BN.
- **Unsicherheit der Gütemaße angeben** (Bootstrap-Intervall über die Testfälle). Ohne Intervall kann man zwei Modelle mit BSS 0,59 und 0,60 nicht unterscheiden.
- **Alles im Lernschritt** (Diskretisierungsgrenzen, Struktursuche, ESS-Wahl) muss innerhalb jeder Falte wiederholt werden, sonst ist die Prüfung zu optimistisch.

### 6.3 Baselines

Ein Netz ist erst dann gut, wenn es eine einfache Alternative schlägt. Übliche Vergleiche:

1. **Grundrate** (Klimatologie): BSS = 0.
2. **Gesättigte Tabelle**: Häufigkeit direkt je Kombination der Eingänge. Bei voll beobachteten Eingängen ist sie das beste, was ein diskretes Modell erreichen kann, wenn genug Daten da sind. Ein BN kann **nur gleichziehen**, nicht besser werden. Sein Vorteil liegt woanders: bei **teilweise beobachteten** Eingängen, bei **Diagnose** (Rückwärtsschluss) und bei Erklärbarkeit.
3. **Logistische Regression** oder **naiver Bayes** auf denselben Eingängen.
4. **Netz von Hand** gegen **ergänztes/gelerntes Netz**.

### 6.4 Plausibilitätsprüfung

Neben Zahlen: Prüfen, ob Abfragen in Richtung und Größe plausibel sind („Verhaltensprüfung“, Pollino et al. 2007; Pitchforth & Mengersen 2013). Beispiel: Nimmt P(Kippen) zu, wenn die Kältewelle eintritt? Unplausible Richtungen sind ein Hinweis auf Konfundierung, falsche Diskretisierung oder fehlende Kanten.

---

## 7 Sensitivitätsanalyse

Zwei Arten, beide üblich (Chen & Pollino 2012; Pollino et al. 2007):

1. **Sensitivität gegenüber Befunden** („sensitivity to findings“): Wie viel Information trägt jeder Knoten über den Zielknoten? Maß: **Mutual Information** bzw. Entropiereduktion, Varianzreduktion. Zeigt, welche Beobachtungen im Lagebild am meisten bringen.
2. **Sensitivität gegenüber Parametern**: Wie ändert sich eine Abfrage, wenn eine CPT-Zahl variiert wird? Für einen Parameter ist die Abfrage eine gebrochen-lineare Funktion (Coupé & van der Gaag 2002 (zu prüfen); Chan & Darwiche 2002 (zu prüfen)), was Ein-Weg-Analysen billig macht.

Dazu kommen **Modellentscheidungen** als Sensitivität: andere Diskretisierung, andere ESS, andere Struktur (von Hand gegen gelernt), anderer Versuchsplan. Für die Simulationsseite gilt die ABM-Literatur zur globalen Sensitivitätsanalyse (Saltelli et al. 2008 (zu prüfen); ten Broeke, van Voorn & Ligtenberg 2016 ✓).

---

## 8 Lernen aus Simulationsdaten (BN als Meta-Modell eines ABM)

Ein BN, das aus ABM-Läufen gelernt wird, ist ein **Meta-Modell** (Surrogat, Emulator) im Sinne der Simulations-Versuchsplanung (Kleijnen 2015). Kocabas & Dragicevic (2013) koppeln BN und ABM für Landnutzung; ERIMap (Schneider et al. 2025) nutzt ein BN zur laufenden Verarbeitung von Beobachtungen im Einsatz. Besonderheiten gegenüber echten Daten:

| Punkt | Folge | Was solide ist |
|---|---|---|
| **Versuchsplan bestimmt die Wurzel-Priors.** | Diagnosen („Wie wahrscheinlich ist es kalt?“) hängen davon ab, wie oft der Plan Kälte zog. | Plan offenlegen. Für Anwendungen die Wurzelverteilungen durch realistische Priors **ersetzen**; das ist zulässig, weil die Kind-CPTs bedingt auf die Eltern geschätzt sind und die Wurzeln exogen gezogen wurden. |
| **Daten sind beliebig vermehrbar.** | Kleine CPT-Zellen sind kein Naturgesetz. | Läufe erhöhen, bis Zellen und Gütemaße stabil sind; Monte-Carlo-Fehler angeben. |
| **Perfektes Modell.** | Gelernt und geprüft wird an derselben Welt; echte Beobachtungen sind unschärfer. | Klar als „interne Validierung“ bezeichnen; Messfehler-Szenario ergänzen. |
| **Wahrheit bekannt.** | Man kann prüfen, ob das BN den Mechanismus richtig wiedergibt. | Strukturtest gegen den bekannten Mechanismus (siehe 3.3); BN-Vorhersage für benannte Szenarien gegen direkte ABM-Läufe vergleichen. |
| **ABM-Parameter fest.** | Die Unsicherheit der ABM-Parameter fehlt im BN. | Im Text sagen; optional unsichere Parameter als zusätzliche Wurzelknoten ziehen. |
| **Zeit wird zusammengefasst.** | 72 h werden zu einem Zustand. | Grenzen benennen oder DBN (Abschnitt 9). |

Für die Berichterstattung des ABM selbst gilt das ODD-Protokoll (Grimm et al. 2020 (zu prüfen)).

---

## 9 Dynamische Bayes-Netze und laufendes Bayes-Update

- Ein **dynamisches BN (DBN)** wiederholt eine Zeitscheibe und verbindet Knoten zur Zeit t mit Knoten zur Zeit t+1 (Dean & Kanazawa 1989 (zu prüfen); Murphy 2002 ✓). Annahmen: Markov-Eigenschaft erster Ordnung und **Stationarität** der Übergänge. Hidden-Markov-Modelle und Kalman-Filter sind Spezialfälle.
- Prüfung wie oben, aber **je Vorhersagehorizont** und mit **zeitlich gestaffelter** Kreuzvalidierung (keine Zufallsaufteilung von Stunden desselben Laufs, weil sie abhängig sind).
- Wenn die Likelihood eines Simulators nicht geschlossen vorliegt, ist die **synthetische Likelihood** üblich: Annahme einer Normalverteilung der Zusammenfassungsstatistiken, Mittel und Varianz aus Simulationen (Wood 2010 ✓; Bayes'sche Variante: Price, Drovandi, Lee & Nott 2018 ✓).
- Hängen die Beobachtungen über die Zeit zusammen, führt das naive Produkt der Likelihoods zu **zu schmalen** Posterioren. Ein gedämpfter Exponent auf die Likelihood („Power-Posterior“, „generalisiertes Bayes“) ist ein anerkannter Ausweg (Bissiri, Holmes & Walker 2016 ✓; Grünwald & van Ommen 2017 (zu prüfen)). Den Exponenten über die **Überdeckung der Intervalle** auf getrennten Läufen zu wählen, ist ein vertretbares, simulationsbasiertes Kalibrierverfahren.

---

## 10 Berichtsstandards

Für Bayes-Netze gibt es **keinen formalen Berichtsstandard** wie TRIPOD in der Medizin. De-facto-Standards sind:

- **Marcot et al. (2006)** ✓: Leitlinien für Aufbau und Aktualisierung, mit Schritten von Konzeptmodell bis Prüfung; Faustregeln zu Eltern und Zuständen.
- **Chen & Pollino (2012)** ✓: „Good practice“-Rahmen mit Liste, was berichtet werden soll (Ziel, Knoten, Diskretisierung, Parameterquelle, Evaluation).
- **Aguilera et al. (2011)** ✓: Überblick über BN in der Umweltmodellierung, inklusive hybrider/stetiger Netze und typischer Fehler.
- **Kjærulff & Madsen (2013)** ✓ (Lehrbuch, 2. Aufl.): Konstruktion, „divorcing“, Noisy-OR, Sensitivität, Fehlerquellen.
- **Marcot (2012)** ✓: Gütemaße und Unsicherheitsmaße speziell für BN.
- **Kaikkonen et al. (2021)** ✓ (Übersicht über BN in der Umweltrisikobewertung): zeigt, dass viele veröffentlichte Netze **gar nicht** validiert sind; das ist der Punkt, an dem ein Gutachter ansetzt.
- Für Vorhersagemodelle allgemein: **TRIPOD+AI** (Collins et al. 2024 (zu prüfen)) als Orientierung für Gütemaße und Validierung.

Mindestinhalt eines soliden BN-Berichts (aus den Quellen zusammengeführt): Zweck; Knotentabelle; Kantenliste mit Begründung; Herkunft der Struktur (Experte/gelernt/hybrid) mit Stabilität; Diskretisierung mit Grenzen und Fallzahlen; Schätzer und Prior; Fallzahl je CPT-Zelle; Testdesign; propere Gütemaße mit Intervall; Kalibrierung; Baselines; Sensitivität; Grenzen.

---

## 11 Anwendungen in Risiko, KRITIS und Katastrophenschutz

| Quelle | Thema | Bezug zu uns |
|---|---|---|
| Schneider, Halekotte, Comes, Lichte & Fiedrich (2025) ✓, *Reliability Engineering & System Safety* 255 | **ERIMap**: BN zur dynamischen Verarbeitung von Beobachtungen in der Einsatzlage | direkte Vorlage der Abteilung; unser 08/10 sind „inspiriert von“ |
| Di Giorgio & Liberati (2012) ✓, *IEEE Systems Journal* 6(3) | BN für Abhängigkeiten zwischen kritischen Infrastrukturen | Kaskade Strom → Mobilfunk → Warnung |
| Bensi, Der Kiureghian & Straub (2013) ✓, *RESS* 112 | effiziente BN-Modellierung von Infrastruktursystemen | Systemzuverlässigkeit, Ingenieurperspektive |
| Khakzad, Khan & Amyotte (2011) ✓, *RESS* 96(8) | Fehlerbaum gegen BN in der Anlagensicherheit | zeigt Ingenieuren den Mehrwert von BN gegenüber Fehlerbäumen |
| Weber, Medina-Oliva, Simon & Iung (2012) ✓, *Eng. Appl. of AI* 25(4) | Übersicht BN in Zuverlässigkeit, Risiko, Instandhaltung | Einordnung |
| Hosseini & Barker (2016) (zu prüfen), *Computers & Industrial Engineering* 93 | Resilienz von Infrastruktur (Häfen) mit BN | Resilienzbegriff mit BN |
| Fenton & Neil (2018) (zu prüfen), Lehrbuch *Risk Assessment and Decision Analysis with Bayesian Networks*, 2. Aufl. | Risikoanalyse mit BN | Lehrbuch für den Risikoteil |
| Kocabas & Dragicevic (2013) ✓, *J. Geographical Systems* 15(4) | BN gekoppelt mit ABM | methodisch nächster Verwandter zu 10 |

---

## 12 Abgleich mit unserem Projekt

Gelesen: `10_bayes_netz.py` (Stand mit BIC-Ergänzung), `08_lagebild_bayes.py` (Stand mit Beobachtung Supermarkt + Anlaufstelle), `ergebnisse/bayes_netz_*`, `ergebnisse/lagebild_*`, Befunde S6 und S13 in `report/statistik_pruefung.md`. **Wichtig:** Die neuen Kennzahlen stammen aus dem **Rauchtest** (17:43, 400 Läufe, davon 200 zum Lernen). Die Dateien ohne `_rauchtest` sind von 16:01 und gehören zum alten Netz. Alle Zahlen unten sind daher vorläufig, bis der Volllauf nach Nachtrag 10 vorliegt.

### 12.1 Was bereits der Literatur entspricht

| Punkt | Umsetzung in 10 bzw. 08 | Literatur |
|---|---|---|
| Hybride Struktur | Expertenstruktur als Pflicht, BIC-Hill-Climbing nur für **zusätzliche** Kanten, nur von früheren in spätere Schichten | Heckerman et al. 1995; Scutari & Denis 2021 |
| Bayes-Schätzer statt MLE | BDeu, ESS = 5, keine 0/100 % | Heckerman et al. 1995 |
| Diskretisierung ohne Datenleck | alle Terzil-/Mediangrenzen nur aus den Lern-Läufen | Abschnitt 4, Regel 1 |
| Getrennte Testdaten | jeder zweite Lauf zurückgehalten | Marcot 2012 |
| Propere Gütemaße + Baselines | Brier, BSS, Log-Score, AUC; Vergleich mit Netz von Hand, Tabelle direkt, Grundrate (Befund S6 damit umgesetzt) | Gneiting & Raftery 2007; Steyerberg et al. 2010 |
| Wurzel-Priors offen gelegt | 50 % je Schalter, θ gleichverteilt, im Kopf begründet | Abschnitt 8 |
| Grenzen benannt | statisch, Diskretisierung, perfektes Modell | Chen & Pollino 2012 |
| 08: Beobachtungskanal | auf Supermarkt + Anlaufstelle umgestellt (Befund S13) | – |
| 08: Gütemaße | BSS und Log-Score jetzt berichtet (S13) | Gneiting & Raftery 2007 |
| 08: Temperierung | τ über Intervall-Überdeckung auf eigenen Abstimmungs-Läufen gewählt, AR(1)-Begründung | Bissiri et al. 2016; Abschnitt 9 |
| 08: Synthetische Likelihood | Wood 2010 ist **geprüft** (Nature 466, 1102–1104, DOI 10.1038/nature09319); der Hinweis „Quelle zu prüfen“ kann entfallen | Wood 2010 ✓ |

### 12.2 Befunde aus dem Rauchtest (zum Nachprüfen im Volllauf)

**Vorwärtsvorhersage „Anlaufstelle gekippt“** (`bayes_netz_kalibrierung_rauchtest.csv`, Grundrate ≈ 0,6 im Rauchtest):

| Modell | Brier | BSS | Log-Score | AUC |
|---|---|---|---|---|
| Netz ergänzt | 0,099 | 0,59 | 0,297 | 0,945 |
| Netz von Hand | 0,147 | 0,40 | 0,442 | 0,876 |
| Tabelle direkt | 0,098 | 0,60 | 0,360 | 0,966 |
| Grundrate | 0,244 | 0 | 0,681 | 0,5 |

Deutung: Die BIC-Ergänzung hat **eine** Kante gefunden (`Vorsorge → Anlaufstelle_gekippt`, `bayes_netz_neue_kanten_rauchtest.csv`) und damit den Abstand zur Tabelle geschlossen. Das bestätigt S6: Das Netz von Hand verletzte eine Unabhängigkeitsannahme. Die vier in S6 vermuteten Kanten (Mobilfunk/Wasser/Notstrom/Vorsorge → Nachfrage Anlaufstelle) wurden **nicht** einzeln gefunden; die BIC-Suche hat stattdessen den direkten Weg Vorsorge → Kippen gewählt. Mit 200 Lern-Läufen ist die BIC-Strafe hoch; im Volllauf (1200) können weitere Kanten hinzukommen.

**Diagnose** (`bayes_netz_diagnose`/`kalibrierung_rauchtest.csv`):

| Ursache | BSS | AUC | Bewertung |
|---|---|---|---|
| keine BBK-Vorsorge | 0,998 | 1,00 | **trivial**: „Not zuhause = gering“ kommt nur mit BBK-Vorsorge vor (in den Lern-Läufen 98 von 98), siehe 12.3 Punkt 3 |
| Notstrom wenig | 0,78 | 1,00 | gut |
| Ansteckung hoch | 0,27 | 0,80 | brauchbar |
| Mobilfunk gestuft | 0,08 | 0,62 | schwach, wie in S6 erwartet |
| Wasser fällt aus | −0,004 | 0,50 | **keine Information** |
| Kältewelle | **−0,09** | **0,42** | **schlechter als die Grundrate** |

### 12.3 Was ein Gutachter angreifen würde, und was solide wäre

Sortiert nach Gewicht. Keine dieser Änderungen ist umgesetzt; der Leitfaden schlägt sie nur vor (08 und 10 gehören einem anderen Thread).

1. **Diagnose „Kältewelle“ ist schlechter als Raten (BSS < 0, AUC < 0,5).** Das darf nicht unkommentiert in der Grafik stehen. Mögliche Gründe: Die Folgen der Kälte werden nach der Diskretisierung kaum sichtbar, oder die Struktur leitet sie falsch. Solide: im Volllauf prüfen; bleibt es so, im Bericht schreiben „aus den beobachteten Folgen nicht erkennbar“ und die Kälte-Zeile in der Diagnose nur mit diesem Hinweis zeigen. Ein Bootstrap-Intervall für den BSS zeigt, ob der negative Wert überhaupt von 0 verschieden ist.

2. **Wasser hat im Netz keine Wirkung.** Vorwärts ist „Wasser bleibt“ in allen vier Spalten identisch mit S1, in der Diagnose BSS ≈ 0. In den Lern-Läufen ist „Not zuhause = hoch“ bei Wasserausfall 69 %, ohne 61 %, also ein kleiner Unterschied, der nach Terzilen und mit BDeu fast verschwindet. Entweder ist der Effekt im ABM klein (dann ist das ein Befund), oder die Diskretisierung frisst ihn. Solide: Wirkung von Wasser direkt im ABM (stetige Größe, Differenz mit Intervall) zeigen und mit dem Netz vergleichen.

3. **Diskretisierung von „Not zuhause“.** Terzile an einer Punktmasse (alle BBK-Läufe haben 0) machen die Stufe „gering“ zu einem Synonym für „BBK-Vorsorge“. Damit ist eine Diagnose-Zeile tautologisch, und „mittel/hoch“ trennen nur noch innerhalb der Nicht-BBK-Läufe. Solide: fachliche Grenzen (z. B. 0; bis 10 %; über 10 % der Haushalte) oder Terzile nur über die Werte > 0, und die Fallzahl je Stufe berichten.

4. **Zu viele Eltern erlaubt.** `MAX_ELTERN = 6` heißt bei dreistufigen Eltern bis zu 729 Elternkombinationen. Schon heute hat `Laeden_ueberlastet` 54 Kombinationen (108 freie Parameter); im Rauchtest sind davon 37 leer und 42 unter 5 Fällen. Die vier Nachfrage-Knoten haben je 36 Kombinationen mit Median 4 Fällen. Im Volllauf (6-mal mehr Lern-Läufe) wird das besser, aber nach den Faustregeln (Marcot et al. 2006) sind höchstens drei bis vier Eltern ratsam. Solide: `MAX_ELTERN` auf 4 senken oder die drei Läden-Nachfragen zu einem Zwischenknoten „Nachfrage Läden“ zusammenfassen (divorcing); Fallzahl je CPT-Zelle als Tabelle berichten.

5. **Nur eine Aufteilung, keine Intervalle.** Netz ergänzt (BSS 0,59) und Tabelle (0,60) sind ohne Intervall nicht unterscheidbar. Solide: 5- oder 10-fache Kreuzvalidierung, die Diskretisierung **und** die BIC-Suche in jeder Falte wiederholt; Bootstrap-Intervall für Brier, BSS und Log-Score. Kosten: nur Rechenzeit, die Läufe liegen schon vor.

6. **Gelernte Kanten ohne Stabilität.** Eine Kante aus einer einzigen Suche ist ein Zufallsbefund, bis sie wiederholt auftaucht. Solide: BIC-Suche auf z. B. 100 Bootstrap-Stichproben, Kanten mit Häufigkeit berichten (Friedman et al. 1999; Scutari & Nagarajan 2013); nur Kanten über einer Schwelle aufnehmen.

7. **Keine Tests der gesetzten Unabhängigkeiten.** Die Expertenkanten sind Pflicht und werden nie in Frage gestellt. Solide: Für die wichtigsten fehlenden Kanten die bedingte Unabhängigkeit testen, z. B. `Anlaufstelle_gekippt ⊥ Mobilfunk | Nachfrage_anlaufstelle, Ansteckung, Vorsorge` und `Nachfrage_anlaufstelle ⊥ Wasser | Warnung, Not_zuhause, Ansteckung, Kaelte` (pgmpy hat dafür χ²-Tests). Effektgröße (bedingte Mutual Information) mit angeben, weil bei vielen Läufen alles „signifikant“ wird.

8. **Vorwärts-Tabelle nicht gegen direkte ABM-Läufe geprüft.** Die Werte „P(gekippt | S1) = 0,97“ usw. sind Netzabfragen. Weil das ABM verfügbar ist, lässt sich jede benannte Zeile direkt prüfen: S1, S2, S3, S4, S7 je z. B. 100 Läufe, Häufigkeit mit Wilson-Intervall neben die Netzvorhersage stellen. Das ist die überzeugendste Validierung für einen Ingenieur. Achtung: In S4 setzt das Netz nur die Stufe „Ansteckung hoch“ (θ zwischen 1,75 und 3), das ABM-Szenario S4 hat θ = 2. Das muss in der Tabelle stehen.

9. **Rolle des Netzes klarstellen.** Die gesättigte Tabelle ist bei vollständig beobachteten Ursachen gleich gut. Das Netz lohnt sich, wenn nur **Teile** der Lage bekannt sind und für die **Diagnose**. Diese Begründung gehört in den Bericht, sonst fragt der Gutachter, wozu das Netz gut ist. Solide: zusätzlich einen Test mit **teilweiser Evidenz** (z. B. nur Mobilfunk und Kälte bekannt), wo die Tabelle dünn wird.

10. **Versuchsplan-Priors bei der Diagnose.** Die Diagnose-Wahrscheinlichkeiten gelten für 50 %-Wurzeln und θ gleichverteilt 0,3–3. In 08 ist der Prior für θ log-normal (Median 1). Beide Skripte meinen also mit „wie wahrscheinlich ist hohe Ansteckung“ etwas anderes. Solide: im Bericht sagen; optional in 10 die Wurzel-CPT von θ durch den Prior aus 08 ersetzen (zulässig, siehe Abschnitt 8) und beide Varianten zeigen.

11. **Parameterunsicherheit fehlt.** Die Netzabfragen sind Punktwerte. Solide: Bootstrap der CPTs (z. B. 200 Wiederholungen) und 90-%-Spanne je Vorwärts- und Diagnose-Zeile.

12. **ESS-Sensitivität fehlt.** ESS = 5 ist begründet, aber nicht geprüft. Solide: ESS 1, 5, 10 vergleichen (ein Satz im Bericht genügt, wenn sich nichts ändert).

**Für 08 (Bayes-Update auf dem Gitter):**

13. **Begriff.** 08 ist kein Bayes-Netz, sondern ein Bayes-Update eines einzelnen Parameters mit synthetischer Likelihood. Im Text so bezeichnen; „ERIMap-inspiriert“ bleibt richtig, weil ERIMap Beobachtungen laufend verarbeitet.

14. **Überdeckung schwankt über die Zeit.** Im Rauchtest (20 Prüfläufe) liegt die Überdeckung des 90-%-Intervalls in den Stunden 13–24 bei 0,65–0,70, später bei 0,85–0,90. Mit 20 Läufen ist der Monte-Carlo-Fehler etwa ±0,07, also noch nicht beweiskräftig. Solide: im Volllauf (100 Prüfläufe) Überdeckung je Stunde **mit Binomial-Intervall** zeigen; liegt sie in einer Phase deutlich unter 0,9, τ zeitabhängig wählen oder die Phase im Text benennen.

15. **τ_AR1 gegen gewähltes τ.** Im Rauchtest ist ρ = 0,06, also τ_AR1 = 0,88, gewählt wurde τ = 0,45. Die AR(1)-Begründung erklärt das gewählte τ dann nicht. Das passt zum Kommentar im Code (24-h-Wellen, längere Abhängigkeit), sollte aber im Bericht stehen, damit es nicht wie ein Widerspruch aussieht.

16. **Log-Score zeitweise schlechter als der Prior.** In den Stunden 14–26 ist der Log-Score der 12-h-Vorhersage mit Lagemeldungen etwas schlechter (≈ 0,36–0,40) als nur mit Prior (≈ 0,33). Das spricht für leicht überzogene Sicherheit früh in der Lage (passt zu Punkt 14). Gesamt-BSS 0,32 ist positiv. Solide: im Volllauf prüfen und berichten; Gesamt-BSS mit Intervall.

17. **Stunden ohne Ereignis.** Für viele Stunden ist der Brier 0 mit und ohne Lagemeldungen, weil im Fenster kein Kippen möglich ist. Ein Skill Score je Stunde ist dort nicht definiert. Solide: nur Stunden auswerten, in denen die Grundrate im Fenster zwischen etwa 5 % und 95 % liegt, und das so sagen.

18. **Perfektes Modell.** Ist im Kopf korrekt benannt. Ergänzend: ein Prüflauf mit **fehlspezifiziertem** Datenmodell (z. B. andere Kapazität der Anlaufstelle als im Ensemble) würde zeigen, wie robust das Update ist.

### 12.4 Vorschlag für die Formulierung im Bericht

> „Die Struktur des Bayes-Netzes wurde aus dem bekannten Mechanismus des Simulationsmodells abgeleitet und mit einer BIC-Suche auf den Lern-Läufen auf fehlende Kanten geprüft (Vorgaben: kausale Schichtung, höchstens k Eltern). Die bedingten Wahrscheinlichkeiten wurden mit einem Dirichlet-Prior (BDeu, ESS = 5) geschätzt. Geprüft wurde auf zurückgehaltenen Läufen mit Brier Skill Score, Log-Score, AUC und Kalibrierungsdiagramm, im Vergleich zu Grundrate, gesättigter Tabelle und Netz ohne Ergänzung. Alle Daten sind simuliert; die Prüfung ist eine interne Validierung im perfekten Modell.“

---

## 13 Checkliste

Abhaken für jedes Bayes-Netz (und für 08 sinngemäß). In Klammern: Stand im Projekt nach Rauchtest; ✔ erfüllt, ◐ teilweise, ✘ offen.

**Zweck und Knoten**
- [ ] Zweck, Zielknoten und Nutzer in einem Absatz beschrieben (✔)
- [ ] Knotentabelle: Definition, Einheit, Zustände, Herkunft (◐ im Code-Kopf, nicht als Tabelle)

**Struktur**
- [ ] Jede Kante fachlich begründet (✔ Kommentare in `KANTEN`)
- [ ] Verbote/Schichtung vorgegeben (✔)
- [ ] Datengestützte Prüfung auf fehlende Kanten (✔ BIC)
- [ ] Stabilität gelernter Kanten per Bootstrap (✘)
- [ ] Wichtigste behauptete Unabhängigkeiten getestet (✘)
- [ ] Höchstens 3–4 Eltern oder begründete Ausnahme (✘ `MAX_ELTERN = 6`)
- [ ] Kausalaussagen auf „im Simulationsmodell“ begrenzt (◐)

**Diskretisierung**
- [ ] Grenzen nur aus Lerndaten (✔)
- [ ] Fallzahl je Stufe berichtet, keine Punktmassen-Artefakte (✘ „Not zuhause“)
- [ ] Zweite Diskretisierung als Sensitivität (✘)

**Parameter**
- [ ] Bayes-Schätzer mit angegebenem Prior (✔ BDeu, ESS 5)
- [ ] ESS-Sensitivität (✘)
- [ ] Fallzahl je CPT-Zelle berichtet (✘)
- [ ] Unsicherheit der Abfragen (Bootstrap-Spanne) (✘)

**Validierung**
- [ ] Getrennte Testdaten (✔ Hold-out)
- [ ] Kreuzvalidierung mit Wiederholung aller Lernschritte je Falte (✘)
- [ ] Propere Maße: Brier, BSS, Log-Score (✔)
- [ ] AUC nur zusätzlich (✔)
- [ ] Kalibrierungsdiagramm (✔ Grafik vorhanden)
- [ ] Intervalle für alle Gütemaße (✘)
- [ ] Baselines: Grundrate, gesättigte Tabelle, Netz von Hand (✔)
- [ ] Negative oder nahe 0 liegende Skill Scores offen berichtet und gedeutet (✘ Kälte, Wasser)
- [ ] Triviale Diagnosen erkannt (✘ BBK-Vorsorge)
- [ ] Benannte Szenarien gegen direkte ABM-Läufe geprüft (✘)
- [ ] Test mit teilweiser Evidenz (✘)

**Sensitivität**
- [ ] Mutual Information der Beobachtungsknoten zum Zielknoten (✘)
- [ ] Ein-Weg-Sensitivität wichtiger CPT-Einträge oder Bootstrap (✘)

**Simulationsdaten**
- [ ] Versuchsplan und Wurzel-Priors offengelegt (✔)
- [ ] Priors zwischen 08 und 10 abgeglichen oder Unterschied erklärt (✘)
- [ ] Monte-Carlo-Fehler / Zahl der Läufe begründet (◐)
- [ ] „Perfektes Modell“ als Grenze genannt (✔)
- [ ] Ergebnisse aus dem Volllauf nach dem letzten ABM-Stand (✘ derzeit Rauchtest bzw. 16:01)

**Zeit (08)**
- [ ] Überdeckung je Stunde mit Binomial-Intervall (◐)
- [ ] Wahl von τ begründet und Abweichung von τ_AR1 erklärt (◐)
- [ ] Skill nur in Stunden mit informativer Grundrate (✘)
- [ ] Begriff „Bayes-Update“, nicht „Bayes-Netz“ (◐)

**Bericht**
- [ ] Mindestinhalt nach Abschnitt 10 (◐)
- [ ] Nur geprüfte Quellen, „inspiriert von“ für ERIMap/PreKris (✔)

---

## 14 Quellen

✓ = Angaben geprüft (Crossref, Verlag, Repositorium); (zu prüfen) = aus Fachkenntnis, nicht einzeln geprüft.

**Leitlinien und Übersichten**
- Aguilera, P. A., Fernández, A., Fernández, R., Rumí, R., & Salmerón, A. (2011). Bayesian networks in environmental modelling. *Environmental Modelling & Software, 26*(12), 1376–1388. https://doi.org/10.1016/j.envsoft.2011.06.004 ✓
- Chen, S. H., & Pollino, C. A. (2012). Good practice in Bayesian network modelling. *Environmental Modelling & Software, 37*, 134–145. https://doi.org/10.1016/j.envsoft.2012.03.012 ✓
- Kaikkonen, L., Parviainen, T., Rahikainen, M., Uusitalo, L., & Lehikoinen, A. (2021). Bayesian networks in environmental risk assessment: A review. *Integrated Environmental Assessment and Management, 17*(1), 62–78. https://doi.org/10.1002/ieam.4332 ✓ (Titel und Zeitschrift geprüft über PubMed Central PMC7821106; Autorenliste und Seiten zu prüfen)
- Kjærulff, U. B., & Madsen, A. L. (2013). *Bayesian networks and influence diagrams: A guide to construction and analysis* (2. Aufl.). Springer. https://doi.org/10.1007/978-1-4614-5104-4 ✓ (DOI zu prüfen)
- Marcot, B. G. (2012). Metrics for evaluating performance and uncertainty of Bayesian network models. *Ecological Modelling, 230*, 50–62. https://doi.org/10.1016/j.ecolmodel.2012.01.013 ✓
- Marcot, B. G., Steventon, J. D., Sutherland, G. D., & McCann, R. K. (2006). Guidelines for developing and updating Bayesian belief networks applied to ecological modeling and conservation. *Canadian Journal of Forest Research, 36*(12), 3063–3074. https://doi.org/10.1139/x06-135 ✓
- Pitchforth, J., & Mengersen, K. (2013). A proposed validation framework for expert elicited Bayesian networks. *Expert Systems with Applications, 40*(1), 162–167. https://doi.org/10.1016/j.eswa.2012.07.026 ✓ (Titel und Autoren geprüft; Band/Seiten zu prüfen)
- Pollino, C. A., Woodberry, O., Nicholson, A., Korb, K., & Hart, B. T. (2007). Parameterisation and evaluation of a Bayesian network for use in an ecological risk assessment. *Environmental Modelling & Software, 22*(8), 1140–1152. https://doi.org/10.1016/j.envsoft.2006.03.006 ✓
- Uusitalo, L. (2007). Advantages and challenges of Bayesian networks in environmental modelling. *Ecological Modelling, 203*(3–4), 312–318. https://doi.org/10.1016/j.ecolmodel.2006.11.033 ✓

**Grundlagen, Struktur, Parameter**
- Ankan, A., & Textor, J. (2024). pgmpy: A Python toolkit for Bayesian networks. *Journal of Machine Learning Research, 25*(265), 1–8. https://jmlr.org/papers/v25/23-0487.html ✓ (Artikelnummer zu prüfen)
- Ankan, A., Wortel, I. M. N., & Textor, J. (2021). Testing graphical causal models using the R package “dagitty”. *Current Protocols, 1*(2), e45. https://doi.org/10.1002/cpz1.45 (zu prüfen)
- Colombo, D., & Maathuis, M. H. (2014). Order-independent constraint-based causal structure learning. *Journal of Machine Learning Research, 15*, 3741–3782. (zu prüfen)
- Friedman, N., Goldszmidt, M., & Wyner, A. (1999). Data analysis with Bayesian networks: A bootstrap approach. In *Proceedings of the 15th Conference on Uncertainty in Artificial Intelligence (UAI)*. https://arxiv.org/abs/1301.6695 ✓
- Heckerman, D., Geiger, D., & Chickering, D. M. (1995). Learning Bayesian networks: The combination of knowledge and statistical data. *Machine Learning, 20*, 197–243. https://doi.org/10.1007/BF00994016 (zu prüfen)
- Koller, D., & Friedman, N. (2009). *Probabilistic graphical models: Principles and techniques*. MIT Press. (zu prüfen)
- Oniśko, A., Druzdzel, M. J., & Wasyluk, H. (2001). Learning Bayesian network parameters from small data sets: Application of Noisy-OR gates. *International Journal of Approximate Reasoning, 27*(2), 165–182. https://doi.org/10.1016/S0888-613X(01)00039-1 (zu prüfen)
- Pearl, J. (1988). *Probabilistic reasoning in intelligent systems*. Morgan Kaufmann. (zu prüfen)
- Pearl, J. (2009). *Causality: Models, reasoning, and inference* (2. Aufl.). Cambridge University Press. https://doi.org/10.1017/CBO9780511803161 (zu prüfen)
- Scutari, M. (2010). Learning Bayesian networks with the bnlearn R package. *Journal of Statistical Software, 35*(3), 1–22. https://doi.org/10.18637/jss.v035.i03 (zu prüfen)
- Scutari, M., & Denis, J.-B. (2021). *Bayesian networks with examples in R* (2. Aufl.). Chapman & Hall/CRC. (zu prüfen)
- Scutari, M., & Nagarajan, R. (2013). Identifying significant edges in graphical models of molecular networks. *Artificial Intelligence in Medicine, 57*(3), 207–217. https://doi.org/10.1016/j.artmed.2012.12.006 ✓
- Silander, T., Kontkanen, P., & Myllymäki, P. (2007). On sensitivity of the MAP Bayesian network structure to the equivalent sample size parameter. In *Proceedings of UAI 2007*. https://arxiv.org/abs/1206.5293 ✓
- Spirtes, P., Glymour, C., & Scheines, R. (2000). *Causation, prediction, and search* (2. Aufl.). MIT Press. (zu prüfen)
- Steck, H. (2008). Learning the Bayesian network structure: Dirichlet prior vs data. In *Proceedings of UAI 2008*. (zu prüfen)
- Verma, T., & Pearl, J. (1990). Equivalence and synthesis of causal models. In *Proceedings of UAI 1990*. (zu prüfen)

**Diskretisierung**
- Beuzen, T., Marshall, L., & Splinter, K. D. (2018). A comparison of methods for discretizing continuous variables in Bayesian networks. *Environmental Modelling & Software, 108*, 61–66. https://doi.org/10.1016/j.envsoft.2018.07.007 ✓
- Fayyad, U. M., & Irani, K. B. (1993). Multi-interval discretization of continuous-valued attributes for classification learning. In *Proceedings of IJCAI-93*, 1022–1027. (zu prüfen)
- Friedman, N., & Goldszmidt, M. (1996). Discretizing continuous attributes while learning Bayesian networks. In *Proceedings of ICML 1996*. (zu prüfen)
- Nojavan A., F., Qian, S. S., & Stow, C. A. (2017). Comparative analysis of discretization methods in Bayesian networks. *Environmental Modelling & Software, 87*, 64–71. https://doi.org/10.1016/j.envsoft.2016.10.007 ✓

**Validierung und Gütemaße**
- Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review, 78*(1), 1–3. https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2 (zu prüfen)
- Collins, G. S., et al. (2024). TRIPOD+AI statement: Updated guidance for reporting clinical prediction models that use regression or machine learning methods. *BMJ, 385*, e078378. https://doi.org/10.1136/bmj-2023-078378 (zu prüfen)
- Dimitriadis, T., Gneiting, T., & Jordan, A. I. (2021). Stable reliability diagrams for probabilistic classifiers. *PNAS, 118*(8), e2016191118. https://doi.org/10.1073/pnas.2016191118 ✓
- Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association, 102*(477), 359–378. https://doi.org/10.1198/016214506000001437 (zu prüfen)
- Hanley, J. A., & McNeil, B. J. (1982). The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology, 143*(1), 29–36. https://doi.org/10.1148/radiology.143.1.7063747 (zu prüfen)
- Murphy, A. H. (1973). A new vector partition of the probability score. *Journal of Applied Meteorology, 12*(4), 595–600. (zu prüfen)
- Steyerberg, E. W., Vickers, A. J., Cook, N. R., et al. (2010). Assessing the performance of prediction models: A framework for traditional and novel measures. *Epidemiology, 21*(1), 128–138. https://doi.org/10.1097/EDE.0b013e3181c30fb2 (zu prüfen)
- Van Calster, B., McLernon, D. J., van Smeden, M., Wynants, L., & Steyerberg, E. W. (2019). Calibration: the Achilles heel of predictive analytics. *BMC Medicine, 17*, 230. https://doi.org/10.1186/s12916-019-1466-7 (zu prüfen)

**Sensitivität**
- Chan, H., & Darwiche, A. (2002). When do numbers really matter? *Journal of Artificial Intelligence Research, 17*, 265–287. https://doi.org/10.1613/jair.967 (zu prüfen)
- Coupé, V. M. H., & van der Gaag, L. C. (2002). Properties of sensitivity analysis of Bayesian belief networks. *Annals of Mathematics and Artificial Intelligence, 36*(4), 323–356. https://doi.org/10.1023/A:1016398407857 (Titel existiert; Band/DOI zu prüfen)
- Saltelli, A., Ratto, M., Andres, T., et al. (2008). *Global sensitivity analysis: The primer*. Wiley. (zu prüfen)
- ten Broeke, G., van Voorn, G., & Ligtenberg, A. (2016). Which sensitivity analysis method should I use for my agent-based model? *Journal of Artificial Societies and Social Simulation, 19*(1), 5. https://www.jasss.org/19/1/5.html ✓
- Uusitalo, L., Lehikoinen, A., Helle, I., & Myrberg, K. (2015). An overview of methods to evaluate uncertainty of deterministic models in decision support. *Environmental Modelling & Software, 63*, 24–31. https://doi.org/10.1016/j.envsoft.2014.09.017 (zu prüfen)

**Simulation, Meta-Modell, Zeit, Bayes-Update**
- Bissiri, P. G., Holmes, C. C., & Walker, S. G. (2016). A general framework for updating belief distributions. *Journal of the Royal Statistical Society: Series B, 78*(5), 1103–1130. https://doi.org/10.1111/rssb.12158 ✓ (Titel und Autoren geprüft über PMC5082587; Seiten zu prüfen)
- Dean, T., & Kanazawa, K. (1989). A model for reasoning about persistence and causation. *Computational Intelligence, 5*(2), 142–150. (zu prüfen)
- Grimm, V., Railsback, S. F., Vincenot, C. E., et al. (2020). The ODD protocol for describing agent-based and other simulation models: A second update to improve clarity, replication, and structural realism. *JASSS, 23*(2), 7. https://doi.org/10.18564/jasss.4259 (zu prüfen)
- Grünwald, P., & van Ommen, T. (2017). Inconsistency of Bayesian inference for misspecified linear models, and a proposal for repairing it. *Bayesian Analysis, 12*(4), 1069–1103. https://doi.org/10.1214/17-BA1085 (zu prüfen)
- Kleijnen, J. P. C. (2015). *Design and analysis of simulation experiments* (2. Aufl.). Springer. https://doi.org/10.1007/978-3-319-18087-8 (zu prüfen)
- Kocabas, V., & Dragicevic, S. (2013). Bayesian networks and agent-based modeling approach for urban land-use and population density change: A BNAS model. *Journal of Geographical Systems, 15*(4), 403–426. https://doi.org/10.1007/s10109-012-0171-2 ✓
- Murphy, K. P. (2002). *Dynamic Bayesian networks: Representation, inference and learning* (Dissertation). University of California, Berkeley. https://www2.eecs.berkeley.edu/Pubs/TechRpts/2002/8174.html ✓
- Price, L. F., Drovandi, C. C., Lee, A., & Nott, D. J. (2018). Bayesian synthetic likelihood. *Journal of Computational and Graphical Statistics, 27*(1), 1–11. https://doi.org/10.1080/10618600.2017.1302882 ✓ (Existenz geprüft über Repositorien Warwick/Bristol; DOI zu prüfen)
- Wood, S. N. (2010). Statistical inference for noisy nonlinear ecological dynamic systems. *Nature, 466*(7310), 1102–1104. https://doi.org/10.1038/nature09319 ✓

**Risiko, KRITIS, Katastrophenschutz**
- Bensi, M., Der Kiureghian, A., & Straub, D. (2013). Efficient Bayesian network modeling of systems. *Reliability Engineering & System Safety, 112*, 200–213. https://doi.org/10.1016/j.ress.2012.11.016 ✓ (Band/Seiten über RePEc geprüft; DOI zu prüfen)
- Di Giorgio, A., & Liberati, F. (2012). A Bayesian network-based approach to the critical infrastructure interdependencies analysis. *IEEE Systems Journal, 6*(3), 510–519. https://doi.org/10.1109/JSYST.2012.2190695 ✓
- Fenton, N., & Neil, M. (2018). *Risk assessment and decision analysis with Bayesian networks* (2. Aufl.). CRC Press. (zu prüfen)
- Hosseini, S., & Barker, K. (2016). Modeling infrastructure resilience using Bayesian networks: A case study of inland waterway ports. *Computers & Industrial Engineering, 93*, 252–266. https://doi.org/10.1016/j.cie.2016.01.007 (zu prüfen)
- Khakzad, N., Khan, F., & Amyotte, P. (2011). Safety analysis in process facilities: Comparison of fault tree and Bayesian network approaches. *Reliability Engineering & System Safety, 96*(8), 925–932. https://doi.org/10.1016/j.ress.2011.03.012 ✓ (Band/Seiten über RePEc geprüft; DOI zu prüfen)
- Schneider, M., Halekotte, L., Comes, T., Lichte, D., & Fiedrich, F. (2025). Emergency Response Inference Mapping (ERIMap): A Bayesian network-based method for dynamic observation processing. *Reliability Engineering & System Safety, 255*, 110640. https://doi.org/10.1016/j.ress.2024.110640 ✓ (Artikelnummer aus der DOI abgeleitet; Preprint: https://arxiv.org/abs/2403.06716)
- Weber, P., Medina-Oliva, G., Simon, C., & Iung, B. (2012). Overview on Bayesian networks applications for dependability, risk analysis and maintenance areas. *Engineering Applications of Artificial Intelligence, 25*(4), 671–682. https://doi.org/10.1016/j.engappai.2010.06.002 ✓ (Existenz über dblp/HAL geprüft; DOI/Seiten zu prüfen)

---

*Alle Projektzahlen in Abschnitt 12 stammen aus simulierten Daten (Rauchtest, 17:43). Sie zeigen, wo die Methode solide ist und wo nicht, nicht wie sich echte Menschen oder Infrastrukturen verhalten.*
