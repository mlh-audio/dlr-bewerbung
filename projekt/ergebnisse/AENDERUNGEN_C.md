# Änderungen aus Arbeitspaket C: Kipppunkte und Compound Events

Stand 17.12.2026. Diese Notiz ist für die README (Paket E) und die Web-Demo (Paket B) gedacht.
**Alle Daten sind simuliert.** Die Zahlen zeigen, wie die Methode funktioniert, nicht wie sich echte Menschen verhalten.

Der alte Stand von `abm.py`, `daten/parameter.json` und `ergebnisse/` liegt in `_archiv/vor_paket_C/`.

## Was geändert wurde

| Datei | Änderung |
|---|---|
| `abm.py` | Vorräte als Zustand, Mehrfach-Ausgänge, Ruhephase, Geduld in der Schlange, zeitlich begrenzte Sichtbarkeit für Nachbarn, Mobilfunkausfall, Hitzewelle, Kritikalitätsindex, optionale Gitter-Zustände für Animationen. Kapazitäten erhöht. |
| `05_kipppunkte.py` | **neu**: Kritikalitätsindex, Bifurkationsdiagramm, Kipp-Wahrscheinlichkeit, Frühwarnsignale, räumliche Cluster (Laufzeit ca. 40 s) |
| `04_interaktiv.py` | Nur die Startwerte der Kapazitäts-Regler kommen jetzt aus `STANDARD_SZENARIO`, statt fest im Code zu stehen |
| `daten/parameter.json` | **unverändert im Format.** Sie wird weiter von `02_auswertung.py` geschrieben. Die neuen Größen sind *Annahmen*, keine Schätzungen, deshalb stehen sie in `abm.py` unter `STANDARD_SZENARIO` und nicht in `parameter.json` (sonst würde 02 sie überschreiben). |
| `03_simulation.py`, `alles_ausfuehren.sh` | nicht geändert. Bitte `05_kipppunkte.py` in `alles_ausfuehren.sh` aufnehmen (Paket E) |

Die Spaltennamen, die `03_simulation.py` und `04_interaktiv.py` lesen (`anteil_los`, `anteil_versorgt`, `nachfrage_*`, `schlange_*`), haben die gleiche Bedeutung wie vorher. `anteil_los` heißt weiterhin „bis Stunde h mindestens einmal losgegangen“.

## Das Modell jetzt (Reihenfolge pro Stunde, wichtig für den JavaScript-Port)

0. **Verbrauchen:** `vorrat = max(vorrat − 1, 0)` in Stunden (bei Hitzewelle −1,5). Startwert ist `vorrat_tage × 24` aus der Befragung.
1. **Wahrnehmen:**
   - Nachbarn: Anteil der 8 Nachbarn (Torus), die in den letzten `sichtbar_stunden` = 24 h draußen waren (in der Schlange oder bedient)
   - Warnung: ab `warnung_ab`. Nach `netzausfall_ab` erreicht sie nur Agenten mit `hat_radio` (fester Zufallsanteil `reichweite_ohne_netz` = 30 %, beim Start gezogen)
2. **Entscheiden:** `eta = basis + β_log_stunde·ln(h) + β_warnung·gewarnt + β_vorrat·(vorrat/24) + β_nachbarn·sozial_faktor·nb` (+ `β_schwere·hitze_schwere` während der Hitzewelle). `basis` = Intercept + Schwere + Selbstwirksamkeit + Kinder + u_person (+ Game-Verschiebung). `p = sigmoid(eta)`.
   - Vorrat aufgebraucht: `p = max(p, not_wahrscheinlichkeit)` = 0,5
   - Ruhephase: `p = 0`, solange `h < ruhe_bis` und der Vorrat > 0 ist
3. **Würfeln:** nur wer nicht in einer Schlange steht
4. **Aktion wählen:** multinomiales Logit wie bisher; während der Hitzewelle +`hitze_arzt_bonus` = 0,5 auf den Nutzen von Apotheke/Arzt
5. **Versorgung:** Jeder Service bedient zufällig höchstens `kapazitaet` Wartende. Bediente: `vorrat += nachkauf_tage·24` (3 Tage), `ruhe_bis = h + 1 + 24`. Nicht Bediente: `wartezeit += 1`. Bei `wartezeit ≥ geduld_stunden` (6) gibt man auf: `ruhe_bis = h + 1 + 2`.

**Kritikalität:** `K_s(t) = Nachfrage_s(t) / Kapazität_s`, wobei Nachfrage alle sind, die in dieser Stunde an Service s anstehen (neu Angekommene plus Wartende).

**Zustandscodes** für das animierte Gitter (`simuliere(..., zustaende=True)`): 0 zuhause/noch nie los · 1 in der Schlange · 2 gerade bedient (unterwegs) · 3 versorgt, wieder zuhause · 4 Vorrat aufgebraucht.

### Neue Parameter (alle in `STANDARD_SZENARIO`, alle gesetzt, nicht geschätzt)

| Parameter | Wert | Bedeutung |
|---|---|---|
| `kapazitaet` | einkaufen 60, tanken 40, apotheke_arzt 25, wohnung_verlassen 40 (vorher 45/25/15/40) | Personen pro Stunde. Erhöht, weil Agenten jetzt mehrfach gehen; so gewählt, dass das Standard-Szenario knapp unter dem Kipppunkt liegt |
| `nachkauf_tage` | 3 | Vorrat, den ein erfolgreicher Gang hinzufügt |
| `not_wahrscheinlichkeit` | 0,5 | Mindest-p pro Stunde bei leerem Vorrat |
| `sichtbar_stunden` | 24 | so lange sehen Nachbarn einen Ausgang |
| `geduld_stunden` | 6 | danach gibt man in der Schlange auf |
| `ruhe_nach_versorgung` | 24 | Pause nach erfolgreichem Gang |
| `ruhe_nach_aufgeben` | 2 | Pause nach dem Aufgeben |
| `netzausfall_ab` | None (in 05: 8) | Stunde des Mobilfunkausfalls |
| `reichweite_ohne_netz` | 0,3 | Anteil, den Warnungen ohne Netz erreichen (Radio) |
| `hitze_ab` | None (in 05: 36) | Beginn der Hitzewelle |
| `hitze_verbrauch` | 1,5 | Faktor für den Vorratsverbrauch bei Hitze |
| `hitze_schwere` | 0,5 | Anstieg der wahrgenommenen Schwere (Skalenpunkte) |
| `hitze_arzt_bonus` | 0,5 | Zusatznutzen Apotheke/Arzt bei Hitze |

## Geänderte Ergebnisse (für die README)

**Standard-Szenario (03_simulation.py), vorher → jetzt:** nach 24 h 52 % → 64 % mindestens einmal losgegangen; nach 48 h 94 % → 97 %. Grund: Der *aktuelle* Vorrat sinkt, damit steigt die Neigung loszugehen. Die mittleren Schlangen in `03_nachfrage.png` sind kleiner, weil die Kapazitäten erhöht wurden.

**Sensitivität sozialer Einfluss (04_kipppunkt.png):** Der steilste Anstieg liegt jetzt etwa zwischen 1,5× und 3× (vorher 2× bis 3,5×). Das *Verhalten* (Anteil losgegangen) steigt dabei glatt an. Der eigentliche Kipppunkt zeigt sich erst bei der *Infrastruktur*, siehe unten. Der Satz in CLAUDE.md/README „steiler Anstieg zwischen 2× und 3,5×“ muss also angepasst werden.

**Neu aus 05_kipppunkte.py** (Kipp-Definition: mindestens ein Service ist ≥ 3 Stunden am Stück über Kapazität; Kipppunkt = sozialer Faktor, bei dem das in 50 % der Läufe passiert):

| Szenario | Kipppunkt (× β_nachbarn) | P(Kippen) beim geschätzten Wert 1 |
|---|---|---|
| 1 Stromausfall | ≈ 1,25 | 7 % |
| 2 + Mobilfunkausfall ab 8 h | ≈ 1,68 | 0 % |
| 3 + Hitzewelle ab 36 h | ≈ 0,52 | 100 % |
| 4 + Mobilfunk + Hitze | ≈ 0,76 | 100 % |

Kernaussagen:
1. **Sicherheitsabstand:** Beim geschätzten sozialen Einfluss liegt der Stromausfall allein knapp unter dem Kipppunkt (Faktor 1 gegen 1,25). Schon 25 % mehr Nachbarschafts-Ansteckung reichen, damit Tankstellen bzw. Apotheke/Arzt dauerhaft überlastet sind.
2. **Compound Events wirken nicht einfach additiv.** Der Mobilfunkausfall *verschiebt den Kipppunkt nach oben* (weniger Menschen erreicht die Warnung, und Warnungen erhöhen in den Daten die Nachfrage). Die Hitzewelle als zweite Krise *senkt ihn stark*, weil sie Apotheke/Arzt überlastet (K bis ≈ 2, ca. 24 Stunden über Kapazität). Zusammen heben sich die Effekte teilweise auf.
3. **Kritischster Service** ist Apotheke/Arzt (kleinste Kapazität, bei Hitze zusätzliche Nachfrage), danach die Tankstelle.
4. **Frühwarnsignale, ehrlich bewertet:** Über den Kontrollparameter steigt die Autokorrelation (Lag 1) schon vor dem Kipppunkt, das ist ein brauchbares Signal. In einzelnen Zeitreihen steigt die Varianz aber auch in Läufen, die *nicht* kippen (Nullmodell: Median-τ 0,76 gegen 0,78 bei kippenden Läufen), und die AC1 zeigt keinen Trend. Grund: Ein schneller äußerer Antrieb (Dauer, Warnung) treibt das System; die Theorie des „critical slowing down“ setzt eine langsame Annäherung an den Kipppunkt voraus. Das ist ein Ergebnis über die Grenzen der Methode, kein Fehler.
5. **Echo-Wellen:** Die Gesamtlast schwankt mit etwa 24 h Periode (`08_fruehwarnsignale.png`, unten links). Das kommt von der festen Ruhephase von 24 h: Wer gemeinsam einkauft, geht auch gemeinsam wieder. Teils ist das ein Modellartefakt; mit einer zufälligen Ruhephase würde es gedämpft.

### Neue Grafiken und Tabellen

- `06_kritikalitaet.png`: Heatmap K pro Service und Stunde für die 4 Szenarien, darunter die Reichweite der Warnung
- `07_bifurkation.png`: Bifurkationsdiagramm (jeder Lauf ein Punkt), Spitzenlast, Kipp-Wahrscheinlichkeit
- `08_fruehwarnsignale.png`: Varianz, AC1 und Streuung über den Kontrollparameter; Beispiel-Lauf; Kendall-τ kippend gegen Nullmodell
- `09_raeumliche_cluster.png`: Gitter-Schnappschüsse bei Faktor 1 und 2,5 (für Folien und als Vorbild für die Web-Demo)
- `kritikalitaet.csv`, `kipppunkte.csv`: Zahlen zu den Grafiken

## Grenzen (für den Abschnitt „Ehrliche Grenzen“)

- Alle neuen Parameter sind gesetzt, nicht erhoben. Für echte Aussagen müsste man sie erfragen. Vorschlag für den Fragebogen (Paket D): Vignetten-Faktoren „Mobilfunknetz verfügbar ja/nein“ und „Hitzewelle ja/nein“ sowie eine Frage zur Häufigkeit erneuter Einkäufe.
- Das Entscheidungsmodell aus Schritt 2 beschreibt die *erste* Handlung. Für Wiederholungsgänge wird es mit Ruhephase weiterverwendet; das ist eine Annahme.
- `log_stunde` und der sinkende Vorrat können sich teilweise überlappen (die Dauer kann in den Vignetten schon „Vorräte gehen aus“ mit abbilden).
- Ein Mobilfunkausfall wirkt hier nur über die Warn-Reichweite. Andere plausible Wirkungen (mehr Unsicherheit, keine Kartenzahlung, keine Notrufe) sind nicht modelliert.
- Die Kapazitäten sind konstant; in Wirklichkeit fallen Tankstellen ohne Strom aus oder Läden schließen.
- Die Literaturangabe zu Frühwarnsignalen (Scheffer et al. 2009, Nature) steht im Code als „vor Verwendung prüfen“.

---

# Nachtrag 17.12.2026: „wohnung_verlassen“ aufgeteilt, neue Personenmerkmale

Alter Stand: `_archiv/vor_aufteilung_wohnung_verlassen/`. **Alle Daten weiterhin simuliert.**
Die Tabellen oben (Parameter, Kipppunkte) gelten für den alten Stand; die aktuellen Werte stehen hier.

## Neue Namen (fest, projektweit)

- **Aktionen** (`parameter.json` → `"aktionen"`, in dieser Reihenfolge): `einkaufen` (Referenz), `tanken`, `apotheke_arzt`, `anlaufstelle`, `gebiet_verlassen`
  - `anlaufstelle`: Notfall-Infopunkt, Wärmestube, Notruf absetzen. Eigener KRITIS-Service mit Schlange und Kapazität.
  - `gebiet_verlassen`: zu Verwandten außerhalb. **Keine Schlange, keine Kapazität.** Mit Auto tankt der Agent mit Wahrscheinlichkeit `abreise_tanken_anteil` vorher (stellt sich an der Tankstelle an), sonst fährt er sofort ab. Danach fällt er aus der lokalen Nachfrage (Zustand `weg`).
- **Neue Spalten in `daten/personen.csv` und `personen_skalen.csv`** (je 0/1, nach `vorrat_tage`): `medikamente` (regelmäßiger Medikamentenbedarf im Haushalt), `heizung_ohne_strom` (Wohnung ohne Strom beheizbar).
- **Neue Koeffizienten im multinomialen Logit** (`parameter.json` → `aktion.<ziel>.medikamente`, `aktion.<ziel>.heizung_ohne_strom` für alle 4 Nicht-Referenz-Ziele). Jedes Ziel hat jetzt 7 Koeffizienten: `Intercept, auto, kinder, alter_10, log_stunde, medikamente, heizung_ohne_strom`. Das ABM multipliziert jeden Koeffizienten mit dem gleichnamigen Merkmal (generische Schleife), neue Merkmale brauchen also keine Code-Änderung im ABM.
- **`STANDARD_SZENARIO`:** `kapazitaet` = einkaufen 60, tanken 40, **apotheke_arzt 35** (vorher 25), **anlaufstelle 10** (neu, gesetzte Annahme: ein Infopunkt mit 10 Anliegen pro Stunde für 2.500 Einwohner); `wohnung_verlassen` entfällt. Neu: **`abreise_tanken_anteil` = 0,5**.
- **Neue Ausgabespalten von `simuliere()`:** `anteil_abgereist`, `abreisen` (Abfahrten pro Stunde = Verkehrsaufkommen aus der Region), `nachfrage_gebiet_verlassen` (Entscheidungen zum Abreisen pro Stunde). `nachfrage_/schlange_/kritikalitaet_/aufgegeben_<a>` gibt es nur noch für die 4 Services mit Kapazität (`abm.services_mit_kapazitaet(param)`).
- **Neuer Zustandscode** für das Gitter: 5 = `ABGEREIST` (Gebiet verlassen).

## Gesetzte Annahmen („wahre“ Werte in 01, Richtung plausibel, Größe frei gewählt)

| Ziel | medikamente | heizung_ohne_strom | weitere wahre Werte |
|---|---|---|---|
| tanken | 0 | 0 | wie bisher |
| apotheke_arzt | +1,2 | 0 | wie bisher |
| anlaufstelle | +0,4 | −1,0 | Intercept −4,0, auto −0,3, kinder 0,3, alter_10 0,1, log_stunde 0,5 |
| gebiet_verlassen | 0 | −0,8 | Intercept −5,0, auto 1,2, kinder 0,4, alter_10 −0,2, log_stunde 0,7 |

Verteilungen: `medikamente` steigt mit dem Alter (ca. 15 % mit 18 Jahren bis 60 %), `heizung_ohne_strom` ca. 25 %. Beide mit eigenem Zufallsgenerator gezogen, damit alle übrigen simulierten Antworten unverändert bleiben (Mixed-Model-Schätzungen sind identisch zu vorher).

## Methodische Änderung in 02

Das multinomiale Logit nutzt jetzt die Zielwahl aus **Survey und Spiel zusammen** (1.393 statt 620 Fälle), weil `anlaufstelle` (68 Fälle) und `gebiet_verlassen` (31 Fälle) selten sind. Annahme: Die Absichts-Verhaltens-Lücke betrifft das *Ob*, nicht das *Wohin*. Die Recovery ist für die häufigen Ziele gut (z. B. `apotheke_arzt:medikamente` wahr 1,20 / geschätzt 1,24; `anlaufstelle:heizung_ohne_strom` −1,00 / −1,05), für `gebiet_verlassen` deutlich schlechter (Intercept −5,0 / −3,5). Für echte Daten: mehr Befragte oder gezielte Nachfrage zum Wegfahren (Hinweis für Survey/Power-Analyse).

## Geänderte Ergebnisse

- Standard-Szenario (03): Verhalten unverändert (24 h: 64 %, 48 h: 97 %). Nach 72 h haben **4,8 %** das Gebiet verlassen, höchstens **≈ 2,6 Abreisen pro Stunde**.
- Kipppunkte (05, `kipppunkte.csv`):

| Szenario | Kipppunkt vorher | jetzt | P(Kippen) bei Faktor 1 |
|---|---|---|---|
| 1 Stromausfall | 1,25 | **1,28** | 0 % |
| 2 + Mobilfunkausfall | 1,68 | **1,65** | 0 % |
| 3 + Hitzewelle | 0,52 | **0,91** | 87 % |
| 4 + Mobilfunk + Hitze | 0,76 | **1,08** | 20 % |

  Die Kernaussagen bleiben: knapper Sicherheitsabstand beim Stromausfall allein; Mobilfunkausfall hebt den Kipppunkt, Hitzewelle senkt ihn; nicht additiv. Die Hitzewelle wirkt schwächer als vorher, weil die Kapazität von Apotheke/Arzt auf 35 erhöht wurde. Grund dafür: Mit `medikamente` wählen mehr Agenten Apotheke/Arzt. Der kritischste Service bleibt Apotheke/Arzt.
- Die Anlaufstelle liegt im Mittel unter Kapazität (K max ≈ 0,7–1,0), wird aber bei hohem sozialen Einfluss mit überlastet.
- `06_kritikalitaet.png` hat jetzt eine Zeile „Abreisen pro Stunde“; `09_raeumliche_cluster.png` zeigt Abgereiste blau.

## Was andere Teile anpassen müssen

- `survey/codebook_pruefen.py` (Schritt 2c von `alles_ausfuehren.sh`) bricht ab, bis im Codebook `aktion.*.medikamente`, `aktion.*.heizung_ohne_strom` und `abreise_tanken_anteil` einer Frage zugeordnet sind.
- `st_augustin/02_simulation_raeumlich.py` bricht ab (`KeyError: 'gebiet_verlassen'` bei den Kapazitäten); dort muss `gebiet_verlassen` wie hier ohne Kapazität behandelt werden und `anlaufstelle` Orte bekommen.
- `web/index.html`: Aktionsnamen, Kapazitätsregler (anlaufstelle statt wohnung_verlassen), Abreise-Logik, Zustand 5.
- `game/`: Personen-Logs brauchen die Spalten `medikamente`, `heizung_ohne_strom`; Aktionsnamen. `02_auswertung.py --spiel-logs` setzt fehlende Merkmale bei alten Logs auf 0.
- `CLAUDE.md`/README: Kipppunkt-Zahlen für Hitze (0,52 → 0,91) und Kombination (0,76 → 1,08) aktualisieren.

---

# Nachtrag 2, 17.12.2026: Bezug zur Abteilung von Dr. Lichte (Elemente 1 und 3)

Alter Stand: `_archiv/vor_lichte_integration/`. Quellen nur aus `kontext/lichte_forschung.md`, immer „inspiriert von“. **Alle Daten simuliert; alle neuen Zahlen sind gesetzte Annahmen.**

## Neu im Modell (`abm.py`)

- **Service-Abhängigkeiten** (inspiriert von den Service-Abhängigkeitsmodellen im DLR-Projekt PreKris): lesbare Tabelle `abm.ABHAENGIGKEITEN` (Service → hängt ab von → Wirkung → Parameter), exportiert nach `ergebnisse/abhaengigkeiten.csv`.
- **Effektive Kapazität** `abm.kapazitaet_effektiv(sz, a, h)` = Kapazität × [Notstrom-Anteil × D(h) + (1 − Notstrom-Anteil) × Rest], D(h) = 1 solange der Diesel reicht, danach = Rest (Kaskade). Mit den Standardwerten ist das genau `kapazitaet`, d. h. **die Szenarien 1–4 rechnen wie bisher** (alle Services arbeiten im Ausfall).
- **Neue Parameter in `STANDARD_SZENARIO`:**

