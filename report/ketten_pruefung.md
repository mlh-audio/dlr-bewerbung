# Prüfung der Wirkungsketten (Abhängigkeits- und Fehlerbaum-Analyse)

Stand: 17.12.2026, abm.py in der Fassung von 18:30 Uhr (C arbeitet parallel an Nachtrag 10), `daten/szenario.json` von 18:26 Uhr.
Vorgehen: Code gelesen (`abm.py`, `daten/szenario.json`, `game/szenario.py`, Fragebogen, Stichwortsuche in Karte und Web). Dazu ein eigener Prüflauf ohne Dateiänderung: `simuliere()` für S1, S2 und S7 mit je 5 Seeds (0–4), Skript in `/private/tmp/claude-501/s/921468210746/scratchpad/r3/check.py`. Keine Projektdatei geändert.

Frage: Ist jede Kette vom Auslöser bis zum Verhalten der Agenten und zur Last an den Services im Code umgesetzt, in der richtigen Reihenfolge, ohne Information ohne Kanal und ohne Ressource ohne Quelle, begründet, und überall gleich abgebildet?

**Kurzfassung:** Das Gerüst ist ingenieurmäßig sauber: Netz je Mast und Handy-Akku, Diesel-Kaskade, Warnkanäle mit Netzbedingung, Lautsprecher, Wasser nach Stockwerk, Medikamentenvorrat und akute Fälle sind als Ketten da und kommen aus einer gemeinsamen Datei. Es gibt aber **sieben Brüche, die ein Ingenieur findet**, darunter zwei echte Rechenfehler: Wer in der Apotheke bedient wird, bekommt drei Tage Lebensmittel und Wasser gutgeschrieben, und die Bezahlung wird erst geprüft, nachdem Kapazität und Lager schon verbraucht sind. Die Notruf-Kette endet am Leuchtturm, ohne Rettungsdienst. Die Wärmestube ist ein Durchgangsschalter statt eines Aufenthaltsorts. Bei den Warnkanälen ist das Autoradio der stärkste Einzelkanal, weil es jedem Autobesitzer rund um die Uhr unterstellt wird.

---

## 1 Diagramm: Fehlerbaum vom Stromausfall bis zur Last

```mermaid
flowchart LR
  S[Stromausfall 72 h, ab 6 Uhr] --> HZ[Heizung aus<br/>Umwälzpumpe]
  S --> MA[Mobilfunkmasten<br/>Batterie ~30 min]
  S --> NS[Läden/Apotheken/Tankstellen<br/>Notstrom 8/5/2 %]
  S --> WA[Druckerhöhung<br/>ab 6. Stock]
  S --> KA[Kassen, Geldautomaten]
  S --> FW[KAT-Leuchtturm<br/>Notstrom 100 %, ab h2 besetzt]

  NS --> DI[Diesel 20 h<br/>nur Leuchtturm nachgetankt]
  DI --> KAP[Kapazität Läden/Apotheke sinkt<br/>Tankstellen zu]
  HZ --> TI[Innentemperatur je Haushalt<br/>τ 60–150 h, Ofen 18 °C]
  K2[Kältewelle ab h36] --> TI
  MA --> NETZ[Netz je Agent = Mast an UND Akku > 0]
  AK[Handy-Akku 2–3 %/h<br/>Laden: Auto, Leuchtturm] --> NETZ
  WA --> WV[Leitungswasser weg 5–15 %<br/>→ Wasservorrat]
  KA --> GELD[Zahlen: bar ≥ 40 € oder Karte mit Netz]

  W[Warnung h3] --> KAN{Kanäle}
  NETZ --> KAN
  KAN -->|App, CB, Social: nur mit Netz| EMP[Empfangen]
  KAN -->|Sirene h3, 60 % Hörbereich| EMP
  KAN -->|Batterieradio, Autoradio| EMP
  KAN -->|Nachbarn, Lautsprecher ab h5 tags, Infosuche| EMP
  EMP --> PADM[Beachten/Verstehen<br/>Personeneigenschaft]
  PADM --> REAK[Reaktion MNL<br/>adaptiv, informieren, abwarten, horten, verdrängen]
  EMP --> KENNT[kennt Leuchtturm]

  TI --> BED[Bedrohung PMT, Kältegrad]
  BED --> REAK
  REAK --> RATE[Hazard-Rate loszugehen]
  VOR[Lebensmittel-/Wasservorrat] --> LUE[Versorgungslücke → Notfall p ≥ 0,5]
  WV --> LUE
  AKUT[Akutfall 1 %/Tag, Kinder ×2<br/>Hausapotheke löst 50 %] --> NOT[Notfall, dringend]
  MED[Dauermedikation leer] --> NOT
  LUE --> RATE
  NOT --> RATE
  NACHT[Nacht ×0,15, Dämmerung ×0,6] --> RATE

  RATE --> ZIEL[Zielwahl MNL]
  NETZ -->|kein Netz: Notruf/Arzt persönlich| ZIEL
  KENNT --> ZIEL
  TI -->|Kältegrad| ZIEL
  ZIEL --> E[Einkaufen]
  ZIEL --> A[Apotheke/Arzt]
  ZIEL --> T[Tanken]
  ZIEL --> L[Leuchtturm<br/>Notruf, Info, Wasser, Laden, Wärme]
  ZIEL --> AB[Gebiet verlassen]
  KAP --> E & A & T
  FW --> L
  GELD --> E & A & T
  L -->|K > 1 drei Stunden| KIPP((Kippen))
```

