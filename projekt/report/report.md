# Bericht: Bevölkerungsverhalten bei einem 72-stündigen Stromausfall

*Marvin Hannas · Stand 20.12.2026 (Version 2; Abschnitte 5–9 beschreiben Version 1, Abschnitt 10 Version 2)*

> **Alle Verhaltensdaten sind simuliert.** Das Projekt ist ein Lern- und Demonstrationsmodell.
> Die Zahlen zeigen, dass die Methode funktioniert und was sie liefern kann, nicht wie sich echte
> Menschen verhalten. Alle „wahren“ Werte der Simulation und alle Szenario-Werte sind gesetzte
> Annahmen. Echt sind nur die Orte (OpenStreetMap, Liste der KAT-Leuchttürme der Stadt), die
> Einwohnerverteilung und die Haushaltsstruktur (Zensus 2022) sowie die Haushaltsstichprobe des
> Mikrozensus-Campus-Files 2010, aus der die synthetische Bevölkerung gebaut ist. Die Einstellungen
> der Agenten (PMT, Vertrauen, Warnkanäle) stammen aus den simulierten Befragten.

## 1 Fragestellung

Wie verändert sich die Nachfrage nach Versorgungs-Services (Einkaufen, Tanken, Apotheke/Arzt,
Anlaufstellen) während eines großflächigen Stromausfalls? Welche Verhaltensmuster führen zu
Engpässen, ob die Versorgung kippt, auch wenn eine zweite Krise dazukommt
(Kältewelle, Mobilfunk, Wasser) oder Services selbst ausfallen (Notstrom, Diesel)? Und welche Rolle
spielt dabei, wie eine Warnung die Menschen erreicht und wie sie sie bewerten?

**Gliederung.** Abschnitt 1 legt den theoretischen Rahmen fest, die Abschnitte 3 bis 5 die Kette
von der Erhebung zum Modell. Die Ergebnisse (Abschnitte 6 bis 9) sind nach vier
Resilienzfähigkeiten geordnet: Überwachen, Antizipieren, Reagieren, Lernen. Das ist *inspiriert vom
Framework für operatives Resilienzmanagement von Lichte, Sill Torres & Engler (2022)*,
*Infrastructures* 7(5). Uns ist davon nur die Kurzbeschreibung bekannt; die Zuordnung der
Projektteile haben wir selbst vorgenommen.

### 1.1 Theoretischer Rahmen: PADM mit eingebetteter PMT

Das Projekt verbindet zwei Theorien, die sich die Arbeit teilen (bibliografische Angaben aller
Quellen vor Veröffentlichung prüfen):

- Das **Protective Action Decision Model** (PADM; Lindell & Perry, 2012) beschreibt den **Weg einer
  Information**: Hinweisreize und Warnungen → empfangen, beachten, verstehen → Wahrnehmung von
  Bedrohung, Schutzmaßnahmen und Akteuren → Informationssuche → Entscheidung → Verhalten. Situative
  Förderer und Hindernisse entscheiden mit, ob die gewählte Handlung überhaupt möglich ist.
- Die **Protection Motivation Theory** (PMT; Rogers, 1975; 1983) liefert die **Bewertung** in der
  Mitte dieser Kette: Bedrohungseinschätzung (Schwere, Verwundbarkeit, minus die Vorteile des
  Nichtstuns) und Bewältigungseinschätzung (Wirksamkeit der Maßnahme, Selbstwirksamkeit, minus die
  Kosten der Maßnahme). Daraus folgt eine adaptive oder maladaptive Reaktion.

![PADM-Kette mit eingebetteter PMT-Bewertung](bilder/pmt_padm_kette.png)

*Abbildung 1.* Der theoretische Rahmen, so wie ihn das Modell umsetzt (`report/theorie_grafik.py`).
In Klammern stehen die Fragebogen-Kennungen und die Schlüssel in `daten/parameter.json` bzw.
`abm.STANDARD_SZENARIO`. Jeder Agent durchläuft diese Kette jede Stunde. Die gestrichelte
Rückkopplung macht aus Einzelentscheidungen ein kollektives Phänomen: Wer losgeht, zählt für die
Nachbarn, und leere Regale werden zum Umweltreiz.

Im Modell heißt das konkret:

1. **Hinweisreize:** die Dauer des Ausfalls; ein Umweltreiz, definiert wie in der Vignette
   (Supermarkt oder Tankstelle wegen des Ausfalls geschlossen, stark eingeschränkt oder ausverkauft;
   die normale Nachtschließung und Schlangen zählen nicht); der Anteil der Nachbarn, die seit Beginn
   schon losgegangen sind (kumulativ, höchstens 75 % wie in den Vignetten); ab Stunde 3 eine
   offizielle Warnung (im Szenario B2 erst ab Stunde 12).
2. **Empfang:** Die Warnung kommt nur über Kanäle an, die der Agent hat (Warn-App, Cell Broadcast,
   Autoradio, Batterieradio, Sirene, soziale Medien, Nachbarn, Lautsprecherwagen) und die gerade
   funktionieren. Das Mobilfunknetz fällt im Grundszenario nach etwa 30 Minuten zu rund 90 % aus
   und kommt über Aggregate gestuft zurück (Abschnitt 5.4); ohne Netz oder mit leerem Handy-Akku
   fallen App, Cell Broadcast und soziale Medien weg. Das Autoradio hört nur, wer im Auto sitzt, die
   Sirene nur, wer im Hörbereich ist (60 %).
3. **Beachten und Verstehen:** Ob jemand Warnungen beachtet und versteht, wird **einmal je Person**
   festgelegt (eine Eigenschaft, kein stündlicher Neuwurf); Verstehen setzt Beachten voraus. Beides
   steigt mit dem Vertrauen in Behörden. Die Warnung wirkt im Hazardmodell über die Wirkung des
   Kanals plus einen geschätzten Term *Warnung × Beachten*. Die Sirene ist ein Ton ohne Inhalt und
   wird deshalb schlechter verstanden.
4. **Bewertung (PMT):** Bedrohung und Bewältigung sind Personenmerkmale aus latenten Faktorwerten
   der Befragung (Abschnitt 4); Furcht wirkt zusätzlich auf Losgehen und Reaktion; die Kältewelle
   erhöht die Bedrohung.
5. **Reaktion:** ein **Zustand**: adaptiv, informieren, abwarten oder maladaptiv (Horten = Kauf
   ohne Bedarf; Verdrängen = das Problem wegschieben, später als Notfall auftauchen). Neu bewertet
   wird nur bei Beginn, bei der ersten Warnung, bei einem Umweltreiz, bei Kälte und am Ende der
   Informationssuche. Die Reaktion verändert mit geschätzten Koeffizienten die Rate loszugehen:
   Abwarten senkt sie, Horten erhöht sie. Wer die Schutzverantwortung vor allem bei den Behörden
   sieht, wartet eher ab; wer den Medien vertraut, informiert sich eher.
6. **Informationssuche:** kostet Zeit; wer an der Anlaufstelle nachfragt, belegt dort Kapazität. Am
   Ende der Suche bewertet der Agent die Lage neu (PADM-Rückkopplung).
7. **Verhalten:** ob der Agent losgeht (diskretes Hazardmodell, nachts deutlich seltener) und wohin
   (multinomiales Logit). Wer Hilfsorganisationen vertraut, wählt eher die Anlaufstelle; hohe
   Handlungskosten machen Abreisen seltener. Tanken kann nur, wer ein Auto hat. Ohne Auto oder Bus,
   mit eingeschränkter Mobilität oder Pflegeverantwortung ist Abreisen nicht möglich; ein
   strombetriebenes medizinisches Gerät macht die Anlaufstelle dringend, sobald der Akku leer ist.

### 1.2 Vom Konstrukt zum Modellparameter

Jedes Konstrukt ist im Fragebogen, in den Daten, in der Auswertung und im Modell nachvollziehbar.
Quelle der Tabelle: `survey/variablen_pmt_padm.md` und `survey/codebook.csv` (dort stehen alle
Items mit Antwortformat und Skala). Pro Konstrukt ist ein Beispiel-Item angegeben; die Likert-Items
haben fünf Stufen von „stimme überhaupt nicht zu“ bis „stimme voll und ganz zu“.

| Konstrukt | Theorie | Fragebogen-Item (Beispiel) | Variable | Modellparameter |
|---|---|---|---|---|
| Schweregrad | PMT, Bedrohung | SW01: „Ein mehrtägiger Stromausfall hätte für meinen Haushalt schwerwiegende Folgen.“ | `schwere_1..3` → `schwere` | über `bedrohung` in `handeln.*` und `reaktion.*`; `kaelte_schwere` |
| Verwundbarkeit | PMT, Bedrohung | VU01: „Ich halte es für realistisch, dass ich selbst einmal einen mehrtägigen Stromausfall erlebe.“ | `verwund_1..3` → `verwund` | über `bedrohung` |
| Belohnungen des Nichtstuns | PMT, Bedrohung (geht negativ ein) | BE01: „Bei einem Stromausfall einfach abzuwarten, erspart mir Mühe und Aufregung.“ | `belohn_1..3` → `belohn` | über `bedrohung` |
| Handlungswirksamkeit | PMT, Bewältigung | RE01: „Selbst vorzusorgen verringert die Folgen eines Stromausfalls für meinen Haushalt deutlich.“ | `wirks_1..3` → `wirks` | über `bewaeltigung` in `handeln.*` und `reaktion.*` |
| Selbstwirksamkeit | PMT, Bewältigung | SE01: „Ich wüsste, wo in meiner Umgebung ich mich während eines Stromausfalls versorgen könnte.“ | `selbstw_1..3` → `selbstw` | über `bewaeltigung`; Szenario `kampagne_bewaeltigung` |
| Handlungskosten | PMT, Bewältigung (geht negativ ein) | RC01: „Lange Wartezeiten vor Geschäften oder Apotheken wären für mich eine große Belastung.“ | `kosten_1..3` → `kosten`, `kosten_c` | über `bewaeltigung`; Zielwahl `aktion.*.kosten_c` |
| Bedrohungs- × Bewältigungseinschätzung | PMT | (abgeleitet) | `bedrohung`, `bewaeltigung` | `handeln.bedrohung_x_bewaeltigung`, `reaktion.*.bedrohung_x_bewaeltigung` |
| Furcht (optionaler Mediator) | PMT | FU01: „Der Gedanke an einen mehrtägigen Stromausfall macht mir Angst.“ | `furcht_1..3` → `furcht_c` | `handeln.furcht_c`, `reaktion.*.furcht_c` |
| Reaktion (adaptiv / maladaptiv) und Informationssuche | PMT und PADM | RK01–03: „Welche Aussage beschreibt am besten, wie Sie in dieser Situation insgesamt reagieren würden?“ | `reaktion`, `reaktion_detail` | `reaktion.*`, `reaktion_detail.horten`; Wirkung auf die Rate `handeln.reaktion_informieren/abwarten/horten/verdraengen`; Menge eines Hortkaufs `horten_extra_tage`, `horten_tanken_anteil` (Annahmen) |
| Umwelt- und soziale Hinweisreize | PADM, Hinweisreize | Vignettenfaktoren: Zeitraum seit Ausfall, Straßenbeleuchtung aus / Tankstelle geschlossen, Anteil losgefahrener Nachbarn | `stunde`, `intervall_h`, `umwelt`, `nachbarn` | `handeln.log_stunde`, `handeln.umwelt`, `handeln.nachbarn`; im ABM wie in der Vignette: `umwelt_services`, `umwelt_kapazitaet_schwelle`, `nachbarn_max` 0,75 (Annahmen) |
| Quelle der Warnung | PADM, Hinweisreize | Vignettenfaktor: keine Warnung / App / Sirene / Nachbar erzählt es | `warnkanal` | `handeln.warnkanal_app`, `_sirene`, `_nachbar` |
| Warnkanäle (Empfang) | PADM, Empfang | WK01: „Ich habe eine Warn-App auf dem Handy (z. B. NINA, KATWARN).“ (7 Kanäle) | `kanal_app` … `kanal_social` | `padm.empfang.*`; `empfang_pro_stunde` (Annahme) |
| Beachten | PADM | BA01: „Offizielle Warnungen nehme ich ernst.“ | `beachten_1..3` → `beachten`, `beachten_c` | `padm.beachten.*`, `handeln.warnung_x_beachten` |
| Verstehen | PADM | VS01: „Ich weiß, was die Sirenensignale in Deutschland bedeuten.“ | `verstehen_1..3` → `verstehen` | `padm.verstehen.*`; `sirene_verstehen_faktor` (Annahme) |
| Wahrnehmung der Akteure | PADM | AK01: „Den Behörden (z. B. Stadt, Kreis, Katastrophenschutz) vertraue ich in einer Krise.“ (dazu Expertise; Feuerwehr/THW; Medien) | `vertrauen_behoerden` → `vertrauen_behoerden_c` | `handeln.vertrauen_behoerden_c`, `reaktion.*.vertrauen_behoerden_c`, `padm.beachten/verstehen.vertrauen_behoerden_c`; Szenario `vertrauen_verschiebung` |
| Wahrnehmung der Akteure: Feuerwehr/THW, Medien | PADM | AK01_03: „Feuerwehr und THW vertraue ich in einer Krise.“; AK01_05: „Den Medien (Radio, Fernsehen, Zeitungen) vertraue ich in einer Krise.“ | `vertrauen_hilfsorg_c`, `vertrauen_medien_c` | `aktion.*.vertrauen_hilfsorg_c` (Anlaufstelle), `reaktion.*.vertrauen_medien_c` (informieren) |
| Wahrnehmung der Akteure: Schutzverantwortung | PADM | AK01_07: „Für den Schutz der Bevölkerung in einer solchen Krise sehe ich vor allem die Behörden in der Verantwortung.“ (Einzelitem) | `verantwortung_behoerden_c` | `reaktion.*.verantwortung_behoerden_c` (abwarten) |
| Informationssuche | PADM | IS01 (3 Items), z. B. „Wenn ich eine offizielle Warnung erhalte, suche ich zuerst nach weiteren Informationen …“; IQ01: wo (Radio, Internet, Nachbarn, Anlaufstelle, Aushang) | `info_suche_1..3` → `info_suche_c`; `info_*` | `reaktion.informieren.info_suche_c`, `padm.info_quelle.*`; `info_dauer`, `info_aufwand` (Annahmen); Ende der Suche löst Neubewertung aus |
| Förderer und Hindernisse | PADM | MA04 Auto, MA10 Bus/Bahn, MA09 „… ohne fremde Hilfe etwa einen Kilometer zu Fuß gehen und dabei Einkäufe tragen?“, MA11 Pflege, MB07 medizinisches Gerät | `auto`, `bus`, `mobil_eingeschraenkt`, `pflege`, `strom_geraet` | `aktion.*.auto`, `verfuegbarkeit` (tanken nur mit Auto), `handeln.mobil_eingeschraenkt`, `handeln.pflege`, `handeln.strom_geraet`; `geraet_akku_stunden`, `strom_geraet_bonus` (Annahmen) |

