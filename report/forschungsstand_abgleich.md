# Abgleich mit dem Forschungsstand: Fragebogen, Forschungsdesign und Spiel

**Stand:** 17.12.2026, abends · **Art:** reine Recherche und Bewertung. Es wurde kein Code, kein Fragebogen und keine Datei mit Daten geändert.
**Grundlage:** `survey/codebook.csv`, `survey/variablen_pmt_padm.md`, `survey/fragebogen.md`, `survey/methodik_grundlagen.md`, `survey/methodik_review.md`, `game/README.md`, `game/spiel.py`, `report/odd_check.md`, `report/validierung.md`, `bevoelkerung/README.md`.
**Nicht enthalten:** die Statistik (Messmodelle, CFA, Hazardmodell, Power, Bootstrap). Die prüft ein anderer Thread.

**Zu den Quellen:** Jede Quelle mit DOI wurde am 17.12.2026 über die Crossref-Metadaten abgeglichen (Autorinnen und Autoren, Jahr, Titel, Zeitschrift, Band, Seiten). Gelesen habe ich meist Abstract und Metadaten. Inhaltliche Aussagen, die ich nicht selbst im Text gesehen habe, sind als **„zu prüfen“** markiert. ✔ = DOI per Crossref bestätigt · ⚠ = ohne DOI oder DOI nicht über Crossref prüfbar.

---

## 0. Kurzantworten auf Marvins Fragen

**Beruhen unsere Fragebogen-Items auf validierten, etablierten Skalen?**
Nein, fast keines. Die PMT- und PADM-Items sind **eigene Formulierungen**, die sich an den Konstrukten der Theorie orientieren. Das steht im Projekt auch ehrlich so (`survey/fragebogen.md`, Kopfkasten: „eigene Formulierungen … nicht validiert“). Übernommen bzw. eng angelehnt sind nur Standardbausteine: Seriousness Check, Aufmerksamkeitscheck, Demografie nach den Demographischen Standards und die Vorsorge-Liste nach der BBK-Checkliste.
Das ist in diesem Forschungsfeld **weniger ungewöhnlich, als es klingt**. Für PMT bei Naturgefahren gibt es keine Standardskala; fast jede Studie formuliert ihre Items für die jeweilige Gefahr und die jeweilige Schutzmaßnahme neu (Kellens et al., 2013; Bamberg et al., 2017). Für das PADM gibt es ebenfalls kein Standardinstrument. Best Practice ist aber, **sich an publizierten Itemsätzen zu orientieren, die Adaption zu dokumentieren und die Skalen selbst zu prüfen**. Genau das fehlt noch: Im Codebook steht bei keinem Item eine Vorlage. Abschnitt 1 zeigt für jedes Item, welche Vorlage es gäbe, darunter **deutschsprachige PMT-Items aus der Hochwasserforschung** (Bubeck et al., 2013, 2018; Babcicky & Seebauer, 2019).

**Entspricht das Gesamtdesign der Best Practice?**
In weiten Teilen ja, an einigen Stellen ist es sogar besser als in vielen veröffentlichten Studien. Dazu gehören der faktorielle Survey mit Zufallsziehung, der Hazard-Ansatz, die Kopplung von Survey und ABM über Parameter, die synthetische Bevölkerung mit zurückgehaltenen Tabellen, das faktorielle Szenario-Design (2^4) und die präregistrierte Validierung mit Mustern, Morris/Sobol und Hysterese. Die **größten Lücken** sind:
1. Es gibt keine ODD/ODD+D-Beschreibung und kein TRACE-Dokument (bekannt).
2. Der Analyseplan des Surveys ist nicht präregistriert. Die ABM-Präregistrierung hat nur einen lokalen Hash und keinen unabhängigen Zeitstempel.
3. Das Survey-Verhalten ist rein hypothetisch, und ein Abgleich mit echtem Verhalten ist nur auf Aggregatebene möglich.
4. Es fehlen Belege für die Gültigkeit der Skalen (siehe oben).

**Und das Spiel?**
Als **Messinstrument** ist das Spiel gut gebaut: zufällig zugeteilte Bedingungen, Logs im Format der Ereigniszeitdaten, Zensierung bei Abbruch und ein pseudonymer Code mit Prüfziffer. Das ist methodisch sauberer als die meisten Serious Games zur Katastrophenvorsorge, die die Literatur beschreibt (Solinska-Nowak et al., 2018). Es fehlen:
1. **Eine Nachbesprechung am Ende (Debriefing)** mit Vorsorgehinweisen. Sie ist ethisch geboten und nach der Literatur der wichtigste Lernschritt.
2. **Eine Evaluation**, entweder als Messinstrument (Realismus, Engagement, Vergleich mit dem Survey) oder als Lernspiel (Prä-Post mit Kontrollgruppe). Ohne Evaluation darf man keine Lernwirkung behaupten.
3. **Saubere Einwilligung und sauberer Datenschutz im Spiel**: Das Spiel fragt nach dem Medikamentenbedarf ohne Einwilligung nach Art. 9 DSGVO und prüft das Alter nicht. Der Text nennt „fünf Fragen“, es sind aber acht.
4. **Ein Weg für echte Teilnehmende**: Als lokales PyGame ist das Spiel für eine Online-Erhebung praktisch nicht verteilbar.

---

## 1. Fragebogen: Herkunft jedes Items

### 1.1 Legende

| Kürzel | Bedeutung |
|---|---|
| **S** | Standard: aus einem etablierten Instrument oder Verfahren übernommen (Wortlaut ggf. leicht angepasst) |
| **A** | adaptiert bzw. eng angelehnt an eine publizierte Vorlage |
| **E** | selbst entwickelt (eigene Formulierung, theoretisch begründet) |
| **–** | keine Messung (Einwilligung, Technik, interne Variable) |

„Vorlage“ nennt die nächstliegende etablierte Quelle. Wo sie Englisch ist und keine geprüfte deutsche Fassung bekannt ist, steht „dt. Fassung: keine bekannt“.

### 1.2 Datenqualität, Einwilligung, Technik

| Item | Herkunft | Vorlage / Bemerkung |
|---|---|---|
| ZS01, ZE01 | **S** | Seriousness Check nach Aust et al. (2013) ✔. Deutsche Formulierung angelehnt, Wortlaut mit dem Original abgleichen. Gut. |
| AC01_01 | **S** (Verfahren) | Instructed Response Item. Das Verfahren ist etabliert (Meade & Craig, 2012 ✔). Der Wortlaut ist eigen, das ist üblich. |
| AC02 | **S** (Verfahren) | Manipulationscheck. Dass er nicht für Ausschlüsse genutzt wird, ist Best Practice (im Projekt schon begründet). |
| VZ01–03 | **S** | Verweildauer, Erkennung von Speedern. Standard. |
| EI01, EI02 | – | rechtlich, keine Messung. Die getrennte Einwilligung nach Art. 9 ist vorbildlich. |
| CASE, TC01_01, SG02, ZE02, VT01/VT02 | – | Technik bzw. Verknüpfung |

### 1.3 Soziodemografie und Lebenslage (Block M)

