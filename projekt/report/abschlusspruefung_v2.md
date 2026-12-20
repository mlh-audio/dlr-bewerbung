# Abschlussprüfung Version 2 vor Präregistrierung und Design A

Stand: 20.12.2026, Branch `v2`, Commit 9c40d58 (Diesel-Nachschub über BOS, Heimbewohner nach Plätzen). Geprüft: `abm.py`, `daten/szenario.json` (`v2_basis`, `faktoren_v2`, `kraefte_v2`, `netz_v2`), `bevoelkerung/` (README, `daten/validierung_pflege.csv`, `gruppen_groessen.csv`, `netz_kennzahlen_gruppen.csv`, `validierung_tabelle.csv`), `report/feuerwehr_pflege_modellierung.md`, `report/szenario_design_v2.md`, `validierung/`. Gerechnet: Pilot mit 22 Zellen × 8 Seeds (176 Läufe, gepaart über Seeds, volle Bevölkerung 56.060), Skript `/private/tmp/claude-501/s/921468210746/scratchpad/r5/pilot.py`, Ergebnisse `pilot_kz.csv` und `pilot_gr.csv` dort. Im Projekt habe ich nur diese Datei geschrieben.

Alle Zahlen sind simuliert. Der Pilot hat 8 Seeds. Die Differenzen sind gepaart, ± ist der Standardfehler der Differenz.

## Empfehlung

**Präregistrierung und Design A: noch nicht freigeben. Freigabe ja, sobald die drei roten Punkte erledigt sind.** Alle drei sind Bau- oder Schreibarbeit von wenigen Stunden, keine neue Modellierung:

1. **Code einchecken (🔴).** Die Bevölkerung, mit der Design A rechnet, entsteht aus Dateien, die nicht in Git sind: `bevoelkerung/06_merkmale_v2.py`, `netzwerk.py`, `masten.py` und `pflegestatistik.py` sind unversioniert, `bevoelkerung.py` ist geändert und nicht committet (insgesamt 26 geänderte und 37 neue Dateien). Eine Präregistrierung muss einen Commit nennen, aus dem jedes Ergebnis wieder entsteht. Heute geht das nicht.
2. **Faktor S ist bei K = 0 nicht wirkungslos (🔴 für den Plan).** S allein (ohne Kältewelle) ändert die Ergebnisse messbar: Y1 +0,10 ± 0,03 pp, Y2 +0,16 ± 0,02 h, G2 Y1 +0,41 pp. Die Abkürzung P5 aus `paket_v2.md` („Zellen mit K = 0 sind bei S an/aus bitgleich, nicht rechnen“) ist damit falsch. Design A muss alle 384 Zellen rechnen, und S muss als echter Faktor in die Auswertung. Ursache: Nächte um 0 °C kühlen die Wohnungen auch ohne Kältewelle aus, sodass die Kopplungen greifen.
3. **„Design B“ heißt zweimal etwas anderes (🔴 für den Präreg-Text).** In `szenario_design_v2.md` ist Design B die Storyline-Darstellung, in `szenario.json` und `AENDERUNGEN_C.md` steht „Design B“ für die Sensitivitätsanalyse mit Spannen (im Designpapier Design C). Dazu kommt: Die Sensitivitäts-Infrastruktur (`validierung/faktoren.py`, Morris, Sobol) kennt nur 20 Parameter aus V1 und nur V1-Maße. Keiner der neuen V2-Parameter (Hilfe, Netz-Raten, Tank, Frost, Kräfte, Pflege, Diesel) und keines der Maße Y1–Y5c ist dort drin. Die Präregistrierung muss also eindeutig benennen, welches Design was ist, und darf die V2-Sensitivität nur als Plan beschreiben, nicht als vorhanden.

Dazu gehören sechs gelbe Punkte als Text in die Präregistrierung (Abschnitt 5). Sie ändern kein Ergebnis, aber ohne sie findet ein kritischer Leser sie selbst.

---

## 1 Rettungsdienst, Feuerwehr, Pflege

### Ketten (Pilot, Stadt, Differenz zu R0)

