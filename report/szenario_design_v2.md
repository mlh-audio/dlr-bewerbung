# Szenario-Design für Version 2: Compound-Effekte und die Ränder der Gesellschaft

Stand: 18.12.2026, kurz nach Mitternacht; G1 = Privathaushalte (Marvin, 18.12.); überarbeitet nach Marvins Wünschen (Wasser und Mobilfunk als Faktoren, Kälte in 3 Stufen, Gruppen aus der Literatur, Vorprüfung, vollfaktoriell). Nur Recherche und Dokumentation. Code, Szenarien und Daten sind unverändert.
Version 2 ist noch nicht gebaut. Alle Zahlen zum Modell sind **simuliert**.

Grundlage: `report/plan_v2_profile_netzwerk.md`, `report/v2_umsetzung_recherche.md`,
`report/kritis_karte_compound.md`, `report/statistik_best_practice.md`, `daten/szenario.json`,
`ergebnisse/AENDERUNGEN_C.md` (Nachtrag 11/11b), `ergebnisse/faktoriell_2hoch4_laeufe.csv` und
Replikat 1 der synthetischen Bevölkerung (`bevoelkerung/agenten/bevoelkerung_r01.csv.gz`, nur gezählt).

Quellen: Alle DOIs wurden am 17./18.12.2026 über die Crossref-API geprüft (Titel und Zeitschrift stimmen).
Unsicheres ist mit **(prüfen)** markiert.

---

## 0 Kurzfassung

**Ausgangslage.** Im 2⁴-Design von Version 1 ist der Compound-Überschuss leicht negativ (Versorgungsverlust
−0,75 h, KI −0,99 bis −0,51). B4 wirkt im Mittel kaum, und Kälte wirkt fast nur auf den Schutz, kaum auf die
Versorgung. Das ist plausibel (Überlappung, Decke, Nullmodell), aber es ist eine Aussage über den
**Durchschnitt der ganzen Stadt**.

**Marvins Hypothese** lautet: *Compound-Effekte verstärken sich nicht im Durchschnitt, sondern an den Rändern der
Gesellschaft.* Die Literatur stützt das als Hypothese gut. Soziale Verwundbarkeit ist ungleich verteilt
(Cutter et al. 2003), Nachteile häufen sich (DiPrete & Eirich 2006), und bei Stromausfällen sind ältere,
alleinlebende, pflegebedürftige und stromabhängige Menschen besonders gefährdet (Semenza et al. 1996;
Molinari et al. 2017; Casey et al. 2020). Der deutlichste Einzelbefund ist eine Studie zum Wintersturm Uri:
In texanischen Pflegeheimen stieg die Sterblichkeit nur dann, wenn **Strom und Wasser zugleich** ausfielen,
nicht bei nur einem der beiden Ausfälle (Downer et al. 2025). Das ist genau ein Compound-Effekt bei einer
Randgruppe.

**Der wichtigste methodische Gedanke.** Ein Compound-Effekt kann im Stadtmittel additiv sein und trotzdem bei
einzelnen Menschen stark überadditiv. Das passiert, wenn dieselben Menschen von mehreren Stressoren getroffen
werden: Kälte und Versorgungslücke koppeln dann nicht über die Infrastruktur, sondern **über die Person**
(alt, allein, ohne Auto, schlecht gedämmte Wohnung). Ein Mittelwert über alle sieht das nicht. Man braucht
dafür Maße auf Personenebene: **Mehrfach-Deprivation** (gleichzeitig unversorgt und ausgekühlt), getrennt nach
vorab festgelegten Gruppen, dazu obere Quantile statt Mittelwerte.

**Empfehlung (Abschnitt 6, überarbeitet).** Ein zweistufiges Design, **vollfaktoriell**:
1. **Vorprüfung** (ca. 8 min): Jeder Faktor wird einzeln geprüft. Wirkt er in Version 2 nachweislich nicht, wird er
   nach einer vorab registrierten Regel gestrichen, bevor der Hauptlauf startet.
2. **Bestätigend:** vollfaktorieller Plan mit **Kälte in 3 Stufen** (keine / −8 °C / −15 °C) und sechs
   Stressoren mit 2 Stufen: späte Warnung, Herde, Feuerwehr gebunden, Nachbarschaftshilfe schwach, Mobilfunk
   großflächig, **Wasserausfall**. Das sind 3 × 2⁶ = **192 Zellen × 30 gepaarte Läufe = 5.760 Läufe**. Rechenzeit mit
   V1-Tempo ca. 34 min, mit V2 geschätzt ca. 1,6 h (prüfen). Dazu der Kopplungstest (Winter-Kopplungen aus) als
   zweiter vollfaktorieller Durchgang (+5.760 Läufe). Ausgewertet wird je **vorab aus der Literatur festgelegter
   Gruppe**; Hauptgruppe sind Alleinlebende ab 75.
3. **Erkundend:** Scenario Discovery (PRIM) über 12 stetige Faktoren mit 1.000 Punkten × 3 Läufen, um
   „verdeckte Krisen“ zu finden: Lagen, in denen der Rand kippt, während das Mittel ruhig aussieht. Dazu ein
   kleiner Robust-Decision-Making-Teil, der Hebel **je Gruppe** bewertet.

**Modul B „Herdenschutz durch Vorsorge“ (Abschnitt 5b):** Hält G1 die eigene Vorsorge fest und variiert nur die
der anderen (21 Stufen von 0 bis 100 %), zeigt sich, ob die Vorsorge der Mehrheit den Rand indirekt schützt, ab
welcher Quote (Schwelle) und über welchen Weg (Kapazität, Hilfe, Information). Ca. 5.850 Läufe, V2 geschätzt 1,6 h.
Schon V1 zeigt einen indirekten Schutz im Grundszenario (−5,8 pp bei 90 %), der unter Compound-Last fast verschwindet.

Storylines (Design B) sind dann keine eigene Rechnung, sondern die verständliche Verpackung der Ergebnisse für
Paper, Website und DLR-Gespräch.

**Warum vollfaktoriell:** Ein vollfaktorieller Plan ist der Goldstandard, wenn er bezahlbar ist. Er schätzt alle
Haupteffekte und alle Wechselwirkungen ohne Vermengung und braucht keine Annahme, dass höhere Wechselwirkungen
null sind. Fraktionelle oder D-optimale Pläne sind nur ein Notbehelf für teure Läufe. Bei 2,2 bis 2,8 s je Lauf
(V1) ist der volle Plan bezahlbar.

---

## 1 Ausgangslage im Modell

### 1.1 Was das 2⁴-Design von Version 1 zeigt

Aus `faktoriell_2hoch4_laeufe.csv` (20 gepaarte Läufe je Zelle, Seeds 7000 + Lauf) und `faktoriell_effekte.csv`:

| Maß | Haupttreiber | größte Wechselwirkung | Compound-Überschuss C3 − R0 − Σ(Bᵢ − R0) |
|---|---|---|---|
| Versorgungsverlust (h) | B3 Herde +3,87 | B2 × B3 −0,34 | −0,75 (SD je Lauf 0,58) |
| Schutzverlust (h) | B1 Kälte +8,00 | B1 × B3 −0,03 | −0,10 (SD je Lauf 0,07) |
| Wartestunden überlastet je Ew. | B3 +4,73 | B2 × B3 −0,32 | −0,68 (SD je Lauf 0,66) |

Eigene Nachrechnung: Die Streuung eines einzelnen 2×2-Kontrasts je Lauf liegt beim Versorgungsverlust bei
0,52 h. Diese Zahl brauchen wir unten für die Laufzahl.

### 1.2 Drei Gründe, warum der Mittelwert den Compound-Effekt kaum zeigen kann

1. **Es fehlen Kopplungen.** Kälte wirkt im Modell auf die Wohnungstemperatur, nicht auf Akkus, Einsätze der
   Feuerwehr oder Pflegebedürftige (`kritis_karte_compound.md` 2.4). Ohne Kopplung gibt es keine Synergie.
2. **Die Maße sind Stadtmittel.** Versorgungs- und Schutzverlust werden über alle Agenten gemittelt. Zwei
   Belastungen, die sich in einer kleinen Gruppe überlagern, gehen im Mittel unter.
3. **Die Maße sind begrenzt.** Wer schon unversorgt ist, kann es nicht doppelt werden. Auf einer begrenzten
   Skala erzeugt Überlappung einen negativen additiven Überschuss (Piggott et al. 2015; Loftus 1978).

### 1.3 Was Version 2 neu ermöglicht

- **Haushaltsnetz** mit Nachbarschaft, Familie, Bekannten, Pflegekanten und Hilfebudget (`plan_v2`, `v2_umsetzung`).
  Damit kann Nachbarschaftshilfe **Lücken schließen** oder, wenn sie ausfällt, Lücken öffnen.
- **Heterogene Parameter** und soziodemografische Typen. Gruppen reagieren unterschiedlich.
- **Gesundheit und Feuerwehr als geteilte Ressource** (`kritis_karte_compound.md`, im Paket V2).
- **Winter-Kopplungen** (Kälte → Akku, Kälte → Einsätze, Kälte → Pflege-Akutfälle) als Schalter.

### 1.4 Die Gruppen: vorab aus der Literatur festgelegt

Damit kein Zirkelschluss entsteht, werden die Gruppen **vor jedem V2-Lauf** aus der Literatur festgelegt und nicht
aus Modellergebnissen abgeleitet. Gezählt in Replikat 1 (56.060 Personen):

| Gruppe | Definition (Spalten in `bevoelkerung/`) | Personen | Anteil | Literatur, die die Gruppe begründet | Rolle |
|---|---|---|---|---|---|
| **G1 Alleinlebend ab 75 in Privathaushalten** | `hh_groesse == 1` und `alter >= 75` und `gu == 0` (Code-Name `g1`) | 2.825 | 5,0 % | Allein leben als Risikofaktor (Semenza et al. 1996); Kälterisiko Älterer (Hajat et al. 2007) | **Hauptgruppe** (Marvin, 18.12.) |
| G2 Pflegebedarf | `pflege == 1` | 6.623 | 11,8 % | Pflegeheime bei Strom- und Wasserausfall (Skarha et al. 2021; Downer et al. 2025) | sekundär |
| G3 Ohne Auto | `auto == 0` | 9.737 | 17,4 % | „kein Fahrzeug“ ist fester Bestandteil der Verwundbarkeitsindizes (Cutter et al. 2003; Flanagan et al. 2011) | sekundär |
| G4 Haushalt mit Kleinkind | Haushalt mit einer Person unter 6 Jahren | 8.622 | 15,4 % | Kinder als Teil der Altersverwundbarkeit (Flanagan et al. 2011); im Modell doppelte Akutrate | sekundär |
| **Mitte** (Referenz) | in keiner von G1–G4 | 33.137 | 59,1 % | | Vergleich |

**Warum ohne Heime:** 524 der 3.349 Alleinlebenden ab 75 im Modell leben in Gemeinschaftsunterkünften (`gu == 1`,
vor allem Pflegeheime). Sie haben Personal, Gemeinschaftsräume und teils Notstrom; ihre Lage folgt anderen
Mechanismen (Heim als KRITIS-Ort, Paket V2) als die eines Menschen allein in der Wohnung. Darum zählt G1 nur
Privathaushalte. Die alte Definition (3.349 Personen, 6,0 %, mit GU) bleibt als **`g1_inkl_gu`** für eine
Sensitivitätsanalyse erhalten und wird mit derselben Auswertung, aber nur erkundend berichtet.

Überschneidung: 1.648 Personen in G1 haben kein Auto. Nur 80 Personen in G1 haben laut Spalte
`pflege` Pflegebedarf. Das ist unplausibel und muss vor der Präregistrierung geklärt werden (Abschnitt 8).

**Nur erkundend** (nicht präregistriert getestet): medizinisch stromabhängig (`strom_geraet` oder
`medikamente_kuehl`, 7,4 %), wärmeverwundbar als Energiearmut-Proxy (Heizung braucht Strom, schnell auskühlende
Wohnung, Mieter, 11,2 %), ohne Batterieradio, sowie Schnittmengen (mindestens zwei Merkmale).

**Grenze:** Es gibt im Modell **kein Einkommen**. Energiearmut ist in der Literatur mehr als Einkommen, nämlich
Gebäude, Heiztechnik und Bedarf zusammen (Bouzarovski & Petrova 2015; Middlemiss & Gillard 2015), darum bleibt
der Proxy erkundend. `pflege` und `medikamente_kuehl` beruhen auf **simulierten** Survey-Antworten (Hot-Deck).

