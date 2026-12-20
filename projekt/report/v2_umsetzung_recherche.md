# Version 2 richtig umsetzen: Recherche zu Netzwerk, Typen, Heterogenität, Validierung und Items

**Stand:** 17.12.2026, ca. 23:15 Uhr · **Status:** Recherche, kein Code und kein Fragebogen geändert
**Bezug:** ergänzt `report/plan_v2_profile_netzwerk.md`. Wo sich beide widersprechen, gilt die Empfehlung hier (Abschnitt 7).

**Zu den Quellen:** Jede Angabe mit DOI wurde am 17.12.2026 über die Crossref-Metadaten oder die Verlagsseite abgeglichen (Titel, Autorinnen und Autoren, Jahr, Band). Gelesen habe ich meist nur Abstract und Metadaten, Volltexte nur dort, wo es dabei steht. Angaben ohne DOI oder mit **„DOI nicht bestätigt“** sind ausdrücklich so markiert. Zahlen, die ich nicht selbst gesehen habe, stehen nicht im Text.

**Fund beim Prüfen:** Ein naheliegendes Methodenpapier (Jiang, Crooks, Kavak, Burger & Kennedy 2022, *Computational Urban Science* 2, 7, „A method to create a synthetic population with social networks for geographically-explicit agent-based models“, doi:10.1007/s43762-022-00034-1) ist laut Verlagsseite **zurückgezogen (retracted)**. Es darf nicht zitiert werden.

---

## 0. Kurzfassung und Empfehlung

1. **Netz:** Für jetzt ein **parametrisches, räumlich-homophiles Mehrschichtennetz** (Haushalt, Nachbarschaft, Familie, Bekannte), wie es Guarino et al. (2021) für italienische Städte aus öffentlichen Daten bauen. Sobald echte Befragte ihr Ego-Netz angeben, wird das Netz **aus diesen Daten geschätzt** (ERGM aus egozentrischen Stichproben, Krivitsky & Morris 2017; Smith 2012). Damit wird die Netzgröße eine Messgröße statt einer Annahme.
2. **Typen:** Zwei Ebenen trennen:
   - **Soziodemografische Typen per LCA** auf der synthetischen Bevölkerung, also auf echten Zensus- und Campus-File-Strukturen. Die Verhaltensunterschiede je Typ werden aus der Literatur belegt (Tabelle 2.3).
   - **PMT-Profile per LPA** bleiben vorerst nur ein **Methodentest mit Nulltest**, solange es keine echten Befragungsdaten gibt.
3. **Heterogenität:** Hierarchisch-bayesianisch (PyMC) nach dem Bayesian Workflow: Prior-Prüfung, Konvergenz (R̂ nach Vehtari et al. 2021), Parameter- und Modell-Recovery (Wilson & Collins 2019) und Simulation-Based Calibration (Talts et al. 2018; Modrák et al. 2025). Im ABM wird je Lauf eine Posterior-Ziehung verwendet.
4. **Validierung:** ODD+D (Müller et al. 2013) und ODD 2020 (Grimm et al. 2020) zur Beschreibung, TRACE (Grimm et al. 2014) als Nachweis, POM (Grimm et al. 2005) mit den eingefrorenen Mustern, Sensitivität nach ten Broeke et al. (2016). Neu kommen Netzprüfungen gegen Ego-Netz-Daten und ein Nullmodell mit neu verdrahteten Kanten dazu.
5. **Items:** Als kurzes, validiertes Modul (ca. 3 Minuten) empfehle ich **LSNS-6** (Netzgröße Familie/Freunde), **OSSS-3** (soziale Unterstützung, deutsche Normen), die **deutsche Fassung „Zusammenhalt und Vertrauen“ der kollektiven Wirksamkeit** (Gerstner et al. 2019) und drei **eigene, als nicht validiert markierte** Stromausfall-Items. Optional kommt ein kurzer Namensgenerator dazu. Die Entscheidung trifft der Methodik-Thread.
6. **Vollständigkeit:** Im Plan fehlen sieben Dinge mit Gewicht. Die wichtigsten sind **formelle Pflegebeziehungen** (ambulante Pflege), **Hausgemeinschaft** (gleiches Gebäude), **digitale Nachbarschaftsgruppen**, die **Hilfe-Kapazität der Helfenden** und **spontane Helfergruppen** (Abschnitt 6).

---

## 1. Methoden der Netzwerkerzeugung auf einer synthetischen Bevölkerung

### 1.1 Überblick

