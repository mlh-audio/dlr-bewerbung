# Paket Version 2: Inhalt, Umsetzungsplan, Verteilung, Start-Prompt und Vollständigkeits-Check

*Stand 18.12.2026, ca. 01:10 Uhr (Fassung 2: Performance-Teil 2.5, Unterpakete 2a–2g in Teil 2A, Start-Prompts je Unterpaket in Teil 4). Nur Planung und Doku: Am Code, an den Daten und an den Szenarien ist nichts geändert. Gebaut wird erst nach Marvins Startbefehl, und zwar **je Unterpaket** („START PAKET 2a“ usw.).*

**Quellen dieses Plans** (alle im Projektordner):
`report/plan_v2_profile_netzwerk.md` · `report/v2_umsetzung_recherche.md` · `report/statistik_best_practice.md` · `report/forschungsstand_abgleich.md` · `report/kritis_karte_compound.md` · `report/szenario_design_v2.md` · `report/gesamtcheck_v2.md` · `bevoelkerung/pruefung_pflege.md` · `kontext/emf_standorte_st_augustin.md` (+ zwei CSV) · Koordinator-Zusammenfassungen „Paket Version 2: was du freigegeben hast“ und „Szenariendesign für Version 2“.

Wo diese Datei und eine Quelle sich widersprechen, gilt diese Datei. Wo sie etwas offen lässt, gilt die Quelle. Widersprüche zwischen den Quellen stehen in Teil 5.

---

## Teil 1: Paketinhalt (was beschlossen ist)

Grundsatz für den ganzen Umbau: **Alles Neue bekommt einen Schalter mit V1-Standard.** Mit alten Einstellungen rechnet `abm.py` bitgleich wie Version 1. Ein automatischer Test sichert das ab. Version 1 wird vor dem Umbau als Git-Tag `v1.0` eingefroren.

### 1.1 Verpackung und Reproduzierbarkeit (vor dem Umbau)

Quelle: `gesamtcheck_v2.md`, Rang 1–3, 5, 6.

| Nr. | Punkt | Inhalt |
|---|---|---|
| V-1 | Git | `git init`, erster Commit des V1-Stands, Tag **`v1.0`**, danach Arbeitszweig `v2`; `v2.0` erst nach Review |
| V-2 | Ein Befehl für alles | Bevölkerung und Validierung stehen schon in `alles_ausfuehren.sh` (E hat das für V1 eingebaut). In V2 kommen Pflegebedarf, Typen, Netz, Masten, Statistik-Skripte und das Szenario-Design dazu |
| V-3 | Lauf-Protokoll | `ergebnisse/lauf_manifest.json` je Gesamtlauf: Commit, Python- und Paketversionen, Seeds, **Bevölkerungsquelle** (Campus/Ersatz/Gitter), **Mastquelle** (schematisch/EMF-1-km/EMF-Punkte), Datum, Laufzeit, Rechner |
| V-4 | Lockfile | `requirements-lock.txt` (pip freeze), `.python-version`, R-Paketversionen für `survey/messmodell_cfa.R`; PyMC (+ ArviZ) und ggf. EMA Workbench neu in `requirements.txt` |
| V-5 | README | Laufzeit-Platzhalter füllen, Weg ohne Campus-File („Ersatz, Abweichung ca. 1 Prozentpunkt“) |
| V-6 | Datenschutz/Lizenz im Repo | `.gitignore` ergänzen: `kontext/emf_standorte_st_augustin.csv` (CC BY-ND, nur intern), Netzdateien `bevoelkerung/agenten/netz_*`, alles Agenten-Feine; Quellenangabe BNetzA in `LICENSE-INHALTE.md` |

### 1.2 Bevölkerung: Pflegebedarf, abhängige Merkmale, Typen

Quelle: `bevoelkerung/pruefung_pflege.md`, `v2_umsetzung_recherche.md` Abschnitt 2.

1. **Neues Merkmal `pflegebedarf`** (0/1, optional Pflegegrad) als bedingte Zuweisung nach der IPU in `merkmale.py`: Wahrscheinlichkeit nach Alter (5er-Gruppen) × Geschlecht × Wohnform aus der Pflegestatistik 2025 (Destatis, Tabelle 22421-b02). Privathaushalt = „zu Hause / (Bevölkerung − vollstationär)“; Gemeinschaftsunterkunft ab 65 = Heimbewohner, Anteil nahe 1. Optional NRW-Niveau (8,8 % / 7,7 %). Quelle und Annahmen in `merkmale_annahmen.json`.
2. **`pflege` (Pflegeverantwortung, Item MA11) reparieren:** heute ab 80 immer 0 (dünne Spender-Schicht). Neu: In Haushalten mit pflegebedürftiger Person bekommt Partner/Partnerin oder ein anderes erwachsenes Mitglied `pflege = 1`; sonst 12 % (Annahme aus 01).
3. **Abhängige Merkmale:** `mobil_eingeschraenkt`, `medikamente`, `strom_geraet` hängen von `pflegebedarf` ab (Quoten belegen oder als Annahme mit Spanne markieren). `auto` bei pflegebedürftigen Alleinlebenden senken, Kalibrierung auf 78 % der Haushalte halten.
4. **Prüfung:** `pruefen.py` prüft die Quote je Alter × Geschlecht × Wohnform auf ±2 Prozentpunkte; `04_validierung.py` bekommt die Vergleichstabelle.
5. **Soziodemografische Typen per LCA** auf der synthetischen Bevölkerung (für Auswertung und Karte, nur aggregiert veröffentlichen). Verhaltensunterschiede je Typ nur, wo die Literatur sie belegt (`v2_umsetzung_recherche.md` Tabelle 2.3).

### 1.3 Mobilfunkmasten: echte Standorte

Quelle: `kontext/emf_standorte_st_augustin.md` (EMF-Datenbank der BNetzA, Abruf 18.12.2026).

- 45 Standorte im Stadtgebiet, davon 31 Mobilfunk belegt und 40 wahrscheinlich. Sie liegen in nur **22 der 1-km-Zellen**. Das Modell hat heute 38 gleichmäßig verteilte Masten (je 1-km-Zelle einer).
- **Lizenz:** Die Punktliste (`kontext/emf_standorte_st_augustin.csv`) bleibt **intern** (CC BY-ND, keine Bearbeitung). Öffentlich nur die Zählung je 1-km-Zelle (`kontext/emf_standorte_st_augustin_je_1km.csv`) und daraus abgeleitete Modellmasten, mit Quellenangabe.
- **Modell:** Neuer Schalter `mast_quelle` = `"schematisch"` (V1) | `"emf_1km"` (Hauptlauf, öffentlich nachrechenbar: je Zelle mit Standort ein Mast am Zellmittelpunkt, 22 Masten, gewichtet mit Anzahl) | `"emf_punkte"` (nur intern, Sensitivität). Jeder Agent wird dem **nächstgelegenen** Mast zugeordnet (Voronoi), nicht mehr seiner eigenen Zelle.
- **Sensitivität:** 31 statt 40 Standorte (die 9 ohne Antennenliste weglassen); `emf_punkte` gegen `emf_1km`.
- Die 5 „Sonstige Funkanlage“-Standorte zählen nicht als Mobilfunk. Notstrom und Akkulaufzeit bleiben Annahmen (die Datenbank sagt dazu nichts). Betreiber werden nicht genannt.

### 1.4 Netzwerk und Heterogenität

Quelle: `plan_v2_profile_netzwerk.md`, `v2_umsetzung_recherche.md`.

- **Räumliches Mehrschichtennetz auf Haushaltsebene** (nach Guarino et al. 2021): Schichten Hausgemeinschaft/Nachbarschaft (N, Hausgemeinschaft stärker gewichtet, Näherung über Zelle × Gebäudetyp), Familie in der Stadt und außerhalb (F), Bekannte (B, Homophilie nach Alter, Distanzabfall), **Pflegedienst-Kanten** (ambulanter Dienst ↔ Pflegebedürftige, braucht `pflegebedarf`), **digitale Nachbarschaftsgruppen** (nur mit Mobilfunk und Akku). Kanten mit Kanalbedingung (zu Fuß, Mobilfunk, Auto), Gewicht und ohne Doppelzählung. Isolierte Haushalte nach Alter und Haushaltsgröße. Später aus Befragungsdaten geschätzt (ERGM, Krivitsky & Morris 2017).
- **Mechanismen über die Kanten:**
  - Herdeneffekt als **komplexe Ansteckung** (erst ab 2 Kontakten). Die V1-Form (Anteil der Nachbarn) bleibt als Strukturvariante.
  - Warnung weitergeben (N persönlich, F/B nur mit Netz) und **Gerüchte** (nur Sensitivität, Standard aus).
  - **Nachbarschaftshilfe mit Hilfe-Budget** (Helfende verbrauchen eigene Vorräte, begrenzte Zahl Hilfen), **Hilfe suchen** (Isolierte fragen seltener), **gezieltes Nachsehen bei Älteren** (Welfare-Check).
  - Abreise nur mit Ziel (F-Kante nach außerhalb oder kleiner Restanteil).
- **Prüfungen des Netzes:** Gradverteilung, Clustering, Isolationsanteil gegen DEAS/SHARE (zu prüfen), Nullmodell mit neu verdrahteten Kanten, Vergleich mit V1 (k = 8).
- **Hierarchisch geschätzte Parameterstreuung** (PyMC) nach Bayesian Workflow: Prior-Prüfung, R̂, Parameter- und Modell-Recovery, **SBC**. Realistisch schätzbar sind τ für Nachbar- und Warnungseffekt (3 Vignetten je Person). Im ABM je Lauf eine Posterior-Ziehung.
- **PMT-Profile (LPA) nur als Methodentest mit Nulltest:** `01` bekommt `--profile K`; ohne echte Profile muss die LPA „keine Klassen“ finden.

