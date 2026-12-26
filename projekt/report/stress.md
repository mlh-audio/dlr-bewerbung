# Simulationsexperimente nach STRESS-ABS

*Stand 20.12.2026 (Version 2). Gehört zu [odd.md](odd.md) (Modellbeschreibung) und zum Bericht
[report.md](report.md), Abschnitt 10.*

> **Alle Daten sind simuliert.** Die Bevölkerung ist synthetisch. Die Verhaltensparameter stammen
> aus einer simulierten Befragung, kein Mensch wurde befragt. Die Experimente zeigen die Logik von
> Wirkungsketten unter Annahmen und liefern keine empirischen Effektgrößen.

STRESS ist eine Checkliste dafür, wie Simulationsstudien berichtet werden (*Strengthening the
Reporting of Empirical Simulation Studies*; Monks et al., 2019). Für agentenbasierte Modelle gibt es
die Fassung **STRESS-ABS**. Die Gliederung unten folgt deren sechs Teilen mit ihren Unterpunkten.
Wo die Modellbeschreibung schon in [odd.md](odd.md) steht, verweist diese Datei nur darauf.

Berichtet werden die Experimente von **Version 2**: die Vorprüfung, Design A, die
Mechanismus-Knockouts, Modul B und Design S. Die Experimente von Version 1 (Szenario-Leiter, 2⁴-Design,
Kapazität, Hebel) beschreibt der Bericht in den Abschnitten 6–9.

---

## 1 Ziele

**1.1 Zweck des Modells.** Siehe [odd.md](odd.md), Abschnitt 1. Version 2 fragt, wen eine
Krisenverkettung trifft, und ob die Vorsorge der einen die anderen mitschützt.

**1.2 Ausgaben des Modells.** Je Lauf und Gruppe (Stadt, G1–G4, Mitte; jeweils alle und nur die
nicht Vorsorgenden):

| Maß | Kurz | Rolle in Design A |
|---|---|---|
| Y1 | Anteil mit ≥ 12 h am Stück mit ≥ 2 gleichzeitigen Mängeln | ko-primär |
| Y2 | Mangel-Personenstunden je Person | ko-primär (Modul B: primär) |
| Y1_ohne_info | Y1 ohne Info-Mangel | Sensitivität |
| Y3, Y4 | Versorgungs- und Schutzverlust (h) | sekundär bzw. beschreibend |
| Y5b, Y5c | Stunden mit offenem Akutfall bzw. schwerem Notfall je 1.000 | sekundär |
| Verteilung | p50, p90, p99, CVaR₁₀, Atkinson (ε = 1) von Y2 | beschreibend |

Genaue Definition der Mängel: [odd.md](odd.md), Abschnitt 4.10.

**1.3 Ziele der Experimente.**

| Experiment | Frage | Art | Stand |
|---|---|---|---|
| Vorprüfung | Welche Faktoren wirken so wenig, dass sie aus Design A fallen? | Streichregel, vorab festgelegt | gerechnet (570 Läufe) |
| **Design A** | Tragen Alleinlebende ab 75 einen Compound-Effekt über die Summe der Einzeleffekte hinaus (H-A1 auf Y1, H-A2 auf Y2)? | bestätigend, präregistriert | **gerechnet und ausgewertet** (5.760 Läufe) |
| Knockouts | Welcher Baustein trägt wie viel (ohne Netz, ohne Hilfe, ohne Nachsehen …)? | Verifikation | gerechnet (20 Läufe je Variante) |
| **Modul B** | Schützt die Vorsorge der anderen die Alleinlebenden ab 75, die nicht vorsorgen (H-B1)? Ab welcher Quote? | bestätigend, präregistriert | **gerechnet und ausgewertet** (Pilot 60 Läufe, Nachtrag 2b, Hauptlauf 5.490 Läufe); H-B1 bestätigt |
| Design S | Wie stark hängen die Ergebnisse an den Spannen der Annahmen? | erkundend | gerechnet: Morris (24 Annahmen) und Sobol (5), je in R0 und „alle an“ (`validierung.md`, Teil 7) |
| Design C | Wo kippt der Rand, während die Mitte ruhig bleibt (PRIM, RDM)? | erkundend | **nicht gerechnet** |

## 2 Logik

