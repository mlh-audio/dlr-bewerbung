# Annahmen-Register und Realismus-Check

**Stand:** 17.12.2026, 18:30 Uhr, **Modellstand Nachtrag 9 (abgeschlossen)**. Gelesen wurden `abm.py` (Änderung 17:57: gestufter Netzausfall, begrenzter Notstrom, Wasser, Bargeld, BBK-Vorsorge, Szenarien S1–S8), `daten/szenario.json` (17:52), `daten/parameter.json`, `daten/wahre_parameter.json`, `01_survey_simulieren.py`, `05`–`10`, `st_augustin/`, `game/szenario.py`, `web/`. Ergebnisse: `ergebnisse/AENDERUNGEN_C.md` bis einschließlich Nachtrag 9, `kipppunkte.csv` (18:19), `padm_szenarien.csv` (18:05), `notstrom_hebel.csv` (18:07). Bei späteren Nachträgen dieses Register abgleichen. **Nachgetragen am 18.12.2026 (Paket E):** Einträge `regler.batterieradio_anteil`, `regler.bbk_anteil` und `netz.standard_variante` aus Nachtrag 11 (Abschnitt 1.2); die übrigen Zeilen sind nicht neu abgeglichen.

> **Version 2:** Die neuen Annahmen (Netz, Hilfe, KRITIS, Kräfte-Pools) stehen mit Standardwert,
> Spanne, Typ und Quelle in [annahmen_register_v2.md](annahmen_register_v2.md). Die Datei wird aus
> `daten/szenario.json` erzeugt (`report/skripte/register_v2.py`).

**Vorgehen:** Nur gelesen und recherchiert, keine Projektdatei außer dieser geändert, kein Projektskript ausgeführt.

**Alle Daten im Projekt sind simuliert.** Dieses Register sagt, *woher jede Zahl kommt* und *wie gut sie belegt ist*. Es misst nichts.

### Legende

| Spalte | Werte |
|---|---|
| **Typ** | **S** = aus (simuliertem) Survey/Spiel geschätzt · **A** = gesetzte Annahme · **R** = reale Daten (Zensus, OSM, Stadt) · **L** = Literatur- oder Behördenwert · **K** = kalibriert (so gewählt, dass ein Modellergebnis eintritt) |
| **Prüfstatus** | **belegt** = Quelle gelesen, Zahl steht dort · **plausibel** = Größenordnung passt zu Quellen, Zahl selbst nicht belegt · **unbelegt** = frei gewählt oder Quelle fehlt · **bibl. prüfen** = Quelle nur behauptet, Original nicht gelesen |
| **Paket** | A Spiel · B Web · C Modell/Auswertung · M Methodik/Survey · E Doku · F Karte · G Bayes (08, 10) |

Wichtig für das Verständnis der Spalte „Typ S“: Die Verhaltensparameter sind *aus simulierten Antworten geschätzt*. Die „wahren“ Werte, aus denen 01 die Antworten erzeugt, sind selbst gesetzte Annahmen (`daten/wahre_parameter.json`). Für die Realität sind sie also **unbelegt**, auch wenn die Schätzung methodisch sauber ist (Recovery = Verifikation, keine Validierung).

---

## Teil 1: Register

### 1.1 Szenario, Zeit, Ablauf (`daten/szenario.json`, `STANDARD_SZENARIO`)

| Schlüssel | Wert | Bedeutung | Typ | Herkunft | Prüfstatus | Sensitivität | Paket |
|---|---|---|---|---|---|---|---|
| `dauer_stunden` / `stunden` | 72 | Dauer des Stromausfalls | A | Projektvorgabe; BBK-/Berlin-Planungsfall „72 h Selbsthilfe“ (Expertenbericht Berlin 2026, PDF-S. 34) | plausibel | Kernannahme | C |
| `start_uhr` | 7 (Ausfall 6 Uhr, Januar, Werktag) | Uhrzeit in Stunde 1 | A | eigene Annahme; Berlin 2026 begann ebenfalls gegen 6 Uhr (Expertenbericht PDF-S. 6) | plausibel | Tag/Nacht-Muster | C, A, M |
| `nacht_von/bis`, `nacht_faktor` | 22–7 Uhr, × 0,15 | Rate loszugehen nachts gedämpft | A | eigene Annahme (Nachtrag 6) | unbelegt | nicht getestet | C |
| `oeffnungszeiten` | Laden 7–21, Tanke 6–22, Apotheke 8–20 | Öffnungszeiten | A | übliche Ladenöffnung NRW, eigene Annahme | plausibel | – | C, A |
| `geschlossen_rest.apotheke_arzt` | 0,2 | Notdienst außerhalb der Öffnungszeit | A | eigene Annahme | plausibel | – | C |
| `warnung_ab` | 12 h | erste offizielle Warnung | A | eigene Annahme | **unbelegt, zu spät** (Berlin 2026: erste MoWaS-Warnung nach rund 2 h 45 min, Expertenbericht PDF-S. 6) | stark: S5 ohne Warnung kippt zu 100 % | C, A, M |
| `aufstockung_ab` / `warnung_kapazitaet.anlaufstelle` | „warnung“, × 2 nach 6 h Vorlauf | Stadt verdoppelt KAT-Leuchttürme | A | eigene Annahme | unbelegt | **sehr stark**: ohne Aufstockung (S6) 100 % gekippt, mit 0 % (09, N9) | C |
| `sozial_faktor` | 1,0 (S4: 2,0) | Multiplikator auf Nachbareffekt | A | Stresstest | – | Kipppunkt-Achse in 05 | C |
| Szenarien S1–S8 | siehe `szenario.json` | gemeinsame Szenarien | A | Review 3 (T6) | – | – | C, A, B, F, M |

### 1.2 Mobilfunk, Akku, Warnkanäle

