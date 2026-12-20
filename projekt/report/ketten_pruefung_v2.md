# Ketten- und Plausibilitätsprüfung Version 2 (vor Design A)

Stand: 19.12.2026, ca. 23:55 Uhr, Branch `v2`, Commit 67184ad. Gelesen: `abm.py` (V2-Teile), `daten/szenario.json` (`faktoren_v2`, `v2_basis`, `netz_v2`, `kritis_v2`, `abm_annahmen`), `report/szenario_design_v2.md`, `report/paket_v2.md`, `report/kritis_karte_compound.md`, `report/annahmen_register.md`. Gerechnet: 17 Zellen × 3 Seeds mit voller V2-Bevölkerung (56.060 Agenten, Netz, KRITIS), ohne Cache, nur im eigenen Ordner (`/private/tmp/claude-501/s/921468210746/scratchpad/r4/batterie.py`, Ergebnisse `batterie.csv`, `batterie_gruppen.csv`). Nichts im Projekt geändert.

**Vorbehalt:** 3 Seeds je Zelle reichen für Größenordnungen und Richtungen, nicht für kleine Unterschiede. Unterschiede unter etwa 0,5 Prozentpunkten in Y1 sind Rauschen.

## Antwort auf Marvins Frage

**Nicht alles ist optimal, aber nichts ist mehr kaputt.** Alle 19 Wirkungsketten laufen von der Ursache bis zur Kennzahl durch, und keine bricht ab. Die Massenerhaltung bei der Hilfe stimmt jetzt. Extremwerte verhalten sich richtig: Bei voller BBK-Vorsorge gibt es keine Mehrfach-Deprivation, ohne Warnung kennt kaum jemand den Leuchtturm, und mit 1 Kraft je Leuchtturm ist er 8-fach überlastet.

**Drei Dinge sollten vor der Präregistrierung von Design A entschieden werden,** weil sie festlegen, was Design A überhaupt messen kann:

1. **Y1 ist für Kälte fast gesättigt.** Kältewelle Stufe 1 und Stufe 2 geben dasselbe Y1 (20,8 % gegen 21,0 %). Schon in R0 sind nach 72 h 65 % „ausgekühlt“ (unter 12 °C). Der dreistufige Kältefaktor kann in Y1 keinen Knick zeigen.
2. **„Ohne Information“ bestimmt Y1 stärker als alles andere.** Ohne Warnung springt Y1 von 12 % auf 60 %. Auch mit einer engeren Definition („nicht gewarnt und kennt keine Anlaufstelle“) bliebe das so, weil ohne Warnung 76 % die Anlaufstelle nicht kennen.
3. **Die Informationskette ist zu schnell.** Nach 72 h sind 99,9 % gewarnt und 98,9 % kennen den Leuchtturm. Das ist unplausibel und passt zu den gelben Mustern M8–M10 der Validierung („Modell informiert zu schnell“).

Dazu kommen sechs gelbe Größenordnungen, die in Design B oder als Grenze gehören, und eine Liste „vergessen“ mit drei echten Lücken (Abschnitt 4).

**Freigabe Design A: ja, wenn Punkt 1 und 2 in der Präregistrierung gelöst sind** (Vorschlag in Abschnitt 5). Punkt 3 ist ein Kalibrierungsthema für die Validierung und blockiert Design A nicht, muss aber als Grenze stehen.

---

## 1 Kennzahlen der Prüfläufe (Mittel über 3 Seeds, Stadt)

| Zelle | Y1 | Y1 G1 | Y3 (h) | Y4 (h) | Innen 72 h | ohne Leitung 72 h | max. ohne Wasser | K max Leuchtturm | gewarnt | kennt LT |
|---|---|---|---|---|---|---|---|---|---|---|
| R0 | 12,0 % | 16,2 % | 16,3 | 13,9 | 11,7 °C | 15 % | 3,9 % | 0,77 | 99,9 % | 98,9 % |
| K1+S | 20,8 % | 29,9 % | 16,4 | 22,0 | 8,7 °C | 39 % | 5,7 % | 0,77 | 99,9 % | 98,9 % |
| K2+S | 21,0 % | 29,9 % | 16,4 | 23,2 | 7,8 °C | 47 % | 6,7 % | 0,77 | | |
| K1 ohne S | 20,4 % | 29,1 % | 16,4 | 22,0 | 8,7 °C | 15 % | 3,9 % | 0,77 | | |
| A1 | 13,8 % | 18,5 % | 17,7 | 14,0 | | 80 % | 24 % | 0,77 | | |
| A1+K1+S | 23,6 % | 32,1 % | 17,8 | 22,0 | | 86 % | 25 % | 0,77 | | |
| F1 | 12,0 % | 16,3 % | 16,4 | 14,0 | | | | **8,6** | | |
| F1+K2+S | 21,0 % | 30,2 % | 16,5 | 23,2 | | | | 8,6 | | |
| M1 | 12,4 % | 17,1 % | 16,3 | 14,0 | | | | 0,70 | 99,7 % | 98,1 % |
| W1 | 12,6 % | 17,0 % | 15,9 | 13,9 | | | | 0,91 | | |
| H1 | 12,3 % | 17,6 % | **21,4** | 13,9 | | | | 0,79 | | |
| N1 | 12,4 % | 17,4 % | 16,6 | 13,9 | | | | 0,77 | | |
| alle Stressoren | 26,3 % | 37,0 % | 21,7 | 23,1 | 7,9 °C | 87 % | 29 % | 6,3 | 99,6 % | 97,8 % |
| R0 ohne Hilfe und Nachsehen | 13,6 % | 22,0 % | 17,5 | 14,0 | | | | | | |
| R0 Hilfe 0,8/Tag | 9,0 % | 12,8 % | 14,5 | 13,9 | | | | | | |
| R0 keine Warnung | **59,6 %** | 71,5 % | 13,6 | 14,0 | | | | 0,02 | 0 % | 23,9 % |
| R0 BBK 100 % | 0 % | 0 % | 2,6 | 12,8 | | | 0 % | 0,81 | | |