| Kette | Befund | Ampel |
|---|---|---|
| Notfall → Notruf übers Netz → RTW-Pool → Klinik | Notfallmenge stimmt mit der Grundrate (R0: 104 Einsätze, davon 41 Geräte). Der RTW-Pool ist in **keiner** Zelle von Design A knapp: Wartezeit 0,05–0,13 h, höchstens 3–4 wartende Notrufe | 🟢 Logik |
| Kein Netz → kein Notruf → schwerer Fall bleibt offen | M1 (ohne Aggregat-Nachschub): Y5c +13,7 ± 1,7 je 1.000, G1 +13, G2 +20. K2+S mit M1: +18,5. Das ist der stärkste Gesundheitseffekt im ganzen Plan | 🟢 |
| Feuerwehr-Pool → Leuchtturm, Heime, Wärmestube | F1: Leuchtturm-Faktor 0,18 statt 0,47, Kritikalität 0,97 statt 0,63. Auf alle Maße 0 (Y2 −0,02 ± 0,02) | 🟢 Logik, erwarteter Nullbefund |
| Heim-Aggregate mit Diesel über BOS | 177 von 240 Heim-Stunden in R0. Ohne Diesel-Nachschub in K2+S 83 statt 184, Wirkung auf G2 fast 0 (Y2 +0,07) | 🟢 |
| Pflegedienst v3 | 242 Klienten verspätet in R0, 274 in M1, 290 in K2+S mit M1; die Kette reagiert auf Netz und Kälte | 🟢 |
| Dialyse | 7,9 verpasst in jeder Zelle, kein Faktor ändert das | 🟡 nur Ausgabe, keine Kopplung |

### Größenordnungen gegen Empirie

| Größe | Modell (R0, 72 h) | Berlin 2026, auf Sankt Augustin und 72 h umgerechnet | Ampel |
|---|---|---|---|
| Alle Einsätze (RD + Feuerwehr) | ≈ 142 (104 RD + 38 Brand/CO) | 416 / 104 h / 100.000 Ew. → ≈ 161 (Sekundärquelle, laut `feuerwehr_pflege_modellierung.md` zu prüfen) | 🟢 |
| Geräte-Notfälle | 41 (29 % aller Einsätze) | 40 O₂-Einsätze → ≈ 15 (10 % aller Einsätze) | 🟡 2,6-fach zu hoch |
| Notruf über Mobilfunk | in R0 ist am Tiefpunkt 21 % der Bevölkerung im Netz und kann zu Hause 112 wählen | Berlin 2026: Mobilfunk nach rund 30 min weg, Notrufe erst nach etwa 48 h über mobile Masten | 🟡 R0 ist eher optimistisch; **M1 liegt näher an Berlin 2026** |
| RTW-Engpass | nie (Wartezeit < 0,2 h) | Berlin: Transportkapazität fehlte, 136 Transporte bis Tag 4 | 🟡 Verlegungen und Krankentransporte (Heime, Intensiv-WG) fehlen als Last; darum wird der RTW nie knapp |
| Normale RD-Last | 88,3 / 1.000 / Jahr → ≈ 41 in 72 h; Modell ×2 plus Geräte ≈ 2,5-fach | Berlin: etwa 4-fach | 🟢 |

**Folge für die Präregistrierung:** Die Kapazität des Rettungsdienstes ist in Design A kein Faktor, und im Plan wird sie nie knapp. Aussagen über RTW-Engpässe gehören in die Sensitivität (RTW 2–6, Transporte), nicht in Design A. Der Gesundheitseffekt in Design A läuft fast nur über den Notruf ohne Netz (M).

---

## 2 Bevölkerung

