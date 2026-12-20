# Empirische Befunde aus realen Stromausfällen – Validierungsziele für das Modell

**Stand:** 17.12.2026, abends. Recherche-Thread „Wissenslücken recherchieren und dokumentieren“. Nur gelesen und recherchiert, kein Code geändert.

**Zweck:** Für das ABM (`abm.py`, S1–S8) reale Zahlen sammeln, an denen sich Modellausgaben messen lassen (pattern-oriented modelling, siehe `report/abm_validierung_leitfaden.md`). Jede Zahl hat eine Fundstelle. Zahlen, die nur aus Zweitquellen oder Suchauszügen stammen, sind mit **(zu prüfen)** markiert.

**Nicht doppelt:** Der Expertenbericht Berlin 2026, Bayern Drs. 18/27449, Ärzteblatt und PZ (Apotheken), Bundesbank (Bargeld) und ABDA stehen schon in `report/annahmen_register.md`, Teil 4. Sie werden hier nur kurz aufgegriffen.

**Wichtige Vorbemerkung zur Übertragbarkeit:** Kein reales Ereignis entspricht dem Modellszenario (72 h, großflächig, Winter, Kleinstadt). Köpenick 2019 und Berlin 2025/2026 sind kleiner und hatten ein intaktes Umland (Menschen konnten zum Einkaufen an den Rand fahren). Texas 2021 war viel größer, aber mit rollierenden Abschaltungen und Wasserausfall. Iberien 2025 war großflächig, aber nur rund 10–18 h lang und im Frühjahr. Die Zahlen sind deshalb **Größenordnungen und Muster**, keine Punktziele.

---

## Checkliste: Was ist belegt, was fehlt?

| Größe | Beleg vorhanden? | Bester Wert / Quelle |
|---|---|---|
| Zeitpunkt der ersten offiziellen Warnung | ✅ | Berlin 2026: ca. 2 h 45 min (Expertenbericht); Berlin Sept. 2025: ca. 6 h (MoWaS 11:59 nach Ausfall in der Nacht) |
| Warnkanäle, Reichweite | ◐ | Lautsprecherwagen einziger flächiger Kanal in Köpenick 2019; Warntag 2024: Cell Broadcast 76 %, Sirene 59 %, App 56 % (mit Strom und Netz, Obergrenze) |
| Batterieradio-Besitz und Nutzung | ✅ | Spanien 2025: 49,6 % besaßen eins, 62,1 % hörten Radio |
| Anteil, der Anlaufstellen aufsucht | ◐ | Berlin Sept. 2025: ca. 800 Personen in 4 Leuchttürmen bei ca. 50.000 Haushalten; Köpenick 2019: Notunterkunft kaum genutzt, Essensausgabe mangels Nachfrage abgesagt |
| Anteil, der das Gebiet verlässt | ◐ | Texas 2021: 18 % verließen ihr Zuhause, davon 2 % in öffentliche Notunterkunft |
| Apotheken, Ärzte | ◐ | nur Angebotsseite (Berlin 2026, im Register); **Nachfrageseite fehlt** |
| Notrufe | ◐ | Köpenick 2019: keine Notrufe aus dem Gebiet eingegangen (DRK); Berlin 2025: 15 Notrufannahmestellen; **Mengen fehlen** |
| Einkaufen, Hamsterkäufe | ◐ | Texas 2021: 75 % hatten Mühe, Lebensmittel zu bekommen; Spanien: 7,3 % vermissten Wasser zu Hause; **deutsche Zahlen fehlen** |
| Vorräte | ◐ | Münsterland 2005: 17 % > 5 Tage (Zweitquelle, zu prüfen) |
| Mobilfunk | ◐ | Texas 2021: 47 % verloren Mobilfunk; Köpenick 2019: Akkus der Basisstationen nach wenigen Stunden leer; Berlin 2026: Puffer ca. 30 min (Register) |
| Wasser | ✅ | Texas 2021: 49 % ohne fließendes Wasser, im Mittel 52 h; Köpenick 2019 unbeeinträchtigt; Berlin 2026 ein Wasserwerk, 11 Abwasserpumpwerke betroffen |
| Heizung, Ersatzheizen | ✅ | Texas 2021: Gasherd 26 %, Kamin 16 %, CO-Todesfälle 7,7 % der Toten; Berlin 2026: Heizung für rund 100.000 Menschen aus |
| Panik, Plünderung, Hilfe | ✅ | Rubin & Rogers 2019: Panik unwahrscheinlich, Altruismus überwiegt; Spanien: 88 % bewerten Nachbarn gut/sehr gut |

---

## 1 Ereignisse im Einzelnen

### 1.1 Berlin-Köpenick, 19./20.02.2019 (rund 31 h)

Quellen: DRK (Hrsg.) 2020, *Dokumentationen von Einsatzlagen, Teil 2: Der Stromausfall in Berlin-Köpenick im Februar 2019*, Schriften der Forschung Bd. 7, Autor\*innen Schmersal, Dahremöller, Oschmiansky, Schulze, Max. https://www.drk.de/fileadmin/user_upload/Forschung/schriftenreihe/Band_7/Schriftenreihe_Band7_Teil2.pdf · Breuer, F. et al. (2021). Erkenntnisse aus 31 Stunden Stromausfall in Berlin Köpenick – medizinische Schwerpunkte und Herausforderungen. *Der Anaesthesist, 70*(6), 507–514. https://doi.org/10.1007/s00101-021-00930-x

