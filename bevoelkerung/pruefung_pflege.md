# Prüfung „Pflegequote“ in der synthetischen Bevölkerung (18.12.2026)

Prüfauftrag aus der Koordination (nur lesen, nichts geändert). Befund dort: In Replikat 1
haben 87 von 3.349 Alleinlebenden ab 75 „Pflegebedarf“ (2,6 %).
(Die 3.349 enthalten 524 Bewohner von Gemeinschaftsunterkünften, weil `hh_groesse == 1` auch
für GU gilt; ohne GU sind es 80 von 2.825 Personen, also 2,8 %.)

## 1. Woher kommt die Variable?

**`pflege` ist KEIN Pflegebedarf.** Es ist Fragebogen-Item MA11: „Kümmern Sie sich regelmäßig
um eine pflege- oder hilfebedürftige Person (im Haushalt oder außerhalb)?“
(`survey/codebook.md`, Zeile 288). Das ist also Pflegeverantwortung, ein Hindernis im PADM.

- Ursprung: `01_survey_simulieren.py`, Zeile 240: `pflege = ja(np.full(N_PERSONEN, 0.12), R)`,
  also 12 % für alle, unabhängig vom Alter (eigene Annahme des Projekts).
- In der Synthese kommt sie über das Hot-Deck vom Personen-Spender: `bevoelkerung/merkmale.py`,
  Zeile 49 (`SPENDER_PERSON`). In `merkmale_annahmen.json` gibt es keine eigene Quote, nur die
  allgemeine Hot-Deck-Regel.
- Sie stammt **nicht** aus dem Campus-File.
- Im ABM wirkt sie an zwei Stellen. `abm.py`, etwa Zeile 1410: Wer `pflege == 1` hat, kann das
  Gebiet nicht verlassen. Dazu kommt der Koeffizient `handeln.pflege` = −0,3.
- Eine Variable für Pflege**bedarf** gibt es weder im ABM noch in der Synthese. Am nächsten kommt
  `mobil_eingeschraenkt` (MA09 ≥ 2), Formel aus 01: min(0,4; 0,02 + 0,006 · (Alter − 50)), in
  GU ab 65 0,6.

Zwei Fehler gibt es trotzdem:

- **`pflege` ist ab 80 Jahren immer 0** (alle 20 Replikate). Die Schicht 80+ der Spender hat nur
  21 simulierte Befragte (die Befragten sind höchstens 88 Jahre alt), und zufällig hat keiner von
  ihnen `pflege = 1`. Bei 75–79 Jahren liegt der Wert bei etwa 11 %.
- **`mobil_eingeschraenkt` liegt ab 80 Jahren deutlich unter dem Pflegebedarf** (siehe Tabelle).

## 2. Vergleich mit der Pflegestatistik

Quelle: Destatis, Statistischer Bericht „Pflegestatistik – Pflege im Rahmen der
Pflegeversicherung 2025, Deutschlandergebnisse“, erschienen 17.12.2026, Tabelle 22421-b02
(Jahresende 2025). Die Zahlen sind aus der xlsx-Datei gelesen:
https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Gesundheit/Pflege/Publikationen/Downloads-Pflege/statistischer-bericht-pflege-deutschlandergebnisse-5224001259005.xlsx?__blob=publicationFile&v=2
(verlinkt auf https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Gesundheit/Pflege/_inhalt.html).

Vergleichsgröße für Privathaushalte = zu Hause versorgte Pflegebedürftige / (Bevölkerung −
vollstationär versorgte Pflegebedürftige). Die Bevölkerung ist aus Anzahl und Pflegequote
zurückgerechnet.
**Annahme:** Die vollstationär Versorgten sind die Heimbevölkerung des Alters. Andere Bewohner
von Gemeinschaftsunterkünften in diesem Alter werden vernachlässigt.

Synthese: Mittel über 20 Replikate, Spanne in Klammern (Campus-File-Seed, Stand 17.12.2026).

