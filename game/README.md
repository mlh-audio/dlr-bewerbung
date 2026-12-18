# Serious Game: „72 Stunden ohne Strom“ (PyGame-Prototyp)

Ein spielbarer Prototyp für den Erhebungsteil des Projekts. Man erlebt einen großflächigen
Stromausfall Stunde für Stunde und entscheidet jede Spielstunde, was man tut. Das Spiel
protokolliert jede Entscheidung mit Reaktionszeit, im **gleichen Format** wie die simulierten
Spieldaten in `daten/game_long.csv`.

**Survey und Spiel sind gekoppelt:** Man füllt zuerst den Online-Fragebogen aus (SoSci Survey,
siehe `survey/`), bekommt dort einen **Teilnahmecode** und gibt ihn im Spiel ein. Die Auswertung
führt beides über den Code zusammen. So stehen für die Spieldaten alle Personenmerkmale aus
dem Survey zur Verfügung (PMT, PADM, Warnkanäle, Vertrauen …), ohne dass das Spiel sie noch
einmal abfragt. Das ist die Kombination „Online-Survey + Serious Game“ aus der Stellenanzeige.

```
SoSci-Fragebogen ──► Code (z. B. K7M2Q7) ──► Spiel ──► game/logs/ ──┐
        │                                                           ├─► 02_auswertung.py --spiel-logs
        └──► Export survey/export/personen_echt.csv (mit Code) ─────┘     (Merge über den Code)
```

![Spielfeld in Stunde 54: Kältewelle mit −8 °C, Leitung trocken, kein Netz, Warnung über das Radio](bilder/g_kaeltewelle.png)

> **Ehrlichkeit:** Die Folgen der Entscheidungen im Spiel (Schlangen, Vorräte, Tank) sind
> gesetzte Annahmen. Die Vergleichswerte am Spielende stammen aus **simulierten** Daten.

## Starten

```bash
cd ~/Desktop/agentic-model
.venv/bin/python -m pip install -r requirements.txt   # einmalig, enthält jetzt pygame
.venv/bin/python game/spiel.py
```

Bedienung: Tasten **1–6** oder Mausklick. Bei Code und Fragen außerdem **J/N**, Zahlen und **Enter**.
**Esc** oder Fenster schließen beendet jederzeit; das Log bleibt trotzdem gültig (siehe unten).

Ein Durchlauf dauert etwa 5–10 Minuten (Code, 8 Fragen, bis zu 72 Entscheidungen).

## Ablauf

1. **Einwilligung:** was gespeichert wird (nur lokal, kein Name).
2. **Teilnahmecode** aus dem Online-Fragebogen (6 Zeichen mit Prüfziffer, Tippfehler fallen
   sofort auf). Ohne Code kann man im **Demo-Modus** spielen; diese Logs gehen nach
   `game/logs_demo/` und werden nie ausgewertet.
3. **Acht Fragen für den Spielablauf:** Kinder, Auto, Lebensmittel in Tagen, Medikamentenbedarf,
   Heizung ohne Strom und die **Startausstattung nach der BBK-Checkliste**: Radio ohne Steckdose,
   Bargeld (gleiche Klassen wie im Survey: unter 50 / 50–150 / 150–300 / über 300 €, im Spiel
   die Klassenmitte 25/100/225/400 €) und Trinkwasser in Tagen. Das Spiel braucht sie, um
   den Ablauf zu steuern. In der Auswertung dienen sie nur als Abgleich mit dem Survey.
4. **Einführung:** Dienstag im Januar, 6 Uhr früh, das Licht geht aus. Die Startzeit kommt aus
   `daten/szenario.json` (`start_uhr` = 7 Uhr in Stunde 1), gleich wie Survey und ABM.