| Ansatz | Kern | Beispiele (geprüft) | Datenbedarf | Eignung für uns |
|---|---|---|---|---|
| **A Schichten aus Orten** | Kanten entstehen durch gemeinsame Orte: Haushalt, Schule, Arbeit, „Community“ | Eubank et al. (2004), Stadt-Kontaktnetz für Seuchenmodelle; Covasim mit SynthPops (Kerr et al. 2021): Schichten Haushalt, Schule, Arbeit, Gemeinschaft | Orte von Schulen und Betrieben, Pendlerdaten | Teilweise. Arbeits- und Schulkanten sind im Blackout zweitrangig, weil Betriebe und Schulen schließen. Nützlich für **Kita-/Schuleltern** als Bekanntennetz (Abschnitt 6). |
| **B Parametrisch räumlich-homophil** | Kantenwahrscheinlichkeit = f(Altersmischung, Distanz, Geselligkeit der Person) | Guarino et al. (2021): Haushalts- und Freundschaftsschicht aus 100-m-Bevölkerungsrastern, Altersmischmatrizen und Distanzabfall, Code offen (GPL v3); Distanzabfall empirisch bei Mobilfunk (Lambiotte et al. 2008) und Facebook (Backstrom et al. 2010); Homophilie (McPherson et al. 2001) | Altersverteilung (haben wir), Altersmischung, Distanzabfall, mittlere Netzgröße | **Ja, für jetzt.** Passt genau zu unseren 100-m-Zellen. Schwäche: Netzgröße und Distanzabfall stammen aus anderen Ländern bzw. Medien. |
| **C Aus Ego-Netz-Daten geschätzt** | Befragte nennen ihre Kontakte und deren Merkmale; daraus wird ein ERGM geschätzt und ein Gesamtnetz simuliert | Krivitsky & Morris (2017): ERGM aus egozentrischen Stichproben, skaliert auf große Populationen, Gesamtnetze simuliert und gegen Daten geprüft; Smith (2012): ganze Netze aus Ego-Netzen erzeugen | Namensgenerator im Fragebogen (Alter, Entfernung, Beziehung der Kontakte) | **Ja, sobald echte Daten da sind.** Methodisch der Goldstandard für unseren Fall, weil der Fragebogen schon existiert. Grenze laut Krivitsky & Morris: Dreiecksstrukturen (Clustering) sind aus Ego-Daten ohne Angaben über Kontakte unter den Alteri nicht identifizierbar. |
| **D Räumliche ERGM** | Geografie und Netzprozesse gemeinsam modelliert | Daraganova et al. (2012), Gemeindenetze in Australien | Gesamtnetz einer Stichprobe | Nur als Begründung, dass Raum und Netzprozesse zusammenwirken; zu aufwendig für uns. |
| **E Einfache ABM-Generatoren** | z. B. „Social Circles“: Agenten verbinden sich innerhalb ihres sozialen Radius | Hamill & Gilbert (2009), *JASSS* 12(2), 3 (ohne DOI; jasss.org/12/2/3.html); Chueca Del Cerro & Badham (2025): Clustering ist bei diesem Generator nicht steuerbar, die Eigenschaften hängen aneinander | wenig | Nein: Netzkennzahlen lassen sich nicht getrennt an Daten anpassen. |

### 1.2 Empfohlenes Vorgehen

1. **Jetzt (Ansatz B):** Haushalt als Clique. Nachbarschaft über die 100-m-Zellen. Familie über Altersabstände und eine Entfernungsverteilung (Eltern–Kinder-Nähe: Hank 2007, SHARE-Länder; deutsche Werte zu prüfen). Bekannte über Altersmischung × Distanzabfall × Geselligkeit, Code-Vorbild Guarino et al. (2021). Alle Größen sind Annahmen mit Spanne.
2. **Später (Ansatz C):** Mit dem Namensgenerator aus Abschnitt 5 das Netz aus echten Ego-Daten schätzen (R-Paket `ergm.ego` setzt Krivitsky & Morris um; Name des Pakets im Code prüfen). Ansatz B bleibt dann der Vergleich.
3. **Clustering** kann keiner der Ansätze aus Ego-Daten allein schätzen. Darum wird es als Strukturvariante in die Sensitivität aufgenommen (Nachbarschaft dicht vs. locker).

---

## 2. Typen: soziodemografische LCA und PMT-Profile

### 2.1 Zwei Ebenen trennen

| | **Ebene 1: soziodemografische Typen (LCA)** | **Ebene 2: PMT-Profile (LPA)** |
|---|---|---|
| Daten | synthetische Bevölkerung (Zensus 2022 + Campus-File 2010), also echte Strukturen | simulierte Befragte (später echte SoSci-Daten) |
| Indikatoren | kategorial: Altersgruppe, Haushaltstyp, allein lebend, Kinder, Auto, eingeschränkte Mobilität, Dauermedikation, Wohnform/Heizung, Stockwerk, Bildung (wenn ergänzt) | stetig: PMT- und PADM-Faktorwerte |
| Zweck | wenige verständliche Gruppen für Auswertung und Kommunikation („allein lebende Hochaltrige ohne Auto“) und als Schichtung für Hot-Deck und Netz | Verhaltenstypen aus Einstellungen |
| Verhaltensunterschiede | **aus Literatur belegt** (2.3) und über die bestehenden Survey-Koeffizienten | aus den Daten geschätzt |
| Status | sofort sinnvoll | **nur Methodentest mit Nulltest**, bis echte Daten vorliegen |

**Ehrlicher Hinweis zu Ebene 1:** Eine LCA auf beobachteten Merkmalen ist vor allem **Datenreduktion**. Das ABM könnte die Merkmale auch direkt nutzen, und es tut das heute schon. Der Mehrwert liegt in der Auswertung, zum Beispiel in einer Lücke je Typ und auf der Karte, und in einer stabilen Schichtung. Ein neuer Verhaltensmechanismus entsteht dadurch nicht.

**Campus-File:** Die LCA läuft auf der synthetischen Bevölkerung, die aus dem Campus-File stammt. Veröffentlicht werden nur aggregierte Ergebnisse (Klassenanteile, bedingte Wahrscheinlichkeiten je Klasse). Die Zuordnung je Person bleibt lokal. Für die öffentliche Version läuft dieselbe LCA auf dem Ersatz-Seed.

### 2.2 Best Practice für LCA/LPA

- **Klassenzahl:** BIC (bzw. SABIC) zusammen mit Bootstrap-LRT. In den Simulationen von Nylund et al. (2007) schnitten laut Abstract der Bootstrap-LRT und unter den Informationskriterien BIC am besten ab. Dazu Entropie, Mindestgröße der Klassen und inhaltliche Deutbarkeit. Eine Checkliste liefern Nylund-Gibson & Choi (2018); Spurk et al. (2020) speziell für LPA.
- **Scheinklassen:** Nicht normalverteilte Indikatoren erzeugen in Mischmodellen Klassen, die es nicht gibt (Bauer & Curran 2003). Daraus folgt der Nulltest (2.4).
- **Kovariaten und Folgen** nicht in einem Schritt mitschätzen, sonst verschieben sie die Klassen. Stattdessen dreistufig mit Korrektur des Klassifikationsfehlers: BCH (Bolck, Croon & Hagenaars 2004), ML-Korrektur (Vermunt 2010), Umsetzung beschrieben bei Asparouhov & Muthén (2014).
- **Werkzeug:** Für kategoriale LCA in Python gibt es `StepMix` (unterstützt laut Dokumentation dreistufige Schätzung mit BCH/ML). Das habe ich nicht getestet, also **zu prüfen**. Alternative ist R `poLCA`/`tidyLPA`, dann allerdings mit zweiter Sprache.
- **Beispiele aus der Vorsorgeforschung:** Chen & Cong (2023) bilden mit LCA vier Klassen aus Informationsquellen zur Pandemievorsorge (FEMA National Household Survey 2021, n = 6.305; nur Kongress-Abstract gelesen). Cong, Feng & Chen (2023) untersuchen Muster der Katastrophenvorsorge mehrebenenanalytisch. Ob dort LCA verwendet wird, ließ sich aus den Metadaten nicht bestätigen.