| Befund | Zahl | Fundstelle |
|---|---|---|
| Betroffene | ca. 30.000 Haushalte, ca. 80.000 Menschen (Breuer et al.: ca. 70.000), > 2.000 Betriebe | DRK S. 9; Breuer Abstract |
| Dauer | 14:07 Uhr bis 21:22 Uhr am Folgetag, rund 31 h | DRK S. 9; Breuer: „31 h 20 min“ |
| Temperatur | 2–10 °C | Breuer |
| Warnung | Lautsprecherdurchsagen der Polizei als **einziges flächendeckendes Mittel**; Radio, TV, Internet meldeten, aber im Gebiet meist kein Empfang | DRK S. 28 |
| Bürgertelefon | stark genutzt, nachdem es online bekannt gemacht wurde | DRK S. 28 |
| Mobilfunk | von Anfang an überlastet; Akkus der Basisstationen nach wenigen Stunden leer; Betreiber kompensierten teils über Masten im Umfeld | DRK S. 9 |
| Notrufe | 110/112 betroffen; **aus dem Gebiet keine Notrufe eingegangen** | DRK S. 9, S. 19 |
| Anlaufstellen | Feuerwachen und mobile Polizeiposten als notstromversorgte Anlaufpunkte (keine Besucherzahl); 9 mobile Anlaufstellen | DRK S. 9; Breuer |
| Notunterkunft | Turnhalle, **sehr geringe Auslastung** (keine Zahl); geplant für 250 Personen | DRK S. 10; Breuer |
| Essensausgabe | 7 Ausgabestellen mit 3.000 Portionen geplant, **mangels Nachfrage abgesagt** | DRK S. 10, 31 |
| Heizung | Fernwärme (HKW Wendenschloss) unterbrochen | DRK S. 9 |
| Wasser | in einem Pflegeheim betroffen; sonst unbeeinträchtigt (Register) | DRK S. 17 |
| Kliniken | 23 Patient\*innen verlegt, 18 aus der Intensivstation; Notstrom einer Klinik nach 7 h 35 min komplett ausgefallen | DRK S. 15; Breuer |
| Einkaufen, Mobilität | Fahrt zum Einkaufen an den Rand des Gebiets möglich; BVG kostenlos zum Verlassen | DRK S. 10, 12, 31 |
| Verhalten | ruhig, keine nennenswerten Vorkommnisse; „Rundum-sorglos-Mentalität“ | DRK S. 12, 13 |

### 1.2 Berlin Südost (Treptow-Köpenick, Johannisthal/Adlershof), 9.–11.09.2025 (rund 60 h)

*Hinweis:* Der Auftrag nannte „Berlin Südost Januar 2026“. Der Ausfall im **Südosten** war im **September 2025** (Brandanschlag, rund 60 h); der im **Januar 2026** war im **Südwesten** (Steglitz-Zehlendorf, Abschnitt 1.3). Beide sind hier aufgenommen.

Quellen: Abgeordnetenhaus Berlin, Drs. 19/24122, Antwort des Senats vom 29.10.2025 (Schriftliche Anfrage V. Franco). https://pardok.parlament-berlin.de/starweb/adis/citat/VT/19/SchrAnfr/S19-24122.pdf · berlin.de, Meldung vom 10.09.2025. https://www.berlin.de/aktuelles/9890881-958090-power-supply-restored-in-treptowkoepenic.html

| Befund | Zahl | Fundstelle |
|---|---|---|
| Betroffene | ca. 50.000 Haushalte (Stromkunden) | Drs. 19/24122; berlin.de |
| Dauer | rund 60 h; vollständig wieder am 11.09., 18 Uhr | berlin.de; Drs. 19/24122 |
| **Erste Warnung** | MoWaS am 09.09. um **11:59 Uhr** (Ausfall in der Nacht davor) mit NINA, KATWARN, Radio/TV und Lautsprecherdurchsagen | Drs. 19/24122 |
| Lautsprechertrupps | 9.9.: 4 Kräfte, 28 Einsatzstunden; 10.9.: 77 h; 11.9.: 33,45 h | Drs. 19/24122 |
| **Anlaufstellen** | **4 Kat-Leuchttürme**; zwei am 10.09. um 15:30 geschlossen | Drs. 19/24122 |
| **Nutzung** | **ca. 800 Personen insgesamt** nahmen Betreuungsangebote wahr (nicht nach Standort aufgeteilt) | Drs. 19/24122 |
| Notruf | Notrufleitung laut Senat nie gestört; **15 Notrufannahmestellen**, davon 12 mobil | Drs. 19/24122 |

**Abgeleitete Kennzahl (eigene Rechnung, zu prüfen):** 800 Personen bei ca. 50.000 Haushalten (bei rund 1,8 Personen je Haushalt in Berlin also grob 90.000 Menschen) sind **rund 1 % der Bevölkerung über 60 h**, also im Mittel **ca. 3 Personen pro Leuchtturm und Stunde**. Wenn „800“ nur die Betreuung meint (nicht Auskunft und Notruf), ist das eine Untergrenze.

### 1.3 Berlin Südwest (Steglitz-Zehlendorf), 3.–7.01.2026 (bis rund 100 h)

Quellen: Expertenbericht (siehe Register, Teil 4) · Abgeordnetenhaus Berlin, Drs. 19/24951 (Antwort vom 08.02.2026) und Drs. 19/24772 (Antwort vom 26.01.2026). https://pardok.parlament-berlin.de/starweb/adis/citat/VT/19/SchrAnfr/S19-24951.pdf · https://pardok.parlament-berlin.de/starweb/adis/citat/VT/19/SchrAnfr/S19-24772.pdf · evangelisch.de, 04.01.2026. https://www.evangelisch.de/inhalte/251189/04-01-2026/unterkuehlung-und-hilfsangebote-30000-ohne-strom-berliner-eiseskaelte