**2.1 Überblick.** Die Kette ist: Fragebogen → simulierte Antworten (`01`) → statistische
Modelle (`02`, `daten/parameter.json`) → synthetische Bevölkerung (`bevoelkerung/`) → ABM
(`abm.py`) → Experimente (`validierung/05`–`07`) → Auswertung. Ein Diagramm steht in der README
(Abschnitt „Was wo liegt“); der Ablauf je Stunde steht in [odd.md](odd.md), Abschnitt 3.

**2.2 Logik des Grundmodells.** [odd.md](odd.md), Abschnitte 3, 4 und 7. Die V2-Basis schaltet
diese Bausteine ein: Netz, komplexe Ansteckung, KRITIS Gesundheit, Heime, Notruf-Vorrang,
Leitungsfrost über die Frostsumme, Tank-Modul, Notfallarten, RTW-Pool, Feuerwehr-Pool,
Pflegedienst v3 und echte Masten mit Redundanz (`szenario.json → v2_basis`).

**2.3 Logik der Szenarien.** Design A ist vollfaktoriell. Jede Stufe ist ein Override in
`szenario.json → faktoren_v2`, mit Begründung und Quelle bzw. „Annahme“.

| Faktor | Stufe 0 (R0) | Stufe 1 (Stufe 2) |
|---|---|---|
| K Kältewelle ab 36 h | keine (3/0 °C) | −8/−12 °C (−12/−15 °C) |
| W späte Warnung | nach 3 h | nach 12 h |
| H Herdenverhalten | Standard | Koeffizient des Nachbar-Hinweisreizes × 2 |
| N Nachbarschaftshilfe schwach | Budget voll | Budget halbiert |
| M Mobilfunk großflächig | Berlin-Kurve mit Aggregaten | ohne Aggregat-Nachschub |
| A Wasserausfall | 5 % ab 24 h, 15 % ab 48 h | 50 % ab 24 h, 80 % ab 48 h |
| S Winter-Kopplungen (Struktur) | aus | an (beste Schätzung, Hauptauswertung) |
| ~~F Feuerwehr knapp~~ | – | nach der Vorprüfung gestrichen (12 von 12 Intervallen in ±δ_v) |

Das ergibt 3 × 2⁶ = **192 Zellen**. Der Gesamt-Compound einer Gruppe ist
IC = (alle an − R0) − Σ (Einzeleffekt − R0), mit K = 1 und S = an. Die Haupthypothese vergleicht
Δ = IC_G1 − IC_Mitte mit der Mindestrelevanz δ.

**2.4 Algorithmen.**
- Verhalten: diskretes Hazardmodell (cloglog) mit Random Intercept, multinomiale Logits für Ziel
  und Reaktion ([odd.md](odd.md), 4.2).
- Bedienung: Zufallsreihenfolge an den Services, Vorrang in den Pools (RD1 vor RD2, Älteste zuerst)
  ([odd.md](odd.md), 3.1).
- Auswertung: gepaarte Differenzen über Seeds, Perzentil-Bootstrap über ganze Läufe (10.000
  Ziehungen, fester Seed 20261220; ist das Bootstrap-Intervall mehr als 10 % schmaler als das
  Normal-Intervall aus dem MCSE, gilt das Normal-Intervall), MCSE; Entscheidung gegen δ nach der Regel der
  Präregistrierung; Holm für sekundäre Familien; Varianzzerlegung über die Faktoren.

**2.5 Komponenten.**
- **2.5.1 Agenten:** Personen, gebündelt in Haushalten ([odd.md](odd.md), 2.1 und 2.2).
- **2.5.2 Umwelt:** Zeit (1 h, 72 Schritte), 100-m-Zellen, Masten, Services, Kliniken, Heime,
  Pools ([odd.md](odd.md), 2.1 und 6).
- **2.5.3 Interaktion:** über das Mehrschichtennetz und über gemeinsame Ressourcen
  ([odd.md](odd.md), 4.6).

## 3 Daten

**3.1 Datenquellen.**

| Quelle | Wofür | Zugang |
|---|---|---|
| Zensus 2022, 100-m-Gitter | Randverteilungen der Bevölkerung | öffentlich |
| Mikrozensus Campus-File 2010 (FDZ) | Seed der Bevölkerungssynthese (IPU) | Lizenz; **nicht im Repository** |
| Pflegestatistik 2025 (Destatis 22421-b02) | `pflegebedarf` nach Alter, Geschlecht, Wohnform | öffentlich |
| EMF-Datenbank der BNetzA | Masten, nur als Zählung je 1-km-Zelle | Punktliste intern, nicht veröffentlicht |
| OpenStreetMap, `kritis.json` | Orte von Kliniken, Heimen, Services | öffentlich (ODbL) |
| Berichte über reale Ausfälle (Berlin 2025/2026, Münsterland 2005, Spanien 2025, Texas 2021 u. a.) | Szenario-Werte, Kalibrier- und Validierungsmuster | Quellen in `szenario.json` und `validierung/muster.json` |
| Simulierte Befragung (`01_survey_simulieren.py`) | alle Verhaltensparameter | erzeugt, keine echten Personen |

