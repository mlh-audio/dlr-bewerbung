# Unabhängiges Review: agentic-model (Stand 17.12.2026)

*Geprüft mit frischem Blick, ohne Rückgriff auf die Selbstauskünfte der Pakete. Im Projektordner wurde nur diese Datei angelegt; alle Tests liefen in einer Kopie.*

**Kurzfazit:** Technisch steht das Projekt. Eine saubere Kopie läuft ohne Fehler durch, die Zahlen in README, Report und Demo-Skript stimmen mit dem Lauf überein, simulierte Daten sind überall gekennzeichnet, und es gibt keine erfundenen Quellen. Angreifbar ist es an zwei Stellen, die ein Gutachter am DLR sofort sieht: (1) Der „kleine Sicherheitsabstand“ beim Kipppunkt ist durch die Wahl der Kapazitäten eingebaut, und (2) der Kernbefund der Karte (100 % gegen 0 %) wurde noch nicht auf Robustheit geprüft, obwohl er im Anschreiben steht. Dazu kommen ein paar Punkte, die vor einer Veröffentlichung auf GitHub erledigt sein sollten (Lizenz, KI-Offenlegung, Repo).

---

## 1 Läuft alles aus einem sauberen Klon?

**Vorgehen:** Der Projektordner ist **kein Git-Repository**. Deshalb habe ich ihn ohne `.venv/` und ohne alles aus `.gitignore` (inkl. `st_augustin/rohdaten/`, `game/logs/`) in ein Temp-Verzeichnis kopiert, ein neues venv mit Python 3.10.17 angelegt, `pip install -r requirements.txt` ausgeführt und `./alles_ausfuehren.sh --schnell` gestartet.

| Prüfung | Ergebnis |
|---|---|
| `pip install -r requirements.txt` | ✅ ohne Fehler |
| `./alles_ausfuehren.sh --schnell` | ✅ Exit 0, **1:58 min** (README sagt ca. 2 min) |
| Reproduzierbarkeit | ✅ Kernzahlen identisch mit README/Report (64 %/97 %, Kipppunkte 1,25/1,68/0,52/0,76, P(Kippen) 7 %, Karte 100 %/73 %/…/20 %, Pooling 100 % gegen 0 %). `parameter.json` weicht nur in der 8. Nachkommastelle ab (numerisches Rauschen der VB-Schätzung). |
| Karte ohne Zensus-Rohdaten | ✅ funktioniert: `st_augustin/daten/geodaten.json` liegt bei, Schritt F1 (Internet) wird übersprungen. Ist in `.gitignore` und `st_augustin/README.md` dokumentiert. `01_daten_holen.py` selbst habe ich **nicht** getestet (bräuchte Overpass/Destatis online). |
| `web/index.html` | ✅ lädt in Chrome (headless) ohne Fehler, offline |
| `st_augustin/sankt_augustin_karte.html` | ✅ lädt, keine Konsolenfehler; Zeitregler auf Stunde 24 zeigt Schlangen, Auslastungsringe und versorgte Agenten |
| Spiel `game/spiel.py --bot --schnell` (headless, `SDL_VIDEODRIVER=dummy`) | ✅ läuft durch, schreibt vier Log-Dateien nach `game/logs_test/` |
| Spiel `--screenshot` ohne `--bot` headless | ⚠ lief nach ~5 min nicht zu Ende (wartet vermutlich auf Eingabe im Fragebogen). Für die Vorführung irrelevant, nur für automatische Screenshots. |

**Zur Frage, ob man auf der Karte das Agentenverhalten sieht:** Ja, schon jetzt. Jeder Punkt ist ein Agent (10 Einwohner). Beim Abspielen gehen die Punkte von zuhause zur gewählten Einrichtung (Animation in den ersten 40 % jeder Stunde), stehen dort rot in der Schlange, werden grün, wenn sie versorgt zurück sind, und lila, wenn der Vorrat leer ist. Gezeigt wird **ein Beispiellauf** je Szenario; die Kennzahlen rechts unten stammen aus 30 Läufen. Das sollte man in der Vorführung einmal sagen.

---

## 2 Deckt das Projekt die Stellenanzeige ab?