| Befund | Zahl | Fundstelle |
|---|---|---|
| Betroffene | ca. 45.400 Haushalte (05:44–06:26 Uhr); am 05.01., 19:30 noch ca. 27.200 Haushalte, 1.425 Betriebe | Drs. 19/24951 |
| Wiederversorgung | fast vollständig 07.01., 14:10 Uhr | Drs. 19/24951 |
| Erste Warnung | MoWaS 8:45 Uhr, rund 2 h 45 min nach dem Anschlag | Expertenbericht PDF-S. 6 (Register) |
| Lautsprecher | erreichten nur einen Teil | Expertenbericht (Register) |
| Notunterkünfte | 3 städtische (Cole-Sports-Center, Turnhalle Zinnowwald-Grundschule, Bürgersaal Rathaus Zehlendorf), 4 Kirchengemeinden als Wärmestuben, 9 weitere Lade-/Wärmepunkte | evangelisch.de, 04.01.2026 |
| **Belegung** | **nicht gefunden** – offene Lücke | – |
| Wasser | ein Wasserwerk, elf Abwasserpumpwerke betroffen | Drs. 19/24772 |
| Wohnungsbestand | 7.142 Wohnungen der landeseigenen Gesellschaften betroffen; BVG ab 06.01. vier beheizte Busse | Drs. 19/24772 |
| Heizung | Heizungen in vielen Häusern ausgefallen, Wasserleitungen eingefroren (keine Zahl) | ingenieur.de, 30.01.2026 |

### 1.4 Münsterland, 25.11.2005 (bis rund 5 Tage)

Primärquelle: Menski, U. & Gardemann, J. (2008). *Auswirkungen des Ausfalls Kritischer Infrastrukturen auf den Ernährungssektor am Beispiel des Stromausfalls im Münsterland im Herbst 2005.* FH Münster, im Auftrag der BLE. https://www.hb.fh-muenster.de/opus4/frontdoor/index/index/docId/462

- **Methode (gelesen, S. 6–11):** schriftliche Befragung, 6 Seiten, 30 Fragen, in fünf stark betroffenen Orten (Borghorst, Horstmar, Laer, Ochtrup, Schöppingen), Verteilung am 12.06.2006, also ein halbes Jahr danach. Die Autor\*innen schreiben selbst, dass die Erhebung **nicht repräsentativ** ist (S. 6).
- **Ergebnisse (Kap. 6, S. 41–66):** im Volltext nicht lesbar abgerufen. Über Zweitquelle (Ohder & Sticher 2011, S. 10): **nach rund 5 h war erst die Hälfte der Betroffenen informiert**, und **nur 17 % konnten sich länger als 5 Tage aus Vorräten versorgen** **(zu prüfen am Original)**.
- Zweitquelle: Ohder, C. & Sticher, B. (Hrsg.) (2011). *Projektbericht der Studiengruppe … TankNotStrom*. Beiträge des FB Polizei und Sicherheitsmanagement Nr. 09/2011, HWR Berlin. https://www.hwr-berlin.de/fileadmin/portal/Dokumente/Fachbereiche-Institute/FB5/Forschung/FB-5-Heft-09.pdf
- Rahmendaten (bis 250.000 Menschen, Mobilfunk ausgefallen) stehen schon im Register und sind dort ebenfalls „zu prüfen“.

### 1.5 Iberische Halbinsel, 28.04.2025 (rund 10–18 h)

Quelle: Centro de Investigaciones Sociológicas (CIS) (2025). *Encuesta flash sobre el apagón eléctrico del 28 de abril. Avance de resultados*, Estudio nº 3513. https://www.cis.es/documents/d/guest/es3513mar_a – Telefonbefragung, **n = 1.752**, Festland Spanien, 29.–30.04.2025, Fehlerspanne ±2,4 %.

| Befund | Zahl | Frage |
|---|---|---|
| Batterieradio **vor** dem Ausfall vorhanden | **49,6 %** (am selben Tag besorgt 3,3 %; keins 46,8 %) | P3 |
| Radio zur Information gehört | **62,1 %** | P4 |
| Beginn des Radiohörens (n = 1.087) | ≤ 15 min 16,7 %; 16–30 min 12,5 %; 31–60 min 12,5 %; 1–2 h 22,4 %; **> 2 h 35,8 %** | P4a |
| Am meisten vermisst (1.+2. Nennung) | Strom für Haushalt (Kochen, Kühlen auch von Medikamenten) 62,1 %; **Telefon funktionierte nicht 55,5 %**; kein Internet 26,3 %; keine Kartenzahlung 9,8 %; nicht tanken 7,4 % | P2 |
| Verhalten der Nachbarn | sehr gut 45,6 %, gut 42,6 %, schlecht/sehr schlecht 3,8 % | P9 |
| Angst gehabt | 21,5 % | P1b |
| Etwas zu Hause gefehlt | 41,6 %; davon Kochen ohne Strom 34,9 %, Batterieradio 15,5 %, Licht 10,0 %, Batterien 8,1 %, **Wasser 7,3 %**, Fertignahrung 5,4 %, **Medikamente 1,3 %** | P12, P12a |
| Notfallset zu Hause | 34,3 % | P14 |
| Information der Regierung unzureichend | 59,6 % | P10 |

Technische Ursache und Ablauf: ENTSO-E Expert Panel, Final Report (März 2026), hier nicht für Verhalten gebraucht.