Rot im Sinne eines Fehlerbaums (fehlende oder falsche Verbindungen, Details in Abschnitt 3):
- A → „Lebensmittel und Wasser +3 Tage“ (falsch vorhanden)
- L → Rettungsdienst → Krankenhaus (fehlt)
- L Wärmestube → Innentemperatur/Aufenthaltsdauer (fehlt)
- GELD → vor KAP und Lager prüfen (falsche Reihenfolge)

---

## 2 Tabelle: alle Ketten mit Umsetzung und Abbildung

Legende Status: ✓ umgesetzt und schlüssig · ◐ umgesetzt, mit Bruch · ✗ fehlt. Spalten Spiel/Survey/Web/Karte: ✓ gleich abgebildet · ◐ anders oder teilweise · ✗ fehlt · ? nicht geprüft.

| # | Kette | Code (abm.py) | Status | Begründung in szenario.json | Spiel | Survey | Web | Karte |
|---|---|---|---|---|---|---|---|---|
| K1 | Strom → Heizung aus → Innentemperatur → Kältegrad → Bedrohung, Wärmestube, Abreise, Arzt | Z. 933–940, 1019, 1155–1161 | ✓ | ja, Berliner Bericht zur Heizpumpe | ✓ eigene Kurve aus Datei | ✓ Text aus Datei | ? (kein `t_innen` gefunden) | ✓ |
| K2 | Kältewelle h36 → schnellere Auskühlung | Z. 907, 934 | ✓ | Annahme, begründet | ✓ | ✓ | ? | ✓ |
| K3 | Wärmestube → wieder warm | Bedienung Z. 1336–1345 | ✗ Besuch ändert nichts | – | ◐ Text „es ist warm“ | KW01 erhoben, nicht genutzt | ✗ | ✗ |
| K4 | Strom → Mast (Batterie) → Netz je Gebiet | Z. 827–830, 909–911 | ✓ | ja, Berlin 2026 ~30 min | ✓ eigene Schwelle | ✓ | ✓ | ✓ |
| K5 | Handy-Akku → Netz; Laden im Auto/Leuchtturm | Z. 912–914, 1336 | ◐ Auto lädt dauerhaft | Annahme | ✗ kein Akku | ✗ | ✓ | ✓ |
| K6 | Netz → Warnung über App/CB/Social | Z. 971–974 | ✓ | Annahme Empfangsraten | ◐ nur App/Radio | ✓ Kanäle WK01 | ✓ | ✓ |
| K7 | Batterie-/Kurbelradio → Warnung | Z. 971, 1012 | ◐ Item mischt Autoradio | BBK | ✓ `hat_radio` | ◐ WK01_04 | ✓ | ✓ |
| K8 | Autoradio → Warnung | Z. 975–976 | ◐ zu stark | Annahme | ✗ | ◐ | ? | ? |
| K9 | Sirene (Warnstunde, Hörbereich) → Warnung, kaum Verstehen | Z. 977–980, 899 | ✓ | Annahme 60 % | ✗ | ✓ | ? | ✓ |
| K10 | Lautsprecher/Aushang → Warnung (tags, ab h5) | Z. 997–1005 | ✓ | ja, Berlin 2026 | ✗ | ✗ | ✗ | ✗ |
| K11 | Nachbarn → Warnung (Mundpropaganda) | Z. 991–996 | ✓ | Annahme | ✗ | ✓ | ✓ | ✓ |
| K12 | Infosuche (Radio, Internet, Nachbarn, Aushang, Leuchtturm) → Warnung | Z. 1007–1016, 1068–1078, 1317–1321 | ✓ | Annahme | ✗ | ✓ IQ01 | ✓ | ✓ |
| K13 | Warnung → „kennt Leuchtturm“ → Zielwahl | Z. 846–848, 1105, 1175 | ◐ auch durch Sirene | Annahme | ✗ | IQ01_04 | ✗ | ✗ |
| K14 | Warnung → Aufstockung Leuchtturm nach 6 h | Z. 524–534 | ✓ | Annahme, S6 als Gegenprobe | – | – | ✓ | ✓ |
| K15 | Strom → Notstrom-Anteil → Kapazität Läden/Apotheke/Tankstelle | Z. 475–483, 537–545 | ✓ | ja, mit Quellen | ✓ `p_erfolg` | ✓ Vignette | ✓ | ✓ |
| K16 | Diesel 20 h → Kaskade; Leuchtturm wird nachgetankt | Z. 481–483 | ◐ Quelle des Nachschubs offen | ja (Klinik-Wert) | ✓ | – | ✓ | ✓ |
| K17 | Tankstelle zu → Abreise mit Tankinhalt | Z. 1239–1243 | ✓ | Annahme | ✓ | – | ✓ | ✓ |
| K18 | Strom → Wasserdruck → Wasservorrat → Lücke → Leuchtturm | Z. 834–840, 917, 943–944, 1164 | ✓ | ja, Berlin 2026 | ✓ | ✓ MA12, Wasser | ✓ | ✓ |
| K19 | Wasser bekommt man wo? | Z. 1341 | ✗ jede Bedienung gibt Wasser | – | ✓ nur Leuchtturm | – | ? | ? |
| K20 | Kasse/Geldautomat → Bargeld; Karte nur mit Netz | Z. 1325–1335 | ◐ Reihenfolge, Netzanteil global, Bargeld verbraucht sich nicht | ja | ✓ verbraucht Bargeld | ✓ VO02 | ✓ | ✓ |
| K21 | Akutfall (Kind krank, Sturz) → Hausapotheke → Arzt/Apotheke oder Notruf | Z. 1097–1101, 1172–1177, 1337–1339 | ◐ siehe B3, B4, B7 | Annahme 1 %/Tag | ◐ feste Stunde 18/36 | ◐ nur KA01/KN01, ungenutzt | ✗ | ✗ |
| K22 | Dauermedikation → Vorrat leer → Apotheke | Z. 845, 1102–1104, 1340 | ◐ Survey ja/nein, Modell Tage | Annahme | ✓ | ◐ VO04 | ✗ | ✗ |
| K23 | Medizinisches Gerät → Akku 8 h → Leuchtturm | Z. 1116, 1171 | ◐ kein Gerätezustand | Annahme | ✗ | ✓ | ? | ? |
| K24 | Kühlpflichtige Medikamente → Kühlkette | – | ✗ erhoben, nicht genutzt | – | ✗ | ✓ | ✗ | ✗ |
| K25 | Netz weg → Notruf nur am Leuchtturm | Z. 1163, 1173 | ◐ Kette endet dort | Mechanismus Stadt Köln (prüfen) | ✓ | KN01, ungenutzt | ✗ | ◐ |
| K26 | Notruf → Rettungsdienst → Krankenhaus | – | ✗ | – | ◐ „Sanitäter“ | – | ✗ | ✗ |
| K27 | Netz weg → Arzt persönlich | Z. 1166 | ✓ | Annahme | – | KA01, ungenutzt | ✓ | ✓ |
| K28 | Nacht/Dunkelheit → weniger Wege, auch im Notfall | Z. 1124–1129 | ◐ gilt auch für Akutfälle | Annahme | ✓ Öffnungszeiten | – | ? | ? |
| K29 | Öffnungszeiten, Notdienst nur für Dringende | Z. 512–521, 1222–1228, 1269–1277 | ✓ | Notdienstpflicht belegt | ✓ | – | ✓ | ✓ |
| K30 | Lager → ausverkauft → spricht sich herum | Z. 1280–1311, 1180 | ◐ Lager vor Bezahlung | kalibriert (alt) | ✗ | ✓ Umweltreiz | ✓ | ✓ |
| K31 | Umweltreiz (Läden zu) → Reaktion, Rate | Z. 958–962 | ◐ ab h1 dauerhaft 1 | Vignette | ✓ | ✓ | ✓ | ✓ |
| K32 | Nachbarn los → Herdeneffekt (Rückkopplung) | Z. 950–954 | ✓ | geschätzt | ✓ | ✓ | ✓ | ✓ |
| K33 | Abreise nur mit Auto/Bus, nicht bei Pflege | Z. 1196–1199 | ◐ Bus im Blackout | Annahme | ✓ | ✓ | ✓ | ✓ |
| K34 | Leuchtturm-Überlast → Kippen | Z. 1425–1456 | ✓ | Kapazität hergeleitet | – | – | ✓ | ✓ |