| Aufgabe / Frage aus der Anzeige | Abgedeckt? | Bemerkung |
|---|---|---|
| Online-Survey konzipieren | ✅ | `survey/fragebogen.md` + Codebook, SoSci-Kennungen, Pretest-Plan. Nicht in einem Tool umgesetzt (kein .lss/SoSci-Export). |
| Serious Game (PyGame) | ✅ | spielbar, randomisiert, Logs im Auswertungsformat |
| Statistische Auswertung | ✅ | Alpha, logistisches Mixed Model, MNL, Parameter Recovery, Power-Analyse |
| Konzeptionelles Modell als Brücke | ◐ | Inhaltlich da (`parameter.json`, `STANDARD_SZENARIO`, Codebook), aber kein eigenständiges Modelldokument (z. B. ODD-Protokoll, Kausaldiagramm). Siehe S2. |
| Agentenbasierte Modellierung | ✅ | Gitter, Web, räumlich |
| Nachfrage nach KRITIS-Services | ◐ | Einkaufen, Tanken, Apotheke/Arzt. Die Anzeige nennt ausdrücklich **Verkehrsaufkommen** und **Strom-/Gesundheitsversorgung**: Verkehr nur indirekt (Tanken), Stromnachfrage gar nicht (etwa Lastspitze bei Wiederversorgung). Ein Satz dazu in „Grenzen“ würde reichen. |
| Kritikalitätsbewertung, Tipping Points | ✅ | K-Index, Bifurkation, Kipp-Wahrscheinlichkeit, Frühwarnsignale. Begriffliche Schwächen siehe K1, S3. |
| Konsekutive Krisen / Compound Events | ◐ | Compound (gleichzeitig/überlappend) ja. **Konsekutive** Ereignisse (zweiter Ausfall nach Wiederversorgung, Lernen aus dem ersten) fehlen. |
| Verhalten verschiedener Bevölkerungsgruppen | ◐ | Heterogenität ist im Modell (Random Intercept, Kinder, Auto, Alter), aber **keine Ergebnisse nach Gruppen** (z. B. Ältere ohne Auto: wer bleibt unversorgt?). Das wäre eine schnelle, sehr anschlussfähige Grafik. |
| Adaptives Verhalten unter Stress | ◐ | Vorrat und Schlangen wirken zurück; Lernen/Anpassung über die Zeit nicht. |
| Risiko- und Katastrophenmanagement (Fachkenntnis) | ◐ | Kein Bezug zu einschlägiger KRITIS-/Bevölkerungsschutz-Literatur oder realen Ereignissen außer Köpenick 2019 als Stichwort. Siehe S5. |
| Publizieren, Projekte koordinieren | – | nicht demonstrierbar, erwartbar |

---

## 3 Befunde, priorisiert

### Kritisch (vor Versand des Anschreibens bzw. vor dem Gespräch)

**K1 – Der „kleine Sicherheitsabstand“ ist eingebaut, nicht gefunden.**
README (Abschnitt „Was sich geändert hat“) und `AENDERUNGEN_C.md` sagen offen: Die Kapazitäten wurden erhöht, *damit das Standard-Szenario knapp unter dem Kipppunkt liegt*. Im Demo-Skript (2:30–3:15) und im README-Befund 1 wird „Kipppunkt bei 1,25, also wenig Sicherheitsabstand“ aber als Ergebnis präsentiert. Ein Gutachter wird genau das fragen. Auch „Hitze senkt den Kipppunkt stark“ folgt direkt aus der gesetzten Annahme `hitze_arzt_bonus`.
*Vorschlag:* Umformulieren zu „Bei Kapazitäten, die so gesetzt sind, dass das Basisszenario knapp hält, reichen 25 % mehr sozialer Einfluss.“ Besser noch: eine kleine Grafik Kipppunkt × Kapazitätsniveau (z. B. 80–150 %), dann ist es ein echter Befund.

**K2 – Pooling-Befund (100 % gegen 0 %) nicht auf Robustheit geprüft, steht aber im Anschreiben.**
Was ich gesehen habe:
- Die Kapazität je Einrichtung ist sehr klein: Apotheken/Praxen **1,28 Agenten pro Stunde**, Supermärkte bis 8,98. Sie wird stochastisch auf ganze Zahlen gerundet (also 1 oder 2), und 1 Agent = 10 Menschen. Das erhöht die Zufallsschwankung je Einrichtung stark und damit den Pooling-Effekt.
- In der Karte pendelt K für Tanken und Apotheke/Arzt ab etwa Stunde 18 fast durchgehend um 1. Bei einem System auf Messers Schneide entscheidet die Definition „≥ 3 h am Stück über K = 1“ allein über 100 % oder 0 %.
- K = (alle Wartenden inkl. Rückstau) / Stundenkapazität mischt Bestand und Fluss. Das ist vertretbar, sollte aber so benannt sein.
- Die gepoolte Kontrolle („jeder kann überall bedient werden“) ist ein Extremfall, kein realistisches Gegenmodell.

