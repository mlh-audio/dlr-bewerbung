# Review 3: Logik- und Realismus-Check (17.12.2026)

Prüfauftrag: Wie stellen Spiel und Survey Temperatur und Kälte dar, passt das zur neuen Innentemperatur-Logik von Paket C? Ist ein Mobilfunkausfall nach 8 h realistisch? Welche weiteren logischen Brüche gibt es zwischen Survey, Spiel, ABM, Karte und Web-Demo, und welche physischen oder technischen Abhängigkeiten fehlen?

Vorgehen: Nur gelesen, keine Projektdatei geändert, kein Projektskript ausgeführt. Stand der Dateien: 17.12.2026 nachmittags (abm.py nach Cs Änderung von 17:04). Paketkürzel: A Spiel, B Web, C Modell/Auswertung, M Methodik-Thread (Survey), E Doku, F Karte, G 08/Bayes.

Schwere: **S1** = sachlich falsch oder widersprüchlich, fällt einer Fachperson sofort auf. **S2** = deutliche Lücke, schwächt die Aussagekraft. **S3** = Kleinigkeit, Kosmetik, Doku.

---

## Teil 1: Temperatur und Kälte

### Was die vier Teile heute sagen

| Teil | Startzeit | Außentemperatur Grundszenario | Kältewelle | Innenraum |
|---|---|---|---|---|
| Survey Kernvignette (`survey/fragebogen.md`, `survey/sosci_fragen.py` Z. 96–97, `sosci_projekt.xml`) | Werktag Januar, **7 Uhr** | „milder Wintertag um **5 °C**“ | Compound-Block K: „**Seit zwei Tagen** herrscht strenger Frost bis **−12 °C**“ | „die Wohnung kühlt langsam aus“, aber Anweisung „Umstände bleiben in den drei Tagen so“ |
| Spiel (`game/szenario.py`, `game/spiel.py`) | Dienstag Januar, **17 Uhr** | keine Anzeige; Radio h9 „nachts bis **−4 °C**“ | ab h36, 50 % der Läufe, Radio „Strenger Frost bis **−12 °C**“, Anzeige „draußen −12 °C“ | eigene Kurve: 20 °C → 8 °C (Halbwertszeit ~30 h), Kälte → 4 °C (~15 h); Holzofen 17 bzw. 15 °C |
| ABM (`abm.py`), Plan von C | **7 Uhr** (Ausfall 6 Uhr) | geplant 3 °C | geplant −8 °C ab h36 | geplant Abkühlkurve, Altbau schneller, Heizen ohne Strom ~18 °C |
| Kipppunkte, Karte, Web (`05`, `st_augustin/02_…`, `web/vergleich.py`) | 7 Uhr | keine Temperatur, nur Schalter `kaelte_ab=36` | Multiplikatoren (`kaelte_verbrauch` 1,25, `kaelte_schwere` 0,5 usw.) | keine |

### Befunde

**T1 (S1) Drei verschiedene Kältewellen.** Survey −12 °C „seit zwei Tagen“ (Frost liegt *vor* dem Ausfall), Spiel −12 °C *ab Stunde 36*, C plant −8 °C ab h36. Die Survey-Antworten zur Kältewelle messen damit eine andere Lage als die, in der das ABM sie verwendet: Wer schon zwei Tage Frost hatte, hat die Wohnung bei Ausfallbeginn noch warm, aber hat ggf. schon eingekauft und weiß um die Lage. Fix: eine gemeinsame Szenario-Definition (siehe T6); im Survey „Ab dem zweiten Tag setzt strenger Frost ein (nachts bis −8 °C)“, oder ABM und Spiel ziehen den Frost auf h0 vor. Wichtig ist nur, dass alle dasselbe sagen. **M, A, C.**

**T2 (S1) Grundszenario-Temperatur uneinheitlich.** Survey 5 °C, Spiel −4 °C nachts (und sonst keine Angabe), C plant 3 °C. 5 °C ist für Januar im Rheinland eher mild, 3 °C mit Nachtfrost um 0 °C passt gut zum Klima in Sankt Augustin (Werte als Größenordnung, DWD-Klimamittel Bonn **zu prüfen**). Fix: Ein Wert, z. B. „tagsüber um 3 °C, nachts um 0 °C“, in Survey-Text, Spiel-Radio und ABM. **M, A, C.**