| Parameter | Standard | Bedeutung |
|---|---|---|
| `notstrom_anteil` | 1,0 für alle 4 Services | Anteil der Kapazität mit Notstrom (07 setzt Tankstelle und Apotheke auf 0,5) |
| `rest_ohne_strom` | einkaufen 0,3 · tanken 0 · apotheke_arzt 0,2 · anlaufstelle 0,5 | Kapazitätsanteil, der ohne Strom noch geht |
| `notstrom_stunden` | None (unbegrenzt) | Diesel-Reichweite aller Notstromanlagen; danach Kaskade |
| `netz_anlaufstelle_bonus` | **0,5** | Zusatznutzen der Anlaufstelle, solange das Handynetz weg ist (Notruf nur dort möglich) |

- **Neue Ausgabespalten von `simuliere()`** (nur ergänzt, nichts umbenannt; Signatur unverändert): `bedient_<a>`, `kapazitaet_eff_<a>` (für die 4 Services), `autofahrten_<ziel>` (alle 5 Ziele) und `autofahrten`, `servicegrad`, `versorgungsgrad`. `kritikalitaet_<a>` ist jetzt Nachfrage / **effektive** Kapazität (Nenner mindestens 1; im Standard identisch zu vorher).
- **Autofahrten:** Hinfahrten von Agenten mit Auto, die sich an einem Service anstellen, plus Abreisen mit Auto. Wer aufgibt und es erneut versucht, zählt erneut (Suchverkehr). Annahme: Autobesitzer fahren immer mit dem Auto.
- **Leistungsmaße:** `servicegrad` = bediente / anstehende Personen pro Stunde (1, wenn niemand ansteht); `versorgungsgrad` = Anteil der Anwesenden, die weder anstehen noch ohne Vorrat sind.

## Neues Skript `07_abhaengigkeiten.py` (ca. 20 s)

Sieben Szenarien × 30 Läufe: 1–4 wie in 05, dazu **5 Notstrom-Lücke** (Tankstelle und Apotheke je 50 % Notstrom), **6 Notstrom-Kaskade** (wie 5, Diesel aller Notstromanlagen reicht 48 h), **7 Kaskade + Mobilfunk + Hitze**.

- `11_abhaengigkeiten.png`: Abhängigkeitstabelle und Kapazität über die Zeit in Szenario 6
- `12_verkehrsnachfrage.png` + `verkehrsnachfrage.csv` (Szenario × Stunde × Autofahrten pro Ziel): ausdrücklich als mögliche Schnittstelle zu einem Verkehrsnachfragemodell
- `13_resilienzkurve.png` + `resilienz_kennzahlen.csv`: Resilienzkurven für beide Leistungsmaße, Kennzahlen Tiefe (1 − Minimum), Dauer (Stunden unter 95 %), Fläche (Summe 1 − Leistung, in Stunden)
- `14_notstrom_hebel.png` + `notstrom_hebel.csv`: Notstrom-Anteil 0–100 % gegen Leistungsverlust und Autofahrten

## Ergebnisse

- **Szenarien 1–4 sind sehr resilient** (Servicegrad-Fläche < 1 h). Die Notstrom-Lücke (5) kostet ≈ 31 h Servicegrad-Fläche, die Kaskade (6) ≈ 42 h: Nach 48 h bricht der Servicegrad auf unter 20 % ein.
- **Das Leistungsmaß bestimmt das Urteil mit:** Für dieselben Läufe ist der Verlust beim Versorgungsgrad in Szenario 5 nur ≈ 2 h, in 6 ≈ 6 h. Aus Sicht der Infrastruktur sieht die Lage dramatisch aus, aus Sicht der Bevölkerung (die noch Vorräte hat) zunächst harmlos. Das ist der Punkt für den Verweis auf Halekotte, Mentges & Lichte (2024) im README (nur Titel/Abstract bekannt; als „vgl.“ formulieren).
- **Verkehr:** ≈ 4.000 Autofahrten in 72 h im Standard, Spitze ≈ 80/h in Stunde 17. In der Kaskade steigt der Verkehr nach dem Diesel-Ende auf ≈ 115–125 Fahrten pro Stunde: Wer an der leeren Tankstelle aufgibt, fährt später wieder los (Suchverkehr).
- **Hebel Notstrom:** Mit unbegrenztem Diesel verschwindet der Leistungsverlust ab etwa 70–80 % Notstrom-Anteil weitgehend; mit nur 48 h Diesel bleibt auch bei 100 % ein Verlust von ≈ 22 h. Mehr Notstrom ohne Diesel-Nachschub verschiebt das Problem nur.
- **Geänderte Kipppunkte (05) durch `netz_anlaufstelle_bonus`:** Stromausfall 1,28 (gleich); **+ Mobilfunkausfall 1,13 (vorher 1,65)**; + Hitze 0,91 (gleich); **+ Mobilfunk + Hitze 1,12 (vorher 1,08)**. Neue Aussage: Der Mobilfunkausfall entlastet zwar Läden und Tankstellen (weniger Warnungen erreichen die Menschen), **verlagert aber Last zur Anlaufstelle**, weil Notrufe nur noch dort gehen. Ob er den Kipppunkt hebt oder senkt, hängt also an einer Annahme, die man erheben müsste. Das ist ein guter Gesprächspunkt.

## Was andere Teile brauchen

- **D (Codebook):** `notstrom_anteil`, `rest_ohne_strom`, `notstrom_stunden` sind Infrastrukturdaten (→ `KEINE_BEFRAGUNGSGROESSE`); `netz_anlaufstelle_bonus` ist Verhalten und braucht eine Frage. Bis dahin bricht Schritt 2c ab.
- **E:** `07_abhaengigkeiten.py` nach Schritt 5 in `alles_ausfuehren.sh`; README/Report: Abbildungen 11–14, geänderte Kipppunkte, Messproblem.
- **B (Web):** Regler Notstrom-Anteil (Tankstelle/Apotheke) und Diesel-Stunden; Formel aus `kapazitaet_effektiv`; Anlaufstellen-Bonus bei Netzausfall; Resilienzkurve aus `servicegrad`/`versorgungsgrad`.
- **F (Lagebild, `08_lagebild_bayes.py`):** `simuliere()` hat dieselbe Signatur; nur neue Spalten. `schlange_tanken`, `schlange_apotheke_arzt`, `nachfrage_*` unverändert. Achtung: Mit dem Notruf-Bonus ändern sich Ergebnisse in Szenarien mit Netzausfall.

---

# Nachtrag 3, 17.12.2026: Netzausfall belastet auch Apotheke/Arzt

Von Marvin freigegeben. Alter Stand: `_archiv/vor_netz_arzt_bonus/`. **Gesetzte Annahme, nicht erhoben.**

- Neuer Parameter **`netz_arzt_bonus` = 0,5** in `STANDARD_SZENARIO`: Solange das Handynetz weg ist, wird er zum Nutzen von `apotheke_arzt` im multinomialen Logit addiert (genau wie `netz_anlaufstelle_bonus` bei der Anlaufstelle). Begründung: Ohne Netz gibt es keine Telefon-Sprechstunde und keine Rückfrage, ob ein Medikament vorrätig ist, also gehen mehr Menschen persönlich hin. Neue Zeile in `abm.ABHAENGIGKEITEN`.
- Anlass: Vorher entlastete der Netzausfall die Apotheke fast nur (weniger Menschen erreicht die Warnung), so dass „Mobilfunk + Hitze“ später kippte als „Hitze allein“.

**Kipppunkte jetzt (05):** Stromausfall 1,28 · + Mobilfunk **1,23** (vorher 1,13) · + Hitze 0,91 · **+ Mobilfunk + Hitze 0,44** (vorher 1,12). Die Kombination ist jetzt das kritischste Szenario: Netzausfall und Hitze treffen beide Apotheke/Arzt. Dass der Mobilfunkausfall allein leicht später kippt als vorher, liegt daran, dass ein Teil der Nachfrage von der Anlaufstelle zur Apotheke wandert (beide Boni konkurrieren in derselben Zielwahl).

**Resilienz (07, Servicegrad-Fläche):** + Mobilfunk + Hitze jetzt ≈ 9 h (vorher ≈ 0,2 h); Kaskade + Mobilfunk + Hitze ≈ 41 h. Übrige Szenarien praktisch unverändert.

**Für die anderen Threads:** D: `netz_arzt_bonus` ist Verhalten und braucht eine Frage (z. B. Compound-Vignette Netzausfall: „Würden Sie persönlich zur Apotheke/Praxis gehen, wenn Sie nicht anrufen können?“), bis dahin scheitert Schritt 2c. B: im Port analog zu `netz_anlaufstelle_bonus`. E: Kipppunkt-Zahlen und den Satz zu Compound Events aktualisieren.

---

# Nachtrag 4, 17.12.2026: Kältewelle statt Hitzewelle

Von Marvin entschieden, damit Modell und Serious Game einheitlich ein Winterszenario zeigen. Den alten Stand (Code und Ergebnisse) habe ich nach `_archiv/vor_kaeltewelle/` verschoben. **Alle Werte sind gesetzte Annahmen und nicht erhoben.**

## Umbenennung der Parameter (`abm.STANDARD_SZENARIO`)

| alt (entfällt) | neu | Wert | Wirkung |
|---|---|---|---|
| `hitze_ab` | `kaelte_ab` | None (in 05/07: 36) | Stunde, ab der Frost herrscht |
| `hitze_verbrauch` 1,5 | `kaelte_verbrauch` | 1,25 | Vorrat sinkt schneller (Energie- und Warmessenbedarf, Kerzen, Batterien) |
| `hitze_schwere` 0,5 | `kaelte_schwere` | 0,5 | wahrgenommene Schwere steigt (Logit fürs Losgehen) |
| `hitze_arzt_bonus` 0,5 | `kaelte_arzt_bonus` | 0,3 | Nutzen Apotheke/Arzt (Unterkühlung, Glätte, Kohlenmonoxid beim improvisierten Heizen) |
| – | `kaelte_waerme_bonus` | 0,5 | Nutzen Anlaufstelle (Wärmestube), **nur wer ohne Strom nicht heizen kann** (`heizung_ohne_strom` = 0) |
| – | `kaelte_abreise_bonus` | 0,3 | Nutzen `gebiet_verlassen` (zu Verwandten), ebenfalls nur ohne Heizung |

Damit wirkt das Spiel-Merkmal `heizung_ohne_strom` jetzt auch im Krisenverlauf und nicht nur in der geschätzten Zielwahl. `kaelte_waerme_bonus` ist kalibriert: Bei 1,0 wäre die Wärmestube (Kapazität 10) schon ohne jeden sozialen Einfluss überlastet. In `abm.ABHAENGIGKEITEN` steht eine neue Zeile „Heizung (Haushalte) hängt ab von Strom“.

Neu ist außerdem, dass `abm.simuliere()` bzw. `szenario_zusammenbauen()` bei **unbekannten Szenario-Schlüsseln** mit `KeyError` abbricht. Vorher wurde z. B. ein altes `{"hitze_ab": 36}` stillschweigend ignoriert, und das Skript simulierte dann ohne zweite Krise. Die Signatur von `simuliere()` und die Ausgabespalten bleiben unverändert.

## Szenarien und Ergebnisse

Die Szenarien in 05 und 07 heißen jetzt „3 + Kältewelle“, „4 + Mobilfunk + Kälte“ und „7 Kaskade + Mobilfunk + Kälte“.

**Kipppunkte (05):**

| Szenario | Kipppunkt | P(Kippen) bei Faktor 1 |
|---|---|---|
| Stromausfall | 1,28 | 0 % |
| + Mobilfunk | 1,23 | 20 % |
| + Kältewelle | 0,95 (Hitze war 0,91) | 53 % |
| + Mobilfunk + Kälte | **0,48** (Hitze war 0,44) | 100 % |

Das Gesamtbild bleibt also gleich: Die Kombination ist am kritischsten. Der Engpass verschiebt sich aber von Apotheke/Arzt zur **Anlaufstelle/Wärmestube**, weil Netzausfall (Notruf) und Frost (Wärme) beide dort Nachfrage erzeugen. Apotheke/Arzt liegt in der Kombination knapp an der Kapazitätsgrenze.

**Resilienz (07, Servicegrad-Fläche):** + Kälte ≈ 0,3 h, + Mobilfunk + Kälte ≈ 1,6 h, Kaskade + Mobilfunk + Kälte ≈ 40 h. Die übrigen Szenarien sind unverändert.

**Verkehr:** Mit Kälte gibt es etwas mehr Abreisen: rund 4.140 statt 4.010 Fahrten in 72 h.

## Was die anderen Threads anpassen müssen

| Wer | Datei | Was |
|---|---|---|
| D | `survey/codebook_pruefen.py`, `sosci_fragen.py` | `hitze_*` durch die sechs `kaelte_*`-Schlüssel ersetzen; Vignette „Hitzewelle“ wird „Frost/Kältewelle“. Schritt 2c scheitert bis dahin. |
| F (Karte) | `st_augustin/02_simulation_raeumlich.py` | eigene Kopie der Schleife (Zeilen ~280–318) auf `kaelte` umstellen, inkl. Wärmestube- und Abreise-Bonus mit `heizung_ohne_strom`. Scheitert bis dahin mit `KeyError: 'hitze_ab'`. |
| B | `web/vergleich.py` und JS-Port | Szenarien und Logik analog. `vergleich.py` bricht jetzt mit klarer Meldung ab. |
| E | README, Report, CLAUDE.md | Hitzewelle → Kältewelle, neue Kipppunkt-Zahlen, Engstelle jetzt Anlaufstelle/Wärmestube |

---

# Nachtrag 5, 17.12.2026: PMT vollständig und Protective Action Decision Model (PADM)

Auftrag: `PROMPT_pmt_padm.md`. Die verbindlichen Variablennamen stehen in `survey/variablen_pmt_padm.md`. Den alten Stand (Code und Ergebnisse) habe ich nach `_archiv/vor_pmt_padm/` verschoben. **Alle Daten sind simuliert. Alle „wahren“ Werte und Szenario-Werte sind gesetzte Annahmen.**

Die Theorie dient nur zur Einordnung (bibliografische Angaben vor Veröffentlichung prüfen):
- PMT: Rogers 1975, 1983; Floyd, Prentice-Dunn & Rogers 2000
- PADM: Lindell & Perry 2012

## Was neu ist, Datei für Datei

| Datei | Neu |
|---|---|
| `skalen.py` (neu) | Gemeinsame Skalenbildung für 01, 02 und ABM. Ein Skalenwert ist der Mittelwert, wenn mindestens 2 von 3 Items gültig sind. Daraus werden die PMT-Indizes gebildet (siehe unten). |
| `hazard_modell.py` (neu) | Eigener ML-Schätzer für das diskrete Hazardmodell mit cloglog-Link und Random Intercept (15 Gauß-Hermite-Stützstellen, analytischer Gradient). Ein Fit dauert ca. 4 s. Genutzt in 02 und 06. |
| `01_survey_simulieren.py` | Alle PMT- und PADM-Konstrukte mit begründeten Korrelationen (siehe unten). 32 Vignettentypen, 3 pro Person. Antworten für 5 Zeiträume statt „in der Stunde danach“. Gesamtreaktion je Vignette (adaptiv / informieren / abwarten / maladaptiv mit Horten oder Verdrängen). |
| `02_auswertung.py` | 2a: Alpha und Omega, Korrelationsmatrix. 2b: diskretes Hazardmodell. 2c: Ziel-MNL. 2d: Reaktions-MNL. 2e: PADM-Kette. 2f: Parameter Recovery. Laufzeit ca. 7 s statt 1–2 min. |
| `abm.py` | Jede Stunde läuft die PADM-Kette mit PMT-Bewertung (Schritte 0–9 im Docstring), siehe unten. |
| `09_warnung_padm.py` (neu, ca. 40 s) | Warnreichweite je Kanal, maladaptive Nachfrage, Szenarien Warnmix, Kampagne und Vertrauen |
| `06_power_analyse.py` (jetzt C) | Auf 32 Vignettentypen, das Intervall-Design und das cloglog-Hazardmodell umgestellt. Nutzt `hazard_modell.py`. |

Die PMT-Indizes (z steht für standardisiert):

```
bedrohung    = z( z(schwere) + z(verwund) − z(belohn) )
bewaeltigung = z( z(wirks) + z(selbstw) − z(kosten) )
bedrohung_x_bewaeltigung = bedrohung × bewaeltigung
```

Dazu kommen zentrierte Skalen mit „− 3“: `furcht_c`, `vertrauen_behoerden_c`, `info_suche_c`.

### Methodische Änderung: diskretes Hazardmodell statt Logit „pro Stunde“

„In der Stunde danach“ ergibt keine stündliche Rate (siehe Survey-Review). Deshalb fragt die Vignette jetzt nach Zeiträumen: 0–3, 3–12, 12–24, 24–48 und 48–72 h. Die Rate pro Stunde ist `exp(xβ + u)·h^β_logh`. Die Wahrscheinlichkeit, in einem Zeitraum loszugehen, ist `1 − exp(−Σ_h Rate_h)`. Die Länge des Zeitraums geht also exakt ein. In R entspräche das grob `glmer(..., family = binomial("cloglog"), offset(log(intervall_h)))`.

Ausgewertet wird das **Risiko-Set**: die Zeilen bis einschließlich zum ersten „ja“ je Vignette. Das ABM nutzt dieselbe Rate Stunde für Stunde (`abm.stundenwahrscheinlichkeit`, Link aus `parameter.json["link"]`).

## Ergebnisse von 02

- **Reliabilität:** α bzw. ω liegen bei 0,69–0,78 für alle 3-Item-Skalen. Für die 2-Item-Vertrauensskalen gibt es nur α (0,69–0,77), siehe `ergebnisse/skalen_reliabilitaet.csv`. Das ist ausreichend, aber nicht gut. Bei echten Daten wären 4 Items je Skala besser.
- **Parameter Recovery:** 48 von 49 wahren Werten (98 %) liegen im 95-%-Intervall, siehe `parameter_recovery.csv` und Abb. 16. Dazu kamen drei weitere Seeds mit 96 %, 100 % und 96 %. Der Schätzer ist also praktisch unverzerrt.
- **Selektionseffekt** (Game ohne Random Intercept): unverändert vorhanden.

## Neu im ABM (`abm.py`)

1. **Hinweisreize:** der Stromausfall selbst, eine Warnung (ab Stunde 12) und sichtbare Engpässe. Als Umweltreiz zählt, wenn in der Vorstunde Kritikalität > `umwelt_schwelle` war oder ein Service geschlossen ist.
2. **Empfang je Kanal:**
   - App, Cell Broadcast und soziale Medien fallen beim Mobilfunkausfall weg.
   - Das Autoradio braucht ein Auto.
   - Die Sirene klingt nur zur Warnstunde.
   - Nachbarn geben die Warnung mündlich weiter (Wahrscheinlichkeit × Anteil gewarnter Nachbarn).
   - Wer die Warnung zuerst über welchen Kanal bekommt, wird fair zufällig zugeordnet.
3. **Beachten / Verstehen:** Die Wahrscheinlichkeit hängt vom Vertrauen in Behörden ab (Logit aus 02). Bei der Sirene ist sie mit `sirene_verstehen_faktor` multipliziert, denn ein Ton ohne Inhalt wird schlechter verstanden.
4. **Reaktion** (MNL aus 02, ausgelöst bei Beginn, bei der ersten beachteten Warnung und bei einem Umweltreiz):
   - adaptiv
   - informieren: Infosuche über die eigenen Quellen; wer mobil eingeschränkt ist, nutzt keine Anlaufstelle und keinen Aushang
   - abwarten
   - Horten: Zusatzkauf ohne Bedarf
   - Verdrängen: Abwarten, danach erhöhter Arzt-Bonus
   - Bei nicht verstandener Warnung gilt `unklar_info_bonus` für „informieren“.
5. **Förderer und Hindernisse:**
   - `mobil_eingeschraenkt` und `pflege`: kein Abreisen; im Hazard negativ
   - `bus`: Abreise auch ohne Auto
   - `strom_geraet`: Nach `geraet_akku_stunden` gibt es einen Bonus für die Anlaufstelle (Strom laden).
6. **Szenario-Hebel:** `kampagne_bewaeltigung`, `kampagne_vorrat_tage`, `vertrauen_verschiebung`

Infosuchende an der Anlaufstelle belegen nur `info_aufwand` (0,25) einer Kapazitätseinheit.

## Neue Schlüssel

**`parameter.json`** (vollständig):
- `link` = "cloglog"
- `handeln`: Intercept, log_stunde, nachbarn, warnkanal_app, warnkanal_sirene, warnkanal_nachbar, umwelt, bedrohung, bewaeltigung, bedrohung_x_bewaeltigung, vertrauen_behoerden_c, vorrat_tage, kinder, mobil_eingeschraenkt, pflege, strom_geraet
- `sd_person`, `game_verschiebung`
- `aktion` (unverändert), `aktionen`
- `reaktion.{informieren, abwarten, maladaptiv}`: jeweils Intercept, bedrohung, bewaeltigung, bedrohung_x_bewaeltigung, furcht_c, vertrauen_behoerden_c, info_suche_c, warnung, umwelt. Die Basis ist adaptiv.
- `reaktion_detail.horten`
- `padm.empfang`: app, cb, radio, batterieradio, sirene, nachbarn, social
- `padm.beachten` und `padm.verstehen`: Intercept, vertrauen_behoerden_c
- `padm.info_quelle`: radio, internet, nachbarn, anlaufstelle, aushang