Der qualitative Befund (getrennte Schlangen sind anfälliger) ist warteschlangentheoretisch richtig. Die Größe „100 % gegen 0 %“ hängt aber an der Skalierung und der Schwelle.
*Vorschlag:* Sensitivität für (a) 1 Agent = 1 oder 5 Einwohner bzw. deterministische Kapazität, (b) Schwelle K > 1,2 oder 6 h. Bis dahin im Anschreiben „deutlich häufiger“ statt einer Zahl (steht dort zum Glück schon so) und im Gespräch „100 % gegen 0 % unter dieser Definition“.

**K3 – Kein Repository, keine Lizenz, aber GitHub-Link im Anschreiben.**
Der Ordner ist kein Git-Repo, und `anschreiben_absatz.md` hat noch `LINK`. Es gibt keine `LICENSE`. Für die Daten gilt: `st_augustin/daten/geodaten.json` ist eine aus OSM abgeleitete Datenbank und fällt damit unter **ODbL (Share-Alike)**; das muss im Repo stehen (z. B. eigener Lizenzhinweis für `st_augustin/daten/`). Für den eigenen Code eine Lizenz wählen (z. B. MIT). Die Zensus-Lizenzfrage ist korrekt als „zu prüfen“ markiert.

**K4 – KI-Unterstützung ist nirgends offengelegt, aber im Repo sichtbar.**
`CLAUDE.md` und `START_PROMPT.md` würden mitveröffentlicht und zeigen, dass das Projekt mit einem KI-Assistenten gebaut wurde. README, Report und Anschreiben sagen dazu nichts. Wenn ein Gutachter das selbst entdeckt, kostet das mehr Glaubwürdigkeit als ein offener Satz.
*Vorschlag:* Ein Satz im README („Entwickelt mit Unterstützung von Claude Code; Konzept, Methodenwahl und Prüfung der Ergebnisse von mir“) und im Gespräch jede Zeile erklären können. Ob `CLAUDE.md`/`START_PROMPT.md`/`kontext/` (enthält die Stellenanzeige inkl. Telefonnummer) ins öffentliche Repo gehören, bewusst entscheiden.

### Sollte (stärkt die fachliche Glaubwürdigkeit deutlich)

**S1 – Parameter Recovery ist keine Validierung.** Die Daten stammen aus demselben Modell, das sie schätzt. Das zeigt, dass der Schätzer funktioniert, nicht, dass das Modell stimmt. Im README klar trennen: *Verifikation* (Recovery, JS-gegen-Python-Vergleich) vs. *Validierung* (fehlt komplett). Teilweise schon da („Keine Kalibrierung oder Validierung“), die Begriffe aber explizit nutzen.

**S2 – ODD-Protokoll fehlt.** In der ABM-Community ist die ODD-Beschreibung (Overview, Design concepts, Details; Grimm et al. 2006, Update 2020 – **Quellen vor Verwendung prüfen**) Standard. Eine 2-seitige `ODD.md` wäre zugleich das „konzeptionelle Modell“ aus der Anzeige.

**S3 – „Kipppunkt“ im strengen Sinn.** Es wird eine Kapazitätsschwelle gemessen, kein Regimewechsel mit Bistabilität/Hysterese. Das Demo-Skript sagt das sinngemäß schon (Frage 3). Ergänzen: Test auf Hysterese (Rückgang des sozialen Einflusses: erholt sich das System?) oder den Begriff „Überlastungsschwelle“ verwenden. Die Frühwarnsignal-Auswertung ist ehrlich: τ_Varianz 0,78 gegen 0,76 im Nullmodell, τ_AC1 in beiden negativ – also kein Signal in den Einzelreihen.