### 1.6 Texas, Wintersturm Uri, 14.–20.02.2021

Quellen: Watson, K. P., Cross, R., Jones, M. P., Buttorff, G., Granato, J., Pinto, P., Sipole, S. L. & Vallejo, A. (2021). *The Winter Storm of 2021.* Hobby School of Public Affairs, University of Houston. https://www.uh.edu/hcpp/winter2021/storm.pdf – Online-Befragung (YouGov), **n = 1.500**, 9.–19.03.2021. · Texas DSHS (2021). *February 2021 Winter Storm-Related Deaths – Texas*, 31.12.2021. https://www.dshs.texas.gov/sites/default/files/news/updates/SMOC_FebWinterStorm_MortalitySurvReport_12-30-21.pdf

| Befund | Zahl | Fundstelle |
|---|---|---|
| Strom verloren | 69 % | Hobby S. 1, 6 |
| Dauer ohne Strom | Mittel 42 h, Median 36 h; längster Einzelausfall Mittel 31 h, Median 19 h | S. 7, 9 |
| **Fließendes Wasser verloren** | **49 %**, im Mittel 52 h (Median 48 h); kein Trinkwasser 64 % | S. 10, 12 |
| **Mühe, Lebensmittel zu bekommen** | **75 %** | S. 1, 12 |
| Internet verloren / **Mobilfunk verloren** | 71 % / **47 %** | S. 12–13 |
| **Zuhause verlassen** | **18 %**; davon Verwandte 44 %, Freunde 18 %, Hotel 13 %, **im Auto 9 %**, Arbeit 8 %, Laden/Restaurant 5 %, **öffentliche/kirchliche Notunterkunft 2 %** | S. 2, 18 |
| Ersatzheizen zu Hause | Gasherd/-ofen 26 %, Holzofen/Kamin 16 %, Gaskamin 15 %, tragbarer Generator 12 %, Grill drinnen 8 % | S. 19 |
| Informationsquellen | lokales TV 50 %, Weather Channel 38 %, lokales Radio 30 %, Behörden-SMS 26 % | S. 5 |
| Todesfälle | 246; Unterkühlung 158 (64,2 %), Verschlechterung Vorerkrankung (Dialyse, Sauerstoff, Geräte) 25 (10,2 %), **CO-Vergiftung 19 (7,7 %)** | DSHS S. 3–4 |

### 1.7 Slowenien (u. a. Ljubljana, Postojna), Eisregen Februar 2014

Quelle: Scientific American (2014), „Life Grinds to a Halt in Slovenia's Frozen West“. https://www.scientificamerican.com/article/life-grinds-to-a-halt-in-slovenias-frozen-west/ – ca. 50.000 Haushalte ohne Strom und Heizung, mehrere Tage; Krisenzentrum in Postojna mit Wärme, Tee, Suppe. **Verhaltenszahlen nicht gefunden.** Behördliche Auswertungen gibt es auf Slowenisch (URSZR, *Ocena ogroženosti zaradi žleda*, https://www.gov.si/assets/organi-v-sestavi/URSZR/Datoteke/Ocene-ogrozenosti/ocena_ogrozenosti_zled.pdf) **(nicht gelesen, zu prüfen)**. Für das Modell nachrangig.

### 1.8 Übersichtsarbeit und Planungsgrundlagen

- **Rubin, G. J. & Rogers, M. B. (2019).** Behavioural and psychological responses of the public during a major power outage: A literature review. *International Journal of Disaster Risk Reduction, 38*, 101226. https://doi.org/10.1016/j.ijdrr.2019.101226 (Crossref: Bd. 38). 47 Studien. Kernaussagen (aus der Kurzfassung des NIHR HPRU): Vorbereitung senkt Folgen; Ältere und Menschen mit Vorerkrankung brauchen gezielte Hilfe; Warnung vor CO- und Lebensmittelvergiftung nötig; **Ausfall der Kommunikation ist ein Hauptstressor; Panik unwahrscheinlich; Altruismus überwiegt Kriminalität; die Menschen wollen vor allem wissen, was passiert ist und wann der Strom wiederkommt.** Volltext nicht gelesen (zu prüfen für Zahlen).
- **BBK Warntag 2024** (Pressemitteilung, vorläufig, n = 112.822, Online-Befragung durch das KFN): 95 % über irgendeinen Kanal erreicht; **Cell Broadcast 76 %, Sirene 59 %, Warn-App 56 %**, persönlich 10 %; 79 % haben eine Warn-App. https://www.l-iz.de/melder/wortmelder/2024/09/vorlaeufige-befragungsergebnisse-bundesweiter-warntag-2024-hat-95-prozent-der-buergerinnen-und-buerger-erreicht-603092 – **Achtung:** Selbstselektion, Test bei funktionierendem Netz und Strom; für einen Blackout eine **Obergrenze**. Abschlussbericht beim BBK suchen (zu prüfen).
- **TAB-Bericht:** Petermann, T., Bradke, H., Lüllmann, A., Poetzsch, M. & Riehm, U. (2011). *Was bei einem Blackout geschieht.* BT-Drs. 17/5672 (schon im Register, Original vor Zitat prüfen). Das ist die wichtigste deutsche Szenariobeschreibung, aber kein Messwert.
- **TankNotStrom (BMBF, FKZ 13N9971):** Altenbrunn, F., Kaczmarek, S. & Kircher, F. (ca. 2012). *Schlussbericht Teilvorhaben Berliner Feuerwehr.* https://www.berliner-feuerwehr.de/fileadmin/bfw/dokumente/Forschung/tanknotstrom/LBD_Pro_TankNotStrom_Schlussbericht_BFw.pdf – in Berlin würden **nur zwei öffentliche Tankstellen** bei Stromausfall funktionieren, mindestens drei wären nötig (S. 14); Generatoren 30–60 kW je Feuerwache (S. 10); rund ein Viertel der Feuerwehr-Liegenschaften mit festem Aggregat (S. 10).
- **Kat-Leuchttürme (HWR/Berliner Feuerwehr, Ohder/Sticher u. a.):** Broschüre https://www.berliner-feuerwehr.de/fileadmin/bfw/dokumente/Forschung/Katschutz-Leuchttuerme/KatL-Broschuere_web_usb.pdf und Forschungsbericht HWR 2016 (https://opus4.kobv.de/opus4-hwr/frontdoor/deliver/index/docId/558/file/Forschungsbericht_12.02.2016.pdf, Abruf scheiterte an Bot-Schutz). **Für Kapazität und Personal je Leuchtturm die wichtigste noch ungelesene Quelle (zu prüfen).**
- **Hawaii/Kalifornien PSPS** u. ä. (Natural Hazards Center, Quick Response Reports) existieren, wurden aber nicht ausgewertet.