---

## 3 Brüche, nach Priorität

**P1** = Rechen- oder Logikfehler, der Ergebnisse verschiebt und einem Ingenieur auffällt. **P2** = Kette unvollständig oder unbelegt verkürzt. **P3** = Feinschliff, Doku.

### P1

**B1 Apotheke (und Tankstelle) füllen Lebensmittel und Wasser auf.** `abm.py` Z. 1341–1342: `wasser[bleibt] += 3 Tage` und `vorrat[bleibt & (ziel != Leuchtturm)] += 3 Tage`. `bleibt` sind alle Bedienten, also auch Apotheke/Arzt und Tankstelle. Im Prüflauf S1 sind das je Lauf rund **483 Apotheken-Bedienungen gegen 645 Einkäufe**: Fast die Hälfte der „Versorgung mit Lebensmitteln“ kommt rechnerisch aus der Apotheke. Das verfälscht Versorgungsgrad, Versorgungslücke und die Nachfrage am Supermarkt. Fix: Lebensmittel nur bei `einkaufen` (und Notverpflegung am Leuchtturm), Wasser nur bei `einkaufen` und Leuchtturm; Apotheke liefert Medikamente und löst den Akutfall, sonst nichts. **C.**

**B2 Bezahlt wird erst nach der Bedienung.** Kapazität und Lager werden in Z. 1282–1284 verbraucht, die Bezahlprüfung kommt erst in Z. 1328–1335. Wer nicht zahlen kann (S1: rund 224 Fälle je Lauf), hat trotzdem einen Platz an der Kasse belegt und Ware aus dem Lager genommen, die danach fehlt. Physikalisch heißt das: Ware verschwindet. Fix: Zahlungsfähigkeit vor der Bedienung würfeln; wer nicht zahlen kann, belegt höchstens Kassenzeit, aber kein Lager. **C.**