**S4 – Power-Ziel passt nicht zur Entscheidungsfrage.** `beta_nachbarn` soll auf ±20 % genau sein. Der Abstand zum Kipppunkt beträgt aber nur 25 %. Mit ±20 % Unsicherheit im Schätzer lässt sich nicht sagen, ob das System kippt. Entweder ein strengeres Ziel begründen oder die Unsicherheit durchs ABM propagieren (Posterior-Ziehungen statt Punktschätzer). Das Demo-Skript nennt Letzteres schon als nächsten Schritt; im Report fehlt der Bezug.

**S5 – Fachlicher Anker im Bevölkerungsschutz.** Außer PMT und Köpenick fehlen Bezüge zur deutschen KRITIS-/Stromausfall-Literatur. Ein bis zwei geprüfte Quellen würden die Lücke „Risiko- und Katastrophenmanagement“ sichtbar adressieren, z. B. der TAB-Bericht zum großflächigen Stromausfall (Petermann et al., ca. 2011) oder BBK-Material zur Notbevorratung – **beides von mir nicht geprüft, nur als Suchrichtung**. Gerade die gesetzten Vorräte (3 Tage) ließen sich so begründen.

**S6 – Schätzverfahren benennen.** `02_auswertung.py` nutzt `BinomialBayesMixedGLM.fit_vb()`, also eine **variationelle Bayes-Näherung**, nicht Laplace-ML wie `glmer`. „Wie glmer in R“ ist deshalb ungenau; VB unterschätzt Varianzen tendenziell. Da R deine Stärke ist: ein kurzer Abgleich mit `lme4::glmer` (Skript `02b_auswertung.R`, nicht in den Gesamtlauf) wäre ein starkes Signal und schließt die Frage aus.

**S7 – Ergebnisse nach Gruppen.** Siehe Tabelle Abschnitt 2: Wer bleibt unversorgt (Alter, Auto, Kinder)? Die Daten dafür liegen schon im Modell.

### Kann (Kleinigkeiten)

- **06_power_analyse.py, Zeile 10:** Kopfkommentar „zwischen dem 2- und 3,5-fachen“ ist veraltet; aktuell „steilster Anstieg zwischen 1,5× und 3×, Kipppunkt ≈ 1,25×“ (bekannt).
- **README, Ergebnis 3** nennt Apotheke/Arzt als kritischsten Service. Das gilt mit Hitzewelle. Ohne Hitze und bei 1,5× sozialem Einfluss kippen im Gitter-ABM zuerst Tanken (100 % der Läufe) und Einkaufen (90 %), Apotheke/Arzt 70 % (eigener Kurztest, 20 Läufe). Das Demo-Skript sagt es richtig; im README präzisieren.
- **Karte:** Hinweis „Animation zeigt einen Beispiellauf, Kennzahlen aus 30 Läufen“ direkt an den Zeitregler.
- **Karte:** Krankenhaus bekommt dieselbe Kapazität wie eine Arztpraxis (gleichmäßige Verteilung). Als Grenze erwähnen.
- **`alles_ausfuehren.sh`** fällt still auf `python3` zurück, wenn `.venv` fehlt. Besser eine Warnung ausgeben.
- **Spiel:** `--screenshot` braucht offenbar `--bot`, um headless durchzulaufen; einen Satz in `game/README.md`.
- **`game/pruefe_logs.py`** sucht nur in `game/logs/`; die Bot-Logs liegen in `game/logs_test/`. Optionales Pfad-Argument.
- Hinweise „(fiktiv)“ im Spiel wurden bewusst entfernt (Entscheidung Marvin) – kein Befund. Die Kennzeichnung „simuliert“ in README, Report, Web-Demo und Karte ist vollständig.

---

## 4 Was in Ordnung ist (geprüft)

- **Kennzeichnung:** „Simulierte Daten“ steht sichtbar in README, README_EN, Report, Web-Demo (Kopfzeile) und Karte (Kopfzeile + „Was ist echt“).
- **Begriff „digitaler Zwilling“:** wird nirgends für das eigene Modell beansprucht; überall „räumlich verankertes ABM, kein digitaler Zwilling“. Sehr gut.
- **Quellen:** Rogers 1975/1983 vollständig zitiert; Scheffer 2009 und Huff 1963/64 überall als „zu prüfen“ markiert. Keine weiteren, ungekennzeichneten Literaturangaben gefunden.
- **Attribution in der Karte:** „© OpenStreetMap-Mitwirkende (ODbL) · Destatis, Zensus 2022“ sichtbar.
- **Zahlenkonsistenz** zwischen README, README_EN, Report, Demo-Skript, `st_augustin/README.md` und dem Lauf: keine Widersprüche außer dem veralteten Kommentar in `06_power_analyse.py`.
- **Datenschutz:** echte Spiel-Logs per `.gitignore` ausgeschlossen; Namen von Arztpraxen werden in der Karte nicht gezeigt.