Die PMT-Indizes sind eine gängige Vereinfachung. `skalen.py` schätzt dafür je Skala ein
Ein-Faktor-Messmodell und bildet aus den Regressions-Faktorwerten
`bedrohung = Schwere + Verwundbarkeit − Belohnung` und
`bewaeltigung = Wirksamkeit + Selbstwirksamkeit − Kosten`, jeweils so skaliert, dass die latente
Standardabweichung 1 ist.
`survey/codebook_pruefen.py` prüft bei jedem Gesamtlauf, dass jeder Schlüssel in `parameter.json`
und jede Verhaltensannahme einer Frage zugeordnet ist.

### 1.3 Grenzen der Theorien

- **Absicht ist nicht Verhalten.** PMT und PADM erklären vor allem, was Menschen *vorhaben*; ob sie
  es in einer echten Krise *tun*, ist eine eigene Frage. Für die PMT fasst die Metaanalyse von
  Floyd, Prentice-Dunn & Rogers (2000) die Befundlage zusammen (vor Zitation prüfen, was sie zu
  Absicht und Verhalten genau berichtet). **Genau deshalb kombiniert das Projekt Survey und Serious
  Game:** Die Vignetten messen Absichten, das Spiel misst Entscheidungen unter Zeitdruck, und das
  Hazardmodell schätzt die Lücke zwischen beiden als eigenen Parameter (`game_verschiebung`).
  Auch das Spiel bleibt eine Simulation; der Abgleich mit realen Ereignissen fehlt.
- **Additive Indizes.** Bedrohung und Bewältigung als Summe standardisierter Skalen zu bilden, ist
  eine Vereinfachung. Sie unterstellt gleiche Gewichte und dass sich die Teile gegenseitig ausgleichen.
- **Furcht** wirkt als eigener Prädiktor auf Losgehen und Reaktion; eine echte Mediationsanalyse ist
  nicht gemacht. In der Recovery wird ihr Effekt auf das Losgehen kaum wiedergefunden (0,03 statt
  0,20): Furcht hängt eng mit der Bedrohung zusammen, und die eingebaute Zustimmungstendenz trifft
  beide.
- **Das PADM ist ein Rahmenmodell, kein Rechenmodell.** Dass die Stufen Empfang, Beachten und
  Verstehen als nacheinander geschaltete Wahrscheinlichkeiten umgesetzt sind, ist unsere Umsetzung.
  Wie stark jede Stufe von Vertrauen, Kanal und Lage abhängt, sind geschätzte (simulierte) bzw.
  gesetzte Werte.
- **Kurze Skalen.** ω liegt bei 0,68–0,83, die Vertrauensskalen haben nur zwei Items, die
  Schutzverantwortung ist ein Einzelitem. Dessen Effekt wird erwartbar abgeschwächt geschätzt (0,15
  statt 0,40), weil sich der Messfehler eines einzelnen Items nicht herausrechnen lässt. Für eine
  echte Erhebung wären vier Items je Skala besser.
- **Erstes Losgehen.** Das Hazardmodell beschreibt, wann jemand *zum ersten Mal* losgeht. Für
  Zweit- und Drittgänge gibt es keine eigene Schätzung; das ABM nutzt dieselbe Rate nach einer
  Ruhezeit, die eine Annahme ist.

### 1.4 Ausblick: Schwellen und Solidarität (nicht umgesetzt)

- **Schwellenmodelle kollektiven Verhaltens (Granovetter, 1978).** Die Idee: Jede Person hat eine
  eigene Schwelle, wie viele andere schon handeln müssen, bevor sie selbst handelt. Ob eine Kaskade
  entsteht, hängt dann an der Verteilung dieser Schwellen, und kleine Änderungen der Verteilung
  können das kollektive Ergebnis kippen. Das wäre eine theoretische Grundlage für die Suche nach
  Kipppunkten in Abschnitt 7. Im Modell gibt es keine harte Schwelle; der Anteil der Nachbarn draußen wirkt glatt
  über das Hazardmodell, und der Random Intercept sorgt für unterschiedlich „leicht ansteckbare“
  Menschen. Ein nächster Schritt wäre, die Schwellenverteilung aus den Nachbarn-Vignetten je Person zu
  schätzen.
- **Soziale Identität und kollektive Resilienz (Drury, Cocking & Reicher, 2009).** Diese Forschung
  betont, dass Massenpanik in Katastrophen selten ist und Menschen sich häufig solidarisch verhalten.
  Deshalb ist „Panik“ vorsichtig zu modellieren. Im Modell heißt das maladaptive Verhalten bewusst
  *Horten* (einzelne Zusatzkäufe ohne Bedarf) und *Verdrängen*, nicht Panik. Gegenseitige Hilfe
  (Vorräte teilen, Nachbarn mitnehmen) fehlt im Modell noch; nur das Weitersagen von Warnungen unter
  Nachbarn ist enthalten.

## 2 Zuordnung zu den Aufgaben der Stellenanzeige

| Aufgabe / Anforderung aus der Anzeige 6923 | Wo im Projekt | Abschnitt |
|---|---|---|
| Aufbauend auf **existierenden Theorien wie der PMT** | PMT vollständig erhoben und geschätzt; im ABM als zwei Indizes, Furcht und Reaktionszustand umgesetzt, eingebettet in die PADM-Kette | 1.1–1.4 |
| Strukturierte **Online-Surveys** konzipieren | `survey/fragebogen.md`, `survey/codebook.csv`, SoSci-Projekt (SoSci-Survey-Kennungen, Pretest-Plan, Ausschlusskriterien) | 3.1 |
| **Serious Games** (z. B. PyGame) | `game/spiel.py`, „72 Stunden ohne Strom“, per Teilnahmecode mit dem Survey verknüpft | 3.2, 3.3 |
| Verhaltensrelevante Parameter erheben | faktorielle Vignetten, Spiel-Logs, Codebook ordnet jedem Parameter eine Frage zu | 1.2, 3 |
| **Statistische Auswertung** | `02_auswertung.py`: CFA, Omega, HTMT, Messinvarianz, diskretes Hazardmodell mit Random Intercept, zwei multinomiale Logits mit geclusterten Standardfehlern, PADM-Kette, Parameter Recovery | 4 |
| **Konzeptionelles Modell** als Brücke zur Modellierung | PADM-Kette mit PMT-Bewertung (Abb. 1), `daten/parameter.json`, Annahmen und Abhängigkeitstabelle in `abm.py` | 1, 5 |
| **Agentenbasierte Modellierung** | `abm.py` mit synthetischer Bevölkerung (`bevoelkerung/`), Beschreibung nach ODD+D in `report/odd.md`, Validierung in `validierung/`, `web/index.html`, `st_augustin/` | 5–9 |
| **Nachfrage nach KRITIS-Services** (z. B. Verkehrsaufkommen, Strom- und Gesundheitsversorgung) | `03_simulation.py` (Nachfrage gegen Kapazität, inkl. Apotheke/Arzt), `07_abhaengigkeiten.py` (Autofahrten pro Stunde), `09_warnung_padm.py` (Nachfrage aus Hortkäufen). **Teilweise:** Stromnachfrage der Haushalte ist nicht modelliert | 6 |
| **Adaptives Verhalten** unter Stress | Reaktion adaptiv / informieren / abwarten / maladaptiv je Agent und Stunde | 1.1, 6.6 |
| **Kritikalitätsbewertung** | Kritikalitätsindex K, Resilienzkurve mit Tiefe, Dauer, Fläche | 6 |
| **Tipping Points** von Verhaltensmustern | `05_kipppunkte.py`: Kipp-Wahrscheinlichkeit, Kapazitätsbedarf, Bifurkation, Frühwarnsignale; Puls-Test auf Hysterese in `validierung/` (Befund: Überlastschwelle, kein Kipppunkt) | 7 |
| **Sequenzen von Krisen / Compound Events** | Szenario-Leiter R0 → C3 und vollständiges 2⁴-Design der Stressoren Kälte, späte Warnung, Herdeneffekt und Personalmangel mit Compound-Überschuss. **Teilweise:** keine getrennten, aufeinanderfolgenden Krisen mit Erholung dazwischen | 5.4, 7.3 |
| Verhalten in **verschiedenen Bevölkerungsgruppen** | **Teilweise:** synthetische Bevölkerung mit echter Alters- und Haushaltsstruktur (Zensus 2022), Gruppenmerkmale gehen ins Modell ein; Ergebnisse werden aber nicht nach Gruppen ausgewiesen | 4, 5 |
| Bezug zu digitalen Zwillingen / Raum | `st_augustin/`: räumlich verankertes ABM (kein digitaler Zwilling) | 6, 7 |
| Daten laufend nutzen, Modell verbessern | Power-Analyse (`06`), Bayes-Update des Lagebilds (`08`), Bayes'sches Netz für Prognose und Diagnose (`10`), präregistrierte Validierung an sechs Ereignissen | 9 |
| Präsentation der Ergebnisse | Web-Demo, Karte, dieser Bericht, englische README | alle |

## 3 Erhebung

### 3.1 Online-Befragung (`survey/`)

Der Fragebogen ist als Projekt in SoSci Survey angelegt (Projekt-ID 573432): `survey/sosci_projekt.xml`
wird importiert, und `survey/sosci_hochladen.py pruefen` gleicht über die SoSci-API ab, ob jede Frage
mit der richtigen Zahl an Items im Projekt steht. So sieht er für Befragte aus: Druckansicht aus SoSci in
[`survey/fragebogen_sosci.pdf`](../survey/fragebogen_sosci.pdf). Der Text in `survey/fragebogen.md` wird bei jedem
Gesamtlauf aus derselben Quelle erzeugt wie das XML (`survey/fragebogen_erzeugen.py`), damit beide
wortgleich bleiben. Er lässt sich ebenso nach LimeSurvey übertragen.

Blöcke: Einleitung, Einwilligung (getrennt für Gesundheitsangaben), Merkmale (Alter, Kinder, Auto,
Bus, Mobilität, Pflege, Vorräte, Erfahrung, Medikamente, medizinische Geräte, Heizung ohne Strom),
die sechs PMT-Konstrukte und Furcht mit je drei Items, die PADM-Blöcke (Warnkanäle, Beachten,
Verstehen, Vertrauen in Behörden, Feuerwehr/THW und Medien, Informationssuche und -quellen),
Kern-Vignetten, Compound-Vignetten (Handynetz × Kältewelle), Teilnahmecode für das Spiel, Abschluss.
Dazu Ausschlusskriterien, die vor der Erhebung festgelegt werden, und ein Pretest-Plan.

Kern ist ein **faktorieller Survey**: Jede Person bewertet drei von 32 Vignettentypen. Variiert
werden die **Quelle der Warnung** (keine / App / Sirene / Nachbar erzählt es), **sichtbare
Umweltreize** (z. B. Straßenbeleuchtung aus, Tankstelle geschlossen) und der **Anteil losgefahrener
Nachbarn** (0–75 %). Gefragt wird für fünf Zeiträume (0–3, 3–12, 12–24, 24–48 und 48–72 h), ob man
in diesem Zeitraum losgehen würde und wohin, und am Ende, wie man insgesamt reagieren würde
(adaptiv, erst informieren, abwarten, horten oder verdrängen). Weil die Faktoren unabhängig variieren,
lassen sich ihre Effekte trennen.

### 3.2 Serious Game (`game/`)

![Serious Game: Spielfeld mit Uhr, Vorräten, Warnung und Nachbarhäusern](../game/screenshot.png)

*Das Spiel in einer späten Stunde: Nacht, Warnung aktiv, ein Teil der Nachbarn ist unterwegs.*
Man erlebt den Stromausfall Stunde für Stunde und entscheidet jede Runde (abwarten, einkaufen,
tanken, Apotheke/Arzt, Anlaufstelle, Gebiet verlassen). Warnzeitpunkt, Tempo der Nachbarn und eine
Kältewelle ab Stunde 36 (bei der Hälfte der Personen; die Wohnung kühlt dann doppelt so schnell aus)
werden pro Person zufällig gesetzt. Das Spiel misst **Verhalten** statt Absicht und protokolliert
jede Entscheidung mit Reaktionszeit, im selben Format wie die Spieldaten, die `02_auswertung.py`
liest. Die Items im Spiel sind selbst formuliert und **nicht validiert**.

### 3.3 Kopplung von Survey und Spiel über den Teilnahmecode

Damit für die Spieldaten alle Personenmerkmale aus dem Survey (PMT, PADM, Warnkanäle …) zur
Verfügung stehen, ohne dass das Spiel dieselben Fragen noch einmal stellt, sind beide über einen
pseudonymen **Teilnahmecode** verbunden:

1. SoSci erzeugt auf der letzten Seite einen Code aus 6 Zeichen (z. B. `K7M2Q7`, interne Variable
   `TC01_01`). Fünf Zeichen sind zufällig, das sechste ist eine Prüfziffer. Das Alphabet hat 32
   Zeichen ohne die Verwechsler I, O, 0 und 1; die Gewichte 1, 3, 5, 7, 9 sind ungerade, deshalb
   fällt jeder einzelne Tippfehler auf (`game/teilnahmecode.py`, dieselbe Rechnung läuft in SoSci).
2. Im Spiel gibt die Person den Code ein; das Spiel schreibt je Sitzung `sitzung_*_code.csv`
   (Person und Code) und das Entscheidungs-Log. Ohne Code spielt man im Demo-Modus.
3. `survey/export_sosci.py` bringt den SoSci-Export ins Format von `daten/personen.csv`, mit der
   Spalte `teilnahmecode` am Ende und Person-IDs ab 1.000.000 (simulierte Personen: 0 bis 999). Codes,
   die ungültig sind oder doppelt vorkommen, bleiben leer: Eine falsche Zuordnung wäre schlimmer als
   keine.
4. `02_auswertung.py --spiel-logs` verknüpft Spiel und Survey über den Code. Sitzungen ohne Treffer
   oder mit doppeltem Code werden übersprungen und gezählt; fehlende Werte („keine Angabe“) bleiben
   fehlend und werden je Variable und je Modell gemeldet. Test mit `game/logs_test`: 15 von 15
   Sitzungen verknüpft.

Echte Antworten (`survey/export/`) und echte Spiel-Logs (`game/logs/`) stehen in `.gitignore` und
werden nicht veröffentlicht.

### 3.4 Simulierte Daten (`01_survey_simulieren.py`)

Solange es keine echte Erhebung gibt, erzeugt das Skript 800 Befragte aus festgelegten „wahren“
Parametern, mit begründeten Korrelationen zwischen den Konstrukten (z. B. Vorräte und
Selbstwirksamkeit, Alter und Verwundbarkeit bzw. Nutzung der Warn-App, Vertrauen in Behörden und
Beachten von Warnungen). So kann man prüfen, ob die Auswertung die Wahrheit wiederfindet. Die
Effekte liegen auf den *latenten* Konstrukten; die Items entstehen aus einem Faktormodell mit
ungleichen Ladungen. Dazu kommen absichtlich drei Störungen, die das Schätzmodell nicht kennt:
Zustimmungstendenz (Akquieszenz), ein gemeinsamer Methodenfaktor für Belohnung und Kosten und eine
Streuung je Person und Vignette.