### 1.5 KRITIS und Winter-Kopplungen

Quelle: `kritis_karte_compound.md`.

| Nr. | Element | Umsetzung |
|---|---|---|
| G1 | Kliniken richtig | Asklepios Kinderklinik nur für Kinder; Erwachsene zu Randknoten Siegburg und Bonn mit Fahrzeit; Rettungsdienst fährt dorthin (schließt K26) |
| G2 | Pflegeheime | eigene Orte mit Bewohnerzahl (OSM + Pflegestatistik), Notstrom ja/nein als Annahme, Auskühlung → Akutfälle; Bewohner = GU-Personen ab 65 mit `pflegebedarf` |
| G3 | Ambulant Gepflegte, stromabhängige Geräte | Personenmerkmal (aus 1.2) mit Geräte-Akku; Pflegedienst-Kanten aus 1.4 |
| G4 | Feuerwehr doppelt gebunden | gleiche Kräfte für Leuchttürme und Einsätze; Einsatzlast steigt mit Kälte und Kerzen/CO |
| G5 | Dialyse | Ort, falls in der Stadt (prüfen), sonst Randknoten; Patienten werden nach 48–72 h ohne Dialyse Akutfälle |
| G6 | Abwasser | Zell-/Gebäudemerkmal (Tieflage, Keller, Hebeanlagen) statt Punkten |
| W | Winter-Kopplungen (Schalter **S**) | Akkus und Mast-USV schwächer bei Frost, mehr Einsätze, Pflegebedürftige häufiger Akutfälle, Leitungen frieren in ausgekühlten Wohnungen (koppelt Kälte an Wasser) |
| K | Kartenebenen ohne Modellwirkung | Wasserwerk, Wärmeorte, Bahn, Banken, Polizei nur als „Orientierung“ in der Legende |
| Q | Zitieren | DISruptionMap: Schneider, Halekotte, Mentges & Fiedrich (2025), *Scientific Reports, 15*, https://doi.org/10.1038/s41598-025-89469-0 |

Alle neuen Werte stehen mit Begründung, Quelle und Spanne in `daten/szenario.json` und im Annahmen-Register.

### 1.6 Szenariendesign Version 2

Quelle: `szenario_design_v2.md` (überarbeitete Fassung, Abschnitte 4–6) und Marvins Festlegung.

**Hypothese (vorab registriert):** Compound-Effekte verstärken sich nicht im Stadtmittel, sondern bei Menschen am Rand der Gesellschaft.

**Faktoren (Stufe 0 = Grundszenario R0):**

| Kürzel | Faktor | Stufen |
|---|---|---|
| K | Kältewelle ab 36 h | 0 = keine (3/0 °C); 1 = −8/−12 °C tags/nachts (wie B1); 2 = −12/−15 °C |
| W | späte Warnung | 3 h / 12 h |
| H | Herdenverhalten | Standard / verstärkt (in V2 über Netzkanten, Stufe 1 für die komplexe Ansteckung neu festlegen) |
| F | Feuerwehr gebunden (ersetzt B4) | verstärkte Leuchttürme + Grundlast / 1 Kraft je Leuchtturm + höhere Grundlast |
| N | Nachbarschaftshilfe schwach | Hilfe-Budget voll / halbiert |
| M | Mobilfunk großflächig | Berlin-Kurve / ohne Aggregat-Nachschub |
| A | Wasserausfall | wie heute (5 % ab 24 h, 15 % ab 48 h) / 50 % ab 24 h, 80 % ab 48 h (Stresstest, Annahme) |
| S | Strukturschalter Winter-Kopplungen | an (Hauptlauf) / aus (Kopplungstest) |

- **Design A (bestätigend):** vollfaktoriell **3 × 2⁶ = 192 Zellen × 30 gepaarte Läufe = 5.760 Läufe**, dazu Kopplungstest (S aus, +5.760), Mechanismus-Knockouts und Hebel (ca. 480 Läufe), bei Bedarf 60 statt 30 Läufe für die 9 Zellen der Haupthypothese (+270). **Kein** fraktioneller Plan.
- **Vorprüfung** (510 Läufe): Ein Faktor wird nur gestrichen, wenn sein 95-%-KI aus R0 **und** aus „alle an“, im Stadtmittel **und** in G1, ganz in ±δ_v liegt (δ_v = 1 Prozentpunkt auf Y1, 0,5 h auf Y2). Wechselwirkungen und Δ werden dabei nicht angesehen.
- **Hauptmaß Y1:** Anteil mit ≥ 12 h am Stück mit mindestens 2 gleichzeitigen Mängeln (unversorgt, ausgekühlt, Medikation leer bzw. Akutfall unbehandelt, ohne Information). Sekundär Y2 Deprivations-Personenstunden, Y3 Versorgungsverlust, Y4 Schutzverlust, Y5 unbehandelte Akutfälle je 1.000; Verteilung p50/p90/p99, CVaR₁₀, Atkinson.
- **Gruppen (vorab aus der Literatur):** G1 alleinlebend ab 75 **in Privathaushalten** (`gu == 0`, Replikat 1: 2.825 Personen, 5,0 %; **Hauptgruppe**, Marvin 18.12.; alte Definition mit Heim-/GU-Bewohnern, 3.349 Personen, bleibt als `g1_inkl_gu` für eine Sensitivitätsanalyse), G2 Pflegebedarf (**neu über `pflegebedarf`**, nicht `pflege`), G3 ohne Auto, G4 Haushalt mit Kind unter 6; Mitte = in keiner Gruppe. Erkundend: stromabhängig, wärmeverwundbar, Schnittmengen.
- **Haupthypothese:** Δ = IC_G1 − IC_Mitte für den Gesamt-Compound (alle an gegen Summe der Einzeleffekte, Kältestufe 1) auf Y1, additive Skala, Δ > δ (Vorschlag 2 Prozentpunkte, nach Pilot fest). G2–G4 nur danach, mit Holm. Alles Weitere erkundend (FDR). Gepaarte Differenzen mit 95-%-KI statt p-Werten, Quantile statt nur Mittelwerte.
- **Design C (erkundend):** Scenario Discovery mit PRIM über 12 stetige Faktoren (1.000 Punkte × 3 Läufe) auf „verdeckte Krisen“ (Rand kippt, Mittel ruhig); Multiclass Scenario Discovery; Emulator + Sobol je Gruppe. RDM „robust für wen?“ mit Hebeln D1 BBK-Vorsorge, D4 Besonnenheit, D3 Diesel, Netz (Hilfe/Paten) sowie neu L1 Welfare-Check, L2 Wärmebus, L3 Feuerwehr-Entlastung (5 Hebel × 200 Punkte × 3 Läufe).
- **Storylines** werden aus A und C abgeleitet (keine eigene Rechnung).
- **Ausgabe je Lauf × Gruppe** (keine Agentendateien): Voraussetzung im Code.

### 1.7 Statistik

Quelle: `statistik_best_practice.md`, Top 5 und Tabelle 4.

1. Szenarien als **gepaarte Differenzen mit 95-%-KI** (gemeinsame Zufallszahlen), Mindestrelevanz vorab, keine p-Werte auf Simulationsläufe; MCSE in allen Ergebnistabellen.
2. **Recovery als Simulationsstudie nach ADEMP** (100–200 Datensätze; Bias, Abdeckung, MCSE je Parameter), für `02` und für das hierarchische Modell.
3. **Annahmen-Unsicherheit in die Kernzahlen** über History Matching (oder ABC-Rejection), Kernzahlen als Spanne über die nicht ausgeschlossenen Annahmen. **Nur gegen Kalibriermuster**, nicht gegen die Validierungsmuster (siehe Teil 5).
4. **Messmodell:** ordinale CFA (WLSMV) im Gesamtlauf, Invarianz bis skalar, ω mit Intervall, Plausible Values statt geschrumpfter Faktorwerte.
5. **Kalibrierung und Validierung an Berlin trennen:** an 2025 kalibrieren, an 2026 prüfen (Datenlage siehe Teil 5).
6. Dazu: Hazard Ratios und marginale Effekte (02), Morris auf Kältewelle und Zufallsanteil bei Sobol trennen, Stichprobenfehler der realen Muster neben die Ampel, Replikat-Varianz der Bevölkerung ausweisen.

### 1.8 Fragebogen und Design

Quelle: `forschungsstand_abgleich.md`, `v2_umsetzung_recherche.md` Abschnitt 5.

- **Netzwerk-Modul (ca. 3 min):** LSNS-6, OSSS-3, kollektive Wirksamkeit (Teil Zusammenhalt/Vertrauen, deutsche Fassung Gerstner, Wickes & Oberwittler 2019), drei eigene, als nicht validiert markierte Blackout-Items (Hilfe erwartet, eigene Hilfebereitschaft, Unterkunft außerhalb, digitale Gruppe), optional Kurz-Namensgenerator. **Nutzungsrechte je Instrument prüfen**, Originalwortlaut verwenden.
- **Herkunft je Item:** Jedes PMT/PADM-Item an etablierte Vorlagen anlehnen (Bubeck et al. 2013/2018, Babcicky & Seebauer 2019, ASKU) und die Vorlage im Codebook dokumentieren (S/A/E-Kennung).
- **Präregistrierung des Survey-Analyseplans** mit öffentlichem Zeitstempel (OSF), zusammen mit der Validierung und dem Szenariendesign (Teil 2, M3).
- Neue Codebook-Größen für Netz und Hilfe, damit das ABM sie später aus echten Daten bekommt.

### 1.9 Spiel