| Schlüssel | Wert | Bedeutung | Typ | Herkunft | Prüfstatus | Sensitivität | Paket |
|---|---|---|---|---|---|---|---|
| `netz.verfuegbarkeit` | 100 % → 50 % (1 h) → 25 % (2 h) → 10 % (8 h) | Anteil funktionierender Masten | A/L | Review 3; Berlin 2026: Batteriepuffer „rund 30 Minuten“ (Expertenbericht PDF-S. 14 und 33); TAB 17/5672; Bundestag Drs. 21/7504 | plausibel (Richtung belegt, Stufen geschätzt) | stark: S3 (Netz 72 h) kippt bis Faktor 3 nicht, S1 bei 1,65 (05, N9) | C, A, F |
| `mast_block_zellen` | 10 × 10 Zellen | Fläche je Mast | A | eigene Annahme | unbelegt | – | C |
| `akku_start_min/max` | 30–100 % | Handy-Akku zu Beginn | A | eigene Annahme | plausibel | – | C |
| `akku_verbrauch(_ohne_netz)` | 2 %/h (3 %/h) | Akkuverbrauch | A | eigene Annahme (Standby 1–2 Tage) | plausibel | – | C |
| `netzausfall_ab` | None (Schalter „gar kein Netz“) | alter harter Ausfall | A | 05/07/10 und Karte nutzen noch 8 h | veraltet in 10 und F | – | C, F, G |
| `empfang_pro_stunde` | App 0,9 · CB 0,95 · Radio 0,3 · Batterieradio 0,3 · Sirene 0,8 · Social 0,4 · Nachbarn 0,3 | Wahrscheinlichkeit, dass eine Warnung pro Stunde ankommt | A | eigene Annahme | unbelegt (BBK-Warntag-Umfragen wären die Quelle, Werte nicht gefunden) | Warnreichweite in 09 | C |
| `warnkanaele` | app, cb, radio, batterieradio, sirene, social | von Behörden genutzte Kanäle | A | eigene Annahme | plausibel; **Lautsprecherwagen und Aushang fehlen** (Berlin 2026: Lautsprecher erreichten „nur einen Teil“, kein direktes UKW-Radio, PDF-S. 8) | – | C, G |
| `sirene.reichweite` | 0,6 | Anteil im Hörbereich einer funktionierenden Sirene | A | eigene Annahme; Sirenenbestand Sankt Augustin nicht gefunden | unbelegt | – | C, F |
| `sirene_verstehen_faktor` | 0,3 | Sirene sagt nicht, was zu tun ist | A | eigene Annahme | plausibel | – | C |
| Kanalbesitz (01): App, CB, Radio, Batterieradio 20–60 %, Sirene 50 %, Social, Nachbarn | altersabhängige Logits | wer welchen Kanal hat | A (simuliert) | `01_survey_simulieren.py` Z. 297–303 | unbelegt (echte Survey-Items vorhanden) | – | M, C |
| `regler.batterieradio_anteil` *(Nachtrag 11, nachgetragen 18.12.2026)* | 0,25 (Spanne 0,20–0,50) | Anteil der Personen mit Batterie- oder Kurbelradio; `abm.py` bringt die Bevölkerung auf diesen Anteil (wer eins hat, behält es) | A (aus Befragungen abgeleitet) | Für Deutschland nur eine nicht repräsentative Umfrage: ca. 22 % haben ein Batterie- oder Kurbelradio (vergleich.org, n = 518, 09.10.2026, Repräsentativität unklar). Spanien 2025: 49,6 % hörten beim Blackout Radio über batteriebetriebene Geräte (CIS, Studie 3513, Original prüfen). Darum 25 % als Basis, 50 % als Sensitivität; von Marvin am 17.12.2026 so entschieden (`daten/szenario.json`, `regler.batterieradio_anteil`) | plausibel (DE-Wert nicht repräsentativ, Spanien-Wert bibl. prüfen) | Regler in 09: 50 % ändert gewarnt nach 24 h von 95 % auf 97 %, Versorgungsverlust 16,6 → 16,7 h; Muster M5 bleibt grün (35,9 % → 32,5 %); Morris/Sobol: kein wichtiger Faktor | C, M |
| `regler.bbk_anteil` *(Nachtrag 11, nachgetragen 18.12.2026)* | 0,10 (Spanne 0,05–0,20) | Anteil der Haushalte mit vollständiger BBK-Vorsorge (≥ 10 Tage Essen und Wasser, Batterieradio) | A (aus Befragungen abgeleitet) | NeuENV 2013 nach BT-Drs. 20/3009 (16,6 % Lebensmittel für ca. zwei Wochen; Original prüfen); YouGov/dpa Jan. 2026, n = 2.080 (51 % ≥ 3 Tage; Originaltabelle prüfen); volle Vorsorge liegt darunter | plausibel (bibl. prüfen) | stark: 5 % → 17,5 h, 20 % → 14,7 h Versorgungsverlust (R0 16,6 h); Morris zweitwichtigster Faktor für „≥ 12 h unversorgt“, Sobol ST 0,19 | C, M |
| `netz.standard_variante` *(Nachtrag 11, nachgetragen 18.12.2026)* | `berlin_aggregate`: 100 % → 10 % (1 h) → 15 % (2 h) → 25 % (4 h) → 35 % (8 h) → 55 % (24 h) → 70 % (48 h) | Mobilfunk bricht nach etwa 30 min Akkupuffer weg und kommt über Aggregate gestuft zurück; ersetzt die Zeile `netz.verfuegbarkeit` oben | L/A | Berlin Jan. 2026, Angaben der Netzbetreiber (inside-digital.de 05.01.2026), Drs. 19/23917, 19/24951; Zwischenwerte interpoliert; von Marvin am 17.12.2026 als Standard gewählt | plausibel (Stützpunkte belegt, für großflächigen Ausfall eher optimistisch) | Variante `grossflaechig` (höchstens 25 %) als Regler in 09: gewarnt 24 h 93 % statt 95 %, Versorgungsverlust kaum anders | C, F |
| `padm.empfang`, `beachten`, `verstehen`, `beachten_steigung` | z. B. beachten Intercept 0,68, Vertrauen 1,85 | PADM-Wahrscheinlichkeiten | S | geschätzt in 02 aus simulierten Daten | Struktur belegt (Lindell & Perry 2012, DOI geprüft), Größe unbelegt | verstanden nach 24 h 39 % (N9); Vertrauen ±1 → 13 % / 65 % | C, M |

### 1.3 Notstrom und Service-Abhängigkeiten

| Schlüssel | Wert | Bedeutung | Typ | Herkunft | Prüfstatus | Sensitivität | Paket |
|---|---|---|---|---|---|---|---|
| `notstrom.anteil.einkaufen` | 0,15 | Kapazitätsanteil Supermärkte mit Notstrom | A | lebensmittelpraxis.de: nur „ein kleiner Teil“ der rund 37.000 Märkte; keine Zählung | plausibel, eher hoch | 07: Notstrom-Anteil ist größter Hebel (Servicegrad-Fläche 42,7 h bei 0 % → 14,0 h bei 50 %, `notstrom_hebel.csv`) | C |
| `notstrom.anteil.tanken` | 0,08 | Tankstellen mit Notstrom | A | BBK PiB Bd. 18 (Treibstoffversorgung, Original nicht vollständig gelesen); Bayern Drs. 18/27449: **keine Meldepflicht, keine Zahlen** für 2.881 öffentliche Tankstellen; 45 von 71 Behördentankstellen notstromfähig | **zu hoch** (eher 0–3 %, für die Bevölkerung praktisch 0) | stark für tanken/Abreise | C |
| `notstrom.anteil.apotheke_arzt` | 0,25 | Apotheken/Praxen mit Notstrom | A | PZ 06.01.2026: keine gesetzliche Notstrompflicht für Apotheken; Ärzteblatt 06.01.2026: 205 Praxen im Berliner Gebiet, nur „einige“ mit Notbetrieb | **zu hoch** (eher ~5 %) | stark für Apotheke/Arzt | C |
| `notstrom.anteil.anlaufstelle` | 1,0 | KAT-Leuchttürme mit Notstrom | A/R | Stadt Sankt Augustin (KAT-Leuchttürme an Feuerwehrhäusern) | plausibel | – | C, F |
| `diesel_stunden` | 48 h | Dieselreichweite der Notstromaggregate in Läden etc. | A | eigene Annahme | **eher zu lang**: Berlin 2026, Klinik mit 1.800 l Diesel reichte rund 20 h (PDF-S. 7); Berlin fordert 72 h als *künftigen* Standard (PDF-S. 22) | Kaskade in 07 | C |
| `diesel_nachschub` | nur anlaufstelle | Stadt betankt nur KAT-Leuchttürme | A | eigene Annahme; Berlin 2026: Tanklogistik nicht vorgeplant, später Bundeswehr (PDF-S. 7) | plausibel | – | C |
| `rest_ohne_strom` | Laden 0,3 · Tanke 0 · Apotheke 0,2 · Anlaufstelle 0,5 | Restbetrieb ohne Strom | A | eigene Annahme (Barverkauf, Papierrezept) | Tanke 0 belegt (Zapfsäulen brauchen Strom, TAB/TankNotStrom); Laden 0,3 eher hoch (Kassen, Türen, Kühlung, Sicherheit) | mittel | C |
| `netz_anlaufstelle_bonus` | 0,5 | ohne Netz Notruf nur an Anlaufstelle | A | KAT-Leuchtturm-Konzept (Köln: Notruf absetzen, wenn 110/112 nicht gehen) | plausibel (Mechanismus belegt, Größe nicht) | – | C |
| `netz_arzt_bonus` | 0,5 | ohne Netz mehr persönliche Arztbesuche | A | eigene Annahme | unbelegt | – | C |
| `geraet_akku_stunden` / `strom_geraet_bonus` | 8 h / 2,0 | medizinisches Gerät, danach zur Anlaufstelle | A | eigene Annahme | plausibel | – | C |
| Kühlpflichtige Medikamente (`medikamente_kuehl`) | im Survey erhoben, **im ABM nicht genutzt** | Insulin u. a. | – | ABDA-Patienteninfo: 2–8 °C, Kühlschrank wird bei längerem Ausfall wärmer als 8 °C; keine Stundenangabe gelesen | offen | – | C |

### 1.4 Kapazitäten, Lager, Wartezeiten