---

## 2 Best Practice für Szenario-Design mit Compound-Effekten

### 2.1 Compound-Event-Typologien

- **Definition.** Compound Events sind Kombinationen mehrerer Treiber oder Gefahren, die zum Risiko beitragen
  (Zscheischler et al. 2018). Die Definition verlangt **keine** Überadditivität.
- **Typologie** (Zscheischler et al. 2020): vorkonditioniert, multivariat, zeitlich zusammengesetzt, räumlich
  zusammengesetzt. Unser Blackout mit Kältewelle ab Stunde 36 ist **zeitlich zusammengesetzt** mit
  vorkonditionierten Anteilen (ausgekühlte Wohnung, leere Vorräte).
- **Impact-Sicht.** Die Wirkung entsteht im Impact-Modell, nicht in den Gefahren allein (Leonard et al. 2014).
  Simpson et al. (2021) verlangen für komplexe Risiken ausdrücklich Wechselwirkungen **zwischen Gefahr,
  Exposition, Verwundbarkeit und Reaktion**, nicht nur zwischen Gefahren. Genau dort setzt Marvins Hypothese an.
- **Kaskaden.** Pescaroli & Alexander (2018) trennen compound, interconnected, interacting und cascading risks.
  Verstärkung läuft bei ihnen über **Verwundbarkeitspfade**.
- **Dynamische Verwundbarkeit.** De Ruiter & van Loon (2022) zeigen, dass sich Verwundbarkeit während und
  zwischen Ereignissen ändert. Im Modell: Vorräte, Akkus und Wohnungstemperatur sind solche Zustände.
- **Analogfall Hitze.** Stone et al. (2021, 2023) haben Hitzewelle und Netzausfall gekoppelt simuliert. Die
  Wirkung hing stark vom Gebäudetyp ab, und Kühlzentren fassten nur 1–2 % der Bevölkerung. Das ist die
  Sommer-Spiegelung unseres Winterfalls und ein gutes Vorbild für wärmeverwundbare Wohnungen und die Wärmestube.

**Folgerung für das Design:** Die Stressoren nach Typ ordnen und zu jedem Stressor den
Verwundbarkeitspfad nennen, über den er an die Person kommt. Ohne Pfad kein Compound.

### 2.2 Storylines

- Storylines sind **physikalisch und kausal stimmige Erzählungen** einzelner möglicher Verläufe. Sie sind keine
  Wahrscheinlichkeitsaussage, sondern machen Unsicherheit über Mechanismen greifbar (Shepherd et al. 2018).
- **Ereignisbasierte Storylines** gehen von einem konkreten Ereignis aus und fragen „was wäre, wenn es so
  oder etwas schlimmer käme“ (Sillmann et al. 2021). Das passt zu Berlin 2025 als Anker.
- Lempert et al. (2006) zeigen, wie man Storylines **aus Rechenergebnissen ableitet**: Erst sucht man per
  Scenario Discovery die Bedingungen, unter denen eine Strategie versagt, dann erzählt man diese Bedingungen
  als Szenario. So bleiben Storylines nachvollziehbar und sind nicht ausgedacht.

**Folgerung:** Storylines nicht vorab setzen, sondern aus dem faktoriellen Plan und der Scenario Discovery
ableiten. Sie sind die Brücke zum Leser.

### 2.3 Versuchsplanung

| Plan | Was er liefert | Wann sinnvoll |
|---|---|---|
| **Vollfaktoriell 2ᵏ** | alle Haupteffekte und alle Wechselwirkungen, ohne Vermengung | k ≤ 7 und billige Läufe |
| **Fraktionell 2ᵏ⁻ᵖ** | Teilmenge; **Auflösung** sagt, was vermengt ist. Res V: Zweifach-WW frei von anderen Zweifach-WW. Res VI: Zweifach-WW nur mit Vierfach-WW vermengt (Box & Hunter 1961) | viele Faktoren, teure Läufe |
| **Space-Filling** (Latin Hypercube, Sobol-Folge, NOLH) | stetige Faktoren, gleichmäßig über den Raum; gut für Emulatoren und Scenario Discovery (McKay et al. 1979; Cioppa & Lucas 2007) | viele stetige Faktoren, unbekannte Form |
| **Szenario-Leiter** (wie V1: R0 → C1 → C2 → C3) | anschaulich | nur zur Darstellung; schätzt keine einzelnen Wechselwirkungen |

Für Simulationen raten Kleijnen et al. (2005) und Lorscheid et al. (2012) ausdrücklich zu systematischer
Versuchsplanung statt Einzelvergleichen. **Gemeinsame Zufallszahlen** (gleicher Seed in allen Zellen) machen
die Kontraste genauer. Das tut das Projekt schon (Seed 7000 + Lauf).

**Bei uns:** Ein Lauf kostet 2,2–2,8 s auf einem Kern (`bevoelkerung/README.md`), 8 Läufe parallel. Der volle Plan
3 × 2⁶ (192 Zellen) mit 30 Läufen je Zelle sind 5.760 Läufe, also rund 34 min mit V1-Tempo und geschätzt 1,6 h mit
V2. **Vollfaktoriell ist der Goldstandard** und hier bezahlbar; fraktionelle oder D-optimale Pläne wären nur ein
Notbehelf, falls V2 sehr viel langsamer wird (Design A, Notbehelf).

### 2.4 Interaktionsmaße: additiv oder multiplikativ

- Ob etwas „Synergie“ oder „Antagonismus“ ist, hängt vom **Nullmodell** ab (Folt et al. 1999; Piggott et al. 2015).
  Additiv: Effekte addieren sich. Multiplikativ (Bliss-Unabhängigkeit): Wahrscheinlichkeiten verhalten sich wie
  unabhängige Ereignisse (Bliss 1939).
- In der Epidemiologie ist der Standard, Interaktion auf **beiden** Skalen zu berichten. Für Fragen der
  öffentlichen Wirkung („wie viele Menschen mehr trifft es?“) gilt die **additive** Skala als die relevante
  (Rothman et al. 1980; Knol & VanderWeele 2012; VanderWeele & Knol 2014). Für Anteile ist das Maß dafür RERI:
  RERI = RR₁₁ − RR₁₀ − RR₀₁ + 1.
- Eine Wechselwirkung ohne Kreuzung kann durch Umskalieren verschwinden oder das Vorzeichen wechseln (Loftus
  1978). Darum muss die Skala **vorab** festgelegt werden.
- In Mehrfach-Stressor-Studien ist Antagonismus häufig (Crain et al. 2008; Côté et al. 2016). Ein negativer
  Überschuss im Mittel ist also kein Fehler.

**Folgerung:** Bestätigend die additive Skala (Personenstunden, Risikodifferenz), ergänzend RERI bzw.
Verhältnisskala. Bei Anteilen eine Schwelle wählen, bei der die Mitte-Gruppe im Grundszenario weder nahe 0 %
noch nahe 100 % liegt, damit keine Decke den Effekt verdeckt.

### 2.5 Exploratory Modeling, Scenario Discovery und Robust Decision Making

- **Exploratory Modeling** (Bankes 1993): Das Modell ist kein Prognoseinstrument, sondern ein Labor, das viele
  plausible Welten durchrechnet. Das passt zu einem Modell mit vielen gesetzten Annahmen wie unserem.
- **Scenario Discovery** (Bryant & Lempert 2010): Man rechnet ein Space-Filling-Ensemble und sucht mit **PRIM**
  (Friedman & Fisher 1999) einfache Kästen im Faktorraum, in denen ein unerwünschtes Ergebnis häufig ist. Gütemaße
  sind Coverage, Density und Interpretierbarkeit (Zahl der beschränkten Faktoren). Kwakkel & Jaxa-Rozen (2016)
  erweitern das auf gemischte Faktoren; die **EMA Workbench** (Kwakkel 2017, Python) setzt es fertig um.
- **Verteilungsgerechtigkeit in DMDU.** Jafino, Kwakkel & Taebi (2021) zeigen, dass Modelle unter tiefer
  Unsicherheit meist nur Gesamtnutzen messen und Verteilung übersehen. Jafino & Kwakkel (2021) entwickeln
  **Scenario Discovery für mehrere Gruppen gleichzeitig** (Multivariate Regression Trees), um räumliche
  Ungleichheit zu finden. Jafino et al. (2021) bewerten Anpassungsstrategien je Gruppe. Das ist der direkteste
  methodische Vorläufer für Marvins Hypothese.
- **Robust Decision Making** (Lempert et al. 2006; Kasprzyk et al. 2013; Marchau et al. 2019): Hebel werden über
  viele Welten bewertet, nicht in einer. Robustheitsmaße (Regret, Satisficing, Perzentile) wählt man bewusst,
  weil sie zu unterschiedlichen Rangfolgen führen können (McPhail et al. 2018). Moallemi et al. (2020) geben
  einen Überblick für gekoppelte Mensch-Umwelt-Systeme.

**Folgerung:** Hebel nicht nur „im Mittel“ bewerten, sondern fragen: **robust für wen?** Ein Hebel ist erst gut,
wenn er auch in G1–G4 unter einer Schwelle bleibt.

### 2.6 Wechselwirkungen in der Sensitivitätsanalyse

- Sobol-Indizes trennen Haupteffekt (S₁) und Gesamteffekt (S_T). **S_T − S₁** ist der Anteil, den ein Faktor nur
  über Wechselwirkungen beiträgt (Sobol 2001; Saltelli et al. 2008, 2010).
- Für ABM raten ten Broeke et al. (2016) und Borgonovo et al. (2022), Wechselwirkungen ausdrücklich zu prüfen und
  stochastisches Rauschen von Parametereffekten zu trennen. Razavi et al. (2021) und Pianosi et al. (2016) geben
  den Stand der Technik.
- Das Projekt rechnet Sobol bisher nur auf Stadtmittel im Grundszenario (`validierung/`).

**Folgerung:** Sobol bzw. S_T − S₁ zusätzlich auf **Gruppenmaße** rechnen. Wenn ein Faktor im Mittel wenig,
in G1 aber viel über Wechselwirkungen erklärt, ist das ein Hinweis auf die Hypothese.

---

## 3 Schwerpunkt: Compound-Effekte an den Rändern

### 3.1 Was die Literatur zur Hypothese sagt

**Theorie.**
- **Soziale Verwundbarkeit** ist räumlich und sozial ungleich verteilt und lässt sich aus Alter, Wohnform,
  Einkommen und Gesundheit erklären (Cutter et al. 2003; Fothergill & Peek 2004 für Armut).
- **Kumulative Benachteiligung**: Nachteile verstärken sich gegenseitig über die Zeit (DiPrete & Eirich 2006).
- **Syndemie**: Mehrere Belastungen wirken in benachteiligten Gruppen biologisch und sozial zusammen, nicht nur
  nebeneinander (Singer et al. 2017). Das ist begrifflich fast genau Marvins Hypothese.
- **Intersektionalität**: Gruppen sind keine Summe einzelner Merkmale. Kuran et al. (2020) wenden das auf
  Katastrophen an; Bauer (2014) beschreibt die Methodik für Gesundheitsdaten.

**Empirie zu Kälte, Alter und Strom.**
- Kälte verursacht in vielen Ländern mehr Todesfälle als Hitze (Gasparrini et al. 2015). Übersterblichkeit im
  Winter hängt in Europa stark von Wohnqualität ab (Healy 2003). Ältere sind bei Kälte besonders gefährdet
  (Hajat et al. 2007).
- **Energiearmut** schadet der Gesundheit über kalte Wohnungen (Liddell & Morris 2010; Thomson et al. 2017).
- **Allein leben** war in der Chicagoer Hitzewelle 1995 einer der stärksten Risikofaktoren (Semenza et al. 1996).
- **Stromabhängige Menschen** zu Hause (Beatmung, Sauerstoff u. a.) sind eine eigene Risikogruppe (Molinari et al.
  2017). In New York waren gerade verwundbare Haushalte schlechter vorbereitet (Dominianni et al. 2018).
- **Texas 2021:** Pflegeheime mit Strom- **und** Wasserausfall hatten erhöhte Sterblichkeit, solche mit nur einem
  Ausfall nicht (Downer et al. 2025). Haushalte mit medizinischen Geräten hatten doppelt so oft Ausfälle über
  24 h, waren aber nicht besser vorbereitet (Flores et al. 2022).
- **Ungleich verteilte Ausfälle:** Ausfälle durch Unwetter treffen sozial verwundbare Gebiete häufiger und
  länger (Do et al. 2023; Ganz et al. 2023).

