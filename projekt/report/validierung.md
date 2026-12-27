# Validierung des ABM: Muster aus fremden Ereignissen (POM) und Sensitivitätsanalyse

**Alle Modellwerte in diesem Bericht sind simuliert.** Die Verhaltensparameter stammen aus simulierten Befragten (`01_survey_simulieren.py`), die Bevölkerung ist synthetisch (`bevoelkerung/`). Die Vergleichswerte aus realen Ereignissen sind echte Messungen mit Quelle; Quellen ohne Prüfung am Original sind als „zu prüfen“ markiert.

**Präregistrierung Version 2 (Design A, Modul B):** registriert auf OSF am 20.12.2026 (Teil 1): <https://osf.io/kb58w/>. Text: `validierung/praeregistrierung_v2.md`, PDF und Prüfsummen: `validierung/praeregistrierung_v2_teil1.pdf`, `validierung/praeregistrierung_v2_sha256.txt`. Teil 2 (Faktorliste, δ, Laufzahl, Hashes) registriert am 20.12.2026: <https://osf.io/b6zva/> (`validierung/praeregistrierung_v2_teil2.md`, Tag `v2.0-rc`). Ergebnisse von Design A: Teil 4 unten.

Skripte: `validierung/`. Grundlagen: `report/abm_validierung_leitfaden.md` (Abschnitte 2, 3, 5), `report/kipppunkte_methodik.md` (Abschnitt 2), `kontext/empirie_stromausfaelle.md`.

---

## Teil 1 – Präregistrierung (festgelegt am 17.12.2026, ca. 21:00 Uhr, VOR dem ersten Validierungslauf)

**Warum vorher?** Wer erst rechnet und dann Ziele und Toleranzen festlegt, kann sie unbewusst so wählen, dass das Modell besteht. Darum stehen Muster, Zielwerte, Toleranzen, Szenario-Varianten und die Ampelregel hier und maschinenlesbar in `validierung/muster.json`. Der SHA-256-Prüfwert dieser Datei steht in `validierung/praeregistrierung_sha256.txt`; `validierung/01_muster_pruefen.py` bricht ab, wenn die Datei sich verändert hat. Spätere Änderungen gehen nur als „Abweichung“ (Teil 3) mit Begründung.

**Ansatz:** Pattern-oriented modelling (Grimm et al. 2005, *Science* 310, 987–991; DOI nicht geprüft). Das Modell soll mehrere schwache, voneinander unabhängige Muster gleichzeitig treffen. Kalibriert wurde nur an **einem** Muster (Berlin Sept. 2025, Leuchtturm-Nutzung, Regler `anlaufstelle_verschiebung = −6`). Dieses Muster (M1/M1b) läuft als Kontrolle mit, zählt aber **nicht** als Validierung. Alle anderen Muster (M2–M10) waren nie Kalibrierziel: Out-of-sample.

**Ampelregel:** grün = Modellmittel (20 Läufe, synthetische Bevölkerung) liegt im grünen Bereich; gelb = im gelben Bereich (Richtung stimmt, Größe bis etwa Faktor 2 daneben); rot = außerhalb. Bei Quellen „zu prüfen“ höchstens gelb. Zusätzlich wird der Monte-Carlo-Standardfehler berichtet; liegt das Mittel weniger als 2 Standardfehler von einer Grenze entfernt, steht „knapp“ daneben.

| ID | Muster | Variante | Modellgröße | Ziel | grün | gelb | Quelle |
|---|---|---|---|---|---|---|---|
| M1 | Leuchtturm-Nutzung (Kontrolle, kalibriert) | Berlin 2025: Sept., 60 h, Warnung nach 6 h | Nutzer-Anteil bis Ende | 1 % | 0,5–3 % | 0,25–6 % | Drs. 19/24122 (Umrechnung zu prüfen) |
| M1b | Last je Leuchtturm (Kontrolle) | wie M1 | Personen je Leuchtturm und Stunde | 3 | 1,5–6 | 0,75–12 | wie M1 |
| M2 | Notunterkunft kaum genutzt | Köpenick 2019: Feb., 31 h, Beginn 14 Uhr, 2–10 °C, nur Radio/Lautsprecher | höchste Belegung Wärmestube / Bevölkerung | ≤ 0,1 % | ≤ 0,1 % | ≤ 0,3 % | DRK 2020, Bd. 7 Teil 2; Breuer et al. 2021 |
| M3 | Zuhause verlassen | Texas 2021: Frost ab Stunde 0, 48 h | Anteil abgereist bis Ende | 18 % | 10–25 % | 5–35 % | Watson et al. 2021 (Hobby School) |
| M4 | Öffentliche Unterkunft fast nie | wie M3 | geschätzter Anteil jemals in der Wärmestube | 0,4 % | ≤ 1 % | ≤ 3 % | Watson et al. 2021 |
| M5 | Ein guter Teil hört Radio erst spät | Spanien 2025: 12 h, Beginn 12:33, warm, Meldung nach 1 h | Anteil der zuerst per Radio Erreichten, die erst nach > 2 h erreicht wurden | 35,8 % | 21–51 % | 11–61 % | CIS 3513, P4a |
| M6 | Wasser fehlt kaum | wie M5 | Anteil ohne Wasser am Ende | 3 % | ≤ 6 % | ≤ 12 % | CIS 3513, P12a |
| M7 | Medikamente fehlen kaum | wie M5 | Anteil mit leerer Dauermedikation | 0,5 % | ≤ 1 % | ≤ 3 % | CIS 3513, P12a |
| M8 | Warnreichweite mit Netz (Obergrenze) | S1, Mobilfunk durchgehend da | Gewarnte 12 h nach der Warnung | 95 % | ≥ 85 % | ≥ 70 % | BBK Warntag 2024, vorläufig (zu prüfen) |
| M9 | Cell Broadcast führt | wie M8 | Rang von CB unter den Erstkanälen | 1 | 1 | 1–2 | wie M8 (zu prüfen) |
| M10 | Nach 5 h erst die Hälfte informiert | Münsterland 2005: ohne CB/App, Radio nach 1 h | Gewarnte in Stunde 5 | 50 % | 30–70 % | 15–85 % | Ohder & Sticher 2011 nach Menski & Gardemann 2008 (zu prüfen) |

**Bekannte Schwächen, vorab benannt:**
- Kein reales Ereignis entspricht Sankt Augustin; Köpenick und Berlin hatten ein intaktes Umland, Texas Gasheizungen und vereiste Straßen, Spanien dauerte nur 10–18 h. Die Muster sind Größenordnungen.
- M5 und M9: Das Modell speichert nur den **ersten** Kanal, über den jemand gewarnt wird; die Umfragen fragen nach allen Kanälen. M5 dürfte dadurch eher zu hoch ausfallen.
- M4: Das Modell zählt die Belegung je Stunde, nicht Personen; „jemals“ wird als Belegungsstunden / mittlere Aufenthaltsdauer (6 h) geschätzt.
- M3: Im Modell heißt es „Gebiet verlassen“; in Texas zählte auch der Umzug zu Nachbarn in derselben Stadt.