5. **Spiel:** 72 Runden. Links die Nachbarschaft (du in der Mitte, 8 Nachbarhäuser wie die
   Moore-Nachbarschaft in `abm.py`; fehlt ein Auto, sind die Nachbarn losgefahren), rechts Uhr,
   Handynetz, Bargeld, Essen, Trinkwasser, Tank, Medikamente (nur wer welche braucht), Innen- und
   Außentemperatur, Warn-App und Radio.
   Der Innenbalken wird ab 16 °C orange und unter 12 °C rot (Schwellen wie im ABM). Bei Frost
   (draußen ≤ 0 °C) liegt Raureif auf den Dächern, in der Kältewelle hängen Eiszapfen.
   Tag und Nacht wechseln, Fenster bleiben ohne Strom dunkel.
   Entscheidungen (Namen wie in der Modellkette und im Survey):
   **Abwarten, Einkaufen, Tanken, Apotheke/Arzt, Notfall-Infopunkt (`anlaufstelle`),
   Gebiet verlassen (`gebiet_verlassen`)**. Tanken geht nur mit Auto (sonst ist der Knopf
   gesperrt, wie im Modell). Der Infopunkt ist ein Ort mit Wärme, Informationen
   und Notruf; man kommt danach zurück. „Gebiet verlassen“ (zu Verwandten) beendet das Spiel.
   **Reaktionsfrage:** Sobald die Warnung zum ersten Mal erscheint, fragt das Spiel einmal,
   wie man insgesamt reagiert, mit denselben fünf Antworten wie im Online-Fragebogen (RK01–RK03):
   gezielt das Nötige tun (`adaptiv`), erst informieren, abwarten, so viel wie möglich besorgen
   (`maladaptiv`/`horten`), nicht daran denken (`maladaptiv`/`verdraengen`). Die Antwort gilt
   ab dann als Zustand für alle weiteren Stunden, wie im Modell.
6. **Ende:** wann du zum ersten Mal gehandelt hast, im Vergleich zu den 800 simulierten Spielern.

![Eingabe des Teilnahmecodes](screenshot_code.png)

![Reaktionsfrage bei der ersten Warnung](screenshot_reaktion.png)

## Experimentelles Design: zufällige Bedingungen

In den simulierten Daten kommt die Warnung immer ab Stunde 12 und der Anteil losgefahrener
Nachbarn steigt immer gleich. Dauer, Warnung und Nachbarn sind dann fast perfekt korreliert,
und ihre Effekte ließen sich aus Spieldaten allein kaum trennen.

Darum wird jede Person zufällig einer Bedingung zugeteilt (Between-Subjects, wie im
faktoriellen Survey):

| Faktor | Stufen |
|---|---|
| Warnung ab Stunde | 6, 12, 24 oder nie |
| Tempo der Nachbarn | langsam (×0,5), mittel (×1), schnell (×1,5) von `Stunde / 96`, höchstens 75 % |
| Medikamenten-Vorrat zu Beginn | 1, 3 oder 7 Tage (nur wer im Fragebogen „Medikamente: ja“ sagt) |
| Akutes Ereignis | in Stunde 18, 36 oder keins; mit Kindern „Kind hat hohes Fieber“, sonst eine Verletzung |
| Kältewelle | ja oder nein (50 : 50); wenn ja, ab Stunde 36 draußen tags −8 °C, nachts −12 °C (Radio „Strenger Frost bis −12 °C“), Eiszapfen, die Wohnung kühlt schneller aus |
| Zeitkonstante der Wohnung τ | gleichverteilt 60–150 h (Altbau kühlt schnell aus, gedämmter Neubau langsam), wie im ABM |

Die Kältewelle ist das Gegenstück zur Kältewelle im ABM. Sie ist zufällig zugeteilt, weil ihr
Effekt sonst nicht von der Spieldauer zu trennen wäre: Man vergleicht in derselben Stunde
Personen mit und ohne Kältewelle.

Medikamente und akutes Ereignis erzeugen gesundheitlichen **Handlungsdruck** für Apotheke/Arzt
(oder den Notruf am Infopunkt). Ohne sie gäbe es im Spiel keinen sichtbaren Grund dafür.
Der akute Bedarf bleibt als orangefarbenes Banner stehen, bis man versorgt ist.

