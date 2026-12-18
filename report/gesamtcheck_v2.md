# Gesamtcheck vor Version 2: vollständig, reproduzierbar, repräsentativ?

Stand: 17.12.2026, ca. 23:30 Uhr. Nur gelesen und in einem eigenen Ordner gerechnet (`/private/tmp/claude-501/s/921468210746/scratchpad/r3/repro.py`), nichts im Projekt geändert. Grundlage: die fünf Dateien des V2-Pakets, `ergebnisse/AENDERUNGEN_C.md` bis Nachtrag 11, `alles_ausfuehren.sh`, `requirements.txt`, `.gitignore`, `LICENSE*`, `bevoelkerung/`, `validierung/` (Stand 22:33, finaler Lauf läuft noch), README. Frühere Prüfungen: `statistik_pruefung.md`, `gegencheck_nachtrag10.md`, `odd_check.md`.

„repr“ habe ich als **reproduzierbar** und **repräsentativ** gelesen.

## Kurzantwort

**Inhaltlich ja, sonst noch nicht.** Mit dem V2-Paket ist die Kette aus der Stellenanzeige inhaltlich vollständig: Survey und Spiel, Statistik, synthetische Bevölkerung, ABM mit Netz und Heterogenität, Gesundheit als KRITIS, Compound, Validierung und Sensitivität. Für eine Demo mit simulierten Daten fehlt dann methodisch kaum noch etwas Wesentliches.

**Was nach V2 fehlt, ist kaum Modellinhalt, sondern Verpackung und Nachweis:**
1. Das Projekt ist **kein Git-Repository**. Es gibt keine Versionierung, keine Commits und keinen Stand, auf den sich ein Ergebnis beziehen lässt.
2. Ein Fremder kann die berichteten Zahlen **nicht mit einem Befehl** nachrechnen. Bevölkerung und Validierung stehen nicht im Gesamtlauf. Ohne sie rechnet das Modell still auf dem alten Gitter.
3. ODD+D und TRACE sind geplant, aber noch nicht geschrieben.

**Repräsentativ ist das Projekt nicht und kann es nicht sein**, weil die Befragungsdaten simuliert sind. Das ist in Ordnung, solange es als Grenze dasteht. Die Bevölkerung ist für Sankt Augustin gut gemacht, hat aber zwei bekannte Schwächen: den Seed von 2010 und die Einstellungen, die per Hot-Deck aus simulierten Befragten kommen.

**Gesamturteil:** Nach V2 und den drei Punkten oben (ca. 1 Tag) ist das Projekt aus meiner Sicht **abgabereif**. Ohne die drei Punkte hat ein Ingenieur leichtes Spiel mit der Frage „Kann ich das nachrechnen?“.

---

## 1 Priorisierte Liste

Bewertung: **Gewicht** = wie stark ein Gutachter danach fragt; **Aufwand** grob in Stunden.

