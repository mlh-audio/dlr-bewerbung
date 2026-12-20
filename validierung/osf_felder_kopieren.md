# OSF-Felder: Texte zum Kopieren
Je Feld den Block unter der passenden Überschrift kopieren. Passt ein Feld nirgends: „Siehe angehängtes PDF (praeregistrierung_v2_teil1.pdf).“

---

# Aims / Research Questions or Hypothesis

## 1 Ziele (A in ADEMP)

1. **Frage A (Krisenverkettung und verletzliche Gruppen).** Tragen alleinlebende Menschen ab 75 Jahren in Privathaushalten einen überproportionalen Compound-Effekt (Mehrbelastung durch das Zusammentreffen der Störungen), wenn zu einem 72-stündigen Stromausfall Kälte, späte Warnung, Herdenverhalten, knappe Feuerwehr, schwache Nachbarschaftshilfe, großflächiger Mobilfunkausfall und Wasserausfall zusammenkommen? „Überproportional“ heißt: Der Compound-Überschuss (Wechselwirkung aller Stressoren über die Summe der Einzeleffekte hinaus) ist in dieser Gruppe größer als in der Mitte der Bevölkerung.
2. **Frage B (Herdenschutz durch Vorsorge).** Schützt die Vorsorge der übrigen Haushalte nach BBK-Ratgeber die Alleinlebenden ab 75, die selbst nicht vorsorgen, indirekt? Ab welcher Vorsorgequote, und hält der Schutz unter Compound-Last?
3. **Frage C (Muster-Validierung V2).** Trifft Version 2 die vorab festgelegten realen Muster weiter, und welche Muster dienen nur der Kalibrierung?

Das Modell ist ein Werkzeug, um Annahmen durchzurechnen. Jede Aussage gilt **unter den Modellannahmen** und wird so berichtet.

---

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)

---

# Data-Generating Mechanism (Faktoren, Bedingungen)

## 2 Datenerzeugung: Modell und Bevölkerung (D in ADEMP)

### 2.1 Modell

- `abm.py`, Version 2: stündliche Agentensimulation über 72 h, Verhalten aus einem Hazard- bzw. Wahlmodell (PMT/PADM), Versorgung über Läden, Leuchttürme (Anlaufstellen), Wärmestuben, Nachbarschaftshilfe, Pflegedienst, Rettungsdienst und Feuerwehr mit geteiltem Personalpool, Pflegeheime aus `kritis.json`, Mobilfunk-Ausfallkurve, Wasserkurve, Auskühlung der Wohnungen.
- Alle Zellen von Design A und Modul B rechnen mit der **V2-Basis** (`daten/szenario.json → v2_basis`): soziales Mehrschichtennetz, komplexe Ansteckung, KRITIS-Gesundheit, Heime, Notruf-Vorrang, Leitungsfrost über Frostsumme, Tank-Modul, Notfallarten, RTW-Pool, Feuerwehr-Pool, Pflegedienst v3, Masten aus der öffentlichen 1-km-Variante der EMF-Datenbank mit Redundanz.
- Modellbeschreibung: `report/odd.md` (ODD-Protokoll). Wirkungsketten und Prüfungen: `report/ketten_pruefung_v2.md` (19 Ketten, alle durchlaufend; Befunde R1–R5 behoben).
- Mit den Einstellungen von Version 1 rechnet `abm.py` bitgleich wie `v1.0` (V1-Gleichheitstest grün, mit 1 und 8 Prozessen).

### 2.2 Bevölkerung

- 56.060 synthetische Einwohner von Sankt Augustin aus 1.254 Zensus-Gitterzellen (IPU), 20 Replikate. Lauf mit Seed *s* nutzt Replikat (*s* mod 20) + 1. Die Unsicherheit der Synthese ist damit Teil der Streuung zwischen Läufen.
- Die Agentendateien unterliegen der Lizenz des Campus-Files. Sie werden **nicht** veröffentlicht. In Teil 2 werden ihre SHA-256-Werte festgeschrieben.

### 2.3 Zufallszahlen

| Teil | Seeds |
|---|---|
| Pilot und Vorprüfung | 9000–9999 (werden im Hauptlauf **nicht** wiederverwendet) |
| Design A (384 Zellen, Knockouts, Hebel) | 0 bis *n* − 1, in **allen** Zellen dieselben (gemeinsame Zufallszahlen, gepaart) |
| Modul B | ab 8000, mit verschachtelter Zuteilung (Abschnitt 7) |
| Design S und Design C | ab 20000 |

### 2.4 Was vor dieser Registrierung bekannt war (Offenlegung)

- **Version 1:** 2⁴-Design mit Szenarien R0, B1–B4, C1–C3, D1–D4. Im Stadtmittel überlappten sich die Stressoren eher (Compound-Überschuss eher negativ). V1-Kennzahlen je Gruppe (`ergebnisse/v1_gruppen_*.csv`): G1 hatte einen höheren Versorgungsverlust als die Mitte (Y3 rund +9 h).
- **V1-Dosiskurve der BBK-Vorsorge** (`szenario_design_v2.md` 5b.2): indirekter Schutz der Nicht-Vorsorgenden in R0 fast linear, unter Compound-Last erst ab etwa 60 %. Das begründet die Richtung von H-B3.
- **Prüfläufe in V2** (Ketten- und Nachprüfungen, Knockout-Tabelle `ergebnisse/v2_knockout.csv`): Stadtmittel und Gruppenwerte in R0 und in einzelnen Zellen wie K1+S. Bekannt ist z. B. R0 Y1 1,9 %, Y2 20,7 h; K1+S Y1 8,9 %, Y2 26,7 h; A×K×S im Stadtmittel in Y1 leicht überadditiv (9,9 % gegen additiv 9,0 %), in Y2 additiv. F1 gegen R0: Y2 und Y5c praktisch gleich.
- **Nicht berechnet** wurde nach bestem Wissen der Kontrast der Haupthypothese: der Gesamt-Compound aller sieben Stressoren je Gruppe (IC_G1 − IC_Mitte). Er wird erst im Hauptlauf berechnet.
- **Prüf-Pilot der Abschlussprüfung** (`report/abschlusspruefung_v2.md`, 22 Zellen × 8 Seeds, Modellstand `9c40d58`, also vor den Krankentransporten): Einzeleffekte je Faktor im Stadtmittel; im Stadtmittel „alle an“ Y1 13,7 %, Y2 40,0 h, Y5c 34,3; K2+S × A in Y1 +0,93 pp über additiv, in Y2 −0,18 h. S wirkt auch ohne Kältewelle (Y1 +0,10 pp, Y2 +0,16 h, G2 Y1 +0,41 pp). Gruppenwerte einzelner Zellen wurden angesehen, der Kontrast IC_G1 − IC_Mitte nicht. Für Modul B zeigte eine BBK-Dosis (0/10/30/60 %, alle Haushalte zugeteilt, also nicht Arm 1) bei den nicht vorsorgenden Mitgliedern von G1: Y1 3,8 % → 2,3 %, Y2 28,0 → 23,9 h (10 % → 60 %). Die Nachprüfung der Krankentransporte (Commit `9da17e6`, 5 Zellen × 8 Seeds) ergab RTW-Wartezeiten von 0,13–0,28 h. Diese Läufe zählen nicht zur Auswertung.
- Muster-Validierung V1 (Endlauf 17.12.2026): kein Muster rot; gelb M1 (Kalibrierung), M8, M9 (Quelle vorläufig) und M10 (Modell informiert zu schnell).