Die Radiomeldungen sind für alle gleich und enthalten absichtlich keine Information über
Warnung oder Nachbarn, damit sie die Faktoren nicht überlagern. Der Strom kommt in den 72 Stunden
nicht zurück (bis 17.12.2026 meldete das Radio ab Stunde 52 eine Wiederversorgung, das passte
nicht zu ABM und Survey).

## Logik des Szenarios (Logik-Check, Review 3)

Damit Spiel, Survey und ABM dieselbe Welt beschreiben, liest das Spiel alle Werte aus
`daten/szenario.json`. Alle Werte sind **gesetzte Annahmen**.

| Was | Im Spiel |
|---|---|
| Öffnungszeiten | Einkaufen 7–21, Tanken 6–22 Uhr; sonst ist der Knopf gesperrt („zu bis 7 Uhr“). Apotheke/Arzt 8–20 Uhr, nachts „nur Notdienst“ |
| Notstrom | Nur ein Teil der Geschäfte hat Notstrom (Supermarkt 15 %, Tankstelle 8 %, Apotheke 25 %). Ein Gang klappt mit P = 1 − (1 − Anteil)³ (drei Geschäfte in Reichweite, Annahme). Nach 48 h ist der Diesel leer, nur die Anlaufstelle wird nachversorgt |
| Handynetz | gestufter Ausfall: 100 % der Masten, nach 1 h 50 %, nach 2 h 25 %, ab 8 h 10 %. Jede Person hat eine Zufallsschwelle; fällt der Anteil darunter, ist ihr Netz weg (Anzeige oben rechts) |
| Warnung | kommt über die App (braucht Netz) oder, ohne Netz, über das Radio (braucht ein Radio ohne Steckdose). Ohne beides erreicht sie einen nicht. `warnung` im Log ist, was tatsächlich zu sehen war; der Weg steht als `warnkanal` in `verlauf.csv` |
| Bezahlen | Kartenzahlung nur mit Netz, Geldautomaten gehen nicht. Ohne Netz zahlt man bar (40 € pro Einkauf); reicht es nicht, klappt der Kauf nur zu 30 % (anschreiben, leihen) |
| Leitungswasser | fällt gestuft aus (nach 24 h für 40 %, nach 36 h für 60 % der Haushalte; eigene Zufallsschwelle). Danach sinkt der Trinkwasservorrat; der Infopunkt gibt Wasser für einen Tag aus |
| Temperatur | siehe unten; innen und außen immer sichtbar, Frost als Raureif, Kältewelle mit Eiszapfen |

![Nachts: Einkaufen und Tanken zu, Apotheke nur Notdienst, kein Netz, Warnung kommt über das Radio](screenshot.png)

## Was gespeichert wird

Pro Durchlauf entstehen in `game/logs/` fünf Dateien (`<id>` = Spiel-ID aus Datum und Uhrzeit,
z. B. `261217143005`):

| Datei | Inhalt |
|---|---|
| `sitzung_<id>_code.csv` | `person, teilnahmecode`: die Verknüpfung zum Survey |
| `sitzung_<id>_setup.csv` | die acht Spielangaben (nur Spielablauf und Abgleich, keine Personendaten) |
| `sitzung_<id>_game_long.csv` | Spalten exakt wie `daten/game_long.csv`: `person, stunde, warnung, nachbarn, handeln, aktion, reaktionszeit_s, reaktion, reaktion_detail` |
| `sitzung_<id>_verlauf.csv` | alle Entscheidungen bis Spielende + Uhrzeit, Vorräte, Tank, Innen- und Außentemperatur, `tau_stunden`, `medikamente_tage`, `akuter_bedarf`, `kaeltewelle` (1 = in dieser Stunde aktiv), `netz`, `warnkanal`, `leitungswasser`, `wasser_tage`, `bargeld_euro`, `gesperrt` (nicht wählbare Aktionen), `gang_erfolg` (1/0, ob ein Geschäft mit Notstrom gefunden wurde), Bedingung |
| `sitzung_<id>_meta.json` | Bedingung, Teilnahmecode, Modus (echt/demo/test), Start/Ende, abgebrochen ja/nein, erste Handlung |

