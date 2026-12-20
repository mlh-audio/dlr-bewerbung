# Gegencheck Paket 2b: Netz, KRITIS, Winter-Kopplungen, Knockout

Stand: 19.12.2026, ca. 23:30 Uhr, Branch `v2` (Commit 300dc1e). Gelesen: `ergebnisse/AENDERUNGEN_C.md` Abschnitt 2b, `bevoelkerung/netz_schnittstelle.md`, `bevoelkerung/netz_annahmen.json`, `bevoelkerung/daten/netz_kennzahlen_gruppen.csv`, `daten/szenario.json` (`netz_v2`, `kritis_v2`, `v2_basis`), `abm.py` (Netz-, Hilfe-, Nachsehen-, Pflegedienst-, KRITIS- und Feuerwehr-Teil), `12_v2_knockout.py`, `ergebnisse/v2_knockout.csv`. Nichts geändert.

## Urteil

**Logisch: nein, noch nicht.** Die Nachbarschaftshilfe hat zwei Konstruktionsfehler, die genau die beiden auffälligen Ergebnisse erklären: dass die Hilfe dominiert und dass der Abstand der Älteren zur Mitte fast verschwindet. Dazu misst die Feuerwehr-Kopplung keine Kopplung, und die Winter-Kopplungen sind so klein, dass sie die Compound-Frage nicht beantworten.

**Statistisch: ja.** Das Knockout-Design ist sauber: gepaart mit gemeinsamen Zufallszahlen, eigener Zufallsstrom für das Netz, Bootstrap-Intervall und MCSE, keine p-Werte, V1-Gleichheitstest grün. Zwei Darstellungsfragen sind offen (Abschnitt 5).

Bevor Design A (384 Zellen, 2–4 h) gerechnet wird, sollten die P1-Punkte behoben sein, sonst rechnet Design A die Fehler 7.700-mal mit.

---

## 1 Warum die Nachbarschaftshilfe dominiert

Die Dominanz ist **zum großen Teil gebaut**, nicht nur angenommen. Drei Gründe, nach Gewicht:

### P1-a Hilfe erzeugt Wasser und Essen aus dem Nichts

- **Wasser:** Der Hilfeschritt (`abm.py` ca. Z. 1343–1345) gibt Bedürftigen ohne Leitungswasser 24 h Wasser, zieht beim Helfer aber nur **Essen** ab. Ob der Helfer selbst Wasser hat, wird nicht geprüft. Wasser entsteht also aus dem Nichts.
- **Nachsehen bei Älteren** (ca. Z. 1585): Wer besucht wird und keinen Vorrat hat, bekommt 24 h Vorrat. Beim Besucher wird nichts abgezogen, ein Budget gibt es nicht.
- **Pflegedienst** (ca. Z. 1605): Ein Besuch setzt Vorrat und Medikamente auf mindestens 24 h, ohne Lager und ohne Kosten.

In einem Modell, dessen Kernaussage ist „der Engpass ist die Versorgung“, ist das ein Bilanzfehler. Er wirkt in Richtung „Netz löst das Problem“.

**Fix:** Wasser nur geben, wenn der Helfer Wasser über einer Schwelle hat, und dort abziehen. Bei Nachsehen und Pflegedienst Vorrat nur aus einer Quelle geben (Helfer-Haushalt mit Budget oder Lager des Dienstes) oder ausdrücklich als „Versorgung von außen“ mit eigener Kapazität modellieren.

### P1-b „Isolierte“ Ältere haben genauso viele Helfer wie alle anderen

- Hilfe läuft über `hilfe01 = N + F` (Haus, Nachbarschaft, Familie in der Stadt).
- Die Isolation in `netzwerk.py` entfernt aber **nur F- und B-Kanten**. Die Nachbarschaft bleibt.
- Folge laut `netz_kennzahlen_gruppen.csv` (Replikat 1): G1 „allein ab 75“ hat im Mittel **N = 6,6 + F = 1,1 ≈ 7,7 mögliche Helfer**, die Mitte **6,8 + 1,0 ≈ 7,8**. Personen ab 85 haben sogar 7,7 + 1,5. Nur 0,25 % der G1 sind ganz ohne Kontakt.
- Das widerspricht der Annahme, die das Netz begründen sollte: Isolierte Ältere tragen einen überproportionalen Teil der Lücke (Plan V2, Muster 6.2). Im Modell sind sie nicht isoliert. Darum schrumpft G1 − Mitte von +10,9 auf +1,0 Prozentpunkte. Das ist kein Befund, sondern eine Folge der Netzkonstruktion.

