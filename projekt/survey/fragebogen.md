<!-- Automatisch erzeugt aus fragebogen_vorlage.md + sosci_fragen.py durch fragebogen_erzeugen.py. Nicht von Hand ändern. -->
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
- **Antwortformat PMT/PADM-Skalen:** 5-stufige Zustimmungsskala, alle Stufen beschriftet: 1 = stimme überhaupt nicht zu · 2 = stimme eher nicht zu · 3 = teils/teils · 4 = stimme eher zu · 5 = stimme voll und ganz zu (−9 = weiß nicht). „weiß nicht“ nur bei VU01 (dort ist echtes Unwissen plausibel; Krosnick et al. 2002). Items innerhalb einer Frage in zufälliger Reihenfolge.
- Item-spezifische Antwortskalen (Saris et al. 2010) wären methodisch etwas besser; für diese Fassung ist auf Marvins Vorgabe die Zustimmungsskala 1–5 gewählt. Ein Split-Ballot im Pretest kann beides vergleichen.

---

## Block E – Einleitung (Seite 1)

> **Herzlich willkommen!**
>
> In dieser Befragung geht es darum, wie Menschen sich verhalten, wenn über mehrere Tage der Strom ausfällt.
> Wir möchten verstehen, wann Menschen ihr Zuhause verlassen, um sich zu versorgen, wohin sie dann gehen und wie sie Warnungen erhalten.
> Die Ergebnisse fließen in Computermodelle ein, mit denen sich Versorgungsengpässe in Krisen besser planen lassen.
>
> Es gibt keine richtigen oder falschen Antworten. Uns interessiert, was **Sie persönlich** tun würden.
> Die Befragung dauert etwa **20 Minuten**. Fragen, die Sie nicht beantworten möchten, können Sie überspringen.
>
> Manche Fragen beschreiben einen langen Stromausfall. Wenn Sie das belastet, können Sie die Befragung jederzeit beenden.

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `ZS01` | Wie möchten Sie an dieser Befragung teilnehmen? | Einfachauswahl | 1 = Ich möchte ernsthaft teilnehmen. · 2 = Ich möchte mich nur umschauen. |

Ausschluss, wenn `ZS01 = 2` (Seriousness Check zu Beginn; Methodik-Review 3.7).

## Block D – Datenschutz und Einwilligung (Seite 2)

Fassung im Live-Projekt (Demo):

> **Information zum Datenschutz**
>
> - Dies ist eine Demonstration ohne Auswertung. Es werden keine Namen, E-Mail- oder IP-Adressen gespeichert.
>
> - In einer echten Erhebung stünden hier: Verantwortliche Stelle, Zweck, Rechtsgrundlage (Art. 6 Abs. 1 lit. a DSGVO), Speicherdauer, Ihre Rechte.
>
> - Ihre Antworten würden ohne Namen gespeichert (pseudonymisiert). Über einen Teilnahmecode lassen sie sich mit dem Online-Spiel verknüpfen; mit diesem Code könnten Sie auch nach Abschluss die Löschung verlangen.
>
> - Einige Fragen betreffen Ihre Gesundheit. Diese Angaben werden nur mit Ihrer ausdrücklichen Einwilligung erhoben (Art. 9 Abs. 2 lit. a DSGVO). Sie können diese Fragen auch überspringen.
>
> - Die Teilnahme ist freiwillig. Sie können jederzeit ohne Nachteile abbrechen.

Für eine echte Erhebung zusätzlich: Verantwortliche Stelle, Datenschutzbeauftragte/r, Zweck, Rechtsgrundlage (Art. 6 Abs. 1 lit. a, für Gesundheitsdaten Art. 9 Abs. 2 lit. a DSGVO), Speicherdauer, Rechte, Open-Data-Regel (Alter in Gruppen, PLZ-Region und Gesundheitsangaben nur nach Prüfung der Re-Identifizierbarkeit). **Die Daten sind pseudonymisiert, nicht anonym** (Teilnahmecode für das Spiel). Mit der Datenschutzstelle abstimmen.

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `EI01` | Ich habe die Informationen gelesen, bin mindestens 18 Jahre alt und bin mit der Teilnahme einverstanden. | Einfachauswahl | 1 = Ja, ich nehme teil · 2 = Nein, ich möchte nicht teilnehmen |
| `EI02` | Einige Fragen betreffen die Gesundheit in Ihrem Haushalt (Medikamente, medizinische Geräte). Willigen Sie ausdrücklich ein, dass diese Angaben für den beschriebenen Forschungszweck verarbeitet werden? | Einfachauswahl | 1 = Ja, ich willige ausdrücklich ein. · 2 = Nein, diese Fragen möchte ich überspringen. |

**[Filter]** `EI01 = 2` → Endseite, keine weiteren Fragen. `EI02 = 2` → MB04, MB07, MB08 werden nicht gezeigt.

## Block M – Merkmale, Förderer und Hindernisse (Seiten 3–5) und Vorsorge (Seite 6)

**Seite 3 – Person und Wohnung**

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `MA01` | Wie alt sind Sie? | Zahl | 18–110 |
| `MA02` | Wie viele Personen leben – Sie eingeschlossen – in Ihrem Haushalt? | Zahl | 1–20 |
| `MA03` | Leben Kinder unter 14 Jahren in Ihrem Haushalt? | Einfachauswahl | 1 = ja · 2 = nein · 3 = keine Angabe |
| `MA04` | Steht Ihrem Haushalt ein Auto zur Verfügung, das Sie bei Bedarf nutzen können? | Einfachauswahl | 1 = ja · 2 = nein |
| `MA05` | Welchem Geschlecht ordnen Sie sich zu? | Einfachauswahl | 1 = weiblich · 2 = männlich · 3 = divers · 4 = keine Angabe |
| `MA06` | Welchen höchsten allgemeinbildenden Schulabschluss haben Sie? | Einfachauswahl | 1 = noch Schülerin/Schüler · 2 = ohne allgemeinbildenden Schulabschluss · 3 = Haupt-(Volks-)schulabschluss · 4 = Abschluss der Polytechnischen Oberschule · 5 = Realschul- oder gleichwertiger Abschluss · 6 = Fachhochschulreife · 7 = Allgemeine oder fachgebundene Hochschulreife (Abitur) · 8 = anderer Schulabschluss · 9 = keine Angabe |
| `MA07` | Wie lauten die ersten beiden Ziffern Ihrer Postleitzahl? | Text, Ziffern | genau 2 Ziffern |
| `MA08` | In was für einem Gebäude wohnen Sie? | Einfachauswahl | 1 = Ein- oder Zweifamilienhaus, Reihenhaus · 2 = Mehrfamilienhaus · 3 = Sonstiges |
| `MA12` | In welchem Stockwerk liegt Ihre Wohnung? (Erdgeschoss = 0) | Zahl | 0–60 |