---

## 3 Faktoren von Design A

Vollfaktorieller Plan **3 × 2⁷ = 384 Zellen** (Kälte in drei Stufen, sechs Stressoren und der Strukturschalter S in je zwei Stufen), alle Zellen gepaart mit denselben Seeds. Stufe 0 = Grundszenario R0 (V2-Basis, Warnung nach 3 h). Die Stufen stehen als Overrides in `daten/szenario.json → faktoren_v2`, jede mit Begründung und Quelle bzw. „Annahme“.

| Kürzel | Faktor | Stufe 0 | Stufe 1 | Stufe 2 |
|---|---|---|---|---|
| **K** | Kältewelle ab 36 h | keine (3 °C tags, 0 °C nachts) | −8/−12 °C tags/nachts (wie B1 in V1) | −12/−15 °C (Stresstest) |
| **W** | Späte Warnung | Warnung nach 3 h | nach 12 h (wie B2) | – |
| **H** | Herdenverhalten | Standard | Koeffizient des Nachbar-Hinweisreizes × 2 (wirkt über die Netzkanten, komplexe Ansteckung) | – |
| **F** | Feuerwehr knapp (nur Personalpool) | Pool 11 Kräfte je 2.500 Ew., 20 % selbst betroffen, Alarmierung 2 h | Pool 7 Kräfte je 2.500 Ew., 30 % betroffen, Alarmierung 3 h. Leuchtturm-Kapazität und Aufstockung **wie Stufe 0** | – |
| **N** | Nachbarschaftshilfe schwach | Hilfe-Budget voll | Hilfe-Budget halbiert | – |
| **M** | Mobilfunk großflächig | Berlin-Kurve mit Aggregaten | ohne Aggregat-Nachschub (10 % nach 1 h, 25 % nach 48 h) | – |
| **A** | Wasserausfall | wie heute (5 % ohne Leitungswasser ab 24 h, 15 % ab 48 h) | 50 % ab 24 h, 80 % ab 48 h (Stresstest, Annahme) | – |

**Strukturschalter S (Winter-Kopplungen: Akkus leeren sich in kalten Wohnungen schneller, mehr Akutfälle, besonders bei Pflegebedürftigen, Leitungsfrost, Mast-Batterien).** S ist Modellstruktur-Unsicherheit, kein Stressor. Er ist ein **echter Faktor in allen 384 Zellen**, weil er auch ohne Kältewelle wirkt: Schon die Winternächte um 0 °C kühlen Wohnungen so weit aus, dass die Kopplungen greifen (Prüf-Pilot, Abschnitt 2.4). Die frühere Abkürzung, Zellen ohne Kältewelle bei S = aus nicht zu rechnen, entfällt. **S = an ist die beste Schätzung**; die Haupthypothese wird mit S = an ausgewertet.

**Faktor F (neu definiert nach Nachprüfung 2d, Entscheidung 19.12.2026).** F wirkt nur noch über einen Mechanismus, den Personalpool. Die frühere Stufe (Leuchtturm mit 1 Kraft, ohne Aufstockung, `feuerwehr_bindung`) entfällt, weil sie gegen sich selbst wirkte.

---

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)

---

# Estimands / Targets

## 5 Gruppen und Maße (E in ADEMP: Zielgrößen)

### 5.1 Gruppen (vorab aus der Literatur festgelegt, als Code in `abm.gruppen_bilden`)

| Gruppe | Definition | Rolle |
|---|---|---|
| **G1** Alleinlebend ab 75 in Privathaushalten | Haushaltsgröße 1, Alter ≥ 75, nicht in Gemeinschaftsunterkunft (Replikat 1: 2.825 Personen, 5,0 %) | **Hauptgruppe** |
| G2 Pflegebedarf | Merkmal `pflegebedarf` = 1 (nach Pflegestatistik 2025 nach Alter, Geschlecht und Wohnform) | sekundär |
| G3 Ohne Auto | Haushalt ohne Auto | sekundär |
| G4 Haushalt mit Kleinkind | mindestens eine Person unter 6 Jahren im Haushalt | sekundär |
| **Mitte** | in keiner der Gruppen G1–G4 | Referenz |

Die Gruppen überschneiden sich (z. B. G1 und G3). Gruppengrößen je Replikat werden in Teil 2 berichtet. Nur erkundend: `g1_inkl_gu` (G1 mit Bewohnern von Gemeinschaftsunterkünften), medizinisch stromabhängig, wärmeverwundbar, Schnittmengen.

**Gegen den Zirkelschluss.** `abm.py` enthält keine gruppenspezifischen Wechselwirkungsterme. Gruppen unterscheiden sich nur über Mechanismen mit eigener Begründung (Auskühlzeit, Auto, Radio, Netzgröße, Mobilität, Pflegebedarf). Der Platzhalter-Test und die Mechanismus-Knockouts (Abschnitt 7.5) gehören fest zur Auswertung.

### 5.2 Maße je Lauf und Gruppe

Ein Mangel liegt in einer Stunde vor, wenn eine Person (a) unversorgt ist (Essen oder Wasser), (b) ausgekühlt ist (Raumtemperatur unter 8 °C, Kältegrad 2), (c) Medikation leer oder Akutfall unbehandelt hat oder (d) **ohne Information** ist (nicht gewarnt **und** kennt keine Anlaufstelle).