| Prüfung | Befund | Ampel |
|---|---|---|
| Pflegequoten je Alter und Geschlecht gegen Pflegestatistik | Campus-Seed: alle 5-Jahres-Gruppen innerhalb der Toleranz (Abweichung meist < 0,5 pp, größte −2,4 pp bei Frauen 95+) | 🟢 |
| Heimbewohner | GU-Personen ab 65 im Campus-Seed ≈ 600, davon 95 % mit Pflegebedarf ≈ 570; Plätze in `kritis.json` 583 (167/106/261/49) | 🟢 passt |
| Anteil Pflegebedürftige | G2 = 4.470 ± 60 = 8,0 % der Bevölkerung; davon in Heimen ≈ 13 % | 🟢 plausibel (altersspezifisch validiert) |
| Gruppengrößen | G1 allein ab 75 im Privathaushalt 5,0 %, G3 ohne Auto 17 %, G4 Haushalt mit Kind < 6 15,3 %; Spanne über 20 Replikate schmal | 🟢 |
| Alter gegen Zensus | gefittet auf 10er-Gruppen (SRMSE Stadt 0,021), zurückgehaltene 5er-Gruppen 0,021 | 🟢 |
| Netz | N ≈ 7 Kontakte, F ≈ 1, isoliert 7,8 % (G1 16 %, als Annahme gesetzt und dokumentiert) | 🟢 Logik, Annahme |
| **Ersatz-Seed** (ohne Campus-File) | 95+: 1.268 statt 142 Personen, 80–89 zu wenige, G2 5.400 statt 4.500, Familienstand SRMSE 0,24 statt 0,09 | 🟡 bekannt und im README genannt. **Konsequenz:** Wer das Projekt ohne Campus-File nachrechnet, bekommt andere Gruppen. In der Präregistrierung festschreiben, dass Hauptergebnisse nur mit Campus-Seed gelten |

---

## 3 Szenarien von Design A

### Pilot je Faktor (Stadt, Differenz zu R0, 8 Seeds)

| Faktor (Stufe 1) | ΔY1 (pp) | ΔY2 (h) | ΔY3 (h) | ΔY4 (h) | ΔY5c | Urteil |
|---|---|---|---|---|---|---|
| K1 (−8/−12 °C) mit S | +7,12 ± 0,06 | +5,97 | +0,21 | +8,03 | +3,4 | stark |
| K2 (−12/−15 °C) mit S | +9,14 ± 0,06 | +7,74 | +0,25 | +9,15 | +4,4 | stark |
| S allein (K0) | +0,10 ± 0,03 | +0,16 | +0,06 | +0,03 | ≈ 0 | klein, aber nicht null |
| W (Warnung 12 h) | +0,14 | **+6,41** | −0,37 | 0 | −1,4 | nur in Y2 |
| H (Herde ×2) | +0,08 | **+4,66** | **+5,14** | 0 | ≈ 0 | Y2, Y3 |
| F (Pool knapp) | +0,01 | −0,02 | −0,02 | 0 | ≈ 0 | Nullfaktor |
| N (Hilfe halbiert) | +0,08 | +0,33 | +0,35 | 0 | ≈ 0 | fast null |
| M (ohne Aggregat-Nachschub) | +0,13 | +0,48 | 0 | 0 | **+13,7** | nur Y5c |
| A (Wasser 50/80 %) | +0,38 | +1,41 | +1,50 | 0 | ≈ 0 | mittel |

Interaktionen (Stadt): K2S×A in Y1 +0,93 pp über additiv (9,52 erwartet, 10,45 gerechnet), in Y2 −0,18 h (leicht unter additiv). K2S×M in Y5c additiv (18,1 gegen 18,5). M×W in Y2 additiv. Alle Stressoren zusammen: Y1 13,7 %, Y2 40,0 h, Y5c 34,3.

### Bewertung