**Fix:** Nachbarschaftsgrad nach Alter und Haushaltsform variieren und die Isolation auch auf N anwenden. Dafür DEAS-Werte zu Netzgröße und Kontakthäufigkeit nach Alter heranziehen (Quelle zu prüfen). Mindestens ein Sensitivitätsfall „G1 mit halbem N-Grad“.

### P1-c Die Rate ist pro Kontakt und Stunde, also fast Gewissheit

- P(geholfen in einer Tagstunde) = 1 − (1 − 0,15)^k. Bei k ≈ 8 Helfern sind das **73 % je Stunde**. Ein Haushalt, dem Essen oder Wasser ausgeht, ist im Mittel nach etwa 1,4 Tagstunden versorgt.
- Helfen kann, wer mehr als 2 Tage Vorrat hat. Das Budget (48 Personenstunden je Haushalt) bindet bei rund 8 möglichen Helfern je Bedürftigem kaum.
- Y1 verlangt ≥ 12 h am Stück mit **zwei** Mängeln. Hilfe gibt Essen **und** Wasser zugleich, beendet also beide Mängel auf einmal. Das Maß reagiert deshalb besonders stark auf diesen Mechanismus.
- Auch die untere Spanne (0,05) gibt bei k = 8 noch 34 % je Stunde. Die Spanne in `szenario.json` (0,05–0,30) deckt also gar keinen Fall „Hilfe ist selten“ ab.

**Fix:** Hilfe als Ereignis je **bedürftigem Haushalt** mit einer Rate pro Tag parametrisieren, die sich an etwas Messbarem festmachen lässt (z. B. „Anteil, der in 72 h Hilfe von Nachbarn bekam“). Die Spanne sollte bis nahe 0 reichen. Danach ist die Entscheidung von Marvin (V2 mit und ohne Hilfe zeigen, Hilfe in Design B) genau richtig.

### Was an der Hilfe gut ist

Budget, Schwelle, Tag-only, Kosten auf Helfer verteilt (Essen ist erhalten), eigener Zufallsstrom, ehrliche Dokumentation als Annahme, Entscheidung „mit und ohne Hilfe nebeneinander“.

---

## 2 Netzannahmen (DEAS ungeprüft)

| Annahme | Wert | Status | Bewertung |
|---|---|---|---|
| Nachbarschaftsgrad | ~4 + Haus ~3 | Annahme, unbelegt | wirkt am stärksten (Hilfe, Hinweisreiz); kein Altersgradient |
| Hausgemeinschaft | 6 Wohnungen je Pseudo-Gebäude | Annahme, Zensus-Gebäudetabelle nicht genutzt | Haus zählt mit Gewicht 1 voll als Helfer, auch ohne Kontakt im Alltag |
| Familie in der Stadt | 0–3 | Annahme | plausibel |
| Bekannte | 3, Homophilie, Distanzabfall | Quellen zu prüfen | wirkt nur auf Hinweisreiz und Warnung, nicht auf Hilfe |
| Isolation | 15 % (allein ab 75), sonst 5 % | Annahme, DEAS zu prüfen | wirkt nicht auf N (P1-b) |
| Verwandte außerhalb | p = 0,7 | Hank 2007/SHARE zu prüfen | begrenzt Abreise; plausibel |
| Digitale Gruppen | 20 % der App-Nutzer | keine Quelle | wirkt laut Knockout ≈ 0 |

Für die Modellaussagen zählt vor allem der **Nachbarschaftsgrad nach Alter** und die **Hilfebereitschaft unter Nachbarn**. Beides ist ungeprüft, und beides bestimmt die G1-Ergebnisse. Bis DEAS-Zahlen da sind, gehört die Netzkonstruktion in Design B, nicht nur die Hilfe-Rate.