**Entfallen:** `schwere_c`, `selbstwirksamkeit_c` und `warnung` in `handeln`. Sie stecken jetzt in bedrohung, bewaeltigung und den Warnkanälen.

**`abm.STANDARD_SZENARIO` neu:**

| Schlüssel | Wert |
|---|---|
| `warnkanaele` | ["app","cb","radio","batterieradio","sirene","social"] |
| `empfang_pro_stunde` | app 0,9, cb 0,95, radio 0,3, batterieradio 0,3, sirene 0,8, social 0,4, nachbarn 0,3 |
| `sirene_verstehen_faktor` | 0,3 |
| `unklar_info_bonus` | 1,0 |
| `info_dauer` | 2 h |
| `info_aufwand` | 0,25 |
| `horten_stunden` | 12 |
| `horten_p` | 0,3 |
| `horten_ruhe` | 4 |
| `horten_extra_tage` | 3,0 |
| `horten_tanken_anteil` | 0,3 |
| `verdraengen_stunden` | 24 |
| `verdraengen_arzt_bonus` | 0,5 |
| `umwelt_schwelle` | 1,5 |
| `geraet_akku_stunden` | 8 |
| `strom_geraet_bonus` | 2,0 |
| `kampagne_bewaeltigung`, `kampagne_vorrat_tage`, `vertrauen_verschiebung` | je 0 |

**Entfallen:** `reichweite_ohne_netz`. Das macht jetzt die Kanal-Logik.

`kaelte_schwere` wirkt jetzt in SD-Einheiten des Bedrohungsindex.

**Neue Ausgabespalten von `simuliere()`:**
- `anteil_beachtet`, `anteil_verstanden`
- `empfangen_<kanal>` mit kanal = app, cb, radio, batterieradio, sirene, social, nachbarn, info. Gemeint ist der Anteil, den die Warnung **zuerst** über diesen Kanal erreicht hat.
- `reaktion_<typ>` mit typ = adaptiv, informieren, abwarten, horten, verdraengen
- `anteil_infosuche`, `anteil_horten`, `anteil_verdraengen`
- `neu_in_schlange`, `nachfrage_maladaptiv`, `info_anlaufstelle`, `umwelt`

`anteil_gewarnt` heißt jetzt „Warnung empfangen“ (Anteil der Anwesenden).

Neue Spalten in `personen.csv`: siehe `survey/variablen_pmt_padm.md`. Zusätzlich kommen `mobil_eingeschraenkt`, `bus`, `pflege`, `strom_geraet` und `medikamente_kuehl` hinzu.

## Kalibrierung

Mit der PADM-Kette kippte das System schon beim Standardwert, in 60 % der Läufe bei Faktor 1. Die Ursache ist die Rückkopplung aus Umweltreiz und Hortkäufen: Schlangen erzeugen Reaktionen, und diese verlängern die Schlangen.

Ich habe `umwelt_schwelle` von 1,0 auf 1,5 gesetzt (erst eine deutlich sichtbare Schlange wirkt als Reiz) und die Kapazitäten nicht verändert. Außerdem gilt jetzt:
- Die Prävalenz von `strom_geraet` ist auf ca. 2 % abgesenkt.
- Akkugeräte erzwingen keinen Notfall mehr.
- Die Anlaufstelle ist vor der Warnung keine Infoquelle.

## Wie sich die Ergebnisse verändert haben

**Kipppunkte (05), sozialer Faktor bei P(Kippen) = 50 %:**

| Szenario | vorher | jetzt | P(Kippen) bei Faktor 1, vorher → jetzt |
|---|---|---|---|
| Stromausfall | 1,28 | **1,34** | 0 % → 7 % |
| + Mobilfunk | 1,23 | **1,01** | 20 % → 47 % |
| + Kältewelle | 0,95 | **0,82** | 53 % → 73 % |
| + Mobilfunk + Kälte | 0,48 | **0,14** | 100 % → 100 % |

- Der Stromausfall allein liegt weiter knapp unter dem Kipppunkt.
- **Der Mobilfunkausfall wiegt jetzt deutlich schwerer.** Ohne App und Cell Broadcast erreicht die Warnung bis 24 h nur 88 % statt 99 %, verstanden wird sie nur von 67 % statt 97 % (die Sirene trägt viel, wird aber schlecht verstanden). Unklare Warnungen schicken Menschen in die Infosuche, und ein Teil davon geht zur Anlaufstelle. Die Anlaufstelle und Apotheke/Arzt (Notruf) werden zum Engpass.
- Die Kombination aus Mobilfunk und Kälte kippt praktisch bei jedem sozialen Einfluss.

**Resilienz (07, Servicegrad-Fläche in h):**

| Szenario | vorher | jetzt |
|---|---|---|
| Stromausfall | 0,04 | 0,07 |
| + Mobilfunk | 0,12 | 0,58 |
| + Kälte | 0,28 | 0,47 |
| + Mobilfunk + Kälte | 1,6 | 4,2 |
| Kaskade | 42 | 44 |

**Neue Befunde (09, Abb. 17–19, `warnreichweite.csv`, `padm_szenarien.csv`):**
- **Erster Kanal bei intaktem Netz:** Cell Broadcast 34 %, App 24 %, Sirene 19 %, soziale Medien 9 %, Radio 10 %.
- **Erster Kanal beim Netzausfall:** Sirene 38 %, Radio 30 %, Nachbarn 21 %.
- **Hortkäufe** machen 6–9 % aller Neuzugänge in Schlangen aus. Sie fallen fast ganz in die ersten 24 h, mit einer Spitze direkt nach der Warnung. Die Warnung erhöht also kurzfristig die Nachfrage, wie im alten Befund, jetzt aber mit Mechanismus.
- **Warnmix:** Nur über die App gewarnt, erreicht die Warnung beim Netzausfall niemanden. Paradox: Dann kippt es *seltener* (20 % statt 43 %), weil auch niemand informationssuchend zur Anlaufstelle geht. Die Kosten tragen die Nichtgewarnten, und das zeigt der Servicegrad nicht. Leistungsmaß und Ziel müssen also zusammenpassen (siehe Nachtrag zu Service- vs. Versorgungsgrad).
- **Kampagne** (Bewältigung +0,5 SD, Vorrat +2 Tage): Der Versorgungsverlust sinkt von 0,11 auf ~0 h, P(Kippen) beim Netzausfall von 43 % auf 20 %. Das ist der wirksamste Hebel.
- **Vertrauen:**
  - Niedriges Vertrauen senkt das Verstehen (63 % statt 68 % beim Netzausfall) und erhöht die Hortkäufe leicht.
  - Hohes Vertrauen erhöht beim Netzausfall die Kippgefahr (87 %). Wer vertraut, beachtet die Warnung und handelt, und das konzentriert die Nachfrage auf dieselben Stunden.
  - Das ist ein Modellbefund unter gesetzten Annahmen und keine Empfehlung gegen Vertrauen.

**Power-Analyse (06, 100 Läufe je Punkt, Abb. 10):**
- Beim neuen Intervall-Design reichen für β Nachbarn ca. 100 Befragte mit 3 Vignetten (Ziel: 80 % der Schätzungen innerhalb ±20 %).
- Die Game-Verschiebung bleibt der Engpass: Sie braucht ca. 400 Befragte (3 Vignetten). Sind die Effekte halbiert, reichen auch 1.600 Befragte nicht für ±20 %. Das 95-%-Intervall schließt 0 aber ab ca. 400 Befragten zu 90 % aus.
- Die Empfehlung N ≈ 1.000 mit 3 Vignetten bleibt also bestehen.

**Survey-Spiel-Kopplung (02 `--spiel-logs`, Marvins Entscheidung):**
- Die Personenmerkmale kommen aus dem SoSci-Export (`personen_echt.csv`), verknüpft über den Teilnahmecode in `sitzung_*_code.csv`.
- Sitzungen ohne Treffer oder mit doppeltem Code werden übersprungen und gezählt.
- Fehlende Werte (SoSci „keine Angabe“) bleiben NaN und werden gemeldet:
  - je Variable im Export
  - je Modell, wer ausgelassen wird
- Nur Ja/Nein-Merkmale, die eine Quelle gar nicht erhoben hat, werden mit Meldung als 0 gesetzt.
- `skalen_reliabilitaet.csv` hat zwei neue Spalten: `n_vollstaendig` und `n_skalenwert`.
- Test mit `game/logs_test`: 15 von 15 Sitzungen verknüpft.

## Was andere Threads anpassen müssen

| Wer | Datei | Was |
|---|---|---|
| A (Spiel) | `game/spiel.py` | Der Bot liest `wahre_parameter["handeln"]` und rechnet mit Logit. Umstellen auf cloglog, siehe `abm.stundenwahrscheinlichkeit`. `schwere_c`/`warnung` entfallen, stattdessen bedrohung, bewaeltigung, warnkanal_app. |
| F (Karte) | `st_augustin/02_simulation_raeumlich.py` | Bricht mit `KeyError: 'schwere_c'` ab. Die eigene Schleifen-Kopie muss den neuen Hazard (cloglog, PMT-Indizes, Warnkanäle) übernehmen. Am einfachsten ist es, die PADM-Teile aus `abm.simuliere` zu importieren oder zu kopieren. `reichweite_ohne_netz` entfällt. |
| B (Web) | JS-Port, `web/vergleich.py` | Hazard und PADM-Kette nachziehen. `daten_einbetten.py` läuft. |
| E (Doku) | `alles_ausfuehren.sh`, README, Report | `09_warnung_padm.py $SCHNELL` nach Schritt 7 aufnehmen. Neue Kipppunkt-Zahlen und Abb. 15–19 einbauen. Neue Befunde: Mobilfunk/Verstehen, Hortkäufe, Kampagne, Warnmix-Paradox. |
| D/Methodik | `survey/codebook_pruefen.py` | Läuft bereits grün mit den neuen Schlüsseln. |

---

# Nachtrag 6, 17.12.2026: Tagesrhythmus, Öffnungszeiten, Ruhezeit, Lager, Nutzen der Warnung

Die Verbesserungen hat Marvin auf Basis von Fs Prüfung der Szenarioverläufe freigegeben. Den alten Stand habe ich nach `_archiv/vor_tagesrhythmus/` verschoben. **Alle neuen Werte sind gesetzte Annahmen.** Jede Mechanik hat einen Aus-Schalter. Sind alle aus und gelten die alten Kapazitäten, rechnet das Modell wie in Nachtrag 5.

## Neue Hilfsfunktionen in `abm.py` (für F importierbar)

| Funktion | Rückgabe |
|---|---|
| `uhrzeit(sz, h)`, `ist_nacht(sz, h)` | Uhrzeit 0–23 bzw. None; True/False |
| `oeffnungsfaktor(sz, a, h)` | 1 offen, sonst `geschlossen_rest[a]` (0 = zu, 0 < x < 1 = Notdienst) |
| `stromfaktor(sz, a, h)` | der alte Strom- bzw. Notstrom-Teil (vorher in `kapazitaet_effektiv`) |
| `warnkapazitaet_faktor(sz, a, h)` | Aufstockung nach der Warnung |
| `kapazitaet_effektiv(sz, a, h)` | round(Kapazität × Strom × Öffnung × Aufstockung) |
| `ruhezeit(sz, rng, vorrat_stunden)` | Ruhestunden je Person |
| `lager_verbrauch(sz, hort)` | Lagereinheiten je Bedienung (1, Hortkauf 1 + horten_extra/nachkauf = 2) |

## Neue Schlüssel in `STANDARD_SZENARIO`

| Schlüssel | Standard | Aus-Schalter | Bedeutung |
|---|---|---|---|
| `startzeit_uhr` | 7 | None | Uhrzeit in Stunde 1 |
| `nacht_von` / `nacht_bis` | 22 / 7 | – | Nachtstunden |
| `nacht_faktor` | 0,15 | 1 | Wahrscheinlichkeit loszugehen nachts × Faktor (auch im Notfall) |
| `oeffnungszeiten` | einkaufen [7, 21], tanken [6, 22], apotheke_arzt [8, 20], anlaufstelle None | None je Service | [auf, zu) |
| `geschlossen_rest` | einkaufen 0, tanken 0, apotheke_arzt 0,2, anlaufstelle 1 | – | Kapazität außerhalb der Öffnungszeit (Notdienst) |
| `ruhe_anteil_vorrat` | 0,3 | None (= feste `ruhe_nach_versorgung` 24 h) | Ruhe = Anteil × Vorrat danach |
| `ruhe_min` / `ruhe_max` / `ruhe_streuung` | 8 / 36 / 0,25 | – | Grenzen, zufällige Streuung ± 25 % |
| `lager` | einkaufen 2.000, tanken 1.300, apotheke_arzt 1.000, anlaufstelle None | None je Service | Bedienungen ohne Nachlieferung, je 2.500 Einwohner |
| `nachlieferung_pro_tag` | alle 0 | – | täglich um 6 Uhr |
| `ausverkauft_malus` | 3,0 | 0 | Zielwahl-Malus, wenn in der Vorstunde ausverkauft |
| `warnung_lenkung` | apotheke_arzt 0,3, anlaufstelle 0,5 | {} | Zusatznutzen für alle, die die Warnung VERSTANDEN haben |
| `warnung_stau_malus` | 1,0 | 0 | Verstanden: Malus für Services mit K > 1 in der Vorstunde |
| `warnung_kapazitaet` | anlaufstelle 2,0, übrige 1,0 | alle 1,0 | Kapazitätsfaktor ab `warnung_ab` + Vorlauf |
| `warnung_kapazitaet_vorlauf` | 6 | – | Stunden bis zur Aufstockung |

Geänderte Werte:
- `kapazitaet` gilt jetzt **pro Öffnungsstunde**: einkaufen 96, tanken 64, apotheke_arzt 56 (×1,6 von 60/40/35). Die Tagesleistung bleibt ähnlich (60 × 24 ≈ 96 × 14). Anlaufstelle 10 (rund um die Uhr).
- `kaelte_abreise_bonus` 0,3 → 0,6. Der Wert ist eine Annahme ohne Datengrundlage, plausibel sind 0 bis 1. Er gehört in eine Vignette.

## Geänderte Schritte der Schleife

- **0 (neu):** Uhrzeit, Nacht und Öffnungsfaktor je Service. Um 6 Uhr kommt die Nachlieferung.
- **1b Umweltreiz:** Er gilt bei „K > umwelt_schwelle in der Vorstunde“ oder wenn ein Service **eingeschränkt** ist (Strom fehlt oder ausverkauft). Reguläre Schließzeiten zählen nicht. *(Die Definition wie in der Vignette folgt in Nachtrag 7.)*
- **5 Entscheiden:** Nachts wird p × `nacht_faktor` gerechnet, das gilt nach allen Regeln, auch im Notfall.
- **7 Ziel:**
  - Es gibt den Malus `ausverkauft_malus` und, für alle, die die Warnung verstanden haben, `warnung_lenkung` und `warnung_stau_malus`.
  - Wer ein Ziel wählt, das außerhalb der Öffnungszeit liegt, geht diese Stunde nicht los (er wartet auf die Öffnung). Ausnahme: Ein Notdienst wird von **medizinisch Dringenden** genutzt. Das sind Agenten ohne Vorrat mit Medikamenten, mit Gerät oder nach Verdrängen.
  - Hortkäufe gibt es nur, wenn der Supermarkt offen ist. Abreisende tanken vorher nur, wenn die Tankstelle offen ist.
- **8 Versorgung:**
  - Bedient wird bis Kapazität UND Lager. Ein Hortkauf verbraucht 2 Einheiten, eine Auskunft keine.
  - Bei Schließung heißt es Heimgehen und Wiederkommen zur Öffnung; das sind die Abgewiesenen.
  - Am Notdienst gehen die Nicht-Dringenden heim.
  - Bei leerem Lager: Kapazität 0, die Wartenden gehen heim und versuchen es nach `ruhe_nach_aufgeben` wieder.
  - Kritikalität zur Schließzeit = 0.
- **Ruhe:** `ruhezeit()` statt fester 24 h.

**Neue Spalten:** `uhrzeit`, `nacht`, `abgewiesen_<a>`, `lager_<a>`. `kapazitaet_eff_<a>` enthält jetzt Öffnung, Aufstockung und leeres Lager.

Für F: Die Kapazität je Typ und Ort ist F zufolge Sache der Karte. Das Lager je Ort ist der Anteil des Orts an `lager[a]`, analog zur Kapazität.

**Sonstiges:**
- 07 zeigt in der Kaskadengrafik jetzt `stromfaktor` (ohne Nacht).
- 09 `--schnell` schreibt in `*_rauchtest`.
- In der Legende von Abb. 06 steht jetzt „nur Sirene, Radio, Nachbarn“.

## Ergebnisse

| Szenario | Kipppunkt Nachtrag 5 | jetzt | P(Kippen) bei Faktor 1 |
|---|---|---|---|
| Stromausfall | 1,34 | **1,42** | 0 % |
| + Mobilfunk | 1,01 | **1,28** | 0 % |
| + Kältewelle | 0,82 | **1,18** | 33 % |
| + Mobilfunk + Kälte | 0,14 | **0,77** | 80 % |

Die Rangfolge bleibt, die Kombination ist am kritischsten. Die Abstände sind aber kleiner, weil die Warnung jetzt verteilt: Gewarnte meiden Staus und die Anlaufstelle wird aufgestockt.

**Nutzen der Warnung (09, Abb. 19, über den Versorgungsgrad):**

| | Mobilfunk intakt | Mobilfunkausfall |
|---|---|---|
| Versorgungsverlust mit Warnung | 0,57 h | 0,63 h |
| Versorgungsverlust ohne Warnung | 0,73 h | 0,76 h |
| P(Kippen) mit Warnung | 3 % | 10 % |
| P(Kippen) ohne Warnung | 20 % | 83 % |

Die Warnung erhöht kurzfristig die Last an einzelnen Services, das ist der Servicegrad. Sie verbessert aber die Versorgung. Die Lesart „Warnungen schaden“ ist damit nicht mehr möglich. Der stärkste Hebel bleibt die Vorsorgekampagne mit einem Versorgungsverlust von ≈ 0,03 h.

**Resilienz (07):** Bei Strom bis Kälte liegt die Servicegrad-Fläche jetzt bei 0,3–0,9 h, durch Morgenspitzen nach der Nacht. Die Versorgungsgrad-Fläche liegt bei 0,6–0,7 h.

In der Kaskade (Szenario 6) ist der Versorgungsverlust 2,2 h. Der Servicegrad-Verlust ist 18 h statt 44 h, weil nachts kaum jemand ansteht und die Stunden ohne Nachfrage als voll bedient zählen.

**Lager:** Im Standard werden gut 80 % des Supermarkt-Bestands verbraucht. Bei hohem sozialem Einfluss, Kälte oder Horten können die Regale am 3. Tag leer sein.

---

# Nachtrag 7 (17.12.2026): Befunde aus Review 2 behoben

Auftrag: alle Befunde aus `report/review_2.md`, die Paket C betreffen. Der alte Stand liegt in `_archiv/vor_review2/` (Skripte, `daten/`, `ergebnisse/`). Alle Daten bleiben simuliert.

## Was sich ändert, Befund für Befund