**3.2 Vorverarbeitung.** Bevölkerungssynthese mit IPU auf 1.254 Zellen, 20 Replikate
(`bevoelkerung/03_ipu_synthese.py`); Merkmale v2 bedingt nach der IPU (`06_merkmale_v2.py`);
Netz je Replikat (`netzwerk.py`). Schätzung der Verhaltensmodelle in `02_auswertung.py`.

**3.3 Eingangsparameter.** Alle Werte stehen in `daten/szenario.json` und `abm.STANDARD_SZENARIO`.
Das Register [annahmen_register_v2.md](annahmen_register_v2.md) listet 48 Annahmen von Version 2
mit Standardwert, Spanne, Typ und Quelle. Es wird aus der Szenariodatei erzeugt.

**3.4 Annahmen.** Die wichtigsten Annahmen mit großer Unsicherheit sind die Raten von
Nachbarschaftshilfe (0,3 je Tag) und Nachsehen (0,5 je Tag), die Isolation (0,25), die Stärke der
Winter-Kopplungen, die Zahl der RTW und der Anteil mit vollem Tank. Ein Knockout ohne Hilfe zeigt,
wie viel an ihnen hängt (Bericht 10.4). Grenzen: [odd.md](odd.md) Teil 2 und Präregistrierung
Teil 1, Abschnitt 10.

## 4 Experimente

**4.1 Initialisierung.** Kein Einschwingen nötig: Der Ausfall beginnt in Stunde 0 mit allen zu
Hause, voller Ausstattung und vollen Lagern ([odd.md](odd.md), 5). Die Startwerte sind Teil des
Szenarios, nicht ein Gleichgewicht, auf das man warten müsste.

**4.2 Laufdauer.** 72 Stunden (Schritte), festgelegt durch die Fragestellung. Berlin 2026 dauerte
rund 104 h; Ketten, die erst nach 48 h greifen, sind dadurch eher unterschätzt.

**4.3 Schätzverfahren.**
- **Replikationen:** Design A 30 gepaarte Läufe je Zelle (Seeds 0–29). Die Zahl folgt einer
  vorab festgelegten Regel: 2,50 · σ_Δ / √n ≤ δ/2, mit σ_Δ verblindet aus der Vorprüfung
  (Y1 1,35 Pp, Y2 1,26 h). Bei n = 30 ist die Regel erfüllt (Y1 0,62 ≤ 1,0; Y2 0,57 ≤ 2,3).
- **Modul B:** 30 gepaarte Läufe je Zelle (Seeds 8000–8029), 183 Zellen. Regel
  2,24 · σ / √n ≤ δ_B/2 mit σ aus dem Pilot (Seeds 9100–9129, 60 Läufe; ausgegeben wurden nur
  Grundniveau und Streuung, nicht der Effekt); bei n = 30 erfüllt (0,16 ≤ 1,43).
  δ_B = 2,85 h nach der Regel max(2 h; 10 % des Grundniveaus). Primär 97,5-%-Intervall, sekundär
  Holm in Intervallen (die Folge bricht beim ersten „unklar“ ab); Wege-Zerlegung nach Shapley.
- **Gemeinsame Zufallszahlen:** alle Zellen mit denselben Seeds; Lauf *s* nutzt Replikat
  *s* mod 20 + 1 der Bevölkerung. Die Unsicherheit der Synthese ist so Teil der Streuung.
- **Getrennte Seed-Bereiche:** Vorprüfung 9000–9029 (im Hauptlauf nicht wiederverwendet),
  Design A 0–29, Modul B ab 8000, Design S und C ab 20000.
- **Intervalle:** Primär 98,75 % (Bonferroni: α = 0,025 für Design A, geteilt auf zwei Maße),
  sekundär nach Holm; Entscheidung „bestätigt“, „widerlegt“ (Intervall ganz in ±δ) oder „unklar“.