### 2.3 Verhaltensunterschiede je Typ: was belegt ist

| Unterschied | Beleg (geprüft) | Wie im Modell |
|---|---|---|
| Ältere, Kinder, Menschen mit niedrigem Einkommen und Ländliche sind bei Stromausfällen stärker betroffen | Andresen et al. (2023), systematische Übersicht, 50 Studien Nordamerika | Ergebnis je Typ ausweisen, kein neuer Parameter |
| Ältere und Vorerkrankte brauchen gezielte Hilfe; Kommunikationsausfall ist ein Hauptstressor; Altruismus überwiegt | Rubin & Rogers (2019), Übersicht, 47 Studien (bereits in `kontext/empirie_stromausfaelle.md`) | Vorrang Älterer bei Hilfe; Netz-Warnung ohne Mobilfunk nur persönlich |
| Wer das Zuhause verlässt, kommt oft bei Familie, Freunden oder Nachbarn mit Strom unter | Andresen et al. (2024), Phoenix, Detroit, Miami | Abreise braucht Kontakt außerhalb bzw. in versorgtem Gebiet |
| Bereitschaft, Strom zu teilen, ist bei Verwandten und Freunden hoch und wird von Empathie und Altruismus getragen | Bock, Kurz, Knodt & Stöckl (2022/23), 80 Haushalte in Deutschland | Hilfe vor allem über Familie und Freunde, schwächer über Bekannte |
| Bewältigungseinschätzung wirkt stärker als Bedrohung | Floyd, Prentice-Dunn & Rogers (2000), Meta-Analyse; Bubeck, Botzen & Aerts (2012), Hochwasser | Prior für PMT-Gewichte je Typ (Bewältigung ≥ Bedrohung) |
| Ältere erreicht die Warnung eher über Radio, Jüngere über App | Warntag 2024 und CIS 3513 (in `kontext/empirie_stromausfaelle.md`, ohne DOI) | schon im Modell über Kanalbesitz nach Alter |
| Hilfe-Mechanismus verkürzt Evakuierung, vor allem bei vielen Verwundbaren | Wang et al. (2020), ABM Hochwasser | Vorbild für die Hilferegel (Helfende suchen Verwundbare im eigenen Gebiet) |

Für Unterschiede **zwischen soziodemografischen Typen in Einstellungen** (z. B. ob Ältere mehr Bedrohung wahrnehmen) habe ich keine belastbare deutsche Quelle gefunden. Die Größen in `01` bleiben dort Annahmen.

### 2.4 PMT-Profile als Methodentest mit Nulltest

Unverändert aus dem Plan (Abschnitt 2.5), präzisiert:
- **Recovery:** `01 --profile 4` erzeugt eine wahre Mischung; Pipeline muss K, Anteile und Mittel wiederfinden.
- **Nulltest:** wahres K = 1; die Pipeline muss K = 1 wählen. Das prüft genau die Gefahr nach Bauer & Curran (2003).
- **Power:** n = 400 / 800 / 1.500 × 50 Wiederholungen. Die Schwellen werden vorher festgelegt.
- **Modell-Recovery** (Wilson & Collins 2019): Daten aus „Profile“ und aus „stetige Streuung ohne Profile“ erzeugen und prüfen, ob die Modellwahl das richtige Erzeugungsmodell erkennt. Das ist der entscheidende Test, ob Profile überhaupt von bloßer Heterogenität unterscheidbar sind.

---

## 3. Heterogenität hierarchisch schätzen

- **Modellklasse:** Mixed Logit bzw. Modelle mit zufälligen Koeffizienten (Train 2009, Buch, DOI nicht bestätigt); für das diskrete Hazardmodell ein GLMM mit cloglog-Link.
- **Werkzeug:** PyMC (Abril-Pla et al. 2023). Alternative in R sind `glmmTMB`/`brms`, nicht geprüft.
- **Ablauf nach dem Bayesian Workflow** (Gelman et al. 2020, arXiv:2011.01808, ohne DOI):
  1. Prior-Prädiktivprüfung: Erzeugen die Priors plausible Losgeh-Raten? Priors für PMT-Gewichte an Floyd et al. (2000) und Bubeck et al. (2012) ausrichten (Richtung, nicht Zahl).
  2. Konvergenz: rangnormalisiertes R̂ < 1,01 und ausreichende effektive Stichprobe (Vehtari et al. 2021).
  3. Parameter-Recovery und Modell-Recovery (Wilson & Collins 2019).
  4. Simulation-Based Calibration (Talts et al. 2018, arXiv:1804.06788; Modrák et al. 2025 zur Wahl der Testgrößen).
  5. Posterior-Prädiktivprüfung gegen die Survey-Anteile je Intervall und Vignette.
- **Identifizierbarkeit:** Drei Vignetten je Person reichen für Streuungen (τ), aber nicht für verlässliche individuelle Steigungen (siehe Plan 3.5). Für eine echte Erhebung empfehle ich 5 Vignetten, sonst bleibt es bei τ.
- **Übergabe ans ABM:** je Lauf eine Posterior-Ziehung, daraus individuelle Gewichte. So landet die Schätzunsicherheit in der Streuung der Ergebnisse.

---

## 4. Validierungsstandards