| Maß | Definition | Rolle |
|---|---|---|
| **Y1** schwere Mehrfach-Deprivation | Anteil der Gruppe mit ≥ 12 h am Stück mit mindestens 2 Mängeln gleichzeitig | **ko-primär** |
| **Y2** Deprivations-Personenstunden | je Person die Summe über 72 h der Zahl gleichzeitiger Mängel, gemittelt über die Gruppe | **ko-primär** |
| Y1_ohne_info | Y1 ohne den Info-Mangel (d) | vorab festgelegte Sensitivität zu Y1 |
| Y5c Notfälle | Stunden mit offenem schwerem Notfall je 1.000 Personen | sekundär (Notfallversorgung) |
| Y5b Gesundheit | Stunden mit offenem Akutfall je 1.000 Personen | sekundär |
| Y3 | Versorgungsverlust in Stunden (Anschluss an V1) | sekundär |
| Y4 | Schutzverlust in Stunden | **nur beschreibend**: In V2 eine reine Kältekennzahl (Einfluss aller übrigen Faktoren 0,00–0,03 h); ein Test würde den Kälte-Test nur verdoppeln |
| Verteilung | p50, p90, p99, CVaR₁₀ und Atkinson-Index (ε = 1) der Personenbelastung Y2 | beschreibend |

**Warum zwei ko-primäre Maße.** Mit dem Kältegrad 2 trennt Y1 die Kältestufen, ist aber fast ein Kältemaß; die späte Warnung ändert Y1 kaum (+0,2 pp), Y2 dagegen um +6,4 h (Nachprüfung 2c). Compound-Effekte können in Y1 und Y2 verschieden ausfallen (A × K × S). Darum werden beide Maße mit eigener Entscheidung ausgewertet.

**Auflösung.** Das Modell rechnet in Stunden. Wartezeiten des RTW-Pools haben dadurch einen Sockel von bis zu 1 h; Wartezeiten unter 1 h und die Hilfsfrist von 8 min werden nicht gedeutet (Nachprüfung 2d R4).

---

### 6.1 Schätzgröße der Haupthypothese

Für eine Gruppe *g* und ein Maß *Y* ist der **Gesamt-Compound** die Wechselwirkung aller sieben Stressoren auf der additiven Skala, bei Kältestufe 1 und S = an:

IC_g = [Y_g(alle an) − Y_g(R0)] − Σ_f [Y_g(nur f) − Y_g(R0)],  f ∈ {K=1, W, H, F, N, M, A}

Alle neun Zellen dieses Kontrasts haben S = an; „R0“ meint hier R0 mit S = an. Ein positiver Wert heißt: Zusammen ist es schlimmer als die Summe der Einzeleffekte. Die Haupthypothese vergleicht den Rand mit der Mitte:

**Δ(Y) = IC_G1(Y) − IC_Mitte(Y)**, je Lauf gepaart über dieselben Seeds.

Wird ein Faktor in der Vorprüfung gestrichen, fällt er aus der Summe und aus „alle an“ heraus.

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)

---

# Hypothesen (falls eigenes Feld; sonst an Aims anhängen)

### 6.2 Primäre Hypothesen

| Nr. | Hypothese | Maß | α (zweiseitiges Intervall) |
|---|---|---|---|
| **H-A1** | G1 trägt einen überproportionalen Gesamt-Compound: Δ(Y1) > δ_Y1 | Y1 | 0,0125 (98,75-%-KI) |
| **H-A2** | dasselbe in Y2: Δ(Y2) > δ_Y2 | Y2 | 0,0125 (98,75-%-KI) |
| **H-B1** | Herdenschutz: IE_G1(80 %) < −δ_B (Abschnitt 7.4) | Y2 | 0,025 (97,5-%-KI) |

Das Gesamtniveau der primären Familie ist damit 0,05 (Bonferroni: 0,025 für Design A, geteilt auf zwei ko-primäre Maße, und 0,025 für Modul B). Jede Hypothese wird einzeln entschieden und berichtet. Eine Gesamtaussage „Krisenverkettung trifft die Hauptgruppe überproportional“ gilt als gestützt, wenn H-A1 **oder** H-A2 bestätigt ist; die Bonferroni-Teilung deckt genau diesen Fall ab.

**Entscheidung über das Intervall gegenüber δ** (wie ein Äquivalenz- bzw. Mindesteffekt-Test, Lakens 2017; keine p-Werte auf Simulationsläufe, White et al. 2014):

| Ausgang | Bedingung |
|---|---|
| **bestätigt** | Intervall ganz über +δ |
| **widerlegt: kein überproportionaler Compound-Effekt in G1** | Intervall ganz innerhalb (−δ, +δ) |
| **umgekehrt: Rand trägt weniger** | Intervall ganz unter −δ |
| **nachweisbar, aber unter der Mindestrelevanz** | Intervall über 0, aber nicht ganz über +δ und nicht ganz in (−δ, +δ) |
| **unklar** | alles andere |

Auch „widerlegt“ ist ein berichtbares Ergebnis. Die V1-Befunde (Überlappung im Stadtmittel) machen keinen Ausgang wahrscheinlicher; wir legen **keine Erwartung der Richtung** fest.

### 6.3 Sekundäre Hypothesen

**Familie S-A1 (Gruppen, Holm über 6 Hypothesen, Familienniveau 0,05).** Δ_g(Y) = IC_g − IC_Mitte für g ∈ {G2, G3, G4} und Y ∈ {Y1, Y2}. Ausgewertet je Maß nur, wenn H-A1 (für Y1) bzw. H-A2 (für Y2) entschieden ist (bestätigt, widerlegt oder umgekehrt; Gatekeeping). Holm in Intervallen: Die Hypothesen werden nach dem Abstand ihres Intervalls zu δ geordnet; die erste muss ein Intervall auf Niveau 0,05/6 bestehen, die zweite 0,05/5 usw.

**Familie S-A2 (Kälte × Wasser, Holm über 2, Familienniveau 0,05).** Zweifach-Wechselwirkung K(1) × A für G1 gegen Mitte auf Y1 und Y2 (Texas 2021: Strom × Wasser; Downer et al. 2025). Entscheidung wie 6.2 mit denselben δ.

