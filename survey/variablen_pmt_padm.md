# Verbindliche Variablenliste: PMT vollständig + PADM

**Stand:** 17.12.2026 · Besitzer: Thread „Fragebogen und Codebook“ (`survey/`)
**Zweck:** Schnittstelle zwischen Fragebogen und Pipeline. `01_survey_simulieren.py`, `02_auswertung.py` und `abm.py` bauen auf **diesen Spaltennamen** auf. Änderungen an Namen nur nach Absprache.

**Alle Daten sind simuliert.** Diese Liste beschreibt, welche Spalten die echte Erhebung liefern würde und die Simulation deshalb erzeugen soll.

## Konventionen

- Likert-Items: ganze Zahlen **1–5** (1 = stimme überhaupt nicht zu … 5 = stimme voll und ganz zu), fehlend = leer (NaN). „weiß nicht“ (SoSci −9) → NaN.
- Ja/Nein: **0/1**, fehlend = NaN.
- Skalenwert = Mittelwert der Items, nur wenn mindestens 2 von 3 gültig sind (wie bisher). Zweier-Skalen: beide gültig.
- Alle bisherigen Spalten bleiben erhalten (Rückwärtskompatibilität), auch `warnung`, `schwere_c`, `selbstwirksamkeit_c`.
- Theorie-Kürzel: **PMT** = Protection Motivation Theory (Rogers 1975, 1983); **PADM** = Protective Action Decision Model (Lindell & Perry 2012).

---

## 1. `daten/personen.csv` (eine Zeile pro Person)

### 1a. Bisherige Spalten (unverändert)

| Spalte | Frage | Werte |
|---|---|---|
| `person` | CASE | 0, 1, … |
| `alter` | MA01 | Jahre |
| `kinder` | MA03 | 0/1 |
| `auto` | MA04 | 0/1 · PADM Förderer |
| `erfahrung` | MB01 | 0/1 |
| `vorrat_tage` | MB03 (sonst MB02), Kappung 21 | Tage |
| `medikamente` | MB04 | 0/1 |
| `heizung_ohne_strom` | MB06 (Wortlaut präzisiert) | 0/1 |
| `schwere_1..3` | SW01_01..03 | 1–5 |
| `selbstw_1..3` | SE01_01..03 | 1–5 |

Hinweis: Die Wortlaute von `schwere_2`, `schwere_3` und `selbstw_1..3` werden laut Methodik-Review präzisiert. Konstrukt und Spaltenname bleiben gleich.

### 1b. PMT – neue Item-Spalten (je 3 Items, 1–5)

| Spalten | Frage | Konstrukt | Prozess | Erwartete Richtung auf „losgehen“ (Simulation) |
|---|---|---|---|---|
| `verwund_1..3` | VU01_01..03 | wahrgenommene Verwundbarkeit (*vulnerability*) | Bedrohung | + (schwach) |
| `belohn_1..3` | BE01_01..03 | maladaptive Belohnungen / Vorteile des Nichtstuns (*rewards*) | Bedrohung (geht **negativ** in den Index) | − |
| `wirks_1..3` | RE01_01..03 | Handlungswirksamkeit (*response efficacy*) | Bewältigung | + |
| `kosten_1..3` | RC01_01..03 | Handlungskosten (*response costs*) | Bewältigung (geht **negativ** in den Index) | − |
| `furcht_1..3` | FU01_01..03 | Furcht/Angst (optional, Mediator zwischen Bedrohung und Reaktion) | – | über Bedrohung; erhöht maladaptive Reaktion bei niedriger Bewältigung |

### 1c. PADM – neue Spalten