| Standard | Was er verlangt | Stand im Projekt | Für V2 neu |
|---|---|---|---|
| **ODD 2020** (Grimm et al. 2020) | vollständige Modellbeschreibung, u. a. Interaktion, Kollektive, Heterogenität | `report/odd_check.md`, ODD noch offen | Netz als „Interaktion“, Haushalt als „Kollektiv“, Profile als „Heterogenität“ beschreiben |
| **ODD+D** (Müller et al. 2013) | Entscheidungsmodell, Lernen, Wahrnehmung, Heterogenität der Entscheidungen | teilweise | Hierarchie und Typen unter „Heterogeneity“; Hilfeentscheidung unter „Individual decision making“ |
| **TRACE** (Grimm et al. 2014) | Nachweis: Datenbewertung, Verifikation, Sensitivität, Validierung | offen (E) | V1/V2-Gleichheitstest und Recovery als Verifikation |
| **POM** (Grimm et al. 2005) | mehrere Muster auf mehreren Ebenen gleichzeitig treffen | M1–M10 präregistriert | unverändert prüfen; Nachtrag vor dem ersten V2-Lauf |
| **Empirische Validierung von ABM** (Fagiolo, Moneta & Windrum 2007) | Unterscheidung Input-, Prozess- und Output-Validierung | teilweise | Netz = Input-Validierung (gegen Ego-Daten), Hilfe = Prozess, Lücke = Output |
| **Sensitivität** (ten Broeke et al. 2016) | Methode nach Frage wählen (OFAT, Morris, Sobol, je nach Ziel) | Morris + Sobol vorhanden | neue Netz- und Hilfefaktoren |
| **Netzprüfung** | Grad, Clustering, Assortativität, Anteil Isolierter gegen Daten; Nullmodell | – | gegen LSNS-6/Namensgenerator der Befragung, sonst gegen DEAS-Kennwerte (Klaus et al. 2017, Werte zu prüfen); Neuverdrahtung mit gleicher Gradfolge |

**Künftige empirische Muster ohne DOI:** Die Bezirke Treptow-Köpenick und Steglitz-Zehlendorf befragen nach den Berliner Ausfällen Bewohner (Projekt KRIKO-BE, HTW Berlin mit Partnern; Pressemitteilungen von 2026, Ergebnisse noch nicht veröffentlicht). Wenn die Ergebnisse Angaben zu Hilfe durch Nachbarn enthalten, wären sie das beste Prüfmuster für die Hilfe-Schicht. Das sollte man beobachten.

---

## 5. Validierte Items zu Netzwerk, Unterstützung und Nachbarschaft

Wortlaute gebe ich hier nicht wieder (Urheberrecht, und der Methodik-Thread muss die Originalfassung nehmen). Nutzungsrechte sind je Instrument **zu prüfen**.

| Konstrukt | Instrument | Umfang | Deutsche Validierung | Nutzen fürs Modell |
|---|---|---|---|---|
| **Netzgröße Familie / Freunde** | Lubben Social Network Scale, Kurzform **LSNS-6** (Lubben et al. 2006) | 6 Items, Teilskalen Familie und Freunde | in der Validierungsstudie u. a. Hamburger Stichprobe älterer Menschen; hohe interne Konsistenz laut Abstract (Zahlen nicht gelesen) | Grad der Schichten F und B je Person; Isolation |
| **Wahrgenommene soziale Unterstützung** | **OSSS-3** (Kocalevent et al. 2018) | 3 Items | deutsche Normen, repräsentativ, n = 2.524; α = 0,64 (für 3 Items laut Autoren akzeptabel) | Wahrscheinlichkeit, Hilfe zu bekommen |
| | **F-SozU K-6** (Kliem et al. 2015; Ältere: Reinwarth et al. 2024) | 6 Items, 5-stufig | deutsch entwickelt und normiert; bei über 60-Jährigen ω = 0,93 (n = 706) | Alternative zu OSSS-3, reliabler, aber länger |
| **Kollektive Wirksamkeit** (Zusammenhalt/Vertrauen und informelle soziale Kontrolle) | Sampson, Raudenbush & Earls (1997); deutsche Fassung bei **Gerstner, Wickes & Oberwittler (2019)** | Zusammenhalt/Vertrauen 3–4 Items, Kontrolle 4–5 Items, in Deutschland 4-stufig | Köln und Essen, n = 3.907 in 140 Nachbarschaften; metrische Invarianz zu Australien | Zusammenhalt/Vertrauen → Hilfebereitschaft der N-Schicht. Die Kontrolle-Items (Graffiti, Schulschwänzen) passen inhaltlich nicht und sollten entfallen. |
| Nachbarschaftlicher Zusammenhalt | Buckner (1988) | lang (18 Items) | keine deutsche Validierung gefunden | eher nicht |
| Gemeinschaftsgefühl | Brief Sense of Community Scale (Peterson, Speer & McMillan 2008) | 8 Items | keine deutsche Validierung gefunden | eher nicht |
| Einsamkeit | 3-Item-Kurzskala (Hughes et al. 2004) | 3 Items | deutsche Verwendung in großen Panels wahrscheinlich, **zu prüfen** | Isolation als Verwundbarkeit |
| Gemeinde-Resilienz | CCRAM28/CCRAM10 (Leykin et al. 2013) | 10 oder 28 Items | Israel; keine deutsche Validierung gefunden | eher für Kommunen, nicht für Agenten |
| Ressourcen im Netz | Resource Generator (van der Gaag & Snijders 2005, *Social Networks* 27; **DOI nicht bestätigt**) | Liste konkreter Hilfen („kennen Sie jemanden, der …“) | niederländisch; deutsche Fassung nicht gefunden | gute Vorlage für Blackout-spezifische Ressourcen (Auto, Gaskocher, Notstrom) |
| Ego-Netz | Namensgenerator (Tradition GSS, Marsden 1987, ASR 52; **DOI nicht bestätigt**); im DEAS eingesetzt (Klaus et al. 2017) | 3–5 Personen mit Merkmalen | DEAS ist deutsch | ermöglicht ERGM-Schätzung des Netzes (Ansatz C) |

**Empfehlung für den Fragebogen** (Entscheidung beim Methodik-Thread; Länge geschätzt):