**Seite 4 – Mobilität, Betreuung, Erfahrung, Vorrat**

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `MA09` | Können Sie ohne fremde Hilfe etwa einen Kilometer zu Fuß gehen und dabei Einkäufe tragen? | Einfachauswahl | 1 = ja, ohne Schwierigkeiten · 2 = ja, aber mit Schwierigkeiten · 3 = nein |
| `MA10` | Nutzen Sie im Alltag regelmäßig (mindestens einmal pro Woche) Bus oder Bahn? | Einfachauswahl | 1 = ja · 2 = nein |
| `MA11` | Kümmern Sie sich regelmäßig um eine pflege- oder hilfebedürftige Person (im Haushalt oder außerhalb)? | Einfachauswahl | 1 = ja · 2 = nein · 3 = keine Angabe |
| `MB01` | Haben Sie schon einmal einen Stromausfall erlebt, der länger als 24 Stunden gedauert hat? | Einfachauswahl | 1 = ja · 2 = nein · 3 = weiß nicht |
| `MB02` | Stellen Sie sich vor, Sie könnten ab heute nicht mehr einkaufen. Wie viele Tage käme Ihr Haushalt mit den Lebensmitteln aus, die Sie gerade zu Hause haben? (Trinkwasser fragen wir gleich gesondert.) | Zahl | 0–60 |

**Seite 5 – Vorrat ohne Strom, Heizung, Gesundheit**

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `MB03` | Und wie viele dieser Tage kämen Sie aus, wenn Sie keinen Strom hätten (also ohne Kühlschrank, Herd und Mikrowelle)? | Zahl | 0–60 |
| `MB06` | Haben Sie in Ihrer Wohnung einen Ofen, der ganz ohne Strom heizt (z. B. Holz-, Kamin- oder Kachelofen)? Hinweis: Gas- und Ölheizungen brauchen in aller Regel Strom und zählen hier nicht. | Einfachauswahl | 1 = ja · 2 = nein · 3 = weiß nicht |
| `MB09` | Wie wird Ihre Wohnung hauptsächlich beheizt? | Einfachauswahl | 1 = Gas- oder Ölheizung · 2 = Fernwärme · 3 = Wärmepumpe · 4 = Nachtspeicher- oder andere Elektroheizung · 5 = Holz-, Kamin- oder Kachelofen · 6 = Sonstiges · 7 = weiß nicht |
| `MB04` | Ist jemand in Ihrem Haushalt regelmäßig auf Medikamente angewiesen (täglich oder mehrmals pro Woche)? | Einfachauswahl | 1 = ja · 2 = nein · 3 = keine Angabe |
| `MB07` | Ist jemand in Ihrem Haushalt auf ein strombetriebenes medizinisches Gerät angewiesen (z. B. Beatmung, Sauerstoff, Heimdialyse)? | Einfachauswahl | 1 = ja · 2 = nein · 3 = keine Angabe |
| `MB08` | Ist jemand in Ihrem Haushalt auf Medikamente angewiesen, die gekühlt werden müssen (z. B. Insulin)? | Einfachauswahl | 1 = ja · 2 = nein · 3 = keine Angabe |

- **[Filter]** MB03 nur bei `MB02_01 > 0` (deshalb eigene Seite nach MB02). MB04, MB07, MB08 nur bei `EI02 = 1`.
- `vorrat_tage` = MB03, falls gültig, sonst MB02, gekappt bei 21. Plausibilität `MB03 ≤ MB02` prüfen.
- MB06 wurde präzisiert (viele wissen nicht, dass Gas-/Ölheizungen Strom brauchen); MB09 dient als Plausibilitätsprüfung.
- MB07 (alt) wurde aufgeteilt: strombetriebene Geräte (MB07) und gekühlte Medikamente (MB08) haben im Modell verschiedene Folgen (Strom vs. Apotheke).
- MB05 (Radio ohne Steckdose) ist jetzt WK01_04 im PADM-Block. Seit 17.12.2026 zählt das Autoradio dort nicht mehr; es steht getrennt in WK01_08 (Kettenprüfung B6: Wer ein Auto hat, galt sonst doppelt als Radiohörer).
- **PADM Förderer/Hindernisse:** `auto` (MA04), `mobil_eingeschraenkt` (MA09 = 2 oder 3), `bus` (MA10), `pflege` (MA11), `strom_geraet` (MB07).
- **Seit 17.12.2026 fragt MB02 nur noch nach Lebensmitteln.** Trinkwasser steht getrennt in VO01, weil das Leitungswasser im Modell gestuft ausfällt (Review 3, L6).

**Seite 6 – Vorsorge nach BBK-Checkliste** (neu seit 17.12.2026)

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `VO01` | Wie viele Liter Trinkwasser haben Sie gerade zu Hause vorrätig (Flaschen, Kanister; ohne Leitungswasser)? | Zahl | 0–500 |
| `VO02` | Wie viel Bargeld haben Sie in Ihrem Haushalt gerade ungefähr zur Verfügung? | Einfachauswahl | 1 = unter 50 € · 2 = 50 bis unter 150 € · 3 = 150 bis unter 300 € · 4 = 300 € oder mehr · 5 = keine Angabe |
| `VO03` | *Was davon haben Sie zurzeit zu Hause? Bitte geben Sie für jeden Punkt an, ob er auf Sie zutrifft.* | ja / nein | 1 = ja → 1, 2 = nein → 0 |
| `VO03_01` | Taschenlampe mit Ersatzbatterien | ″ | ″ |
| `VO03_02` | Kerzen und Feuerzeug oder Streichhölzer | ″ | ″ |
| `VO03_03` | eine aufgeladene Powerbank | ″ | ″ |
| `VO03_04` | eine Kochgelegenheit ohne Strom mit Brennstoff (z. B. Campingkocher, Gasgrill) | ″ | ″ |
| `VO03_05` | warme Decken oder Schlafsäcke für alle im Haushalt | ″ | ″ |
| `VO03_06` | eine Hausapotheke (z. B. Schmerzmittel, Verbandsmaterial, Fieberthermometer) | ″ | ″ |
| `VO03_07` | Toilettenpapier und stabile Müllbeutel (als Notfall-Toilette) | ″ | ″ |
| `VO03_08` | eine Liste wichtiger Telefonnummern auf Papier | ″ | ″ |
| `VO03_09` | Behälter, um Wasser zum Waschen oder Spülen aufzubewahren | ″ | ″ |
| `VO04` | Für wie viele Tage reicht Ihr Vorrat an den Medikamenten, die in Ihrem Haushalt regelmäßig gebraucht werden? | Einfachauswahl | 1 = weniger als 3 Tage · 2 = 3 bis 6 Tage · 3 = 7 Tage oder länger · 4 = keine Angabe |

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

> Im Folgenden geht es um Ihre Einschätzungen zu einem **Stromausfall, der mehrere Tage dauert und Ihre ganze Region betrifft**. Bitte geben Sie an, wie sehr Sie den Aussagen zustimmen.