| Rang | Punkt | Status heute | Im V2-Paket? | Gewicht | Aufwand |
|---|---|---|---|---|---|
| 1 | **Git-Repository anlegen**, erster Commit, Tag `v1.0` vor dem Umbau, `v2.0` danach; in Ergebnissen und Report den Commit-Stand nennen | fehlt (`fatal: not a git repository`), nur `.gitignore` vorbereitet und `_archiv/` als Ersatz | nein (nur erwähnt) | sehr hoch | 0,5 h |
| 2 | **Ein Befehl für alles:** Bevölkerung (`bevoelkerung/01–04` + `pruefen.py`) und Validierung (`validierung/alle_validierung.sh`) in `alles_ausfuehren.sh` oder ein Hauptskript, mit Erkennung, ob Campus-File da ist | fehlen im Gesamtlauf; ohne Replikate fällt `abm.py` auf das Gitter zurück, nur mit Warnung | nein | sehr hoch | 1–2 h |
| 3 | **Lauf-Protokoll** je Ergebnis: Commit, Python- und Paketversionen, Seeds, **Bevölkerungsquelle (Campus/Ersatz/Gitter)**, Datum, Laufzeit; z. B. `ergebnisse/lauf_manifest.json` | fehlt; aus einer CSV ist nicht erkennbar, mit welcher Bevölkerung sie gerechnet wurde | nein | hoch | 1 h |
| 4 | **ODD+D und TRACE** schreiben (siehe `odd_check.md`) | fehlt | ja, geplant (Forschungsstand D1, Statistik Top 5) | hoch | 5–8 h |
| 5 | **Vollständige Umgebung festhalten:** `requirements.txt` pinnt 10 direkte Pakete, die Umgebung hat 57; dazu Python-Version-Datei, Lockfile (`pip freeze > requirements-lock.txt`), R-Pakete für `messmodell_cfa.R` (renv oder Versionsangabe) | teilweise | nein | mittel–hoch | 0,5 h |
| 6 | **README auf aktuellen Stand:** Laufzeiten stehen noch als Platzhalter `LAUFZEIT_VOLL`/`LAUFZEIT_SCHNELL`; Bevölkerung, Ersatz-Weg und Validierung fehlen im Abschnitt „Starten“; Report 5.2/5.4 beschreibt noch S1–S8 (siehe `odd_check.md`) | veraltet | teilweise (E-Aufgaben) | hoch | 2 h |
| 7 | **Archivierte Fassung mit DOI** (Zenodo über GitHub-Release oder OSF), dazu der Hash der Präregistrierung öffentlich zeitgestempelt | fehlt; Entscheidung laut APA-Leitfaden 10.3 offen | ja (Forschungsstand D1b) | mittel–hoch | 1 h |
| 8 | **Gesundheit (G1–G3) und Feuerwehr geteilt (G4)** | fehlt | ja (`kritis_karte_compound.md`) | hoch für Realismus | 1–1,5 Tage |
| 9 | **Winter-Kopplungen** (Kälte → Akkus/Mast-USV, Einsätze, Pflegebedürftige); Compound-Befund sonst nur „unter den modellierten Kopplungen“ | fehlt | ja | mittel–hoch | mit 8 |
| 10 | **Recovery als Simulationsstudie** (S9), Szenariodifferenzen mit gepaartem Intervall | offen | ja (Statistik Top 5) | hoch | 2–4 h |
| 11 | **Messmodell** ordinal im Gesamtlauf, Plausible Values (S7, S8, S18) | offen | ja | mittel | 3–5 h |
| 12 | **Epistemische Unsicherheit** in die Kernzahlen (History Matching oder ABC) | offen | ja (Statistik Top 5, Kür) | mittel | 1 Tag |
| 13 | **Fachliche Plausibilisierung durch Praktiker** (Feuerwehr/Stadt Sankt Augustin, 1 Gespräch, Ergebnis als Augenschein-Validierung im TRACE) | fehlt | nur am Rand | mittel | extern |
| 14 | **Tagesbevölkerung**: Agenten sind Einwohner und um 6 Uhr zu Hause; Pendler und Kinder in Kita/Schule fehlen. Bei Start 6 Uhr vertretbar, bei anderem Startzeitpunkt nicht | fehlt | nur erwähnt | gering–mittel | Grenze nennen |
| 15 | **Spiel**: Debriefing, Einwilligung Art. 9 DSGVO | offen | ja (Forschungsstand G1–G3) | mittel (Ethik) | 2–4 h |

Punkte 1–3, 5 und 6 stehen **in keinem der fünf V2-Dokumente** als Aufgabe. Sie sind klein, aber für „Kann ich das nachrechnen?“ entscheidend.

---

## 2 Reproduzierbarkeit

### Was schon gut ist