---

## 2 Abgleich mit unserem Projekt

Grundlage: `report/annahmen_register.md` (Stand Nachtrag 9), `report/report.md` und ein kurzer Blick in `daten/szenario.json` (Stand Nachtrag 10, 17.12. abends): `warnung_ab` = 3 h (12 h als eigenes Szenario), ein Szenario mit `sozial_faktor` 0,5 existiert, Anlaufstellen-Kapazität 13, Anteil Batterieradio 0,3.

| Modellgröße | Modell (laut Register/Report) | Empirie | Urteil |
|---|---|---|---|
| Erste Warnung | seit Nachtrag 10: 3 h, 12 h als Szenario | Berlin 2026: 2:45 h; Berlin 2025: ca. 6–12 h nach Ausfall in der Nacht; Münsterland: Hälfte nach 5 h informiert (zu prüfen) | **3 h ist gut belegt** (Berlin 2026). Berlin 2025 spricht für eine Sensitivität bis 6 h. |
| Radio nur mit Batterie-/Kurbelradio | Batterieradio 0,3 | Spanien: 49,6 % Batterieradio, 62 % hörten Radio (inkl. Autoradio, Handy-UKW); 36 % erst nach > 2 h | **0,3 liegt unter Spanien (49,6 %)**; Spanien ist nicht direkt übertragbar, aber 0,3–0,5 als Bandbreite testen. **Autoradio** als Kanal ist empirisch wichtig (offene Methodik-Frage). Verzögerung des Radiohörens als eigene Verteilung. |
| Warnkanäle Cell Broadcast/App | an Mast + Akku gekoppelt | Warntag: 76 % / 56 % bei vollem Netz | Gute **Obergrenze** für „Netz vorhanden“. |
| Lautsprecherwagen | neu seit Nachtrag 10 | Köpenick: einziger flächiger Kanal; Berlin 2025: 28–77 Truppstunden/Tag; Berlin 2026: nur Teil erreicht | Richtung stimmt; Reichweite je Truppstunde wäre ein ableitbarer Parameter. |
| **Anlaufstelle: Nachfrage** | kalibriert 50 Anliegen/h je 2.500 Ew. (≈ 190/h je Leuchtturm in St. Augustin), nach Warnung verdoppelt; S1 knapp unter Kipppunkt | **Berlin 2025: ca. 800 Personen in 60 h bei ca. 90.000 Ew. (≈ 1 %, ≈ 3 Personen/h je Leuchtturm)**; Köpenick 2019: Notunterkunft kaum genutzt, Essensausgabe mangels Nachfrage abgesagt; Texas: 0,4 % in öffentlicher Unterkunft | **Wichtigster Befund.** Die reale Nachfrage liegt um ein bis zwei Größenordnungen unter dem, was das Modell für einen Kipppunkt braucht. Entweder ist die Modellnachfrage zu hoch (Nachbareffekt, Anteil „Anlaufstelle“ in der Zielwahl), oder die Fälle sind wegen intaktem Umland nicht übertragbar. Beides offen benennen. |
| Gebiet verlassen | über Zielwahl, Abreisespitze nach Diesel-Ende | Texas: 18 % verließen das Haus, überwiegend zu Verwandten/Freunden | Gutes Muster-Ziel: Anteil Abreisen nach 72 h in der Größenordnung 10–25 %. |
| Mobilfunk | Hälfte nach 1 h, 10 % nach 8 h | Köpenick: Akkus nach wenigen Stunden leer; Berlin 2026: Puffer ca. 30 min; Texas: 47 % verloren Mobilfunk; Spanien: 55,5 % vermissten Telefon als 1./2. Nennung | Passt. |
| Notruf über Anlaufstelle | Anliegen „Notruf“ an der Anlaufstelle | Köpenick: keine Notrufe aus dem Gebiet; Berlin 2025: 15 Notrufannahmestellen | Mengen fehlen; Akutfälle 1 %/Tag sind nicht gegen Daten geprüft. **Rettungsdienst-Einsatzzahlen** der Feuerwehr Berlin anfragen. |
| Einkaufen, Hamstern | Lager, Ladenkapazität, Hortmengen gesetzt | Texas: 75 % Mühe bei Lebensmitteln (Winter, Straßen vereist); Spanien: nur 7,3 % der 41,6 % vermissten Wasser | Spanien spricht gegen starke Hamsterkäufe bei kurzem Ausfall; für 72 h fehlt deutscher Beleg. |
| Vorräte | `vorrat_tage` Verteilung | Münsterland: 17 % > 5 Tage (zu prüfen); Spanien: 34 % Notfallset | Rechten Rand prüfen. |
| Wasser | 40 % ohne Leitungswasser ab 36 h (Register-Vorschlag: weniger) | Texas 49 % (Frost, Rohrbrüche, Druckabfall); Köpenick unbeeinträchtigt; Berlin 2026 ein Wasserwerk + Abwasserpumpwerke | Wasser hängt stark am Versorger; Abwasser als eigener Bedarf ist durch Berlin 2026 belegt. |
| Heizung | jede Heizung braucht Strom; Abkühlkurve | Berlin 2026 belegt; Texas: Gasherd 26 %, CO 7,7 % der Toten | **Ersatzheizen und CO-Risiko fehlen** im Modell; ein Teil heizt mit Kamin/Ofen (Register: 11,7 Mio. Einzelraumfeuerstätten). |
| Nachbareffekt | β_nachbarn × Faktor treibt Kipppunkte | Rubin & Rogers: Panik unwahrscheinlich, Altruismus; Spanien 88 % Nachbarn gut; Köpenick ruhig | Stützt Register-Vorschlag: Szenario „× 0,5“ und gegenseitige Hilfe. |

