# Methodik-Review des Fragebogens „Verhalten bei einem großflächigen Stromausfall“

**Stand:** 17.12.2026 · Geprüft: [`fragebogen.md`](fragebogen.md), [`sosci_fragen.py`](sosci_fragen.py) (= Live-Projekt in SoSci), [`codebook.md`](codebook.md), Auswertung in `02_auswertung.py`
**Grundlage:** [`methodik_grundlagen.md`](methodik_grundlagen.md). Verweise wie „(G 9)“ meinen Kapitel 9 dort; dort stehen auch alle Quellen mit DOI.
**Status:** Nur Bericht. Am Fragebogen, am Generator, an der XML und am Live-Projekt wurde **nichts** geändert. Jede Änderung muss danach in `fragebogen.md`, `codebook.csv`, `sosci_fragen.py` → `sosci_projekt.xml` → SoSci gleichzeitig passieren.

> **Umsetzungsstand (17.12.2026, Fassung 2 des Fragebogens mit PMT/PADM, ergänzt nach Review 2):**
>
> - **Umgesetzt:**
>   - Empfehlungen 1–7, 11–13 und 19.
>   - 14: Option „anderes“; seit Review 2 wird „tanken“ ohne Auto ausgeblendet.
>   - 9: Vertrauen, Furcht, Belohnungen des Nichtstuns und seit Review 2 die Schutzverantwortung (AK01_07); ohne Vorsorge-Checkliste.
> - **Teilweise:**
>   - 10: Plan und lavaan-Skript (`messmodell_plan.md`, `messmodell_cfa.R`, nicht ausgeführt, R fehlt). Gerechnet wird in 02 durch Thread C.
>   - 16–18: Split-Ballot (Reihenfolge und Polung), Web Probing und Reihenfolge Survey/Spiel stehen im Pretest-Plan; durchgeführt ist noch nichts.
> - **Bewusst nicht umgesetzt:** 8 (itemspezifische Skalen; Marvin hat Zustimmungsskalen 1–5 vorgegeben, Vergleich im Pretest möglich).
> - **Offen:** 15 (Stichprobe, Quoten).
>
> Die Vorfassung liegt in `_archiv/survey_vor_pmt_padm_2026-12-17/`.

---

## 1. Kurzfazit

Der Fragebogen ist für ein Portfolio-Projekt ungewöhnlich gut durchdacht. Seine größte Stärke ist die **Rückverfolgbarkeit**: Jede Frage hat einen klaren Zweck im Modell, und das Codebook zeigt für jeden Parameter, woher er kommt. Randomisierung, Power-Analyse, Ausschlusskriterien und Pretest-Plan sind vorhanden. Das ist mehr, als viele echte Studien vorweisen.

Die Prüfung gegen die Methodenliteratur hat aber **sechs Punkte** gefunden, die vor einem echten Einsatz behoben werden sollten, weil sie die Schlüsse aus den Daten direkt beeinträchtigen:

1. **Die Zeitlogik der Kern-Vignetten passt nicht zu dem, was das Modell daraus macht.** Befragte können keine „Wahrscheinlichkeit pro Stunde“ angeben, und die Situation bleibt über 72 Stunden unrealistisch eingefroren.
2. **Der Compound-Block widerspricht sich selbst**: Die Warnung kommt „über Warn-App“, obwohl das Handynetz ausgefallen ist, und danach wird gefragt, *wie* man von dieser Warnung erfahren würde.
3. **Eine Ausschlussregel nutzt einen Check, der nach der Manipulation liegt** (`AC02`). Das kann die Randomisierung verzerren.
4. **Der Datenschutztext sagt „anonym“**, obwohl Survey und Spiel über einen Code verknüpft werden und Gesundheitsdaten (Art. 9 DSGVO) erhoben werden.
5. **Mehrere PMT-Items messen zwei Dinge auf einmal oder ein Nachbarkonstrukt**; ein Item (`RE01_02`) überschneidet sich fast wörtlich mit der abhängigen Variable.
6. **Die 5×6-Matrix der Vignetten ist auf Smartphones kaum bedienbar.**

Keiner dieser Punkte ist schwer zu beheben. Die Punkte 1 und 2 betreffen aber das Datenformat und damit `02_auswertung.py`, also muss man sie zusammen mit der Auswertung ändern.

**Für die Bewerbung** ist dieser Bericht selbst ein gutes Stück Arbeit zum Vorzeigen: Er zeigt, dass du einen Fragebogen nicht nur bauen, sondern auch methodisch prüfen kannst. Das trifft die Anforderung „Konzeption und Entwicklung strukturierter Online-Surveys“ der Stellenanzeige direkt.

---

## 2. Priorisierte Handlungsempfehlungen

**Priorität 1** = vor jedem echten Feldeinsatz nötig. **Priorität 2** = deutliche Verbesserung, im Pretest klären. **Priorität 3** = sinnvoll, wenn Zeit und Fallzahl reichen.
**Aufwand:** S = Textänderung · M = Änderung an Fragebogen *und* Auswertung · L = neues Designelement.