| Schlüssel | Wert | Bedeutung | Typ | Herkunft | Prüfstatus | Sensitivität | Paket |
|---|---|---|---|---|---|---|---|
| `kapazitaet.einkaufen` | 96 / Öffnungsstunde je 2.500 Ew. | Bedienungen pro Stunde | **K** | „so gewählt, dass das Standard-Szenario knapp unter dem Kipppunkt liegt“ (Kommentar `abm.py`) | unbelegt; Größenordnung: rund 2× normaler Kundenstrom (eigene Überschlagsrechnung, nicht belegt) | Karte: ±10 % Kapazität kippt 0 % ↔ 30 % | C, F |
| `kapazitaet.tanken` | 64 | dto. Tankstelle | K | dto. | unbelegt; mit 8 % Notstrom effektiv ~5/h | – | C |
| `kapazitaet.apotheke_arzt` | 56 | dto. Apotheke/Praxis | K | dto. | unbelegt | – | C |
| `kapazitaet.anlaufstelle` | 50 (seit N9, vorher 12) | Anliegen pro Stunde je 2.500 Ew. | K | „50 ist so gewählt, dass S1 knapp unter dem Kipppunkt liegt“ | **unbelegt, kalibriert**; hochgerechnet auf Sankt Augustin (56.060 Ew., 6 Leuchttürme) rund 190 Anliegen pro Stunde und Standort; Dessau-Roßlau besetzt Leuchttürme mit 2 Kräften | **entscheidet allein den Kipppunkt** (Kipp-Definition nur Anlaufstelle) | C, F |
| Wärmestube als Durchsatz | Anliegen/h | – | A | Modellstruktur | **strukturell fraglich**: Eine Wärmestube ist ein *Platzangebot* (Personen gleichzeitig über Stunden), kein Durchsatz | – | C |
| `lager` | Laden 2.000 · Tanke 1.300 · Apotheke 1.000 · Anlaufstelle ∞ | Bedienungen bis „ausverkauft“ | K | „so gewählt, dass S1 in 72 h gut 80 % verbraucht“ | unbelegt | Karte: ≈ 7 Orte ausverkauft | C, F |
| `nachlieferung_pro_tag` | 0 | keine Nachlieferung | A | eigene Annahme | plausibel bei 72 h (Logistik braucht Strom und Diesel) | – | C |
| `nachkauf_tage` | 3 | Vorrat nach erfolgreichem Gang | A | eigene Annahme | plausibel | – | C |
| `not_wahrscheinlichkeit` | 0,5 | Rate bei leerem Vorrat | A | eigene Annahme | plausibel | – | C |
| `geduld_stunden` | 6 | Aufgeben in der Schlange | A | eigene Annahme | unbelegt | – | C |
| `ruhe_*` | Anteil 0,3, 8–36 h, ±25 % | Ruhezeit nach Versorgung | A | eigene Annahme | unbelegt | – | C |
| `horten_extra_tage`, `horten_tanken_anteil` | 3 Tage, 0,3 | Menge eines Hortkaufs | A | eigene Annahme | unbelegt | Hortkäufe ≈ 10 % der Nachfrage | C |
| `abreise_tanken_anteil` | 0,5 | Abreisende mit Auto tanken vorher | A | eigene Annahme | unbelegt; bei fast 0 % Notstrom-Tankstellen kaum möglich | – | C |
| `ausverkauft_malus`, `warnung_stau_malus`, `warnung_lenkung` | 3,0 / 1,0 / 0,3–0,5 | Nutzenabzüge/-zuschläge in der Zielwahl | A | eigene Annahme | unbelegt | – | C |
| `umwelt_kapazitaet_schwelle`, `umwelt_services` | 0,5; Laden, Tanke | wann der Umweltreiz „Geschäfte zu“ gilt | A | an Vignettentext angeglichen (Review 2) | plausibel | mit realistischem Notstrom fast immer an | C, M |
| `nachbarn_max`, `nachbarn_modus` | 0,75, kumulativ | sozialer Hinweisreiz wie in der Vignette | A | Vignettendesign | plausibel (keine Extrapolation) | – | C |

### 1.5 Wasser

| Schlüssel | Wert | Bedeutung | Typ | Herkunft | Prüfstatus | Sensitivität | Paket |
|---|---|---|---|---|---|---|---|
| `wasser.verfuegbarkeit` | 100 % → 60 % (24 h) → 40 % (36 h) | Haushalte mit Leitungswasser | A | TAB 17/5672 (allgemein), ZfK, Berliner Zeitung (Hochhäuser ab 6. Stock) | **eher zu pessimistisch**: Köpenick 2019 (31 h) Wasser „unbeeinträchtigt“ (DRK Schriftenreihe Bd. 7); Berlin 2026 „Trinkwasserversorgung vergleichsweise krisensicher“ (Expertenbericht PDF-S. 27); Wahnbachtalsperrenverband (Versorger der Region) schreibt 2026 Notstromaggregate aus. Lokaler Wert beim Versorger zu prüfen | gering: ohne Wasser nach 72 h nur 2 % (09, N9), weil Wasservorräte puffern | C, A |
| Stockwerk-Regel | ab 4. Stock zuerst ohne Wasser | Druckverlust oben | A | Berliner Zeitung (ab 6. Stock, Hochhäuser); Expertenschätzung Druck reicht bis etwa 22 m Dachhöhe (Presse) | plausibel, Schwelle eher höher (≥ 6. Stock / Druckerhöhungsanlage) | – | C |
| `anlaufstelle_bonus` | 0,5 | Trinkwasserausgabe an KAT-Leuchttürmen | A | eigene Annahme | plausibel | – | C |
| `wasser_tage` (01) | Lebensmittelvorrat × U(0,1; 0,9), über Liter/Haushalt | Wasservorrat | A (simuliert) | Annahme Methodik-Thread | plausibel (Schweiz: zwei Drittel verfehlen 3-Tage-Wasser; Uni-Bonn-Befragung: 13 % ohne Trinkwasservorrat, Erhebungsjahr prüfen) | – | M |
| Abwasser, Hebeanlagen | fehlt | – | – | TAB 17/5672; DRK Köpenick: bei längerem Ausfall Abwasserprobleme | Lücke | – | C |

### 1.6 Bargeld und Bezahlen

| Schlüssel | Wert | Bedeutung | Typ | Herkunft | Prüfstatus | Sensitivität | Paket |
|---|---|---|---|---|---|---|---|
| `einkauf_euro` | 40 € | Bargeld für einen Einkauf | A | eigene Annahme | plausibel | – | C |
| `karte_braucht_netz` | ja | Kartenzahlung nur mit Netz am Standort | A | Stadt Nürnberg, Berlin (Geldautomaten fallen aus) | belegt (Mechanismus); zusätzlich braucht das Terminal Strom im Laden | S3 robuster Mobilfunk: Käufe ohne Geld 431 → 0 | C |
| `ohne_bargeld_erfolg` | 0,3 | Kauf ohne Geld (anschreiben, leihen) | A | eigene Annahme | unbelegt | – | C |
| `ohne_geld_malus` | 1,5 | wer abgewiesen wurde, meidet Läden | A | eigene Annahme | unbelegt | – | C |
| Bargeldstufen (01) | 30/35/20/15 % auf 25/100/225/400 € | Bargeld zu Hause | A (simuliert) | Annahme | plausibel: Bundesbank 2018 im Mittel 1.364 € zu Hause (sehr ungleich verteilt), rund 100–107 € im Portemonnaie | – | M |

### 1.7 Temperatur und Kälte