- **Mindestrelevanz:** δ_Y1 = 2,0 Pp, δ_Y2 = 4,61 h (Regel max(2; 10 % des Grundniveaus von G1)).
- **Platzhalter-Test:** 20 Pseudogruppen in G1-Größe aus G1 ∪ Mitte je Lauf, um zu zeigen, wie
  groß Δ allein durch Zufall und Gruppengröße wird.
- **Verblindung:** Die Rohläufe wurden nach dem Lauf komprimiert, gehasht und erst nach
  Registrierung von Teil 2 geöffnet (Abweichung 13 der Präregistrierung).

## 5 Umsetzung

**5.1 Software.** Python 3.10.17 (`.python-version`) mit numpy 2.2.6, pandas 2.3.3, scipy 1.15.3,
statsmodels 0.15.0, semopy 2.3.11, matplotlib 3.10.9; alle Versionen in `requirements-lock.txt`.
Kein Simulationspaket: Das Modell ist eigener, vektorisierter numpy-Code (`abm.py`).

**5.2 Zufallszahlen.** `numpy.random.default_rng` (PCG64) mit einem Seed je Lauf. Jeder Baustein
von Version 2 hat einen eigenen Strom; ein ausgeschalteter Baustein zieht keine Zahlen
([odd.md](odd.md), 4.9).

**5.3 Ausführung.** Rechenplan `abm.plan_rechnen`: ein dauerhafter Prozess-Pool (8 Prozesse), je Lauf
kommen nur Kennzahlen und Gruppenzeilen zurück. Ergebnis-Cache unter `ergebnisse/cache/` mit einem
SHA-256 über Quelltext, Parameter, Szenario, Seed und Agentendatei. Ein Lauf mit 56.060 Agenten und
V2-Basis dauert auf einem Kern rund 3,7 s, mit 8 Prozessen effektiv 0,9 s. Der Hauptlauf von
Design A lief am 20.12.2026 von 02:17 bis 08:50 Uhr. Er wurde einmal abgebrochen (Ende der
Sitzung) und aus dem Zwischenspeicher fortgesetzt; kein Lauf wurde doppelt gezählt. Der
Hauptlauf von Modul B (5.490 Läufe) endete am 20.12.2026 um 10:45 Uhr; laut Protokoll dauerte
er 2.651 s (rund 44 min).

**5.4 Rechner.** Apple M1 Max, 10 Kerne, 64 GB Arbeitsspeicher, macOS 14. Der Hauptprozess braucht
mit 20 Replikaten und Netz bis zu 3 GB.

## 6 Zugang zum Code

**6.1 Freigabe.** Code, Szenariodatei, Präregistrierung, Auswertungsskripte und Kennzahlen liegen im
Git-Repository des Projekts (Tag `v1.0` für Version 1; Tag `v2.0-rc` für den Stand der
Präregistrierung Teil 2). Die SHA-256-Werte von `abm.py`, `szenario.json`, Haupt- und
Auswertungsskript sowie der versiegelten Rohläufe stehen in
`validierung/praeregistrierung_v2_teil2.md` (Design A) und
`validierung/praeregistrierung_v2_teil2b.md` (Modul B; `abm.py` hat dort einen anderen Hash, weil
die Schalter für Modul B dazukamen). **Nicht freigegeben** sind die Agentendateien (Lizenz
des Campus-Files) und die Punktliste der Mobilfunkstandorte (Lizenz CC BY-ND). Wer das Campus-File
beim FDZ bezieht, kann die Bevölkerung mit `bevoelkerung/` neu bauen. Ohne Campus-File läuft alles
mit einem Ersatz-Seed. Die Hauptergebnisse gelten aber nur mit dem Campus-File; der Ersatz prüft
nur die Logik. Der Code ist öffentlich: https://github.com/mlh-audio/dlr-bewerbung.

---

## Quelle

DOI über Crossref geprüft am 20.12.2026.

- Monks, T., Currie, C. S. M., Onggo, B. S., Robinson, S., Kunc, M. & Taylor, S. J. E. (2019).
  Strengthening the reporting of empirical simulation studies: Introducing the STRESS guidelines.
  *Journal of Simulation, 13*(1), 55–67. https://doi.org/10.1080/17477778.2018.1442155
- Morris, T. P., White, I. R. & Crowther, M. J. (2019). Using simulation studies to evaluate
  statistical methods. *Statistics in Medicine, 38*(11), 2074–2102. https://doi.org/10.1002/sim.8086
  (Vorlage ADEMP der Präregistrierung)