| Punkt | Befund | Ampel |
|---|---|---|
| Trennschärfe | Jeder Faktor außer F und N wirkt in mindestens einem Maß deutlich. Jedes Maß hat „seinen“ Faktor: Y1 und Y4 vor allem K, Y2 W, H und K, Y3 H und A, Y5c M | 🟢 |
| Doppelzählung | F wirkt nur noch über den Pool. Bei S und K trennen sich Kälte-Dosis und Kopplung. Keine Stufe setzt dieselbe Größe zweimal | 🟢 |
| **Y4 ist eine reine Kältekennzahl** | Δ in allen Nicht-K-Faktoren 0,00–0,03 h. Y4 bestätigend zu testen, verdoppelt den K-Test | 🟡 Y4 nur deskriptiv |
| **Staffelung von K ist ungleich** | 3/0 → −8/−12 °C sind 11–12 K, −8/−12 → −12/−15 °C nur 3–4 K. Der „Knick“ (ΔY1 +7,1 dann +2,0) kann an den ungleichen Abständen liegen. Der quadratische Kontrast aus `szenario_design_v2.md` 4.1 („linear oder Schwelle?“) setzt gleiche Abstände voraus | 🟡 entweder Stufen in Temperatur gleich weit legen (z. B. 3/0, −5/−8, −13/−16) oder in der Präregistrierung orthogonale Polynome mit den echten Temperaturen festlegen |
| Erwartete Nullbefunde | F und N wirken praktisch nicht, RTW nie knapp | 🟡 vorab als erwartete Nullbefunde mit Äquivalenzgrenze (z. B. ± 0,5 h Y2) registrieren, sonst wird „nicht signifikant“ falsch gelesen |
| Kipppunkte | Der Leuchtturm kippt in **keiner** Zelle von Design A (höchstens K = 0,97 in F1, 1,08 in K2S+F1). Kipppunkte sind eine Kernfrage der Stelle | 🟡 Kipppunkte in Design C bzw. Storylines klar zuordnen, in Design A nicht versprechen |
| Y5c in Gruppen | SE der Differenz in G1/G2 bei 8 Seeds 3–10, bei 20 Seeds etwa 2–6 | 🟡 Y5c in Gruppen nur gepoolt (Haupteffekte) oder mit mehr Seeds; steht schon in `kraefte_v2._hinweise_praereg` |
| Rechenzeit | 384 Zellen × 20 Seeds = 7.680 Läufe, 8 Prozesse ≈ 0,45 s je Lauf im Pilot → **etwa 1 h** | 🟢 |

### Modul B (Herdenschutz durch Vorsorge)

Dosis-Wirkung BBK-Anteil 0 / 10 / 30 / 60 %: Stadt Y2 22,5 / 20,7 / 16,8 / 11,2 h, also etwa linear. **Nicht-Vorsorgende** profitieren mit: Y2 22,6 → 22,0 → 20,7 → 18,1 h, Y1 2,1 → 2,0 → 1,8 → 1,3 %. Der indirekte Effekt ist im Modell da, Modul B kann ihn messen. 🟢 mit einer Einschränkung: „ohne BBK“ ist bei 60 % eine andere Teilmenge als bei 10 %. Wenn die Vorsorge nicht zufällig verteilt wird, mischt sich ein Zusammensetzungseffekt hinein. Modul B sollte deshalb dieselben Personen vergleichen (die bei jeder Dosis nicht vorsorgen) oder die Zuteilung zufällig machen. 🟡

---

## 4 Was ein kritischer Ingenieur noch bemängeln würde

1. **Reproduzierbarkeit (🔴, siehe oben):** unversionierte Bevölkerungs-Skripte. Dazu: Läuft Design A aus einem sauberen Checkout mit Commit-Hash im Lauf-Manifest?
2. **Zeitauflösung 1 h** bei Notrufen mit Hilfsfrist 8 min. Wartezeiten unter 1 h sind nicht interpretierbar. Steht in den Hinweisen, gehört in die Grenzen.
3. **Horizont 72 h:** Mehrere Ketten (Pflege-Verspätung, Diesel, Leitungsfrost) beginnen erst nach 24–48 h. Was nach 72 h passiert, sagt das Modell nicht. Berlin 2026 dauerte 104 h.
4. **Verhaltensparameter aus simulierten Daten:** Alle PMT/PADM-Größen stammen aus der synthetischen Befragung. Design A zeigt die Logik der Ketten, keine empirischen Effektgrößen. Das muss im ersten Absatz der Präregistrierung stehen.
5. **Validierung gelb:** Die Informationskette ist zu schnell (99 % nach 24 h gewarnt), und am Leuchtturm sind es etwa 3-mal zu viele (M1, M8–M10). Die Ergebnisse von W und M unterschätzen daher eher den Informationsmangel.
6. **Notruf-Annahme:** „112 geht über jedes laufende Netz am Wohnort“ ist der stärkste Hebel für Y5c. Er ist nur als Annahme belegt. Festnetz mit USV steht bei 0.
7. **Keine Todesfälle oder bleibenden Schäden:** Y5c misst offene Stunden, nicht den Ausgang. Für Kälte (Unterkühlung) und Geräte wäre das die Größe, nach der ein Krisenstab fragt.
8. **Leitungsfrost** (8 °C Raum und 200 Kh Frost) bleibt eine Obergrenze (bis 65 % ohne Leitungswasser in K2+S).
9. **Geräte-Notfälle 2,6-fach über Berlin**, nicht getunt (richtig so), aber als Abweichung berichten.
10. **Fehlende Last:** Verlegungen und Krankentransporte (Heime, Intensiv-WG, Dialyse ohne Auto) binden keine RTW-Zeit. Darum wird der RTW nie knapp.