Weitere Werte R0: 2.112 Akutfälle und 321 Rettungsdienst-Einsätze in 72 h, 7 verpasste Dialysen, 15 % abgereist, 58 % mit leerem Handy-Akku, Mobilfunk am Ende bei 41 %, höchstens 48 Personen gleichzeitig in Wärmestuben (nie jemand abgewiesen).

**Compound-Hinweis (3 Seeds, nur Richtung):** Die Summe der Einzeleffekte gegenüber R0 sagt für „alle Stressoren“ etwa 24,3 % voraus, gerechnet wurden 26,3 %. Kälte × Wasser allein ist schon leicht überadditiv (23,6 % statt 22,6 %). Das ist das erste Mal, dass das Modell eine Aufschaukelung zeigt. Sie entsteht genau über die Kopplung Kälte → Leitungsfrost → Wasser, die in V1 fehlte. Design A wird das sauber zeigen.

---

## 2 Ketten mit Ampel

🟢 läuft durch und Größenordnung plausibel · 🟡 läuft durch, Größe oder Schwelle fraglich · 🔴 läuft durch, aber unplausibel oder Messung verzerrt

| # | Kette (Ursache → Kennzahl) | Ampel | Befund |
|---|---|---|---|
| K1 | Stromausfall → Notstrom/Diesel → Läden, Apotheken → Versorgung (Y3) | 🟢 | wie V1 geprüft; Läden fast zu (Kritikalität Supermarkt bis 49), Lager bleibt in geschlossenen Läden liegen (31.000 von Anfang an) |
| K2 | Mobilfunk-Kurve → Warnung, Notruf, Kartenzahlung | 🟢 | M1 senkt Netz von 41 % auf 24 % nach 72 h, mehr Akkus leer, Y1 +0,4 pp |
| K3 | Warnung → Empfang → PADM → „kennt Leuchtturm“ → Zielwahl | 🔴 | 99,9 % gewarnt, 98,9 % kennen den Leuchtturm. In Berlin 2026 erreichten Lautsprecherwagen nur „einen Teil“ (Annahmen-Register). Netz-Warnung im Haus und über Nachbarn verstärkt das in V2 noch. Wirkt auf Y1 (Info-Mangel) und auf M1/M8–M10 der Validierung |
| K4 | Netz-Hinweisreiz → Losgehen → Herde (H) | 🟢 | H1: Y3 +5,1 h, Kritikalität Supermarkt 81 statt 49; komplexe Ansteckung und Faktor ×2 vertragen sich (L9) |
| K5 | Bedürftig → Nachbarschaftshilfe (ein Helfer, Abzug, Budget) → Essen/Wasser | 🟢 Logik / 🟡 Größe | Massenerhaltung im Code geprüft. Spanne 0 → 0,8 je Tag ändert Y1 von 13,6 % auf 9,0 %, in G1 von 22 % auf 12,8 %. Größe ist Annahme, gehört in Design B |
| K6 | Ältere allein → Nachsehen → Notruf/Hilfe-Meldung | 🟢 / 🟡 | trägt den größten Teil des G1-Effekts; Rate Annahme |
| K7 | Ambulant Gepflegte → Pflegedienst (Kapazität, Sprit) → Notruf/Meldung | 🟢 | kein Vorrat mehr aus dem Nichts |
| K8 | Akutfall → Notruf (Netz/Leuchtturm/Nachsehen/Heim) → RTW mit Fahrzeit → Klinik | 🟢 Logik / 🟡 Rate | 1 % je Person und Tag ergibt 2.112 Fälle in 72 h (3,8 % der Stadt), davon rund 500 schwer. Normal wären rund 75 Rettungseinsätze in 72 h (0,16 je Ew. und Jahr laut `szenario.json`). Schwere Fälle also etwa 7-mal so häufig wie normal. Die Begründung („3 % Arztkontakte je Tag“) mischt Routinebesuche hinein. Für einen Blackout ist eine Erhöhung plausibel, das 7-Fache braucht eine Quelle |
| K9 | Schwerer Fall ohne Netz → Leuchtturm → Notruf | 🟡 | Der Notruf wird erst gesetzt, wenn die Person **bedient** ist. Es gibt keine Vorrangregel: Schwere Fälle stehen in derselben Schlange wie Infosuchende und Handy-Lader. In F1 (K = 8,6) heißt das stundenlanges Warten mit Notfall. Genau diesen Pfad soll Faktor F prüfen |
| K10 | Offene Einsätze → gebundene Feuerwehr → Leuchtturm-Kapazität | 🟢 Logik / Trennschärfe fehlt | Rückkopplung korrekt; ohne F1 bleibt der Leuchtturm unter K = 1, die Kopplung wirkt nicht |
| K11 | Kälte → Innentemperatur → Kältegrad → Mangel „ausgekühlt“ | 🟡 | R0 schon 11,7 °C nach 72 h und 65 % unter 12 °C bei 3/0 °C außen; K2 nur 0,8 °C kälter als K1. Der Mangel ist binär ab 12 °C und bei 83 % schon in K1 erreicht → **Sättigung**, K2 ändert Y1 nicht |
| K12 | Kälte → Leitungsfrost → kein Leitungswasser | 🟡 | Mit Schwelle 6 °C **Raumtemperatur** verlieren in K1+S 39 % das Leitungswasser (ohne S 15 %). Leitungen frieren bei Wassertemperatur unter 0 °C, in Außenwänden, Kellern und unbeheizten Räumen, nicht bei 6 °C Raumluft. Die Schwelle wurde angehoben, damit der Mechanismus greift. Besser an Außentemperatur und Lage koppeln; Schwelle in Design B |
| K13 | Wasserausfall (A) → Wasservorrat → Hilfe/Leuchtturm/Supermarkt | 🟢 | A1: 80 % ohne Leitung, höchstens 24 % ganz ohne Wasser (Median-Vorrat 1,5 Tage), Y1 +1,8 pp |
| K14 | Kälte (S) → mehr Akutfälle bei Pflegebedürftigen | 🟢 | G2 offene Akutfälle am Ende 28 je 1.000 mit S, 9 ohne S |
| K15 | Pflegeheim → Heimlager, kein Losgehen, Notruf übers Personal | 🟢 | Heimlager 7 Tage reicht über 72 h, Definitionseffekt in Y4 benannt |
| K16 | Dialyse fällig → ohne Auto → Akutfall | 🟢 | 7 verpasste Sitzungen in 72 h; als eigene Kennzahl berichtet |
| K17 | Bargeld → Kauf | 🟢 | rund 4.900 Kaufversuche ohne Geld, 0 bei BBK 100 % |
| K18 | Abreise nur mit Verwandten außerhalb, je Haushalt | 🟢 | 15 % (Texas-Muster 10–25 %) |
| K19 | Messung: Y1 aus vier Mängeln, Y4 aus Kälte + Gesundheit | 🔴 für Design A | Y1 hängt im Extremfall fast nur am Info-Mangel (X1: 60 %) und ist für Kälte gesättigt; Y4 ist praktisch eine Kältekennzahl (R0 13,9 h, BBK 100 % immer noch 12,8 h). Die Zähler für Hilfe, Nachsehen und Pflegedienst (`netz_zaehler`) werden gezählt, aber nicht ausgegeben: Man sieht nicht, wie oft geholfen wurde |

