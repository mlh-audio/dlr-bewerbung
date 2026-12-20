# Fragebogen: Verhalten bei einem großflächigen Stromausfall

**Arbeitstitel:** „Wenn der Strom weg ist – Ihre Entscheidungen im Ernstfall“
**Stand:** 17.12.2026 · Fassung 2 (PMT vollständig + PADM, Methodik-Review umgesetzt) · Entwurf für Pretest
**Dazu:** [`codebook.md`](codebook.md) / [`codebook.csv`](codebook.csv) · verbindliche Pipeline-Schnittstelle [`variablen_pmt_padm.md`](variablen_pmt_padm.md) · Begründungen [`methodik_review.md`](methodik_review.md) und [`methodik_grundlagen.md`](methodik_grundlagen.md) · maschinenlesbare Fassung [`sosci_fragen.py`](sosci_fragen.py) (daraus `sosci_projekt.xml`)

> **Hinweis zum Projekt:** Dieser Fragebogen ist der Entwurf für eine *echte* Erhebung. Alle Daten, die das Projekt
> bisher auswertet (`daten/*.csv`), sind **simuliert** (`01_survey_simulieren.py`). Die Items sind eigene Formulierungen
> in Anlehnung an die Protection Motivation Theory (Rogers 1975, 1983) und das Protective Action Decision Model
> (Lindell & Perry 2012). Sie sind **nicht validiert** und müssen vor dem Einsatz in einem Pretest (kognitive Interviews,
> Itemanalyse, CFA) geprüft werden. Die Fragetexte in den Tabellen unten werden aus `sosci_fragen.py` erzeugt und sind
> deshalb mit dem SoSci-Projekt identisch. Die Vorfassung liegt in `_archiv/survey_vor_pmt_padm_2026-12-17/`.

---

## Theoretischer Rahmen in einem Absatz

Das **PADM** beschreibt den Weg von einem Hinweis zur Handlung: Umweltreize, soziale Reize und Warnungen müssen
*empfangen*, *beachtet* und *verstanden* werden; danach bewertet die Person Bedrohung, Schutzmöglichkeiten und die
beteiligten Akteure, sucht gegebenenfalls weitere Informationen und entscheidet, beeinflusst von situativen Förderern und
Hindernissen. Die **PMT** beschreibt die Bewertung in der Mitte dieser Kette: Bedrohungseinschätzung (Schwere,
Verwundbarkeit, abzüglich der Belohnungen des Nichtstuns) und Bewältigungseinschätzung (Wirksamkeit der Maßnahme,
Selbstwirksamkeit, abzüglich der Kosten) führen zu einer adaptiven oder maladaptiven Reaktion. Der Fragebogen misst jedes
Glied dieser Kette:

| Glied der Kette | Theorie | Messung |
|---|---|---|
| Hinweisreize: Umwelt, Nachbarn, Warnung | PADM | Vignettenfaktoren `umwelt`, `nachbarn`, `warnkanal`, Dauer (Zeiträume) |
| Empfang über Kanäle | PADM | WK01 (7 Kanäle), Compound KI0s (bei Netzausfall) |
| Beachten, Verstehen | PADM | BA01, VS01 |
| Wahrnehmung der Akteure | PADM | AK01 (Behörden, Feuerwehr/THW, Medien × Vertrauen, Expertise; Schutzverantwortung der Behörden AK01_07) |
| Bedrohungseinschätzung | PMT | SW01, VU01, BE01 (+ FU01 Furcht) |
| Bewältigungseinschätzung | PMT | RE01, SE01, RC01 |
| Informationssuche | PADM | IS01 (3 Items), IQ01, Reaktion „informieren“ (RK0s) |
| Entscheidung / Reaktion | PMT/PADM | VH01–VH15 (losgehen, wohin), RK01–RK03 (adaptiv / informieren / abwarten / maladaptiv) |
| Förderer, Hindernisse | PADM | MA04 Auto, MA09 Mobilität, MA10 Bus/Bahn, MA11 Pflege, MB07/MB08 Abhängigkeit von Strom |

## Aufbau auf einen Blick

