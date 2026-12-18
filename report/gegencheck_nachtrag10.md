# Gegencheck nach Nachtrag 10

Stand: 17.12.2026, 21:00 Uhr. Geprüft: `ergebnisse/AENDERUNGEN_C.md` Abschnitte 1–9, `abm.py` (20:09), `daten/parameter.json` (20:10), alle Ergebnisdateien in `ergebnisse/` mit Zeitstempel, dazu ein eigener Prüflauf (S1, S2, S3, S5, S7 mit je 5 Seeds, Skript `/private/tmp/claude-501/s/921468210746/scratchpad/r3/check2.py`, schreibt nichts ins Projekt). Am Code nichts geändert.

## Urteil

**Statistik gut: ja, mit Einschränkung.**

Die sechs P1-Befunde sind behoben oder ehrlich als Annahme ausgewiesen, und die Zahlen, die C neu gerechnet hat, passen zueinander. Die Kette Survey → Schätzung → Parameter → ABM ist jetzt methodisch vertretbar.

Die Einschränkung betrifft drei Punkte, die vor einer Abgabe noch erledigt sein müssen:

1. Die Ergebnisse des Bayes-Netzes (10) und des Lagebilds (08) sind noch nicht neu gerechnet. G arbeitet daran (Dateien von 20:51 und 20:53, nur Rauchtest bzw. teilweise).
2. Das Bayes-Netz sagt weiterhin schlechter vorher als die einfache Tabelle. Das steht jetzt sauber in der CSV und muss auch im Report stehen.
3. Die Kipppunkt-Aussage ist durch die Kalibrierung weggefallen: Bei der Bezugskapazität gibt es keine Schwelle mehr. Doku, Report und Web müssen das neu erzählen.

**Kettenbrüche B1–B7: alle behoben**, im Code und im Lauf bestätigt.

---

## 1 Kettenbrüche B1–B7

| Bruch | Code | Lauf (S1, Mittel über 5 Seeds) | Urteil |
|---|---|---|---|
| B1 Apotheke füllt Essen auf | Essen nur am Supermarkt, Notverpflegung und Wasser am Leuchtturm | Versorgungslücke ≥ 12 h bei 30 % trotz 481 Apothekenbesuchen, also keine Nahrung aus der Apotheke | behoben |
| B2 Bezahlen nach der Ware | Zahlung vor der Ware | 253 Kaufversuche ohne Geld je Lauf in S1, **0 in S7** (Bargeld nach BBK) | behoben, wirkt plausibel |
| B3 Arzt kostet Bargeld | Rezept, Akut und Dauermedikation kostenlos | kein Kauf ohne Geld an der Apotheke bei Akutfällen | behoben |
| B4 Notruf endet am Leuchtturm | Rettungsdienst mit Kapazität 0,5/h, Notruf von zu Hause mit Netz | 74 Akutfälle je Lauf; wartende Notrufe S1 4,8, S3 (Netz robust) 0,6, S7 9,4 | behoben; die Richtung (mehr Netz, weniger Warten) stimmt |
| B5 Wärmestube als Durchgang | 4–8 h Aufenthalt, 11 Plätze | 37 Aufenthalte in S1, 50 in S2 (Kältewelle), 0 abgewiesen | behoben; Richtung stimmt |
| B6 Autoradio und Laden im Auto | nur nach Fahrt oder bewusst ins Auto | Nutzung im Code an Fahrten gebunden | behoben |
| B7 Akutfall wartet nachts | kein Nachtfaktor | im Code bestätigt | behoben |

Zwei Beobachtungen ohne Fehlerstatus:
- In S1 sitzen nach 72 h 59 % der Agenten in Wohnungen unter 12 °C, aber nur 37 Personen nutzen die Wärmestube, die nie voll ist. Das passt zur Berlin-Kalibrierung (wenige gehen hin), sollte im Report aber als Befund stehen: Die Wärmestube ist nicht der Engpass, die Bereitschaft hinzugehen ist es.
- In S7 warten mehr Notrufe (9,4) als in S1 (4,8). Grund ist vermutlich, dass in S7 weniger Menschen abreisen (6 % statt 21 %) und damit mehr Akutfälle vor Ort bleiben. Plausibel, aber einen Satz wert.