| Schlüssel | Wert | Bedeutung | Typ | Herkunft | Prüfstatus | Sensitivität | Paket |
|---|---|---|---|---|---|---|---|
| `aussen_tag/nacht` | 3 °C / 0 °C | Januar im Rheinland | A/L | Review 3 (DWD-Klimamittel Bonn „zu prüfen“) | plausibel, DWD-Wert prüfen | – | C, A, M |
| `kaeltewelle` | ab h36, −8 / −12 °C | zweite Krise | A | eigene Annahme; Münsterland 2005 und Berlin 2026 (Schnee, Frost) zeigen, dass Winterausfälle mit Frost real vorkommen | plausibel (eher streng für das Rheinland) | Kipppunkt S2 1,50 statt S1 1,65 (logistisch, N9) | C, A, M |
| `innen_start` | 20 °C | Innentemperatur zu Beginn | A | eigene Annahme | plausibel | – | C |
| `tau_stunden_min/max` | 60–150 h, gleichverteilt | Zeitkonstante der Auskühlung | A | eigene Annahme; Köpenick 2019 „Gebäude kühlten allmählich aus“ bei 6–7 °C | plausibel, keine Messung; Ergebnis 16,4 °C nach 24 h, 12,2 °C nach 72 h | stark für Wärmestube | C, A |
| Heizung braucht Strom | alle Haushalte ab h0 | auch Gas, Öl, Fernwärme | L | Berlin 2026: Wärme „stand an fast allen Häusern an“, es fehlten Zündfunke bzw. 20–30 W Pumpe (Expertenbericht PDF-S. 7); Senatsverwaltung FAQ | **belegt** | – | C |
| `heizung_ohne_strom` (01) | 25 % der Haushalte | Ofen ohne Strom | A (simuliert) | Annahme | plausibel: ~11,7 Mio. Einzelraumfeuerstätten (Schornsteinfeger 2024) bei rund 41 Mio. Haushalten (Haushaltszahl prüfen); in Mehrfamilienhäusern weniger | Wärmestube, Abreise | M, C |
| `innen_mit_ofen` | 18 °C | Temperatur mit Ofen | A | eigene Annahme | plausibel (heizt meist nur einen Raum) | – | C |
| `warm_schwelle`, `kalt_schwelle` | 16 / 12 °C | Kältegrad 0 bzw. 1 | A | eigene Annahme | plausibel | – | C |
| `kaelte_verbrauch`, `kaelte_schwere`, `kaelte_arzt_bonus`, `kaelte_waerme_bonus`, `kaelte_abreise_bonus` | 1,25 · 0,5 · 0,3 · 0,5 · 0,6 je Kältegrad | Wirkung der Kälte | A | eigene Annahme („kaelte_abreise_bonus ohne Datengrundlage“) | unbelegt | Wärmestube kippt am 3. Tag | C, M |

### 1.8 Verhalten: aus simuliertem Survey und Spiel geschätzt (`daten/parameter.json`)

| Schlüssel | Wert (geschätzt; wahr in 01) | Bedeutung | Typ | Herkunft | Prüfstatus | Sensitivität | Paket |
|---|---|---|---|---|---|---|---|
| `link` | cloglog | diskretes Hazardmodell | – | Methodenwahl (Survivalanalyse) | belegt als Methode | – | C |
| `handeln.Intercept`, `log_stunde` | −6,07; 0,66 (−6,1; 0,7) | Grundrate, Zeittrend | S | 02 | Größe unbelegt | – | C |
| `handeln.nachbarn` | 2,57 (2,5) | sozialer Einfluss | S | 02 | Größe unbelegt; zentrale Stellgröße der Kipppunkte | Kipppunkt-Achse | C, M |
| `warnkanal_*`, `warnung_x_beachten` | 0,52–0,65; 0,31 | Wirkung der Warnung | S | 02 | Richtung plausibel (Huang, Lindell & Prater 2016: Warnungen gehören zu den stärksten Prädiktoren; Effektgrößen zu prüfen) | – | C |
| `umwelt` | 0,42 (0,5) | Umweltreiz | S | 02 | Richtung belegt (Huang et al. 2016), Größe unbelegt | – | C |
| `bedrohung`, `bewaeltigung`, Interaktion, `furcht_c` | 0,38; 0,12; 0,15; 0,03 (0,35; 0,15; 0,15; 0,20) | PMT-Bewertung | S | 02; PMT: Rogers 1975, Maddux & Rogers 1983 (DOIs geprüft) | Struktur belegt; Meta-Analysen (Floyd et al. 2000, Milne et al. 2000) sehen Bewältigung stärker als Bedrohung, im Modell umgekehrt gesetzt | – | M, C |
| `vorrat_tage` | −0,23 (−0,25) | mehr Vorrat, später los | S | 02 | Richtung plausibel | Kampagne +2 Tage: Versorgungsfläche 7,8 → 2,8 h | C |
| `kinder`, `mobil_eingeschraenkt`, `pflege`, `strom_geraet` | 0,24; −0,67; −0,35; 1,23 | Förderer/Hindernisse | S | 02 | unbelegt | – | C |
| `reaktion_*` | informieren −0,27, abwarten −0,81, horten +0,72, verdrängen −0,84 | Reaktionszustand wirkt auf Rate | S | 02 | unbelegt | – | C |
| `sd_person` | 0,79 (0,8) | Random Intercept | S | 02 | unbelegt | – | C |
| `game_verschiebung` | 0,58 (0,6) | Spiel: früheres Handeln als im Survey | S | 02; Absichts-Verhaltens-Lücke (Sheeran 2002, Kang et al. 2007; DOIs geprüft, Zahlen zu prüfen) | Richtung belegt, Größe unbelegt | – | C, A |
| `aktion.*` (MNL Zielwahl) | z. B. `apotheke_arzt.medikamente` 1,21; `gebiet_verlassen.auto` 1,15 | wohin | S | 02 | unbelegt; `gebiet_verlassen` schlecht wiedergewonnen (Intercept −5,0 / −3,5 in früherem Stand) | – | C, M |
| `reaktion.*` (MNL Reaktion) | z. B. `abwarten.bedrohung` −0,94 | Gesamtreaktion | S | 02 | unbelegt | – | C |
| `reaktion_detail.horten` | 0,57 (0,55) | Anteil Horten an maladaptiv | S | 02 | unbelegt | – | C |
| Messmodell (01) | Ladungen 1,15/1,0/0,85, Akquieszenz, Methodenfaktor | Items aus latenten Größen | A | Review 2, K5 | methodisch begründet | CFA CFI 0,998 | C, M |

### 1.9 Bevölkerung (Verteilungen in `01_survey_simulieren.py`)

| Merkmal | Wert | Typ | Vergleich mit realen Daten | Prüfstatus | Paket |
|---|---|---|---|---|---|
| Alter | N(48, 17), 18–88 | A | Zensus-Altersstruktur Sankt Augustin wäre verfügbar (README F) | plausibel | M, F |
| Kinder im Haushalt | 45 % (25–50 J.), sonst 10 % | A | – | plausibel | M |
| Auto | 75 % | A | Destatis 2024: 78 % der Haushalte mit Pkw | **belegt (Größenordnung)** | M |
| Bus/Bahn als Abreiseweg | 20 % (Auto) / 60 % (ohne) | A | Bahnen fahren ohne Strom nicht (Review 3, L10) | fraglich | C |
| Erfahrung > 24 h Ausfall | 20 % | A | – | unbelegt | M |
| `vorrat_tage` | Gamma(2; 1,5), Mittel 3 Tage, kaum jemand > 10 Tage | A | Berlin 2026: Eigenvorsorge „mangelhaft“ (PDF-S. 7); BBK-Erhebung 2016 (in Bundestag Drs. 20/3009 zitiert): 16,6 % mit Vorrat für zwei Wochen, **Original prüfen**; Uni-Bonn-Befragung: 19 % ohne Lebensmittelvorrat | plausibel im Mittel, **obere Spitze fehlt** (im Modell praktisch 0 % mit 14 Tagen) | M |
| `medikamente` | 15 % (18 J.) bis 60 % | A | – | plausibel | M |
| `medikamente_kuehl` | 15 % der Medikamentennutzer | A | – | unbelegt, im ABM ungenutzt | M, C |
| `mobil_eingeschraenkt`, `pflege`, `strom_geraet` | 2–40 %, 12 %, 0,5–5 % | A | Berlin 2026: über 70 Pflegeeinrichtungen im Gebiet, keine Datenbank vulnerabler Personen | unbelegt | M |
| Haushaltsgröße | 40/33/12/10/5 % für 1–5 Personen | A | Destatis-Haushaltsstruktur ähnlich (zu prüfen) | plausibel | M |
| Stockwerk | 45 % EFH/ZFH, sonst 0–8 | A | Zensus-Gebäudedaten möglich | plausibel | M, F |
| Vorsorge-Ausstattung (Licht 80 %, Kocher 30 %, Batterieradio 20–60 % …) | A | – | unbelegt | M |

### 1.10 Auswertung: Kipppunkte, Abhängigkeiten, Bayes (05, 07, 08, 09, 10)