**Massenerhaltung (Code gelesen):** Hilfe gibt Essen und Wasser getrennt und zieht beides beim Helfer ab; Nachsehen und Pflegedienst erzeugen nichts mehr; Heimlager endlich (7 Tage); Läden mit Lager. Rest: Der Abzug beim Helfer wird auf alle Mitglieder verteilt und bei 0 gekappt, dabei kann etwas Essen entstehen (P3, siehe `gegencheck_2b.md`).

---

## 3 Plausibilität der Größenordnungen

| Größe | Modell (R0) | Vergleich | Ampel |
|---|---|---|---|
| Innentemperatur nach 72 h | 11,7 °C | keine geprüfte Vergleichszahl (zu prüfen) | 🟡 eher kühl |
| Abgereist | 15 % | Texas 2021: 18 % (Muster M3) | 🟢 |
| Gewarnt / kennt Leuchtturm | 99,9 % / 98,9 % | Warntag-Obergrenze 95 %; Berlin „nur ein Teil“ | 🔴 |
| Leuchtturm-Nutzung | 3.020 Bedienungen | Berlin 2025 (Kalibrierziel) gelb, etwa 3× zu hoch | 🟡 |
| Akutfälle / RTW | 3,8 % der Stadt / 321 Einsätze | normal etwa 75 Einsätze in 72 h | 🟡 |
| Wärmestube | max. 48 gleichzeitig, 0 abgewiesen | Köpenick/Texas: kaum genutzt (M2, M4 grün) | 🟢 |
| Wasser ohne Leitung | 15 % nach 72 h | Köpenick/Berlin stabil, Spanien M6 grün | 🟢 |
| Leitungsfrost (K1+S) | 39 % ohne Leitung | Texas: Rohrbrüche verbreitet, aber bei Außentemperaturen weit unter 0 °C und schlecht gedämmten Häusern | 🟡 |
| Handy-Akku leer | 58 % | ohne Strom nach 3 Tagen plausibel | 🟢 |
| Verpasste Dialysen | 7 | keine Vergleichszahl | 🟢 Logik |

---

## 4 Vergessen

Abgeglichen mit `kritis_karte_compound.md` (G1–G16), `szenario_design_v2.md` (Faktoren, Maße 4.4, Modul B), `paket_v2.md` (1.5, 5.1 L1–L14) und `annahmen_register.md`.