| Seite | Block | Inhalt | Wofür im Modell |
|---|---|---|---|
| 1 | E | Einleitung, Ernsthaftigkeit ZS01 | Datenqualität |
| 2 | D | Datenschutz, Einwilligung EI01, Einwilligung Gesundheitsdaten EI02 | Filter |
| 3–5 | M | Person, Haushalt, Förderer/Hindernisse, Lebensmittelvorrat, Heizung, Gesundheit (nur mit EI02) | Agenten-Eigenschaften, Gewichtung |
| 6 | VO | Vorsorge nach BBK-Checkliste: Trinkwasser, Bargeld, Ausstattung, Medikamentenvorrat | Vorräte nach Kategorien, `bbk_index` |
| 7 | P1 | PMT Bedrohung: SW01, VU01, BE01, FU01 + Aufmerksamkeitscheck AC01 | `bedrohung`, `furcht` |
| 8 | P2 | PMT Bewältigung: RE01, SE01, RC01 | `bewaeltigung` |
| 9–10 | W | PADM: Warnkanäle, Beachten, Verstehen, Akteure, Informationssuche | `padm.*` |
| 11–15 | V | Instruktion, Kern-Vignetten (3 von 32) je 5 Zeiträume + Gesamtreaktion, Manipulationscheck AC02 | `handeln`, `aktion`, `reaktion` |
| 16 | A | Verhalten unterwegs und danach (vor Block K, damit nicht am Ende) | Annahmen in `STANDARD_SZENARIO` |
| 17–18 | K | Compound-Vignetten Handynetz × Kältewelle (2 von 4) | Compound-Annahmen |
| 19–20 | H | Soziales Netz (OSSS-3, LSNS-6, Netzstruktur) und Hilfe im Stromausfall (seit 19.12.2026) | Netz V2: Schichten, Isolation, `hilfe_*`, `nachsehen_*` |
| 21–23 | N, S, Z | Akutfall, Anlaufstelle, Serious Game (+ Teilnahmecode), Abschluss, Code-Anzeige und Aufklärung | Akutfälle, Verknüpfung, Datenqualität |

**Gesamtdauer:** ca. 20 Minuten (Fassung 1: 15–17 min; im Pretest messen, ggf. FU01 oder Block A kürzen).
**Zielgruppe:** Erwachsene ab 18 Jahren in Deutschland. Online-Access-Panels decken Ältere und Pflegehaushalte schlecht ab (Methodik-Review 3.11): Quoten oder probabilistisches Panel prüfen.
**Fallzahl:** `06_power_analyse.py` (bisher für 8 Vignettentypen gerechnet; mit 32 Typen und Intervall-Design neu rechnen).

### Schreibweise

- **`SW01_02`** = Variablenkennung nach SoSci-Schema (Frage + Item).
- Fehlende Werte: `-9` = weiß nicht / keine Angabe, `-1` = nicht gezeigt (Filter).
- **Antwortformat PMT/PADM-Skalen:** 5-stufige Zustimmungsskala, alle Stufen beschriftet: {{LIKERT}}. „weiß nicht“ nur bei VU01 (dort ist echtes Unwissen plausibel; Krosnick et al. 2002). Items innerhalb einer Frage in zufälliger Reihenfolge.
- Item-spezifische Antwortskalen (Saris et al. 2010) wären methodisch etwas besser; für diese Fassung ist auf Marvins Vorgabe die Zustimmungsskala 1–5 gewählt. Ein Split-Ballot im Pretest kann beides vergleichen.

---

## Block E – Einleitung (Seite 1)

{{TEXT:einleitung}}

{{TAB:ZS01}}

Ausschluss, wenn `ZS01 = 2` (Seriousness Check zu Beginn; Methodik-Review 3.7).

## Block D – Datenschutz und Einwilligung (Seite 2)

Fassung im Live-Projekt (Demo):

{{TEXT:datenschutz}}

Für eine echte Erhebung zusätzlich: Verantwortliche Stelle, Datenschutzbeauftragte/r, Zweck, Rechtsgrundlage (Art. 6 Abs. 1 lit. a, für Gesundheitsdaten Art. 9 Abs. 2 lit. a DSGVO), Speicherdauer, Rechte, Open-Data-Regel (Alter in Gruppen, PLZ-Region und Gesundheitsangaben nur nach Prüfung der Re-Identifizierbarkeit). **Die Daten sind pseudonymisiert, nicht anonym** (Teilnahmecode für das Spiel). Mit der Datenschutzstelle abstimmen.

{{TAB:EI01 EI02}}

**[Filter]** `EI01 = 2` → Endseite, keine weiteren Fragen. `EI02 = 2` → MB04, MB07, MB08 werden nicht gezeigt.

## Block M – Merkmale, Förderer und Hindernisse (Seiten 3–5) und Vorsorge (Seite 6)

**Seite 3 – Person und Wohnung**

{{TAB:MA01 MA02 MA03 MA04 MA05 MA06 MA07 MA08 MA12}}

**Seite 4 – Mobilität, Betreuung, Erfahrung, Vorrat**

{{TAB:MA09 MA10 MA11 MB01 MB02}}

**Seite 5 – Vorrat ohne Strom, Heizung, Gesundheit**

{{TAB:MB03 MB06 MB09 MB04 MB07 MB08}}

- **[Filter]** MB03 nur bei `MB02_01 > 0` (deshalb eigene Seite nach MB02). MB04, MB07, MB08 nur bei `EI02 = 1`.
- `vorrat_tage` = MB03, falls gültig, sonst MB02, gekappt bei 21. Plausibilität `MB03 ≤ MB02` prüfen.
- MB06 wurde präzisiert (viele wissen nicht, dass Gas-/Ölheizungen Strom brauchen); MB09 dient als Plausibilitätsprüfung.
- MB07 (alt) wurde aufgeteilt: strombetriebene Geräte (MB07) und gekühlte Medikamente (MB08) haben im Modell verschiedene Folgen (Strom vs. Apotheke).
- MB05 (Radio ohne Steckdose) ist jetzt WK01_04 im PADM-Block. Seit 17.12.2026 zählt das Autoradio dort nicht mehr; es steht getrennt in WK01_08 (Kettenprüfung B6: Wer ein Auto hat, galt sonst doppelt als Radiohörer).
- **PADM Förderer/Hindernisse:** `auto` (MA04), `mobil_eingeschraenkt` (MA09 = 2 oder 3), `bus` (MA10), `pflege` (MA11), `strom_geraet` (MB07).
- **Seit 17.12.2026 fragt MB02 nur noch nach Lebensmitteln.** Trinkwasser steht getrennt in VO01, weil das Leitungswasser im Modell gestuft ausfällt (Review 3, L6).