1. **LSNS-6** (ca. 1 Minute).
2. **OSSS-3** (unter 1 Minute). F-SozU K-6 nur, wenn die Reliabilität wichtiger ist als die Länge.
3. **Kollektive Wirksamkeit, Teil Zusammenhalt/Vertrauen**, deutsche Fassung nach Gerstner et al. 2019 (ca. 30 Sekunden).
4. **Eigene Items, ausdrücklich nicht validiert**, im Pretest prüfen: Hilfe von Nachbarn bei 3 Tagen ohne Strom erwartet (Anzahl Haushalte); eigene Hilfebereitschaft (Essen/Wasser, Fahrt, nach Älteren sehen); Unterkunft bei Verwandten oder Freunden außerhalb möglich, mit Entfernung; Mitglied einer digitalen Nachbarschaftsgruppe.
5. **Optional:** Kurz-Namensgenerator mit bis zu 3 Personen in Sankt Augustin (Beziehung, Altersgruppe, Fußweg unter 15 Minuten ja/nein). Nur damit lässt sich das Netz später aus Daten schätzen (Abschnitt 1.2).

---

## 6. Vollständigkeitsprüfung des geplanten Netzes

Geplant sind die Schichten N (Nachbarschaft), F (Familie) und B (Bekannte) sowie die Mechanismen Herde, Warnung, Gerüchte, Hilfe und Abreise mit Ziel.

### 6.1 Fehlende Kantentypen

| Fehlt | Warum es zählt | Beleg | Priorität |
|---|---|---|---|
| **Formelle Pflege- und Betreuungskanten** (ambulanter Pflegedienst ↔ Pflegebedürftige) | Die verwundbarste Gruppe hat oft einen täglichen Kontakt, der im Blackout wegfallen oder zur Warn- und Hilfebrücke werden kann | Rubin & Rogers (2019): Ältere und Vorerkrankte brauchen gezielte Hilfe. Anteil Pflegebedürftiger nach Pflegestatistik, Werte zu prüfen | **hoch** |
| **Hausgemeinschaft** (gleiches Gebäude bzw. Treppenhaus) | Hilfe und Information laufen im Mehrfamilienhaus am schnellsten; das Stockwerk ist schon im Modell | Gebäude sind nicht in der Bevölkerung; Näherung über Zelle × Gebäudetyp (Zensus) | **hoch** (als Teil von N gewichten) |
| **Digitale Nachbarschaftsgruppen** (Messenger, Plattformen) | Wirken nur mit Netz und Akku; fallen mit dem Mobilfunk weg | keine geprüfte Quelle für Anteile; Item vorgeschlagen | mittel |
| **Eltern über Kita und Schule** | dichte lokale Bekanntennetze junger Familien | Schichtidee wie Covasim/SynthPops (Kerr et al. 2021) | mittel |
| **Vereine, Kirchengemeinden** | informelle Anlaufstellen, oft mit Räumen | keine geprüfte Quelle | niedrig (als Teil von B) |
| **Arbeitskolleginnen und -kollegen** | im Blackout meist ohne Kontakt | Kerr et al. (2021) als Schichtbeispiel | niedrig |

### 6.2 Fehlende Eigenschaften der Kanten

- **Stärke und Richtung:** Hilfe fließt asymmetrisch (Jüngere → Ältere). Die Kanten brauchen Gewichte für Kontakt, Vertrauen und Hilfe getrennt.
- **Aktivierung je Kanal:** Eine Kante ist im Blackout nur nutzbar, wenn ein Kanal funktioniert (zu Fuß erreichbar, Mobilfunk, Auto mit Sprit). Im Plan steht das für F/B, es sollte aber für jede Kante gelten.
- **Multiplexität:** Familie, die auch nebenan wohnt, darf nicht doppelt zählen.

### 6.3 Fehlende Mechanismen

| Mechanismus | Warum | Beleg | Priorität |
|---|---|---|---|
| **Hilfe-Kapazität der Helfenden** | Ohne Budget hilft ein Haushalt unbegrenzt vielen; Helfende verbrauchen eigene Vorräte | Logik; Wang et al. (2020) nutzen Eins-zu-eins-Teams | **hoch** |
| **Hilfe suchen** (nicht nur angeboten bekommen) | Wer nicht fragt, bekommt nichts; Isolierte fragen seltener | Plausibel, keine geprüfte Zahl | **hoch** |
| **Gezieltes Nachsehen bei Älteren** (Welfare Check) | wichtigste Schutzhandlung für Allein lebende | Rubin & Rogers (2019); Klinenberg (2002, Buch, DOI nicht bestätigt) | **hoch** |
| **Spontane Helfergruppen** | entstehen in Krisen zusätzlich zu Behörden und Netzen | Twigg & Mosel (2017) | mittel (als Szenario) |
| **Soziale Verstärkung der Risikowahrnehmung** | Bedrohung steigt oder sinkt durch Gespräche, nicht nur durch Warnungen | Kasperson et al. (1988), Rahmenmodell | mittel (wie Gerüchte nur als Sensitivität) |
| **Komplexe Ansteckung beim Herdeneffekt** | Verhalten mit Kosten braucht mehrere Kontakte, nicht einen | Centola & Macy (2007); Schwellen: Granovetter (1978), Watts (2002); im Evakuierungskontext Hasan & Ukkusuri (2011) | **hoch**: Die Form der Schwelle (Anteil vs. Anzahl) entscheidet über die Kaskaden und sollte als Strukturvariante geprüft werden |
| **Gemeinsames Fahren** | Abreise und Leuchtturm-Fahrten bündeln Mitfahrende ohne Auto | keine geprüfte Quelle | niedrig |
| **Neue Kanten am Leuchtturm** | Kontakt entsteht in der Krise | keine geprüfte Quelle | niedrig |

### 6.4 Fehlendes Merkmal