**Echte Lücken (sollten vor oder mit Design A geklärt sein):**
1. **Vorrang für Notfälle am Leuchtturm** (K9). Nirgends geplant, aber Voraussetzung dafür, dass Faktor F etwas Sinnvolles misst.
2. **Definition von Y1 für Kälte und Information** (K11, K19). `szenario_design_v2.md` 4.4 legt vier binäre Mängel fest; die Sättigung bei Kälte und die Dominanz des Info-Mangels hat keiner der Pläne vorhergesehen.
3. **Ausgabe der Netz-Zähler** (Hilfen, Besuche, Pflege verpasst) je Lauf. Ohne sie lässt sich weder die Hilfe-Annahme später kalibrieren noch im Bericht zeigen, wie viel Hilfe floss.

**Bekannt offen, als Grenze berichten:**
4. G6 Abwasser (Stockwerk-/Keller-Merkmal fehlt).
5. Kartenebenen ohne Modellwirkung als „nur Orientierung“ kennzeichnen (Paket 1.5 K; nicht geprüft, Thread F).
6. L4 Randeffekt der Masten (Standorte außerhalb fehlen).
7. L7 keine Zielgröße für Berlin 2026.
8. Tagesbevölkerung, Kita und Schule (Gesamtcheck).
9. Keine Kennzahl für Todesfälle oder Unterkühlung als Folge; Y5 zählt nur offene Akutfälle.
10. Annahmen-Register: V2-Einträge (Netz, Hilfe, KRITIS, Winter) fehlen noch (Thread E).

**Geplant und umgesetzt (zur Kontrolle):** G1 Kliniken, G2 Heime, G3 Pflegedienst/Gerät, G4 Feuerwehr, G5 Dialyse, Winter S, Faktoren K/W/H/F/N/M/A/S, Maße Y1–Y5 mit Verteilung, Gruppen G1–G4 (L1 Pflegebedarf korrigiert), Masten EMF mit Redundanz und Voronoi (L2, L3), Faktor F und S getrennt (L8), Herde unter komplexer Ansteckung (L9), Heimbewohner (L14).

**Faktoren mit wenig Trennschärfe in Design A** (kein Fehler, aber vorher wissen):
- **F** wirkt nur über den Leuchtturm; ohne Vorrangregel bleibt Y1 gleich (F1: 12,0 %).
- **N** (Budget halbiert) ändert Y1 um +0,4 pp, weil das Budget seit der Korrektur selten bindet.
- **K Stufe 2** ändert Y1 nicht (Sättigung).

---

## 5 Empfehlung vor der Präregistrierung

1. **Y1 schärfen.**
   - Kälte zweistufig in den Mangel nehmen: „ausgekühlt“ ab Kältegrad 2 (unter 8 °C) oder Y1 zusätzlich mit gewichteten Mängeln (Y2) als ko-primäres Maß.
   - „Ohne Information“ enger fassen: „nicht gewarnt und kennt keine Anlaufstelle“.
   - Y1 ohne Info-Mangel als vorab festgelegte Sensitivität mitrechnen. Sonst misst der Faktor W in Y1 vor allem die Definition.
2. **Vorrang für schwere Fälle am Leuchtturm** (Notruf beim Eintreffen, nicht erst nach Bedienung). Kleiner Eingriff, macht Faktor F prüfbar.
3. **Netz-Zähler ausgeben** (Hilfen, Besuche, verpasste Pflegebesuche) in der Gruppentabelle oder als eigene Spalten.
4. **In Design B:** Hilfe- und Nachsehrate, `n_isoliert`, Leitungsfrost-Schwelle (2–8 °C, besser an Außentemperatur gekoppelt), Akutrate (0,3–1 % je Tag), Kopplungsstärken der Winter-Kopplungen.
5. **Als Grenze:** Informationskette zu schnell (K3), Akutrate über Normalbedarf, Leitungsfrost über Raumtemperatur.

Mit 1 und 2 ist Design A aus meiner Sicht logisch freigegeben. 3–5 können parallel laufen.

---

## Nachprüfung Paket 2c (Commits ecc0b39 und c6392e1, 20.12.2026)

Gelesen: Diff von `abm.py`, `v2_basis` in `szenario.json`, `AENDERUNGEN_C.md` Abschnitt „Paket 2c“. Gerechnet: 17 Zellen × 4 Seeds mit der neuen V2-Basis, dazu eine Probe mit einem Zähler für blockierte Abreisen und eine Probe mit einer Korrektur. Beide Proben liefen auf Kopien von `abm.py` im eigenen Ordner, das Projekt blieb unverändert (Skripte `/private/tmp/claude-501/s/921468210746/scratchpad/r5/lauf.py`, `lauf_fix.py`).

### Umsetzung der Empfehlungen