**Nur Eingabe, keine Validierung** (wird nicht als Treffer gezählt): Batterieradio-Besitz (Spanien 49,6 %; steckt schon in den simulierten Befragten, Bevölkerung 48,5 %), Warnzeitpunkte Berlin 2025/2026 (Eingabe `warnung_ab`), Mobilfunkverlauf (Eingabe `netz_kurve`). Nicht prüfbar: Belegung Berlin Jan. 2026 (keine Zahl), „keine Panik“ (kein Panik-Mechanismus im Modell), Texas „75 % Mühe bei Lebensmitteln“ (anderes Konstrukt).

### Präregistrierung Sensitivitätsanalyse (Punkt 5)

- **Methode:** Morris-Elementareffekte (Morris 1991, *Technometrics* 33(2), 161–174; Campolongo et al. 2007, *Environmental Modelling & Software* 22(10), 1509–1518; DOIs nicht geprüft), eigene Umsetzung in NumPy (kein neues Paket nötig), 4 Stufen je Faktor, Sprung Δ = 2/3 des Bereichs. Danach Sobol-Indizes (Saltelli-Schema, Schätzer nach Jansen; Saltelli et al. 2010, *Computer Physics Communications* 181(2), 259–270; DOI nicht geprüft) für die 5 wichtigsten Faktoren nach μ\*.
- **Faktoren und Bereiche** (Grundwert in Klammern; alle gesetzte Annahmen aus `daten/szenario.json`, `abm_annahmen`):

| Faktor | Grundwert | Bereich |
|---|---|---|
| Notstrom-Anteil Läden | 0,08 | 0,02–0,30 |
| Notstrom-Anteil Tankstellen | 0,02 | 0–0,20 |
| Notstrom-Anteil Apotheke/Arzt | 0,05 | 0–0,30 |
| Diesel-Dauer (h) | 20 | 8–72 |
| `anlaufstelle_verschiebung` | −6 | −8 bis −4 |
| sozialer Faktor | 1,0 | 0–2 |
| Warnung ab Stunde | 3 | 1–12 |
| Wärmeplätze je 2.500 Ew. | 11 | 5–22 |
| Anteil, der die Leuchttürme kennt | 0,24 (Bevölkerung) | 0,1–0,9 |
| Kapazität Leuchtturm je 2.500 Ew. | 13 | 6–26 |
| Aufstockung nach Warnung | × 2 | × 1–3 |
| Kapazität Läden je 2.500 Ew. | 96 | 48–192 |
| Lager Läden je 2.500 Ew. | 2.000 | 1.000–4.000 |
| Folgegang-Rate bei knappem Vorrat | 0,2 | 0,1–0,4 |
| Nacht-Faktor | 0,15 | 0,05–0,4 |
| Akutrate je Tag | 0,01 | 0,005–0,02 |
| Anteil mit Batterieradio | 0,49 (Bevölkerung) | 0,3–0,6 |

- **Zielgrößen:** Versorgungsgrad (Mittel über 72 h), Anteil ≥ 12 h am Stück unversorgt (`je_luecke_lang` am Ende), Schutzgrad (Mittel), Leuchtturm-Last (Spitze von K an der Anlaufstelle) und Leuchtturm-Nutzer-Anteil.
- **Szenario:** S1 (Grundszenario), synthetische Bevölkerung, Seeds je Punkt fest (Common Random Numbers zwischen den Punkten einer Trajektorie).
- **Umfang:** r = 20 Trajektorien × 18 Punkte = 360 Läufe; Konvergenz: Rangfolge nach μ\* mit r = 10 gegen r = 20 (Spearman) und Bootstrap-Intervalle für μ\*. Der Anteil des reinen Zufalls wird mit 20 Wiederholungen am Grundpunkt geschätzt und neben μ\* gestellt.
- **Hysterese-Test** (`kipppunkte_methodik.md`, Abschnitt 2, Variante Puls-Test): Ein Hin- und Rücklauf über den sozialen Faktor ist im Modell nicht möglich, weil jeder Lauf neu startet (kein Zustand wird übergeben). Darum: Ab Stunde 24 fällt der Leuchtturm 6 h aus (Kapazität 0), danach normal. Vergleich mit dem Lauf ohne Puls bei gleichem Seed, für sozialen Faktor 0,5 / 1 / 2 / 3. **Kriterium:** Kehren Schlange und Kritikalität binnen 12 h nach Ende des Pulses auf den Verlauf ohne Puls zurück (Abstand < 10 % bzw. K-Differenz < 0,1), ist das System dort monostabil → „Überlastschwelle“, kein Kipppunkt. Bleibt die Abweichung bis Stunde 72 oder wächst sie mit dem sozialen Faktor, ist das ein Hinweis auf Selbstverstärkung.

---

## Teil 2 – Ergebnisse (Endlauf)

> **Stand: Endlauf 17.12.2026, 22:40–23:20 Uhr (UTC)**, mit dem fertigen Modell nach Nachtrag 11 von Thread C (`abm.py`, `daten/szenario.json`, Grundszenario R0: Warnung nach 3 h, Mobilfunk Berlin mit Aggregaten, Batterieradio 25 %, BBK-Vorsorge 10 %). 56.060 Agenten (synthetische Bevölkerung, 20 Replikate). Gerechnet in einer Cloud-Umgebung mit Kopien dieser Dateien (Python 3.13, numpy/pandas wie `requirements.txt`), damit der Mac frei blieb; auf dem Mac reproduzierbar mit `./validierung/alle_validierung.sh`. Die Vorschau vom frühen Abend (altes Modell) liegt in `_archiv/validierung_vorschau/`; die Aussagen sind gleich geblieben. Alle Modellwerte sind simuliert.

> **Bekannte Einschränkung dieses Laufs (Modellstand V1):** Die Nachbarschaften der Agenten (soziale Hinweisreize) waren in V1 effektiv Nachbarn innerhalb derselben 1-km-Zelle statt der nächsten Nachbarn im 100-m-Raster, weil die Koordinaten gerundet waren. Die Korrektur kommt in V2 als Schalter `koordinaten="zelle"`. Betroffen sind vor allem Größen, die vom sozialen Faktor abhängen (Versorgungsgrad, Leuchtturm-Nutzung, Morris/Sobol für den sozialen Faktor). Nach V2 sollte die Validierung mit `./validierung/alle_validierung.sh` neu laufen.

### 2.1 Muster aus fremden Ereignissen (Punkt 4)

![Ampel](../validierung/V1_muster_ampel.png)