Quelle: `forschungsstand_abgleich.md` Abschnitt 3. Das **Modell im Spiel bleibt V1**; geändert wird nur Ethik und Didaktik.

- Nachbesprechung am Ende mit BBK-Tipps (Debriefing).
- Evaluation (Realismus- und Engagement-Items, Vergleich mit dem Survey; keine Lernwirkung behaupten).
- Einwilligung für Gesundheitsdaten (Medikamente, Art. 9 DSGVO), Altersprüfung, Inhaltshinweis; Text „fünf Fragen“ auf die echte Zahl (acht) korrigieren.

### 1.10 Doku

- ODD+D und TRACE auf V2-Stand (V1-Fassung schreibt E gerade), STRESS-Checkliste für die Simulationsexperimente, ADEMP für Recovery und Power.
- Annahmen-Register: alle neuen Annahmen mit Spanne. Report, README, Karte-Legende.
- Grenzen (Gesamtcheck Abschnitt 4) fortschreiben.

### 1.11 Nicht im Paket

- Web-Demo (`web/`) bleibt V1. Website und Paper erst nach Marvins Freigabe, auf V2-Zahlen.
- Version 3: Berlin-Validierung auf echtem Gebiet, Übertragung auf weitere Städte, gestufter Netzwiederaufbau, Tagesbevölkerung.

---

## Teil 2: Umsetzungsplan

### 2.1 Abhängigkeiten

```
M0 Sicherung (Git v1.0, Lockfile, Manifest)
 │
 ├─► M1a Bevölkerung: pflegebedarf, pflege-Fix, abhängige Merkmale ─► LCA-Typen ─► Netz
 ├─► M1b Masten (EMF) in bevoelkerung.py + Karte           ┐
 ├─► M1c KRITIS-Geodaten (F): Pflegeheime, Kliniken, Dialyse, Abwasser
 ├─► M1d Methodik: Item-Vorlagen, Netzwerk-Modul, Codebook-Größen (Doku)
 └─► M1e Präreg-Entwurf Teil 1 (Gruppen, Maße, Hypothese, Vorprüfregel, Muster)
                         │
M2 Modellkern abm.py (C), in dieser Reihenfolge:
   2.1 Schalter-Gerüst + V1-Gleichheitstest + Ausgabe je Gruppe (Y1–Y5) + Masten aus raum
   2.2 pflegebedarf nutzen + Netz-Mechanismen (Herde, Warnung, Hilfe, Welfare-Check, Abreise)
   2.3 KRITIS Gesundheit G1–G3, Dialyse, Feuerwehr geteilt
   2.4 Wasser Stufe 1, Abwasser, Winter-Kopplungen S, Faktoren K/W/H/F/N/M/A in szenario.json
   2.5 Zeittest (s je Lauf), Speichertest
M2s Statistik parallel zu M2 (nach M1a): 01 --profile/--heterogen (C), 02c PyMC + SBC + ADEMP (G),
    ordinale CFA + Plausible Values (Methodik), LPA-Methodentest (Methodik)
                         │
M3 Präregistrierung Teil 1 öffentlich (Marvin: OSF) ─► Pilot + Vorprüfung ─► Präreg Teil 2 ─► Tag v2.0-rc
                         │
M4 Rechnen (nur ein großer Job gleichzeitig):
   Design A ─► Kopplungstest ─► Design C/RDM ─► 03/05/07/09 auf V2 ─► Validierung V2 + History Matching
   ─► G 08/10 ─► F Karte
                         │
M5 Review-Gegencheck ─► E Doku (ODD+D, TRACE, STRESS, Report, Register, README) ─► Tag v2.0
                         │
M6 (nur nach Freigabe) Website, Paper
```

### 2.2 Meilensteine mit Tests

| Meilenstein | Fertig, wenn … (Abnahmetest) |
|---|---|
| **M0 Sicherung** | `git tag` zeigt `v1.0` auf dem V1-Endstand; `./alles_ausfuehren.sh --schnell` grün; `ergebnisse/lauf_manifest.json` geschrieben; `requirements-lock.txt` da; `git check-ignore kontext/emf_standorte_st_augustin.csv` trifft |
| **M1a Bevölkerung** | `pruefen.py` grün mit neuem Prüfpunkt Pflegequote ±2 pp je Alter × Geschlecht × Wohnform; `pflege` ab 80 > 0; 40 Replikate (Campus + Ersatz) neu; Tabelle in `04_validierung.py`; Gruppengrößen G1–G4 neu gezählt und an Validierung gemeldet |
| **M1a Netz/Typen** | `netz_rXX.npz` für alle Replikate; Tests: symmetrisch, keine Kante im Haushalt, Grad- und Isolationswerte je Altersgruppe ausgegeben, Nullmodell erzeugbar; LCA-Typen mit BIC/Entropie, nur aggregierte Tabelle |
| **M1b Masten** | `lade_fuer_abm(mast_quelle=…)` liefert `raum["mast"]` und `raum["mast_xy"]` für alle drei Quellen; Standard `"schematisch"` gibt bitgleich V1; Zahl Masten 38/22/40 wird gedruckt; Karte zeigt die öffentliche Variante |
| **M1c KRITIS-Daten** | `st_augustin/daten/` enthält Pflegeheime (mit Platzzahl oder Annahme), Kliniken inkl. Randknoten Siegburg/Bonn mit Fahrzeit, Dialyse (oder „keine in der Stadt“), Abwasser-Merkmal; Quellen im Kopf der Datei |
| **M1d Methodik** | Codebook mit S/A/E-Kennung und Vorlage je Item; Netzwerk-Modul im Fragebogen; `codebook_pruefen.py` grün; Rechteprüfung je Instrument dokumentiert |
| **M2 Modellkern** | (1) V1-Gleichheitstest: alle Schalter aus → `DataFrame.equals` mit v1.0 für R0, B1, D1; (2) je Mechanismus ein Knockout-Test mit erwarteter Richtung; (3) Ausgabe je Lauf × Gruppe mit Y1–Y5 vorhanden; (4) `szenario.json` hat Faktoren K, W, H, F, N, M, A, S mit Begründung je Stufe; (5) Zeittest: s je Lauf und MB je Prozess in `AENDERUNGEN_C.md` |
| **M2s Statistik** | ADEMP-Recovery 02 (≥ 100 Datensätze) mit Bias/Abdeckung/MCSE; PyMC: R̂ < 1,01, keine Divergenzen, SBC-Ränge gleichverteilt; LPA-Nulltest findet ohne Profile 1 Klasse und mit `--profile 3` drei; CFA ordinal mit ω-KI und Invarianzstufen |
| **M3 Präreg** | Teil 1 öffentlich zeitgestempelt (OSF oder Ersatz), Hash im Repo; Pilot/Vorprüfung gerechnet ohne Blick auf Δ; Teil 2 mit endgültiger Faktorliste, Laufzahl und Tag `v2.0-rc` |
| **M4 Rechnen** | alle Läufe fertig, Einzelläufe als CSV, Manifest je Lauf; POM-Ampel V1 vs. V2; Haupthypothese mit KI beantwortet (bestätigt / widerlegt / unklar) |
| **M5 Abschluss** | Review-Gegencheck ohne offene kritische Punkte; `./alles_ausfuehren.sh` grün; Doku auf V2; Tag `v2.0` |

### 2.3 Rechenzeiten

Annahmen: V1 braucht 2,2–2,8 s je Lauf bei 56.060 Agenten auf einem Kern; gerechnet wird mit 8 Prozessen (ca. 600 MB je Prozess). Für V2 (Netz, Hilfe, Gesundheit, Gruppen-Ausgabe) nehme ich **8 s je Lauf** an (Spanne 5–15 s). Der Zeittest in M2 ersetzt diese Annahme. Formel: Läufe × s ÷ 8.

| Block | Läufe bzw. Last | bei 5 s | **bei 8 s** | bei 15 s |
|---|---|---|---|---|
| Bevölkerung: Merkmale + Netz + LCA, 40 Replikate | – | 10–15 min | 10–15 min | 10–15 min |
| 01/02 + ADEMP-Recovery 02 (200 × ca. 7 s, parallel) | – | 5 min | 5 min | 5 min |
| 02c PyMC: ein Fit | – | 5–15 min | 5–15 min | 5–15 min |
| SBC + Recovery hierarchisch (100 Fits, verkleinertes Modell, 8 parallel) | – | 1–2 h | 1–2 h | 1–2 h |
| Pilot + Zeittest | 120 | 1 min | 2 min | 4 min |
| Vorprüfung | 510 | 5 min | 9 min | 16 min |
| **Design A Hauptlauf** | 5.760 | 60 min | **96 min** | 3,0 h |
| Kopplungstest (S aus) | 5.760 | 60 min | 96 min | 3,0 h |
| Knockouts, Hebel, Aufstockung | 750 | 8 min | 13 min | 23 min |
| Design C (PRIM) + RDM | 6.000 | 63 min | 100 min | 3,1 h |
| 03/05/07/09 auf V2 (V1 ca. 45–60 min; 2⁴ in 05 entfällt, durch A ersetzt) | – | 1,5 h | 2–2,5 h | 4 h |
| Validierung V2 (POM, Morris mit Netzfaktoren, Sobol, Puls) | – | 1,5 h | 2 h | 4 h |
| History Matching (ca. 300 Punkte × 10 Läufe) | 3.000 | 31 min | 50 min | 1,6 h |
| G 08/10 | – | 20 min | 30 min | 1 h |
| F Karte (17 bzw. neue Szenarien) | – | 15 min | 25 min | 45 min |
| **Summe** | ca. 22.000 ABM-Läufe | **ca. 9 h** | **ca. 12–13 h** | **ca. 22 h** |