**Seite 6 – Vorsorge nach BBK-Checkliste** (neu seit 17.12.2026)

{{TAB:VO01 VO02 VO03 VO04}}

- **Quelle:** Bundesamt für Bevölkerungsschutz und Katastrophenhilfe (BBK), Ratgeber „Vorsorgen für Krisen und Katastrophen“ und „Checklisten zur Vorsorge“, Bonn, online unter www.bbk.bund.de/vorsorge (Abruf 17.12.2026; Auflage und Stand der Broschüre **bibliografisch zu prüfen**). Geprüft sind: Ziel „möglichst zehn Tage“ Selbstversorgung, „zumindest drei Tage“ helfen schon (BBK-Seite Ratgeber/Checkliste); Trinkwasser 2 Liter pro Person und Tag und die Kategorien der Checkliste (Checklisten-PDF).
- **Auswahl der Items:** Aus jeder Kategorie der Checkliste die Teile, die bei einem Stromausfall im Winter das Verhalten im Modell verändern (Licht, Kochen, Wärme, Information, Hygiene ohne Spülung, Wasser zum Spülen). Notgepäck, Dokumentenmappe und Brandschutz fehlen bewusst: Sie betreffen Evakuierung und Brand, nicht den Verbleib zu Hause. Batterieradio (WK01_04) und Warn-App (WK01_01) stehen schon im PADM-Block und werden nicht doppelt gefragt.
- **VO01 in Litern statt Tagen:** Liter lassen sich zählen (Kisten, Flaschen), Tage müssten Befragte erst umrechnen. `wasser_tage = wasser_liter / (2 × haushalt)`, gekappt bei 21. Das Spiel fragt Tage ab; der Abgleich läuft über `wasser_tage`.
- **VO02 in Klassen:** Bargeld ist heikel. Klassen senken die Verweigerung, „keine Angabe“ ist ausdrücklich erlaubt. Das Spiel fragt Euro ab und wird mit denselben Grenzen klassiert. Im ABM hat ein Agent Bargeld, wenn `bargeld_euro ≥ 40` (Klassenmitte, also ab Klasse 2).
- **[Filter]** VO04 (Medikamentenvorrat) nur bei `EI02 = 1` **und** `MB04 = ja`; deshalb eigene Seite nach MB04. Gesundheitsdatum nach Art. 9 DSGVO.
- **VO04 in Tagesklassen** (seit 17.12.2026, Kettenprüfung B15): Das ABM rechnet mit Tagen. `medikamente_vorrat` = Klassenmitte 1,5 / 4,5 / 10 Tage (10 für „7 Tage oder länger“ ist gesetzt), ohne Dauermedikation 0. Drei grobe Klassen sind leichter zu beantworten als eine genaue Zahl und genügen für die Frage, ob der Vorrat 72 Stunden hält.
- **Vorsorge-Index `bbk_index` (0–1):** Mittel aus drei gleich gewichteten Teilen: `min(wasser_tage/10, 1)`, `min(vorrat_tage/10, 1)` und dem Anteil vorhandener Ausstattung (9 Items aus VO03 + Batterieradio + Warn-App; mindestens 6 beantwortet). Das ist ein **formativer Index**: Die Items sind Bestandteile der Vorsorge, keine austauschbaren Indikatoren einer latenten Eigenschaft. Omega und CFA passen deshalb nicht (Methodik-Grundlagen, Abschnitt formativ vs. reflektiv). Die Gleichgewichtung ist eine Setzung; im Pretest lässt sich prüfen, ob der Index mit SE01/RE01 und mit `vorrat_tage` zusammenhängt (konvergente Validität).
- **Ehrlichkeit:** Selbstauskunft über Vorräte ist anfällig für soziale Erwünschtheit. Im Pretest ein paar Befragte nach dem Interview bitten, Wasser und Lebensmittel tatsächlich zu zählen (Validierung an einer Teilstichprobe).

---

## Block P – PMT-Skalen (Seiten 7–8)

Einleitungstext auf beiden Seiten:

{{TEXT:pmt_intro}}

Die **Schutzhandlung**, auf die sich die Bewältigungsitems beziehen, ist: *sich während eines Stromausfalls rechtzeitig und gezielt mit dem Nötigsten versorgen* (gut versorgt zu Hause bleiben oder gezielt besorgen, was fehlt).

**Seite 7 – Bedrohungseinschätzung (+ Furcht, Aufmerksamkeitscheck)**