Wichtige Details:

- `warnung` und `nachbarn` beschreiben den Reiz, der in dieser Stunde **tatsächlich auf dem
  Bildschirm** stand (`nachbarn` = Anteil der 8 Häuser ohne Auto, also 0, 0,125, 0,25 …).
- `game_long` endet bei der **ersten Handlung**, genau wie die simulierten Daten. So wird es als
  *diskrete Ereigniszeit* ausgewertet: „Handelt die Person in dieser Stunde, gegeben, dass sie
  bisher nicht gehandelt hat?“ Alles danach steht in `verlauf.csv` (z. B. für mehrfaches Handeln,
  wie es das neue `abm.py` erlaubt).
- Die Gesundheitsreize und die Kältewelle (`medikamente_tage`, `akuter_bedarf`, `kaeltewelle`) stehen nur in `verlauf.csv`, damit
  `game_long` exakt im Format der simulierten Daten bleibt. Für eine Auswertung ihres Effekts
  fügt man sie über `person` + `stunde` hinzu.
- `reaktion`/`reaktion_detail` sind **leer**, solange noch keine Warnung kam (und in der
  Bedingung ohne Warnung ganz). `02_auswertung.py` setzt dort den Erwartungswert aus dem
  Reaktionsmodell ein. Zeitpunkt und Reaktionszeit der Frage stehen in `meta.json`.
- **Reaktionszeit** = Sekunden vom Moment, in dem die Knöpfe aktiv werden (nach der Übergangs-
  animation), bis zur Eingabe. Genauigkeit etwa ein Bild (1/60 s).
- Wer abbricht, hat nur Zeilen mit `handeln = 0`. Das ist eine **rechtszensierte**
  Beobachtung und für das Modell trotzdem gültig.
- Jede Zeile wird sofort geschrieben, ein Absturz verliert nichts.
- `game/logs/`, `game/logs_demo/` und `game/logs_test/` stehen in `game/.gitignore`.

Logs prüfen (Spalten, lückenlose Stunden, handeln = 1 nur in der letzten Zeile, Prüfziffer des
Codes; wenn ein Survey-Export da ist: Code genau einmal vorhanden, Spielangaben passen zum Survey):

```bash
.venv/bin/python game/pruefe_logs.py              # game/logs/ (+ survey/export/personen_echt.csv, falls da)
.venv/bin/python game/pruefe_logs.py game/logs_test game/logs_test/personen_echt_test.csv
```

## Der Teilnahmecode

6 Zeichen aus `ABCDEFGHJKLMNPQRSTUVWXYZ23456789` (ohne I, O, 0, 1, weil man sie verwechselt).
Fünf Zeichen sind zufällig, das sechste ist eine **Prüfziffer**:
`ALPHABET[(1·k1 + 3·k2 + 5·k3 + 7·k4 + 9·k5) mod 32]` (k = Position im Alphabet).
Weil die Gewichte ungerade sind, fällt jeder einzelne Tippfehler auf, Vertauschungen
benachbarter Zeichen zu etwa 97 % (Selbsttest: `.venv/bin/python game/teilnahmecode.py`).
SoSci erzeugt den Code mit derselben Rechnung (PHP) auf der letzten Seite. Der Code ist ein
Pseudonym und enthält keine Information über die Person.

## Echte Logs auswerten

```bash
.venv/bin/python 02_auswertung.py --spiel-logs              # liest game/logs/
.venv/bin/python 02_auswertung.py --spiel-logs ANDERER/ORDNER
```

Ohne `--spiel-logs` ändert sich nichts. Mit der Option liest das Skript den Survey-Export
(`survey/export/personen_echt.csv`: Spalten wie `personen.csv` plus `teilnahmecode`, person-IDs
ab 1.000.000), sucht für jede Spiel-Sitzung über den Code die Survey-Person, ersetzt die Spiel-ID
durch deren person-ID und hängt die Spielzeilen an `game_long` an (als `game = 1`). Sitzungen
ohne Treffer werden gezählt und übersprungen. (Der Merge in `02_auswertung.py` gehört zur
Modellkette, Paket C.)