| Spalten | Frage | Konstrukt (PADM-Stufe) | Werte |
|---|---|---|---|
| `kanal_app` | WK01_01 | Warnkanal verfügbar: Warn-App (NINA, KATWARN …) | 0/1 |
| `kanal_cb` | WK01_02 | Warnkanal: Cell Broadcast schon einmal erhalten | 0/1 |
| `kanal_radio` | WK01_03 | Warnkanal: hört regelmäßig Radio | 0/1 |
| `kanal_batterieradio` | WK01_04 (ersetzt MB05) | Warnkanal: Radio ohne Steckdose | 0/1 |
| `kanal_sirene` | WK01_05 | Warnkanal: Sirene an der Wohnung hörbar | 0/1 |
| `kanal_nachbarn` | WK01_06 | Warnkanal: Nachbarn würden informieren | 0/1 |
| `kanal_social` | WK01_07 | Warnkanal: soziale Medien | 0/1 |
| `beachten_1..3` | BA01_01..03 | Beachten von Warnungen (*attention*) | 1–5 |
| `verstehen_1..3` | VS01_01..03 | Verstehen von Warnungen (*comprehension*) | 1–5 |
| `vertrauen_behoerden_1`, `_2` | AK01_01, _02 | Wahrnehmung der Akteure: Behörden (1 = Vertrauenswürdigkeit, 2 = Expertise) | 1–5 |
| `vertrauen_hilfsorg_1`, `_2` | AK01_03, _04 | Feuerwehr/THW (Vertrauen, Expertise) | 1–5 |
| `vertrauen_medien_1`, `_2` | AK01_05, _06 | Medien (Vertrauen, Expertise) | 1–5 |
| `info_suche` | IS01_01 | Neigung, vor dem Handeln Informationen zu suchen (Item 1) | 1–5 |
| `info_suche_2`, `_3` | IS01_02, _03 | **neu (Review 2)**: weitere Items der Skala Informationssuche, angehängt ans Ende von personen.csv | 1–5 |
| `verantwortung_behoerden` | AK01_07 | **neu (Review 2)**: Schutzverantwortung der Behörden (PADM), angehängt ans Ende von personen.csv | 1–5 |
| `info_radio`, `info_internet`, `info_nachbarn`, `info_anlaufstelle`, `info_aushang` | IQ01_01..05 | Wo würde man Informationen suchen | je 0/1 |
| `mobil_eingeschraenkt` | MA09 (2 oder 3) | Hindernis: kann nicht ohne Mühe 1 km gehen und Einkäufe tragen | 0/1 |
| `bus` | MA10 | Förderer: nutzt regelmäßig Bus/Bahn | 0/1 |
| `pflege` | MA11 | Hindernis: Pflege-/Betreuungsverantwortung | 0/1 |
| `strom_geraet` | MB07 (aufgeteilt) | Abhängigkeit von Strom: medizinisches Gerät | 0/1 |
| `medikamente_kuehl` | MB08 (neu, aus MB07 abgetrennt) | Abhängigkeit: gekühlte Medikamente | 0/1 |

### 1d. Abgeleitete Spalten (berechnet `02_auswertung.py`, z. B. in `personen_skalen.csv`)

| Spalte | Berechnung |
|---|---|
| `schwere`, `verwund`, `belohn`, `wirks`, `selbstw`, `kosten`, `furcht`, `beachten`, `verstehen` | Mittelwert der Items |
| `vertrauen_behoerden`, `vertrauen_hilfsorg`, `vertrauen_medien` | Mittelwert der zwei Items |
| `bedrohung` | z(schwere) + z(verwund) − z(belohn), danach erneut standardisiert (gängige Vereinfachung, im Code dokumentieren) |
| `bewaeltigung` | z(wirks) + z(selbstw) − z(kosten), danach erneut standardisiert |
| `schwere_c`, `selbstwirksamkeit_c`, `alter_10` | wie bisher |

---

## 2. `daten/survey_long.csv` (eine Zeile pro Person × Vignette × Zeitraum, 15 Zeilen pro Person)

**Wichtige Änderung (Methodik-Review, Empfehlung 1):** Gefragt wird nicht mehr „in der Stunde nach Zeitpunkt t“, sondern „**in diesem Zeitraum**“. Die fünf Zeilen sind Intervalle. `stunde` bleibt das **Ende** des Intervalls (wie bisher 3/12/24/48/72), neu ist `intervall_h` (Länge).