| Befund | Vorher | Jetzt |
|---|---|---|
| K1 Beachten/Verstehen | bei jedem stündlichen Empfang neu gewürfelt, nach 24 h beachteten 98 % | **einmal je Agent** gewürfelt (Personeneigenschaft); Verstehen setzt Beachten voraus. Nach 24 h beachten 69 %, verstehen 47 %. Vertrauen −1/+1 ändert „verstanden“ jetzt von 15 % auf 78 % |
| K2 Warnung doppelt abgezinst | Kanal-Koeffizient × P(beachten) | Hazardmodell schätzt `warnung_x_beachten` (Warnung × beachten_c). Das ABM filtert nur nach **Empfang** und addiert Kanal-Wirkung + `warnung_x_beachten · beachten_c` |
| K3 Vorrat doppelt | aktueller, sinkender Vorrat im Hazard | Hazard nutzt den **Vorrat zu Beginn** (wie Survey/Spiel). Der sinkende Vorrat wirkt nur über die Notfallregel |
| K4 Reaktion | abwarten = adaptiv; Hortphasen zusätzlich; 2,5 Züge je Agent addierten Episoden | Reaktion ist ein **Zustand**. Neubewertung nur bei Beginn, erster Warnung, Umweltreiz, Kälte und Ende der Infosuche. Sie wirkt mit **geschätzten** Koeffizienten auf die Rate (01 erzeugt das so, 02 schätzt es). Hortphasen (`horten_p/_stunden/_ruhe`) und `verdraengen_stunden` sind entfernt. Geblieben ist nur die Annahme zur Menge eines Hortkaufs (`horten_extra_tage`, `horten_tanken_anteil`) |
| K5 zirkuläre Recovery | Effekte auf beobachteten Skalen, tau-äquivalente Items | Effekte auf **latenten** Konstrukten. Items aus einem Faktormodell mit Ladungen 1,15/1,0/0,85, Akquieszenz, Methodenfaktor Belohnung/Kosten und Person×Vignette-Varianz (die letzten drei kennt das Schätzmodell nicht). 02 nutzt **Regressions-Faktorwerte** (skalen.py). Recovery jetzt auch fürs Ziel-MNL und ausdrücklich als Verifikation, nicht Validierung beschriftet |
| K6 Tanken ohne Auto | 10,7 % der Nicht-Autofahrer tankten | Verfügbarkeit: tanken nur mit Auto, in 01 und im ABM (`param["verfuegbarkeit"]`) |
| PMT Furcht | gemessen, wirkte nicht | `furcht_c` im Hazardmodell und in der Reaktion |
| PADM Akteure | Hilfsorg./Medien ungenutzt | `vertrauen_hilfsorg_c` → Zielwahl Anlaufstelle; `vertrauen_medien_c` → Reaktion informieren; neu `verantwortung_behoerden_c` (Einzelitem AK01_07) → abwarten |
| PADM Zielwahl | nur Soziodemografie | + Vertrauen Hilfsorg. und Handlungskosten (`kosten_c` → seltener Gebiet verlassen) |
| PADM Infosuche | ohne Rückkopplung | Ende der Infosuche löst eine **Neubewertung** aus; Infosuche ist eine 3-Item-Skala |
| Umweltreiz | Schlange mit K > 1,5 | wie die Vignette: Supermarkt oder Tankstelle wegen des Ausfalls zu/stark eingeschränkt (Strom-Kapazität < 50 %) oder ausverkauft. Nachtschließung und Schlangen zählen nicht |
| Nachbarn | Anteil der letzten 24 h | wie die Vignette: **kumulativ** seit Beginn, gekappt bei 0,75 |
| W4 CFA/Invarianz/HTMT | nur Korrelationsmatrix | CFA aller 13 Mehr-Item-Skalen mit **semopy** (CFI, TLI, RMSEA, SRMR), Omega aus der CFA, **HTMT**, **Messinvarianz** nach Alter (<60/≥60, konfigural vs. metrisch); Reihenfolge-Effekt `slot_2/3` im Hazard; Cluster-SE in beiden MNL |
| W5 Unsicherheit Kipppunkt | lineare Interpolation, kein Intervall | logistische Kurve per ML, **Bootstrap**-Intervall, dazu **Parameterzüge** aus der Kovarianzmatrix des Hazardmodells; Wilson-Intervalle für P(Kippen) in 09 |
| W2 nur echte Daten | – | `02_auswertung.py --nur-echt` liest `survey/export/*_echt.csv`, Messmodell nur aus echten Befragten, keine Recovery |

Noch offen (bewusst): Person×Vignette-Effekt wird nur simuliert, nicht geschätzt (zweite Ebene im eigenen Schätzer wäre nötig; die Recovery zeigt, dass die Verzerrung klein bleibt). Skalare Invarianz und ordinale CFA stehen im lavaan-Skript des Methodik-Threads. W9 (Kipppunkt × Kapazität 80–150 %) ist nicht gerechnet.

## Neue und geänderte Dateien

- `skalen.py`: Messmodell (Ein-Faktor-ML je Skala, Zweier-Skalen tau-äquivalent), Regressions-Faktorwerte, Indizes mit latenter SD 1. Neue Spalten in `personen_skalen.csv`: `<skala>_fw`, `info_suche_m`, `beachten_c`, `verstehen_c`, `vertrauen_hilfsorg_c`, `vertrauen_medien_c`, `verantwortung_behoerden_c`, `kosten_c`.
- `01`: neue Personenspalten am Ende (`verantwortung_behoerden`, `info_suche_2`, `info_suche_3`), `game_long.csv` mit `reaktion`, `reaktion_detail` (Wunsch an Paket A: Reaktionsfrage im Spiel; ohne sie nimmt 02 den Erwartungswert).
- `02`: neue Ausgaben `cfa_ladungen.csv`, `htmt.csv`, `messinvarianz_alter.csv`; `parameter.json` mit neuen Schlüsseln (unten). Neues Paket `semopy==2.3.11` in `requirements.txt`.
- `hazard_modell.py`: gibt zusätzlich `vcov` zurück.
- `05`: Abschnitt E, Abbildung `20_kipppunkt_unsicherheit.png`, `kipppunkte.csv` mit `kipppunkt_logistisch`, `ki95_bootstrap_*`, `ki95_parameter_*`; jetzt auch `--schnell` (alle Ausgaben `_rauchtest`).
- `09`: `padm_szenarien.csv` mit `p_kipp_ki95_unten/oben`.

## Neue Schlüssel

**`parameter.json`:** `handeln.warnung_x_beachten`, `handeln.furcht_c`, `handeln.reaktion_informieren/abwarten/horten/verdraengen`, `handeln.slot_2/3` (im ABM 0); `aktion.<ziel>.vertrauen_hilfsorg_c`, `aktion.<ziel>.kosten_c` (tanken ohne `auto`); `verfuegbarkeit` = {"tanken": "auto"}; `reaktion.<r>.vertrauen_medien_c`, `.verantwortung_behoerden_c`, `.nachbarn`; `padm.beachten_steigung`; `handeln_kovarianz` {namen, matrix}; `messung` {cfa, reliabilitaet_omega}.

**`STANDARD_SZENARIO`:** neu `nachbarn_modus` ("kumulativ"/"sichtbar"), `nachbarn_max` 0,75, `umwelt_kapazitaet_schwelle` 0,5, `umwelt_services` [einkaufen, tanken]; `kapazitaet.anlaufstelle` 10 → 12. Entfernt: `horten_p`, `horten_stunden`, `horten_ruhe`, `verdraengen_stunden`, `umwelt_schwelle`.

**Neue Ausgabespalten von `simuliere()`:** `anteil_abwarten`, `nachbarn_mittel`. `anteil_horten`/`anteil_verdraengen` sind jetzt Anteile im Reaktionszustand.

## Ergebnisse

**Messung:** CFA CFI 0,998, RMSEA 0,006, SRMR 0,024. Omega 0,68–0,83. Alpha liegt jetzt (kongenerisch) leicht unter Omega. HTMT höchstens 0,65. Metrische Invarianz nach Alter hält (ΔCFI +0,003).

**Recovery:** 95 % der 101 wahren Werte liegen im 95-%-Intervall (Hazard 96 %, Reaktion 94 %, Ziel 97 %, PADM 75 %). Sichtbare Verzerrungen durch die eingebaute Fehlspezifikation: `furcht_c` 0,03 statt 0,20 (Furcht hängt eng mit der Bedrohung zusammen, Akquieszenz trifft beide), `abwarten · verantwortung` 0,15 statt 0,40 (Einzelitem: Messfehler nicht korrigierbar, das ist die erwartete Abschwächung).

**ABM:** Reaktion abwarten senkt die Rate (−0,81), horten erhöht sie (+0,72). Hortkäufe sind 7 % der Nachfrage (Kälte 10 %).

**Kipppunkte (05, sozialer Faktor; Bootstrap-Intervall; Intervall über Parameterzüge):**

| Szenario | Kipppunkt | Bootstrap 95 % | mit Schätzunsicherheit |
|---|---|---|---|
| Strom | 1,55 | 1,51–1,60 | 1,49–1,76 |
| + Mobilfunk | 1,28 | 1,22–1,33 | 1,06–1,53 |
| + Kälte | 1,22 | 1,16–1,29 | 0,80–1,48 |
| beides | 0,61 | 0,55–0,68 | 0,30–0,79 |

Die Reihenfolge bleibt wie vorher. Neu: Beim Kälteszenario schließt das Intervall den geschätzten Wert 1 ein. Mit der Schätzunsicherheit lässt sich also nicht ausschließen, dass die Kälte allein schon kippt.

**09:** Ohne Warnung kippt das System in 60 % der Läufe (Wilson 42–75 %), mit Warnung in 0 % (0–11 %). Vertrauen wirkt jetzt sichtbar auf das Verstehen.

## Nachtrag 7b: Verhaltens- und Kapazitätseffekt der Warnung getrennt

Hinweis aus Paket F: Der Unterschied „kippt ohne Warnung, nicht mit Warnung“ kam fast ganz von der angenommenen Verdopplung der Anlaufstelle nach der Warnung (`warnung_kapazitaet`). Darum gibt es den neuen Schlüssel `aufstockung_ab`: "warnung" (Standard, wie bisher), None (nie) oder eine Stunde (auch ohne Warnung). 09 zeigt zwei neue Varianten.

| Variante (Mobilfunk intakt, 30 Läufe) | P(Kippen) [Wilson 95 %] | Versorgungsverlust (h) |
|---|---|---|
| Warnung + Aufstockung (Standard) | 0 % [0–11] | 0,67 |
| Warnung ohne Aufstockung | 93 % [79–98] | 0,70 |
| Aufstockung ohne Warnung | 0 % [0–11] | 0,99 |
| weder noch | 60 % [42–75] | 1,00 |

Mit Mobilfunkausfall ab 8 h ergibt sich dasselbe Bild: Warnung ohne Aufstockung 100 %, Aufstockung ohne Warnung 0 %.

05 und 07 rechnen weiter mit Warnung und Aufstockung (Standard). Die Kipppunkte dort gelten also mit der Annahme, dass die Stadt die Anlaufstelle verdoppelt.

**Formulierung für den Report (E):**
Im Modell wirkt eine Warnung auf zwei getrennten Wegen. Der Verhaltenseffekt: Gewarnte Menschen versorgen sich besser. Der Versorgungsverlust sinkt von 1,0 auf 0,7 Stunden. Gleichzeitig steigt aber kurzfristig die Nachfrage, vor allem an der Anlaufstelle. Ohne zusätzliche Kapazität erhöht die Warnung deshalb sogar die Wahrscheinlichkeit, dass ein Service kippt (93 % statt 60 %). Dass das System mit Warnung stabil bleibt, liegt fast ganz am Kapazitätseffekt: an der angenommenen Verdopplung der Anlaufstelle nach der Warnung. Diese Aufstockung ist eine gesetzte Annahme, keine Messung. Die Konsequenz für die Praxis: Eine Warnung muss mit zusätzlicher Kapazität an den Anlaufstellen geplant werden, sonst verlagert sie das Problem. Alle Werte sind simuliert.

---

# Nachtrag 8 (17.12.2026): Innentemperatur statt Kälte-Sprung

Anlass: Marvins Frage, warum die Heizung erst mit der Kältewelle ausfällt. Fast alle Heizungen, auch Gas und Öl, brauchen Strom für Pumpe und Steuerung. Bisher spielte Kälte vor Stunde 36 keine Rolle, danach wirkten feste Zuschläge in voller Stärke. Der alte Stand liegt in `_archiv/vor_innentemperatur/`.

**Neu:**
- **Gemeinsame Szenariodatei `daten/szenario.json`** (Review 3, T6). Sie enthält Startzeit, Außentemperatur (tags 3 °C, nachts 0 °C, hell 8–17 Uhr), Abkühlparameter und die Kältewelle (ab h36, tags −8 °C, nachts −12 °C). `abm.py` liest sie beim Import mit `szenario_datei_laden()`. Spiel, Survey, Karte und Web sollen dieselbe Datei lesen.
- **Innentemperatur je Haushalt ab Stunde 0.** Newtonsche Abkühlung T_innen → T_außen mit exp(−1/τ) pro Stunde. τ ist je Haushalt gleichverteilt zwischen 60 und 150 h (Altbau bis gedämmter Neubau). Wer einen Ofen hat (`heizung_ohne_strom`), hält 18 °C. Alle Werte sind Annahmen. Zur Einordnung: TAB-Bericht Petermann et al. 2011 (Quelle vor Veröffentlichung prüfen).
- **Kältegrad** g = (16 − T_innen)/4, begrenzt auf 0 … 2 (0 bei ≥ 16 °C, 1 bei 12 °C, 2 bei ≤ 8 °C). Davon hängen ab:
  - Wärmestube: + 0,5 · g
  - Abreise: + 0,6 · g
  - Arzt: + 0,3 · 2 · Kältegrad unter 12 °C
  - Verbrauch: × (1 + 0,25 · min(g, 1))
  - Bedrohung: + 0,5 · min(g, 1)
- Die Agenten bewerten ihre Reaktion neu, wenn die eigene Wohnung zum ersten Mal unter 16 °C oder unter 12 °C fällt.
- **Neue Schlüssel in `STANDARD_SZENARIO`:** `temperatur_aussen`, `temperatur_aussen_nacht`, `tag_von_uhr`, `tag_bis_uhr`, `temperatur_start`, `tau_min`, `tau_max`, `heizung_ohne_strom_temperatur`, `warm_schwelle`, `kalt_schwelle`, `kaelte_temperatur_aussen`, `kaelte_temperatur_aussen_nacht`. Die Schlüssel `kaelte_verbrauch`, `kaelte_schwere`, `kaelte_*_bonus` bleiben, wirken jetzt aber je Einheit Kältegrad. `kaelte_ab` schaltet nur noch die kältere Außentemperatur.
- **Neue Ausgabespalten:** `temperatur_innen_mittel`, `anteil_unter_16`, `anteil_unter_12`, `temperatur_aussen`.

**Ergebnisse (simuliert):**
- Innentemperatur im Mittel: 16,4 °C nach 24 h, 12,2 °C nach 72 h; mit Kältewelle 9,4 °C nach 72 h.
- Unter 12 °C nach 72 h: 60 % der Haushalte, mit Kältewelle 76 %.

| Szenario | Kipppunkt (logistisch) | Bootstrap 95 % | mit Schätzunsicherheit | vorher |
|---|---|---|---|---|
| Strom | 1,15 | 1,08–1,22 | 0,95–1,29 | 1,55 |
| + Mobilfunk | 0,65 | 0,59–0,71 | 0,54–0,87 | 1,28 |
| + Kälte | 0,92 | 0,86–0,98 | 0,61–1,12 | 1,22 |
| beides | 0,40 | 0,34–0,46 | 0,22–0,51 | 0,61 |

Das Grundszenario liegt jetzt nahe an der Kante: Bei Faktor 1 kippt es in einem Drittel der Läufe, immer an der Anlaufstelle (Wärmestube) am dritten Tag. Ich habe bewusst **nicht** neu kalibriert, weil Review 3 (Notstrom, Netzkurve) die Zahlen ohnehin noch einmal verschiebt. In 09 kippt der Standard mit Warnung jetzt in 37 % der Läufe, ohne Warnung in 100 %. Die Kampagne senkt das auf 0 %.

---

# Nachtrag 9 (17.12.2026): Realistischer Ablauf (Review 3) und Szenario-Set S1–S8

Auftrag: Marvin hat alle Modell-Befunde aus `report/review_3_logik.md` und die BBK-Notfallvorsorge freigegeben. Der alte Stand liegt in `_archiv/vor_nachtrag9/`. Alle Daten bleiben simuliert. Alle neuen Zahlen sind gesetzte Annahmen; sie stehen mit ihrer Begründung und den Quellen („zu prüfen“) in `daten/szenario.json`.

## Gemeinsame Szenariodatei `daten/szenario.json`

ABM, Spiel (A), Survey (Methodik), Karte (F) und Web (B) lesen dieselben Werte. Die Schlüssel sind mit A und dem Methodik-Thread abgestimmt:

- `start_uhr`, `oeffnungszeiten`, `geschlossen_rest`
- `temperatur`, `kaeltewelle` (siehe Nachtrag 8)
- `netz`:
  - `verfuegbarkeit` [[0,1.0],[1,0.5],[2,0.25],[8,0.1]] als Stufen
  - `mast_block_zellen` 10
  - `akku_*` (Handy-Akku 30–100 %, 2 %/h mit Netz, 3 %/h ohne)
- `notstrom`:
  - `anteil` (Supermarkt 0,15, Tankstelle 0,08, Apotheke 0,25, Anlaufstelle 1,0)
  - `diesel_stunden` 48, `diesel_nachschub` [anlaufstelle], `rest_ohne_strom`
- `wasser`: `leitung_aus_ab_stunde` 24, `verfuegbarkeit` [[0,1],[24,0.6],[36,0.4]], `anlaufstelle_bonus`
- `bargeld`: `einkauf_euro` 40, `karte_braucht_netz` true, `ohne_bargeld_erfolg` 0,3
- `sirene.reichweite` 0,6
- `bbk`: `wasser_liter_pro_person_tag` 2, `vorrat_tage_empfohlen` 10
- `szenarien`: eine Liste mit `id`, `name`, `kontext` und `abm` (Overrides für `simuliere`)

`abm.py` liest die Datei beim Import (`szenario_datei_laden`). Neu ist `abm.szenarien_laden()` für die Szenarien.

## Szenarien

| ID | Name | Kontext | ABM-Override |
|---|---|---|---|
| S1 | Grundszenario | 72 h im Januar ab 7 Uhr; Auskühlung, gestufter Netzausfall, wenig Notstrom, Wasser fällt ab 24 h aus, Warnung ab 12 h, danach verstärkt die Stadt die KAT-Leuchttürme | – |
| S2 | + Kältewelle | ab 36 h tags −8 °C, nachts bis −12 °C | `kaelte_ab` 36 |
| S3 | Robuster Mobilfunk | Politik-Hebel: alle Masten mit 72 h Notstrom | `netz_kurve` [[0,1],[72,1]] |
| S4 | Starker Herdeneffekt | Gerüchte, Hamsterkäufe: Nachbar-Effekt × 2 | `sozial_faktor` 2 |
| S5 | Keine offizielle Warnung | keine Warnung, keine Verstärkung | `warnung_ab` None |
| S6 | Warnung, Anlaufstellen nicht verstärkt | Personal von Feuerwehr und Hilfsorganisationen selbst gebunden | `aufstockung_ab` None |
| S7 | Vorsorge nach BBK | alle Haushalte mit 10 Tagen Essen und Wasser, Batterieradio, Bargeld | `bbk_vorsorge` True |
| S8 | Worst Case | Kälte + Herdeneffekt + keine Verstärkung | alle drei |

Warnmix, Kampagne und Vertrauen bleiben Regler (in 09 auf S1 angewendet).

## Mechanik im ABM

- **Mobilfunk:**
  - Jeder Mast deckt 10 × 10 Zellen ab. Ein toter Mast bleibt tot.
  - Netz hat nur, wessen Mast läuft und wessen Akku nicht leer ist.
  - Davon hängen ab: App, Cell Broadcast, soziale Medien, Internet-Infosuche, der Notruf-Bonus der Anlaufstelle und der Bonus für Arzt/Apotheke.
  - Mit Auto halbiert sich der Akkuverbrauch; an der Anlaufstelle lädt man voll.
  - `netzausfall_ab` bleibt als Schalter für „gar kein Netz“.
- **Notstrom:** wie in `stromfaktor`, aber realistisch.
  - Nach 48 h ist der Diesel leer, außer an der Anlaufstelle.
  - Ein Service ganz ohne Kapazität (z. B. Tankstellen nach Diesel-Ende) ist dunkel und erkennbar zu. Wie bei der Nachtschließung geht niemand hin.
- **Wasser:**
  - Haushalte verlieren das Leitungswasser nach der Stufenkurve, Wohnungen ab dem 4. Stock zuerst (Spalte `stockwerk`, MA12).
  - Danach zehren sie vom Wasservorrat (`wasser_tage`).
  - Wer weder Leitung noch Vorrat hat, ist in einer Versorgungslücke wie bei leerem Lebensmittelvorrat. Die Trinkwasserausgabe an der Anlaufstelle bekommt einen Bonus.
- **Bezahlen:**
  - Geldautomaten gehen nicht.
  - Karte geht nur, wo der Mast am Standort läuft (Wahrscheinlichkeit = Netzanteil).
  - Wer zu wenig Bargeld hat (`bargeld_euro` < 40 €), kauft nur mit Wahrscheinlichkeit 0,3. Danach meidet die Person Läden (Malus 1,5).
- **Sirene:** erreicht nur 60 % (Hörbereich).
- **BBK (S7):** Vorrat und Wasser auf mindestens 10 Tage, Batterieradio und Bargeld für alle.
- **Neue Ausgabespalten:** `anteil_netz`, `anteil_akku_leer`, `anteil_ohne_leitungswasser`, `anteil_ohne_wasser`, `kauf_ohne_geld`. Der Versorgungsgrad zählt fehlendes Wasser als Lücke.

## Kippen und Kalibrierung

Mit realistischem Notstrom haben Supermarkt, Tankstelle und Apotheke nur noch einen Bruchteil ihrer Kapazität. Sie sind in **jedem** Szenario überlastet, im Grundszenario auf bis zu ein Vielfaches. Das ist erwartbar und deckt sich mit Berichten von Schlangen und Barverkauf.