| Punkt | Umgesetzt | Prüfung |
|---|---|---|
| Y1 Kälte ab Grad 2 (< 8 °C) | ja | 🟢 Die Kältestufen trennen jetzt: R0 1,8 %, K1+S 8,7 %, K2+S 10,7 % (4 Seeds; C: 8,7 gegen 10,7 mit 6 Seeds) |
| Info-Mangel „nicht gewarnt und kennt keine Anlaufstelle“, dazu Y1_ohne_info | ja | 🟢 In allen Zellen von Design A liegt Y1_ohne_info höchstens 0,3 pp unter Y1. Nur im Extremfall ohne Warnung dominiert der Info-Mangel noch (Y1 25 %, ohne Info 1,8 %), aber dieser Fall ist keine Zelle von Design A |
| Y2 ko-primär | vorgeschlagen | 🟢 nötig, denn Y1 ist jetzt fast nur ein Kältemaß. W ändert Y1 um +0,2 pp, Y2 aber um +6,4 h. H ändert Y2 um +4,7 h, A um +1,4 h |
| Notruf-Vorrang am Leuchtturm | ja | 🟢 Logik stimmt. Die Wirkung bleibt null (F1 mit und ohne Vorrang gleich), weil schwere Fälle fast nie bis zum Leuchtturm kommen. Dass der Notruf fast immer über Handy, Nachsehen oder Heim läuft, ist selbst eine Modellannahme. Sie hängt an `hat_netz` am Wohnort und an der Annahme, dass 112 über jedes laufende Netz geht. In der Bevölkerung sind am Tiefpunkt aber nur 17 % im Netz. Das heißt, Notrufe laufen vor allem in den Stunden mit Netz, und die übrigen Fälle warten. Den Wert `notruf_wartet` (höchstens 4–6 gleichzeitig) halte ich für plausibel |
| Leitungsfrost an Außenfrost gekoppelt (Frostsumme) | ja | 🟡 Der Mechanismus ist besser, die Größe aber nicht kleiner geworden. Weil die Schwelle in `v2_basis` auf 8 °C steigt, verlieren in K1+S jetzt 56 % das Leitungswasser (2b: 39 %), in K2+S 65 %. Für gedämmte Wohnungen im Rheinland nach 1,5 Frosttagen ist das hoch. Spanne 4–10 °C in Design B ist richtig. Im Bericht sollte stehen, dass es eine Obergrenze ist |
| Netz-Zähler | ja | 🟢 R0 in 72 h: 4.631 Hilfen, 3.595 Besuche beim Nachsehen, 1.775 Pflegebesuche, 16.972 Warnungen über das Netz. Plausibel und reagiert richtig: Hilfe 0 → 381 (nur dringende), keine Warnung → 0 Warnungen übers Netz |
| Tank-Modul | ja | 🟡/🔴 siehe unten |
| Festnetz mit USV | ja (Standard 0) | 🟢 |
| Informationstempo und Akutrate nicht verändert | richtig so | 🟢 Grenze, Spannen in Design B |

### Neue Befunde

**T1 Blockierte Abreise steht in einer Schlange, die niemand bedient (🔴 Logik, 🟢 Größe).** Wer abreisen will, zu wenig Sprit hat und die Tankstelle geschlossen findet, wird aus `will_abreisen` genommen, bleibt aber in `neu_in_schlange` mit dem Ziel „Gebiet verlassen“. Dieses Ziel hat keine Kapazität. Die Person wartet bis zur Geduldsgrenze und zählt in dieser Zeit als **unversorgt und draußen**, danach entscheidet sie neu und steht wieder an. In R0 sind das bis zu 500 Personen gleichzeitig und 12.354 Personenstunden in 72 h. Die Probe mit Korrektur (Blockierte bleiben zu Hause) zeigt, dass die Wirkung auf die Maße klein ist: Y2 −0,08 h, Y3 −0,06 h, Y1 ±0. Trotzdem sollte die Korrektur vor Design A rein, weil ein Ingenieur genau so eine Schlange beim Lesen findet. Die Korrektur ist eine Zeile: Blockierte nicht in die Schlange stellen, sondern wie „Abwarten“ behandeln (`neu_in_schlange &= ~(ziel == i_abreise)` bzw. Ziel zurücksetzen).

**T2 Die Tankstelle ist fast nie offen.** In allen Zellen werden genau 420 Tankvorgänge in 72 h bedient. Die Abreise fällt deshalb von 15 % auf 9 %, und das Muster M3 aus Texas (18 %) wird verfehlt. Das ist eine Folge der V1-Annahme „Tankstellen ohne Notstrom“ (Annahmen-Register: Tankstellen 🔴) zusammen mit 40 % Haushalten ohne genug Sprit. Wer sich in Deutschland mit halbem Tank auf 50–100 km zu Verwandten macht, braucht meist nicht zu tanken. Ich würde `tank_genug_anteil` eher bei 0,75–0,85 sehen (zu prüfen, z. B. ADAC oder Mobilitätsstudie), die Spanne 0,4–0,8 in Design B ist aber ok. **Nicht an M3 nachstellen**, das hat C richtig entschieden.

**T3 Der Pflegedienst reagiert auf keinen Faktor.** In allen 17 Zellen gibt es 1.775 Besuche und 0 verpasste. Die Kapazität ist an die Klientenzahl gebunden, nicht an Kälte, Mobilfunk, Feuerwehr oder Sprit über die feste 48-h-Grenze hinaus. Verpasste Besuche können erst 24 h nach Fälligkeit zählen und damit frühestens in der letzten Stunde. Das ist keine Fehlfunktion, aber in 72 h kann G3 aus `kritis_karte_compound.md` (ambulant Gepflegte) so keinen Compound-Effekt zeigen. Als Grenze nennen.