| Spalte | Werte | Hinweis |
|---|---|---|
| `person`, `vignette` | wie bisher | `vignette` = 0, 1, 2 |
| `slot` | 1, 2, 3 | Position der Vignette (Reihenfolgeeffekte) |
| `typ` | 1–32 | gezogener Vignettentyp (VT01x0s) |
| `stunde` | 3, 12, 24, 48, 72 | Ende des Intervalls |
| `intervall_h` | 3, 9, 12, 24, 24 | Länge des Intervalls in Stunden |
| `warnkanal` | `keine`, `app`, `sirene`, `nachbar` | **neuer Vignettenfaktor** (PADM: Hinweisreiz/Quelle) |
| `warnung` | 0/1 | = 1, wenn `warnkanal` ≠ `keine` (Rückwärtskompatibilität) |
| `umwelt` | 0/1 | **neuer Vignettenfaktor** (PADM: Umweltreiz). Seit Review 2: 1 = Tankstelle und viele Geschäfte wegen des Ausfalls geschlossen; Dunkelheit gilt für alle. Im ABM gleich definieren. |
| `nachbarn` | 0, 0.25, 0.5, 0.75 | wie bisher (sozialer Hinweisreiz) |
| `handeln` | 0/1 | verlässt in diesem Intervall die Wohnung |
| `aktion` | `einkaufen`, `tanken`, `apotheke_arzt`, `anlaufstelle`, `gebiet_verlassen`, `anderes`, leer | `anderes` = neue Option „aus einem anderen Grund“ (für das MNL der Ziele ausschließen). Seit Review 2 nie `tanken` bei `auto = 0` (Option ausgeblendet). |

**Vorschlag für die Auswertung:** diskretes Hazardmodell mit cloglog-Link und Offset `log(intervall_h)`. Dann ist `exp(linearer Prädiktor)` die Rate pro Stunde, die `abm.py` direkt nutzen kann (bei konstanter Rate gilt P(Intervall) = 1 − exp(−λ · intervall_h)). Zufallseffekte: Person, möglichst auch Person × Vignette.

**Vignettenuniversum:** 4 (warnkanal) × 2 (umwelt) × 4 (nachbarn) = 32 Typen, jede Person 3 ohne Zurücklegen. Zuordnung:
`warnkanal = ["keine","app","sirene","nachbar"][(typ-1)//8]`, `umwelt = ((typ-1)//4) % 2`, `nachbarn = [0, .25, .5, .75][(typ-1) % 4]`.

## 3. `daten/survey_vignetten.csv` (neu, eine Zeile pro Person × Vignette, 3 pro Person)

| Spalte | Werte | Frage |
|---|---|---|
| `person`, `vignette`, `slot`, `typ`, `warnkanal`, `warnung`, `umwelt`, `nachbarn` | wie oben | |
| `reaktion` | `adaptiv`, `informieren`, `abwarten`, `maladaptiv` | RK0s: Gesamtreaktion in der Situation (PMT: adaptive vs. maladaptive Bewältigung; PADM: Informationssuche) |
| `reaktion_detail` | `horten`, `verdraengen`, leer | nur bei `maladaptiv`: Panik-/Mehrfachkauf vs. Verdrängen |

Antwortoptionen RK0s → Codes: 1 adaptiv · 2 informieren · 3 abwarten · 4 maladaptiv/horten · 5 maladaptiv/verdraengen.

## 4. `daten/compound.csv` (eine Zeile pro Person × Compound-Vignette, 2 pro Person; noch nicht in `02_auswertung.py`)

| Spalte | Werte | Frage |
|---|---|---|
| `person`, `slot` | | |
| `netz`, `kaelte` | 0/1 | VT02x0s |
| `handeln`, `aktion` | wie in `survey_long` | KH0s (gleiche Optionen wie Kern-Vignette, Zeitraum „in den nächsten 24 Stunden“) |
| `bedrohung_situativ` | 1–5 | KS0s |
| `warnweg` | `handy`, `radio`, `nachbarn`, `lautsprecher`, `gar_nicht` | KI0s (jetzt hypothetisch: „Angenommen, es kommt eine neue Warnung …“) |
| `notruf_ziel` | Codes 1–5 | KN0s (nur netz = 1) |
| `arzt_weg` | `persoenlich_sofort`, `persoenlich_spaeter`, `abwarten`, `anders` | KA0s (nur netz = 1, Wortlaut entschärft) |
| `vorrat_tage_situativ` | Tage | KT0s (**jetzt in allen vier Bedingungen**) |
| `waerme` | Codes 1–5 | KW0s (nur kaelte = 1) |