**Gegenbefunde (ehrlich nennen).**
- Bei Flores et al. (2022) hatten Menschen ab 65 **seltener** lange Ausfälle und waren **besser** vorbereitet.
  Alter allein ist also kein sicherer Marker; es kommt auf die Kombination an (allein, pflegebedürftig, ohne Auto).
- Viele Befunde stammen aus den USA, beziehen sich auf Hitze oder auf Kreisebene. Die Übertragung auf Sankt
  Augustin im Winter ist eine **Annahme**.

**Zwischenfazit:** Die Hypothese ist gut begründet und überprüfbar. Für das Modell ist sie aber nur so gut wie
die Mechanismen, die Verwundbarkeit an Personen koppeln (Abschnitt 3.4).

### 3.2 Der Kern: Kopplung über die Person

Angenommen, Kälte erhöht den Schutzverlust und Herdenverhalten die Versorgungslücke, und beide addieren sich im
Stadtmittel genau. Dann kann trotzdem Folgendes gelten:

- Wenn **dieselben Menschen** von beiden getroffen werden (ohne Auto, allein, schlechte Dämmung), steigt der
  Anteil mit **gleichzeitig** Kälte und Unterversorgung überproportional.
- Rein rechnerisch ist der Mittelwert einer Summe immer die Summe der Mittelwerte. Die Wahrscheinlichkeit,
  dass beides zugleich über einer Schwelle liegt, hängt dagegen von der **Korrelation über Personen** ab.

Darum braucht das Design ein Maß für **Mehrfach-Deprivation** nach dem Zählansatz von Alkire & Foster (2011):
Für jede Person und Stunde zählt man, wie viele Mängel zugleich bestehen (unversorgt, ausgekühlt, Medikation
leer oder Akutfall unbehandelt, ohne Information). „Schwer depriviert“ ist, wer mindestens k = 2 Mängel
gleichzeitig hat.

Das ist der Punkt, an dem sich das Projekt vom bisherigen Stand abheben kann: **Wir messen den Compound-Effekt
nicht nur über Stressoren, sondern auch über Personen.**

### 3.3 Methoden, um heterogene Effekte zu messen

| Methode | Was sie zeigt | Quelle | Einsatz bei uns |
|---|---|---|---|
| **Gruppen-Aufschlüsselung** des Compound-Überschusses | IC_g = Y₁₁ − Y₁₀ − Y₀₁ + Y₀₀ je Gruppe g | VanderWeele & Knol 2014 | Kern der Haupthypothese |
| **Differenz der Interaktionen** | Δ = IC_G1 − IC_Mitte (Dreifach-WW Gruppe × S₁ × S₂) | Knol & VanderWeele 2012 | Haupttest |
| **Quantile statt Mittel** | Interaktion im 90. und 99. Perzentil der Personenbelastung | Koenker & Bassett 1978; Firpo 2007 | Verteilungsschwanz |
| **Expected Shortfall / CVaR** | mittlere Belastung der schwersten 10 % bzw. 1 % | Rockafellar & Uryasev 2000 | ein robustes Randmaß |
| **Ungleichheitsmaß** | Atkinson-Index der Belastung, mit Ungleichheitsaversion ε | Atkinson 1970 | Veränderung der Verteilung |
| **Lastanteil** | Anteil der Gruppe am Gesamt-Compound-Überschuss ÷ Bevölkerungsanteil | eigene, einfache Kennzahl | > 1 heißt „am Rand konzentriert“; gut erklärbar |
| **Intersektionale Schichten (MAIHDA)** | Mehrebenenmodell über Kreuzschichten, schrumpft kleine Gruppen | Evans et al. 2018; Merlo 2018 | erkundend, für Schnittmengen |
| **Kausaler Wald** | datengetriebene Suche nach Untergruppen mit großem Effekt | Wager & Athey 2018 | nur erkundend, Hypothesen für V3 |

**Zwei Fallen:**
- **Die Einheit ist der Lauf, nicht der Agent.** Agenten in einem Lauf hängen voneinander ab (Läden, Netz). KI und
  Bootstrap müssen über **Läufe** gehen, gepaart über gleiche Seeds. 56.060 Agenten sind nicht 56.060
  unabhängige Beobachtungen.
- **Gruppen nicht über das Ergebnis definieren.** Gruppen kommen nur aus Merkmalen vor dem Ausfall.

### 3.4 Gefahr: die Hypothese ins Modell einbauen

In einer Simulation folgt jedes Ergebnis aus den Annahmen. Wenn wir G1 einen Malus geben, „weil Ältere
verwundbar sind“, finden wir genau diesen Malus wieder. Das wäre kein Befund. Darum:

1. **Keine gruppenspezifischen Wechselwirkungs-Terme** in `abm.py`. Gruppen dürfen sich nur über **Mechanismen
   mit eigener Begründung** unterscheiden (Auskühlzeit aus Baujahr, Auto, Radio, Netzgröße, Mobilität).
2. **Mechanismus-Knockouts:** Jeden Pfad einzeln abschalten (Netz, Mobilität, Auskühlung) und zeigen, welcher
   den Randeffekt trägt. Das ist die eigentliche Erkenntnis: nicht *dass*, sondern *warum*.
3. **Platzhalter-Test:** Gruppenlabels innerhalb eines Laufs zufällig vertauschen (gleiche Größe). Die Verteilung
   von Δ unter vertauschten Labels zeigt, wie groß ein Effekt allein durch Zufall und Gruppengröße wäre.
4. **Modell vor der Auswertung einfrieren** (Git-Tag v2.0), damit niemand Mechanismen nachträglich in Richtung
   Hypothese stellt.

### 3.5 Multiple Testing

Mögliche Vergleiche: 4 Gruppen × 21 Zweifach-WW × 3 Maße = 252, dazu Dreifach-WW und Kältestufen. Ohne Regel findet man immer
etwas. In einer Simulation sind p-Werte zudem fast bedeutungslos, weil man sie mit mehr Läufen beliebig klein
macht (White et al. 2014). Daher:

- **Eine** Haupthypothese mit vorab festgelegter **Mindestrelevanz** δ (SESOI). Entscheidung über das
  95-%-KI gegenüber δ, wie bei einem Äquivalenztest (Lakens 2017). Drei Ausgänge sind möglich: bestätigt
  (KI ganz über δ), widerlegt (KI ganz unter δ bzw. innerhalb ±δ) oder unklar.
- **Gestuftes Vorgehen (Gatekeeping):** Nur wenn die Haupthypothese hält, werden die Gruppen einzeln mit
  Holm-Korrektur betrachtet (G2–G4, Design A).
- **Alles Weitere erkundend**, mit FDR-Kontrolle nach Benjamini & Hochberg (1995) oder gleichzeitigen
  Bootstrap-Intervallen (Romano & Wolf 2005). Alternativ hierarchisch schrumpfen statt korrigieren
  (Gelman et al. 2012), was zu MAIHDA passt.
- **Glaubwürdigkeit von Untergruppen** nach Sun et al. (2010) und Wang et al. (2007): vorab benannt, Richtung
  vorhergesagt, wenige Gruppen, konsistent über Maße, plausibler Mechanismus.

### 3.6 Sauber präregistrieren

Das Projekt hat schon eine lokale Präregistrierung mit SHA-256 (`validierung/praeregistrierung_2026-12-17.md`).
Für V2 empfehle ich einen **Nachtrag mit öffentlichem Zeitstempel** (OSF), aufgebaut nach ADEMP für
Simulationsstudien (Morris et al. 2019; Vorlage Siepe et al. 2024) und dem Grundgedanken von Nosek et al.
(2018). Inhalt:

1. **Modellstand:** Git-Tag und Hash von `abm.py`, `szenario.json` und Bevölkerungs-Replikaten.
2. **Faktoren und Stufen** mit Begründung (Abschnitt 4).
3. **Gruppen** als Code (die Definitionen aus 1.4), vor jedem Lauf festgelegt.
4. **Maße:** primär, sekundär, mit Schwellen (k = 2 Mängel, 12 h).
5. **Haupthypothese**, Skala (additiv), δ, Entscheidungsregel, Laufzahl und Abbruchregel.
6. **Pilot:** was vorab gerechnet wurde und wozu (nur Streuung und Grundniveau, **keine** Gruppenkontraste ansehen).
7. **Platzhalter-Test und Knockouts** als feste Bestandteile.
8. **Was als Widerlegung gilt.** Auch „die Ränder tragen keinen überproportionalen Compound-Effekt“ ist ein
   berichtbares Ergebnis.
9. **Zweistufig:** Teil 1 (Gruppen, Maße, Hypothese, δ, Regel der Vorprüfung) vor jedem V2-Lauf; Teil 2
   (endgültige Faktorliste nach der Vorprüfung, Laufzahl, Modell-Tag) vor dem Hauptlauf (Abschnitt 4.2a).
10. Abweichungen werden im Paper als solche gekennzeichnet. Ergänzend ODD (Grimm et al. 2020).

---

## 4 Faktoren für Version 2

### 4.1 Sieben Faktoren (Stufe 0 = R0)

| Kürzel | Faktor | Stufen | Typ (Zscheischler 2020) | Pfad zur Person | Neu in V2? |
|---|---|---|---|---|---|
| **K** | Kältewelle ab 36 h | **3 Stufen:** 0 = keine (3/0 °C wie R0); 1 = −8 °C tags/−12 °C nachts (wie B1); 2 = −12 °C tags/−15 °C nachts (prüfen) | zeitlich zusammengesetzt | Auskühlung, Pflege, Akkus, gefrorene Leitungen | Kopplungen neu |
| **W** | Späte Warnung | 3 h / 12 h (wie B2) | vorkonditioniert | weniger Vorlauf, Leuchtturm unbekannt | nein |
| **H** | Herdeneffekt | ×1 / ×2 (wie B3), in V2 über Netzkanten | multivariat (Verhalten) | Läden leer, bevor Immobile kommen (G1, G3) | Netz neu |
| **F** | Feuerwehr gebunden | verstärkte Leuchttürme / 1 Kraft **und** Einsatzlast steigt mit Kälte (ersetzt B4) | Kaskade über geteilte Ressource | Leuchtturm, Trinkwasserausgabe und Wärmestube schwächer (G1, G2) | ja |
| **N** | Nachbarschaftshilfe geschwächt | Hilfebudget voll / halbiert (z. B. Ferien, Feiertag) | soziale Vorkonditionierung | Alleinlebende werden nicht nachgesehen (G1) | ja |
| **M** | Mobilfunk großflächig | Berlin-Kurve / „ohne Aggregat-Nachschub“ (Variante in `szenario.json`) | Infrastruktur-Kaskade | keine App, kein Notruf; trifft Menschen ohne Radio | nein (Variante) |
| **A** | **Wasserausfall** | 0 = wie heute (5 % ohne Leitungswasser ab 24 h, 15 % ab 48 h, obere Stockwerke zuerst); 1 = Pumpen und Druckerhöhung ohne Notstrom-Nachschub, z. B. 50 % ab 24 h, 80 % ab 48 h (**Annahme, beim Versorger prüfen**) | Infrastruktur-Kaskade | Trinkwasser, Hygiene, Medikamente; Wasser holen am Leuchtturm fällt Immobilen schwer (G1, G2, G3) | Stufe 1 neu |

**Warum Wasser:** Texas 2021 zeigt den deutlichsten Compound-Effekt bei einer Randgruppe gerade für **Strom ×
Wasser**: In Pflegeheimen stieg die Sterblichkeit nur bei beiden Ausfällen zugleich (Downer et al. 2025). Busby et
al. (2021) beschreiben, wie sich der Kälte-Blackout über die Wasserversorgung fortsetzte. Im Modell ist Wasser
heute nur ein schwacher Randfaktor (`daten/szenario.json` → `wasser`; Köpenick 2019 und Berlin blieben
weitgehend stabil). Darum ist Stufe 1 bewusst ein Stresstest.

**Warum Mobilfunk bleibt:** Er koppelt an W (Warnung über App) und an N (digitale Gruppen) und trifft vor allem
Menschen ohne Batterieradio. In V1 verlagerte ein robuster Mobilfunk sogar Last zum Leuchtturm (Nachtrag 11b).

**Warum Kälte in 3 Stufen:** Zwei Stufen zeigen nur „mehr oder weniger“. Mit drei Stufen sieht man, ob die Wirkung
mit der Kälte **linear** steigt oder ab einer Schwelle **abknickt** (quadratischer Kontrast). Eine feine
Dosis-Wirkung liefert erst Design C. Stufe 2 ist für das Rheinland streng; wie oft solche Nächte vorkommen, sollte
mit DWD-Daten belegt werden (prüfen).