| Schlüssel | Wert | Bedeutung | Typ | Prüfstatus | Paket |
|---|---|---|---|---|---|
| `KIPP_SERVICES`, `KIPP_MIN_STUNDEN` | nur anlaufstelle, ≥ 3 h K > 1 | Definition „gekippt“ (seit N9) | A | Konvention; methodisch begründet, aber der Kipppunkt hängt damit allein an einer kalibrierten Kapazität | C |
| Kalibrierung „knapp unter dem Kipppunkt“ | Kapazitäten so gewählt | – | K | **zirkulär**: Dass S1 knapp nicht kippt, ist Konstruktion, kein Befund | C, E |
| 07 `SCHWELLE` | 0,95 | „gestört“ unter 95 % Leistung | A | Konvention | C |
| 08 `PRIOR_MEDIAN`, `PRIOR_SD_LOG` | 1,0; 0,5 (log-normal) | Prior für sozialen Einfluss θ | A | unbelegt | G |
| 08 `RAUSCHEN_REL/ABS` | 15 % + 2 Personen | Messfehler der Lagemeldungen | A | unbelegt | G |
| 10 `NETZ_AB, KAELTE_AB, DIESEL_H` | 8, 36, 48 | Szenario-Knoten | A | **veraltet**: nutzt harten Netzausfall zusätzlich zur Netzkurve | G |
| 10 `NOTSTROM_LUECKE` | tanken/apotheke 0,5 | „Notstrom-Lücke“ | A | **widersprüchlich**: Grundszenario hat jetzt 0,08/0,25, die „Lücke“ hat also *mehr* Notstrom als der Normalfall | G |
| 10 `P_SZENARIO`, `THETA_GRENZEN`, `WARNUNG_STUNDE` | 0,5; 0,8/1,25; 24 | Versuchsplan | A | Konvention | G |

### 1.11 Karte Sankt Augustin (`st_augustin/`)

| Schlüssel | Wert | Typ | Herkunft | Prüfstatus | Paket |
|---|---|---|---|---|---|
| Einwohner | 56.060 im 100-m-Gitter | R | Zensus 2022, Destatis (Lizenz für Gitterdaten prüfen) | belegt | F |
| Einrichtungen | 18 Supermärkte, 10 Tankstellen, 13 Apotheken, 30 Praxen, 1 Krankenhaus | R | OpenStreetMap (ODbL), Abrufdatum = Lauf von 01 | belegt (OSM-Vollständigkeit offen; Fachpraxen als Hausarzt behandelt) | F |
| KAT-Leuchttürme | 6 Feuerwehrhäuser | R | Stadt Sankt Augustin, Seite „Ausfall der Energieinfrastruktur“ (ohne Stand) | belegt | F |
| `einwohner_je_agent` | 10 | A | Rechenaufwand | – | F |
| `distanz_skala_m` | 1.000 m (Gravitationsmodell) | A | Huff 1963/64 **bibl. prüfen** | robust (0,5–2 km ändert nichts) | F |
| `funk_streuung_h`, `funkzelle_m` | ±4 h um 8 h, 1 km | A | eigene Annahme | **veraltet** gegenüber Netzkurve | F |
| `kapazitaet_gewicht_art` | Apotheke 2, Praxis 1, Krankenhaus 6 | A | eigene Annahme | unbelegt | F |
| Kapazitäten im README | 60/40/35/10 | – | alter Stand (abm.py jetzt 96/64/56/50) | veraltet | F, E |
| Notstrom auf der Karte | „Standard 100 %“ | – | Stand Nachtrag 7 | veraltet (abm.py lädt jetzt 15/8/25 %) | F |

### 1.12 Spiel (`game/szenario.py`) und Web (`web/index.html`)

| Schlüssel | Wert | Typ | Herkunft | Prüfstatus | Paket |
|---|---|---|---|---|---|
| Spiel liest `daten/szenario.json` | Temperatur, Netz, Notstrom, Wasser, Bargeld, Öffnungszeiten | – | Review 3 umgesetzt | konsistent | A |
| `GESCHAEFTE_IN_REICHWEITE` | 3 | A | eigene Annahme | unbelegt | A |
| `tank_prozent` | 40 % | A | eigene Annahme | plausibel | A |
| `WARNUNG_AB_OPTIONEN` | 6, 12, 24 h, keine | A | Zufallsbedingung | gut (enthält frühe Warnung) | A |
| `AKUT_AB_OPTIONEN`, `MEDIKAMENTE_START_OPTIONEN`, `NACHBARN_TEMPO_OPTIONEN` | 18/36/keins; 1/3/7 Tage; 0,5/1/1,5 | A | Versuchsdesign | – | A |
| Web: Notstrom, Netz, Anlaufstelle | 1,0 überall; `netzausfall_ab: null`; Anlaufstelle 12 | – | Stand Nachtrag 7b | **veraltet**: zeigt das alte, optimistische Grundszenario | B |

---

## Teil 1b: Zwei Punkte genauer geprüft (Nachtrag 9)

### 1. Anlaufstelle 12 → 50, „so kalibriert, dass S1 knapp unter dem Kipppunkt liegt“: begründbar oder Zirkelschluss?

**Kurzantwort: Für die Kipppunkt-Aussage ist es ein Zirkelschluss. Für Vergleiche zwischen Szenarien ist es vertretbar, wenn man es offen sagt und die Robustheit zeigt.**

- **Zirkulär ist:** Ziel der Kalibrierung ist genau das Ergebnis, das danach berichtet wird. „S1 kippt bei Faktor 1 in 0 % der Läufe“ und „Kipppunkt S1 = 1,65“ sagen deshalb nichts über Sankt Augustin, sondern nur, dass 50 gewählt wurde. Dasselbe gilt für S6 (Kipppunkt 0,02): Ohne die angenommene Verdopplung fehlt genau der Faktor 2, um den die Kapazität vorher auf „knapp darunter“ eingestellt wurde.
- **Das Muster wiederholt sich:** Seit Nachtrag 5 wurden die Kapazitäten mindestens viermal auf dasselbe Ziel nachgestellt (Anlaufstelle 10 → 12 → 50; Apotheke 25 → 35 → 56; Laden 60 → 96). Jede realistischere Mechanik (Notstrom, Netz, Wasser) hätte die Kipp-Wahrscheinlichkeit erhöht und wurde durch eine höhere Kapazität ausgeglichen. Wenn die Notstrom-Korrekturen aus Teil 3 umgesetzt werden (Tanke 2 %, Apotheke 5 %), weicht noch mehr Nachfrage auf die Anlaufstelle aus; nach derselben Logik müsste man sie dann wieder erhöhen. So kann das Modell nie zeigen, dass das Grundszenario kippt.
- **Ist 50 an sich plausibel?** Unbelegt. Hochgerechnet auf Sankt Augustin (56.060 Ew., 6 KAT-Leuchttürme) sind das rund 1.100 Anliegen pro Stunde, also etwa 190 pro Standort und Stunde (3 pro Minute), nach der Warnung rund 370. Für kurze Anliegen (Notruf weitergeben, Auskunft, Wasser ausgeben, Handy anstecken) ist das mit vielen Kräften denkbar; Dessau-Roßlau plant aber 2 Kräfte je Leuchtturm. Für die Wärmestube passt eine Stundenrate gar nicht: Dort zählt, wie viele Menschen *gleichzeitig* Platz haben, und Menschen bleiben Stunden.
- **Begründbar wäre:** Die Bündelung von Notruf, Information, Wasser, Laden und Wärme ist sachlich richtig (Köln, Berlin: THW-Notrufannahmestellen „zugleich Wärme- und Ladepunkte“). Eine höhere Kapazität als 12 lässt sich daher begründen, aber von unten: Kräfte je Standort × Minuten je Anliegenart, Wärmestube als Plätze. Diese Zahl ist dann eine Annahme mit Herleitung, kein Kalibrierziel.
- **Was man trotz Kalibrierung berichten kann:** die *Rangfolge* der Szenarien und Hebel bei gleicher Kapazität (S7 und S3 stabilisieren, S4–S6 und S8 destabilisieren), sofern sie über einen Bereich von Kapazitäten erhalten bleibt.

**Vorschlag (C, E):** Kapazität der Anlaufstelle nicht mehr kalibrieren, sondern als **Ergebnisgröße** drehen: „Wie viele Anliegen pro Stunde (bzw. Wärmeplätze) braucht ein Leuchtturm in S1–S8, damit P(Kippen) unter 10 % bleibt?“ Dazu ein Raster Kapazität (z. B. 20–150 je 2.500 Ew.) × sozialer Faktor in 05 (offener Punkt W9 aus Review 2). Das macht aus dem Zirkelschluss eine Planungsaussage, die zur Resilienz-Forschung der Abteilung passt (Kapazitätsbedarf statt Kipp/kein Kipp). Im Report den Satz „Wert so gewählt, dass S1 knapp unter dem Kipppunkt liegt“ wörtlich übernehmen.