| Alter | Destatis Pflegequote gesamt | Destatis: zu Hause / Privathaushalte | Destatis: Heimanteil der Bevölkerung | Synthese: GU-Anteil | Synthese `mobil_eingeschraenkt`: allein | nicht allein | GU | Synthese `pflege` (Pflegeverantwortung): allein / nicht allein / GU |
|---|---|---|---|---|---|---|---|---|
| 75–79 | 20,7 % | 19,0 % | 2,2 % | 2,6 % | 17,9 (16,4–20,4) | 18,2 (16,3–20,3) | 60,5 (47–72) | 11,3 / 11,6 / 11,1 |
| 80–84 | 38,0 % | 34,8 % | 5,0 % | 6,2 % | 21,3 (19,6–23,5) | 21,5 (19,9–23,2) | 60,8 (55–68) | 0 / 0 / 0 |
| 85–89 | 61,0 % | 56,5 % | 10,2 % | 12,2 % | 24,2 (20,5–27,3) | 23,6 (20,3–26,9) | 58,7 (51–63) | 0 / 0 / 0 |
| 90+ | 88,2 % | 84,5 % | 23,6 % | 24,1 % | 28,2 (24,2–32,5) | 27,1 (19,7–36,3) | 59,2 (52–65) | 0 / 0 / 0 |