| # | Prio | Empfehlung | Betrifft | Aufwand | Grundlage |
|---|---|---|---|---|---|
| 1 | **1** | Zeitpunkte der Kern-Vignetten als **Intervalle** fragen („bis zum nächsten Zeitpunkt“) statt „in der Stunde danach“; Auswertung als diskretes Hazardmodell mit Intervalllänge | V, `02_auswertung.py`, `abm.py`-Kalibrierung | M | G 9, G 10 |
| 2 | **1** | Vignettentext zeitlich stimmig machen: Jahreszeit (Winter wie im ABM), Warnung und Nachbarn als *Zustand zum jeweiligen Zeitpunkt* formulieren | V | S–M | G 9 |
| 3 | **1** | Compound-Text bei Netzausfall ohne Warn-App; `KI0s` vor der Nennung der Warnung stellen oder umformulieren; `KT0s` in **allen** vier Bedingungen fragen | K | S | G 1, G 9 |
| 4 | **1** | `AC02` nicht als Ausschlusskriterium nutzen, nur deskriptiv und in einer Sensitivitätsanalyse | Ausschlussregeln, Präregistrierung | S | G 12 |
| 5 | **1** | Datenschutztext: „pseudonymisiert“ statt „anonym“, eigene ausdrückliche Einwilligung für Gesundheitsangaben (`MB04`, `MB07`), Open-Data-Aussage einschränken | E, D, `MB04`, `MB07` | S | G 16 |
| 6 | **1** | PMT-Items umformulieren: ein Inhalt pro Item, einheitlicher Bezug, Konstruktnähe; `RE01_02` ersetzen | P | S | G 5, G 11 |
| 7 | **1** | Vignetten-Matrix für Smartphones umbauen (eine Zeile pro Bildschirm oder Auswahlliste pro Zeile) und im Pretest auf dem Handy testen | V | M | G 13 |
| 8 | 2 | Antwortformat der PMT-Skalen auf **itemspezifische** Skalen umstellen; „weiß nicht“ bei Einstellungsitems streichen | P | S | G 6 |
| 9 | 2 | Fehlende Konstrukte ergänzen: Vertrauen in Behörden/Informationsquellen (PADM), Furcht, Belohnung des Zuhausebleibens; tatsächliches Vorsorgeverhalten als Validierungskriterium | P, M | M | G 4, G 11 |
| 10 | 2 | Auswertung: Zufallseffekt auf Vignettenebene, Slot (Position) als Kovariate, Omega + CFA (WLSMV), Messinvarianz | `02_auswertung.py` | M | G 3, G 8, G 9 |
| 11 | 2 | Ausschlussregeln verfeinern: Ernsthaftigkeit **zu Beginn** fragen, Relative Speed Index statt (oder neben) 40 % des Medians, Straightlining nur als Markierung | D, Z, Präregistrierung | S | G 12 |
| 12 | 2 | Block A ehrlich als **grobe Selbstprognose** behandeln: `AV06` streichen (im Spiel messen), `AV02` entwirren, Werte im ABM als Spannweiten statt Punktwerte nutzen | A, `abm.py`-Doku | S | G 10 |
| 13 | 2 | Merkmale nachschärfen: `MB07` aufteilen, `MB06` durch Frage nach Heizungsart ersetzen, `MA08` trennen (Gebäudetyp / Stockwerk / Aufzug), `MA06` an Destatis-Standards angleichen, `MB03`-Filter technisch umsetzen | M | S | G 5, G 14 |
| 14 | 2 | Antwortoptionen der Vignetten: „etwas anderes“ ergänzen; „tanken“ nur zeigen, wenn Auto vorhanden, oder im Modell entsprechend behandeln | V, K | S–M | G 7 |
| 15 | 2 | Stichprobe: Zugang über probabilistisches Panel prüfen oder gezielte Quoten für Ältere, Pflegehaushalte, Hochhausbewohner | Feldplanung | L | G 2, G 14 |
| 16 | 3 | Split-Ballot im Pretest: PMT vor vs. nach den Vignetten; Ja/Nein vs. Wahrscheinlichkeit (0–100 %) | Pretest | M | G 6, G 8 |
| 17 | 3 | Web Probing: nach einer Vignette offenes „Warum?“-Feld im Pretest | Pretest | S | G 15 |
| 18 | 3 | Reihenfolge Survey ↔ Spiel ausbalancieren (wie in `fragebogen.md` schon angedacht) | S | M | G 8 |
| 19 | 3 | Hinweis auf Hilfsangebote für belastete Teilnehmende in Einleitung und Abschluss | E, Z | S | G 16 |

---

## 3. Gesamtdesign

### 3.1 Was gut ist

- **Theoriebezug und Modellbezug:** Jede Frage ist einem Modellparameter oder einem Zweck zugeordnet (Codebook-Tabelle „Rückverfolgung“). Das ist genau die „Brücke zur agentenbasierten Modellierung“, die die Stellenanzeige beschreibt.
- **Experimentelle Logik:** Warnung und Nachbarn-Anteil sind zufällig zugewiesen, ohne Zurücklegen und balanciert. Damit sind ihre Effekte kausal interpretierbar (G 9).
- **Mehrere Vignetten pro Person** machen den Random Intercept schätzbar und sind durch die Power-Analyse begründet.
- **Zwei Datenquellen** (Absicht im Survey, Verhalten im Spiel) sind die richtige Antwort auf die Intention-Behavior-Lücke (G 10). Das gilt auch als Gegenmittel gegen Common Method Bias (G 7).
- **Ehrlichkeit:** Items sind als „nicht validiert“ markiert, Unsicheres als „im Pretest prüfen“.
- **Datenqualität ist vorab geplant**, mit Präregistrierung. Ward und Meade (2023) empfehlen genau das.

### 3.2 Zeitlogik der Kern-Vignetten (Priorität 1)

**Befund.** Jede Vignette fragt für fünf Zeitpunkte (3, 12, 24, 48, 72 h), was die Person „in der Stunde nach dem jeweiligen Zeitpunkt“ tun würde, unter der Annahme, sie sei „bis dahin noch nicht unterwegs“ gewesen. Das Modell interpretiert die Antwort als **Wahrscheinlichkeit pro Stunde** und interpoliert über `log_stunde`.

**Probleme.**

1. **Das Zeitintervall ist unrealistisch eng.** Niemand kann seriös unterscheiden, ob er „in der Stunde nach 12 Stunden“ oder zwei Stunden später losgehen würde. Befragte beantworten vermutlich eine andere Frage: „Würde ich *ungefähr um diese Zeit* losgehen?“ (G 1, Schritt Verstehen). Werden diese Antworten als Stundenwahrscheinlichkeit verwendet, **überschätzt** das Modell die Losgeh-Rate pro Stunde systematisch, möglicherweise um ein Vielfaches. Das betrifft direkt die Engpässe und Kipppunkte im ABM.
2. **Die Situation bleibt eingefroren.** Bei Typ 1 gibt es nach 72 Stunden immer noch „bisher keine offizielle Warnung“ und „kaum jemand ist unterwegs“. Das ist unplausibel und kann zu Irritation oder Abbrüchen führen (G 9, Plausibilität).
3. **„Bis dahin noch nicht unterwegs“ nach 72 Stunden** ist eine schwer vorstellbare Annahme, gerade für Personen mit wenig Vorrat. Sie ist methodisch aber richtig (das ist die Logik eines Hazardmodells, G 9) und sollte bleiben, nur besser erklärt werden.
4. **Jahreszeit:** Die Kern-Vignette spielt „an einem Werktag im Herbst“, der Compound-Block und das ABM-Szenario im Winter. Dass im Herbst „die Heizung nicht funktioniert“, wiegt weniger schwer als im Winter. Damit misst die Kern-Vignette ein milderes Szenario als das modellierte.
5. **Abhängigkeit der fünf Antworten.** Die fünf Zeilen stehen untereinander; wer bei 24 h „einkaufen“ wählt, wird bei 48 h aus Konsistenzgründen ähnlich antworten (G 8). Das ist kein Fehler, muss aber in der Auswertung als eigene Ebene berücksichtigt werden (siehe 3.6).