**T3 (S1) Survey-Anweisung widerspricht der Abkühlung.** „Gehen Sie davon aus, dass die beschriebenen Umstände in den drei Tagen so bleiben“ heißt für Befragte: Innen bleibt es, wie es ist. Das ABM lässt die Wohnung aber auskühlen und koppelt Kälte an Abreise und Wärmestube. Ohne Zeitverlauf im Text können die Survey-Daten den Kälteeffekt nicht stützen. Fix: Zeitverlauf in die Vignette schreiben, etwa „Am ersten Abend sind es in der Wohnung noch etwa 17 °C, am zweiten Tag um 12 °C, am dritten Tag unter 10 °C“ (Zahlen aus Cs Kurve übernehmen), oder pro Messzeitpunkt (Tag 1/2/3) die Innentemperatur nennen, falls der Survey Zeitpunkte abfragt. **M** (Zahlen von **C**).

**T4 (S2) Spiel zeigt die Außentemperatur nur in der Kältewelle.** `spiel.py` blendet „draußen −12 °C“ nur ein, wenn die Kältewelle läuft; im Grundszenario sieht man nur den Innenbalken, nirgends die Außenkälte. Das Raureif-Symbol gibt es ebenfalls nur bei Kälte. Fix: Außentemperatur immer anzeigen (Thermometer am Fenster mit Wert), Grundszenario dezent (kalter Blauton, Atemhauch der Figur draußen), Kältewelle deutlich (Raureif, Eiszapfen, Schnee, beschlagenes Fenster). Innen- und Außenwert nebeneinander, Innenwert farbig ab 16/12/10 °C. **A.**

**T5 (S2) Spielkurve weicht von Cs geplanter Kurve ab.** Spiel: Zielwert 8 °C (4 °C bei Kälte), Holzofen 17 °C; C plant „Heizen ohne Strom ~18 °C“, Altbau schneller. Das Spiel kennt keinen Gebäudetyp. Fix: Spiel liest die Kurvenparameter aus derselben Datei wie das ABM; Gebäudetyp als Zufallsbedingung im Spiel (Neubau/Altbau), damit die Game-Logs den Altbau-Effekt überhaupt messen können. **A, C.**

**T6 (S2) Keine gemeinsame Szenariodefinition.** Startzeit (Survey 7 Uhr, ABM Ausfall 6 Uhr/Stunde 1 = 7 Uhr, Spiel 17 Uhr), Temperaturen, Netzausfall, Warnzeitpunkt und Kältebeginn stehen in mindestens sechs Dateien als eigene Konstanten. Fix: `daten/szenario.json` (oder Abschnitt in `parameter.json`) mit `start_uhr`, `aussen_temp_tag/nacht`, `kaelte_ab`, `kaelte_temp`, `netz_ausfall_kurve`, `warnung_ab`; Spiel, ABM, 05, Karte, Web und `sosci_fragen.py` lesen daraus; ein kleiner Prüfschritt im Gesamtlauf vergleicht die Survey-Texte mit den Werten. **C** (Datei), danach **A, B, F, M**. Die Spielstartzeit 17 Uhr ist inhaltlich gut begründbar (Abend, Dunkelheit), dann aber im Report als bewusste Abweichung nennen oder Survey und ABM auf 17 Uhr ziehen. **E.**

**T7 (S3) Dunkelheit im Januar.** ABM-Nacht 22–7 Uhr mit Faktor 0,15. Im Januar ist es in Sankt Augustin etwa von 16:45 bis 8:15 Uhr dunkel (Sonnenzeiten **zu prüfen**). Ohne Straßenbeleuchtung ist das für Wege relevant. Fix: Dunkelheit (17–8 Uhr) als eigener, schwächerer Dämpfer zusätzlich zur Schlafenszeit. **C.**

---

## Teil 2: Ist der Mobilfunkausfall nach 8 Stunden realistisch?

### Was die Quellen sagen