### 2. Neue Kipp-Definition: nur die Anlaufstelle, mindestens 3 h am Stück K > 1

**Kurzantwort: Als Planungsgröße für die Stadt nachvollziehbar, aber allein irreführend. Sie muss neben einem Maß für die Bevölkerung stehen.**

- **Was dafür spricht:** Mit wenig Notstrom sind Laden, Tanke und Apotheke immer überlastet; ein Maß, das immer anschlägt, trennt keine Szenarien. Die Anlaufstelle ist die Größe, die eine Kommune steuert. Das ist eine legitime Wahl, und C dokumentiert sie offen.
- **Problem 1, die Botschaft:** „S1: 0 % gekippt“ klingt nach „stabil“. Gleichzeitig liegt der Versorgungsverlust in S1 bei 7,8 h (mit vollem Notstrom 1,4 h) und die Servicegrad-Fläche bei rund 38 h. Die Bevölkerung ist also deutlich unterversorgt, während das Kippmaß grün zeigt. Wer nur den Kipppunkt liest, zieht den falschen Schluss.
- **Problem 2, Verdrängung statt Stabilität:** Das Maß belohnt es, wenn Nachfrage woanders hängen bleibt. C beschreibt selbst, dass die Kipp-Wahrscheinlichkeit bei sehr hohem sozialem Faktor (> 2,5) wieder *sinkt*, weil mehr Menschen abreisen oder in überfüllten Läden stecken. Auch „Warnmix nur App“ kippt nicht, weil die Nichtgewarnten nicht zur Anlaufstelle finden (Nachtrag 5). Ein Resilienzmaß, das besser wird, wenn weniger Menschen Hilfe finden, braucht ein Gegenmaß.
- **Problem 3, Überlast der Läden ist kein Kippen:** Bei Tankstellen mit 8 % Notstrom (5 statt 64 pro Stunde) ist K > 1 kein Kipppunkt im Sinne einer sich selbst verstärkenden Dynamik, sondern schlicht Ausfall. Das ist richtig so benannt („Ausfall, kein Kippen durch Überlast“). Den Begriff „Kipppunkt“ sollte man nur dort verwenden, wo eine Rückkopplung wirkt (sichtbare Schlangen → Nachbarn → mehr Nachfrage), also beim sozialen Faktor an der Anlaufstelle.
- **Problem 4, Abhängigkeit von einer Zahl:** Weil nur noch die Anlaufstelle zählt, hängt jeder Kipppunkt allein an zwei gesetzten Zahlen: ihrer Kapazität (Punkt 1) und der Verdopplung nach der Warnung. Die geschätzten Verhaltensparameter wirken nur noch darüber, wie viele Menschen dort ankommen.
- **Problem 5, Folgen für andere Teile:** 08 (Lagebild) beobachtet `tanken` und `apotheke_arzt` und hat eine eigene Kipp-Definition (`MIN_STUNDEN` = 3, alle Services); 10 lernt `Ueberlastet_<service>` für alle vier Services. Beide müssen an die neue Definition angepasst oder ausdrücklich abgegrenzt werden (G). Die Karte (F) zählt noch „irgendein Service“.

**Vorschlag (C, E, G, F):** Immer zwei Kennzahlen zusammen berichten: (a) **Anlaufstelle kippt** (wie jetzt, Planungsgröße der Stadt) und (b) **Versorgungsgrad der Bevölkerung**, z. B. Anteil der Menschen, die mindestens 12 h am Stück ohne Lebensmittel oder Wasser sind, oder Versorgungsverlust in Stunden. Die Ampel im Report nur dann grün, wenn beide gut sind. Für Läden, Tankstellen und Apotheken statt „überlastet“ die erfüllte Nachfrage im Notbetrieb zeigen (bediente / gewünschte Gänge). In 08 und 10 die Kipp-Definition aus `abm.kipp_stunde()` importieren statt eigener Konstanten.

---

## Teil 2: Realismus-Bewertung

**Ampel:** 🟢 realistisch oder gut belegt · 🟡 Richtung stimmt, Werte unsicher oder leicht verzerrt · 🔴 deutlich unrealistisch, widersprüchlich oder unbelegt mit großem Einfluss.

| Bereich | Ampel | Begründung (mit Quelle) |
|---|---|---|
| **Stromausfall / Netz** | 🟢 | 72 h großflächig im Januar ist ein realistischer Planungsfall. Der gestufte Mobilfunkausfall (Hälfte nach 1 h, 10 % nach 8 h) passt zu Berlin 2026 (Masten mit rund 30 min Puffer, Expertenbericht PDF-S. 14/33) und Köpenick 2019. Festnetz/Router fallen sofort aus; das ist im Modell implizit über „kein Netz“ abgedeckt. Nicht modelliert: Überlast in den ersten Minuten, mobile Aggregate der Betreiber (Köpenick). |
| **Notstrom** | 🟡 | Seit Nachtrag 9 deutlich realistischer als vorher (100 %). Für Tankstellen (8 %) und Apotheken/Praxen (25 %) noch zu hoch: Es gibt weder Pflicht noch Zählung (Bayern Drs. 18/27449; PZ 06.01.2026; Ärzteblatt 06.01.2026). 48 h Dieselreichweite ist lang, wenn eine Klinik mit 1.800 l nach 20 h leer war (Berlin, PDF-S. 7). |
| **Tankstellen** | 🔴 | Für die Bevölkerung ist Tanken im Blackout praktisch nicht möglich. Notstromfähig sind vor allem Behörden- und Schwerpunkttankstellen (Bayern: 45 von 71 Behördentankstellen; Schleswig-Holstein: je Kreis zwei Aggregate für ausgewählte Tankstellen für Einsatzfahrzeuge, laut Correctiv). Das Modell lässt 8 % der Kapazität für alle offen und lässt Abreisende zu 50 % vorher tanken. |
| **Arzt / Apotheke** | 🟡 | Mechanik (Notdienst, Papierrezept 20 %, mehr persönliche Besuche ohne Telefon) ist plausibel. Berlin 2026: 205 Praxen im Gebiet, nur einige im Notbetrieb; an Tag 3 sieben Apotheken in Steglitz nicht dienstbereit, die Notdienstpflicht bleibt bestehen. Notstromanteil 25 % zu hoch, Kühlware (Insulin, 2–8 °C) fehlt im ABM, obwohl erhoben. Das Krankenhaus (Notstrom) fehlt im Gitter-ABM als eigener Ausweichort. |
| **Wasser** | 🟡 | Richtung richtig (Hochhäuser und Druckerhöhung zuerst), aber 40 % ohne Leitungswasser ab 36 h ist für eine Region mit Talsperre, Hochbehältern und notstromversorgten Werken eher zu pessimistisch: Köpenick 2019 Wasser unbeeinträchtigt, Berlin 2026 „vergleichsweise krisensicher“. Abwasser und Toiletten (Hebeanlagen) fehlen ganz. Wert beim örtlichen Versorger prüfen. |
| **Bargeld** | 🟢 | Geldautomaten fallen aus, Kartenzahlung braucht Netz: belegt. Verteilung der Bargeldbestände plausibel (Bundesbank: rund 100 € im Portemonnaie, deutlich mehr zu Hause, sehr ungleich). Einzige Lücke: Auch mit Netz braucht das Kartenterminal Strom im Laden. |
| **Temperatur** | 🟢 | Dass praktisch jede Heizung Strom braucht, ist für Berlin 2026 ausdrücklich belegt (20–30 W Umwälzpumpe, PDF-S. 7). Abkühlkurve (16 °C nach 24 h, 12 °C nach 72 h) ist plausibel, aber nicht gemessen. Kältewelle −12 °C ist streng, aber nicht unrealistisch (Münsterland 2005, Berlin 2026 mit Schnee und Frost). Dunkelheit 17–8 Uhr fehlt als eigener Effekt. |
| **Verhalten / PMT-PADM** | 🟡/🔴 | Die *Struktur* ist gut begründet (PMT, PADM, Absichts-Verhaltens-Lücke, Warnung und Umweltreiz als starke Prädiktoren). Die *Größen* sind alle selbst gesetzt und nur an simulierten Daten wiedergewonnen. Besonders der Nachbareffekt (2,6 auf der cloglog-Skala) treibt Kipppunkte und hat keinen realen Anker. Fallberichte betonen eher Besonnenheit (Köpenick 2019, Polizei lobte die Bürger) und mangelnde Vorsorge (Berlin 2026) als Herdenverhalten. Die PMT-Gewichte sind umgekehrt zu Meta-Analysen (dort wirkt Bewältigung stärker als Bedrohung; Effektgrößen zu prüfen). |
| **Kapazitäten** | 🔴 | Alle vier Kapazitäten und die Lager sind **kalibriert**, damit S1 „knapp unter dem Kipppunkt“ liegt. Damit ist die Kernaussage „S1 kippt knapp nicht“ eine Folge der Wahl, kein Befund. Die Anlaufstelle mit 50 Anliegen pro Stunde je 2.500 Ew. entspricht auf der Karte rund 190 pro Stunde und Feuerwehrhaus. Die Wärmestube ist als Durchsatz statt als Platzangebot modelliert. Da der Kipppunkt nur noch an der Anlaufstelle gemessen wird, hängt er allein an dieser einen gesetzten Zahl und an der ebenfalls gesetzten Verdopplung nach der Warnung. |
| **Warnung** | 🔴 | Erste Warnung nach 12 h ist zu spät: In Berlin 2026 kam die erste MoWaS-Warnung um 8:45 Uhr, rund 2 h 45 min nach dem Anschlag (PDF-S. 6). Wenn das Netz nach 1–2 h zur Hälfte weg ist, macht dieser Unterschied viel aus. Lautsprecherwagen und Aushänge (in Berlin der Hauptweg, aber nur „für einen Teil“ hörbar) fehlen als Kanal. Empfangswahrscheinlichkeiten je Kanal sind gesetzt; die BBK-Warntag-Umfragen wären die passende Quelle. |
| **Karte** | 🟡 | Orte (OSM), Einwohner (Zensus 2022) und KAT-Leuchttürme (Stadt) sind echt; das ist die am besten belegte Komponente. Die Ergebnisse stammen aber aus Nachtrag 7 (Notstrom 100 %, harter Netzausfall 8 ± 4 h, alte Kapazitäten). Der Pooling-Befund (getrennte Schlangen brauchen 10–20 % mehr Kapazität) ist methodisch robust und unabhängig von den Einzelwerten. |