**Sprache bzw. Migrationshintergrund** fehlt in der Bevölkerung. Er beeinflusst, ob Warnungen verstanden werden und mit wem man vernetzt ist (Homophilie). Der Zensus 2022 hat Staatsangehörigkeit im Gitter (Verfügbarkeit für Sankt Augustin **zu prüfen**). Die Andresen-Übersicht (2023) nennt ethnische Minderheiten als stärker betroffen (USA, nicht übertragbar ohne Prüfung).

---

## 7. Empfehlung und Reihenfolge

1. **Netz nach Ansatz B** mit den Schichten H, N (inkl. Hausgemeinschaft), F, B **plus Pflegekanten**; Kanten mit Kanalbedingung und Gewicht; Hilfe mit Budget, Hilfesuche und Nachsehen bei Älteren. Gerüchte und Risikoverstärkung nur als Sensitivität.
2. **Herdeneffekt** als Strukturvariante: Anteil (wie heute) vs. komplexe Ansteckung (mindestens 2 Kontakte).
3. **Soziodemografische LCA** auf der Bevölkerung für Auswertung und Karte (aggregiert veröffentlichen).
4. **PMT-LPA** nur als Methodentest mit Nulltest und Modell-Recovery, bis echte Daten da sind.
5. **Hierarchie (τ)** für Nachbar- und Warnungseffekt mit vollem Bayesian Workflow.
6. **Fragebogen-Modul** (Abschnitt 5) an den Methodik-Thread geben, wenn Marvin zustimmt; danach Netz aus echten Ego-Daten schätzen (Ansatz C).
7. **Validierung:** Präregistrierungs-Nachtrag vor dem ersten V2-Lauf, M1–M10 unverändert, Netzprüfungen und Nullmodell, TRACE-Dokument.

**Aufwand gegenüber dem Plan:** Pflegekanten, Hilfebudget, Hilfesuche und die Herde-Strukturvariante kosten zusammen etwa 2–3 Stunden mehr. Die soziodemografische LCA kostet etwa 1–2 Stunden mehr. Insgesamt sind es damit etwa **12–17 Stunden Bauzeit**.

---

## 8. Quellen

✔ = per Crossref oder Verlagsseite am 17.12.2026 bestätigt · ⚠ = DOI nicht bestätigt bzw. ohne DOI

**Netzerzeugung**
- ✔ Eubank, S., Guclu, H., Kumar, V. S. A., Marathe, M. V., Srinivasan, A., Toroczkai, Z. & Wang, N. (2004). Modelling disease outbreaks in realistic urban social networks. *Nature, 429*(6988), 180–184. https://doi.org/10.1038/nature02541
- ✔ Kerr, C. C. et al. (2021). Covasim: An agent-based model of COVID-19 dynamics and interventions. *PLOS Computational Biology, 17*(7), e1009149. https://doi.org/10.1371/journal.pcbi.1009149
- ✔ Guarino, S., Mastrostefano, E., Bernaschi, M., Celestini, A., Cianfriglia, M., Torre, D. & Zastrow, L. R. (2021). Inferring urban social networks from publicly available data. *Future Internet, 13*(5), 108. https://doi.org/10.3390/fi13050108
- ✔ Krivitsky, P. N. & Morris, M. (2017). Inference for social network models from egocentrically sampled data, with application to understanding persistent racial disparities in HIV prevalence in the US. *Annals of Applied Statistics, 11*(1), 427–455. https://doi.org/10.1214/16-AOAS1010
- ✔ Smith, J. A. (2012). Macrostructure from microstructure: Generating whole systems from ego networks. *Sociological Methodology, 42*(1), 155–205. https://doi.org/10.1177/0081175012455628
- ✔ Daraganova, G., Pattison, P., Koskinen, J., Mitchell, B., Bill, A., Watts, M. & Baum, S. (2012). Networks and geography: Modelling community network structures as the outcome of both spatial and network processes. *Social Networks, 34*(1), 6–17. https://doi.org/10.1016/j.socnet.2010.12.001
- ✔ Lambiotte, R. et al. (2008). Geographical dispersal of mobile communication networks. *Physica A, 387*(21), 5317–5325. https://doi.org/10.1016/j.physa.2008.05.014
- ✔ Backstrom, L., Sun, E. & Marlow, C. (2010). Find me if you can: Improving geographical prediction with social and spatial proximity. *Proceedings of WWW '10*, 61–70. https://doi.org/10.1145/1772690.1772698
- ✔ McPherson, M., Smith-Lovin, L. & Cook, J. M. (2001). Birds of a feather: Homophily in social networks. *Annual Review of Sociology, 27*, 415–444. https://doi.org/10.1146/annurev.soc.27.1.415
- ✔ Hank, K. (2007). Proximity and contacts between older parents and their children: A European comparison. *Journal of Marriage and Family, 69*(1), 157–173. https://doi.org/10.1111/j.1741-3737.2006.00351.x
- ✔ Chueca Del Cerro, C. & Badham, J. (2025). Tunable network properties with Hamill and Gilbert's Social Circles generator. https://doi.org/10.1007/s41109-025-00744-5 (Zeitschrift laut DOI-Präfix *Applied Network Science*, zu prüfen)
- ⚠ Hamill, L. & Gilbert, N. (2009). Social circles: A simple structure for agent-based social network models. *JASSS, 12*(2), 3. https://www.jasss.org/12/2/3.html (ohne DOI)
- ✘ **zurückgezogen, nicht zitieren:** Jiang, N. et al. (2022), *Computational Urban Science, 2*, 7, doi:10.1007/s43762-022-00034-1

**Ansteckung, Schwellen, Risiko**
- ✔ Granovetter, M. (1978). Threshold models of collective behavior. *American Journal of Sociology, 83*(6), 1420–1443. https://doi.org/10.1086/226707
- ✔ Watts, D. J. (2002). A simple model of global cascades on random networks. *PNAS, 99*(9), 5766–5771. https://doi.org/10.1073/pnas.082090499
- ✔ Centola, D. & Macy, M. (2007). Complex contagions and the weakness of long ties. *American Journal of Sociology, 113*(3), 702–734. https://doi.org/10.1086/521848
- ✔ Hasan, S. & Ukkusuri, S. V. (2011). A threshold model of social contagion process for evacuation decision making. *Transportation Research Part B, 45*(10), 1590–1605. https://doi.org/10.1016/j.trb.2011.07.008
- ✔ Kasperson, R. E. et al. (1988). The social amplification of risk: A conceptual framework. *Risk Analysis, 8*(2), 177–187. https://doi.org/10.1111/j.1539-6924.1988.tb01168.x