**Folgerungen:**
- Der Mac hat 8 Kerne. Zwei große Jobs gleichzeitig machen beide langsamer und können den Speicher sprengen. **Regel: immer nur ein Job über 10 min**, der Koordinator vergibt die Reihenfolge (Rechen-Slot). Kurze Tests dürfen nebenher laufen.
- Die lange Rechnung (A + Kopplungstest + C) passt in eine Nacht. Bei über 15 s je Lauf: erst Laufzahl auf 20 senken, dann Kopplungstest nur für Kältestufen 1 und 2 (128 Zellen). Fraktionelle Pläne bleiben ausgeschlossen.
- Option (Marvin entscheidet): Große Läufe in einer privaten Cloud-Sitzung rechnen, wie es der Validierungs-Thread für V1 gemacht hat. Die Bevölkerungsdateien dürfen dann nur in diese private Sitzung, nie in ein öffentliches Repo.

### 2.4 Bauzeit und Dauer

| Block | Bauzeit (Thread-Stunden, geschätzt) |
|---|---|
| M0 Verpackung | 2–3 h |
| M1 Bevölkerung (Pflege, Typen, Netz, Masten) | 5–8 h |
| M1 KRITIS-Daten + Karte | 3–4 h |
| M1/M2 Methodik (Items, CFA, LPA) | 8–12 h |
| M2 Modellkern C | 12–18 h (**kritischer Pfad**) |
| M2s Statistik G | 5–8 h |
| M3 Präreg + Pilot | 2–3 h + Marvin (OSF) |
| M4 Auswertung A/C, Validierung, HM | 6–10 h + ca. 12 h Rechnen |
| M5 Doku + Review | 8–12 h |
| Spiel A | 4–6 h (parallel, unabhängig) |

Der kritische Pfad ist M0 → M1a → **C (M2)** → M3 → M4 → M5. Mit parallelen Threads sind das realistisch **2–3 Tage**, davon eine Nacht Rechnen. Um C zu entlasten, bauen andere Threads alles, was nicht in `abm.py` stehen muss (Netz, Masten, KRITIS-Daten, Gruppen-Definitionen, Statistik-Skripte); C integriert.

### 2.5 Performance: was sich optimieren lässt

**Was es schon gibt** (gelesen in `abm.py`, Zeilen ca. 1765–1860): Im Bevölkerungsmodus laufen die Seeds schon parallel über einen `fork`-Pool mit 8 Prozessen (`ABM_PROZESSE`), und die Replikate werden einmal geladen und zwischengespeichert (`BEVOELKERUNG["cache"]`). Die beiden naheliegenden Hebel „Parallelisierung über Seeds“ und „Bevölkerung cachen“ sind also schon da. Gemessen habe ich nichts: Die Shell auf deinem Rechner, die ich nutzen kann, ist eine Linux-VM mit 4 Kernen und 3 GB und kann die Mac-`.venv` nicht starten. Das Profiling ist darum die erste Aufgabe in 2a.

| # | Maßnahme | Gewinn (geschätzt) | Risiko | Bitgleich zu V1? | Empfehlung |
|---|---|---|---|---|---|
| P1 | **Profiling** von `simuliere` (cProfile + line_profiler) auf dem Mac, je ein Lauf R0 V1 und V2; Ziel < 5 s je Lauf in V2 | Voraussetzung für alles Weitere; typisch steckt 50–80 % der Zeit in 2–3 Stellen | keins | ja (nur Messen) | **ja, in 2a** |
| P2 | **Ergebnis-Cache je (Commit, Szenario-Hash, Seed)**: Jeder Lauf schreibt seine Kennzahlen in eine Datei; derselbe Lauf wird nie zweimal gerechnet | groß: Vorprüfung (510 Läufe) steckt komplett in Design A; R0, B1–B3, C1–C3 aus V1 decken sich mit Zellen von A; Wiederholungen des Gesamtlaufs nach reinen Doku-Änderungen kosten fast nichts | veralteter Cache, wenn der Schlüssel unvollständig ist → Schlüssel enthält Commit und vollständigen Szenario-Hash, `--ohne-cache` erzwingt Neurechnen | ja (gleicher Lauf = gleiches Ergebnis) | **ja, in 2a** |
| P3 | **Ein Pool für den ganzen Plan** statt eines Pools je `monte_carlo`-Aufruf; alle 5.760 Läufe in eine Aufgabenliste, längste zuerst | 5–15 % (weniger Fork-Starts, keine leeren Kerne am Ende jeder Zelle) | gering | ja (Seeds bleiben je Lauf fest) | **ja, in 2a** |
| P4 | **Nur Kennzahlen zurückgeben**: Arbeiter liefern je Lauf eine Zeile Kennzahlen + Gruppen-Histogramm statt der ganzen Stundentabelle | 5–20 % Zeit, deutlich weniger Speicher; macht 8 Prozesse mit V2 sicherer | gering; Stundenverläufe nur für die Zellen, die Grafiken brauchen | ja (Ergebnis gleich, nur weniger gespeichert) | **ja, in 2a** |
| P5 | **Kopplungstest nur dort, wo S wirken kann**: Wenn die Winter-Kopplungen nur bei Frost greifen, sind die 64 Zellen mit Kältestufe 0 bei S = an und S = aus identisch | 1.920 Läufe (≈ 30 min bei 8 s) | falsch, wenn S auch ohne Kältewelle wirkt (Nächte um 0 °C) → vorher an 3 Zellen prüfen, dass die Läufe bitgleich sind; sonst rechnen | – (V2) | **ja, mit Prüfung** |
| P5 | **GESTRICHEN (Abschlussprüfung 20.12.2026):** S wirkt auch bei K = 0 (Nächte um 0 °C kühlen Wohnungen aus; Y1 +0,10 pp, Y2 +0,16 h, G2 Y1 +0,41 pp). Design A rechnet alle 384 Zellen, S ist ein echter Faktor. Siehe report/abschlusspruefung_v2.md, Punkt 2. | – | – | – | **nein** |
| P6 | **Läufe aus Design C mehrfach nutzen**: Die 3.000 Läufe von Design C variieren die 6 unsicheren Parameter schon. History Matching und Sobol je Gruppe rechnen auf diesen Läufen bzw. auf ihrem Emulator statt eigener Läufe | ca. 3.000 Läufe für HM + 1–2 h direkte Sobol-Läufe | Emulatorfehler; Kalibriermuster müssen aus denselben Läufen berechenbar sein → Validierungs-Thread prüft Emulator per Kreuzvalidierung; direkter Sobol nur noch für die 3 wichtigsten Faktoren | – | **ja** |
| P7 | **Vektorisieren / dünne Matrizen** für Netz und Hilfe (`scipy.sparse`, keine Python-Schleifen über Haushalte) | entscheidet, ob V2 bei 3–5 s oder 10–20 s je Lauf landet | gering, wenn von Anfang an so gebaut | V1-Pfad unberührt | **ja, Bauvorgabe für 2b** |
| P8 | **Numba** für die heißesten Schleifen (nur wenn P1 Python-Schleifen zeigt) | 2–5× an der Stelle, gesamt meist 20–40 % | Numba hat einen eigenen Zufallsgenerator und andere Rechenreihenfolge → kann V1-Bitgleichheit brechen; neue Abhängigkeit | nur, wenn Numba **nicht** im V1-Pfad und **ohne** Zufall in der Numba-Funktion arbeitet | **erst nach P1–P4 und P7**, nur V2-Pfad |
| P9 | **MCSE-gesteuerte Abbruchregel** (aufhören, wenn das KI schmal genug ist) | 20–40 % weniger Läufe in Zellen mit wenig Streuung | Im präregistrierten Design verzerrt ein datengesteuertes Ende die Schätzung, und ungleiche Laufzahlen brechen die Paarung über Zellen | – | **nur in erkundenden Teilen** (Design C, Validierung, Pilot). Design A bleibt bei fester Laufzahl; die Laufzahl wird aus der Pilot-Streuung festgelegt und in Präreg Teil 2 eingefroren |
| P10 | **Gitter (2.500) statt 56.060** | 15–20× schneller | Gruppen G1–G4, Haushalte, Netz und Masten gibt es nur in der Bevölkerung → für alle Ergebnisse unzulässig | – | **nur** für Entwicklung, Unit-Tests und Rauchtests (`--schnell`); nie für berichtete Zahlen |
| P11 | **Weniger Replikate** (z. B. 10 statt 20) | Ladezeit, Speicher | Replikat-Streuung schlechter geschätzt | – | nein für Hauptläufe; ja für Pilot und Rauchtests |
| P12 | **Cloud** für die großen Läufe | Mac bleibt frei, eine Nacht weniger | Datenschutz (Bevölkerungsdateien verlassen den Mac); nur private Sitzung | – | **nur mit deiner Freigabe** (Entscheidung E4) |
| P13 | **Bauzeit: Unterpakete** statt eines Pakets (Teil 2A) | Threads warten weniger; jedes Unterpaket ist für sich vorzeigbar | mehr Übergaben | – | **ja** |

**Rechenzeit mit Optimierung** (8 s je Lauf angenommen; nach P1/P7 vielleicht 4–5 s):