{{TAB:SW01 VU01 BE01 FU01 AC01}}

**Seite 8 – Bewältigungseinschätzung**

{{TAB:RE01 SE01 RC01}}

**Skalen und Indizes** (Berechnung in `02_auswertung.py`):

- Skalenwert = Mittelwert der 3 Items (mindestens 2 gültig).
- `bedrohung` = z(schwere) + z(verwund) − z(belohn), erneut standardisiert; `bewaeltigung` = z(wirks) + z(selbstw) − z(kosten), erneut standardisiert. Das ist eine gängige Vereinfachung; die Alternative sind latente Faktoren aus einer CFA.
- Reliabilität: Cronbachs Alpha und McDonalds Omega; CFA mit 7 Faktoren (kategorialer Schätzer), Messinvarianz nach Alter und Haushalt mit/ohne Kinder (Methodik-Grundlagen Kap. 3).
- `schwere_c` und `selbstwirksamkeit_c` bleiben für das bisherige Modell erhalten.

**Was sich gegenüber Fassung 1 geändert hat (Methodik-Review Abschnitt 4):** SW01_02/03 je ein Inhalt und gleicher Bezug (Haushalt); VU01_02/03 persönliche statt vergleichende bzw. nationale Wahrscheinlichkeit; SE01 je ein Inhalt; RE01_02 ersetzt (überschnitt sich mit der abhängigen Variable); RC01_02/03 messen Kosten statt Angst bzw. Absicht; BE01 und FU01 neu; „weiß nicht“ nur noch bei VU01.

---

## Block W – PADM: Warnungen, Akteure, Informationssuche (Seiten 9–10)

{{TEXT:padm_intro}}

**Seite 9 – Empfang, Beachten, Verstehen**

{{TAB:WK01 BA01 VS01}}

**Seite 10 – Akteure und Informationssuche**

{{TAB:AK01 IS01 IQ01}}

- **Review 2 (17.12.2026):**
  - BA01_02 misst jetzt Aufmerksamkeit statt Glaubwürdigkeit; die alte Fassung „nehme ich ernst“ überschnitt sich mit dem Vertrauen.
  - AK01_07 ergänzt die dritte PADM-Dimension der Akteurswahrnehmung, die Schutzverantwortung.
  - IS01 hat jetzt drei Items statt eines Einzelitems ohne Reliabilität.
  - VS01_01 (Wissen über Sirenensignale) bleibt in der Skala. Ob es zum Verstehen passt, prüft die CFA (siehe [`messmodell_plan.md`](messmodell_plan.md)).

- WK01 und IQ01 sind Ja/Nein-Skalen (SoSci 1 = ja, 2 = nein → 1/0).
- Vertrauen je Akteur = Mittelwert aus Vertrauenswürdigkeit und Expertise (Zweier-Skala). Feuerwehr und THW bilden bewusst eine Akteursgruppe.
- Im ABM: `kanal_*` bestimmt, über welche Wege eine Warnung ankommen kann (App, Cell Broadcast und soziale Medien nur bei funktionierendem Mobilfunk); `beachten`, `verstehen` und Vertrauen bestimmen, ob eine empfangene Warnung wirkt; `info_suche` und `info_*` bestimmen Informationssuche und die dadurch erzeugte Nachfrage (z. B. an der Anlaufstelle).

---

## Block V – Kern-Vignetten (faktorieller Survey, Seiten 11–15)

### Variablenplan

| Faktor | Variable | Stufen | PADM |
|---|---|---|---|
| Warnkanal | `warnkanal` (und `warnung` = Kanal ≠ keine) | keine / Handy (Warn-App bzw. Cell Broadcast) / Sirene mit Radiodurchsage / Nachbar erzählt es | Warnung und Quelle |
| Umweltreiz | `umwelt` | 0 = ein Supermarkt, eine Apotheke und eine Tankstelle in der Nähe mit Notstrom geöffnet · 1 = Tankstelle und Geschäfte in der Nähe geschlossen oder leer gekauft. Seit Review 3 (L1, L12): Notstrom haben nur wenige Geschäfte, und „leer gekauft“ gehört wie im ABM dazu (`umwelt` = Kapazität unter 50 % oder ausverkauft, keine regulären Schließzeiten). Die Dunkelheit steht im gemeinsamen Text aller Typen. | Umweltreiz |
| Nachbarn unterwegs | `nachbarn` | kaum jemand / etwa ein Viertel / die Hälfte / drei Viertel (0 / .25 / .5 / .75) | sozialer Reiz |
| Dauer (innerhalb jeder Vignette) | `stunde`, `intervall_h` | 5 Zeiträume: 0–3, 3–12, 12–24, 24–48, 48–72 h | Umweltreiz |