**B3 Der Arzt kostet Bargeld.** `apotheke_arzt` ist ein gemeinsamer Service, und der Akutfall gilt nur als versorgt, wenn bezahlt wurde (Z. 1339 nutzt `bleibt` nach dem Geldabzug). Ein krankes Kind bleibt also unversorgt, wenn die Eltern kein Bargeld haben. Für die Praxis (Versichertenkarte) ist das falsch, für rezeptfreie Mittel in der Apotheke richtig. Fix: Akutfall und Rezept ohne Zahlungsprüfung lösen, nur rezeptfreie Käufe kosten Geld; mittelfristig Apotheke und Praxis trennen. **C.**

**B4 Die Notruf-Kette endet am Leuchtturm.** Ein Akutfall gilt als erledigt, sobald jemand am Leuchtturm bedient wurde (Z. 1339). Ein Notruf ist aber nur die Meldung: Danach braucht es einen Rettungswagen, ggf. ein Krankenhaus. Beides hat im Ausfall eine Kapazität (Fahrzeuge, Notaufnahme mit Notstrom). Außerdem gibt es keinen Weg „mit Netz zu Hause 112 wählen, Rettungsdienst kommt“: Auch mit Netz muss der Agent persönlich zu Arzt oder Leuchtturm. Fix: Zustand „Notruf abgesetzt“ → Rettungsdienst als eigener Service mit Kapazität (z. B. Fahrzeuge je 10.000 Ew. als Annahme, Quelle Rettungsdienstbedarfsplan Rhein-Sieg-Kreis **prüfen**) → Akutfall gelöst nach Fahrzeit. Mit Netz: Notruf von zu Hause. Ingenieurdetail: Ein 112-Anruf funktioniert über jedes verfügbare Mobilfunknetz, auch das eines anderen Betreibers; das 10×10-Mastmodell kennt nur ein Netz und unterschätzt deshalb die Notruf-Erreichbarkeit (zu prüfen: Notruf über Fremdnetz in Deutschland). **C**, Text im Spiel **A**.