![Rohdaten der Vignetten](../ergebnisse/01_survey_anteile.png)

*Abbildung 2.* Anteil „würde in diesem Zeitraum losgehen“, links nach dem Anteil losgefahrener
Nachbarn, rechts nach der Quelle der Warnung. Beide Hinweisreize wirken; ohne Warnung gehen die
Menschen später los. Die Zeiträume sind unterschiedlich lang, deshalb ist die Kurve keine Rate pro
Stunde (dafür das Hazardmodell in Abschnitt 4).

## 4 Statistische Auswertung (`02_auswertung.py`)

**Messmodell.** Eine konfirmatorische Faktorenanalyse aller 13 Skalen mit mehreren Items (Paket
`semopy`) passt sehr gut: CFI 1,000, TLI 1,000, RMSEA 0,003, SRMR 0,023. ω liegt zwischen 0,68 und
0,83, α knapp darunter, weil die Ladungen ungleich sind (`ergebnisse/skalen_reliabilitaet.csv`,
`cfa_ladungen.csv`). Der HTMT-Wert für diskriminante Validität liegt höchstens bei 0,65. Metrische
Messinvarianz nach Alter (unter 60 / ab 60) hält (ΔCFI +0,003, `messinvarianz_alter.csv`). Die gute
Passung ist erwartbar, weil die Daten aus einem Faktormodell stammen. Bei echten Daten wären eine
ordinale CFA (WLSMV) und skalare Invarianz die passende Auswertung. Das Skript dafür
(`survey/messmodell_cfa.R`, Paket `lavaan`) ist am 26.12.2026 auf den simulierten Daten gelaufen:
CFI und TLI 0,999, RMSEA 0,005, SRMR 0,026, Ladungen 0,67 bis 0,88. Über drei Altersgruppen (18–39,
40–59, ab 60) hält die Messinvarianz bis zur skalaren Stufe (ΔCFI höchstens 0,0002, alle
Differenztests p > 0,35; `ergebnisse/cfa_wlsmv_*.csv`). Fünf Items hatten in einer Altersgruppe eine leere
Antwortstufe, die mit der Nachbarstufe zusammengelegt wurde. Der Vergleich nach Kindern im Haushalt ließ
sich nicht stabil schätzen; nur 199 der 800 simulierten Personen haben Kinder im Haushalt.

![Skalen-Korrelationen](../ergebnisse/15_skalen_korrelation.png)

*Abbildung 3.* Korrelationen der PMT- und PADM-Skalen und der beiden Indizes. Die gesetzten
Zusammenhänge sind sichtbar, z. B. zwischen Vertrauen in Behörden und Beachten.

**Wann geht jemand los?** Ein **diskretes Hazardmodell** mit cloglog-Link und Random Intercept,
über Survey und Spiel gemeinsam:

`handeln ~ log_stunde + nachbarn + warnkanal + warnung:beachten + umwelt + bedrohung * bewaeltigung + furcht + vertrauen_behoerden + reaktion + vorrat (zu Beginn) + kinder + mobil_eingeschraenkt + pflege + strom_geraet + slot + game + (1 | person)`

`slot` ist die Position der Vignette (erste, zweite, dritte) und fängt Reihenfolge-Effekte ab;
`reaktion` ist die Gesamtreaktion aus derselben Vignette.

Weil die Vignette nach Zeiträumen fragt, ist die Rate pro Stunde `exp(xβ + u) · h^β_logh`, und die
Wahrscheinlichkeit, in einem Zeitraum loszugehen, ist `1 − exp(−Summe der Stundenraten)`. Die Länge
des Zeitraums geht also exakt ein. In R entspräche das grob
`glmer(..., family = binomial("cloglog"), offset(log(intervall_h)))`. Das ABM nutzt dieselbe
Stundenrate direkt. Ausgewertet werden die Zeiträume bis einschließlich zum ersten „ja“ je Vignette
(Risiko-Set, wie in der Survival-Analyse). Der Schätzer ist selbst geschrieben (`hazard_modell.py`,
Gauß-Hermite-Integration über den Random Intercept).

Der Random Intercept fängt ab, dass dieselbe Person mehrere Antworten gibt und dass Menschen
unterschiedlich „schnell“ sind. Der Koeffizient `game` misst die Lücke zwischen Absicht
(Fragebogen) und Verhalten (Spiel).

**Wohin?** Ein multinomiales Logit über fünf Ziele (einkaufen, tanken, Apotheke/Arzt,
Anlaufstelle, Gebiet verlassen), mit Vertrauen in Hilfsorganisationen und Handlungskosten; „tanken“
steht nur Personen mit Auto zur Wahl. **Wie insgesamt?** Ein zweites multinomiales Logit über die
Reaktion (informieren, abwarten, maladaptiv gegen adaptiv), mit Bedrohung, Bewältigung, ihrer
Interaktion, Furcht, Vertrauen in Behörden und Medien, Schutzverantwortung, Neigung zur
Informationssuche, Warnung, Umweltreiz und Nachbarn. In beiden Logits sind die Standardfehler nach
Person geclustert, weil jede Person mehrere Antworten gibt.
**PADM-Kette:** Anteile der Warnkanäle und Informationsquellen sowie zwei Regressionen für
Beachten und Verstehen auf das Vertrauen in Behörden.

**Parameter Recovery** (Auszug):

| Parameter | wahr | geschätzt |
|---|---|---|
| Hazard: Nachbarn | 2,50 | 2,52 |
| Hazard: Warnung per App | 0,60 | 0,71 |
| Hazard: Warnung × Beachten | 0,40 | 0,36 |
| Hazard: Umweltreiz | 0,50 | 0,53 |
| Hazard: Bedrohung × Bewältigung | 0,15 | 0,17 |
| Hazard: Furcht | 0,20 | 0,17 |
| Hazard: Vorrat (Tage) | −0,25 | −0,25 |
| Hazard: SD Person | 0,80 | 0,88 |
| Hazard: Format-Effekt (Spiel) | 0,60 | 0,61 |
| Reaktion maladaptiv: Bewältigung | −0,90 | −0,97 |
| Reaktion maladaptiv: Warnung | 0,20 | 0,63 (nicht im Intervall) |
| Reaktion abwarten: Schutzverantwortung | 0,40 | 0,23 (nicht im Intervall) |
| Beachten: Vertrauen in Behörden | 0,50 | 0,56 |

![Parameter Recovery](../ergebnisse/16_parameter_recovery.png)

*Abbildung 4.* Alle 101 gesetzten Werte (rot) und ihre Schätzungen mit 95-%-Intervall. 94 von 101
liegen im Intervall (93 %: Hazard 26 von 26, Ziel 35 von 35, Reaktion 30 von 36, PADM 3 von 4). Das
gilt **trotz** der eingebauten Fehlspezifikation; die Abweichungen sitzen fast alle im
Reaktions-Logit, das mit vier Kategorien und Einzelitems am meisten Messfehler trägt. Wichtig für die Einordnung: Recovery
ist eine **Verifikation** (der Schätzer findet wieder, was hineingesteckt wurde), **keine
Validierung** (ob das Modell echtes Verhalten beschreibt, zeigt erst eine echte Erhebung). Aus einer
früheren Fassung stammt ein methodischer Befund: Ohne Random Intercept verschwand der Game-Effekt fast,
weil wer im Spiel früh handelt, früh aus dem Log ausscheidet und die Zögerlichen übrig bleiben
(derselbe Selektionseffekt wie in der Survival-Analyse).

## 5 Agentenbasiertes Modell (`abm.py`)

Die vollständige Modellbeschreibung nach dem ODD-Protokoll mit ODD+D-Teil für die Entscheidungen
und die TRACE-Dokumentation der Modellprüfung stehen in **[odd.md](odd.md)**. Hier die Kurzfassung.

### 5.1 Zweck, Agenten, Skalen

Das Modell soll **Szenarien vergleichen**: Wie verändert sich die Nachfrage nach Versorgung,
Information und Hilfe in einem 72-stündigen Stromausfall, und welche Hebel helfen? Es ist kein
Vorhersagemodell für einen echten Ausfall.

- **Agenten** sind die 56.060 Einwohnerinnen und Einwohner von Sankt Augustin als **synthetische
  Bevölkerung** (`bevoelkerung/`): Haushalte aus dem Mikrozensus-Campus-File 2010, per IPU auf die
  Zensus-2022-Tabellen der Stadt gewichtet und auf die 1.254 bewohnten 100-m-Zellen verteilt, in
  20 Replikaten. Einstellungen (PMT, Vertrauen, Warnkanäle, Vorräte) kommen per Hot-Deck von einem
  simulierten Befragten mit gleicher Altersklasse, Kinder- und Autostatus. Nachbarn sind die 8
  nächsten Personen außerhalb des eigenen Haushalts, Funkzelle ist das 1-km-Zensusgitter.
- **Haushalte** entscheiden gemeinsam über die Abreise (die Bezugsperson entscheidet, alle fahren
  mit, ein Auto).
- **Services** mit Kapazität je Stunde und Lager: Supermarkt, Tankstelle, Apotheke/Arzt und
  KAT-Leuchtturm (Anlaufstelle mit Notruf, Information, Trinkwasser, Laden, Wärmestube). Dazu der
  Rettungsdienst und die Abreise ohne Kapazität. Alle Kapazitäten sind „je 2.500 Einwohner“
  angegeben und werden auf die Stadt hochgerechnet.
- **Zeit:** 1 Schritt = 1 Stunde, 72 Schritte; der Ausfall beginnt an einem Januartag um 6 Uhr.
- Ohne Bevölkerung (Option `--gitter`) läuft das alte 50×50-Gitter mit 2.500 Agenten; damit
  rechnen das Lagebild (08) und das Bayes-Netz (10), die tausende Läufe brauchen.

`daten/parameter.json` ist die Verbindung zwischen Statistik und Modell: Hazard-, Ziel- und
Reaktionsgewichte und die PADM-Wahrscheinlichkeiten sind **geschätzt** (aus simulierten Daten).
Die Lage steht in `daten/szenario.json`, gemeinsam für Modell, Spiel, Survey-Texte, Karte und
Web-Demo. **Jeder** gesetzte Wert hat dort ein Feld `begruendung` mit Typ (Literatur, Annahme,
kalibriert), Begründung und Quelle; unsichere Quellen sind mit „prüfen“ markiert. Das
Annahmen-Register (`report/annahmen_register.md`) ordnet alle Werte mit Prüfstatus.

### 5.2 Ablauf je Stunde

1. **Umgebung:** Nachlieferung (Standard: keine). Jede Wohnung kühlt nach Newton aus (Zeitkonstante
   60–150 h je Haushalt; tags 3 °C, nachts 0 °C; in der Kältewelle ab 36 h −8/−12 °C). Daraus der
   Kältegrad (0 ab 16 °C, 1 bei 12 °C). Vorrat und Wasservorrat sinken.
2. **Hinweisreize:** Anteil der Nachbarn, die schon losgegangen sind (höchstens 75 %); Umweltreiz
   (Läden wegen des Ausfalls zu oder ausverkauft), aber nur für die, die es wissen können (selbst
   unterwegs, Nachbarn unterwegs oder gewarnt).
3. **Empfang der Warnung** (ab 3 h): App, Cell Broadcast und soziale Medien nur mit Netz am Wohnort
   und Handy-Akku; Autoradio nur im Auto; Batterieradio (25 % der Personen); Sirene nur in der
   Warnstunde und im Hörbereich (60 %), sie verrät nicht, wo der Leuchtturm ist; dann Nachbarn,
   Lautsprecherwagen (tags, 5 % je Stunde) und eigene Informationssuche.
4. **Beachten und Verstehen** sind Eigenschaften der Person (abhängig vom Vertrauen in Behörden).
5. **Bewertung und Reaktion (PMT):** Neu gewählt wird die Reaktion nur, wenn sich die Lage für die
   Person ändert (Beginn, erste Warnung, Umweltreiz, Kälte, Ende der Infosuche).
6. **Losgehen:** Das erste Losgehen folgt dem geschätzten Hazardmodell. Danach geht man nur bei
   Bedarf wieder los (Vorrat oder Wasser unter einem Tag, Akutfall, Medikamente leer). Nachts
   Rate × 0,15, in der Dämmerung × 0,6; Akutfälle warten nicht. Akutfälle entstehen mit 1 % je
   Person und Tag (Kinder doppelt), die Hausapotheke löst die Hälfte; schwere Fälle brauchen den
   Notruf (mit Netz von zu Hause, sonst am Leuchtturm) und den Rettungsdienst.
7. **Ziel wählen** (geschätztes multinomiales Logit) mit Zusatzregeln: geschlossene oder dunkle
   Services werden nicht angesteuert; den Leuchtturm wählt nur, wer ihn kennt; Kalibrierung des
   Leuchtturm-Nutzens an Berlin 2025 (Abschnitt 5.3).
8. **Bedienung:** Je Service in **zufälliger Reihenfolge** der Wartenden bis zur Kapazität und zum
   Lager. Bezahlen vor der Ware (Karte nur mit Notstrom an der Kasse und Netz, sonst bar, 40 € je
   Einkauf). Wer bedient wird, füllt den Vorrat auf; wer 6 Stunden wartet, gibt auf.
   Wärmestube: Aufenthalt 4–8 h mit begrenzten Plätzen.
9. **Abreise** des ganzen Haushalts; Kennzahlen der Stunde.

### 5.3 Kalibrierung an Berlin 2025

Beim Stromausfall in Berlin-Treptow-Köpenick (September 2025, rund 60 h) nutzten rund 1 % der
Betroffenen die KAT-Leuchttürme. Im Modell gingen vorher rund 32 % hin. Ein Abschlag auf den Nutzen
der Anlaufstelle (`anlaufstelle_verschiebung` = −6) bringt eine Sommer-Variante auf etwa 3 %.
Weniger geht nicht, weil Infosuche, Akutfälle ohne Netz und strombetriebene Geräte Menschen
ohnehin hinführen. Das ist eine Kalibrierung an einer **beobachteten Nutzung**, nicht an einem
gewünschten Ergebnis; sie zählt in der Validierung (Abschnitt 9.4) als Kontrolle, nicht als
Treffer. Die Kapazität des Leuchtturms ist **hergeleitet**, nicht kalibriert: 4 Kräfte × 12
Anliegen pro Stunde = 48 je Leuchtturm; auf 2.500 Einwohner umgerechnet 13.

### 5.4 Szenario-Leiter (`daten/szenario.json`)

Statt einzelner Szenarien gibt es eine Leiter: ein Grundszenario, vier einzelne Stressoren, deren
schrittweise Kombination und vier Hebel, die je auf das Grundszenario und auf den Worst Case
angewendet werden. So lässt sich trennen, was ein einzelner Stressor bewirkt, was die Kombination
zusätzlich bewirkt und ob ein Hebel unter Last anders wirkt.