**Empfehlung.**

- Frage umstellen auf **Intervalle**: „Der Strom ist seit 3 Stunden weg. Würden Sie **bis zum Ende des ersten Tages (24 Stunden)** Ihre Wohnung verlassen, um sich zu versorgen? Wenn ja, wohin zuerst?“ Die Zeitpunkte werden dann zu Intervallen (0–3, 3–12, 12–24, 24–48, 48–72 h). Das ergibt ein sauberes **diskretes Hazardmodell** (Singer & Willett, 1993): In der Auswertung geht die Intervalllänge als Offset ein (z. B. complementary log-log mit `log(Intervalllänge)`), und daraus lässt sich eine echte Stundenrate für das ABM ableiten.
- Alternative (Priorität 3, im Pretest testen): **Wahrscheinlichkeit** 0–100 % je Intervall (Manski, 2004). Das passt noch besser zu einem Modell, das mit Wahrscheinlichkeiten rechnet.
- **Warnung und Nachbarn als Zustand formulieren**, der zum jeweiligen Zeitpunkt gilt: „Seit heute Morgen gibt es eine offizielle Warnung …“ bzw. „Bis jetzt ist kaum jemand unterwegs.“ Bei langen Intervallen könnte man auch zwei Varianten der Vignette zeigen (z. B. erste 24 h und Tag 2–3), um die Starrheit zu vermeiden. Das ist ein Designschritt, der mit der Power-Analyse abgestimmt werden muss.
- **Jahreszeit auf Winter** stellen (passend zum ABM), mit milder Temperatur in der Kern-Vignette, damit die Kältewelle im Compound-Block der einzige Kälteeffekt bleibt.

**Folgen für die Pipeline.** `daten/survey_long.csv` behält `handeln` und `aktion`, bekommt aber eine Spalte für die Intervalllänge. `01_survey_simulieren.py`, `02_auswertung.py`, `06_power_analyse.py` und das Codebook müssen mit angepasst werden (siehe CLAUDE.md: Datenformate nur mit allen Lesern ändern).

### 3.3 Faktorielles Design

- **Zwei Dimensionen sind sehr wenig.** Befragte merken nach der zweiten Vignette, dass nur Warnung und Nachbarn wechseln. Das kann Antworten in Richtung „erwartete Reaktion“ lenken (Demand-Effekt, G 9). Auspurg und Hinz (2015) diskutieren den Zielkonflikt zwischen Durchschaubarkeit und Überforderung. **Empfehlung (Prio 3):** eine oder zwei weitere, theoretisch relevante Dimensionen ergänzen, die das ABM ohnehin braucht, z. B. *Quelle der Information* (Behörde vs. Radio-Gerücht vs. Nachbarn, PADM) oder *Schlange vor dem Geschäft sichtbar ja/nein* (Umweltsignal). Vorher mit der Power-Analyse prüfen.
- **Soziales Signal:** „Etwa die Hälfte Ihrer Nachbarn ist schon losgegangen“ ist eine Information, die man im echten Leben kaum hätte. Realistischer wäre ein *beobachtbares* Signal („Auf der Straße sehen Sie viele Nachbarn mit Einkaufstaschen“). Das ABM nutzt Schlangen als soziales Signal; die Vignette könnte das direkt spiegeln. Für die Modellparameter (`nachbarn` als Anteil) muss dann eine Zuordnung Text → Anteil festgelegt werden. Im Pretest prüfen, wie Befragte die Prozentangabe verstehen (G 1).
- **Position der Vignette speichern** (Slot 1–3 ist implizit über `VT01x01..03` vorhanden; in der Auswertung aber bisher nicht genutzt) und Positionseffekte prüfen (G 8).
- **Ausschluss nach `AC02`** siehe 3.7.

### 3.4 Compound-Block (Priorität 1)

| Problem | Warum es stört | Empfehlung |
|---|---|---|
| Warnung kommt „über Warn-App, Radio und Lautsprecherwagen“, auch wenn das Netz seit gestern Abend weg ist | Logischer Widerspruch; aufmerksame Befragte stolpern, andere übernehmen die App als Quelle | Bei `netz = 1`: „über Radio und Lautsprecherwagen“; bei `netz = 0`: alle drei Wege |
| `KI0s` fragt, *wie* man von der Warnung erfahren würde, nachdem der Text gesagt hat, dass sie über drei Wege kam | Die Antwort ist vom Text vorgegeben; `reichweite_ohne_netz` wird damit nicht gemessen | Variante A: Warnung im Text nicht nennen und `KI0s` fragen: „Angenommen, die Behörden geben jetzt eine Warnung heraus. Wie würden Sie davon erfahren?“ Variante B: `KI0s` in Block M als allgemeine Frage („Über welche Wege erfahren Sie bei Stromausfall von Warnungen?“) |
| `KT0s` (Vorratsdauer bei Kälte) nur bei Frost | Es gibt keine Vergleichsbedingung; der Quotient `MB03 / KT0s` vermischt Kälte mit „schon 24 h vergangen“ und mit dem Wechsel von allgemeiner zu situativer Frage | `KT0s` in allen vier Bedingungen fragen, dann `kaelte_verbrauch` = Vergleich Frost vs. kein Frost (innerhalb der Person, wenn beide gezogen wurden) |
| `KW0s` „Was würden Sie als Erstes tun …“ direkt nach `KH0s` | Zwei Fragen zur selben Entscheidung mit unterschiedlichen Optionen; Konsistenzdruck | Reihenfolge beibehalten, aber im Pretest prüfen, ob Befragte den Unterschied verstehen; `KW0s`-Option „zu Nachbarn mit Ofen“ ist gut, fehlt aber in `KH0s` |
| Netz-Text „seit gestern Abend“ | Passt nur, wenn die Vignette um 7 Uhr morgens spielt (24 h nach Ausfall um 7 Uhr). Das steht im Compound-Text nicht | Uhrzeit ergänzen: „Es ist 7 Uhr morgens, der Strom ist seit 24 Stunden weg.“ |
| Compound-Vignetten fragen nur einen Zeitpunkt (24 h) mit Einzelauswahl, Kern-Vignetten fünf Zeilen in einer Matrix | Methodenwechsel; Unterschiede zwischen Kern und Compound können am Format liegen | Format angleichen, sobald 3.2 umgesetzt ist (z. B. ein Intervall „in den nächsten 24 Stunden“) |