- **Seeds:** Alle Zufallsquellen haben feste Seeds (01: acht getrennte Generatoren; 03, 05, 07, 09: feste Startseeds für `monte_carlo`, gemeinsame Zufallszahlen über Szenarien). Prüflauf: Zwei Läufe mit gleichem Seed sind **bitgleich** (`DataFrame.equals` = True, R0 auf dem Gitter).
- **Gepinnte Hauptpakete** in `requirements.txt` mit Python 3.10.17 als Kommentar.
- **Präregistrierung** der Validierung mit SHA-256-Prüfsumme.
- **Lizenzen:** MIT für Code, `LICENSE-INHALTE.md` für Texte, Daten, OSM (ODbL), Zensus (dl-de/by-2-0, „zu prüfen“). Mikrodaten aus dem Campus-File und echte Survey- und Spiel-Daten sind korrekt per `.gitignore` ausgeschlossen.
- **Web-Demo** als zweite, unabhängige Implementierung mit Vergleich gegen Python.

### Kann ein Fremder ohne Campus-File einen Ersatzlauf rechnen?

**Ja, aber nur mit Wissen, das nicht im README steht**, und mit leicht anderen Zahlen.

- `bevoelkerung/agenten/` ist komplett gitignored, also auch die **Ersatz**-Replikate, und `daten/seed_*.csv` schließt auch `seed_ersatz_*.csv` aus. Ein frischer Klon hat also gar keine Bevölkerung.
- Der Weg wäre: `bevoelkerung/01_zensus_holen.py` (Internet, Zensus-Download), `02_seed_campusfile.py --ersatz`, `03_ipu_synthese.py --seed ersatz` (20 Replikate × ca. 115 s ≈ 40 min). Das steht in `bevoelkerung/README.md`, aber nicht im Haupt-README und nicht im Gesamtlauf.
- Ohne diese Schritte rechnet `abm.py` mit **Warnung auf dem 50×50-Gitter** mit 2.500 Agenten. Die Kernzahlen aus Nachtrag 11 (56.060 Agenten) kommen dann nicht heraus.
- **Wie groß ist der Unterschied Campus vs. Ersatz?** Eigener Prüflauf, R0, je 4 Replikate, gleiche Seeds:

| Bevölkerung | ≥ 12 h ohne Essen/Wasser | Versorgungsgrad (Mittel) | abgereist |
|---|---|---|---|
| Campus-File | 0,263 (SD 0,003) | 0,769 | 0,215 |
| Ersatz-Seed | 0,254 (SD 0,003) | 0,779 | 0,210 |

  Der Unterschied ist klein (ca. 1 Prozentpunkt), aber systematisch, etwa das Dreifache der Streuung zwischen Läufen. Die **Aussagen** bleiben gleich, die **Zahlen** nicht. Das muss im README stehen: „Ohne Campus-File: Ersatz-Bevölkerung, Ergebnisse weichen um etwa 1 Prozentpunkt ab.“

- **Empfehlung:** Die 20 Ersatz-Replikate sind eigene Annahmen ohne Mikrodaten. Sie dürften veröffentlicht werden. Das sollte Marvin entscheiden, und vorher sollte die Zensus-Lizenz geklärt sein. Dann reicht ein Klon für den Ersatzlauf. Alternativ: Gesamtlauf erzeugt sie automatisch, wenn sie fehlen.

### Weitere Lücken

- **Keine Versionierung** (Punkt 1). `_archiv/vor_nachtrag10/` ersetzt das nicht: Man kann nicht sagen, welcher Code welche CSV erzeugt hat. Die Zeitstempel in `ergebnisse/` zeigen, dass Dateien aus verschiedenen Ständen nebeneinander liegen (z. B. `*_rauchtest`-Dateien von 17:21 bis 20:51).
- **Umgebung:** 47 indirekte Pakete sind nicht gepinnt (z. B. scikit-learn 1.7.2, networkx 3.4.2, die V2 für LPA bzw. Netz direkt nutzen will). `pip freeze` ins Repo legen.
- **Parallelität:** `ABM_PROZESSE` = 8 und Seeds je Lauf. Ergebnisse sollten nicht von der Kernzahl abhängen; einmal mit 1 und 8 Prozessen vergleichen und das im TRACE notieren (nicht geprüft).
- **Internet:** Karte und Bevölkerung holen beim ersten Mal Daten. `st_augustin/daten/` liegt bei, die Zensus-Rohdaten für die Bevölkerung nicht. Wenn Destatis die Download-URL ändert, bricht der Weg. Die aufbereiteten Zensus-Ränder (klein, offene Lizenz) beilegen.
- **Laufzeit und Hardware** fehlen im README (Platzhalter).