## 5. Weitere Personenspalten (nur Fragebogen/Codebook, für die Simulation **nicht nötig**)

`ernsthaft_start` (ZS01), `ernsthaft_ende` (ZE01), `ac01_korrekt`, `ac02_korrekt`, `einwilligung_gesundheit` (EI02), `geschlecht` (MA05), `bildung` (MA06, Destatis-Kategorien), `plz2` (MA07), `gebaeude` (MA08), `stockwerk` (MA12), `heizungsart` (MB09), Block A (AV01–AV05, AV07, AV08). `AV06` (`sichtbar_stunden`) entfällt im Fragebogen und soll künftig im Serious Game gemessen werden.

## 6. Vorschlag für neue Schlüssel in `daten/parameter.json`

Vorschlag, Thread C entscheidet. **Bitte die endgültigen Schlüssel an den Survey-Thread melden**, damit `survey/codebook_pruefen.py` sie den Fragen zuordnen kann (das Skript bricht sonst bei unbekannten Schlüsseln ab).

```
handeln.{bedrohung, bewaeltigung, bedrohung_x_bewaeltigung, vertrauen_behoerden,
         warnkanal_app, warnkanal_sirene, warnkanal_nachbar, umwelt,
         mobil_eingeschraenkt, pflege, strom_geraet}
reaktion.{informieren, abwarten, maladaptiv}.{Intercept, bedrohung, bewaeltigung,
         bedrohung_x_bewaeltigung, furcht, vertrauen_behoerden, info_suche}   # Basis: adaptiv
padm.empfang.{app, cb, radio, batterieradio, sirene, nachbarn, social}       # Anteile aus WK01
padm.beachten.{Intercept, vertrauen_behoerden}                              # aus BA01
padm.verstehen.{Intercept, vertrauen_behoerden}                             # aus VS01
padm.info_suche.{Intercept, ...}                                            # aus IS01 / RK = informieren
padm.info_quelle.{radio, internet, nachbarn, anlaufstelle, aushang}          # Anteile aus IQ01
```

## Nachtrag 17.12.2026: Teilnahmecode und echte Daten