**T4 Faktor F ist in Design A ein Nullfaktor.** Leuchtturm-Kritikalität 8,7, aber alle Maße gleich. Optionen: (a) F behalten und den Nullbefund präregistrieren („Kapazität des Leuchtturms ist für die Bevölkerung nicht der Engpass“); das ist für die Stadtplanung eine echte Aussage. (b) F aus Design A nehmen, dann halbiert sich die Rechenzeit (192 statt 384 Zellen). Ich empfehle (a), weil der Lauf nur etwa 1 h kostet und das Ergebnis die Leuchtturm-Planung betrifft.

**T5 Compound in Y1 und Y2 verschieden.** A × K × S ist in Y1 leicht überadditiv (9,9 % gegen additiv 9,0 %), in Y2 additiv (27,8 gegen 27,9 h). Das ist kein Fehler, aber es bestätigt, dass die Interaktionsmaße je Maß präregistriert werden müssen (`szenario_design_v2.md` 2.4).

### Urteil

**Design A kann nach der Präregistrierung starten, wenn T1 (eine Zeile) korrigiert ist.** Die Ketten laufen, die Maße trennen jetzt, die Messung ist nicht mehr vom Info-Mangel beherrscht. Folgendes gehört in die Präregistrierung:
1. Y1 und Y2 ko-primär, Y1_ohne_info als Sensitivität, Interaktion je Maß (additiv und multiplikativ).
2. Erwartete Nullbefunde benennen: F (Leuchtturm-Kapazität), N (Hilfebudget bindet selten), Pflegedienst ohne Kopplung.
3. Grenzen: Informationstempo, Akutrate, Leitungsfrost als Obergrenze, Abreise 9 % unter M3, Tankstellen ohne Notstrom.
4. Design B: `tank_genug_anteil`, Frost-Schwelle, Hilfe- und Nachsehrate, `n_isoliert`, Akutrate, Winter-Stärken.

---

## Nachprüfung Paket 2d (Commit 13b2a9d, 20.12.2026): Rettungsdienst, Feuerwehr, Pflegedienst

Gelesen: Diff von `abm.py`, `v2_basis` und Faktor F in `szenario.json`, `AENDERUNGEN_C.md` Abschnitt 2d. Gerechnet: 14 Zellen × 4 Seeds mit der V2-Basis inkl. 2d, dazu ein Stundenverlauf (Skript `/private/tmp/claude-501/s/921468210746/scratchpad/r5/lauf2d.py`, Ergebnisse `r2d.csv`, `g2d.csv`). Nichts im Projekt geändert außer diesem Nachtrag.

### Bilanzen und Plausibilität

| Prüfung | Ergebnis | Ampel |
|---|---|---|
| Notfallmenge | Erwartet aus der Grundrate: 56.060 × 88,3/1.000/Jahr × 2 × 72 h ≈ 81, bei 9 % Abreise ≈ 75, dazu 40 Geräte-Notfälle ≈ 115. Gerechnet: 108 Einsätze plus offene Fälle. Bilanz stimmt | 🟢 |
| RTW-Auslastung R0 | 108 Einsätze in 72 h bei 4–6 Fahrzeugen. Das sind grob 150 Fahrzeugstunden von etwa 400, also Auslastung um 40 %. Mittlere Wartezeit 1,0 h | 🟢 Bilanz / 🟡 Wartezeit, siehe R1 |
| RTW knapp (2/2) | Wartezeit 14 h, Y5c Stadt 15,6 → 41,4, G2 30,8 → 78,8 | 🟢 Richtung und Größe plausibel |
| Notfallfaktor 4 | Einsätze 108 → 170, Y5c 15,6 → 27,6 | 🟢 |
| Mobilfunk M1 | weniger Notrufe (96 Einsätze, Wartezeit 0,4 h), dafür Y5c 15,6 → 27,1 und bis zu 37 schwere Fälle gleichzeitig ohne Notruf | 🟢 genau die Kette Netz → Notruf → Hilfe |
| Kälte K1+S | Brand/CO 37,7 → 44,2, Pflege bringt 115 statt 69 Ausgekühlte in die Wärmestube, Y5c G2 30,8 → 58,6 | 🟢 |
| Feuerwehr nur 3 Kräfte je 2.500 | Leuchtturm-Faktor nach 24 h 0,10, Kritikalität 1,38, Y1/Y2/Y5c unverändert | 🟢 Logik, siehe F unten |
| BBK 100 % | Y5c 6,5, keine Medikamentenlieferung nötig (0) | 🟢 |
| Pflegedienst | 1.029 Besuche (2c: 1.775), 241 Klienten mit verspätetem Besuch, M1 286, alle Stressoren 276 | 🟢 reagiert jetzt auf Mobilfunk und Kälte |

### Befunde