---

## 5 In die Präregistrierung schreiben (gelb)

1. Y1 und Y2 ko-primär, Y1_ohne_info als vorab festgelegte Sensitivität; Y3, Y4, Y5c sekundär. Y4 nur deskriptiv (reine Kältekennzahl).
2. K mit orthogonalen Polynomen über die echten Temperaturen oder gleich weite Stufen.
3. Erwartete Nullbefunde F und N mit Äquivalenzgrenze. Der RTW-Engpass ist kein Gegenstand von Design A.
4. Interaktion je Maß additiv und multiplikativ. Erwartet: K×A überadditiv in Y1, additiv in Y2.
5. Y5c in Gruppen nur gepoolt oder mit erhöhter Laufzahl. Wartezeiten unter 1 h nicht deuten.
6. Grenzen: Informationstempo, Notruf-Annahme, Geräte-Notfälle, Leitungsfrost als Obergrenze, Horizont 72 h, Ersatz-Seed.

**Zusammenfassung:** Die Ketten funktionieren, die Mengen sind in sich stimmig und liegen in der Größenordnung von Berlin 2026. Die Bevölkerung trifft Pflege- und Altersstatistik, und die Faktoren sind sauber getrennt. Offen sind die Versionierung des Codes, die Zellen mit K = 0 bei S und die doppelte Benennung von Design B. Wenn diese drei Punkte erledigt sind, ist die Freigabe **ja**.

---

## Nachtrag: letzte Kurzprüfung (20.12.2026, Stand Commit 7393e07)

Geprüft: `git log`/`git status` auf `v2`, Commits 6c71447, 9da17e6, 40c57c5, 1d3eb69, 0694172, 402e09d, 7393e07, dazu `validierung/praeregistrierung_v2.md` (Entwurf, 380 Zeilen) gegen `szenario.json`, `AENDERUNGEN_C.md` und diesen Bericht. Nachgerechnet: 5 Zellen × 8 Seeds mit den neuen Krankentransporten (`/private/tmp/claude-501/s/921468210746/scratchpad/r5/rtw.py`) und die Polynom-Kontraste.

### Rotpunkte

| Punkt | Stand | Ampel |
|---|---|---|
| 1 Code in Git | `06_merkmale_v2.py`, `netzwerk.py`, `masten.py`, `pflegestatistik.py`, `bevoelkerung.py` sind in 6c71447 eingecheckt. Agentendateien sind ignoriert (Lizenz). `git status` zeigt nur noch 4 unversionierte Berichte: `abschlusspruefung_v2.md`, `feuerwehr_pflege_modellierung.md`, `gegencheck_2b.md`, `ketten_pruefung_v2.md`. Kein Code ist offen. `feuerwehr_pflege_modellierung.md` ist die Grundlage von 2d und sollte vor dem Tag mit rein | 🟢 |
| 2 S bei K = 0 | P5 ist in `paket_v2.md` gestrichen, die Präregistrierung rechnet 384 Zellen und führt S als echten Faktor (3, 7.3) | 🟢 |
| 3 Design-Namen und V2-Sensitivität | Die Präregistrierung definiert A, B (Storylines), C, S und Modul B eindeutig. In `szenario.json` steht kein „Design B“ im Sinn von Sensitivität mehr. `FAKTOREN_V2` und `--v2` für Morris/Sobol sind vorbereitet, und das ist als Plan beschrieben, nicht als gerechnet | 🟢 |