**B5 Die Wärmestube ist ein Durchgang.** Wer am Leuchtturm ist, wird eine Stunde lang „bedient“ und geht heim. Die Innentemperatur ändert sich nicht, der Kältegrad bleibt, und der Agent kommt nach der Ruhezeit wieder. Eine Wärmestube ist aber ein **Bestand**: Menschen bleiben Stunden, belegen Plätze, und ältere oder pflegebedürftige Personen bleiben ggf. über Nacht (Notunterkunft). Das ändert die Last am Leuchtturm grundlegend, und der Leuchtturm ist die Kipp-Stelle. Fix: Aufenthalt als eigener Zustand mit Dauer (z. B. 4–8 h, Annahme) und Platzzahl als zweite Kapazität neben den Anliegen pro Stunde. **C.**

**B6 Das Autoradio ist der stärkste Warnkanal, und das Auto lädt dauerhaft das Handy.** Jeder Autobesitzer (74 %) empfängt mit 30 % pro Stunde über das Autoradio, rund um die Uhr (Z. 975–976). Im Prüflauf S1 ist „Radio“ der häufigste erste Kanal (19 %), vor dem Batterieradio (11 %). Das setzt voraus, dass drei Viertel der Bevölkerung regelmäßig im Auto sitzen und Radio hören. Gleichzeitig halbiert ein Auto den Akkuverbrauch des Handys für alle 72 h (Z. 913). Dazu kommt ein Messproblem: Das Survey-Item WK01_04 fragt „Radio ohne Steckdose (Batterie, Kurbel, Solar, **Autoradio**)“, das Modell zählt dieselbe Person dann als Batterieradio **und** über das Auto. Für Marvins Frage („nur wer ein Kurbelradio hat, bekommt Infos“) ist das der entscheidende Punkt: Die Kette ist da, aber das Auto weicht sie auf. Fix: WK01_04 trennen (Batterie/Kurbel/Solar vs. Autoradio); Autoradio-Empfang nur in Stunden, in denen der Agent unterwegs ist oder bewusst ins Auto geht (z. B. 0,05/h, Annahme); Laden im Auto nur bei Fahrten. **C, Methodik-Thread.**