Ein Kipppunkt über „irgendein Service“ hätte darum keine Aussagekraft mehr. Seit Nachtrag 9 bezieht sich „gekippt“ auf die **Anlaufstelle (KAT-Leuchtturm)**, also die Stelle, die die Stadt plant und steuern kann: 3 h am Stück K > 1. Dafür gibt es `abm.KIPP_SERVICES`, `abm.kipp_stunde()` und `abm.gekippt()`; 05 und 09 nutzen sie. Die Überlastung der Läden steht im Servicegrad und in der Kritikalitäts-Heatmap.

Die Anlaufstelle bündelt jetzt Notruf, Information, Trinkwasser, Handy laden und Wärmestube. Ihre Kapazität steigt deshalb von 12 auf 50 pro Stunde (nach der Warnung × 2). Der Wert ist so gewählt, dass S1 knapp unter dem Kipppunkt liegt. Das ist eine Kalibrierung, keine Messung.

## Ergebnisse (simuliert)

**Kipppunkte (05; sozialer Faktor, bei dem die Anlaufstelle in 50 % der Läufe kippt):**

| Szenario | Kipppunkt | P(Kippen) bei Faktor 1 |
|---|---|---|
| S1 Grundszenario | 1,51 (logistisch 1,65; Bootstrap 1,58–1,74; mit Schätzunsicherheit 1,46–1,84) | 0 % |
| S2 + Kältewelle | 1,43 (logistisch 1,50; mit Schätzunsicherheit 1,26–1,60) | 7 % |
| S3 Robuster Mobilfunk | kippt bis Faktor 3 nicht | 0 % |
| S5 Keine Warnung | 0,68 | 100 % |
| S6 Anlaufstellen nicht verstärkt | 0,02 | 100 % |
| S7 Vorsorge nach BBK | kippt bis Faktor 3 nicht | 0 % |

Bei sehr hohem sozialem Faktor (> 2,5) sinkt die Kipp-Wahrscheinlichkeit in S1 und S2 wieder leicht. Dann reisen mehr Menschen ab, und mehr bleiben in den überfüllten Läden hängen.

**Szenarienvergleich (09, 30 Läufe):**

| Szenario | gewarnt 24 h | verstanden 24 h | P(Kippen) | Versorgungsverlust (h) | abgereist 72 h |
|---|---|---|---|---|---|
| S1 | 87 % | 39 % | 0 % | 7,8 | 13 % |
| S2 | 87 % | 39 % | 3 % | 7,7 | 14 % |
| S3 | 99 % | 46 % | 0 % | 6,9 | 13 % |
| S4 | 87 % | 39 % | 90 % | 9,7 | 15 % |
| S5 | 0 % | 0 % | 100 % | 7,6 | 10 % |
| S6 | 87 % | 39 % | 100 % | 8,1 | 14 % |
| S7 | 100 % | 47 % | 0 % | 0,3 | 4 % |
| S8 | 87 % | 39 % | 100 % | 10,3 | 16 % |

- **Notstrom an den Läden ist der größte Hebel für die Versorgung (07).** Mit vollem Notstrom wie bisher läge der Versorgungsverlust in S1 bei 1,4 h statt 7,8 h.
- **Vorsorge nach BBK (S7)** senkt ihn auf 0,3 h. Die Kampagne (+2 Tage, +0,5 SD Bewältigung) senkt ihn auf 2,8 h.
- **Kipppunkt und Warnung:** Ohne Verstärkung der Anlaufstellen (S6) kippt das System schon ohne sozialen Einfluss. Ohne Warnung (S5) kippt es auch, weil dann auch die Verstärkung fehlt. Die Verstärkung allein, ohne Warnung, kippt nicht.
- Weil die App ohne Netz kaum ankommt, erreicht die Warnung nach 24 h trotzdem 87 %: über Sirene, Radio und Nachbarn.
- **Vertrauen:** Bei hohem Vertrauen verstehen 65 % die Warnung. Die Anlaufstelle kippt dann aber in 23 % der Läufe, weil mehr Menschen der Lenkung dorthin folgen.

## Offen (bewusst)

- Dunkelheit als eigener Dämpfer (T7).
- Kühlpflichtige Medikamente (L8).
- ÖPNV und Ampeln (L10).
- Aushänge und Lautsprecherwagen als eigener Warnkanal (L11).
- Wiederversorgung vor 72 h (L4) ist nicht modelliert; das ABM geht von 72 h aus.
- 01 schätzt keine Effekte der neuen BBK-Merkmale. Sie wirken im ABM nur über die Mechanik (Wasser, Bargeld, Radio).

---

# Nachtrag 10 (17.12.2026): Annahmen begründet, Ketten geprüft, Statistik korrigiert, Kalibrierung an Berlin 2025

Auftrag: Marvin wollte, dass jede Annahme begründet ist, alle Ketten logisch stimmen und die Statistik geprüft ist. Grundlage sind `report/annahmen_register.md`, `report/ketten_pruefung.md`, `report/statistik_pruefung.md` und `kontext/empirie_stromausfaelle.md`. Der alte Stand liegt in `_archiv/vor_nachtrag10/`. **Alle Daten bleiben simuliert.**

## 1 Jede Annahme mit Begründung (`daten/szenario.json`)

Jeder Block hat jetzt ein Feld `begruendung` mit `typ`, `begruendung` und `quelle`:
- `typ` ist Literatur, Annahme, kalibriert (alt) oder kalibriert (an Messwert).
- `quelle` ist eine URL bzw. Literaturangabe, sonst „eigene Annahme“, bei unsicherer Quelle mit „(prüfen)“.

Neu ist der Block `abm_annahmen` mit `wert`, `typ`, `begruendung` und `quelle` für alle gesetzten ABM-Zahlen. `abm.py` liest ihn beim Import; die Werte in `abm.py` sind nur noch Rückfall.

## 2 Korrekturen aus dem Annahmen-Register

| Größe | vorher | jetzt | Begründung (Kurzform) |
|---|---|---|---|
| Warnung | 12 h | **3 h** | Berlin 2026: erste MoWaS-Warnung nach 2 h 45 min. 12 h ist jetzt Szenario S9. |
| Notstrom Supermarkt / Tankstelle / Apotheke | 15 / 8 / 25 % | **8 / 2 / 5 %** | Keine Pflicht, keine Zählung. Tankstellen mit Notstrom bedienen vor allem Einsatzkräfte (Bayern Drs. 18/27449). |
| Diesel | 48 h | **20 h** | Berlin 2026: 1.800 l reichten in einer Klinik etwa 20 h. Der Wert ist auf Läden übertragen. |
| Restbetrieb Supermarkt | 30 % | 15 % | Ohne Kassen, Kühlung und Türen geht nur Barverkauf an der Tür. |
| Wasser | 60 % ab 24 h, 40 % ab 36 h | **95 % ab 24 h, 85 % ab 48 h**, ab 6. Stock zuerst | In Köpenick 2019 und Berlin 2026 blieb die Wasserversorgung stabil. |
| Anlaufstelle | 50, kalibriert auf „knapp nicht kippen“ | **13, hergeleitet** | 4 Kräfte × 12 Anliegen/h = 48 je Leuchtturm; 2.500 Agenten sind 27 % eines Leuchtturm-Gebiets. Ob das reicht, ist jetzt ein **Ergebnis** (05). |
| Leuchtturm besetzt | ab 0 h | ab 2 h | Die Freiwillige Feuerwehr muss erst alarmiert werden. |
| Vorräte (01) | Gamma, kaum jemand > 10 Tage | 15 % haben 7–14 Tage | BBK-Erhebung 2016: 16,6 % mit Zwei-Wochen-Vorrat (Original prüfen). |
| PMT-Gewichte (01) | Bedrohung 0,35, Bewältigung 0,15 | **0,20 / 0,35** | Meta-Analysen: Bewältigung wirkt stärker (Floyd et al. 2000, Milne et al. 2000). |
| Batterieradio (01) | Mittel 24 % | **≈ 50 %** | Spanien 2025: 49,6 % (Original prüfen). |

Neu im Modell:
- **Lautsprecherwagen und Aushänge** als Kanal: tags, ab 2 h nach der Warnung, 5 % je Stunde (Berlin: Hauptweg, aber nur „ein Teil“ erreicht).
- **Dunkelheit:** außerhalb 8–17 Uhr Rate × 0,6.
- **Szenarien S9 und S10:**
  - S9 Späte Warnung (12 h).
  - S10 Besonnene Bevölkerung (Nachbar-Effekt × 0,5, wie in Köpenick 2019 berichtet).

## 3 Informationskette und Akutfälle (Marvins Frage)

**Informationskette:**
- App, Cell Broadcast und Social Media erreichen jemanden nur, wenn der eigene Mast läuft und der Handy-Akku nicht leer ist.
- **Powerbank** (Survey `vorsorge_powerbank`): eine Ladung Reserve.
- Radio hören nur:
  - wer ein Batterie- oder Kurbelradio hat (Survey; zählt auch zum BBK-Index);
  - wer gerade im Auto sitzt: nach einer Fahrt, oder 5 % je Stunde, die sich bewusst ins Auto setzen.
- Sirene: 60 % sind im Hörbereich. Sie sagt nicht, was zu tun ist, und **verrät nicht, wo der Leuchtturm ist**.
- **Wer die Leuchttürme kennt:**
  - Bekannt sind sie nur, wenn man sie laut Survey kennt oder eine Text- bzw. Sprachwarnung bekommen hat.
  - Alle anderen haben einen Abschlag in der Zielwahl.
  - Ohne Warnung (S5) nutzen nur 0,1 % die Leuchttürme.
- **Umweltreiz je Person:** Dass die Läden zu sind, weiß nur, wer selbst unterwegs war, wessen Nachbarn losgingen oder wer gewarnt wurde. Vorher galt der Reiz ab Stunde 1 für alle.

**Akutfälle:**
- **Rate:** 1 % je Person und Tag, in Haushalten mit Kindern doppelt so viel.
- **Zu Hause gelöst:** Die Hausapotheke (Survey) löst die Hälfte der Fälle.
- **Verlauf eines Falls:**
  - 30 % sind schwer:
    - Mit Netz geht der Notruf von zu Hause, ohne Netz über den Leuchtturm.
    - Danach kommt der Rettungsdienst mit begrenzter Kapazität: 0,5 Einsätze je Stunde für 2.500 Ew., das 10-Fache des Normalbedarfs.
  - Leichte Fälle gehen zu Arzt oder Apotheke.
- **Nachts:** Akutfälle warten nicht bis zum Morgen.
- **Dauermedikation:** Ist der Vorrat (Survey, Tage) leer, muss man zur Apotheke und bekommt dort eine Wochenpackung.

## 4 Ketten-Brüche aus der Kettenprüfung (behoben)

| Bruch | Korrektur |
|---|---|
| B1 Apotheke füllt Essen auf | Essen gibt es nur im Supermarkt (Notverpflegung am Leuchtturm), Wasser im Supermarkt und am Leuchtturm. |
| B2 Bezahlen nach der Ware | Die Zahlung wird vor der Ware geprüft. Wer nicht zahlen kann, belegt Kassenzeit, nimmt aber nichts mit. |
| B3 Arzt kostet Bargeld | Rezept, Akutfall und Dauermedikation kosten nichts; nur rezeptfreie Käufe kosten Geld. |
| B4 Notruf endet am Leuchtturm | Notruf → Rettungsdienst (Kapazität) → Fall gelöst. Mit Netz Notruf von zu Hause. |
| B5 Wärmestube als Durchgang | Aufenthalt 4–8 h mit Plätzen (40 je Leuchtturm → 11). In der Wärmestube ist der Kältegrad 0. |
| B6 Autoradio und Laden im Auto | Siehe Abschnitt 3; Laden nur bei Fahrten (+30 %). |
| B7 Akutfall wartet nachts | Kein Nachtfaktor für Akutfälle. |
| B8 Karte mit Netzanteil der Stadt | Karte geht nur an Kassen mit laufendem Notstrom und mit Netz am Ort. |
| B9 Bargeld verbraucht sich nicht | Bargeld ist ein Zustand; 40 € je Kauf werden abgezogen. |
| B10 Gerät ohne Zustand | Geräteakku 8 h; Laden am Leuchtturm setzt ihn zurück. |
| B12 Sirene verrät den Leuchtturm | Nur Text- und Sprachkanäle. |
| B13 Umweltreiz für alle | Je Person (siehe Abschnitt 3). |
| B17 Bus im Blackout | Nur als angekündigter Shuttle (Standard: aus). |
| B21 Laden in einer Stunde voll | +50 % je Besuch am Leuchtturm. |

Bewusst nicht modelliert, mit Begründung in `szenario.json`:
- **Kühlpflichtige Medikamente:** Im Januar reicht der Balkon.
- **Diesel-Nachschub und Holz:** gelten als gesichert.

B14–B16 (Survey-Fragen KN01, KA01, KW01, VO04, Akut-Vignette) gehen an den Methodik-Thread.

## 5 Statistikprüfung (behoben)

- **S1 Power (06):** Fehlt ein seltenes Merkmal in einer kleinen Stichprobe, wird nur dieser Parameter ausgeklammert (`hazard_modell.schaetzen`). Die Power wird nur über gültige Läufe berechnet. Jetzt gilt für β_nachbarn auch bei N = 100 eine Power von 100 %; vorher waren es 77 %, was in Wahrheit die Rate war, mit der das seltene Merkmal vorkam.
- **S2 Kipppunkt:** Es gibt nur noch einen Schätzer, die logistische ML-Anpassung; die Interpolation steht nur noch als Kontrolle in der CSV. K50 muss im untersuchten Bereich liegen (vorher waren negative Faktoren möglich). Neu ist die Spalte „kippt ohne sozialen Einfluss“.
- **S3 Parameterzüge:** 100 statt 12, mit gleichen Seeds je Faktor. Die Legende sagt, dass Reaktions-, Zielwahl- und PADM-Modelle fest bleiben.
- **S4 Folgegänge:** Das Hazardmodell gilt nur für das **erste** Losgehen. Danach geht man nur bei Bedarf wieder los: unter 1 Tag Vorrat oder Wasser mit 20 % je Stunde, oder im Notfall. Die alte Variante ist ein Regler in 09.
- **S5 Spiel-Effekt:** Er heißt jetzt Format-Effekt (Spiel gegen Survey), nicht Verhalten. 09 zeigt das Survey-Niveau als Regler: Versorgungsverlust 15,8 h statt 17,8 h.
- **S12 Intervalle:** Wilson-Intervalle für P(Kippen) jetzt auch in 05. Bei 0 von 30 Läufen reicht das Intervall bis 11 %.

Offen, als Annahme benannt, aber nicht umgebaut:
- S7 Messinvarianz in Python ist nur ein Plausibilitätscheck; der Test steckt im R-Skript.
- S8 Faktorwerte als Agentenmerkmale sind geschrumpft.
- S9 Recovery beruht auf einer Replikation.
- S10 Die Reaktion ist ein Mediator.
- S11 Zielwahl ohne Quellen-Dummy und ohne Lage.
- S15 Keine globale Sensitivitätsanalyse.
- S16 Spielquote.
- S19 PADM-Schwelle.

## 6 Kalibrierung an Berlin 2025 (von Marvin freigegeben)

In Berlin (Sept. 2025, rund 60 h, rund 50.000 Haushalte) nutzten etwa 800 Personen die 4 KAT-Leuchttürme, also rund 1 % bzw. 3 pro Stunde je Leuchtturm. Im Modell gingen vorher in S1 rund 32 % hin, etwa 65 Bedienungen pro Stunde je Leuchtturm. Das lag um den Faktor 15–40 zu hoch.

Neuer Schlüssel `anlaufstelle_verschiebung` = −6 auf den Nutzen der Anlaufstelle. Eine Sommer-Variante von S1 (ohne Auskühlung, Wasser stabil, 60 h) kommt damit auf 3,3 % Nutzer und rund 5 pro Stunde je Leuchtturm. Weniger geht nicht, weil Infosuche, Akutfälle ohne Netz und Geräte die Menschen ohnehin dorthin führen. Das ist eine Kalibrierung an einer **beobachteten Nutzung**, nicht an einem gewünschten Kipp-Ergebnis.

## 7 Ergebnisse (simuliert)

**Die Anlaufstelle kippt in keinem Szenario mehr.** Mit 4 Kräften liegt die Spitzenlast bei K ≈ 0,6.

Nötige Kapazität (05, P(Kippen) ≤ 10 %, Kriterium ≥ 3 h am Stück; in Klammern ≥ 1 h / ≥ 6 h):

| Szenario | nötig je 2.500 Ew. | je Leuchtturm (Kräfte) | ≥ 12 h ohne Essen/Wasser | Versorgungsgrad (Mittel) |
|---|---|---|---|---|
| S1 Grundszenario | 6 (10 / 4) | 22/h (2) | 30 % | 0,75 |
| S2 + Kältewelle | 6 | 22/h (2) | 30 % | 0,75 |
| S3 Robuster Mobilfunk | 8 | 30/h (3) | 29 % | 0,75 |
| S4 Starker Herdeneffekt | 6 | 22/h (2) | 29 % | 0,69 |
| S5 Keine Warnung | 2 | 7/h (1) | 32 % | 0,79 |
| S6 Anlaufstellen nicht verstärkt | 6 | 22/h (2) | 30 % | 0,75 |
| S7 Vorsorge nach BBK | 8 | 30/h (3) | 0 % | 0,98 |
| S8 Worst Case | 6 | 22/h (2) | 29 % | 0,69 |
| S9 Späte Warnung | 4 | 15/h (2) | 31 % | 0,76 |
| S10 Besonnene Bevölkerung | 6 | 22/h (2) | 30 % | 0,78 |

Was die Tabelle zeigt:
- **Der Engpass ist die Versorgung der Bevölkerung, nicht der Leuchtturm.** Rund 30 % sind mindestens 12 h am Stück ohne Essen oder Wasser. Ursache sind die wenigen Läden mit Notstrom und knappe Vorräte.
- **Versorgungsverlust (Fläche, Stunden):**
  - S1 17,8;
  - mit vollem Notstrom an Läden, Tankstellen und Apotheken 4,7 (07);
  - Kampagne 7,0;
  - S7 1,6.
- **Rangfolge der Hebel:** Vorsorge nach BBK, Notstrom im Handel, Kampagne.
- **Leuchtturm-Bedarf je Szenario:**
  - Mit gutem Netz (S3) und guter Vorsorge (S7) steigt er, weil mehr Menschen die Leuchttürme kennen bzw. per Radio erfahren.
  - Ohne Warnung (S5) bleibt er fast bei 0, weil die Leuchttürme unbekannt bleiben.
- **Warnung:** Ohne Warnung (S5) ist der Versorgungsverlust kleiner (15,4 h statt 17,8 h). Gewarnte gehen früher los, und die wenigen offenen Läden werden schneller leer.
  - Das ist ein Modellbefund, kein Plädoyer gegen Warnungen.
  - Wer gewarnt ist, findet Notruf, Wasser und Wärme am Leuchtturm. Das bildet der Versorgungsgrad nur teilweise ab.
- **Sozialer Einfluss:** Bei der Bezugskapazität (Bedarf in S1 = 6) findet 05 im Bereich 0–3 keinen Kipppunkt. Der Herdeneffekt belastet die Läden (Versorgungsverlust S4 21,9 h statt 17,8 h), kaum aber den Leuchtturm. Die Kipppunkt-Analyse über θ hat damit am Leuchtturm keinen Übergang mehr, den sie zeigen könnte. Ehrlich berichtet heißt das: „keine Schwelle im Bereich“.
- **Power (06):**
  - β_nachbarn ist schon ab N = 100–200 präzise.
  - Für den Format-Effekt des Spiels braucht es N ≈ 400 (3 Vignetten) bzw. 1.600 in der konservativen Welt (Effekte halbiert).

## 8 Wie groß muss die Simulation sein?

Test mit 20 Läufen, alle Kapazitäten proportional skaliert:

| Kennzahl | 2.500 Agenten | 10.000 Agenten |
|---|---|---|
| ≥ 12 h unversorgt | 0,298 (SD 0,011) | 0,295 (SD 0,004) |
| Versorgungsgrad | 0,754 (SD 0,006) | 0,756 (SD 0,002) |
| Spitzenlast Leuchtturm | 0,54 (SD 0,11) | 0,53 (SD 0,04) |
| Nutzer Leuchtturm | 4,9 % | 5,0 % |

- Die Mittelwerte hängen nicht an der Agentenzahl. Die Streuung zwischen Läufen sinkt mit mehr Agenten etwa wie 1/√n.
- Der Monte-Carlo-Fehler des Mittels liegt bei 20 Läufen unter 0,3 Prozentpunkten.
- Für Mittelwerte reichen 2.500 Agenten × 30 Läufe.
- Für Kipp-Wahrscheinlichkeiten nahe der Schwelle ist die Streuung bei 2.500 Agenten größer als in einer Stadt mit 56.000 Ew. Die Übergänge erscheinen dadurch flacher. Wer Schwellen genau braucht, sollte mit 10.000 Agenten rechnen.
- Rechenzeit: rund 0,15 s je Lauf bei 2.500 Agenten, 0,4 s bei 10.000. Die volle Stadt (56.000) läge bei geschätzt 2–3 s je Lauf.