---

## 5 Nachtrag: Anforderungsprofil der Anzeige gegen das Projekt (Stand 17.12.2026, nachmittags)

*Berücksichtigt die Erweiterungen seit dem ersten Review (u. a. `07_abhaengigkeiten.py`, `08_lagebild_bayes.py`, Medikamente/Heizung, Straßennetz und KAT-Leuchttürme auf der Karte, Pooling-Sensitivität, Web-Demo nach Resilienzfähigkeiten). Nur gelesen, nicht neu ausgeführt.*

### 5.1 „Das bringst Du mit“

| Anforderung | Status | Wo im Projekt / Beleg | Was Marvin im Gespräch selbst belegen muss |
|---|---|---|---|
| Master in Psychologie (o. ä.) | ✅ erfüllt (nicht durchs Projekt) | – | M.Sc. Psychology (Clinical), EUR 2020; B.Sc. RUG 2018. Zeugnisse. |
| Online-Survey-Tools (SoSci Survey, LimeSurvey, Unipark) | ◐ teilweise | `survey/fragebogen.md`, `survey/codebook.csv` mit SoSci-Kennungen, Filterlogik, Pretest-Plan | Bisher **nicht in einem Tool umgesetzt**. Stärkster Hebel: Fragebogen tatsächlich in SoSci Survey anlegen (Uni-/Forschungszugang) und Screenshot oder Link zeigen. Sonst eigene Tool-Erfahrung aus dem Studium nennen, falls vorhanden. |
| Gaming-Anwendungen (z. B. PyGame) | ✅ abgedeckt | `game/spiel.py` (spielbar, randomisiert, Logs im Auswertungsformat), `02_auswertung.py --spiel-logs` | Kurz live zeigen und erklären können. |
| Statistische Auswertung der Ergebnisse | ✅ abgedeckt | `02_auswertung.py` (Alpha, logistisches Mixed Model, MNL, Recovery), `06_power_analyse.py`, `08_lagebild_bayes.py` | Masterarbeit (lme4, Kenward-Roger, Bayes-Faktoren) ist der echte Beleg. Offen aus dem Review: Abgleich mit `glmer` fehlt noch (S6). |
| Fachkenntnisse Risiko- und Katastrophenmanagement | ◐ teilweise | Szenarien Stromausfall + Compound Events, Notstrom und Kaskaden (`07`), KAT-Leuchttürme auf der Karte, Lagebild per Bayes (`08`), Gliederung nach Resilienzfähigkeiten | Das Projekt zeigt Methodik, **kein geprüftes Fachwissen**: Die DLR-Bezüge (PreKris, ERIMap, Lichte et al. 2022, Halekotte et al. 2024) sind ehrlich als „nur Titel/Abstract“ markiert, Bevölkerungsschutz-Literatur (BBK, TAB-Bericht) fehlt weiter. Im Gespräch Grundbegriffe sicher erklären können (Risikozyklus, KRITIS-Sektoren, Resilienzfähigkeiten) und offen sagen, dass hier die größte Lücke ist. |
| Erfahrung: Auswirkungen natur-/menschengemachter Ereignisse auf Bevölkerungsverhalten | ◐ teilweise | Hitzewelle (natürlich), Stromausfall/Mobilfunk (technisch); alles **simuliert** | Keine empirische Erfahrung durchs Projekt. Brücke über die Masterarbeit (Furcht, Bedrohungswahrnehmung → PMT) und Kurse (Social Environment and Behaviour, Social Cognition and Affect). |
| Erfahrung: Entwicklung/Modellierung/Simulation sozio-technischer Systeme | ✅ durchs Projekt (als Eigenprojekt) | `abm.py`, `web/`, `st_augustin/`, `07_abhaengigkeiten.py` (Service-Abhängigkeiten, Resilienzkurve) | Als **Eigenprojekt** rahmen, nicht als Berufserfahrung. Jeden Modellschritt selbst erklären können. |
| Deutsch hervorragend, Englisch verhandlungssicher | ✅ (nicht durchs Projekt) | `README_EN.md` zeigt Fachenglisch | Englischsprachiges Studium in den Niederlanden (Bachelor und Master) nennen. |
| Kommunikation, Kooperation, Teamfähigkeit | – nicht durchs Projekt | Demo-Skript zeigt Vermittlungsfähigkeit | Beispiele aus Studium/Beruf. |
| Eigeninitiative | ✅ | das Projekt selbst | – |