| Block | ohne Optimierung | mit P2–P6, P9 |
|---|---|---|
| Vorprüfung + Design A | 6.270 Läufe, 1 h 45 min | 5.760 Läufe, 1 h 35 min (Vorprüfung im Cache) |
| Kopplungstest | 5.760 Läufe, 1 h 36 min | 5.760 Läufe, 1 h 36 min (P5 gestrichen) |
| Zusätze | 750 Läufe, 13 min | 750 Läufe, 13 min |
| Design C + RDM | 6.000 Läufe, 1 h 40 min | 6.000 Läufe, 1 h 40 min (dient zugleich HM und Sobol, P6) |
| History Matching | 3.000 Läufe, 50 min | 0 (P6) |
| 03/05/07/09 V2 | 2–2,5 h | ca. 1 h (Cache für R0/B/C-Zellen, nur Kennzahlen) |
| Validierung V2 | 2 h | ca. 1 h (Sobol über Emulator, Morris mit MCSE-Regel) |
| Rest (Bevölkerung, Statistik, G, Karte) | 3–4 h | 3–4 h (SBC bleibt teuer) |
| **Summe** | **ca. 12–13 h** | **ca. 8–9 h**; bei 5 s je Lauf ca. 6 h |

**Bitgleichheit:** P1–P4 und P11 lassen den V1-Pfad unverändert. Das prüft der V1-Gleichheitstest aus 2a (`DataFrame.equals` gegen `v1.0` für R0, B1, D1, mit 1 und mit 8 Prozessen). P8 darf erst rein, wenn derselbe Test weiter grün ist.

---

## Teil 2A: Unterpakete

Jedes Unterpaket startet mit einem eigenen Befehl, hat ein klares Ende mit Test und einen Zwischenstand, den man zeigen kann. Erst wenn ein Unterpaket abgenommen ist, startet das nächste auf seinem Pfad.

```
2a Sicherung + Bevölkerung + Performance-Grundlage
 ├─► 2b Netzwerk + KRITIS/Winter (Modell V2) ─┐
 ├─► 2c Statistik/Messmodell ─────────────────┼─► 2d Präreg + Hauptlauf (Design A) ─► 2f Erkundung + Validierung ─► 2g Doku
 └─► 2e Fragebogen/Spiel (unabhängig) ────────┘        (Survey-Analyseplan aus 2e nur als eigener Präreg-Teil, kein Blocker)
```

| Unterpaket | Inhalt | Threads | Ende / Abnahmetest | Vorzeigbarer Zwischenstand | Bauzeit | Rechenzeit (Mac) |
|---|---|---|---|---|---|---|
| **2a Sicherung + Bevölkerung** | M0 (git, `v1.0`, Lockfile, Manifest, `.gitignore`); `pflegebedarf`, `pflege`-Fix, abhängige Merkmale; Masten aus EMF (`mast_quelle`); im Modell: Schalter-Gerüst, V1-Gleichheitstest, Masten aus `raum`, **Ausgabe je Gruppe** (Y1–Y5, G1–G4), Profiling (P1), Ergebnis-Cache (P2), ein Pool (P3), nur Kennzahlen (P4); Karte zeigt echte Masten | E, Bevölkerung, C, F | Tests M0, M1a (Pflege), M1b; V1 bitgleich mit 1 und 8 Prozessen; Profiling-Bericht mit s je Lauf; Gruppen G1–G4 neu gezählt | **V1-Kernzahlen erstmals je Gruppe** (wer ist schon heute am Rand betroffen?), Pflegequote gegen Pflegestatistik, Karte mit echten Masten, Mast-Sensitivität 38 schematisch vs. 22 EMF | 8–12 h | ca. 30 min |
| **2b Netzwerk + KRITIS/Winter** | Typen (LCA), Mehrschichtennetz, Netz-Mechanismen (komplexe Ansteckung, Warnung, Gerüchte, Hilfe mit Budget, Welfare-Check, Abreise mit Ziel); KRITIS G1–G6, Feuerwehr geteilt; Wasser Stufe 1, Winter-Kopplungen S; alle Faktoren K/W/H/F/N/M/A/S in `szenario.json`; Zeittest; Review-Gegencheck Modell | Bevölkerung, F, C, Review | M1a Netz, M1c, M2 (Knockouts, V1-Gleichheit, Zeittest); Gegencheck ohne kritische Punkte; Tag `v2.0-modell` | **V1 gegen V2** für R0 und B1 je Gruppe; Netz-Kennzahlen (Isolierte, Grad); Karte mit Pflegeheimen und Kliniken; Wirkung jedes Mechanismus (Knockout-Tabelle) | 15–22 h | ca. 1 h |
| **2c Statistik/Messmodell** | `01 --profile/--heterogen`, ADEMP-Recovery 02, PyMC-Hierarchie + SBC, Hazard Ratios, gepaarte Differenzen + MCSE in 05/07/09; ordinale CFA, Invarianz, ω-KI, Plausible Values; LPA-Methodentest | C (01/02/05/07/09), G, Methodik | M2s-Tests | **Recovery- und SBC-Bericht**, CFA-Tabelle, LPA-Nulltest: zeigt, dass die Schätzkette hält | 10–15 h | 2–3 h (SBC) |
| **2d Präreg + Hauptlauf** | Präreg Teil 1 (Gruppen, Maße, Hypothese, Streichregel, Kalibrier- vs. Validierungsmuster) öffentlich; Pilot + Vorprüfung; Laufzahl und δ festlegen; Präreg Teil 2; Tag `v2.0-rc`; Design A + Kopplungstest + Knockouts + Hebel; **Modul B „Herdenschutz durch Vorsorge“** (`szenario_design_v2.md` 5b: Vorsorge von G1 fest, Quote der anderen in 21 Stufen, R0 vs. „alle an“, gleichmäßig vs. sozial geklumpt, Wege-Knockouts Kapazität/Hilfe/Information, ca. 5.850 Läufe; zweite Haupthypothese H-B1, beide Haupthypothesen auf α = 0,025); Auswertung nach Präreg; Review-Gegencheck | Validierung, C, Review, **Marvin (OSF)** | M3, beide Haupthypothesen beantwortet mit KI | **Antwort auf die Haupthypothesen** (bestätigt / widerlegt / unklar), Compound je Gruppe, Kälte × Wasser, **Herdenschutz-Kurve mit Schwelle** | 8–11 h | ca. 4,5 h |
| **2e Fragebogen/Spiel** | Item-Herkunft (S/A/E, Vorlagen), Netzwerk-Modul mit Rechteprüfung, Codebook-Größen, Survey-Analyseplan; Spiel: Debriefing, Evaluation, Einwilligung, Altersprüfung, „acht Fragen“; SoSci-Upload nach Login | Methodik, A, Browser | M1d; Spiel startet, `pruefe_logs.py` grün; SoSci 0 Abweichungen | **Fragebogen V2 als PDF**, Spiel mit Debriefing (Screenshots) | 10–14 h | Minuten |
| **2f Erkundung + Validierung** | Design C (PRIM, Multiclass, Emulator-Sobol je Gruppe), RDM „robust für wen“, History Matching (nur Kalibriermuster), POM/Morris/Puls auf V2, 03/05/07/09 auf V2, G 08/10, Karte V2, Storylines; Review-Gegencheck | Validierung, C, G, F, Review | M4-Tests | **verdeckte Krisen** (PRIM-Kästen), Hebel je Gruppe, Kernzahlen als Spanne, Ampel V1 vs. V2, Karte V2 | 8–12 h | 4–5 h |
| **2g Doku** | ODD+D/TRACE V2, STRESS, ADEMP, Report, Register, README, `alles_ausfuehren.sh` mit allen Schritten, Gesamtlauf, Tag `v2.0` | E, Review | M5 | **fertiges V2-Repo** (lokal), Bericht | 6–10 h | Gesamtlauf ca. 6–9 h (mit Cache deutlich weniger) |

**Was parallel laufen darf:** 2b, 2c und 2e nach 2a gleichzeitig (Rechen-Slot beachten: 2c-SBC und 2b-Zeittest nicht gleichzeitig). 2d braucht 2b. Ist 2c bis dahin fertig, rechnet der Hauptlauf mit Posterior-Ziehungen der hierarchischen Parameter; sonst mit festen Parametern (wie V1), und die Hierarchie kommt in 2f als Sensitivität. Das wird in Präreg Teil 2 festgeschrieben. 2f braucht 2d. 2g braucht 2f (2e muss bis dahin auch fertig sein).

**Abkürzung, wenn die Zeit knapp wird:** 2a → 2b → 2d ergibt schon die zentrale Aussage (Compound am Rand). 2c ändert die Punktschätzer kaum (simulierte Daten), 2f ist erkundend.

---

## Teil 3: Verteilung auf Threads

Jeder Thread ändert nur seine eigenen Dateien. Neue Dateien gehören dem Thread, der sie anlegt (Liste unten). Wer etwas in einer fremden Datei braucht, schreibt es dem Koordinator, der es weitergibt. Jede Fertigmeldung nennt geänderte Dateien, Tests, Laufzeiten und was der nächste Thread wissen muss.