| Item | Herkunft | Vorlage / Bemerkung |
|---|---|---|
| MA01 Alter, MA02 Haushaltsgröße, MA05 Geschlecht, MA06 Schulabschluss | **S/A** | Demographische Standards (Destatis, 2016) ⚠ (keine DOI). Im Codebook steht schon „Wortlaut vor Einsatz abgleichen“. Das ist wichtig, weil sonst die Gewichtung auf den Mikrozensus nicht sauber ist. |
| MA03 Kinder < 14 | **A** | übliche Haushaltsfrage; die Altersgrenze ist eigen gewählt |
| MA07 PLZ (2 Ziffern) | **S** | übliche Regionalvariable |
| MA08 Gebäudetyp, MB09 Heizungsart | **A** | Kategorien ähnlich wie in der Gebäude- und Wohnungszählung (Zensus) **zu prüfen**. Empfehlung: die Kategorien der GWZ 2022 wörtlich übernehmen, dann kann man direkt mit den Zensus-Gitterdaten abgleichen, die das Projekt ohnehin nutzt. |
| MA12 Stockwerk | **E** | einfache Faktenfrage, keine Validierung nötig |
| MA09 Mobilität (1 km gehen und tragen) | **E** | Etablierte Alternative: **GALI** (Global Activity Limitation Indicator). Das ist ein einzelnes Item aus EU-SILC und der Gesundheitsberichterstattung, die Gültigkeit ist geprüft (Van Oyen et al., 2018 ✔). Eine deutsche Fassung existiert in den amtlichen Erhebungen (Wortlaut **zu prüfen**). Empfehlung: GALI **zusätzlich** stellen. Das eigene Item bleibt, weil es genau das ABM-Verhalten trifft, aber GALI macht den Wert mit amtlichen Zahlen vergleichbar. |
| MA10 Bus/Bahn, MA04 Auto | **E** | Faktenfragen. Vergleichbare Items stehen in „Mobilität in Deutschland“ (MiD) ⚠. Ein Wortlautabgleich lohnt sich, eine Validierung ist nicht nötig. |
| MA11 Pflege/Betreuung | **A** | ähnliche Items im SOEP und im Deutschen Alterssurvey ⚠ (Wortlaut **zu prüfen**) |
| MB01 Erfahrung > 24 h | **E** | Die Erfahrungsvariable ist in der PMT-Hochwasserforschung Standard (Grothmann & Reusswig, 2006 ✔). Der Wortlaut ist eigen, das ist üblich. |
| MB02, MB03 Lebensmittelvorrat in Tagen | **E** | Es gibt keine validierte Vorlage. Ähnlich fragen die NeuENV-Studie und die YouGov/dpa-Umfrage, die das Projekt als Anker nutzt (`kontext/empirie_stromausfaelle.md`). Gut ist die geplante Kontrolle an einer Teilstichprobe, bei der der Vorrat tatsächlich gezählt wird (Kriteriumsvalidierung). |
| MB04, MB07, MB08 Gesundheit / Strom-Abhängigkeit | **E** | Faktenfragen, keine Skala. In Ordnung. |
| MB06 Ofen ohne Strom | **E** | Faktenfrage mit erklärendem Hinweis. In Ordnung. |

### 1.4 Vorsorge nach BBK (VO01–VO04, `bbk_index`)

| Item | Herkunft | Vorlage / Bemerkung |
|---|---|---|
| VO01 Wasser in Litern, VO02 Bargeld, VO03_01–09 Ausstattung, VO04 Medikamentenvorrat | **A** (Inhalt) / **E** (Wortlaut) | Der Inhalt folgt der BBK-Checkliste ⚠ (Behördenquelle, keine DOI). Das ist eine sinnvolle Inhaltsquelle, aber kein validiertes Instrument. |
| `bbk_index` | **E** (formativ) | Richtig als formativer Index ohne Omega und ohne CFA geführt. |

**Stand der Forschung:** Das integrative Review von Kohn et al. (2012 ✔) zeigt, dass Vorsorge in der Literatur sehr uneinheitlich gemessen wird. Ein neueres systematisches Review fand nur **12 Vorsorge-Skalen**, mit gemischter psychometrischer Qualität. Nur eine war auf Kriteriumsvalidität geprüft, und das mit unzureichendem Ergebnis. Keine betrifft Stromausfälle (Osman & Altıntaş, 2023 ✔). **Folgerung:** Eine Checkliste mit formativem Index ist hier der übliche und vertretbare Weg. Ein „besseres validiertes Instrument“ gibt es nicht. Was die Qualität sichtbar erhöht, ist die geplante Zählung an einer Teilstichprobe und der Abgleich der Anteile mit NeuENV und YouGov.

### 1.5 PMT-Skalen (Block P)