### 3.5 PMT-Messung

**Konzeptionell.** Die PMT verlangt, dass sich Bewältigungsitems auf **eine benannte Schutzhandlung** beziehen (G 11). `fragebogen.md` nennt sie („sich während des Stromausfalls selbst versorgen“), die Items benennen sie aber unterschiedlich: einmal „mich versorgen“, einmal „Hilfe bekommen“, einmal „Besorgungen erledigen“, einmal „früh losgehen“. Außerdem ist „losgehen“ im Sinne des Modells nicht eindeutig *schützend*: Für Personen mit Vorrat ist Zuhausebleiben die Schutzhandlung. Das sollte in der Doku ausdrücklich stehen; die Frage nach der Richtung von Selbstwirksamkeit (in `fragebogen.md` schon angesprochen) ist berechtigt.

**Fehlende Konstrukte.** Für die Stellenanzeige („Aufbauend auf existierenden Theorien, wie der Protection Motivation Theory“) lohnt sich ein Satz dazu, warum diese fehlen oder eine kurze Messung:

- **Belohnung des Nicht-Handelns** (*maladaptive rewards*), z. B. „Zu Hause zu bleiben ist bequemer und sicherer“ (G 11).
- **Furcht** getrennt von Schweregrad (Witte, 1992). Wichtig für Kipppunkte: Hohe Furcht bei niedriger Wirksamkeit führt eher zu Abwehr als zu Handeln.
- **Vertrauen in Behörden und Informationsquellen** (PADM, Lindell & Perry, 2012). Ohne das lässt sich der Effekt der Warnung nicht nach Personengruppen erklären.
- **Tatsächliches Vorsorgeverhalten** (z. B. Vorrat an Wasser, Bargeld, Taschenlampe, Medikamente), etwa als kurze Checkliste. Das ist ein Verhaltenskriterium zur Validierung der Skalen (G 4) und realistischer als die Schätzung in `MB02`.

**Skalenqualität.** Drei Items pro Skala sind vertretbar, aber dann muss jedes Item sitzen (G 3). Alpha allein reicht nicht; geplant sind schon Omega und CFA (gut). Ergänzen: kategorialer Schätzer (WLSMV), Messinvarianz für Alter und Haushalt mit/ohne Kinder (G 3).

**Antwortformat.** Alle 15 Items sind Zustimmungsitems in dieselbe Richtung. Das macht sie anfällig für Akquieszenz (G 6, G 7), und die Straightlining-Regel kann zwischen „stimmt wirklich überall“ und „klickt durch“ nicht unterscheiden. Die beste Lösung laut Saris et al. (2010) sind **itemspezifische** Skalen; Vorschläge in Abschnitt 4.

**„Weiß nicht“** bei allen PMT-Items: Krosnick et al. (2002) zeigen, dass das die Qualität nicht verbessert. Behalten würde ich es nur bei `VU01_01` (Wahrscheinlichkeitsschätzung über zehn Jahre, bei der echtes Unwissen plausibel ist).

### 3.6 Auswertung (Priorität 2)

`02_auswertung.py` schätzt ein logistisches Mixed Model mit Random Intercept pro Person. Bei echten Daten sollte zusätzlich gelten:

- **Drei Ebenen:** Zeitpunkt in Vignette in Person. Mindestens ein zusätzlicher Random Intercept pro Vignette (`person:vignette`), sonst sind die Standardfehler für `warnung` und `nachbarn` zu klein, weil die fünf Zeilen einer Vignette stärker zusammenhängen als Zeilen verschiedener Vignetten (G 9).
- **Slot** (Position 1–3) und **Vignettentyp der vorherigen Vignette** als Kontrollvariablen, um Carry-over zu prüfen (G 8).
- **Hazard-Struktur** mit Risiko-Set und Intervalllänge, wenn 3.2 umgesetzt wird.
- **Skalen:** Omega, CFA mit WLSMV, Invarianz (G 3).

Für dich als R-Mensch: Das ist mit `lme4::glmer(handeln ~ ... + (1 | person/vignette), family = binomial(link = "cloglog"), offset = log(intervall_h))` und `lavaan::cfa(..., ordered = TRUE)` direkt umsetzbar. In Python bietet `BinomialBayesMixedGLM` mehrere Varianzkomponenten (`vc_formulas`), aber keinen Offset; für die Hazard-Variante wäre R oder ein Bayes-Paket (z. B. `bambi`) einfacher.

### 3.7 Datenqualität und Ausschlüsse

| Regel heute | Problem | Empfehlung |
|---|---|---|
| Ausschluss, wenn `AC01` **und** `AC02` falsch | `AC02` kommt *nach* der Manipulation und fragt genau nach dem manipulierten Merkmal (Warnung). Ob jemand die Warnung erinnert, kann davon abhängen, welche Bedingung er hatte. Ausschluss danach kann die Randomisierung brechen (Aronow, Baron & Pinson, 2019; Montgomery, Nyhan & Torres, 2018) | Hauptanalyse: Ausschluss nur nach `AC01` (liegt *vor* der Manipulation) plus Geschwindigkeit plus Ernsthaftigkeit. `AC02` nur als Manipulationscheck berichten und in einer Sensitivitätsanalyse nutzen |
| `ZE01` (Ernsthaftigkeit) am Ende | Reips empfiehlt die Frage am Anfang, wo sie auch Abbruch vorhersagt; am Ende ist sie für Personen, die schon durchgeklickt haben, leicht zu „lügen“. Wo Aust et al. (2013) sie stellten, **zu prüfen** | Zusätzlich auf der ersten Seite fragen („Ich möchte ernsthaft teilnehmen“ / „Ich möchte mich nur umschauen“), `ZE01` am Ende behalten |
| Speeder: unter 40 % des Medians | Willkürliche Grenze; Gesamtzeit verdeckt, wenn nur einzelne Seiten überflogen werden | Relative Speed Index nach Leiner (2019), den SoSci Survey selbst berechnet (`TIME_RSI`; Variablenname **zu prüfen**). Grenze vorab festlegen |
| Straightlining über 15 PMT-Items | Ohne umgepolte Items ist Gleichförmigkeit kein klares Signal (G 7). Außerdem verteilen sich die Items auf zwei Seiten und fünf Fragen | Nur markieren (wie geplant), zusätzlich Longstring-Index pro Seite (Curran, 2016) |
| `AC01` mitten in der PMT-Seite | Gut platziert (vor der Manipulation). Die Formulierung „Damit wir sehen, dass Sie aufmerksam lesen“ ist üblich; Gummer, Roßmann und Silber (2021) haben solche Items untersucht | Beibehalten. Kung, Kwok und Brown (2018) fanden keine Beeinträchtigung der Skalen durch solche Checks |