| Gruppe | ID | Name | Was anders ist als im Grundszenario |
|---|---|---|---|
| A Referenz | R0 | Grundszenario | 72 h Stromausfall im Januar ab 6 Uhr. Wohnungen kühlen aus; Mobilfunk fällt nach etwa 30 min Akkupuffer zu rund 90 % aus und kommt über Aggregate gestuft zurück (70 % nach 48 h, Berlin 2026); kaum Notstrom an Läden (8 %), Tankstellen (2 %) und Apotheken (5 %), Diesel nach 20 h leer; Wasser bleibt weitgehend (95 % ab 24 h, 85 % ab 48 h); Warnung nach 3 h; KAT-Leuchttürme ab 2 h mit 4 Kräften, nach der Warnung verstärkt |
| B Stressor | B1 | Kältewelle | ab 36 h tags −8 °C, nachts −12 °C |
| | B2 | Späte Warnung | erste Warnung erst nach 12 h |
| | B3 | Herdeneffekt | Gerüchte, Hamsterkäufe: geschätzter Nachbar-Effekt × 2 |
| | B4 | Leuchttürme mit 1 Kraft | Personal gebunden, keine Verstärkung |
| C Leiter | C1 | Kälte + späte Warnung | B1 + B2 |
| | C2 | + Herdeneffekt | C1 + B3 |
| | C3 | Worst Case | C2 + B4 |
| D Hebel (je auf R0 und C3) | D1 | Vorsorge nach BBK | alle Haushalte mit 10 Tagen Essen und Wasser, Batterieradio, Bargeld, Hausapotheke, Powerbank |
| | D2 | Robuster Mobilfunk | alle Masten 72 h mit Notstrom |
| | D3 | Diesel-Nachschub für den Handel | Notstrom der Läden, Tankstellen und Apotheken endet nicht nach 20 h |
| | D4 | Besonnene Bevölkerung | Nachbar-Effekt × 0,5 (wie in Köpenick 2019 berichtet) |
| Anhang | X1 | Keine offizielle Warnung | keine Warnung, damit auch keine Verstärkung |

**Regler** auf R0 (in `szenario.json`, Abschnitt `regler`, mit Quellen):

- **Mobilfunk:** Standard ist die Berlin-Kurve mit Aggregaten (`berlin_aggregate`: 10 % in Betrieb
  nach 1 h, 35 % nach 8 h, 55 % nach 24 h, 70 % nach 48 h). Sie ist belegt, für einen großflächigen
  Ausfall aber eher optimistisch; die Variante `grossflaechig` (höchstens 25 %) läuft als Worst Case.
- **Batterieradio:** `batterieradio_anteil` = 0,25. Für Deutschland gibt es nur eine nicht
  repräsentative Umfrage mit rund 22 %; Spanien 2025 hatte 50 %, das läuft als Sensitivität.
- **BBK-Vorsorge:** `bbk_anteil` = 0,10, Spanne 0,05–0,20 (vollständige Vorsorge: 10 Tage Essen und
  Wasser und Batterieradio). Abgeleitet aus NeuENV 2013 (16,6 % mit Lebensmitteln für etwa zwei
  Wochen) und YouGov 2026 (51 % mit mindestens drei Tagen); beide Quellen im Original prüfen.
  D1 setzt 100 %.

Die alten Szenarien S1–S10 stehen zum Nachvollziehen unter `szenarien_alt` in derselben Datei.

### 5.5 Service-Abhängigkeiten

![Service-Abhängigkeiten](../ergebnisse/11_abhaengigkeiten.png)

*Abbildung 5.* Oben die Abhängigkeitstabelle aus `abm.ABHAENGIGKEITEN`, *inspiriert von den
Service-Abhängigkeitsmodellen im DLR-Projekt PreKris*: wovon jeder Service abhängt und wie das im
Modell wirkt. Unten die verfügbare Kapazität im Grundszenario: Nur wenige Läden, Tankstellen und
Apotheken haben Notstrom; nach 20 h ist ihr Diesel leer (nur der Leuchtturm wird nachversorgt), und
die Kapazität fällt auf den Rest, der ohne Strom noch geht. Alle Werte sind Annahmen.

![Web-Demo](bilder/web_demo.png)

*Abbildung 6.* Die Web-Demo (`web/index.html`) ist ein JavaScript-Port von `abm.py` auf dem Gitter.
Sie läuft ohne Installation im Browser; ein Vergleich mit Python (`web/vergleich_ergebnis.md`)
prüft, dass beide dasselbe rechnen. Ihre Oberfläche zeigt noch nicht alle Szenarien der Leiter.

## 6 Überwachen: Wie ist die Lage?

Alle Zahlen in diesem und den folgenden Abschnitten sind Mittelwerte über 30 Läufe mit der
synthetischen Bevölkerung (56.060 Agenten, 20 Replikate), sofern nicht anders angegeben.

### 6.1 Nachfrage (`03_simulation.py`)

![Verlauf über die Läufe](../ergebnisse/02_verlauf.png)

*Abbildung 7.* Anteil der Bevölkerung, der im Grundszenario R0 mindestens einmal losgegangen ist
(Mittel und 90 % der Läufe). Nach 6 Stunden sind es 6 %, nach 12 Stunden 22 %, nach 24 Stunden
28 %, nach 48 Stunden 76 % und nach 72 Stunden 90 %. Nach dem ersten Tag treibt vor allem der
Bedarf die Gänge: Vorräte und Wasser gehen zur Neige. Der Anstieg verläuft in Stufen: Nachts und in der
Dunkelheit geht kaum jemand los.

![Nachfrage gegen Kapazität](../ergebnisse/03_nachfrage.png)

*Abbildung 8.* Nachfrage pro Stunde je Service gegen die Kapazität (rot gestrichelt).

### 6.2 Kritikalitätsindex (`05_kipppunkte.py`)

![Kritikalität je Service](../ergebnisse/06_kritikalitaet.png)

*Abbildung 9.* K = Nachfrage / effektive Kapazität je Service und Stunde (rot = überlastet; zur
Schließzeit und vor der Besetzung des Leuchtturms ist K = 0). **Mit realistischem Notstrom sind
Supermarkt, Tankstelle und Apotheke/Arzt in jedem Szenario überlastet**, im Grundszenario ab
Stunde 2 bis 5 und bis auf ein Vielfaches ihrer Kapazität; das Maß „überlastete Orte“ ist deshalb
gesättigt und dient nur als Kontext. Der KAT-Leuchtturm dagegen ist im Grundszenario nie drei
Stunden am Stück überlastet.

### 6.3 Versorgung, Schutz und Resilienzkurve (`07_abhaengigkeiten.py`)

![Resilienzkurven](../ergebnisse/13_resilienzkurve.png)

*Abbildung 10.* Dieselbe Simulation, verschiedene Leistungsmaße. **Servicegrad** = bediente /
anstehende Personen pro Stunde (Sicht der Infrastruktur). **Versorgungsgrad** = Anteil der
Menschen, die weder anstehen noch ohne Essen oder ohne Wasser sind (Sicht der Bevölkerung).
**Schutzgrad** = Anteil ohne offenen Akutfall, ohne leere Dauermedikation und ohne starke
Auskühlung. Der Verlust eines Maßes ist die Fläche über der Kurve in Stunden.

| Szenario | Versorgungsverlust (h) | Schutzverlust (h) | ≥ 12 h am Stück ohne Essen/Wasser | Wartestunden an überlasteten Orten je Ew. | abgereist bis 72 h | Leuchtturm kippt |
|---|---|---|---|---|---|---|
| R0 Grundszenario | 16,6 | 14,0 | 26 % | 12,0 | 22 % | 0 % |
| B1 Kältewelle | 16,7 | 22,0 | 26 % | 12,2 | 23 % | 0 % |
| B2 Späte Warnung | 16,4 | 14,0 | 27 % | 11,7 | 22 % | 0 % |
| B3 Herdeneffekt | 21,0 | 14,0 | 26 % | 17,3 | 26 % | 0 % |
| B4 Leuchttürme mit 1 Kraft | 16,6 | 14,0 | 26 % | 12,0 | 22 % | **100 %** |
| C3 Worst Case | 20,0 | 21,9 | 26 % | 16,2 | 28 % | 97 % |
| D1 Vorsorge nach BBK | 1,7 | 12,9 | 0 % | 1,9 | 7 % | 0 % |
| D2 Robuster Mobilfunk | 16,6 | 13,9 | 25 % | 12,1 | 22 % | 0 % |
| D3 Diesel-Nachschub | 15,9 | 14,0 | 27 % | 11,5 | 12 % | 0 % |
| D4 Besonnene Bevölkerung | 14,6 | 14,0 | 26 % | 9,8 | 19 % | 0 % |
| X1 Keine Warnung | 14,1 | 14,0 | 28 % | 8,8 | 15 % | 0 % |
| *R0 mit vollem Notstrom und Diesel (Vergleich)* | 3,2 | – | – | – | – | – |

*`ergebnisse/padm_szenarien.csv` (09), `resilienz_kennzahlen.csv` (07), `kapazitaetsbedarf.csv` (05).*

- **Der Engpass ist die Versorgung der Bevölkerung, nicht der Leuchtturm.** Rund ein Viertel der
  Menschen ist im Grundszenario mindestens 12 Stunden am Stück ohne Essen oder Wasser. Ursache sind
  die wenigen Läden mit Notstrom und knappe Vorräte.
- **Das Leistungsmaß bestimmt das Urteil mit.** Der Servicegrad verliert in R0 rund 62 Stunden,
  der Versorgungsgrad rund 17, weil die Menschen zunächst Vorräte haben. Vgl. zur Lücke zwischen
  Resilienzverständnis und Resilienzmessung Halekotte, Mentges & Lichte (2024) (nur Titel bzw.
  Kurzbeschreibung bekannt).
- **Kälte trifft den Schutz, nicht die Versorgung:** B1 erhöht den Schutzverlust um 8 Stunden und
  lässt den Versorgungsverlust fast gleich.
- **Ohne Warnung ist der Versorgungsverlust kleiner** (X1 14,1 statt 16,6 h): Gewarnte gehen früher
  los, und die wenigen offenen Läden werden schneller leer. Das ist ein Modellbefund, kein Plädoyer
  gegen Warnungen: Gewarnte finden Notruf, Wasser und Wärme am Leuchtturm, was der Versorgungsgrad
  nur teilweise abbildet.

### 6.4 Verkehrsnachfrage (`07_abhaengigkeiten.py`)

![Verkehrsnachfrage](../ergebnisse/12_verkehrsnachfrage.png)

*Abbildung 11.* Autofahrten pro Stunde nach Ziel (Hinfahrten von Agenten mit Auto, dazu je
abreisendem Haushalt ein Auto). Im Grundszenario sind es für die ganze Stadt rund 115.000 Fahrten in
72 h mit Spitzen um 9.000 pro Stunde; ein großer Teil ist Suchverkehr: Wer an einem dunklen oder
überlasteten Ort aufgibt, fährt später wieder los. Mit vollem Notstrom sind es rund 88.000, mit
BBK-Vorsorge rund 34.000, mit Herdeneffekt rund 154.000. Die Datei
`ergebnisse/verkehrsnachfrage.csv` ist als **mögliche Schnittstelle zu einem
Verkehrsnachfragemodell** gedacht.

### 6.5 Wen erreicht die Warnung? (`09_warnung_padm.py`)

![Warnreichweite je Kanal](../ergebnisse/17_warnreichweite.png)

*Abbildung 12.* Über welchen Kanal die Warnung die Menschen **zuerst** erreicht, im Grundszenario
und mit robustem Mobilfunk (D2). Im Grundszenario ist das Netz zur Warnung nach 3 h weitgehend weg:
App und Cell Broadcast erreichen zuerst nur rund 15 %, die Sirene 22 %, Nachbarn 20 %, das
Batterieradio 16 %. Bis Stunde 24 erreicht die Warnung 95 %, beachtet wird sie von 66 %, verstanden
von 44 %. Mit robustem Mobilfunk sind es 99 %, 69 % und 47 %; zuerst kommt sie dann per Cell
Broadcast (38 %) und App (26 %). Dass auch dann nur knapp die Hälfte versteht, folgt daraus, dass
Beachten und Verstehen Eigenschaften der Person sind. Die Validierung zeigt, dass das Modell
eher **zu schnell** informiert (Abschnitt 9.4, Muster M10).

### 6.6 Wie reagieren die Menschen? (`09_warnung_padm.py`)

![Reaktionen und Hortkäufe](../ergebnisse/18_reaktionen.png)

*Abbildung 13.* Links die gewählten Reaktionen, rechts die Neuzugänge in Schlangen, davon die
Hortkäufe. **Hortkäufe machen im Grundszenario etwa 8 % der Nachfrage aus** (Herdeneffekt 10 %,
BBK-Vorsorge 16 %, weil gut Vorbereitete beim Gang in den Laden mehr mitnehmen). Die Reaktion ist ein
Zustand und wirkt mit geschätzten Koeffizienten auf die Rate loszugehen: Abwarten senkt sie, Horten
erhöht sie.

### 6.7 Lagebild auf der Karte (`st_augustin/`)

![Karte Sankt Augustin](bilder/karte_sankt_augustin.png)

*Abbildung 14.* Dasselbe Modell auf der Karte: Die Karte ruft `abm.simuliere` mit der synthetischen
Bevölkerung auf und ordnet die Nachfrage danach über ein Gravitationsmodell (Weglängen im
Straßennetz) den 78 echten Orten aus OpenStreetMap und der Liste der KAT-Leuchttürme zu. Im HTML
stehen nur Zählwerte je 100-m-Zelle; der Browser streut die Punkte. Funkmasten (1-km-Zellen) gehen
stundengenau an und aus. Mit 17 Szenarien und je 10 Läufen
(`st_augustin/ergebnisse/szenarien_monte_carlo.csv`): Im Grundszenario liegt der Versorgungsgrad
im Mittel bei 77 %, 26 % der Menschen sind mindestens 12 Stunden am Stück unversorgt, alle 18
Supermärkte sind überlastet, kein Leuchtturm. Die Leuchttürme kippen nur mit 1 Kraft (B4 in allen,
C3 in 90 % der Läufe). Mit BBK-Vorsorge (D1) ist niemand 12 Stunden unversorgt; Diesel-Nachschub (D3)
halbiert die Abreisen. Die Mobilfunkmasten kommen nach der Berlin-Kurve zurück (nach 24 h rund 42 %
in Betrieb, mit robustem Netz 91 %). Bezeichnung: **räumlich verankertes ABM, kein digitaler Zwilling.**

## 7 Antizipieren: Wo liegen die Grenzen?

### 7.1 Wie viel Kapazität braucht ein KAT-Leuchtturm? (`05_kipppunkte.py`)