**Warum B4 nicht einfach rausfliegt:** B4 wirkt im Stadtmittel kaum, weil wenige den Leuchtturm nutzen. Genau diese
wenigen sind vermutlich der Rand. B4 geht darum in **F** auf.

### 4.2 Strukturschalter und Winter-Kopplungen

**S = Winter-Kopplungen an/aus.** Bei Frost: kürzere Akkulaufzeit, mehr Einsätze (bindet F), Pflegebedürftige
werden häufiger Akutfälle, **Leitungen frieren in ausgekühlten Wohnungen ein** (koppelt K an A). Das ist
Modellstruktur-Unsicherheit, kein Stressor. Der Hauptlauf rechnet mit S = an (beste Schätzung), der
Kopplungstest wiederholt den vollen Plan mit S = aus. Die Größe der Kopplungen ist **unsicher (prüfen)** und
braucht Werte mit Begründung in `szenario.json`.

### 4.2a Vorprüfung: Faktoren streichen, die nicht wirken

Ein Faktor ohne Wirkung macht den Plan doppelt so groß und liefert nur Rauschen. Er wird deshalb vor dem Hauptlauf
nach einer **vorab registrierten Regel** gestrichen.

- **Läufe:** R0; jeder Faktor einzeln auf Stufe 1 (Kälte zusätzlich auf Stufe 2); „alle an“; und jeder Faktor
  einzeln **ausgeschaltet** aus „alle an“. Das sind 17 Zellen × 30 Läufe = 510 Läufe, V2 geschätzt ca. 9 min.
- **Warum auch „aus alle an“:** Ein Faktor kann allein wirkungslos sein und nur in Kombination wirken. B4 ist
  genau so ein Fall. Wer nur von R0 aus prüft, streicht womöglich den Faktor, um den es geht.
- **Warum auch die Hauptgruppe:** Sonst streicht man einen Faktor, der im Mittel nichts tut, am Rand aber viel.
- **Regel:** Gestrichen wird nur, wenn das 95-%-KI des Effekts in **beiden** Lagen (aus R0 und aus „alle an“) und
  für **Stadtmittel und G1** ganz innerhalb von ±δ_v liegt (Äquivalenz, Lakens 2017). Vorschlag δ_v = 1
  Prozentpunkt auf Y1 bzw. 0,5 h auf Y2. „Unklar“ heißt: bleibt drin.
- **Was man dabei nicht ansieht:** Die Vorprüfung schaut nur auf Einzeleffekte, nicht auf Wechselwirkungen und
  nicht auf Δ (die Haupthypothese). So bleibt die Haupthypothese unberührt.
- **Folge:** Jeder gestrichene Faktor halbiert den Plan (Kälte gestrichen: ÷3). Die endgültige Faktorliste
  wird im zweiten Teil der Präregistrierung festgeschrieben (Abschnitt 3.6, zweistufig).

### 4.3 Hebel (für den RDM-Teil)

- D1 Vorsorge nach BBK, D4 besonnene Bevölkerung (aus V1).
- **Neu, auf die Ränder gezielt** (Vorschläge, Wirkung unbelegt):
  - L1 aufsuchende Hilfe: Nachsehen bei Alleinlebenden ab 75 durch Ehrenamt oder Pflegedienst (Welfare-Check).
  - L2 mobile Wärmestube oder Wärmebus für wärmeverwundbare Haushalte und G2.
  - L3 Entlastung der Feuerwehr am Leuchtturm durch Hilfsorganisationen.

### 4.4 Maße auf Personenebene (Voraussetzung im Code)

`abm.py` gibt heute nur Stadtmittel aus. Für alles Folgende braucht V2 eine Ausgabe **je Lauf und Gruppe**
(nicht je Agent, damit keine großen Dateien entstehen). Vorschlag:

| Maß | Definition | Rolle |
|---|---|---|
| **Y1 Schwere Mehrfach-Deprivation** | Anteil mit ≥ 12 h am Stück mit mindestens 2 Mängeln gleichzeitig (unversorgt, ausgekühlt, Medikation leer/Akut unbehandelt, ohne Information) | **primär** |
| Y2 Deprivations-Personenstunden | Summe über Stunden der Zahl gleichzeitiger Mängel | sekundär, additiv |
| Y3 Versorgungsverlust | wie V1, jetzt je Gruppe | sekundär, Anschluss an V1 |
| Y4 Schutzverlust | wie V1, je Gruppe | sekundär |
| Y5 Gesundheit | unbehandelte Akutfälle je 1.000 | sekundär, wenn Gesundheit in V2 gebaut ist |
| Verteilung | p50, p90, p99, CVaR₁₀ der Personenbelastung Y2; Atkinson ε = 1 | Rand ohne Gruppen |

Die Personenbelastung braucht dafür nur ein Histogramm je Lauf (z. B. 0–72 h in 1-h-Klassen), nicht jede Person.

---

## 5 Drei Designvorschläge

Rechenzeit: Ein Lauf braucht heute 2,2–2,8 s auf einem Kern, gerechnet wird auf 8 Kernen (ca. 600 MB je
Prozess). Für V2 mit Netz, Hilfe und Gesundheit nehme ich **3× langsamer** an, also rund 8 s je Lauf. Das ist
**geschätzt (prüfen)**; vor dem Endlauf sollte ein Zeittest stehen.
Formel: Laufzeit ≈ Läufe × Sekunden je Lauf ÷ 8.

### Design A: Vollfaktorieller Plan 3 × 2⁶ mit Gruppen-Auswertung (bestätigend)

| Punkt | Inhalt |
|---|---|
| Faktoren | K (3 Stufen), W, H, F, N, M, A (je 2 Stufen) |
| Plan | 3 × 2⁶ vollfaktoriell = **192 Zellen**. Alle Haupteffekte und alle Wechselwirkungen bis zur Siebenfach-WW sind ohne Vermengung schätzbar; Kälte zusätzlich mit linearem und quadratischem Anteil |
| Läufe Hauptlauf | 30 je Zelle, gepaart (gleiche Seeds in allen Zellen) → **5.760 Läufe** |
| Kopplungstest | derselbe volle Plan mit S = aus → weitere 5.760 Läufe |
| Vorprüfung | 510 Läufe (Abschnitt 4.2a) |
| Zusätze | 3 Mechanismus-Knockouts auf „alle an“ und R0 (180 Läufe); Hebel D1, D4, L1, L2, L3 auf R0 und „alle an“ (300 Läufe); Platzhalter-Test ohne neue Läufe |
| **Summe** | **ca. 12.500 Läufe** |
| Rechenzeit | Hauptlauf: V1-Tempo ca. 34 min, V2 geschätzt ca. **1,6 h**. Alles zusammen: V1 ca. 73 min, V2 geschätzt ca. **3,5 h** (prüfen; Zeittest vor dem Endlauf) |
| Speicher | 8 Prozesse × ca. 600 MB, wie heute |
| Maße | Y1 primär; Y2–Y5; Quantile, CVaR, Atkinson, Lastanteil |
| Gruppen | G1 (Haupt), G2–G4 (sekundär), Mitte (Referenz); weitere nur erkundend (Abschnitt 1.4) |
| Haupthypothese | Δ = IC_G1 − IC_Mitte für den **Gesamt-Compound** (alle Stressoren an gegen Summe der Einzeleffekte, bei Kältestufe 1 wie in V1) auf Y1, additive Skala, Δ > δ. Kältestufe 2 sekundär |
| Mindestrelevanz | Vorschlag δ = 2 Prozentpunkte auf Y1 (nach Pilot festlegen, vor Präregistrierung) |
| Mehrfachtests | Hauptgruppe G1 ohne Korrektur (eine Haupthypothese). G2–G4 nur, wenn G1 entschieden ist, dann mit **Holm-Korrektur** über die drei Gruppen. Alles Weitere erkundend mit FDR (Abschnitt 3.5) |

**Genauigkeit (Abschätzung).** Ein 2×2-Kontrast streut im Stadtmittel um 0,52 h je Lauf. Für G1 (5 % der
Bevölkerung) erwarte ich grob die vier- bis fünffache Streuung, rund 2 h (**Annahme**, aus 1/√Anteil; im Pilot messen). Im
vollfaktoriellen Plan wird jede Zweifach-WW über alle 48 Stufenkombinationen der übrigen Faktoren gemittelt; der
Standardfehler ist dann etwa 2 h / √(30 × 48) ≈ 0,05 h. Ein **einzelner** Kontrast in einer festen Lage (z. B. der
Gesamt-Compound) hat dagegen etwa 2 h / √30 ≈ 0,37 h, das KI also ±0,7 h. Wenn das im Pilot zu breit ist, für die
wenigen Zellen der Haupthypothese (R0, die 7 Einzelzellen, „alle an“) auf 60 Läufe erhöhen (+9 × 30 = 270 Läufe).

**Holm in einfachen Worten:** Die kleinste der drei Abweichungen muss das strengste Niveau schaffen (α/3), die
nächste α/2, die letzte α. Bei der KI-Logik heißt das: 98,3-, 97,5- und 95-%-Intervalle gegen δ.

**Notbehelf, nur falls die Rechenzeit explodiert** (über ca. 30 s je Lauf in V2): erst Laufzahl auf 20 senken,
dann den Kopplungstest nur für Kältestufe 1 und 2 rechnen (128 statt 192 Zellen). Erst danach wäre ein
fraktioneller Plan für die sechs zweistufigen Faktoren (2⁶⁻¹, Auflösung VI) denkbar. Er würde Wechselwirkungen
ab der Vierfach-Stufe vermengen. Ein D-optimaler Plan setzt ein vorab gewähltes Modell voraus und ist darum für
eine Hypothese über unbekannte Wechselwirkungen ungeeignet. **Empfohlen wird beides nicht.**

**Stärken:** Goldstandard, alle Wechselwirkungen, Schwellen bei der Kälte sichtbar, klare Präregistrierung, direkt
vergleichbar mit V1 (K Stufe 1, W, H wie B1–B3).
**Schwächen:** Bis auf Kälte nur zwei Stufen je Faktor; das Ergebnis hängt an der Wahl der Stufe 1 (darum
Begründung je Stufe in `szenario.json`).

### Design B: Storylines (zur Darstellung)

| Punkt | Inhalt |
|---|---|
| Idee | 4–5 erzählbare Verläufe, jeweils ein Punkt im Faktorraum, verankert an Berlin 2025 |
| Beispiele | „Januarabend, Frost, späte Warnung“ (K+W+M); „Feiertag: Nachbarn weg, Feuerwehr im Dauereinsatz“ (K+N+F); „Gerüchte und Hamsterkäufe“ (H+M+W); „Schlimmster glaubwürdiger Fall“ (alle) |
| Läufe | je 50 → 200–250 Läufe, wenige Minuten |
| Maße | dieselben wie A, dazu Zeitverlauf je Gruppe für Grafiken und die Karte |
| Stärken | verständlich für DLR, Website und Paper; zeigt den Verlauf, nicht nur Endwerte |
| Schwächen | schätzt keine Wechselwirkung, Auswahl wirkt willkürlich, wenn sie nicht aus A oder C abgeleitet ist |

Wenn die Storylines aus den Ergebnissen von A und C abgeleitet werden (Lempert et al. 2006), entfällt die
Willkür. Dann sind sie fast gratis, weil die Zellen aus A schon gerechnet sind.

### Design C: Exploratory Modeling mit Scenario Discovery und RDM (erkundend)