| ID | Muster | Ziel | Modell (Mittel ± MC-SE) | Ampel | Bemerkung |
|---|---|---|---|---|---|
| M1 | Leuchtturm-Nutzung Berlin 2025 (Kontrolle, kalibriert) | 1 % | 3,3 % ± 0,03 | 🟡 gelb | Selbst am Kalibrierziel rund dreimal so hoch wie Berlin. Tiefer kommt das Modell nicht, weil Infosuche, Akutfälle ohne Netz und Geräte Menschen ohnehin hinführen (C, Nachtrag 6). |
| M1b | Last je Leuchtturm (Kontrolle) | 3 /h | 5,1 /h | 🟡 gelb | wie M1; Quelle zu prüfen |
| M2 | Notunterkunft kaum genutzt (Köpenick 2019) | ≤ 0,1 % | 0,013 % | 🟢 grün | bei 2–10 °C und 31 h kühlen Wohnungen kaum aus; eher schwacher Test |
| M3 | Zuhause verlassen (Texas 2021) | 18 % | 11,3 % ± 0,1 | 🟢 grün | untere Hälfte des grünen Bereichs; seit Nachtrag 11 entscheidet der Haushalt (vorher 14 %) |
| M4 | Öffentliche Unterkunft fast nie (Texas 2021) | 0,4 % | 0,15 % | 🟢 grün | Schätzung über Belegungsstunden |
| M5 | Radio: ein Drittel hört erst nach > 2 h (Spanien 2025) | 35,8 % | 35,9 % ± 0,4 | 🟢 grün | stärkster Treffer, nie kalibriert. Mit spanischem Batterieradio-Anteil (50 % statt 25 %) 32,5 %, ebenfalls grün |
| M6 | Wasser fehlt kaum (Spanien 2025) | 3 % | 0 % | 🟢 grün | **schwacher Test**: in 12 h kann im Modell kein Wasser ausgehen |
| M7 | Medikamente fehlen kaum (Spanien 2025) | 0,5 % | 0 % | 🟢 grün | **schwacher Test**, wie M6 |
| M8 | Warnreichweite mit Netz (Warntag 2024) | 95 % | 99,0 % | 🟡 gelb | Wert im grünen Bereich, Quelle vorläufig; Modell eher optimistisch (Warntag ist schon Obergrenze) |
| M9 | Cell Broadcast führt (Warntag 2024) | Rang 1 | Rang 1 | 🟡 gelb | getroffen, Quelle vorläufig |
| M10 | Nach 5 h erst die Hälfte informiert (Münsterland 2005) | 50 % | 74,4 % ± 0,2 | 🟡 gelb | **Modell informiert zu schnell** (Sirene, Nachbarn, Autoradio); Quelle zu prüfen |

**Bilanz:** Kein Muster ist rot. Von den neun Out-of-sample-Mustern (M2–M10) sind vier ohne Einschränkung grün (M2–M5), zwei grün, aber schwache Tests (M6, M7), und drei gelb (M8–M10, alle mit vorläufiger oder Zweitquelle). Die Kontrolle am Kalibrierziel (M1/M1b) ist gelb. Die Gelb-Fälle zeigen eine **gemeinsame Richtung**: Das Modell bringt Menschen eher zu schnell an Informationen (M10, M8) und eher zu oft zum Leuchtturm (M1). Beides hängt zusammen, denn wer gewarnt ist, kennt den Leuchtturm.

### 2.2 Morris-Screening (Punkt 5a)

![Morris](../validierung/V2_morris.png)

Grundszenario R0, 18 Faktoren, r = 20 Trajektorien × 19 Läufe + 20 Läufe am Grundpunkt (400 Läufe). Konvergenz: Rangfolge erste Hälfte gegen alle Trajektorien Spearman 0,90–0,99; die ersten zwei bis drei Faktoren sind in den Bootstrap-Intervallen klar vom Rest getrennt.

| Zielgröße (Wert in R0) | wichtigste Annahmen (μ\*, Änderung über den ganzen Bereich) | Zufall (SD) |
|---|---|---|
| Versorgungsgrad (0,77) | sozialer Faktor 0,084 · Kapazität Läden 0,081 · Diesel-Dauer 0,053 · Notstrom Läden 0,038 · BBK-Vorsorge 0,036 | 0,004 |
| ≥ 12 h unversorgt (26 %) | Kapazität Läden 0,087 · BBK-Vorsorge 0,048 · Notstrom Läden 0,040 · Diesel-Dauer 0,037 | 0,003 |
| Schutzgrad (0,81) | Akutrate 0,005 · Diesel-Dauer 0,004 · BBK-Vorsorge 0,003 · Notstrom Apotheke/Arzt 0,003 | 0,001 |
| Leuchtturm-Last (K = 0,53) | Kapazität Leuchtturm 1,02 · Warnung ab 0,50 · Rest ≤ 0,06 | 0,04 |
| Leuchtturm-Nutzer (4,9 %) | Verschiebung Anlaufstelle 0,020 · Warnung ab 0,010 · sozialer Faktor 0,004 | 0,001 |

**Ohne messbare Wirkung** (μ\* nicht größer als der Zufall) bei allen Zielgrößen: Aufstockung nach der Warnung, Wärmeplätze und der Anteil, der die Leuchttürme vorher kennt. Das Lager der Läden wirkt kaum. Das ist ein Befund: In R0 (ohne Kältewelle) ist die Wärmestube nie voll und der Leuchtturm nie am Limit; der Engpass ist der Durchsatz der wenigen Läden mit Strom, nicht ihr Bestand. Bemerkenswert: Schon die kleine Spanne der BBK-Vorsorge (5–20 % der Haushalte) wirkt so stark wie Notstrom oder Diesel.

### 2.3 Sobol-Indizes (Punkt 5b)

![Sobol](../validierung/V3_sobol.png)

Die fünf Faktoren mit dem größten normierten μ\*: Diesel-Dauer, sozialer Faktor, Kapazität Leuchtturm, Kapazität Läden, BBK-Vorsorge. N = 256, 1.792 Läufe. Konvergenz: ST mit halbem N weicht höchstens um 0,1 ab (meist < 0,02).

| Zielgröße | Varianzanteile ST (95-%-Bootstrap) | Wechselwirkung (ST − S1) | Zufall |
|---|---|---|---|
| Versorgungsgrad | sozialer Faktor 0,51 (0,43–0,61) · Kapazität Läden 0,39 (0,33–0,47) · BBK 0,06 | klein (≤ 0,02) | 1 % |
| ≥ 12 h unversorgt | Kapazität Läden 0,78 (0,65–0,90) · BBK 0,19 (0,16–0,22) · Diesel 0,02 | klein | 1 % |
| Schutzgrad | BBK 0,53 (0,44–0,63) · sozialer Faktor 0,07 · Diesel 0,06 · Läden 0,06 | mittel | 45 % |
| Leuchtturm-Last | Kapazität Leuchtturm 0,95 (0,82–1,08) | keine | 4 % |
| Leuchtturm-Nutzer | sozialer Faktor 0,68 · BBK 0,39 · Läden 0,22 · Diesel 0,10 | **groß** (Summe ST ≈ 1,4) | 17 % |

Bei Versorgung und Leuchtturm-Last verhält sich das Modell **fast additiv**: Jede Annahme wirkt weitgehend für sich. Anders beim Leuchtturm-Besuch: Ob Menschen dort hingehen, entsteht aus dem Zusammenspiel von sozialem Einfluss, Vorsorge und der Lage in den Läden (wer im Laden nichts bekommt, geht eher zum Leuchtturm). Beim Schutzgrad ist fast die Hälfte der Streuung Zufall; die Indizes dort sind nur grob.

### 2.4 Hysterese-/Puls-Test (Punkt 5c)

![Puls-Test](../validierung/V4_hysterese.png)

Der Leuchtturm fällt in Stunde 24–30 aus; die Schlange wächst auf 180–235 Personen. **In allen 50 Paaren (5 Stufen × 10 Seeds) ist die Schlange spätestens eine Stunde nach Wiederöffnung wieder auf dem Verlauf ohne Puls**, auch bei sozialem Faktor 3 und halber Kapazität. Bis Stunde 72 bleibt kein Unterschied (≥ 12 h unversorgt: höchstens 0,13 Prozentpunkte). Das System ist am Leuchtturm **monostabil**: Es gibt dort **keinen Kipppunkt im Sinne einer Bifurkation mit Hysterese**, sondern eine **Überlastschwelle**. Das stützt `report/kipppunkte_methodik.md` („Überlastschwelle“ statt „Kipppunkt“) und Cs Befund, dass über den sozialen Faktor keine Schwelle liegt.