- **Vignettenuniversum:** 4 × 2 × 4 = **32 Typen**. Jede Person bekommt **3**, zufällig ohne Zurücklegen (SoSci-Zufallsgenerator VT01, gleich häufige Ziehung). Position (`slot`) wird gespeichert und in der Auswertung kontrolliert.
- **Inhalt der Warnung** ist in allen Kanälen gleich; variiert wird nur der Weg. Seit Review 3 (L5) enthält er wie der Warntext im Spiel Dauer *und* Handlungsempfehlung („voraussichtlich mehrere Tage … Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte“). Die Vignette misst damit die Wirkung der ganzen Warnung; das ABM trennt beide Wege, die Befragung kann sie nicht trennen (ein eigener Faktor hätte 64 statt 32 Typen bedeutet und die Power halbiert).
- **Gemeinsamer Text (Review 3, N1, L2, L6):** Das Handynetz fällt schon im Grundszenario nach und nach aus, Geldautomaten gehen nicht, Kartenzahlung meist nicht, Leitungswasser läuft noch, kann aber ausfallen. So steht es auch im ABM. Beim Nachbarn ist es ausdrücklich *keine* offizielle Warnung (Quelle als Faktor, PADM).
- **Zuordnung:** `warnkanal = (typ−1)//8`, `umwelt = ((typ−1)//4) % 2`, `nachbarn = (typ−1) % 4`.
- **Jahreszeit Winter** (wie im ABM), übliches Januarwetter (tags um 3 °C, nachts um 0 °C), damit die Kältewelle im Block K der einzige *zusätzliche* Kälteeffekt ist. Die Werte, die Uhrzeit des Ausfalls und der Beginn der Kältewelle kommen aus `daten/szenario.json`, der gemeinsamen Szenariodatei von ABM, Spiel, Karte und Web. `sosci_fragen.py` liest sie direkt ein.
- **Power:** Die Power-Analyse (`06_power_analyse.py`) wurde für 8 Typen und das alte Stunden-Format gerechnet und muss für 32 Typen und das Intervall-Design neu gerechnet werden (Thread, der `06` verantwortet).

**Textbausteine** (werden per PHP in den Vignettentext eingesetzt):

{{BAUSTEINE}}

### Seite 11 – Instruktion

{{TEXT:vignetten_intro}}

### Seiten 12–14 – je eine Vignette (Slot 1, 2, 3)

Vignettentext (`%…%` = Textbausteine oben):

{{TEXT:vignette}}

Danach **fünf Einfachauswahl-Fragen untereinander** (eine pro Zeitraum; smartphonetauglich statt 5×6-Matrix, Methodik-Review 3.9). Slot 1 = VH01–VH05, Slot 2 = VH06–VH10, Slot 3 = VH11–VH15. Fragetexte für Slot 1:

{{TAB:VH01 VH02 VH03 VH04 VH05}}

**Antwortoptionen (für alle VH und KH gleich):**

{{AKTIONEN}}

**Warum Zeiträume statt „in der Stunde danach“?** Niemand kann seriös angeben, ob er genau in der 13. oder 15. Stunde losgehen würde. Zeiträume mit klarer Länge ergeben ein diskretes Hazardmodell (Singer & Willett 1993): Mit cloglog-Link und Offset `log(intervall_h)` lässt sich eine Rate pro Stunde schätzen, die `abm.py` direkt verwenden kann (Methodik-Review 3.2). Die Instruktion legt fest, dass die Person bis zum Beginn des Zeitraums noch nicht unterwegs war (Risiko-Set) und dass die Umstände gleich bleiben.

Nach den fünf Zeiträumen die **Gesamtreaktion** (eine pro Vignette, RK01–RK03):

{{TAB:RK01}}

| Code | Reaktion (`reaktion`) | Theorie |
|---|---|---|
| 1 | `adaptiv` | PMT: hohe Bedrohung und hohe Bewältigung → gezielte Schutzhandlung |
| 2 | `informieren` | PADM: Informationssuche vor der Entscheidung |
| 3 | `abwarten` | PMT: niedrige Bedrohung |
| 4 | `maladaptiv` (`reaktion_detail = horten`) | PMT: hohe Bedrohung, niedrige Bewältigung → Panik-/Mehrfachkauf (Nachfrage ohne Bedarf) |
| 5 | `maladaptiv` (`reaktion_detail = verdraengen`) | PMT: Vermeidung/Verdrängen → späte Notfall-Nachfrage |

Optionen 4 und 5 sind neutral formuliert; im Pretest auf soziale Erwünschtheit prüfen.

### Seite 15 – Manipulationscheck

{{TAB:AC02}}

AC02 liegt **nach** der Manipulation und wird **nicht** für Ausschlüsse genutzt, nur berichtet und in einer Sensitivitätsanalyse verwendet (Aronow, Baron & Pinson 2019).

---

## Block A – Verhalten unterwegs und danach (Seite 16)

{{TEXT:annahmen_intro}}

{{TAB:AV01 AV08 AV02 AV03 AV04 AV05 AV07}}

- **[Filter]** AV07 nur bei `MA04 = 1`.
- Alle Fragen sind **Selbstprognosen** über eine ungewohnte Situation. Im ABM als Spannweite (Sensitivitätsanalyse) nutzen, nicht als Punktwert.
- **AV06 gestrichen** (Selbstauskunft über einen Gedächtnisprozess ist unzuverlässig); `sichtbar_stunden` soll im Serious Game gemessen werden.
- AV02 wurde entwirrt (Zeitpunkt) und um AV08 (anderes Geschäft) ergänzt.