In einer früheren Fassung war die Kapazität der Anlaufstelle so gewählt, dass das Grundszenario knapp unter
einem Kipppunkt lag. Das Annahmen-Register hat das als Zirkelschluss benannt. Jetzt ist
die Kapazität hergeleitet (Abschnitt 5.3), und die Frage dreht sich um: **Wie viel Kapazität wäre
nötig?** Ein Lauf gilt als gekippt, wenn der Leuchtturm mindestens 3 Stunden am Stück über
Kapazität ist (K > 1); gesucht ist die kleinste Kapazität mit P(Kippen) ≤ 10 %.

![Kapazitätsbedarf](../ergebnisse/21_kapazitaetsbedarf.png)

*Abbildung 15.* Links die Kipp-Wahrscheinlichkeit über die Kapazität, rechts der Bedarf je
Szenario, umgerechnet auf einen Leuchtturm in Sankt Augustin (6 Leuchttürme, je rund 9.300 Ew.).

- Im Grundszenario reichen rund 22 Anliegen pro Stunde je Leuchtturm, also **2 Kräfte**; die
  geplanten 4 Kräfte haben gut den doppelten Puffer. Die Spitzenlast liegt bei K ≈ 0,6.
- **Mehr Information erhöht den Bedarf:** Mit robustem Mobilfunk (D2) und mit BBK-Vorsorge (D1)
  braucht es 3 Kräfte, weil mehr Menschen von den Leuchttürmen erfahren. Ohne Warnung (X1) bleibt er bei 1 Kraft, weil die
  Leuchttürme unbekannt bleiben.
- Mit nur 1 Kraft kippt der Leuchtturm in jedem Lauf (B4), im Worst Case in 97 %. Die Versorgung der Bevölkerung ändert
  sich dadurch kaum, weil nur wenige Menschen ihn nutzen.
- **Im Worst Case verstärken Vorsorge und Netz die Last:** In D1_C3 und D2_C3 ist die Spitzenlast am
  schwach besetzten Leuchtturm höher als in C3 (K ≈ 3,8 bzw. 3,6 statt 2,2). Wer Information
  verbessert, muss die Anlaufstellen mitplanen.

### 7.2 Gibt es einen Kipppunkt?

![Bifurkation über den sozialen Einfluss](../ergebnisse/07_bifurkation.png)

*Abbildung 16.* Verhalten und Last über den Faktor auf den geschätzten sozialen Einfluss (0–3) bei
der Bezugskapazität aus 7.1.

**Nein, im untersuchten Bereich nicht.** Bei der Bezugskapazität (6, der Bedarf von R0) findet die
Analyse für R0, B1, B2 und C1 über den sozialen Faktor 0 bis 3 keine Schwelle
(`ergebnisse/kipppunkte.csv`). D1 und D2 brauchen mehr Kapazität (7.1) und liegen deshalb schon
fast ohne sozialen Einfluss darüber; das ist ein Kapazitätsmangel, keine Kaskade. Der Herdeneffekt belastet die
Läden, kaum aber den Leuchtturm. Dazu kommt der **Puls-Test** aus der Validierung (Abschnitt 9.4):
Fällt der Leuchtturm 6 Stunden aus, ist die Schlange spätestens eine Stunde nach der Wiederöffnung
wieder auf dem Verlauf ohne Ausfall, auch bei dreifachem sozialem Einfluss. Das System ist am
Leuchtturm **monostabil**. Es gibt eine **Überlastschwelle**, aber keinen Kipppunkt im Sinne einer
Bifurkation mit Hysterese. Die Kipppunkte der früheren Fassung hingen an der kalibrierten
Kapazität und sind überholt.

**Version 2: Schwellen statt Kipppunkte** (`13_v2_kipppunkte.py`, 20.12.2026; erkundend, nicht
präregistriert). Dieselbe Frage auf der V2-Basis mit Netz, Kräfte-Pools und Gruppenmaßen:
sozialer Einfluss 0 bis 3 in 13 Stufen, je 20 Läufe, in R0 und mit allen sechs Stressoren aus
Design A („alle an“). Dazu kommen die Zahl der Rettungswagen und die Kapazität des Leuchtturms.

![Kipppunkte Version 2](../ergebnisse/26_v2_kipppunkte.png)

*Abbildung 16b.* Version 2. A: Anteil der Läufe mit mindestens 3 h Überlast und Mangelstunden
(Y2) über den sozialen Einfluss. B: mittlere Wartezeit auf einen Rettungswagen und Stunden mit
offenem schwerem Notfall (Y5c) über die Zahl der Wagen. D: Resilienzkurven. Simuliert.

- **Auch in Version 2 gibt es keinen Kipppunkt.** Der Leuchtturm ist in keinem Lauf überlastet,
  Läden, Tankstellen und Apotheken sind es in jedem. Das gilt für alle neun Varianten aus Dauer
  und Grenze der Überlast-Definition; nur bei „alle an“ zeigen zwei davon am Leuchtturm keine klare
  Schwelle. Die Mangelstunden steigen mit dem sozialen Einfluss fast linear, im Stadtmittel von
  16,8 auf 28,5 h (R0) und für Alleinlebende ab 75 von 22,8 auf 33,6 h. Das vorab gewählte
  Kriterium für einen nichtlinearen Verlauf ist nirgends erfüllt.
- **Der Rettungsdienst hat einen Überlastbereich.** Die Wartezeit steigt fließend, je weniger Wagen
  es gibt; die Grenze von 1 h ist gesetzt. Ab 4 Wagen für die Stadt liegt die
  mittlere Wartezeit unter 1 h (R0 0,96 h). Mit 3 Wagen sind es 4,0 h, mit 2 Wagen 7,8 h, und die
  Stunden mit offenem schwerem Notfall steigen von 17 auf 29 je 1.000 Einwohner (mit 1 Wagen 56).
  Gerechnet wurde dabei ohne Verstärkung. Die V2-Basis hat tags 4 und nachts 3 Wagen, dazu ab
  Stunde 6 zwei zur Verstärkung. Sie liegt damit über der Schwelle, und darum wird der
  Rettungsdienst in Design A nie knapp (10.6).
- **Der Leuchtturm hat Reserve.** Überlastet ist er erst unter etwa 45 % seiner geplanten Kapazität
  (alle an ohne Herdenverhalten: 35 %). Selbst dann ändern sich die Mangelstunden um weniger als 0,1 h.
- **Das System erholt sich innerhalb von 72 h nicht vollständig.** Der Anteil Versorgter fällt im
  Tiefpunkt auf 45 % (alle an: 26 %). Der Anteil mit Schutz (Wärme, Medikamente, Notfallhilfe)
  sinkt bei allen Stressoren bis Stunde 72 auf 17 % und erholt sich im Szenario nicht.

Das Ergebnis von Version 1 bleibt also: Es gibt **Überlastschwellen** (Läden, Rettungsdienst,
Leuchtturm bei weniger als der Hälfte der Kapazität), aber keine Kaskade, in der das System in
einen zweiten Zustand kippt. Der Puls-Test auf Version 2 rechnet die Validierung; sein Ergebnis
steht dort in Teil 8: keine Hysterese.

### 7.3 Compound Events: verstärken sich die Stressoren? (`05_kipppunkte.py`, Teil F)

Ein **2⁴-Design** kreuzt die vier Stressoren B1–B4 vollständig (16 Zellen, je 20 Läufe mit
gleichen Seeds, also gepaart). Der **Compound-Überschuss** ist
C3 − R0 − Σ(Bᵢ − R0): Ist er positiv, verstärken sich die Stressoren; ist er negativ, überlappen sie.

![Compound-Leiter](../ergebnisse/22_compound_leiter.png)

*Abbildung 17.* Oben die Leiter R0 → C1 → C2 → C3 (rot) gegen die Summe der Einzeleffekte (grau),
unten die Wirkung der Hebel auf R0 (blau) und auf C3 (rot), mit Bootstrap-Intervallen.

| Maß | R0 | C3 | Summe der Einzeleffekte | Compound-Überschuss [95 %] |
|---|---|---|---|---|
| Versorgungsverlust (h) | 16,6 | 20,0 | +4,2 | **−0,80** [−1,00; −0,59] |
| Wartestunden an überlasteten Orten je Ew. | 12,0 | 16,2 | +5,0 | −0,79 [−1,03; −0,54] |
| Schutzverlust (h) | 14,0 | 21,9 | +8,0 | −0,12 [−0,16; −0,07] |
| ≥ 12 h ohne Essen/Wasser | 26,2 % | 26,4 % | +0,4 Pp | −0,2 Pp [−0,4; 0,0] |

*`ergebnisse/compound_effekt.csv`, `faktoriell_effekte.csv`.*

- **Der Compound-Effekt ist leicht negativ:** Die Stressoren überlappen, statt sich zu verstärken.
  Wer wegen des Herdeneffekts schon unterwegs ist, kann durch eine späte Warnung nicht noch später
  losgehen.
- **Treiber:** Der Herdeneffekt treibt die Versorgung (+3,9 h), die Kälte den Schutz (+8,0 h). Die
  einzige nennenswerte Wechselwirkung ist späte Warnung × Herdeneffekt (−0,4 h).
- Der Befund gilt **unter den modellierten Kopplungen.** Kälte wirkt im Modell nicht auf Akkus, Masten
  oder Einsätze; solche Kopplungen könnten den Überschuss positiv machen.

### 7.4 Frühwarnsignale

![Frühwarnsignale](../ergebnisse/08_fruehwarnsignale.png)

*Abbildung 18.* Autokorrelation und Varianz der Leuchtturm-Last über den sozialen Einfluss. Ohne
Schwelle im Bereich haben die Signale nichts, wovor sie warnen könnten; das deckt sich mit dem
Puls-Test. Die Grafik bleibt als Methodendemonstration im Bericht.

### 7.5 Raum

Das räumliche Modell wurde auf `abm.simuliere` umgestellt. Der frühere
Pooling-Befund (getrennte Schlangen brauchen grob 10–20 % mehr Kapazität als ein gemeinsamer Topf)
stammt aus einer früheren, eigenen Schleife der Karte und ist mit dem jetzigen Modell nicht neu
gerechnet.

## 8 Reagieren: Was hilft?

### 8.1 Hebel auf das Grundszenario und auf den Worst Case

| Hebel | Versorgungsverlust auf R0 | auf C3 | ≥ 12 h unversorgt auf R0 | Wartestunden je Ew. auf R0 |
|---|---|---|---|---|
| D1 Vorsorge nach BBK | **−14,8 h** | **−15,3 h** | −26 Pp | −10,0 |
| D2 Robuster Mobilfunk | −0,07 h (n. s.) | −0,02 h (n. s.) | −0,8 Pp | +0,04 (n. s.) |
| D3 Diesel-Nachschub für den Handel | −0,6 h | −0,6 h | +0,7 Pp | −0,5 |
| D4 Besonnene Bevölkerung | −2,0 h | **−5,2 h** | −0,1 Pp | −2,2 |

*Gepaarte Differenzen mit Bootstrap-Intervall (`ergebnisse/hebel_r0_c3.csv`); n. s. = Intervall
schließt 0 ein.*

- **Vorsorge der Haushalte ist mit Abstand der stärkste Hebel** und wirkt auf R0 und im Worst Case
  fast gleich stark.
- **Besonnenheit wirkt unter Last stärker:** Im Worst Case 2,6-mal so stark wie auf R0, weil dort
  der Herdeneffekt verdoppelt ist.
- **Robuster Mobilfunk und Diesel-Nachschub ändern die Versorgung wenig.** Mobilfunk hilft der
  Warnkette (99 % statt 95 % gewarnt), und Diesel-Nachschub halbiert die Abreise (12 % statt 22 %),
  aber die wenigen Läden mit Notstrom bleiben der Engpass.

### 8.2 Notstrom

![Notstrom als Hebel](../ergebnisse/14_notstrom_hebel.png)

*Abbildung 19.* Versorgungsverlust über den Notstrom-Anteil von Läden, Tankstellen und Apotheken.

Mit unbegrenztem Diesel sinkt der Versorgungsverlust von 17,4 Stunden ohne Notstrom auf 5,9 bei
50 % und 3,3 bei 100 %. **Reicht der Diesel aber nur 20 Stunden, bringt mehr Notstrom fast nichts**
(rund 15 Stunden, gleich ob 30 % oder 100 %). Notstrom ohne Diesel-Nachschub verschiebt das Problem
nur. Voller Notstrom mit Diesel ist damit ein starker, aber teurer Hebel; D3 (Diesel nur für die
wenigen, die schon Notstrom haben) reicht nicht.

### 8.3 Wie viele Haushalte müssten vorsorgen? (`07_abhaengigkeiten.py`)

![Dosis-Wirkung BBK-Vorsorge](../ergebnisse/23_bbk_dosis_wirkung.png)

*Abbildung 20.* Anteil der Haushalte mit vollständiger Vorsorge nach BBK-Ratgeber von 0 bis 100 %,
auf R0 und C3 (10 Läufe je Punkt).

Der Anteil, der mindestens 12 Stunden am Stück ohne Essen oder Wasser ist, fällt **nahezu linear**:
von 29 % ohne Vorsorge über 26 % beim Status quo (10 %) bis 0 bei 100 %. **Unter 5 % kommt man erst
ab rund 80 % vorsorgender Haushalte** (R0 80 %, C3 82 %). Schon die Spanne des Status quo (5–20 %)
macht einen Unterschied von 17,5 zu 14,7 Stunden Versorgungsverlust. Den Schutzgrad hebt Vorsorge
kaum, weil Kälte und Akutfälle nicht vom Vorrat abhängen.

### 8.4 Warnung und weitere Regler (`09_warnung_padm.py`)

![Szenarien und Regler](../ergebnisse/19_padm_szenarien.png)

*Abbildung 21.* Alle Szenarien (blau) und die Regler auf R0 (grau), Mittel aus 30 Läufen.

| Regler auf R0 | gewarnt 24 h | verstanden 24 h | Versorgungsverlust | abgereist |
|---|---|---|---|---|
| R0 (Standard) | 95 % | 44 % | 16,6 h | 22 % |
| Kampagne (Bewältigung +0,5 SD, Vorrat +2 Tage) | 95 % | 43 % | **7,0 h** | 16 % |
| Vertrauen niedrig (−1) / hoch (+1) | 95 % / 95 % | 14 % / 72 % | 15,8 / 17,4 h | 17 % / 26 % |
| Warnmix nur App | 82 % | 38 % | 16,1 h | 21 % |
| Batterieradio 50 % (Spanien) | 97 % | 45 % | 16,7 h | 22 % |
| Mobilfunk großflächig | 93 % | 42 % | 16,6 h | 21 % |
| BBK-Vorsorge 5 % / 20 % | 95 % / 96 % | 43 % / 44 % | 17,5 / 14,7 h | 22 % / 20 % |
| Survey-Niveau (ohne Spiel-Effekt) | 95 % | 43 % | 14,5 h | 19 % |
| Folgegänge mit Hazard-Rate (alte Variante) | 95 % | 44 % | 17,6 h | 24 % |