### 3.8 Fragereihenfolge

Die PMT-Skalen stehen vor den Vignetten. Das ist richtig, weil sie als Personenmerkmale gedacht sind und nicht von der Manipulation beeinflusst werden dürfen (G 8). Der Preis: 15 Aussagen über die Bedrohlichkeit eines Stromausfalls können die Vignettenantworten in Richtung „losgehen“ verschieben (Priming). Weil das alle Bedingungen gleich trifft, bleiben die **Effekte** von Warnung und Nachbarn unverzerrt, das **Niveau** aber nicht. Da das ABM auch das Niveau nutzt (Intercept), lohnt ein Split-Ballot im Item-Pretest (Empfehlung 16).

Block A (Selbstprognosen) steht am Ende, wo laut Galesic und Bosnjak (2009) die Antwortqualität am niedrigsten ist. Diese Fragen ersetzen aber wichtige ABM-Annahmen. **Empfehlung:** Block A vor Block K setzen oder die Reihenfolge K/A zufällig variieren.

### 3.9 Web- und Smartphone-Tauglichkeit (Priorität 1)

Die Vignetten-Matrix hat fünf Zeilen und sechs Spalten mit Texten („Apotheke / Arzt“, „Gebiet verlassen“). Auf einem Smartphone im Hochformat ist das ohne horizontales Scrollen kaum darstellbar; SoSci bricht Matrizen mobil zwar um, aber die Darstellung muss getestet werden. Matrizen fördern außerdem Straightlining (Couper et al., 2013; Liu & Cernat, 2018). **Empfehlung:** pro Zeitpunkt eine Einfachauswahl (untereinander) oder eine Auswahlliste je Zeile; im technischen Pretest mindestens drei Smartphones testen (Antoun et al., 2018).

### 3.10 Antwortoptionen der Vignetten

- **Primacy:** „Ich bleibe zu Hause“ steht in jeder Liste ganz vorn. Bei visuell präsentierten Listen werden frühe Optionen häufiger gewählt (Krosnick & Alwin, 1987). Für *diese* Option ist eine feste erste Position trotzdem sinnvoll (sie ist der logische Ausgangspunkt). Die Optionen 1–5 könnten aber rotiert werden, damit die Reihenfolge der Ziele nicht die Aktionswahl (MNL) beeinflusst.
- **„Etwas anderes“ fehlt.** Erzwungene Wahl verteilt diese Personen auf die vorhandenen Optionen. Empfehlung: „Ich würde etwas anderes tun“ ergänzen und im Modell als eigene Kategorie oder als fehlend behandeln.
- **„Tanken“ ohne Auto:** Personen ohne Auto (`MA04 = 0`) können diese Option wählen. Das MNL hat zwar `auto` als Prädiktor, aber Antworten ohne Auto sind Messfehler. Empfehlung: Option bei `MA04 = 0` ausblenden (in SoSci per PHP möglich) und im Modell als nicht verfügbare Alternative behandeln.
- **Soziale Erwünschtheit:** „Gebiet verlassen“ und „tanken“ könnten als egoistisch erscheinen (G 7). In der Einleitung steht schon „keine richtigen oder falschen Antworten“; das reicht als Gegenmaßnahme im Online-Format vermutlich.

### 3.11 Stichprobe

Online-Access-Panels decken Ältere, Menschen ohne Internet und Pflegebedürftige schlecht ab. Genau diese Gruppen sind bei einem Stromausfall am verletzlichsten und für die Engstelle Apotheke/Arzt (siehe Kipppunkte) entscheidend. Gewichtung nach Alter, Geschlecht und Bildung behebt das nicht zuverlässig (Cornesse et al., 2020). **Empfehlung:** In der Doku benennen, für welche Aussagen die Stichprobe taugt (Effekte von Warnung und Nachbarn eher ja, absolute Anteile eher nein), und für eine echte Studie ein probabilistisches Panel oder Quoten/Oversampling für vulnerable Gruppen planen.

### 3.12 Datenschutz und Ethik (Priorität 1)

| Stelle | Befund | Empfehlung |
|---|---|---|
| Einleitung: „Sie ist anonym; Ihre Antworten lassen sich nicht auf Ihre Person zurückführen.“ | Mit Teilnahmecode für das Spiel sind die Daten **pseudonymisiert** (Art. 4 Nr. 5 DSGVO), nicht anonym. Dazu kommen genaues Alter, PLZ-Region, Haushaltsgröße, Kinder und Gesundheitsmerkmale, die in Kombination re-identifizierend sein können | „Ihre Antworten werden ohne Namen gespeichert (pseudonymisiert).“ Für Open Data: Alter in Gruppen, PLZ-Region und Gesundheitsangaben vor Veröffentlichung prüfen |
| `MB04`, `MB07` | Gesundheitsdaten nach Art. 9 DSGVO | Eigene, ausdrückliche Einwilligung (z. B. Zusatzsatz im Einwilligungstext oder eigene Zustimmungsfrage); „keine Angabe“ beibehalten (ist schon vorhanden, gut) |
| `EI01` | Drei Aussagen in einer Antwort (gelesen, mindestens 18, einverstanden) | Rechtlich verbreitet und vertretbar; Alter wird über `MA01` (min. 18) ohnehin geprüft. Bei Art.-9-Einwilligung aber separat |
| „bis dahin gegebene Antworten werden dann nicht ausgewertet“ | Gut. Fehlt: Was passiert mit Widerruf *nach* Abschluss? Bei pseudonymen Daten ist Löschung über den Code möglich | Satz ergänzen, wie ein Widerruf nach Abschluss funktioniert |
| Belastung | Szenario kann bei Menschen mit Beatmung oder Dialyse Angst auslösen | Am Ende Hinweis auf BBK-Ratgeber ist da (gut); ergänzen: Hinweis, dass man Fragen überspringen kann, und eine Kontaktadresse |
| Live-Projekt | Der Datenschutztext in SoSci sagt korrekt „Demonstration ohne Auswertung“ | Gut so; vor echtem Einsatz durch vollständigen Text ersetzen und mit der Datenschutzstelle abstimmen |

---

## 4. Frage für Frage

**Bewertung:** ok = kann so bleiben · anpassen = kleine Änderung empfohlen · kritisch = vor Einsatz ändern.