**R1 Alle Geräte-Notfälle kommen in derselben Stunde (🔴 Logik).** Jeder Geräte-Akku hält genau `geraet_akku_stunden` = 8 h. Im Stundenverlauf (Seed 0) werden alle 39 Geräte-Notfälle in Stunde 9 ausgelöst, die RTW-Schlange springt dort von 0 auf 18. Daraus entstehen fast die ganze mittlere Wartezeit von 1 h und der Höchstwert `rd_wartend_max` 21. Die Zahl ist in allen 14 Zellen gleich (40,25), auch bei M1, bei allen Stressoren und bei BBK 100 %. Kein Faktor und auch nicht der Pflegedienst (Akkutausch) kann sie ändern, weil vor Stunde 9 kaum Besuche möglich sind. Das erklärt auch, warum das Modell über dem Berlin-Muster liegt (40 gegen etwa 15–22): In Berlin verteilten sich die O₂-Einsätze über 104 h. **Vorschlag:** Akkulaufzeit je Gerät streuen (z. B. 4–24 h, gleichverteilt oder nach Gerätetyp) und einen Anteil mit Ersatzakku oder Sauerstoffflasche annehmen. Das ist keine Kalibrierung an M-Muster, sondern eine Korrektur eines synchronen Artefakts. Danach den Wert gegen Berlin nur vergleichen.

**R2 Faktor F wirkt in seiner jetzigen Definition gegen sich selbst (🔴 Definition).** F1 setzt drei Dinge zugleich: Leuchtturm-Kapazität 3,25 (1 Kraft) ohne Aufstockung, Pool 7 Kräfte mit 30 % betroffen und `feuerwehr_bindung` 1,0. Mit `fw_pool` ist `feuerwehr_bindung` tot (`feuerwehr_faktor` gibt sofort `_lt_faktor` zurück). Weil das Soll in F1 nur noch 1 Kraft ist, deckt der knappe Pool es immer: Der Leuchtturm-Faktor ist in F1 **1,0**, in F0 dagegen 0,50 nach 24 h. In F0 läuft der Leuchtturm also schon mit halber Besetzung (289 Anliegen je Stunde), in F1 mit voller Besetzung von 1 Kraft (73). Für die Notrufannahme (Ziehung mit dem Leuchtturm-Faktor) ist F1 dadurch sogar **besser** als F0. Der Pool selbst bindet in F1 nie, auch die Heime bekommen immer Notstrom.

**Vorschlag für F:** F0 = Pool Standard (11 Kräfte, 20 % betroffen), Kapazität wie R0 mit Aufstockung. F1 = nur die Pool-Parameter am unteren Ende (7 Kräfte, 30 % betroffen, optional Alarmierung 3 h), Kapazität und Aufstockung **wie F0**, `feuerwehr_bindung` streichen. Dann wirkt F über einen einzigen Mechanismus. Geprüft als `F1_nurPool`: Leuchtturm-Faktor nach 24 h 0,25, Kapazität 147 statt 289, Kritikalität 0,65 (K2+S 1,02). Auf Y1, Y2 und Y5c wirkt auch das nicht messbar (Stadt Y5c 16,0 gegen 15,6). F bleibt also ein Faktor mit erwartetem Nullbefund. Ich würde ihn trotzdem behalten und das präregistrieren, weil die Aussage „Die Besetzung des Leuchtturms ist bis etwa ein Viertel des Solls nicht der Engpass, der Engpass ist der Notruf ohne Netz“ für die Planung zählt. Wer Rechenzeit sparen will, kann F streichen und als Design-B-Parameter führen.

**R3 Heime: Zahl fest im Code (🟡).** `n_heime = 4 if im_heim.any() else 0` steht fest in `abm.py`. Notstrom bekommen alle Heimbewohner, auch Heime, die laut KRITIS-Annahme eigenen Notstrom haben. Der Notstrom fällt in keiner Zelle aus (`fw_heime_versorgt` immer 4, auch bei 3 Kräften je 2.500), weil 4 Kräfte stadtweit nur 0,18 je 2.500 Ew. sind. Zahl und Notstrom-Status aus den KRITIS-Daten lesen.

**R4 Wartezeit hat einen Stundensockel (🟡).** Notrufe, die später in derselben Stunde entstehen (Leuchtturm, Apotheke, Pflegebesuch), kommen erst in der nächsten Stunde an den RTW-Pool. Die mittlere Wartezeit ist dadurch nach unten bei etwa 0,5–1 h begrenzt. Für Vergleiche zwischen Zellen ist das egal, für eine absolute Aussage („Wartezeit 1 h“) nicht. Im Bericht als Auflösung der Stunden nennen.

**R5 Zwei Maße „verpasst“ und ein Messartefakt (🟡).** `netz_pflege_verpasst` (alter Zähler, Personenstunden) und `pflege_klienten_verpasst` (neu, Personen) stehen nebeneinander. Den alten Zähler umbenennen oder streichen. `pflege_ohne_kontakt_24h` (729) zählt auch P3-Klienten, die die Triage absichtlich nur alle 48 h besucht. Das Maß misst damit zum großen Teil die Triage-Regel und sollte P3 ausnehmen oder getrennt ausweisen.

**R6 Y5c streut in kleinen Gruppen stark (🟡 für Design A).** Standardabweichung über Seeds in R0: G1 12,1 bei Mittel 25,9; G2 16,2 bei 30,8; Stadt 1,7 bei 15,6. Bei 20 Läufen ist der MCSE in G1/G2 etwa 3–4, also über 10 % des Mittels. Für Gruppenvergleiche in Y5c braucht Design A entweder mehr Läufe in den Zellen, die Y5c tragen, oder Y5c wird nur gepoolt über Zellen (Haupteffekte) ausgewertet. Das gehört in die Präregistrierung (Laufzahl aus dem Pilot, `paket_v2.md` P9).