**B7 Nachts wartet auch ein krankes Kind bis zum Morgen.** Der Nachtfaktor 0,15 gilt für alle, ausdrücklich auch im Notfall (Z. 1124–1126). Für Lebensmittel ist das plausibel, für Akutfälle nicht: Fieber beim Kleinkind oder ein Sturz führen nachts eher zum Notruf. Im Prüflauf sind am Ende von S1 rund 11 Akutfälle offen, in S2 16. Fix: Nachtfaktor nicht auf `akut` anwenden (oder deutlich schwächer), dann greift der Notdienst bzw. die Notruf-Kette aus B4. **C.**

### P2

**B8 Kartenzahlung nutzt den Netzanteil der ganzen Stadt und geht auch im dunklen Laden.** `karte = rng < p_netz` (Z. 1329) zieht mit dem globalen Anteil statt mit dem Mast am Laden. Und die Kasse eines Ladens ohne Notstrom (Barverkauf an der Tür, `rest_ohne_strom`) kann gar keine Karte lesen. Fix: Karte nur bei Notstrom-Standorten mit laufendem Diesel und funktionierendem Mast am Standort; im Rest-Betrieb nur bar. **C.**

**B9 Bargeld verbraucht sich nicht.** Im ABM ist `hat_bargeld` fest; wer 40 € hat, zahlt beliebig oft. Im Spiel wird Bargeld abgezogen. Bei 2–3 Gängen in 72 h reichen 40 € nicht. Fix: Bargeld in Euro als Zustand, je Einkauf abziehen (wie im Spiel). **C.**

**B10 Medizinisches Gerät ohne Gerätezustand.** Nach 8 h ist `geraet_not` für immer wahr; Laden am Leuchtturm ändert daran nichts, der Agent kommt immer wieder. Lebenserhaltende Geräte (Heimbeatmung, Sauerstoffkonzentrator) brauchen im echten Ausfall eher Evakuierung in eine Klinik oder Einrichtung mit Strom. Fix: Geräteakku als Zustand (Laden setzt zurück), plus Pfad „Evakuierung/Klinik“ für einen Teil (Annahme). **C.**

**B11 Kühlpflichtige Medikamente sind erhoben, aber ohne Wirkung.** `medikamente_kuehl` (15 % der Medikamentennutzer) steht in `personen_skalen.csv` und in 02, im ABM fehlt die Kette Kühlschrank aus → Medikament nach x h unbrauchbar → Apotheke. Im Winter hilft der Balkon, bei Frost droht Einfrieren. Fix: Kette ergänzen oder das Item als „für spätere Version“ kennzeichnen. **C, E.**

**B12 Die Sirene verrät, wo der Leuchtturm ist.** `kennt_anlauf |= empfangen` (Z. 1105) gilt für jeden Kanal, auch die Sirene, die nur einen Ton sendet. Fix: nur Textkanäle (App, CB, Radio, Lautsprecher, Aushang, Info) und Nachbarn setzen `kennt_anlauf`. **C.**

**B13 Umweltreiz ist ab Stunde 1 dauerhaft an.** Weil der Strom-Faktor des Supermarkts von Anfang an unter 0,5 liegt, ist `umwelt = 1` für alle ab 7 Uhr, auch für Menschen, die noch nicht draußen waren und kein Netz haben. Das ist eine Information ohne Kanal, und der Reiz trägt keine Dynamik mehr. Fix: Umweltreiz je Agent erst, wenn er selbst unterwegs war, Nachbarn es erzählen oder Radio/Warnung es meldet. **C.**