| Punkt | Inhalt |
|---|---|
| Faktoren | 12 stetige: die 6 Stressoren als Dosis (Kältebeginn 12–60 h und Stärke; Warnzeit 1–24 h; Herdenfaktor 0,5–3; Kräfte je Leuchtturm 0,5–3; Hilfebudget 0–1,5; Mobilfunkkurve) und 6 unsichere Parameter (Notstrom Läden, Diesel-Stunden, `bbk_anteil` 5–20 %, `batterieradio_anteil` 0,25–0,5, Kenntnis Leuchtturm, Akutrate). Bereiche teils aus `validierung/faktoren.py` |
| Plan | Sobol-Folge oder LHS, **1.000 Punkte × 3 Läufe = 3.000 Läufe** |
| Rechenzeit | V1-Tempo ca. 17 min; V2 geschätzt ca. **50 min** |
| Auswertung 1 | **PRIM auf „verdeckte Krise“**: Y1 in G1 über Schwelle, während Y1 im Stadtmittel unter Schwelle bleibt. Ergebnis sind Kästen wie „Warnung > 9 h und Hilfebudget < 0,6“ |
| Auswertung 2 | Multiclass Scenario Discovery (Jafino & Kwakkel 2021): Welche Gruppe kippt zuerst wo? |
| Auswertung 3 | Emulator (z. B. Gauß-Prozess) auf den 3.000 Läufen, dann Sobol S₁ und S_T je Gruppe; S_T − S₁ = Anteil Wechselwirkung |
| RDM | 5 Hebel × 200 Punkte × 3 Läufe = 3.000 Läufe (V2 ca. 50 min). Robustheit **je Gruppe**: Anteil der Welten, in denen Y1 in jeder Gruppe unter 5 % bleibt; dazu Regret |
| Werkzeug | EMA Workbench (Python, Kwakkel 2017) kann PRIM und Sampling; passt zu unserem Code |
| Stärken | findet Lagen, an die niemand gedacht hat; Dosis statt zwei Stufen; Hebel „robust für wen“ |
| Schwächen | erkundend, keine Bestätigung; braucht klare Schwellen; mehr Rechenzeit; Ergebnis schwerer zu erklären |

Optional, falls der Emulator nicht reicht: Sobol direkt nach Saltelli mit N = 256 und k = 12 sind
256 × 14 = 3.584 Punkte × 2 Läufe = 7.168 Läufe (V2 geschätzt ca. 2 h).

### Vergleich

| | A vollfaktoriell | B Storylines | C Exploratory/RDM |
|---|---|---|---|
| Testet die Hypothese bestätigend | **ja** | nein | nein (erzeugt Hypothesen) |
| Findet Unerwartetes | wenig | nein | **ja** |
| Verständlich für Laien | mittel | **hoch** | mittel |
| Läufe | ca. 12.500 (Hauptlauf 5.760) | ca. 250 | 3.000 (+3.000 RDM) |
| Rechenzeit V2 (geschätzt) | ca. 3,5 h (Hauptlauf 1,6 h) | Minuten | ca. 1 h 40 min |
| Neuer Code | Gruppenausgabe, F, N, A Stufe 1, S | wenig | Sampling, PRIM, Emulator |

---

## 5b Modul B: Herdenschutz durch Vorsorge

(Nicht zu verwechseln mit Design B „Storylines“.) Stand 18.12.2026, auf Marvins Wunsch. Nur Plan, kein Code.

### 5b.1 Die Frage

**Marvins Idee:** Wenn viele Haushalte nach BBK vorsorgen, brauchen sie Läden, Leuchttürme und Helfer weniger.
Diese Kapazität steht dann denen zur Verfügung, die selbst nicht vorsorgen können. Die Menschen am Rand wären
damit **indirekt** geschützt, ähnlich wie bei der Herdenimmunität.

**Kernaussage, auf die das Modul optimiert ist:**
> *Schützt die Vorsorge der Mehrheit Alleinlebende ab 75, die selbst nicht mehr vorsorgen, und ab welcher
> Vorsorgequote? Hält dieser Schutz, wenn Kälte, Wasser- und Mobilfunkausfall dazukommen?*

**Vorräte und Kennen sind kein Gegensatz.** Die BBK-Vorsorge ist ein Bündel aus Vorräten (Essen, Wasser,
Medikamente), Information (Batterieradio) und Bargeld. Jeder Teil kann anderen auf einem eigenen Weg helfen. Das
Modul fragt deshalb nicht „Vorräte *oder* Kennen“, sondern **wie viel über welchen Weg läuft und ob sich die Wege
gegenseitig verstärken** (Abschnitt 5b.5).

### 5b.2 Was Version 1 schon zeigt (simuliert, nachgerechnet aus `laeufe_bbk_dosis.csv`)

In V1 werden BBK-Haushalte zufällig ergänzt. Wer vorsorgt, ist per Definition nie unversorgt (≥ 10 Tage
Vorrat). Ein **indirekter** Effekt zeigt sich deshalb nur bei denen, die **nicht** vorsorgen: Ihr Risiko,
≥ 12 h am Stück unversorgt zu sein, ist Anteil ÷ (1 − Quote). Gepaart über Seeds, je 10 Läufe:

| Vorsorgequote | 10 % | 30 % | 50 % | 70 % | 90 % |
|---|---|---|---|---|---|
| R0: Risiko der Nicht-Vorsorgenden, Veränderung gegenüber 0 % | −0,2 pp | −1,2 pp | −2,5 pp | −3,9 pp | **−5,8 pp** (≈ −20 % relativ) |
| C3 (Worst Case V1): dasselbe | +0,05 pp | −0,2 pp | −0,3 pp | −0,8 pp | −1,7 pp |

Standardfehler je Wert 0,06–0,33 pp. **Lesart:** Im Grundszenario gibt es schon in V1 einen indirekten Schutz,
der fast linear mit der Quote wächst. Unter Compound-Last ist er viel schwächer und setzt erst ab etwa 60 % ein.
Das sieht nach einer **Schwelle** aus. Das ist ein Hinweis, kein Befund: V1 kennt nur den Kapazitätsweg,
betrachtet alle Nicht-Vorsorgenden (nicht G1) und hat nur 10 Läufe je Stufe.

**Gegenhinweis aus V1 (Nachtrag 11b):** Mit Vorsorge erfahren mehr Menschen über ihr Batterieradio von den
Leuchttürmen, und die Spitzenlast dort **steigt** (K max 3,8 statt 2,2). Mehr Vorsorge kann den Rand also auch
**verdrängen**. Das Modul muss diese Richtung ausdrücklich zulassen (zweiseitig testen).

### 5b.3 Begriffe aus der Impf-Forschung

Halloran & Struchiner (1991, 1995) unterscheiden bei Impfungen Effekte, die man übertragen kann:

| Effekt | Bei Impfung | Bei uns |
|---|---|---|
| **direkt** | Geimpfte gegen Ungeimpfte, bei gleicher Impfquote | Vorsorgende gegen Nicht-Vorsorgende, bei gleicher Quote |
| **indirekt** (Herdeneffekt) | Ungeimpfte bei hoher gegen niedrige Quote | **Nicht-Vorsorgende in G1 bei hoher gegen niedrige Quote der anderen** |
| **total** | Geimpfte bei hoher Quote gegen Ungeimpfte bei niedriger | Vorsorge plus hohe Quote gegen beides nicht |
| **gesamt** (overall) | Durchschnitt aller bei hoher gegen niedriger Quote | Stadtmittel |

Dass das eigene Ergebnis von der Behandlung anderer abhängt, heißt **Interferenz**. Hudgens & Halloran (2008)
haben die Effekte dafür kausal sauber definiert, mit zweistufiger Zuteilung: erst eine Quote je Gruppe, dann
die Personen. Tchetgen Tchetgen & VanderWeele (2012) und Aronow & Samii (2017) verallgemeinern das.
Benjamin-Chung et al. (2018) geben einen Überblick über Spillover-Designs. ABM sind dafür ideal, weil man
**dieselbe Welt** mit anderer Quote noch einmal rechnen kann. Halloran et al. (2008) haben so indirekte Effekte
von Pandemie-Maßnahmen in Agentenmodellen geschätzt. In der Ökonomie heißt die Struktur **Interdependent
Security**: Der eigene Schutz hängt vom Schutz der anderen ab (Kunreuther & Heal 2003). Zur Herdenimmunität
allgemein: Fine, Eames & Heymann (2011).

**Wichtiger Unterschied zur Impfung:** Bei uns läuft der indirekte Effekt nicht über Ansteckung, sondern über
**geteilte knappe Ressourcen** und **Hilfe**. Er kann auch negativ sein (Verdrängung, 5b.2).

### 5b.4 Design

**Grundprinzip: Die Vorsorge der Zielgruppe wird festgehalten, nur die der anderen variiert.** Dann ist jede
Veränderung in der Zielgruppe ein rein indirekter Effekt.

**Arm 1 (Haupt): G1 fest.** Die 2.825 Personen in G1 behalten in allen Läufen genau ihren Vorsorgestatus aus dem
Ausgangspunkt (Status quo, Regler 10 %; gleiche Personen über gleiche Seeds). Alle anderen Haushalte
(ca. 95 % der Bevölkerung) werden auf die Quote α gebracht.

**Arm 2 (sekundär): G1–G4 fest.** Alle Haushalte mit einem Mitglied aus G1–G4 (48,4 % der Personen) bleiben
fest, nur die übrigen 14.506 Haushalte (51,6 %) variieren. So lässt sich der Spillover auf G2–G4 messen, und es
zeigt sich, was passiert, wenn „nur die Mitte“ vorsorgt.

**Verschachtelte Zuteilung (wichtig für die Genauigkeit):** Je Seed bekommen die Haushalte eine feste
Zufallsreihenfolge. Bei Quote α sorgen die ersten α vor. Wer bei 50 % vorsorgt, sorgt also auch bei 80 % vor.
So entsteht je Lauf eine glatte, monotone Kurve, und Unterschiede zwischen Stufen sind fast frei von Zufall
(gemeinsame Zufallszahlen).

| Faktor | Stufen | Begründung |
|---|---|---|
| **α Vorsorgequote der anderen** | **21 Stufen** 0, 5, 10, …, 100 % (gleichmäßiges Gitter) | Gitter statt weniger Stufen, damit eine Schwelle sichtbar und schätzbar wird; 5-%-Abstand reicht für ein KI der Schwelle von etwa ±10 pp (prüfen im Pilot) |
| **L Last** | R0 / „alle Stressoren an“ (aus Design A) | Hält der Schutz unter Compound-Last? |
| **V Verteilung der Vorsorge** | gleichmäßig zufällig / **sozial geklumpt** / nah am Rand | siehe unten |

**Verteilung der Vorsorge (V).**
- *gleichmäßig:* wie V1, jeder Haushalt hat dieselbe Chance. Referenz, aber unrealistisch.
- *sozial geklumpt (realistisch, Hauptfall):* Vorsorge ist ungleich verteilt. Sie hängt mit Einkommen, Bildung,
  Wohneigentum, Erfahrung und Alter zusammen; Menschen mit Behinderung und ältere Menschen mit Einschränkungen
  sind seltener vorbereitet (Kohn et al. 2012; Al-Rousan et al. 2014). Schutzverhalten folgt auch sozialen
  Normen (Bubeck et al. 2012). Durch Homophilie und Wohnsegregation ballen sich solche Merkmale räumlich
  (McPherson et al. 2001). Umsetzung: Neigung zur Vorsorge über ein Logit-Modell aus `eigentuemer`, `auto`,
  Alter und Haushaltsgröße plus ein Zufallseffekt je 100-m-Zelle; die Gesamtquote α bleibt gleich. Die Stärke
  der Klumpung wird als Moran's I berichtet; die Gewichte sind **Annahmen (prüfen)**.
- *nah am Rand (Politik-Variante):* Haushalte in der Nachbarschaft bzw. im Netz von G1 sorgen zuerst vor
  („Vorsorge-Patenschaft“). Nur im Grundszenario und Arm 1. Diese Variante verbindet das Modul mit dem Hebel L1.

**Erwartung, die die Wege trennt:** Der Kapazitätsweg wirkt über die ganze Stadt (Läden und Leuchttürme werden
geteilt), der Hilfe- und Informationsweg wirkt lokal über Nachbarn. Hängt der Schutz stark von V ab, läuft er
lokal; hängt er kaum davon ab, läuft er über Kapazität.

### 5b.5 Wege zerlegen: Kapazität, Hilfe, Information

Drei Wege, über die die Vorsorge anderer bei G1 ankommen kann:

| Weg | Was passiert | Knockout (Weg blockiert) |
|---|---|---|
| **KAP Kapazität** | Vorsorgende kaufen, holen Wasser und gehen seltener zum Leuchtturm; Lager und Schlangen bleiben frei | „Phantomnachfrage“: Vorsorgende belegen Läden, Wasserausgabe und Leuchtturm weiter so, als hätten sie nicht vorgesorgt. Ihr eigener Nutzen bleibt, der Nutzen für andere fällt weg |
| **HIL Hilfe** | Vorsorgende haben Vorrat übrig und Zeit, nach Nachbarn zu sehen (V2-Netz, Hilfebudget) | Hilfebudget der Vorsorgenden so groß wie ohne Vorsorge |
| **INF Information** | Batterieradio: Vorsorgende geben Warnung und Leuchtturm-Orte weiter („Kennen“) | Weitergabe aus dem Batterieradio an Netzkontakte abgeschaltet |