- **TAB-Bericht** (Petermann et al., Bundestag-Drucksache 17/5672, 2011; [PDF Bundestag](https://dserver.bundestag.de/btd/17/056/1705672.pdf), [ITAS](https://www.itas.kit.edu/pub/v/2011/peua11a.pdf)): Basisstationen haben meist nur eine Batterie-USV, die je nach Betreiber und Standort von unter einer Stunde bis zu einigen Stunden reicht; wichtige Knoten und das Kernnetz sind länger gepuffert. Genaue Zahlen (in Sekundärquellen „bis ~8 h“, „O2/E-Plus ~2 h“) **im Original zu prüfen**.
- **Brandenburg, Rahmenempfehlungen Stromausfall** ([PDF](https://media.frag-den-staat.de/files/foi/382980/RahmenempfehlungenStromausfall.pdf)): kleinere Stationen 6–18 h genannt, Zielwert 72 h für wichtige Standorte.
- **Berlin-Köpenick, Februar 2019** (31 h, rund 30.000 Haushalte): Mobilfunk fiel kurz nach Beginn großflächig aus, Notruf betroffen; Vodafone stellte eine Grundversorgung mit mobilen Aggregaten her ([DRK-Schriftenreihe Bd. 7 Teil 2](https://www.drk.de/fileadmin/user_upload/Forschung/schriftenreihe/Band_7/Schriftenreihe_Band7_Teil2.pdf), [Tagesspiegel](https://www.tagesspiegel.de/berlin/blackout-koepenick-der-groesste-und-laengste-stromausfall-in-berlin-seit-jahrzehnten/24019418.html), [inside-digital](https://www.inside-digital.de/news/berliner-blackout-so-kaempfen-telekom-vodafone-und-o2-um-die-rueckkehr-ins-netz/amp)).
- **Berlin-Südwest, Januar 2026** (Brandanschlag, über 40.000 Haushalte, mehrere Tage): Die Expertenkommission des Senats stellte fest, dass die Masten etwa **30 Minuten** Batteriepuffer hatten; 86 Masten betroffen. Empfehlung: mindestens 72 h Notstrom, für die wichtigsten Standorte 168 h ([Berlin.de Pressemitteilung](https://www.berlin.de/rbmskzl/aktuelles/pressemitteilungen/2026/pressemitteilung.1689813.php), [ZfK](https://www.zfk.de/digitalisierung/breitband/mobilfunk-stromausfall-72-stunden-puffer-berlin), [Tagesspiegel](https://www.tagesspiegel.de/berlin/expertenbericht-zum-blackout-berlin-steht-blank-da--und-ist-nicht-krisenfest-15806926.html), [berlinecho](https://berlinecho.de/mobilfunk-notstrom-berlin-stromausfall/)).
- **Bundestag 2026** (Drucksachen [21/7504](https://dserver.bundestag.de/btd/21/075/2107504.pdf), [21/7682](https://dserver.bundestag.de/btd/21/076/2107682.pdf)): keine gesetzliche Mindestpufferzeit; viele Standorte nur rund 30 min. Die **BNetzA** schlägt ein „Rumpfnetz“ ausgewählter, mit USV und Aggregaten gehärteter Standorte vor ([it-administrator](https://www.it-administrator.de/mobilfunk-bnetza-blackout-strategiepapier-notnetz), [WinFuture](https://winfuture.de/news,162979.html)). Behördenfunk (BOS-Digitalfunk) ist getrennt und länger gehärtet ([BDBOS](https://www.bdbos.bund.de/DE/Aufgaben/DigitalfunkBOS/Krisenfestigkeit/krisenfestigkeit_node.html)), hilft der Bevölkerung aber nicht direkt.
- Ahrtal 2021: nicht gesondert recherchiert; dort fiel der Mobilfunk großteils durch physische Zerstörung aus, für einen reinen Stromausfall ist es daher nur bedingt vergleichbar.

### Bewertung

**8 h ist zu optimistisch als Zeitpunkt für „Netz weg“.** Realistisch ist ein **gestufter** Ausfall:

| Zeit nach Stromausfall | Anteil funktionierender Standorte (Vorschlag, Annahme) | Begründung |
|---|---|---|
| 0–0,5 h | ~100 %, aber starke Überlast | alle telefonieren gleichzeitig |
| 0,5–2 h | 40–60 % | viele Standorte nur ~30 min bis 2 h Batterie (Berlin 2026, TAB) |
| 2–8 h | 15–30 % | längere Batterien, einzelne Ersatzaggregate |
| > 8 h | 5–15 % (Rumpfnetz, mobile Aggregate) | wenige gehärtete Standorte, Treibstoffnachschub nötig |

Zusätzlich gilt: Die Netze sind nicht nur Funkmasten. Festnetz/DSL-Router zu Hause fallen sofort aus (keine eigene Stromversorgung), Kernnetz und Vermittlung halten länger. Endgeräte halten ohne Laden 1–2 Tage, mit Taschenlampen- und Radio-Nutzung weniger.

Die Zahlen in der Tabelle sind eine begründete Annahme, keine Messung, und gehören so in den Report. Für das Projekt ist der wichtigere Punkt, dass das **Grundszenario derzeit 72 h Netz hat** (`netzausfall_ab=None`). Das widerspricht allen Quellen deutlich stärker als die 8 h.

### Befunde und Fixes

**N1 (S1) Grundszenario ohne Netzausfall.** `abm.py` (`netzausfall_ab=None`), `web/index.html` (`netzausfall_ab: null`), Survey-Kernvignette („Handynetz funktioniert noch, ist aber oft überlastet“ plus „Umstände bleiben so“). Bei 72 h Stromausfall ist ein durchgehend funktionierendes Netz nicht plausibel. Fix: Netzverfügbarkeit als Kurve in jedem Szenario (Tabelle oben); das bisherige Szenario „+Mobilfunk“ wird zu „Mobilfunk fällt *sofort* vollständig aus“ oder „Rumpfnetz fällt aus“, der Vergleich bleibt also möglich. **C**, danach **B, F, G** (Bayes-Netz und 09 hängen an der Warnkette), Survey-Text **M**.

**N2 (S2) Harte Stufe statt Kurve.** Ein Zeitpunkt (8 h) erzeugt einen künstlichen Sprung in der Warnreichweite. Die Karte (`st_augustin/02_simulation_raeumlich.py`) staffelt schon ±4 h je 1-km-Zelle, das ist die richtige Idee. Fix: Netzverfügbarkeit je Zelle oder Agent als Wahrscheinlichkeit `p_netz(t)`; Kipppunkte (05) neu rechnen. **C, F.**

**N3 (S2) Endgeräte-Akkus.** Der App-Empfang (0,9 pro Stunde über 72 h) setzt geladene Telefone voraus. Fix: Handy-Akku je Agent (Start 30–100 %, Verbrauch höher bei Suche nach Netz), Laden nur an Anlaufstelle, im Auto oder mit Powerbank. **C.**

**N4 (S2) Survey Compound-Vignette Netz.** „Seit gestern Abend funktioniert auch das Handynetz nicht mehr“ bei Ausfallbeginn 7 Uhr heißt rund 12 h (oder das Netz fiel vor dem Strom aus). Fix: „Seit einigen Stunden ist auch das Handynetz weg“ bzw. passend zur Kurve formulieren. **M.**

**N5 (S2) Spiel ohne Netzausfall.** `szenario.py` kennt nur „Mobilfunknetz zeitweise überlastet“ (h22). Damit liefern Game-Logs keine Daten zum Verhalten ohne Netz. Fix: Netzstatus als Symbol (Balken am Handy, „Kein Netz“), gestufter Ausfall, ggf. als Zufallsbedingung. **A.**

---

## Teil 3: Weitere Brüche zwischen den Teilen

### S1

**L1 Notstrom für alle Geschäfte, Tankstellen und Apotheken.** `abm.py`: `notstrom_anteil = 1.0` für alle Dienste im Standard, `notstrom_stunden=None` (unbegrenzter Diesel). Realistisch haben die meisten Supermärkte und fast alle Tankstellen **keinen** Notstrom; ohne Strom laufen Zapfsäulen nicht ([TAB 17/5672](https://dserver.bundestag.de/btd/17/056/1705672.pdf); [Berliner Feuerwehr, Forschungsprojekt TankNotStrom](https://www.berliner-feuerwehr.de/fileadmin/bfw/dokumente/Forschung/tanknotstrom/LBD_Pro_TankNotStrom_Schlussbericht_BFw.pdf); [Schweizer Leitfaden Treibstoffversorgung bei Stromausfall](https://www.bwl.admin.ch/dam/de/sd-web/vLFeMlFsyXmY/Leitfaden%20Treibstoffversorgung%20Kantone%20bei%20Stromausfall.pdf)). Das ist der größte Einzelhebel für die Kipppunkte, weil Kapazität direkt daran hängt. Fix: Standardwerte etwa Supermärkte 10–20 %, Tankstellen 5–10 % (nur ausgewiesene Notstrom-Tankstellen), Apotheken 20–30 %, Anlaufstellen 100 % mit Dieselvorrat 24–72 h und Nachschub; die bisherigen Werte als Szenario „gut vorbereitete Kommune“. Kipppunkte neu rechnen. **C**, Folgen für **B, F, G, E**.

**L2 Kartenzahlung und Bargeld.** Survey sagt „Kartenzahlung meist nicht möglich“, Spiel sagt „nur Barzahlung“, das ABM kennt weder Bargeld noch Kasse. Auch ein Markt mit Notstrom braucht Netz für Kartenzahlung, Geldautomaten fallen aus. Fix: Bargeld je Agent (Survey-Item vorhanden? sonst ergänzen), Einkauf ohne Bargeld scheitert oder ist begrenzt; Kartenzahlung an Netzverfügbarkeit koppeln. Im Spiel Geldbeutel anzeigen. **C, A, M.**

**L3 Spiel: Geschäfte rund um die Uhr offen.** `einkaufen` und `apotheke` sind in `szenario.py` zu jeder Stunde möglich, auch nachts; das ABM hat Öffnungszeiten (7–21, 8–20). Game-Daten zum nächtlichen Einkauf gehen also in ein Modell, in dem das nicht geht. Fix: gleiche Öffnungszeiten im Spiel, Aktion ausgegraut mit Hinweis „geschlossen bis 7 Uhr“. **A.**

**L4 Spiel: Strom kommt ab Stunde 52/64 zurück.** Radio h52 „schrittweise Wiederversorgung“, h64 „Erste Bereiche haben wieder Strom“. Das ABM, die Survey-Anweisung und die Kipppunkte gehen von vollen 72 h aus. Fix: Meldungen entfernen oder ABM ebenfalls mit schrittweiser Wiederversorgung (dann aber überall). **A** (oder **C** für alle).

**L5 Warntext sagt „zu Hause bleiben“, Modell lässt Warnung das Hinausgehen erhöhen.** `szenario.py` WARNTEXT: „Bleiben Sie möglichst zu Hause, legen Sie Wasser und Lebensmittel bereit.“ Im ABM steigert die Warnung Wege (Kipprisiko 93 % statt 60 %). Das ist kein Fehler, wenn man es so deutet: Die Warnung kommt, Leute ergänzen ihre Vorräte, obwohl sie es nicht sollen. Es muss aber benannt werden, sonst wirkt es wie ein Widerspruch. Fix: Im Report erklären; Warnung im ABM in zwei Wirkungen trennen (Information über Dauer erhöht Einkauf; Handlungsempfehlung dämpft unnötige Wege) und die Survey-Warnvignette (Text „voraussichtlich mehrere Tage“) mit dem Spielwarntext angleichen. **C, A, M, E.**

### S2

**L6 Wasser und Abwasser fehlen.** In höheren Etagen und in vielen Netzen sinkt der Druck nach Stunden, Pumpwerke und Hebeanlagen brauchen Strom; der TAB-Bericht beschreibt die direkte Abhängigkeit ([17/5672](https://dserver.bundestag.de/btd/17/056/1705672.pdf)). Bei 72 h ist das ein zentraler Bedarf (Trinkwasser, Toilette). Im ABM, Spiel und Survey kommt Wasser nur als „Vorrat“ vor. Fix: Ab einer Stunde X (je Gebiet, Wert **zu prüfen** beim örtlichen Versorger) kein Leitungswasser; Wasservorrat als eigener Lagerposten; Bedarf an Trinkwasserausgabe als Ziel der Anlaufstelle. **C, A, M.**

**L7 Tanken ohne Auto / Tankstellen ohne Strom.** Neben L1: Im Spiel kann man ohne Auto „Kanister holen“, `rest_ohne_strom['tanken']=0.0` ist richtig, aber bei `notstrom_anteil=1.0` greift das nie. Tanken sollte vor allem für Notstromaggregat- und Autobesitzer relevant sein. Fix: siehe L1 und Review 2 K6. **C, A.**

**L8 Kühlpflichtige Medikamente erhoben, aber unbenutzt.** `medikamente_kuehl` wird im Survey erhoben und von 02 gelesen, im ABM aber nicht verwendet. Bei Insulin und ähnlichen Präparaten ist die Kühlkette nach etwa 1 Tag ohne Kühlschrank kritisch (Herstellerangaben **zu prüfen**); im Winter hilft Fensterbank-Kühlung, bei Frost droht Einfrieren. Fix: eigener Bedarf „Kühlung/Apotheke“ ab h24, im Kältefall abgeschwächt. **C.**

**L9 Sirenen ohne Strom.** Im ABM erreicht die Sirene alle in der Warnstunde. Ältere Motorsirenen brauchen Netzstrom; neuere elektronische Sirenen haben Akkus für eine begrenzte Zahl Auslösungen (BBK-Sirenenförderprogramm, Details **zu prüfen**). In Sankt Augustin ist der Sirenenbestand unbekannt. Fix: Sirenenreichweite als Parameter mit Annahme (z. B. 60 % der Fläche bei Warnung nach 6 h), im Report als Annahme kennzeichnen. **C, F.**

**L10 ÖPNV und Ampeln.** Das ABM lässt `bus` Abreise ermöglichen; Straßenbahnen und S-Bahn fahren ohne Strom nicht, Busse fahren nur bei Diesel und ohne Ampeln eingeschränkt. Ampelausfall (Spiel-Radio h16) hat im ABM keine Folge. Fix: Bus nur als Evakuierungs- oder Shuttleverkehr nach Ankündigung; Verkehrsunfälle/Wegezeiten als kleiner Aufschlag ab Ausfall. **C**, Spieltext **A**.

**L11 Batterieradio als einziger Rundfunkweg.** Das ABM kennt Auto- und Batterieradio. Das passt, aber Kurbelradio, Notfall-Apps ohne Netz (gar nicht) und Aushänge an Anlaufstellen fehlen. Aushänge und Lautsprecherwagen sind in Köpenick und Berlin 2026 der Hauptweg gewesen (Belege über die Berichte oben, Details **zu prüfen**). Fix: Kanal „Aushang/Lautsprecher“ nach Anlaufstellenbesuch bzw. zellweise. **C, G.**

**L12 Survey-Umwelt-Item vs. ABM-Umwelt.** Survey `umwelt=1`: „dunkel, Straßenbeleuchtung aus, Tankstelle und viele Geschäfte geschlossen“. Im ABM ist `umwelt` jetzt „Supermarkt/Tankstelle zu, unter 50 % Kapazität oder ausverkauft“. Dunkelheit fehlt im ABM-Signal, im Survey fehlen Schlangen. Fix: Survey-Text oder ABM-Definition angleichen; im Codebook dokumentieren, welcher Teil des Vignettentexts welche ABM-Größe trägt. **M, C.**

### S3

**L13** `st_augustin/02_simulation_raeumlich.py` Z. 97: Kommentar spricht noch von `HITZE_AB`. **F.**
**L14** `web/vergleich.py`: Kampagne wirkt +3 Tage Vorrat, sonst überall +2. **B** (Wert aus `parameter.json` lesen).
**L15** Spielstart Dienstag 17 Uhr vs. Survey „Werktag“ 7 Uhr: als bewusste Variation dokumentieren oder angleichen (T6). **A, E.**
**L16** Report und README nennen „Grundszenario“ ohne die Annahmen L1 (Notstrom 100 %) und N1 (Netz 72 h). Bis zur Korrektur dort ausdrücklich als optimistische Annahme kennzeichnen. **E.**

---

## Reihenfolge, wenn man es abarbeitet

1. **C**: `daten/szenario.json` anlegen (T6), Notstrom-Standards (L1), Netzkurve (N1/N2) und Temperaturkurve, dann Kipppunkte neu rechnen. Erst danach lohnt es, Texte anzugleichen, weil sich die Zahlen verschieben.
2. **M**: Survey-Texte (T1–T3, N4, L2, L12) aus derselben Datei; Anweisung „Umstände bleiben so“ durch Zeitverlauf ersetzen.
3. **A**: Spiel-Anzeige Temperatur und Netz (T4, N5), Öffnungszeiten (L3), Wiederversorgung (L4), Warntext (L5).
4. **B, F, G**: Parameter übernehmen, Karte und Web neu erzeugen.
5. **E**: Annahmen im Report offenlegen (L16), Begründung der Netzkurve mit den Quellen oben.

## Kurze Antwort an Marvin

Ja, es gibt noch mehr solcher Probleme, und zwei davon sind wichtiger als die Temperatur: Im Grundszenario haben alle Supermärkte, Tankstellen und Apotheken Notstrom mit unbegrenztem Diesel, und das Handynetz läuft 72 Stunden durch. Beides ist unrealistisch und verschiebt die Kipppunkte. Dazu kommen fehlendes Wasser, Bargeld und Kartenzahlung sowie Spielläden, die nachts offen haben.

Die 8 Stunden sind eher zu optimistisch. In Berlin hielten die Masten 2019 und 2026 nur kurz durch, die Expertenkommission spricht von etwa 30 Minuten Batterie. Realistisch ist ein gestufter Ausfall: die Hälfte der Standorte nach ein bis zwei Stunden weg, nach acht Stunden nur noch wenige gehärtete Standorte. Am besten bildet das Modell das als Kurve ab, und zwar schon im Grundszenario.