- **SoSci:** interne Variable `TC01_01`, erzeugt per PHP auf der Seite mit SG02, angezeigt auf der Endseite. Format laut `game/teilnahmecode.py`: 6 Zeichen aus `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, Zeichen 6 = `A[(1·k1 + 3·k2 + 5·k3 + 7·k4 + 9·k5) mod 32]`.
- **Echte Befragte:** `survey/export_sosci.py` schreibt `survey/export/personen_echt.csv`. Die Spalten entsprechen genau `daten/personen.csv`, am Ende kommt **`teilnahmecode`** dazu. `person` beginnt bei 1.000.000. Fehlende Werte bleiben leere Felder; die Leser müssen sie behandeln, simulierte Daten haben keine.
- `teilnahmecode` ist eine Verknüpfungsvariable, kein Modellparameter.

## Nachtrag 17.12.2026: Vorsorge nach BBK-Checkliste und Review 3

Die Namen sind mit Paket C abgestimmt; C übernimmt sie 1:1. Die Spalten stehen in `daten/personen.csv` hinten, vor `info_suche_2/3`. `survey/export_sosci.py` erzeugt sie aus den SoSci-Daten.

| Spalte | Quelle | Werte | Bedeutung |
|---|---|---|---|
| `haushalt` | MA02_01 | 1–20 | Personen im Haushalt (Nenner für Wasser) |
| `wasser_liter` | VO01_01 | 0–500 | Liter Trinkwasser im Haus |
| `wasser_tage` | abgeleitet | 0–21 | `wasser_liter / (2 × haushalt)`, gekappt bei 21 (BBK: 2 Liter pro Person und Tag) |
| `bargeld` | VO02 | 1–4, sonst fehlend | unter 50 € / 50–150 € / 150–300 € / ab 300 € |
| `bargeld_euro` | abgeleitet | 25/100/225/400 | Klassenmitte; im ABM hat ein Agent Bargeld bei ≥ 40 € (`einkauf_euro`) |
| `vorsorge_licht` … `vorsorge_wasserbehaelter` | VO03_01–09 | 0/1 | Taschenlampe, Kerzen, Powerbank, Kocher, Decken, Hausapotheke, Notfall-Toilette, Telefonliste, Wasserbehälter |
| `medikamente_vorrat` | VO04 | 0/1, sonst fehlend | Vorrat der regelmäßigen Medikamente ≥ 7 Tage (nur mit EI02 und MB04 = ja) |
| `bbk_index` | abgeleitet | 0–1 | Mittel aus `min(wasser_tage/10,1)`, `min(vorrat_tage/10,1)` und dem Anteil vorhandener Ausstattung (9 VO03-Items + `kanal_batterieradio` + `kanal_app`, mindestens 6 beantwortet) |

- `vorrat_tage` meint ab jetzt nur Lebensmittel ohne Strom (MB02 fragt nicht mehr nach Trinkwasser).
- `bbk_index` ist ein formativer Index mit gesetzter Gleichgewichtung, keine Skala: kein Omega, keine CFA.
- Szenario „Alle Haushalte nach BBK“ (`bbk_vorsorge` in `abm.py`): `wasser_tage` und `vorrat_tage` mindestens 10.

**Vignettentexte nach Review 3** (stehen so auch im ABM):
- **Grundvignette:** Das Handynetz ist überlastet und fällt nach und nach aus. Geldautomaten funktionieren nicht, Kartenzahlung ist meist nicht möglich. Leitungswasser läuft noch.
- **Warnung:** gleicher Inhalt wie im Spiel, also Dauer plus „Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte“.
- **`umwelt`:**
  - 0 = einzelne Geschäfte mit Notstrom offen
  - 1 = geschlossen oder leer gekauft
- **Compound `netz`:**
  - 0 = Rumpfnetz, entspricht dem Grundszenario bei 24 h
  - 1 = gar kein Netz, entspricht `netzausfall_ab`
- **Compound-Text:** In vielen Wohnungen kommt kein Leitungswasser mehr.

**Quelle:** BBK, „Vorsorgen für Krisen und Katastrophen“ und „Checklisten zur Vorsorge“, Bonn, www.bbk.bund.de/vorsorge.
- Abgerufen am 17.12.2026.
- Auflage und Stand sind bibliografisch zu prüfen.

## Nachtrag 17.12.2026 (Kettenprüfung, Nachtrag 10 von C)

| Spalte | Quelle | Werte | Bedeutung |
|---|---|---|---|
| `kanal_autoradio` | WK01_08 | 0/1 | Zugang zu einem Auto mit Radio (B6). `kanal_batterieradio` (WK01_04) zählt das Autoradio nicht mehr. |
| `medikamente_vorrat` | VO04 | Tage: 1,5 / 4,5 / 10, ohne Dauermedikation 0 | Klassenmitten der Tagesklassen (B15); 10 für „7 Tage oder länger“ ist gesetzt |
| `akut_reaktion` | NF01 | anlaufstelle / wache / nachbarn / klinik_selbst / zuhause_warten | erste Reaktion auf einen Akutfall nachts ohne Netz (B16) |
| `kennt_anlaufstelle` | AS01 | 1 = weiß, wo; 0 = sonst | Kenntnis der Notfall-Anlaufstelle (K13); ersetzt die Näherung über `info_anlaufstelle` |
| `stockwerk` | MA12_01 | 0–60 | steht seit Nachtrag 8 in personen.csv (Wasser fällt ab `wasser_stockwerk_ab` zuerst aus) |

`kanal_autoradio`, `akut_reaktion` und `kennt_anlaufstelle` hängt export_sosci.py hinten an, solange 01 sie nicht erzeugt.