## 9 Was andere Threads nachziehen müssen

- **F (Karte):**
  - Neue Mechaniken (Akutfälle, Rettungsdienst, Wärmestube mit Plätzen, Bargeld als Zustand, Leuchtturm-Kenntnis, Lautsprecher, Dunkelheit, Folgegänge nach Bedarf) und die Kalibrierung −6.
  - Szenarien S1–S10.
  - Am besten den Agentenschritt aus `abm.py` aufrufen, statt ihn nachzubauen.
- **B (Web):** dasselbe; die neuen Spalten und das Versorgungsmaß zeigen.
- **G (Bayes):**
  - Zielgrößen `je_luecke_lang` und `versorgungsgrad` neben „Kippen“.
  - Beobachtungen auf Leuchtturm und Supermarkt umstellen (Tankstellen sind zu).
  - Die Warnung kommt jetzt nach 3 h.
- **A (Spiel):**
  - Akutfall mit derselben Definition (Rate, Hausapotheke, Notruf).
  - Lautsprecherwagen; Tankstelle meist zu; Autoradio nur im Auto.
- **Methodik (Survey):**
  - WK01_04 trennen (Batterie/Kurbel vs. Autoradio).
  - VO04 in Tagesklassen.
  - Akut-Vignette.
  - Frage „Kennen Sie die KAT-Leuchttürme?“.
  - KN01, KA01 und KW01 ins Modell bringen.
- **E (Doku, Report, README):**
  - Kipp-Definition und Kipppunkte (jetzt: kein Kippen am Leuchtturm), Kapazitätsbedarf, Versorgungsmaß.
  - Kalibrierung an Berlin 2025.
  - „Format-Effekt“ statt „Verhalten statt Absicht“.
  - Die Tabellen aus diesem Nachtrag.

## 10 Schnittstelle für Karte und synthetische Bevölkerung (Nachtrag 10b)

`abm.simuliere(param, personen, szenario, seed, zustaende, raum=None, agenten=None)`, rückwärtskompatibel:
- `raum = {"nachbarn": int n×k, "mast": int n}`: Nachbarschaft und Funkzelle je Agent statt Gitter. Getestet: Der Moore-Nachbarschaftsgraph über `raum` ergibt mit gleichem Seed exakt dasselbe Ergebnis wie das Gitter.
- `agenten`: Tabelle mit einer Zeile je Agent (Spalten wie `personen_skalen.csv`). Sie wird 1:1 übernommen statt gezogen, für die synthetische Bevölkerung in `bevoelkerung/`.
- Szenario-Schlüssel `einwohner_faktor` (Standard 1,0): skaliert Kapazitäten, Lager, Nachlieferung, Rettungsdienst und Wärmeplätze, also alles, was „je 2.500 Ew.“ gilt.
- `zustaende=True` mit `raum` gibt `(df, {"zustand": [Array n je Stunde], "ziel": [Ziel-Index oder −1]})` zurück.

---

# Nachtrag 11 (17.12.2026): Synthetische Bevölkerung, Szenario-Leiter, Compound-Effekt

Alle Daten bleiben simuliert. Alle Änderungen hat Marvin über die Koordination freigegeben.

## 1 Rechnen mit der synthetischen Bevölkerung von Sankt Augustin

- **Modus:** `abm.bevoelkerung_aktivieren()` bzw. `ABM_BEVOELKERUNG=1` schaltet ihn ein.
  - 03, 05, 07 und 09 schalten ihn selbst ein; mit `--gitter` rechnen sie wie früher.
  - Es rechnen 56.060 Agenten aus `bevoelkerung/`. Lauf s nutzt Replikat s mod 20 + 1, so geht die Unsicherheit der Synthese in jede Verteilung ein.
  - `einwohner_faktor` = n/2.500.
  - Die Läufe laufen parallel auf 8 Kernen.
  - Fehlen die Campus-File-Replikate (gitignored), nimmt das Modell den Ersatz-Seed, dann das Gitter.
- **Schnittstelle:** `simuliere(..., raum=, agenten=)`. `zustaende` liefert mit `raum` auch `ziel` und `mast_an` (für die Karte).
- **Abreise je Haushalt** (Hinweis des Karten-Threads):
  - Nur die Haushaltsvertretung entscheidet, alle anwesenden Mitglieder fahren mit, und es zählt ein Auto je Haushalt.
  - In R0 reisen damit 22 % statt 26 % ab, mit rund 5.300 statt 14.300 Autos.
- **Neue Maße:**
  - **Schutzgrad:** Anteil ohne offenen Akutfall, leere Medikation und starke Auskühlung. Er ergänzt den Versorgungsgrad (Gegencheck).
  - **`wartende_ueberlastet`:** Wartestunden an Orten mit K > 1 je Einwohner (Vorschlag des Karten-Threads).
- **Kritikalität:** K = 0, wenn die Kapazität 0 ist, ohne dass das Lager leer ist (Leuchtturm noch nicht besetzt). So entstehen keine künstlichen Spitzen mehr.
- **Methodik-Spalten:**
  - `kennt_anlaufstelle` (AS01) bestimmt, wer die Leuchttürme kennt.
  - Das Autoradio (WK01_08) zählt nur mit Auto.
  - `medikamente_vorrat` wird in Tagesklassen (1,5/4,5/10) erhoben.

## 2 Szenario-Leiter (ersetzt S1–S10)

| Gruppe | Szenarien |
|---|---|
| A Referenz | R0 Grundszenario (Warnung nach 3 h) |
| B ein Stressor | B1 Kältewelle ab 36 h; B2 Warnung erst nach 12 h; B3 Herdeneffekt ×2; B4 Leuchttürme mit 1 Kraft, ohne Verstärkung |
| C Leiter | C1 = B1 + B2; C2 = C1 + B3; C3 = C2 + B4 (Worst Case) |
| D Hebel, je auf R0 und C3 | D1 Vorsorge nach BBK; D2 robuster Mobilfunk; D3 Diesel-Nachschub für den Handel; D4 besonnene Bevölkerung |
| Anhang | X1 keine Warnung |

- Jedes Szenario hat in `daten/szenario.json` eine Begründung.
- Wie die alten S1–S10 den neuen Szenarien entsprechen, steht unter `szenarien_alt`.

## 3 Neue Regler und Kurven (mit Quellen in szenario.json)

- **`bbk_anteil`:** Anteil der Haushalte mit vollständiger BBK-Vorsorge.
  - Status quo 10 %, Spanne 5–20 %, hergeleitet aus NeuENV 2013 und YouGov 2026.
  - Wer laut Daten schon vorgesorgt hat, bleibt dabei; weitere Haushalte kommen zufällig dazu. D1 entspricht 100 %.
- **`batterieradio_anteil`:** 25 % (Deutschland ca. 22 %, nicht repräsentativ). Spanien 2025 mit 50 % läuft als Sensitivität.
- **Mobilfunk:** Standard ist die Berlin-Kurve mit Aggregaten (10 % in Betrieb nach 1 h, 70 % nach 48 h). Die Variante „großflächig ohne Aggregat-Nachschub“ läuft als Worst Case.
- **Sensitivitäten in 09:** Batterieradio 50 %, Mobilfunk großflächig sowie BBK-Vorsorge 5 % und 20 %.

## 4 Ergebnisse (56.060 Agenten, simuliert)

| Szenario | Versorgungsverlust (h) | Schutzverlust (h) | Wartestunden überlastet je Ew. | abgereist | Leuchtturm kippt |
|---|---|---|---|---|---|
| R0 | 16,6 | 14,0 | 12,0 | 22 % | 0 % |
| B1 Kälte | 16,7 | 22,0 | 12,2 | 23 % | 0 % |
| B2 späte Warnung | 16,4 | 14,0 | 11,6 | 22 % | 0 % |
| B3 Herdeneffekt | 20,9 | 14,0 | 17,1 | 26 % | 0 % |
| B4 1 Kraft | 16,6 | 14,0 | 12,1 | 22 % | **100 %** |
| C3 Worst Case | 20,1 | 21,9 | 16,3 | 28 % | 100 % |
| D1 BBK auf R0 / C3 | 1,7 / 4,5 | 12,9 / 21,3 | 1,9 / 5,0 | | |
| D3 Diesel auf R0 / C3 | 15,9 / 19,4 | 14,0 / 22,1 | 11,5 / 15,6 | | |
| D4 besonnen auf R0 / C3 | 14,6 / 14,8 | 14,0 / 22,0 | 9,7 / 9,8 | | |
| X1 keine Warnung | 14,1 | 14,0 | 8,7 | 14 % | 0 % |

- In R0 sind 26 % mindestens 12 h am Stück ohne Essen oder Wasser.
- **Compound-Effekt** (05, Abschnitt F; 2⁴-Design mit 20 gepaarten Läufen je Zelle; Bootstrap-Intervall). Der Überschuss C3 − R0 − Σ(Bi − R0) ist bei allen Maßen leicht **negativ**, die Stressoren überlappen also, statt sich zu verstärken:
  - Versorgungsverlust: −0,75 h [−0,99; −0,51]
  - Wartestunden: −0,68 [−0,96; −0,41]
  - Schutzverlust: −0,10 h [−0,13; −0,07]
- **Treiber laut 2⁴-Design:**
  - Herdeneffekt: +3,9 h Versorgungsverlust.
  - Kälte: +8,0 h Schutzverlust.
  - Die einzige nennenswerte Wechselwirkung ist späte Warnung × Herdeneffekt (−0,3 h): Wer später gewarnt wird, hat weniger Zeit, die Läden zu leeren.
  - B4 (1 Kraft) lässt den Leuchtturm kippen. Die Versorgung der Bevölkerung ändert sich kaum, weil nur wenige Menschen ihn nutzen.
- **Hebel unter Compound-Last:**
  - Besonnenheit (D4) wirkt im Worst Case 2,7-mal so stark wie auf R0 (−5,3 h statt −2,0 h).
  - Vorsorge (D1) wirkt in beiden Fällen fast gleich stark (rund −15 h).
  - Robuster Mobilfunk (D2) und Diesel-Nachschub (D3) ändern wenig.
- **Dosis-Wirkung BBK (07, Abb. 23):** Mindestens 12 h am Stück unversorgt sind unter 5 % erst ab rund 80 % vorsorgender Haushalte (R0 80 %, C3 82 %). Bis dahin fällt der Anteil nahezu linear.
- **Kipppunkt über den sozialen Faktor:** Bei der Bezugskapazität gibt es im Bereich 0–3 keine Schwelle.

## 5 Offen

- **Codebook (Methodik):** `bbk_anteil` und `batterieradio_anteil` brauchen eine Zuordnung, bis dahin scheitert `codebook_pruefen`.
- **Einzelläufe als CSV:** Bisher speichert nur 05 F sie (`faktoriell_2hoch4_laeufe.csv`). In 07 und 09 lässt sich das leicht nachrüsten (Neulauf ca. 12 min).
- **Andere Threads:** Karte, Web, Spiel, Bayes und Report müssen die neuen Szenario-IDs und Regler übernehmen.

### Nachtrag 11b (18.12.2026)

- **Einzelläufe als CSV** (für gepaarte Differenzen): `laeufe_szenarien_07.csv` (Seed = Lauf), `laeufe_szenarien_09.csv` (Seed 300 + Lauf), `laeufe_bbk_dosis.csv` (Seed 400 + Lauf) und `faktoriell_2hoch4_laeufe.csv` (Seed 7000 + Lauf). Gleicher Seed heißt gleiche Zufallszahlen und dasselbe Bevölkerungs-Replikat. Die Funktion dafür ist `abm.lauf_kennzahlen`.
- **R0-Text:** Er beschreibt jetzt den Mobilfunk richtig. Nach dem Akkupuffer fällt der Großteil sofort weg (Berlin-Kurve) und kommt dann gestuft zurück.
- **Interpretation (Hinweis der Karte):** In D1_C3 und D2_C3 ist die Spitzenlast am Leuchtturm *höher* als in C3 (K max ≈ 3,8 bzw. 3,6 statt 2,2). Mit Batterieradio bzw. Netz erfahren mehr Menschen von den Leuchttürmen und gehen hin. Vorsorge und robuster Mobilfunk verhindern das Kippen bei nur einer Kraft also nicht, sie verstärken es eher. Bessere Information erhöht die Nachfrage nach dem Angebot, über das informiert wird. Wer Information verbessert, muss die Anlaufstellen mitplanen.
- **„Überlastete Orte“:** Das Maß bleibt gesättigt, weil Läden ohne Notstrom fast keine Kapazität haben. Es dient nur noch als Kontext. Besser geeignet ist `wartestunden_ueberlastet_je_ew`.

---

# Paket V2, Unterpaket 2a (18./19.12.2026): Grundlage für Version 2

Alle Daten sind simuliert. Das Modell rechnet in diesem Unterpaket weiter wie Version 1. Neu sind nur Schalter, Ausgaben und Werkzeuge.

## 1 Was gebaut wurde

- **V1-Gleichheitstest** (`tests/test_v1_gleichheit.py`, ca. 80 s; mit `--schnell` 4 s):
  - Er holt abm.py und szenario.json aus dem Tag v1.0 nach `tests/_v1/` (gitignored).
  - Beide Fassungen rechnen R0, B1 und D1 auf derselben Bevölkerung, auf dem Gitter und auf der Bevölkerung, mit 1 und mit 8 Prozessen. Verglichen wird mit `DataFrame.equals`.
  - Warum live: Wird die Bevölkerung neu gebaut, ändern sich auch die V1-Zahlen. Ein Unterschied im Live-Vergleich kann aber nur aus dem Modellcode kommen.
  - **Ergebnis: grün** (nach jeder Änderung an abm.py gerechnet).
- **Schalter-Gerüst:**
  - `STANDARD` bekommt V2-Schalter mit dem V1-Wert als Standard, beschrieben in `V2_SCHALTER`. Bisher gibt es `mast_redundanz`.
  - Die Schalter der Bevölkerung stehen in `BEVOELKERUNG["lader"]` (merkmale, koordinaten, mast_quelle) und werden über `bevoelkerung_aktivieren(mast_quelle="emf_1km", …)` gesetzt. Jede Einstellung hat ihren eigenen Cache-Eintrag.
  - Regel: Ein ausgeschalteter Mechanismus zieht keine Zufallszahlen.
- **Masten aus raum:**
  - Die Zahl der Masten kommt aus `raum["mast_xy"]`.
  - `mast_redundanz` (Gewicht = Standorte je Mast): Ein Mast läuft mit p = 1 − (1 − p_netz)^k. Es bleibt bei einem Zug je Mast.
- **Ausgabe je Gruppe:** `simuliere(..., gruppen_ausgabe=True)` gibt `(df, gruppen_df)` zurück.
  - Zeilen: Stadt, G1–G4 und Mitte, jeweils für alle und nur für die nicht nach BBK Vorsorgenden.
  - Maße: Y1–Y5 sowie p50/p90/p99, CVaR10 und Atkinson (ε = 1, auf Y2 + 1).
  - Es werden nur Daten mitgeschrieben, keine Zufallszahlen gezogen; der Lauf bleibt bitgleich.
  - Die Gruppen kommen aus den Spalten g1–g4 (merkmale v2), sonst aus `bevoelkerung.lade_gruppen()`, sonst aus einem Ersatz.
- **Rechenplan `plan_rechnen`:**
  - P3: ein dauerhafter Fork-Pool für alle Aufgaben.
  - P4: Je Lauf kommen nur Kennzahlen und Gruppenzeilen zurück, die Stundentabelle nur auf Wunsch.
  - P2: Ergebnis-Cache `ergebnisse/cache/` mit einem SHA-256 über die Quelltexte (abm.py, bevoelkerung.py, masten.py), param, personen, das vollständige Szenario, Seed, die Bevölkerungs-Schalter und die Bytes der Agentendatei. `ABM_OHNE_CACHE=1` erzwingt Neurechnen.
  - Getestet: gleiche Ergebnisse wie `monte_carlo`; der zweite Aufruf kommt komplett aus dem Cache.
- **`11_v1_je_gruppe.py`:** V1-Kernzahlen je Gruppe, Mast-Vergleich und Zeitmessung. Es rechnet 570 Läufe in 234 s.

## 2 Zeitmessung (P1)

- Ein Lauf mit 56.060 Agenten auf einem Kern: **2,5 s**. Mit 8 Prozessen effektiv **0,43 s je Lauf**.
- Speicher: Hauptprozess ca. 580 MB.
- Laut cProfile liegen rund 60 % der Zeit in den vektorisierten numpy-Zeilen von `simuliere`. Python-Schleifen spielen kaum eine Rolle: Die größten Einzelposten sind `neu_empfangen` (0,3 s) und `nb_anteil` (0,15 s). Numba (P8) lohnt sich darum derzeit nicht.
- Das Laden eines Replikats dauert mit dem Nachbarn-Cache der Bevölkerung 0,25 s statt 1,2 s.
- Für V2 bleibt die Bauvorgabe P7 (dünne Matrizen für Netz und Hilfe) entscheidend.

## 3 V1-Kernzahlen je Gruppe (30 Läufe je Szenario, Replikat 1)

**Y1 schwere Mehrfach-Deprivation** (≥ 12 h am Stück mit ≥ 2 Mängeln gleichzeitig):

| Szenario | Stadt | G1 allein ab 75 | G2 Pflegebedarf | G3 ohne Auto | G4 Kind < 6 | Mitte |
|---|---|---|---|---|---|---|
| R0 | 12,9 % | **22,6 %** | 17,3 % | 18,0 % | 8,8 % | 12,2 % |
| B1 Kälte | 21,4 % | **37,9 %** | 28,5 % | 29,7 % | 14,4 % | 20,3 % |
| C3 Worst Case | 22,0 % | **38,9 %** | 29,4 % | 31,8 % | 14,8 % | 20,6 % |
| D1 Vorsorge | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| X1 keine Warnung | 59,5 % | 71,1 % | 65,6 % | 66,1 % | 53,7 % | 58,8 % |

- G1 − Mitte (gepaart): R0 +10,4 Prozentpunkte, B1 +17,6, C3 +18,3.
  - G1 ist schon heute etwa doppelt so oft schwer depriviert wie die Mitte, unter Kälte auch.
  - Treiber ist die Versorgung: Y3 liegt in G1 bei 24,7 h gegen 16,1 h in der Mitte (+8,6 h).
  - Der Schutzverlust (Y4) unterscheidet sich kaum (+0,4 h), weil V1 Kälte und Gesundheit für alle gleich modelliert. Das ändert sich erst mit V2.
- G4 (Kinder) liegt unter der Mitte, weil Familien meist ein Auto und größere Vorräte haben.
- **Wichtige Grenze:** Die Mängel sind fast perfekt mit „ohne Information“ verknüpft. In X1 gilt die ganze Stadt 72 h lang als nicht informiert, darum springt Y1 dort auf 60 %. Die Definition des Mangels „ohne Information“ (bisher: noch keine Warnung empfangen) muss die Präregistrierung festlegen. Vorschlag: „weiß nicht, wo Hilfe ist“ (kennt keine Anlaufstelle und ist nicht gewarnt), sonst misst Y1 in X1 vor allem die Definition.
- Datenstand: Die Bevölkerung hat die V2-Datei mit Gruppen erst für Replikat 1, darum laufen alle Läufe auf Replikat 1. Mit allen V2-Replikaten wird neu gerechnet; der Cache hält die Kosten klein.

## 4 Mast-Vergleich: 38 schematische gegen 22 Masten aus der EMF-Zählung

Gepaarte Differenz, 30 Läufe, Stadt:
- **emf_1km ohne Redundanz:** praktisch kein Unterschied. Y1 +0,0 bis +0,1 Prozentpunkte, Y3 +0,02 h (KI schließt 0 ein), Y4 ±0,01 h.
- **emf_1km mit Redundanz** (dichte Zellen robuster): Y1 −0,3 bis −0,5 Prozentpunkte (KI ohne 0), Y4 −0,02 h, Y3 unverändert.
- Folgerung: Die echten Standorte ändern die Ergebnisse kaum, weil die Berlin-Kurve den Mobilfunk für alle Masten gleich stark bremst und die Warnung vor allem über Radio und Nachbarn kommt. Hauptlauf V2 mit `emf_1km` und Redundanz, wie geplant; die schematischen Masten laufen als Sensitivität.

## 5 Folgen für andere Threads

- **Validierung und Präregistrierung:** die Definition von „ohne Information“ (Abschnitt 3); die Gruppengrößen in Replikat 1 sind G1 2.825, G2 4.513, G3 9.551, G4 8.622, Mitte 35.514.
- **Bevölkerung:** V2-Dateien für alle Replikate bauen (dann rechnet `11_v1_je_gruppe.py` mit Replikat-Streuung).
- **E:** In `.gitignore` gehören `tests/_v1/` und `ergebnisse/cache/` (von mir angehängt, bitte übernehmen). Der Gleichheitstest gehört in `alles_ausfuehren.sh` (`--schnell` für den Rauchtest).