| Thread | Besitz (alt + neu) | Auftrag V2 | Eingaben | Ausgaben | Abnahme | Wartet auf |
|---|---|---|---|---|---|---|
| **E** Doku/Verpackung | Doku, `report/` (außer neuen Fach-MDs anderer Threads), `README*`, `alles_ausfuehren.sh`, `.gitignore`, `LICENSE*`, `requirements*.txt`, neu `lauf_manifest.py` | **M0:** V1 fertig machen (läuft), `git init`, Commit, Tag `v1.0`, Zweig `v2`, Lockfile, Manifest, `.gitignore` (EMF-Punkte, Netzdateien), BNetzA-Quelle. **M5:** ODD+D/TRACE V2, STRESS, ADEMP-Abschnitte, Report, Register, README, `alles_ausfuehren.sh` mit allen neuen Schritten, Tag `v2.0` | V1-Endstand; am Ende alle Fertigmeldungen | Git-Repo, Manifest, Doku V2 | M0- und M5-Tests | M0: eigener V1-Abschluss. M5: Review |
| **Bevölkerung** | `bevoelkerung/`, neu `bevoelkerung/netzwerk.py`, `bevoelkerung/masten.py`, `bevoelkerung/typen_lca.py` | `pflegebedarf` + `pflege`-Fix + abhängige Merkmale; LCA-Typen; Mehrschichtennetz (N mit Hausgemeinschaft, F, B, Pflegedienst, digital) mit Kanalbedingungen; Masten aus EMF (`mast_quelle`), Voronoi-Zuordnung; `lade_fuer_abm(..., netz=, mast_quelle=)`; Gruppenmerkmale G1–G4 als Spalten bzw. Funktion `gruppen()` | Pflegestatistik 2025, `kontext/emf_*`, Campus-File, Plan 1.2–1.4 | 40 Replikate, `netz_rXX.npz`, `daten/masten_1km.csv` (öffentlich), Kennzahlen-Tabellen | M1a/M1b-Tests, V1-Gleichheit bei Standard | M0 |
| **F** Karte | `st_augustin/` | KRITIS-Geodaten (Pflegeheime, Kliniken + Randknoten, Dialyse, Abwasser, Orientierungsebenen); Masten aus `bevoelkerung.masten` (öffentliche Variante zeigen); später Karte V2: Y1 je Gruppe/Zelle, Isolierte, Legende „Orientierung“ | OSM, Pflegestatistik, Masten-Funktion | `st_augustin/daten/kritis.json` (o. ä.), Karte V2 | M1c-Test; Karte baut ohne Internet | M1c: M0. Karte V2: M4 |
| **C** Modell | `abm.py`, `01`, `02`, `03`, `05`, `07`, `09`, `daten/szenario.json`, `skalen.py`, `hazard_modell.py`, neu `11_szenarien_v2.py` (Design A + Auswertung) | M2.1–2.5 (siehe Teil 2); `01 --profile/--heterogen`, `geschlecht`/`bildung`; gepaarte Differenzen + MCSE in 05/07/09; Hazard Ratios; 2⁴ in 05 durch Design A ersetzen; `11_szenarien_v2.py` rechnet Vorprüfung, Design A, Kopplungstest, Knockouts, Hebel und wertet nach Präreg aus | M1a, M1b, M1c, Präreg Teil 1 | Modell V2, Ergebnisse A, `AENDERUNGEN_C.md` | M2-Tests; Auswertung exakt nach Präreg | M1a, M1b, M1c |
| **G** Statistik/Bayes | `08`, `10`, neu `statistik/` (`02c_hierarchisch.py`, `recovery_ademp.py`, `sbc.py`) | PyMC-Hierarchie (τ Nachbar/Warnung), SBC, Parameter- und Modell-Recovery nach ADEMP (auch für 02); Posterior-Ziehungen für das ABM in `daten/`; später 08/10 auf V2 | simulierte Survey-Daten aus 01 | `daten/posterior_handeln.npz`, Recovery-Berichte | M2s-Tests | C (01-Optionen); 08/10: M4 |
| **Methodik** | `survey/` | Item-Herkunft (S/A/E, Vorlagen Bubeck/Babcicky & Seebauer/ASKU); Netzwerk-Modul (LSNS-6, OSSS-3, kollektive Wirksamkeit, eigene Items, optional Namensgenerator) mit Rechteprüfung; Codebook-Größen für Netz/Hilfe; ordinale CFA (WLSMV), skalare Invarianz, ω-KI, Plausible Values; LPA-Methodentest mit Nulltest (`survey/lpa_methodentest.py`); Survey-Analyseplan für die Präreg; Evaluations-Items fürs Spiel | Recherche-MDs, Codebook | Fragebogen/Codebook/XML V2, `survey/analyseplan.md` | M1d-, M2s-Tests | M0; LPA: C (`--profile`) |
| **Validierung** | `validierung/` | Präreg (ein OSF-Projekt, drei Teile: POM-Nachtrag V2, Szenariendesign Teil 1/2, Survey-Analyseplan von Methodik); Trennung Kalibrier- und Validierungsmuster (Berlin 2025 / 2026); Design C (PRIM, Multiclass, Emulator-Sobol je Gruppe, RDM) als `validierung/05_scenario_discovery.py`; History Matching nur gegen Kalibriermuster; POM, Morris (+ Netzfaktoren, + Kältewelle), Sobol, Puls auf V2 | Gruppen + Maße (M1a, M2.1), `szenario_design_v2.md` | `praeregistrierung_v2*.md` + Hash, Ergebnisse C, HM-Spannen, V1/V2-Tabelle | M3- und M4-Tests | Entwurf: M0; Rechnen: M2 + M3 |
| **A** Spiel | `game/` | Debriefing mit BBK-Tipps, Evaluations-Items, Einwilligung Art. 9, Altersprüfung, Inhaltshinweis, „acht Fragen“; Modell bleibt V1 | BBK-Checkliste, Methodik-Items | Spiel V1.1 | Spiel startet, Logs unverändert lesbar (`pruefe_logs.py`) | Methodik (Items), sonst frei |
| **B** Web | `web/` | nichts (bleibt V1); nur prüfen, dass `daten_einbetten.py` mit V2-`parameter.json` noch läuft | – | – | `web/vergleich.py` grün | M4 |
| **Review** | `report/gegencheck_v2.md` (neu) | Gegencheck nach M2 (Mechanismen, V1-Gleichheit, Ketten) und nach M4 (Statistik, Präreg-Treue, Gruppen) | alles | Gegencheck-MDs | keine offenen kritischen Punkte | M2, M4 |
| **Browser/SoSci** | Live-Umfrage | Fragebogen V2 hochladen, Screenshots | Methodik V2 | SoSci-Projekt V2 | 0 Abweichungen | Methodik + Marvins Login |

---

## Teil 4: Start-Prompts je Unterpaket

So funktioniert es: Du schickst dem Koordinator **einmal** den Grundblock (Regeln und Entscheidungen). Danach startest du jedes Unterpaket mit seinem kurzen Befehl, sobald das vorige fertig gemeldet ist. Du kannst Grundblock und „START PAKET 2a“ auch in einer Nachricht schicken. Die Zeilen unter „Entscheidungen“ sind meine Empfehlungen; ändere, was du anders willst.

### 4.0 Grundblock (einmal schicken)

```text
GRUNDBLOCK PAKET VERSION 2 (gilt für alle Unterpakete 2a–2g)

Grundlage ist report/paket_v2.md auf meinem Mac (/Users/marvin/Desktop/agentic-model):
Teil 1 Inhalt, Teil 2 Plan mit Tests, 2.5 Performance, Teil 2A Unterpakete, Teil 3 Threads.
Gestartet wird immer nur das Unterpaket, das ich mit „START PAKET 2x“ freigebe. Gib jedem
beteiligten Thread seinen Auftrag aus Teil 2A und Teil 3 (Eingaben, Ausgaben, Abnahmetest,
worauf er wartet) und verweise auf die passenden Abschnitte der Quell-MDs.

ENTSCHEIDUNGEN:
1. Vor jedem Umbau: git init, Tag v1.0 auf dem V1-Endstand, Arbeitszweig v2, Lockfile,
   Lauf-Manifest. Nichts pushen, kein GitHub ohne mein Ok.
2. PyMC (und ArviZ) als neue Abhängigkeit: ja. EMA Workbench für PRIM: ja, falls nötig.
   Numba nur nach dem Profiling und nur, wenn der V1-Gleichheitstest grün bleibt.
3. Masten: Hauptlauf mit der öffentlichen 1-km-Variante (22 Masten aus der EMF-Zählung),
   Punktliste nur intern als Sensitivität, dazu 31 vs. 40 Standorte. Keine Betreiber nennen.
4. Pflegebedarf nach Pflegestatistik 2025 (Alter x Geschlecht x Wohnform), pflege-Fehler ab 80
   beheben. Gruppe G2 heißt Pflegebedarf (neue Variable, nicht pflege).
5. Szenariendesign wie Teil 1.6: vollfaktoriell 3 x 2^6 (K 0/1/2 = keine, -8/-12, -12/-15 °C
   tags/nachts), Kopplungstest als zweiter Durchgang (Zellen ohne Kältewelle nur, wenn S dort
   wirkt), kein fraktioneller Plan. Haupthypothese Gesamt-Compound bei Kältestufe 1 für G1
   gegen Mitte; Kälte x Wasser erste sekundäre Frage. delta und Laufzahl nach dem Pilot,
   vor Präreg Teil 2. Feste Laufzahl in Design A, MCSE-Abbruchregel nur in erkundenden Teilen.
6. Präregistrierung Teil 1 öffentlich auf OSF, bevor der Pilot läuft. Ich lade hoch, wenn der
   Text fertig ist. Bis dahin Hash im Repo.
7. Neue Fragebogen-Items (LSNS-6, OSSS-3, kollektive Wirksamkeit, eigene Items): ja, nach
   Prüfung der Nutzungsrechte. SoSci-Upload erst, wenn ich eingeloggt bin.
8. Web und Modell im Spiel bleiben V1. Das Spiel bekommt nur Debriefing, Evaluation,
   Einwilligung, Altersprüfung.
9. Ersatz-Bevölkerung vorerst NICHT veröffentlichen, bis die Zensus-Lizenz geprüft ist.
10. Große Läufe nur auf dem Mac. [ändern auf „auch private Cloud-Sitzung erlaubt“, falls gewollt]
11. Website und Paper warten, bis V2 fertig ist und ich sie freigebe.

REGELN FÜR ALLE THREADS:
- Python nur über .venv/bin/python. Installieren nur mit .venv/bin/python -m pip install.
- Code ausführlich auf Deutsch kommentieren, Methoden erklären.
- Selbst testen, bevor ihr fertig meldet. Abnahmetest aus Teil 2A/3 erfüllen.
- Nichts löschen. Überholtes nach _archiv/ verschieben.
- Jeder Thread ändert nur seine eigenen Dateien (Teil 3). Wünsche an fremde Dateien über den
  Koordinator.
- Alles Neue hinter einem Schalter mit V1-Standard. Mit alten Einstellungen rechnet abm.py
  bitgleich wie v1.0 (mit 1 und mit 8 Prozessen); der Test läuft bei jeder Änderung an abm.py.
- Gitter (2.500 Agenten) nur für Entwicklung und Rauchtests, nie für berichtete Zahlen.
- Simulierte Daten und Annahmen kennzeichnen. Jeder neue Wert bekommt Quelle oder „Annahme“ mit
  Spanne in szenario.json bzw. im Annahmen-Register.
- Keine erfundenen Quellen. Nur geprüfte Literatur (DOI), sonst „zu prüfen“.
- Campus-File-Daten, Agentendateien, Netzdateien und die EMF-Punktliste nie veröffentlichen,
  nur aggregiert zeigen.
- Präregistriertes nicht nachträglich anpassen. Kein Parameter wird an Validierungsmustern
  getunt; History Matching nur gegen Kalibriermuster.
- Szenariovergleiche als gepaarte Differenzen mit 95-%-KI und MCSE, keine p-Werte auf
  Simulationsläufe. Einzelläufe als CSV, Ergebnis-Cache nutzen.
- Rechen-Slot: nur ein Job über 10 Minuten gleichzeitig auf dem Mac; vorher beim Koordinator
  melden.
- Fertigmeldung: geänderte Dateien, Tests mit Ergebnis, Laufzeit, Folgen für andere Threads.
  Zahlen nur aus echten Läufen.
- Keine Mails, keine Uploads, kein Push, keine Anfragen an Behörden ohne mein Ok.
- Am Ende jedes Unterpakets: kurze Meldung an mich mit dem vorzeigbaren Zwischenstand aus
  Teil 2A, was ich ansehen soll und welcher Startbefehl als Nächstes dran ist.
```