### 2.5 Kurzfazit für die Website (Entwurf)

> **Wie gut ist das Modell?** Wir haben vorab festgelegt, welche Muster aus echten Stromausfällen das Modell treffen muss, mit Zielwert und Toleranz, und erst dann gerechnet. Ohne daran angepasst zu sein, trifft es, dass ein Teil der Menschen sein Zuhause verlässt (Texas 2021), dass Notunterkünfte kaum genutzt werden (Köpenick 2019, Texas) und dass ein Drittel der Radiohörenden erst nach mehr als zwei Stunden einschaltet (Spanien 2025). Es liegt aber auch daneben: Es informiert die Menschen schneller als 2005 im Münsterland und schickt selbst nach der Kalibrierung etwa dreimal so viele zum KAT-Leuchtturm wie in Berlin 2025. Kein Muster ist rot.
>
> **Was treibt die Ergebnisse?** Eine Sensitivitätsanalyse über 18 gesetzte Annahmen zeigt: Ob Menschen versorgt bleiben, hängt vor allem davon ab, wie viele Läden im Ausfall verkaufen können, wie stark sich Menschen von ihren Nachbarn mitziehen lassen und wie viele Haushalte vorgesorgt haben. Wie voll die Leuchttürme werden, hängt an ihrer Kapazität und am Zeitpunkt der Warnung. Wärmeplätze und die Aufstockung nach der Warnung ändern im Grundszenario nichts.
>
> **Gibt es einen Kipppunkt?** Nein. Nach einem künstlichen sechsstündigen Ausfall des Leuchtturms baut sich die Schlange binnen einer Stunde ab. Es gibt eine Überlastschwelle, aber keinen Zustand, aus dem das System nicht von allein zurückkommt.
>
> *Alle Modellwerte sind simuliert; die Vergleichswerte stammen aus Befragungen und Berichten zu realen Ereignissen.*

### 2.6 Was daraus fürs Modell folgt (Vorschläge, nicht umgesetzt)

1. **Informationsgeschwindigkeit dämpfen** (M10, M8): Nachbarn- und Sirenenkanal sind wahrscheinlich zu wirksam (`empfang_pro_stunde.nachbarn`, `sirene_verstehen_faktor`). Erst mit geprüfter Münsterland-Quelle ändern.
2. **Leuchtturm-Grundlast** (M1): Die Nutzung bleibt auch kalibriert bei gut 3 %; prüfen, ob `info_aufwand` und der Weg „Akutfall ohne Netz → Leuchtturm“ zu stark sind.
3. **Schwache Tests ersetzen** (M6, M7): Für Wasser und Medikamente ein längeres Ereignis mit Daten suchen.
4. **Sensitivität im Kälte-Szenario (B1/C3) wiederholen**: Wärmeplätze und Aufstockung wirken erst dort (Aufruf mit anderem Basisszenario wäre eine kleine Erweiterung von `faktoren.einstellungen`).
5. **Sobol-Auswahl unter Kälte**: dann Wärmeplätze und Warnzeit voraussichtlich unter den Top 5.

## Teil 3 – Abweichungen von der Präregistrierung

1. **Leuchtturm-Last** (Sensitivität): Spitze von K nur über Stunden, in denen der Leuchtturm besetzt ist. Grund: Im Rauchtest zeigte sich, dass `abm.py` vor der Besetzung K = Nachfrage / max(Kapazität, 1) rechnet; mit Warnung in Stunde 1 entstanden künstliche Spitzen K ≈ 20. Festgelegt vor den Läufen mit der Bevölkerung.
2. **Puls-Test**: Zusätzlich zum präregistrierten Einzelvergleich je Seed ein Vergleich der Mittelwerte über die Seeds. Grund: Auch bei gleichem Seed laufen die Zufallszahlen nach dem Puls auseinander. Beide Kriterien stehen in `validierung/hysterese_zusammenfassung.csv`; mit der Bevölkerung kommen beide zum gleichen Ergebnis.
3. **Sobol-Auswahl**: Präregistriert war „5 wichtigste nach μ\*“ ohne Regel, wie über Zielgrößen zusammengefasst wird. Gewählt: Maximum des je Zielgröße normierten μ\* (ein Faktor zählt, wenn er für irgendeine Zielgröße wichtig ist). Ein erster Versuch mit mittlerem Rang hätte die Ladenkapazität ausgeschlossen, obwohl sie für die Versorgung der wichtigste Faktor ist; er wurde vor Ende abgebrochen.
4. **Grundszenario**: Thread C baut das Szenario-Set um (neues Grundszenario R0). Die Varianten in `muster.json` sind Abweichungen vom jeweiligen Grundszenario und gelten unverändert für R0; der Endlauf ist auf R0 gerechnet.
5. **Batterieradio und BBK-Vorsorge (Nachtrag 11 von C)**: `abm.py` setzt den Batterieradio-Anteil jetzt selbst (Regler `batterieradio_anteil`, 25 %); die präregistrierte Änderung der Agententabelle würde überschrieben. Der Faktor ist darum jetzt dieser Regler mit Bereich 15–50 % (Deutschland ca. 22 %, Spanien 50 %). Neu aufgenommen als 18. Faktor: `bbk_anteil` (Status quo 10 %, Spanne 5–20 % laut `szenario.json`), weil er seit Nachtrag 11 eine zentrale gesetzte Annahme ist. Morris dadurch 19 statt 18 Läufe je Trajektorie.
6. **Muster M5 zusätzlich mit 50 % Batterieradio** (spanischer Wert) gerechnet, nur als Zusatz; gewertet wird die präregistrierte Variante.
7. **Leuchtturm-Last**: Seit Nachtrag 11 setzt `abm.py` K = 0, solange der Leuchtturm nicht besetzt ist (Befund aus Abweichung 1, an C gemeldet). Die eigene Umgehung in `faktoren.py` bleibt, ändert aber nichts mehr.
8. **Ergänzung im OSF-Formular zu Version 2** (20.12.2026, nur im Feld „Number of Simulation Repetitions“, nicht im PDF): Fallen in einer Zelle mehr als 10 % der Seeds technisch aus, wird die Zelle als unzuverlässig gekennzeichnet und die Ursache vor jeder Auswertung behoben und berichtet. Wird in Teil 2 übernommen.

**Zu Version 2:** Die Abweichungen 9–23 stehen in `validierung/praeregistrierung_v2.md`, `praeregistrierung_v2_teil2.md` und `praeregistrierung_v2_teil2b.md`, Abweichung 24 in Teil 4b. Bei einer Gesamtprüfung am 26.12.2026 kamen dazu:

25. **H-B2, Vergleich Gerade gegen Knick** (registriert in Teil 1, Abschnitt 7.4, und Abweichung 21; bis dahin nicht berichtet): nachgeholt mit `validierung/14_modulb_linear_knick_v2.py` (je Durchgang ein Seed ausgelassen, 30 Seeds, Ausgabe `modulB/modulb_linear_gegen_knick.csv`). In R0 ist der Vorhersagefehler (MSE) der Geraden 0,186, der des Knicks 0,167; Differenz 0,019 [0,012; 0,026], Knick besser in 24 von 30 Durchgängen. Unter „alle an“ 0,231 gegen 0,159; Differenz 0,072 [0,059; 0,085], 29 von 30. Der Knick beschreibt die Kurve also etwas besser. Die Gerade erklärt trotzdem 99 % (R0) bzw. 96 % (alle an) und weicht höchstens um 0,5 h bzw. 0,9 h ab. Die Aussage „fast linear, keine Schwelle“ bleibt.
26. **H-A mit Älteren in Heimen** (`g1_inkl_gu`, registriert in Teil 1, Abschnitt 6.3): am 26.12.2026 nachgeholt mit `validierung/15_zusatzlaeufe_v2.py` (acht Zellen × 30 gepaarte Läufe, Seeds von Design A, Ausgaben `designA/zusatz_*.csv`). Die Gruppe wächst von 2.802 auf 3.328 Personen. Δ liegt in Y1 bei −0,25 pp [−0,91; +0,35] und in Y2 bei +0,90 h [+0,37; +1,39], also ganz innerhalb der Mindestrelevanz von 2,0 pp bzw. 4,61 h. Die Aussage zu H-A1 und H-A2 ändert sich nicht. Die Belastung der Gruppe ist niedriger, wenn Heime mitzählen (alle an: Y1 13,1 statt 15,5 %, Y2 41,1 statt 46,3 h), weil Heime im Modell eine eigene Versorgung haben und langsamer auskühlen.
27. **Sensitivität für isolierte Haushalte** (`n_isoliert`, registriert in Teil 1, Abschnitt 8): mit demselben Skript für die Werte 0, 0,25 und 0,5 nachgeholt. Der Wert ist ein Gewicht: Er sagt, wie viel die Nachbarschaftskontakte von Haushalten ohne Familie und Bekannte in der Stadt zählen (0 = keine Kontakte, 1 = wie bei allen anderen). Δ bleibt überall ganz innerhalb der Mindestrelevanz (Y1 −0,43 pp [−0,87; +0,04] bei 0 und −0,09 pp [−0,65; +0,43] bei 0,5; Y2 +0,91 h bzw. +1,18 h). Ohne jeden Nachbarschaftskontakt steigt die Belastung von G1 (alle an: Y1 17,1 statt 15,5 %, Y2 47,6 statt 46,3 h; R0: Y1 4,6 statt 3,6 %), in der Stadt insgesamt kaum (alle an: Y1 11,6 statt 11,3 %). Der Standardwert 0,25 bleibt eine Annahme ohne Daten.

    Zu 26 und 27: Die Kontrollvariante „wie Design A“ gibt Δ −0,01 pp und +0,82 h, die versiegelten Läufe geben +0,09 pp und +0,81 h. Der kleine Unterschied entsteht, weil auf einem anderen Rechnertyp gerechnet wurde; bitgleich sind Läufe nur auf derselben Rechnerart. Beide Auswertungen sind erkundend, weil die Hauptergebnisse schon bekannt waren.
28. **Auskühlzeit als Gruppenmechanismus**: Teil 1 und frühere Fassungen von `odd.md` nennen sie als Grund, warum sich Gruppen unterscheiden. Im Code ist sie für alle Wohnungen gleich verteilt, nur Heime kühlen langsamer aus. Die Kälte trifft G1 stärker, weil dort schon im Grundszenario länger die Versorgung fehlt (20,2 gegen 16,8 h in der Mitte) und deshalb öfter zwei Mängel zusammenkommen. Rechnung und Entscheidungen sind nicht betroffen, nur die Begründung.
29. **Holm-Reihenfolge in Modul B**: `10_modulb_auswertung_v2.py` ordnet H-B5 beim Sortieren mit der Mindestrelevanz δ statt mit δ/2 ein. Mit δ/2 ergeben sich dieselbe Reihenfolge und dieselben Entscheidungen. Das Skript ist mit seinem Hash registriert und bleibt deshalb unverändert.
30. **Kleinere Eigenheiten im Code**, dokumentiert statt geändert, weil `abm.py` mit seinem Hash registriert ist: (a) Haushalte, die abreisen wollen und kein Benzin bekommen, bleiben zu Hause, zählen für die Nachbarn aber als losgegangen. Eine Gegenrechnung (sechs gepaarte Läufe je Lage) verändert Y1 der Stadt um höchstens 0,03 pp und Y2 um 0,02 h, in G1 höchstens 0,2 pp und 0,05 h. (b) Die Wartezeit auf den Rettungswagen zählt nur Einsätze, die im Zeitraum bedient wurden; bei ein bis zwei Wagen ist sie deshalb unterschätzt. (c) Der Zwischenspeicher für Läufe erkennt Änderungen an den Netzdateien und an `kritis.json` nicht; wer diese Dateien ändert, muss ihn vorher löschen.

## Teil 4 – Design A (Version 2): Trifft eine Krisenverkettung allein lebende Menschen ab 75 stärker?

**Simuliert.** 192 Zellen × 30 Läufe = 5.760 Läufe (Faktor F nach der Vorprüfung gestrichen), Seeds 0–29 gepaart, Rohläufe versiegelt und erst nach Registrierung von Teil 2 geöffnet (Hash geprüft). Auswertung: `validierung/07_auswertung_v2.py`, Ausgaben in `validierung/designA/`.

**Primäre Hypothesen (98,75-%-Intervall, Entscheidung gegen δ):**

| | Maß | Δ = IC_G1 − IC_Mitte | Intervall | δ | Entscheidung |
|---|---|---|---|---|---|
| H-A1 | Y1 (Anteil ≥ 12 h mit ≥ 2 Mängeln) | +0,09 pp | [−0,58; +0,80] | 2,0 pp | **widerlegt**: kein überproportionaler Compound-Effekt |
| H-A2 | Y2 (Mangel-Personenstunden) | +0,81 h | [+0,30; +1,34] | 4,61 h | **widerlegt**: kein überproportionaler Compound-Effekt |

Lesart: Die Verkettung aller sechs Stressoren trifft Alleinlebende ab 75 **nicht nennenswert stärker** als die Mitte der Bevölkerung. In Y2 ist ein kleiner Mehr-Effekt von knapp 1 Stunde nachweisbar (größer als in allen 20 Platzhalter-Gruppen), er liegt aber deutlich unter der vorab festgelegten Mindestrelevanz von 4,6 h. G1 ist dennoch stärker belastet, nur nicht *über die Summe der Einzeleffekte hinaus*: Die Kälte wirkt in G1 stärker (linearer Kälte-Kontrast Y1 10,8 gegen 8,4 in der Mitte).

**Sekundär (Holm):** S-A1 (G2 Pflegebedarf, G3 ohne Auto, G4 Kleinkind, je Y1 und Y2): alle sechs **widerlegt** (|Δ| ≤ 0,5). S-A2 Kälte × Wasser für G1 gegen Mitte: **widerlegt**, Richtung sogar negativ (Y1 −0,62 pp, Y2 −0,20 h).