**Gesamturteil:** Das Modell ist als *Methoden-Demonstrator* in sich schlüssig und bei den physischen Abhängigkeiten (Netz, Heizung, Bargeld) seit Nachtrag 8/9 nah an dem, was Berlin 2026 und Köpenick 2019 gezeigt haben. Quantitativ belastbar ist es nicht: Die Ergebnisse (Kipppunkte, Wirkung der Warnung) hängen an wenigen gesetzten Zahlen (Kapazität und Verdopplung der Anlaufstelle, Nachbareffekt, Warnzeitpunkt), die nicht aus der Realität stammen. Das ist für eine Bewerbungsdemo in Ordnung, wenn es offen gesagt wird, und es ist genau die Lücke, die echte Survey- und Spieldaten schließen sollen.

---

## Teil 3: Konkrete Korrekturvorschläge (nicht umgesetzt)

Reihenfolge nach Wirkung. Paket in Klammern.

1. **Warnzeitpunkt vorziehen (C, A, M, B, F).** `warnung_ab` von 12 h auf etwa 3 h (Berlin 2026: 2 h 45 min), danach Folgewarnungen. 12 h als eigenes Szenario „späte Warnung“ behalten. Im Survey und Spiel die Warnzeit angleichen (Spiel hat 6/12/24 h als Bedingung, das passt).
2. **Kalibrierung offenlegen und Kipppunkt robuster machen (C, E).** Im Report klar sagen, dass die Kapazitäten kalibriert sind und „S1 kippt knapp nicht“ daraus folgt. Statt eines einzelnen Kipppunkts die Kipp-Wahrscheinlichkeit über ein Raster aus Kapazität der Anlaufstelle × sozialem Einfluss zeigen (offener Punkt W9 aus Review 2: Kapazität 80–150 %). Besser noch: die nötige Kapazität je Szenario als Ergebnis ausgeben (Teil 1b, Punkt 1). Neben „Anlaufstelle kippt“ immer den Versorgungsgrad der Bevölkerung berichten (Teil 1b, Punkt 2), und 08, 10 und die Karte auf dieselbe Kipp-Definition bringen.
3. **Anlaufstelle realistischer abbilden (C, F).** (a) Wärmestube als Platzangebot (Personen gleichzeitig, Aufenthaltsdauer) trennen von Durchsatz-Anliegen (Notruf, Info, Wasser, Laden). (b) Kapazität aus Personal ableiten (z. B. 2–6 Kräfte je Leuchtturm, Minuten pro Anliegen), statt so zu wählen, dass S1 nicht kippt. (c) Aktivierung nicht ab Stunde 0, sondern nach einigen Stunden (Alarmierung der Freiwilligen Feuerwehr). (d) Verdopplung nach der Warnung als eigene, sichtbar unsichere Annahme mit Bandbreite (× 1 bis × 3).
4. **Tankstellen (C, A, F).** `notstrom.anteil.tanken` 0,08 → etwa 0,02 und zusätzlich 1–3 Schwerpunkttankstellen, die nur BOS/KRITIS bedienen (für die Bevölkerung Kapazität 0). `abreise_tanken_anteil` an die tatsächliche Verfügbarkeit koppeln (wer nicht tanken kann, fährt mit dem, was im Tank ist). Im Spiel Tanken als „meist geschlossen“ zeigen.
5. **Apotheken und Praxen (C, F, M).** `notstrom.anteil.apotheke_arzt` 0,25 → etwa 0,05, getrennt nach Apotheke (~5 %, Notdienstpflicht bleibt, Papierbetrieb tagsüber) und Praxis (< 5 %). Krankenhaus als Ausweichort mit Notstrom in das Gitter-ABM aufnehmen (die Karte hat es schon). `medikamente_kuehl` nutzen: Bedarf an Apotheke steigt nach etwa 4–8 h ohne Kühlschrank (Wert anhand der ABDA-Handlungsempfehlung prüfen), bei Frost Fensterbank-Kühlung als Entlastung.
6. **Diesel und Notstrom der Läden (C).** `diesel_stunden` 48 → 12–24 h (Berlin: 1.800 l in 20 h). `notstrom.anteil.einkaufen` 0,15 → 0,05–0,10 (nur ausgewiesene Märkte, vgl. Kreis Sigmaringen). `rest_ohne_strom.einkaufen` 0,3 → 0,1–0,2, am Tag höher als in der Dunkelheit.
7. **Wasser (C, A, M).** Wasserkurve weniger pessimistisch (z. B. 95 % bis 24 h, 85 % bis 72 h), Ausfall vor allem ab 6. Stock und in Gebieten mit Druckerhöhung. Wert beim örtlichen Versorger erfragen. Abwasser/Toilette als eigenen Bedarf ergänzen.
8. **Sozialer Einfluss ehrlich rahmen (C, M, E).** Nachbareffekt im Report als größte Verhaltensunsicherheit nennen; S4 (× 2) zusätzlich ein Szenario „× 0,5“ (besonnene Bevölkerung, wie in Köpenick berichtet) gegenüberstellen. PMT-Wahrheitswerte in 01 an die Meta-Analysen anpassen (Bewältigung ≥ Bedrohung) oder die Abweichung begründen.
9. **Warnkanäle ergänzen (C, G, M).** Kanal „Lautsprecher/Aushang“ (zellweise, begrenzte Hörweite), Kanal „Information an der Anlaufstelle“. Empfangswahrscheinlichkeiten an BBK-Warntag-Umfragen ausrichten (Auswertung 2024/2025 beim BBK beschaffen).
10. **Vorräte (M, C).** Verteilung von `vorrat_tage` mit dickerem rechten Rand (ein Teil der Haushalte hat 10–14 Tage), bis echte Daten vorliegen. BBK-Erhebung 2016 im Original prüfen.
11. **Bayes-Netz anpassen (G).** `10_bayes_netz.py`: Knoten „Notstrom-Lücke“ neu definieren (jetzt hat die „Lücke“ mehr Notstrom als der Normalfall), harten Netzausfall `NETZ_AB = 8` durch die Netzkurve ersetzen bzw. „Rumpfnetz fällt aus“. 08: Warnzeitpunkt und Kipp-Definition aus `abm.py` übernehmen.
12. **Karte neu rechnen (F).** `st_augustin/02` mit dem Stand Nachtrag 9 laufen lassen; Szenarien auf S1–S8 umstellen; `funk_streuung_h` durch die Netzkurve ersetzen; README-Tabelle (Kapazitäten 60/40/35/10, „Notstrom 100 %“) aktualisieren. Optional Altersstruktur aus Zensus je Zelle.
13. **Web-Demo neu einbetten (B).** `web/index.html` zeigt noch Notstrom 100 %, kein Netzausfall, Anlaufstelle 12. Nach Abschluss von Nachtrag 9 `daten_einbetten.py` neu laufen lassen und den JS-Port um Netzkurve, Wasser und Bargeld erweitern oder diese Mechaniken in der Demo als „nur in Python“ kennzeichnen.
14. **Spiel (A).** Dunkelheit (17–8 Uhr) anzeigen; Tankstelle meist geschlossen; Kühlpflichtige Medikamente als Ereignis; Warnung auch per Lautsprecherwagen.
15. **Doku (E).** Dieses Register im Report verlinken; Abschnitt „Was belegt ist und was nicht“ mit der Ampel; Quellen aus Teil 4 übernehmen, nur die als „gelesen“ markierten ohne Vorbehalt.