---

## 3 Repräsentativität

### Bevölkerung (Campus-File 2010 vs. Zensus 2022)

- **Gut:** IPU auf Zensus-2022-Rändern für Sankt Augustin, 20 Replikate, Validierung mit zurückgehaltenen Tabellen (Familienstand SRMSE 0,09 Campus vs. 0,24 Ersatz). Die Randverteilungen (Alter, Haushaltsgröße, Heizung usw.) sind damit für 2022 repräsentativ.
- **Schwäche 1, Seed 2010:** Strukturen **innerhalb** der Haushalte (wer mit wem lebt, Altersabstände, Paarkonstellationen) stammen von 2010. Das README nennt es selbst (zu wenige Paare 4,6 % statt 6,1 %). Für ein 72-h-Szenario ist das eine kleine Verzerrung. Als Grenze nennen; ein neueres Campus-File gibt es laut README nicht (prüfen).
- **Schwäche 2, Einstellungen per Hot-Deck:** PMT-Werte, Vertrauen, Warnkanäle, Vorrat usw. kommen von einem **simulierten** Befragten gleicher Altersklasse, gleichen Kinder- und Autostatus. Kinder übernehmen die Einstellungen der Haushaltsvertretung. Repräsentativ für Sankt Augustin ist also nur die Demografie, nicht das Verhalten. Mit echten Daten bräuchte das Hot-Deck mehr Schlüssel (z. B. Bildung, Wohnform) oder ein Modell statt Spendern.
- **Schwäche 3, Wohnbevölkerung statt Tagesbevölkerung:** Pendler, Studierende der Hochschule Bonn-Rhein-Sieg, Kita und Schule fehlen. Beim Start um 6 Uhr ist das vertretbar.

### Fragebogen

- **Daten simuliert:** Jede Aussage über Verhalten ist eine Aussage über die Annahmen in `01_survey_simulieren.py`. Das steht überall richtig.
- **Stichprobenplan:** Online-Befragung über SoSci, ohne Zufallsstichprobe. `methodik_grundlagen.md` Abschnitt 14 beschreibt das Problem richtig (Panels, Gewichtung, GESIS-Panel als Alternative), und `fragebogen.md` nennt Quoten für Ältere und Pflegehaushalte. Es fehlt eine **Festlegung**: Welche Stichprobe ist geplant? Gibt es Quoten? Wird an den Mikrozensus gewichtet? Für Regressionskoeffizienten und Vignetteneffekte ist das weniger kritisch als für Anteile, aber die ABM-Eingänge (Vorrat, Kanäle) **sind** Anteile.
- **Items** sind eigene Formulierungen, nicht validiert (`forschungsstand_abgleich.md`, F1–F3). Das ist im Feld üblich, muss aber im Codebook je Item stehen.
- **Power** für N ≈ 1.000 bei 3 Vignetten ist gerechnet. Die Spielquote ist offen (S16).

### Übertragbarkeit der Szenarien auf Sankt Augustin

- **Gut:** Szenario-Leiter mit Begründung je Szenario; Kalibrierung an einer beobachteten Nutzung (Berlin 2025); Muster aus Köpenick, Texas, Spanien, Warntag und Münsterland als Out-of-sample-Prüfung.
- **Grenzen:**
  - Die Kalibrierung stammt aus **Berlin**, einer Großstadt mit dichtem ÖPNV, im **September**. Sankt Augustin ist eine Mittelstadt mit hohem Autoanteil, und das Szenario spielt im **Januar**. `anlaufstelle_verschiebung = −6` wird unverändert übertragen.
  - Die Validierung ist noch nicht final, aber im Stand von 22:33 ist schon das **Kalibriermuster M1 nur gelb** (3,2 % Nutzer statt 0,5–3 %). M9 und M10 sind ebenfalls gelb (M10: 80 % nach 5 h informiert statt 30–70 %). Nach dem Endlauf prüfen. Wenn es so bleibt, ist es ein ehrlicher Befund: Das Modell informiert schneller als Münsterland 2005, was zu Cell Broadcast passt.
  - **Gesundheit endet an der Stadtgrenze:** Erwachsene müssen nach Siegburg oder Bonn (`kritis_karte_compound.md` G1). Das ist in V2 geplant.
  - Notstrom-Anteile, Diesel und Mastpuffer sind übertragene Annahmen ohne lokale Daten. Mit einer Anfrage bei Stadt und Netzbetreiber wäre das zu klären; bis dahin bleiben sie Spannen in der Sensitivität (Morris/Sobol decken das ab).