---

## Block K – Compound-Vignetten Handynetz × Kältewelle (Seiten 17–18)

| Faktor | Stufen | Kodierung |
|---|---|---|
| Handynetz | nur noch stellenweise erreichbar (Grundszenario nach 24 h, Rumpfnetz) / seit einigen Stunden gar kein Netz (ABM-Schalter `netzausfall_ab`) | `netz` 0/1 |
| Kältewelle | übliches Januarwetter (tags um 3 °C, nachts um 0 °C) / strenger Frost bis −12 °C ab heute etwa 19 Uhr, also Stunde 36 wie im ABM (aus `daten/szenario.json`) | `kaelte` 0/1 |
| fest | 7 Uhr morgens, Ausfall seit 24 h, offizielle Warnung (Weg abhängig vom Netz), ein Viertel der Nachbarn unterwegs, in vielen Wohnungen kein Leitungswasser mehr (bei der befragten Person noch schwach) | – |

2 × 2 = 4 Typen, jede Person 2 (VT02, ohne Zurücklegen). Typ 1 = Netz ok/kein Frost, 2 = Netz ok/Frost, 3 = Netz weg/kein Frost, 4 = Netz weg/Frost.

{{TEXT:compound}}

Textbausteine: `%warnweg%` = {{WARNWEG}} · `%netz%` = {{NETZ}} · `%kaelte%` = {{KAELTE}}

{{TAB:KH01 KS01 KI01 KN01 KA01 KT01 KW01}}

- **[Filter]** KN, KA nur bei `netz = 1`; KW nur bei `kaelte = 1`; **KT jetzt in allen Bedingungen** (Vergleich Frost vs. kein Frost für `kaelte_verbrauch`).
- Behoben (Methodik-Review 3.4): keine Warn-App bei Netzausfall; KI0s fragt hypothetisch nach einer *neuen* Warnung statt nach der im Text schon genannten; KA0s gibt den Grund nicht mehr vor; Uhrzeit ergänzt.

---

## Block H – Soziales Netz und Hilfe im Stromausfall (Seiten 19–20, seit 19.12.2026)

Eingebaut nach Marvins Freigabe vom 19.12.2026. Begründung, Quellen und Zuordnung zum Modell stehen in `survey/vorschlag_nachbarschaftshilfe.md`. Anlass: In V2 hängt das Ergebnis stark an der Nachbarschaftshilfe, und deren Stärke war bisher nur angenommen.

**Seite 19 – Soziales Netz**

{{TEXT:netz_intro}}

{{TAB:SU01 SU02 SU03 LN01 NZ01 NZ02 NZ03}}

**Seite 20 – Hilfe im Stromausfall**

{{TEXT:hilfe_intro}}

`%vorrat%` kommt aus dem Zufallsgenerator VT03: „einen Tag“, „drei Tage“ oder „eine Woche“, je ein Drittel der Befragten.

{{TAB:HB01 HB02 HB03}}

**Kennzeichnung der deutschen Fassungen (bitte nicht entfernen, bis geklärt):**
- **SU01–SU03, OSSS-3:** *Arbeitsübersetzung* aus dem Englischen (Kocalevent et al., 2018). Vor dem Einsatz durch den deutschen Wortlaut der Normierungsstudie ersetzen. Sonst gelten die deutschen Normwerte (M = 10,2, SD = 2,3) nicht.
- **LN01, LSNS-6:** *eigene Übersetzung* (Lubben et al., 2006). Eine offizielle deutsche Fassung ist auf der Website des Boston College nicht gelistet. Die Nutzung für die Forschung ist erlaubt (kurzes Formular an J. Lubben). Vor dem Einsatz bei den Autor:innen nach der Hamburger Fassung fragen, sonst nach TRAPD übersetzen.
- **NZ01–NZ03, HB01–HB03:** *eigene Adaption* in Anlehnung an OSSS-3, LSNS-6 und DEAS. Die Fragen sind nicht validiert.

**Warum hier?**
- Fragen zu Nachbarn *vor* den Vignetten würden den Vignettenfaktor „Nachbarn unterwegs“ beeinflussen. Deshalb steht der Block danach, aber vor Akutfall und Spielfrage, damit er nicht ganz am Ende liegt.
- Zwei Seiten statt einer, weil eine Seite mit 14 Fragen auf dem Smartphone zu lang wäre.

**HB01 als Split-Ballot:** Der eigene Vorrat (1 Tag, 3 Tage, eine Woche) wird experimentell variiert. So lässt sich `hilfe_schwelle_tage` aus der Bereitschaftskurve schätzen, statt danach zu fragen.

**Grenzen:**
- HB01–HB03 messen Absichten in einer gedachten Lage. Hilfsbereitschaft wird dabei überschätzt (soziale Erwünschtheit), und HB01 fragt bewusst nach einer schutzwürdigen Empfängerin.
- Ins Modell gehen die Antworten deshalb über eine Kalibrierung ein, nicht als Wahrscheinlichkeit 1:1. Die Kalibrierungsregel vorab präregistrieren.
- **Zeitbedarf:** etwa 2,3 Minuten, im Pretest messen. Nicht aufgenommen: kollektive Wirksamkeit (bräuchte viele Befragte je Viertel), H2 (Hilfe-Budget), DEAS-Fragen zu tatsächlicher Hilfe.