### 4.1 Startbefehle

```text
START PAKET 2a – Sicherung + Bevölkerung + Performance-Grundlage
Umfang und Abnahme wie Teil 2A, Zeile 2a. Zuerst E: V1 abschließen, git init, Tag v1.0,
Lockfile, Manifest, .gitignore (EMF-Punktliste). Danach parallel: Bevölkerung (pflegebedarf,
pflege-Fix, abhängige Merkmale, bevoelkerung/masten.py) und C (Schalter-Gerüst,
V1-Gleichheitstest mit 1 und 8 Prozessen, Masten aus raum, Ausgabe je Gruppe G1–G4,
Profiling, Ergebnis-Cache, ein Pool, nur Kennzahlen). F zeigt die echten Masten auf der Karte.
Ende: V1-Kernzahlen je Gruppe, Pflegequote gegen Pflegestatistik, Mast-Vergleich 38 vs. 22,
Profiling-Bericht (s je Lauf).
```

```text
START PAKET 2b – Netzwerk + KRITIS/Winter
Umfang und Abnahme wie Teil 2A, Zeile 2b. Bevölkerung: LCA-Typen und Mehrschichtennetz (mit
Pflegedienst, Hausgemeinschaft, digitalen Gruppen, Kanalbedingungen). F: KRITIS-Daten
(Pflegeheime, Kliniken + Randknoten Siegburg/Bonn, Dialyse, Abwasser). C: Netz-Mechanismen
(komplexe Ansteckung, Warnung, Gerüchte nur Sensitivität, Hilfe mit Budget, Welfare-Check,
Abreise mit Ziel), KRITIS G1–G6, Feuerwehr geteilt, Wasser Stufe 1, Winter-Kopplungen S,
Faktoren K/W/H/F/N/M/A/S in szenario.json (F = Grundbindung, S = Kälte-Zusatzlast), alles mit
scipy.sparse statt Schleifen, dann Zeittest. Danach Review-Gegencheck des Modells, Tag
v2.0-modell. Ende: V1 gegen V2 je Gruppe, Knockout-Tabelle, Karte mit KRITIS.
```

```text
START PAKET 2c – Statistik/Messmodell
Umfang und Abnahme wie Teil 2A, Zeile 2c. C: 01 --profile/--heterogen, Hazard Ratios,
gepaarte Differenzen + MCSE in 05/07/09. G (neuer Ordner statistik/): PyMC-Hierarchie (tau für
Nachbar- und Warnungseffekt), SBC, Parameter- und Modell-Recovery nach ADEMP, auch für 02.
Methodik: ordinale CFA (WLSMV), skalare Invarianz, omega mit KI, Plausible Values,
LPA-Methodentest mit Nulltest. SBC nur im Rechen-Slot. Ende: Recovery- und SBC-Bericht.
```

```text
START PAKET 2d – Präregistrierung + Hauptlauf
Umfang und Abnahme wie Teil 2A, Zeile 2d. Validierungs-Thread schreibt Präreg Teil 1
(Gruppen, Maße Y1–Y5, Haupthypothese, Streichregel, Trennung Kalibrier-/Validierungsmuster)
und gibt mir den Text für OSF. Erst nach meinem Upload: Pilot und Vorprüfung (ohne Blick auf
Delta), Laufzahl und delta festlegen, Präreg Teil 2, Tag v2.0-rc. Dann C: Design A,
Kopplungstest, Knockouts, Hebel mit 11_szenarien_v2.py, danach Modul B Herdenschutz
(szenario_design_v2.md 5b; H-B1 bis H-B5 in Präreg Teil 1, delta_B nach Pilot), Auswertung genau nach Präreg.
Review-Gegencheck. Ende: Antwort auf die Haupthypothese mit KI, Compound je Gruppe.
```

```text
START PAKET 2e – Fragebogen/Spiel
Umfang und Abnahme wie Teil 2A, Zeile 2e. Methodik: Herkunft je Item (S/A/E, Vorlagen Bubeck,
Babcicky & Seebauer, ASKU), Netzwerk-Modul mit Rechteprüfung, Codebook-Größen für Netz und
Hilfe, Survey-Analyseplan (eigener Präreg-Teil), Evaluations-Items fürs Spiel. A: Debriefing
mit BBK-Tipps, Evaluation, Einwilligung Art. 9, Altersprüfung, Inhaltshinweis, „acht Fragen“.
SoSci-Upload erst, wenn ich eingeloggt bin. Ende: Fragebogen V2 als PDF, Spiel-Screenshots.
```

```text
START PAKET 2f – Erkundung + Validierung
Umfang und Abnahme wie Teil 2A, Zeile 2f. Validierungs-Thread: Design C (PRIM, Multiclass,
Emulator-Sobol je Gruppe), RDM „robust für wen“ mit D1, D3, D4, Netz und L1–L3, History
Matching auf den C-Läufen nur gegen Kalibriermuster, POM/Morris/Puls auf V2 mit V1/V2-Tabelle.
C: 03/05/07/09 auf V2 (Cache nutzen). G: 08/10 auf V2. F: Karte V2. Storylines aus A und C.
Review-Gegencheck. Ende: verdeckte Krisen, Hebel je Gruppe, Kernzahlen als Spanne.
```

```text
START PAKET 2g – Doku und Abschluss
Umfang und Abnahme wie Teil 2A, Zeile 2g. E: ODD+D und TRACE auf V2, STRESS, ADEMP, Report,
Annahmen-Register, README mit Laufzeiten, alles_ausfuehren.sh mit allen neuen Schritten,
voller Gesamtlauf grün, Tag v2.0. Danach Abschluss-Zusammenfassung an mich: was fertig ist,
wie sich die Kernzahlen gegenüber V1 verändert haben (mit KI), ob die Haupthypothese
bestätigt, widerlegt oder unklar ist, was ich zuerst ansehen soll, welche Entscheidungen noch
bei mir liegen.
```

---

## Teil 5: Vollständigkeits-Check

Abgeglichen: alle Quellen aus dem Kopf dieser Datei gegen Teil 1–4, dazu `daten/szenario.json`, `validierung/muster.json`, `.gitignore`, `alles_ausfuehren.sh`, `bevoelkerung/bevoelkerung.py`, `st_augustin/02_simulation_raeumlich.py` (nur gelesen).

### 5.1 Was ohne diesen Plan gefehlt hätte