- Eine **Kampagne vor der Krise** wirkt stärker als jeder Hebel außer der vollen Vorsorge.
- **Vertrauen** wirkt stark auf das Verstehen, kaum auf die Versorgung.
- Rechnet man mit dem Survey-Niveau statt mit dem Spiel, ist der Versorgungsverlust 2 Stunden
  kleiner. Der Spiel-Effekt heißt deshalb **Format-Effekt** (Spiel gegen Fragebogen): Er zeigt, dass
  die Erhebungsform das Ergebnis verschiebt, nicht, welches Format echtes Verhalten trifft.

In der Web-Demo sind Warnzeitpunkt, Kapazitäten, Notstrom, Diesel, Warnmix, Kampagne und Vertrauen
Regler.

## 9 Lernen: Wie wird das Modell besser?

### 9.1 Studienplanung (`06_power_analyse.py`)

![Simulationsbasierte Power-Analyse](../ergebnisse/10_power_analyse.png)

*Abbildung 22.* Für jedes Design (N Befragte, V Vignetten pro Person) werden 100 Studien simuliert
und mit demselben Hazardmodell geschätzt. Fehlt ein seltenes Merkmal in einer kleinen Stichprobe,
wird nur dieser Parameter ausgeklammert; die Power zählt nur gültige Läufe. Der soziale Einfluss ist
schon ab 100–200 Befragten präzise. Engpass ist der Format-Effekt des Spiels: Er braucht etwa 400
Befragte mit 3 Vignetten, sind die Effekte nur halb so groß, etwa 1.600. **Empfehlung: N ≈ 1.000,
3 Vignetten.**

### 9.2 Bayes-Update des Lagebilds (`08_lagebild_bayes.py`)

*Eine vereinfachte, von ERIMap inspirierte Idee* (Schneider, Halekotte, Comes, Lichte & Fiedrich,
2025). Uns sind nur Titel und Kurzbeschreibung bekannt; hier wird nichts davon nachgebaut. Gemeinsam
ist nur die Grundidee, Beobachtungen laufend zu verarbeiten.

Während eines simulierten Ausfalls kommen stündlich nur ungenaue Lagemeldungen über die Schlangen am
Supermarkt und am Leuchtturm an. Unbekannt ist die Stärke der sozialen Ansteckung θ. Die Likelihood
wird aus vielen Modellläufen je θ angenähert („synthetische Likelihood“, Gitter mit 2.500 Agenten),
der Posterior auf einem Gitter berechnet. Weil aufeinanderfolgende Stunden nicht unabhängig sind,
wird die Likelihood gedämpft; die Dämpfung τ ist auf eigenen Abstimmungsläufen geschätzt. Seit
der neuen Fassung sagt das Lagebild nicht mehr ein Kippen des Leuchtturms vorher (das gibt es nicht mehr),
sondern eine **kritische Versorgungslage** (Versorgungsgrad unter 50 %) in den nächsten 6 bzw. 12
Stunden.

![Bayes-Update des Lagebilds](../ergebnisse/lagebild_bayes.png)

*Abbildung 23.* Eine ruhige und eine kritische Lage. Oben die Lagemeldungen, Mitte der Posterior von
θ, unten die vorhergesagte Wahrscheinlichkeit einer kritischen Lage mit und ohne Lagemeldungen.

![Kalibrierung des Lagebilds](../ergebnisse/lagebild_kalibrierung.png)

*Abbildung 24.* Prüfung an simulierten Lagen, getrennt von den Abstimmungsläufen. Das wahre θ liegt in 89–97 % der Fälle im 90-%-Intervall
(Dämpfung τ = 0,40). Mit Lagemeldungen ist die 12-h-Vorhersage deutlich besser als nur mit dem
Prior: Brier-Skill 0,79 [0,73; 0,85]; nach 24 h Brier 0,04 statt 0,15. Ist das Modell absichtlich
falsch (Supermarkt-Kapazität 80 % der Annahme), sinkt die Abdeckung auf 62–85 % und der Skill auf
0,75: Das Lagebild bleibt nützlich, aber seine Intervalle sind dann zu schmal. Diese
Prüfung testet nur die innere Stimmigkeit: Dasselbe Modell erzeugt und schätzt die Daten.

### 9.3 Ein Bayes'sches Netz für Prognose und Diagnose (`10_bayes_netz.py`)

Auch das ist nur *von ERIMap inspiriert*. Das Netz beschreibt, wie Szenario (Mobilfunk, Kälte,
Notstrom, Vorsorge, Ansteckung), Warnkette, Nachfrage je Service, Überlastung und Versorgung
voneinander abhängen. Zielknoten ist die **Versorgungslücke** (mindestens 10 %
der Menschen 12 Stunden am Stück ohne Essen oder Wasser). Pflichtkanten sind von Hand gesetzt,
weitere Kanten schlägt eine Bootstrap-Strukturbearbeitung vor; die Tabellen werden aus vielen
ABM-Läufen auf dem Gitter gezählt und in 5-facher Kreuzvalidierung geprüft.