**Vorab erwartete Nullbefunde (Äquivalenz, 95-%-KI, Grenzen δ_v aus Abschnitt 4).**
- **H-F:** Der knappe Personalpool (F) ändert Y1, Y2 und Y5c im Stadtmittel und in G1 nicht über δ_v hinaus. Begründung: Der Engpass ist der Notruf ohne Netz, nicht die Besetzung des Leuchtturms (Nachprüfung 2d). Aussage für die Planung, wenn bestätigt: Mehr Kräfte am Leuchtturm helfen wenig, Notruf-Wege helfen mehr.
- **H-RTW:** Der RTW-Engpass ist **kein Gegenstand** von Design A. Im Plan wird der Rettungsdienst nie knapp: Auch mit Krankentransporten als Grundlast (rund 55–60 in 72 h, R0: 59) bleibt die mittlere Wartezeit bei 0,13–0,28 h; erst mit nur 2 RTW tags steigt sie auf rund 0,7 h. Aussagen zu RTW-Engpässen gehören in Design S (RTW 2–6).
- **H-N:** Das halbierte Hilfe-Budget (N) ändert Y1 und Y2 nicht über δ_v hinaus, weil das Budget selten bindet (Nachprüfung 2c). Die Hilfe-Rate selbst wird in Design S variiert.
- Der Pflegedienst ist an keinen Faktor außer Kälte und Mobilfunk gekoppelt; ein Compound über den Pflegedienst wird nicht erwartet (Grenze, Nachprüfung 2c T3).

**Je Maß präregistrierte Wechselwirkungen (beschreibend, mit 95-%-KI).**
- **Erwartung aus dem Prüf-Pilot (Stadtmittel, offen gelegt):** K × A ist in Y1 überadditiv und in Y2 etwa additiv. Für G1 gegen Mitte gibt es keine Erwartung.
- **A × K × S** je Maß (Y1, Y2, Y5c), additiv und multiplikativ (Verhältnis-Skala; für Y1 zusätzlich Logit-Skala), weil sie in Y1 und Y2 verschieden ausfallen kann (Nachprüfung 2c T5). Wir berichten, ob ein negativer additiver Überschuss ein Boden- oder Deckeneffekt ist (VanderWeele & Knol 2014).
- Gesamt-Compound bei Kältestufe 2.
- **Kälte als Dosis:** Die drei Stufen liegen in der Temperatur **nicht** gleich weit auseinander (Mittel aus Tag und Nacht 1,5 / −10 / −13,5 °C; Abstände 11,5 K und 3,5 K). Darum gelten orthogonale Polynome über die echten Temperaturabsenkungen d = 0 / 11,5 / 15 K: linear (−1; 0,302; 0,698), quadratisch (0,233; −1; 0,767). Ein quadratischer Anteil mit KI ohne 0 heißt: Die Wirkung folgt nicht linear der Temperatur (Schwelle oder Sättigung). Ein Knick bei gleich weiten Stufenindizes wird nicht gedeutet.
- **S als Faktor:** Haupteffekt von S und die Wechselwirkungen S × K und **A × K × S** je Maß.
- Y1_ohne_info für alle Kontraste von 6.2 und S-A1 als Sensitivität.
- `g1_inkl_gu` für H-A1 und H-A2 als Sensitivität.

**Alles Weitere ist erkundend:** übrige Zwei- bis Siebenfach-Wechselwirkungen, Y3–Y5, Verteilungsmaße, erkundende Gruppen. Gemeinsame Kontrolle mit der False Discovery Rate (Benjamini & Hochberg 1995, q = 0,05) oder gleichzeitigen Bootstrap-Intervallen (Romano & Wolf 2005); so gekennzeichnet.

### 6.4 Mindestrelevanz δ (Regel jetzt, Zahl in Teil 2)

δ wird nach einer festen Regel aus dem Grundniveau festgelegt, ohne auf Δ zu sehen:

- **δ_Y1 = max(2 Prozentpunkte; 10 % von Y1_G1 in „alle an“)**
- **δ_Y2 = max(2 h; 10 % von Y2_G1 in „alle an“)**

Das Grundniveau Y_G1(„alle an“) kommt aus der Vorprüfung (Zellmittel, kein Kontrast). Begründung: 2 pp bzw. 2 h sind die kleinste Änderung, die wir für den Katastrophenschutz für bedeutsam halten; liegt die Belastung von G1 hoch, zählt erst ein Zehntel davon. Dieselbe Logik gilt für δ_B in Modul B (dort auf Y2).

---

### 7.4 Modul B: Herdenschutz durch Vorsorge

Plan wie in `report/szenario_design_v2.md` 5b, hier verbindlich:

- **Arm 1 (Haupt):** Die 2.825 Personen in G1 behalten ihren Vorsorgestatus aus R0 (Status quo 10 %). Alle übrigen Haushalte werden auf die Quote α gesetzt. **Arm 2:** Alle Haushalte mit einem Mitglied aus G1–G4 bleiben fest.
- **α in 21 Stufen** (0, 5, …, 100 %), verschachtelte Zuteilung (feste Zufallsreihenfolge der Haushalte je Seed; wer bei 50 % vorsorgt, sorgt auch bei 80 % vor).
- **Last L:** R0 und „alle an“ (wie in Design A nach der Vorprüfung). **Verteilung V:** gleichmäßig zufällig, sozial geklumpt (Hauptfall; Neigung aus Eigentum, Auto, Alter, Haushaltsgröße plus Zufallseffekt je 100-m-Zelle; Moran's I wird berichtet; Gewichte sind Annahmen), nah am Rand (nur R0, Arm 1).
- **Wege-Knockouts** 2³ (Kapazität, Hilfe, Information) bei α = 10, 50, 90 %; **Bündel** (nur Vorräte, nur Information, beides).
- **Dieselben Personen vergleichen.** „Ohne BBK-Vorsorge“ wäre bei 60 % eine andere Teilmenge als bei 10 %; dann mischte sich ein Zusammensetzungseffekt in den indirekten Effekt. Darum: In Arm 1 ist G1 fest (gleiche Personen in jeder Stufe). Für alle anderen Teilmengen (Arm 2, Nicht-Vorsorgende der übrigen Bevölkerung) wird IE(α) nur über die Personen gebildet, die **bei α nicht vorsorgen**; dank der verschachtelten Zuteilung sorgen sie auch bei 10 % nicht vor, sodass beide Seiten des Vergleichs dieselben Personen sind.
- **Maß (Entscheidung 20.12.2026): Y2**, die Deprivations-Personenstunden der nicht vorsorgenden Mitglieder von G1. **Indirekter Effekt** IE_G1(α) = Y2_G1(α) − Y2_G1(10 %), gepaart je Seed; negativ heißt Schutz. Y2 misst direkt, wie lange Nicht-Vorsorgende in Mangel sind.
- **Warum nicht Y1:** Seit der Kältegrad-2-Regel ist Y1 vor allem ein Kältemaß. In R0 (ohne Kältewelle) liegt Y1 bei den nicht vorsorgenden Mitgliedern von G1 nur bei rund 3,8 %; ein Schutz könnte höchstens −3,8 pp erreichen, und die Mindestrelevanz von 2 pp wäre am Boden des Maßes kaum erreichbar (Abschlussprüfung, Nachtrag P1). **Y1 läuft für alle Hypothesen von Modul B als vorab festgelegte Sensitivität mit** (δ = max(2 pp; 10 % des Grundniveaus)), ohne eigene Entscheidung.
- **δ_B = max(2 h; 10 % von Y2_G1 bei α = 10 %)**, Grundniveau aus dem Pilot (nur α = 10 %, kein Kontrast).
- **Laufzahl:** 30 je Zelle; wenn die halbe Breite des 97,5-%-KI im Pilot (verblindet, nur Standardabweichung von IE) über δ_B/2 liegt, gilt die Regel aus 7.2 entsprechend (bis 200).

| Nr. | Hypothese | Kontrast | bestätigt | widerlegt |
|---|---|---|---|---|
| **H-B1 (primär)** | Vorsorge der anderen schützt G1 indirekt | IE_G1(80 %), R0, geklumpt, Arm 1 | Intervall ganz unter −δ_B | Intervall ganz in (−δ_B, +δ_B): kein Herdenschutz. Ganz über +δ_B: **Verdrängung** |
| H-B2 | Es gibt eine Schwelle | IE_G1(α) über 21 Stufen, segmentierte Regression mit einem Knick (Muggeo 2003) | Steigungsänderung mit KI ohne 0, mindestens 50 % der Anfangssteigung, Knick ψ zwischen 15 und 85 % | KI der Steigungsänderung innerhalb ± 50 % der Anfangssteigung: linear |
| H-B3 | Unter Compound-Last ist der Schutz schwächer und setzt später ein (Richtung aus V1) | IE(80 %) alle an − IE(80 %) R0; ψ_alle an − ψ_R0 | Differenz > δ_B bzw. ψ später (KI ohne 0) | Differenz in ±δ_B |
| H-B4 | Klumpung schwächt den Schutz | IE(80 %) geklumpt − gleichmäßig | Differenz > δ_B | in ±δ_B |
| H-B5 | Die Wege verstärken sich | Wechselwirkung Kapazität × Hilfe (und × Information) bei 80 % | < −δ_B/2 | in ±δ_B/2 |

Alle Kontraste H-B1 bis H-B5 auf Y2 (Stunden), Y1 als Sensitivität.

H-B1 für G2–G4 (Arm 2) und H-B2 bis H-B5 bilden eine sekundäre Familie (Holm, 0,05), ausgewertet nur, wenn H-B1 entschieden ist. Intervalle für Kurven, ψ und Steigungen per Bootstrap über ganze Läufe (ganze Kurven ziehen). **Beitrag je Weg** als Shapley-Zerlegung über die 2³ Knockouts (unabhängig von der Reihenfolge), beschreibend. Sensitivität für H-B2: linear, logistisch, zwei Knicke (Kreuzvalidierung über Läufe); das Hauptmodell (ein Knick) ist fest.

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)

---

# Methods

## 4 Vorprüfung und Streichregel

Ein Faktor ohne Wirkung verdoppelt den Plan und liefert nur Rauschen. Er wird vor dem Hauptlauf nach dieser Regel gestrichen.

**Läufe (Seeds 9000–9029, je Zelle 30):**
- R0; jeder zweistufige Faktor einzeln auf Stufe 1 (6 Zellen); K auf Stufe 1 und 2 (2 Zellen); „alle an“ (alle sieben Faktoren auf Stufe 1, K = 1); jeder Faktor einzeln aus „alle an“ ausgeschaltet (7 Zellen). Das sind 17 Zellen, alle mit S = an.
- Zusätzlich R0 mit S = aus und „alle an“ mit S = aus (2 Zellen), um die Streuung für S zu kennen.
- Zusammen 19 Zellen × 30 = **570 Läufe**.

**Regel.** Ein Faktor wird **gestrichen**, wenn das 95-%-Intervall seines Effekts (gepaarte Differenz zur Bezugszelle) **in beiden Lagen** (aus R0 und aus „alle an“), **im Stadtmittel und in G1** und **für jedes der drei Maße** ganz innerhalb der Äquivalenzgrenzen liegt:

| Maß | Äquivalenzgrenze δ_v |
|---|---|
| Y1 | ± 1 Prozentpunkt |
| Y2 | ± 0,5 h |
| Y5c | ± 10 je 1.000 (Grenze der Deutbarkeit, Nachprüfung 2d R6) |

„Unklar“ heißt: Der Faktor bleibt. K wird nur gestrichen, wenn beide Stufen die Regel erfüllen. Jeder gestrichene zweistufige Faktor halbiert den Plan.

**S und K** werden nie gestrichen: S ist als wirksam bekannt, K ist der Kern der Frage.

**Faktor F und N.** Für F und N sagen wir einen Nullbefund voraus (Abschnitt 6.3). Die Streichregel gilt für sie wie für alle anderen. Wird F gestrichen, ist die Vorhersage H-F mit den Daten der Vorprüfung beantwortet (Äquivalenz in allen Lagen und Maßen) und wird so berichtet. F wird dann in Design S weiter variiert.

**Was die Vorprüfung nicht ansieht.** Die Auswertung der Vorprüfung berechnet nur Einzeleffekte, die Streuung je Zelle und die Grundniveaus. Sie berechnet **keine** Wechselwirkung und keinen Gruppenkontrast der Haupthypothese. Das Skript gibt diese Größen nicht aus; die Rohläufe der Vorprüfung werden mit SHA-256 abgelegt und erst nach dem Hauptlauf geöffnet, und zwar nur für den Platzhalter-Test, nicht für die Hypothesen.

---

### 7.1 Einheit und Schätzung

- **Einheit ist der Lauf.** Jeder Lauf liefert je Zelle, Gruppe und Maß einen Wert. Kontraste (IC, Δ, Effekte) werden **je Seed** über die gepaarten Zellen gebildet und dann über die Läufe gemittelt.
- **Intervalle:** Perzentil-Bootstrap über Läufe (10.000 Ziehungen, ganze Seeds mit allen Zellen ziehen, damit die Paarung erhalten bleibt). Zur Kontrolle das Normal-Intervall aus dem Monte-Carlo-Standardfehler (MCSE); weichen beide um mehr als 10 % der Breite ab, wird das breitere berichtet.
- **MCSE** steht neben jeder berichteten Zahl (Morris et al. 2019).
- **Varianzzerlegung** des vollfaktoriellen Plans (ANOVA-Anteile je Haupteffekt und Wechselwirkung, je Gruppe und Maß), getrennt vom Anteil des Zufalls zwischen Seeds. Beschreibend.
- Keine Ausschlüsse von Läufen. Bricht ein Lauf ab, wird er mit demselben Seed wiederholt; bricht er wieder ab, fällt dieser Seed in **allen** Zellen heraus (berichtet).

