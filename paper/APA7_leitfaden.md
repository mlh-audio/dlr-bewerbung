# APA-7-Leitfaden für das Paper (verbindlich)

Stand: 17.12.2026 · gilt für alle Texte in `paper/` · Werkzeuge in `paper/vorlagen/`

Dieser Leitfaden ist die Arbeitsgrundlage für das Paper zum Projekt (Online-Survey, Serious Game, Auswertung, ABM, Kipppunkte). Jede Regel ist mit ihrer Quelle belegt. Wo eine Regel nicht an einer gelesenen Quelle geprüft werden konnte, steht **„zu prüfen“** daneben. Wo die deutschen DGPs-Richtlinien vom APA-Original abweichen, stehen beide Fassungen nebeneinander.

---

## 0 Kurzfassung und Quellenlage

**Wie geprüft wurde.** Die Regeln stammen in erster Linie von apastyle.apa.org (Style and Grammar Guidelines, Sample Papers, Tables and Figures, References, JARS) und aus den offiziellen APA-PDFs (Instructional Aids). apastyle.apa.org sperrt automatische Abrufe. Die Seiten wurden deshalb als Kopien aus dem Internet Archive gelesen (Schnappschüsse 2022–2025). Angegeben ist trotzdem immer die Original-URL, damit du sie im Browser öffnen kannst. Zweitquellen sind Purdue OWL, die DGPs-Richtlinien (Hogrefe-Leseprobe) und Zusammenfassungen der Universitäten Frankfurt, Münster und der HSU Hamburg.