## 2 Statistik-Befunde S1–S20

| # | Befund | Status | Prüfung |
|---|---|---|---|
| S1 | Power = Konvergenzrate | **behoben** | `power_analyse.csv`: konvergiert überall 1,0; β_nachbarn Power 1,0 ab N = 100 |
| S2 | Kipppunkt-Schätzer gemischt | **behoben** | nur noch logistisch, Interpolation als Kontrollspalte; Spalte „kippt ohne sozialen Einfluss“ |
| S3 | 12 Parameterzüge | **behoben** | `zuege_parameter` = 100 |
| S4 | Erstereignis-Rate für Folgegänge | **behoben** | Folgegänge nur bei Bedarf; alte Variante als Regler in 09 (Versorgungsverlust 18,9 statt 17,8 h) |
| S5 | Spiel-Effekt als Verhalten | **behoben** | „Format-Effekt“, Survey-Niveau als Regler (15,8 statt 17,8 h); Doku muss nachziehen (E) |
| S6 | Bayes-Netz schlechter als Tabelle | **teilweise** | Netz ergänzt, BSS jetzt berichtet: Netz 0,76, Tabelle 0,88, gepaarte Differenz −0,12 [−0,14; −0,10]. Abstand bleibt. Datei von 20:08, also vor dem letzten `abm.py`-Stand; Ziel dort noch „Anlaufstelle gekippt“, der Rauchtest (20:51) nutzt schon „Versorgungslücke“ und ist dort fast gleichauf (Brier 0,049 vs. 0,057 für das Handnetz). Endstand abwarten. |
| S7 | Messinvarianz | offen, benannt | Python als Plausibilitätscheck, Test im R-Skript |
| S8 | Faktorwerte geschrumpft | offen, benannt | |
| S9 | Recovery mit 1 Replikation | offen, benannt | jetzt 94/101; die 7 Ausreißer sind fast alle im Reaktions-MNL (z. B. maladaptiv ← Warnung: wahr 0,2, geschätzt 0,63). Mit einer Replikation lässt sich Zufall nicht von Verzerrung trennen. |
| S10 | Reaktion als Mediator | offen, benannt | |
| S11 | Zielwahl ohne Quelle und Lage | offen, benannt | geht teilweise an Methodik (KN01, KA01, KW01) |
| S12 | P(Kippen) ohne Intervall | **behoben** | Wilson in 05 und 09; Beispiel S1 0,07 [0,01; 0,30] |
| S13 | 08 beobachtet Tankstellen | **behoben im Code** | `BEOBACHTET = ["einkaufen", "anlaufstelle"]`; Skill Score jetzt berichtet. CSV von 20:06 ist älter als `abm.py`, Grafiken von 20:53: Lauf von G offenbar noch nicht abgeschlossen |
| S14 | Kipppunkt-Begriff | gegenstandslos geworden | siehe Abschnitt 3 |
| S15 | Keine globale Sensitivität | offen, benannt | wichtigster offener Punkt für die Stelle (Modellierung) |
| S16 | Spielquote in der Power | offen, benannt | |
| S17 | Bänder vs. Unsicherheit des Mittels | teilweise | Abschnitt 8 in AENDERUNGEN_C: Monte-Carlo-Fehler des Mittels < 0,3 Prozentpunkte; im Report noch so nennen |
| S18 | CFA ML vs. WLSMV | offen, benannt | |
| S19 | PADM-Schwelle | offen, benannt | |
| S20 | Fragebogen nennt 8 Typen | nicht geprüft | Methodik-Thread |

Bilanz: 8 behoben, 2 teilweise, 9 offen und als Annahme benannt, 1 gegenstandslos. Keiner der offenen Punkte verfälscht eine berichtete Zahl; sie begrenzen, wie weit man die Zahlen deuten darf.

## 3 Sind die neuen Zahlen plausibel?

**Ja, im Großen.** Was ich nachgerechnet oder gegengelesen habe:

- **Kapazitätsbedarf und Leuchtturm.** S1 braucht 6 Anliegen je Stunde für 2.500 Ew. (22 je Leuchtturm, 2 Kräfte); Spitzenlast K ≈ 0,58 bei 13. Mein Lauf: K max 0,67, 137 Bedienungen am Leuchtturm je Lauf. Passt zu Berlin 2025 (wenige Nutzer). Die Kalibrierung −6 ist sauber begründet, weil sie an einer beobachteten Nutzung hängt, nicht an einem gewünschten Ergebnis.
- **Versorgungsverlust.** S1 17,9 h [17,3; 18,3], S7 1,6 h, voller Notstrom 4,7 h, Kampagne 7,0 h. Die Rangfolge ist robust (Bänder überlappen nicht).
- **Agentenzahl.** Die Prüfung 2.500 vs. 10.000 Agenten (Abschnitt 8) ist methodisch gut und beantwortet eine typische Ingenieursfrage.
- **Power.** Der Format-Effekt braucht in der konservativen Welt N ≈ 400 für Power 0,90 (bei 3 Vignetten). Die Angabe „1.600 in der konservativen Welt“ in Abschnitt 7 meint offenbar das Präzisionskriterium (0,81 bei 1.600). Im Report bitte sagen, welches Kriterium gemeint ist.

Drei Punkte, die man erklären oder korrigieren muss:

1. **Kipppunkte gibt es nicht mehr** (P1 für die Erzählung, nicht für die Statistik). In `kipppunkte.csv` sind alle Kipppunkte leer; bei Bezugskapazität 6 kippt S3 schon ohne sozialen Einfluss (P = 0,67), die übrigen kippen im Bereich 0–3 nicht. Der Titel der Stelle und das Projekt-Narrativ („Kipppunkte und Szenarien“) hängen daran. Vorschlag für E: Die Kipppunkt-Analyse auf die Größe verlegen, die jetzt kippt, also die Versorgung (z. B. Schwelle im Vorrat oder im Notstromanteil, ab der der Versorgungsverlust sprunghaft steigt), oder offen sagen: „Unter realistischer Nutzung zeigt der Leuchtturm keine Schwelle; der Engpass ist die Versorgung.“ Das Zweite ist ehrlich und ein guter Befund.
2. **Notstrom-Hebel: Kurve und Aussage passen nicht ganz.** `notstrom_hebel.csv` variiert nur Tankstellen und Apotheken, nicht die Supermärkte. Mit Diesel 20 h ändert sich der Versorgungsverlust kaum (17,7 → 16,6 h). Der große Effekt (4,7 h) kommt aus dem Vergleich „voller Notstrom“, der auch die Supermärkte und unbegrenzten Diesel enthält. Die Aussage „größter Hebel: Notstrom im Handel“ stützt sich also auf den Vergleichslauf, nicht auf die Hebelkurve. Fix: Supermärkte in die Hebelkurve aufnehmen oder die Legende anpassen. **C, E.**
3. **Warnung schadet scheinbar.** Ohne Warnung (S5) ist der Versorgungsverlust kleiner (15,5 statt 17,9 h). C erklärt das selbst richtig: Gewarnte leeren die wenigen offenen Läden früher, und das Maß bildet Notruf, Wasser und Wärme am Leuchtturm nicht ab. Ein Gutachter wird genau hier nachfragen. Empfehlung: ein zweites Maß daneben zeigen, das die Wirkung der Warnung trägt (z. B. erledigte Akutfälle, Wartezeit beim Notruf, Wärmestubenaufenthalte bei Personen unter 12 °C).

## 4 Offene Punkte (für Koordinator und Pakete)

| Prio | Punkt | Paket |
|---|---|---|
| hoch | 08 und 10 nach dem letzten `abm.py` fertig rechnen; Ziel in 10 auf „Versorgungslücke“ vereinheitlichen | G |
| hoch | Netz vs. Tabelle (BSS-Differenz) im Report nennen | G, E |
| hoch | Kipppunkt-Erzählung umstellen (Abschnitt 3.1) | E, C |
| mittel | Notstrom-Hebel mit Supermärkten oder Legende anpassen | C |
| mittel | Zweites Maß für die Wirkung der Warnung | C, E |
| mittel | Globale Sensitivitätsanalyse (S15) | C |
| mittel | Recovery über viele Replikationen (S9) | C |
| klein | Power-Kriterium für „1.600“ benennen; Spielquote (S16) | C |
| klein | Fragebogen-Hinweis auf 8 Typen (S20) | Methodik |