### 7.3 Kopplungstest, Knockouts, Hebel

- **Kopplungstest:** Weil S Faktor des Plans ist, steckt er in den 384 Zellen. Alle Kontraste von 6.2 und S-A2 werden zusätzlich mit S = aus berichtet, als Differenz „mit minus ohne Winter-Kopplungen“ (beschreibend).
- **Mechanismus-Knockouts** auf R0 und „alle an“ (30 Läufe): Netz aus, Mobilität gleich für alle, Auskühlung gleich für alle. Sie zeigen, welcher Mechanismus Δ trägt (beschreibend, gepaart).
- **Hebel** auf R0 und „alle an“: D1 Vorsorge nach BBK, D4 besonnene Bevölkerung, L1 Nachsehen bei Alleinlebenden ab 75, L2 Wärmebus, L3 Entlastung der Feuerwehr am Leuchtturm. Hebel, die bei Teil 2 nicht gebaut sind, entfallen und werden dort als Abweichung genannt. Beschreibend, je Gruppe.

### 7.5 Platzhalter-Test

In jedem Lauf der neun Zellen der Haupthypothese zieht das Modell 20 Pseudogruppen in der Größe von G1 zufällig aus G1 ∪ Mitte (fester Seed je Lauf) und gibt für sie Y1 und Y2 aus. Δ_pseudo = IC_pseudo − IC_Mitte zeigt, wie groß Δ allein durch Zufall und Gruppengröße wird. Berichtet als Verteilung neben Δ. Der Code dafür wird vor dem Pilot gebaut und ändert keine anderen Ausgaben.

---

## 8 Design S: Spannen der Annahmen (erkundend)

(Früher „Design B“ in `szenario.json`; nicht zu verwechseln mit Modul B und mit Design B, den Storylines.) **Stand:** Hier steht ein Plan. Der Code ist seit 20.12.2026 vorbereitet (`validierung/faktoren.py → FAKTOREN_V2`, `02_morris.py --v2`, `03_sobol.py --v2`; Rauchtest mit 4 Trajektorien gelaufen), gerechnet ist Design S noch nicht. Annahmen, deren Größe unsicher ist, kommen **nicht** als Faktoren in Design A, sondern werden über ihre Spannen aus `szenario.json` variiert:

| Parameter | Spanne |
|---|---|
| Hilfe-Rate je Tag (`hilfe_rate_tag`) | 0–0,8 |
| Hilfe-Budget (`hilfe_budget_h`) | 24–96 h |
| Nachsehen-Rate je Tag (`nachsehen_rate_tag`) | 0,1–0,9 |
| Isolierte Haushalte (`n_isoliert`) | 0–0,5 |
| Leitungsfrost: Frostsumme / Innentemperatur | 100–400 K·h / 4–10 °C |
| Akutrate je Person und Tag | 0,3–1 % |
| Informationstempo (`netz_haus_rate`, `netz_telefon_rate`, `netz_gruppe_rate`) | 0,3–0,9 / 0,1–0,6 / 0,1–0,6 |
| Genug Sprit für die Abreise (`tank_genug_anteil`) | 0,4–0,9 |
| RTW tags (`rtw_tag`) | 2–6 |
| Winter-Kopplungen (Stärken) | Spannen aus `szenario.json`, sonst × 0,5 bis × 2 |
| Diesel-Nachschub für Heime über Feuerwehr/BOS (`fw_diesel_nachschub`) | ja / nein; Kräfte je Heim 0,25–1 (Standard an, 0,5) |
| Feuerwehr-Pool, falls F in der Vorprüfung gestrichen wird | 7–18 Kräfte, 10–30 % betroffen, 1–4 h |

Verfahren: Morris-Screening (20 Trajektorien, 2 Seeds je Punkt) auf R0 und „alle an“, Maße Y1, Y2, Y5c für Stadt und G1; danach Sobol (N = 256, Mittel über 3 Seeds je Punkt, Zufallsanteil getrennt berichtet) für die wichtigsten fünf Faktoren. Dazu ein fester Vergleich **mit und ohne Nachbarschaftshilfe** (Hilfe- und Nachsehen-Rate 0) für R0 und „alle an“. `n_isoliert` (0 / 0,25 / 0,5) ist ein Schalter der Bevölkerung und läuft als eigener Zusatzlauf. Design S hat keine Hypothesen; eine Abbruchregel nach MCSE ist hier erlaubt.

**Kipppunkte.** Der Leuchtturm kippt in keiner Zelle von Design A (höchstens K = 0,97 bzw. 1,08). Kipppunkte und Schwellen werden darum in Design C und in den Storylines untersucht, nicht in Design A.

**Design C** (Scenario Discovery mit PRIM, Robust Decision Making mit den Hebeln, Emulator-Sobol je Gruppe) ist ebenfalls erkundend und wird nicht im Einzelnen registriert. Sein Ergebnis wird nie als Bestätigung einer Hypothese berichtet.

---

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)

---

# Performance Measures

### 6.2 Primäre Hypothesen

| Nr. | Hypothese | Maß | α (zweiseitiges Intervall) |
|---|---|---|---|
| **H-A1** | G1 trägt einen überproportionalen Gesamt-Compound: Δ(Y1) > δ_Y1 | Y1 | 0,0125 (98,75-%-KI) |
| **H-A2** | dasselbe in Y2: Δ(Y2) > δ_Y2 | Y2 | 0,0125 (98,75-%-KI) |
| **H-B1** | Herdenschutz: IE_G1(80 %) < −δ_B (Abschnitt 7.4) | Y2 | 0,025 (97,5-%-KI) |

Das Gesamtniveau der primären Familie ist damit 0,05 (Bonferroni: 0,025 für Design A, geteilt auf zwei ko-primäre Maße, und 0,025 für Modul B). Jede Hypothese wird einzeln entschieden und berichtet. Eine Gesamtaussage „Krisenverkettung trifft die Hauptgruppe überproportional“ gilt als gestützt, wenn H-A1 **oder** H-A2 bestätigt ist; die Bonferroni-Teilung deckt genau diesen Fall ab.