### Block E und D – Einleitung und Einwilligung

| Kennung | Bewertung | Befund | Empfehlung |
|---|---|---|---|
| Einleitung | anpassen | „anonym“ (siehe 3.12); „etwa 15 Minuten“, eigene Schätzung 15–17 min | „pseudonymisiert“; Dauer nach Pretest ehrlich angeben (zu niedrige Angabe erhöht Abbrüche) |
| `EI01` | anpassen | Drei Inhalte in einer Antwort | Art.-9-Einwilligung separat (3.12) |

### Block M – Merkmale

| Kennung | Bewertung | Befund | Empfehlung |
|---|---|---|---|
| `MA01` Alter | ok | Genaues Alter ist für das Modell nützlich (`alter_10`) | Für Open Data in Gruppen veröffentlichen |
| `MA02` Haushaltsgröße | ok | Formulierung entspricht gängiger Praxis | – |
| `MA03` Kinder < 14 | ok | Klar | Prüfen, ob für das Modell auch Pflegebedürftige im Haushalt relevant sind (siehe Ergänzungen) |
| `MA04` Auto | ok | „bei Bedarf nutzen“ ist gut | Wird für Filter in V/K empfohlen (3.10) |
| `MA05` Geschlecht | ok | Entspricht aktueller Praxis | – |
| `MA06` Schulabschluss | anpassen | Kategorien weichen von den Demographischen Standards (Destatis, 2016) ab; es fehlen z. B. Abschluss der Polytechnischen Oberschule und „anderer Abschluss“; Fachhochschulreife und Abitur sind zusammengelegt | Kategorien aus den Demographischen Standards übernehmen, damit nach Mikrozensus gewichtet werden kann |
| `MA07` PLZ (2 Ziffern) | ok | Grob genug für Datenschutz, fein genug für Region | Für räumliches ABM (St. Augustin) wäre die 3. Ziffer nützlich; Abwägung mit Datenschutz |
| `MA08` Wohnform | anpassen | Vermischt Gebäudetyp und Stockwerk („Hochhaus ab 5. Stock“: Gebäude oder Wohnung?); für Stromausfall zählt vor allem **Stockwerk und Aufzug** (Wasserdruck, Treppen) | Aufteilen: Gebäudetyp · Stockwerk der Wohnung · Aufzug nötig ja/nein |
| `MB01` Erfahrung > 24 h | ok | Klar, mit „weiß nicht“ | Nützlich als Validierungsvariable (Erfahrung → Vulnerabilität, Grothmann & Reusswig, 2006) |
| `MB02` Vorrat (Tage) | anpassen | Schwierige Schätzung (G 1); viele werden runden oder raten | Ergänzen durch Checkliste konkreter Vorräte (Wasser, haltbare Lebensmittel, Bargeld, Medikamente für x Tage); `MB02` als Gesamturteil behalten |
| `MB03` Vorrat ohne Strom | kritisch (technisch) | Filter „nur wenn `MB02` > 0“ ist im Generator **nicht umgesetzt** (`MB02` und `MB03` stehen auf derselben Seite, kein PHP-Filter); „davon“ setzt voraus, dass `MB02` gelesen wurde | Entweder `MB03` auf eigene Seite mit Filter oder Filter entfernen und in der Auswertung `MB03 ≤ MB02` prüfen; Formulierung „Wie viele dieser Tage …“ |
| `MB04` Medikamente | anpassen | Gesundheitsdatum (Art. 9). „Regelmäßig“ trifft auf sehr viele zu; für das Modell zählt eher, wie lange der Vorrat reicht | Nachfrage: „Für wie viele Tage haben Sie diese Medikamente vorrätig?“ |
| `MB05` Radio | ok | Klar, Beispiele helfen | – |
| `MB06` Heizen ohne Strom | anpassen | Viele wissen nicht, dass Gas-/Ölheizungen Strom brauchen (schon in `fragebogen.md` erkannt) | Nach Heizungsart fragen (Gas-/Öl-Zentralheizung, Fernwärme, Wärmepumpe, Nachtspeicher, Holz-/Kaminofen, sonstiges) und `heizung_ohne_strom` daraus ableiten |
| `MB07` Geräte / gekühlte Medikamente | kritisch | Zwei verschiedene Inhalte mit verschiedenen Folgen im Modell: Geräte brauchen *Strom* (Notstrom, Abreise), gekühlte Medikamente brauchen die *Apotheke* | In zwei Fragen aufteilen |

### Block P – PMT-Skalen

Vorschläge für itemspezifische Antwortskalen: **Schweregrad** „überhaupt nicht schwerwiegend … äußerst schwerwiegend“; **Vulnerabilität** „sehr unwahrscheinlich … sehr wahrscheinlich“; **Selbstwirksamkeit** „sicher nicht … ganz sicher“; **Handlungswirksamkeit** „hilft überhaupt nicht … hilft sehr“; **Handlungskosten** „überhaupt nicht aufwendig … sehr aufwendig“. Formulierungen im kognitiven Pretest prüfen.