**Plan:** 2³ vollfaktoriell über die drei Knockouts (8 Zellen) bei α = 10 % (Referenz), 50 % und 90 %, beide
Lasten, Arm 1, sozial geklumpt. Daraus folgt:
- **Beitrag je Weg**, gemittelt über die Schaltzustände der anderen Wege. Das entspricht einer Shapley-Zerlegung
  und hängt nicht von der Reihenfolge ab.
- **Komplementarität** = Wechselwirkung der Wege. Ist der Schutz mit allen Wegen größer als die Summe der
  einzelnen Wege, verstärken sie sich gegenseitig. Das ist die Simulationsentsprechung der 4-Wege-Zerlegung von
  Mediation und Interaktion (VanderWeele 2014).
- Hinweis: INF kann auch **schaden** (Verdrängung am Leuchtturm, 5b.2). Dann ist sein Beitrag negativ.

**Bündel-Zerlegung (welcher Teil des BBK-Ratgebers trägt?):** Die anderen bekommen bei α = 50 % und 90 % nur
Vorräte, nur Information (Radio, Bargeld) oder beides. Zusammen mit „nichts“ (α = 10 %) ist das ein 2×2 je Quote.
Die Wechselwirkung zeigt, ob Vorräte und Kennen sich ergänzen.

### 5b.6 Maße

- **Hauptmaß:** Y1 (schwere Mehrfach-Deprivation) bei den **nicht vorsorgenden** Mitgliedern von G1, wie in
  Design A. Bei G1 ist das fast die ganze Gruppe.
- **Indirekter Effekt:** IE_G1(α) = Y1_G1(α) − Y1_G1(10 %), gepaart je Seed. Negativ heißt Schutz.
- Sekundär: dasselbe für G2–G4 (Arm 2), Y2–Y5, direkter Effekt in der Mitte, Stadtmittel (overall),
  Spitzenlast am Leuchtturm (für die Verdrängung).

### 5b.7 Hypothesen, die man widerlegen kann

Mindestrelevanz δ_B = max(2 pp; 10 % des Grundniveaus Y1_G1 bei α = 10 %). Das Grundniveau wird im Pilot
gemessen, nur bei α = 10 %, ohne auf IE zu schauen.

| Nr. | Hypothese | Kontrast | Gilt als bestätigt | Gilt als **widerlegt** |
|---|---|---|---|---|
| **H-B1 (Haupt)** | Vorsorge der anderen schützt G1 indirekt | IE_G1(80 %), R0, sozial geklumpt, Arm 1 | obere KI-Grenze < −δ_B | **KI ganz in ±δ_B: kein Herdenschutz.** KI ganz über +δ_B: **Verdrängung** statt Schutz |
| H-B2 | Es gibt eine Schwelle | IE_G1(α) über alle 21 Stufen; segmentierte Regression (Muggeo 2003) | Steigungsänderung mit KI ohne 0, mindestens 50 % der Anfangssteigung, Schwelle ψ zwischen 15 % und 85 % | KI der Steigungsänderung in ± der Relevanz: linear, keine Schwelle |
| H-B3 | Unter Compound-Last ist der Schutz schwächer und setzt später ein (Richtung aus V1 vorhergesagt) | IE(80 %) „alle an“ − IE(80 %) R0; ψ_alle an − ψ_R0 | Differenz > δ_B bzw. ψ später | Differenz in ±δ_B |
| H-B4 | Klumpung schwächt den Schutz für G1 | IE(80 %) geklumpt − gleichmäßig | Differenz > δ_B | in ±δ_B |
| H-B5 | Die Wege verstärken sich (Komplementarität) | Wechselwirkung KAP × HIL (und × INF) bei 80 % | Wechselwirkung < −δ_B/2 (mehr Schutz) | in ±δ_B/2 |

**Schwelle schätzen:** Segmentierte Regression mit einem Knick ψ nach Muggeo (2003). Test auf Existenz eines
Knicks mit dem Score-Test von Muggeo (2016) bzw. dem Bootstrap unten. Als Sensitivität: linear, logistisch und
zwei Knicke, verglichen über Kreuzvalidierung über Läufe. Das Hauptmodell (ein Knick) wird vorab festgelegt.

### 5b.8 Statistik

- **Einheit ist der Lauf.** Ein Lauf liefert eine ganze Kurve IE(α). KI per **Bootstrap über ganze Kurven**
  (Läufe ziehen), damit die Abhängigkeit über α erhalten bleibt. Für ψ und die Steigungen ebenso.
- **MCSE** (Monte-Carlo-Standardfehler) zu jeder Zahl berichten (Koehler et al. 2009; Morris et al. 2019).
  Ziel: MCSE ≤ δ_B/4.
- **Laufzahl über Power:** In V1 streut der indirekte Effekt bei 80 % über alle ~11.000 Nicht-Vorsorgenden um
  0,44 pp je Lauf. Für G1 (2.825 Personen) erwarte ich etwa das Doppelte, rund 0,9 pp (**Annahme**, aus der Wurzel
  des Größenverhältnisses; in V2 wegen Netz eher mehr, im Pilot messen). Mit **30 Läufen** ist das 95-%-KI dann
  etwa ±0,3 pp breit. Das ist weit unter δ_B ≥ 2 pp. Ein wahrer Schutz von 2 pp würde praktisch sicher erkannt,
  und auch „kein Effekt“ (Äquivalenz) wäre sicher nachweisbar. Selbst bei dreifacher Streuung reichen 30 Läufe
  (KI ±1 pp). Die Laufzahl ist fest (keine Abbruchregel im bestätigenden Teil).
- **Mehrfachtests:** Im Projekt gibt es dann **zwei** Haupthypothesen (Design A und H-B1). Beide auf
  **α = 0,025** (Bonferroni, also 97,5-%-KI). H-B1 für G2–G4 und H-B2 bis H-B5 bilden die sekundäre Familie mit
  Holm-Korrektur, nur ausgewertet, wenn H-B1 entschieden ist. Alles andere ist erkundend (FDR).
- **Keine p-Werte als Entscheidung** (White et al. 2014), sondern KI gegen δ_B wie beim Äquivalenztest
  (Lakens 2017).

### 5b.9 Rechenumfang

| Teil | Zellen | Läufe (30 je Zelle) |
|---|---|---|
| Dosis-Wirkung Arm 1: 21 α × 2 Lasten × 2 Verteilungen (gleichmäßig, geklumpt) | 84 | 2.520 |
| Arm 1 „nah am Rand“: 11 α (0, 10, …, 100 %), nur R0 | 11 | 330 |
| Arm 2 (G1–G4 fest): 11 α × 2 Lasten × 2 Verteilungen | 44 | 1.320 |
| Wege: 2³ Knockouts × 3 α × 2 Lasten | 48 | 1.440 |
| Bündel: 2 Teilbündel × 2 α × 2 Lasten | 8 | 240 |
| **Summe** | **195** | **ca. 5.850** |

Rechenzeit: mit V1-Tempo ca. 34 min, mit V2 geschätzt ca. **1,6 h** (Annahme 8 s je Lauf, 8 Kerne; prüfen).
Alles vollfaktoriell innerhalb jedes Teils, kein fraktioneller Plan.

### 5b.10 Passt das zu Design A, Design C und der Präregistrierung?

- **Design A:** Gleiche Gruppen, gleiches Y1, gleicher Modellstand, gleiche Last „alle an“. Design A hält die
  Vorsorge auf dem Status quo (10 %). Modul B nutzt eigene Seeds (z. B. Basis 8000), damit sich die Läufe nicht
  überschneiden. Beide laufen in Paket 2d.
- **Design C:** α und die Verteilung kommen als zwei weitere Faktoren in die Scenario Discovery. PRIM zeigt
  dann, **wo der Herdenschutz versagt** (z. B. „Wasserausfall und Quote < 60 %“).
- **Präregistrierung:** Teil 1 enthält H-B1 bis H-B5, δ_B-Regel, Arme, Maße und das Gitter. Teil 2 legt nach dem
  Pilot δ_B und die Laufzahl fest. **Offenlegen:** Die V1-Dosiskurve (5b.2) ist vorab bekannt und begründet die
  Richtung von H-B3. Das steht so in der Präregistrierung.
- **Code, der dafür nötig ist** (für C und den Bevölkerungs-Thread, Paket 2a/2b): verschachtelte Zuteilung,
  Gruppen fest halten, geklumpte Neigung, Phantomnachfrage, Knockouts für Hilfe und Information, Teilbündel,
  Ausgabe von Y1 nach Gruppe und eigenem Vorsorgestatus. Geschätzt 3–4 h.

### 5b.11 Grenzen

- Der Effekt entsteht aus den Annahmen des Modells, vor allem aus Ladenkapazität, Lager, Leuchtturm-Kapazität und
  Hilfebudget. Darum gehört α in Design C, damit die Abhängigkeit von diesen Annahmen sichtbar wird.
- Vorsorge ist im Modell vor dem Ausfall fest. In der Wirklichkeit gibt es **Trittbrettfahrer**: Wer weiß, dass
  andere vorsorgen, sorgt selbst weniger vor. Bei Impfungen ist das spieltheoretisch gut beschrieben (Bauch &
  Earn 2004). Für die Botschaft heißt das: Herdenschutz ist ein Argument **für** gemeinsame Vorsorge, keine
  Entlastung für den Einzelnen.
- Die Klumpungsgewichte sind Annahmen. Mit echten Survey-Daten (Fragebogen V2) ließe sich die Neigung schätzen.

### 5b.12 Kernaussage, wie sie im Paper stehen könnte (wenn H-B1 hält)

> „Wenn 80 % der übrigen Haushalte nach BBK vorsorgen, sinkt der Anteil alleinlebender Älterer in schwerer
> Mehrfach-Deprivation um X Prozentpunkte (97,5-%-KI …), obwohl sie selbst nicht vorsorgen. Der Schutz läuft zu
> Y % über frei werdende Kapazität und zu Z % über Nachbarschaftshilfe und verstärkt sich, wenn beides zusammenkommt.
> Unter gleichzeitiger Kälte, Wasser- und Mobilfunkstörung setzt er erst ab einer Quote von ψ % ein.“
> (Simuliert, unter Modellannahmen.)

---

## 6 Empfehlung

**A als Kern (vollfaktoriell), C als Ergänzung, B als Verpackung.**

1. **Vor dem Bau:** Gruppen (1.4), Maße (4.4), Wasser Stufe 1 und die Winter-Kopplungen in V2 einplanen. Ohne
   Gruppenausgabe lässt sich die Hypothese nicht prüfen. Aufwand geschätzt 3–4 h zusätzlich zum V2-Paket.
2. **Präregistrierung Teil 1** (öffentlicher Zeitstempel): Gruppen, Maße, Haupthypothese, δ, Regel der Vorprüfung.
3. **Pilot und Vorprüfung** (ca. 15 min): Streuung je Gruppe, Grundniveau von Y1, Zeittest; Faktoren nach Regel
   4.2a streichen. Keine Gruppenkontraste der Haupthypothese ansehen.
4. **Präregistrierung Teil 2:** endgültige Faktorliste, Laufzahl, Modell-Tag v2.0.
5. **Design A** rechnen (Hauptlauf ca. 1,6 h, mit Kopplungstest und Zusätzen ca. 3,5 h), danach **Modul B**
   (ca. 1,6 h). Zwei Haupthypothesen, je auf α = 0,025.
6. **Design C** rechnen (ca. 1,5 h), klar als erkundend gekennzeichnet.
7. **Storylines** aus A und C ableiten, für Paper, Website und das DLR-Gespräch.

**Warum diese Reihenfolge:** A gibt eine ehrliche Antwort auf Marvins Hypothese: bestätigt, widerlegt oder unklar.
C zeigt, unter welchen Bedingungen sie gilt. Das ist für die Praxis (Katastrophenschutz, DLR) die nützlichere
Aussage. Alles zusammen kostet etwa 5 h Rechenzeit, die über Nacht laufen können.

**Für das Gespräch in einem Satz:** *„Im Mittel überlappen sich die Stressoren eher; wir prüfen vorab registriert
und vollfaktoriell, ob sich das Bild bei Alleinlebenden ab 75 umkehrt, besonders wenn Kälte, Wasser und Mobilfunk
zusammenkommen, und welcher Mechanismus das trägt.“*

---

## 7 Offene Entscheidungen für Marvin

