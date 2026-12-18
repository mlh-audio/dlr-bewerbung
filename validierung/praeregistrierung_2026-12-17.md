# Validierung des ABM: Muster aus fremden Ereignissen (POM) und Sensitivitätsanalyse

**Alle Modellwerte in diesem Bericht sind simuliert.** Die Verhaltensparameter stammen aus simulierten Befragten (`01_survey_simulieren.py`), die Bevölkerung ist synthetisch (`bevoelkerung/`). Die Vergleichswerte aus realen Ereignissen sind echte Messungen mit Quelle; Quellen ohne Prüfung am Original sind als „zu prüfen“ markiert.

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

## Teil 2 – Ergebnisse

*(folgt nach den Läufen)*

## Teil 3 – Abweichungen von der Präregistrierung

*(keine bisher)*