| Kennung | Bewertung | Befund | Vorschlag (Entwurf, im Pretest prüfen) |
|---|---|---|---|
| `SW01_01` | ok | Klar, Bezug „mein Haushalt“ | – |
| `SW01_02` | anpassen | Drei Inhalte (Essen, Wasser, Medikamente) plus zwei Wertungen („schnell“, „ernsthaft“) | „Ohne Strom wäre die Versorgung meines Haushalts mit dem Nötigsten (Essen, Trinkwasser) nach wenigen Tagen gefährdet.“ Medikamente als eigenes Item, falls gewünscht |
| `SW01_03` | anpassen | Bezug wechselt zu „für mich“; „ernste Bedrohung“ liegt näher an Furcht als an Schweregrad | „Ein dreitägiger Stromausfall hätte für meinen Haushalt ernste gesundheitliche Folgen.“ (deckt den Gesundheitsaspekt ab) |
| `VU01_01` | ok | Klassische Vulnerabilitätsfrage mit Zeitrahmen | „weiß nicht“ hier behalten |
| `VU01_02` | anpassen | Vergleichsurteil („stärker als die meisten“); misst eher Verletzlichkeit (Ressourcen) als Eintrittswahrscheinlichkeit, und vergleichende Urteile sind anfällig für unrealistischen Optimismus (**zu prüfen**, Literatur zu *comparative optimism*) | Entweder als eigene Variable „relative Verletzlichkeit“ führen oder ersetzen durch „Es ist wahrscheinlich, dass mein Wohnort bei einem großflächigen Stromausfall mehrere Tage ohne Strom wäre.“ |
| `VU01_03` | anpassen | Fragt nach Deutschland, nicht nach der eigenen Betroffenheit | „Ich halte es für realistisch, dass ich selbst einmal einen mehrtägigen Stromausfall erlebe.“ |
| `AC01_01` | ok | Instructed Response Item vor der Manipulation | Beibehalten |
| `SE01_01` | anpassen | Drei Objekte (Lebensmittel, Wasser, Medikamente) | „Ich traue mir zu, während eines mehrtägigen Stromausfalls das Nötigste (Lebensmittel, Trinkwasser) außer Haus zu besorgen.“ |
| `SE01_02` | anpassen | Zwei Inhalte (versorgen *oder* Hilfe bekommen); „Hilfe“ gehört eher zur Anlaufstelle | „Ich wüsste, wo in meiner Umgebung ich mich während eines Stromausfalls versorgen könnte.“ |
| `SE01_03` | anpassen | Drei Bedingungen (Karte, Handy, Navigation) | Aufteilen oder fokussieren: „Ich könnte nötige Besorgungen auch ohne Handy und Kartenzahlung erledigen.“ Zusätzlich neues Item zur körperlichen Fähigkeit: „Ich wäre körperlich in der Lage, Besorgungen zu Fuß zu erledigen.“ (wichtig für Ältere) |
| `RE01_01` | ok | Benennt Handlung und Wirkung | – |
| `RE01_02` | **kritisch** | „lohnt es sich, früh loszugehen, statt abzuwarten“ ist fast dieselbe Aussage wie die abhängige Variable (früh in den Vignetten losgehen). Der Zusammenhang wäre dann teils tautologisch (Kriteriumskontamination, G 4) | Ersetzen: „Wer sich während eines Stromausfalls selbst versorgt, kommt besser durch die Krise als jemand, der auf Hilfe wartet.“ (Wirksamkeit statt Zeitpunkt) |
| `RE01_03` | ok | „Selbst aktiv werden“ ist etwas vage | Im Pretest prüfen, was Befragte darunter verstehen |
| `RC01_01` | ok | Klassisches Kostenitem | – |
| `RC01_02` | anpassen | „Sorge … in gefährliche Situationen zu geraten“ misst Angst/Risikowahrnehmung, nicht Kosten der Handlung | „Unterwegs zu sein wäre während eines Stromausfalls für mich gefährlich (z. B. Dunkelheit, Verkehr ohne Ampeln).“ |
| `RC01_03` | anpassen | „würden mich davon abhalten loszugehen“ ist eine Verhaltensabsicht, keine Kostenbewertung; überlappt mit `AV01` | „Lange Wartezeiten vor Geschäften oder Apotheken wären für mich eine große Belastung.“ |

### Block V – Kern-Vignetten

| Element | Bewertung | Befund | Empfehlung |
|---|---|---|---|
| Instruktion V1 | anpassen | Sagt „ob Sie … Ihre Wohnung verlassen würden“, die Antwort fragt aber auch „wohin“ | „… ob Sie Ihre Wohnung verlassen würden und wohin Sie zuerst gehen würden.“ |
| Vignettentext | **kritisch** | Herbst statt Winter; Situation über 72 h eingefroren (3.2) | Winter, Zustand je Zeitpunkt formulieren |
| „Das Handynetz funktioniert noch, ist aber oft überlastet“ | ok | Realistisch (vgl. Petermann et al., 2011, Details **zu prüfen**) | Im Compound-Block ist „funktioniert noch“ die Kontrollbedingung; Formulierung angleichen |
| `{WARNUNG}` Stufe 1 | ok | Klar, nennt Quelle und Dauer | Im Pretest prüfen, ob „voraussichtlich mehrere Tage“ als Warnung oder als Information verstanden wird |
| `{NACHBARN}` | anpassen | Anteil ist nicht beobachtbar (3.3) | Beobachtbares Signal formulieren, Zuordnung zu Anteilen festlegen |
| `VH0s_01..05` Zeitpunkte | **kritisch** | „In der Stunde danach“ (3.2) | Intervalle |
| Antwortspalten | anpassen | Primacy, fehlende Option „etwas anderes“, „tanken“ ohne Auto (3.10); Matrix mobil schwer (3.9) | siehe 3.9, 3.10 |
| `AC02` | anpassen | Guter Manipulationscheck, aber nicht als Ausschlusskriterium (3.7). Prüft nur Warnung, nicht Nachbarn | Behalten, nicht zum Ausschluss nutzen; optional zweite Frage zu Nachbarn |

### Block K – Compound-Vignetten

| Kennung | Bewertung | Befund | Empfehlung |
|---|---|---|---|
| Vignettentext | **kritisch** | Warn-App trotz Netzausfall; Uhrzeit fehlt (3.4) | siehe 3.4 |
| `KH0s` | anpassen | Anderes Format als Kern-Vignette (3.4) | Format angleichen |
| `KS0s` | ok | Einzelitem für situative Bedrohung, passend für eine Differenz Frost − kein Frost | Itemspezifische Skala ist schon umgesetzt, gut |
| `KI0s` | **kritisch** | Antwort durch Text vorgegeben (3.4) | Umformulieren oder verlagern |
| `KN0s` | anpassen | Option „keine Angabe“ ist hier unnötig (nicht sensibel), „ich wüsste es nicht“ reicht | „keine Angabe“ streichen |
| `KA0s` | anpassen | Suggestiv: „weil Sie nicht anrufen können“ liefert den Grund mit | „Angenommen, Sie oder jemand in Ihrem Haushalt bräuchte ein Rezept oder ärztlichen Rat. Was würden Sie tun?“ mit Optionen inkl. „persönlich zur Apotheke/Praxis gehen“ |
| `KT0s` | **kritisch** | Nur bei Frost, keine Vergleichsbedingung (3.4) | In allen Bedingungen fragen |
| `KW0s` | ok | Sinnvolle Optionen | Option „zu Nachbarn mit Ofen“ auch im Modell abbilden oder als „zu Hause/in der Nachbarschaft“ zusammenfassen |

### Block A – Verhalten unterwegs und danach

Alle Fragen in diesem Block sind **Selbstprognosen über eine ungewohnte Situation** (G 10). Sie sind besser als reine Annahmen, aber deutlich unsicherer als die Vignetteneffekte. Im ABM sollten sie als Spannweite (z. B. Interquartilsabstand) in Sensitivitätsanalysen eingehen, nicht als Punktwert.