---

## 4 Was bewusst offen bleibt und als Grenze berichtet wird

Diese Punkte sind keine Mängel, wenn sie im Report unter „Grenzen“ stehen. Ein Teil steht schon dort, der Rest muss nach V2 ergänzt werden.

1. Alle Verhaltensdaten sind simuliert; Kalibrierung an einem Aggregatmuster, Validierung nur an Aggregatmustern fremder Ereignisse.
2. Absicht und Verhalten: Survey und Spiel sind hypothetisch; der Spiel-Effekt ist ein Format-Effekt (S5).
3. Items nicht validiert; Messinvarianz nur im R-Skript getestet (S7).
4. Bevölkerung: Seed 2010, Einstellungen per Hot-Deck, Wohn- statt Tagesbevölkerung.
5. Netz in V2: Struktur und Hilfe-Parameter gesetzt, bis echte Ego-Netz-Daten vorliegen.
6. PMT-Profile (LPA) nur als Methodentest mit Nulltest, solange keine echten Daten da sind.
7. Compound-Befund (leicht sub-additiv) gilt unter den modellierten Kopplungen.
8. Kein Kipppunkt am Leuchtturm, sondern eine Überlastschwelle ohne Hysterese.
9. Keine Wiederversorgung nach 72 h, kein gestufter Netzwiederaufbau (V3).
10. Notstrom, Diesel, Mastpuffer: übertragene Annahmen, lokal ungeprüft.
11. Gesundheit außerhalb der Stadt nur als Randknoten (nach V2).
12. Dialyse, Abwasser, echte Maststandorte nur bei Zeit (V2 optional).

---

## 5 Zusammenfassung für den Koordinator

- **Vollständig nach V2?** Inhaltlich ja, für eine Demo mit simulierten Daten. Es fehlt vor allem Infrastruktur, die in keinem V2-Dokument steht: **Git mit Tags, ein Befehl für alles inklusive Bevölkerung und Validierung, Lauf-Protokoll, Lockfile, aktuelles README.** Das ist zusammen etwa ein halber Tag, dazu ODD+D/TRACE (geplant, 5–8 h).
- **Reproduzierbar?** Seeds und Determinismus: ja, geprüft. Für Fremde: noch nein. Ohne Campus-File gibt es auf einem frischen Klon gar keine Bevölkerung, und das Modell fällt still auf das Gitter zurück. Mit Ersatz-Bevölkerung weichen die Kernzahlen um etwa 1 Prozentpunkt ab, die Aussagen bleiben gleich (eigener Lauf).
- **Repräsentativ?** Demografie von Sankt Augustin: ja (IPU 2022, validiert). Verhalten: nein, simuliert und per Hot-Deck übertragen. Stichprobenplan für echte Erhebung: beschrieben, aber nicht festgelegt. Szenarien: aus Berlin kalibriert, auf eine Mittelstadt im Winter übertragen; das ist als Grenze zu nennen.
- **Empfohlene Reihenfolge:** Rang 1–3 und 5–6 sofort (vor dem V2-Umbau, damit V1 als Tag gesichert ist und die bitgenaue Rückwärtskompatibilität prüfbar wird), dann V2-Paket, dann ODD+D/TRACE auf dem V2-Stand, zuletzt DOI.