### 2a, Nachtrag (19.12.2026): Neulauf über alle 20 Replikate

- Die Bevölkerung hat jetzt V2-Dateien mit Gruppen für alle 20 Replikate. Damit laufen in `11_v1_je_gruppe.py` die Seeds 0–29 über alle Replikate.
- Der Cache war ungültig, weil sich bevoelkerung.py geändert hat. Das ist so gewollt: Der Quelltext gehört zum Cache-Schlüssel.
- **Y1** (Abschnitt 3 oben, jetzt mit Replikat-Streuung):

| Szenario | G1 | G2 | G3 | G4 | Mitte | G1 − Mitte |
|---|---|---|---|---|---|---|
| R0 | 23,1 % | 17,5 % | 18,0 % | 8,5 % | 12,2 % | +10,9 pp |
| B1 | 38,6 % | 29,0 % | 29,6 % | 14,2 % | 20,3 % | +18,3 pp |
| C3 | 39,5 % | 29,8 % | 31,6 % | 14,5 % | 20,5 % | +19,0 pp |

- **Versorgungsverlust Y3 in R0:** G1 25,1 h gegen Mitte 16,2 h (+9,0 h). **Schutzverlust Y4:** G1 14,5 h gegen 13,8 h (+0,7 h).
- **Mast-Vergleich:** Das Bild bleibt gleich. emf_1km ohne Redundanz unterscheidet sich nicht von schematisch (Y1-KI schließt 0 ein). Mit Redundanz sinkt Y1 um 0,3–0,4 Prozentpunkte.
- **Zeit:** 2,8 s je Lauf auf einem Kern. Der Hauptprozess braucht 2,3 GB, wenn alle 20 Replikate im Speicher sind. Die Fork-Prozesse teilen sich diesen Speicher, solange sie ihn nur lesen.

---

## Paket V2, Unterpaket 2b (19.12.2026): Netz, KRITIS, Winter-Kopplungen

Alles hinter Schaltern mit V1-Standard. `tests/test_v1_gleichheit.py` nach jedem Schritt GRÜN
(voll 72–75 s: Gitter, Bevölkerung mit 1 und 8 Prozessen). Commits bbc59e3, 0318893, 5898742.

### Neue Schalter in abm.py (alle Standard aus)
| Schalter | Inhalt |
|---|---|
| `winter_kopplungen` (S) | Kälte: Akku × 1,5, Masten × 0,8, Akutrate × (1+0,5·Kältegrad), Pflegebedürftige zusätzlich × (1+2·Kältegrad), Leitungen frieren unter 2 °C Raumtemperatur ein (kein Leitungswasser mehr) |
| `feuerwehr_geteilt` (G4) | Leuchtturm-Personal = Kräfte − Grundlast im Einsatz (0,5; Kälte +1), mindestens 0,5; skaliert Anlaufstelle und Wärmestube |
| `kritis_gesundheit` (G1, G2, G5) | RTW-Guthaben in Stunden, Einsatz kostet (2 × Fahrzeit + 30 min)/60 h; Kinder → Asklepios, Erwachsene → nächste Notaufnahme außerhalb (Fahrzeiten aus `st_augustin/daten/kritis.json`); Heimbewohner (pflegeart 4) versorgt, gehen nicht los, Notruf übers Personal, Haus kühlt langsamer aus (τ × 1,5, ohne Notstrom); Dialyse 0,11 %, alle 56 h, ohne Auto nach 24 h schwerer Akutfall. Eigener Zufallsstrom |
| `netz_v2` | Netz der Bevölkerung (`lade_fuer_abm(netz=True)`): Hinweisreiz über N+F+B; Warnung im Haus, persönlich (N, F/B ≤ 1 km, V1-Rate), Telefon (F/B fern, beide Netz), digitale Gruppe (D); Nachbarschaftshilfe mit Budget; Nachsehen bei Älteren allein ab 75; Pflegedienst (P) mit Kapazität und Sprit-Grenze; Abreise nur mit `verwandte_ausserhalb`; Gerüchte (Standard 0) |
| `komplexe_ansteckung` | Hinweisreiz erst ab 2 Kontakten (Centola & Macy 2007) |

Alle Werte mit Typ, Quelle und Spanne in `daten/szenario.json` → `v2_basis`, `faktoren_v2`, `kritis_v2`, `netz_v2`.
Neue Funktionen: `faktoren_laden`, `zelle_szenario` (Overrides einer Zelle von Design A), `netz_vorbereiten`, `klinik_fahrzeit`, `feuerwehr_faktor`. Lader-Schalter `netz`.

### Knockout (12_v2_knockout.py, 20 Läufe je Variante, gepaart, alle 20 Replikate)
Y1-Differenz Knockout − V2 in Prozentpunkten (positiv = ohne den Baustein schlechter):

| Variante | R0 Stadt | R0 G1 | K1+S Stadt | K1+S G1 |
|---|---|---|---|---|
| ohne Netz (k = 8 wie V1) | +7,8 | +18,7 | +12,7 | +30,9 |
| ohne Nachbarschaftshilfe | +8,2 | +4,7 | +13,8 | +8,0 |
| ohne Nachsehen bei Älteren | +0,1 | +1,2 | +0,2 | +2,6 |
| ohne Pflegedienst-Besuche | +0,1 | +0,3 | +0,2 | +0,7 |
| ohne KRITIS Gesundheit | +0,2 | 0,0 | +0,4 | +0,3 |
| ohne Mast-Redundanz | +0,2 | +0,1 | +0,3 | +0,3 |
| ohne komplexe Ansteckung | −0,1 | −0,3 | 0,0 | +0,3 |
| ohne Telefon/Gruppen-Warnung | 0,0 | −0,1 | 0,0 | +0,1 |
| ohne Feuerwehr-Kopplung | 0,0 | 0,0 | 0,0 | 0,0 |
| ohne Winter-Kopplungen | – | – | −0,3 | −0,5 |
| mit Gerüchten 20 % | −0,1 | −0,1 | 0,0 | +0,3 |

Intervalle und MCSE: `ergebnisse/v2_knockout.csv`, Abbildung `25_v2_knockout.png`.
Feuerwehr-Kopplung exakt 0: Die Leuchttürme sind in V2 nicht der Engpass (kmax ≈ 0,64–0,73 < 1), weniger Personal ändert dort nichts. Wirkung erst in Faktor F Stufe 1 (1 Kraft).

### V2 gegen V1 je Gruppe (Y1, nicht gepaart; V1 aus Paket 2a)
| | V1 R0 | V2 R0 | V1 B1 | V2 K1+S |
|---|---|---|---|---|
| Stadt | 12,9 % | 4,8 % | 21,4 % | 8,5 % |
| G1 | 23,1 % | 5,7 % | 38,6 % | 9,9 % |
| Mitte | 12,2 % | 4,7 % | 20,3 % | 8,3 % |

**Wichtig:** Fast der ganze Rückgang kommt von der Nachbarschaftshilfe, und deren Größe ist reine Annahme.
Sensitivität R0, Y1 Stadt: V2 4,8 %, hilfe_rate 0,05 → 6,5 %, Budget 24 h → 7,1 %, beides → 8,2 %, ohne Hilfe 12,9 %.
Der G1-Abstand zur Mitte schrumpft von +10,9 auf +1,0 pp, weil Nachsehen und Hilfe gezielt Älteren zugutekommen.
Das ist ein Modellbefund unter Annahmen, kein empirischer Befund. Vorschlag: Hilfe-Rate und Budget gehören in Design S (Sensitivität)
(Sensitivität) und vor Design A in die Präregistrierung; ohne Kalibriermuster zur Nachbarschaftshilfe sollte der Bericht
V2 mit und ohne Hilfe nebeneinander zeigen.

### Zeittest
V2 mit Netz: 3,4 s je Lauf auf 1 Kern, 0,9 s effektiv mit 8 Prozessen (V1: 0,43 s), Hauptprozess bis 3,0 GB mit 20 Replikaten und Netz.
Design A (3 × 2⁷ = 384 Zellen) × 20 Läufe ≈ 7.700 Läufe ≈ 2 h; × 40 Läufe ≈ 4 h.

### Offen
- G6 Abwasser: braucht Stockwerk/Keller-Merkmal (Vorschlag F an Bevölkerung).
- G3 Gerätepflege (Strom für Heimbeatmung, Sauerstoff) ist über `strom_geraet` aus V1 abgedeckt, nicht neu.
- Annahmen-Register (Thread E) braucht die neuen Einträge aus szenario.json.

**Entscheidung Marvin (19.12.2026):** Hilfe-Rate und Budget kommen in Design S (Sensitivität) und in die Präregistrierung; der Bericht zeigt V2 mit und ohne Nachbarschaftshilfe (`hilfe_rate` 0). Messung über ein Survey-Modul „Soziale Unterstützung“ (Methodik), Kalibrierung der Spanne später an Literatur bzw. Berlin-Hindcast.

### 2b, Korrektur nach Gegencheck (report/gegencheck_2b.md), 19.12.2026

Die Knockout- und V2-gegen-V1-Zahlen oben sind **überholt** (Baufehler); gültig ist dieser Abschnitt.

**Behoben**
- P1-a Massenerhaltung: Hilfe gibt Essen und Wasser getrennt; genau ein Helfer je Hilfe; Essen wird beim Helfer abgezogen, Wasser auch (wenn er keine Leitung hat); helfen kann nur, wer selbst über der Schwelle Essen UND Wasser (oder Leitung) hat. Nachsehen und Pflegedienst geben keinen Vorrat mehr, sie setzen den Notruf ab und melden den Bedarf an die Nachbarschaftshilfe (`hilfe_dringend`: in der nächsten Tagstunde sicher, wenn ein Helfer da ist).
- P1-b Isolation: Bevölkerung liefert `n_isoliert` (Faktor auf Haus-/Nachbarschaftskanten isolierter Haushalte); V2-Basis 0,25 (Spanne 0–0,5). Hilfe, Nachsehen und Haus-Warnung nutzen jetzt die Kantengewichte statt 0/1.
- P1-c Rate: `hilfe_rate_tag` (0,3; Spanne 0–0,8) und `nachsehen_rate_tag` (0,5; Spanne 0,1–0,9) je bedürftigem bzw. älterem Haushalt und Tag, × Helfergewicht ≤ 1. Budget bindet je Helfer (Nachfrage mehrerer Bedürftiger wird anteilig gekürzt).
- P2 Feuerwehr: Rückkopplung `feuerwehr_je_einsatz` (0,5 Kräfte je offenem Einsatz je 2.500 Ew.; wartende schwere Notrufe + Transporte der Stunde).
- P2 Winter: Leitungsfrost ab 6 °C Raumtemperatur (Spanne 2–8).
- P2 KRITIS: Schalter geteilt in `kritis_gesundheit` (Kliniken/RTW/Dialyse) und `kritis_heime`.
- P3: Netz im Knockout als OBERGRUPPE (nicht aufaddieren), Abbildung mit Y1 und Y4, neue Variante „ohne Warnung im Haus“.

V1-Gleichheitstest GRÜN (72 s). Knockout 540 Läufe neu (alle 20 Replikate, gepaart), 4,4 min.

**Knockout neu (Y1, Prozentpunkte; KI in v2_knockout.csv)**
| Variante | R0 Stadt | R0 G1 | K1+S Stadt | K1+S G1 |
|---|---|---|---|---|
| OBERGRUPPE ohne Netz | +0,5 | +7,2 | +0,6 | +10,9 |
| ohne Nachsehen bei Älteren | +0,2 | +3,3 | +0,2 | +5,0 |
| ohne Nachbarschaftshilfe | +1,5 | +2,0 | +2,5 | +2,6 |
| ohne Pflegedienst-Besuche | +0,1 | +0,9 | +0,1 | +0,6 |
| ohne Warnung im Haus | +0,2 | +0,6 | +0,3 | 0,0 |
| ohne KRITIS Heime | +0,1 | +0,2 | +0,3 | −0,2 |
| ohne Mast-Redundanz | +0,2 | +0,2 | +0,3 | −0,2 |
| ohne Winter-Kopplungen | – | – | −0,3 | −1,2 |
| ohne Feuerwehr-Kopplung | 0 | 0 | 0 | 0 |
| übrige (komplexe Ansteckung, Telefon/Gruppe, Kliniken, Gerüchte) | < 0,4 | < 0,4 | < 0,4 | < 0,4 |

**V2 gegen V1 (Y1, R0):** Stadt 12,9 % → 12,0 %, G1 23,1 % → 17,2 %, Mitte 12,2 % → 11,7 %; G1 − Mitte +10,9 → +5,5 pp. Kälte (B1 ↔ K1+S): Stadt 21,4 → 20,6 %, G1 38,6 → 29,8 %.

**Lesart**
- Die Nachbarschaftshilfe dominiert nicht mehr (Stadt +1,5 pp statt +8,2). Der Netz-Effekt konzentriert sich auf G1 und läuft vor allem über das Nachsehen (Notruf für Ältere ohne eigenes Netz), danach Hilfe und Pflegedienst. Alle drei Raten sind Annahmen → Design S (Sensitivität).
- Y4 (Schutzverlust) reagiert auf fast keinen Baustein (|Δ| < 0,2 h). Größter Wert: „ohne Heime“ +0,18 h (Definitionseffekt: Heimbewohner gelten mit Schalter als geschützt). Y4 ist für Winter und KRITIS kein trennscharfes Maß; Y5 (Akutfälle) und eine Kennzahl „verpasste Dialysen“ sind dafür besser.
- Winter-Kopplungen auch mit 6 °C schwach (Y1 Stadt −0,3, G1 −1,2 pp; Y4 −0,03 h). Nicht als „Compound bleibt sub-additiv auch mit Kopplungen“ berichten; obere Spanne in Design S (Sensitivität).
- Feuerwehr weiterhin exakt 0, weil der Leuchtturm nie der Engpass ist (kmax ≈ 0,75 mit, 0,63 ohne Kopplung). Erst Faktor F Stufe 1 prüft die Kopplung.
- Offen (P2/P3): Nullmodell des Netzes (gradtreu umverdrahtet), Shapley-Zerlegung, n_alter „abgestuft“ als Sensitivität.

### 2b, Review-Nachprüfung (19.12.2026): alle P1 behoben, Design A logisch freigegeben mit Bedingungen
1. `hilfe_rate_tag`, `nachsehen_rate_tag`, `n_isoliert` und die Winter-Stärken kommen in Design S (Sensitivität) und die Präregistrierung.
2. Faktoren F und S in Design A nicht als „wirkt nicht“ deuten (F: Leuchtturm kein Engpass; S: Kopplungen schwach).
3. Für Winter/KRITIS Y5 (Akutfälle) und die neue Kennzahl `dialyse_verpasst` (je Lauf, nur mit `kritis_gesundheit`; V2-Basis R0: 6–12 je Lauf) statt Y4.
4. Die Zahlen vor der Korrektur nicht weiterverwenden.
Design A startet erst nach Marvins Ok bzw. der Präregistrierung.

P3-Hinweise für den Bericht:
- Warum „OBERGRUPPE ohne Netz“ (+0,5 pp Stadt) kleiner ist als „ohne Hilfe“ (+1,5): Ohne Netz gilt wieder die V1-Logik, und darin gibt es Ausgleich. Jeder kann abreisen, nicht nur wer Verwandte außerhalb hat (Abreise 22 % statt 14 %), und Abgereiste haben keine Mängel mehr. Dazu kommt der Hinweisreiz der k = 8 räumlichen Nachbarn. Knockouts sind darum nicht additiv.
- Beim Helfer wird der Abzug bei 0 abgeschnitten (Clipping). Das ist nur möglich, wenn das Budget größer ist als der eigene Vorrat über der Schwelle; selten, nicht gemessen.
- Ein Haushalt kann zugleich bedürftig (eine Person ohne Wasser) und Helfer sein (andere Person über der Schwelle). Wegen der getrennten Schwellen für Essen und Wasser ist das selten; als bekannte Vereinfachung festgehalten.

---

## Paket 2c (19./20.12.2026): Kettenprüfung V2 umgesetzt, schlanke Module

Grundlage: `report/ketten_pruefung_v2.md`, Auftrag von Marvin über den Koordinator („ja“ zum Vorschlag).
Alles hinter Schaltern mit Standard = Stand 2b, V1-Gleichheitstest GRÜN (74 s). V2-Basis in `szenario.json → v2_basis`.

**Messung (nur die Zählung, nicht die Dynamik)**
- `y1_kaelte_grad` 2: Kälte-Mangel erst unter 8 °C (vorher 12 °C, Sättigung K11).
- `y1_info` "und_anlauf": Info-Mangel = nicht gewarnt UND kennt keine Anlaufstelle.
- Neu je Gruppe: `Y1_ohne_info` (vorab festgelegte Sensitivität) und `kaeltestunden`. Y2 ist ko-primär.
- Netz-Zähler je Lauf: `netz_hilfe`, `netz_nachsehen`, `netz_nachsehen_notruf`, `netz_pflege_besuche`, `netz_pflege_verpasst`, `netz_warnung_netz`, `netz_geruechte` (nur mit netz_v2).

**Modell**
- `notruf_vorrang`: Schwerer Fall in der Schlange am Leuchtturm setzt den Notruf beim Eintreffen ab.
- `leitung_frost_modus` "frostsumme": Leitungen frieren erst nach 200 Kelvin-Stunden Frost außen UND unter 8 °C in der Wohnung (Spannen 100–400 bzw. 4–10 °C).
- `tank_modul`: 60 % der Auto-Haushalte haben genug Sprit (Spanne 40–80 %); die übrigen müssen erst tanken, bei geschlossener Tankstelle bleiben sie.
- `festnetz_usv_anteil` (Standard 0, Spanne 0–0,1): Notruf von zu Hause übers Festnetz mit Batterie.
- Bargeld, Kartenzahlung, Apotheke, Tankstelle und ÖPNV gab es seit V1; hier nichts Neues.
- Nicht verändert (Projektregel: kein Tuning an Validierungsmustern): Tempo der Informationskette (K3) und Akutrate (K8). Beide gehen mit Spanne in Design S (Sensitivität) und als Grenze in den Bericht (`netz_v2._grenzen_2c`).

**Ergebnisse** (12_v2_knockout.py, 700 + 60 Läufe, 20 je Variante, gepaart, 6 min)

V1 und V2 mit derselben neuen Messung (V1 neu gerechnet, nicht gepaart):

| | V1 R0 | V2 R0 | V1 B1 | V2 K1+S |
|---|---|---|---|---|
| Y1 Stadt | 2,1 % | 1,8 % | 8,3 % | 8,8 % |
| Y1 G1 | 4,6 % | 3,3 % | 16,1 % | 12,2 % |
| Y2 Stadt (h je Person) | 21,1 | 20,6 | 26,0 | 26,6 |
| Y2 G1 | 32,3 | 26,0 | 38,4 | 33,0 |

- Y1 ist mit der neuen Kälteschwelle vor allem ein Maß für Kälte (R0 nur 1,8 %). Kältestufe 1 und 2 trennen jetzt (8,7 % gegen 10,7 %, Rauchtest mit 6 Seeds). Für Warnung, Netz und Versorgung trägt Y2.
- Y1 und Y1_ohne_info liegen nahe beieinander (R0 1,8 gegen 1,7 %). Der Info-Mangel dominiert nicht mehr.
- Knockout Y2 (R0, Stadt / G1): ohne Netz +1,1 / +7,4; ohne Nachsehen +0,1 / +2,7; ohne Hilfe +1,0 / +1,6; ohne Warnung im Haus +0,9 / +1,3; ohne Tank-Modul −0,9 (Sprit-Grenze hält Leute in der Stadt, Abreise 15 → 9 %).
- Winter-Kopplungen: Y1 K1+S Stadt −0,4, G1 −1,1 pp; Akutfälle Y5b Stadt −105, G1 −219 je 1.000. Die Kopplung wirkt jetzt sichtbar über die Gesundheit.
- Leitungsfrost alt gegen neu: kaum Unterschied in Y1 (−0,1 pp).
- F1 (1 Kraft je Leuchtturm, K ≈ 8,6): ohne Vorrang und ohne Feuerwehr-Kopplung je praktisch 0. Schwere Fälle kommen selten bis zum Leuchtturm; der Notruf läuft fast immer über Mobilfunk, Nachsehen oder Heim. Faktor F wirkt also auch mit Vorrang kaum auf die Maße. Das ist ein Befund über die Notruf-Wege, nicht über die Kopplung.
- Achtung Abreise: Mit dem Tank-Modul reisen 9 % ab (Texas 2021, Muster M3: 18 %). Das ist ein Validierungsmuster, also nicht nachstellen; im Bericht als Abweichung nennen. `tank_genug_anteil` gehört in Design S (Sensitivität).

Zeit: 3,7 s je Lauf auf 1 Kern, 0,89 s mit 8 Prozessen.