**Typen, LCA/LPA**
- ✔ Nylund, K. L., Asparouhov, T. & Muthén, B. O. (2007). *Structural Equation Modeling, 14*(4), 535–569. https://doi.org/10.1080/10705510701575396
- ✔ Nylund-Gibson, K. & Choi, A. Y. (2018). Ten frequently asked questions about latent class analysis. *Translational Issues in Psychological Science, 4*(4), 440–461. https://doi.org/10.1037/tps0000176
- ✔ Spurk, D., Hirschi, A., Wang, M., Valero, D. & Kauffeld, S. (2020). *Journal of Vocational Behavior, 120*, 103445. https://doi.org/10.1016/j.jvb.2020.103445
- ✔ Bauer, D. J. & Curran, P. J. (2003). *Psychological Methods, 8*(3), 338–363. https://doi.org/10.1037/1082-989X.8.3.338
- ✔ Bolck, A., Croon, M. & Hagenaars, J. (2004). Estimating latent structure models with categorical variables: One-step versus three-step estimators. *Political Analysis, 12*(1), 3–27. https://doi.org/10.1093/pan/mph001
- ✔ Vermunt, J. K. (2010). *Political Analysis, 18*(4), 450–469. https://doi.org/10.1093/pan/mpq025
- ✔ Asparouhov, T. & Muthén, B. (2014). *Structural Equation Modeling, 21*(3), 329–341. https://doi.org/10.1080/10705511.2014.915181
- ✔ Chen, Z. & Cong, Z. (2023). The impacts of age and preparation information on preparedness for pandemic: A latent class analysis. *Innovation in Aging, 7*(Suppl. 1), 829. https://doi.org/10.1093/geroni/igad104.2674 (Kongress-Abstract)
- ✔ Cong, Z., Feng, G. & Chen, Z. (2023). Disaster exposure and patterns of disaster preparedness: A multilevel social vulnerability and engagement perspective. *Journal of Environmental Management*, 117798. https://doi.org/10.1016/j.jenvman.2023.117798 (Methode nicht geprüft)

**Verhaltensbelege**
- ✔ Rubin, G. J. & Rogers, M. B. (2019). *International Journal of Disaster Risk Reduction, 38*, 101226. https://doi.org/10.1016/j.ijdrr.2019.101226 (bereits im Projekt geprüft)
- ✔ Andresen, A. X., Kurtz, L. C., Hondula, D. M., Meerow, S. & Gall, M. (2023). Understanding the social impacts of power outages in North America: A systematic review. *Environmental Research Letters, 18*(5), 053004. https://doi.org/10.1088/1748-9326/acc7b9
- ✔ Andresen, A. X., Kurtz, L. C., Chakalian, P. M., Hondula, D. M., Meerow, S. & Gall, M. (2024). A comparative assessment of household power failure coping strategies in three American cities. *Energy Research & Social Science, 114*, 103573. https://doi.org/10.1016/j.erss.2024.103573
- ✔ Bock, C., Kurz, K., Knodt, M. & Stöckl, A. (2022). [Titel laut Projektseite „Sharing Electricity in a Crisis Situation?“, genauen Titel prüfen]. *Schmalenbach Journal of Business Research*. https://doi.org/10.1007/s41471-022-00148-6 (Titel und Jahrgang laut Projektseite, Details zu prüfen)
- ✔ Floyd, D. L., Prentice-Dunn, S. & Rogers, R. W. (2000). A meta-analysis of research on protection motivation theory. *Journal of Applied Social Psychology, 30*(2), 407–429. https://doi.org/10.1111/j.1559-1816.2000.tb02323.x
- ✔ Bubeck, P., Botzen, W. J. W. & Aerts, J. C. J. H. (2012). A review of risk perceptions and other factors that influence flood mitigation behavior. *Risk Analysis, 32*(9), 1481–1495. https://doi.org/10.1111/j.1539-6924.2011.01783.x
- ✔ Wang, Z., Huang, J., Wang, H., Kang, J. & Cao, W. (2020). Analysis of flood evacuation process in vulnerable community with mutual aid mechanism: An agent-based simulation framework. *IJERPH, 17*(2), 560. https://doi.org/10.3390/ijerph17020560
- ✔ Twigg, J. & Mosel, I. (2017). Emergent groups and spontaneous volunteers in urban disaster response. *Environment and Urbanization, 29*(2), 443–458. https://doi.org/10.1177/0956247817721413
- ✔ Aldrich, D. P. & Meyer, M. A. (2015). Social capital and community resilience. *American Behavioral Scientist, 59*(2), 254–269. https://doi.org/10.1177/0002764214550299
- ⚠ Klinenberg, E. (2002). *Heat Wave: A Social Autopsy of Disaster in Chicago.* University of Chicago Press (Buch, DOI nicht bestätigt)
- ⚠ KRIKO-BE (HTW Berlin u. a.), Befragung nach den Berliner Stromausfällen, Pressemitteilungen Bezirksamt Steglitz-Zehlendorf und Treptow-Köpenick, 2026 (ohne DOI, Ergebnisse ausstehend)