**Entscheidung über das Intervall gegenüber δ** (wie ein Äquivalenz- bzw. Mindesteffekt-Test, Lakens 2017; keine p-Werte auf Simulationsläufe, White et al. 2014):

| Ausgang | Bedingung |
|---|---|
| **bestätigt** | Intervall ganz über +δ |
| **widerlegt: kein überproportionaler Compound-Effekt in G1** | Intervall ganz innerhalb (−δ, +δ) |
| **umgekehrt: Rand trägt weniger** | Intervall ganz unter −δ |
| **nachweisbar, aber unter der Mindestrelevanz** | Intervall über 0, aber nicht ganz über +δ und nicht ganz in (−δ, +δ) |
| **unklar** | alles andere |

Auch „widerlegt“ ist ein berichtbares Ergebnis. Die V1-Befunde (Überlappung im Stadtmittel) machen keinen Ausgang wahrscheinlicher; wir legen **keine Erwartung der Richtung** fest.

### 7.1 Einheit und Schätzung

- **Einheit ist der Lauf.** Jeder Lauf liefert je Zelle, Gruppe und Maß einen Wert. Kontraste (IC, Δ, Effekte) werden **je Seed** über die gepaarten Zellen gebildet und dann über die Läufe gemittelt.
- **Intervalle:** Perzentil-Bootstrap über Läufe (10.000 Ziehungen, ganze Seeds mit allen Zellen ziehen, damit die Paarung erhalten bleibt). Zur Kontrolle das Normal-Intervall aus dem Monte-Carlo-Standardfehler (MCSE); weichen beide um mehr als 10 % der Breite ab, wird das breitere berichtet.
- **MCSE** steht neben jeder berichteten Zahl (Morris et al. 2019).
- **Varianzzerlegung** des vollfaktoriellen Plans (ANOVA-Anteile je Haupteffekt und Wechselwirkung, je Gruppe und Maß), getrennt vom Anteil des Zufalls zwischen Seeds. Beschreibend.
- Keine Ausschlüsse von Läufen. Bricht ein Lauf ab, wird er mit demselben Seed wiederholt; bricht er wieder ab, fällt dieser Seed in **allen** Zellen heraus (berichtet).

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)

---

# Number of Repetitions

### 7.2 Laufzahl (Nachprüfung 2d R6)

Die Laufzahl ist im bestätigenden Teil **fest**, ohne Abbruchregel (eine datengesteuerte Abbruchregel würde die Schätzung verzerren und die Paarung brechen).

- **Mindestens 30 Läufe je Zelle** in allen 384 Zellen.
- **Zellen der Haupthypothese** (R0, die sieben Einzelzellen, „alle an“): *n*_H = kleinstes Vielfaches von 10 zwischen 30 und 200, für das die halbe Breite des 98,75-%-KI höchstens δ/2 ist, also 2,50 · σ̂_Δ / √*n*_H ≤ δ/2, gleichwertig MCSE ≤ δ/5. Das gilt für Y1 und Y2; das größere *n* zählt.
- σ̂_Δ ist die Standardabweichung von Δ über die Seeds der Vorprüfung. Sie wird **verblindet** geschätzt: Das Skript gibt nur die Standardabweichung aus, nicht den Mittelwert von Δ.
- Reichen 200 Läufe nicht, bleibt es bei 200, und wir berichten vorab in Teil 2, dass „unklar“ wahrscheinlich ist.
- **Y5c** streut in kleinen Gruppen stark (MCSE 3–4 je 1.000 bei 20 Läufen in G2). Y5c wird darum nur als **Haupteffekt über alle Zellen gemittelt** je Gruppe ausgewertet; Unterschiede unter 10 je 1.000 werden nicht gedeutet. Zellgenaue Y5c-Werte sind beschreibend.

Rechenzeit: 0,45–0,89 s je Lauf mit 8 Prozessen (Messungen von C und der Abschlussprüfung). 384 Zellen × 30 Läufe = 11.520 Läufe ≈ 1,5–3 h, dazu die Mehrläufe der Hypothesenzellen.

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)

---

# Software / Computational Details / Seeds

Python (Projekt-Umgebung .venv, Lockfile im Repository). Modell abm.py, Zweig v2; Commit mit diesem Text und SHA-256 aller Dateien in praeregistrierung_v2_sha256.txt.

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)

---

# Other / Anything else (Grenzen, Abweichungen, Quellen)

## 9 POM-Nachtrag V2: Kalibrier- und Validierungsmuster (Frage C)

- **Kalibriermuster:** M1 und M1b (Berlin Sept. 2025: Nutzung der Anlaufstellen, Last je Leuchtturm). Sie dienen nur der Kalibrierung und, falls gerechnet, dem History Matching. Sie werden **nicht** als Validierung gezählt.
- **Validierungsmuster:** M2–M10 aus `validierung/muster.json`, mit denselben Zielen, Toleranzen und Ampelregeln wie am 17.12.2026. Kein Parameter wird an ihnen eingestellt.
- **Neues Muster M11 (Berlin Südwest, Januar 2026):** Einsätze wegen Sauerstoff- und Beatmungsgeräten. Ziel: rund 40 je 100.000 Ew. in 104 h, für Sankt Augustin in 72 h rund 15. Grün 8–30, gelb 4–8 oder 30–45, sonst rot. Die Quelle ist eine Sekundärquelle (Feuerwehrprotokoll nach Podcast, „zu prüfen“), darum höchstens gelb. **Offenlegung:** Der Modellwert (rund 40 je Lauf) ist vorab bekannt; M11 ist deshalb kein blinder Test, sondern eine benannte Grenze.
- **Rechnen:** `validierung/01_muster_pruefen.py` auf der V2-Basis in R0, 20 Läufe je Variante, dazu Morris und Puls-Test auf V2 (Kältewelle ergänzt). Ergebnis als Tabelle V1 gegen V2.

---

## 10 Bekannte Grenzen (vorab benannt)