Die **Schutzhandlung**, auf die sich die Bewältigungsitems beziehen, ist: *sich während eines Stromausfalls rechtzeitig und gezielt mit dem Nötigsten versorgen* (gut versorgt zu Hause bleiben oder gezielt besorgen, was fehlt).

**Seite 7 – Bedrohungseinschätzung (+ Furcht, Aufmerksamkeitscheck)**

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `SW01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `SW01_01` | Ein mehrtägiger Stromausfall hätte für meinen Haushalt schwerwiegende Folgen. | ″ | ″ |
| `SW01_02` | Ohne Strom wäre die Versorgung meines Haushalts mit dem Nötigsten zum Essen und Trinken nach wenigen Tagen ernsthaft gefährdet. | ″ | ″ |
| `SW01_03` | Ein dreitägiger Stromausfall hätte ernste gesundheitliche Folgen für jemanden in meinem Haushalt. | ″ | ″ |
| `VU01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig + weiß nicht | 1–5, −9 |
| `VU01_01` | Es ist wahrscheinlich, dass meine Region in den nächsten zehn Jahren von einem mehrtägigen Stromausfall betroffen ist. | ″ | ″ |
| `VU01_02` | Ich halte es für realistisch, dass ich selbst einmal einen mehrtägigen Stromausfall erlebe. | ″ | ″ |
| `VU01_03` | Mein Wohnort wäre bei einem großflächigen Stromausfall wahrscheinlich mehrere Tage ohne Strom. | ″ | ″ |
| `BE01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `BE01_01` | Nicht an einen möglichen Stromausfall zu denken, gibt mir ein ruhigeres Gefühl. | ″ | ″ |
| `BE01_02` | Bei einem Stromausfall einfach abzuwarten, erspart mir Mühe und Aufregung. | ″ | ″ |
| `BE01_03` | Abzuwarten hat den Vorteil, dass ich mir den Weg spare, falls der Strom bald wiederkommt. | ″ | ″ |
| `FU01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `FU01_01` | Der Gedanke an einen mehrtägigen Stromausfall macht mir Angst. | ″ | ″ |
| `FU01_02` | Ein mehrtägiger Stromausfall würde mich sehr beunruhigen. | ″ | ″ |
| `FU01_03` | Wenn ich mir einen mehrtägigen Stromausfall vorstelle, werde ich nervös. | ″ | ″ |
| `AC01` | *Und noch eine Aussage:* | Zustimmung 5-stufig | 1–5 |
| `AC01_01` | Damit wir sehen, dass Sie aufmerksam lesen: Bitte wählen Sie bei dieser Aussage „stimme eher nicht zu“. | ″ | ″ |