Methodisch gut: Schichten disjunkt, P und D bipartit statt erfundener Cliquen, gradtreues Nullmodell vorgesehen. Das Nullmodell ist im Knockout aber noch nicht gerechnet. Es wäre die ehrlichste Prüfung, ob „wer mit wem“ überhaupt zählt.

---

## 3 Feuerwehr-Kopplung: exakt 0 ist richtig gerechnet, aber kein Befund

- **Warum 0:** Der Leuchtturm ist nie der Engpass (K max ≈ 0,64–0,73), und die Wärmestube weist niemanden ab. Weniger Personal ändert dann keine Bedienung. Mit gemeinsamen Zufallszahlen sind die Läufe dann **bitgleich**, also ist die Differenz exakt 0 auf allen Maßen. Das ist korrekt gerechnet.
- **Aber es ist keine Kopplung (P2):** `feuerwehr_faktor` zieht eine **feste** Zahl Kräfte ab (0,5 je Leuchtturm, in der Kälte +1). Sie hängt nicht vom Einsatzgeschehen im Modell ab (Akutfälle, Notrufe, Rettungsdienst-Warteschlange, Kälte-Einsätze). Rinaldi et al. meinen eine Rückkopplung: Mehr Einsätze binden mehr Kräfte, die dann am Leuchtturm fehlen. So wie gebaut ist es eine Kapazitätskürzung.
- **Größenordnung:** 0,5 von 4 Kräften (12,5 %) ist bei einem Blackout wenig. In einem großflächigen Ausfall ist die Freiwillige Feuerwehr stark gebunden (Berichte aus Berlin 2026 prüfen).
- **Folge für die Compound-Frage:** `kritis_karte_compound.md` nannte G4 den „wichtigsten Test für den Compound-Befund“. Der Test hat in der jetzigen Form keine Trennschärfe.

**Fix:** Gebundene Kräfte als Funktion der offenen Einsätze im Modell (z. B. Notrufe + schwere Akutfälle je Stunde × Bindungsdauer), Rettungsdienst und Feuerwehr aus demselben Pool. Dann zeigt Faktor F Stufe 1, ob die Kopplung wirkt. Im Bericht bis dahin: „Feuerwehr-Kopplung ohne Wirkung, weil der Leuchtturm unter Berlin-Kalibrierung nicht der Engpass ist“.

---

## 4 Winter-Kopplungen und KRITIS

### Winter-Kopplungen (S)

- Knockout „ohne Winter-Kopplungen“ in K1+S: Y1 −0,3 Prozentpunkte, **Y4 (Schutzverlust) nur −0,03 h**, in G1 ebenfalls −0,03 h. Die Kopplungen ändern also fast nichts, auch dort, wo sie wirken sollten.
- Gründe aus dem Code:
  - Die Akutrate ist klein (1 % je Person und Tag); ein Faktor 1,5–2 ändert wenige Fälle.
  - Leitungen frieren erst unter **2 °C Raumtemperatur**. Im Mittel liegen Wohnungen in der Kältewelle nach 72 h bei etwa 9–10 °C. Der Mechanismus springt also kaum an.
  - Akku × 1,5 und Masten × 0,8 wirken auf Warnung und Notruf, die in R0 schon weitgehend über Radio und Nachbarn laufen.
- **Bewertung (P2):** Logisch korrekt und richtig gerichtet, aber zu schwach, um die Vermutung „fehlende Winter-Kopplungen dämpfen den Compound-Effekt“ zu prüfen. Die Antwort ist jetzt „mit diesen Kopplungen ändert sich nichts“. Das darf nicht als „Compound bleibt sub-additiv, auch mit Kopplungen“ berichtet werden, solange die Kopplungen so schwach sind. Empfehlung: Die Kopplungsstärken in Design B mit einer oberen Spanne, die etwas bewirkt (z. B. Einfrieren ab Außentemperatur und Leitungslage statt Raumtemperatur), und den Compound-Überschuss in Design A mit S = 1 erneut schätzen.

### KRITIS Gesundheit