| Item | Konstrukt | Herkunft | Etablierte Vorlagen und Alternativen |
|---|---|---|---|
| SW01_01–03 | Schweregrad | **E** | (1) **Risk Behavior Diagnosis Scale** (Witte et al., 1996 ✔): je 3 Items für Schweregrad, Anfälligkeit, Handlungswirksamkeit und Selbstwirksamkeit, für beliebige Gefahren anpassbar, validiert. Dt. Fassung: keine geprüfte bekannt. (2) **Hochwasser-PMT in Deutschland:** Bubeck et al. (2013 ✔; 2018 ✔, Deutschland und Frankreich) haben Schwere und Wahrscheinlichkeit auf Deutsch erhoben. Die Wortlaute stehen in den Anhängen bzw. sind bei den Autoren erhältlich (**zu prüfen**). (3) **Allgemeines Maß der Risikowahrnehmung** über Gefahren hinweg: Wilson, Zwickle & Walpole (2019 ✔). |
| VU01_01–03 | Verwundbarkeit / Wahrscheinlichkeit | **E** | wie SW01: Witte et al. (1996), Bubeck et al. (2013, 2018), Wilson et al. (2019). Hinweis aus der Literatur: Risikowahrnehmung allein sagt Schutzverhalten schwach vorher (Wachinger et al., 2013 ✔; Bubeck, Botzen & Aerts, 2012 ✔). Das passt zur Modellierung als Teil eines Index und nicht als Haupttreiber. |
| BE01_01–03 | Belohnungen des Nichtstuns (*maladaptive rewards*) | **E** | In der PMT-Forschung selten gemessen. Die Meta-Analysen von Floyd et al. (2000 ✔) und Milne et al. (2000 ✔) beruhen fast nur auf Schwere, Anfälligkeit und den Bewältigungsvariablen (**zu prüfen**, wie viele Studien *rewards* enthalten). **Etablierte deutsche Alternative:** *nicht-schützende Reaktionen* (Verleugnung, Wunschdenken, Fatalismus) nach Grothmann & Reusswig (2006 ✔). Babcicky & Seebauer (2019 ✔, Österreich, deutschsprachig) zeigen, dass diese eine eigene, „nicht-schützende Route“ bilden. Das trifft inhaltlich genau RK = 5 („nicht daran denken“). |
| FU01_01–03 | Furcht | **E** | Furcht ist im EPPM ausführlich gemessen worden (Witte, 1994 ✔). Die affektive Komponente ist auch in Wilson et al. (2019) enthalten. Dt. Fassung: keine geprüfte bekannt. |
| RE01_01–03 | Handlungswirksamkeit | **E** | Witte et al. (1996); Bubeck et al. (2013, 2018) auf Deutsch, aber je Maßnahme. Hinweis: Viele Studien fragen die Wirksamkeit **je konkreter Maßnahme** ab (z. B. „Vorräte anlegen“, „Batterieradio“). Die PADM-Tradition misst sie als *Eigenschaften der Schutzmaßnahme* (Lindell & Whitney, 2000 ✔; Lindell, Arlikatti & Prater, 2009 ✔; Terpstra & Lindell, 2013 ✔). |
| SE01_01–03 | Selbstwirksamkeit | **E** | Bereichsspezifisch wie bei Witte et al. (1996) und Bubeck et al. (2013, 2018). Als **Konvergenzanker** auf Deutsch gibt es die **ASKU**, die allgemeine Selbstwirksamkeit-Kurzskala mit 3 Items, validiert und frei verfügbar (Beierlein, Kovaleva, Kemper & Rammstedt, 2014, ZIS, https://doi.org/10.6102/zis35 ⚠, DataCite statt Crossref, über ein DZHW-Verzeichnis bestätigt). Die ASKU **ersetzt** SE01 nicht, sondern zeigt, ob SE01 mit einem etablierten Maß zusammenhängt (konvergente Validität). |
| RC01_01–03 | Handlungskosten | **E** | Am besten belegt sind die *resource requirements* des PADM: Kosten, Zeit, Aufwand, Wissen und Kooperation (Lindell et al., 2009; Terpstra & Lindell, 2013). Bubeck et al. (2013) haben *response costs* auf Deutsch erhoben. |
| IX:bedrohung, IX:bewaeltigung | Indizes | **E** (Rechenregel) | Summenindizes sind verbreitet, latente Faktoren sind die strengere Alternative. Das gehört zum Statistik-Thread. |

**Bewertung PMT:** Die Konstruktauswahl ist **vollständiger** als in den meisten Hochwasser-Studien, weil Rewards und Furcht mit enthalten sind. Der schwächste Punkt ist, dass kein Item auf eine publizierte Vorlage zurückgeführt wird. Ein Gutachter am DLR fragt zuerst: „Woher stammen die Items?“ Die Antwort „eigene Formulierung nach Rogers“ ist zulässig. Stärker wäre: **„adaptiert nach Bubeck et al. (2013) und Witte et al. (1996), Adaption dokumentiert, im kognitiven Pretest geprüft“.**

### 1.6 PADM-Items (Block W)

| Item | Konstrukt | Herkunft | Vorlagen und Alternativen |
|---|---|---|---|
| WK01_01–08 | Warnkanäle (Besitz, Nutzung) | **E** | Faktenfragen, keine Skala nötig. Empfehlung: Wortlaut an die **Befragungen des BBK zum Warntag** angleichen ⚠ (keine DOI), damit Anteile direkt vergleichbar sind. Das Projekt nutzt diese Zahlen bereits als Anker (CB 76 %, Sirene 59 %, App 56 %). |
| BA01_01–03 | Beachten von Warnungen | **E** | **Für dieses PADM-Stadium gibt es keine etablierte Skala.** Lindell & Perry (2012 ✔) beschreiben die Stadien theoretisch. Studien wie Terpstra & Lindell (2013) und Strahan & Watson (2019 ✔) messen andere Teile des Modells. Eigene Items sind hier der Normalfall. |
| VS01_01–03 | Verstehen von Warnungen | **E** | wie BA01. VS01_01 ist ein Wissensitem. Die Mischung aus Wissen und Selbsteinschätzung ist schon als Prüfpunkt für die CFA vermerkt. Alternative: ein echter Wissenstest (Bedeutung der Sirenensignale in Auswahl) statt Selbsteinschätzung. |
| AK01_01–07 | Wahrnehmung der Akteure | **A** | Die Dimensionen Vertrauenswürdigkeit, Expertise und Schutzverantwortung stammen aus dem PADM. Sie gehen auf Arbeiten von Lindell und Kolleginnen zu *stakeholder perceptions* zurück (Arlikatti, Lindell & Prater, 2007 ⚠, *International Journal of Mass Emergencies and Disasters*, ohne DOI) und wurden bei Terpstra & Lindell (2013) eingesetzt. Etablierte Alternativen: die Dimensionen des Vertrauens in Risikoregulierung nach Poortinga & Pidgeon (2003 ✔), außerdem das **Institutionenvertrauen** mit 0–10-Items aus ESS und ALLBUS ⚠ (deutsch, vielfach eingesetzt, gut vergleichbar). |
| IS01_01–03 | Informationssuche | **E** | Etablierter Rahmen dafür ist das **RISP-Modell** (*Risk Information Seeking and Processing*; Griffin, Dunwoody & Neuwirth, 1999 ✔) mit erprobten Items zur Suche und Vermeidung von Informationen. Dt. Fassung: keine geprüfte bekannt. |
| IQ01_01–05 | Informationsquellen | **E** | Mehrfachauswahl, keine Skala. In Ordnung. |

### 1.7 Vignetten, Compound-Fragen, Block A, Akutfall

| Items | Herkunft | Bemerkung |
|---|---|---|
| VH01–15, RK01–03 (Kern-Vignetten) | **E** (gewollt) | Vignetten sind immer studienspezifisch. Best Practice betrifft hier das Design (Abschnitt 2.1), nicht die Herkunft der Items. RK übernimmt die Logik adaptiv, informieren und maladaptiv aus der PMT bzw. dem PADM. |
| KH, KA, KN, KS, KI, KT, KW (Compound) | **E** | wie oben. KS (situativer Schweregrad) als Einzelitem ist üblich. |
| AV01–AV08 | **E** | Selbstprognosen. Die Literatur zu Absicht und Verhalten (Kang et al., 2007, im Projekt zitiert) mahnt, sie nur als Spannweite zu nutzen. Das steht im Codebook schon so. |
| NF01, AS01 | **E** | Faktenfrage bzw. Szenariofrage. AS01 steht richtigerweise nach den Vignetten. |

### 1.8 Zählung

Von rund 120 Codebook-Einträgen sind etwa **10 Standard** (Datenqualität, Teile der Demografie), etwa **20 adaptiert** (BBK-Inhalte, Akteurswahrnehmung, Gebäude, Pflege) und der Rest **selbst entwickelt**. Die Zählung ist nach Blöcken gerundet. **Alle 9 PMT- und PADM-Skalen (27 Items) sind selbst entwickelt.** Nur AK01 folgt einer publizierten Dimensionsstruktur.

### 1.9 Empfehlungen zum Fragebogen (nach Nutzen und Aufwand)

| Nr. | Empfehlung | Nutzen | Aufwand |
|---|---|---|---|
| F1 | Im Codebook eine Spalte **`herkunft`** (S/A/E) und eine Spalte **`vorlage`** (Quelle) ergänzen und im Paper einen Satz dazu schreiben: „Die Skalen wurden in Anlehnung an … entwickelt, weil für Stromausfälle keine validierten Instrumente existieren.“ | hoch (ehrlich und genau das, was Gutachter fragen) | klein (1–2 h) |
| F2 | **PMT-Kern an publizierte deutsche Vorlagen anlehnen:** Wortlaute aus Bubeck et al. (2013, 2018) und Babcicky & Seebauer (2019) beschaffen, die SW-, VU-, RE-, SE- und RC-Items daneben legen, ändern, wo eine erprobte Formulierung passt, und die Adaption in einer Tabelle dokumentieren (Original, Adaption, Grund). | hoch | mittel (4–6 h, Wortlaute evtl. bei Autoren anfragen) |
| F3 | **Konvergenzanker** aufnehmen: ASKU (3 Items, deutsch, validiert) neben SE01. Optional 2–3 Items aus Wilson et al. (2019) neben SW01/VU01. Damit gibt es erstmals Validitätsbelege über Zusammenhänge mit etablierten Maßen. | mittel bis hoch | klein (3–6 Items, ca. 1 min Befragungszeit) |
| F4 | **Nicht-schützende Reaktionen** (Verleugnung, Wunschdenken, Fatalismus) nach Grothmann & Reusswig (2006) bzw. Babcicky & Seebauer (2019) als Alternative oder Ergänzung zu BE01 prüfen. Das ist die in Deutschland etablierte Form, maladaptive Bewältigung zu messen, und passt zu RK = 5. | mittel | mittel (Entscheidung im Methodik-Thread, 3 Items) |
| F5 | **GALI** zusätzlich zu MA09 und GWZ-Kategorien für MA08/MB09 nutzen. Das macht die Werte mit amtlichen Daten vergleichbar und ist für die Kopplung an die synthetische Bevölkerung wertvoll. | mittel | klein |
| F6 | **Validierungsplan** nach den Schritten von Boateng et al. (2018 ✔): Inhaltsvalidität (Expertenrating, z. B. 3 Personen aus dem Bevölkerungsschutz), kognitiver Pretest (schon geplant), Dimensionalität (Statistik-Thread), Reliabilität, konvergente und Kriteriumsvalidität (F3, Vorräte zählen). Als eine Seite im Paper-Anhang. | hoch | klein (Planung), Umsetzung erst mit echten Daten |
| F7 | WK01-Wortlaute an die Warntag-Befragung des BBK anpassen | mittel | klein |
| F8 | VS01_01 als echten Wissenstest stellen (Sirenensignal erkennen) | klein bis mittel | klein |

**Was schon gut ist:**
- Die theoretische Abdeckung ist vollständig (PMT mit Rewards und Furcht, PADM mit Empfang, Beachten, Verstehen, Akteuren und Suche).
- Die Items sind nach den Regeln aus `methodik_grundlagen.md` überarbeitet: ein Inhalt je Item, keine Verneinungen, gleicher Bezug.
- Datenqualität (Seriousness Check, Aufmerksamkeitscheck, keine Ausschlüsse nach dem Manipulationscheck) und Datenschutz (Art. 9) sind auf Lehrbuchniveau.
- Die Ehrlichkeit („nicht validiert“) ist an der richtigen Stelle dokumentiert.

---

## 2. Forschungsdesign gegen Best Practice

### 2.1 Überblick

| Baustein | Best Practice (Quelle) | Stand im Projekt | Urteil |
|---|---|---|---|
| **Faktorieller Survey** | Auspurg & Hinz (2015 ✔); Atzmüller & Steiner (2010 ✔); Aguinis & Bradley (2014 ✔): orthogonale Faktoren, Zufallsziehung, Reihenfolge erfassen, realistische Texte, Manipulationscheck, Mehrebenenauswertung | 32 Typen, 3 je Person ohne Zurücklegen, Slot erfasst, AC02 nicht für Ausschlüsse, Intervalle statt Zeitpunkte, Hazardmodell | **gut** |
| Externe Validität von Vignetten | Hainmueller, Hangartner & Yamamoto (2015 ✔): Vignetten und Conjoint treffen echtes Verhalten in einem Benchmark recht gut, aber nicht perfekt. In der Evakuierungsforschung weichen Erwartung und Verhalten ab (Kang et al., 2007; Huang et al., 2016, im Projekt zitiert). | als Grenze benannt, Abgleich mit Berlin, Texas und Spanien auf Aggregatebene | **ok**, siehe D2 |
| **Reihenfolge im Fragebogen** | Fragen nach Einstellungen oder Absichten können das spätere Antworten bzw. Verhalten verändern (*question-behaviour effect*; Wilding et al., 2016 ✔). | PMT- und PADM-Skalen (S. 7–10) stehen **vor** den Vignetten (S. 11–15) | **Lücke**, siehe D4 |
| **Kopplung Survey → ABM** | Empirisch parametrisierte Agenten: Janssen & Ostrom (2006 ✔); Robinson et al. (2007 ✔); Smajgl & Barreteau (2017 ✔). Theorie offenlegen: Schlüter et al. (2017 ✔). Nächste Vorbilder mit PMT aus Befragungen: Haer, Botzen & Aerts (2016 ✔); Haer et al. (2017 ✔); Review Taberna et al. (2020 ✔). | Hazard- und MNL-Koeffizienten direkt in `parameter.json`, Theorie (PMT/PADM) explizit, Recovery-Test mit Messfehler | **gut**, entspricht dem Typ „Survey-basierte Parametrisierung“ bei Smajgl & Barreteau |
| Heterogenität der Agenten | Einzelne Befragte bzw. Typen auf Agenten übertragen statt nur Mittelwerte (Smajgl & Barreteau, 2017) | Personen-Zufallseffekte, Profile und Netzwerk geplant (Plan V2) | **in Arbeit** |
| **Synthetische Bevölkerung** | Chapuis, Taillandier & Drogoul (2022 ✔): Methode offenlegen, mehrere Replikate, gegen nicht genutzte Randverteilungen prüfen. Werkzeugvergleich: Templ et al. (2017 ✔, simPop). | IPU, Campus-File als Seed, 20 Replikate, SRMSE gegen zurückgehaltene Zensus-Tabellen | **sehr gut**. Einziger Hinweis: Das Campus-File von 2010 ist alt, als Grenze nennen. |
| **Szenario-Leiter und Compound** | Compound-Ereignisse systematisch kombinieren (Zscheischler et al., 2018 ✔). Szenarien als begründete *Storylines* (Shepherd et al., 2018 ✔). Faktorielles Versuchsdesign für Simulationen (Lorscheid, Heine & Meyer, 2012 ✔). Robuste Entscheidungen unter tiefer Unsicherheit (Marchau et al., 2019 ✔, Buch). | R0 → B1–B4 → C1–C3, Hebel D1–D4 auf R0 und C3, 2^4 vollfaktoriell für Interaktionen | **sehr gut**, besser als üblich |
| Szenario-Entdeckung | *Scenario discovery*: in vielen Läufen suchen, welche Kombinationen zum Versagen führen (PRIM; Bryant & Lempert, 2010 ✔) | nicht gemacht, Morris- und Sobol-Läufe liegen aber vor | **Chance**, siehe D6 |
| **Präregistrierung** | Nosek et al. (2018 ✔): Hypothesen, Ausschlüsse und Analyse vor den Daten, mit **zeitgestempeltem, unveränderlichem** Eintrag (OSF, AsPredicted) | ABM-Validierung präregistriert mit SHA-256 (gut), aber nur lokal. Ausschlussregeln für den Survey „vor der Erhebung präregistrieren“ = noch offen | **teilweise**, siehe D1 |
| **Validierung des ABM** | Pattern-oriented modelling (Grimm et al., 2005 ✔); Wahl der Sensitivitätsanalyse (ten Broeke et al., 2016 ✔) | Muster M1–M10 mit Ampel, Morris → Sobol, Hysterese, Puls-Test | **sehr gut** |
| Trennung Kalibrierung / Validierung | Daten, an denen kalibriert wird, nicht zugleich als Validierung zählen | Anlaufstelle an Berlin 2025 kalibriert | **zu prüfen**, siehe D3 |
| **Reporting ABM** | ODD (Grimm et al., 2020 ✔), ODD+D für Entscheidungen (Müller et al., 2013 ✔), TRACE (Grimm et al., 2014 ✔; Ayllón et al., 2021 ✔) | fehlt (siehe `report/odd_check.md`), Inhalte verstreut vorhanden | **Lücke**, siehe D1 |
| **Reporting Survey** | JARS-Quant der APA (Appelbaum et al., 2018 ✔), passend zum APA-7-Paper. Für Online-Befragungen CHERRIES (Eysenbach, 2004 ✔). | Inhalte großteils vorhanden, keine Checkliste ausgefüllt | **Lücke**, klein |
| Stichprobe | probabilistisch vor nicht-probabilistisch, Gewichtung behebt nicht alles (im Projekt schon zitiert: Baker et al., 2010; Cornesse et al., 2020) | als offene Entscheidung benannt | **ok** (ehrlich benannt) |
| Pretest | kognitive Interviews, Web Probing (im Projekt zitiert) | geplant, mit konkreten Prüffragen | **gut** |

### 2.2 Empfehlungen zum Design (nach Nutzen und Aufwand)

| Nr. | Empfehlung | Nutzen | Aufwand |
|---|---|---|---|
| D1 | **ODD+D und TRACE schreiben** (ist schon vorgemerkt). Dazu eine ausgefüllte **JARS-Quant- bzw. CHERRIES-Checkliste** für den Survey-Teil. Für Gutachterinnen und Gutachter ist ODD das erste Erkennungszeichen eines sauberen ABM. | sehr hoch | mittel (ODD 4–6 h, Checklisten 1–2 h) |
| D1b | **Präregistrierungen öffentlich zeitstempeln:** die bestehende ABM-Präregistrierung samt Hash bei OSF oder Zenodo ablegen. Zusätzlich vor einer echten Erhebung einen **Survey-Analyseplan** (Hypothesen je Vignettenfaktor, Ausschlüsse, Modelle, Power aus 06) präregistrieren. Der lokale SHA-256 beweist nicht, *wann* die Datei entstand. | hoch | klein (1–2 h) |
| D2 | **Absicht und Verhalten offen behandeln:** Im Paper die Vignetten-Effekte als *Absichten* benennen. Die Spielkopplung (`game_verschiebung`) und die Aggregat-Anker (Berlin, Texas, Spanien) als zwei unabhängige Brücken zum Verhalten darstellen und sagen, dass auf Individualebene kein Abgleich mit echtem Verhalten möglich ist. | hoch | klein (Text) |
| D3 | **Kalibrierung und Validierung trennen:** In `report/validierung.md` markieren, welche Muster auch zur Kalibrierung dienten (Berlin 2025, Anlaufstelle). Diese zählen dann nicht als unabhängige Bestätigung. Am besten ein Muster zurückhalten. | hoch (Gutachter achten genau darauf) | klein |
| D4 | **Reihenfolge PMT → Vignetten:** Entweder im Pretest als Split-Ballot testen (Hälfte PMT vor, Hälfte nach den Vignetten) oder begründen, warum PMT davor steht (Kontext, kein Bezug auf die Warnung). Wilding et al. (2016) zeigen, dass Fragen zu Absichten das Verhalten beeinflussen. Hier wäre der Effekt, dass die Vignettenantworten etwas „vorsorglicher“ ausfallen. | mittel | klein (Split-Ballot ist in SoSci einfach) |
| D5 | **Unsicherheit der Survey-Schätzung ins ABM tragen:** Parameter aus der Posterior- bzw. Bootstrap-Verteilung ziehen statt nur Punktschätzer zu nutzen. Zum Teil im Statistik-Thread (Bootstrap-KI der Kipppunkte), hier nur als Designprinzip. | mittel | mittel (nicht doppeln, Statistik-Thread fragen) |
| D6 | **Scenario discovery (PRIM)** auf den vorhandenen Sobol- bzw. 2^4-Läufen: „Unter welchen Kombinationen fällt der Versorgungsgrad unter 50 %?“ Das ist die Sprache der Entscheidungsunterstützung und passt zu einem DLR-Institut für Katastrophenresilienz. | mittel | klein bis mittel (Läufe liegen vor, PRIM gibt es als Python-Paket in den EMA-Workbench-Werkzeugen, **zu prüfen**) |
| D7 | Szenarien als **Storylines** beschreiben: je Szenario 2–3 Sätze dazu, welches reale Ereignis oder welche Annahme es plausibel macht (Shepherd et al., 2018). Das Annahmen-Register hat das Material schon. | mittel | klein |
| D8 | Kurzer Abschnitt im Paper „**Theoriewahl im ABM**“ nach Schlüter et al. (2017): Warum PMT/PADM, welche Teile im ABM, welche nur im Survey. | mittel | klein |

---

## 3. Spiel („72 Stunden ohne Strom“)

### 3.1 Stand der Forschung in Kürze

- **Serious Games im Katastrophenrisikomanagement** gibt es viele, rigorose Evaluationen aber kaum. Ein Überblick über solche Spiele (Solinska-Nowak et al., 2018 ✔) betont fehlende Wirkungsnachweise und die Bedeutung der Nachbesprechung (**zu prüfen** im Volltext). Für Lern- und Lehrspiele zu Katastrophen siehe Gampell et al. (2020 ✔). Zur Rolle der Nachbesprechung in Rollenspielen zur Klimaanpassung siehe Rumore, Schenk & Susskind (2016 ✔).
- **Die Nachbesprechung (Debriefing)** gilt in der Simulation/Gaming-Forschung als der Teil, in dem Lernen tatsächlich passiert (Crookall, 2010 ✔).
- **Evaluation von Serious Games:** Mayer et al. (2014 ✔) schlagen einen umfassenden Rahmen vor: Spieldaten, Fragebögen vorher und nachher, Kontext. All, Nuñez Castellar & Van Looy (2016 ✔) nennen als Best Practice für Wirksamkeitsstudien Prä-Post mit Kontrollgruppe, dieselben Messinstrumente vorher und nachher und die Kontrolle der Zeit, die man mit dem Inhalt verbringt. Übersichten zur Wirkung digitaler Spiele: Connolly et al. (2012 ✔); Boyle et al. (2016 ✔).
- **Spiele und virtuelle Umgebungen als Datenquelle für Verhalten:** Das Review von Feng et al. (2018 ✔) zu VR-Spielen in der Evakuierungsforschung zählt Training und *Forschung* als Zwecke. Kinateder & Warren (2016 ✔) fanden sozialen Einfluss auf Evakuierungsverhalten in realer und virtueller Umgebung in ähnlicher Richtung. Juřík et al. (2023 ✔) haben ABM-Evakuierungsmodelle mit VR-Verhaltensdaten kalibriert. Das ging erst nach einer Korrektur systematischer Verzerrungen durch die Bedienung. Lovreglio et al. (2018 ✔) beschreiben die Entwicklung eines Vorsorge-Spiels als Prototyp. Spielverläufe auszuwerten ist ein eigenes Feld (*serious games analytics*; Loh, Sheng & Ifenthaler, 2015 ✔, Buch).
- **Spiel bzw. Experiment und ABM koppeln:** Laborexperimente zur Parametrisierung und Prüfung von ABM (Janssen, Holahan, Lee & Ostrom, 2010 ✔); partizipative Simulationen (Guyot & Honiden, 2006 ⚠, *JASSS* 9(4), ohne DOI).
- **Ethik:** Belastende Inhalte in Studien führen meist nur zu leichter, kurzer Belastung, die Teilnehmenden bewerten sie oft als lohnend. Aufklärung vorab und Hilfsangebote danach gehören aber dazu (Legerski & Bunnell, 2010 ✔). Furchtappelle wirken nur dann vorsorgend, wenn sie mit Wirksamkeitsinformation („was kann ich tun“) verbunden sind (Ruiter et al., 2014 ✔). Einwilligung zur Datenverknüpfung sollte ausdrücklich und verständlich eingeholt werden (Sakshaug et al., 2012 ✔, für Survey- und Registerdaten).

### 3.2 Was am Spiel schon gut ist

| Punkt | Warum es Best Practice ist |
|---|---|
| Zufällig zugeteilte Bedingungen (Warnzeit, Tempo der Nachbarn, Kältewelle, Akutfall, Medikamente, τ) | trennt Effekte, die sonst mit der Spielzeit vermischt wären. Das fehlt vielen Spielen, die als Datenquelle genutzt werden. |
| Logs im Format der Ereigniszeitdaten, Zensierung bei Abbruch, Reaktionszeiten | entspricht dem Analysemodell, nichts geht verloren (*serious games analytics*) |
| Gleiche Begriffe, Optionen und Szenarioparameter wie Survey und ABM (`szenario.json`) | macht Spiel, Survey und ABM vergleichbar (Multi-Methoden-Design) |
| Pseudonymer Teilnahmecode mit Prüfziffer, Demo-Modus getrennt | sichere Verknüpfung ohne Klarnamen |
| Selbstselektion ins Spiel (SG02) wird erfasst | wichtige Kontrollvariable |
| Hinweis auf simulierte Vergleichswerte | ehrlich |

### 3.3 Lücken und Empfehlungen zum Spiel (nach Nutzen und Aufwand)

| Nr. | Befund | Empfehlung | Nutzen | Aufwand |
|---|---|---|---|---|
| G1 | **Kein Debriefing.** Am Ende kommt nur der Vergleich mit simulierten Spielern. | Endbildschirm mit 3–5 Vorsorgehinweisen nach BBK und einem Satz, was im Modell geholfen hat (z. B. Batterieradio, Wasservorrat). Ein Link zur BBK-Seite. Das ist zugleich Ethik (Ruiter et al., 2014: Wirksamkeitsinformation nach Bedrohung) und der Lernanteil (Crookall, 2010). | hoch | klein (1–2 h) |
| G2 | **Einwilligung und Datenschutz im Spiel unvollständig:** (a) Der Text nennt „fünf kurze Fragen“, es sind acht. (b) Das Spiel fragt den **Medikamentenbedarf** (Gesundheitsdatum, Art. 9 DSGVO) ohne eigene Einwilligung, während der Survey dafür EI02 hat. (c) Es gibt keine Altersprüfung (18+). (d) „Alle Daten bleiben lokal“ passt nicht zu einer echten Erhebung, bei der Logs eingesammelt und mit dem Survey verknüpft werden. | Text korrigieren. Gesundheitsfrage nur mit eigener Zustimmung oder den Wert aus dem Survey übernehmen (Code liegt vor). Altersbestätigung ergänzen. Die Verknüpfung ausdrücklich in **beiden** Einwilligungen nennen (Sakshaug et al., 2012). | hoch (sonst nicht einsetzbar) | klein (1–2 h) |
| G3 | **Belastende Inhalte** (Kind mit hohem Fieber nachts, Kälte) ohne Vorwarnung | Kurzer Inhaltshinweis in der Einwilligung („Szenen mit Krankheit und Kälte, jederzeit abbrechbar“) und am Ende der Hinweis „im Notfall 112“. Die Spielprinzipien bleiben unverändert. Marvins Vorgabe „keine Hinweise wie (fiktiv)“ im Spiel bleibt davon unberührt, weil das ein Hinweis vor bzw. nach dem Spiel ist. | mittel | klein |
| G4 | **Verteilung:** Ein lokales PyGame setzt Python auf dem Rechner der Teilnehmenden voraus. Für eine Online-Erhebung ist das praktisch nicht einsetzbar, Logs müssten per Hand zurückkommen. | Für echte Daten eine **Browser-Fassung** (z. B. PyGame im Browser über WebAssembly, Tauglichkeit **zu prüfen**, oder die bestehende Web-Simulation als Basis) mit Upload der Logs an einen Server. Alternativ Laborsitzungen. Für die Bewerbung reicht es, das als nächsten Schritt zu nennen. | hoch für echten Einsatz, niedrig für die Demo | groß (2–4 Tage) |
| G5 | **Keine Evaluation des Spiels als Messinstrument** | Nach dem Spiel 4–6 Items zu Realismus, Ernsthaftigkeit und Verständnis der Spielwelt („Ich habe so entschieden, wie ich es im echten Leben tun würde“, Ernsthaftigkeitsfrage wie ZE01). Pilottest mit lautem Denken bei 5–8 Personen (Mayer et al., 2014). Auswertung: Übereinstimmung von Spiel und Survey **innerhalb der Person** (gleiche Person, Absicht vs. Spielverhalten). Das ist die eigentliche Stärke der Code-Kopplung. | hoch | klein bis mittel |
| G6 | **Keine Lern-Evaluation (Prä-Post)** | Nur nötig, wenn das Spiel *auch* als Lernspiel verkauft werden soll. Dann nach All et al. (2016): dieselben 5–8 Items (z. B. SE01, RE01, Vorsorgeabsicht, Wissen zu Sirenensignalen) vorher (sind im Survey schon da) und direkt nachher. Dazu eine Kontrollgruppe, die stattdessen einen BBK-Text liest, und wenn möglich eine Nachbefragung nach 4 Wochen zum tatsächlichen Vorsorgeverhalten. **Wichtig:** Wer das Spiel zur Messung nutzt, sollte es nicht gleichzeitig belehrend gestalten. Darum das Debriefing (G1) ans Ende setzen. | mittel (für DLR-Stellen mit Fokus Vorsorge eher hoch) | mittel (Design 2–3 h, Umsetzung im Spiel 3–4 h) |
| G7 | **Reihenfolge Survey → Spiel** ist fest. Der Survey kann das Spielverhalten beeinflussen (Wilding et al., 2016), z. B. weil die Vorsorge-Checkliste kurz vorher abgefragt wurde. | Als Grenze nennen. Optional in einer Teilstichprobe die Reihenfolge umdrehen. Technisch ginge das, indem das Spiel den Code erzeugt und der Survey ihn abfragt. | mittel | mittel |
| G8 | **Hypothetisches Verhalten im Spiel** (keine echten Folgen, keine echte Zeit) | Das wird schon über `game_verschiebung` modelliert. Ergänzend im Paper zitieren, dass virtuelle Daten nach Korrektur systematischer Verzerrungen für die ABM-Kalibrierung brauchbar sein können (Juřík et al., 2023; Kinateder & Warren, 2016), aber reale Daten nicht ersetzen. | mittel | klein (Text) |
| G9 | **Vergleich mit 800 simulierten Spielern** am Ende kann als echte Norm missverstanden werden und das Verhalten in einem zweiten Durchgang beeinflussen. | Für echte Erhebungen ausblenden oder erst nach dem letzten Messpunkt zeigen. In der Demo lassen. | klein | klein |

---

## 4. Gesamtpriorität (alle drei Teile)

Sortiert nach dem Verhältnis von Nutzen zu Aufwand. Die ersten fünf Punkte zusammen brauchen etwa einen Arbeitstag und schließen die Lücken, nach denen ein Gutachter zuerst fragt.

| Rang | Nr. | Was | Aufwand |
|---|---|---|---|
| 1 | F1 | Herkunft je Item (S/A/E + Vorlage) im Codebook und ein ehrlicher Satz im Paper | 1–2 h |
| 2 | G2 + G3 | Einwilligung, Gesundheitsfrage, Altersprüfung und Inhaltshinweis im Spiel | 1–2 h |
| 3 | G1 | Debriefing mit BBK-Hinweisen am Spielende | 1–2 h |
| 4 | D1b + D3 | Präregistrierung öffentlich zeitstempeln, Survey-Analyseplan, Trennung Kalibrierung/Validierung markieren | 2–3 h |
| 5 | D2 + G8 | Absicht und Verhalten im Paper offen behandeln | 1 h |
| 6 | D1 | ODD+D und TRACE (ohnehin vorgemerkt), dazu JARS-/CHERRIES-Checkliste | 5–8 h |
| 7 | F2 + F3 | PMT-Items an deutsche Vorlagen anlehnen, ASKU und Risiko-Anker | 5–8 h |
| 8 | G5 | Realismus-Items im Spiel, Pilottest mit lautem Denken | 2–4 h + Pilot |
| 9 | F4, F5, F7, D4, D6, D7, D8 | gezielte Verbesserungen | je 1–4 h |
| 10 | G6, G7 | Lern-Evaluation, umgekehrte Reihenfolge | nur bei Bedarf |
| 11 | G4 | Browser-Fassung des Spiels | 2–4 Tage, erst für echten Einsatz |

**Zuständigkeit (Vorschlag):** F1–F8 und D4 → Methodik-Thread (Besitzer `survey/`). G1–G9 → Spiel-Thread A. D1, D2, D7, D8 → E bzw. Review-Thread. D1b, D3 → Validierungs-Thread. D5 → Statistik-Thread. D6 → Validierungs-Thread oder C. Nichts davon ist bisher beauftragt.

---

## 5. Literatur

Alle DOIs am 17.12.2026 per Crossref geprüft (✔), sofern nicht anders markiert.

**Fragebogen und Theorie**
- Arlikatti, S., Lindell, M. K., & Prater, C. S. (2007). Perceived stakeholder role relationships and adoption of seismic hazard adjustments. *International Journal of Mass Emergencies and Disasters, 25*(3), 218–256. ⚠ ohne DOI, Angaben nicht geprüft
- Aust, F., Diedenhofen, B., Ullrich, S., & Musch, J. (2013). Seriousness checks are useful to improve data validity in online research. *Behavior Research Methods, 45*(2), 527–535. https://doi.org/10.3758/s13428-012-0265-2 ✔
- Babcicky, P., & Seebauer, S. (2019). Unpacking Protection Motivation Theory: Evidence for a separate protective and non-protective route in private flood mitigation behavior. *Journal of Risk Research, 22*(12), 1503–1521. https://doi.org/10.1080/13669877.2018.1485175 ✔
- Bamberg, S., Masson, T., Brewitt, K., & Nemetschek, N. (2017). Threat, coping and flood prevention – A meta-analysis. *Journal of Environmental Psychology, 54*, 116–126. https://doi.org/10.1016/j.jenvp.2017.08.001 ✔
- Beierlein, C., Kovaleva, A., Kemper, C. J., & Rammstedt, B. (2014). Allgemeine Selbstwirksamkeit Kurzskala (ASKU). *Zusammenstellung sozialwissenschaftlicher Items und Skalen (ZIS)*. https://doi.org/10.6102/zis35 ⚠ DataCite-DOI, über DZHW-Verzeichnis bestätigt
- Boateng, G. O., Neilands, T. B., Frongillo, E. A., Melgar-Quiñonez, H. R., & Young, S. L. (2018). Best practices for developing and validating scales for health, social, and behavioral research: A primer. *Frontiers in Public Health, 6*, 149. https://doi.org/10.3389/fpubh.2018.00149 ✔
- Bubeck, P., Botzen, W. J. W., & Aerts, J. C. J. H. (2012). A review of risk perceptions and other factors that influence flood mitigation behavior. *Risk Analysis, 32*(9), 1481–1495. https://doi.org/10.1111/j.1539-6924.2011.01783.x (im Projekt bereits zitiert)
- Bubeck, P., Botzen, W. J. W., Kreibich, H., & Aerts, J. C. J. H. (2013). Detailed insights into the influence of flood-coping appraisals on mitigation behaviour. *Global Environmental Change, 23*(5), 1327–1338. https://doi.org/10.1016/j.gloenvcha.2013.05.009 ✔
- Bubeck, P., Botzen, W. J. W., Laudan, J., Aerts, J. C. J. H., & Thieken, A. H. (2018). Insights into flood-coping appraisals of protection motivation theory: Empirical evidence from Germany and France. *Risk Analysis, 38*(6), 1239–1257. https://doi.org/10.1111/risa.12938 ✔
- Floyd, D. L., Prentice-Dunn, S., & Rogers, R. W. (2000). A meta-analysis of research on protection motivation theory. *Journal of Applied Social Psychology, 30*(2), 407–429. https://doi.org/10.1111/j.1559-1816.2000.tb02323.x ✔
- Griffin, R. J., Dunwoody, S., & Neuwirth, K. (1999). Proposed model of the relationship of risk information seeking and processing to the development of preventive behaviors. *Environmental Research, 80*(2), S230–S245. https://doi.org/10.1006/enrs.1998.3940 ✔
- Grothmann, T., & Reusswig, F. (2006). People at risk of flooding. *Natural Hazards, 38*(1–2), 101–120. https://doi.org/10.1007/s11069-005-8604-6 (im Projekt bereits zitiert)
- Kellens, W., Terpstra, T., & De Maeyer, P. (2013). Perception and communication of flood risks: A systematic review of empirical research. *Risk Analysis, 33*(1), 24–49. https://doi.org/10.1111/j.1539-6924.2012.01844.x ✔
- Kohn, S., Eaton, J. L., Feroz, S., Bainbridge, A. A., Hoolachan, J., & Barnett, D. J. (2012). Personal disaster preparedness: An integrative review of the literature. *Disaster Medicine and Public Health Preparedness, 6*(3), 217–231. https://doi.org/10.1001/dmp.2012.47 ✔
- Lindell, M. K., Arlikatti, S., & Prater, C. S. (2009). Why people do what they do to protect against earthquake risk: Perceptions of hazard adjustment attributes. *Risk Analysis, 29*(8), 1072–1088. https://doi.org/10.1111/j.1539-6924.2009.01243.x ✔
- Lindell, M. K., & Perry, R. W. (2012). The protective action decision model: Theoretical modifications and additional evidence. *Risk Analysis, 32*(4), 616–632. https://doi.org/10.1111/j.1539-6924.2011.01647.x ✔
- Lindell, M. K., & Whitney, D. J. (2000). Correlates of household seismic hazard adjustment adoption. *Risk Analysis, 20*(1), 13–26. https://doi.org/10.1111/0272-4332.00002 ✔
- Meade, A. W., & Craig, S. B. (2012). Identifying careless responses in survey data. *Psychological Methods, 17*(3), 437–455. https://doi.org/10.1037/a0028085 ✔
- Milne, S., Sheeran, P., & Orbell, S. (2000). Prediction and intervention in health-related behavior: A meta-analytic review of protection motivation theory. *Journal of Applied Social Psychology, 30*(1), 106–143. https://doi.org/10.1111/j.1559-1816.2000.tb02308.x (im Projekt bereits zitiert)
- Osman, M., & Altıntaş, K. H. (2023). Domains and psychometric properties of scales measuring disaster preparedness among general population: A systematic literature review. *Prehospital and Disaster Medicine, 38*(5), 636–644. https://doi.org/10.1017/S1049023X23006386 ✔
- Poortinga, W., & Pidgeon, N. F. (2003). Exploring the dimensionality of trust in risk regulation. *Risk Analysis, 23*(5), 961–972. https://doi.org/10.1111/1539-6924.00373 ✔
- Strahan, K., & Watson, S. J. (2019). The protective action decision model: When householders choose their protective response to wildfire. *Journal of Risk Research, 22*(12), 1602–1623. https://doi.org/10.1080/13669877.2018.1501597 ✔
- Terpstra, T., & Lindell, M. K. (2013). Citizens' perceptions of flood hazard adjustments: An application of the protective action decision model. *Environment and Behavior, 45*(8), 993–1018. https://doi.org/10.1177/0013916512452427 ✔
- Van Oyen, H., Bogaert, P., Yokota, R. T. C., & Berger, N. (2018). Measuring disability: A systematic review of the validity and reliability of the Global Activity Limitations Indicator (GALI). *Archives of Public Health, 76*, 25. https://doi.org/10.1186/s13690-018-0270-8 ✔
- Wachinger, G., Renn, O., Begg, C., & Kuhlicke, C. (2013). The risk perception paradox: Implications for governance and communication of natural hazards. *Risk Analysis, 33*(6), 1049–1065. https://doi.org/10.1111/j.1539-6924.2012.01942.x ✔
- Wilson, R. S., Zwickle, A., & Walpole, H. (2019). Developing a broadly applicable measure of risk perception. *Risk Analysis, 39*(4), 777–791. https://doi.org/10.1111/risa.13207 ✔
- Witte, K. (1994). Fear control and danger control: A test of the extended parallel process model (EPPM). *Communication Monographs, 61*(2), 113–134. https://doi.org/10.1080/03637759409376328 ✔
- Witte, K., Cameron, K. A., McKeon, J. K., & Berkowitz, J. M. (1996). Predicting risk behaviors: Development and validation of a diagnostic scale. *Journal of Health Communication, 1*(4), 317–342. https://doi.org/10.1080/108107396127988 ✔ (Crossref nennt nur Witte als Autorin; die Koautoren **zu prüfen**)
- Behördliche bzw. amtliche Quellen ohne DOI ⚠: Destatis, Demographische Standards (Ausgabe 2016); BBK, Checklisten zur Vorsorge; BBK, Befragungen zum Warntag; ESS und ALLBUS (Institutionenvertrauen); Mobilität in Deutschland (MiD).

**Forschungsdesign**
- Aguinis, H., & Bradley, K. J. (2014). Best practice recommendations for designing and implementing experimental vignette methodology studies. *Organizational Research Methods, 17*(4), 351–371. https://doi.org/10.1177/1094428114547952 ✔
- Appelbaum, M., Cooper, H., Kline, R. B., Mayo-Wilson, E., Nezu, A. M., & Rao, S. M. (2018). Journal article reporting standards for quantitative research in psychology. *American Psychologist, 73*(1), 3–25. https://doi.org/10.1037/amp0000191 ✔
- Atzmüller, C., & Steiner, P. M. (2010). Experimental vignette studies in survey research. *Methodology, 6*(3), 128–138. https://doi.org/10.1027/1614-2241/a000014 ✔
- Auspurg, K., & Hinz, T. (2015). *Factorial survey experiments*. SAGE. https://doi.org/10.4135/9781483398075 ✔
- Ayllón, D., Railsback, S. F., Gallagher, C., et al. (2021). Keeping modelling notebooks with TRACE. *Environmental Modelling & Software, 136*, 104932. https://doi.org/10.1016/j.envsoft.2020.104932 ✔
- Bryant, B. P., & Lempert, R. J. (2010). Thinking inside the box: A participatory, computer-assisted approach to scenario discovery. *Technological Forecasting and Social Change, 77*(1), 34–49. https://doi.org/10.1016/j.techfore.2009.08.002 ✔
- Chapuis, K., Taillandier, P., & Drogoul, A. (2022). Generation of synthetic populations in social simulations: A review of methods and practices. *Journal of Artificial Societies and Social Simulation, 25*(2), 6. https://doi.org/10.18564/jasss.4762 ✔
- Eysenbach, G. (2004). Improving the quality of web surveys: The Checklist for Reporting Results of Internet E-Surveys (CHERRIES). *Journal of Medical Internet Research, 6*(3), e34. https://doi.org/10.2196/jmir.6.3.e34 ✔
- Grimm, V., Augusiak, J., Focks, A., et al. (2014). Towards better modelling and decision support: Documenting model development, testing, and analysis using TRACE. *Ecological Modelling, 280*, 129–139. https://doi.org/10.1016/j.ecolmodel.2014.01.018 ✔
- Grimm, V., Railsback, S. F., Vincenot, C. E., et al. (2020). The ODD protocol for describing agent-based and other simulation models: A second update. *Journal of Artificial Societies and Social Simulation, 23*(2), 7. https://doi.org/10.18564/jasss.4259 ✔
- Grimm, V., Revilla, E., Berger, U., et al. (2005). Pattern-oriented modeling of agent-based complex systems: Lessons from ecology. *Science, 310*(5750), 987–991. https://doi.org/10.1126/science.1116681 ✔
- Haer, T., Botzen, W. J. W., & Aerts, J. C. J. H. (2016). The effectiveness of flood risk communication strategies and the influence of social networks – Insights from an agent-based model. *Environmental Science & Policy, 60*, 44–52. https://doi.org/10.1016/j.envsci.2016.03.006 ✔
- Haer, T., Botzen, W. J. W., de Moel, H., & Aerts, J. C. J. H. (2017). Integrating household risk mitigation behavior in flood risk analysis: An agent-based model approach. *Risk Analysis, 37*(10), 1977–1992. https://doi.org/10.1111/risa.12740 ✔
- Hainmueller, J., Hangartner, D., & Yamamoto, T. (2015). Validating vignette and conjoint survey experiments against real-world behavior. *PNAS, 112*(8), 2395–2400. https://doi.org/10.1073/pnas.1416587112 ✔
- Janssen, M. A., & Ostrom, E. (2006). Empirically based, agent-based models. *Ecology and Society, 11*(2), 37. https://doi.org/10.5751/ES-01861-110237 ✔
- Lorscheid, I., Heine, B.-O., & Meyer, M. (2012). Opening the „black box“ of simulations: Increased transparency and effective communication through the systematic design of experiments. *Computational and Mathematical Organization Theory, 18*(1), 22–62. https://doi.org/10.1007/s10588-011-9097-3 ✔
- Marchau, V. A. W. J., Walker, W. E., Bloemen, P. J. T. M., & Popper, S. W. (Hrsg.). (2019). *Decision making under deep uncertainty: From theory to practice*. Springer. https://doi.org/10.1007/978-3-030-05252-2 ✔
- Müller, B., Bohn, F., Dreßler, G., et al. (2013). Describing human decisions in agent-based models – ODD + D, an extension of the ODD protocol. *Environmental Modelling & Software, 48*, 37–48. https://doi.org/10.1016/j.envsoft.2013.06.003 ✔
- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. *PNAS, 115*(11), 2600–2606. https://doi.org/10.1073/pnas.1708274114 ✔
- Robinson, D. T., Brown, D. G., Parker, D. C., et al. (2007). Comparison of empirical methods for building agent-based models in land use science. *Journal of Land Use Science, 2*(1), 31–55. https://doi.org/10.1080/17474230701201349 ✔
- Schlüter, M., Baeza, A., Dressler, G., et al. (2017). A framework for mapping and comparing behavioural theories in models of social-ecological systems. *Ecological Economics, 131*, 21–35. https://doi.org/10.1016/j.ecolecon.2016.08.008 ✔
- Shepherd, T. G., Boyd, E., Calel, R. A., et al. (2018). Storylines: An alternative approach to representing uncertainty in physical aspects of climate change. *Climatic Change, 151*(3–4), 555–571. https://doi.org/10.1007/s10584-018-2317-9 ✔
- Smajgl, A., & Barreteau, O. (2017). Framing options for characterising and parameterising human agents in empirical ABM. *Environmental Modelling & Software, 93*, 29–41. https://doi.org/10.1016/j.envsoft.2017.02.011 ✔
- Taberna, A., Filatova, T., Roy, D., & Noll, B. (2020). Tracing resilience, social dynamics and behavioral change: A review of agent-based flood risk models. *Socio-Environmental Systems Modelling, 2*, 17938. https://doi.org/10.18174/sesmo.2020a17938 ✔
- Templ, M., Meindl, B., Kowarik, A., & Dupriez, O. (2017). Simulation of synthetic complex data: The R package simPop. *Journal of Statistical Software, 79*(10). https://doi.org/10.18637/jss.v079.i10 ✔
- ten Broeke, G., van Voorn, G., & Ligtenberg, A. (2016). Which sensitivity analysis method should I use for my agent-based model? *Journal of Artificial Societies and Social Simulation, 19*(1), 5. https://doi.org/10.18564/jasss.2857 ✔
- Wilding, S., Conner, M., Sandberg, T., Prestwich, A., Lawton, R., Wood, C., Miles, E., Godin, G., & Sheeran, P. (2016). The question-behaviour effect: A theoretical and methodological review and meta-analysis. *European Review of Social Psychology, 27*(1), 196–230. https://doi.org/10.1080/10463283.2016.1245940 ✔
- Zscheischler, J., Westra, S., van den Hurk, B. J. J. M., et al. (2018). Future climate risk from compound events. *Nature Climate Change, 8*(6), 469–477. https://doi.org/10.1038/s41558-018-0156-3 ✔

**Spiel**
- All, A., Nuñez Castellar, E. P., & Van Looy, J. (2016). Assessing the effectiveness of digital game-based learning: Best practices. *Computers & Education, 92–93*, 90–103. https://doi.org/10.1016/j.compedu.2015.10.007 ✔
- Boyle, E. A., Hainey, T., Connolly, T. M., et al. (2016). An update to the systematic literature review of empirical evidence of the impacts and outcomes of computer games and serious games. *Computers & Education, 94*, 178–192. https://doi.org/10.1016/j.compedu.2015.11.003 ✔
- Connolly, T. M., Boyle, E. A., MacArthur, E., Hainey, T., & Boyle, J. M. (2012). A systematic literature review of empirical evidence on computer games and serious games. *Computers & Education, 59*(2), 661–686. https://doi.org/10.1016/j.compedu.2012.03.004 ✔
- Crookall, D. (2010). Serious games, debriefing, and simulation/gaming as a discipline. *Simulation & Gaming, 41*(6), 898–920. https://doi.org/10.1177/1046878110390784 ✔
- Feng, Z., González, V. A., Amor, R., Lovreglio, R., & Cabrera-Guerrero, G. (2018). Immersive virtual reality serious games for evacuation training and research: A systematic literature review. *Computers & Education, 127*, 252–266. https://doi.org/10.1016/j.compedu.2018.09.002 ✔
- Gampell, A. V., Gaillard, J. C., Parsons, M., & Le Dé, L. (2020). „Serious“ disaster video games: An innovative approach to teaching and learning about disasters and disaster risk reduction. *Journal of Geography, 119*(5), 159–170. https://doi.org/10.1080/00221341.2020.1795225 ✔
- Guyot, P., & Honiden, S. (2006). Agent-based participatory simulations: Merging multi-agent systems and role-playing games. *Journal of Artificial Societies and Social Simulation, 9*(4), 8. ⚠ ohne DOI
- Janssen, M. A., Holahan, R., Lee, A., & Ostrom, E. (2010). Lab experiments for the study of social-ecological systems. *Science, 328*(5978), 613–617. https://doi.org/10.1126/science.1183532 ✔
- Juřík, V., Uhlík, O., Snopková, D., Kvarda, O., Apeltauer, T., & Apeltauer, J. (2023). Analysis of the use of behavioral data from virtual reality for calibration of agent-based evacuation models. *Heliyon, 9*(3), e14275. https://doi.org/10.1016/j.heliyon.2023.e14275 ✔
- Kinateder, M., & Warren, W. H. (2016). Social influence on evacuation behavior in real and virtual environments. *Frontiers in Robotics and AI, 3*, 43. https://doi.org/10.3389/frobt.2016.00043 ✔
- Legerski, J.-P., & Bunnell, S. L. (2010). The risks, benefits, and ethics of trauma-focused research participation. *Ethics & Behavior, 20*(6), 429–442. https://doi.org/10.1080/10508422.2010.521443 ✔
- Loh, C. S., Sheng, Y., & Ifenthaler, D. (Hrsg.). (2015). *Serious games analytics*. Springer. https://doi.org/10.1007/978-3-319-05834-4 ✔
- Lovreglio, R., González, V., Feng, Z., et al. (2018). Prototyping virtual reality serious games for building earthquake preparedness: The Auckland City Hospital case study. *Advanced Engineering Informatics, 38*, 670–682. https://doi.org/10.1016/j.aei.2018.08.018 ✔
- Mayer, I., Bekebrede, G., Harteveld, C., et al. (2014). The research and evaluation of serious games: Toward a comprehensive methodology. *British Journal of Educational Technology, 45*(3), 502–527. https://doi.org/10.1111/bjet.12067 ✔
- Ruiter, R. A. C., Kessels, L. T. E., Peters, G.-J. Y., & Kok, G. (2014). Sixty years of fear appeal research: Current state of the evidence. *International Journal of Psychology, 49*(2), 63–70. https://doi.org/10.1002/ijop.12042 ✔
- Rumore, D., Schenk, T., & Susskind, L. (2016). Role-play simulations for climate change adaptation education and engagement. *Nature Climate Change, 6*(8), 745–750. https://doi.org/10.1038/nclimate3084 ✔
- Sakshaug, J. W., Couper, M. P., Ofstedal, M. B., & Weir, D. R. (2012). Linking survey and administrative records: Mechanisms of consent. *Sociological Methods & Research, 41*(4), 535–569. https://doi.org/10.1177/0049124112460381 ✔
- Solinska-Nowak, A., Magnuszewski, P., Curl, M., et al. (2018). An overview of serious games for disaster risk management – Prospects and limitations for informing actions to arrest increasing risk. *International Journal of Disaster Risk Reduction, 31*, 1013–1029. https://doi.org/10.1016/j.ijdrr.2018.09.001 ✔

**Hinweis zur Nutzung:** Inhaltliche Aussagen zu den Quellen beruhen auf Abstracts und Metadaten. Bevor eine Aussage ins Paper geht, den Volltext an der betreffenden Stelle lesen, besonders bei den mit „zu prüfen“ markierten Stellen.