---

## Teil 4: Quellen

**Am 17.12.2026 gelesen, Aussage geprüft:**
- Expertenkommission Berlin (Juni 2026): *Resilienz in Berlin. Über die Funktionsfähigkeit der kritischen Infrastruktur.* https://www.berlin.de/rbmskzl/_assets/aktuelles/expertenbericht_resilienz_final.pdf (Seitenangaben oben = PDF-Seiten). Darin u. a.: Anschlag 3.1.2026 gegen 6 Uhr, rund 45.000 Haushalte, erste MoWaS-Warnung 8:45 Uhr, Notunterkünfte ab 5.1., Strom zurück 7.1.; Klinik 1.800 l Diesel ≈ 20 h; Heizung scheitert an Zündfunke/Umwälzpumpe; Lautsprecher erreichten nur einen Teil, kein UKW-Direktinfo; Mobilfunkpuffer rund 30 min, Ziel 72 h; Trinkwasser „vergleichsweise krisensicher“.
- Bayerischer Landtag, Drs. 18/27449 (Antwort vom 13.02.2023): keine Meldepflicht für Notstrom an Tankstellen; notstromfähige Behördentankstellen 12 + 22 + 1 + 10 = 45 von 71. https://www.bayern.landtag.de/www/ElanTextAblage_WP18/Drucksachen/Schriftliche%20Anfragen/18_0027449.pdf
- Deutsches Ärzteblatt, 06.01.2026: „205 Arztpraxen liegen im Berliner Stromausfallgebiet“. https://www.aerzteblatt.de/news/205-arztpraxen-liegen-im-berliner-stromausfallgebiet-fb74ac63-9776-4cb5-89e6-344a42982037
- Pharmazeutische Zeitung, 05.01.2026: „Sieben Berliner Apotheken noch immer ohne Strom“. https://www.pharmazeutische-zeitung.de/sieben-berliner-apotheken-noch-immer-ohne-strom-161616/
- Pharmazeutische Zeitung, 06.01.2026: „Verpflichtungen für Apotheken im Fall eines Stromausfalls“ (keine gesetzliche Notstrompflicht). https://www.pharmazeutische-zeitung.de/verpflichtungen-fuer-apotheken-im-fall-eines-stromausfalls-161655/

**Nur über Suchergebnisse/Auszüge gesehen, Original vor Zitat prüfen:**
- BBK (Hrsg.): *Treibstoffversorgung bei Stromausfall*, Praxis im Bevölkerungsschutz Bd. 18. https://www.bbk.bund.de/SharedDocs/Downloads/DE/Mediathek/Publikationen/PiB/PiB-18-treibstoffversorgung-stromausfall.pdf
- Petermann et al. (2011), TAB-Bericht, BT-Drs. 17/5672. https://dserver.bundestag.de/btd/17/056/1705672.pdf
- Correctiv, 07.01.2026: Notfallpläne der Bundesländer (Schleswig-Holstein: zwei Aggregate je Kreis für ausgewählte Tankstellen). https://correctiv.org/aktuelles/infrastruktur/2026/01/07/blackout-deutschland-notfallplaene-bundeslaender-stromausfall/
- DRK-Schriftenreihe Bd. 7 Teil 2 (Köpenick 2019: Fernwärme aus, Wasser unbeeinträchtigt, Bürger besonnen). https://www.drk.de/fileadmin/user_upload/Forschung/schriftenreihe/Band_7/Schriftenreihe_Band7_Teil2.pdf
- Münsterland 2005: Schneebruch an Hochspannungsmasten, bis zu 250.000 Menschen, bis 5 Tage, Mobilfunk fiel aus (wetter.de, ms-aktuell.de; Primärquelle Bezirksregierung Münster suchen).
- lebensmittelpraxis.de: „Wenn der Blackout droht“ (nur kleiner Teil der Märkte mit Notstrom). https://lebensmittelpraxis.de/zentrale-management/35606-brennpunkt-energieversorgung-wenn-der-blackout-droht.html
- ABDA: Handlungsempfehlung Stromausfall für Apotheken und Patienteninformation kühlpflichtige Arzneimittel (2–8 °C). https://www.abda.de/fileadmin/user_upload/assets/Katastrophenschutz/Stromausfall_Handlungsempfehlung_fuer_Apotheken.pdf
- Deutsche Bundesbank (2018/2020): Bargeldverwendung in Deutschland (1.364 € zu Hause im Mittel; rund 107 € im Portemonnaie). https://www.bundesbank.de/de/publikationen/berichte/studien/bargeldverwendung-in-deutschland-845200
- Destatis 2024: 78 % der Haushalte mit Pkw. https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Einkommen-Konsum-Lebensbedingungen/Ausstattung-Gebrauchsgueter/aktuell.html
- Schornsteinfegerhandwerk (ZIV), Erhebung 2024: rund 11,7 Mio. Einzelraumfeuerstätten.
- BBK-Ratgeber „Vorsorgen für Krisen und Katastrophen“ (10 Tage, 2 l Wasser pro Person und Tag, Bargeld); hier nur über kommunale Nachdrucke gesehen.
- Stadt Köln, Katastrophenschutz-Leuchttürme (Notruf, wenn 110/112 nicht gehen); Stadt Dessau-Roßlau (2 Kräfte je Leuchtturm).
- Wahnbachtalsperrenverband: Ausschreibung Notstromaggregate (TED 54127-2026); Versorgung von rund 800.000 Menschen, Grundwasser u. a. aus Sankt Augustin-Meindorf.
- Bundestag Drs. 21/7504 und 21/7682 (Mobilfunk-Notstrom), BNetzA-Rumpfnetz: aus Review 3 übernommen, hier nicht erneut geprüft.

**Theorie (DOIs am 17.12.2026 vom Methodik-Thread aufgelöst, siehe `survey/methodik_grundlagen.md`):** Rogers 1975; Maddux & Rogers 1983; Lindell & Perry 2012; Huang, Lindell & Prater 2016; Kang, Lindell & Prater 2007; Sheeran 2002; Floyd, Prentice-Dunn & Rogers 2000; Milne, Sheeran & Orbell 2000; Rubin & Rogers 2019 (Literaturreview zu Verhalten bei Stromausfällen; Inhalt hier nicht gelesen, für den Realismus des Verhaltensteils die wichtigste nächste Lektüre).

**Gesucht, nicht gefunden:** Sirenenbestand Sankt Augustin; Notstrom der Wasserversorgung in Sankt Augustin; Auswertung der BBK-Warntag-Umfrage 2025; repräsentativer Anteil Haushalte mit 10-Tage-Vorrat (2024/2025); Zahl der Supermärkte mit Notstrom.