**Der wichtigste Befund vorab.** Die *Richtlinien zur Manuskriptgestaltung* der DGPs (5. Aufl., 2019) folgen **APA 6 (2010), nicht APA 7**. Im Vorwort steht, man strebe „Konsistenz mit der … (6.) Auflage des Publication Manual … 2010“ an (Leseprobe: https://pubengine2.s3.eu-central-1.amazonaws.com/preview/99.110005/9783840929540_preview.pdf). Die 5. Auflage hat Ethik/DSGVO, Open Science und Gendern ergänzt, aber nicht die APA-7-Änderungen übernommen. Ein Händler listet eine 6. Auflage für 2026 (https://www.lehmanns.de/shop/geisteswissenschaften/46007249-9783801729547-richtlinien-zur-manuskriptgestaltung). Eine Bestätigung des Verlags und eine Angabe, ob sie auf APA 7 beruht, habe ich nicht gefunden, also **zu prüfen**. Daraus folgt: „APA 7 auf Deutsch“ gibt es nicht als ein einziges offizielles Regelwerk. Abschnitt 1 beschreibt die Optionen.

**Grundquelle für alles Folgende:** American Psychological Association. (2020). *Publication manual of the American Psychological Association* (7th ed.). https://doi.org/10.1037/0000165-000. Die Abschnittsnummern des Handbuchs (z. B. „PM 2.18“) stehen jeweils auf den APA-Webseiten selbst und sind hier mit angegeben.

---

## 1 Sprache und Regelwerk: die Grundentscheidung

| Option | Was gilt | Technik | Passt, wenn … |
|---|---|---|---|
| **A: Englisch, APA 7 original** (Empfehlung) | alles in diesem Leitfaden | `apa.csl`, `lang: en-US` | das Paper international lesbar sein soll (DLR, Journals, Portfolio) |
| **B: Deutsch mit APA 7** | APA-7-Regeln, deutsche Begriffe („und“, „S.“, „Aufl.“, „Hrsg.“, „o. J.“, „Abgerufen am“) | `apa.csl`, `lang: de-DE` | das Paper deutsch sein soll, aber aktuell nach APA 7 |
| **C: Deutsch nach DGPs 5. Aufl.** | APA-6-Regeln in deutscher Fassung | `dgps_5.csl`, `lang: de-DE` | eine Stelle ausdrücklich „DGPs-Richtlinien“ verlangt |

In Option B gibt es Punkte, die APA 7 nicht für Deutsch regelt. Sie sind unten mit **[DE]** markiert und als Konvention gekennzeichnet, nicht als APA-Regel.

### 1.1 Die wichtigsten Unterschiede DGPs (5. Aufl., APA-6-basiert) und APA 7

| Punkt | DGPs 5. Aufl. | APA 7 | Quellen |
|---|---|---|---|
| Grundlage | APA 6 (2010) | APA 7 (2020) | DGPs-Leseprobe (s. o.) |
| Kopfzeile | „Kolumnentitel:“ + Kurztitel in Großbuchstaben | Kurztitel in Großbuchstaben **ohne** Label; Student Paper ohne Kurztitel | DGPs-Leseprobe; https://apastyle.apa.org/style-grammar-guidelines/paper-format/page-header |
| Zusammenfassung | deutsche Zusammenfassung **und** englisches Abstract | ein Abstract | DGPs-Leseprobe 1.1–1.3 |
| 3 bis 5 Autor\*innen im Text | erstes Zitat alle Namen, danach „et al.“ | von Anfang an „et al.“ | https://www.psychologie.uni-frankfurt.de/111552118/dgps-richtlinien-zusammenfassung.pdf; https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/author-date |
| Komma vor „&“ | kein Komma: (Müller, Meyer & Schneider, 2021) | Komma (serial comma): (Müller, Meyer, & Schneider, 2021) | Frankfurt-Zusammenfassung; https://apastyle.apa.org/style-grammar-guidelines/punctuation/serial-comma |
| Autor\*innen im Literaturverzeichnis | bis 7, sonst erste 6, „…“, letzte | bis 20, sonst erste 19, „. . .“, letzte | `dgps_5.csl` (et-al-min 7 / use-first 6); https://apastyle.apa.org/style-grammar-guidelines/references/elements-list-entry |
| Verlagsort | ja („Göttingen: Hogrefe“) | nein | https://www.uni-muenster.de/imperia/md/content/psyipbe/ae_jucks/anleitung_formatierung_abschlussarbeit_2023.pdf; https://apastyle.apa.org/style-grammar-guidelines/references/examples/book-references |
| DOI | „doi:10.xxxx“ | https://doi.org/10.xxxx | Münster-Anleitung; https://apastyle.apa.org/style-grammar-guidelines/references/dois-urls |
| Überschrift Ebene 3 | eingerückt, fett, mit Punkt, Text läuft weiter | linksbündig, fett kursiv, eigene Zeile | Frankfurt-Zusammenfassung; https://apastyle.apa.org/style-grammar-guidelines/paper-format/headings |
| Tabellennummer | „Tabelle 1“ nicht fett, Titel kursiv | **Table 1** fett, Titel kursiv in Title Case | Frankfurt-Zusammenfassung; https://apastyle.apa.org/style-grammar-guidelines/tables-figures/tables |
| Abbildungsbeschriftung | **unter** der Abbildung: „*Abbildung 1.* Text“ | **über** der Abbildung: **Figure 1**, darunter kursiver Titel | Frankfurt-Zusammenfassung; https://apastyle.apa.org/style-grammar-guidelines/tables-figures/figures |
| Seitenränder | mindestens 2,6 cm (lt. Frankfurt-Zusammenfassung) | 1 Zoll = 2,54 cm | Frankfurt-Zusammenfassung; https://apastyle.apa.org/style-grammar-guidelines/paper-format/margins |
| Dezimalzeichen | **Punkt** (ausdrücklich nicht Duden-konform) | Punkt | Münster-Anleitung |
| Gendern | Paarformen und neutrale Formen; Sternchen „noch nicht standardisiert“ | singular „they“, geschlechtsneutrale Begriffe | Abschnitt 9.5 |

---

## 2 Manuskriptformat

### 2.1 Titelseite

APA kennt zwei Fassungen. Für das Portfolio-Paper gilt die **Professional-Fassung** (mit Running Head und Author Note), sofern nichts anderes entschieden wird.

| Element | Regel | Beispiel |
|---|---|---|
| Titel | 3–4 Zeilen unter dem oberen Rand, zentriert, **fett**, Title Case; Untertitel darf auf eigene Zeile; keine Maximallänge, aber fokussiert mit Schlüsselbegriffen | **Tipping Points in Population Behavior During a 72-Hour Blackout** |
| Leerzeile | eine doppelt gesetzte Leerzeile zwischen Titel und Autor\*innen | |
| Autor\*innen (Byline) | zentriert, eigene Zeile; 2 Personen mit „and“, ab 3 mit Kommas und „and“ vor der letzten; bei unterschiedlichen Affiliationen hochgestellte Ziffern **nach** den Namen | Tracy Reuter^1^, Arielle Borovsky^2^, and Casey Lew-Williams^1^ |
| Affiliation | Einrichtung, an der geforscht wurde: „Abteilung, Universität“, zentriert; mehrere Affiliationen je eigene Zeile, Ziffer **vor** der Affiliation | ^1^Department of Psychology, Princeton University |
| Author Note | untere Hälfte der Titelseite; Label **Author Note** zentriert und fett; Absätze linksbündig (nicht zentriert); mindestens eine doppelte Leerzeile darüber | siehe 2.4 |
| Running Head und Seitenzahl | siehe 2.3; Titelseite ist Seite 1 | |
| nur Student Paper | statt Author Note: Kursnummer und -name, Dozent\*in, Abgabedatum (Datumsformat des eigenen Landes), je zentriert auf eigener Zeile | PSY 201: Introduction to Psychology |

Quellen: https://apastyle.apa.org/style-grammar-guidelines/paper-format/title-page (PM 2.3); Zeilenabstand der Titelseite: https://apastyle.apa.org/style-grammar-guidelines/paper-format/line-spacing (PM 2.21).

### 2.2 Seitenformat: Ränder, Schrift, Zeilenabstand, Einzüge, Ausrichtung

| Punkt | Regel | Quelle |
|---|---|---|
| Ränder | 1 Zoll (2,54 cm) auf allen Seiten | https://apastyle.apa.org/style-grammar-guidelines/paper-format/margins (PM 2.22) |
| Papier | APA geht von US-Letter (8,5 × 11 Zoll) aus; **[DE]** in Deutschland ist A4 üblich, die Vorlage nutzt A4 (umstellbar) | Purdue OWL General Format: https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/general_format.html |
| Schrift | eine Schrift im ganzen Paper; erlaubt u. a. Calibri 11, Arial 11, Lucida Sans Unicode 10, Times New Roman 12, Georgia 11, Computer Modern 10; der neuere Student-Setup-Guide nennt zusätzlich Aptos 12 | https://apastyle.apa.org/style-grammar-guidelines/paper-format/font (PM 2.19); https://apastyle.apa.org/instructional-aids/student-paper-setup-guide.pdf |
| Ausnahmen Schrift | in Abbildungen serifenlos 8–14 pt; Code in Monospace 10 pt (Lucida Console, Courier New); Fußnoten in Standardeinstellung des Programms | wie oben |
| Zeilenabstand | **alles doppelt**: Abstract, Text, Blockzitate, Tabellen- und Abbildungsnummern, -titel und -anmerkungen, Literaturverzeichnis (innerhalb und zwischen Einträgen); **keine** zusätzlichen Abstände vor/nach Absätzen | https://apastyle.apa.org/style-grammar-guidelines/paper-format/line-spacing (PM 2.21) |
| Ausnahmen Abstand | Tabellenkörper einfach, 1,5-fach oder doppelt; Text in Abbildungen ebenso; Fußnoten in Programm-Standard; vor/nach abgesetzten Formeln 3- oder 4-fach erlaubt | wie oben |
| Ausrichtung | linksbündig, rechter Rand flatternd, **kein Blocksatz** | https://apastyle.apa.org/instructional-aids/student-paper-setup-guide.pdf |
| Erstzeileneinzug | **jeder** Absatz 0,5 Zoll (1,27 cm), per Absatzformat oder Tab, nie mit Leerzeichen | Student-Setup-Guide (s. o.) |
| ohne Einzug | Abstract, Titelseiten-Elemente, Überschriften Ebene 1–3, Tabellen-/Abbildungsnummern, -titel und -anmerkungen | Abstract: https://apastyle.apa.org/instructional-aids/abstract-keywords-guide.pdf; Rest: Abschnitte 2.1, 3, 6 |
| Blockzitat | ganzer Block 0,5 Zoll links eingerückt | 5.6 |
| Literaturverzeichnis | hängender Einzug 0,5 Zoll | 7.1 |
| Silbentrennung | **[DE]** DGPs/Frankfurt: keine automatische Silbentrennung; APA-Seiten nennen keine Regel (zu prüfen) | Frankfurt-Zusammenfassung |

### 2.3 Kopfzeile: Seitenzahl und Running Head

- Seitenzahl oben **rechts** auf **jeder** Seite, automatisch eingefügt; die Titelseite ist Seite 1.
- Professional Paper: zusätzlich der **Running Head** links in derselben Zeile, in **GROSSBUCHSTABEN**, höchstens **50 Zeichen** inklusive Leerzeichen und Satzzeichen, auf jeder Seite gleich, auch auf Seite 1, **ohne** das Label „Running head:“. Keine Abkürzungen, „&“ statt „and“ ist erlaubt.
- Student Paper: nur Seitenzahl, kein Running Head.

Quelle: https://apastyle.apa.org/style-grammar-guidelines/paper-format/page-header (PM 2.18). DGPs abweichend: „Kolumnentitel:“ als Label (APA-6-Stil), DGPs-Leseprobe.

Vorschlag für dieses Projekt: `TIPPING POINTS IN A BLACKOUT` (28 Zeichen).

### 2.4 Author Note

Die Author Note steht in der unteren Hälfte der Titelseite (2.1). Laut JARS-Quant Tabelle 1 gehört hinein, was zutrifft: Registrierung der Studie, Mehrfachnutzung von Daten, frühere Berichte (Dissertation, Konferenz), Förderung, mögliche Interessenkonflikte, frühere oder aktuelle Affiliationen, Kontakt der korrespondierenden Person.

Reihenfolge der Absätze nach PM 2.7: (1) ORCID iDs, (2) Änderungen der Affiliation, (3) Offenlegungen und Danksagungen, (4) Kontaktadresse. Die Reihenfolge stammt aus dem Handbuch-Abschnitt, dessen Webseite ich nicht lesen konnte: **zu prüfen**. Sie stimmt mit den vier Absätzen der DGPs überein (Affiliation, Änderungen, Förderung/Dank/Konflikte, Kontakt; DGPs-Leseprobe).

Beispielformulierungen für dieses Projekt (Inhalt, kein APA-Wortlaut):

- „All data reported in this paper are simulated; no human participants took part.“
- „Code and simulated data are available at [URL].“ (siehe 10.3)
- „We have no known conflict of interest to disclose.“
- „Correspondence concerning this article should be addressed to …, Email: …“

Quellen: https://apastyle.apa.org/style-grammar-guidelines/paper-format/title-page; JARS-Quant Tabelle 1: https://apastyle.apa.org/jars/quant-table-1.pdf

### 2.5 Reihenfolge der Teile

1. Titelseite
2. Abstract (neue Seite)
3. Text (neue Seite, beginnt mit dem wiederholten Titel, fett zentriert, ohne Überschrift „Introduction“)
4. References (neue Seite)
5. Fußnoten (falls nicht unten auf der Seite)
6. Tabellen (falls nicht eingebettet, je eine pro Seite)
7. Abbildungen (falls nicht eingebettet, je eine pro Seite)
8. Anhänge

Jeder Teil beginnt in der Regel auf einer neuen Seite. Tabellen und Abbildungen werden entweder **nach der ersten Erwähnung eingebettet** (oben oder unten auf der Seite, mit einer doppelten Leerzeile Abstand zum Text) oder **nach dem Literaturverzeichnis** je auf eigener Seite gesammelt.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/paper-format/order-pages (PM 2.17); Text beginnt mit Titel: https://apastyle.apa.org/style-grammar-guidelines/paper-format/headings. DGPs abweichend: Titelseite, Zusammenfassung, Abstract, Text, Literatur, Anhänge, Tabellen, Abbildungen (DGPs-Leseprobe).

---

## 3 Überschriften (Ebenen 1–5)

| Ebene | Format | Text beginnt |
|---|---|---|
| 1 | **Zentriert, fett, Title Case** | als neuer Absatz |
| 2 | **Linksbündig, fett, Title Case** | als neuer Absatz |
| 3 | ***Linksbündig, fett kursiv, Title Case*** | als neuer Absatz |
| 4 | eingerückt, **fett, Title Case, mit Punkt am Ende.** | in derselben Zeile |
| 5 | eingerückt, ***fett kursiv, Title Case, mit Punkt am Ende.*** | in derselben Zeile |

Regeln:

- Nur so viele Ebenen wie nötig, immer von oben: eine Ebene = Ebene 1, zwei Ebenen = 1 und 2 usw.
- Keine einzelne Unterüberschrift in einem Abschnitt (mindestens zwei oder keine).
- Keine Nummern oder Buchstaben vor Überschriften.
- Doppelter Zeilenabstand, keine Leerzeilen davor oder danach, auch nicht am Seitenende.
- Keine Überschrift „Introduction“; der wiederholte Titel wirkt als Ebene 1. Unterabschnitte der Einleitung beginnen mit Ebene 2. Danach folgt Ebene 1 (z. B. „Method“).
- Überschriften mit den Formatvorlagen des Textprogramms anlegen (Barrierefreiheit, Navigation).
- Abkürzungen in Überschriften nur, wenn sie vorher im Text definiert wurden (9.1).

Title Case: groß sind das erste Wort, das erste Wort nach Doppelpunkt, Gedankenstrich oder Satzende, alle „major words“ (Nomen, Verben, Adjektive, Adverbien, Pronomen) und **alle Wörter ab vier Buchstaben** („With“, „Between“, „From“), auch der zweite Teil von Bindestrich-Wörtern („Self-Report“). Klein bleiben nur kurze (≤ 3 Buchstaben) Konjunktionen, Präpositionen und Artikel. Sentence Case: nur erstes Wort, erstes Wort nach Doppelpunkt und Eigennamen groß.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/paper-format/headings (PM 2.26–2.27); https://apastyle.apa.org/instructional-aids/student-paper-setup-guide.pdf; https://apastyle.apa.org/style-grammar-guidelines/capitalization/title-case (PM 6.17); https://apastyle.apa.org/style-grammar-guidelines/capitalization/sentence-case. DGPs abweichend: Ebene 3 eingerückt fett mit Punkt, Ebene 4 eingerückt fett kursiv, Ebene 5 eingerückt kursiv (APA-6-Schema, Frankfurt-Zusammenfassung). **[DE]** Title Case gibt es im Deutschen nicht; in einem deutschen Text werden Überschriften normal nach Duden geschrieben (Konvention, zu prüfen).

Umsetzung: `#` bis `#####` in Markdown. Ebene 4 und 5 setzt der Filter `apa7.lua` automatisch als Run-in-Überschrift mit Punkt (Abschnitt 11).

---

## 4 Abstract und Keywords

**Abstract**

- Seite 2, Label „Abstract“ zentriert und fett in der ersten Zeile.
- Text in der nächsten Zeile, **ein Absatz, ohne Einzug**, doppelt.
- Höchstens **250 Wörter**, sofern die Zeitschrift nichts anderes verlangt.
- Inhalt (je etwa 1–2 Sätze): Kern der Literatur, Problem/Fragestellung, Hypothesen, Methode (Design, Stichprobe, Stichprobengröße), Ergebnisse, Implikationen.
- JARS-Quant ergänzt: Ergebnisse mit **Effektgrößen und Konfidenzintervallen** oder Signifikanzniveaus; bei Sekundärdaten das sagen. Bei SEM mindestens zwei globale Fit-Indizes aus verschiedenen Klassen plus eine Aussage zum lokalen Fit.
- Abkürzungen im Abstract dort definieren **und** im Text noch einmal (9.1).

**Keywords**

- Eine Zeile unter dem Abstract, **eingerückt** wie ein Absatz.
- Label *Keywords:* kursiv (nicht fett), danach in derselben Zeile.
- **3–5** Begriffe, klein geschrieben (Eigennamen groß), nicht kursiv, durch Komma und Leerzeichen getrennt, **kein Punkt** am Ende, beliebige Reihenfolge.
- Bricht die Zeile um, wird die zweite Zeile nicht eingerückt.

Beispiel: *Keywords:* agent-based model, protection motivation theory, power outage, tipping point, hazard model

Quellen: https://apastyle.apa.org/instructional-aids/abstract-keywords-guide.pdf (PM 2.9–2.10); https://apastyle.apa.org/jars/quant-table-1.pdf; SEM: https://apastyle.apa.org/jars/quant-table-7.pdf. DGPs abweichend: zusätzlich deutsche „Zusammenfassung“ vor dem englischen Abstract.

---

## 5 Zitieren im Text

### 5.1 Grundform: Autor-Jahr

- **Klammerzitat:** (Lindell & Perry, 2012). Mit „&“.
- **Narratives Zitat:** Lindell and Perry (2012) … Im Fließtext ausgeschrieben „and“, **[DE]** „und“.
- Nur der Nachname, ohne „Jr.“, ohne Vornamen (Ausnahme 5.4).
- Im Text immer nur das **Jahr**, auch wenn im Literaturverzeichnis ein genaues Datum steht.
- Ohne Datum: (Author, n.d.), **[DE]** (o. J.); im Druck: (Author, in press), **[DE]** (im Druck).
- Wird dasselbe Werk im selben Absatz mehrmals **narrativ** zitiert, entfällt ab dem zweiten Mal das Jahr, solange keine Verwechslung möglich ist. Klammerzitate behalten das Jahr immer.
- Kein „ibid.“ / „ebd.“.
- Nachgestellter Zusatz im Klammerzitat: (see Koehler, 2016, for more detail); (e.g., Rogers, 1975; Lindell & Perry, 2012).

Quellen: https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/author-date (PM 8.10–8.11); https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/parenthetical-versus-narrative

### 5.2 Anzahl der Autor\*innen

| Autor\*innen | Klammerzitat | Narrativ |
|---|---|---|
| 1 | (Rogers, 1975) | Rogers (1975) |
| 2 | (Lindell & Perry, 2012) | Lindell and Perry (2012) |
| 3 oder mehr | (Appelbaum et al., 2018) | Appelbaum et al. (2018) |

„et al.“ gilt **ab dem ersten Zitat**. „et al.“ steht in Klammer- und narrativen Zitaten (nicht übersetzen, nicht kursiv). Kürzen zwei Werke mit drei oder mehr Autor\*innen aus demselben Jahr zur gleichen Form, schreibt man so viele Namen aus wie nötig: Kapoor, Bloom, Montez, et al. (2017) vs. Kapoor, Bloom, Zucker, et al. (2017). Unterscheidet sich nur der letzte Name, werden in jedem Zitat alle Namen ausgeschrieben, weil „et al.“ nicht für eine einzige Person stehen kann.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/author-date; https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/same-year-first-author (PM 8.18); https://apastyle.apa.org/instructional-aids/abbreviations-guide.pdf. DGPs abweichend: 3–5 Autor\*innen beim ersten Mal alle Namen, ab 6 sofort „et al.“ (APA 6; Frankfurt-Zusammenfassung).

### 5.3 Gruppenautor\*innen (Behörden, Organisationen)

- Name im Text ausschreiben. Eine Abkürzung ist erlaubt, wenn sie bekannt ist und Platz spart; dann beim **ersten** Zitat einführen:
  - Klammer: (National Institute of Mental Health [NIMH], 2020), danach (NIMH, 2020)
  - Narrativ: National Institute of Mental Health (NIMH, 2020), danach NIMH (2020)
- Im Literaturverzeichnis **nie abkürzen**.
- Projektbeispiele: (Statistisches Bundesamt [Destatis], 2024), danach (Destatis, 2024); (Deutsche Gesellschaft für Psychologie [DGPs], 2019).

Quellen: https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/author-date; https://apastyle.apa.org/instructional-aids/abbreviations-guide.pdf

### 5.4 Mehrere Werke, gleiche Namen, gleiches Jahr

- Mehrere Werke in einer Klammer: **alphabetisch** nach Erstautor\*in, getrennt durch Semikolon: (Appelbaum et al., 2018; Lindell & Perry, 2012; Rogers, 1975).
- Mehrere Werke derselben Person(en): nach Jahr, Komma: (Rogers, 1975, 1983); Reihenfolge n.d., dann Jahre aufsteigend, dann „in press“.
- Ein Werk hervorheben: erst das hervorgehobene, dann „see also“ + der Rest alphabetisch.
- Narrativ dürfen mehrere Werke in beliebiger Reihenfolge im Satz stehen.
- Gleiche Person(en), gleiches Jahr: Kleinbuchstaben nach dem Jahr, vergeben nach dem **Titel** im Literaturverzeichnis: (Blondaux & O’Hanrahan, 2018a, 2018b); (Dreschke, n.d.-a, n.d.-b).
- Verschiedene Erstautor\*innen mit gleichem Nachnamen: Initialen auch im Text: (J. M. Taylor & Neimeyer, 2015; T. Taylor, 2014).

Quellen: https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/multiple-works (PM 8.12); https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/same-year-author (PM 8.19); https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/citing-authors-same-surname (PM 8.20)

### 5.5 Seitenzahlen und Teile einer Quelle

- Bei Paraphrasen ist eine Seitenzahl freiwillig, aber hilfreich bei langen Werken.
- Bei **wörtlichen Zitaten immer** Autor\*in, Jahr **und** Seite.
- Eine Seite: „p. 25“, mehrere: „pp. 34–36“ (Halbgeviertstrich), nicht zusammenhängend: „pp. 67, 72“. **[DE]** „S. 25“, „S. 34–36“ (deutsche Locale, gleiche Abkürzung für eine und mehrere Seiten).
- Ohne Seitenzahlen: Abschnittsname, Absatznummer („para. 1“) oder beides: (DeAngelis, 2018, Musical Forays section, para. 4). Bei Audio/Video ein Zeitstempel: (Cuddy, 2012, 2:12).
- Weitere Teile: (Merenda, 2018, Chapter 14); (Liu et al., 2020, paras. 4–5); (National Institute of Mental Health, 2019, Table 3); (Lazer, 2020, Figure 4).
- Im Literaturverzeichnis steht immer das **ganze** Werk, nicht der Teil.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/citations/quotations/page-numbers (PM 8.25–8.27); https://apastyle.apa.org/style-grammar-guidelines/citations/quotations/no-page-numbers (PM 8.28); https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/parts-source (PM 8.13)

### 5.6 Wörtliche Zitate und Blockzitate

- **Unter 40 Wörtern:** im Text, in doppelten Anführungszeichen, Quelle mit Seite direkt nach dem Zitat oder am Satzende: … “was not supported” (Rogers, 1975, p. 94).
- **Ab 40 Wörtern: Blockzitat**
  - eigener Absatz, ganzer Block **0,5 Zoll** links eingerückt, doppelt
  - **keine** Anführungszeichen
  - Quelle **nach** dem letzten Satzzeichen, danach **kein** Punkt: … the closing mark. (Rogers, 1975, p. 94)
  - weitere Absätze im Blockzitat: deren erste Zeile zusätzlich 0,5 Zoll einrücken (PM 8.27; **zu prüfen**, Webseite zu Blockzitaten konnte ich nicht wiederholt lesen)
- **Änderungen ohne Kennzeichnung:** erster Buchstabe groß/klein, Satzzeichen am Ende passend zum Satz, einfache ↔ doppelte Anführungszeichen, Fußnotenzeichen weglassen.
- **Änderungen mit Kennzeichnung:** Auslassung „. . .“ oder „…“ mit Leerzeichen davor und danach; vier Punkte bei Satzgrenze in der Auslassung; Einfügungen in **eckigen** Klammern; eigene Hervorhebung kursiv + „[emphasis added]“; Fehler im Original mit „[sic]“ (Seite „errors“).
- **Eigene Übersetzungen** gelten als Paraphrase, nicht als wörtliches Zitat (APA-Blog, verlinkt auf der Seite „parts of a source“).
- Wörtliche Zitate sparsam einsetzen, besser paraphrasieren.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/citations/quotations (PM 8.25–8.27); https://apastyle.apa.org/style-grammar-guidelines/citations/quotations/changes (PM 8.30–8.31); https://apastyle.apa.org/style-grammar-guidelines/citations/quotations/errors; https://apastyle.apa.org/style-grammar-guidelines/citations/paraphrasing

### 5.7 Sekundärzitate, persönliche Mitteilungen, angemessene Zitierdichte

- **Sekundärquelle** nur, wenn das Original nicht zu bekommen ist: (Rabbitt, 1982, as cited in Lyon et al., 2014). Ins Literaturverzeichnis kommt nur die gelesene Sekundärquelle (Lyon et al.). Ist das Jahr des Originals unbekannt, entfällt es. **[DE]** „zitiert nach“.
- **Persönliche Mitteilungen** (E-Mails, Gespräche, nicht aufgezeichnete Vorträge) nur im Text, **nicht** im Literaturverzeichnis: (T. Nguyen, personal communication, February 24, 2020). Aussagen eigener Studienteilnehmender sind keine persönliche Mitteilung.
- **Zitierdichte:** zitieren, was man direkt übernimmt oder worauf man sich stützt. Allgemeinwissen braucht keine Quelle. In einem Absatz eine Quelle nicht in jedem Satz wiederholen, solange klar bleibt, worauf man sich bezieht.
- Übliche Software (Word, Excel) und Programmiersprachen werden nicht zitiert (siehe 7.5).

Quellen: https://apastyle.apa.org/style-grammar-guidelines/citations/secondary-sources (PM 8.6); https://apastyle.apa.org/style-grammar-guidelines/citations/personal-communications (PM 8.9); https://apastyle.apa.org/style-grammar-guidelines/citations/appropriate-citation; https://apastyle.apa.org/style-grammar-guidelines/citations/plagiarism

### 5.8 Fehlende Angaben

| Es fehlt | Literaturverzeichnis | Im Text |
|---|---|---|
| Autor\*in | Title. (Date). Source. | (*Title*, year) bzw. („Title,“ year) |
| Datum | Author. (n.d.). Title. Source. | (Author, n.d.) |
| Titel | Author. (Date). [Description of work]. Source. | (Author, year) |
| Quelle (nicht abrufbar) | kein Eintrag | als persönliche Mitteilung zitieren |

„Anonymous“ nur, wenn das Werk wirklich so gezeichnet ist.

Quelle: https://apastyle.apa.org/style-grammar-guidelines/references/missing-information (PM 9.4)

---

## 6 Tabellen und Abbildungen

### 6.1 Tabellen

**Aufbau (von oben nach unten):**

1. **Nummer:** fett, **Table 1** (**[DE]** **Tabelle 1**), über dem Titel; nummeriert in der Reihenfolge der ersten Erwähnung.
2. **Titel:** eine doppelte Zeile darunter, *kursiv, Title Case*, kurz und beschreibend.
3. **Kopfzeile:** alle Spalten haben eine Überschrift, auch die linke Vorspalte („stub“, sonst „Variable“). Spaltenköpfe **zentriert, Sentence Case**.
4. **Körper:** einfach, 1,5-fach oder doppelt; Vorspalte **linksbündig**, alle anderen Zellen in der Regel **zentriert** (Text-Zellen links, wenn das besser lesbar ist). Gleiche Schrift wie im Text.
5. **Anmerkungen** darunter (6.2).

**Linien:** nur so viele wie nötig: oben und unten an der Tabelle, unter den Spaltenköpfen (auch unter mehrstufigen Köpfen), über Spaltenüberschriften, die mehrere Spalten überspannen; optional eine Linie vor einer Summenzeile. **Keine senkrechten Linien**, keine Rahmen um jede Zelle.

**Grundsätze:** Die Tabelle muss ohne den Text verständlich sein. Was verglichen werden soll, steht nebeneinander. Verschiedene Kennwerte (z. B. *M* und *SD*) in getrennte Spalten. Mit der Tabellenfunktion bauen, nie mit Tabulator oder Leerzeichen. Zahlen nicht doppelt in Text und Tabelle berichten.

**Lange und breite Tabellen:** Kopfzeile auf jeder Seite wiederholen; breite Tabellen im Querformat (zu prüfen: der Abschnitt der Webseite war im Archiv abgeschnitten).

**Konfidenzintervalle:** entweder eigene Spalten *LL* und *UL* unter einem Spaltenkopf „95% CI“ (APA-Muster-Regressionstabelle) oder in eckigen Klammern in einer Spalte.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/tables-figures/tables (PM 7.8–7.21); https://apastyle.apa.org/style-grammar-guidelines/tables-figures/sample-tables; Zeilenabstand: https://apastyle.apa.org/style-grammar-guidelines/paper-format/line-spacing; doppelte Berichte: https://apastyle.apa.org/instructional-aids/numbers-statistics-guide.pdf. DGPs abweichend: „Tabelle 1“ nicht fett (Frankfurt-Zusammenfassung).

### 6.2 Anmerkungen zu Tabellen und Abbildungen

Drei Arten, **in dieser Reihenfolge**, nur wenn nötig, linksbündig, doppelt:

1. **Allgemeine Anmerkung:** beginnt mit *Note.* (kursiv, mit Punkt; **[DE]** *Anmerkung.*). Erklärt Abkürzungen, Einheiten, Copyright. Beispiel: *Note.* *N* = 800 simulated respondents. CI = confidence interval; *LL* = lower limit; *UL* = upper limit.
2. **Spezifische Anmerkung:** neuer Absatz, hochgestellte Kleinbuchstaben ^a^, ^b^ … für einzelne Zellen, Zeilen oder Spalten.
3. **Wahrscheinlichkeitsanmerkung:** erklärt Sternchen, z. B. \*p < .05. \*\*p < .01. \*\*\*p < .001. Exakte *p*-Werte in einer eigenen Spalte sind die Alternative und werden laut Numbers-Guide bevorzugt.

Copyright-Hinweis bei übernommenen Tabellen/Abbildungen in der allgemeinen Anmerkung: „Adapted from … Copyright 2015 by …“ (Muster: APA-Faktorenanalyse-Tabelle).

Quellen: https://apastyle.apa.org/style-grammar-guidelines/tables-figures/tables; https://apastyle.apa.org/style-grammar-guidelines/tables-figures/sample-tables. Die genaue Form der Wahrscheinlichkeitsanmerkung steht in PM 7.14 (**zu prüfen** am Handbuch; die Muster auf der Webseite enthalten sie nicht im gelesenen Text).

### 6.3 Abbildungen

**Aufbau:**

1. **Nummer:** fett, **Figure 1** (**[DE]** **Abbildung 1**), **über** der Abbildung.
2. **Titel:** eine doppelte Zeile darunter, *kursiv, Title Case*.
3. **Bild:** Diagramm, Karte, Foto usw.; Text im Bild serifenlos, 8–14 pt.
4. **Legende:** **innerhalb** des Bildes, Begriffe in Title Case.
5. **Anmerkungen** darunter (6.2).

**Gestaltung:** klare Bilder, glatte und scharfe Linien, einfache lesbare Schrift, Einheiten angegeben, Achsen beschriftet, alle Elemente benannt oder erklärt. Die Abbildung muss ohne Text verständlich sein.

**Platzierung:** wie Tabellen (2.5), oben oder unten auf der Seite, eine doppelte Leerzeile Abstand zum Text, nicht in der Seitenmitte.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/tables-figures/figures (PM 7.22–7.36); https://apastyle.apa.org/style-grammar-guidelines/tables-figures/sample-figures; https://apastyle.apa.org/style-grammar-guidelines/paper-format/font. DGPs abweichend: Beschriftung **unter** der Abbildung als „*Abbildung 1.* Beschreibung“ (APA 6; Frankfurt-Zusammenfassung).

### 6.4 Farbe und Barrierefreiheit

- Farbe nur, wenn sie für das Verständnis nötig ist (Druckkosten); sonst Graustufen. Online-Veröffentlichungen dürfen freier mit Farbe umgehen.
- Genug **Kontrast** für Menschen mit Farbsehschwäche: Kontrastprüfer verwenden, Ziel **WCAG 2.0 AA** oder höher. Die Abbildung muss auch in Graustufen lesbar sein.
- **Farbe nie allein** zur Unterscheidung: zusätzlich Linienarten (durchgezogen, gestrichelt, gepunktet) oder Muster.
- Bei vielen Farben: Flächen direkt im Bild beschriften statt nur über die Legende.
- Für Screenreader: Überschriften als Formatvorlagen, Alternativtext für Abbildungen. Der Alternativtext wird in Word gesetzt bzw. über `{alt="…"}` in Markdown (Abschnitt 11). Die Regel zum Alternativtext steht auf der APA-Seite zur Barrierefreiheit (PM 2.25; Detailwortlaut **zu prüfen**).

Quellen: https://apastyle.apa.org/style-grammar-guidelines/tables-figures/colors (PM 7.26); https://apastyle.apa.org/style-grammar-guidelines/paper-format/accessibility

Für dieses Projekt: Die bisherigen Ergebnisgrafiken in `ergebnisse/*.png` sind für das Paper zu prüfen auf Schrift (serifenlos, 8–14 pt bei Endgröße), Legende im Bild, Linienarten zusätzlich zur Farbe, keine eingebrannten Titel (Titel kommen aus der Beschriftung).

### 6.5 Projektmuster für eine Tabelle (Markdown)

```markdown
: Discrete-Time Hazard Model of Protective Action (Simulated Data) {#tbl:hazard}

| Predictor         |  *b*  | *SE* |  HR  | 95% CI [*LL*, *UL*] |  *p*   |
|:------------------|------:|-----:|-----:|:-------------------:|-------:|
| Intercept         | −4.21 | 0.12 |  —   |          —          | < .001 |
| Threat appraisal  |  0.38 | 0.05 | 1.46 |    [1.33, 1.61]     | < .001 |

::: {custom-style="Table Note"}
*Note.* *N* = 800 simulated respondents, 9,600 person-hours. HR = hazard ratio;
CI = confidence interval; *LL* = lower limit; *UL* = upper limit.
:::
```

Im Text: „Table @tbl:hazard shows …“ → „Table 1 shows …“. Nummer, Fettdruck und kursiven Titel ergänzt der Filter `apa7.lua`.

---

## 7 Literaturverzeichnis

### 7.1 Format der Liste

- Neue Seite, Label **References** zentriert und fett (**[DE]** **Literatur** bzw. **Literaturverzeichnis**).
- Doppelter Zeilenabstand innerhalb und zwischen Einträgen, **hängender Einzug 0,5 Zoll**.
- Nur Werke, die im Text zitiert werden, und jedes zitierte Werk steht in der Liste (Ausnahmen: persönliche Mitteilungen; ganze Websites; übliche Software).
- Zeitschriftenname und Band kursiv.

Quellen: https://apastyle.apa.org/instructional-aids/creating-reference-list.pdf; https://apastyle.apa.org/style-grammar-guidelines/references/basic-principles; https://apastyle.apa.org/style-grammar-guidelines/references/works-included

### 7.2 Die vier Elemente: Autor\*in. (Datum). Titel. Quelle.

**Autor\*in**

- Nachname, Initialen: „Rogers, R. W.“; Initialen mit Punkt und Leerzeichen; Bindestrich-Vornamen behalten den Bindestrich: „Rohwäder, M.-S.“.
- **Bis 20 Autor\*innen alle nennen**, vor der letzten Person „&“ mit Komma davor.
- **Ab 21:** die ersten 19, dann „. . .“ (Auslassungspunkte, kein „&“), dann die letzte Person.
- Gruppenautor\*in ausgeschrieben, **nie** abgekürzt; die **spezifischste** Stelle als Autor\*in, übergeordnete Behörden als Herausgeber („Quelle“).
- Herausgeber\*innen: „(Ed.)“ / „(Eds.)“ (**[DE]** „(Hrsg.)“).
- Ohne Autor\*in rückt der Titel nach vorn (5.8).

**Datum**

- In Klammern mit Punkt dahinter: (2020). Je nach Werk genauer: (2020, August 26). Ohne Datum: (n.d.). Im Druck: (in press). Geschätzt: (ca. 1999).
- Ein **Abrufdatum** nur bei nicht archivierten Inhalten, die sich laufend ändern (z. B. OpenStreetMap, Live-Zähler): „Retrieved December 17, 2026, from https://…“ (**[DE]** „Abgerufen am 17. Dezember 2026, von https://…“; deutsche Locale erzeugt „Abgerufen 17. Dezember 2026, von“, zu prüfen).

**Titel**

- **Sentence Case** (nur erstes Wort, erstes Wort nach Doppelpunkt, Eigennamen groß).
- **Kursiv**, wenn das Werk für sich steht (Buch, Bericht, Website-Seite, Datensatz, Software); **nicht** kursiv, wenn es Teil eines größeren Ganzen ist (Artikel, Kapitel).
- Auflage, Berichtsnummer, Band in **runden Klammern** direkt nach dem Titel, nicht kursiv: (2nd ed.), (Report No. 123).
- Beschreibung in **eckigen Klammern** nach Titel bzw. Zusatzangabe: [Data set], [Computer software], [Conference presentation].

**Quelle**

- Zeitschrift: *Name in Title Case*, *Band*(Heft), Seiten oder „Article e0193972“. Heft **immer** angeben, wenn vorhanden.
- Buch, Bericht: Verlag; **kein Verlagsort**. Ist der Verlag gleich der Autor\*in, entfällt er.
- Zum Schluss DOI oder URL (7.4).

Quellen: https://apastyle.apa.org/style-grammar-guidelines/references/elements-list-entry (PM 9.7–9.37); https://apastyle.apa.org/style-grammar-guidelines/references/basic-principles; https://apastyle.apa.org/instructional-aids/reference-guide.pdf; https://apastyle.apa.org/style-grammar-guidelines/references/examples/book-references

### 7.3 Reihenfolge

- Alphabetisch nach dem Nachnamen der Erstautor\*in, Buchstabe für Buchstabe; „nichts kommt vor etwas“: „Brown, J. R.“ vor „Browning, A. R.“.
- Mehrere Werke derselben Person: Einzelwerke vor Werken mit weiteren Autor\*innen; gleiche Autorenfolge nach Jahr, älteste zuerst; n.d. vor Jahren, „in press“ zuletzt.
- Gleiche Autor\*innen und gleiches Jahr: alphabetisch nach Titel, dann Buchstaben a, b, c (5.4).
- Gruppenautor\*innen nach dem ersten bedeutungstragenden Wort des ausgeschriebenen Namens.
- **[DE]** Umlaute wie Grundvokale (ä = a), ß wie ss (Münster-Anleitung, DGPs-Praxis; citeproc sortiert nach Unicode-Regeln, im Ergebnis prüfen).

Quellen: Die Webseite „order of works“ (PM 9.44–9.49) war im Archiv nicht abrufbar. Die Regeln oben stammen aus https://apastyle.apa.org/instructional-aids/creating-reference-list.pdf und https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/same-year-author; der Teil „Einzelwerke vor Mehrautorenwerken“ und „nichts kommt vor etwas“ ist **zu prüfen** am Handbuch (PM 9.44–9.46). Umlaute: https://www.uni-muenster.de/imperia/md/content/psyipbe/ae_jucks/anleitung_formatierung_abschlussarbeit_2023.pdf

### 7.4 DOI und URL

- **DOI immer**, wenn es eine gibt, egal ob online oder gedruckt gelesen; dann **keine** URL.
- Format: `https://doi.org/10.xxxx` (alte Formen „doi:“ oder „http://dx.doi.org/“ vereinheitlichen). ShortDOIs sind erlaubt.
- Ohne DOI: URL nur bei Werken von Websites (nicht aus Literaturdatenbanken), wenn sie für Lesende funktioniert. Werke aus Datenbanken (PsycInfo, EBSCO, JSTOR …) ohne DOI wie Druckwerke behandeln, ohne Datenbank und URL.
- Kein „Retrieved from“ vor DOI/URL, **kein Punkt** dahinter.
- Darstellung als blauer Link oder schlichter Text, beides erlaubt.
- ISBN und ISSN gehören **nicht** in APA-Angaben.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/references/dois-urls (PM 9.34–9.36); https://apastyle.apa.org/style-grammar-guidelines/references/database-information (PM 9.30). DGPs abweichend: „doi:10.xxxx“ (APA 6).

### 7.5 Beispiele nach Quellentyp

Alle Beispiele unten mit ✓ wurden über die Crossref-API am 17.12.2026 geprüft. Sie stehen auch in `paper/vorlagen/muster_literatur.yaml` und werden so von pandoc + `apa.csl` gesetzt.

**Zeitschriftenartikel** ✓

> Lindell, M. K., & Perry, R. W. (2012). The protective action decision model: Theoretical modifications and additional evidence. *Risk Analysis*, *32*(4), 616–632. https://doi.org/10.1111/j.1539-6924.2011.01647.x

> Rogers, R. W. (1975). A protection motivation theory of fear appeals and attitude change. *The Journal of Psychology*, *91*(1), 93–114. https://doi.org/10.1080/00223980.1975.9915803

Hinweis: Lindell & Perry ist bei Crossref online 2011 erschienen, der Band ist 2012. APA nimmt das Jahr der endgültigen Veröffentlichung (Band); für ein Online-first-Werk ohne Band gilt das Online-Jahr (PM 9.15, **zu prüfen**).

**Artikel mit Artikelnummer statt Seiten, 19 Autor\*innen** ✓

> Grimm, V., Railsback, S. F., Vincenot, C. E., Berger, U., Gallagher, C., DeAngelis, D. L., Edmonds, B., Ge, J., Giske, J., Groeneveld, J., Johnston, A. S. A., Milles, A., Nabe-Nielsen, J., Polhill, J. G., Radchuk, V., Rohwäder, M.-S., Stillman, R. A., Thiele, J. C., & Ayllón, D. (2020). The ODD protocol for describing agent-based and other simulation models: A second update to improve clarity, replication, and structural realism. *Journal of Artificial Societies and Social Simulation*, *23*(2), Article 7. https://doi.org/10.18564/jasss.4259

**21 oder mehr Autor\*innen (hier 28)** ✓

> Grimm, V., Berger, U., Bastiansen, F., Eliassen, S., Ginot, V., Giske, J., Goss-Custard, J., Grand, T., Heinz, S. K., Huse, G., Huth, A., Jepsen, J. U., Jørgensen, C., Mooij, W. M., Müller, B., Pe’er, G., Piou, C., Railsback, S. F., Robbins, A. M., . . . DeAngelis, D. L. (2006). A standard protocol for describing individual-based and agent-based models. *Ecological Modelling*, *198*(1–2), 115–126. https://doi.org/10.1016/j.ecolmodel.2006.04.023

(`apa.csl` setzt die Auslassung als „…“; APA zeigt „. . .“. Beide Formen erlaubt APA auch bei Zitat-Auslassungen; für das Literaturverzeichnis ist „. . .“ die Handbuch-Form, zu prüfen, ob „…“ akzeptiert wird.)

**Buch, Gruppenautor = Verlag** ✓

> American Psychological Association. (2020). *Publication manual of the American Psychological Association* (7th ed.). https://doi.org/10.1037/0000165-000

**Kapitel in einem Herausgeberwerk** (laut CLAUDE.md geprüft)

> Rogers, R. W. (1983). Cognitive and physiological processes in fear appeals and attitude change: A revised theory of protection motivation. In J. T. Cacioppo & R. E. Petty (Eds.), *Social psychophysiology: A sourcebook* (pp. 153–176). Guilford Press.

**Bericht einer Behörde** (APA-Muster): Behörde als Autor\*in, übergeordnete Stelle als Verlag, Berichtsnummer in Klammern:

> National Cancer Institute. (2019). *Taking time: Support for people with cancer* (NIH Publication No. 18-2059). U.S. Department of Health and Human Services, National Institutes of Health. https://www.cancer.gov/publications/patient-education/takingtime.pdf

Quelle: https://apastyle.apa.org/style-grammar-guidelines/references/examples/report-government-agency-references (Beispiel wörtlich von der Seite)

**Konferenzband (Proceedings) mit DOI** ✓

> Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. *Proceedings of the 9th Python in Science Conference*, 92–96. https://doi.org/10.25080/Majora-92bf1922-011

Regel: Regelmäßig erscheinende Proceedings wie eine Zeitschrift, als Buch erschienene wie ein Kapitel. Quelle: https://apastyle.apa.org/style-grammar-guidelines/references/examples/conference-proceeding-references

**Konferenzvortrag/Poster (ohne Proceedings):** Autor\*in. (Jahr, Monat Tag–Tag). *Titel* [Conference presentation] bzw. [Poster session]. Name der Konferenz, Ort. URL. Quelle: https://apastyle.apa.org/style-grammar-guidelines/references/examples/conference-presentation-references

**Preprint:**

> Hampton, S., Rabagliati, H., Sorace, A., & Fletcher-Watson, S. (2017). *Autism and bilingualism: A qualitative interview study of parents’ perspectives and experiences*. PsyArXiv. https://doi.org/10.31234/osf.io/76xfs

Quelle (APA-Beispiel): https://apastyle.apa.org/style-grammar-guidelines/references/examples/preprint-article-references

**Datensatz** (APA-Beispiel, PM 10.9):

> O’Donohue, W. (2017). *Content analysis of undergraduate psychology textbooks* (ICPSR 36966; Version V1) [Data set]. ICPSR. https://doi.org/10.3886/ICPSR36966.v1

Regeln: Datensätze zitieren, wenn man archivierte Daten sekundär auswertet oder eigene Daten erstmals archiviert. Werden nur Zahlen daraus genannt, die anderswo veröffentlicht sind, die Veröffentlichung zitieren. Datum = Jahr der verwendeten Version. Titel kursiv, Kennung und Version in Klammern mit Semikolon, Beschreibung flexibel („[Data set]“, „[Data set and code book]“), Herausgeber als Quelle. Quelle: https://apastyle.apa.org/style-grammar-guidelines/references/examples/data-set-references

**Projekt: Zensus 2022** (Struktur nach APA-Regel; Titel und Jahr **zu prüfen** auf destatis.de):

> Statistisches Bundesamt. (2024). *Zensus 2022: Bevölkerungszahl in Gitterzellen (100 m)* [Data set]. https://www.destatis.de/static/DE/zensus/gitterdaten/Zensus2022_Bevoelkerungszahl.zip

Im Text: (Statistisches Bundesamt [Destatis], 2024), danach (Destatis, 2024). Lizenzhinweis (Datenlizenz Deutschland) gehört in Methode oder Author Note, nicht in die Angabe; laut `st_augustin/README.md` ist er noch zu prüfen.

**Projekt: OpenStreetMap** (Datum fehlt, Inhalt ändert sich → n.d. + Abrufdatum; Autor\*innen-Bezeichnung **zu prüfen** an https://www.openstreetmap.org/copyright):

> OpenStreetMap contributors. (n.d.). *OpenStreetMap* [Data set]. OpenStreetMap Foundation. Retrieved December 17, 2026, from https://www.openstreetmap.org

**Software und Pakete (R, Python)**

- Übliche Software (Word, Excel, SPSS-ähnliche Standardprogramme im Alltagsgebrauch) und **Programmiersprachen** werden nicht zitiert (Purdue OWL; APA „works included“). **Spezialisierte** Software und Pakete, die für die Ergebnisse wichtig sind, werden zitiert.
- Gibt es zu einem Paket einen Artikel, den Artikel zitieren (z. B. semopy: Igolkina & Meshcheryakov, 2020 ✓; statsmodels: Seabold & Perktold, 2010 ✓). Optional zusätzlich die verwendete Version als Software.
- Vorlage (Purdue OWL): Lastname, F. M. or Name of Group. (Year). *Title of software* (Version No.). Publisher. URL. Die eckige Beschreibung „[Computer software]“ nach der Version entspricht PM 10.10 und wird von `apa.csl` gesetzt; die APA-Seite selbst konnte ich nicht lesen: **zu prüfen**.
- Versionsnummern der Pakete gehören in den Methodenteil („analyses were run in Python 3.10.17 with semopy 2.3.11 and statsmodels 0.15.0“). Stand `.venv` am 17.12.2026: Python 3.10.17, semopy 2.3.11, statsmodels 0.15.0, NumPy 2.2.6, pandas 2.3.3, Matplotlib 3.10.9.
- **R-Pakete:** Für R `citation()` bzw. `citation("lme4")` ausgeben lassen, das liefert die von den Autor\*innen gewünschte Angabe. Der APA-Blogbeitrag zu R-Paketen war nicht abrufbar: **zu prüfen**.

Beispiel (Struktur; Autor\*innen und Jahr an PyPI prüfen):

> Meshcheryakov, G., & Igolkina, A. A. (2025). *semopy* (Version 2.3.11) [Computer software]. https://pypi.org/project/semopy/

Quellen: https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/reference_list_electronic_sources.html; https://apastyle.apa.org/style-grammar-guidelines/references/works-included; Software-Beispielseite (nicht lesbar): https://apastyle.apa.org/style-grammar-guidelines/references/examples/software-references

**Webseite einer Organisation** (APA-Beispiel):

> World Health Organization. (2018, May 24). *The top 10 causes of death*. https://www.who.int/news-room/fact-sheets/detail/the-top-10-causes-of-death

Regeln: genauestes Datum; Aktualisierungsdatum nur, wenn es sich auf den Inhalt bezieht; „last reviewed“ ignorieren; Titel kursiv; ist die Organisation zugleich Website-Name, entfällt der Website-Name. Eine **ganze Website** wird nicht ins Verzeichnis aufgenommen, nur im Text genannt mit URL. Quellen: https://apastyle.apa.org/style-grammar-guidelines/references/examples/webpage-website-references; https://apastyle.apa.org/style-grammar-guidelines/references/examples/whole-website-references

**Graue Literatur** (White Paper, Fact Sheet, Toolbox, Bericht ohne Verlag): wie Bericht, mit Beschreibung in eckigen Klammern, wenn sie hilft ([White paper], [Fact sheet]). Quellen: https://apastyle.apa.org/style-grammar-guidelines/references/examples/white-paper-references; https://apastyle.apa.org/style-grammar-guidelines/references/examples/fact-sheet-references; https://apastyle.apa.org/style-grammar-guidelines/references/examples/toolbox-references

**Dissertation:** veröffentlicht: Author. (Year). *Title* [Doctoral dissertation, University]. Database or Archive. URL; unveröffentlicht: *Title* [Unpublished doctoral dissertation]. University. Quellen: https://apastyle.apa.org/style-grammar-guidelines/references/examples/published-dissertation-references; https://apastyle.apa.org/style-grammar-guidelines/references/examples/unpublished-dissertation-references

**Karte:** APA-Beispielseite vorhanden (https://apastyle.apa.org/style-grammar-guidelines/references/examples/map-references), Inhalt im Archiv nicht lesbar: **zu prüfen**, falls eine fremde Karte zitiert wird. Selbst gezeichnete Karten aus OSM-Daten zitieren die Daten (oben), nicht eine Karte.

**Generative KI** (z. B. Claude): siehe 10.5.

### 7.6 Deutsche Fassung der Begriffe [DE]

Mit `lang: de-DE` setzt `apa.csl` diese Begriffe aus der Datei `locales-de-DE.xml` (geprüft 17.12.2026): „und“ (narrativ, über Filter), „&“ in Klammern bleibt, „et al.“ bleibt (von `apa.csl` für Deutsch so festgelegt), „S.“, „Aufl.“, „Hrsg.“, „o. J.“, „im Druck“, „Abgerufen“. Englische Titel bleiben englisch, deutsche Titel deutsch, beide in der Groß-/Kleinschreibung ihrer Sprache (im Deutschen keine Sentence-Case-Kleinschreibung von Nomen). Das ist eine Konvention der CSL-Gemeinschaft, nicht APA-amtlich.

---

## 8 Zahlen und Statistik

### 8.1 Ziffern oder Wörter

**Ziffern** für: Zahlen ab 10; alle Zahlen in Statistik (2.45, 3 times as many, 2 × 2 design); Zahlen mit Maßeinheit (7-mg dose); Zeiten, Alter, Daten (1 hr 34 min, 2 years old, March 6); Werte und Skalenpunkte (5-point Likert scale); Geldbeträge; Nummern in einer Reihe (Grade 6, Items 2 and 3); Buchteile (Chapter 1); Tabellen- und Abbildungsnummern.

**Wörter** für: null bis neun (five members), wenn keine Ausnahme greift; Zahlen am Satz-, Überschriften- oder Titelanfang (Sixty participants …); einfache Brüche (one half); feste Wendungen.

**Kombiniert** bei zwei Zahlenattributen hintereinander: ten 7-point scales.

**Tausender:** Komma ab 1,000; **nicht** bei Seitenzahlen, Freiheitsgraden, Temperaturen u. a. **[DE]** DGPs/Münster: ebenfalls Komma als Tausendertrennzeichen und Punkt als Dezimalzeichen; Duden-Konvention (Punkt/Leerzeichen bzw. Komma) wäre eine Abweichung von DGPs.

**Plural:** ohne Apostroph (1950s, ps); Einheiten nie im Plural (3 cm).

Quellen: https://apastyle.apa.org/instructional-aids/numbers-statistics-guide.pdf (PM 6.32–6.35); https://apastyle.apa.org/style-grammar-guidelines/numbers; Münster-Anleitung (s. 1.1)

### 8.2 Nachkommastellen und führende Null

- **Führende Null**, wenn der Wert größer als 1 werden **kann**: *d* = 0.16, *M* = 0.85, *b* = 0.38, HR = 1.46.
- **Keine** führende Null, wenn er **nicht** größer als 1 werden kann: Korrelationen, Anteile, *p*: *r* = .32, *p* = .021, *R*² = .12. Das gilt dem Prinzip nach auch für CFI, TLI, RMSEA, SRMR, α, ω (begrenzt auf ≤ 1): CFI = .998.
- Mittelwerte/SD von **ganzzahligen Skalen** (Fragebögen): **eine** Stelle; andere *M*, *SD*, Korrelationen, Anteile, *t*, *F*, χ²: **zwei** Stellen.
- **Exakte *p*-Werte** mit zwei oder drei Stellen (*p* = .006, *p* = .03); unter .001 als ***p* < .001**. Auch in Tabellen exakte Werte.
- Grundsatz: so weit runden, wie es die Präzision und die spätere Nutzung erlauben.

Quelle: https://apastyle.apa.org/instructional-aids/numbers-statistics-guide.pdf (PM 6.36). Die Übertragung der Null-Regel auf Fit-Indizes und Reliabilitäten ist eine Anwendung des allgemeinen Prinzips, keine eigene APA-Aufzählung.

### 8.3 Schreibweise von Statistik

- Leerzeichen um Rechenzeichen: *M* = 7.7, *p* < .001; bei negativen Zahlen Leerzeichen nur vor dem Minus: −8.25 (echtes Minuszeichen).
- Symbol nur mit Rechenzeichen (*M* = 7.7); im Fließtext das Wort („the means were …“).
- **Lateinische Buchstaben als Statistiksymbole kursiv** (*M*, *SD*, *t*, *F*, *p*, *N*, *n*, *r*, *R*², *b*, *SE*, *d*, *df*, *z*); **griechische Buchstaben nicht kursiv** (α, β, χ², ω, η², μ, σ).
- Nicht definieren: *M*, *SD*, *F*, *t*, *df*, *p*, *N*, *n*, *OR* und griechische Symbole. **Definieren:** AIC, ANOVA, BIC, CFA, CI, NFI, RMSEA, SEM (und analog CFI, SRMR, HR, MNL, ABM, PMT, PADM, ODD).
- Dieselben Zahlen nicht in Text und Tabelle/Abbildung doppelt berichten.
- Konfidenzintervall: „95% CI [0.02, 0.30]“ (eckige Klammern, Komma, Konfidenzniveau beim ersten Mal nennen). Das Format folgt den APA-Mustertabellen und dem Muster „95% CI“; die Textregel in PM 6.43 ist **zu prüfen**.

Quellen: https://apastyle.apa.org/instructional-aids/numbers-statistics-guide.pdf (PM 6.40–6.45); https://apastyle.apa.org/style-grammar-guidelines/tables-figures/sample-tables

### 8.4 Was berichtet wird (JARS-Quant, Tabelle 1, Ergebnisse)

- Fehlende Werte: Häufigkeit/Anteil, vermutete Ursache (MCAR, MAR, MNAR), Umgang damit.
- Für jedes Haupt- und Nebenergebnis: Fallzahlen, Mittelwerte, Streuungen, für die Gesamtstichprobe und Untergruppen.
- Alle durchgeführten Tests, bei NHST mit **exakten *p*-Werten**, plus die minimal ausreichenden Kennwerte (z. B. *df*).
- **Effektgrößen und Konfidenzintervalle** (bzw. Präzision) für die Schätzer.
- Geplante (konfirmatorische) und ungeplante (explorative) Analysen getrennt.
- Stichprobenumfang: geplant, erreicht, wie bestimmt (Poweranalyse, Präzision).

Quelle: https://apastyle.apa.org/jars/quant-table-1.pdf; Bericht: Appelbaum et al. (2018) ✓

### 8.5 Projektbeispiele

**Messmodell (CFA, semopy):** χ²(*df*) mit *p*, dazu mindestens zwei Fit-Indizes aus verschiedenen Klassen plus Aussage zum lokalen Fit (Residuen), Schätzmethode, Umgang mit ordinalen Items:

> The measurement model fit the data well, χ²(84) = 91.40, *p* = .272, CFI = .998, RMSEA = .010, 90% CI [.000, .023], SRMR = .021. *[Zahlen erfunden, nur Formatbeispiel]*

Grenzwerte wie Hu und Bentler (1999; ✓ Crossref: *Structural Equation Modeling*, *6*(1), 1–55, https://doi.org/10.1080/10705519909540118) nur zitieren, wenn die konkreten Werte dort nachgelesen wurden: **zu prüfen**.

**Reliabilität:** ω und α ohne führende Null, mit Bezug auf die **eigene** Stichprobe (JARS: Reliabilität „for the scores analyzed“): ω = .83. Bei Werten aus anderen Stichproben deren Merkmale nennen.

**Regression, MNL, Hazardmodell:** *b*, *SE*, Teststatistik, *p*, Effektmaß mit CI (Odds Ratio, Hazard Ratio). Für das diskrete Hazardmodell zusätzlich: Link-Funktion (cloglog), Zeiteinheit (Personen-Stunden), Zufallseffekt (Varianz des Random Intercept), Software und Schätzverfahren.

> Threat appraisal increased the hourly hazard of protective action, *b* = 0.38, *SE* = 0.05, *z* = 7.60, *p* < .001, HR = 1.46, 95% CI [1.33, 1.61]. *[simuliert]*

**Bayes (Lagebild, Bayes-Netz, Bayes-Faktoren)** nach JARS-Quant Tabelle 8:

- Modell vollständig angeben (systematischer und stochastischer Teil), mit Begründung.
- **Priors** beschreiben; bei informativen Priors Begründung und **Sensitivitätsanalyse**.
- **Posterior** beschreiben, wenn möglich mit **HPD-Intervall** (bzw. Credible Interval) je Parameter.
- Rechnung: Zahl der Ketten, Burn-in, Thinning, Konvergenzprüfung und Ergebnis.
- Modellprüfung (Fit) und Ergebnis.
- **Bayes-Faktoren:** verglichene Modelle nennen, BF berichten und wie er interpretiert wurde, Sensitivität gegenüber den Priors.
- Schreibweise: BF₁₀ = 6.2; Posterior-Median 0.41, 95% HDI [0.22, 0.60]. (Notation **zu prüfen** gegen Zieljournal; Kruschke 2021 ✓ und van Doorn et al. 2021 ✓ geben ausführliche Empfehlungen.)

**Simulationsstudie / Monte Carlo / Parameter Recovery:** Ziele, datenerzeugendes Modell, Schätzer, Zielgrößen und Leistungsmaße (Bias, Abdeckung der Intervalle), Zahl der Replikationen mit Begründung, Monte-Carlo-Standardfehler. Morris, White und Crowther (2019 ✓ Crossref: *Statistics in Medicine*, *38*(11), 2074–2102, https://doi.org/10.1002/sim.8086) sind die übliche Referenz („ADEMP“); die einzelnen Begriffe dort vor dem Zitieren nachlesen: **zu prüfen**. Bei Zufallssimulationen den Seed nennen. JARS-Quant Tabelle 7 verlangt bei simulierten Daten: Software/Algorithmus, Größe der erzeugten Stichproben mit Begründung, Verluste durch Nichtkonvergenz.

**Ehrlichkeit (Projektregel):** Jede Zahl aus simulierten Daten im Text, in Tabellenanmerkungen und Abbildungsanmerkungen als simuliert kennzeichnen. Recovery ist Verifikation, keine Validierung.

Quellen: https://apastyle.apa.org/jars/quant-table-7.pdf; https://apastyle.apa.org/jars/quant-table-8.pdf; https://apastyle.apa.org/jars/quant-table-1.pdf; Crossref-Abfragen (api.crossref.org/works/DOI).

---

## 9 Sprache und Stil

### 9.1 Abkürzungen

- Sparsam; nur wenn bekannt und platzsparend. **Mindestens dreimal** verwenden, sonst ausschreiben (Ausnahme: sehr gängige Abkürzung eines langen Begriffs).
- **Keine Punkte** in Abkürzungen (PhD, FBI).
- Einführen beim ersten Gebrauch: im Satz „response time (RT)“; in Klammern mit eckigen Klammern „(response time [RT])“; mit Zitat „protection motivation theory (PMT; Rogers, 1975)“ bzw. „(protection motivation theory [PMT]; Rogers, 1975)“. Keine verschachtelten Klammern.
- Nicht in Überschriften einführen. Im Abstract **und** im Text einführen. Danach nur noch die Abkürzung.
- Nicht definieren: Wörterbuch-Abkürzungen (IQ), Maßeinheiten (kg, cm), Zeit mit Zahl (5 hr, 30 min), lateinische Abkürzungen, viele Statistiksymbole.
- **Maßeinheiten:** abgekürzt nur mit Zahl (80 m), sonst ausgeschrieben (in meters); ohne Punkt (außer „in.“), ohne Plural-s, bei Bereichen nicht wiederholen (16–30 kHz). **Zeit:** hr, min, s, ms mit Zahl abkürzen („72 hr“, „30 min“); Tage, Wochen, Monate und Jahre **nie** abkürzen („3 days“).
- **Lateinische Abkürzungen** (cf., e.g., etc., i.e., viz., vs.) **nur in Klammern**; im Fließtext die englische Bedeutung („that is“, „for example“). Nicht kursiv, nicht definieren, Satzzeichen wie ausgeschrieben („e.g.,“). „et al.“ in beiden Zitierformen.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/abbreviations (PM Kap. 6); https://apastyle.apa.org/style-grammar-guidelines/abbreviations/definition (PM 6.25); https://apastyle.apa.org/instructional-aids/abbreviations-guide.pdf (PM 6.24–6.29)

### 9.2 Zeitformen

| Teil | Zeitform | Beispiel |
|---|---|---|
| Literatur, fremde Arbeiten | Past oder Present Perfect | Rogers (1975) proposed; researchers have studied |
| Methode | Past | Respondents completed the survey |
| Ergebnisse (eigene, fremde) | Past | Scores decreased; hypotheses were not supported |
| Diskussion der Bedeutung | Present | The results indicate |
| Schlussfolgerung, Grenzen, Ausblick | Present | Limitations of the study are … |

„I“ und „we“ sind erlaubt und erwünscht für eigene Handlungen; auch „you“ ist erlaubt. Aktiv bevorzugen, Passiv dort, wo die Handlung wichtiger ist als die handelnde Person.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/grammar/verb-tense (PM 4.12); https://apastyle.apa.org/style-grammar-guidelines/grammar/active-passive-voice

### 9.3 Satzzeichen und Listen

- **Serial (Oxford) comma** vor dem letzten Glied einer Aufzählung ab drei: „threat, coping, and trust“. Enthält ein Glied Kommas, Semikolons zwischen den Gliedern.
- Listen: Glieder syntaktisch und inhaltlich parallel. Einfache Listen im Satz mit Kommas; zur Hervorhebung Buchstaben-Listen im Satz ((a), (b), (c)), nummerierte Listen (Reihenfolge wichtig) oder Aufzählungspunkte.
- Bindestrich, Halbgeviertstrich (Bereiche: 2018–2020, pp. 34–36) und Geviertstrich (Einschub) unterscheiden; DGPs trennt ebenfalls Binde-, Gedanken- und Geviertstrich.
- Kursiv: neue Fachbegriffe beim ersten Gebrauch, Titel eigenständiger Werke, Statistiksymbole, Anker von Skalen; nicht zur bloßen Betonung.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/punctuation/serial-comma (PM 6.3); https://apastyle.apa.org/style-grammar-guidelines/lists (PM Kap. 6); https://apastyle.apa.org/style-grammar-guidelines/italics-quotation-marks; DGPs-Leseprobe

### 9.4 Vorurteilsfreie Sprache (APA)

Allgemeine Leitlinien:

1. **Angemessen genau beschreiben:** nur relevante Merkmale nennen; lieber etwas genauer als zu grob (Daten lassen sich zusammenfassen, aber nicht nachträglich aufschlüsseln).
2. **Auf Selbstbezeichnungen achten** und Menschen nicht auf ein Merkmal reduzieren (person-first oder identity-first, je nach Gruppe).

Für dieses Projekt relevant:

- **Alter:** „older adults“, nicht „the elderly“; Altersangaben konkret (aged 65 years and older).
- **Behinderung:** person-first („people with disabilities“) oder identity-first je nach Selbstbezeichnung; keine abwertenden oder mitleidigen Wörter.
- **Sozioökonomischer Status:** konkrete Merkmale (Einkommen, Bildung) statt pauschaler Etiketten wie „the poor“; „people with low income“.
- **Geschlecht:** Gender (sozial) und Sex (biologisch) trennen; „singular they“ für Personen ohne bekanntes Pronomen und für generische Personen; „participants“, „respondents“, „agents“ statt generischem „he“.
- **Forschungsbeteiligung:** „participants“, „respondents“; im Projekt sind es **simulierte Befragte** bzw. **Agenten**, keine Teilnehmenden.

Quellen: https://apastyle.apa.org/style-grammar-guidelines/bias-free-language/general-principles (PM 5.1–5.2); …/bias-free-language/age; …/bias-free-language/disability; …/bias-free-language/socioeconomic-status; …/bias-free-language/gender; https://apastyle.apa.org/style-grammar-guidelines/grammar/singular-they (alle unter https://apastyle.apa.org/style-grammar-guidelines/)

### 9.5 Gendern im Deutschen (DGPs 5. Aufl., S. 49–51)

**Empfohlen:**

- Paarformen: „Teilnehmerinnen und Teilnehmer“, „Schülerinnen und Schüler“
- substantivierte Partizipien und Adjektive: „Teilnehmende“, „Befragte“
- Partizip Perfekt: „herausgegeben von“
- geschlechtsneutrale Nomen auf -kraft, -person, -ung: „Lehrkraft“, „Leitung“
- unpersönliche Pronomen, Passiv

**Nicht empfohlen:** generisches Maskulinum; eine Fußnote „Frauen sind mitgemeint“; Schrägstrich, Klammern, Binnen-I („TeilnehmerInnen“).

**Genderstern und Gendergap** werden als „noch nicht standardisiert“ erwähnt, ohne Empfehlung. Merksatz der DGPs: Paarformen einheitlich verwenden, gegebenenfalls mit neutralen Formen kombiniert.

Für dieses Projekt: Die bisherigen Projekttexte verwenden das Sternchen (z. B. „Autor\*innen“ in diesem Leitfaden). Für ein deutsches Paper nach DGPs besser neutrale Formen („Befragte“, „Teilnehmende“, „Einsatzkräfte“) und wo nötig Paarformen: **Entscheidung offen** (Abschnitt 12).

Quelle: https://www.hsu-hh.de/bbp/wp-content/uploads/sites/818/2021/07/DGPs_Manuskriptgestaltung_Gendern.pdf (Scan DGPs 2019, S. 49–51)

---

## 10 Berichtsstandards und Offenlegungen

### 10.1 JARS-Quant als Gliederungs-Checkliste

Verbindlich für ein empirisches Paper ist JARS-Quant Tabelle 1 (alle Designs), dazu das Modul für das Design. Hier ein nicht-experimentelles Design mit Simulation, also Tabelle 1 + Tabelle 3 (nicht-experimentell; **zu prüfen**, ob das Vignetten-Experiment zusätzlich Tabelle 2 braucht) + Tabelle 7 (SEM) + Tabelle 8 (Bayes).

| Teil | Muss enthalten (JARS-Quant Tabelle 1) | Projekt |
|---|---|---|
| Titel | Hauptvariablen, theoretische Fragen, Beziehungen; Population | Verhalten der Bevölkerung im 72-h-Blackout, PMT/PADM, Kipppunkte |
| Author Note | Registrierung, Mehrfachnutzung von Daten, frühere Berichte, Förderung, Interessenkonflikte, Affiliationen, Kontakt | „simulierte Daten“, Code-Verfügbarkeit, KI-Nutzung |
| Abstract | Problem, Hypothesen; Stichprobe; Design, *N*, Instrumente, Maße, Datenquelle; Befunde mit Effektgrößen und CI; Schlussfolgerungen und Implikationen | ≤ 250 Wörter |
| Einleitung | Bedeutung des Problems; Bezug zur Literatur; Hypothesen, Ziele, Ableitung; Haupt- und Nebenhypothesen | PMT, PADM, Resilienzfähigkeiten |
| Methode: Stichprobe | Ein- und Ausschlusskriterien, Merkmale, Stichprobenziehung, Ort und Zeit, Vergütung, Ethikvotum | simuliert: Erzeugungsmodell statt Rekrutierung |
| Methode: Umfang | geplante und erreichte Größe, Poweranalyse oder Präzision, Zwischenauswertungen und Abbruchregeln | `06_power_analyse.py` |
| Methode: Messung | alle Maße und Kovariaten (auch nicht berichtete), Datenerhebung, Qualität, Instrumente, Psychometrie (Reliabilität der eigenen Daten, konvergente/diskriminante Validität) | CFA, ω, HTMT, Messinvarianz |
| Methode: Design | manipuliert oder beobachtet; Design-Typ | Vignetten faktoriell, Serious Game |
| Methode: Diagnostik | Ausschlüsse nach Erhebung, fehlende Werte und Imputation, Ausreißer, Verteilungen, Transformationen | |
| Methode: Analyse | Strategie für primäre, sekundäre und explorative Hypothesen, Schutz vor Alpha-Kumulierung | Hazardmodell, MNL, ABM |
| Ergebnisse | Fluss der Fälle, Zeiträume, fehlende Werte, deskriptive Werte je Gruppe, alle Tests mit exakten *p*, Effektgrößen mit CI, Probleme (Nichtkonvergenz) | Recovery, Kipppunkte mit Intervallen |
| Diskussion | Stützung der Hypothesen, Vergleich mit anderen Befunden, Grenzen (Bias, Präzision, Multiplizität), Generalisierbarkeit, Implikationen | Verifikation ≠ Validierung |

Quellen: https://apastyle.apa.org/jars/quant-table-1.pdf; https://apastyle.apa.org/jars/quantitative; Appelbaum et al. (2018) ✓. Die Diskussions-Zeile fasst Tabelle 1 zusammen; der genaue Wortlaut steht auf Seite 3 der PDF (**zu prüfen**, dort nicht vollständig gelesen).

### 10.2 ABM beschreiben: ODD-Protokoll

Für das agentenbasierte Modell gilt das **ODD-Protokoll** (Overview, Design concepts, Details) in der zweiten Aktualisierung (Grimm et al., 2020 ✓). Die sieben Elemente:

1. Purpose and patterns
2. Entities, state variables, and scales
3. Process overview and scheduling
4. Design concepts (u. a. Emergenz, Anpassung, Ziele, Lernen, Vorhersage, Wahrnehmung, Interaktion, Zufall, Kollektive, Beobachtung)
5. Initialization
6. Input data
7. Submodels

Empfehlung der Autor\*innen: das **vollständige ODD als Anhang oder Supplement**, im Haupttext eine kurze Zusammenfassung („summary ODD“). Für menschliche Entscheidungen gibt es die Erweiterung **ODD+D** (Müller et al., 2013 ✓: *Environmental Modelling & Software*, *48*, 37–48, https://doi.org/10.1016/j.envsoft.2013.06.003). Zur Dokumentation von Tests und Validierung: **TRACE** (Grimm et al., 2014 ✓: *Ecological Modelling*, *280*, 129–139, https://doi.org/10.1016/j.ecolmodel.2014.01.018).

Quellen: https://www.jasss.org/23/2/7.html; Supplement S1 (Vorlage) dort verlinkt.

### 10.3 Daten- und Code-Verfügbarkeit, Transparenz

- JARS verlangt Transparenz, damit Methoden verstanden und repliziert werden können; geplante und ungeplante Analysen trennen; Registrierung angeben, falls erfolgt.
- Daten- und Code-Verfügbarkeit in der Author Note oder einem eigenen Abschnitt angeben, mit dauerhafter Adresse (DOI über ein Repositorium ist besser als eine Projekt-URL). Eigene archivierte Daten im Literaturverzeichnis als Datensatz zitieren (7.5).
- Dieses Projekt: Code liegt lokal; vor Einreichung Repositorium mit DOI anlegen (z. B. OSF oder Zenodo): **Entscheidung offen**.

Quellen: https://apastyle.apa.org/jars/transparency; https://apastyle.apa.org/style-grammar-guidelines/references/examples/data-set-references; JARS-Quant Tabelle 1 (Author Note).

### 10.4 Interessenkonflikte und Förderung

In der Author Note: Förderung, sonstige Unterstützung, Beziehungen oder Affiliationen, die als Interessenkonflikt gesehen werden könnten; sonst „We have no known conflict of interest to disclose.“ (Formulierung aus der APA-Praxis, **zu prüfen** am Musterpaper.)

Quelle: https://apastyle.apa.org/jars/quant-table-1.pdf

### 10.5 Nutzung generativer KI (z. B. Claude)

- KI kann **keine Autor\*in** sein.
- Nutzung **offenlegen**, im Methodenteil (bei Forschungsnutzung) oder in der Author Note; Rechtschreib- und Grammatikprüfer sind ausgenommen.
- Wo KI-Ausgaben in das Paper eingehen, **zitieren**. Prompts gehören in den Text oder einen Anhang, nicht in die Literaturangabe. Lange Ausgaben als Supplement.
- Vorlagen für die Angabe (APA-Blog 2025):
  - ein bestimmter Chat: AI Company Name. (Year, Month Day). *Title of chat* [Generative AI chat]. Tool/Model. URL
  - das Werkzeug allgemein: AI Company. (Year). *Tool Name* [Large language model]. URL
  - Versionsnummern sind nicht nötig.
- Für dieses Projekt: Hilfe von Claude bei Code und Texten in Methode oder Author Note offenlegen (Formulierung **offen**, Abschnitt 12).

Quellen: https://apastyle.apa.org/blog/cite-generative-ai-references; https://apastyle.apa.org/blog/cite-generative-ai-allowed; https://www.apa.org/pubs/journals/resources/publishing-tips/policy-generative-ai

---

## 11 Technische Umsetzung: Markdown → Word mit pandoc

### 11.1 Dateien in `paper/vorlagen/`

| Datei | Zweck |
|---|---|
| `reference_docx_bauen.py` | baut `reference.docx` (Formatvorlagen nach diesem Leitfaden); ausführlich deutsch kommentiert |
| `reference.docx` | Word-Vorlage: TNR 12, A4, 1-Zoll-Ränder, doppelt, Einzug 0,5 Zoll, Überschriften 1–5, Kopfzeile mit Running Head und Seitenzahl, Tabellenstil nur mit waagrechten Linien, hängender Einzug im Literaturverzeichnis |
| `apa.csl` | offizieller CSL-Stil „APA Style 7th edition“ (Zotero-Repository, Stand 07.02.2026), geprüft |
| `dgps_5.csl` | DGPs 5. Aufl. (Deutsch, APA-6-basiert), nur für Option C |
| `downloads/` | Originaldownloads (CSL, Locale-Dateien), vor Verwendung geprüft: gültiges XML, keine Skripte/Entitäten |
| `apa7.lua` | Filter **vor** citeproc: nummeriert Tabellen/Abbildungen („**Table 1**“ + kursiver Titel), löst `@tbl:`/`@fig:`-Verweise auf, setzt Ebene 4/5 als Run-in-Überschrift, Seitenumbruch per `{.neueseite}`, zentriert Spaltenköpfe |
| `apa7_narrativ.lua` | Filter **nach** citeproc: „&“ → „and“/„und“ in narrativen Zitaten |
| `apa_muster.md`, `muster_literatur.yaml`, `muster_abbildung.png` | vollständiges Muster (Titelseite, Abstract, Überschriften, Zitate, Blockzitat, Tabelle mit Anmerkungen, Abbildung mit Alternativtext, Literatur) |
| `muster_bauen.sh` | baut `apa_muster.docx` |

Bauen (aus dem Projektordner):

```bash
.venv/bin/python paper/vorlagen/reference_docx_bauen.py --running-head "TIPPING POINTS IN A BLACKOUT" --sprache en-US
```

```bash
paper/vorlagen/muster_bauen.sh
```

Optionen der Vorlage: `--student` (nur Seitenzahl), `--schrift`, `--groesse`, `--papier a4|letter`, `--sprache de-DE`. pandoc 3.9 kommt aus dem Paket `pypandoc_binary` in `.venv`.

### 11.2 Was pandoc + apa.csl richtig machen (getestet 17.12.2026)

- Klammerzitate mit „&“, „et al.“ ab 3 Autor\*innen, mehrere Werke alphabetisch mit Semikolon, Jahreszusammenfassung (Rogers, 1975, 1983), Seitenangaben `[@key, p. 33]`, Unterdrückung des Namens `[-@key]`.
- Literaturverzeichnis: Reihenfolge, bis 20 Autor\*innen, ab 21 die ersten 19 + „…“ + letzte Person, Sentence Case (wenn so gespeichert), Kursivierung, „Article 7“, DOI als https://doi.org/, „(7th ed.)“, „[Data set]“, „[Computer software]“, „Retrieved … from“ bei n.d. + Abrufdatum.
- `lang: de-DE`: „Aufl.“, „o. J.“, „Abgerufen“, „S.“ als Seitenkürzel, „et al.“ bleibt.

### 11.3 Bekannte Lücken und die Lösung

| Problem | Lösung |
|---|---|
| narrativ „Lindell & Perry (2012)“ statt „and“ | Filter `apa7_narrativ.lua` |
| Abkürzung einer Gruppenautor\*in beim ersten Zitat | von Hand: `[National Institute of Mental Health [NIMH]\, -@nimh2020]` bzw. narrativ `National Institute of Mental Health (NIMH, [-@nimh2020])`; danach `[NIMH, -@nimh2020]` (Muster getestet mit DGPs-Eintrag) |
| Abkürzung + Zitat in einer Klammer | `[PMT\; @rogers1975]` (Semikolon mit Backslash) → „(PMT; Rogers, 1975)“ |
| Tabellen-/Abbildungsnummer und kursiver Titel | Filter `apa7.lua`; Abbildungsbeschriftung **oben** mit `--figure-caption-position=above` |
| Tabellen- und Abbildungsanmerkungen | Div `::: {custom-style="Table Note"}` mit *Note.* am Anfang |
| Titelseite und Author Note | von Hand mit `custom-style`-Divs (siehe Muster), kein `title:` in den Metadaten |
| Seitenumbruch | ```` ```{=openxml} ```` mit `<w:p><w:r><w:br w:type="page"/></w:r></w:p>` oder `# References {.neueseite}` |
| Ebene 4/5 Run-in | Filter `apa7.lua` (Markdown `####`/`#####` wie gewohnt schreiben) |
| Alternativtext | `![Titel](bild.png){#fig:x alt="Beschreibung"}`; `fig-alt` wirkt in Word **nicht** |
| Kopfzeile bei langen Tabellen wiederholen | in Word: Tabelle markieren → „Überschriftenzeilen wiederholen“ (pandoc setzt es nicht) |
| Verlag gleich Autor\*in wird doppelt gedruckt | `publisher` in den Daten leer lassen |
| Titel im Literaturverzeichnis in Title Case | in der Datenbank in Sentence Case speichern (citeproc wandelt nicht um) |
| Bereich „1-2“ mit Bindestrich | in den Daten als „1–2“ (Halbgeviertstrich) speichern |
| Leerzeichen und Minus in Zahlen | im Markdown echtes Minus (−) und Leerzeichen um „=“ schreiben |

### 11.4 Markdown-Konventionen für das Paper

- Zitate: `[@key]`, `@key`, `[@key, p. 618]`, `[@a; @b]`, `[-@key]`.
- Querverweise: `Table @tbl:id`, `Figure @fig:id` (auf Deutsch „Tabelle @tbl:id“).
- Statistik kursiv mit `*M*`, griechisch ohne Sternchen.
- Listen im Fließtext „locker“ schreiben (Leerzeile zwischen Punkten), sonst sind sie einfach gesetzt.
- Nach dem Bauen das `.docx` in Word öffnen und kontrollieren (Abschnitt 13). Eine Sichtprüfung in Word steht noch aus: Word hat den automatischen PDF-Export aus dem Skript heraus nicht zugelassen.

Quellen: https://pandoc.org/MANUAL.html (Zitiersyntax, `--reference-doc`, `custom-style`, Beschriftungsposition, Roh-OpenXML); CSL-Stil: https://github.com/citation-style-language/styles (apa.csl); Locale: https://github.com/citation-style-language/locales

---

## 12 Offene Entscheidungen

1. **Sprache und Regelwerk:** Englisch mit APA 7 (Empfehlung), Deutsch mit APA 7 und deutschen Begriffen, oder DGPs 5. Aufl. (APA 6)? (Abschnitt 1)
2. **Papierformat:** A4 (Vorlage jetzt) oder US-Letter (APA-Original)?
3. **Schrift:** Times New Roman 12 (jetzt) oder z. B. Calibri 11?
4. **Professional oder Student Paper:** Professional (jetzt) mit Running Head und Author Note?
5. **Tabellen und Abbildungen:** eingebettet nach der ersten Erwähnung (jetzt) oder gesammelt nach den References?
6. **Gendern im deutschen Text:** neutrale Formen und Paarformen nach DGPs oder Sternchen wie bisher im Projekt?
7. **Daten- und Code-Repositorium mit DOI** (OSF/Zenodo) vor Veröffentlichung?
8. **Offenlegung der KI-Hilfe:** Wortlaut für Methode oder Author Note.

---

## 13 Checkliste vor der Abgabe

**Format**

- [ ] 1-Zoll-Ränder, eine erlaubte Schrift durchgehend, alles doppelt, keine Zusatzabstände
- [ ] linksbündig, kein Blocksatz, jeder Absatz 0,5 Zoll eingerückt (außer Abstract, Überschriften 1–3, Beschriftungen, Anmerkungen)
- [ ] Seitenzahl oben rechts auf jeder Seite, Titelseite = 1
- [ ] Running Head in GROSSBUCHSTABEN, ≤ 50 Zeichen, ohne „Running head:“, auf jeder Seite
- [ ] Titelseite: Titel fett zentriert 3–4 Zeilen tief, Leerzeile, Byline, Affiliation, Author Note unten mit allen Offenlegungen
- [ ] Abstract auf Seite 2, ein Absatz ohne Einzug, ≤ 250 Wörter; Keywords eingerückt, *Keywords:* kursiv, 3–5 Begriffe, klein, kein Schlusspunkt
- [ ] Text beginnt mit dem Titel (fett, zentriert), keine Überschrift „Introduction“
- [ ] Überschriften: richtige Ebenen, keine Nummern, keine einzelne Unterüberschrift, Title Case, Ebene 4/5 mit Punkt und Text in derselben Zeile
- [ ] Reihenfolge: Titelseite, Abstract, Text, References, (Fußnoten, Tabellen, Abbildungen), Anhänge; jeder Teil auf neuer Seite

**Zitate**

- [ ] „&“ nur in Klammern, „and“/„und“ im Fließtext
- [ ] „et al.“ ab 3 Autor\*innen ab dem ersten Zitat
- [ ] mehrere Werke alphabetisch mit Semikolon; gleiche Autor\*innen nach Jahr; 2018a/2018b
- [ ] Gruppenabkürzungen beim ersten Zitat eingeführt, danach nur noch die Abkürzung
- [ ] jedes wörtliche Zitat mit Seite (p./pp. bzw. S.) oder Ersatz (para., Abschnitt, Zeitstempel)
- [ ] ab 40 Wörtern Blockzitat ohne Anführungszeichen, Quelle nach dem Punkt
- [ ] jedes Zitat steht im Literaturverzeichnis und umgekehrt (außer persönliche Mitteilungen)

**Literaturverzeichnis**

- [ ] neue Seite, „References“ fett zentriert, doppelt, hängender Einzug
- [ ] alphabetisch; bis 20 Namen, ab 21: 19 + „. . .“ + letzte
- [ ] Titel in Sentence Case; eigenständige Werke kursiv; Zeitschrift und Band kursiv; Heft immer
- [ ] DOIs als https://doi.org/…, kein Punkt danach, kein „Retrieved from“; keine ISBN; kein Verlagsort
- [ ] Datensätze mit [Data set], Software mit Version und [Computer software]; Abrufdatum nur bei sich ändernden Inhalten
- [ ] alle Einträge an der Quelle geprüft (DOI-Abgleich), nichts aus dem Gedächtnis; Ungeprüftes markiert

**Tabellen und Abbildungen**

- [ ] in Reihenfolge der Erwähnung nummeriert, jede im Text erwähnt („Table 1 shows …“)
- [ ] Nummer fett, Titel kursiv Title Case, darüber
- [ ] Tabellen: nur waagrechte Linien, Spaltenköpfe zentriert Sentence Case, Vorspalte links, Zahlen zentriert bzw. am Dezimalpunkt ausgerichtet
- [ ] Anmerkungen: *Note.* → spezifisch (^a^) → Wahrscheinlichkeit (\*p)
- [ ] Abbildungen: serifenlos 8–14 pt, Achsen mit Einheiten, Legende im Bild, Linienarten zusätzlich zur Farbe, Kontrast WCAG AA, Alternativtext
- [ ] keine Zahl doppelt in Text und Tabelle
- [ ] „simulierte Daten“ in jeder Tabellen- und Abbildungsanmerkung

**Zahlen und Statistik**

- [ ] Ziffern ab 10 und in Statistik, Wörter für null bis neun und am Satzanfang
- [ ] führende Null nur bei Werten, die > 1 sein können
- [ ] *p* exakt (2–3 Stellen), sonst *p* < .001
- [ ] lateinische Symbole kursiv, griechische nicht; Leerzeichen um Rechenzeichen; echtes Minus
- [ ] Effektgrößen mit 95% CI [*LL*, *UL*]; Fit: χ², CFI, RMSEA mit CI, SRMR; Reliabilität der eigenen Daten
- [ ] Bayes: Priors, Sensitivität, Posterior mit Intervall, Ketten/Konvergenz, BF mit Modellen und Deutung
- [ ] Simulation: Replikationen, Seed, Leistungsmaße, Monte-Carlo-Fehler

**Sprache und Offenlegung**

- [ ] Abkürzungen ≥ 3× genutzt, beim ersten Mal definiert (auch im Abstract), keine Punkte; Latein nur in Klammern
- [ ] Zeitformen nach 9.2; Serial Comma; parallele Listen
- [ ] vorurteilsfreie Sprache; im Deutschen DGPs-Gendern oder die gewählte Form einheitlich
- [ ] JARS-Quant Tabelle 1 Punkt für Punkt abgehakt, dazu Tabellen 7 und 8
- [ ] ODD vollständig im Anhang/Supplement, Kurzfassung im Text
- [ ] Daten/Code-Verfügbarkeit, Interessenkonflikte, Förderung, KI-Nutzung offengelegt
- [ ] überall klar: alle Daten simuliert

---

## Anhang: gelesene Quellen

**APA (apastyle.apa.org, gelesen über Archivkopien bzw. Original-PDFs)**

- Paper format: https://apastyle.apa.org/style-grammar-guidelines/paper-format · title-page · page-header · margins · font · line-spacing · headings · order-pages · accessibility · sample-papers (jeweils unter …/paper-format/)
- Student Paper Setup Guide (PDF): https://apastyle.apa.org/instructional-aids/student-paper-setup-guide.pdf
- Abstract and Keywords Guide (PDF): https://apastyle.apa.org/instructional-aids/abstract-keywords-guide.pdf
- Numbers and Statistics Guide (PDF, 2024): https://apastyle.apa.org/instructional-aids/numbers-statistics-guide.pdf
- Abbreviations Guide (PDF, 2022): https://apastyle.apa.org/instructional-aids/abbreviations-guide.pdf
- Reference Guide und Creating a Reference List (PDF): https://apastyle.apa.org/instructional-aids/reference-guide.pdf · https://apastyle.apa.org/instructional-aids/creating-reference-list.pdf
- Capitalization: …/capitalization/title-case · …/capitalization/sentence-case
- Citations: …/citations/basic-principles/author-date · parenthetical-versus-narrative · multiple-works · same-year-author · same-year-first-author · citing-authors-same-surname · parts-source; …/citations/quotations · quotations/changes · quotations/errors · quotations/page-numbers · quotations/no-page-numbers; …/citations/secondary-sources · personal-communications · appropriate-citation · paraphrasing · plagiarism
- References: …/references/elements-list-entry · basic-principles · dois-urls · database-information · missing-information · works-included; Beispiele: journal-article, book, edited-book-chapter, report-government-agency, report-individual-authors, conference-presentation, conference-proceeding, preprint-article, data-set, published-dissertation, unpublished-dissertation, webpage-website, whole-website, white-paper, fact-sheet, toolbox (jeweils …/references/examples/<typ>-references)
- Tables and figures: …/tables-figures/tables · figures · sample-tables · sample-figures · colors
- Grammar und Stil: …/grammar/verb-tense · active-passive-voice · singular-they; …/punctuation/serial-comma; …/lists; …/numbers; …/abbreviations · abbreviations/definition
- Bias-free language: …/bias-free-language/general-principles · age · disability · gender · socioeconomic-status
- JARS: https://apastyle.apa.org/jars/quantitative · https://apastyle.apa.org/jars/transparency · Tabellen-PDFs quant-table-1, quant-table-7, quant-table-8 (https://apastyle.apa.org/jars/)
- KI: https://apastyle.apa.org/blog/cite-generative-ai-references · https://apastyle.apa.org/blog/cite-generative-ai-allowed · https://www.apa.org/pubs/journals/resources/publishing-tips/policy-generative-ai

(„…“ steht für https://apastyle.apa.org/style-grammar-guidelines)

**Nicht lesbar (Regeln daraus als „zu prüfen“ markiert):** software-references, paragraph-alignment-indentation (ersetzt durch den Student Setup Guide), author-note, order of works / reference-list-Seite, latin-abbreviations-Seite (ersetzt durch den Abbreviations Guide), map-references, Blog zu R-Paketen.

**Zweitquellen**

- Purdue OWL: https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/general_format.html · …/reference_list_electronic_sources.html
- DGPs (2019), *Richtlinien zur Manuskriptgestaltung* (5. Aufl.), Hogrefe, https://doi.org/10.1026/02954-000; Leseprobe: https://pubengine2.s3.eu-central-1.amazonaws.com/preview/99.110005/9783840929540_preview.pdf
- DGPs-Zusammenfassung Frankfurt: https://www.psychologie.uni-frankfurt.de/111552118/dgps-richtlinien-zusammenfassung.pdf
- Formatierungsanleitung Münster 2023: https://www.uni-muenster.de/imperia/md/content/psyipbe/ae_jucks/anleitung_formatierung_abschlussarbeit_2023.pdf
- DGPs Gendern (Scan S. 49–51, HSU Hamburg): https://www.hsu-hh.de/bbp/wp-content/uploads/sites/818/2021/07/DGPs_Manuskriptgestaltung_Gendern.pdf
- ODD 2020: https://www.jasss.org/23/2/7.html
- pandoc: https://pandoc.org/MANUAL.html
- Literaturdaten: Crossref REST API, https://api.crossref.org/works/{DOI} (Abfragen 17.12.2026)