Zum Testen ohne echte Daten: `.venv/bin/python game/test_export_erzeugen.py` legt zu den
Bot-Sitzungen eine simulierte Exportdatei `game/logs_test/personen_echt_test.csv` an.
Achtung: Das Skript überschreibt dann `daten/parameter.json` und `daten/personen_skalen.csv`,
die echten Personen werden also Teil der ABM-Bevölkerung. Wenige echte Durchläufe ändern die
Schätzungen kaum; dafür braucht es eine echte Stichprobe.

## Testen ohne selbst zu spielen

```bash
# Ein Bot erzeugt einen gültigen Code, beantwortet die acht Fragen und spielt nach dem
# "wahren" Modell aus daten/wahre_parameter.json. Logs landen in game/logs_test/.
.venv/bin/python game/spiel.py --bot --schnell

# Screenshot des Spielfelds in Stunde 20
.venv/bin/python game/spiel.py --bot --screenshot bild.png --bei-stunde 20 --seed 5
```

Ohne Bildschirm (z. B. auf einem Server): `SDL_VIDEODRIVER=dummy` davorsetzen.

## Dateien

| Datei | Inhalt |
|---|---|
| `spiel.py` | Fenster, Szenen (Einwilligung → Code → Fragen → Einführung → Spiel → Ende), Zeichnen, Bot |
| `teilnahmecode.py` | Code-Format, Prüfziffer, Selbsttest |
| `szenario.py` | Spielwelt und Regeln ohne Grafik: Bedingungen, Warnung, Nachbarn, Vorräte, Uhrzeit |
| `fragebogen.py` | Die fünf Spielfragen (und die alte Kurzform mit PMT-Items, nicht mehr genutzt) |
| `logbuch.py` | Schreibt die Log-Dateien |
| `pruefe_logs.py` | Prüft Logs und Codes, optional gegen den Survey-Export |
| `test_export_erzeugen.py` | Simulierte Survey-Exportdatei für Tests der Verknüpfung |

## Grenzen und nächste Schritte

- Die Verknüpfung braucht Disziplin bei der Erhebung: Wer den Code nicht notiert, kann nur im
  Demo-Modus spielen. In einer echten Studie würde man Survey und Spiel im selben Termin
  durchführen oder das Spiel direkt aus der letzten Survey-Seite starten.
- **Gesetzte Annahmen ohne Quelle:** Tank startet bei 40 %, jede Autofahrt kostet 4 %, Tanken
  bringt 15–35 %. Der Tank erzeugt beim Abwarten keinen Druck und ist eher Kulisse.
  **Temperaturen** kommen aus der gemeinsamen Datei `daten/szenario.json` (dieselben Werte wie
  im ABM, alle gesetzt): draußen tags 3 °C, nachts 0 °C, in der Kältewelle −8/−12 °C. Ohne Strom
  läuft praktisch keine Heizung (auch Gas/Öl brauchen Pumpe und Steuerung). Die Wohnung kühlt
  von 20 °C nach Newton ab: `T_innen ← T_außen + (T_innen − T_außen) · exp(−1/τ)`, gleiche Regel
  wie in `abm.py`. Mit Holzofen hält sie 18 °C. Echte Werte hängen stark von Dämmung und Wetter ab.
- Handy-Akkus (in `szenario.json` für das ABM) und Sirenen kommen im Spiel noch nicht vor.
- Folgen der Entscheidungen sind grob und gesetzt. Man könnte sie aus dem ABM speisen
  (echte Schlangen aus `abm.py` statt fester Regeln).
- Online-Erhebung: PyGame läuft lokal. Für eine Stichprobe bräuchte es eine Web-Version
  (z. B. mit pygbag nach WebAssembly) oder die Einbindung in SoSci Survey / LimeSurvey.
- Kein Pretest des Spiels.