### 2c, Nachprüfung (20.12.2026)
- **T1 behoben:** Wer abreisen will, zu wenig Sprit hat und die Tankstelle zu findet, stand bisher in der Schlange mit Ziel `gebiet_verlassen` (R0 bis zu 500 gleichzeitig, 12.354 Personenstunden). Jetzt bleibt er zu Hause (`neu_in_schlange &= ~(ziel == i_abreise)`, nur mit `tank_modul`). V1-Test GRÜN (69 s). Kontrolle mit 6 Seeds: R0 Y1 1,7 %, Y2 20,5 h, Abreise 9 %; K1+S Y1 8,7 %, Y2 26,4 h.
- Für Bericht und Präregistrierung (keine Codeänderung):
  - Leitungsfrost 56 % ohne Leitung ist eine Obergrenze.
  - `tank_genug_anteil`: 0,6 eher niedrig. Der Standard bleibt, Spanne 0,4–0,9 in Design S (Sensitivität), nicht an M3 einstellen.
  - Pflegedienst reagiert auf keinen Faktor; als Grenze berichten.
  - F bleibt als Nullfaktor in Design A und wird so präregistriert.
  - Die Interaktion A × K × S wird je Maß präregistriert.

## Paket 2d (20.12.2026): Rettungsdienst, Feuerwehr und Pflegedienst können knapp werden

Grundlage: `report/feuerwehr_pflege_modellierung.md`, Bauvorschläge 4.0–4.6 (4.7 nur als Sprit-Gatter für RTW und Pflege). Alles hinter neuen Schaltern, Standard aus. V1-Gleichheitstest GRÜN (70 s). In `v2_basis` sind die Schalter an; die Annahmen mit Quelle und Spanne stehen in `szenario.json → kraefte_v2`.

**Schnelltest 4.0 (ohne neuen Code, Stand 2c, 6 Seeds, Bevölkerung 56.060):** `rettungsdienst_pro_stunde` 0,5 / 0,2 / 0,1 / 0,05. Bis 0,2 bleibt die Schlange leer (Ø 1–2 wartende Notrufe). Ab 0,1 warten im Mittel 75–138 Notrufe, Y5b steigt um 25–45 %, aber Y1 und Y2 bewegen sich nur um 0,1–0,2 h bzw. Pp. Die Kapazität war also rund 5-mal zu groß, und Warten hatte keine Folge für die Mangelmaße.

**Neu in abm.py**
- `einsatz_arten`: Schwere Notfälle aus der Grundrate 88,3 je 1.000 und Jahr × Ausfallfaktor 2 (in der Kälte und bei Pflegebedarf erhöht). Ein leerer Akku an einem lebenserhaltenden Gerät (3 % der Gerätenutzer) wird ein Notfall der Klasse RD1. Die V1-Ziehung des Schweregrads bleibt im Zufallsstrom erhalten, der neue Strom heißt `rng_d` (Seed, 2029).
- `rd_pool`: RTW-Pool mit 4 Fahrzeugen tags und 3 nachts, ab Stunde 6 kommen 2 zur Verstärkung (Annahme; Anlage B.16 des RDBP ist noch nicht gelesen). Die Bindungszeit setzt sich zusammen aus Anfahrt 8 min und Versorgung 20 min, dazu Fahrt zur Klinik, Übergabe und Rückfahrt, alle Fahrzeiten × 1,25. RD1 geht vor, sonst die Ältesten zuerst. Sprit-Gatter: Nach 24 h und ohne offene Tankstelle sind 80 % der Fahrzeuge einsatzbereit.
- `fw_pool`: 11 Kräfte je 2.500 Ew., davon 20 % selbst betroffen. Die Alarmierung braucht 2 h, ohne Mobilfunk doppelt so lange. Ab 24 h gilt Schichtbetrieb, also nur die Hälfte im Dienst.
  - Vorrangfolge: zuerst Brand/CO (steigt mit dem Kältegrad), dann Notstrom für Heime ab Stunde 12 (die Heime halten danach die Temperatur), dann der Leuchtturm aus dem Rest.
  - Der Rest bestimmt Kapazität, Wärmestube und die Notrufannahme am Leuchtturm (eine Zufallsziehung mit dem Faktor).
  - Faktor F, Stufe 1: 7 Kräfte, 30 % betroffen.
- `pflege_v3`: Personal je Dienst = Klienten × 1,15 / 10 Besuche.
  - Verfügbarkeit: 20 % betroffen, ab 24 h fehlen 10 % wegen Kinderbetreuung, ab 48 h Erschöpfung × 0,85.
  - Sprit: nach 48 h nur mit offener Tankstelle volle Kapazität, sonst 50 %.
  - Ohne Mobilfunk sinkt die Effizienz auf 80 %. Besuche dauern im Ausfall 25 % länger, dazu Kälte und Fahrzeit.
  - Triage P1 (Gerät) vor P2 (allein) vor P3; P3 nur alle 48 h.
  - Ein Besuch bringt 24 h Dauermedikation, tauscht den Geräte-Akku und bringt Ausgekühlte in die Wärmestube.
- Messgrößen:
  - `verpasst` je Klient (über 6 h für P1, über 12 h für P2/P3) und `ohne_kontakt_24h`, beide in den Netz-Zählern.
  - Neues Maß **Y5c**: Stunden mit offenem schwerem Notfall je 1.000 Personen, je Gruppe.
  - Je Stunde `rd_wartend` und `schwer_ohne_notruf`, je Lauf Wartezeit und Einsätze des RTW, Geräte-Notfälle und der Leuchtturm-Faktor der Feuerwehr.

**Knockout (12_v2_knockout.py, 20 Seeds, 7:36 min)**
- V2 mit 2d:
  - R0: Y1 1,8 %, Y2 20,7.
  - K1+S: Y1 8,9 %, Y2 26,7.
  - Y5c Stadt: 16 (R0) bzw. 22 (K1+S); G2: 26 bzw. 45.
- RTW knapp (2/2, ohne Verstärkung): Y5c steigt in der Stadt um 22 (+130 %), in G2 um 47–49, Y2 kaum.
- Notfälle aus der Akutrate (2c): Y5c +92 bis +124. Die alte Akutrate erzeugte also viel zu viele schwere Fälle.
- Pflegedienst v3 gegen 2c: In K1+S hat G2 mit v3 12 Stunden mehr Y5c, weil es weniger Besuche gibt und Notfälle später entdeckt werden. Y2 in G2 ändert sich um −0,13 h.
- Feuerwehr-Pool gegen feste Kürzung: K1+S Y5c −1,8 (Stadt) bzw. −8,4 (G2), weil Heime Notstrom bekommen. Y2 ≈ 0. F1 wirkt weiter kaum: Der Leuchtturm-Faktor fällt auf 0,24, aber schwere Fälle kommen selten dorthin.
- Die älteren Knockouts bleiben ähnlich wie in 2c, zum Beispiel ohne Netz in R0 Y2 Stadt +1,06 und G2 +4,23.

**Grenzen**
- Mangelmaße Y1 und Y2 reagieren kaum auf Kräfte. Wirkung zeigt sich in Y5c. Der Tod oder bleibende Schaden durch langes Warten ist nicht modelliert.
- Technische Hilfe (Aufzüge) ist als Parameter vorhanden, aber noch nicht gebaut. Angehörigenpflege, die in den Dienst wechselt, fehlt. 4.7 ist nur als Sprit-Gatter umgesetzt.
- Die Zahl der Geräte-Notfälle (rund 40 je Lauf) liegt über Berlin (≈ 15 auf Sankt Augustin umgerechnet). Ich habe das nicht getunt, weil es ein Validierungsmuster ist.

### Nachprüfung 2d (20.12.2026): R1, R3, R5 behoben, Faktor F neu definiert

- **R1 (Artefakt):** Mit `einsatz_arten` hält jeder Geräte-Akku jetzt gleichverteilt 4–24 h. Die Hälfte der Nutzer hat einen Ersatzakku oder eine O₂-Flasche, dann verdoppelt sich die Laufzeit. Laden am Leuchtturm und Tausch beim Pflegebesuch füllen auf die eigene Kapazität.
  - Die Zahl der Geräte-Notfälle bleibt bei rund 40 je Lauf, kommt aber verteilt: höchstens 2,7 je Stunde (6 Seeds).
  - Die Spitze in Stunde 9 ist verschwunden. Wartende Notrufe in R0 liegen bei höchstens rund 2, vorher 18.
- **R3:** Die Heime kommen aus `kritis.json` (Pflegeheime ohne Notstrom, 4). Bewohner sind zufällig auf die Heime verteilt.
  - Die Aggregate werden je Heim aus dem Pool-Rest versorgt.
  - Jedes Aggregat fällt je Stunde mit 1 % aus und braucht nach 24 h Diesel von einer offenen Tankstelle.
  - Die Wärme hält nur in versorgten Stunden.
  - Neuer Zähler `fw_heim_stunden`: im Mittel 87–90 Heim-Stunden von höchstens 4 × 60.
- **R5:** Den alten Zähler `netz_pflege_verpasst` gibt es nur noch ohne `pflege_v3`. `ohne_kontakt_24h` zählt P3 nicht mehr mit und sinkt von rund 730 auf 375.
- **R4/R6:** Als Hinweise für Präregistrierung und Bericht stehen sie in `szenario.json → kraefte_v2._hinweise_praereg`.
  - R4: Die Wartezeit hat durch die Stundenauflösung einen Sockel von bis zu 1 h.
  - R6: Y5c streut, die MCSE liegt bei 3–4 in G2. Differenzen unter rund 10 bitte nicht deuten.
- **Faktor F (Entscheidung Marvin, Option 1):** F1 senkt nur noch den Personalpool auf das untere Ende: 7 Kräfte je 2.500 Ew., 30 % betroffen, Alarmierung 3 h. Kapazität und Aufstockung bleiben wie bei F0, `feuerwehr_bindung` entfällt.
  - Präregistrierter erwarteter Nullbefund: Der Engpass ist der Notruf ohne Netz, nicht die Besetzung.
  - Rauchtest F1 gegen R0 (20 Seeds): Y2 20,70 gegen 20,70; Y5c Stadt 16,2 gegen 16,1.
- **Tests:** Der V1-Gleichheitstest ist GRÜN (70 s), der Knockout lief neu (7:50 min).
  - V2 mit 2d: R0 Y1 1,9 %, Y2 20,7, Y5c 16,1 (G2 23,9). K1+S Y1 8,9 %, Y2 26,7, Y5c 20,3 (G2 38,8).
  - RTW knapp: Y5c +11,0 in R0 und +12,9 in K1+S (Stadt), G2 +17 bzw. +22, Y2 ≈ 0.
  - Ohne KRITIS-Heime: G2 Y2 +2,5 bzw. +3,6.
  - Pflegedienst v3 gegen 2c ≈ 0, die frühere Differenz war ein R1-Artefakt.

### Abschlussprüfung 2d (20.12.2026)
- **Diesel-Nachschub (`fw_diesel_nachschub`, Standard an):** Nach 24 h ohne offene Tankstelle bringen BOS Diesel aus eigener Reserve. Das bindet 0,5 Kräfte je Heim (Spanne 0,25–1). Ohne den Schalter entspricht das Verhalten dem bisherigen Stand.
  - Ergebnis (6 Seeds): Mit Nachschub sind es 182–191 Heim-Stunden, versorgt bis Stunde 71. Ohne Nachschub sind es 85, letzte versorgte Stunde 34.
  - G2 Y2 ändert sich nicht (22,66 gegen 22,65). Die Wärme im Heim trifft nur wenige der G2-Personen. Y5c-Differenzen liegen im Rauschen (R6).
  - Für Design S (Sensitivität) als Faktor „Nachschub ja/nein“ vermerkt (`szenario.json → kraefte_v2.fw_diesel_nachschub`).
- **Heimbewohner** werden nach den Bewohnerzahlen aus `kritis.json` verteilt (167/106/261/49) statt gleichmäßig.
- **V1-Gleichheitstest:** GRÜN (70 s).

### Abschlussprüfung V2 (20.12.2026): Punkte für C
- **P5 gestrichen** (`report/paket_v2.md`, auf Bitte des Koordinators): S wirkt auch bei K = 0. Design A rechnet alle 384 Zellen.
- **Begriff:** Die Sensitivitätsrechnung heißt in `szenario.json` und hier jetzt „Design S (Sensitivität)“. „Design B“ ist im Designpapier für die Storylines reserviert.
- **Krankentransporte als Grundlast im RTW-Pool** (`rd_transporte_je_h_100k` 1,3, Spanne 0,5–2,6; Dauer 1,5 h, Spanne 1–2,5). Anker ist Berlin 2026 mit 136 Transporten in rund 104 h. Die Transporte werden nach den Notrufen disponiert.
  - Test mit 6 Seeds, R0: 60 Transporte je Lauf. Die mittlere Wartezeit auf den RTW steigt von 0,09 auf 0,28 h, Notrufe über 1 h von 3 auf 8. Y5c bleibt im Rauschen (Stadt 15,7 gegen 15,2).
  - Mit 2,6 je Stunde: Wartezeit 0,5 h, am Ende 4–11 Transporte offen.
  - Mit RTW 2/2: Wartezeit 7,5–7,8 h, Y5c Stadt 29–36. Fast alle Transporte bleiben offen (46–48).
  - Der RTW wird also erst mit weniger Fahrzeugen knapp. Die RTW-Zahl gehört in Design S (Spanne 2–6).

### Platzhalter-Test (Präreg V2, Abschnitt 7.5), 20.12.2026
- Neuer Schalter `platzhalter_gruppen` (Standard 0 = aus). Mit z. B. 20 zieht jeder Lauf mit eigenem Zufallsstrom (Seed, 2030) 20 Pseudogruppen in G1-Größe ohne Zurücklegen aus G1 ∪ Mitte. Sie erscheinen in `gruppen_df` als `pseudo_01` … `pseudo_20` (nur Teil „alle“) mit denselben Maßen (Y1, Y2, Y5c usw.).
- Bitgleich: V1-Test GRÜN (88 s). Mit 20 Pseudogruppen sind alle echten Gruppenzeilen und alle Laufkennzahlen identisch zum Lauf ohne Schalter (R0, 2 Seeds).
- Rauchtest R0, 2 Seeds: G1 Y2 25,6 und Mitte 20,6. Die Pseudogruppen liegen bei 20,5–21,4 (Mittel 20,9) und damit nahe der Mitte, weil Mitte den Pool zu rund 85 % stellt. G1 liegt außerhalb ihrer Spanne. Y5c der Pseudogruppen streut stark (1–37).

## Modul B: Herdenschutz durch Vorsorge (20.12.2026)

Grundlage: Präreg V2 7.4 und `report/szenario_design_v2.md` 5b. Ein Schalter-Block in `abm.py`, Standard aus. Die Annahmen stehen in `szenario.json → modul_b`.

- `modul_b_alpha` (None = aus, sonst 0–1) ist die Vorsorgequote der nicht festgehaltenen Personen. Mit `modul_b_arm` 1 behalten Haushalte mit G1 ihren R0-Status (`bbk_anteil` 0,10, dieselbe Ziehung). Mit Arm 2 gilt das für alle Haushalte mit G1–G4.
- Zuteilung: Die Haushalte bekommen je Seed eine feste Reihenfolge aus einem eigenen Zufallsstrom (Seed, 2031). Der Status quo steht vorn und zählt mit. Die Zuteilung ist verschachtelt; geprüft ist, dass jeder, der bei 30 % vorsorgt, auch bei 60 % vorsorgt.
- `modul_b_verteilung`:
  - gleich;
  - geklumpt: Logit aus Auto, Alter und Haushaltsgröße plus ein räumlich geglätteter Zufallseffekt je 100-m-Zelle. Eigentum fehlt in den Agenten und geht deshalb mit 0 ein;
  - rand: G1-Zelle und Nachbarzellen zuerst.
  - Moran's I wird ausgegeben (`modulb_moran_i`).
- `modul_b_wege_aus` ⊆ {kapazitaet, hilfe, information}:
  - Kapazität: Phantomnachfrage mit der Rate neuer Gänge der Nicht-Vorsorgenden.
  - Hilfe: Schatten-Vorrat ohne Vorsorge.
  - Information: Wer übers Batterieradio zuerst gewarnt wurde, gibt nichts ins Netz weiter.
- `modul_b_buendel`: alles / nur_vorraete / nur_information.
- Ausgabe je Lauf: `modulb_alpha`, `anteil_var`, `anteil_fest`, `n_fest`, `status_quo_var`, `moran_i`, `eigentum_fehlt` und `phantom_<service>`. Als Maß dient die Gruppentabelle „ohne_bbk“.

**Tests**
- V1-Gleichheitstest GRÜN.
- V2-Gleichheitstest gegen HEAD GRÜN: R0 und K1+S+A, je 2 Seeds, Verlauf und Gruppentabelle bitgleich.

**Rauchtest** (R0, Arm 1, 4 Seeds; nur zur Prüfung der Mechanik, kein Ergebnis): Y2 der nicht vorsorgenden G1-Mitglieder (2.537 Personen, in allen Stufen dieselben).

| | Y2 der nicht vorsorgenden G1 |
|---|---|
| α 10 % | 28,4 |
| α 50 % | 25,1 |
| α 90 % | 22,0 |
| α 90 %, geklumpt (Moran's I 0,20) | 22,0 |
| α 90 %, nah am Rand | 22,4 |
| α 90 %, Arm 2 | 24,4 |
| α 90 %, nur Vorräte | 22,2 |
| α 90 %, nur Information | 28,5 |

Wege-Knockouts bei 90 % (Y2 der nicht vorsorgenden G1):

| Knockout | Y2 |
|---|---|
| ohne Kapazität | 25,3 |
| ohne Hilfe | 22,5 |
| ohne Information | 22,0 |
| alle aus | 26,1 |
| alle aus, bei 10 % | 28,5 |

Lesart: Der Schutz läuft vor allem über Kapazität. Ein Rest von rund −2,4 h bleibt auch mit allen drei Wegen aus. Er läuft also über weitere Kanäle, zum Beispiel Abreise, Schlangen als Signal oder Nachsehen. Das ist im Bericht als „Restweg“ zu nennen und keine Zerlegungslücke der Shapley-Rechnung über die drei Wege.

**Offen:** Wunsch an die Bevölkerung, die Spalte `eigentuemer` in die Agentendatei aufzunehmen. Sie entsteht in `merkmale.py`, wird aber nicht exportiert.

## Kipppunkte und Warnkette auf V2 (20.12.2026)
- Neu: `13_v2_kipppunkte.py` (05 bleibt für V1). Es hat folgende Teile:
  - **Teil A:** sozialer Einfluss 0–3 (13 Stufen) in den Lagen R0 und „alle an“, je 20 Seeds. Ausgewertet werden Leuchtturm und Läden je Lauf, ein Multiversum aus 3 Dauern × 3 Grenzen, eine Logistik mit Cluster-Bootstrap und eine Knick-Regression für Y1 und Y2.
  - **Teil B:** Rettungswagen 1–6.
  - **Teil B2:** Leuchtturm-Kapazität 25–100 %.
  - **Teil D:** Resilienzkurven.
  - **Puls-Test:** nur mit `--puls`. Die Validierung rechnet ihn auf V2.
  - **Laufzeit:** 1.479 s mit 4 Prozessen.
- Ergebnisse von 13:
  - **Sozialer Einfluss:** Es gibt keinen Kipppunkt und keine Schwelle im Bereich. Der Leuchtturm ist nie überlastet, die Läden sind es immer. Y2 steigt etwa linear (R0 Stadt 16,8 → 28,5 h); das Nichtlinearitäts-Kriterium ist nirgends erfüllt.
  - **Rettungsdienst:** Die Überlastschwelle liegt bei 4 Rettungswagen, mit Wartezeit 0,96 h (R0) bzw. 0,59 h („alle an“). Mit 3 Wagen steigt die Wartezeit auf 4,0 h bzw. 1,8 h. Y5c steigt mit 2 Wagen auf 29 und mit 1 Wagen auf 56 (R0).
  - **Leuchtturm-Kapazität:** K50 liegt bei 0,45 der Kapazität (R0) bzw. 0,35 („alle an“). Y2 bleibt dabei unverändert.
  - **Resilienz:** Der Versorgungsgrad hat seinen Tiefpunkt bei 0,45 bzw. 0,40. Der Schutzgrad fällt bei „alle an“ bis h72 auf 0,17.
- Neu: `14_v2_warnung.py` analysiert M10. Kalibriert wird nichts. Es läuft über die Münsterland-Variante auf V2 mit Knockouts und Spannen; Laufzeit 287 s.
- Ergebnisse von 14:
  - **Gewarnt nach 5 h:** Im Basislauf sind es 93 %. Ohne Warnung im Haus sind es 80 %, ohne Netz-Schicht (wie V1) 75 %, ohne alle Netz-Wege 62 % (grün).
  - **Stunde 1:** Nach der ersten Stunde sind bereits 57 % gewarnt (Sirene 24 %, Netz 25 %).
  - **Spannen:** Über alle Spannen von Design S bleibt der Wert bei ≥ 80 %.
- Website-Text: `ergebnisse/v2_website_kipppunkte_warnung.md`.
- abm.py ist unverändert; ein V1-Test ist deshalb nicht nötig.