- Die Informationskette ist zu schnell: Nach 72 h sind fast alle gewarnt (Muster M8–M10 gelb).
- Akutrate über dem Normalbedarf; Leitungsfrost ist eher eine Obergrenze (56 % ohne Leitungswasser in K1+S).
- Abreise rund 9 % statt 18 % (Texas, M3), weil Tankstellen ohne Notstrom angenommen sind; nicht nachgestellt.
- Geräte-Notfälle rund 40 je Lauf, etwa 2,6-mal so viele wie nach dem Berlin-Muster (M11); nicht getunt.
- **Notruf in R0 eher optimistisch:** Am Tiefpunkt sind 21 % der Bevölkerung im Netz und können zu Hause 112 wählen. In Berlin 2026 war der Mobilfunk nach etwa 30 min weg; Stufe M = 1 liegt näher an Berlin. „112 geht über jedes laufende Netz“ ist der stärkste Hebel für Y5c und nur als Annahme belegt; Festnetz mit USV steht auf 0.
- **Rettungsdienst nie knapp:** Auch mit Krankentransporten (rund 55–60 in 72 h) bleibt die Wartezeit unter 0,3 h. Engpässe beim Rettungsdienst zeigt das Modell erst bei deutlich weniger Fahrzeugen (Design S).
- **Leuchtturm kippt nie** in Design A; Kipppunkte sind dort keine Aussage.
- Y5c streut in kleinen Gruppen stark (Abschnitt 7.2).
- **Horizont 72 h:** Mehrere Ketten (Pflege, Diesel, Leitungsfrost) setzen erst nach 24–48 h ein; Berlin 2026 dauerte 104 h.
- Weil die Informationskette zu schnell ist, unterschätzen W und M den Informationsmangel eher.
- **Hauptergebnisse gelten nur mit dem Campus-File-Seed.** Mit dem Ersatz-Seed (ohne Campus-File) sind die Gruppen anders zusammengesetzt (z. B. 95+: 1.268 statt 142 Personen, G2 5.400 statt 4.500); Nachrechnungen damit prüfen nur die Logik.
- Stundensockel der Wartezeiten (R4); ein gelöster Geräte-Notfall bleibt mit leerem Gerät zu Hause (R7).
- Tod und bleibende Schäden sind nicht modelliert; Y5c misst Stunden mit offenem Notfall.
- Kein Einkommen in der Bevölkerung; Pflegebedarf und Medikamente beruhen teils auf simulierten Befragungsdaten.
- Tagesbevölkerung, Pendler und Wiederversorgung nach 72 h fehlen.

---

## 11 Was in Teil 2 festgeschrieben wird (nach Pilot und Vorprüfung, vor dem Hauptlauf)

1. Ergebnis der Vorprüfung je Faktor (gestrichen / bleibt / unklar) und die **endgültige Faktorliste**.
2. Die Zahlen δ_Y1, δ_Y2 und δ_B nach den Regeln 6.4 und 7.4.
3. Die Laufzahl *n*_H nach 7.2 und die Laufzahl in Modul B.
4. Git-Tag `v2.0-rc`, SHA-256 von `abm.py`, `daten/szenario.json`, `bevoelkerung/agenten/*` und vom Auswertungsskript.
5. Welche Hebel gebaut sind (7.3).

Teil 2 ändert nichts an Hypothesen, Maßen, Gruppen, Entscheidungsregeln oder Streichregel. Jede andere Änderung ist eine Abweichung.

---

## 12 Abweichungen von der Präregistrierung vom 17.12.2026 (`muster.json`)

Fortlaufend nummeriert nach den Abweichungen 1–7 in `report/validierung.md` Teil 3.

| Nr. | Abweichung | Grund |
|---|---|---|
| 8 | Muster werden auf einer neuen Modellversion (V2) erneut geprüft | Version 2 ändert Mechanismen (Netz, KRITIS, Kräfte); die Ziele und Ampelregeln aus `muster.json` bleiben unverändert |
| 9 | M1 und M1b gelten ausdrücklich als **Kalibrier**muster, nicht als Validierung | V1 hat die Anlaufstelle an Berlin 2025 kalibriert (19.12.2026); ein Muster, an dem kalibriert wurde, kann nichts validieren. In V1 hieß es schon „Kalibrierungskontrolle“ |
| 10 | Neues Muster M11 (Berlin 2026, Geräte-Notfälle) | Version 2 hat Rettungsdienst und Geräte-Notfälle; Modellwert vorab bekannt (Abschnitt 9) |
| 11 | Sensitivitätsanalyse auf V2 mit Netz- und Kräfteparametern und mit Kältewelle | Vorschlag aus `report/validierung.md` 2.6; der Faktorbereich ist neu (Design S) |
| 12 | H-B1 bis H-B5 auf Y2 statt Y1 (gegenüber dem Plan in `szenario_design_v2.md` 5b; keine frühere Registrierung betroffen) | Boden-Effekt von Y1 in R0 (Nachtrag P1 der Abschlussprüfung); Entscheidung 20.12.2026 vor dem Hochladen |

---

## 13 Quellen

Alle DOIs sind im Projekt über Crossref geprüft (`report/szenario_design_v2.md` Abschnitt 9 und `report/statistik_best_practice.md` Abschnitt 6), wo nicht anders vermerkt.

- Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. *JRSS B, 57*(1), 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
- Downer, B., et al. (2025). Pflegeheime bei gleichzeitigem Strom- und Wasserausfall in Texas 2021 (vollständige Angabe in `szenario_design_v2.md` 9).
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70 (ohne DOI).
- Lakens, D. (2017). Equivalence tests. *Social Psychological and Personality Science, 8*(4), 355–362. https://doi.org/10.1177/1948550617697177
- Morris, T. P., White, I. R., & Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods. *Statistics in Medicine, 38*(11), 2074–2102. https://doi.org/10.1002/sim.8086
- Muggeo, V. M. R. (2003). Estimating regression models with unknown break-points. *Statistics in Medicine, 22*(19), 3055–3071. https://doi.org/10.1002/sim.1545
- Romano, J. P., & Wolf, M. (2005). Exact and approximate stepdown methods for multiple hypothesis testing. *JASA, 100*(469), 94–108. https://doi.org/10.1198/016214504000000539
- Siepe, B. S., et al. (2024). Simulation studies for methodological research in psychology: A standardized template for planning, preregistration, and reporting. *Psychological Methods* (DOI zu prüfen).
- VanderWeele, T. J., & Knol, M. J. (2014). A tutorial on interaction. *Epidemiologic Methods, 3*(1), 33–72. https://doi.org/10.1515/em-2013-0005
- White, J. W., Rassweiler, A., Samhouri, J. F., Stier, A. C., & White, C. (2014). Ecologists should not use statistical significance tests to interpret simulation model results. *Oikos, 123*(4), 385–388. https://doi.org/10.1111/j.1600-0706.2013.01073.x

Halloran, Hudgens, Kunreuther & Heal und weitere Literatur zu Modul B: siehe `szenario_design_v2.md` 5b und 9.

(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)