**Hierarchische Schätzung**
- ✔ Abril-Pla, O. et al. (2023). PyMC: A modern, and comprehensive probabilistic programming framework in Python. *PeerJ Computer Science, 9*, e1516. https://doi.org/10.7717/peerj-cs.1516
- ✔ Vehtari, A., Gelman, A., Simpson, D., Carpenter, B. & Bürkner, P.-C. (2021). Rank-normalization, folding, and localization: An improved R̂. *Bayesian Analysis, 16*(2), 667–718. https://doi.org/10.1214/20-BA1221
- ✔ Modrák, M. et al. (2025). Simulation-based calibration checking for Bayesian computation: The choice of test quantities shapes sensitivity. *Bayesian Analysis, 20*(2), 461–488. https://doi.org/10.1214/23-BA1404
- ✔ Wilson, R. C. & Collins, A. G. E. (2019). Ten simple rules for the computational modeling of behavioral data. *eLife, 8*, e49547. https://doi.org/10.7554/eLife.49547
- ⚠ Talts, S., Betancourt, M., Simpson, D., Vehtari, A. & Gelman, A. (2018). Validating Bayesian inference algorithms with simulation-based calibration. arXiv:1804.06788 (Preprint)
- ⚠ Gelman, A. et al. (2020). Bayesian workflow. arXiv:2011.01808 (Preprint)
- ⚠ Train, K. E. (2009). *Discrete Choice Methods with Simulation* (2. Aufl.). Cambridge University Press (DOI nicht bestätigt)

**Validierung von ABM**
- ✔ Grimm, V. et al. (2005). Pattern-oriented modeling of agent-based complex systems. *Science, 310*(5750), 987–991. https://doi.org/10.1126/science.1116681
- ✔ Grimm, V. et al. (2020). The ODD protocol … second update. *JASSS, 23*(2), 7. https://doi.org/10.18564/jasss.4259
- ✔ Müller, B. et al. (2013). Describing human decisions in agent-based models – ODD + D. *Environmental Modelling & Software, 48*, 37–48. https://doi.org/10.1016/j.envsoft.2013.06.003
- ✔ Grimm, V. et al. (2014). Towards better modelling and decision support: Documenting model development, testing, and analysis using TRACE. *Ecological Modelling, 280*, 129–139. https://doi.org/10.1016/j.ecolmodel.2014.01.018
- ✔ Fagiolo, G., Moneta, A. & Windrum, P. (2007). A critical guide to empirical validation of agent-based models in economics. *Computational Economics, 30*(3), 195–226. https://doi.org/10.1007/s10614-007-9104-4
- ✔ ten Broeke, G., van Voorn, G. & Ligtenberg, A. (2016). Which sensitivity analysis method should I use for my agent-based model? *JASSS, 19*(1), 5. https://doi.org/10.18564/jasss.2857

**Items**
- ✔ Lubben, J., Blozik, E., Gillmann, G., Iliffe, S., von Renteln Kruse, W., Beck, J. C. & Stuck, A. E. (2006). Performance of an abbreviated version of the Lubben Social Network Scale among three European community-dwelling older adult populations. *The Gerontologist, 46*(4), 503–513. https://doi.org/10.1093/geront/46.4.503
- ✔ Kocalevent, R.-D. et al. (2018). Social support in the general population: Standardization of the Oslo social support scale (OSSS-3). *BMC Psychology, 6*, 31. https://doi.org/10.1186/s40359-018-0249-9
- ✔ Kliem, S., Mößle, T., Rehbein, F., Hellmann, D. F., Zenger, M. & Brähler, E. (2015). A brief form of the Perceived Social Support Questionnaire (F-SozU) was developed, validated, and standardized. *Journal of Clinical Epidemiology, 68*(5), 551–562. https://doi.org/10.1016/j.jclinepi.2014.11.003
- ✔ Reinwarth, A. C., Petersen, J., Beutel, M. E., Hautzinger, M. & Brähler, E. (2024). Social support in older adults: Validation and norm values of a brief form of the Perceived Social Support Questionnaire (F-SozU K-6). *PLOS ONE, 19*(3), e0299467. https://doi.org/10.1371/journal.pone.0299467
- ✔ Sampson, R. J., Raudenbush, S. W. & Earls, F. (1997). Neighborhoods and violent crime: A multilevel study of collective efficacy. *Science, 277*(5328), 918–924. https://doi.org/10.1126/science.277.5328.918
- ✔ Gerstner, D., Wickes, R. & Oberwittler, D. (2019). Collective efficacy in Australian and German neighborhoods: Testing cross-cultural measurement equivalence and structural correlates in a multi-level SEM framework. *Social Indicators Research, 144*, 1151–1177. https://doi.org/10.1007/s11205-019-02081-4
- ✔ Buckner, J. C. (1988). The development of an instrument to measure neighborhood cohesion. *American Journal of Community Psychology, 16*(6), 771–791. https://doi.org/10.1007/BF00930892
- ✔ Peterson, N. A., Speer, P. W. & McMillan, D. W. (2008). Validation of a brief sense of community scale. *Journal of Community Psychology, 36*(1), 61–73. https://doi.org/10.1002/jcop.20217
- ✔ Hughes, M. E., Waite, L. J., Hawkley, L. C. & Cacioppo, J. T. (2004). A short scale for measuring loneliness in large surveys. *Research on Aging, 26*(6), 655–672. https://doi.org/10.1177/0164027504268574
- ✔ Leykin, D., Lahad, M., Cohen, O., Goldberg, A. & Aharonson-Daniel, L. (2013). A self-report tool for assessing community resilience, introducing the CCRAM28 and CCRAM10 scales. *American Journal of Community Psychology, 52*(3–4), 313–323. https://doi.org/10.1007/s10464-013-9596-0
- ✔ Klaus, D., Engstler, H., Mahne, K., Wolff, J. K., Simonson, J., Wurm, S. & Tesch-Römer, C. (2017). Cohort profile: The German Ageing Survey (DEAS). *International Journal of Epidemiology, 46*(4), 1105–1105g. https://doi.org/10.1093/ije/dyw326
- ⚠ van der Gaag, M. & Snijders, T. A. B. (2005). The Resource Generator: Social capital quantification with concrete items. *Social Networks, 27*(1), 1–29 (DOI 10.1016/j.socnet.2004.10.001 nicht bestätigt, Abruf scheiterte)
- ⚠ Marsden, P. V. (1987). Core discussion networks of Americans. *American Sociological Review, 52*(1), 122–131 (DOI nicht bestätigt)