## Block N, S und Z – Akutfall, Anlaufstelle, Serious Game und Abschluss (Seiten 21–23)

**Seite 21, oben: Akutfall und Kenntnis der Anlaufstelle** (seit 17.12.2026, Kettenprüfung B16 und K13). Ohne neue Seite, vor der Spielfrage.

{{TEXT:akutfall}}

`%wer%` = „Ihr Kind“ (`%ihm%` = „ihm“), wenn MA03 = ja, sonst „Jemand in Ihrem Haushalt“ (`%ihm%` = „ihm oder ihr“).

{{TAB:NF01 AS01}}

- **NF01 (Akutfall):** Das ABM kennt akute Erkrankungen (1 % je Person und Tag, mit Kindern doppelt), rechnet aber mit gesetzten Werten, wie Menschen reagieren. NF01 liefert dafür Daten: wohin man geht (Optionen 1–4, wie KN01) und wer nachts lieber wartet (Option 5). Option 5 prüft die Annahme, dass der Nachtfaktor auch für Akutfälle gilt (Kettenprüfung B7). Ein einzelnes, festes Szenario (kein Netz, nachts) ist bewusst gewählt: Es ist der kritische Fall, und für eine faktorielle Variation fehlt in 20 Minuten der Platz.
- **AS01 (Anlaufstelle bekannt):** Im ABM entscheidet „kennt die Anlaufstelle“, ob jemand ohne Warnung dorthin geht. Bisher wurde das über IQ01_04 (Anlaufstelle als Infoquelle) genähert. AS01 fragt es direkt. Die Frage steht **nach** allen Vignetten, weil ihr Erklärtext sonst die Antworten in den Vignetten beeinflussen könnte (Reihenfolgeeffekt). Selbstauskunft überschätzt Wissen; im Pretest bei „ja“ nachfragen, wo genau.

{{TAB:SG02 ZE01 ZE02 TC01}}

**Teilnahmecode (TC01_01, seit 17.12.2026):** Fragebogen und Spiel „72 Stunden ohne Strom“ werden über einen Code verknüpft (Marvins Entscheidung vom 17.12.2026: Survey zuerst, dann Spiel).
- **Aufbau:** 6 Zeichen aus `ABCDEFGHJKLMNPQRSTUVWXYZ23456789` (ohne 0/O und 1/I, weil leicht zu verwechseln). Zeichen 1–5 sind zufällig, Zeichen 6 ist eine Prüfziffer: `A[(1·k1 + 3·k2 + 5·k3 + 7·k4 + 9·k5) mod 32]`, wobei k der Index eines Zeichens im Alphabet ist. Weil die Gewichte ungerade sind, verändert jeder einzelne Tippfehler die Prüfziffer; das Spiel kann einen falsch abgetippten Code also sofort zurückweisen. Referenz: `game/teilnahmecode.py`.
- **Ablauf:** Der Code wird beim Aufruf der SG02-Seite per PHP erzeugt und mit `put()` in die interne Variable TC01_01 geschrieben (beim Zurückblättern nicht neu). Angezeigt wird er auf der Endseite, mit der Bitte, ihn im Spiel einzugeben.
- **Zusammenführung:** `survey/export_sosci.py` macht aus dem SoSci-Datenexport `survey/export/personen_echt.csv` (Format von `daten/personen.csv` plus Spalte `teilnahmecode`), prüft die Codes und meldet ungültige oder doppelte. Über den Code werden die Spiel-Logs denselben Personen zugeordnet.
- **Bewertung:** Damit ist `game_verschiebung` (Absichts-Verhaltens-Lücke) innerhalb derselben Personen schätzbar. Die Selbstselektion über SG02 bleibt; deshalb wird SG02 mitgespeichert und in der Auswertung als Kontrollgröße genutzt. Der Code ist ein Pseudonym im Sinne von Art. 4 Nr. 5 DSGVO: Er enthält keine personenbezogenen Angaben, macht die Datensätze aber verknüpfbar.

**Endseite (oben der Teilnahmecode, darunter der Abschlusstext):**

{{TEXT:spielcode}}

{{TEXT:ende}}

---

## Datenqualität: Ausschlusskriterien (vor der Erhebung präregistrieren)

Umgesetzt in `survey/export_sosci.py` (Review 2, W3). Die Stufen werden in dieser Reihenfolge geprüft; jeder Fall zählt nur bei der ersten Stufe, an der er ausscheidet. Die Zählung je Stufe steht als Flussdiagramm in `survey/export/ausschluesse.md`.