---

## 3 Was das für das Modell konkret heißt (Kurzfassung)

1. **Anlaufstelle gegen Berlin 2025 prüfen:** Das Modell sollte für ein 60-h-Szenario ohne Kälte im Mittel eine Nutzung in der Größenordnung **0,5–3 % der Bevölkerung** (Betreuung) liefern. Liegt es weit darüber, ist das ein Validierungsbruch, kein Kipppunkt. Als **Muster-Ziel** in POM aufnehmen.
2. **Warnzeitpunkt:** 3 h (umgesetzt) ist gut belegt; Sensitivität bis 6 h.
3. **Radio:** Batterieradio-Anteil 0,3 gegen ca. 50 % (Spanien) als Bandbreite prüfen, Verzögerung bis zum Einschalten als Verteilung; Autoradio prüfen.
4. **Abreise:** 10–25 % nach 72 h als Muster-Ziel (Texas 18 %).
5. **Ersatzheizen** (Kamin/Ofen, Gasherd) als Haushaltsmerkmal und CO-Risiko als Akutfall-Quelle.
6. **Nachbareffekt** nicht als Herdenpanik rahmen; das Szenario × 0,5 (schon vorhanden) als empirisch eher gestützt hervorheben.

## 4 Offene Lücken (gesucht, nicht gefunden)

- Belegung der Notunterkünfte und Wärmestuben Berlin Jan. 2026 (evtl. Drs. 19/24757, 19/24789, 19/24837, 19/25202, 19/25204 – noch nicht gelesen).
- Rettungsdienst- und Notrufzahlen in allen deutschen Fällen.
- Apotheken-/Arztnachfrage während eines Ausfalls (nur Angebotsseite bekannt).
- Münsterland-Befragung im Original (Kap. 6).
- Abschlussbericht BBK Warntag 2024/2025.
- HWR-Forschungsbericht Kat-Leuchttürme 2016 (Personal und Durchsatz je Leuchtturm).

---

## 5 Nachtrag 17.12., 22 Uhr: Wie viele Haushalte haben nach BBK vorgesorgt? (Status quo für `bbk_anteil`)

**Kurzantwort:** Die „16,6 %“ stimmen als Zahl, aber Quelle und Bedeutung sind im Modell falsch beschrieben, und die Zahl ist alt. Es ist **keine BBK-Erhebung von 2016**, sondern die **NeuENV-Befragung von 2013** (Forschungsprojekt der FU Berlin u. a.; die Bundesregierung nennt dazu missverständlich auch eine „Studie der FU Berlin im Auftrag des BBK, 2016“). Sie misst **nur Lebensmittel**, nicht Wasser und Radio, und zwar „bis zu zwei Wochen“ nach Selbsteinschätzung.

### Belege

| Quelle | Was gemessen | Zahl | Status |
|---|---|---|---|
| Bundesregierung, Antwort auf Kleine Anfrage, **BT-Drs. 20/3009** (03.08.2022), Antwort 4/5, S. 4. https://dserver.bundestag.de/btd/20/030/2003009.pdf | NeuENV-Befragung **2013**, Selbsteinschätzung „wie lange könnte sich Ihr Haushalt mit Lebensmitteln versorgen“ | bis 3 Tage 87,6 %; bis 7 Tage 47,6 %; **bis 2 Wochen 16,6 %** | gelesen (Formulierung „bis zu“ in der Drucksache ist unscharf, gemeint ist wohl „mindestens“; n dort nicht genannt) |
| ebd., Vorbemerkung | dieselbe Zahl als „FU Berlin für das BBK, 2016“ zitiert | 16,6 % | gelesen; Doppelzuordnung zu prüfen |
| Müller, B. & Winkler, G. (2023). Ernährung in Krisenzeiten: Untersuchung zum Lebensmittel-Notvorrat in privaten Haushalten. *Hauswirtschaft und Wissenschaft, 71*. https://doi.org/10.23782/HUW_13_2023 | zitiert Menski (FU Berlin, o. J.): 16,6 % könnten **zehn Tage** aus Vorräten leben | 16,6 % | gelesen; widerspricht „zwei Wochen“ → Original (NeuENV-Bericht) zu prüfen |
| ebd., eigene Befragung (n = 40, ländlich, **nicht repräsentativ**, 10/2022–01/2023) | Trinkwasservorrat | **50 % ohne ausreichenden Wasservorrat** | gelesen, nur Tendenz |
| **YouGov für dpa, 9.–12.01.2026, n = 2.080, repräsentativ** (direkt nach Berlin). https://www.volksstimme.de/panorama/knappe-mehrheit-hat-vorrate-fur-krisen-angelegt-4180794 | Vorrat an Wasser, Lebensmitteln **oder** Medikamenten für **mindestens 3 Tage** | **51 % ja, 45 % nein** | gelesen (Zeitungsbericht, Original-Tabelle zu prüfen) |
| vergleich.org, eigene Umfrage, n = 518, 09.10.2026, **Repräsentativität unklar**. https://www.vergleich.org/stromausfall-vorbereitung/ | Ausstattung | **Batterie-/Kurbelradio 22 %**, Gaskocher 18 %, Powerbank 53 % | gelesen, nur Tendenz |
| CIS Spanien 2025 (Abschnitt 1.5) | Batterieradio | 49,6 % | gelesen, anderes Land |