1. **Hauptgruppe G1 (alleinlebend ab 75)** und sekundär G2–G4 einverstanden?
2. **Haupthypothese:** Gesamt-Compound bei Kältestufe 1 (Anschluss an V1) oder ein bestimmtes Paar (z. B. Kälte ×
   Wasser, nach Texas)? Ich empfehle den Gesamt-Compound und Kälte × Wasser als erste sekundäre Frage.
3. **Primärmaß:** Schwere Mehrfach-Deprivation (k = 2, 12 h) einverstanden?
4. **Stufen:** Kälte −12/−15 °C als Stufe 2 und Wasser 50 %/80 % als Stufe 1 in Ordnung (beides Stresstests)?
5. **Kopplungstest** als zweiter voller Durchgang (+1,6 h) mitrechnen?
6. **Präregistrierung öffentlich** auf OSF (braucht Marvins Konto)?

---

## 8 Unsicher oder zu prüfen

- Laufzeit von V2 (Annahme 3× V1).
- Streuung der Gruppenkontraste (Annahme Faktor 4 bei 6 % Anteil).
- Größe der Winter-Kopplungen (Kälte → Akku, Kälte → Einsätze, Kälte → Pflege, Frost → Wasserleitungen); Literaturwerte fehlen noch.
- Kältestufe 2 (−12/−15 °C) für das Rheinland: Häufigkeit mit DWD-Daten belegen.
- Wasser Stufe 1 (Anteil ohne Leitungswasser) braucht eine Auskunft des Versorgers (Wahnbachtalsperrenverband).
- Spalte `pflege`: 11,8 % der Personen, aber nur 80 davon sind in G1 (alleinlebend ab 75 in Privathaushalten). Das passt nicht zur Pflegestatistik (Pflegebedürftige sind überwiegend hochbetagt). Vermutlich Hot-Deck-Folge oder andere Bedeutung (Person pflegt jemanden?). Vor der Präregistrierung klären und ggf. die Zuweisung an Alter koppeln.
- Übertragbarkeit der US- und Hitze-Befunde auf einen deutschen Winter.
- `pflege` umfasst 11,8 % der Personen; die genaue Bedeutung der Spalte (Person oder Haushalt) vor der
  Gruppendefinition klären.
- Stufe 1 von N (Hilfebudget halbiert) und F (Einsatzlast) braucht eine Begründung in `szenario.json`.

---

## 9 Quellen (DOI über Crossref geprüft, 17./18.12.2026)

**Compound Events, Storylines, Kaskaden**
- de Ruiter, M. C., & van Loon, A. F. (2022). The challenges of dynamic vulnerability and how to assess it. *iScience, 25*(8), 104720. https://doi.org/10.1016/j.isci.2022.104720
- Leonard, M., et al. (2014). A compound event framework for understanding extreme impacts. *WIREs Climate Change, 5*, 113–128. https://doi.org/10.1002/wcc.252
- Pescaroli, G., & Alexander, D. (2018). Understanding compound, interconnected, interacting, and cascading risks. *Risk Analysis, 38*, 2245–2257. https://doi.org/10.1111/risa.13128
- Shepherd, T. G., et al. (2018). Storylines: An alternative approach to representing uncertainty in physical aspects of climate change. *Climatic Change, 151*, 555–571. https://doi.org/10.1007/s10584-018-2317-9
- Sillmann, J., et al. (2021). Event-based storylines to address climate risk. *Earth's Future, 9*, e2020EF001783. https://doi.org/10.1029/2020EF001783
- Simpson, N. P., et al. (2021). A framework for complex climate change risk assessment. *One Earth, 4*(4), 489–501. https://doi.org/10.1016/j.oneear.2021.03.005
- Stone, B., Jr., et al. (2021). Compound climate and infrastructure events: How electrical grid failure alters heat wave risk. *Environmental Science & Technology, 55*(10), 6957–6964. https://doi.org/10.1021/acs.est.1c00024
- Stone, B., Jr., et al. (2023). How blackouts during heat waves amplify mortality and morbidity risk. *Environmental Science & Technology*. https://doi.org/10.1021/acs.est.2c09588
- Zscheischler, J., et al. (2018). Future climate risk from compound events. *Nature Climate Change, 8*, 469–477. https://doi.org/10.1038/s41558-018-0156-3
- Zscheischler, J., et al. (2020). A typology of compound weather and climate events. *Nature Reviews Earth & Environment, 1*, 333–347. https://doi.org/10.1038/s43017-020-0060-z

**Versuchsplanung**
- Box, G. E. P., & Hunter, J. S. (1961). The 2^(k−p) fractional factorial designs. *Technometrics, 3*(3), 311–351. https://doi.org/10.1080/00401706.1961.10489951
- Cioppa, T. M., & Lucas, T. W. (2007). Efficient nearly orthogonal and space-filling Latin hypercubes. *Technometrics, 49*(1), 45–55. https://doi.org/10.1198/004017006000000453
- Kleijnen, J. P. C., Sanchez, S. M., Lucas, T. W., & Cioppa, T. M. (2005). A user's guide to the brave new world of designing simulation experiments. *INFORMS Journal on Computing, 17*(3), 263–289. https://doi.org/10.1287/ijoc.1050.0136
- Lorscheid, I., Heine, B.-O., & Meyer, M. (2012). Opening the "black box" of simulations. *Computational and Mathematical Organization Theory, 18*, 22–62. https://doi.org/10.1007/s10588-011-9097-3
- McKay, M. D., Beckman, R. J., & Conover, W. J. (1979). A comparison of three methods for selecting values of input variables. *Technometrics, 21*(2), 239–245. https://doi.org/10.1080/00401706.1979.10489755

**Interaktion und Mehrfach-Stressoren**
- Bliss, C. I. (1939). The toxicity of poisons applied jointly. *Annals of Applied Biology, 26*, 585–615. https://doi.org/10.1111/j.1744-7348.1939.tb06990.x
- Côté, I. M., Darling, E. S., & Brown, C. J. (2016). Interactions among ecosystem stressors and their importance in conservation. *Proc. R. Soc. B, 283*, 20152592. https://doi.org/10.1098/rspb.2015.2592
- Crain, C. M., Kroeker, K., & Halpern, B. S. (2008). Interactive and cumulative effects of multiple human stressors in marine systems. *Ecology Letters, 11*, 1304–1315. https://doi.org/10.1111/j.1461-0248.2008.01253.x
- Folt, C. L., Chen, C. Y., Moore, M. V., & Burnaford, J. (1999). Synergism and antagonism among multiple stressors. *Limnology and Oceanography, 44*(3, part 2), 864–877. https://doi.org/10.4319/lo.1999.44.3_part_2.0864
- Knol, M. J., & VanderWeele, T. J. (2012). Recommendations for presenting analyses of effect modification and interaction. *International Journal of Epidemiology, 41*, 514–520. https://doi.org/10.1093/ije/dyr218
- Loftus, G. R. (1978). On interpretation of interactions. *Memory & Cognition, 6*, 312–319. https://doi.org/10.3758/BF03197461
- Piggott, J. J., Townsend, C. R., & Matthaei, C. D. (2015). Reconceptualizing synergism and antagonism among multiple stressors. *Ecology and Evolution, 5*, 1538–1547. https://doi.org/10.1002/ece3.1465
- Rothman, K. J., Greenland, S., & Walker, A. M. (1980). Concepts of interaction. *American Journal of Epidemiology, 112*, 467–470. https://doi.org/10.1093/oxfordjournals.aje.a113015
- VanderWeele, T. J., & Knol, M. J. (2014). A tutorial on interaction. *Epidemiologic Methods, 3*(1), 33–72. https://doi.org/10.1515/em-2013-0005

**Exploratory Modeling, Scenario Discovery, RDM**
- Bankes, S. (1993). Exploratory modeling for policy analysis. *Operations Research, 41*(3), 435–449. https://doi.org/10.1287/opre.41.3.435
- Bryant, B. P., & Lempert, R. J. (2010). Thinking inside the box: A participatory, computer-assisted approach to scenario discovery. *Technological Forecasting and Social Change, 77*(1), 34–49. https://doi.org/10.1016/j.techfore.2009.08.002
- Friedman, J. H., & Fisher, N. I. (1999). Bump hunting in high-dimensional data. *Statistics and Computing, 9*, 123–143. https://doi.org/10.1023/A:1008894516817
- Jafino, B. A., & Kwakkel, J. H. (2021). A novel concurrent approach for multiclass scenario discovery using Multivariate Regression Trees. *Environmental Modelling & Software, 145*, 105177. https://doi.org/10.1016/j.envsoft.2021.105177
- Jafino, B. A., Kwakkel, J. H., Klijn, F., et al. (2021). Accounting for multisectoral dynamics in supporting equitable adaptation planning. *Earth's Future, 9*. https://doi.org/10.1029/2020EF001939
- Jafino, B. A., Kwakkel, J. H., & Taebi, B. (2021). Enabling assessment of distributive justice through models for climate change planning. *WIREs Climate Change, 12*, e721. https://doi.org/10.1002/wcc.721
- Kasprzyk, J. R., Nataraj, S., Reed, P. M., & Lempert, R. J. (2013). Many objective robust decision making for complex environmental systems undergoing change. *Environmental Modelling & Software, 42*, 55–71. https://doi.org/10.1016/j.envsoft.2012.12.007
- Kwakkel, J. H. (2017). The Exploratory Modeling Workbench. *Environmental Modelling & Software, 96*, 239–250. https://doi.org/10.1016/j.envsoft.2017.06.054
- Kwakkel, J. H., & Jaxa-Rozen, M. (2016). Improving scenario discovery for handling heterogeneous uncertainties and multinomial classified outcomes. *Environmental Modelling & Software, 79*, 311–321. https://doi.org/10.1016/j.envsoft.2015.11.020
- Lempert, R. J., Groves, D. G., Popper, S. W., & Bankes, S. C. (2006). A general, analytic method for generating robust strategies and narrative scenarios. *Management Science, 52*(4), 514–528. https://doi.org/10.1287/mnsc.1050.0472
- Marchau, V. A. W. J., Walker, W. E., Bloemen, P. J. T. M., & Popper, S. W. (Hrsg.) (2019). *Decision Making under Deep Uncertainty*. Springer. https://doi.org/10.1007/978-3-030-05252-2
- McPhail, C., et al. (2018). Robustness metrics: How are they calculated, when should they be used and why do they give different results? *Earth's Future, 6*, 169–191. https://doi.org/10.1002/2017EF000649
- Moallemi, E. A., Kwakkel, J., de Haan, F. J., & Bryan, B. A. (2020). Exploratory modeling for analyzing coupled human-natural systems under uncertainty. *Global Environmental Change, 65*, 102186. https://doi.org/10.1016/j.gloenvcha.2020.102186

**Sensitivitätsanalyse**
- Borgonovo, E., et al. (2022). Sensitivity analysis of agent-based models: A new protocol. *Computational and Mathematical Organization Theory, 28*, 52–94. https://doi.org/10.1007/s10588-021-09358-5
- Pianosi, F., et al. (2016). Sensitivity analysis of environmental models: A systematic review with practical workflow. *Environmental Modelling & Software, 79*, 214–232. https://doi.org/10.1016/j.envsoft.2016.02.008
- Razavi, S., et al. (2021). The future of sensitivity analysis. *Environmental Modelling & Software, 137*, 104954. https://doi.org/10.1016/j.envsoft.2020.104954
- Saltelli, A., et al. (2008). *Global Sensitivity Analysis. The Primer*. Wiley. https://doi.org/10.1002/9780470725184
- Saltelli, A., et al. (2010). Variance based sensitivity analysis of model output. *Computer Physics Communications, 181*, 259–270. https://doi.org/10.1016/j.cpc.2009.09.018
- Sobol', I. M. (2001). Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates. *Mathematics and Computers in Simulation, 55*, 271–280. https://doi.org/10.1016/S0378-4754(00)00270-6
- ten Broeke, G., van Voorn, G., & Ligtenberg, A. (2016). Which sensitivity analysis method should I use for my agent-based model? *JASSS, 19*(1), 5. https://doi.org/10.18564/jasss.2857