1. Keine Einwilligung (`EI01 ≠ 1`) → nicht verwenden (immer).
2. Nicht beendet (`FINISHED ≠ 1`) → Ausschluss.
3. `ZS01 = 2` (nur umschauen) → Ausschluss.
4. `ZE01 = 2` (nicht ernsthaft) → Ausschluss.
5. Aufmerksamkeitscheck `AC01_01 ≠ 2` → Ausschluss. Der Check liegt vor den Vignetten, ist also kein Post-treatment-Ausschluss.
6. Zu schnell: Relative Speed Index `TIME_RSI` über dem Grenzwert → Ausschluss (Leiner 2019). Der Standard im Skript ist 2,0, also doppelt so schnell wie typisch. Den Wert vor der Erhebung festlegen und präregistrieren (*Grenzwert in Leiner 2019 nachlesen, zu prüfen*).

Nur markiert, für Sensitivitätsanalysen (`survey/export/qualitaet_echt.csv`):
- Straightlining: Zahl der Likert-Seiten mit lauter gleichen Antworten. Weil die Items rotiert werden, wird „alle gleich je Seite“ gezählt statt der längsten Folge.
- Gesamtzeit unter 40 % des Medians.
- `MB03 > MB02`: Ohne Strom kann der Vorrat nicht länger reichen. Der Wert wird auf MB02 begrenzt.
- `AC02` (Manipulationscheck) falsch: **kein** Ausschluss, weil der Check nach den Vignetten liegt (Aronow et al. 2019).

Die Analyse ohne die Ausschlüsse 2 bis 6 (`--alle`) wird als Robustheitsprüfung berichtet.

## Pretest-Plan

1. **Kognitive Interviews** (5–8 Personen, darunter mind. zwei über 70, eine Person mit Pflegeverantwortung, eine im Hochhaus). Leitfragen:
   - Werden die Zeiträume verstanden?
   - Wie wird „Soweit Sie es mitbekommen, ist etwa die Hälfte …“ verstanden?
   - Was ist eine „Anlaufstelle“?
   - Unterscheiden Befragte die Reaktionsoptionen RK?
   - Paraphrasieren der PMT-Items (Konstruktnähe), besonders BE01 und RC01, die sich überschneiden könnten.
   - Ist der Umweltreiz „Geschäfte wegen des Ausfalls geschlossen“ als Hinweis auf die Lage erkennbar?
   - Wird die Schutzverantwortung (AK01_07) als Aussage über die Behörden verstanden und nicht als Aussage über die eigene Pflicht?
2. **Technischer Pretest** (10–20 Personen, mind. drei Smartphones):
   - Filter (MB03, EI02, AV07, K und neu: keine Option „tanken“ ohne Auto)
   - Gleichverteilung der 32 Vignettentypen
   - Dauer
   - Teilnahmecode (bleibt beim Zurückblättern gleich, Prüfziffer gültig)
   - Export mit `export_sosci.py` bis zu den `*_echt.csv`
3. **Item-Pretest** (ca. 100–150 Personen) mit drei eingebauten Experimenten:
   - **Split-Ballot A/B, Reihenfolge:** PMT-Skalen vor vs. nach den Vignetten (Kontexteffekt auf die Vignettenantworten).
   - **Split-Ballot C/D, Polung:** Fassung D hat je ein *inhaltlich gegensätzliches*, nicht verneintes Item pro PMT-Skala. Geprüft wird, ob Faktorstruktur und Mittelwerte sich ändern (Akquieszenz; Weijters & Baumgartner 2012).
   - **Web Probing** nach der ersten Vignette: „Bitte erklären Sie kurz, warum Sie sich so entschieden haben.“ (Behr et al. 2017). Kategorisiert wird, ob Warnweg, Umweltreiz und Nachbarn überhaupt erwähnt werden.
   - Auswertung nach [`messmodell_plan.md`](messmodell_plan.md): Itemanalyse, Omega, ordinale CFA, HTMT, Verteilungen.
4. **Reihenfolge Survey → Spiel:** Im Feld spielen nur Freiwillige (SG02), deshalb ist die Spielquote selbst ein Pretest-Ergebnis. Die Power-Analyse (06) braucht sie als Annahme (Review 2, W6). Liegt sie unter etwa 30 %, wird das Spiel ein fester Studienteil für eine Teilstichprobe, statt freiwillig zu bleiben.
5. **Danach** den Fragebogen einfrieren und Auswertungsplan, Messmodell-Plan und Ausschlusskriterien präregistrieren (z. B. OSF).

## Quellen (Theorie)

Bibliografische Angaben vor Veröffentlichung prüfen. Methodische Quellen mit DOI: [`methodik_grundlagen.md`](methodik_grundlagen.md), Kapitel 17.

- Rogers, R. W. (1975). A protection motivation theory of fear appeals and attitude change. *Journal of Psychology*.
- Rogers, R. W. (1983). Cognitive and physiological processes in fear appeals and attitude change: A revised theory of protection motivation.
- Floyd, D. L., Prentice-Dunn, S. & Rogers, R. W. (2000). A meta-analysis of research on protection motivation theory. *Journal of Applied Social Psychology*.
- Lindell, M. K. & Perry, R. W. (2012). The Protective Action Decision Model: Theoretical modifications and additional evidence. *Risk Analysis*.