| # | Lücke | Wo gelöst |
|---|---|---|
| L1 | **Gruppe G2 hängt an der falschen Variable.** `szenario_design_v2.md` 1.4 definiert G2 über `pflege` (Pflegeverantwortung, 11,8 %). Gemeint ist Pflegebedarf. Ohne Korrektur würde die Präregistrierung eine sinnlose Gruppe festschreiben, und die Gruppengrößen und „Mitte“ ändern sich mit dem neuen Merkmal. | 1.2, 1.6, M1a: neu zählen, erst dann Präreg Teil 1 |
| L2 | **Masten haben zwei Besitzer.** `raum["mast"]` kommt aus `bevoelkerung/bevoelkerung.py` (1-km-Zelle je Agent), die Mastpositionen der Karte aus `st_augustin/02`. Wenn nur F umstellt, rechnen Karte und ABM mit verschiedenen Masten. | 1.3: eine Quelle `bevoelkerung/masten.py`, F liest daraus |
| L3 | **Agenten in Zellen ohne Mast.** Mit 22 statt 38 Masten hat jede zweite Zelle keinen eigenen Mast. Ohne Voronoi-Zuordnung hätten diese Agenten gar keinen Mast. | 1.3 |
| L4 | **Randeffekt der Masten.** Die EMF-Liste enthält nur Standorte in der Stadt. Den Stadtrand versorgen in Wirklichkeit auch die 102 Standorte in Bonn-Beuel, Siegburg, Troisdorf und Niederkassel; erfasst sind sie nicht. Folge: Randzellen wirken im Modell schlechter versorgt. | offen: als Grenze nennen oder Pufferzone nachrecherchieren (Entscheidung E5) |
| L5 | **EMF-Punktliste ist nicht gitignored.** `.gitignore` schließt `kontext/emf_standorte_st_augustin.csv` noch nicht aus. | 1.1 V-6, M0 |
| L6 | **History Matching gegen dieselben Muster wie die Validierung** wäre zirkulär: Die Muster wären dann Kalibrierziele. | 1.7 Punkt 3: nur Kalibriermuster; Validierungs-Thread trennt vorab |
| L7 | **„An Berlin 2026 prüfen“ hat noch keine Zielgröße.** `validierung/muster.json` sagt ausdrücklich: Belegung Notunterkünfte Berlin Jan. 2026 „keine Zahl gefunden – nicht prüfbar“; Warnzeit und Mobilfunk 2026 sind nur Eingaben. | offen: Recherche nach einer 2026-Kennzahl (Nutzung Anlaufstellen/Notunterkünfte Südwest) oder Validierung 2026 als „nicht möglich“ berichten (E6) |
| L8 | **Überlappung der Faktoren F und S:** Beide erhöhen die Einsatzlast der Feuerwehr bei Kälte. Ohne klare Trennung ist der Kopplungstest nicht sauber. | 1.6: F = Grundbindung (1 Kraft, höhere Grundlast), S = zusätzliche Einsatzlast durch Kälte; C legt das in `szenario.json` fest |
| L9 | **Herde ×2 unter komplexer Ansteckung** ist nicht definiert: Ein Faktor auf einen Anteil wirkt anders als auf eine Schwelle von 2 Kontakten. | 1.6: C definiert Stufe 1 von H neu und begründet sie |
| L10 | **Rechenkapazität:** Mehrere Threads, die gleichzeitig große Läufe auf dem Mac starten, bremsen sich aus und können den Speicher sprengen. | 2.3 Rechen-Slot-Regel |
| L11 | **Drei Präregistrierungen** (POM-Nachtrag, Szenariendesign zweistufig, Survey-Analyseplan) liegen in drei Quellen und hätten drei Besitzer. | ein OSF-Projekt, Besitzer Validierung, Survey-Teil von Methodik |
| L12 | **SBC des hierarchischen Modells** ist rechenteuer (100 Fits). In keiner Quelle stand eine Laufzeit. | 2.3: verkleinertes Modell, 1–2 h |
| L13 | **C ist Engpass.** In den Quellen landet fast alles in `abm.py`. | Teil 3: Netz, Masten, KRITIS-Daten, Statistik, Design C bei anderen Threads |
| L14 | **Bewohner der Pflegeheime:** Ohne Verknüpfung hätte das Modell Pflegeheime ohne Bewohner und GU-Personen ohne Ort. | 1.5 G2: GU ab 65 mit Pflegebedarf = Heimbewohner |

### 5.2 Widersprüche zwischen den Quellen

| # | Widerspruch | Auflösung in diesem Plan |
|---|---|---|
| W1 | Kältestufen: Koordinator-Zusammenfassung „0, −8 und −15 °C“; `szenario_design_v2.md` 4.1: Stufe 1 = −8/−12, Stufe 2 = −12/−15 °C tags/nachts | Fassung aus `szenario_design_v2.md` (Tag/Nacht), weil Stufe 1 dann gleich B1 ist und mit V1 vergleichbar bleibt. Marvin bestätigt das mit dem Start-Prompt (Punkt 5). |
| W2 | „Noch offen“ in der Paketliste nennt 2^(6−1) und B4 raus; das spätere Szenariendesign ist 3 × 2⁶ vollfaktoriell | vollfaktoriell gilt (Marvin: Goldstandard). B4 geht in F auf. |
| W3 | `plan_v2_profile_netzwerk.md` 7: Faktorial 2⁵ mit „Netz/Hilfe an/aus“ | ersetzt durch Design A mit Faktor N (Hilfe schwach). Netz an/aus bleibt nur als Knockout. |
| W4 | `szenario_design_v2.md` Kurzfassung: 2⁶ mit 3.840 Läufen (ältere Fassung im Speicher) | überarbeitete Fassung gilt: 192 Zellen, 5.760 Läufe |
| W5 | Gesundheit: `kritis_karte_compound.md` G3 sagt „Merkmal `pflege` gibt es schon“ | falsch verstanden: `pflege` ist Pflegeverantwortung; G3 braucht `pflegebedarf` |
| W6 | Wer baut die Masten? EMF-Datei: „Einbau macht F“ | Bevölkerung baut die Zuordnung, F zeigt sie (L2) |
| W7 | Paketliste: „Warnung und Gerüchte über die Kanten“; Plan: Gerüchte nur Sensitivität | Gerüchte gebaut, Standard aus, nur Sensitivität |
| W8 | „Web und Spiel bleiben V1“ gegenüber Spiel-Punkten im Paket | Spiel-Modell bleibt V1; nur Ethik und Didaktik werden ergänzt |

### 5.3 Was noch nicht durchdacht oder belegt ist

- **Werte ohne Quelle:** Wasser Stufe 1 (50/80 %), alle Winter-Kopplungen, Hilfe-Budget, Isolationsanteil, Netzgrößen, Dialyse-Standort, Notstrom der Pflegeheime, Kältestufe 2 für das Rheinland (DWD-Häufigkeit). Sie gehen als Annahmen mit Spanne in die Sensitivität und ins Register. Eine Anfrage beim Wasserversorger oder der Stadt wäre besser, verlässt aber das Projekt (Marvin entscheidet).
- **Stichprobenplan für eine echte Erhebung** ist beschrieben, aber nicht festgelegt (Quoten, Gewichtung). Gehört in den Survey-Analyseplan.
- **Praktiker-Plausibilisierung** (ein Gespräch mit Feuerwehr oder Stadt) fehlt; sie wäre im TRACE die Augenschein-Validierung.
- **Parallelität:** Ob Ergebnisse von 1 vs. 8 Prozessen identisch sind, ist nicht geprüft. Gehört in den M2-Test.
- **Bildung** für LCA/Netz-Homophilie kommt aus dem Campus-File, im Ersatz-Seed fehlt sie. Ersatz braucht eine Annahme.
- **Migrationshintergrund/Sprache** fehlt in der Bevölkerung (Recherche 6.4). Bleibt Grenze.
- **Tagesbevölkerung** und **Wiederversorgung nach 72 h** bleiben Grenzen (V3).
- **Archivierte Fassung mit DOI** (Zenodo) erst nach GitHub-Entscheidung.
- **SoSci:** Free-Use-Antrag, Endseite mit Kontakt-Platzhalter und neue Projekt-ID für V2 sind noch offen.

### 5.4 Entscheidungen, die bei Marvin liegen

Im Start-Prompt sind meine Empfehlungen schon eingetragen. Offen bleiben:

| # | Frage | Empfehlung |
|---|---|---|
| E1 | OSF-Präregistrierung öffentlich (braucht dein Konto)? | ja; Alternative wäre ein Zeitstempel über ein GitHub-Release mit Zenodo-DOI |
| E2 | Ersatz-Bevölkerung veröffentlichen? | erst nach Prüfung der Zensus-Lizenz (dl-de/by-2-0); dann ja, weil sie keine Mikrodaten enthält |
| E3 | PyMC als Abhängigkeit? | ja |
| E4 | Große Läufe in einer privaten Cloud-Sitzung erlaubt? | im Grundblock steht „nur Mac“; mit den Optimierungen (2.5) sind es ca. 8–9 h, also eine Nacht. Cloud nur, wenn du Zeit sparen willst |
| E5 | Masten außerhalb der Stadt (Randeffekt) nachrecherchieren? | nein, als Grenze nennen; optional später |
| E6 | Berlin 2026 als Validierung: weiter Zahl suchen oder als „nicht prüfbar“ berichten? | eine kurze Recherche, sonst ehrlich berichten |
| E7 | Kältestufe 2 (−12/−15 °C) und Wasser Stufe 1 (50/80 %) als Stresstests ok? | ja, klar als Stresstest gekennzeichnet |
| E8 | Neue Hebel L1 Welfare-Check, L2 Wärmebus, L3 Feuerwehr-Entlastung in den RDM-Teil? | ja, Wirkung als Annahme |
| E9 | Mail an BNetzA (Referat 414) um Zustimmung für die Mastdaten? | nicht nötig, solange nur die 1-km-Zählung öffentlich ist |
| E10 | Anfragen an Wasserversorger, Stadt, Feuerwehr? | später, nach V2; im Paper als nächster Schritt |
| E11 | Neue Fragebogen-Items in die Live-Umfrage (neue SoSci-Version)? | ja, nach Rechteprüfung |

**Gesamturteil:** Mit diesem Plan ist das Paket aus meiner Sicht vollständig. Inhaltlich deckt es alle fünf Freigaben, die Masten, den Pflegebedarf und das neue Szenariendesign ab. Die zwei Punkte, die ohne Plan am ehesten schiefgegangen wären, sind die falsche Variable für G2 (L1) und die Masten mit zwei Besitzern (L2). Echte offene Risiken sind die Laufzeit von V2 (Zeittest in M2), die fehlende 2026-Zielgröße (L7) und die vielen Annahmen ohne Quelle bei Wasser und Winter-Kopplungen.