**B14 Survey-Fragen erhoben, Modell nutzt feste Zahlen.** KN01 (wohin für einen Notruf), KA01 (Rezept/ärztlicher Rat ohne Netz) und KW01 (was tun, wenn die Wohnung auskühlt) sind genau die Ketten B4, B5 und K27, werden aber weder in `01_survey_simulieren.py` simuliert noch in 02 geschätzt. Im ABM stehen dafür gesetzte Boni (`netz_anlaufstelle_bonus`, `netz_arzt_bonus`, `kaelte_waerme_bonus`). Ein Gutachter fragt: Warum fragt ihr es, wenn ihr es nicht nutzt? Fix: Antwortanteile simulieren und als Verteilung ins ABM (z. B. Anteil „wüsste nicht, wohin“ = kennt_anlauf), sonst im Report als „für Kalibrierung mit echten Daten“ ausweisen. **C, Methodik-Thread, E.**

**B15 Medikamentenvorrat: Survey ja/nein, Modell Tage.** VO04 fragt „Vorrat für mindestens 7 Tage? ja/nein“, das ABM rechnet mit Tagen (synthetisch Gamma-verteilt, Mittel bei Nutzern rund 8,6 Tage). Mit echten Daten fehlt die Umrechnung. Fix: VO04 in Tagesklassen fragen (unter 3 / 3–6 / 7+), oder im ABM ja → 7–14 Tage, nein → 0–6 Tage als dokumentierte Annahme. **Methodik-Thread, C.**

**B16 Akute Ereignisse ohne Datengrundlage im Survey.** Die Rate 1 %/Person/Tag und der Faktor 2 für Kinder sind gesetzt (begründet als Annahme), die Reaktion auf einen Akutfall wird nur über KA01/KN01 indirekt gefragt. Das Spiel setzt das Ereignis auf feste Stunden (18, 36). Fix: eine kurze Akut-Vignette („Ihr Kind bekommt in der Nacht hohes Fieber. Kein Netz. Was tun Sie?“) mit denselben Antwortkategorien wie KN01; Spiel und ABM nutzen dieselbe Ereignisdefinition. **Methodik-Thread, A, C.**

**B17 Bus als Abreiseweg.** `bus` erlaubt die Abreise (Z. 1198). Straßenbahn und S-Bahn fahren ohne Strom nicht, Busse nur, wenn das Depot Diesel tanken kann (Zapfsäulen brauchen Strom), und Ampeln sind aus. Fix: Bus nur nach angekündigtem Shuttle- oder Evakuierungsverkehr; sonst nur Auto oder Abholung durch Verwandte. **C.**

**B18 Web und Karte kennen die neuen Ketten nicht.** Stichwortsuche in `web/index.html` und `st_augustin/02_simulation_raeumlich.py`: keine Akutfälle, kein Lautsprecher, keine Besetzungszeit des Leuchtturms, kein Dunkelheitsfaktor, kein Medikamentenvorrat, kein „kennt Leuchtturm“. Beide sind laut Koordinator angehalten; vor dem Nachziehen sollten B1–B7 im ABM behoben sein, damit nicht Fehler kopiert werden. Langfristig: Karte ruft den Agentenschritt aus `abm.py` auf, statt ihn nachzubauen. **B, F.**

### P3

**B19 Ressourcen mit offener Quelle.** Diesel-Nachschub für den Leuchtturm ist unbegrenzt (woher, wer fährt, wo wird getankt, wenn Tankstellen keinen Strom haben?). Holz für den Ofen ist unbegrenzt. Lager ohne Nachlieferung ist begründet. Fix: im Annahmen-Register als „Nachschub durch BOS-Tankstelle/Kreis, angenommen gesichert“ ausweisen. **C, E.**

**B20 Diesel-Reichweite aus einer Klinik auf Läden übertragen.** 20 h stammen aus einer Klinik mit 1.800 l. Supermärkte mit Notstrom versorgen meist nur Kassen und Licht, die Reichweite kann deutlich anders sein. Fix: als Übertragung kennzeichnen, Sensitivität 10–48 h. **C, E.**