**Seite 8 – Bewältigungseinschätzung**

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `RE01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `RE01_01` | Wenn ich mich während eines Stromausfalls rechtzeitig mit dem Nötigsten versorge, schützt das meinen Haushalt wirksam. | ″ | ″ |
| `RE01_02` | Wer sich während eines Stromausfalls selbst versorgt, kommt besser durch die Krise als jemand, der auf Hilfe wartet. | ″ | ″ |
| `RE01_03` | Selbst vorzusorgen verringert die Folgen eines Stromausfalls für meinen Haushalt deutlich. | ″ | ″ |
| `SE01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `SE01_01` | Ich traue mir zu, während eines mehrtägigen Stromausfalls das Nötigste zum Essen und Trinken außer Haus zu besorgen. | ″ | ″ |
| `SE01_02` | Ich wüsste, wo in meiner Umgebung ich mich während eines Stromausfalls versorgen könnte. | ″ | ″ |
| `SE01_03` | Ich könnte nötige Besorgungen auch ohne Handy und ohne Kartenzahlung erledigen. | ″ | ″ |
| `RC01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `RC01_01` | Während eines Stromausfalls loszugehen, wäre für mich mit großem Aufwand verbunden. | ″ | ″ |
| `RC01_02` | Unterwegs zu sein wäre während eines Stromausfalls für mich gefährlich (z. B. Dunkelheit, Verkehr ohne Ampeln). | ″ | ″ |
| `RC01_03` | Lange Wartezeiten vor Geschäften oder Apotheken wären für mich eine große Belastung. | ″ | ″ |

**Skalen und Indizes** (Berechnung in `02_auswertung.py`):

- Skalenwert = Mittelwert der 3 Items (mindestens 2 gültig).
- `bedrohung` = z(schwere) + z(verwund) − z(belohn), erneut standardisiert; `bewaeltigung` = z(wirks) + z(selbstw) − z(kosten), erneut standardisiert. Das ist eine gängige Vereinfachung; die Alternative sind latente Faktoren aus einer CFA.
- Reliabilität: Cronbachs Alpha und McDonalds Omega; CFA mit 7 Faktoren (kategorialer Schätzer), Messinvarianz nach Alter und Haushalt mit/ohne Kinder (Methodik-Grundlagen Kap. 3).
- `schwere_c` und `selbstwirksamkeit_c` bleiben für das bisherige Modell erhalten.

**Was sich gegenüber Fassung 1 geändert hat (Methodik-Review Abschnitt 4):** SW01_02/03 je ein Inhalt und gleicher Bezug (Haushalt); VU01_02/03 persönliche statt vergleichende bzw. nationale Wahrscheinlichkeit; SE01 je ein Inhalt; RE01_02 ersetzt (überschnitt sich mit der abhängigen Variable); RC01_02/03 messen Kosten statt Angst bzw. Absicht; BE01 und FU01 neu; „weiß nicht“ nur noch bei VU01.

---

## Block W – PADM: Warnungen, Akteure, Informationssuche (Seiten 9–10)

> Nun geht es darum, wie Sie **Warnungen** erhalten und wie Sie Informationen in einer Krise einschätzen.

**Seite 9 – Empfang, Beachten, Verstehen**

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `WK01` | *Über welche Wege könnten Sie heute eine Warnung erhalten? Bitte geben Sie für jeden Weg an, ob er auf Sie zutrifft.* | ja / nein / weiß nicht | 1 = ja → 1, 2 = nein → 0, −9 |
| `WK01_01` | Ich habe eine Warn-App auf dem Handy (z. B. NINA, KATWARN). | ″ | ″ |
| `WK01_02` | Ich habe schon einmal eine Warnung direkt aufs Handy bekommen, ohne App (Cell Broadcast, z. B. am Warntag). | ″ | ″ |
| `WK01_03` | Ich höre regelmäßig Radio. | ″ | ″ |
| `WK01_04` | Ich habe ein Radio, das ohne Steckdose funktioniert (Batterie, Kurbel, Solar; Autoradio zählt hier nicht). | ″ | ″ |
| `WK01_05` | In meiner Wohnung kann ich eine Sirene hören. | ″ | ″ |
| `WK01_06` | Nachbarn würden mir Bescheid sagen. | ″ | ″ |
| `WK01_07` | Ich verfolge Nachrichten in sozialen Medien (z. B. Facebook, Instagram, WhatsApp-Gruppen). | ″ | ″ |
| `WK01_08` | Ich habe Zugang zu einem Auto mit Radio, in dem ich bei einem Stromausfall Nachrichten hören könnte. | ″ | ″ |
| `BA01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `BA01_01` | Wenn ich eine offizielle Warnung erhalte, lese oder höre ich sie vollständig. | ″ | ″ |
| `BA01_02` | Unter vielen Meldungen und Nachrichten fallen mir offizielle Warnungen sofort auf. | ″ | ″ |
| `BA01_03` | Wenn eine offizielle Warnung kommt, achte ich sofort darauf, auch wenn ich gerade beschäftigt bin. | ″ | ″ |
| `VS01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `VS01_01` | Ich weiß, was die Sirenensignale in Deutschland bedeuten. | ″ | ″ |
| `VS01_02` | Wenn ich eine offizielle Warnung zu einem Stromausfall erhalte, weiß ich, was ich tun soll. | ″ | ″ |
| `VS01_03` | Offizielle Warnungen sind für mich verständlich formuliert. | ″ | ″ |

**Seite 10 – Akteure und Informationssuche**

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `AK01` | *Wie sehr stimmen Sie den folgenden Aussagen über eine Krise wie einen mehrtägigen Stromausfall zu?* | Zustimmung 5-stufig | 1–5 |
| `AK01_01` | Den Behörden (z. B. Stadt, Kreis, Katastrophenschutz) vertraue ich in einer Krise. | ″ | ″ |
| `AK01_02` | Die Behörden wissen in einer solchen Krise, was zu tun ist. | ″ | ″ |
| `AK01_03` | Feuerwehr und THW vertraue ich in einer Krise. | ″ | ″ |
| `AK01_04` | Feuerwehr und THW wissen in einer solchen Krise, was zu tun ist. | ″ | ″ |
| `AK01_05` | Den Medien (Radio, Fernsehen, Zeitungen) vertraue ich in einer Krise. | ″ | ″ |
| `AK01_06` | Die Medien informieren in einer solchen Krise sachkundig. | ″ | ″ |
| `AK01_07` | Für den Schutz der Bevölkerung in einer solchen Krise sehe ich vor allem die Behörden in der Verantwortung. | ″ | ″ |
| `IS01` | *Wie sehr stimmen Sie den folgenden Aussagen zu?* | Zustimmung 5-stufig | 1–5 |
| `IS01_01` | Wenn ich eine offizielle Warnung erhalte, suche ich zuerst nach weiteren Informationen, bevor ich etwas unternehme. | ″ | ″ |
| `IS01_02` | Bevor ich mich nach einer Warnung für etwas entscheide, frage ich andere (z. B. Familie, Nachbarn), wie sie die Lage einschätzen. | ″ | ″ |
| `IS01_03` | Nach einer offiziellen Warnung prüfe ich, ob andere Quellen (z. B. Radio, Internet) dasselbe melden. | ″ | ″ |
| `IQ01` | *Wo würden Sie während eines Stromausfalls nach weiteren Informationen suchen? Bitte geben Sie für jede Quelle an, ob Sie sie nutzen würden.* | ja / nein | 1 = ja → 1, 2 = nein → 0 |
| `IQ01_01` | Radio | ″ | ″ |
| `IQ01_02` | Handy oder Internet (soweit verfügbar) | ″ | ″ |
| `IQ01_03` | Nachbarn, Bekannte | ″ | ″ |
| `IQ01_04` | Anlaufstelle oder Feuerwehr vor Ort | ″ | ″ |
| `IQ01_05` | Aushänge (z. B. am Rathaus oder an Geschäften) | ″ | ″ |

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

| Faktor | Stufe | Text |
|---|---|---|
| `warnkanal` | 0 = keine | Es gibt bisher keine offizielle Warnung oder Information. |
| `warnkanal` | 1 = app | Auf Ihrem Handy erscheint eine offizielle Warnmeldung (Warn-App bzw. Warnung direkt aufs Handy): „Der Stromausfall wird voraussichtlich mehrere Tage dauern. Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“ |
| `warnkanal` | 2 = sirene | Die Sirenen heulen (auf- und abschwellender Heulton). Im Radio kommt daraufhin eine offizielle Durchsage: „Der Stromausfall wird voraussichtlich mehrere Tage dauern. Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“ |
| `warnkanal` | 3 = nachbar | Ein Nachbar erzählt Ihnen, er habe gehört, der Stromausfall werde mehrere Tage dauern. Eine offizielle Warnung haben Sie selbst nicht erhalten. |
| `umwelt` | 0 | Ein Supermarkt, eine Apotheke und eine Tankstelle in Ihrer Nähe haben mit Notstrom geöffnet. |
| `umwelt` | 1 | Die Tankstelle an der Ecke und die Geschäfte in Ihrer Nähe haben geschlossen oder sind schon leer gekauft. |
| `nachbarn` | 0 | Auf Ihrer Straße ist bisher kaum jemand unterwegs. |
| `nachbarn` | 0.25 | Soweit Sie es mitbekommen, ist etwa ein Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen. |
| `nachbarn` | 0.5 | Soweit Sie es mitbekommen, ist etwa die Hälfte Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen. |
| `nachbarn` | 0.75 | Soweit Sie es mitbekommen, sind etwa drei Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen. |

### Seite 11 – Instruktion

> Wir beschreiben Ihnen nun **drei Situationen** während eines Stromausfalls. Die Situationen unterscheiden sich in einigen Details.
> Bitte lesen Sie jede Beschreibung genau und überlegen Sie, was **Sie** tun würden.
>
> Zu jeder Situation fragen wir Sie für **fünf Zeiträume**, ob Sie in diesem Zeitraum Ihre Wohnung verlassen würden und wohin zuerst.
> Bitte beantworten Sie jeden Zeitraum **für sich**: Stellen Sie sich vor, Sie waren bis zum Beginn dieses Zeitraums noch nicht unterwegs.
> Gehen Sie außerdem davon aus, dass Warnung, Lage in Ihrer Straße und Verhalten der Nachbarn so bleiben wie beschrieben. Ohne Heizung kühlt Ihre Wohnung dabei mit jedem Tag weiter aus.

### Seiten 12–14 – je eine Vignette (Slot 1, 2, 3)

Vignettentext (`%…%` = Textbausteine oben):

> **Situation %slot% von 3.** An einem Werktag im Januar fällt um 7 Uhr morgens in Ihrer ganzen Region der Strom aus.
> %kaelte0% Licht, Heizung, Kühlschrank und Herd funktionieren nicht; die Wohnung kühlt langsam aus. Draußen ist es noch dunkel, auch die Straßenbeleuchtung ist aus.
> Das Handynetz ist überlastet und fällt in den nächsten Stunden nach und nach aus. Geldautomaten funktionieren nicht, Kartenzahlung ist meist nicht möglich.
> Noch kommt Wasser aus der Leitung; es kann im Lauf des Stromausfalls ausfallen.
>
> **%umwelt%**
> **%warnung%**
> **%nachbarn%**

Danach **fünf Einfachauswahl-Fragen untereinander** (eine pro Zeitraum; smartphonetauglich statt 5×6-Matrix, Methodik-Review 3.9). Slot 1 = VH01–VH05, Slot 2 = VH06–VH10, Slot 3 = VH11–VH15. Fragetexte für Slot 1:

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `VH01` | In den ersten 3 Stunden (bis etwa 10 Uhr): Würden Sie in diesem Zeitraum Ihre Wohnung verlassen? Wenn ja, wohin zuerst? | Einfachauswahl | 1 = Ich bleibe zu Hause. · 2 = Ich gehe/fahre einkaufen (Lebensmittel, Wasser, Batterien …). · 3 = Ich fahre tanken. · 4 = Ich gehe zur Apotheke oder zu einer Ärztin / einem Arzt. · 5 = Ich gehe zu einer Anlaufstelle (Notfall-Infopunkt, Wärmestube, Notruf absetzen). · 6 = Ich verlasse das Gebiet und fahre zu Verwandten oder Freunden außerhalb. · 7 = Ich gehe aus einem anderen Grund los. |
| `VH02` | Nach 3 bis 12 Stunden (bis etwa 19 Uhr am Abend): Würden Sie in diesem Zeitraum Ihre Wohnung verlassen? Wenn ja, wohin zuerst? | Einfachauswahl | 1 = Ich bleibe zu Hause. · 2 = Ich gehe/fahre einkaufen (Lebensmittel, Wasser, Batterien …). · 3 = Ich fahre tanken. · 4 = Ich gehe zur Apotheke oder zu einer Ärztin / einem Arzt. · 5 = Ich gehe zu einer Anlaufstelle (Notfall-Infopunkt, Wärmestube, Notruf absetzen). · 6 = Ich verlasse das Gebiet und fahre zu Verwandten oder Freunden außerhalb. · 7 = Ich gehe aus einem anderen Grund los. |
| `VH03` | In der Nacht und am nächsten Morgen (12 bis 24 Stunden): Würden Sie in diesem Zeitraum Ihre Wohnung verlassen? Wenn ja, wohin zuerst? | Einfachauswahl | 1 = Ich bleibe zu Hause. · 2 = Ich gehe/fahre einkaufen (Lebensmittel, Wasser, Batterien …). · 3 = Ich fahre tanken. · 4 = Ich gehe zur Apotheke oder zu einer Ärztin / einem Arzt. · 5 = Ich gehe zu einer Anlaufstelle (Notfall-Infopunkt, Wärmestube, Notruf absetzen). · 6 = Ich verlasse das Gebiet und fahre zu Verwandten oder Freunden außerhalb. · 7 = Ich gehe aus einem anderen Grund los. |
| `VH04` | Am zweiten Tag (24 bis 48 Stunden): Würden Sie in diesem Zeitraum Ihre Wohnung verlassen? Wenn ja, wohin zuerst? | Einfachauswahl | 1 = Ich bleibe zu Hause. · 2 = Ich gehe/fahre einkaufen (Lebensmittel, Wasser, Batterien …). · 3 = Ich fahre tanken. · 4 = Ich gehe zur Apotheke oder zu einer Ärztin / einem Arzt. · 5 = Ich gehe zu einer Anlaufstelle (Notfall-Infopunkt, Wärmestube, Notruf absetzen). · 6 = Ich verlasse das Gebiet und fahre zu Verwandten oder Freunden außerhalb. · 7 = Ich gehe aus einem anderen Grund los. |
| `VH05` | Am dritten Tag (48 bis 72 Stunden): Würden Sie in diesem Zeitraum Ihre Wohnung verlassen? Wenn ja, wohin zuerst? | Einfachauswahl | 1 = Ich bleibe zu Hause. · 2 = Ich gehe/fahre einkaufen (Lebensmittel, Wasser, Batterien …). · 3 = Ich fahre tanken. · 4 = Ich gehe zur Apotheke oder zu einer Ärztin / einem Arzt. · 5 = Ich gehe zu einer Anlaufstelle (Notfall-Infopunkt, Wärmestube, Notruf absetzen). · 6 = Ich verlasse das Gebiet und fahre zu Verwandten oder Freunden außerhalb. · 7 = Ich gehe aus einem anderen Grund los. |

**Antwortoptionen (für alle VH und KH gleich):**

| Code (SoSci − 1) | Antwort | `handeln` | `aktion` |
|---|---|---|---|
| 0 | Ich bleibe zu Hause. | 0 | – |
| 1 | Ich gehe/fahre einkaufen (Lebensmittel, Wasser, Batterien …). | 1 | einkaufen |
| 2 | Ich fahre tanken. | 1 | tanken |
| 3 | Ich gehe zur Apotheke oder zu einer Ärztin / einem Arzt. | 1 | apotheke_arzt |
| 4 | Ich gehe zu einer Anlaufstelle (Notfall-Infopunkt, Wärmestube, Notruf absetzen). | 1 | anlaufstelle |
| 5 | Ich verlasse das Gebiet und fahre zu Verwandten oder Freunden außerhalb. | 1 | gebiet_verlassen |
| 6 | Ich gehe aus einem anderen Grund los. | 1 | anderes |

**Warum Zeiträume statt „in der Stunde danach“?** Niemand kann seriös angeben, ob er genau in der 13. oder 15. Stunde losgehen würde. Zeiträume mit klarer Länge ergeben ein diskretes Hazardmodell (Singer & Willett 1993): Mit cloglog-Link und Offset `log(intervall_h)` lässt sich eine Rate pro Stunde schätzen, die `abm.py` direkt verwenden kann (Methodik-Review 3.2). Die Instruktion legt fest, dass die Person bis zum Beginn des Zeitraums noch nicht unterwegs war (Risiko-Set) und dass die Umstände gleich bleiben.

Nach den fünf Zeiträumen die **Gesamtreaktion** (eine pro Vignette, RK01–RK03):

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `RK01` | Welche Aussage beschreibt am besten, wie Sie in dieser Situation insgesamt reagieren würden? | Einfachauswahl | 1 = Ich würde gezielt das Nötige tun: gut versorgt zu Hause bleiben oder gezielt besorgen, was fehlt. · 2 = Ich würde zuerst weitere Informationen suchen, bevor ich etwas unternehme. · 3 = Ich würde erst einmal abwarten, wie sich die Lage entwickelt. · 4 = Ich würde so viel wie möglich besorgen, solange es noch etwas gibt. · 5 = Ich würde versuchen, nicht weiter daran zu denken. |

| Code | Reaktion (`reaktion`) | Theorie |
|---|---|---|
| 1 | `adaptiv` | PMT: hohe Bedrohung und hohe Bewältigung → gezielte Schutzhandlung |
| 2 | `informieren` | PADM: Informationssuche vor der Entscheidung |
| 3 | `abwarten` | PMT: niedrige Bedrohung |
| 4 | `maladaptiv` (`reaktion_detail = horten`) | PMT: hohe Bedrohung, niedrige Bewältigung → Panik-/Mehrfachkauf (Nachfrage ohne Bedarf) |
| 5 | `maladaptiv` (`reaktion_detail = verdraengen`) | PMT: Vermeidung/Verdrängen → späte Notfall-Nachfrage |

Optionen 4 und 5 sind neutral formuliert; im Pretest auf soziale Erwünschtheit prüfen.

### Seite 15 – Manipulationscheck

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `AC02` | Denken Sie an die letzte Situation, die Sie eben gelesen haben: Gab es dort eine offizielle Warnung? | Einfachauswahl | 1 = ja · 2 = nein · 3 = weiß ich nicht mehr |

AC02 liegt **nach** der Manipulation und wird **nicht** für Ausschlüsse genutzt, nur berichtet und in einer Sensitivitätsanalyse verwendet (Aronow, Baron & Pinson 2019).

---

## Block A – Verhalten unterwegs und danach (Seite 16)

> Stellen Sie sich wieder vor: Der Strom ist seit einem Tag weg, und Sie sind losgegangen, um einzukaufen.

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `AV01` | Vor dem Geschäft steht eine lange Schlange. Wie lange würden Sie höchstens warten, bevor Sie aufgeben? | Einfachauswahl | 1 = unter 30 Minuten · 2 = 30–60 Minuten · 3 = 1–2 Stunden · 4 = 2–4 Stunden · 5 = 4–6 Stunden · 6 = mehr als 6 Stunden |
| `AV08` | Wenn vor dem Geschäft eine lange Schlange steht: Würden Sie es zuerst in einem anderen Geschäft versuchen? | Einfachauswahl | 1 = ja · 2 = nein · 3 = weiß nicht |
| `AV02` | Wenn Sie aufgeben und ohne Einkauf nach Hause gehen: Wann würden Sie es frühestens erneut versuchen? | Einfachauswahl | 1 = in 1–2 Stunden · 2 = in 3–6 Stunden · 3 = am nächsten Tag · 4 = gar nicht mehr |
| `AV03` | Wenn Sie erfolgreich einkaufen können und es keine Mengenbegrenzung gibt: Für wie viele Tage würden Sie einkaufen? | Zahl | 0–30 |
| `AV04` | Nachdem Sie sich erfolgreich versorgt haben: Wann würden Sie frühestens wieder losgehen, wenn der Strom weiter fehlt? | Einfachauswahl | 1 = am selben Tag · 2 = am nächsten Tag · 3 = nach 2 Tagen · 4 = erst wenn die Vorräte zur Neige gehen |
| `AV05` | Ihre Vorräte sind vollständig aufgebraucht und der Strom ist weiter weg. Wie schnell würden Sie losgehen? | Einfachauswahl | 1 = in der nächsten Stunde · 2 = innerhalb von 3 Stunden · 3 = innerhalb von 6 Stunden · 4 = innerhalb von 12 Stunden · 5 = später oder gar nicht |
| `AV07` | Angenommen, Sie würden mit dem Auto zu Verwandten oder Freunden außerhalb der Region fahren: Würden Sie vor der Abfahrt tanken? | Einfachauswahl (nur mit Auto (MA04 = 1)) | 1 = ja · 2 = nein, der Tank reicht · 3 = weiß nicht |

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

> **Eine weitere Situation.** Es ist 7 Uhr morgens. Der Strom ist in Ihrer Region seit **24 Stunden** weg.
> Etwa ein Viertel Ihrer Nachbarn ist schon losgegangen, um sich zu versorgen. In vielen Wohnungen kommt kein Wasser mehr aus der Leitung, bei Ihnen läuft es noch schwach.
>
> **%warnweg%**
> **%netz%**
> **%kaelte%**

Textbausteine: `%warnweg%` = *0:* Die Behörden haben eine offizielle Warnung über Warn-App (soweit das Netz reicht), Radio und Lautsprecherwagen herausgegeben. / *1:* Die Behörden haben eine offizielle Warnung über Radio und Lautsprecherwagen herausgegeben. · `%netz%` = *0:* Das Handynetz ist nur noch stellenweise erreichbar; mit Glück kommt eine Nachricht durch. / *1:* Seit einigen Stunden gibt es gar kein Handynetz mehr: keine Anrufe, keine Nachrichten, kein Internet. · `%kaelte%` = *0:* Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C. / *1:* Der Wetterdienst kündigt für heute ab etwa 19 Uhr strengen Frost an, nachts bis −12 °C. Ohne Heizung wird Ihre Wohnung dann noch schneller auskühlen.

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `KH01` | Würden Sie in den nächsten 24 Stunden Ihre Wohnung verlassen? Wenn ja, wohin zuerst? | Einfachauswahl | 1 = Ich bleibe zu Hause. · 2 = Ich gehe/fahre einkaufen (Lebensmittel, Wasser, Batterien …). · 3 = Ich fahre tanken. · 4 = Ich gehe zur Apotheke oder zu einer Ärztin / einem Arzt. · 5 = Ich gehe zu einer Anlaufstelle (Notfall-Infopunkt, Wärmestube, Notruf absetzen). · 6 = Ich verlasse das Gebiet und fahre zu Verwandten oder Freunden außerhalb. · 7 = Ich gehe aus einem anderen Grund los. |
| `KS01` | *Wie bedrohlich wäre diese Situation für Sie?* | Skala 5-stufig | 1 = überhaupt nicht bedrohlich · 2 = wenig bedrohlich · 3 = mittel · 4 = ziemlich bedrohlich · 5 = sehr bedrohlich |
| `KS01_01` | Diese Situation wäre für mich … | ″ | ″ |
| `KI01` | Angenommen, die Behörden geben in dieser Situation eine neue Warnung heraus. Wie würden Sie am ehesten davon erfahren? | Einfachauswahl | 1 = Handy (Warn-App, Nachrichten) · 2 = Radio · 3 = Nachbarn / Bekannte · 4 = Lautsprecherwagen, Aushang, Feuerwehr · 5 = gar nicht |
| `KN01` | Angenommen, Sie müssten in dieser Situation einen Notruf absetzen (z. B. Rettungsdienst). Wohin würden Sie gehen? | Einfachauswahl (nur bei Netzausfall) | 1 = Anlaufstelle / Notfall-Infopunkt · 2 = Feuer- oder Polizeiwache · 3 = Nachbarn mit Festnetz oder Funk · 4 = direkt ins Krankenhaus / zur Arztpraxis · 5 = ich wüsste es nicht |
| `KA01` | Angenommen, Sie oder jemand in Ihrem Haushalt bräuchte in dieser Situation ein Rezept oder ärztlichen Rat. Was würden Sie tun? | Einfachauswahl (nur bei Netzausfall) | 1 = sofort persönlich zur Apotheke oder Praxis gehen · 2 = persönlich hingehen, aber erst wenn es dringend wird · 3 = abwarten · 4 = auf anderem Weg Hilfe suchen (z. B. Nachbarn, Anlaufstelle) · 5 = weiß nicht |
| `KT01` | Wie viele Tage würden Ihre Vorräte in dieser Situation noch reichen? | Zahl | 0–60 |
| `KW01` | Ihre Wohnung kühlt immer weiter aus. Was würden Sie als Erstes tun, um sich warm zu halten? | Einfachauswahl (nur bei Frost) | 1 = zu Hause bleiben (Decken, warme Kleidung) · 2 = zu einer Wärmestube / Anlaufstelle gehen · 3 = zu Verwandten oder Freunden außerhalb fahren · 4 = zu Nachbarn mit Ofen oder Kamin gehen · 5 = weiß nicht |

- **[Filter]** KN, KA nur bei `netz = 1`; KW nur bei `kaelte = 1`; **KT jetzt in allen Bedingungen** (Vergleich Frost vs. kein Frost für `kaelte_verbrauch`).
- Behoben (Methodik-Review 3.4): keine Warn-App bei Netzausfall; KI0s fragt hypothetisch nach einer *neuen* Warnung statt nach der im Text schon genannten; KA0s gibt den Grund nicht mehr vor; Uhrzeit ergänzt.

---

## Block H – Soziales Netz und Hilfe im Stromausfall (Seiten 19–20, seit 19.12.2026)

Eingebaut nach Marvins Freigabe vom 19.12.2026. Begründung, Quellen und Zuordnung zum Modell stehen in `survey/vorschlag_nachbarschaftshilfe.md`. Anlass: In V2 hängt das Ergebnis stark an der Nachbarschaftshilfe, und deren Stärke war bisher nur angenommen.

**Seite 19 – Soziales Netz**

> Nun geht es um die Menschen in Ihrem Umfeld: Familie, Freunde und Nachbarn.

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `SU01` | Wie viele Menschen stehen Ihnen so nahe, dass Sie sich auf sie verlassen können, wenn Sie ernste persönliche Probleme haben? | Einfachauswahl | 1 = keine · 2 = 1–2 · 3 = 3–5 · 4 = mehr als 5 |
| `SU02` | Wie viel Anteilnahme und Interesse zeigen andere Menschen an dem, was Sie tun? | Einfachauswahl | 1 = keine · 2 = wenig · 3 = weder viel noch wenig · 4 = etwas · 5 = viel |
| `SU03` | Wie leicht ist es für Sie, praktische Hilfe von Nachbarn zu bekommen, wenn Sie sie brauchen? | Einfachauswahl | 1 = sehr schwierig · 2 = schwierig · 3 = möglich · 4 = leicht · 5 = sehr leicht |
| `LN01` | *Denken Sie zuerst an Ihre Verwandten (durch Geburt, Heirat, Adoption usw.), dann an Ihre Freunde (auch solche aus der Nachbarschaft).* | Skala 5-stufig | 1 = keinem · 2 = einem · 3 = zwei · 4 = drei oder vier · 5 = fünf bis acht · 6 = neun oder mehr |
| `LN01_01` | Mit wie vielen Verwandten sehen oder hören Sie sich mindestens einmal im Monat? | ″ | ″ |
| `LN01_02` | Mit wie vielen Verwandten fühlen Sie sich so wohl, dass Sie mit ihnen über Privates sprechen können? | ″ | ″ |
| `LN01_03` | Wie vielen Verwandten fühlen Sie sich so nahe, dass Sie sie um Hilfe bitten könnten? | ″ | ″ |
| `LN01_04` | Mit wie vielen Freunden sehen oder hören Sie sich mindestens einmal im Monat? | ″ | ″ |
| `LN01_05` | Mit wie vielen Freunden fühlen Sie sich so wohl, dass Sie mit ihnen über Privates sprechen können? | ″ | ″ |
| `LN01_06` | Wie vielen Freunden fühlen Sie sich so nahe, dass Sie sie um Hilfe bitten könnten? | ″ | ″ |
| `NZ01` | Wie viele Ihrer Nachbarinnen und Nachbarn (im Haus oder in der Straße) kennen Sie so gut, dass Sie bei ihnen klingeln und um etwas bitten würden? | Einfachauswahl | 1 = keine · 2 = eine/einen · 3 = zwei · 4 = drei oder vier · 5 = fünf bis acht · 6 = neun oder mehr |
| `NZ02` | Haben Sie Verwandte oder Freunde außerhalb Ihrer Region, bei denen Sie bei Bedarf mehrere Tage unterkommen könnten? | Einfachauswahl | 1 = ja · 2 = nein · 3 = weiß nicht |
| `NZ03` | Sind Sie in einer Chat-Gruppe mit Nachbarn aus Ihrem Haus oder Ihrer Straße (z. B. WhatsApp, Signal, nebenan.de)? | Einfachauswahl | 1 = ja · 2 = nein |

**Seite 20 – Hilfe im Stromausfall**

> Stellen Sie sich noch einmal einen Stromausfall vor, der drei Tage dauert.
> Eine ältere Nachbarin, die allein lebt, hat am zweiten Tag kein Trinkwasser mehr und kaum noch etwas zu essen.
> Sie selbst haben noch Vorräte für etwa **%vorrat%**.

`%vorrat%` kommt aus dem Zufallsgenerator VT03: „einen Tag“, „drei Tage“ oder „eine Woche“, je ein Drittel der Befragten.

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `HB01` | Würden Sie ihr etwas davon abgeben? | Einfachauswahl | 1 = sicher nicht · 2 = eher nicht · 3 = vielleicht · 4 = eher ja · 5 = sicher ja |
| `HB02` | Gibt es in Ihrer Nähe ältere oder hilfsbedürftige Menschen, bei denen Sie während eines solchen Stromausfalls von sich aus nachsehen würden? | Einfachauswahl | 1 = nein, ich kenne dort niemanden · 2 = nein, eher nicht · 3 = ja, schon am ersten Tag · 4 = ja, aber erst am zweiten Tag oder später |
| `HB03` | Angenommen, Ihnen selbst gehen am zweiten Tag Wasser und Essen aus. An wen würden Sie sich zuerst wenden? | Einfachauswahl | 1 = an Nachbarn im Haus · 2 = an Nachbarn in der Straße · 3 = an Familie in der Stadt · 4 = an Freunde oder Bekannte in der Stadt · 5 = an die Notfall-Anlaufstelle · 6 = an niemanden, ich komme allein zurecht |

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

> **Noch eine Situation.** Es ist der zweite Abend ohne Strom, 23 Uhr.
> %wer% bekommt hohes Fieber, und es geht %ihm% zusehends schlechter. Das Handynetz funktioniert nicht, Sie können also niemanden anrufen.

`%wer%` = „Ihr Kind“ (`%ihm%` = „ihm“), wenn MA03 = ja, sonst „Jemand in Ihrem Haushalt“ (`%ihm%` = „ihm oder ihr“).

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `NF01` | Was würden Sie in dieser Situation als Erstes tun? | Einfachauswahl | 1 = sofort zur Notfall-Anlaufstelle gehen, um Hilfe zu holen oder einen Notruf abzusetzen · 2 = sofort zur Feuer- oder Polizeiwache gehen · 3 = sofort zu Nachbarn mit Festnetz oder Funkgerät gehen · 4 = sofort selbst ins Krankenhaus oder zum ärztlichen Notdienst fahren oder gehen · 5 = zu Hause mit Hausmitteln oder Medikamenten behandeln und bis zum Morgen abwarten · 6 = weiß nicht |
| `AS01` | In vielen Städten gibt es bei einem längeren Stromausfall Notfall-Anlaufstellen, oft am Feuerwehrhaus (z. B. „Katastrophenschutz-Leuchttürme“). Dort kann man Hilfe holen, einen Notruf absetzen und Informationen bekommen. Wissen Sie, wo die nächste Anlaufstelle für Ihre Wohnung ist? | Einfachauswahl | 1 = ja, ich weiß, wo sie ist · 2 = ich habe davon gehört, weiß aber nicht, wo · 3 = nein, davon wusste ich nichts |

- **NF01 (Akutfall):** Das ABM kennt akute Erkrankungen (1 % je Person und Tag, mit Kindern doppelt), rechnet aber mit gesetzten Werten, wie Menschen reagieren. NF01 liefert dafür Daten: wohin man geht (Optionen 1–4, wie KN01) und wer nachts lieber wartet (Option 5). Option 5 prüft die Annahme, dass der Nachtfaktor auch für Akutfälle gilt (Kettenprüfung B7). Ein einzelnes, festes Szenario (kein Netz, nachts) ist bewusst gewählt: Es ist der kritische Fall, und für eine faktorielle Variation fehlt in 20 Minuten der Platz.
- **AS01 (Anlaufstelle bekannt):** Im ABM entscheidet „kennt die Anlaufstelle“, ob jemand ohne Warnung dorthin geht. Bisher wurde das über IQ01_04 (Anlaufstelle als Infoquelle) genähert. AS01 fragt es direkt. Die Frage steht **nach** allen Vignetten, weil ihr Erklärtext sonst die Antworten in den Vignetten beeinflussen könnte (Reihenfolgeeffekt). Selbstauskunft überschätzt Wissen; im Pretest bei „ja“ nachfragen, wo genau.

| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |
|---|---|---|---|
| `SG02` | Möchten Sie jetzt das Online-Spiel spielen (ca. 10 Minuten)? | Einfachauswahl | 1 = ja · 2 = nein |
| `ZE01` | Manche Menschen klicken sich nur schnell durch Befragungen. Für unsere Auswertung ist es sehr wichtig zu wissen: Haben Sie die Fragen ernsthaft beantwortet? Ihre Antwort hat keine Nachteile für Sie. | Einfachauswahl | 1 = ja, ernsthaft · 2 = nein, eher nicht |
| `ZE02` | Möchten Sie uns noch etwas mitteilen (z. B. Unklarheiten bei Fragen)? | offener Text, optional | Text |
| `TC01` | Teilnahmecode für das Spiel (intern, per PHP erzeugt) | interne Variable (nicht sichtbar, per PHP gesetzt) | 6 Zeichen, siehe Teilnahmecode |

**Teilnahmecode (TC01_01, seit 17.12.2026):** Fragebogen und Spiel „72 Stunden ohne Strom“ werden über einen Code verknüpft (Marvins Entscheidung vom 17.12.2026: Survey zuerst, dann Spiel).
- **Aufbau:** 6 Zeichen aus `ABCDEFGHJKLMNPQRSTUVWXYZ23456789` (ohne 0/O und 1/I, weil leicht zu verwechseln). Zeichen 1–5 sind zufällig, Zeichen 6 ist eine Prüfziffer: `A[(1·k1 + 3·k2 + 5·k3 + 7·k4 + 9·k5) mod 32]`, wobei k der Index eines Zeichens im Alphabet ist. Weil die Gewichte ungerade sind, verändert jeder einzelne Tippfehler die Prüfziffer; das Spiel kann einen falsch abgetippten Code also sofort zurückweisen. Referenz: `game/teilnahmecode.py`.
- **Ablauf:** Der Code wird beim Aufruf der SG02-Seite per PHP erzeugt und mit `put()` in die interne Variable TC01_01 geschrieben (beim Zurückblättern nicht neu). Angezeigt wird er auf der Endseite, mit der Bitte, ihn im Spiel einzugeben.
- **Zusammenführung:** `survey/export_sosci.py` macht aus dem SoSci-Datenexport `survey/export/personen_echt.csv` (Format von `daten/personen.csv` plus Spalte `teilnahmecode`), prüft die Codes und meldet ungültige oder doppelte. Über den Code werden die Spiel-Logs denselben Personen zugeordnet.
- **Bewertung:** Damit ist `game_verschiebung` (Absichts-Verhaltens-Lücke) innerhalb derselben Personen schätzbar. Die Selbstselektion über SG02 bleibt; deshalb wird SG02 mitgespeichert und in der Auswertung als Kontrollgröße genutzt. Der Code ist ein Pseudonym im Sinne von Art. 4 Nr. 5 DSGVO: Er enthält keine personenbezogenen Angaben, macht die Datensätze aber verknüpfbar.

**Endseite (oben der Teilnahmecode, darunter der Abschlusstext):**

> Ihr persönlicher Teilnahmecode lautet: **%code%**
>
> Starten Sie jetzt das Spiel **„72 Stunden ohne Strom“** und geben Sie diesen Code ein. So lassen sich Ihre Antworten
> und Ihre Entscheidungen im Spiel zusammen auswerten, ohne dass wir Ihren Namen kennen. Bitte notieren Sie den Code
> oder machen Sie ein Foto davon.

> **Vielen Dank für Ihre Teilnahme!**
>
> Die Situationen in dieser Befragung waren ausgedacht. Wir haben einzelne Details (Warnung und Warnweg, Verhalten der Nachbarn,
> Lage auf der Straße, Handynetz, Frost) zufällig verändert, um herauszufinden, wie stark diese Details Entscheidungen beeinflussen.
>
> Wenn Sie sich auf einen Stromausfall vorbereiten möchten: Das Bundesamt für Bevölkerungsschutz und Katastrophenhilfe (BBK)
> veröffentlicht dazu den Ratgeber „Vorsorgen für Krisen und Katastrophen“ mit Checklisten: www.bbk.bund.de/vorsorge
>
> Falls Sie das Thema belastet hat oder Sie Fragen zur Studie haben, erreichen Sie das Projektteam unter: [Kontakt vor dem Einsatz eintragen].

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