**Beschreibend:**
- Der Gesamt-Compound selbst ist in Y1 überadditiv (Stadt +1,6 pp, G1 +1,7 pp), in Y2 unteradditiv (Stadt −1,5 h, vor allem W × H über die Versorgung). Ohne Winter-Kopplungen (S aus) ähnlich; bei Kältestufe 2 ähnlich.
- Varianzanteile: Y1 hängt fast nur an der Kälte (95–97 %); Y2 an Kälte (~45 %), später Warnung (~38 %) und Herdenverhalten (11–16 %). Mobilfunk, Nachbarschaftshilfe, Wasser und S je ≤ 2 %.
- Kälte als Dosis: kein quadratischer Anteil (Intervalle um 0), die Wirkung folgt linear der Temperaturabsenkung.
- A × K × S ist in G1 negativ (Y1 −0,74 pp): eher Überlappung als Verstärkung.
- Platzhalter-Test: Δ_pseudo Y1 −0,51 bis +0,40, Y2 −0,29 bis +0,54 (Pseudogruppen liegen nahe der Mitte, weil die Mitte ~85 % des Pools stellt; Abweichung 14).

**Grenzen:** Alle Aussagen gelten unter den Modellannahmen (Teil 1, Abschnitt 10). Gruppen unterscheiden sich im Modell nur über benannte Mechanismen (Auto, Radio, Netz, Mobilität, Pflege; die Auskühlung ist für alle Wohnungen gleich verteilt, Abweichung 28); eine fehlende Wechselwirkung kann auch heißen, dass das Modell einen realen Verstärkungsweg nicht enthält.

**Erkundend (nicht präregistriert, nach der Auswertung gerechnet):** Zweifach-Wechselwirkungen aus R0 (S an, Mittel über 30 Seeds, ±95-%-Spanne aus MCSE). Größte: W × H in Y2 −1,3 h (Stadt und G1; die Überlappung liegt bei der Versorgung, nicht bei der Information: Herdenverhalten wirkt über die Schlangen, späte Warnung vor allem über Stunden ohne Information; warum sie sich überlappen, wurde nicht untersucht), K × A in Y1 Stadt +0,8 pp (±0,05). Im Ganzen ist Y1 überadditiv: „alle an“ − R0 = +9,3 pp gegen +7,7 pp Summe der Einzeleffekte (Stadt), in G1 +11,7 gegen +10,0.

## Teil 5 – Modul B (Version 2): Schützt die Vorsorge der anderen auch Alleinlebende ab 75?