### Deckt der Entwurf die Gelbpunkte ab?

Ja, alle aus Abschnitt 5 dieses Berichts:
- Y1/Y2 ko-primär, Y1_ohne_info, Y4 nur beschreibend
- K über orthogonale Polynome mit echten Temperaturen. Die Koeffizienten habe ich nachgerechnet (linear −1/0,302/0,698, quadratisch 0,233/−1/0,767), sie stimmen
- F und N als Äquivalenz, RTW kein Gegenstand, kein Kipppunkt in Design A
- Y5c nur gepoolt, Stundensockel
- Modul B mit denselben Personen
- Grenzen vollständig mit Notruf-Annahme, Ersatz-Seed, 72 h, Geräte (M11 offen gelegt)

### Was vor dem Finalisieren noch geändert werden muss

**P1 H-B1 ist mit Y1 in R0 kaum zu bestätigen (🔴 für Modul B, Entscheidung für Marvin).** Seit 2c ist Y1 vor allem ein Kältemaß, und in R0 gibt es keine Kältewelle. Bei den nicht vorsorgenden Mitgliedern von G1 liegt Y1 in R0 bei etwa 3,8 %. Der indirekte Effekt kann also höchstens −3,8 pp werden. δ_B ist nach der Regel max(2 pp; 10 %) = 2 pp, dafür müsste mehr als die Hälfte des Grundniveaus verschwinden. Im Prüf-Pilot (alle Haushalte zugeteilt, also nicht genau Arm 1) sinkt Y1 bei den nicht vorsorgenden G1 von 3,8 % (10 %) auf 2,3 % (60 %), das sind −1,5 pp. In Y2 sind es −4,1 h (28,0 → 23,9), also klar über 2 h. Mit Y1 endet H-B1 deshalb sehr wahrscheinlich als „nachweisbar, aber unter der Mindestrelevanz“, und das liegt am Boden des Maßes, nicht am Herdenschutz. **Vorschlag:** H-B1 auf **Y2** stellen (δ_B = max(2 h; 10 %)) und Y1 als Sensitivität. Alternative: H-B1 unter Last K1+S statt R0 prüfen, wo Y1 Spielraum hat. Weil das eine primäre Hypothese ist, muss es vor dem Hochladen entschieden sein.

**P2 Text zum Rettungsdienst ist überholt (🟡).** Seit 9da17e6 gibt es Krankentransporte als RTW-Grundlast (R0: 59 Transporte in 72 h). Der RTW bleibt trotzdem nie knapp: Wartezeit 0,13–0,28 h, mit nur 2 RTW tags 0,70 h. Der Satz „weil Verlegungen und Krankentransporte keine RTW-Zeit binden“ in 6.3 (H-RTW) und 10 (Grenzen) stimmt so nicht mehr. Besser: „Auch mit Krankentransporten (rund 55–60 in 72 h) bleibt die Wartezeit unter 0,3 h.“

**P3 Modellstand im Kopf (🟡).** Dort steht Commit 9c40d58 und „vor dem Tag werden alle Skripte eingecheckt“. Beides ist überholt: Das Modell hat sich in 9da17e6 geändert (Transporte), und die Skripte sind drin. Den Commit auf den Stand beim Hochladen setzen. Abschnitt 2.4 nennt Pilotzahlen vor den Transporten. Das ist als Offenlegung in Ordnung, sollte aber mit Commit benannt sein.

### Urteil

- **Design A freigeben: ja**, mit dem Start direkt nach dem Hochladen von Teil 1 (Pilot und Vorprüfung erst danach). Code und Faktoren sind sauber und versioniert. P1 betrifft nur Modul B, P2/P3 nur den Text.
- **Präregistrierung finalisieren: ja, sobald P1 entschieden ist** (Empfehlung: H-B1 auf Y2) und P2/P3 im Text nachgezogen sind. Das sind Textänderungen von wenigen Minuten. Danach Tag setzen, Berichte mit einchecken und hochladen.