**Nicht gefunden:** eine aktuelle repräsentative deutsche Zahl für den **vollständigen** BBK-Vorrat (10 Tage Essen **und** Wasser **und** Radio); Regionalwerte für NRW oder den Rhein-Sieg-Kreis; ein veröffentlichter Bericht der BMBF-Gruppe KontiKat mit Vorratsquoten (Abschlussbericht existiert, Abruf scheiterte, zu prüfen).

### Empfehlung für den Status-quo-Wert

- **Vollständige BBK-Vorsorge (≥ 10 Tage Essen + Wasser + Batterieradio): Standard 10 %, Spanne 5–20 %.** Begründung: Schon beim Essen allein hatten 2013 nur rund 17 % ≥ 10–14 Tage; Wasser und Radio fehlen deutlich häufiger (Radio ca. 20–30 %, Wasser bei rund der Hälfte unzureichend). Das Zusammentreffen aller drei liegt daher sicher unter 17 %. Eine Abhängigkeit (wer vorsorgt, tut es meist ganz) spricht gegen einen sehr kleinen Wert. Die Untergrenze 5 % ist eine Schätzung, kein Messwert.
- **Teilvorsorge (≥ 3 Tage irgendein Vorrat): ca. 50 %** (YouGov 2026). Falls das Modell zwischen „gar nicht“, „teilweise“ und „voll“ unterscheidet, ist das der beste aktuelle Anker für die mittlere Stufe.
- **Batterieradio einzeln: 0,2–0,3** (Modell hat 0,3; passt zur deutschen Tendenz, liegt unter Spanien).
- **Fußnote ersetzen:** „Status quo ca. 10 % (5–20 %), hergeleitet aus NeuENV 2013 (16,6 % mit Lebensmitteln für ca. 2 Wochen, BT-Drs. 20/3009) und YouGov/dpa 01/2026 (51 % mit ≥ 3 Tagen Vorrat); keine aktuelle repräsentative Zahl für den vollständigen BBK-Vorrat.“

### Ist der Wert egal, weil es einen Schieberegler gibt?

Nicht ganz. Der Regler zeigt, **wie stark** Vorsorge wirkt (Rangfolge, Hebel), und dafür ist der Startwert tatsächlich zweitrangig. Aber das **Grundszenario S1** und alle Kennzahlen, die im Report und in der Demo als Ergebnis stehen (Versorgungsverlust, Kipp-Wahrscheinlichkeit), werden beim Status-quo-Wert gerechnet. Ob dort 10 % oder 17 % steht, verschiebt diese Zahlen. Darum: Standard 10 %, und die Spanne 5–20 % im Bericht einmal als Sensitivität zeigen.

---

## 6 Nachtrag 17.12., 22:45 Uhr: Zeitverlauf des Mobilfunkausfalls (Berlin 2025 und 2026)

**Kurzantwort:** Eine amtliche Stundenreihe „Anteil Masten aus“ gibt es für keinen der beiden Ausfälle. Der Senat erhebt dazu keine Daten (Drs. 19/25035), die Netzbetreiber sind nicht berichtspflichtig, und die Bundesregierung hat die Notstromausstattung der Standorte nicht eigens erhoben (BT-Drs. 21/7682). Belegt sind drei Stützpunkte: (1) **Akkupuffer ca. 30 min**, (2) **alle drei Netze fielen gleichzeitig aus**, (3) **nach rund 48 h liefen etwa 70 % der Standorte wieder**, über Notstromaggregate. Die Stunden dazwischen sind eine **Interpolation**.

### Belege