### 5.2 „Deine Aufgaben“ (Update gegenüber Abschnitt 2)

| Aufgabe / Frage | Status jetzt | Änderung seit dem Review |
|---|---|---|
| Online-Surveys + Serious Games konzipieren | ✅ (Tool-Umsetzung fehlt, s. o.) | – |
| Nachfrage nach KRITIS-Services (Verkehr, Strom, Gesundheit) | ✅ weitgehend | **Verkehr** jetzt als Autofahrten/Stunde (`07`, `12_verkehrsnachfrage.png`); Gesundheit über Apotheke/Arzt, Medikamente; Heizung. **Stromnachfrage** (z. B. Lastspitze bei Wiederversorgung) weiterhin nicht modelliert. |
| Welche Verhaltensmuster führen zu Engpässen? | ✅ | Pooling-Sensitivität ergänzt (gemeinsamer Topf kippt unter ≈ 0,9 ×, getrennte Schlangen noch bei ≈ 1,1 × Kapazität) – damit ist K2 aus dem Review im Kern erledigt. |
| Statistische Auswertung, konzeptionelle Modelle | ◐ | Konzeptionelles Modell weiter ohne eigenes Dokument (ODD fehlt, S2). |
| Kritikalitätsbewertung, Tipping Points | ✅ | Resilienzkurven (Tiefe, Dauer, Fläche) ergänzt. Hysterese-Test fehlt weiter (S3). |
| Adaptives Verhalten verschiedener Bevölkerungsgruppen | ◐ | Heterogenität im Modell, aber weiterhin **keine Ergebnisse nach Gruppen**. `report/report.md` (Abschnitt 2) nennt „MNL nach Gruppen“ – das deckt die Frage nach Gruppenunterschieden im Verhalten unter Krise nur am Rand ab. |
| Konsekutive Krisen / Compound Events | ◐ | Compound ja; `report/report.md` Zeile 34 führt „Konsekutive Krisen“ als abgedeckt, echte Abfolgen (zweiter Ausfall nach Wiederversorgung, Lernen) gibt es aber nicht. Entweder umformulieren oder ein Szenario ergänzen. |
| Veröffentlichungen, Konferenzen | – fehlt (erwartbar) | Optional: Report als Preprint/Poster-Entwurf oder OSF-Präregistrierung des Fragebogens. |
| Projektkoordination, Drittmittel | – fehlt (erwartbar) | Im Gespräch: Erfahrung mit Projekten/Teams aus Studium oder Beruf. |

### 5.3 Beim Lesen aufgefallen (aktueller Stand)

- **README.md und README_EN.md enthalten unausgefüllte Platzhalter:** `«DAUER»`, `«RESILIENZ_TABELLE»`, `«FAHRTEN»`, `«KIPP_TABELLE»`, `«KIPP_TEXT»`, `«BAYES_TEXT»` (und `_EN`-Varianten). Vermutlich läuft gerade ein Doku-Update; vor dem Versand muss das gefüllt sein.
- **Kipppunkt-Zahl:** `08_lagebild_bayes.py` nennt „≈ 1,3“, frühere Doku „≈ 1,25“. Nach dem Füllen der Platzhalter einmal überall abgleichen (README, Report, Demo-Skript, Anschreiben).
- **Weiterhin offen aus Abschnitt 3:** keine `LICENSE` und kein ODbL-Hinweis für die abgeleiteten Geodaten im Repo-Wurzelverzeichnis (K3), KI-Unterstützung nirgends offengelegt (K4); neu dazugekommen ist `PROMPT_lichte_integration.md`, das man ebenfalls bewusst veröffentlichen oder ausschließen sollte.