Nach Geschlecht (Destatis 2025, Pflegequote gesamt): 75–79 Männer 18,1 %, Frauen 22,9 %;
80–84 31,3 / 42,9 %; 85–89 50,8 / 67,2 %; 90–94 77,0 / 89,7 %; 95+ 95,1 / 99,4 %.
Der Anteil zu Hause Versorgter liegt in Deutschland bei 87,4 %, in NRW bei 89,3 %
(IT.NRW, Pressemitteilung 340/26 vom 30.11.2026:
https://www.it.nrw/nrw-zahl-der-pflegebeduerftigen-2025-um-rund-15-auf-159-millionen-gestiegen-128942).
Für NRW stand dort eine Gesamtquote von 8,8 % (Deutschland 7,7 %). Werte für den
Rhein-Sieg-Kreis und NRW-Quoten nach Alter habe ich nicht gefunden (Kreistabelle als xlsx nicht
gelesen).

Was die Tabelle zeigt:

- **Der Heimanteil stimmt.** Der GU-Anteil der Synthese (aus dem Zensus-Rest geschätzt) liegt
  nahe am Heimanteil der Pflegestatistik. Das bestätigt die GU-Schätzung in 03.
- **Pflegebedarf in Privathaushalten fehlt als Merkmal.** Der Proxy `mobil_eingeschraenkt`
  liegt bei 75–79 Jahren ungefähr richtig (18 % gegenüber 19 %). Ab 80 ist er klar zu niedrig:
  21 % gegenüber 35 %, 24 % gegenüber 57 %, 28 % gegenüber 85 %.
  Allerdings misst die Pflegestatistik Leistungsbezug ab Pflegegrad 1 und nicht
  Mobilitätseinschränkung; die beiden Größen sind nur bedingt vergleichbar.
- Die Pflegestatistik weist alleinlebend und nicht alleinlebend nicht getrennt aus.
  Ein Vergleich dieser Untergruppen ist damit nicht möglich.
- Campus-File 2010: ef425 „Bezug von Leistungen nach den Pflegestufen 1–3“ beziehen 11,3 % der
  Personen ab 75 (alte Pflegestufen vor 2017, Selbstauskunft). Der Wert liegt deutlich unter
  2025, weil Pflegegrad 1 erst 2017 dazukam und die Zahl der Pflegebedürftigen seitdem stark
  gestiegen ist.

## 3. Korrekturvorschlag (nicht umgesetzt)

1. **Neues Merkmal `pflegebedarf` (0/1, optional Pflegegrad)** als bedingte Zuweisung **nach**
   der Synthese in `merkmale.py`, nicht als IPU-Rand. Ein IPU-Rand bräuchte Zielwerte je Zone,
   und die gibt es kleinräumig nicht. Pflegebedarf hängt nicht an der Haushaltsstruktur, die
   die IPU steuert.
   - Wahrscheinlichkeit nach Alter (5er-Gruppen) × Geschlecht × Wohnform aus Tabelle 22421-b02.
   - Privathaushalt: Quote „zu Hause / (Bevölkerung − vollstationär)“ nach Geschlecht.
   - GU ab 65: Anteil vollstationär / Heimbevölkerung, nahe 1.
   - Optional mit dem NRW-Niveau multipliziert (8,8 % / 7,7 %), wenn die Altersstruktur geprüft ist.
   - Quelle und Annahmen in `merkmale_annahmen.json`.
   - Alternative: ef425 aus dem Campus-File in den Seed übernehmen und dann wie oben auf 2025
     hochkalibrieren (Logit-Verschiebung je Altersgruppe). Vorteil: Die Verbindung zu
     Haushaltstyp und Familienstand bleibt erhalten. Nachteil: Pflegestufen-Definition von 2010.
2. **`pflege` (Pflegeverantwortung) reparieren.** Die 80+-Lücke entsteht durch die dünne
   Spender-Schicht. Vorschlag: im Haushalt mit einer Person mit Pflegebedarf erhält die Partnerin
   bzw. der Partner oder ein anderes erwachsenes Mitglied `pflege = 1`. Das passt dazu, dass laut
   Pflegestatistik 57 % allein durch Angehörige versorgt werden. Außerhalb solcher Haushalte gilt
   die Quote aus 01 (12 %, Annahme). Alternativ die Spender-Schichten 80+ mit 65–79 zusammenlegen.
3. **Folgen für andere Merkmale.**
   - `mobil_eingeschraenkt`, `medikamente` und `strom_geraet` sollten von `pflegebedarf`
     abhängen, z. B. P(mobil | Pflegebedarf) hoch. Die Quoten dafür fehlen noch und sind zu
     belegen, etwa mit Pflegegrad-Verteilungen.
   - `auto`: Pflegebedürftige Alleinlebende fahren kaum noch selbst. Die Kalibrierung auf 78 %
     der Haushalte sollte erhalten bleiben (Logit-Verschiebung wie bisher).
   - ABM: Pflegebedarf kommt dort bisher nicht vor. Thread C müsste entscheiden, ob er
     `mobil_eingeschraenkt` ersetzt oder ergänzt (z. B. als Hindernis beim Losgehen und als
     Bedarf an Hilfe bzw. an der Anlaufstelle).
4. **Version 2.** Im Plan (`report/v2_umsetzung_recherche.md`) stehen „Pflegekanten“ zwischen
   Pflegebedürftigen und ambulantem Dienst. Dafür braucht es genau dieses Merkmal; ohne
   Korrektur gäbe es ab 80 kaum Pflegebedürftige und keine Pflegenden. Eine präregistrierte
   Gruppenanalyse nach Pflegebedarf habe ich in `validierung/praeregistrierung_2026-12-17.md`
   nicht gefunden. Falls es sie in anderer Form gibt, muss das Merkmal VOR der Auswertung
   feststehen, und die Änderung gehört ins Änderungsprotokoll der Präregistrierung.
5. **Aufwand und Laufzeit.**
   - Code: etwa 1–2 h für merkmale.py, Annahmen, pruefen.py (neuer Prüfpunkt: Quote je
     Altersgruppe × Geschlecht × Wohnform innerhalb ±2 Prozentpunkte der Zielwerte) und
     04 (Validierungstabelle wie oben).
   - Laufzeit: Die Zuweisung ist vektorisiert und kostet unter 1 s je Replikat. Alle
     40 Replikate neu zu schreiben dauert wie bisher etwa 4–6 min.
   - Die Ersatzlauf-Ergebnisse des ABM verschieben sich nur, wenn abm.py das Merkmal nutzt.