| Quelle | Aussage |
|---|---|
| Abgeordnetenhaus Berlin, **Drs. 19/23917**, Antwort vom 08.10.2025. https://pardok.parlament-berlin.de/starweb/adis/citat/VT/19/SchrAnfr/S19-23917.pdf | Sept. 2025: Störung laut BNetzA **ab 09.09., 05:10 Uhr** beim ersten Anbieter bis **11.09., 20:00 Uhr** beim letzten; **alle drei Netzbetreiber fielen zeitgleich aus**, daher kein nationales Roaming für Notrufe; Batteriepuffer der Zugangsinfrastruktur **„üblicherweise rund 30 Minuten“**; „relevante Standorte“ rechtzeitig mit Notstromgeneratoren versorgt, Nachbarstandorte zur Abdeckung umkonfiguriert; Berliner Mobilfunkzellen haben keine gesonderte Notstromversorgung außer eigenen Akkus. **Keine Zahl ausgefallener Standorte.** |
| Expertenkommission Berlin (2026), *Resilienz in Berlin*, gedruckte S. 13 und 32. https://www.berlin.de/rbmskzl/_assets/aktuelles/expertenbericht_resilienz_final.pdf | „Batteriepuffer von rund 30 Minuten“; Mobilfunk bricht bei längeren Ausfällen flächig zusammen; Festnetz fiel ebenfalls aus (Router); Ziel künftig ≥ 72 h. **Keine Zeitreihe.** |
| inside-digital.de, T. Neuhetzki, **05.01.2026** (Angaben der Netzbetreiber). https://www.inside-digital.de/news/berliner-blackout-so-kaempfen-telekom-vodafone-und-o2-um-die-rueckkehr-ins-netz | Jan. 2026, Ausfall Sa 03.01. kurz nach 6 Uhr. **Telekom:** 29 Standorte betroffen, **19 von 29 wieder in Betrieb** „mehr als 48 Stunden“ nach dem Anschlag. **Vodafone:** 39 Standorte und 3 Netzknoten ohne Netzstrom; Aggregate und Umschwenken von Nachbarstandorten **schon am Samstagmorgen**; **29 von 39 wieder on air**; 3 Standorte ohne Möglichkeit für Notstrom; Montagmorgen noch 12 Stationen aus. **O2:** 18 Standorte betroffen, Aggregate wo Zugang/Platz; Teile über Nachbarstandorte mit redundanter Einspeisung versorgt; keine Restzahl. |
| Drs. 19/24951 (Abschnitt 1.3) | Netz-Wiederversorgung: Nacht 3./4.01. 7.000 Haushalte; 04.01. mittags 10.000 Haushalte in Lichterfelde; 05.01. 19:30 noch 27.200 Haushalte ohne Strom. Mit dem Netz kehren auch die Masten zurück. |
| DRK Bd. 7 Teil 2, S. 9 (Köpenick 2019) | Netz von Anfang an überlastet; Akkus der Basisstationen **nach wenigen Stunden** leer; Kompensation über Masten im Umfeld. |
| BT-Drs. 21/7504 (Anfrage) und 21/7682 (Antwort der Bundesregierung, 2026) | keine Standortzahlen; Bundesregierung bestätigt die 30 min nicht, hat Notstrom an Standorten nicht erhoben; einheitliche Mindest-Akkukapazität „nur teilweise oder gar nicht“ umsetzbar. |

### Tabelle: Stunde → Anteil Standorte im Ausfallgebiet ohne Betrieb (Jan. 2026, 86 Standorte der drei Netze)

| Stunde nach Ausfall | Anteil aus | Spanne | Beleggrad |
|---|---|---|---|
| 0 | 0 % | – | belegt (Akku übernimmt) |
| 0,5 | ~90 % | 70–100 % | **abgeleitet** aus Akkupuffer ca. 30 min (Drs. 19/23917; Expertenbericht) |
| 1 | ~90 % | 70–100 % | abgeleitet; einzelne Standorte mit längerem Akku (Köpenick 2019: „wenige Stunden“) |
| 2 | ~85 % | 65–100 % | interpoliert; erste Aggregate bei Vodafone „Samstagmorgen“ |
| 4 | ~75 % | 55–95 % | interpoliert |
| 8 | ~65 % | 45–85 % | interpoliert |
| 24 | ~45 % | 30–65 % | interpoliert; Aggregate + erste Netz-Wiederversorgung (7.000 Haushalte in der Nacht, 10.000 am Mittag des 04.01.) |
| ~48 | **~30 %** | 25–35 % | **belegt**: Telekom 10/29 aus (34 %), Vodafone 10/39 aus (26 %), zusammen 20/68 ≈ 29 %; O2 ohne Angabe |
| 96–100 | 0 % | – | belegt (Netz vollständig wieder am 07.01., 14:10) |

**Wichtige Einschränkungen:** (a) Standort aus ≠ Fläche ohne Empfang: Nachbarstandorte außerhalb des Gebiets decken Teile ab, die **Versorgungslücke ist kleiner** als der Anteil ausgefallener Standorte. (b) Die Zahlen gelten für eine Großstadt mit schnell verfügbaren Betreiber-Aggregaten bei einem **örtlich begrenzten** Ausfall. In einem großflächigen Ausfall (Modellszenario) konkurrieren viele Standorte um wenige Aggregate und um Diesel. Dann ist die Erholung langsamer, und die Kurve bleibt länger oben. (c) Für Sept. 2025 gibt es nur Anfang und Ende (05:10 Uhr bis 11.09., 20:00 Uhr), aber keine Anteile.

### Abgleich mit dem Modell

- Modell (Register, Stand Nachtrag 9): **Hälfte nach 1 h, Rest bis auf 10 % nach 8 h**, danach keine Erholung.
- Die Empirie spricht für einen **schnelleren Einbruch** (≈ 90 % nach 30–60 min statt 50 % nach 1 h) und dann für eine **Teil-Erholung durch Aggregate** (≈ 70 % wieder in Betrieb nach 48 h in Berlin). Die Erholung fehlt im Modell.
- **Vorschlag für C:** zwei Varianten. **Großstadt mit Betreiber-Aggregaten** (Tabelle oben) und **großflächig ohne Aggregat-Nachschub** (≈ 90 % aus nach 1 h, Erholung auf höchstens 20–30 % in Betrieb bis 72 h, nur Standorte mit fester Netzersatzanlage). Für Sankt Augustin im großflächigen Szenario ist die zweite Variante plausibler und sollte der Standard sein; die erste ist eine Sensitivität.