- Kinderklinik nur für Kinder, Erwachsene nach außen mit Fahrzeit, RTW-Guthaben in Stunden: **logisch richtig**, schließt K26 aus der Kettenprüfung.
- **Auffällig (P2):** „ohne KRITIS“ ist **schlechter** als mit (Y3 +0,25 h, Y4 +0,17 h Stadt). Längere RTW-Fahrten müssten eher schaden. Wahrscheinlicher Grund ist ein Zusammensetzungseffekt: Mit dem Schalter gelten Heimbewohner als versorgt (gehen nicht los, Notruf übers Personal, Heim kühlt langsamer aus). Damit fallen sie aus den Mängeln. Das ist eine Definitionsänderung, kein Gesundheitseffekt. Fix: den Schalter in „Kliniken/RTW“ und „Heime“ teilen und getrennt ausknocken; Heimvorrat (`heim_vorrat_tage` 3–14) prüfen, weil er ohne Lager wirkt.
- Dialyse: Logik richtig (verspätete Sitzung → schwerer Akutfall), Quelle Davis & Kopp 2015 gut. Mit 0,11 % ≈ 60 Personen in der Stadt ist der Effekt im Stadtmittel unsichtbar; als Einzelkennzahl („verpasste Dialysen“) berichten.

---

## 5 Statistik des Knockout

**Gut:** gepaart über gleiche Seeds und Replikate (20), eigener Zufallsstrom `rng_n`, Regel „ausgeschaltet zieht keine Zufallszahlen“, Bootstrap-Intervall und MCSE je Differenz, V1-Gleichheitstest nach jedem Schritt grün, V2 gegen V1 ausdrücklich als ungepaart gekennzeichnet.

**Offen:**
1. **Knockouts sind nicht additiv.** „Ohne Netz“ (+7,8) enthält „ohne Hilfe“ (+8,2), „ohne Nachsehen“ usw., weil Hilfe nur über das Netz läuft. Die Tabelle lädt zum Aufaddieren ein. Besser: „ohne Netz“ als Obergruppe kennzeichnen oder eine Zerlegung, die Wechselwirkungen ausweist (z. B. Shapley-Werte über die Bausteine; bei 10 Bausteinen über Stichproben von Reihenfolgen).
2. **20 Läufe** reichen für die großen Effekte. Für Gruppen (G1 n ≈ 2.800) und kleine Effekte (Nachsehen, Pflegedienst ±0,1 pp) liegt die MCSE in derselben Größenordnung wie der Effekt; nur Effekte mit Intervall ohne 0 deuten.
3. **Y5b** zeigt Differenzen bis −193. Ohne Definition in der Legende ist die Spalte nicht lesbar; im Bericht erklären oder weglassen.
4. **Nur Y1 in der Abbildung.** Für Winter und KRITIS ist Y4 das passende Maß; die Abbildung sollte Y4 zeigen, sonst wirkt „kein Effekt“ wie ein Befund über die Mechanismen statt über das Maß.

---

## 6 Priorisierte Liste

| Prio | Punkt | Abschnitt | Paket |
|---|---|---|---|
| P1 | Wasser aus dem Nichts bei Hilfe; Vorrat aus dem Nichts bei Nachsehen und Pflegedienst | 1a | C |
| P1 | Isolation wirkt nicht auf Nachbarschaft; G1 hat so viele Helfer wie die Mitte | 1b | Bevölkerung, C |
| P1 | Hilfe-Rate je Kontakt und Stunde macht Hilfe fast sicher; Spanne ohne „selten“ | 1c | C |
| P2 | Feuerwehr als feste Kürzung statt Rückkopplung; Knockout ohne Trennschärfe | 3 | C |
| P2 | Winter-Kopplungen zu schwach für die Compound-Frage | 4 | C |
| P2 | KRITIS-Schalter mischt Heimdefinition und Klinikwege; „ohne KRITIS“ wirkt besser | 4 | C |
| P2 | Netzkonstruktion (N-Grad nach Alter) in Design B; Nullmodell rechnen | 2 | Bevölkerung, C |
| P3 | Knockout-Darstellung: Obergruppe Netz, Y4 zeigen, Y5b erklären | 5 | C, E |