| Kennung | Bewertung | Befund | Empfehlung |
|---|---|---|---|
| Einleitungstext | ok | Klarer Rahmen (Tag 1, beim Einkaufen) | – |
| `AV01` Wartezeit | ok | Kategorien gut gewählt, offene Obergrenze ist üblich | Im Spiel zusätzlich messen (Verhalten statt Prognose) |
| `AV02` erneuter Versuch | anpassen | „sofort woanders“ mischt Ort und Zeit | Zwei Teile: „Würden Sie es woanders versuchen?“ und „Wann würden Sie es frühestens wieder versuchen?“ |
| `AV03` Tage einkaufen | ok | Klar | Ergänzen: „falls es keine Mengenbegrenzung gibt“, sonst raten Befragte über Rationierung |
| `AV04` erneut losgehen | ok | Kategorien klar | – |
| `AV05` Vorräte aufgebraucht | ok | Kategorien klar; Umrechnung in Stundenwahrscheinlichkeit ist im Codebook dokumentiert | – |
| `AV06` Erinnerung an Nachbarn | **streichen** | Fragt nach einem inneren Gedächtnisprozess, zu dem Menschen keinen Zugang haben (Nisbett & Wilson, 1977). Im Codebook steht schon „besser im Serious Game messen“ | Im Spiel messen; Frage streichen spart Zeit |
| `AV07` Tanken vor Abfahrt | ok | Mit Filter auf Autobesitz | – |

### Block S und Z

| Kennung | Bewertung | Befund | Empfehlung |
|---|---|---|---|
| `SG01` Teilnahmecode | anpassen | In `sosci_fragen.py` gibt es nur den Textbaustein `spielcode` mit dem Platzhalter `%code%`. Er ist auf keiner Seite eingebunden, und nirgends wird ein Code erzeugt oder gespeichert (in der Demo bewusst, „Spiel nicht verknüpft“) | Für eine echte Erhebung: Code erzeugen, als interne Variable speichern, anzeigen und an die Spiel-URL hängen; sonst ist keine Verknüpfung und damit keine Schätzung von `game_verschiebung` möglich |
| `SG02` Spiel ja/nein | anpassen | Selbstselektion: Wer spielt, unterscheidet sich vermutlich von wer nicht spielt. Für `game_verschiebung` ist das ein Problem (das Projekt kennt den Selektionseffekt schon aus der Simulation) | Für die echte Studie: Spiel als festen Teil der Studie (mit Vergütung) statt freiwilliger Zugabe; oder Selektion mit Personenmerkmalen modellieren |
| `ZE01` Ernsthaftigkeit | anpassen | Am Ende (3.7) | Zusätzlich auf Seite 1 |
| `ZE02` Anmerkungen | ok | Nützlich für Pretest | – |
| Abschlusstext | anpassen | Aufklärung über Zufallsvariation ist gut (Debriefing) | Hilfsangebot und Kontakt ergänzen; BBK-Link vor Einsatz eintragen und prüfen |

---

## 5. Ergänzungen zum Pretest-Plan

Der Plan in `fragebogen.md` ist gut. Ergänzen würde ich:

1. **Kognitive Interviews gezielt einsetzen** (Willis, 2005; Lenzner, Neuert & Otto, 2016). Die riskantesten Stellen für Probing:
   - „Was haben Sie sich unter ‚in der Stunde nach 12 Stunden‘ vorgestellt?“ (zeigt, ob die Stundenlogik funktioniert)
   - „Was bedeutet für Sie ‚etwa die Hälfte Ihrer Nachbarn ist losgegangen‘? Woher wüssten Sie das?“
   - „Was ist für Sie eine ‚Anlaufstelle‘?“
   - Bei `MB06`: „Wie wird Ihre Wohnung geheizt? Braucht die Heizung Strom?“
   - Bei SE/RE/RC: Paraphrasieren lassen, um Konstruktnähe zu prüfen
2. **Gezielt rekrutieren:** mindestens zwei Personen über 70, eine Person mit medizinischem Gerät im Haushalt (mit Rücksicht auf Belastung), eine Person in einem Hochhaus.
3. **Web Probing im Item-Pretest** (Behr et al., 2017): nach der ersten Vignette „Warum haben Sie sich so entschieden?“
4. **Split-Ballot im Item-Pretest** (n ≈ 100 reicht nicht für Effektgrößen, aber zeigt grobe Unterschiede): PMT vor vs. nach Vignetten; Ja/Nein vs. Wahrscheinlichkeit.
5. **Technischer Pretest** auf mindestens drei Smartphones; Prüfung, ob `SG01` im Export steht und ob `MB03`-Filter funktioniert.
6. **Präregistrierung** erst nach dem Pretest, mit den angepassten Ausschlussregeln aus 3.7.

---

## 6. Was das für die Bewerbung heißt

Drei Punkte aus diesem Bericht lassen sich im Gespräch gut erzählen, weil sie zeigen, dass du über die Werkzeuge hinaus denkst:

1. **Messung und Modell müssen zusammenpassen.** Eine Vignette über „die nächste Stunde“ liefert keine Stundenrate, auch wenn das Modell eine braucht. Die Lösung ist ein Hazard-Design mit definierten Intervallen.
2. **Vignetten taugen für Effekte, weniger für Niveaus** (Hainmueller et al., 2015). Deshalb kombiniert das Projekt sie mit einem Serious Game, und `game_verschiebung` ist im Kern eine Schätzung der Intention-Behavior-Lücke.
3. **Ausschlüsse nach einem Manipulationscheck können ein Experiment verzerren** (Aronow et al., 2019). Das ist ein Punkt, den viele übersehen.

---

## 7. Nächster Schritt

Wenn du die Empfehlungen freigibst, würde ich in dieser Reihenfolge vorgehen, jeweils synchron in `fragebogen.md`, `codebook.csv`, `sosci_fragen.py`, `sosci_projekt.xml` und im Live-Projekt:

1. **Reine Textänderungen ohne Formatwechsel** (Empfehlungen 3 teilweise, 5, 6, 8, 11, 12, 13, 19). Die Pipeline bleibt unverändert.
2. **Zeitlogik und Matrix** (Empfehlungen 1, 2, 7, 14) zusammen mit `01_survey_simulieren.py`, `02_auswertung.py` und `06_power_analyse.py`, weil sich das Datenformat ändert. `./alles_ausfuehren.sh` muss danach durchlaufen.
3. **Neue Konstrukte und Designelemente** (Empfehlungen 9, 15–18) nach Abwägung von Länge und Fallzahl.