**B21 Laden in einer Stunde voll.** Am Leuchtturm springt der Akku in einer Stunde auf 100 %. Realistisch 1–2 h und begrenzte Steckplätze. Klein, aber ein Ingenieur sieht es. **C.**

**B22 Spiel und ABM unterscheiden sich gewollt.** Spiel: Erfolg über `p_erfolg` mit Geschäften in Reichweite statt Kapazität; Warnung nur über App oder Radio (keine Sirene, Lautsprecher, Nachbarn); Akutfall zu fester Stunde; eigenes Netz statt Netzanteil. Das ist als Messinstrument vertretbar, sollte aber im Report als bewusste Vereinfachung stehen. **A, E.**

---

## 4 Was schon gut und schlüssig ist (für das Gespräch)

- **Kein Kanal, keine Information** gilt für die offiziellen Warnungen: App, Cell Broadcast und soziale Medien brauchen Mast **und** Akku, die Sirene nur in der Warnstunde und im Hörbereich, der Lautsprecher nur tags und mit Vorlauf. Im Prüflauf S1 waren zur Warnstunde (h3) nur noch 19 % der Agenten mit Netz versorgt; App und CB sind deshalb zusammen nur bei 12 % der erste Kanal. Mit BBK-Vorsorge (S7, Batterieradio für alle) wird das Batterieradio mit 43 % zum wichtigsten Kanal und alle sind nach 12 h gewarnt. Das ist genau die Kette, nach der Marvin gefragt hat.
- **Kaskaden** sind zeitlich richtig geordnet: Mast nach ~30 min, Akku nach 10–50 h, Diesel nach 20 h, Wasser im 6. Stock ab 24 h, Leuchtturm erst ab h2 besetzt, Verstärkung 6 h nach der Warnung.
- **Medikamente:** Wer Dauermedikamente hat, verbraucht den Vorrat und muss zur Apotheke; im Prüflauf S1 sind am Ende rund 106 Personen (4 %) ohne Medikamente, in S7 keine.
- **Akutfälle:** Kinderhaushalte doppelt so oft, Hausapotheke löst die Hälfte, ohne Netz führt der Weg zum Leuchtturm. Das deckt Marvins Beispiel „Kind krank, keine Medikamente zu Hause“ im Grundsatz ab, mit den Brüchen B3, B4 und B7.
- **Jede Zahl** steht mit Typ (Literatur, Annahme, kalibriert) und Quelle in `daten/szenario.json`.

---

## 5 Empfohlene Reihenfolge für C

1. B1, B2, B3 (reine Rechenfehler, kleine Eingriffe in Z. 1325–1345).
2. B7, B12, B13 (Bedingungen anpassen).
3. B6 (Kanal Autoradio und Laden im Auto), mit dem Methodik-Thread zur Trennung von WK01_04.
4. B4 und B5 (neue Zustände: Notruf → Rettungsdienst, Aufenthalt in der Wärmestube). Das ist der größte Umbau und verändert die Last am Leuchtturm, also die Kipppunkte.
5. Danach Kipppunkte neu rechnen, erst dann Web und Karte nachziehen (B18).

## 6 Kurze Antwort an Marvin

Die Ketten zum Informationsfluss sind drin und funktionieren: Ohne Netz und Akku kommt keine App-Warnung an, Sirene und Lautsprecher haben ihre eigenen Grenzen, und mit BBK-Vorsorge wird das Batterieradio zum wichtigsten Weg. Auch das kranke Kind ohne Hausapotheke ist als Kette angelegt. Ein Ingenieur würde aber sieben Stellen finden, darunter zwei Rechenfehler (Apotheke liefert Lebensmittel, Bezahlung nach dem Lagerabgang), die fehlende Rettungsdienst-Kette nach dem Notruf, die Wärmestube als Durchgang und ein zu starkes Autoradio. Die Liste ist so sortiert, dass C sie direkt abarbeiten kann.