**Gesamt:** Netz, KRITIS und Winter sind sauber hinter Schaltern gebaut, und die Statistik des Vergleichs stimmt. Die drei P1-Punkte sind aber Konstruktionsfehler, die die Hauptaussage von 2b („Nachbarschaftshilfe halbiert die schwere Deprivation und schließt die Lücke der Älteren“) erzeugen. Erst nach ihrer Behebung ist der Vergleich „mit und ohne Hilfe“ aussagekräftig.

---

## Nachprüfung der Fixes (Commit 6c6743a, 19.12.2026, ca. 23:45 Uhr)

Gelesen: Diff von `abm.py`, Abschnitt „Korrektur nach Gegencheck“ in `AENDERUNGEN_C.md`. Kein eigener Lauf.

| Punkt | Status | Prüfung im Code |
|---|---|---|
| P1-a Massenerhaltung | **behoben** | Essen und Wasser getrennt; genau ein Helfer je Hilfe (gewichtete Zufallswahl); Helfer braucht selbst Essen über der Schwelle **und** Wasser (oder Leitung); Abzug beim Helfer, Budget je Helfer mit anteiliger Kürzung. Nachsehen und Pflegedienst geben keinen Vorrat mehr, sie melden nur Bedarf (`hilfe_dringend`). |
| P1-b Isolation | **behoben** | `n_isoliert` gewichtet Haus- und Nachbarschaftskanten; Hilfe, Nachsehen und Haus-Warnung nutzen die Gewichte. Wert 0,25 ist Annahme (Spanne 0–0,5) |
| P1-c Rate | **behoben** | Tagesrate je bedürftigem Haushalt (0,3/Tag ≈ 2,5 % je Tagstunde), × Helfergewicht ≤ 1; Spanne 0–0,8 enthält „selten“ |
| P2 Feuerwehr | **behoben als Mechanismus** | Offene Einsätze (wartende schwere Notrufe + Transporte) binden Kräfte, mit einer Stunde Verzögerung. `sz` ist je Lauf eine neue Kopie, also kein Übertrag zwischen Läufen. Wirkung bleibt 0, weil der Leuchtturm nicht der Engpass ist |
| P2 Winter | **verstärkt, weiter schwach** | Leitungsfrost ab 6 °C; Effekt Y1 −0,3 / G1 −1,2 pp, Y4 −0,03 h |
| P2 KRITIS | **behoben** | Schalter `kritis_heime` getrennt; „ohne Heime“ +0,18 h ist als Definitionseffekt benannt |
| P3 Knockout | **behoben** | Netz als Obergruppe, Y1 und Y4 |

Neue Kleinigkeiten (P3, kein Hindernis):
- Der Abzug beim Helfer wird gleichmäßig auf alle Mitglieder verteilt und bei 0 abgeschnitten. Hat ein Mitglied weniger als seinen Anteil, entsteht etwas Essen. Ob ein Haushalt helfen kann, prüft das Modell über „irgendein Mitglied über der Schwelle“. Besser wäre: nur vom Haushaltsvorrat über der Schwelle abziehen.
- Ein Haushalt kann gleichzeitig bedürftig (ein Mitglied leer) und Helfer sein.
- Lesart „Obergruppe Netz +0,5 pp < Hilfe allein +1,5 pp“ (Stadt): Andere Netzteile wirken also in die Gegenrichtung (vermutlich der Hinweisreiz über mehr Kontakte). Das gehört als Satz in den Bericht, sonst sieht die Obergruppe widersprüchlich aus.

**Freigabe Design A aus Sicht der Logik: ja**, mit vier Bedingungen:
1. `hilfe_rate_tag`, `nachsehen_rate_tag`, `n_isoliert` und die Winter-Stärken gehören in Design B (Sensitivität) und in die Präregistrierung. G1-Ergebnisse hängen fast nur an ihnen.
2. Faktor F (Feuerwehr) und S (Winter) in Design A nicht als Befund „wirkt nicht“ deuten. Sie haben unter der Berlin-Kalibrierung keine Trennschärfe.
3. Für Winter und KRITIS Y5 (Akutfälle) und „verpasste Dialysen“ statt Y4 berichten.
4. Die Zahlen vor der Korrektur (erster 2b-Abschnitt in `AENDERUNGEN_C.md`) nirgends weiterverwenden.