**R7 Klein:** Ein Geräte-Notfall gilt mit der RTW-Abholung als gelöst, die Person bleibt aber im Modell zu Hause mit leerem Gerät (kein erneuter Notfall, weil `geraet_gemeldet`). Akkutausch durch den Pflegedienst „über die Feuerwehr“ bindet keine Feuerwehrkraft. Beides als Vereinfachung nennen.

### Urteil

**Design A kann nach der Präregistrierung starten, wenn R1 und R2 vorher korrigiert sind.** R1 ist ein synchrones Artefakt, das die RTW-Wartezeit und das Berlin-Muster treibt. R2 ist die Definition eines Design-Faktors, also nach der Präregistrierung nicht mehr änderbar. R3–R5 sind klein und können mit R1/R2 in einem Durchgang erledigt werden. R6 legt die Laufzahl fest und gehört in die Präregistrierung. Die Ketten aus 2d (Notfall → Notruf → RTW-Pool → Klinik, Feuerwehr-Pool → Heime/Leuchtturm, Pflegedienst → Medikamente/Akku/Wärmestube) laufen sonst richtig, und ihre Mengen sind in sich stimmig.

---

## Abschlussprüfung der Fixes zu 2d (Commit c6e74cc, 20.12.2026)

Gelesen: Diff von `abm.py`, Faktor F in `szenario.json`, `kritis.json` (Pflegeheime). Gerechnet: 7 Zellen × 4 Seeds (Skript `/private/tmp/claude-501/s/921468210746/scratchpad/r5/lauf2e.py`).

| Fix | Ergebnis | Ampel |
|---|---|---|
| R1 Geräte-Akkus streuen | Die Notfälle setzen ab Stunde 6 ein, höchstens 3,75 je Stunde (vorher 39 in Stunde 9). Wartende Notrufe höchstens 3, mittlere Wartezeit 0,1 h. Die Zahl bleibt bei 40 je Lauf und ist in allen Zellen gleich (auch BBK 100 %), weil nichts im Modell einen leeren Geräte-Akku verhindert außer Leuchtturm und Pflegebesuch. Das Berlin-Muster wird weiter um etwa das Doppelte überschritten, das gehört als Grenze in den Bericht | 🟢 Fix sauber |
| R3 Heime aus `kritis.json` | Alle 4 Heime gelten als ohne Notstrom (Annahme), sie werden in fester Reihenfolge aus dem Pool-Rest versorgt, mit Ausfall 1 %/h und Diesel-Gatter | 🟢 Logik / 🟡 Diesel, siehe unten |
| R5 Zähler | alter Zähler mit `pflege_v3` weg, `ohne_kontakt_24h` ohne P3: 377 statt 729 | 🟢 |
| F neu (nur Personalpool) | F1: Leuchtturm-Faktor nach 24 h 0,25 statt 0,50, Kapazität 147 statt 289. Y1, Y2, Y4 gleich, Y5c im Rauschen | 🟢 so wie präregistriert (erwarteter Nullbefund) |

**Hinweis Diesel (🟡, blockiert nicht):** Das Diesel-Gatter verlangt nach 24 h Laufzeit eine **öffentliche** Tankstelle, die im Modell praktisch nie offen ist. Darum laufen die Aggregate in jeder Zelle nur von Stunde 12 bis 36. Ab Stunde 37 ist kein Heim mehr versorgt (`fw_heim_stunden` 88–92 von 240). Ohne Gatter wären es 175 Heim-Stunden. Auf die Maße wirkt das wenig (K1+S, G2: Y4 −0,4 h, Y5c im Rauschen). Es passt aber nicht zum Rettungsdienst, der eine eigene Reserve hat (80 % einsatzbereit). Außerdem betanken Feuerwehr und THW Aggregate in der Regel aus eigener Logistik oder über Behördentankstellen mit Notstrom (Annahmen-Register, Zeile Tankstellen; für Berlin 2026 zu prüfen). Vorschlag: Diesel über die BOS-Logistik laufen lassen (z. B. wie beim RTW ein Anteil, oder Nachschub kostet Kräfte aus dem Pool), oder im Bericht klar sagen: „Aggregate laufen ohne Nachschub höchstens 24 h“. Als Spanne in Design B gehört `fw_aggregat_diesel_h` mit „Nachschub ja/nein“.

**Klein:** Bewohner werden gleichmäßig auf die Heime verteilt, obwohl `kritis.json` die Platzzahlen hat (167, 106, 261, 49). Mit Gewichtung nach Plätzen wäre die Reihenfolge der Versorgung (feste Reihenfolge, das erste Heim zuerst) realistischer gewichtet.

**Urteil: Die Fixes sind sauber. Design A kann nach der Präregistrierung starten.** Die Diesel-Frage sollte vorher entschieden oder als Grenze in die Präregistrierung geschrieben werden. Sie ändert die Maße kaum, aber ein Leser fragt danach.