**Verwundbarkeit, Intersektionalität, Energiearmut, Kälte**
- Bauer, G. R. (2014). Incorporating intersectionality theory into population health research methodology. *Social Science & Medicine, 110*, 10–17. https://doi.org/10.1016/j.socscimed.2014.03.022
- Bouzarovski, S., & Petrova, S. (2015). A global perspective on domestic energy deprivation. *Energy Research & Social Science, 10*, 31–40. https://doi.org/10.1016/j.erss.2015.06.007
- Casey, J. A., et al. (2020). Power outages and community health: A narrative review. *Current Environmental Health Reports, 7*, 371–383. https://doi.org/10.1007/s40572-020-00295-0
- Cutter, S. L., Boruff, B. J., & Shirley, W. L. (2003). Social vulnerability to environmental hazards. *Social Science Quarterly, 84*(2), 242–261. https://doi.org/10.1111/1540-6237.8402002
- DiPrete, T. A., & Eirich, G. M. (2006). Cumulative advantage as a mechanism for inequality. *Annual Review of Sociology, 32*, 271–297. https://doi.org/10.1146/annurev.soc.32.061604.123127
- Do, V., et al. (2023). Spatiotemporal distribution of power outages with climate events and social vulnerability in the USA. *Nature Communications, 14*, 2470. https://doi.org/10.1038/s41467-023-38084-6
- Dominianni, C., et al. (2018). Power outage preparedness and concern among vulnerable New York City residents. *Journal of Urban Health, 95*, 716–726. https://doi.org/10.1007/s11524-018-0296-9
- Downer, B., et al. (2025). Winter Storm Uri, mortality, and health care use of nursing home residents. *JAMA Network Open, 8*(4), e254111. https://doi.org/10.1001/jamanetworkopen.2025.4111
- Evans, C. R., Williams, D. R., Onnela, J.-P., & Subramanian, S. V. (2018). A multilevel approach to modeling health inequalities at the intersection of multiple social identities. *Social Science & Medicine, 203*, 64–73. https://doi.org/10.1016/j.socscimed.2017.11.011
- Flores, N. M., et al. (2023). The 2021 Texas power crisis: Distribution, duration, and disparities. *Journal of Exposure Science & Environmental Epidemiology, 33*(1), 21–31. https://doi.org/10.1038/s41370-022-00462-5 (online 2022)
- Flanagan, B. E., Gregory, E. W., Hallisey, E. J., Heitgerd, J. L., & Lewis, B. (2011). A social vulnerability index for disaster management. *Journal of Homeland Security and Emergency Management, 8*(1). https://doi.org/10.2202/1547-7355.1792
- Fothergill, A., & Peek, L. A. (2004). Poverty and disasters in the United States. *Natural Hazards, 32*, 89–110. https://doi.org/10.1023/B:NHAZ.0000026792.76181.d9
- Ganz, S. C., Duan, C., & Ji, C. (2023). Socioeconomic vulnerability and differential impact of severe weather-induced power outages. *PNAS Nexus, 2*(10), pgad295. https://doi.org/10.1093/pnasnexus/pgad295
- Gasparrini, A., et al. (2015). Mortality risk attributable to high and low ambient temperature. *The Lancet, 386*, 369–375. https://doi.org/10.1016/S0140-6736(14)62114-0
- Hajat, S., Kovats, R. S., & Lachowycz, K. (2007). Heat-related and cold-related deaths in England and Wales: Who is at risk? *Occupational and Environmental Medicine, 64*, 93–100. https://doi.org/10.1136/oem.2006.029017
- Skarha, J., et al. (2021). Association of power outage with mortality and hospitalizations among Florida nursing home residents after Hurricane Irma. *JAMA Health Forum, 2*(11), e213900. https://doi.org/10.1001/jamahealthforum.2021.3900
- Healy, J. D. (2003). Excess winter mortality in Europe. *Journal of Epidemiology and Community Health, 57*, 784–789. https://doi.org/10.1136/jech.57.10.784
- Kuran, C. H. A., et al. (2020). Vulnerability and vulnerable groups from an intersectionality perspective. *International Journal of Disaster Risk Reduction, 50*, 101826. https://doi.org/10.1016/j.ijdrr.2020.101826
- Liddell, C., & Morris, C. (2010). Fuel poverty and human health: A review of recent evidence. *Energy Policy, 38*, 2987–2997. https://doi.org/10.1016/j.enpol.2010.01.037
- Merlo, J. (2018). Multilevel analysis of individual heterogeneity and discriminatory accuracy (MAIHDA). *Social Science & Medicine, 203*, 74–80. https://doi.org/10.1016/j.socscimed.2017.12.026
- Middlemiss, L., & Gillard, R. (2015). Fuel poverty from the bottom-up. *Energy Research & Social Science, 6*, 146–154. https://doi.org/10.1016/j.erss.2015.02.001
- Molinari, N. A. M., et al. (2017). Who's at risk when the power goes out? *Journal of Public Health Management and Practice, 23*(2), 152–159. https://doi.org/10.1097/PHH.0000000000000345
- Semenza, J. C., et al. (1996). Heat-related deaths during the July 1995 heat wave in Chicago. *New England Journal of Medicine, 335*, 84–90. https://doi.org/10.1056/NEJM199607113350203
- Singer, M., Bulled, N., Ostrach, B., & Mendenhall, E. (2017). Syndemics and the biosocial conception of health. *The Lancet, 389*, 941–950. https://doi.org/10.1016/S0140-6736(17)30003-X
- Thomson, H., Snell, C., & Bouzarovski, S. (2017). Health, well-being and energy poverty in Europe. *IJERPH, 14*(6), 584. https://doi.org/10.3390/ijerph14060584

**Heterogene Effekte, Verteilung, Mehrfachtests, Präregistrierung**
- Alkire, S., & Foster, J. (2011). Counting and multidimensional poverty measurement. *Journal of Public Economics, 95*, 476–487. https://doi.org/10.1016/j.jpubeco.2010.11.006
- Atkinson, A. B. (1970). On the measurement of inequality. *Journal of Economic Theory, 2*, 244–263. https://doi.org/10.1016/0022-0531(70)90039-6
- Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. *JRSS B, 57*, 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
- Firpo, S. (2007). Efficient semiparametric estimation of quantile treatment effects. *Econometrica, 75*(1), 259–276. https://doi.org/10.1111/j.1468-0262.2007.00738.x
- Gelman, A., Hill, J., & Yajima, M. (2012). Why we (usually) don't have to worry about multiple comparisons. *Journal of Research on Educational Effectiveness, 5*, 189–211. https://doi.org/10.1080/19345747.2011.618213
- Grimm, V., et al. (2020). The ODD protocol for describing agent-based and other simulation models: A second update. *JASSS, 23*(2), 7. https://doi.org/10.18564/jasss.4259
- Koenker, R., & Bassett, G. (1978). Regression quantiles. *Econometrica, 46*, 33–50. https://doi.org/10.2307/1913643
- Lakens, D. (2017). Equivalence tests. *Social Psychological and Personality Science, 8*, 355–362. https://doi.org/10.1177/1948550617697177
- Morris, T. P., White, I. R., & Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods. *Statistics in Medicine, 38*, 2074–2102. https://doi.org/10.1002/sim.8086
- Nosek, B. A., et al. (2018). The preregistration revolution. *PNAS, 115*, 2600–2606. https://doi.org/10.1073/pnas.1708274114
- Rockafellar, R. T., & Uryasev, S. (2000). Optimization of conditional value-at-risk. *Journal of Risk, 2*, 21–41. https://doi.org/10.21314/JOR.2000.038
- Romano, J. P., & Wolf, M. (2005). Stepwise multiple testing as formalized data snooping. *Econometrica, 73*, 1237–1282. https://doi.org/10.1111/j.1468-0262.2005.00615.x
- Siepe, B. S., et al. (2024). Simulation studies for methodological research in psychology: A standardized template for planning, preregistration, and reporting. *Psychological Methods*. https://doi.org/10.1037/met0000695
- Sun, X., Briel, M., Walter, S. D., & Guyatt, G. H. (2010). Is a subgroup effect believable? *BMJ, 340*, c117. https://doi.org/10.1136/bmj.c117
- Wager, S., & Athey, S. (2018). Estimation and inference of heterogeneous treatment effects using random forests. *JASA, 113*, 1228–1242. https://doi.org/10.1080/01621459.2017.1319839
- Wang, R., Lagakos, S. W., Ware, J. H., Hunter, D. J., & Drazen, J. M. (2007). Reporting of subgroup analyses in clinical trials. *NEJM, 357*, 2189–2194. https://doi.org/10.1056/NEJMsr077003
- White, J. W., Rassweiler, A., Samhouri, J. F., Stier, A. C., & White, C. (2014). Ecologists should not use statistical significance tests to interpret simulation model results. *Oikos, 123*, 385–388. https://doi.org/10.1111/j.1600-0706.2013.01073.x

**Herdenschutz, Interferenz, Mediation, Schwellen (Modul B)**
- Al-Rousan, T. M., Rubenstein, L. M., & Wallace, R. B. (2014). Preparedness for natural disasters among older US adults: A nationwide survey. *American Journal of Public Health, 104*(3), 506–511. https://doi.org/10.2105/AJPH.2013.301559
- Aronow, P. M., & Samii, C. (2017). Estimating average causal effects under general interference. *Annals of Applied Statistics, 11*(4), 1912–1947. https://doi.org/10.1214/16-AOAS1005
- Bauch, C. T., & Earn, D. J. D. (2004). Vaccination and the theory of games. *PNAS, 101*(36), 13391–13394. https://doi.org/10.1073/pnas.0403823101
- Benjamin-Chung, J., et al. (2018). Spillover effects in epidemiology: Parameters, study designs and methodological considerations. *International Journal of Epidemiology, 47*(1), 332–347. https://doi.org/10.1093/ije/dyx201
- Bubeck, P., Botzen, W. J. W., & Aerts, J. C. J. H. (2012). A review of risk perceptions and other factors that influence flood mitigation behavior. *Risk Analysis, 32*(9), 1481–1495. https://doi.org/10.1111/j.1539-6924.2011.01783.x
- Fine, P., Eames, K., & Heymann, D. L. (2011). "Herd immunity": A rough guide. *Clinical Infectious Diseases, 52*(7), 911–916. https://doi.org/10.1093/cid/cir007
- Halloran, M. E., & Struchiner, C. J. (1991). Study designs for dependent happenings. *Epidemiology, 2*(5), 331–338. https://doi.org/10.1097/00001648-199109000-00004
- Halloran, M. E., & Struchiner, C. J. (1995). Causal inference in infectious diseases. *Epidemiology, 6*(2), 142–151. https://doi.org/10.1097/00001648-199503000-00010
- Halloran, M. E., Ferguson, N. M., Eubank, S., et al. (2008). Modeling targeted layered containment of an influenza pandemic in the United States. *PNAS, 105*(12), 4639–4644. https://doi.org/10.1073/pnas.0706849105
- Hudgens, M. G., & Halloran, M. E. (2008). Toward causal inference with interference. *JASA, 103*(482), 832–842. https://doi.org/10.1198/016214508000000292
- Koehler, E., Brown, E., & Haneuse, S. J.-P. A. (2009). On the assessment of Monte Carlo error in simulation-based statistical analyses. *The American Statistician, 63*(2), 155–162. https://doi.org/10.1198/tast.2009.0030
- Kohn, S., et al. (2012). Personal disaster preparedness: An integrative review of the literature. *Disaster Medicine and Public Health Preparedness, 6*(3), 217–231. https://doi.org/10.1001/dmp.2012.47
- Kunreuther, H., & Heal, G. (2003). Interdependent security. *Journal of Risk and Uncertainty, 26*(2–3), 231–249. https://doi.org/10.1023/A:1024119208153
- McPherson, M., Smith-Lovin, L., & Cook, J. M. (2001). Birds of a feather: Homophily in social networks. *Annual Review of Sociology, 27*, 415–444. https://doi.org/10.1146/annurev.soc.27.1.415
- Muggeo, V. M. R. (2003). Estimating regression models with unknown break-points. *Statistics in Medicine, 22*(19), 3055–3071. https://doi.org/10.1002/sim.1545
- Muggeo, V. M. R. (2016). Testing with a nuisance parameter present only under the alternative: A score-based approach with application to segmented modelling. *Journal of Statistical Computation and Simulation, 86*(15), 3059–3067. https://doi.org/10.1080/00949655.2016.1149855
- Tchetgen Tchetgen, E. J., & VanderWeele, T. J. (2012). On causal inference in the presence of interference. *Statistical Methods in Medical Research, 21*(1), 55–75. https://doi.org/10.1177/0962280210386779
- VanderWeele, T. J. (2014). A unification of mediation and interaction: A 4-way decomposition. *Epidemiology, 25*(5), 749–761. https://doi.org/10.1097/EDE.0000000000000121