**Simuliert.** 183 Zellen × 30 Läufe = 5.490 Läufe (Seeds 8000–8029, gepaart), gerechnet nach Registrierung von Nachtrag 2b (https://osf.io/9xpf7/), versiegelt 20.12.2026 10:45 (Rohläufe SHA 0bedef2d…), Hash des Auswertungsskripts geprüft. Auswertung: `validierung/10_modulb_auswertung_v2.py`, Ausgaben in `validierung/modulB/`. Maß Y2 = Mangel-Personenstunden der **nicht vorsorgenden** Mitglieder einer Gruppe; IE(α) = Y2(α) − Y2(10 %), negativ = Schutz. δ_B = 2,85 h.

**Primäre Hypothese (97,5-%-Intervall):**

| | Kontrast | IE | Intervall | Entscheidung |
|---|---|---|---|---|
| H-B1 | G1, R0, geklumpt, Arm 1, α = 80 % | **−5,38 h** | [−5,56; −5,21] | **bestätigt: Herdenschutz** |
| (Y1, Sensitivität) | dasselbe | −1,76 pp | [−1,93; −1,60] | beschreibend |

Lesart: Wenn 80 statt 10 % der übrigen Haushalte nach BBK vorsorgen, verbringen Alleinlebende ab 75, die selbst **nicht** vorsorgen, rund 5,4 Stunden weniger in Mangel (Grundniveau 28,5 h, also knapp ein Fünftel weniger). Das ist fast doppelt so viel wie die Mindestrelevanz.

**Sekundär (Holm in Intervallen; die Folge bricht beim ersten „unklar“ ab):**

| | Wert | Intervall | Entscheidung |
|---|---|---|---|
| H-B1 Arm 2, G3 ohne Auto | −3,17 h | [−3,26; −3,07] | bestätigt |
| H-B4 Klumpung schwächt (geklumpt − gleich) | −0,12 h | [−0,48; +0,22] | widerlegt: Klumpung ohne Einfluss |
| H-B5 Kapazität × Hilfe | −0,29 h | [−0,64; +0,09] | widerlegt: Wege verstärken sich nicht |
| H-B5 Kapazität × Information | −0,23 h | [−0,65; +0,18] | widerlegt |
| H-B1 Arm 2, G2 Pflegebedarf | −2,60 h | [−2,75; −2,46] | widerlegt (Schutz vorhanden, aber unter δ_B) |
| H-B1 Arm 2, G4 Kleinkind | −2,91 h | [−3,04; −2,79] | unklar (Intervall schneidet −δ_B) → Holm stoppt |

Nach dem Abbruch nicht entschieden: H-B2 (Schwelle) und H-B3 (Last). Beschreibend dazu:
- **H-B2:** Die Kurve ist fast linear und wird oberhalb von etwa 30 % etwas steiler (Knick ψ 0,29 [0,24; 0,43], Steigungsänderung −2,4 h je 100 % bei einer Anfangssteigung von −5,8; das Kriterium „≥ 50 % der Anfangssteigung“ wird nicht sicher erreicht; Vergleich mit einer Geraden: Abweichung 25). Es gibt **keine Schwelle**, ab der der Schutz erst einsetzt: Jede zusätzliche Vorsorgequote hilft.
- **H-B3:** Unter Compound-Last („alle an“) ist der Schutz bei 80 % **etwa halb so groß** (−2,69 h statt −5,38 h; Differenz +2,7 h, knapp unter δ_B). Der Knick liegt später (ψ +0,53 [0,38; 0,59]).

**Beschreibend:**
- **Wege** (Shapley bei 80 %, G1): Kapazität −2,68 h (weniger Andrang an Läden, Ausgabestellen und Leuchttürmen), Hilfe −0,50 h, Information −0,27 h, **Restweg −1,93 h** (Wirkung, die bleibt, wenn alle drei Wege abgeschaltet sind: Abreise, Schlangen als Signal, Nachsehen; Abweichung 22). Bündel: „nur Vorräte“ −5,06 h trägt fast den ganzen Effekt, „nur Information“ −0,09 h fast nichts.
- **Verteilung:** gleichmäßig, geklumpt und „nah am Rand“ unterscheiden sich kaum (G1 bei 80 %: −5,26 / −5,38 / −5,16 h). Moran's I der Vorsorge: geklumpt 0,20 (0,07–0,33), nah am Rand 0,08, gleichmäßig 0,00. Ein Grund: Der Schutz läuft vor allem über gemeinsame Kapazität im ganzen Stadtgebiet, nicht über die direkte Nachbarschaft.
- **Arm 2** (G1–G4 halten ihren Stand): Schutz für alle vier Gruppen 2,6–3,2 h bei 80 %, kleiner als in Arm 1, weil dort weniger Haushalte auf α gesetzt werden.
- **Kein Verdrängungsbefund**: In keiner Gruppe und keiner Last wird es für Nicht-Vorsorgende schlechter, wenn andere vorsorgen (IE in allen Gruppenkurven ≤ 0 ab α > 10 %; zum Stadtmittel bei 100 % siehe unten). Bei α = 0 (niemand außer G1 sorgt vor) liegt Y2 um 0,3–0,6 h höher als bei 10 %.
- Hinweis zum Stadtmittel bei α = 100 %: Dort sind die einzigen Nicht-Vorsorgenden die Mitglieder von G1; der Sprung der Stadtkurve ist ein Zusammensetzungseffekt, kein Befund. Allgemein ändert sich mit α, wer in Stadt und Mitte noch zu den Nicht-Vorsorgenden gehört; diese Kurven vergleichen deshalb nicht dieselben Personen. In Arm 1 bleibt G1 fest, die Aussage zu H-B1 ist davon nicht betroffen.

**Grenzen:** Die Wirkung beruht vor allem auf der Annahme, dass Vorsorgende Läden, Ausgabestellen und Leuchttürme entlasten (Kapazitätsweg). Wie stark das real ist, ist eine Modellannahme. Die Rauchtest-Entblindung (Abweichung 18) betraf 4 Läufe; δ_B folgte der festen Regel. Wohneigentum fehlt in der Klumpungsneigung (Abweichung 22).

## Teil 6 – Muster-Validierung auf Version 2 (Präregistrierung V2 Teil 1, Abschnitt 9)

**Simuliert.** `validierung/11_muster_v2.py`, 20.12.2026: jede Variante aus `muster.json` auf der V2-Basis in R0 (S = 1), 20 Läufe je Variante (Seeds 0–19), Ziele und Ampelregeln unverändert (SHA geprüft). M1/M1b nur Kalibrierung (Abweichung 9), M11 neu (Abweichung 10, Modellwert vorab bekannt). Ausgaben: `validierung/muster_v2_ergebnisse.csv`, `muster_v2_laeufe.csv`.

| Muster | Ziel | V1 | V2 | Ampel V1 → V2 |
|---|---|---|---|---|
| M1 Leuchtturm-Nutzung Berlin 2025 (Kalibrierung) | 1 % | 3,3 % | 3,3 % | gelb → gelb |
| M1b Last je Leuchtturm und Stunde (Kalibrierung) | 3 | 5,1 | 5,2 | gelb → gelb |
| M2 Wärmestube Spitze | 0,1 % | 0,01 % | 0,01 % | grün → grün |
| M3 Abreise bei Frost (Texas 2021) | 18 % | 11,3 % | 4,9 % | grün → **rot** |
| M4 Wärmestube jemals | 0,4 % | 0,14 % | 0,47 % | grün → grün |
| M5 Radio-Erreichte nach > 2 h (Spanien 2025) | 36 % | 36 % | 19 % | grün → gelb |
| M6 ohne Wasser (Spanien 2025) | 3 % | 0 | 0 | grün → grün (schwacher Test) |
| M7 Medikamente leer | 0,5 % | 0 | 0 | grün → grün (schwacher Test) |
| M8 gewarnt 12 h nach Warnung | 95 % | 99,1 % | 99,95 % | gelb → gelb (Quelle zu prüfen) |
| M9 Cell Broadcast erster Kanal | Rang 1 | 1 | 1 | gelb → gelb (Quelle zu prüfen) |
| M10 gewarnt nach 5 h (Münsterland 2005) | 50 % | 75 % | 93 % | gelb → **rot** |
| M11 Geräte-Notfälle (Berlin 2026), neu | 15 | – | 39 | – → gelb |

**Lesart:** Validierungsmuster M2–M11: 4 grün (2 davon schwach), 4 gelb, **2 rot**. Beide roten Muster waren als Grenzen vorab benannt (Teil 1, Abschnitt 10: Informationskette zu schnell; Abreise zu niedrig), sind in Version 2 aber schlechter geworden. Vermutliche Ursache für M10 und M5: Im sozialen Mehrschichtennetz von V2 verbreiten sich Nachrichten schneller, Radio wird seltener zum ersten Kanal. Für M3: Abreise je Haushalt mit Tank-Modul (V2) senkt die Abreise weiter. Nicht nachgestellt, weil an Validierungsmustern nicht kalibriert wird. Konsequenz für die Aussagen: Die zu schnelle Warnung lässt das Modell den Informationsmangel eher unterschätzen; die zu geringe Abreise lässt mehr Menschen in der Stadt und überschätzt eher die Last vor Ort. Die Gesamtrichtung ist offen; Ergebnisse zu W (späte Warnung) und H (Herdenverhalten) sind mit dieser Einschränkung zu lesen.

## Teil 4b – Hebel und Mechanismus-Knockouts auf Version 2 (Ergänzung zu Teil 4, Präreg 7.3, beschreibend)

**Simuliert.** `validierung/13_hebel_knockouts_v2.py`, 20.12.2026: R0 und „alle an“ (wie Design A nach der Vorprüfung), je Basis, D1 Vorsorge nach BBK, D4 besonnene Bevölkerung (sozialer Einfluss halb), KO „Netz aus“ (Warnweitergabe nur über die 8 räumlichen Nachbarn, keine Netz-Hilfe, kein Nachsehen). 30 gepaarte Läufe (Seeds 0–29), 95-%-Bootstrap-KI. Ausgaben `validierung/hebel_v2/`.

| Lage | Variante | Y2 Stadt | Y2 G1 | Y1 Stadt | Y1 G1 |
|---|---|---|---|---|---|
| R0 | D1 BBK | −15,8 h | −21,6 h | −2,0 pp | −3,7 pp |
| R0 | D4 besonnen | −2,2 h | −1,8 h | −0,07 pp | −0,17 pp |
| R0 | KO Netz aus | +1,1 h | **+7,4 h** | +0,4 pp | **+1,7 pp** |
| alle an | D1 BBK | −16,3 h | −23,3 h | −11,2 pp | −15,3 pp |
| alle an | D4 besonnen | −4,5 h | −4,1 h | −0,18 pp | −0,51 pp |
| alle an | KO Netz aus | +0,7 h | **+6,2 h** | +0,9 pp | **+6,4 pp** |

Abstand der Gesamtwirkung der Verkettung (TE = alle an − R0) zwischen G1 und Mitte, ΔTE: Basis Y1 +2,5 pp [2,3; 2,7], Y2 +2,5 h; **mit D1 fast 0** (Y1 +0,02 pp, Y2 +1,2 h); D4 kaum anders (Y1 +2,2 pp); **ohne Netz fast dreimal so groß** (Y1 +7,0 pp [6,7; 7,4]). Y5c streut stark (breite Intervalle).

**Lesart:** Das soziale Netz (Nachbarschaftshilfe und Nachsehen) ist der Mechanismus, der Alleinlebende ab 75 im Modell auffängt: Ohne Netz trifft sie der Stromausfall deutlich stärker als die Mitte. Das erklärt mit, warum Design A keinen überproportionalen Compound-Effekt findet. Vorsorge nach BBK ist der mit Abstand stärkste Hebel und gleicht den Abstand fast aus. Achtung: Die Stärke des Netzes beruht auf Annahmen (Hilfe-Rate, Nachsehen-Rate), die laut Design S (Teil 7) auch die größte Unsicherheit tragen.

**Abweichung 24:** Die Knockouts „Mobilität gleich für alle“ und „Auskühlung gleich für alle“ (Präreg 7.3) entfallen. Für beide gibt es in `abm.py` keinen Schalter, und `abm.py` bleibt wegen der registrierten Hashes unverändert. Die Auskühlung ist im Modell ohnehin nicht gruppenabhängig (Zeitkonstante für alle gleich verteilt, nur Heime mit Faktor). Mobilität würde zugleich die Gruppendefinition G3 (ohne Auto) aufheben.

## Teil 7 – Sensitivitätsanalyse auf Version 2 (Design S, Präreg Teil 1, Abschnitt 8; Abweichung 11)

**Simuliert.** `02_morris.py --v2` (24 Annahmen mit Spannen aus `szenario.json`, r = 20 Trajektorien, 520 Läufe je Lage) und `03_sobol.py --v2` (die 5 stärksten aus Morris, N = 256, 3 Seeds je Punkt, 5.436 Läufe je Lage), jeweils in R0 und „alle an“, 20.12.2026 auf dem Mac (~2 h). Ausgaben `morris_ergebnisse_v2_*.csv`, `sobol_ergebnisse_v2_*.csv`, Abbildungen `V2_morris_v2_*.png`, `V3_sobol_v2_*.png`.

**Was das Modell treibt (Sobol, Gesamtindex ST):**
- **Mangel (Y1, Y2):** fast nur zwei Annahmen: die **Nachbarschaftshilfe** (Hilfe-Rate; in R0 Y1 Stadt ST 0,65, Y2 0,47) und der **Anteil vorsorgender Haushalte nach BBK** (Y1 0,36, Y2 0,52). Unter voller Verkettung wird die Vorsorge noch wichtiger (Y2 Stadt 0,67, G1 0,52), dazu das Hilfe-Budget je Haushalt. Für G1 kommt in R0 das **Nachsehen** bei Älteren hinzu (ST 0,26).
- **Schwere Notfälle (Y5c):** der Anteil **lebenserhaltender Geräte** (ST 0,53 R0) und der **Notfall-Faktor im Ausfall** (0,43); unter Verkettung kehrt sich die Reihenfolge in der Stadt um (0,56 vs. 0,35).
- **Fast ohne Wirkung** (Morris, in keinem Maß unter den ersten 15): Feuerwehrkräfte, Diesel-Nachschub und -Kräfte für Heime, Leitungsfrost-Parameter, Pflegebesuche je Kraft. Im Mittelfeld: Sprit, Akutrate, Batterieradio, Warnweitergabe im Haus und per Telefon, Rettungswagen tags (nur Y5c).

**Wechselwirkungen:** Für Y1 und Y2 ist das Modell fast additiv (Summe der S1 0,92–1,02; ST ≈ S1). Nennenswerte Wechselwirkungen nur bei Y5c in G1 (Summe S1 0,69–0,81; Geräte × Notfall-Faktor × Vorsorge).

**Vergleich mit V1:** In V1 trieben sozialer Einfluss, Ladenkapazität, Diesel und BBK-Vorsorge die Versorgung. In V2 ersetzt das soziale Netz (Hilfe, Nachsehen) den alten „sozialen Faktor“ als wichtigste Unsicherheit; die Vorsorge bleibt.

**Konsequenz:** Die Kernaussagen hängen vor allem an zwei empirisch schwach belegten Größen (Hilfe-Rate, Vorsorge-Anteil). Beide sollten zuerst mit Befragungsdaten geschärft werden (Survey-Modul soziale Unterstützung).

## Teil 8 – Puls-/Stoßtest auf Version 2 (Präreg Teil 1, Abschnitt 9)

**Simuliert.** `validierung/12_hysterese_v2.py`: Leuchtturm 6 h aus (Stunde 24–30), gepaart mit dem Lauf ohne Ausfall; R0 und R0 mit Kältewelle; sozialer Einfluss 0,5 / 1 / 2 / 3 und halbe Leuchtturm-Kapazität; 10 Seeds, 200 Läufe. Abbildung `V4_hysterese_v2.png`.

**Ergebnis:** **Keine Hysterese.** In allen 10 Stufen kehren alle Läufe binnen 1 Stunde nach dem Ausfall auf den Verlauf ohne Ausfall zurück; die Versorgungslücke nach 72 h ändert sich um höchstens 0,1 pp. Während des Ausfalls staut sich eine Schlange von 130–230 Personen (je stärker der soziale Einfluss, desto kleiner, weil mehr Menschen zu Hause versorgt werden). Ohne Ausfall gibt es in V2 am Leuchtturm keine Schlange, außer bei halber Kapazität. Die Lage mit Kältewelle liefert dieselben Kennzahlen, weil die Kältewelle erst ab Stunde 36 beginnt, nach Ausfall und Rückkehr. Der Leuchtturm ist damit auch in V2 eine Überlastschwelle, kein Kipppunkt.

## Teil 9 – Gegenrechnung: Einkauf für den ganzen Haushalt (26.12.2026, erkundend)

**Simuliert, nicht präregistriert.** Im Modell hat jede Person einen eigenen Vorrat, und ein Einkauf versorgt nur die Person, die einkauft. `15_v2_haushaltsvorrat.py` rechnet das Gegenstück: Kauft ein Mitglied ein, bekommen alle anwesenden Mitglieder dieselbe Menge. Die Zusatzmenge wird nicht vom Ladenbestand abgezogen, der Effekt ist also eine Obergrenze. `abm.py` bleibt unverändert. 30 gepaarte Läufe je Lage, Winter-Kopplungen an, Ausgabe `ergebnisse/v2_haushaltsvorrat.csv`.

| Lage | Gruppe | Y1 je Person → je Haushalt | Y2 je Person → je Haushalt |
|---|---|---|---|
| R0 | Stadt | 2,0 → 1,4 % | 20,9 → 18,6 h |
| R0 | G1 | 3,6 → 3,4 % | 26,3 → 26,1 h |
| R0 | Mitte | 1,9 → 1,3 % | 20,8 → 18,5 h |
| R0 | G4 | 1,2 → 0,5 % | 18,9 → 15,2 h |
| alle an | Stadt | 11,3 → 8,6 % | 38,4 → 36,2 h |
| alle an | G1 | 15,5 → 14,9 % | 46,3 → 46,0 h |
| alle an | Mitte | 11,1 → 8,5 % | 38,1 → 36,0 h |
| alle an | G4 | 9,0 → 4,5 % | 35,5 → 31,7 h |

**Lesart:** Das Modell überschätzt den Mangel in Mehrpersonenhaushalten eher, am stärksten in Haushalten mit Kleinkind (G4). Der Abstand zwischen G1 und der Mitte wächst bei „alle an“ in Y1 von 4,4 auf 6,5 pp; den Nachteil des Alleinlebens unterschätzt das Modell also eher. Die Entscheidungen zu H-A blieben in einer kleineren Rechnung mit allen Einzelstörungen (6 Läufe je Zelle) gleich: Δ Y1 −0,4 pp, Δ Y2 +0,9 h, beide weit unter δ. Mit 6 Läufen ist das ein Hinweis, kein eigener Test.

**Bekannte kleine Codegrenze:** Wer während eines offenen Notfalls die Stadt verlässt, wird vom Rettungsdienst im Modell weiter bedient. Eine Gegenrechnung ändert die mittlere Wartezeit um höchstens 0,2 h. `abm.py` bleibt wegen der registrierten Hashes unverändert.