![Struktur des Bayes'schen Netzes](../ergebnisse/bayes_netz_struktur.png)

*Abbildung 25.* Struktur mit Pflicht- und gelernten Kanten.

![Prognose und Diagnose](../ergebnisse/bayes_netz_inferenz.png)

*Abbildung 26.* Links vorwärts (Prognose), rechts rückwärts (Diagnose).

![Prüfung des Bayes'schen Netzes](../ergebnisse/bayes_netz_kalibrierung.png)

*Abbildung 27.* Prüfung gegen zurückgehaltene Läufe und gegen direkte ABM-Läufe.

- **Vorwärts** sagt das Netz die Versorgungslücke gut vorher (Brier-Skill 0,85 gegenüber der
  Grundrate; von Hand gesetzt 0,87). Eine Tabelle, die jede Szenario-Kombination direkt auszählt,
  ist besser (0,91; gepaarte Differenz −0,064 [−0,083; −0,048]). Das ist der Preis der Struktur.
  Gegen direkte ABM-Läufe liegt das Netz in 25 von 32 Prüfgrößen im Intervall der Läufe (mittlere
  Abweichung 2,5 Prozentpunkte).
- **Rückwärts** erkennt das Netz aus Überlastungen und Versorgungslage sehr gut, ob Notstrom fehlte
  (Brier-Skill 0,86) und ob die Haushalte schlecht vorgesorgt hatten (0,85). Ansteckung (0,22) und
  Mobilfunk (0,15) sind kaum zu erkennen, Wasser und Kälte gar nicht, weil sie die Versorgung im
  Modell nicht verändern. Den Mobilfunkausfall verrät eher die Warnkette: Wird die Warnung schlecht
  verstanden, steigt seine Wahrscheinlichkeit von 49 % auf 66 %.
- Für ein Lagebild heißt das: **Welche Beobachtungen man braucht, hängt davon ab, welche Ursache man
  erkennen will.** Überlastungsmeldungen genügen für Notstrom und Vorsorge, für den Netzausfall
  braucht man Meldungen aus der Warnkette.

Grenzen: Das Netz ist statisch und fasst 72 h in einen Zustand zusammen; die Diskretisierung kostet
Information; alle Fälle stammen aus demselben Simulationsmodell, auf dem Gitter.

### 9.4 Validierung an fremden Ereignissen und Sensitivität (`validierung/`)

Die vollständige Darstellung steht in [validierung.md](validierung.md). Die Zahlen hier stammen aus dem Gesamtlauf vom
18.12.2026 auf dem Mac; `validierung.md` beschreibt einen früheren Lauf in einer anderen Umgebung,
dessen Werte um wenige Zehntel abweichen. Die Ampel ist in beiden gleich. Muster, Zielwerte,
Toleranzen und die Ampelregel wurden **vor** dem ersten Lauf festgelegt (Präregistrierung mit
SHA-256-Prüfwert in `validierung/praeregistrierung_sha256.txt`). Kalibriert ist nur das
Berlin-Muster M1; es läuft als Kontrolle mit und zählt nicht als Treffer.

![Muster-Ampel](../validierung/V1_muster_ampel.png)

*Abbildung 28.* Zehn Muster aus Berlin 2025, Köpenick 2019, Texas 2021, Spanien 2025, Warntag 2024
und Münsterland 2005.

- **Kein Muster ist rot.** Von den neun nie kalibrierten Mustern sind vier ohne Einschränkung grün:
  Notunterkünfte kaum genutzt (Köpenick, Texas), Anteil, der das Zuhause verlässt (Texas: Modell
  11 %, Ziel 18 %), und der stärkste Treffer, dass gut ein Drittel der Radiohörenden erst nach mehr
  als zwei Stunden erreicht wurde (Spanien: 36,1 % gegen 35,8 %). Zwei sind grün, aber schwache Tests
  (Wasser und Medikamente nach 12 h), drei gelb.
- **Die Gelb-Fälle zeigen in eine Richtung:** Das Modell informiert zu schnell (Münsterland: 75 %
  nach 5 h statt 50 %) und schickt selbst nach der Kalibrierung rund dreimal so viele Menschen zum
  Leuchtturm wie in Berlin (3,3 % statt 1 %).

![Morris-Screening](../validierung/V2_morris.png)

*Abbildung 29.* Morris-Elementareffekte für 18 gesetzte Annahmen (400 Läufe).

![Sobol-Indizes](../validierung/V3_sobol.png)

*Abbildung 30.* Sobol-Indizes für die fünf wichtigsten Annahmen (1.812 Läufe).

- **Was die Ergebnisse treibt:** Ob Menschen versorgt bleiben, hängt vor allem an der Kapazität der
  Läden im Ausfall, am sozialen Einfluss und an der Vorsorge der Haushalte (Sobol, Versorgungsgrad:
  sozialer Faktor 0,52, Ladenkapazität 0,40). Die Leuchtturm-Last hängt fast nur an seiner
  Kapazität (0,98). Bei Versorgung und Last verhält sich das Modell fast additiv.
- **Ohne messbare Wirkung im Grundszenario:** Aufstockung nach der Warnung, Wärmeplätze und der
  Anteil, der die Leuchttürme vorher kennt. In R0 ist die Wärmestube nie voll; im Kälte-Szenario
  wäre die Analyse zu wiederholen.

![Puls-Test](../validierung/V4_hysterese.png)

*Abbildung 31.* Puls-Test: Der Leuchtturm fällt in Stunde 24–30 aus. In allen 50 Paaren (5 Stufen
des sozialen Einflusses × 10 Seeds) ist die Schlange spätestens eine Stunde nach Wiederöffnung
wieder auf dem Verlauf ohne Ausfall: keine Hysterese (Abschnitt 7.2).

## 10 Version 2: Wen trifft eine Krisenverkettung?

*Stand 20.12.2026. Version 1 (Abschnitte 5–9) ist als Tag `v1.0` eingefroren. Version 2 baut
darauf auf; mit V1-Einstellungen rechnet das Modell weiterhin bitgleich wie `v1.0`.*

Version 1 fragt, wie es der Stadt geht. Version 2 fragt, **wen** es trifft. Hauptgruppe sind
Menschen ab 75, die allein in einer Privatwohnung leben (G1, 2.825 Personen, 5,0 %). Sekundär
werden betrachtet: Pflegebedürftige (G2), Menschen ohne Auto (G3) und Haushalte mit Kind unter 6
(G4). „Mitte“ heißt: in keiner dieser Gruppen. Fragen, Gruppen, Maße, Mindestrelevanz und
Auswertung waren **vor** dem Hauptlauf öffentlich registriert: Teil 1 unter
<https://osf.io/kb58w/>, Teil 2 (nach der Vorprüfung) unter <https://osf.io/b6zva/>, Nachtrag 2b (Modul B) unter <https://osf.io/9xpf7/>. Die
Simulationsexperimente sind nach STRESS-ABS beschrieben ([stress.md](stress.md)).

### 10.1 Was im Modell neu ist

Alle Bausteine stehen in [odd.md](odd.md) (markiert mit [V2]), alle neuen Annahmen mit Spanne im
erzeugten Register [annahmen_register_v2.md](annahmen_register_v2.md).

| Baustein | Inhalt |
|---|---|
| Bevölkerung | Pflegebedarf nach Pflegestatistik 2025 (Alter × Geschlecht × Wohnform), Gruppen G1–G4 |
| Soziales Netz | Haushalte mit Hausgemeinschaft und Nachbarschaft, Familie, Bekannten, Pflegediensten und digitalen Gruppen; Herdenverhalten als komplexe Ansteckung (erst ab 2 Kontakten) |
| Gegenseitige Hilfe | Nachbarschaftshilfe mit Budget (Helfende geben aus eigenen Vorräten), Nachsehen bei Alleinlebenden ab 75, Besuche des Pflegedienstes mit Triage |
| Kräfte | Rettungsdienst als Pool aus RTW mit Fahrzeiten zu Kliniken außerhalb und Krankentransporten; Feuerwehr als gemeinsamer Personalpool mit Vorrang (Brand, Heime, Leuchtturm) |
| KRITIS | Kinderklinik, Notaufnahmen außerhalb, Dialyse, 4 Pflegeheime ohne eigenen Notstrom |
| Winter-Kopplungen (Schalter S) | Akkus und Mast-Batterien schwächer bei Frost, mehr Notfälle, Leitungen frieren ein |
| Masten | 22 Masten aus der öffentlichen Zählung der EMF-Datenbank je 1-km-Zelle, mit Redundanz |
| Maße | Y1 (≥ 12 h am Stück mit ≥ 2 Mängeln), Y2 (Mangel-Personenstunden), Y5c (Stunden mit offenem schwerem Notfall je 1.000) und Verteilungsmaße, je Gruppe |

**Was sich gegenüber V1 ändert** (R0, gleiche Messung, nicht gepaart; `ergebnisse/v2_gegen_v1.csv`):
Im Stadtmittel ändert sich wenig (Y1 2,1 % → 1,9 %, Y2 21,1 → 20,7 h). Für G1 sinkt die Belastung
deutlich: Y2 32,3 → 26,1 h, Versorgungsverlust 25,1 → 20,1 h. Der Grund ist vor allem das Netz,
das gezielt Älteren hilft (10.4). Stunden mit offenem schwerem Notfall (Y5c) fallen von 72 auf
16 je 1.000, weil Notfälle jetzt aus der realen Grundrate des Rettungsdienstes kommen statt aus
der zu hohen Akutrate von V1.

### 10.2 Design und Präregistrierung

- **Vorprüfung** (570 Läufe): Ein Faktor fällt aus dem Plan, wenn sein Effekt in allen Lagen,
  Gruppen und Maßen innerhalb einer kleinen Grenze liegt. Gestrichen wurde nur **F**
  (Feuerwehr knapp): Der Engpass ist der Notruf ohne Netz, nicht die Besetzung des Leuchtturms.
  Das war vorab als Nullbefund vorhergesagt.
- **Design A:** Kältewelle (K, 3 Stufen) × späte Warnung (W) × Herdenverhalten (H) × schwache
  Nachbarschaftshilfe (N) × Mobilfunk großflächig (M) × Wasserausfall (A) × Winter-Kopplungen (S)
  = 192 Zellen × 30 gepaarte Läufe = **5.760 Läufe**.
- **Hypothesen:** Der Compound-Überschuss IC = (alle an − R0) − Σ Einzeleffekte ist in G1 um mehr
  als δ größer als in der Mitte. H-A1 auf Y1 (δ = 2,0 Pp), H-A2 auf Y2 (δ = 4,61 h). Entscheidung
  über 98,75-%-Intervalle: „bestätigt“ (ganz über δ), „widerlegt“ (ganz in ±δ) oder „unklar“.
- **Verblindung:** Die Rohläufe wurden direkt nach dem Lauf versiegelt (SHA-256) und erst nach der
  Registrierung von Teil 2 geöffnet. Abweichungen von der Registrierung sind dort nummeriert
  aufgeführt (Teil 2, Abschnitt 6).

### 10.3 Ergebnis Design A: kein überproportionaler Compound-Effekt

![Compound je Gruppe](bilder/v2_compound_gruppen.png)

*Abbildung 32.* Je Gruppe: R0 (grau), die additive Erwartung aus R0 plus der Summe der sechs
Einzeleffekte (blau) und der gemessene Wert, wenn alle sechs Stressoren zusammenkommen (orange).
Der Abstand von Blau zu Orange ist der Compound-Überschuss. Mittel über 30 gepaarte Läufe,
Winter-Kopplungen an, Kältestufe 1. Simuliert. Skript: `report/skripte/abbildung_v2_compound.py`.

| Hypothese | Maß | Δ = IC_G1 − IC_Mitte | 98,75-%-Intervall | δ | Entscheidung |
|---|---|---|---|---|---|
| H-A1 | Y1 | +0,09 Pp | [−0,58; +0,80] | 2,0 Pp | **widerlegt** |
| H-A2 | Y2 | +0,81 h | [+0,30; +1,34] | 4,61 h | **widerlegt** |

- **Die Haupthypothese ist widerlegt.** Die Verkettung aller sechs Stressoren trifft
  Alleinlebende ab 75 **nicht über die Summe der Einzeleffekte hinaus** stärker als die Mitte. In
  Y2 gibt es einen kleinen Mehr-Effekt von knapp einer Stunde. Er ist größer als in allen 20
  Platzhalter-Gruppen, liegt aber weit unter der vorab festgelegten Mindestrelevanz von 4,6 h.
- **G1 ist trotzdem stärker belastet.** Wenn alle Stressoren zusammenkommen, sind 15,4 % von G1
  schwer mehrfach depriviert, in der Mitte 11,1 %; in Y2 sind es 46,3 gegen 38,1 Stunden. Der
  Abstand entsteht aus den Einzeleffekten, vor allem aus der Kälte: Der lineare Kälte-Kontrast in
  Y1 ist in G1 10,8 Pp, in der Mitte 8,4 Pp. Für die Planung heißt das: G1 braucht Hilfe, weil jede
  einzelne Störung sie stärker trifft, nicht weil sich die Störungen bei ihnen besonders aufschaukeln.
- **Sekundär (Holm):** Auch für G2, G3 und G4 sind alle sechs Kontraste widerlegt (|Δ| ≤ 0,5).
  Kälte × Wasser trifft G1 nicht stärker als die Mitte; die Richtung ist sogar leicht negativ
  (Y1 −0,62 Pp, Y2 −0,20 h).

**Beschreibend und erkundend** (nicht präregistriert bzw. ohne Hypothese, so gekennzeichnet):

- **Die Richtung des Compound-Effekts hängt am Maß.** In Y1 ist er im Stadtmittel überadditiv
  (+1,6 Pp; „alle an“ − R0 = +9,3 Pp gegen +7,7 Pp als Summe der Einzeleffekte, also rund 20 %
  mehr). Größter Treiber ist Kälte × Wasserausfall (+0,8 Pp). In Y2 ist er unteradditiv
  (−1,5 h), vor allem weil sich späte Warnung und Herdenverhalten überlappen (W × H −1,3 h). Die
  Überlappung liegt bei der Versorgung, nicht bei der Information; warum, wurde nicht untersucht.
- **Was die Streuung erklärt:** Y1 hängt fast nur an der Kälte (95–97 % der Varianz zwischen den
  Zellen). Y2 hängt an Kälte (rund 45 %), später Warnung (rund 38 %) und Herdenverhalten
  (11–16 %). Mobilfunk, Nachbarschaftshilfe, Wasser und Winter-Kopplungen erklären je höchstens 2 %.
- Die Kälte wirkt als Dosis linear, ohne quadratischen Anteil.

Quelle aller Zahlen: Validierungsbericht Teil 4 ([validierung.md](validierung.md)), Tabellen in
`validierung/designA/`.

### 10.4 Woran das hängt: Mechanismen und Annahmen

Knockouts schalten einen Baustein ab und vergleichen gepaart mit der V2-Basis (R0, 20 Läufe;
`ergebnisse/v2_knockout.csv`). Differenz in Y2 (Stunden, positiv = ohne den Baustein schlechter):

| Ohne … | Stadt | G1 | Mitte |
|---|---|---|---|
| soziales Netz (enthält Hilfe, Nachsehen, Pflegedienst) | +1,1 | **+7,2** | +0,6 |
| Nachsehen bei Älteren | +0,2 | +2,7 | 0,0 |
| Nachbarschaftshilfe | +1,1 | +1,4 | +1,1 |
| Warnung im Haus | +0,9 | +1,1 | +0,8 |
| Pflegedienst-Besuche | +0,1 | +0,7 | 0,0 |
| Tank-Modul (alle können abreisen) | −0,9 | −0,2 | −1,0 |

- Das Netz schützt vor allem G1, und zwar über das Nachsehen: Jemand aus Haus, Nachbarschaft oder
  Familie schaut vorbei, setzt den Notruf ab und organisiert Essen und Wasser.
- **Diese Raten sind Annahmen.** Für Hilfe (0,3 je Tag), Nachsehen (0,5 je Tag) und Isolation
  (0,25) gibt es noch kein Kalibriermuster. Die Befunde in 10.3 gelten darum **mit** diesen Raten.
  Ohne Nachbarschaftshilfe liegt Y2 in R0 bei 21,8 statt 20,7 h (Stadt) und 27,5 statt 26,1 h (G1).
  Die Sensitivitätsanalyse über ihre Spannen (Validierungsbericht Teil 7) zeigt, dass Hilfe-Rate
  und Vorsorge-Anteil die Ergebnisse am stärksten treiben. Haben isolierte Haushalte gar keine
  Nachbarschaftskontakte (Gewicht 0 statt 0,25), steigt Y1 in G1 unter „alle an“ von 15,5 auf
  17,1 %; der Befund zu H-A bleibt (Validierungsbericht Teil 3, Nr. 27).
- Der Fragebogen hat dafür seit 19.12.2026 ein Modul zu Netz und Hilfe (Block H), damit echte
  Daten die Raten später ersetzen können.

### 10.5 Modul B: Schützt die Vorsorge der anderen auch Alleinlebende ab 75?

**Frage:** Schützt die Vorsorge der übrigen Haushalte nach dem BBK-Ratgeber die Alleinlebenden
ab 75, die selbst **nicht** vorsorgen? Ab welcher Quote, und hält der Schutz unter Compound-Last?

**Design** (Präregistrierung Teil 1, Abschnitt 7.4; Nachtrag 2b nach dem Pilot unter
<https://osf.io/9xpf7/>): Die Vorsorgequote α der übrigen Bevölkerung steigt in 21 Stufen von 0 bis
100 %. In Arm 1 behält G1 ihren eigenen Stand. Variiert werden außerdem die Lage (R0 oder alle
sechs Stressoren), die räumliche Verteilung der Vorsorge (gleichmäßig, geklumpt, nah am Rand) und
die Wege, über die Schutz wirken kann. Das sind 183 Zellen × 30 gepaarte Läufe = 5.490 Läufe. Maß
ist Y2 der nicht vorsorgenden Mitglieder einer Gruppe. Der indirekte Effekt ist
IE(α) = Y2(α) − Y2(10 %); negativ heißt Schutz. Die Mindestrelevanz δ_B = 2,85 h ergibt sich aus
der festen Regel (10 % des Grundniveaus von 28,5 h).

![Herdenschutz-Kurve](bilder/v2_modulb_herdenschutz.png)

*Abbildung 33.* Mangel-Stunden der nicht vorsorgenden Alleinlebenden ab 75 im Vergleich zu 10 %
Vorsorge der übrigen Haushalte (Arm 1, Vorsorge geklumpt). Band: 97,5-%-Intervall. Gestrichelt:
die Mindestrelevanz. Simuliert. Skript: `report/skripte/abbildung_v2_modulb.py`.

| Hypothese | Kontrast | IE | 97,5-%-Intervall | Entscheidung |
|---|---|---|---|---|
| **H-B1** | G1, R0, α = 80 % | **−5,38 h** | [−5,56; −5,21] | **bestätigt** |
| H-B1, Arm 2 | G3 ohne Auto | −3,17 h | [−3,26; −3,07] | bestätigt |
| H-B4 | geklumpt − gleichmäßig | −0,12 h | [−0,48; +0,22] | widerlegt |
| H-B5 | Kapazität × Hilfe | −0,29 h | [−0,64; +0,09] | widerlegt |
| H-B5 | Kapazität × Information | −0,23 h | [−0,65; +0,18] | widerlegt |
| H-B1, Arm 2 | G2 Pflegebedarf | −2,60 h | [−2,75; −2,46] | widerlegt (Schutz unter δ_B) |
| H-B1, Arm 2 | G4 Kleinkind | −2,91 h | [−3,04; −2,79] | unklar, hier stoppt Holm |

- **Herdenschutz ist bestätigt.** Wenn 80 statt 10 % der übrigen Haushalte vorsorgen, verbringen
  Alleinlebende ab 75, die selbst nicht vorsorgen, rund **5,4 Stunden weniger in Mangel**. Das
  ist knapp ein Fünftel ihres Grundniveaus und fast doppelt so viel wie die Mindestrelevanz.
- **Ihn bringen fast nur die Vorräte.** Etwa die Hälfte wirkt über Entlastung: Wer vorsorgt,
  braucht Läden, Ausgabestellen und Leuchttürme weniger, und dort ist mehr für die anderen da. Gut
  ein Drittel ist ein Restweg, der nicht weiter aufgeschlüsselt ist. Zerlegung bei 80 %: Kapazität
  −2,68 h, Hilfe −0,50 h, Information −0,27 h und ein Restweg von −1,93 h (Abreise, Schlangen als
  Signal, Nachsehen). Ein Bündel „nur Vorräte“ bringt −5,06 h, „nur Information“ −0,09 h.
- **Es gibt keine Schwelle.** Die Kurve ist fast gerade und wird ab etwa 30 % etwas steiler. Ein
  Modell mit Knick sagt in der Kreuzvalidierung etwas besser vorher als eine Gerade, weicht von ihr
  aber um höchstens 0,5 h ab (Validierungsbericht, Abweichung 25). Jeder
  zusätzliche Prozentpunkt Vorsorge hilft; es gibt keinen Wert, unter dem sie nichts bringt.
- **Unter Compound-Last ist der Schutz etwa halb so groß** (−2,69 h statt −5,38 h bei 80 %).
  Das ist beschreibend, weil Holm vorher gestoppt hat.
- **Wo die Vorsorgenden wohnen, ist fast egal** (G1 bei 80 %: gleichmäßig −5,26, geklumpt −5,38,
  nah am Rand −5,16 h). Das passt zum Weg über die Kapazität, die im ganzen Stadtgebiet geteilt
  wird, nicht nur in der Nachbarschaft.
- **Niemand wird verdrängt.** In keiner Gruppe und keiner Lage geht es Nicht-Vorsorgenden
  schlechter, wenn andere vorsorgen.
- In Arm 2 (alle vier Gruppen behalten ihren Stand) ist der Schutz mit 2,6–3,2 h kleiner, weil
  weniger Haushalte auf α gesetzt werden: Menschen ohne Auto sind sicher geschützt, bei
  Pflegebedürftigen liegt der Schutz unter δ_B, bei Familien mit Kleinkind ist er unklar.

**Für die Planung heißt das:** Eine Vorsorgekampagne schützt auch Menschen, die sie selbst nicht
erreicht. Das gilt aber nur so weit, wie die Annahme stimmt, dass Vorsorgende Läden und
Ausgabestellen wirklich entlasten. Wie stark diese Entlastung real ist, ist nicht gemessen. Eine
Abweichung ist zu nennen: Ein Rauchtest beim Bau gab vier Läufe mit IE-Werten aus, bevor der
Nachtrag registriert war (Abweichung 18). δ_B folgte trotzdem der festen Regel.

Quelle aller Zahlen: Validierungsbericht Teil 5 ([validierung.md](validierung.md)), Tabellen in
`validierung/modulB/`.

### 10.6 Was Version 2 nicht zeigt

- Alle Aussagen gelten **unter den Modellannahmen**. Gruppen unterscheiden sich im Modell nur über
  benannte Mechanismen (Auto, Radio, Netz, Mobilität, Pflege; Wohnungen kühlen für alle Gruppen
  gleich verteilt aus, nur Heime langsamer). Ein fehlender
  Compound-Effekt kann auch heißen, dass das Modell einen realen Verstärkungsweg nicht enthält.
- Die Informationskette ist zu schnell. In der Muster-Validierung auf Version 2 ist M10
  (Münsterland 2005) **rot**: Nach 5 h sind im Modell 93 % gewarnt statt etwa der Hälfte
  (`14_v2_warnung.py`, Abbildung 33b). Treiber ist das soziale Netz: Ohne die Weitergabe im Haus
  sind es 80 %, ohne die ganze Netz-Schicht wie in Version 1 75 %, ohne alle Netz-Wege 62 %. Auch am
  unteren Rand der Spannen bleibt der Wert über 80 %; das Problem liegt also in der Struktur.
  Prüfbedürftig sind die Sirenen-Abdeckung (24 % in Stunde 1 mit dem Wert von heute) und die
  praktisch sofortige Weitergabe im Haus (Annahmen-Register V2, Abschnitt „Prüfbedürftig“).
  Nachgestellt wurde nichts. Die Faktoren späte Warnung und Mobilfunk unterschätzen den
  Informationsmangel deshalb eher.
- Leitungsfrost ist eine Obergrenze (56 % ohne Leitungswasser in Kälte mit Winter-Kopplungen).
- Abreise bei Frost 4,9 % statt 18 % wie in Texas 2021 (Muster M3 auf Version 2 **rot**, in
  Version 1 11,3 %). Ursachen: Tankstellen ohne Notstrom und die Abreise je Haushalt mit
  Tank-Modul. Bewusst nicht nachgestellt, weil M3 ein Validierungsmuster ist. Mehr Menschen bleiben
  dadurch in der Stadt; die Last vor Ort ist eher überschätzt.
- Der Rettungsdienst wird in den Szenarien von Design A nie knapp (Wartezeit unter 0,3 h), der
  Leuchtturm kippt nie. Ohne Verstärkung und mit 3 statt 4 Wagen läge die Wartezeit aber bei
  4 h (7.2).
- Geräte-Notfälle rund 40 je Lauf, etwa 2,6-mal so viele wie nach dem Berlin-Muster (M11).
- Der Horizont ist 72 h. Berlin 2026 dauerte rund 104 h, und Ketten wie Pflege, Diesel und
  Leitungsfrost greifen erst nach 24–48 h.
- Die Hauptergebnisse gelten nur mit dem Campus-File-Seed. Mit dem Ersatz-Seed sind die Gruppen
  anders zusammengesetzt; Nachrechnungen damit prüfen nur die Logik.
- Der Herdenschutz aus Modul B hängt vor allem an der Annahme, dass Vorsorgende Läden,
  Ausgabestellen und Leuchttürme entlasten. Gemessen ist diese Entlastung nicht.
- Tod und bleibende Schäden sind nicht modelliert. Y5c misst Stunden mit offenem Notfall.
- Ein Einkauf versorgt nur die Person, die einkauft, nicht den Haushalt. Eine Gegenrechnung mit
  geteilten Einkäufen (`15_v2_haushaltsvorrat.py`, 30 gepaarte Läufe, erkundend, Obergrenze des
  Effekts) senkt Y1 bei „alle an“ im Stadtmittel von 11,3 auf 8,6 %, in der Mitte von 11,1 auf
  8,5 %, in G4 von 9,0 auf 4,5 % und in G1 nur von 15,5 auf 14,9 %. Der Abstand zwischen G1 und
  der Mitte wächst damit von 4,4 auf 6,5 Pp (Validierungsbericht Teil 9).
- Design C (Scenario Discovery) ist geplant, aber noch nicht gerechnet. Die Sensitivität (Design S)
  ist mit Morris und Sobol gerechnet (Validierungsbericht Teil 7). Die Muster-Validierung auf Version 2 ist gerechnet (Validierungsbericht Teil 6): 4 Muster
  grün (2 davon schwache Tests), 4 gelb, 2 rot (M3 Abreise, M10 Warnung).

![Warnkette Version 2](../ergebnisse/27_v2_warnung.png)

*Abbildung 33b.* Warum warnt das Modell schneller als das Münsterland 2005? A: erster Kanal je
Stunde, B: Knockouts, C: Spannen der Netz-Raten; grünes Band = Ampel grün für M10. Simuliert.

## 11 Grenzen

Woher jede Zahl kommt und wie gut sie belegt ist, steht im **Annahmen-Register**
([annahmen_register.md](annahmen_register.md), für Version 2
[annahmen_register_v2.md](annahmen_register_v2.md)). Wie das Modell geprüft wurde, steht im
TRACE-Teil von [odd.md](odd.md). Die Grenzen hier gelten für Version 1; was Version 2 davon
behebt, steht jeweils dabei. Die eigenen Grenzen von Version 2 stehen in 10.6.

**Daten und Bevölkerung**

- Alle Verhaltensdaten sind simuliert. Die Validierung (Abschnitt 9.4) prüft Muster aus sechs
  Ereignissen und zeigt, dass das Modell plausibel ist, nicht, dass es stimmt.
- Der Seed der synthetischen Bevölkerung ist von **2010**; gewichtet wird auf den Zensus 2022.
  Haushaltsformen, die seitdem häufiger geworden sind, sind dadurch eher unterrepräsentiert.
- Die Einstellungen kommen per **Hot-Deck** von simulierten Befragten mit gleicher Altersklasse,
  Kinder- und Autostatus. Zusammenhänge mit anderen Merkmalen (z. B. Einkommen, Bildung) gibt es nur,
  soweit sie über diese drei Merkmale laufen.
- Modelliert ist die **Wohnbevölkerung** am Wohnort. Pendler, Tagesbevölkerung und Gäste fehlen;
  ein Ausfall um 6 Uhr an einem Werktag würde tagsüber anders aussehen.
- Ohne Campus-File (öffentlicher Lauf) rechnet das Modell mit einem Ersatz-Seed. Die Ergebnisse
  weichen dann ab (in Version 1 um etwa einen Prozentpunkt, `report/gesamtcheck_v2.md`). Die
  Gruppen sind anders zusammengesetzt; die berichteten Zahlen lassen sich damit nicht nachrechnen.

**Kalibrierung und Übertragbarkeit**

- Die Nutzung der Leuchttürme ist an **Berlin im September 2025** kalibriert und auf eine
  **mittelgroße Stadt im Januar** übertragen. Ob Menschen im Winter und in einer kleineren Stadt
  ähnlich selten hingehen, ist offen. Selbst nach der Kalibrierung gehen im Modell rund dreimal so
  viele hin wie in Berlin.
- Das Modell informiert schneller, als es das Münsterland 2005 nahelegt (Muster M10).
- Viele Werte sind gesetzt, nicht erhoben: Vorräte, Geduld, Empfang je Kanal, Notstrom, Diesel,
  Kapazitäten, Hortmengen, Akutfälle. Der Fragebogen enthält Fragen, die die Verhaltensannahmen
  ersetzen sollen; Betreiberdaten müssten die Infrastrukturannahmen ersetzen.

**Modell**

- Den Kipppunkt im strengen Sinn gibt es im untersuchten Bereich nicht (Abschnitt 7.2). Das gilt
  für die modellierten Rückkopplungen; eine Schwellenverteilung nach Granovetter könnte eine echte
  Kaskade erzeugen.
- Der Compound-Befund (Stressoren überlappen) gilt nur für die modellierten Kopplungen. Kälte wirkt
  in V1 nicht auf Akkus, Masten, Wege oder Einsätze. *Version 2 koppelt Kälte an Akkus, Masten,
  Notfälle und Leitungen (Schalter S); in Y1 ist der Compound dann überadditiv, in Y2 weiter
  unteradditiv (10.3).*
- Ressourcen ohne Kapazitätsgrenze: Bargeldautomaten, Straßen (keine Staus, keine Fahrzeiten),
  Rettungsdienst nur als Zähler. Personal ist nur an den Leuchttürmen eine Größe, Lieferketten
  nur über die tägliche Nachlieferung (Standard: keine). *Version 2 hat Pools für RTW (mit
  Fahrzeiten zu Kliniken), Feuerwehr und Pflegedienste.*
- Bedient wird in **zufälliger** Reihenfolge, nicht nach Ankunft. Das ist eine Vereinfachung; eine
  echte Warteschlange könnte Aufgaben und Wartezeiten anders verteilen.
- Das Hazardmodell beschreibt das **erste** Losgehen; weitere Gänge folgen festen Bedarfsregeln.
- Die Agenten lernen nicht und sagen nichts voraus; Wissen über die Lage stammt nur aus der
  letzten Stunde (`report/odd.md`, Abschnitt 4.3).
- Gegenseitige Hilfe in der Nachbarschaft fehlt (Abschnitt 1.4). *Version 2 hat
  Nachbarschaftshilfe und Nachsehen über ein soziales Netz; die Raten sind Annahmen (10.4).*
- Die Stromnachfrage der Haushalte (z. B. Lastspitzen bei der Wiederversorgung) ist nicht
  modelliert, ebenso ÖPNV, Ampeln und kühlpflichtige Medikamente.
- Ergebnisse werden nicht nach Bevölkerungsgruppen ausgewiesen, obwohl die Merkmale im Modell sind.
  *Version 2 weist alle Maße je Gruppe aus (Abschnitt 10).*
- Konsekutive Krisen nur teilweise: Die Kältewelle folgt innerhalb desselben Ausfalls; getrennte
  Krisen mit Erholung dazwischen fehlen.

**Statistik und Prüfung**

- Parameter Recovery ist eine Verifikation des Schätzers, keine Validierung des Modells.
- Die Streuung je Person und Vignette wird simuliert, aber nicht geschätzt.
- Lagebild und Bayes-Netz rechnen auf dem Gitter mit 2.500 Agenten, nicht mit der synthetischen
  Bevölkerung, und dasselbe Modell erzeugt und schätzt die Daten.
- Fragebogen- und Spiel-Items sind nicht validiert.
- Die Web-Demo rechnet auf dem Gitter und zeigt noch nicht alle Szenarien der Leiter.

## 12 Nächste Schritte

Erledigt in Version 2: Kälte an Akkus, Masten und Einsätze gekoppelt; gegenseitige Hilfe im
Modell; Ergebnisse nach Gruppen (Abschnitt 10); Herdenschutz durch Vorsorge geprüft (10.5).

1. **Sensitivität ergänzen:** Morris, Sobol und die Muster M1–M11 sind auf Version 2 gerechnet. Es
   fehlen die Ladenkapazität und die Entlastung durch Vorsorgende, an der der Herdenschutz hängt; dazu Einkäufe für den ganzen Haushalt im Modell selbst.
2. Pretest und Erhebung mit dem SoSci-Projekt (N ≈ 1.000, 3 Vignetten), mit dem Netzmodul
   (Block H), parallel Spiel-Logs über den Teilnahmecode; damit gesetzte Verhaltensannahmen
   durch Schätzungen ersetzen.
3. Die Gelb-Muster angehen: Informationsgeschwindigkeit (M10) und Leuchtturm-Nutzung (M1) mit
   echten Daten zur Warnkette nachschärfen; die Validierung danach unverändert neu laufen lassen.
4. Paket „Netz und Wasser“ und ein Hindcast des Berliner Ausfalls vom Januar 2026.
5. Schwellenverteilung je Person schätzen (Granovetter); Tagesbevölkerung und Pendler ergänzen.
6. Verkehrsnachfrage an ein Verkehrsmodell übergeben (Routen, Fahrzeiten, Staus).
7. Lagebild mit mehreren unbekannten Parametern und Agentenzuständen (Partikelfilter), auf der
   synthetischen Bevölkerung.

## Quellen

Theorie (bibliografische Angaben vor Veröffentlichung prüfen):

- Rogers, R. W. (1975). A protection motivation theory of fear appeals and attitude change. *The Journal of Psychology, 91*(1), 93–114.
- Rogers, R. W. (1983). Cognitive and physiological processes in fear appeals and attitude change: A revised theory of protection motivation. In J. T. Cacioppo & R. E. Petty (Hrsg.), *Social Psychophysiology* (S. 153–176). Guilford.
- Floyd, D. L., Prentice-Dunn, S. & Rogers, R. W. (2000). A meta-analysis of research on protection motivation theory. *Journal of Applied Social Psychology.*
- Lindell, M. K. & Perry, R. W. (2012). The Protective Action Decision Model: Theoretical modifications and additional evidence. *Risk Analysis, 32*(4), 616–632. https://doi.org/10.1111/j.1539-6924.2011.01647.x
- Granovetter, M. (1978). Threshold models of collective behavior. *American Journal of Sociology.*
- Drury, J., Cocking, C. & Reicher, S. (2009). Everyone for themselves? A comparative study of crowd solidarity among emergency survivors. *British Journal of Social Psychology.*

Methoden der Version 2 (DOI über Crossref geprüft am 20.12.2026):

- Centola, D. & Macy, M. (2007). Complex contagions and the weakness of long ties. *American Journal of Sociology, 113*(3), 702–734. https://doi.org/10.1086/521848
- Eysenbach, G. (2004). Improving the quality of web surveys: The Checklist for Reporting Results of Internet E-Surveys (CHERRIES). *Journal of Medical Internet Research, 6*(3), e34. https://doi.org/10.2196/jmir.6.3.e34
- Grimm, V. et al. (2020). The ODD protocol for describing agent-based and other simulation models: A second update. *Journal of Artificial Societies and Social Simulation, 23*(2), 7. https://doi.org/10.18564/jasss.4259
- Monks, T., Currie, C. S. M., Onggo, B. S., Robinson, S., Kunc, M. & Taylor, S. J. E. (2019). Strengthening the reporting of empirical simulation studies: Introducing the STRESS guidelines. *Journal of Simulation, 13*(1), 55–67. https://doi.org/10.1080/17477778.2018.1442155
- Morris, T. P., White, I. R. & Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods. *Statistics in Medicine, 38*(11), 2074–2102. https://doi.org/10.1002/sim.8086

Bezug zur Abteilung, nur Kurzbeschreibungen und Abstracts bekannt, deshalb überall „inspiriert von“:

- DLR-Projekt PreKris (2026–2029), Projektseite: https://www.dlr.de/de/pi/forschung-transfer/projekte/laufende-projekte/prekris
- Lichte, Sill Torres & Engler (2022). Framework for Operational Resilience Management. *Infrastructures, 7*(5). https://elib.dlr.de/186614 (Titel wie in der Recherche notiert, vor Zitation prüfen)
- Halekotte, Mentges & Lichte (2024). Do we practice what we preach? The dissonance between resilience understanding and measurement.
- Schneider, Halekotte, Comes, Lichte & Fiedrich (2025). Emergency Response Inference Mapping (ERIMap): A Bayesian network-based method for dynamic observation processing. *Reliability Engineering & System Safety, 255* (Angaben vor Zitation prüfen).

Szenario-Werte (alle **zu prüfen**, Details in `daten/szenario.json`): Petermann et al. (2011),
TAB-Bericht zu einem großräumigen, langandauernden Stromausfall, BT-Drs. 17/5672; BBK-Ratgeber „Vorsorgen für Krisen und Katastrophen“ (Checkliste); Berichte und die
Expertenkommission zum Berliner Stromausfall im Januar 2026; kommunale Checklisten (z. B. Bonn,
München, Nürnberg).

Methoden: Scheffer et al. (2009), Frühwarnsignale; Huff (1963/1964), Gravitationsmodelle; Wood (2010), synthetische Likelihood; Grimm et al. (2020) und Müller et al. (2013), ODD und ODD+D; Grimm et al. (2014), TRACE; Grimm et al. (2005), musterorientierte Modellierung; Morris (1991); Saltelli et al. (2010) bzw. Jansen (1999), Sobol-Indizes; Beckman et al. (1996) bzw. Müller (2011), IPU: **alle zu prüfen.**

Validierungsereignisse (Quellen und Prüfstatus in `validierung/muster.json` und `validierung/praeregistrierung_2026-12-17.md`): Berlin-Treptow-Köpenick 2025, Berlin-Köpenick 2019, Texas 2021, Iberische Halbinsel 2025 (CIS-Studie 3513), bundesweiter Warntag 2024, Münsterland 2005.

Daten: © OpenStreetMap-Mitwirkende, ODbL 1.0. Statistisches Bundesamt, Zensus 2022, 100-m-Gitter und Gemeindetabellen (Lizenz vor Veröffentlichung prüfen). Mikrozensus 2010, Campus-File, Forschungsdatenzentren der Statistischen Ämter des Bundes und der Länder (Nutzungsbedingungen: Mikrodaten und daraus gebaute Replikate werden nicht veröffentlicht). KAT-Leuchttürme: Website der Stadt Sankt Augustin.
